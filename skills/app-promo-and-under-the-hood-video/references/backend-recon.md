# Backend recon: what you can learn from outside

All of these are read-only. Run the fetches from the app's own page (the browser's JavaScript console or the agent's page-script tool) so same-origin rules don't get in the way.

## Signals and what they reveal

| Signal | How to get it | What it tells you |
|---|---|---|
| Response headers | `fetch(url).then(r => [...r.headers])` | Host and regions. On Vercel, `x-vercel-id: bom1::iad1::…` means the request entered at the Mumbai edge and ran in Washington DC. `server`, `x-powered-by`, cache headers name other hosts and caching. |
| API schema | `/openapi.json`, `/docs`, `/redoc` | FastAPI and similar frameworks publish every route, parameter and response schema, plus the app version. Count the routes for the router beat. |
| Meta endpoints | `/api/meta`, `/api/health`, `/api/version` | Corpus sizes, model IDs, adapter paths, feature flags. |
| Page source | `[...document.scripts]`, search for `fetch(` | Which feature calls which route, with what body. Loading-state text ("Convening…", "Auditing…") hints at pipeline stages. |
| Score shapes | Inspect result objects | A negative `rank` on search results is SQLite FTS5's BM25 signature. Cosine scores in 0–1 suggest embeddings. |
| Timings | `performance.now()` around fetches; first call of a fresh session vs repeat | Cold start vs warm latency, and which path is slow (usually the model call). |
| Error behaviour | A request to a route that doesn't exist | Framework default 404 bodies identify the framework. |
| Public cards | Model and dataset cards on Hugging Face, the repo README | Base model, adapter rank, training method, reward, dataset size, spend. If a card looks stale through a fetch tool, read the raw `README.md` from the page instead. |
| The repo | The user's repo, if they point to it | Ground truth for anything inferred above. Ask before reading a private repo. |

## Writing it up

- Put a "How I know" column beside every component in the concept.
- Mark anything inferred with ⚑ and give the alternative ("FTS5 candidates then exact check, or a full scan; the animation differs slightly, the outcome doesn't").
- Quote real numbers with their source: "228 ms (measured)", "rank 32 (model card)".
- Never show keys, tokens, internal hostnames that aren't already public, or private user data from responses.

## Paid or state-changing calls

Some beats need a real model response (a comparison between models, a new language). List each call, which model, and roughly what it costs, and ask before making it. Prefer free tiers or cached responses already on screen. If the user declines, use a call they already made, or show the request without a response and say so on screen.
