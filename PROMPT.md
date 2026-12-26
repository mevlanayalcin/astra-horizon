# Brief: EVENT HORIZON — 12 Lights of Astra

You are building a competition-grade 3D browser experience for the OpenAI × Y Combinator "12 Days of Astra" challenge. Judging rewards the most impressive technical work, shareable code + prompt, and visual impact on X. You are GPT-6.3 Astra, working as an autonomous coding agent in this folder. Build the entire project, test it in real Chrome with the GPU, look at your screenshots, and polish it until it is extraordinary.

## Deliverable

A single self-contained `index.html` (inline CSS + JS + GLSL, zero external requests, no libraries, no CDN, no external images/fonts/audio) that runs from GitHub Pages or `file://` in desktop Chrome/Firefox/Safari with WebGL2. Target 60 fps on an Intel Iris Xe / Apple M1 class GPU at 1280×720, with quality presets and adaptive render scale.

Also write `README.md` (concept, controls, physics/math, architecture, performance notes, how to run) and keep verification screenshots in `shots/`.

Title: **EVENT HORIZON — 12 Lights of Astra**
Tagline: *A real-time general-relativistic ray tracer and playable orbital flight in one HTML file.*

## 1. The scene (the star of the show)

A physically motivated Schwarzschild black hole rendered in real time by per-pixel null-geodesic integration in a WebGL2 fragment shader. No pre-rendered textures, no meshes for the hole, no video. Everything procedural.

- Units: `c = 1`, `rs = 1`, `M = 0.5`. Camera rays are traced backward from the eye.
- Geodesic equation in Cartesian form: with conserved specific angular momentum `h = |r × v|`, integrate `d²r/dλ² = -1.5 * rs * h² * r / |r|^5` with RK4 (or velocity Verlet) and an adaptive step size (smaller near the hole, e.g. `dλ = clamp(0.09 * r, 0.015, 0.6)`), max 120–320 steps depending on quality. Terminate on capture (`r < rs`) or escape (`r > 60` and moving outward).
- Accretion disk in the equatorial plane `y = 0`, soft-edged, from `r_in ≈ 2.6 rs` (ISCO-ish) out to `r_out ≈ 14 rs`. Detect plane crossings along the geodesic (including lensed secondary/tertiary images of the far side of the disk — this is the signature "Gargantua" look: the disk appears to wrap over and under the shadow). Up to ~4 crossings per ray.
- Disk shading:
  - Turbulent, sheared spiral texture from procedural fbm/value noise in `(r, φ - Ω(r) t)`, several octaves, fine filaments, not a flat gradient. Animate slowly.
  - Temperature profile roughly `T(r) ∝ (r_in / r)^0.75`, hot blue-white inner edge → gold → deep orange-red outer rim. Map temperature to a blackbody-like color ramp in GLSL.
  - Relativistic Doppler beaming + gravitational redshift: disk material orbits with local speed `β = sqrt(rs / (2 (r - rs)))` (c=1) in the azimuthal direction; `δ = 1 / (γ (1 - β·n̂))`; total shift `g = δ * sqrt(1 - rs / r)`. Observed temperature `T_obs = g * T_emit`, intensity boosted strongly (beaming), so the approaching side is brighter and bluer, the receding side dimmer and redder. Add a toggle to disable Doppler so the difference is visible.
  - Semi-transparent accumulation so the lensed far side and the photon ring read correctly.
- Photon ring: must emerge naturally from the geodesics at ~1.5 rs — a thin, bright, razor-sharp ring hugging the shadow. Do not fake it with a screen-space circle.
- Event horizon shadow: near-black disk, subtly bordered by the photon ring.
- Background (only for escaping rays): a lensed procedural deep-space sky — several layers of crisp stars with realistic color temperatures and magnitudes, a faint Milky Way / nebula band in deep teal, indigo and magenta ("Astra" palette), plus a few brighter stars that visibly smear into arcs near the Einstein ring. The starfield must visibly warp around the hole.
- Optional subtle polar glow / faint relativistic jet wisps (very restrained; do not clutter).
- Post-processing: HDR render target (RGBA16F), bright-pass + multi-level bloom (wide soft glow around the disk and photon ring), ACES filmic tonemap, gentle vignette, subtle film grain, slight chromatic aberration at the frame edges, gamma-correct output. Bloom must look like a lens, not a blurry haze.
- Camera: cinematic tilt (~6–12°) so the disk shows its top surface and the lensed underside. Start with a beautiful hero framing: black hole slightly off-center, disk spanning the frame, strong Doppler asymmetry, crisp photon ring, warped stars.
- A small "Physics Lab" panel with toggles: `Lensing (GR)` on/off, `Doppler beaming` on/off, plus sliders for disk brightness / inclination? (At minimum the two toggles + quality.) Toggling lensing off should render straight rays and a flat Newtonian disk — a dramatic A/B demo.

