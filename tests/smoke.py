"""Run with python tests/smoke.py after installing playwright and its Chromium."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def smoke(browser):
    page = browser.new_page(viewport={"width": 960, "height": 640})
    page.set_default_timeout(90000)
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    tiles = set()

    def track(response):
        if response.ok:
            for source in ("World_Imagery", "terrarium"):
                if source in response.url:
                    tiles.add(source)

    page.on("response", track)
    page.goto((ROOT / "index.html").as_uri(), wait_until="domcontentloaded")
    page.wait_for_function("map.isStyleLoaded() && !!map.getTerrain()")
    print("Globe loaded", flush=True)
    page.evaluate("() => { map.jumpTo({center:[-76.222,-6.7], zoom:12}); }")
    for _ in range(180):
        if len(tiles) == 2:
            break
        page.wait_for_timeout(500)
    page.wait_for_function("Number.isFinite(map.queryTerrainElevation(map.getCenter()))")
    assert tiles == {"World_Imagery", "terrarium"}, tiles
    print("Imagery and terrain loaded", flush=True)
    page.locator('[data-id="birds"]').click()
    page.locator(".card").first.click()
    assert page.locator("#detail").is_visible()
    print("Species detail opened", flush=True)
    page.evaluate("() => { map.jumpTo({zoom:2}); }")
    page.wait_for_function("document.querySelector('#detail').hidden")
    page.locator("#gplaces button").first.click()
    page.wait_for_function("typeof G.stop === 'function'")
    page.locator("#gexit").click()
    assert page.locator("#ground").is_hidden()
    assert page.locator("#fatal").is_hidden(), page.locator("#fatal").inner_text()
    assert not errors, errors
    print("Laguna Azul initialized and exited")


if __name__ == "__main__":
    with sync_playwright() as pw:
        with pw.chromium.launch(executable_path=os.getenv("CHROMIUM"),
                                args=["--enable-unsafe-swiftshader"]) as browser:
            smoke(browser)
