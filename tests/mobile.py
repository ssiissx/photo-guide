"""Run from the repository root with Python, playwright and Chromium."""
import shutil
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from playwright.sync_api import sync_playwright

class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=shutil.which("chromium"))
    page = browser.new_page(viewport={"width": 360, "height": 800})
    page.set_default_timeout(6000)
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    url = f"http://localhost:{server.server_port}/"
    page.goto(url)
    mission = page.locator(".note").filter(has_text="오늘의 촬영 미션")
    title = mission.locator(".note-k").inner_text().split("·")[-1].strip()
    mission.locator("button").click()
    page.wait_for_selector(".page-head")
    assert title in page.locator(".page-head").first.inner_text()
    assert not errors, errors
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    browser.close()
server.shutdown()
