"""Browser smoke test for the teacher page. All external requests are intercepted.

With Chrome installed, run: uv run --with playwright tests/classroom.py
"""

import mimetypes
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
base = "https://emerytech.github.io/bluebird-docucam/"
api = "https://ets3d.com/api/docucam/download-clicks?placement="
app = "https://apps.apple.com/us/app/bluebird-docucam/id6806422713?mt=12"
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    errors = []
    calls = []
    links = []

    def route(r):
        req = r.request
        url = req.url
        if url.startswith(api):
            calls.append(
                (
                    req.method,
                    url,
                    req.post_data,
                    req.headers.get("cookie"),
                    req.headers.get("referer"),
                )
            )
            if url.endswith("header"):
                return r.abort()
            return r.fulfill(
                status=204,
                headers={"Access-Control-Allow-Origin": "https://emerytech.github.io"},
            )
        if url.startswith(base):
            path = root / "docs" / (urlsplit(url).path.split("/")[-1] or "index.html")
            return r.fulfill(path=str(path), content_type=mimetypes.guess_type(path)[0])
        if url.startswith(("https://github.com/", "https://apps.apple.com/")):
            links.append(url)
            return r.fulfill(status=204)
        errors.append(url)
        return r.abort()

    for w in (320, 375, 390, 520, 540, 768, 890, 891, 1024, 1100, 1101, 1280, 1440):
        pg = b.new_page(viewport={"width": w, "height": 900}, reduced_motion="reduce")
        pg.route("**/*", route)
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.set_default_timeout(5000)
        pg.goto(base)
        assert pg.locator("a[data-store]").count() == 3
        assert pg.evaluate("document.documentElement.scrollWidth") == w, (
            w,
            pg.evaluate("document.documentElement.scrollWidth"),
        )
        assert pg.evaluate(
            "Array.from(document.images).every(i=>i.complete && i.naturalWidth>0)"
        )
        assert pg.locator("#try").is_visible()
        if w in (390, 1280):
            pg.locator("#try").click()
            assert pg.locator("#zoom").inner_text() == "1.5×"
            assert pg.locator("#circle").get_attribute("aria-pressed") == "true"
            pg.locator("#in").click()
            assert pg.locator("#zoom").inner_text() == "2×"
            pg.locator("#out").click()
            pg.locator("#pen").click()
            v = pg.locator(".viewer").bounding_box()
            pg.mouse.move(v["x"] + v["width"] * 0.32, v["y"] + v["height"] * 0.4)
            pg.mouse.down()
            pg.mouse.move(
                v["x"] + v["width"] * 0.45, v["y"] + v["height"] * 0.4, steps=8
            )
            pg.mouse.up()
            hasInk = "document.querySelector('canvas').getContext('2d').getImageData(0,0,1536,1024).data.some(c=>c)"
            assert pg.evaluate(hasInk)
            pg.locator("#reset").click()
            assert pg.locator("#zoom").inner_text() == "1×" and not pg.evaluate(hasInk)
            for row in pg.locator("details").all():
                row.locator("summary").click()
                assert row.locator("p").is_visible()
                row.locator("summary").click()
            assert not calls
            for pos in ("header", "hero", "footer"):
                with pg.expect_request(api + pos):
                    pg.locator(f'[data-store="{pos}"]').click()
                pg.wait_for_timeout(60)
                assert links[-1] == app and calls[-1] == (
                    "POST",
                    api + pos,
                    None,
                    None,
                    None,
                ), (links, calls)
            assert len(calls) == 3
            pg.locator('a[href*="releases/latest"]').click()
            pg.evaluate("""document.querySelector('a[data-store]').click()""")
            pg.evaluate(
                "Object.defineProperty(navigator,'globalPrivacyControl',{value:true})"
            )
            pg.locator(".badge").first.click()
            pg.wait_for_timeout(80)
            assert len(calls) == 3 and len(links) == 6, (calls, links)
            links.clear()
            calls.clear()
        pg.close()
    assert not errors, errors
    pg = b.new_page(java_script_enabled=False)
    pg.route("**/*", route)
    pg.goto(base)
    pg.locator(".badge").first.click()
    assert links == [app] and not calls
    b.close()
    print(
        "PASS",
        "preview",
        "13 widths, demo ink, zoom, reset, FAQs, direct store links, privacy preference, failed counter, no JS",
    )
