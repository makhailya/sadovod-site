"""Локальная браузерная проверка. Нужен Playwright, отдельно от сайта."""

import argparse
import os
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from playwright.sync_api import Browser, Page, expect, sync_playwright

WIDTHS = (320, 375, 390, 430, 768, 1024, 1280, 1440, 1920)
SCREENSHOTS = Path(os.getenv("SADOVOD_SCREENSHOTS", ".qa/screenshots"))
LOCAL_URL = os.getenv("SADOVOD_URL", "http://127.0.0.1:8765/")
SUBPATH_URL = os.getenv("SADOVOD_SUBPATH_URL", LOCAL_URL + ".qa/subdir/sadovod/")


def verify_layout(page: Page) -> None:
    page.evaluate("document.fonts.ready.then(() => null)")
    expect(page.locator("h1")).to_have_text("Садовод")
    expect(page.locator(".category-grid li")).to_have_count(11)
    assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
    assert page.evaluate("""() => [...document.querySelectorAll('h1,h2,h3,.button')]
        .filter(el => el.getClientRects().length)
        .every(el => el.getBoundingClientRect().left >= -1
          && el.getBoundingClientRect().right <= innerWidth + 1
          && el.scrollWidth <= el.clientWidth + 1)""")
    assert page.evaluate("""() => [...document.querySelectorAll('a[href^="#"]')]
        .every(link => document.getElementById(link.hash.slice(1)))""")
    assert page.evaluate("getComputedStyle(document.documentElement).scrollBehavior") == "auto"
    page.evaluate("() => { for (const image of document.images) image.loading = 'eager'; }")
    page.wait_for_function("[...document.images].every(image => image.complete && image.naturalWidth)")



def verify_actions(page: Page, engine: str) -> None:
    toggle = page.get_by_role("button", name="Меню")
    nav = page.get_by_role("navigation", name="Основная навигация", include_hidden=True)
    expect(nav).to_be_hidden()
    toggle.focus()
    page.keyboard.press("Enter")
    expect(toggle).to_have_attribute("aria-expanded", "true")
    expect(page.locator(".header-route")).to_be_visible()
    page.keyboard.press("Alt+Tab" if engine == "webkit" else "Tab")
    expect(nav.get_by_text("Главная")).to_be_focused()
    page.keyboard.press("Escape")
    expect(toggle).to_be_focused()
    expect(nav).to_be_hidden()
    page.keyboard.press("Space")
    nav.get_by_text("Ассортимент").click()
    expect(page.locator("#assortment")).to_be_focused()
    expect(nav).to_be_hidden()
    expect(page).to_have_url(LOCAL_URL + "#assortment")
    expect(nav.locator('a[href="#assortment"]')).to_have_attribute("aria-current", "location")

    page.get_by_role("link", name="Как нас найти").first.click()
    expect(page).to_have_url(LOCAL_URL + "#visit")
    page.get_by_text("Работы в саду по сезонам").click()
    expect(page.get_by_text("Весенние посадки")).to_be_visible()

    route = page.locator("#visit").get_by_role("link", name="Построить маршрут")
    route_query = parse_qs(urlsplit(route.get_attribute("href")).query)
    assert route_query["mode"] == ["routes"]
    assert route_query["rtext"][0].startswith("~")
    assert route_query["ruri"] == ["~ymapsbm1://org?oid=130156319416"]
    expect(page.locator("#visit a[href*='2gis.ru']")).to_have_count(1)
    expect(page.locator("#visit a[href*='/reviews/']")).to_have_count(1)
    for link in page.locator("#visit a").all():
        href = link.get_attribute("href")
        page.route(href, lambda route: route.fulfill(status=200, body="Переход проверен"))
        with page.expect_navigation(url=href):
            link.click()
        page.go_back()
        page.unroute(href)

    map_frame = page.locator(".map-panel iframe")
    expect(map_frame).to_have_count(0)
    page.route("https://yandex.ru/map-widget/**", lambda route: route.fulfill(content_type="text/html; charset=utf-8", body="Тест карты"))
    page.get_by_role("button", name="Показать карту").click()
    expect(map_frame).to_have_count(1)
    expect(page.frame_locator(".map-panel iframe").get_by_text("Тест карты")).to_be_visible()


