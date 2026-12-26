# EVENT HORIZON - 12 Lights of Astra

*Fly through curved spacetime. Collect twelve lights. Race two clocks. All in one HTML file.*

A real-time general-relativistic ray tracer and playable orbital flight in one HTML file.

**Play: https://mevlanayalcin.github.io/astra-horizon/** · **Code: https://github.com/mevlanayalcin/astra-horizon** · **Trailer: https://mevlanayalcin.github.io/astra-horizon/event-horizon-trailer.mp4**

Built with **GPT-6.3 Astra High Thinking** for OpenAI × Y Combinator **12 Days of Astra** (EOD 5 Jan 2027).

![The live title screen](shots/menu.png)

Pilot a light-sail skiff around a Schwarzschild black hole. Twelve lights travel on inclined orbits, each with a short trail. Pass within 0.9 Schwarzschild radii of each light before gravity pulls you through the horizon. The disk is safe to cross. The shadow is not.

## Run

Open **`index.html`** directly in a desktop browser with hardware-accelerated WebGL2, or play the live build at **https://mevlanayalcin.github.io/astra-horizon/**. There is no build, server, dependency, account or asset download. A static web host serves the same file unchanged; the game makes no external requests. The optional **Share on X** link opens a draft only on user action. Health check: `health.json` (HTTP 200).

Choose **Start Flight** and hold **W** for the first light. The paired gold brackets and distance mark the nearest light; a chevron points toward it when it's off-screen. Use short burns, brake before tight turns, or hold **G** to aim ahead of a moving light. The radar is a heading-up projection onto the disk plane; it does not show altitude.

## Controls

| Input | Action |
| --- | --- |
| Drag / click canvas | Steer / lock pointer for continuous steering. Esc releases it. |
| W / S, A / D | Forward / reverse thrust, strafe left / right |
| Space / Shift or R / F | Rise / descend relative to the skiff |
| Q / E, X | Roll, brake |
| Hold G | Assist steering toward the nearest light; thrust is still manual |
| C | Cinematic flyby; press again to return |
| T | Photo mode; drag to orbit, wheel to zoom, T or Esc to leave |
| P / Esc, H | Pause / resume flight, show controls and access How it works |
| M | Mute / unmute; audio starts only after interaction |
| L / B | Toggle lensing / Doppler beaming, also available in Physics Lab |
| 1 / 2 / 3 / 4 | Low / Medium / High / Ultra |

An amber warning starts below `2.6 rs`, giving time to turn away before reaching the actual photon sphere at `1.5 rs`. Below that radius the warning turns red. At `r <= 1.02 rs` the flight ends. Win or lose, the debrief compares both clocks, peak speed and closest approach.

## How it works

All implementation lives in `index.html`: DOM menus and instruments, an inline WebGL2 renderer, a transparent 2D navigation canvas, simulation and Web Audio. No scene graph or shader library is involved.

1. **Sky.** A seeded linear congruential generator fills a 256-square noise texture. A one-time GPU pass builds a mipmapped angular sky atlas with several populations of stars, dust and turbulent gas. Only rays that escape see the sky.
2. **Curved rays.** In units `c = rs = 1`, `M = 0.5`, each pixel starts in the observer's local frame. With `r = |p|`, conserved `h = |p x v|`, and affine parameter `lambda`, the shader integrates `d²p/dlambda² = -1.5 rs h² p / r⁵` backwards using velocity Verlet. The step scales with radius. Rays stop at capture, outward escape beyond 60 radii, or the preset's step budget. Lensing off removes the local direction correction and sets the geodesic acceleration to zero.
3. **Disk and ring.** Up to four crossings of `y = 0` composite a translucent disk from `2.56` to `14 rs`. Noise in logarithmic radius and differentially rotating azimuth creates filaments. For orbital speed `beta = 1/sqrt(2(r-1))`, `gamma = 1/sqrt(1-beta²)` and directional cosine `mu`, the shift is `g = sqrt(1-1/r) / (gamma (1-beta mu))`. The temperature proxy scales as `g r^(-0.75)` and the artistic flux law as `density g^2.65 r^(-2.68)`. B disables the Doppler term, not gravitational redshift. Near the critical impact parameter `3 sqrt(3) rs / 2`, rays dwell near the unstable photon orbit at `1.5 rs`. Emission integrated along that part of their path accentuates the rim; there is no screen-space ring on the hole.
4. **Image formation.** A fullscreen triangle drives each pass. RGBA16F targets (RGBA8 fallback) retain radiance before bright-pass downsampling, bloom reconstruction, subtle channel offsets, vignette, an ACES filmic fit, gamma and grain. Photo mode freezes motion and blends Halton base-2/3 jittered samples between two targets with new-sample weight `1/(n+1)`. Changing the camera, size or render parameters resets accumulation.
5. **Flight.** Semi-implicit substeps of at most `1/120` game second integrate `a = -M p (1 + 3 |p x v|²/r²) / r³` plus thrust, damping and a soft speed limit. Motion advances three light-crossing units per game second. The initial tangential speed `sqrt(M/(r-3M))` balances the corrected force. The display integrates `d(tau)/dt = sqrt(max(0.0025, 1-1/r-|v|²))`. The chase camera smooths steering; skiff, lights and radar use direct camera projection so navigation remains readable through the disk.
6. **Sound.** Detuned low oscillators beat slowly. Thrust and danger modulate separate engine and rumble voices. Enveloped partials play glass-like pickups and a final chord. Gain ramps avoid abrupt mute changes.

