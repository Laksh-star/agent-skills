# Gotchas (each one happened on a real run)

1. **Browser capture tops out below 1080p.** The built-in screenshot of an agent's browser pane was about 800 px wide. Don't scale it up; build the local replay and film that.
2. **Remote fonts render differently between headless runs.** A Google Fonts `<link>` sometimes loads late or falls back, so frames flicker between typefaces. Install the fonts locally and wait for `document.fonts.ready` before the first frame.
3. **Large captured payloads don't fit one tool result.** Page HTML, images and long JSON blew past the result size limit. Export as base64 in tagged chunks (`'PARTA' + chunk + 'ENDA'`) across several calls, then extract with a regex and join.
4. **Model/dataset cards fetched through a summarising web tool can be stale or paraphrased.** Read the raw `README.md` directly when the numbers matter.
5. **Cold starts mislead.** The first request of a session can take ten times longer than the rest. Measure both and show both, or the timeline strip lies.
6. **Inferred mechanics look like facts once animated.** A box labelled "embeddings" when the app uses BM25 is wrong on screen forever. Ask, or label neutrally.
7. **Mixed benchmark results are the user's call.** If a public card shows the fine-tune doing worse than its base on some metric, raise it and let the user decide whether it goes in the film.
8. **The app changes after the film ships.** New languages, routes and models made both films out of date within days. Diff the schema and meta endpoints first, then re-render only the affected scenes.
9. **CSS transitions break frame stepping.** Anything animated by the browser's clock renders differently each run. Drive every motion from `render(t)` and disable transitions in the replay (`* { transition: none !important; animation: none !important; scroll-behavior: auto !important }`).
10. **Dark gradients band at 4K.** Add a faint grain layer; check a contrast-boosted crop of a still before the full render.
11. **Protected video shows black.** Streaming apps return black frames under capture. Demo with unprotected content.
12. **You can't hear the mix.** Measure loudness and peaks, look at a waveform picture, and say that you checked by measurement.
