# SADOVOD-005 · Технический SEO-аудит

Проверка 5 декабря 2026 года. Перед изменениями локальный и удалённый `main` совпадали с `d55e5723a9d7ed2089d59f185621cd08ef1b1c86`, опубликованный HTML совпадал с локальным.

| Область | Наблюдение и решение |
|---|---|
| HTTP и канонизация | Главная и её технический вариант `index.html` отвечают 200 и указывают на один canonical с завершающим слешем. HTTP → HTTPS отвечает 301. Несуществующий вложенный URL отвечает 404, собственная страница ошибки содержит `noindex`. |
| Индексация главной | Заголовок X-Robots-Tag и запрещающий meta robots отсутствуют. Отдельная директива `index,follow` для главной не нужна. CSS и JS доступны. |
| Snippet и Open Graph | Title уже содержит название, тематику и город. Описание уточнено реальными категориями и адресом. HTML, OG и JSON-LD используют единое описание. Добавлены og:site_name и og:image:alt. OG URL и изображение абсолютные, без localhost. |
| Структура и доступность | `lang="ru"`, один H1, разделы H2 и категории H3. У содержательных изображений есть alt, у декоративных — пустой alt. Основной контент доступен без JavaScript. |
| Schema.org | `Store` и `PostalAddress`, добавлены `description`, абсолютный `logo` и стабильный `@id`. `sameAs` содержит две существующие карточки магазина. Часы видны в HTML. Дни работы и телефон ожидают подтверждения. |
| Sitemap | Sitemap проекта отвечает 200, содержит только абсолютный канонический URL. `lastmod` отсутствует. Корневой `/sitemap.xml` отвечает 404. Две существующие карты объявлены непосредственно в корневом robots. |
| Robots | Корневой robots отвечает 200 и разрешает обход всем роботам. Файл внутри проекта также доступен, правила обхода задаёт файл в корне хоста. Корневой robots объявляет массажный и ремонтный sitemap, карты «Садовода» в нём пока нет. |

Правила корневого файла и каноникализации описаны в документации поисковиков. [Google robots.txt](https://developers.google.com/search/docs/crawling-indexing/robots/robots_txt) · [Google canonical](https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls) · [Яндекс Sitemap](https://yandex.ru/support/webmaster/ru/indexing-options/sitemap)

## Предлагаемый diff для корневого репозитория

Добавление строки ускорит автоматическое обнаружение sitemap, если он ещё не отправлен из подтверждённого кабинета. Для обхода страницы поправка не требуется. Diff сверён с публичным файлом и содержимым `main` корневого репозитория. Применяется только по отдельному разрешению.

```diff
--- a/robots.txt
+++ b/robots.txt
@@ -4,2 +4,3 @@
 Sitemap: https://makhailya.github.io/massage_site/sitemap.xml
 Sitemap: https://makhailya.github.io/repair_site/sitemap.xml
+Sitemap: https://makhailya.github.io/sadovod-site/sitemap.xml
```
