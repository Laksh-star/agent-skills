<div align="center">

<p>
  <a href="../README.md"><strong>← Back to Agent Skills</strong></a> &nbsp;·&nbsp;
  <a href="../skills/app-promo-and-under-the-hood-video/SKILL.md"><strong>View SKILL.md</strong></a> &nbsp;·&nbsp;
  <a href="../skills/app-promo-and-under-the-hood-video/references/gotchas.md"><strong>Gotchas Reference</strong></a> &nbsp;·&nbsp;
  <a href="../skills/app-promo-and-under-the-hood-video/assets/composition_template.html"><strong>Composition Template</strong></a>
</p>

# `app-promo-and-under-the-hood-video`

*Two companion films for a live web app: what it does, and what really happens when you click.*

</div>

---

![The under-the-hood trace from the composition template, rendered on the synthetic fixture](../assets/app-promo-and-under-the-hood-video.jpg)

## Origin

Distilled from three working sessions on the maintainer's own public projects:

- an open-source **scripture archive** web app (verbatim quote fact-checker, cited Q&A from a fine-tuned model, cross-volume explorer),
- an open-source **classical-texts studio** (a multi-text "council" answer with citation checks, a fact-checker, a theme comparator),
- a **smart-TV control** MCP repo aimed at non-technical viewers.

Each app first got a 60–80 second promo of real clicks and real results. The user then asked for a second film showing "what happens under the hood when we click", and that became the distinctive half of this skill: a system map of the real backend, worked out from outside (response headers naming the edge and function regions, the published OpenAPI schema, the BM25 score signature of SQLite FTS5, public model and dataset cards), with a packet carrying the real JSON through each stage and a developer-tools-style timeline strip filling in with measured timings.

Two of the apps shipped a multilingual release days after their films were made. Both films were re-cut by diffing the schema and meta endpoints first and re-rendering only the affected scenes, which is now step 9 of the workflow.

## What It Does

- Writes a shot-by-shot **concept first**, with a "how I know" column for every backend component and ⚑ markers on anything inferred, and asks before building.
- **Captures the live app once** (page, assets, fonts, and every API response via a fetch recorder) and **replays it locally, pixel for pixel**, so it can be filmed at 1080p or 4K one exact frame at a time.
- Composes both films in **one HTML page with a deterministic `render(t)` clock**, then films it scene by scene into MP4s and concatenates them.
- Synthesizes a **drone plus UI sound effects** from cue times, normalizes loudness, and reports the measured value.
- Re-cuts both films when the app changes, touching only the scenes that changed.

## What Was Tested

- The full pipeline was used on the three projects above (1080p 16:9 films of 59–112 s; a 4K master and a 9:16 cut for the TV repo).
- The bundled scripts were smoke-tested end to end on a synthetic fixture app (`index.html` + a two-record `api_log.json`): the replay harness served the page and answered a GET and a POST from the log, a click rendered the recorded response, the composition template rendered three scenes (510 frames, about 33 s on two CPU cores), the sound bed muxed in, and loudness measured −15.2 LUFS integrated with −1.2 dBFS peak after one-pass `loudnorm`.

## Known Limits

- **Needs:** Python 3 with `playwright` (and a Chromium; set `CHROME_PATH` to use a specific one), `numpy`, and `ffmpeg`. Optional: `@fontsource/*` npm packages for local fonts. No API keys.
- Built for **web apps whose data comes over `fetch()`**. Apps that stream over WebSockets or server-sent events need their own recorder; streaming responses are skipped by `fetch_recorder.js`.
- The under-the-hood film is only as true as the recon. Anything not visible from outside is marked and should be confirmed by the app's owner.
- One-pass `loudnorm` lands within about ±1 LU of target; use two-pass for an exact figure.
- 4K renders are slow on small machines (tens of minutes for a 75 s film).
- The agent cannot hear the mix; quality is checked by measurement and waveform, not by ear.
- Not for story films or animation drawn from a script: see [`story-to-animated-film`](./story-to-animated-film.md).

## Status

- **Last verified:** 2026-12-20
- **Verified against:** Playwright (Python) with Chrome 158, ffmpeg 6.1, numpy 2.5 on Linux; synthetic fixture described above
- **Hosts:** agent-agnostic

## Use This Skill

```bash
npx skills add Laksh-star/agent-skills
```
