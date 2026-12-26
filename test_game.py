"""Offline, hardware WebGL2 integration checks and reference captures."""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
URL = (ROOT / "index.html").as_uri()
ARGS = ["--use-gl=angle", "--use-angle=gl", "--no-sandbox", "--ignore-gpu-blocklist"]


def run(browser):
    issues = []
    page = browser.new_page(viewport={"width": 1280, "height": 720}, offline=True)
    page.on("console", lambda m: issues.append(m.text) if m.type == "error" else None)
    page.on("pageerror", lambda e: issues.append(str(e)))
    page.on("request", lambda r: issues.append(r.url) if r.url.split("?")[0] != URL else None)
    js = page.evaluate
    key = page.keyboard.press

    def state():
        return js("__EH.state()")

    def load(query=""):
        page.goto(URL + query)
        page.wait_for_function("window.__EH?.ready === true", timeout=12000)
        page.wait_for_timeout(700)

    def shot(name):
        js("__EH.waitFrames(2)")
        assert js("gl.getError()") == 0, name
        assert not issues, issues
        return page.screenshot(path=ROOT / "shots" / (name + ".png"))

    load()
    gpu = js("""() => {
        const g = document.querySelector('#universe').getContext('webgl2');
        return g.getParameter(g.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL)
    }""")
    print(browser.version, gpu, "HDR:", js("hdr"), flush=True)
    assert gpu and "swiftshader" not in gpu.lower()
    marks = js("""Object.fromEntries(performance.getEntries().filter(e =>
        ['paint','mark'].includes(e.entryType)).map(e => [e.name, Math.round(e.startTime)]))""")
    print("Cold navigation (ms):", marks)
    assert marks["first-contentful-paint"] < 1000
    assert state()["mode"] == "menu" and state()["simTime"] > 0
    shot("menu")
    page.get_by_text("How it works", exact=True).filter(visible=True).click()
    assert page.locator("#help article:visible").count() == 5
    shot("how-it-works")
    assert js("panel.scrollHeight <= panel.clientHeight"), "Help overflows at 720p"
    key("Escape")
    page.get_by_role("button", name="Physics Lab").click()
    page.locator("#lensing").uncheck()
    assert not state()["lensing"]
    shot("lab")
    page.locator("#lensing").check()
    page.locator("#doppler").uncheck()
    assert not state()["doppler"]
    key("b")
    key("Escape")
    page.get_by_role("button", name="Start Flight").click()
    assert state()["mode"] == "game"
    assert js("audio?.state") == "running"
    key("m")
    assert state()["muted"]
    key("m")
    assert not state()["muted"]
    key("p")
    frozen = state()
    js("__EH.waitFrames(5)")
    assert frozen["paused"] and frozen["ship"] == state()["ship"]
    shot("pause")
    key("Escape")
    assert not state()["paused"]
    page.mouse.move(420, 410)
    page.mouse.down()
    page.mouse.move(540, 340, steps=4)
    page.mouse.up()
    page.keyboard.down("w")
    js("__EH.waitFrames(20)")
    page.keyboard.up("w")
    assert state()["speed"] > .26 and state()["velocity"][1] > 0
    page.mouse.click(440, 250)
    page.wait_for_function("document.pointerLockElement === canvas", timeout=2000)
    js("document.exitPointerLock()")
    page.wait_for_function("__EH.state().paused", timeout=2000)
    key("p")
    key("c")
    assert state()["mode"] == "cinematic"
    key("t")
    assert state()["mode"] == "photo"
    key("t")
    key("c")
    assert state()["mode"] == "game"
    for i, (quality, scale) in enumerate(zip(("low", "medium", "high", "ultra"), (.5, .68, .88, 1)), 1):
        key(str(i))
        js("__EH.waitFrames(3)")
        s = state()
        assert s["quality"] == quality and s["renderScale"] == scale
        assert js("gl.getError()") == 0
    js("__EH.setQuality('high'); __EH.startGame()")
    shot("game")
    # Measure live engine frames, not photo idle callbacks. No screenshots or polling during this window.
    perf = js("""async () => {
        await __EH.waitFrames(60);
        const start = performance.now(), times = [], scales = new Set();
        let last = start;
        for (let i=0;i<240;i++) {
            await __EH.nextFrame();
            const now=performance.now();
            times.push(now-last); last=now; scales.add(__EH.state().renderScale);
        }
        times.sort((a,b)=>a-b);
        return {fps: 240000/(last-start), medianMs:times[119], p95Ms:times[227], scales:[...scales]};
    }""")
    print("High, 1280x720, 240 live game frames:", perf, flush=True)
    s = state()
    assert 0 < s["properTime"] < s["coordTime"] and abs(s["r"]-11.756) < .03
    js("() => {const m=__EH.state().motes[0]; __EH.setShip([m[0]+.3,m[1],m[2]],[0,0,0])}")
    js("__EH.step(.05)")
    assert state()["collected"] == 1 and state()["motesLeft"] == 11
    js("__EH.collectAll()")
    assert state()["mode"] == "win" and state()["collected"] == 12
    page.get_by_text("Fly Again").click()
    js("__EH.setSimTime(0)")
    # No warps, custom motes or forced results: fly the full route using the real controls.
    page.keyboard.down("w")
    js("__EH.step(2.5)")
    assert state()["collected"] == 1
    page.keyboard.down("g")
    for _ in range(120):
        js("__EH.step(.5)")
        if state()["mode"] != "game":
            break
    page.keyboard.up("w")
    page.keyboard.up("g")
    s = state()
    assert s["mode"] == "win" and s["motesLeft"] == 0, s
    print(f"Flight complete: {s['collected']} lights in {s['coordTime']:.2f}s, minimum r={s['deepest']:.3f}")
    assert "astra-horizon" in page.locator("#share").get_attribute("href")
    page.wait_for_timeout(950)
    shot("win")
    js("__EH.startGame(); __EH.setSimTime(0)")
    js("__EH.setMotes([[5,0,0]]); __EH.setShip([5,0,0],[0,0,0]); __EH.step(.01)")
    assert state()["collected"] == 1
    for r, text in [(2.4, "PHOTON SPHERE"), (1.4, "EVENT HORIZON IMMINENT")]:
        js(f"__EH.setShip([0,0,{r}],[0,0,0]); __EH.step(.01)")
        assert text in page.locator("#message").inner_text()
    shot("horizon")
    js("__EH.forceFall(); __EH.step(.2)")
    assert state()["mode"] == "lose" and state()["r"] <= 1.02
    page.wait_for_timeout(900)
    shot("lose")
    page.get_by_text("Try Again").click()
    js("__EH.forceFall()")
    page.wait_for_function("__EH.state().mode==='lose'", timeout=3000)
    js("__EH.showMenu()")
    page.get_by_role("button", name="Cinematic Flyby").click()
    assert state()["mode"] == "cinematic"
    js("__EH.setSimTime(4)")
    shot("cinematic")
    js("__EH.step(.25);")
    assert state()["simTime"] == 4.25
    js("__EH.startPhoto(); __EH.setSimTime(0)")
    js("__EH.setQuality('ultra')")
    page.wait_for_function("__EH.state().frame===48")
    photo = shot("photo")
    key("l")
    assert not state()["lensing"] and state()["doppler"]
    page.wait_for_function("__EH.state().frame===48")
    flat = shot("lensing-off")
    key("l")
    js("__EH.setParams({doppler:false})")
    assert state()["lensing"] and not state()["doppler"]
    page.wait_for_function("__EH.state().frame===48")
    symmetric = shot("doppler-off")
    assert len({photo, flat, symmetric}) == 3
    js("__EH.setParams({doppler:true}); __EH.setSimTime(0)")
    page.wait_for_function("__EH.state().frame===48")
    assert page.screenshot() == photo, "Re-render of the same still changed"
    page.mouse.wheel(0, 100)
    page.wait_for_function("__EH.state().frame<48")
    js("__EH.setCamera([2,3,16],[0,0,0],39); __EH.setParams({accumulate:false})")
    js("__EH.waitFrames(4)")
    assert state()["frame"] == 1
    page.set_viewport_size({"width": 1000, "height": 700})
    load("?quality=high&seed=712")
    shot("mobile")
    js("__EH.startGame()")
    shot("compact-flight")
    # Exercise actual GPU resource reinitialization.
    js("window.loseExt=gl.getExtension('WEBGL_lose_context'); loseExt.loseContext()")
    page.wait_for_function("!__EH.ready")
    js("loseExt.restoreContext()")
    page.wait_for_function("__EH.ready")
    js("__EH.waitFrames(3)")
    assert js("gl.getError()") == 0
    load("?autostart=1&ui=0&t=8&quality=medium")
    assert state()["mode"] == "cinematic" and state()["simTime"] == 8
    assert not page.locator("#credit").is_visible()
    # URL time limits apply before boot. An interactive host controls its own time.
    for query, expected in [("mode=game&t=123456789",120), ("mode=game&t=1e39",120), ("mode=game&t=-1",0),
                            ("mode=game&t=Infinity",0), ("mode=game&t=0.75",.75),
                            ("mode=cinematic&t=300.25",300.25)]:
        load("?" + query)
        assert abs(state()["simTime"]-expected) < 1e-6
    page.set_viewport_size({"width": 390, "height": 844})
    load()
    assert page.locator("#watch a").is_visible()
    assert page.locator("#watch a").get_attribute("href").endswith("event-horizon-trailer.mp4")
    page.add_init_script("""const original = HTMLCanvasElement.prototype.getContext;
        HTMLCanvasElement.prototype.getContext=function(type,...args) {
            return type==='webgl2'?null:original.call(this,type,...args);
        }""")
    page.goto(URL)
    page.get_by_text("WebGL 2 is required.", exact=False).wait_for(timeout=3000)
    assert not js("__EH.ready")
    assert page.locator("#loader a").is_visible()
    page.close()
    assert not issues, issues
    print("PASS: menu, controls, lab, presets, flight, win/lose, capture, resize, context restoration")
    print("0 console errors, 0 page errors, 0 external requests")


if __name__ == "__main__":
    with sync_playwright() as pw:
        chrome = pw.chromium.launch(channel="chrome", headless=True, args=ARGS)
        run(chrome)
        chrome.close()
