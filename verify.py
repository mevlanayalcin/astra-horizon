"""Local GPU captures. Pass name=query pairs to inspect individual views."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
URL = (ROOT / 'index.html').as_uri()
ARGS = ['--use-gl=angle', '--use-angle=gl', '--no-sandbox', '--ignore-gpu-blocklist']
errors = []


def load(query):
    page.goto(URL + '?' + query)
    page.wait_for_function('window.__EH?.ready === true', timeout=12000)
    if page.evaluate("mode==='photo'"):
        page.wait_for_function('frame>=presets[quality][3]')
    page.wait_for_timeout(650)


def save(name):
    page.evaluate('__EH.nextFrame()')
    assert page.evaluate('gl.getError()') == 0
    page.screenshot(path=ROOT / 'shots' / (name+'.png'))
    print(name, page.evaluate('__EH.state()'), flush=True)


def issue(text):
    print(text, flush=True)
    errors.append(text)


with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome', headless=True, args=ARGS)
    page = browser.new_page(viewport={'width': 1280, 'height': 720}, offline=True)
    page.on('console', lambda msg: issue(msg.text) if msg.type == 'error' else None)
    page.on('pageerror', lambda exc: issue(str(exc)))
    page.on('request', lambda req: issue(req.url) if not req.url.startswith(URL) else None)
    gpu = page.evaluate("""()=>{const g=document.createElement('canvas').getContext('webgl2');
        return g.getParameter(g.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL)}""")
    print(browser.version, gpu)
    assert 'swiftshader' not in gpu.lower()
    for pair in sys.argv[1:]:
        name, query = pair.split('=', 1)
        load(query)
        save(name)
    browser.close()
    assert not errors, errors