## Quality and performance

| Preset | Live scale | Ray steps (max) | Bloom levels | Photo samples |
| --- | ---: | ---: | ---: | ---: |
| Low | 50% | 120 | 3 | 1 |
| Medium | 68% | 150 | 4 | 8 |
| High | 88% | 210 | 5 | 24 |
| Ultra | 100% | 300 | 6 | 48 |

Scale is per dimension. Live rendering drops scale by about 10% after a one-second window averaging more than 22 ms/frame, down to 42%. Reselect a preset to restore its scale. Physics Lab shows the actual value. Photo renders at full CSS resolution and stops retracing after convergence. Hidden tabs suspend frames; restoring a lost WebGL context rebuilds programs and targets.

**Measured locally:** headless Chrome 159.0.8154.112, ANGLE / Mesa Intel Iris Xe (RPL-P), Linux, float targets enabled, 1280 x 720. High averaged **59.7-60.0 fps** across runs, median **16.6-16.7 ms**, p95 **20.3-21.7 ms**, scale **88%** throughout. The test timed 240 live flight frame callbacks after 60 warm-up frames with no screenshots during measurement. These are engine frame intervals, not GPU timer queries. Cold first contentful paint was **496-532 ms** and first WebGL frame submission **~1.0-1.1 s**. Hardware load and driver startup affect both. Final `index.html` size: **51,114 bytes** (single file, zero external requests).

## Capture API

Append query parameters to `index.html`, for example:

- `?autostart=1&ui=0` starts a clean flyby.
- `?mode=game&quality=high&t=0` holds the opening flight frame.
- `?still=1&quality=ultra&seed=712&t=0` selects the static hero and 48 samples.
- `?mode=cinematic&ui=0&t=10` freezes a flyby shot.

`mode` accepts `cinematic`, `photo` or `game`; `still=1` overrides it. The default mode is menu, quality is high and sky seed is 712. `ui=0` hides instruments and menus but keeps the skiff. `t` selects manual time; omit it for live playback.

Wait for `window.__EH.ready === true`. For a host-stepped sequence:

```js
const eh = window.__EH;
eh.startCinematic();
eh.setQuality('high');
await eh.setSimTime(4);
for (let i = 0; i < 120; ++i) {
  await eh.step(1 / 60);
  // Capture the browser viewport here, including the 2D layer.
}
```

- `state()` returns `mode`, `quality`, `collected`, `r`, `speed`, `properTime`, `coordTime`, `timeDilation`, `ship`, `motesLeft`, `fps`, `renderScale`, `lensing`, `doppler`, plus `motes`, `velocity`, `simTime`, photo sample count `frame`, `paused`, `muted`, `peak` and `deepest`.
- `startGame()`, `startCinematic()`, `startPhoto()`, `showMenu()`, `setPaused(bool)`, `setQuality(name)` control the session. `startGame()` resets the flight.
- `setCamera([x,y,z], target, verticalFovDegrees)` overrides the active camera; `setCamera(null)` clears it. `setParams({lensing, doppler, diskBrightness, timeScale, accumulate})` accepts partial updates.
- `setSimTime(seconds)` takes clock ownership. In flight it rebuilds the initial state and integrates forward with current inputs, not an input-history replay. `step(seconds)` advances by exactly the requested positive game-time interval, independent of live scaling. Photo remains frozen. Both return frame promises. Set `timeScale: 1` to resume real time. Use `nextFrame()` or `waitFrames(n)` after other changes; for stills wait for `state().frame` to reach the preset sample count.
- `setShip(position, velocity)` accepts three-component arrays. `setMotes([[x,y,z], ...])` replaces remaining tracks with fixed test points without changing the goal of 12. `collectAll()` forces a win; `forceFall()` starts an inward plunge at `1.05 rs` (use `await eh.step(.2)` in manual time).

