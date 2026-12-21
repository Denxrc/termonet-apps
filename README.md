<div align="center">

```text
▀█▀ █▀▀▀ █▀▀█ █▀▄▀█ █▀▀█ █▄ █ █▀▀▀ ▀█▀    █▀▀█ █▀▀█ █▀▀█ █▀▀▀
 █  █▀▀  █▄▄▀ █ █ █ █  █ █ ▀█ █▀▀   █     █▄▄█ █  █ █  █ ▀▀▀█
 █  █▄▄▄ █  █ █   █ █▄▄█ █  █ █▄▄▄  █     █  █ █▀▀▀ █▀▀▀ ▀▀▀▀
```

**Official Application Rules and Material You Templates Registry for [Termonet](https://github.com/Denxrc/termonet)**

[![Validate](https://img.shields.io/github/actions/workflow/status/Denxrc/termonet-apps/validate.yml?branch=main&label=Validate&logo=githubactions&logoColor=white)](https://github.com/Denxrc/termonet-apps/actions/workflows/validate.yml)
[![Termonet](https://img.shields.io/badge/termonet-v2.0.0%2B-blue?logo=rust&logoColor=white)](https://github.com/Denxrc/termonet)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

[English](README.md) · [Русский](README.ru.md) · [Main Termonet Repo](https://github.com/Denxrc/termonet)

</div>

---

## ▸ Overview

**termonet-apps** is the official decoupled package repository for **Termonet** (`v2.0.0+`, **Registry v2** / `schema_version = 2`). Instead of hardcoding application configs inside the Rust binary, Termonet fetches lightweight catalog metadata from `registry.toml` and downloads only the `.toml` rule and `.tmpl` MiniJinja template assets you choose (including multi-file `[[files]]`, `extra_templates`, and non-destructive `[[patches]]`).

---

## ▸ Supported Applications

### Wayland Desktop

| ID | Program | Category | Output Path | Target Config |
| :--- | :--- | :--- | :--- | :--- |
| `hyprland` | Hyprland Lua | `compositor` | `~/.config/hypr/colors.lua` | `~/.config/hypr/hyprland.lua` |
| `hyprland-conf` | Hyprland Conf | `compositor` | `~/.config/hypr/colors-termonet.conf` | `~/.config/hypr/hyprland.conf` |
| `niri` | Niri | `compositor` | `~/.config/niri/colors.kdl` | `~/.config/niri/config.kdl` |
| `waybar` | Waybar | `bar` | `~/.config/waybar/colors.css` | `~/.config/waybar/style.css` |
| `rofi` | Rofi | `launcher` | `~/.config/rofi/colors.rasi` | `~/.config/rofi/config.rasi` |
| `mako` | Mako | `notification` | `~/.config/mako/colors-termonet` | `~/.config/mako/config` |

### Terminals & TUI

| ID | Program | Category | Output Path | Target Config |
| :--- | :--- | :--- | :--- | :--- |
| `kitty` | Kitty | `terminal` | `~/.config/kitty/colors-termonet.conf` | `~/.config/kitty/kitty.conf` |
| `btop` | btop | `tui` | `~/.config/btop/themes/termonet.theme` | `~/.config/btop/btop.conf` |
| `yazi` | Yazi | `tui` | `~/.config/yazi/flavors/termonet.yazi/flavor.toml` | `—` |

### Editors

| ID | Program | Category | Output Path | Target Config |
| :--- | :--- | :--- | :--- | :--- |
| `micro` | Micro | `editor` | `~/.config/micro/colorschemes/termonet.micro` | `—` |
| `vscode` | VS Code | `editor` | `—` | `~/.config/Code/User/settings.json` |
| `vscodium` | VSCodium | `editor` | `—` | `~/.config/VSCodium/User/settings.json` |

### GTK

| ID | Program | Category | Output Path | Target Config |
| :--- | :--- | :--- | :--- | :--- |
| `gtk-3` | GTK 3 | `gtk` | `~/.config/gtk-3.0/colors.css` | `~/.config/gtk-3.0/gtk.css`, `settings.ini` |
| `gtk-4` | GTK 4 | `gtk` | `~/.config/gtk-4.0/colors.css` | `~/.config/gtk-4.0/gtk.css`, `settings.ini` |

### Qt & KDE

| ID | Program | Category | Output Path | Target Config |
| :--- | :--- | :--- | :--- | :--- |
| `kde-colors` | KDE Colors | `qt` | `~/.local/share/color-schemes/Termonet.colors` | `~/.config/kdeglobals` |
| `kvantum` | Kvantum | `qt` | `~/.config/Kvantum/termonet/termonet.kvconfig`, `termonet.svg` | `~/.config/Kvantum/kvantum.kvconfig` |
| `qt6ct` | Qt6ct | `qt` | `~/.config/qt6ct/colors/termonet.conf` | `—` |

### Media

| ID | Program | Category | Output Path | Target Config |
| :--- | :--- | :--- | :--- | :--- |
| `obs-studio` | OBS Studio | `media` | `~/.config/obs-studio/themes/termonet.ovt` | `—` |

### Utilities & Apps

| ID | Program | Category | Output Path | Target Config |
| :--- | :--- | :--- | :--- | :--- |
| `wayloop` | Wayloop | `other` | `~/.config/wayloop/colors.toml` | `—` |

> [!NOTE]
> **GTK 3 & GTK 4 (`gtk-3`, `gtk-4`):** In Termonet `v2.0.0+`, both rules automatically create and non-destructively patch `~/.config/gtk-3.0/settings.ini` (`gtk-theme-name` and `gtk-application-prefer-dark-theme`) and `~/.config/gtk-4.0/settings.ini` (`gtk-application-prefer-dark-theme`) whenever you apply or toggle dark/light themes, preserving your existing fonts, icons, and comments. For GTK 3 to read Material You CSS variables (`@window_bg_color`, `@accent_bg_color`, etc.), the `adw-gtk3` theme package still needs to be installed on your system (under GNOME sessions, `gsettings` may override `settings.ini`).
>
> **One-time activation for standalone themes (`micro`, `yazi`, `obs-studio`, `qt6ct`):**
> - **Micro:** press `Ctrl+E` and run `set colorscheme termonet` (or add `"colorscheme": "termonet"` to `~/.config/micro/settings.json`).
> - **Yazi:** add `[flavor]` to `~/.config/yazi/theme.toml` (`dark = "termonet"` and `light = "termonet"`).
> - **OBS Studio:** select Theme `Yami` and Style `Termonet` once in **Settings → Appearance** (OBS 30.2+); restart OBS to see updated colors.
> - **Qt6ct:** ensure `QT_QPA_PLATFORMTHEME=qt6ct` is set, open `qt6ct` → **Appearance → Palette: Custom → Color scheme: `termonet`**.
> - **Kvantum:** install `x11-themes/kvantum` and select `Style: kvantum` once in `qt6ct` (or set `QT_STYLE_OVERRIDE=kvantum`); Termonet automatically activates the `termonet` theme in `~/.config/Kvantum/kvantum.kvconfig`.
> - **Qt Quick / Kirigami (`kde-colors`):** apps built on KDE Frameworks (`EasyEffects 8.x`, `KDE Connect`, `Dolphin`, `Kate`) read `~/.config/kdeglobals` and are themed automatically when `kde-colors` is enabled (in **EasyEffects 8.x**, also select **Style → Color scheme → `Termonet`** once).

---

## ▸ Usage in Termonet

Termonet automatically creates `~/.config/termonet/repos/official.toml` pointing to this repository:

```bash
termonet --list-rules             # Browse installed and available apps
termonet --install kitty          # Download and enable Kitty rule + template
termonet --update-rules           # Update installed rules (skips local edits)
termonet --remove-rule kitty      # Uninstall tracked files for Kitty
```

### Connecting a Custom Repository

Create a new `.toml` file inside `~/.config/termonet/repos/` (for example `my-rice.toml`):

```toml
name = "my-rice"
url = "https://raw.githubusercontent.com/<user>/<repo>/main"
priority = 100
enabled = true
```

Higher `priority` values take precedence over `official` (`priority = 0`) when discovering new apps with matching IDs.

---

## ▸ Repository Structure

```text
termonet-apps/
├── registry.toml                 # Master Registry v2 index (schema_version = 2) fetched by Termonet
├── rules/
│   └── <id>.toml                 # ProgramRule v2 TOML definitions (primary target, [[files]], [[patches]])
├── templates/
│   └── <id>*.tmpl                # MiniJinja color templates (primary and extra_templates)
├── scripts/
│   ├── generate_registry.py      # Registry v2 SHA-256, extra_templates & MiniJinja indexer
│   └── rule_validator.py         # Rule v2 schema, path-safety & reload hook validator
├── tests/
│   └── test_generate_registry.py # Unit tests for Registry v2 generation & validation
└── .github/workflows/
    └── validate.yml              # CI tests, MiniJinja check & auto-updates registry.toml on push
```

---

## ▸ Contributing a New Program

To add support for a new application `<id>` (must match `^[a-z0-9][a-z0-9_-]*$`):

1. **Create the rule file `rules/<id>.toml`:**
   You can define a standard primary `template` + `output_path` (where `template` MUST match `"<id>.tmpl"`), omit top-level `template`/`output_path` for pure `[[files]]` / `[[patches]]` rules, or combine both:
   ```toml
   version = 1
   name = "Foot"
   template = "foot.tmpl"         # MUST match "<id>.tmpl" when primary target is used
   output_path = "~/.config/foot/colors-termonet.ini"
   target_config = "~/.config/foot/foot.ini"      # optional
   import_line = "include=~/.config/foot/colors-termonet.ini" # optional
   import_position = "bottom"     # "top" | "bottom" (optional, default: "top")
   comment_style = "hash"         # "hash" | "blockcss" | "slash" | "doubledash" (optional)
   reload_cmd = ""                # optional shell reload command (Red-tier commands blocked)

   # Optional multi-file targets ([[files]]): external template (`extra_templates`) or inline `content`
   # [[files]]
   # template = "foot-extra.tmpl" # or content = "..."
   # output_path = "~/.config/foot/extra.ini"
   # write_mode = "overwrite"     # "overwrite" | "create_if_missing"
   # when = "always"              # "always" | "dark" | "light"

   # Optional structured patches ([[patches]]): format = "ini" | "json" | "marker_block"
   # [[patches]]
   # format = "ini"
   # path = "~/.config/foot/foot.ini"
   # section = "main"
   # create_if_missing = false
   # [patches.set]
   # key = "{% if is_dark %}dark-val{% else %}light-val{% endif %}"
   ```

2. **Create MiniJinja template(s) `templates/<id>.tmpl` (and any `extra_templates` referenced in `[[files]]`/`[[patches]]`):**
   Include `# termonet-version: 1` (or matching comment style) in the first 10 lines:
   ```ini
   # termonet-version: 1
   [colors]
   background = {{ terminal.background.strip }}
   foreground = {{ terminal.foreground.strip }}
   regular0 = {{ terminal.color0.strip }}
   ...
   bright7 = {{ terminal.color15.strip }}
   ```

   <details>
   <summary>Available Template Variables & Filters</summary>

   - **Active scheme (`active.*` / `theme.*`)** and explicit **`dark.*` / `light.*`**:
     `primary`, `on_primary`, `primary_container`, `on_primary_container`, `secondary`, `on_secondary`, `secondary_container`, `on_secondary_container`, `tertiary`, `on_tertiary`, `error`, `on_error`, `surface`, `on_surface`, `surface_variant`, `on_surface_variant`, `background`, `on_background`, `outline`.
   - **Terminal ANSI (`terminal.*`, `terminal_dark.*`, `terminal_light.*`)**:
     `color0`..`color15`, `background`, `foreground`, `cursor`.
   - **Theme mode context**: `is_dark` (`true` / `false`) and `mode` (`"dark"` | `"light"`).
   - **Root field**: `seed_color`.
   - **Color properties & filters**:
     `.hex` (`#adc6ff`), `.strip` (`adc6ff`), `.rgb` (`173, 198, 255`), `.r`/`.g`/`.b`, `| hex`, `| strip`, `| stripped`, `| rgb`, `| hypr_rgb`, `| hypr_rgba("ee")`.

   </details>

3. **Commit & push (or open a Pull Request) — no manual hash step required!**
   - **On Pull Requests:** GitHub Actions runs `unittest`, validates `rules/*.toml` (Registry v2 schema, path safety, reload hooks), checks MiniJinja syntax across `templates/*.tmpl` and inline rule expressions (`--check-jinja --validate-only`), and does not require updating `registry.toml` manually.
   - **On push / merge to `main`:** GitHub Actions runs unit tests, validates MiniJinja syntax (`--check-jinja`), recomputes `rule_sha256` / `template_sha256` / `extra_templates` and versions in `registry.toml`, and commits `registry.toml` back with `[skip ci]`.
   - **Local / Metadata Updates:** If you want to customize `category`, `description`, `description_ru`, or `min_termonet_version` (`>= 2.0.0`) in `registry.toml`, edit those fields directly in `registry.toml` (existing metadata is preserved on future runs), and verify locally:
     ```bash
     python3 -m unittest discover -s tests -v         # Run validator & generator unit tests
     python3 scripts/generate_registry.py             # Update registry.toml locally
     python3 scripts/generate_registry.py --check     # Verify registry.toml is up to date
     ```

   > **Note for Custom Forks:** If you fork this repository to host your own registry, make sure **Settings → Actions → General → Workflow permissions** is set to **Read and write permissions** so CI can auto-commit `registry.toml`.

---

<div align="center">

<sub>MIT License · Part of the <a href="https://github.com/Denxrc/termonet">Termonet</a> ecosystem · <a href="README.ru.md">Русская версия</a></sub>

</div>
