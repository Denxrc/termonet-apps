#!/usr/bin/env python3
"""Generate or validate Registry v2 (schema_version = 2) registry.toml for termonet-apps."""

from __future__ import annotations

import argparse
import hashlib
import logging
import re
import sys
import tomllib
from pathlib import Path

_SCRIPT_DIR = str(Path(__file__).resolve().parent)
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)

from rule_validator import ValidatedRule, validate_rule  # noqa: E402

LOGGER = logging.getLogger("generate_registry")
ID_RE = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
SEMVER_RE = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")
CATEGORY_ORDER: tuple[str, ...] = (
    "compositor",
    "bar",
    "launcher",
    "notification",
    "terminal",
    "tui",
    "editor",
    "gtk",
    "qt",
    "media",
    "other",
)
CATEGORIES: frozenset[str] = frozenset(CATEGORY_ORDER)
_CATEGORY_RANK: dict[str, int] = {name: idx for idx, name in enumerate(CATEGORY_ORDER)}
SCHEMA_VERSION = 2
MIN_TERMONET_VERSION = "2.0.0"
MINIJINJA_FILTERS = ("hex", "strip", "stripped", "rgb", "hypr_rgb", "hypr_rgba")


def sha256_hex(path: Path) -> str:
    """Return lowercase hex SHA-256 digest of a file."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parse_semver(ver: str) -> tuple[int, int, int]:
    """Parse a strict `major.minor.patch` SemVer string into a 3-tuple."""
    match = SEMVER_RE.match(ver)
    if match is None:
        raise ValueError(f"Invalid SemVer version {ver!r}; expected major.minor.patch")
    return int(match.group(1)), int(match.group(2)), int(match.group(3))


def template_version(content: str) -> int:
    """Parse `termonet-version: N` from the first 10 lines of a template."""
    for line in content.splitlines()[:10]:
        if "termonet-version:" in line:
            token = line.split("termonet-version:", 1)[1].strip().split()[0:1]
            if token and token[0].isascii() and token[0].isdigit():
                return int(token[0])
    return 1


def toml_str(value: str) -> str:
    """Format a safe single-line TOML string literal."""
    escapes = {"\\": "\\\\", '"': '\\"', "\n": "\\n", "\r": "\\r", "\t": "\\t"}
    chars = [
        escapes[c] if c in escapes else f"\\u{ord(c):04x}" if (ord(c) < 0x20 or ord(c) == 0x7F) else c
        for c in value
    ]
    return f'"{"".join(chars)}"'


def load_metadata(registry_path: Path) -> dict[str, dict[str, str]]:
    """Load existing manual metadata fields keyed by program ID."""
    if not registry_path.is_file():
        return {}
    data = tomllib.loads(registry_path.read_text(encoding="utf-8"))
    programs = data.get("programs", [])
    if not isinstance(programs, list):
        raise ValueError(f"{registry_path}: 'programs' must be an array of tables")

    meta: dict[str, dict[str, str]] = {}
    for item in programs:
        if not isinstance(item, dict):
            raise ValueError(f"{registry_path}: each [[programs]] entry must be a table")
        prog_id = item.get("id")
        if not isinstance(prog_id, str) or not prog_id.strip():
            continue
        fields = {
            "category": item.get("category", "other"),
            "description": item.get("description", ""),
            "description_ru": item.get("description_ru", ""),
            "min_termonet_version": item.get("min_termonet_version", MIN_TERMONET_VERSION),
        }
        if not all(isinstance(v, str) for v in fields.values()):
            raise ValueError(f"{registry_path}: metadata fields for '{prog_id}' must be strings")
        meta[prog_id.strip()] = fields
    return meta


def _register_template_owner(
    owned_templates: dict[str, str],
    filename: str,
    prog_id: str,
) -> None:
    existing_owner = owned_templates.get(filename)
    if existing_owner is not None:
        raise ValueError(
            f"Template filename collision for '{filename}': claimed by both '{existing_owner}' and '{prog_id}'"
        )
    owned_templates[filename] = prog_id


def _read_template_asset(
    templates_dir: Path,
    filename: str,
    rule_filename: str,
) -> tuple[str, int, str]:
    tmpl_path = templates_dir / filename
    if not tmpl_path.is_file():
        raise FileNotFoundError(f"{rule_filename}: missing template {tmpl_path}")
    content = tmpl_path.read_text(encoding="utf-8")
    return content, template_version(content), sha256_hex(tmpl_path)


def _format_program_entry(
    validated: ValidatedRule,
    meta: dict[str, str],
    rule_path: Path,
    primary_info: tuple[int, str] | None,
    extra_infos: list[tuple[str, int, str]],
) -> list[str]:
    entry_lines = [
        "[[programs]]",
        f"id = {toml_str(validated.prog_id)}",
        f"name = {toml_str(validated.name)}",
        f"category = {toml_str(meta['category'])}",
        f"description = {toml_str(meta['description'])}",
        f"description_ru = {toml_str(meta['description_ru'])}",
        f"rule = {toml_str(f'rules/{rule_path.name}')}",
    ]
    if validated.primary_template is not None and primary_info is not None:
        tmpl_ver, tmpl_sha = primary_info
        entry_lines.extend([
            f"template = {toml_str(f'templates/{validated.primary_template}')}",
            f"rule_version = {validated.rule_version}",
            f"template_version = {tmpl_ver}",
            f"min_termonet_version = {toml_str(meta['min_termonet_version'])}",
            f"rule_sha256 = {toml_str(sha256_hex(rule_path))}",
            f"template_sha256 = {toml_str(tmpl_sha)}",
        ])
    else:
        entry_lines.extend([
            f"rule_version = {validated.rule_version}",
            f"min_termonet_version = {toml_str(meta['min_termonet_version'])}",
            f"rule_sha256 = {toml_str(sha256_hex(rule_path))}",
        ])

    for extra_name, extra_ver, extra_sha in extra_infos:
        entry_lines.extend([
            "",
            "[[programs.extra_templates]]",
            f"path = {toml_str(f'templates/{extra_name}')}",
            f"version = {extra_ver}",
            f"sha256 = {toml_str(extra_sha)}",
        ])

    entry_lines.append("")
    return entry_lines


def build_registry(repo_root: Path) -> tuple[str, int, list[tuple[str, str]]]:
    """Validate rules/templates and render canonical Registry v2 registry.toml content."""
    rules_dir = repo_root / "rules"
    templates_dir = repo_root / "templates"
    if not rules_dir.is_dir() or not templates_dir.is_dir():
        raise FileNotFoundError(f"Missing rules/ or templates/ under {repo_root}")

    rule_files = sorted(rules_dir.glob("*.toml"), key=lambda path: path.stem)
    if not rule_files:
        raise ValueError(f"No .toml rules found in {rules_dir}")

    existing = load_metadata(repo_root / "registry.toml")
    min_required = parse_semver(MIN_TERMONET_VERSION)
    owned_templates: dict[str, str] = {}
    jinja_snippets: list[tuple[str, str]] = []
    formatted_entries: list[tuple[tuple[int, str], list[str]]] = []

    lines = [
        "# Termonet Official Apps Registry Index",
        "# Generated by scripts/generate_registry.py — manual changes to hashes will be overwritten.",
        f"schema_version = {SCHEMA_VERSION}",
        "",
    ]

    for rule_path in rule_files:
        prog_id = rule_path.stem
        if not ID_RE.match(prog_id) or len(prog_id) > 64:
            raise ValueError(f"Invalid program id '{prog_id}' ({rule_path.name})")

        rule = tomllib.loads(rule_path.read_text(encoding="utf-8"))
        validated = validate_rule(prog_id, rule, rule_path.name)

        meta = existing.get(
            prog_id,
            {
                "category": "other",
                "description": f"{validated.name} Material You theme integration",
                "description_ru": f"Интеграция темы Material You для {validated.name}",
                "min_termonet_version": MIN_TERMONET_VERSION,
            },
        )
        if meta["category"] not in CATEGORIES:
            raise ValueError(f"'{prog_id}': unsupported category {meta['category']!r}")
        if parse_semver(meta["min_termonet_version"]) < min_required:
            raise ValueError(
                f"'{prog_id}': min_termonet_version {meta['min_termonet_version']!r} "
                f"cannot be lower than '{MIN_TERMONET_VERSION}' under schema_version = {SCHEMA_VERSION}"
            )

        primary_info: tuple[int, str] | None = None
        if validated.primary_template is not None:
            _register_template_owner(owned_templates, validated.primary_template, prog_id)
            content, tmpl_ver, tmpl_sha = _read_template_asset(
                templates_dir, validated.primary_template, rule_path.name
            )
            primary_info = (tmpl_ver, tmpl_sha)
            jinja_snippets.append((f"templates/{validated.primary_template}", content))

        extra_infos: list[tuple[str, int, str]] = []
        for extra_name in validated.extra_templates:
            _register_template_owner(owned_templates, extra_name, prog_id)
            content, extra_ver, extra_sha = _read_template_asset(
                templates_dir, extra_name, rule_path.name
            )
            extra_infos.append((extra_name, extra_ver, extra_sha))
            jinja_snippets.append((f"templates/{extra_name}", content))

        jinja_snippets.extend(validated.jinja_snippets)
        sort_key = (_CATEGORY_RANK[meta["category"]], prog_id)
        formatted_entries.append(
            (sort_key, _format_program_entry(validated, meta, rule_path, primary_info, extra_infos))
        )

    for tmpl_path in sorted(templates_dir.glob("*.tmpl")):
        if tmpl_path.name not in owned_templates:
            raise ValueError(f"Orphan template file not referenced by any rule: templates/{tmpl_path.name}")

    for _sort_key, entry_lines in sorted(formatted_entries, key=lambda item: item[0]):
        lines.extend(entry_lines)

    return "\n".join(lines), len(rule_files), jinja_snippets


def validate_jinja_snippets(snippets: list[tuple[str, str]]) -> int:
    """Validate MiniJinja syntax across all template files and inline rule expressions."""
    try:
        import minijinja  # type: ignore[import-not-found]
    except ImportError as err:
        raise ValueError(
            "minijinja Python package is required for --check-jinja"
        ) from err

    env = minijinja.Environment()
    for filter_name in MINIJINJA_FILTERS:
        env.add_filter(filter_name, lambda v, *_args: str(v))

    for label, src in snippets:
        try:
            env.add_template(label, src)
        except Exception as err:
            raise ValueError(f"Invalid MiniJinja syntax in {label}: {err}") from err
    return len(snippets)


def main() -> int:
    """CLI entry point for generating and validating Registry v2 metadata."""
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    parser = argparse.ArgumentParser(description="Generate or validate Termonet Registry v2 registry.toml")
    parser.add_argument("--check", action="store_true", help="Fail if registry.toml is out of date")
    parser.add_argument("--validate-only", action="store_true", help="Validate rules and templates without writing")
    parser.add_argument("--check-jinja", action="store_true", help="Validate MiniJinja syntax in templates and rules")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    args = parser.parse_args()

    try:
        rendered, count, snippets = build_registry(args.root)
        if args.check_jinja:
            checked = validate_jinja_snippets(snippets)
            LOGGER.info("Validated %d MiniJinja template/rule snippets", checked)
        registry_path = args.root / "registry.toml"
        if args.validate_only:
            LOGGER.info("Validated %d rules and templates", count)
            return 0
        if args.check:
            if not registry_path.is_file() or registry_path.read_text(encoding="utf-8") != rendered:
                LOGGER.error("registry.toml is missing or out of date; run scripts/generate_registry.py")
                return 1
            LOGGER.info("Validated %d programs in %s", count, registry_path)
            return 0
        registry_path.write_text(rendered, encoding="utf-8")
        LOGGER.info("Generated %s (%d programs)", registry_path, count)
        return 0
    except (OSError, ValueError, tomllib.TOMLDecodeError) as err:
        LOGGER.error("Registry processing failed: %s", err)
        return 1


if __name__ == "__main__":
    sys.exit(main())
