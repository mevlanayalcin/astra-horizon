# Continue the build — EVENT HORIZON: 12 Lights of Astra

You already built a working WebGL2 general-relativistic black hole ray tracer in `index.html`
(356 lines, single file, verified in GPU Chrome; screenshots in `shots/`: first.png, initial.png,
second.png, hero.png). That renderer is excellent — keep its look and shader quality. Do NOT
rewrite working shader code unless a change is needed for the game. Now finish the whole project.

Read `PROMPT.md` (full brief), `AGENTS.md`, and the current `index.html` first.

## Must deliver in this session (priority order)

1. **Start screen over the live black hole** (renderer running behind it, slowly drifting):
   serif title `EVENT HORIZON`, subtitle `12 Lights of Astra`, one-line pitch, buttons
   `Start Flight` and `Cinematic Flyby`, quality selector, `How it works` link, sound toggle.
   No loader hang, no errors. Cold paint < 1 s, first frame ready quickly.
2. **Playable flight game**: 6-DOF light-sail skiff around the hole, gravity + mild GR precession,
   third-person chase camera, 12 glowing orbiting motes ("the 12 Lights of Astra", radii ~4.5-15 rs,
   varied inclinations, pulsing halo + trail, visible from afar), collect within ~0.9 rs.
   Start in a stable orbit near the first mote. HUD: `LIGHTS n / 12`, r/rs, time dilation with
   proper time τ vs coordinate time t, speed, tiny radar, amber PHOTON SPHERE warning at r<2.6 rs,
   red EVENT HORIZON IMMINENT at r<1.5 rs, red-shift vignette growing as you fall.
   Win when all 12 collected (stats + Fly Again + Share on X + Cinematic).
   Lose when crossing r<=1.02 rs (spaghettified message + Try Again).
   Controls: mouse aim/steer, W/S forward/reverse, A/D strafe, Space/Shift up/down,
   C cinematic orbit camera, P/Esc pause, M mute, H help, L lensing toggle, B Doppler toggle,
   1-4 quality, T photo mode.
3. **Physics Lab** panel with working `Lensing (GR)` and `Doppler beaming` toggles + quality +
   current render scale. Toggling lensing off must visibly switch to straight rays / flat disk.
4. **Cinematic Flyby** mode (automatic slow camera orbit, HUD hidden, tiny title) and **Photo mode**
   (free orbit camera, HUD hidden, progressive temporal accumulation, crisp still).
5. **How it works** modal: 4-6 short sections with the actual equations (geodesic equation,
   Doppler/redshift, photon ring, flight physics, HDR→bloom→ACES pipeline) and a note:
   built with GPT-6.3 Astra High Thinking, single HTML file, no libraries, no external assets.
6. **Sound** (Web Audio, synthesized after first gesture, tasteful/quiet): low drone, engine hum tied
   to thrust, glassy bell on collect, rising rumble near horizon, gentle chord on win. Mute works.
7. **Deterministic test + capture API on `window.__EH`** (exact names):
   - `ready` boolean
   - `state()` → `{ mode, quality, collected, r, speed, properTime, coordTime, timeDilation,
     ship:[x,y,z], motesLeft, fps, renderScale, lensing, doppler }`
   - `startGame()`, `startCinematic()`, `startPhoto()`, `showMenu()`, `setQuality(q)`
   - `setCamera(pos, target, fov?)`, `setShip(pos, vel)`, `setMotes([...])`
   - `collectAll()`, `forceFall()`, `setPaused(bool)`
   - `setParams({lensing, doppler, diskBrightness, timeScale, accumulate})`
   - `nextFrame()` (promise), `waitFrames(n)` (promise)
   - For trailer capture, also add `setSimTime(seconds)` / `step(seconds)` so a host can advance
     simulation deterministically and render a frame (if practical with your loop).
   - URL params: `?autostart=1` (skip menu → cinematic), `?mode=cinematic|photo|game`,
     `?quality=low|medium|high|ultra`, `?ui=0`, `?still=1`, `?t=<seconds>`, `?seed=<n>`.
8. **Robustness**: WebGL2-unsupported message, `webglcontextlost` handling, pause rendering when
   tab hidden, adaptive render scale if frame time > ~22 ms for 1 s, responsive down to ~900px.
9. **README.md**: concept, one-line pitch, controls, physics/math, architecture, performance
   (measured), how to run, how to verify, limitations, prompt/transcript pointers, credits.
10. **Verification**: use `python3 verify.py ...` (GPU Chrome, `--use-gl=angle --use-angle=gl
    --no-sandbox --ignore-gpu-blocklist`, offline) and a new `test_game.py` that asserts:
    zero console errors, zero page errors, zero external requests, WebGL2 not SwiftShader;
    menu screenshot; startGame + screenshot; setShip near a mote + step/wait → collected increases;
    collectAll → win state; forceFall → lose state; lensing off screenshot; Doppler off screenshot;
    cinematic screenshot; photo still; each quality preset; 1000x700 viewport no crash.
    View the screenshots and fix anything that looks broken, cramped, unreadable, or cheap.
    Keep screenshots in `shots/` with clear names (menu.png, game.png, win.png, lose.png,
    lensing-off.png, doppler-off.png, cinematic.png, photo.png, mobile.png).
11. **Keep it one self-contained `index.html`**, zero external requests, no CDN/fonts/images/
    libraries. Target 60 fps on Intel Iris Xe at 1280x720 high (report measured fps).
    Keep the editorial cream-on-ink serif + mono look, but no clutter, no emoji, no cheap gradients.

## Constraints

- Work only inside this folder. Do not touch files outside it. Do not commit, push, or deploy.
- No web searches, no downloads, no external services, no Ela/memory tools.
- If time is tight, finish the judge-visible loop (menu → flight → collect → win/lose → toggles →
  how-it-works → cinematic → API → README → verification) before optional extras.
- Finish with a short report: what works, test output, measured fps, file size, remaining issues.
