#!/bin/sh
set -eu

repo_root=$(pwd)
bundle_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)

if [ ! -f "$repo_root/README.md" ] || [ ! -d "$repo_root/app" ]; then
  echo "Ошибка: запустите установщик из корня репозитория pit-stops." >&2
  exit 1
fi

if [ -e "$repo_root/app/site" ] || [ -e "$repo_root/app/run_site.py" ]; then
  echo "Ошибка: app/site или app/run_site.py уже существует. Ничего не изменено." >&2
  exit 1
fi

mkdir -p "$repo_root/app/site"
cp "$bundle_dir/index.html" "$bundle_dir/styles.css" "$bundle_dir/app.js" "$repo_root/app/site/"
cp "$bundle_dir/run_site.py" "$repo_root/app/run_site.py"

if ! grep -q 'PITWALL_SITE_RUN' "$repo_root/README.md"; then
  cat >> "$repo_root/README.md" <<'EOF'

## Локальный сайт оптимизатора

Для запуска сайта нужен только Python 3. Запустите из корня репозитория:

```bash
python3 app/run_site.py
```

Скрипт выберет свободный локальный порт, откроет сайт в браузере и покажет адрес.
Для остановки сервера нажмите `Ctrl+C`.

<!-- PITWALL_SITE_RUN -->
EOF
fi

if [ -f "$repo_root/app/README.md" ] && ! grep -q 'PITWALL_SITE_RUN' "$repo_root/app/README.md"; then
  cat >> "$repo_root/app/README.md" <<'EOF'

## Локальный сайт

Из корня репозитория выполните `python3 app/run_site.py`. Скрипт запускает
встроенный статический сервер, открывает сайт в браузере и выбирает свободный
порт начиная с 8765. Внешние Python-пакеты не требуются. Нажмите `Ctrl+C`,
чтобы остановить сервер.

<!-- PITWALL_SITE_RUN -->
EOF
fi

echo "Сайт добавлен в app/site, запускатель — app/run_site.py."
echo "Команда запуска: python3 app/run_site.py"
