# Monitoring until results — EVENT HORIZON (12 Days of Astra)

The [announcement thread](https://x.com/snowmaker/status/2136520967828746624) gives a deadline of EOD 5 Jan 2027. No results date was recorded as of 26 Dec 2026.

## URLs
- Live game: https://mevlanayalcin.github.io/astra-horizon/
- Trailer: https://mevlanayalcin.github.io/astra-horizon/event-horizon-trailer.mp4
- Poster: https://mevlanayalcin.github.io/astra-horizon/og.png
- Health: https://mevlanayalcin.github.io/astra-horizon/health.json
- Source: https://github.com/mevlanayalcin/astra-horizon
- X thread: [trailer](https://x.com/birmorvanpir/status/2136852069889790263) · [lensing](https://x.com/birmorvanpir/status/2136852376405643545) · [win](https://x.com/birmorvanpir/status/2136853257389842899)
- Astra Games: https://astra-games.ycombinator.com/g/event-horizon-12-lights-of-astra-21e (ID 2642)
- Organizers: https://x.com/snowmaker · https://x.com/OpenAIDevs · https://astra-games.ycombinator.com/

## Checks until results

The operator's daily check is scheduled for 08:15 UTC. The script and logs are private and excluded from this repository. In the operations checkout, `bash ops/monitor.sh` appends a UTC entry to `ops/monitor.log`. Review the latest timestamp and exit status each day. A missing run or a nonzero exit needs investigation.

- Check for HTTP 200 on the game, trailer, poster, health marker, source and game page. The script verifies SHA-256 hashes for the game, trailer, poster and release record and checks the health JSON. The static marker cannot verify WebGL playback.
- Query the game and prompt by ID 2642. Verify the page address, title, play URL, code and X links, and compare the public prompt against the released Markdown. Investigate any difference or missing response.
- Manually check all three X posts, views, likes, organizer replies and results announcements. Confirm the listing still links the game, source, prompt and main post. Record the UTC time and evidence for changes. Keep checking after the deadline until the organizers announce results.

## Status log
- 2026-12-26 around 16:00 UTC — The operator recorded both approvals, the posted thread and a listed entry (ID 2642). The game, trailer, poster and health marker returned HTTP 200. Results were pending.
