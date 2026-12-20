# Render pipeline

```
live app ──fetch_recorder.js──▶ site/ + api_log.json + fonts/
                                   │
                          replay_harness.py   (pixel-exact local replay)
                                   │  stills / frame sequences of real UI
                                   ▼
                   composition.html  (events(), render(t))
                                   │
                          render_scenes.py    (one MP4 per scene → concat)
                                   │
                           sound_bed.py       (drone + cue SFX → WAV)
                                   │
                    ffmpeg mux -c:v copy  →  ebur128 check  →  deliver
```

## Why not screen-record?

Browser capture tools are often capped well below 1080p, frame timing is uneven, and every retake costs a full pass through the live app. A local replay can be filmed at any resolution, one exact frame at a time, as often as needed, with no further calls to the app.

## Capture details

- Install `fetch_recorder.js` before clicking. It wraps `window.fetch` and pushes `{m, u, b, s, t}` (method, URL, body, status, response text) to `window.__rec`.
- Export with `copy(JSON.stringify(window.__rec))` in DevTools, or `window.__recExport()` which returns base64 chunks if your page-script tool limits result size. Join the chunks in order and decode.
- Save the page with its assets (`site/index.html` plus any JS, CSS, images it loads from its own origin). Third-party scripts (analytics) can be dropped.
- Fonts: replace remote font `<link>` tags with local files. For Google Fonts, `npm i @fontsource/<family>` and point `@font-face` at its `.woff2` files.

## Replay details

- `replay_harness.py --site site --log api_log.json --base https://app.example.com --shot test.jpg` routes every request: own-origin paths come from `site/`, `/api/*` from the log, everything else is aborted.
- Log matching order: method + URL + exact body → same URL with a body containing the same key field → last record for that URL → GET on the same path ignoring the query string. Unmatched requests print `MISSING` so you can capture them.
- `--delay route=seconds` reproduces a real latency (a loading spinner worth showing).
- Use `device_scale_factor` 1.5 for 1080p from a 1280×720 viewport, or 2 for 4K from 1920×1080.

## Composition contract

- `events()` → `{scenes: [[id, seconds], ...], starts: {id: t0}}`.
- `render(t)` sets every element's state from `t` alone. Use eased interpolation between keyframes. Idle motion (a pulsing packet, a blinking caret) runs on global `t` so holds never freeze.
- Stills from the replay go in as `<img>`; short UI motion (typing, a result fading in) goes in as numbered frame sequences captured by stepping the replay with your own cursor overlay.
- Keep text within safe margins (≥ 64 px at 1080p), captions ≤ 2 lines.

## Rendering

- `render_scenes.py composition.html --out build --fps 30 --scale 1` renders every scene; pass scene ids to re-render only those.
- Each scene is written to `<id>.tmp.mp4` and renamed only when ffmpeg exits 0, so an interrupted render never leaves a short file that looks finished.
- Concat with the concat demuxer and `-c copy`; add sound with `-map 0:v -map 1:a -c:v copy`.
- 4K: `--scale 2` and add grain in the page (a tiled noise PNG at 3–4 % opacity) to stop banding in dark gradients. 4K is slow on a small machine; run it in the background.

## Sound

- `sound_bed.py --events cues.json --dur 103 --key 146.83 --out bed.wav` writes a stereo 48 kHz WAV: a drone on the key (tanpura-like, with slow beating), plus SFX at each cue (`click`, `type`, `chime`, `whoosh`, `low`).
- Cues come from the composition: export them from the same keyframes that drive `render(t)` so sound and picture stay locked.
- If the user brings a track, find its beats (librosa or onset detection), cut on a beat so the track's own fade lands on the last frame, and duck it under the SFX.
- Measure: `ffmpeg -i final.mp4 -af ebur128=peak=true -f null -` and adjust gain. Report the measured value.
