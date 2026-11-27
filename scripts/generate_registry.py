#!/usr/bin/env python3
"""Registry generator and integrity validator for termonet-apps."""

from __future__ import annotations

import argparse
import hashlib
import logging
import re
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path

LOGGER = logging.getLogger("generate_registry")
ID_PATTERN = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
SEMVER_PATTERN = re.compile(r"^\d+\.\d+\.\d+$")
ALLOWED_CATEGORIES = {
    "terminal",
    "bar",
    "launcher",
    "compositor",
    "notification",
    "gtk",
    "editor",
    "other",
}


@dataclass(frozen=True)
class ProgramMeta:
    """Metadata fields preserved from existing registry.toml entries."""

    category: str
    description: str
    description_ru: str
    min_termonet_version: str


def sha256_file(path: Path) -> str:
    """Computes lowercase hex SHA-256 digest of a file."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def extract_template_version(content: str) -> int:
    """Extracts `termonet-version: N` from the first 10 lines (matches Rust logic)."""
    for line in content.splitlines()[:10]:
        idx = line.find("termonet-version:")
        if idx != -1:
            rest = line[idx + len("termonet-version:") :].strip()
            token = rest.split()[0] if rest else ""
            if token.isascii() and token.isdigit():
                return int(token)
    return 1


def escape_toml_str(value: str) -> str:
    """Formats a single-line TOML string safely, escaping control characters."""
    out: list[str] = ['"']
    for ch in value:
        if ch == "\\":
            out.append("\\\\")
        elif ch == '"':
            out.append('\\"')
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif ord(ch) < 0x20 or ord(ch) == 0x7F:
            out.append(f"\\u{ord(ch):04x}")
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def require_str(mapping: dict[object, object], key: str, context: str) -> str:
    """Extracts a required string field without coercing non-string types."""
    val = mapping.get(key)
    if not isinstance(val, str) or not val.strip():
        raise ValueError(f"{context} must define a non-empty string for '{key}'")
    return val.strip()


def load_existing_metadata(registry_path: Path) -> dict[str, ProgramMeta]:
    """Loads existing manual metadata (category, descriptions, min_termonet_version)."""
    if not registry_path.is_file():
        return {}
    with registry_path.open("rb") as handle:
        data = tomllib.load(handle)
    programs = data.get("programs", [])
    if not isinstance(programs, list):
        raise ValueError(f"Invalid 'programs' field in {registry_path}: expected array of tables")
    result: dict[str, ProgramMeta] = {}
    for item in programs:
        if not isinstance(item, dict):
            raise ValueError(f"Invalid program entry in {registry_path}: expected table")
        prog_id = item.get("id")
        if not isinstance(prog_id, str) or not prog_id.strip():
            continue
        category = item.get("category", "other")
        description = item.get("description", "")
        description_ru = item.get("description_ru", "")
        min_ver = item.get("min_termonet_version", "1.6.0")
        if not all(isinstance(v, str) for v in (category, description, description_ru, min_ver)):
            raise ValueError(f"Metadata fields for '{prog_id}' in {registry_path} must be strings")
        result[prog_id.strip()] = ProgramMeta(
            category=category,
            description=description,
            description_ru=description_ru,
            min_termonet_version=min_ver,
        )
    return result


def validate_safe_relative(rel_path: str, expected_prefix: str) -> None:
    """Ensures relative path stays strictly inside expected directory."""
    if (
        not rel_path
        or rel_path.startswith("/")
        or "\\" in rel_path
        or ".." in Path(rel_path).parts
        or not rel_path.startswith(expected_prefix)
    ):
        raise ValueError(f"Unsafe relative path: {rel_path!r} (expected {expected_prefix}...)")


def build_registry_toml(repo_root: Path) -> str:
    """Scans rules/ and templates/ and renders canonical registry.toml text."""
    rules_dir = repo_root / "rules"
    templates_dir = repo_root / "templates"
    registry_path = repo_root / "registry.toml"

    if not rules_dir.is_dir() or not templates_dir.is_dir():
        raise FileNotFoundError(f"Missing rules/ or templates/ directory under {repo_root}")

    existing_meta = load_existing_metadata(registry_path)
    rule_files = sorted(rules_dir.glob("*.toml"))
    if not rule_files:
        raise ValueError(f"No .toml rule files found in {rules_dir}")

    lines: list[str] = [
        "# Termonet Official Apps Registry Index",
        "# Generated by scripts/generate_registry.py — do not edit hashes manually.",
        "schema_version = 1",
        "",
    ]

    for rule_path in rule_files:
        prog_id = rule_path.stem
        if not ID_PATTERN.match(prog_id) or len(prog_id) > 64:
            raise ValueError(
                f"Invalid program id '{prog_id}' from {rule_path.name}: "
                f"must be <= 64 chars and match {ID_PATTERN.pattern}"
            )

        with rule_path.open("rb") as handle:
            rule_data = tomllib.load(handle)

        name = require_str(rule_data, "name", f"Rule {rule_path.name}")

        rule_version = rule_data.get("version", 1)
        if isinstance(rule_version, bool) or not isinstance(rule_version, int) or rule_version < 1:
            raise ValueError(f"Rule {rule_path.name} has invalid 'version': {rule_version!r}")

        template_rel_name = require_str(rule_data, "template", f"Rule {rule_path.name}")
        expected_template_name = f"{prog_id}.tmpl"
        if template_rel_name != expected_template_name:
            raise ValueError(
                f"Rule {rule_path.name} must set template = {expected_template_name!r}, "
                f"got {template_rel_name!r}"
            )

        template_path = templates_dir / template_rel_name
        if not template_path.is_file():
            raise FileNotFoundError(
                f"Rule {rule_path.name} references missing template {template_path}"
            )

        template_text = template_path.read_text(encoding="utf-8")
        template_version = extract_template_version(template_text)
        rule_sha256 = sha256_file(rule_path)
        template_sha256 = sha256_file(template_path)

        meta = existing_meta.get(
            prog_id,
            ProgramMeta(
                category="other",
                description=f"{name} Material You theme integration",
                description_ru=f"Интеграция темы Material You для {name}",
                min_termonet_version="1.6.0",
            ),
        )

        if meta.category not in ALLOWED_CATEGORIES:
            raise ValueError(
                f"Program '{prog_id}' has unsupported category {meta.category!r}; "
                f"allowed: {sorted(ALLOWED_CATEGORIES)}"
            )
        if not SEMVER_PATTERN.match(meta.min_termonet_version):
            raise ValueError(
                f"Program '{prog_id}' has invalid min_termonet_version {meta.min_termonet_version!r}"
            )

        rule_rel = f"rules/{rule_path.name}"
        template_rel = f"templates/{template_path.name}"
        validate_safe_relative(rule_rel, "rules/")
        validate_safe_relative(template_rel, "templates/")

        lines.extend(
            [
                "[[programs]]",
                f"id = {escape_toml_str(prog_id)}",
                f"name = {escape_toml_str(name)}",
                f"category = {escape_toml_str(meta.category)}",
                f"description = {escape_toml_str(meta.description)}",
                f"description_ru = {escape_toml_str(meta.description_ru)}",
                f"rule = {escape_toml_str(rule_rel)}",
                f"template = {escape_toml_str(template_rel)}",
                f"rule_version = {rule_version}",
                f"template_version = {template_version}",
                f"min_termonet_version = {escape_toml_str(meta.min_termonet_version)}",
                f"rule_sha256 = {escape_toml_str(rule_sha256)}",
                f"template_sha256 = {escape_toml_str(template_sha256)}",
                "",
            ]
        )

    return "\n".join(lines)


def check_registry(repo_root: Path) -> bool:
    """Verifies existing registry.toml matches generated output and has no stray references."""
    registry_path = repo_root / "registry.toml"
    if not registry_path.is_file():
        LOGGER.error("registry.toml does not exist at %s", registry_path)
        return False

    expected_text = build_registry_toml(repo_root)
    actual_text = registry_path.read_text(encoding="utf-8")
    if actual_text != expected_text:
        LOGGER.error("registry.toml is out of date; run scripts/generate_registry.py")
        return False

    with registry_path.open("rb") as handle:
        parsed = tomllib.load(handle)

    if parsed.get("schema_version") != 1:
        LOGGER.error("Unexpected schema_version: %r", parsed.get("schema_version"))
        return False

    programs = parsed.get("programs", [])
    LOGGER.info("Validated %d programs in %s", len(programs), registry_path)
    return True


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    parser = argparse.ArgumentParser(description="Generate or validate Termonet registry.toml")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Validate registry.toml without modifying files",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Repository root directory",
    )
    args = parser.parse_args()

    try:
        if args.check:
            return 0 if check_registry(args.root) else 1
        rendered = build_registry_toml(args.root)
        registry_path = args.root / "registry.toml"
        registry_path.write_text(rendered, encoding="utf-8")
        LOGGER.info("Generated %s", registry_path)
        return 0
    except (OSError, ValueError, tomllib.TOMLDecodeError) as err:
        LOGGER.error("Registry processing failed: %s", err)
        return 1


if __name__ == "__main__":
    sys.exit(main())
