"""Chromium smoke: real browser, local HTTP, no personal data."""
import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
server=subprocess.Popen([sys.executable,"-m","http.server","8765","--bind","127.0.0.1"],cwd=root,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
    url="http://127.0.0.1:8765/p06-lab03/index.html"
    for _ in range(50):
        try:
            urllib.request.urlopen(url,timeout=1).close()
            break
        except OSError:
            time.sleep(.1)
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True)
        page=browser.new_page()
        errors=[]
        page.on("pageerror",lambda e: errors.append(str(e)))
        page.goto(url)
        page.locator("details summary").click()
        page.locator("#experiment").check()
        page.locator("#archetype").select_option("ENFP")
        page.locator("#restart").click()
        assert "Conscienciosité" in page.locator("#game").inner_text()
        page.locator("#stance").select_option("service+")
        page.locator("[data-action]").first.click()
        before=page.locator("#game").inner_text()
        saved=page.evaluate("localStorage.getItem('statecraft-lab03-v4')")
        assert json.loads(saved)["commands"][0]["stance"]=="service+"
        page.reload()
        page.locator("details summary").click()
        page.locator("#resume").click()
        assert page.locator("#game").inner_text()==before
        for _ in range(11):
            page.locator("[data-action]").first.click()
        assert "Une année s’achève" in page.locator("#game").inner_text()
        page.reload()
        page.locator("details summary").click()
        page.locator("#resume").click()
        assert "Une année s’achève" in page.locator("#game").inner_text()
        assert not errors,errors
        browser.close()
        print("PASS: OCEAN controls, 12 months, local save, reload, terminal resume")
finally:
    server.terminate()
    server.wait(timeout=5)
