#!/usr/bin/env python3
"""Validation helpers for Termonet v2.0.0+ ProgramRule definitions."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, datetime, time
from pathlib import PurePosixPath

type TomlScalar = str | int | float | bool | datetime | date | time
type TomlValue = TomlScalar | list[TomlValue] | dict[str, TomlValue]

VALID_IMPORT_POSITIONS = frozenset({"top", "bottom"})
VALID_COMMENT_STYLES = frozenset({"hash", "blockcss", "slash", "doubledash"})
VALID_WRITE_MODES = frozenset({"overwrite", "create_if_missing"})
VALID_THEME_CONDITIONS = frozenset({"always", "dark", "light"})
VALID_PATCH_FORMATS = frozenset({"ini", "json", "marker_block"})
MARKER_ID_RE = re.compile(r"^[a-zA-Z0-9 _-]{1,48}$")

# Keep aligned with FORBIDDEN_HOME_SUBPATHS in termonet/src/template/rules/safety.rs.
FORBIDDEN_HOME_SUBPATHS: tuple[tuple[str, ...], ...] = tuple(
    tuple(PurePosixPath(p).parts)
    for p in (
        ".ssh",
        ".gnupg",
        ".pki",
        ".aws",
        ".kube",
        ".docker",
        ".local/share/keyrings",
        ".netrc",
        ".git-credentials",
        ".npmrc",
        ".pypirc",
        ".cargo/credentials.toml",
        ".bashrc",
        ".bash_profile",
        ".bash_login",
        ".profile",
        ".zshrc",
        ".zshenv",
        ".zprofile",
        ".zlogin",
        ".config/fish/config.fish",
        ".xinitrc",
        ".xprofile",
        ".xsession",
        ".config/autostart",
        ".config/systemd/user",
        ".local/bin",
        "bin",
        ".config/termonet",
        ".local/state/termonet",
    )
)

# Keep aligned with RED_HOOK_COMMANDS / SHELL_INTERPRETERS in safety.rs.
RED_HOOK_COMMANDS = frozenset({
    "sudo",
    "doas",
    "pkexec",
    "su",
    "run0",
    "curl",
    "wget",
    "nc",
    "ncat",
    "netcat",
    "socat",
    "ssh",
    "scp",
    "rsync",
    "ftp",
    "sftp",
    "eval",
    "exec",
    "base64",
    "python",
    "python2",
    "python3",
    "perl",
    "ruby",
    "node",
    "nodejs",
    "php",
    "lua",
    "awk",
    "rm",
    "rmdir",
    "shred",
    "dd",
    "fdisk",
    "parted",
    "chmod",
    "chown",
    "chgrp",
    "crontab",
    "at",
    "poweroff",
    "reboot",
    "shutdown",
    "halt",
    "init",
    "telinit",
})
SHELL_INTERPRETERS = frozenset({"sh", "bash", "zsh", "dash", "ksh", "ash", "fish"})
PREFIX_WRAPPERS = frozenset({"env", "command", "nohup"})


@dataclass(frozen=True, slots=True)
class ValidatedRule:
    """Validated metadata, template references, and inline Jinja snippets for a rule."""

    prog_id: str
    name: str
    rule_version: int
    primary_template: str | None
    extra_templates: tuple[str, ...]
    jinja_snippets: tuple[tuple[str, str], ...]


def _has_control_chars(value: str) -> bool:
    return any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in value)


def validate_single_filename(name: object, scope: str) -> str:
    """Validate that a template name is a single safe filename without path separators."""
    if not isinstance(name, str):
        raise ValueError(f"{scope}: filename must be a string, got {type(name).__name__}")
    if (
        not name
        or name in {".", ".."}
        or "/" in name
        or "\\" in name
        or _has_control_chars(name)
    ):
        raise ValueError(f"{scope}: unsafe local filename {name!r}")
    return name


def validate_home_path(raw_path: object, scope: str) -> None:
    """Validate that a target path stays inside `~/` and outside protected subpaths."""
    if not isinstance(raw_path, str) or not raw_path.strip():
        raise ValueError(f"{scope}: path must be a non-empty string")
    if _has_control_chars(raw_path) or "\\" in raw_path:
        raise ValueError(f"{scope}: path contains invalid control or backslash characters: {raw_path!r}")
    if not raw_path.startswith("~/"):
        raise ValueError(f"{scope}: path must start with '~/': {raw_path!r}")

    rel_raw = raw_path[2:]
    raw_segments = [seg for seg in rel_raw.split("/") if seg and seg != "."]
    if not raw_segments:
        raise ValueError(f"{scope}: path cannot target home root directly: {raw_path!r}")
    if ".." in raw_segments:
        raise ValueError(f"{scope}: path traversal '..' is not allowed: {raw_path!r}")

    normalized = PurePosixPath(*raw_segments).parts
    for forbidden in FORBIDDEN_HOME_SUBPATHS:
        if len(normalized) >= len(forbidden) and normalized[: len(forbidden)] == forbidden:
            joined = "/".join(forbidden)
            raise ValueError(f"{scope}: path {raw_path!r} targets protected subpath '~/{joined}'")


def _is_red_command_segment(seg: str, is_piped_target: bool) -> bool:
    tokens = seg.split()
    idx = 0
    while idx < len(tokens):
        stripped = tokens[idx].strip("'\"")
        base = stripped.rsplit("/", 1)[-1]
        if (("=" in stripped) and not stripped.startswith("=")) or base in PREFIX_WRAPPERS:
            idx += 1
            continue
        break

    if idx >= len(tokens):
        return False

    cmd_clean = tokens[idx].strip("'\"")
    cmd_base = cmd_clean.rsplit("/", 1)[-1].lower()
    remaining = tokens[idx + 1 :]

    if cmd_base.startswith("mkfs") or cmd_base in RED_HOOK_COMMANDS:
        return True

    if cmd_base in SHELL_INTERPRETERS:
        if is_piped_target:
            return True
        for tok in remaining:
            unq = tok.strip("'\"")
            if unq == "-c" or (unq.startswith("-") and not unq.startswith("--") and "c" in unq):
                return True

    if cmd_base == "systemctl" and "--user" not in remaining:
        return True

    return False


def validate_reload_cmd(cmd: object, scope: str) -> None:
    """Reject Red-tier dangerous reload hook commands matching Termonet safety.rs."""
    if not isinstance(cmd, str):
        raise ValueError(f"{scope}: 'reload_cmd' must be a string")
    trimmed = cmd.strip()
    if not trimmed:
        return

    if _has_control_chars(trimmed) or "`" in trimmed or ">" in trimmed or "$(" in trimmed:
        raise ValueError(f"{scope}: 'reload_cmd' contains blocked shell syntax: {trimmed!r}")

    start = 0
    piped_next = False
    i = 0
    n = len(trimmed)
    while i < n:
        ch = trimmed[i]
        sep_len: int | None = None
        next_is_pipe = False
        if ch == ";":
            sep_len = 1
        elif i + 1 < n and trimmed[i : i + 2] in {"&&", "||"}:
            sep_len = 2
        elif ch == "|":
            sep_len = 1
            next_is_pipe = True
        elif ch == "&":
            sep_len = 1

        if sep_len is not None:
            if _is_red_command_segment(trimmed[start:i], piped_next):
                raise ValueError(f"{scope}: 'reload_cmd' contains blocked dangerous command: {trimmed!r}")
            piped_next = next_is_pipe
            i += sep_len
            start = i
        else:
            i += 1

    if _is_red_command_segment(trimmed[start:], piped_next):
        raise ValueError(f"{scope}: 'reload_cmd' contains blocked dangerous command: {trimmed!r}")


def _validate_enum(value: object, allowed: frozenset[str], field: str, scope: str) -> None:
    if not isinstance(value, str) or value not in allowed:
        choices = ", ".join(sorted(allowed))
        raise ValueError(f"{scope}: '{field}' must be one of ({choices}), got {value!r}")


def _validate_template_or_content(
    template: object,
    content: object,
    scope: str,
) -> tuple[str | None, str | None]:
    if template is not None and content is not None:
        raise ValueError(f"{scope}: cannot specify both 'template' and 'content'")
    if template is None and content is None:
        raise ValueError(f"{scope}: must specify either 'template' or 'content'")
    if template is not None:
        if not isinstance(template, str) or not template.strip():
            raise ValueError(f"{scope}: 'template' must be a non-empty string")
        return validate_single_filename(template, scope), None
    if not isinstance(content, str):
        raise ValueError(f"{scope}: 'content' must be a string")
    return None, content


def _collect_json_jinja(value: TomlValue, scope: str, out: list[tuple[str, str]]) -> None:
    if isinstance(value, str):
        out.append((scope, value))
    elif isinstance(value, list):
        for idx, item in enumerate(value):
            _collect_json_jinja(item, f"{scope}[{idx}]", out)
    elif isinstance(value, dict):
        for key, nested in value.items():
            out.append((f"{scope}.key({key})", key))
            _collect_json_jinja(nested, f"{scope}.{key}", out)


def _validate_file_target(
    entry: object,
    idx: int,
    rule_label: str,
    primary_template: str | None,
    extra_templates: list[str],
    snippets: list[tuple[str, str]],
) -> None:
    scope = f"{rule_label}:[[files]][{idx}]"
    if not isinstance(entry, dict):
        raise ValueError(f"{scope}: must be a table")

    validate_home_path(entry.get("output_path"), f"{scope}.output_path")
    tpl_name, inline_content = _validate_template_or_content(
        entry.get("template"), entry.get("content"), scope
    )
    if tpl_name is not None and tpl_name != primary_template and tpl_name not in extra_templates:
        extra_templates.append(tpl_name)
    if inline_content is not None:
        snippets.append((f"{scope}.content", inline_content))

    if "write_mode" in entry:
        _validate_enum(entry["write_mode"], VALID_WRITE_MODES, "write_mode", scope)
    if "when" in entry:
        _validate_enum(entry["when"], VALID_THEME_CONDITIONS, "when", scope)
    if "import_position" in entry:
        _validate_enum(entry["import_position"], VALID_IMPORT_POSITIONS, "import_position", scope)
    if "comment_style" in entry:
        _validate_enum(entry["comment_style"], VALID_COMMENT_STYLES, "comment_style", scope)

    target_cfg = entry.get("target_config")
    import_line = entry.get("import_line")
    if (target_cfg is None) != (import_line is None):
        raise ValueError(f"{scope}: must specify both 'target_config' and 'import_line' or neither")
    if target_cfg is not None:
        validate_home_path(target_cfg, f"{scope}.target_config")
        if not isinstance(import_line, str) or not import_line.strip():
            raise ValueError(f"{scope}: 'import_line' must be a non-empty string")


def _validate_ini_patch(patch: dict[str, TomlValue], scope: str, snippets: list[tuple[str, str]]) -> None:
    if "marker_id" in patch:
        raise ValueError(f"{scope} (ini): cannot specify 'marker_id'")
    if "template" in patch or "content" in patch:
        raise ValueError(f"{scope} (ini): cannot specify 'template' or 'content'")

    if "section" in patch:
        section = patch["section"]
        if (
            not isinstance(section, str)
            or not section.strip()
            or "\n" in section
            or "\r" in section
            or "[" in section
            or "]" in section
        ):
            raise ValueError(f"{scope} (ini): invalid 'section' {section!r}")

    patch_set = patch.get("set")
    if not isinstance(patch_set, dict) or not patch_set:
        raise ValueError(f"{scope} (ini): must specify a non-empty 'set' table")
    for key, val in patch_set.items():
        if not key.strip() or "=" in key or "\n" in key or "\r" in key:
            raise ValueError(f"{scope} (ini): invalid key {key!r}")
        if isinstance(val, dict | list):
            raise ValueError(f"{scope} (ini): key {key!r} cannot hold a nested table or array")
        snippets.append((f"{scope}.set.key({key})", key))
        if isinstance(val, str):
            snippets.append((f"{scope}.set.{key}", val))


def _validate_json_patch(patch: dict[str, TomlValue], scope: str, snippets: list[tuple[str, str]]) -> None:
    if "marker_id" in patch:
        raise ValueError(f"{scope} (json): cannot specify 'marker_id'")
    if "section" in patch:
        raise ValueError(f"{scope} (json): cannot specify 'section'")
    if "template" in patch or "content" in patch:
        raise ValueError(f"{scope} (json): cannot specify 'template' or 'content'")

    patch_set = patch.get("set")
    if not isinstance(patch_set, dict) or not patch_set:
        raise ValueError(f"{scope} (json): must specify a non-empty 'set' table")
    for key, val in patch_set.items():
        if not key:
            raise ValueError(f"{scope} (json): contains an empty key in 'set'")
        snippets.append((f"{scope}.set.key({key})", key))
        _collect_json_jinja(val, f"{scope}.set.{key}", snippets)


def _validate_marker_patch(
    patch: dict[str, TomlValue],
    scope: str,
    primary_template: str | None,
    extra_templates: list[str],
    snippets: list[tuple[str, str]],
) -> None:
    if "set" in patch:
        raise ValueError(f"{scope} (marker_block): cannot specify 'set'")
    if "section" in patch:
        raise ValueError(f"{scope} (marker_block): cannot specify 'section'")
    if "position" in patch:
        _validate_enum(patch["position"], VALID_IMPORT_POSITIONS, "position", scope)
    if "comment_style" in patch:
        _validate_enum(patch["comment_style"], VALID_COMMENT_STYLES, "comment_style", scope)

    tpl_name, inline_content = _validate_template_or_content(
        patch.get("template"), patch.get("content"), scope
    )
    if tpl_name is not None and tpl_name != primary_template and tpl_name not in extra_templates:
        extra_templates.append(tpl_name)
    if inline_content is not None:
        snippets.append((f"{scope}.content", inline_content))


def _validate_patch(
    entry: object,
    idx: int,
    rule_label: str,
    primary_template: str | None,
    extra_templates: list[str],
    snippets: list[tuple[str, str]],
) -> None:
    scope = f"{rule_label}:[[patches]][{idx}]"
    if not isinstance(entry, dict):
        raise ValueError(f"{scope}: must be a table")

    fmt = entry.get("format")
    _validate_enum(fmt, VALID_PATCH_FORMATS, "format", scope)
    validate_home_path(entry.get("path"), f"{scope}.path")

    if "create_if_missing" in entry and not isinstance(entry["create_if_missing"], bool):
        raise ValueError(f"{scope}: 'create_if_missing' must be a boolean")
    if "when" in entry:
        _validate_enum(entry["when"], VALID_THEME_CONDITIONS, "when", scope)
    if "marker_id" in entry:
        marker_id = entry["marker_id"]
        if not isinstance(marker_id, str) or not marker_id.strip() or not MARKER_ID_RE.match(marker_id):
            raise ValueError(
                f"{scope}: invalid 'marker_id' {marker_id!r}; must match ^[a-zA-Z0-9 _-]{{1,48}}$"
            )

    if fmt == "ini":
        _validate_ini_patch(entry, scope, snippets)
    elif fmt == "json":
        _validate_json_patch(entry, scope, snippets)
    else:
        _validate_marker_patch(entry, scope, primary_template, extra_templates, snippets)


def validate_rule(prog_id: str, rule: dict[str, TomlValue], rule_label: str) -> ValidatedRule:
    """Validate a parsed ProgramRule TOML table against Termonet v2.0.0 invariants."""
    name = rule.get("name")
    if not isinstance(name, str) or not name.strip():
        raise ValueError(f"{rule_label}: 'name' must be a non-empty string")

    rule_ver = rule.get("version", 1)
    if isinstance(rule_ver, bool) or not isinstance(rule_ver, int) or rule_ver < 1:
        raise ValueError(f"{rule_label}: invalid 'version': {rule_ver!r}")

    if "import_position" in rule:
        _validate_enum(rule["import_position"], VALID_IMPORT_POSITIONS, "import_position", rule_label)
    if "comment_style" in rule:
        _validate_enum(rule["comment_style"], VALID_COMMENT_STYLES, "comment_style", rule_label)
    if "reload_cmd" in rule:
        validate_reload_cmd(rule["reload_cmd"], rule_label)

    raw_template = rule.get("template", "")
    raw_output = rule.get("output_path", "")
    if not isinstance(raw_template, str):
        raise ValueError(f"{rule_label}: 'template' must be a string")
    if not isinstance(raw_output, str):
        raise ValueError(f"{rule_label}: 'output_path' must be a string")

    has_template = bool(raw_template.strip())
    has_output = bool(raw_output.strip())
    if has_template != has_output:
        raise ValueError(f"{rule_label}: must specify both 'template' and 'output_path', or omit both")

    primary_template: str | None = None
    if has_template:
        expected_tmpl = f"{prog_id}.tmpl"
        if raw_template != expected_tmpl:
            raise ValueError(f"{rule_label}: 'template' must be {expected_tmpl!r}, got {raw_template!r}")
        validate_home_path(raw_output, f"{rule_label}.output_path")
        primary_template = expected_tmpl

    target_config = rule.get("target_config")
    import_line = rule.get("import_line")
    if not has_template and (target_config is not None or import_line is not None):
        raise ValueError(
            f"{rule_label}: cannot specify top-level 'target_config' or 'import_line' without primary 'template' and 'output_path'"
        )
    if target_config is not None:
        validate_home_path(target_config, f"{rule_label}.target_config")
    if import_line is not None and (not isinstance(import_line, str) or not import_line.strip()):
        raise ValueError(f"{rule_label}: 'import_line' must be a non-empty string")

    files = rule.get("files", [])
    patches = rule.get("patches", [])
    if not isinstance(files, list):
        raise ValueError(f"{rule_label}: 'files' must be an array of tables")
    if not isinstance(patches, list):
        raise ValueError(f"{rule_label}: 'patches' must be an array of tables")

    if primary_template is None and not files and not patches:
        raise ValueError(
            f"{rule_label}: must define a primary target, at least one '[[files]]' entry, or at least one '[[patches]]' entry"
        )

    extra_templates: list[str] = []
    snippets: list[tuple[str, str]] = []
    for idx, file_entry in enumerate(files):
        _validate_file_target(file_entry, idx, rule_label, primary_template, extra_templates, snippets)
    for idx, patch_entry in enumerate(patches):
        _validate_patch(patch_entry, idx, rule_label, primary_template, extra_templates, snippets)

    return ValidatedRule(
        prog_id=prog_id,
        name=name.strip(),
        rule_version=rule_ver,
        primary_template=primary_template,
        extra_templates=tuple(extra_templates),
        jinja_snippets=tuple(snippets),
    )
