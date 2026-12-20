---
name: app-promo-and-under-the-hood-video
description: >-
  Make two companion films for a live web app from its real screens and real API
  responses: a promo that shows what the app does, and an under-the-hood film that
  follows a click through the actual backend (edge, function, index, model,
  verifier) as a system map with travelling request packets. Rendered frame by
  frame from HTML at 1080p or 4K, with a synthesized sound bed, plus a 9:16 cut.
  Use when the user asks for a promo, demo, launch or walkthrough video of their
  web app, or asks to show "what happens under the hood" when someone clicks.
---

# App Promo + Under-the-Hood Video

Two films that read as a pair:

| Film | Question it answers | Typical length |
|---|---|---|
| **Promo** | "What does this app do for me?" Real clicks, real results, one feature per beat. | 55–85 s |
| **Under the hood** | "What actually happens when I click?" The click dives into a diagram of the real backend and a packet carries the real payload through each stage and back. | 90–115 s |

Both are built the same way: capture the live app once, replay it locally pixel for pixel, compose the film in one HTML page with a deterministic `render(t)` clock, film it frame by frame, then add a sound bed made in code. No screen recording, no mock UI, no image or video model.

Deep detail: [concept templates](./references/concepts.md) · [backend recon](./references/backend-recon.md) · [render pipeline](./references/render-pipeline.md) · [gotchas](./references/gotchas.md).

---

## Core Rules

1. **Concept first, then build.** Before rendering anything, send a shot-by-shot concept: format, length, visual device, each beat with its timing, what is on screen and the caption. Build only after the user agrees. Under-the-hood concepts usually take two rounds; that is normal and cheaper than a re-render.
2. **Real screens and real data only.** Every UI frame comes from the live app (or its pixel-exact local replay). Every number, route, model name, timing and payload on screen comes from a real response, header, schema or public model/dataset card. Mock screens get rejected.
3. **Label every inference.** Where the backend can't be seen from outside (retrieval method, internal order of steps), say so in the concept with a ⚑ marker and ask the user one line to confirm. If unconfirmed, draw the box with a neutral label ("Retrieve 10 passages") rather than guessing the mechanism. Any illustrative beat that isn't from a real run (a failure example) is labelled on screen as an example, or left out.
4. **Ask before anything that costs or changes state.** Paid model calls, sign-ups, form submissions or writes to the user's app need a yes first, naming the call and roughly what it costs. Read-only GETs to public endpoints are fine.
5. **Same look for both films.** Lift the app's own palette and fonts so the two films and the app feel like one product. Credit line and end card are the user's choice; ask once.
6. **Say what you didn't check.** You cannot hear the audio: report measured loudness, not "sounds great". Say whether you reviewed the full film or stills.

---

## Workflow

### 1. Recon (read-only)
Open the app in a browser at desktop size. Read the page source, the in-app help, and the `fetch()` calls. List the features and the API routes each one uses. For the under-the-hood film, go further: response headers, `/openapi.json` or `/docs`, real timings (cold vs warm), and the public model/dataset cards or repo. See [backend-recon.md](./references/backend-recon.md) for what each signal reveals.

### 2. Concept
Use the templates in [concepts.md](./references/concepts.md). The promo walks through the features in the order a new user meets them. The under-the-hood film uses three layers throughout: a **system map** of real components, **packets** carrying real JSON between them, and a **network timeline strip** that fills with each request's real timing. End with "Before I build" questions (the ⚑ items) and send it.

### 3. Capture
In the live app, install the fetch recorder ([scripts/fetch_recorder.js](./scripts/fetch_recorder.js)) so every request and response the demo needs is logged, then click through each beat once with the exact inputs the film will show. Save:
- the page HTML and its static assets (`site/`),
- the recorded API log (`api_log.json`),
- the fonts, installed locally (for Google Fonts, the matching `@fontsource/*` npm packages).

### 4. Local replay
Run [scripts/replay_harness.py](./scripts/replay_harness.py): headless Chromium serves `site/` for the app's own origin and answers `/api/*` from the log (matched by method, URL and body). Take one full-size screenshot and compare it with the live app. Fix fonts and missing assets until they match. This replay is what gets filmed, so it can run at any resolution and be stepped one frame at a time.

### 5. Compose
Copy [assets/composition_template.html](./assets/composition_template.html). One page holds every scene and exposes two functions:
- `events()` returns `{scenes: [[id, duration], ...], starts: {id: t0}}`,
- `render(t)` draws the exact state at time `t` (no CSS transitions, no `requestAnimationFrame`, no wall clock).

For promo beats, embed stills or frame sequences captured from the replay, with an overlay cursor, click ring and numbered caption. For under-the-hood beats, draw the system map, packets and timeline strip in HTML/SVG on the app's own background.

### 6. Check stills, then render
Render 4–6 stills at the busiest moments at full size and look at them (layout, text overflow, legibility). Then render each scene with [scripts/render_scenes.py](./scripts/render_scenes.py): it steps `render(t)` at 30 fps, pipes JPEG frames into ffmpeg, writes one MP4 per scene, and concatenates them. Re-render only the scenes that change.

### 7. Sound
Build the bed with [scripts/sound_bed.py](./scripts/sound_bed.py) from an events file of `[time, kind]` cues taken from the composition (clicks, typing, chimes, whooshes) over a drone or pad in a key that suits the app. If the user supplies a music track, cut it on beat so its natural ending lands on the last frame. Mux with `-c:v copy`, then measure with `ebur128`: target −14 LUFS for social, −16 LUFS for narrated, true peak ≤ −1 dBTP.

### 8. Deliver
Send the MP4 with one line on what it covers. Offer, don't build unasked: a 9:16 cut (recompose the layout, don't crop), a 4K master (add light grain to stop gradient banding), a poster or thumbnail from a still, and captions in another language.

### 9. When the app changes
If the user says the app or repo changed, diff before re-filming: re-read `/openapi.json`, meta endpoints, model cards and the UI. List what changed (new routes, models, languages, numbers), say which beats each change affects, ask before any new paid calls, then re-capture and re-render only those scenes in both films.

---

## Deliverables

| Deliverable | Spec |
|---|---|
| Promo (default) | 16:9, 1920×1080, 30 fps, captions, sound bed, end card with the app's address |
| Under-the-hood film | Same spec and look; system map, packets, timeline strip; real payloads in monospace |
| 9:16 cut | 1080×1920, re-laid out (app on top, diagram or chat below, larger type) |
| 4K master | 3840×2160 via `device_scale_factor=2`, light grain, higher bitrate |
| Poster / thumbnail | 4:5 and 16:9 stills from the master |
