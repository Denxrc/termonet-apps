<div align="center">

```text
▀█▀ █▀▀▀ █▀▀█ █▀▄▀█ █▀▀█ █▄ █ █▀▀▀ ▀█▀    █▀▀█ █▀▀█ █▀▀█ █▀▀▀
 █  █▀▀  █▄▄▀ █ █ █ █  █ █ ▀█ █▀▀   █     █▄▄█ █  █ █  █ ▀▀▀█
 █  █▄▄▄ █  █ █   █ █▄▄█ █  █ █▄▄▄  █     █  █ █▀▀▀ █▀▀▀ ▀▀▀▀
```

**Официальный репозиторий правил и шаблонов Material You для [Termonet](https://github.com/Denxrc/termonet)**

[![Validate](https://img.shields.io/github/actions/workflow/status/Denxrc/termonet-apps/validate.yml?branch=main&label=Validate&logo=githubactions&logoColor=white)](https://github.com/Denxrc/termonet-apps/actions/workflows/validate.yml)
[![Termonet](https://img.shields.io/badge/termonet-v1.6.0%2B-blue?logo=rust&logoColor=white)](https://github.com/Denxrc/termonet)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

[English](README.md) · [Русский](README.ru.md) · [Основной репозиторий Termonet](https://github.com/Denxrc/termonet)

</div>

---

## ▸ Обзор

**termonet-apps** — официальный отдельный репозиторий шаблонов для **Termonet** (`v1.6.0+`). Вместо вшивания конфигов внутрь бинарника Termonet загружает лёгкий каталог `registry.toml` и скачивает только те пары `.toml` правил и `.tmpl` шаблонов MiniJinja, которые выбрал пользователь.

---

## ▸ Поддерживаемые программы

| ID | Программа | Категория | Файл палитры | Целевой конфиг |
| :--- | :--- | :--- | :--- | :--- |
| `hyprland` | Hyprland | `compositor` | `~/.config/hypr/colors.lua` | `~/.config/hypr/hyprland.lua` |
| `kitty` | Kitty | `terminal` | `~/.config/kitty/colors-termonet.conf` | `~/.config/kitty/kitty.conf` |
| `rofi` | Rofi | `launcher` | `~/.config/rofi/colors.rasi` | `~/.config/rofi/config.rasi` |
| `waybar` | Waybar | `bar` | `~/.config/waybar/colors.css` | `~/.config/waybar/style.css` |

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
├── registry.toml                 # Главный индекс, который скачивает Termonet
├── rules/
│   └── <id>.toml                 # Описания правил ProgramRule (TOML)
├── templates/
│   └── <id>.tmpl                 # Шаблоны цветов MiniJinja
├── scripts/
│   └── generate_registry.py      # Компактный индексатор версий и SHA-256 (запускается CI)
└── .github/workflows/
    └── validate.yml              # CI-проверка и автообновление registry.toml при пуше в main
```

---

## ▸ Как добавить новую программу

Чтобы добавить поддержку новой программы `<id>` (допустимы символы `^[a-z0-9][a-z0-9_-]*$`):

1. **Создайте файл правила `rules/<id>.toml`:**
   ```toml
   version = 1
   name = "Foot"
   template = "foot.tmpl"         # ОБЯЗАТЕЛЬНО должен совпадать с "<id>.tmpl"
   output_path = "~/.config/foot/colors-termonet.ini"
   target_config = "~/.config/foot/foot.ini"      # опционально
   import_line = "include=~/.config/foot/colors-termonet.ini" # опционально
   import_position = "bottom"     # "top" | "bottom" (по умолчанию "top")
   comment_style = "hash"         # "hash" | "blockcss" | "slash" | "doubledash" (опционально)
   reload_cmd = ""                # опциональная команда перезагрузки
   ```

2. **Создайте шаблон MiniJinja `templates/<id>.tmpl`:**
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
   - **Базовый цвет**: `seed_color`.
   - **Свойства цвета и фильтры**:
     `.hex` (`#adc6ff`), `.strip` (`adc6ff`), `.rgb` (`173, 198, 255`), `.r`/`.g`/`.b`, `| hex`, `| strip`, `| stripped`, `| rgb`, `| hypr_rgb`, `| hypr_rgba("ee")`.

   </details>

3. **Сделайте push (или откройте Pull Request) — вручную считать хэши не нужно!**
   - **В Pull Request:** GitHub Actions автоматически проверяет `rules/*.toml` и синтаксис MiniJinja в `templates/*.tmpl` (`--validate-only`), не требуя ручного обновления `registry.toml`.
   - **При push / merge в `main`:** GitHub Actions сам запускает `scripts/generate_registry.py`, пересчитывает `rule_sha256` / `template_sha256` и версии, а затем коммитит обновлённый `registry.toml` с `[skip ci]`.
   - **Локально / правка метаданных:** чтобы задать `category`, `description`, `description_ru` или `min_termonet_version`, отредактируйте эти поля в `registry.toml` (при последующих запусках они сохранятся), либо запустите скрипт вручную:
     ```bash
     python3 scripts/generate_registry.py          # Обновить registry.toml локально
     python3 scripts/generate_registry.py --check  # Проверить актуальность индекса
     ```

   > **Подсказка для форков и своих репозиториев:** если вы форкнете этот репозиторий под свой набор конфигов, включите **Settings → Actions → General → Workflow permissions → Read and write permissions**, чтобы GitHub Actions мог автоматически коммитить `registry.toml`.

---

<div align="center">

<sub>Лицензия MIT · Часть экосистемы <a href="https://github.com/Denxrc/termonet">Termonet</a> · <a href="README.md">English version</a></sub>

</div>