For repeatable stills use the same browser, GPU, viewport, quality, time and seed. Allow the opening CSS fade to finish. Cross-driver floating-point results and wall-clock UI transitions are not guaranteed pixel-identical.

## Verification

The **game** needs no packages. Verification uses Python 3, installed Playwright and system Chrome. Run from this directory:

```sh
python3 test_game.py
python3 verify.py 'photo_still=still=1&quality=ultra&seed=712&t=0' \
  'flyby=mode=cinematic&ui=0&quality=high&t=10' 'opening=mode=game&quality=high&t=0'
```

Both scripts use offline browser contexts and `channel='chrome'` with `--use-gl=angle --use-angle=gl --no-sandbox --ignore-gpu-blocklist`. They reject SwiftShader. The integration run checks external requests, page/console errors, WebGL errors, real keyboard and mouse input, pointer lock, sound activation, pause, all presets, toggles, a repeat-render PNG comparison, both endings, compact layouts, context restoration and the unsupported-WebGL message. In addition to forced states, **W** for 2.5 seconds followed by **W + G** collected all 12 in **41.99 simulated seconds**, closest approach **4.152 rs**.

Evidence: [flight](shots/game.png), [win](shots/win.png), [horizon warning](shots/horizon.png), [loss](shots/lose.png), [Physics Lab](shots/lab.png), [equations](shots/how-it-works.png), [flyby](shots/cinematic.png), [photo](shots/photo.png), [straight rays](shots/lensing-off.png), [no beaming](shots/doppler-off.png), [1000 x 700 menu](shots/mobile.png) and [compact flight](shots/compact-flight.png).

## Limits and credits

This is a non-rotating black hole, not a Kerr or radiative-transfer solver. The emitting gas, flight correction, clock, beacon visibility and screen-space flyby skiff prioritize readability and play. Keyboard and mouse are required for flight. Testing covered desktop Chrome on the GPU above, not Safari, Firefox, touch devices or a listening assessment on speakers.

## Prompt, transcript and deployment

- Prompt: [PROMPT.md](PROMPT.md) · continuation brief: [BRIEF.md](BRIEF.md)
- Complete readable submission transcript: [SUBMISSION_TRANSCRIPT.md](SUBMISSION_TRANSCRIPT.md) — PROMPT.md + BRIEF.md + full untruncated two-session transcript (145944 bytes, sha256 079ef60d…94fb39)
- Readable transcript (very long tool arguments abbreviated, pointers to raw JSON): [TRANSCRIPT.md](TRANSCRIPT.md)
- X post: https://x.com/birmorvanpir/status/2136852069889790263 (trailer + two replies from @birmorvanpir)
- Astra Games listing (id 2642, listed 26 Dec 2026): https://astra-games.ycombinator.com/g/event-horizon-12-lights-of-astra-21e
- Raw ATIF transcripts: [transcript.json](transcript.json) (session 1, renderer proof), [transcript-astra-2.json](transcript-astra-2.json) (session 2, complete build), [transcript-full.json](transcript-full.json) (both sessions). Agent system prompts are omitted (private configuration) and local machine paths are normalized; all user prompts, agent messages and tool calls are preserved.
- Live: https://mevlanayalcin.github.io/astra-horizon/ (GitHub Pages, `main` branch)
- Source: https://github.com/mevlanayalcin/astra-horizon
- Trailer: [event-horizon-trailer.mp4](event-horizon-trailer.mp4) — 27.9 s, 1280x720, 30 fps, silent, captions burned in; opens on the black hole, shows lensing and Doppler A/B, the unbroken 12-light flight (42 s of simulated flight: 2.5 s + 5 s + 10.8 s at 3.2x, labelled 3.2x SPEED), and the two clocks: 19.22 s for you, 41.99 s for the universe.
- Social preview: [og.png](og.png) · health: [health.json](health.json)
- License: [MIT](LICENSE)
- Provenance: game code, shader, UI, audio, tests, README and build transcripts were produced by GPT-6.3 Astra High Thinking (two sessions). After that session the executor added the HTML meta/OG tags and inline favicon, changed the top-left wordmark to EVENT HORIZON (no shader or gameplay changes), and then produced the trailer recut, poster, transcript sanitization and deployment from the verified build.

Built with GPT-6.3 Astra High Thinking. All rendering, illustrations and audio are procedural or inline; type comes from local serif and monospace families. Development references are not runtime inputs.
