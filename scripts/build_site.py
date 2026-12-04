"""Обновляет готовый HTML из локальных данных. На хостинге запуск не нужен."""

import argparse
import json
from html import escape
from pathlib import Path
from string import Template
from urllib.parse import quote, urlsplit
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
NAV = (
    ("top", "Главная"),
    ("assortment", "Ассортимент"),
    ("about", "О магазине"),
    ("visit", "Как нас найти"),
)


def read_data(name: str):
    return json.loads((ROOT / "data" / f"{name}.json").read_text(encoding="utf-8"))


def gallery_html(photos: list[dict]) -> str:
    if not photos:
        return ""

    figures = []
    for photo in photos:
        src = escape(photo["src"])
        alt = escape(photo["alt"])
        width, height = int(photo["width"]), int(photo["height"])
        figures.append(
            f'<figure><img src="{src}" alt="{alt}" width="{width}" height="{height}" '
            f'loading="lazy" decoding="async"><figcaption>{alt}</figcaption></figure>'
        )
    return (
        '<section class="wrap gallery" aria-labelledby="gallery-title">'
        '<h2 id="gallery-title">Фотографии магазина</h2><div class="gallery-grid">'
        + "".join(figures)
        + "</div></section>"
    )


def render(site_url: str | None) -> str:
    store = read_data("store")
    seasonal = read_data("seasonal")
    address = f'{store["city"]}, {store["street"]}'
    widget = (
        "https://yandex.ru/map-widget/v1/?mode=search"
        f"&text={quote(store['name'] + ', ' + address, safe='')}"
    )
    description = (
        f'Магазин «{store["name"]}» в Верхней Пышме. '
        'Семена овощей и цветов, грунты, удобрения, садовый инвентарь и товары для полива. '
        'Улица Юбилейная, 8.'
    )
    schema = {
        "@context": "https://schema.org",
        "@type": "Store",
        "name": store["name"],
        "description": description,
        "address": {
            "@type": "PostalAddress",
            "streetAddress": store["street"],
            "addressLocality": store["city"],
            "addressRegion": store["region"],
            "addressCountry": "RU",
        },
        "sameAs": [store["yandex"], store["gis"]],
    }
    metadata = ""
    if site_url:
        schema["@id"] = site_url + "#store"
        schema["url"] = site_url
        schema["logo"] = site_url + "assets/icons/logo.svg"
        schema["image"] = site_url + "assets/images/hero/bloom.webp"
        metadata = (
            f'<link rel="canonical" href="{escape(site_url)}">\n'
            f'  <meta property="og:url" content="{escape(site_url)}">\n'
            f'  <meta property="og:image" content="{escape(schema["image"])}">\n'
            '  <meta property="og:image:alt" content="Цветущий сад в утреннем свете">'
        )

    cards = []
    for category in read_data("categories"):
        slug = escape(category["id"])
        title = escape(category["name"])
        alt = escape(category["alt"])
        cards.append(
            f'<li id="{slug}" class="category"><div class="category-art">'
            f'<img src="assets/images/categories/{slug}.webp" width="356" height="356" '
            f'alt="{alt}" loading="lazy" decoding="async"></div><h3>{title}</h3></li>'
        )

    template = Template((ROOT / "scripts/index.template.html").read_text(encoding="utf-8"))
    rendered = template.substitute(
        **{key: escape(value) for key, value in store.items()},
        description=escape(description),
        nav="\n        ".join(f'<a href="#{anchor}">{label}</a>' for anchor, label in NAV),
        widget=escape(widget),
        reviews=escape(store["yandex"].rstrip("/") + "/reviews/"),
        schema=json.dumps(schema, ensure_ascii=False).replace("<", "\\u003c"),
        publication_metadata=metadata,
        categories="\n        ".join(cards),
        gallery=gallery_html(read_data("gallery")),
        seasonal_topics="".join(
            f'<dt>{escape(topic["title"])}</dt><dd>{escape(topic["text"])}</dd>'
            for topic in seasonal["topics"]
        ),
        **{f"seasonal_{key}": escape(value) for key, value in seasonal.items() if key != "topics"},
    )
    return "\n".join(line.rstrip() for line in rendered.splitlines()) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site-url", help="Публичный HTTPS-адрес витрины с путём проекта")
    args = parser.parse_args()
    site_url = args.site_url
    if site_url:
        parsed = urlsplit(site_url)
        if parsed.scheme != "https" or not parsed.hostname or parsed.query or parsed.fragment:
            parser.error("--site-url должен быть HTTPS-адресом без query и fragment")
        site_url = site_url.rstrip("/") + "/"

    (ROOT / "index.html").write_text(render(site_url), encoding="utf-8")
    error_template = Template((ROOT / "scripts/404.template.html").read_text(encoding="utf-8"))
    (ROOT / "404.html").write_text(
        error_template.substitute(base=escape(site_url or "./")), encoding="utf-8"
    )
    robots = "User-agent: *\nAllow: /\n"
    sitemap = ROOT / "sitemap.xml"
    if site_url:
        robots += f"Sitemap: {site_url}sitemap.xml\n"
        urlset = ElementTree.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
        node = ElementTree.SubElement(urlset, "url")
        ElementTree.SubElement(node, "loc").text = site_url
        ElementTree.ElementTree(urlset).write(sitemap, encoding="utf-8", xml_declaration=True)
    else:
        sitemap.unlink(missing_ok=True)
    (ROOT / "robots.txt").write_text(robots, encoding="utf-8")


if __name__ == "__main__":
    main()
