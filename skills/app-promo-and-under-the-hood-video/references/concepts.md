# Concept templates

Send the concept as text before building. Keep it scannable: a title, a format line, the visual device, then a shot list with timings. End with the open questions.

## Promo template

**Title:** a short line that names the app's promise ("Every quote, checked against the source").

**Format:** 16:9, 1080p, 55–85 s. Captions, no voice-over unless asked. Sound bed in the app's mood. Palette and fonts from the app.

**Visual device:** the real app fills the frame. An overlay cursor moves and clicks with a click ring; a numbered caption chip (`01`, `02`…) names each feature. Gentle camera push-ins on the result after each click.

| Time | Beat | On screen | Caption |
|---|---|---|---|
| 0–5 s | Hook | The single most impressive result, already on screen | The problem in one line |
| 5–15 s | Feature 1 | Type the real input, click, real result appears | What it does, plainly |
| … | Feature 2–4 | Same pattern, one feature per beat | … |
| last 6 s | Close | App address, credits line | The promise again |

Rules of thumb:
- One feature per beat, 10–18 s each. Show the input being typed (at a readable speed), then the result.
- Use real queries that produce a striking result. A "caught it" moment (a fake quote flagged, an error caught) lands better than a success.
- If the app supports more than one language, give one beat to a non-English query.

## Under-the-hood template

**Title:** a line about the mechanism ("The model writes. The verifier decides.").

**Format:** 16:9, 1080p, 90–115 s, same look as the promo.

**Three layers throughout:**
1. **System map:** the real components as boxes, each with how you know it exists.
2. **Packets:** a glowing dot that travels between boxes carrying the real request or response JSON in monospace.
3. **Timeline strip:** a developer-tools-style bar along the bottom that fills in with each request's real timing.

**Cast table** (put it in the concept):

| Box | What it is | How I know |
|---|---|---|
| Your browser | Page calling `fetch()` | Page source |
| Edge region | Where the request enters the host's network | Response header |
| Function region | The app server (framework, version, route count) | Header, `/openapi.json`, `/docs` |
| Index / database | Store and search method | Response shape, score signature |
| Model host | Which model, which adapter | Meta endpoint, model card |
| Verifier / rules | Deterministic checks on the output | Help page, model card |

**Shot list:**

| Beat | What happens |
|---|---|
| 0. Cold open (≈5 s) | A real click in the app. Freeze. Caption: "One click. N hops. Here's the trip." Camera pushes through the button. |
| 1. The route (≈12 s) | Line map from the user's city to the edge and the function region. The header that proves it types out. Cold start vs warm timing from your own measurements. |
| 2. Inside the server (≈8 s) | The server box opens into its router with every route listed; later beats light the route they use. |
| 3–5. Traces (≈15–30 s each) | One per feature. Real payload leaves the browser → steps inside the server, each labelled → real response fields return → the app renders. The centrepiece is the path that does the most (usually the model call plus its checks). |
| 6. Backstage (optional, ≈6 s) | How the model was trained, if a public card says so (e.g. the same verifier used as the training reward). |
| 7. Close (≈5 s) | The whole architecture as one calm diagram, then the address and credits. |

End with "Before I build":
- Each ⚑ inference, as a one-line question.
- Optional beats (illustrative failure example, training coda): keep or cut?
- Any paid call needed for real data, with its rough cost.

## Pairing the two films

Cut the promo first. The under-the-hood film reuses its captures, palette, cursor and caption style, and can open on the promo's most memorable click. Release them together or a few days apart.