## 2. The game: collect the 12 Lights of Astra

A playable, forgiving, readable 6-DOF orbital flight mini-game layered on the renderer.

- You pilot a small luminous **light-sail skiff** around the black hole. Third-person chase camera (spring-smoothed), ship visible as a glowing craft rendered on a 2D overlay canvas (additive glow, engine trail, subtle shield ring), aligned to its velocity/heading.
- 12 starlight motes ("the 12 Lights of Astra") orbit the hole at varied radii (≈ 4.5–15 rs) and inclinations, drifting slowly. Render each as a bright pulsing star with a colored halo (warm gold / cyan / white) and a faint orbital trail. Collect within ≈ 0.9 rs. Off-screen motes get a small edge chevron pointing toward the nearest uncollected one. Keep all 12 reachable and findable: start the player in a stable orbit near the first, and make the motes visible from afar (beacon pillars or long glow).
- Ship physics: inertial 6-DOF with smooth acceleration and damping; gravity `a = -M r / |r|³` plus a mild relativistic correction (`*(1 + 3 h² / r²)` with `h = |r × v|`) so orbits precess slightly. Thrust strong enough to escape from r ≈ 2 rs but weak enough that gravity matters. Soft speed limit. No hard collisions with the disk.
- Controls (show them on the start screen and in a pause/help overlay):
  - Mouse (click canvas for pointer lock, or drag without lock): aim camera / steering.
  - `W` / `S`: forward / reverse thrust, `A` / `D`: strafe, `Space` / `Shift` (or `R` / `F`): up / down, `Q` / `E`: roll? (keep it intuitive; strafe + vertical is enough).
  - `C`: toggle cinematic orbit camera (auto flyby, ship hidden or autopilot); `P` or `Esc`: pause; `M`: mute; `H`: help/how it works; `L`: lensing toggle; `B`: Doppler toggle; `1–4`: quality presets; `T`: photo mode (free orbit camera with mouse, hide HUD, temporal accumulation for a pristine still).
- HUD (minimal, elegant, monospace + serif italic accents, cream/ink or translucent dark glass, never blocking the hole):
  - `LIGHTS  n / 12`
  - radial distance `r / rs`
  - `TIME DILATION 0.71×` (ship-frame vs distant-observer clock: `sqrt(1 - rs/r - v²)` clamped, or `sqrt(1 - rs/r)`; show both proper time `τ` and coordinate time `t` ticking at different rates — a wonderful touch)
  - speed, a tiny orbit radar showing the hole, ship, disk ring and remaining motes.
  - warning states near the hole: at `r < 2.6 rs` amber "PHOTON SPHERE — PULL UP", at `r < 1.5 rs` red "EVENT HORIZON IMMINENT", screen-edge gravitational red-shift vignette growing as you fall in.
- Win: collect all 12 → gentle golden flash, "THE TWELVE LIGHTS ARE YOURS", stats (proper time, coordinate time, peak speed, deepest approach), buttons: `Fly Again`, `Share on X` (prefilled honest text + game URL placeholder `https://mevlanayalcin.github.io/astra-horizon/`), `Cinematic`.
- Lose: crossing `r ≤ 1.02 rs` → the view stretches and reddens into the horizon, "SPAGHETTIFIED — the horizon keeps its secrets", stats + `Try Again`.
- Also a **Cinematic** mode from the start screen: a slow, gorgeous automatic camera flyby (orbiting at ~8–14 rs with a slow tilt drift, ship doing a lazy pass, UI hidden except a tiny title). This is what the X video will capture.

## 3. Presentation & UI

- Start screen overlaying the live black hole (renderer running behind it, slowly drifting): big serif italic title `EVENT HORIZON`, subtitle `12 Lights of Astra`, one-line pitch, `Start Flight` and `Cinematic Flyby` buttons, quality selector, a small `How it works` link, `Sound on/off`. Clean editorial design — think YC/Astra Games cream-on-ink or ink-on-cream, Source Serif-like system serif stack (`Georgia, 'Times New Roman', serif`) + ui-monospace (`ui-monospace, SFMono-Regular, Menlo, monospace`), thin rules, generous spacing, subtle fade/scale transitions. No emoji, no clutter, no cheap gradients.
- `How it works` modal: 4–6 short sections explaining the geodesic equation, the disk physics (Doppler + gravitational redshift), the photon ring, the game physics, and the rendering pipeline (HDR → bloom → ACES), with the actual equations rendered in styled text. Include a note: built with GPT-6.3 Astra, single HTML file, no libraries.
- Loading state: instant first paint with a tiny CSS loader, then fade in when the first frame is ready. Show WebGL2-unsupported message gracefully.
- Responsive down to ~900px wide; game targets desktop keyboard + mouse. Touch fallback not required.
- Sound (Web Audio, synthesized, starts only after first user gesture, muted by default? No — sound ON after Start, with a visible mute toggle): low gravitational drone with slow beating, soft engine hum tied to thrust, a glassy bell arpeggio on each mote collected, deep rising rumble near the horizon, gentle chord on win. Keep it tasteful and quiet.