def verify_motion(browser: Browser) -> None:
    page = browser.new_page(viewport={"width": 390, "height": 844}, reduced_motion="no-preference")
    page.goto(LOCAL_URL)
    toggle = page.locator(".motion-toggle")
    sunlight = page.locator(".sunlight")

    def expect_sunlight(state: str) -> None:
        expect(sunlight).to_have_css("animation-play-state", state)

    expect_sunlight("running")
    toggle.focus()
    page.keyboard.press("Space")
    expect(toggle).to_have_text("Включить анимацию")
    expect_sunlight("paused")
    page.keyboard.press("Enter")
    expect_sunlight("running")

    page.evaluate("window.scrollTo(0, document.getElementById('visit').offsetTop)")
    expect_sunlight("paused")
    page.evaluate("window.scrollTo(0, 0)")
    expect_sunlight("running")

    # Simulate the event in a headless browser, which need not hide background tabs.
    page.evaluate("""() => {
        Object.defineProperty(document, 'hidden', { value: true, configurable: true });
        document.dispatchEvent(new Event('visibilitychange'));
    }""")
    expect_sunlight("paused")
    page.evaluate("""() => {
        delete document.hidden;
        document.dispatchEvent(new Event('visibilitychange'));
    }""")
    expect_sunlight("running")

    page.emulate_media(reduced_motion="reduce")
    expect(toggle).to_be_hidden()
    expect(sunlight).to_have_css("animation-name", "none")
    expect(page.locator(".hero h1")).to_be_visible()
    page.close()


def run(browser: Browser, engine: str) -> None:
    errors = []
    for width in WIDTHS:
        page = browser.new_page(viewport={"width": width, "height": 900}, reduced_motion="reduce")
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("console", lambda message: errors.append(message.text) if message.type == "error" else None)
        page.on("response", lambda response: errors.append(f"{response.status} {response.url}")
                if response.status >= 400 else None)
        page.goto(LOCAL_URL)
        verify_layout(page)
        if width in (320, 390, 768, 1440, 1920):
            page.screenshot(path=SCREENSHOTS / f"{engine}-{width}.png", full_page=True)
        if width == 390:
            verify_actions(page, engine)
        page.close()
        print(f"PASS {engine} {width}px")
    assert not errors, errors

    no_js = browser.new_page(java_script_enabled=False, viewport={"width": 320, "height": 844})
    no_js.goto(LOCAL_URL)
    expect(no_js.get_by_role("navigation", name="Основная навигация")).to_be_visible()
    expect(no_js.locator(".category-grid li")).to_have_count(11)
    no_js.get_by_role("navigation", name="Основная навигация").get_by_text("Как нас найти").click()
    expect(no_js).to_have_url(LOCAL_URL + "#visit")
    expect(no_js.get_by_role("button", name="Показать карту")).to_have_count(0)
    expect(no_js.locator(".motion-toggle")).to_be_hidden()
    no_js.locator(".seasonal summary").click()
    expect(no_js.get_by_text("Весенние посадки")).to_be_visible()
    no_js.close()

    prefix = SUBPATH_URL
    page = browser.new_page(reduced_motion="reduce")
    page.goto(prefix)
    verify_layout(page)
    canonical = page.evaluate('document.querySelector("link[rel=canonical]")?.href ?? null')
    page.goto(prefix + "404.html")
    expect(page.locator("h1")).to_have_text("Страница не найдена")
    home_link = page.get_by_role("link", name="На главную")
    assert home_link.evaluate("link => link.href") == (canonical or prefix)
    if canonical is None:
        home_link.click()
        expect(page).to_have_url(prefix)
    page.close()
    print(f"PASS {engine} без JS и в поддиректории")
    verify_motion(browser)
    print(f"PASS {engine} управление motion, viewport, visibilitychange и reduced motion")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("engine", choices=("chromium", "webkit"))
    args = parser.parse_args()
    SCREENSHOTS.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        launcher = getattr(playwright, args.engine)
        options = {}
        if args.engine == "chromium" and os.getenv("CHROME_PATH"):
            options["executable_path"] = os.environ["CHROME_PATH"]
        browser = launcher.launch(**options)
        try:
            run(browser, args.engine)
        finally:
            browser.close()


if __name__ == "__main__":
    main()
