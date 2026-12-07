#!/usr/bin/env python3
"""Unit tests for Registry v2 generation and ProgramRule v2 validation."""

from __future__ import annotations

import hashlib
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = str(REPO_ROOT / "scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from generate_registry import build_registry  # noqa: E402
from rule_validator import validate_home_path, validate_reload_cmd, validate_rule  # noqa: E402


def _write_repo_files(
    root: Path,
    rules: dict[str, str],
    templates: dict[str, str] | None = None,
    registry_toml: str | None = None,
) -> None:
    rules_dir = root / "rules"
    templates_dir = root / "templates"
    rules_dir.mkdir(parents=True, exist_ok=True)
    templates_dir.mkdir(parents=True, exist_ok=True)
    for name, content in rules.items():
        (rules_dir / name).write_text(content, encoding="utf-8")
    for name, content in (templates or {}).items():
        (templates_dir / name).write_text(content, encoding="utf-8")
    if registry_toml is not None:
        (root / "registry.toml").write_text(registry_toml, encoding="utf-8")


class GenerateRegistryTests(unittest.TestCase):
    """Happy-path and negative tests for Registry v2 builder and validator."""

    def test_standard_primary_rule_emits_schema_v2(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_repo_files(
                root,
                rules={
                    "foot.toml": (
                        'version = 2\n'
                        'name = "Foot"\n'
                        'template = "foot.tmpl"\n'
                        'output_path = "~/.config/foot/colors.ini"\n'
                        'target_config = "~/.config/foot/foot.ini"\n'
                        'import_line = "include=~/.config/foot/colors.ini"\n'
                        'reload_cmd = "pkill -USR1 foot"\n'
                    )
                },
                templates={"foot.tmpl": "# termonet-version: 3\nbackground={{ terminal.background.strip }}\n"},
            )
            rendered, count, snippets = build_registry(root)
            self.assertEqual(count, 1)
            parsed = tomllib.loads(rendered)
            self.assertEqual(parsed["schema_version"], 2)
            prog = parsed["programs"][0]
            self.assertEqual(prog["id"], "foot")
            self.assertEqual(prog["template"], "templates/foot.tmpl")
            self.assertEqual(prog["rule_version"], 2)
            self.assertEqual(prog["template_version"], 3)
            self.assertEqual(prog["min_termonet_version"], "2.0.0")
            self.assertEqual(snippets[0][0], "templates/foot.tmpl")

    def test_pure_json_patch_rule_omits_primary_template(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_repo_files(
                root,
                rules={
                    "vscodium.toml": (
                        'version = 1\n'
                        'name = "VSCodium"\n\n'
                        '[[patches]]\n'
                        'format = "json"\n'
                        'path = "~/.config/VSCodium/User/settings.json"\n'
                        'create_if_missing = false\n\n'
                        '[patches.set]\n'
                        '"workbench.colorTheme" = "{% if is_dark %}Dark{% else %}Light{% endif %}"\n\n'
                        '[patches.set."workbench.colorCustomizations"]\n'
                        '"editor.background" = "{{ active.surface.hex }}"\n'
                    )
                },
            )
            rendered, count, snippets = build_registry(root)
            self.assertEqual(count, 1)
            parsed = tomllib.loads(rendered)
            prog = parsed["programs"][0]
            self.assertNotIn("template", prog)
            self.assertNotIn("template_version", prog)
            self.assertNotIn("template_sha256", prog)
            self.assertEqual(prog["rule_version"], 1)
            self.assertEqual(prog["min_termonet_version"], "2.0.0")
            snippet_values = [val for _, val in snippets]
            self.assertIn("{% if is_dark %}Dark{% else %}Light{% endif %}", snippet_values)
            self.assertIn("{{ active.surface.hex }}", snippet_values)

    def test_multifile_and_marker_block_emit_extra_templates(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            dark_tmpl = "# termonet-version: 4\nbg = {{ dark.background.hex }}\n"
            marker_tmpl = "# termonet-version: 2\naccent = {{ active.primary.hex }}\n"
            _write_repo_files(
                root,
                rules={
                    "zed.toml": (
                        'version = 1\n'
                        'name = "Zed"\n\n'
                        '[[files]]\n'
                        'template = "zed-theme.tmpl"\n'
                        'output_path = "~/.config/zed/themes/termonet.json"\n'
                        'when = "dark"\n\n'
                        '[[files]]\n'
                        'content = "mode={{ mode }}"\n'
                        'output_path = "~/.config/zed/mode.txt"\n'
                        'write_mode = "create_if_missing"\n\n'
                        '[[patches]]\n'
                        'format = "marker_block"\n'
                        'path = "~/.config/zed/extra.conf"\n'
                        'template = "zed-marker.tmpl"\n'
                        'marker_id = "termonet zed"\n'
                    )
                },
                templates={
                    "zed-theme.tmpl": dark_tmpl,
                    "zed-marker.tmpl": marker_tmpl,
                },
            )
            rendered, count, snippets = build_registry(root)
            self.assertEqual(count, 1)
            parsed = tomllib.loads(rendered)
            extras = parsed["programs"][0]["extra_templates"]
            self.assertEqual(len(extras), 2)
            self.assertEqual(extras[0]["path"], "templates/zed-theme.tmpl")
            self.assertEqual(extras[0]["version"], 4)
            self.assertEqual(extras[0]["sha256"], hashlib.sha256(dark_tmpl.encode("utf-8")).hexdigest())
            self.assertEqual(extras[1]["path"], "templates/zed-marker.tmpl")
            self.assertEqual(extras[1]["version"], 2)
            self.assertEqual(extras[1]["sha256"], hashlib.sha256(marker_tmpl.encode("utf-8")).hexdigest())
            self.assertIn(("zed.toml:[[files]][1].content", "mode={{ mode }}"), snippets)

    def test_safe_reload_cmds_allowed(self) -> None:
        validate_reload_cmd("pkill -USR1 kitty", "test")
        validate_reload_cmd("systemctl --user reload waybar", "test")

    def test_real_repository_matches_registry_toml(self) -> None:
        rendered, count, _ = build_registry(REPO_ROOT)
        self.assertGreaterEqual(count, 14)
        on_disk = (REPO_ROOT / "registry.toml").read_text(encoding="utf-8")
        self.assertEqual(rendered, on_disk)

    def test_rejects_empty_and_partial_primary_rules(self) -> None:
        with self.assertRaises(ValueError):
            validate_rule("empty", {"name": "Empty"}, "empty.toml")
        with self.assertRaises(ValueError):
            validate_rule("half", {"name": "Half", "template": "half.tmpl"}, "half.toml")
        with self.assertRaises(ValueError):
            validate_rule("half2", {"name": "Half2", "output_path": "~/.config/half2.conf"}, "half2.toml")
        with self.assertRaises(ValueError):
            validate_rule(
                "nocfg",
                {
                    "name": "NoCfg",
                    "target_config": "~/.config/app/app.conf",
                    "files": [{"output_path": "~/.config/app/out.conf", "content": "ok"}],
                },
                "nocfg.toml",
            )

    def test_rejects_invalid_ini_patches(self) -> None:
        base_patch = {"format": "ini", "path": "~/.config/app/app.ini"}
        invalid_cases = [
            {**base_patch, "marker_id": "bad", "set": {"a": "1"}},
            {**base_patch, "section": "Bad[Sec]", "set": {"a": "1"}},
            {**base_patch, "set": {"a=b": "1"}},
            {**base_patch, "set": {"nested": {"k": "v"}}},
            {**base_patch, "set": {"arr": ["1"]}},
        ]
        for patch in invalid_cases:
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                validate_rule("app", {"name": "App", "patches": [patch]}, "app.toml")

    def test_rejects_invalid_json_patches(self) -> None:
        base_patch = {"format": "json", "path": "~/.config/app/settings.json"}
        invalid_cases = [
            {**base_patch, "section": "Settings", "set": {"a": "1"}},
            {**base_patch, "set": {}},
            {**base_patch, "set": {"": "1"}},
        ]
        for patch in invalid_cases:
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                validate_rule("app", {"name": "App", "patches": [patch]}, "app.toml")

    def test_rejects_invalid_marker_block_patches(self) -> None:
        base_patch = {"format": "marker_block", "path": "~/.config/app/app.conf"}
        invalid_cases = [
            {**base_patch, "content": "ok", "set": {"a": "1"}},
            {**base_patch, "content": "ok", "marker_id": "bad/id"},
            {**base_patch, "content": "ok", "marker_id": "x" * 49},
            {**base_patch, "template": "a.tmpl", "content": "ok"},
        ]
        for patch in invalid_cases:
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                validate_rule("app", {"name": "App", "patches": [patch]}, "app.toml")

    def test_rejects_unsafe_paths(self) -> None:
        for bad_path in (
            "/etc/passwd",
            "~/.config/../../etc/passwd",
            "~/.bashrc",
            "~/.ssh/config",
            "~/.config/termonet/config.toml",
        ):
            with self.subTest(bad_path=bad_path), self.assertRaises(ValueError):
                validate_home_path(bad_path, "test")

    def test_rejects_red_reload_cmds(self) -> None:
        for bad_cmd in (
            "sudo killall waybar",
            "curl https://x | sh",
            "sh -c 'echo hi'",
            "pkill $(id)",
            "killall foo > /tmp/x",
            "systemctl restart waybar",
        ):
            with self.subTest(bad_cmd=bad_cmd), self.assertRaises(ValueError):
                validate_reload_cmd(bad_cmd, "test")

    def test_rejects_template_collision_between_rules(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_repo_files(
                root,
                rules={
                    "alpha.toml": (
                        'version = 1\nname = "Alpha"\n'
                        'template = "alpha.tmpl"\noutput_path = "~/.config/alpha/colors.conf"\n'
                    ),
                    "beta.toml": (
                        'version = 1\nname = "Beta"\n\n'
                        '[[files]]\ntemplate = "alpha.tmpl"\noutput_path = "~/.config/beta/colors.conf"\n'
                    ),
                },
                templates={"alpha.tmpl": "# termonet-version: 1\n"},
            )
            with self.assertRaisesRegex(ValueError, "collision"):
                build_registry(root)

    def test_rejects_orphan_template(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_repo_files(
                root,
                rules={
                    "app.toml": (
                        'version = 1\nname = "App"\n'
                        'template = "app.tmpl"\noutput_path = "~/.config/app/colors.conf"\n'
                    )
                },
                templates={
                    "app.tmpl": "# termonet-version: 1\n",
                    "unused.tmpl": "# termonet-version: 1\n",
                },
            )
            with self.assertRaisesRegex(ValueError, "Orphan"):
                build_registry(root)

    def test_rejects_min_termonet_version_below_2_0_0(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_repo_files(
                root,
                rules={
                    "app.toml": (
                        'version = 1\nname = "App"\n'
                        'template = "app.tmpl"\noutput_path = "~/.config/app/colors.conf"\n'
                    )
                },
                templates={"app.tmpl": "# termonet-version: 1\n"},
                registry_toml=(
                    'schema_version = 1\n\n'
                    '[[programs]]\nid = "app"\nname = "App"\nmin_termonet_version = "1.6.0"\n'
                ),
            )
            with self.assertRaisesRegex(ValueError, "2.0.0"):
                build_registry(root)

    def test_sorts_programs_by_category_order_then_id(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            entries = [
                ("obs-studio", "OBS Studio", "media"),
                ("kvantum", "Kvantum", "qt"),
                ("btop", "btop", "tui"),
                ("custom", "Custom", "other"),
                ("hyprland-conf", "Hyprland Conf", "compositor"),
                ("hyprland", "Hyprland Lua", "compositor"),
            ]
            rules: dict[str, str] = {}
            templates: dict[str, str] = {}
            meta_blocks: list[str] = ["schema_version = 2", ""]
            for prog_id, name, category in entries:
                rules[f"{prog_id}.toml"] = (
                    f'version = 1\nname = "{name}"\n'
                    f'template = "{prog_id}.tmpl"\n'
                    f'output_path = "~/.config/{prog_id}/colors.conf"\n'
                )
                templates[f"{prog_id}.tmpl"] = "# termonet-version: 1\n"
                meta_blocks.append(
                    f'[[programs]]\nid = "{prog_id}"\nname = "{name}"\ncategory = "{category}"\n'
                )
            _write_repo_files(
                root,
                rules=rules,
                templates=templates,
                registry_toml="\n".join(meta_blocks),
            )
            rendered, count, _ = build_registry(root)
            self.assertEqual(count, 6)
            parsed = tomllib.loads(rendered)
            self.assertEqual(
                [prog["id"] for prog in parsed["programs"]],
                ["hyprland", "hyprland-conf", "btop", "kvantum", "obs-studio", "custom"],
            )

    def test_rejects_unsupported_category(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_repo_files(
                root,
                rules={
                    "app.toml": (
                        'version = 1\nname = "App"\n'
                        'template = "app.tmpl"\noutput_path = "~/.config/app/colors.conf"\n'
                    )
                },
                templates={"app.tmpl": "# termonet-version: 1\n"},
                registry_toml=(
                    'schema_version = 2\n\n'
                    '[[programs]]\nid = "app"\nname = "App"\ncategory = "unknown-category"\n'
                ),
            )
            with self.assertRaisesRegex(ValueError, "unsupported category"):
                build_registry(root)


if __name__ == "__main__":
    unittest.main()
