"""Reproduce the simulation and installer captures with local Chromium, no vehicle IPC."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import shutil
import threading
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs/v2"


def simulation(browser, url):
    page = browser.new_page(viewport={"width": 1280, "height": 480})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(url + "/docs/v2/Baitermin-ID6-V2.html?still")
    page.wait_for_selector("#logo")
    for _ in range(11):
        name = page.locator("#name").inner_text()
        assert page.evaluate('''[...document.querySelectorAll("article,section,nav,header")]
             .every(e => e.scrollHeight <= e.clientHeight+1 && e.scrollWidth <= e.clientWidth+1)'''), name
        page.screenshot(path=OUT / (name + ".png"))
        page.keyboard.press("ArrowRight")
    for swatch in page.locator("[data-hex]").all():
        swatch.click()
        assert page.evaluate('root.style.getPropertyValue("--accent")') == swatch.get_attribute("data-hex")
        assert page.evaluate('getComputedStyle(document.querySelector("#logo")).backgroundColor === getComputedStyle(document.querySelector("strong")).color')
    page.locator("input").fill("#7bffdd")
    assert page.evaluate('root.style.getPropertyValue("--accent")').lower() == "#7bffdd"
    page.locator('[data-hex="#48ADFF"]').click()
    page.keyboard.press("ArrowRight")
    page.screenshot(path=OUT / "Boost-blue.png")
    page.locator('[data-slot="0"]').click()
    assert "LAMBDA" in page.inner_text("section").upper()
    page.reload()
    assert page.locator("#tone").inner_text().lower() == "electric blue"
    page.goto(url + "/docs/v2/index.html#Grip")
    page.wait_for_function("tick >= 24")
    page.screenshot(path=OUT / "Grip-blue.png")
    assert float(page.locator("#elapsed").inner_text().split()[0]) >= 2.4
    page.locator("#reset").click()
    assert float(page.locator("#elapsed").inner_text().split()[0]) < 0.5
    page.keyboard.press("ArrowRight")
    page.keyboard.press("ArrowRight")
    old = page.locator("[data-reading]").first.inner_text()
    page.wait_for_function("n=>document.querySelector('[data-reading]').textContent!==n", arg=old)
    assert not errors, errors
    page.close()


def installer(browser, url):
    page = browser.new_page(viewport={"width": 1360, "height": 860})
    apps = [{"Name": a["name"], "Display": a["display"]["en"]}
            for a in json.loads((ROOT / "source/apps.json").read_bytes())]
    page.add_init_script('window.goBootstrap=async()=>({AppsSource:"custom",BuiltInSource:"custom",'
                         'Theme:"dark",Language:"en",Apps:' + json.dumps(apps) + '});window.goCheckApps=()=>{};')
    page.goto(url + "/source/web/index.html")
    page.wait_for_selector(".art-mark")
    assert page.locator(".art-mark").count() == 10
    page.screenshot(path=OUT / "Installer.png", full_page=True)
    for value in ["#48adff", "#ff525c", "#43d397"]:
        page.locator("#ui-accent").fill(value)
        actual = page.evaluate("getComputedStyle(document.querySelector('.brand-logo')).backgroundColor")
        assert actual == "rgb(%d, %d, %d)" % tuple(bytes.fromhex(value[1:]))
    page.reload()
    page.wait_for_selector(".art-mark")
    assert page.locator("#ui-accent").input_value() == "#43d397"
    page.evaluate('useAppVersion("v2.0.1")')
    page.locator("#modal-cancel").click()
    assert page.locator(".art-mark").count() == 10
    page.evaluate('''async()=>{const data=await window.goBootstrap();data.AppsSource="download";
                     setCatalogue(data);renderAppLists()}''')
    assert page.locator(".art-mark").count() == 0
    assert "CalgonDD" in page.inner_text("#apps-origin")
    page.close()


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=ROOT)) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{server.server_port}"
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
            simulation(browser, base)
            installer(browser, base)
            browser.close()
        server.shutdown()
    print("V2 simulation and installer review passed")
