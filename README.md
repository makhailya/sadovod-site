# Садовод · Верхняя Пышма

Русскоязычная статическая витрина магазина товаров для сада, огорода и дома.


[Сайт Садовод](https://makhailya.github.io/sadovod-site/) · HTML, CSS, vanilla JavaScript и Python для генерации статических файлов.

## Локальный просмотр

В корне проекта выполните:

```sh
python3 scripts/preview.py
```

Откройте [локальную витрину](http://127.0.0.1:8765/). Готовая страница работает на обычном HTTP-хостинге без сборки и серверной логики. Python нужен для локального просмотра и обновления HTML из JSON.

## Структура

- `index.html`, `404.html`, `robots.txt`, `.nojekyll` — готовые файлы сайта.
- `assets/` — стили, JavaScript, локальные WOFF2, логотипы SVG и иллюстрации WebP.
- `data/` — магазин, категории, сезонные материалы и список фотографий.
- `scripts/` — шаблоны и локальный генератор статических страниц.
- `tests/` — браузерная проверка Playwright.
- `docs/` — план, анализ референса, публикация, обновление контента, будущая интеграция и приёмка.

[Обновление контента](docs/CONTENT_UPDATE.md) · [Публикация](docs/DEPLOYMENT.md) · [Дизайн-система](DESIGN_SYSTEM.md) · [Лицензии](ASSET_LICENSES.md) · [Приёмка](docs/ACCEPTANCE_REPORT.md)

## Повтор браузерной проверки

При работающем локальном сервере установите Playwright в отдельное окружение QA. Для Chromium здесь используется установленный Chrome, для WebKit — браузер из Playwright.

```sh
python3 -m venv .qa/venv
.qa/venv/bin/python -m pip install playwright
export PLAYWRIGHT_BROWSERS_PATH="$PWD/.qa/browsers"
.qa/venv/bin/python -m playwright install webkit
mkdir -p .qa/subdir
test -e .qa/subdir/sadovod || ln -s ../.. .qa/subdir/sadovod
export CHROME_PATH='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
.qa/venv/bin/python tests/browser_smoke.py chromium
.qa/venv/bin/python tests/browser_smoke.py webkit
```

Снимки сохраняются в `.qa/screenshots/`. Эта папка исключена из Git и комплекта публикации.
