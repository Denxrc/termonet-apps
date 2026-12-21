<div align="center">

```text
▀█▀ █▀▀▀ █▀▀█ █▀▄▀█ █▀▀█ █▄ █ █▀▀▀ ▀█▀    █▀▀█ █▀▀█ █▀▀█ █▀▀▀
 █  █▀▀  █▄▄▀ █ █ █ █  █ █ ▀█ █▀▀   █     █▄▄█ █  █ █  █ ▀▀▀█
 █  █▄▄▄ █  █ █   █ █▄▄█ █  █ █▄▄▄  █     █  █ █▀▀▀ █▀▀▀ ▀▀▀▀
```

**Официальный репозиторий правил и шаблонов Material You для [Termonet](https://github.com/Denxrc/termonet)**

[![Validate](https://img.shields.io/github/actions/workflow/status/Denxrc/termonet-apps/validate.yml?branch=main&label=Validate&logo=githubactions&logoColor=white)](https://github.com/Denxrc/termonet-apps/actions/workflows/validate.yml)
[![Termonet](https://img.shields.io/badge/termonet-v2.0.0%2B-blue?logo=rust&logoColor=white)](https://github.com/Denxrc/termonet)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

[English](README.md) · [Русский](README.ru.md) · [Основной репозиторий Termonet](https://github.com/Denxrc/termonet)

</div>

---

## ▸ Обзор

**termonet-apps** — официальный отдельный репозиторий шаблонов для **Termonet** (`v2.0.0+`, **Registry v2** / `schema_version = 2`). Вместо вшивания конфигов внутрь бинарника Termonet загружает лёгкий каталог `registry.toml` и скачивает только выбранные пользователем `.toml` правила и `.tmpl` шаблоны MiniJinja (включая мультифайловые `[[files]]`, `extra_templates` и недеструктивные `[[patches]]`).

---

## ▸ Поддерживаемые программы

### Wayland-окружение

| ID | Программа | Категория | Файл палитры | Целевой конфиг |
| :--- | :--- | :--- | :--- | :--- |
| `hyprland` | Hyprland Lua | `compositor` | `~/.config/hypr/colors.lua` | `~/.config/hypr/hyprland.lua` |
| `hyprland-conf` | Hyprland Conf | `compositor` | `~/.config/hypr/colors-termonet.conf` | `~/.config/hypr/hyprland.conf` |
| `niri` | Niri | `compositor` | `~/.config/niri/colors.kdl` | `~/.config/niri/config.kdl` |
| `waybar` | Waybar | `bar` | `~/.config/waybar/colors.css` | `~/.config/waybar/style.css` |
| `rofi` | Rofi | `launcher` | `~/.config/rofi/colors.rasi` | `~/.config/rofi/config.rasi` |
| `mako` | Mako | `notification` | `~/.config/mako/colors-termonet` | `~/.config/mako/config` |

### Терминалы и TUI

| ID | Программа | Категория | Файл палитры | Целевой конфиг |
| :--- | :--- | :--- | :--- | :--- |
| `kitty` | Kitty | `terminal` | `~/.config/kitty/colors-termonet.conf` | `~/.config/kitty/kitty.conf` |
| `btop` | btop | `tui` | `~/.config/btop/themes/termonet.theme` | `~/.config/btop/btop.conf` |
| `yazi` | Yazi | `tui` | `~/.config/yazi/flavors/termonet.yazi/flavor.toml` | `—` |

### Редакторы

| ID | Программа | Категория | Файл палитры | Целевой конфиг |
| :--- | :--- | :--- | :--- | :--- |
| `micro` | Micro | `editor` | `~/.config/micro/colorschemes/termonet.micro` | `—` |
| `vscode` | VS Code | `editor` | `—` | `~/.config/Code/User/settings.json` |
| `vscodium` | VSCodium | `editor` | `—` | `~/.config/VSCodium/User/settings.json` |

### GTK

| ID | Программа | Категория | Файл палитры | Целевой конфиг |
| :--- | :--- | :--- | :--- | :--- |
| `gtk-3` | GTK 3 | `gtk` | `~/.config/gtk-3.0/colors.css` | `~/.config/gtk-3.0/gtk.css`, `settings.ini` |
| `gtk-4` | GTK 4 | `gtk` | `~/.config/gtk-4.0/colors.css` | `~/.config/gtk-4.0/gtk.css`, `settings.ini` |

### Qt и KDE

| ID | Программа | Категория | Файл палитры | Целевой конфиг |
| :--- | :--- | :--- | :--- | :--- |
| `kde-colors` | KDE Colors | `qt` | `~/.local/share/color-schemes/Termonet.colors` | `~/.config/kdeglobals` |
| `kvantum` | Kvantum | `qt` | `~/.config/Kvantum/termonet/termonet.kvconfig`, `termonet.svg` | `~/.config/Kvantum/kvantum.kvconfig` |
| `qt6ct` | Qt6ct | `qt` | `~/.config/qt6ct/colors/termonet.conf` | `—` |

### Медиа

| ID | Программа | Категория | Файл палитры | Целевой конфиг |
| :--- | :--- | :--- | :--- | :--- |
| `obs-studio` | OBS Studio | `media` | `~/.config/obs-studio/themes/termonet.ovt` | `—` |

### Утилиты и приложения

| ID | Программа | Категория | Файл палитры | Целевой конфиг |
| :--- | :--- | :--- | :--- | :--- |
| `wayloop` | Wayloop | `other` | `~/.config/wayloop/colors.toml` | `—` |

> [!NOTE]
> **GTK 3 и GTK 4 (`gtk-3`, `gtk-4`):** В Termonet `v2.0.0+` оба правила автоматически создают и недеструктивно патчат `~/.config/gtk-3.0/settings.ini` (`gtk-theme-name` и `gtk-application-prefer-dark-theme`) и `~/.config/gtk-4.0/settings.ini` (`gtk-application-prefer-dark-theme`) при применении и переключении тёмной/светлой темы, сохраняя ваши шрифты, иконки и комментарии. Чтобы GTK 3 подхватывал CSS-переменные Material You (`@window_bg_color`, `@accent_bg_color` и др.), в системе по-прежнему должен быть установлен пакет темы `adw-gtk3` (в сессиях GNOME `gsettings` может перекрывать `settings.ini`).
>
> **Одноразовое включение для тем без правки конфига (`micro`, `yazi`, `obs-studio`, `qt6ct`):**
> - **Micro:** нажмите `Ctrl+E` и введите `set colorscheme termonet` (или добавьте `"colorscheme": "termonet"` в `~/.config/micro/settings.json`).
> - **Yazi:** добавьте секцию `[flavor]` в `~/.config/yazi/theme.toml` (`dark = "termonet"` и `light = "termonet"`).
> - **OBS Studio:** выберите тему `Yami` и стиль `Termonet` один раз в **Настройки → Внешний вид** (OBS 30.2+); для подхвата обновлённых цветов нужен перезапуск OBS.
> - **Qt6ct:** убедитесь, что задана переменная `QT_QPA_PLATFORMTHEME=qt6ct`, и выберите в `qt6ct` **Внешний вид → Палитра: Своя → Цветовая схема: `termonet`**.
> - **Kvantum:** установите `x11-themes/kvantum` и один раз выберите `Стиль: kvantum` в `qt6ct` (или задайте `QT_STYLE_OVERRIDE=kvantum`); саму тему `termonet` Termonet выбирает автоматически в `~/.config/Kvantum/kvantum.kvconfig`.
> - **Qt Quick / Kirigami (`kde-colors`):** приложения на базе KDE Frameworks (`EasyEffects 8.x`, `KDE Connect`, `Dolphin`, `Kate`) читают палитру из `~/.config/kdeglobals` и окрашиваются автоматически при включении `kde-colors` (в **EasyEffects 8.x** также один раз выберите **Style → Color scheme → `Termonet`**).

---

## ▸ Использование в Termonet

Termonet автоматически создаёт `~/.config/termonet/repos/official.toml` со ссылкой на этот репозиторий:

```bash
termonet --list-rules             # Показать установленные и доступные программы
termonet --install kitty          # Скачать и включить правило + шаблон Kitty
termonet --update-rules           # Обновить установленные правила (не трогая локальные правки)
termonet --remove-rule kitty      # Удалить отслеживаемые файлы Kitty
```

### Подключение собственного репозитория

Создайте `.toml`-файл внутри `~/.config/termonet/repos/` (например, `my-rice.toml`):

```toml
name = "my-rice"
url = "https://raw.githubusercontent.com/<user>/<repo>/main"
priority = 100
enabled = true
```

Репозитории с более высоким `priority` имеют приоритет над `official` (`priority = 0`) при совпадении `id` неустановленных программ.

---

## ▸ Структура репозитория

```text
termonet-apps/
├── registry.toml                 # Главный индекс Registry v2 (schema_version = 2) для Termonet
├── rules/
│   └── <id>.toml                 # Описания правил ProgramRule v2 (основной вывод, [[files]], [[patches]])
├── templates/
│   └── <id>*.tmpl                # Шаблоны цветов MiniJinja (основной и extra_templates)
├── scripts/
│   ├── generate_registry.py      # Индексатор Registry v2: SHA-256, extra_templates и проверка MiniJinja
│   └── rule_validator.py         # Валидатор схемы правил v2, безопасности путей и reload_cmd
├── tests/
│   └── test_generate_registry.py # Модульные тесты генератора и валидатора Registry v2
└── .github/workflows/
    └── validate.yml              # CI-тесты, проверка MiniJinja и автообновление registry.toml
```

---

## ▸ Как добавить новую программу

Чтобы добавить поддержку новой программы `<id>` (допустимы символы `^[a-z0-9][a-z0-9_-]*$`):

1. **Создайте файл правила `rules/<id>.toml`:**
   Можно задать стандартный основной `template` + `output_path` (`template` должен совпадать с `"<id>.tmpl"`), опустить их для правил только с `[[files]]` / `[[patches]]`, либо совместить оба варианта:
   ```toml
   version = 1
   name = "Foot"
   template = "foot.tmpl"         # ОБЯЗАТЕЛЬНО совпадает с "<id>.tmpl", если задан основной вывод
   output_path = "~/.config/foot/colors-termonet.ini"
   target_config = "~/.config/foot/foot.ini"      # опционально
   import_line = "include=~/.config/foot/colors-termonet.ini" # опционально
   import_position = "bottom"     # "top" | "bottom" (по умолчанию "top")
   comment_style = "hash"         # "hash" | "blockcss" | "slash" | "doubledash" (опционально)
   reload_cmd = ""                # опциональная команда перезагрузки (опасные команды блокируются)

   # Опциональные доп. файлы ([[files]]): внешний шаблон (`extra_templates`) или встроенный `content`
   # [[files]]
   # template = "foot-extra.tmpl" # или content = "..."
   # output_path = "~/.config/foot/extra.ini"
   # write_mode = "overwrite"     # "overwrite" | "create_if_missing"
   # when = "always"              # "always" | "dark" | "light"

   # Опциональные структурные патчи ([[patches]]): format = "ini" | "json" | "marker_block"
   # [[patches]]
   # format = "ini"
   # path = "~/.config/foot/foot.ini"
   # section = "main"
   # create_if_missing = false
   # [patches.set]
   # key = "{% if is_dark %}dark-val{% else %}light-val{% endif %}"
   ```

2. **Создайте шаблон(ы) MiniJinja `templates/<id>.tmpl` (и дополнительные `extra_templates` из `[[files]]`/`[[patches]]`):**
   В первых 10 строках укажите `termonet-version: 1` в стиле комментариев языка:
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
   <summary>Доступные переменные и фильтры шаблонизатора</summary>

   - **Активная схема (`active.*` / `theme.*`)** и явные **`dark.*` / `light.*`**:
     `primary`, `on_primary`, `primary_container`, `on_primary_container`, `secondary`, `on_secondary`, `secondary_container`, `on_secondary_container`, `tertiary`, `on_tertiary`, `error`, `on_error`, `surface`, `on_surface`, `surface_variant`, `on_surface_variant`, `background`, `on_background`, `outline`.
   - **Терминальные ANSI (`terminal.*`, `terminal_dark.*`, `terminal_light.*`)**:
     `color0`..`color15`, `background`, `foreground`, `cursor`.
   - **Контекст темы**: `is_dark` (`true` / `false`) и `mode` (`"dark"` | `"light"`).
   - **Базовый цвет**: `seed_color`.
   - **Свойства цвета и фильтры**:
     `.hex` (`#adc6ff`), `.strip` (`adc6ff`), `.rgb` (`173, 198, 255`), `.r`/`.g`/`.b`, `| hex`, `| strip`, `| stripped`, `| rgb`, `| hypr_rgb`, `| hypr_rgba("ee")`.

   </details>

3. **Сделайте push (или откройте Pull Request) — вручную считать хэши не нужно!**
   - **В Pull Request:** GitHub Actions запускает `unittest`, валидирует `rules/*.toml` (схему Registry v2, безопасность путей и `reload_cmd`), проверяет синтаксис MiniJinja в `templates/*.tmpl` и встроенных выражениях правил (`--check-jinja --validate-only`), не требуя ручного обновления `registry.toml`.
   - **При push / merge в `main`:** GitHub Actions прогоняет unit-тесты, проверяет MiniJinja (`--check-jinja`), пересчитывает `rule_sha256` / `template_sha256` / `extra_templates` и версии, а затем коммитит обновлённый `registry.toml` с `[skip ci]`.
   - **Локально / правка метаданных:** чтобы задать `category`, `description`, `description_ru` или `min_termonet_version` (`>= 2.0.0`), отредактируйте эти поля в `registry.toml` (при последующих запусках они сохранятся) и проверьте изменения:
     ```bash
     python3 -m unittest discover -s tests -v         # Запустить модульные тесты валидатора и генератора
     python3 scripts/generate_registry.py             # Обновить registry.toml локально
     python3 scripts/generate_registry.py --check     # Проверить актуальность индекса
     ```

   > **Подсказка для форков и своих репозиториев:** если вы форкнете этот репозиторий под свой набор конфигов, включите **Settings → Actions → General → Workflow permissions → Read and write permissions**, чтобы GitHub Actions мог автоматически коммитить `registry.toml`.

---

<div align="center">

<sub>Лицензия MIT · Часть экосистемы <a href="https://github.com/Denxrc/termonet">Termonet</a> · <a href="README.md">English version</a></sub>

</div>