## 4. Engineering requirements

- WebGL2, GLSL ES 3.00. Use `EXT_color_buffer_float` (fallback to `EXT_color_buffer_half_float`/RGBA8 if missing). Handle `webglcontextlost` gracefully. No WebGL errors or console errors.
- Quality presets (Low / Medium / High / Ultra): internal render scale (e.g. 0.45 / 0.65 / 0.85 / 1.0), max geodesic steps (90 / 140 / 210 / 300), bloom levels (3 / 4 / 5 / 5), temporal accumulation samples in Photo mode (1 / 8 / 24 / 48). Adaptive: if average frame time exceeds ~22 ms for 1 s, step render scale down gradually (and show current scale in the Lab panel). Pause rendering when tab hidden.
- Use `requestAnimationFrame` with clamped dt; all gameplay in seconds.
- Photo mode (`T`): free orbit camera around the hole (drag + wheel zoom), HUD hidden, jittered temporal accumulation into an RGBA16F ping-pong buffer (blend weight `1/(n+1)`), reset on camera move; exposes a crisp progressive still after a couple of seconds. Great for screenshots.
- Deterministic test + capture API on `window.__EH`:
  - `ready` (boolean), `state()` → `{ mode, quality, collected, r, speed, properTime, coordTime, timeDilation, ship:[x,y,z], motesLeft, fps, renderScale, lensing, doppler }`
  - `startGame()`, `startCinematic()`, `startPhoto()`, `showMenu()`
  - `setQuality(q)` where q ∈ `low|medium|high|ultra`
  - `setCamera(pos:[x,y,z], target:[x,y,z], fov?)` — overrides camera for stills (photo/attract)
  - `setShip(pos, vel)` and `setMotes([...])` for tests
  - `collectAll()` triggers win; `forceFall()` puts ship at r = 1.05 rs falling inward; `setPaused(bool)`
  - `setParams({lensing, doppler, diskBrightness, timeScale, accumulate})`
  - `nextFrame()` promise resolving after the next rendered frame (or `waitFrames(n)`).
  - URL params for deterministic capture: `?autostart=1` (skip menu, cinematic), `?mode=cinematic|photo|game`, `?quality=high`, `?ui=0` (hide all UI), `?still=1` (static hero camera + accumulation), `?t=<seconds>` (freeze simulation time for a still), `?seed=<n>`.
- Keep all rendering deterministic given `seed` and `t`.
- Test with Playwright (`channel='chrome'`, args `['--use-gl=angle','--use-angle=gl','--no-sandbox','--ignore-gpu-blocklist']`, headless) at 1280×720. Save screenshots to `shots/`:
  - `menu.png`, `game.png`, `cinematic.png`, `photo_still.png`, `lensing_off.png`, `doppler_off.png`, `win.png`, `horizon.png`, plus any iteration shots.
  - Assert no console errors/pageerrors, `window.__EH.ready === true`, state transitions (start → collect → win; fall → lose), keyboard controls move the ship, toggles change state, fps measured.
- Look at your screenshots (open them) and iterate on the look: the hero frame must be genuinely stunning — rich orange/white accretion disk with visible lensed arcs, bright photon ring, dark shadow, colorful warped starfield, tasteful bloom, no banding, no clipping to flat white, no aliasing soup. If the disk looks like a flat donut or the shadow is not clearly defined, fix the shader.

## 5. Process

1. Sketch the architecture, then write a complete first version of `index.html` quickly.
2. Run it in headless Chrome with Playwright; capture `shots/first.png`; inspect it and fix shader math/visual issues.
3. Add gameplay, HUD, menus, audio, lab toggles, photo mode, capture API.
4. Iterate on visuals with `?still=1` high-quality stills until the hero shot is jaw-dropping.
5. Run the full test script; confirm zero errors and good frame rate; save final screenshots.
6. Write `README.md` with a crisp technical explanation and controls.
7. Report back: what you built, test results (fps, state checks), file sizes, and anything left.

Work efficiently and autonomously. Do not ask questions. Do not use the network or any external libraries. Use the GPU in headless Chrome as described (do not use SwiftShader). Use at most a handful of tool calls per iteration, and batch shell work.
