# Verification and handoff

## Test the experience

1. Enumerate branch combinations, automatic routes, languages and viewport sizes. Include one wide and one narrow viewport. For each run verify the ending, choice count, language, mandatory events and visible labels on imagined paths. Exercise pause, replay, muted start, reduced motion, failed asset loading, slow frames and the illustrated fallback where provided.
2. Inspect the opening portrait and controls on short phones. Capture full frames and enlarged in-engine views of key faces at the beginning, middle and end of movement. Check hair, faces, necks, shadows, occlusion and feet. At a reflection beat verify the intended faces remain in view and readable after the water settles.
3. Watch and listen to the same run. Test turns, thresholds, deliberate stops, acceleration and submerged movement. Log frame time on target devices where possible. Lower expensive reflection resolution away from the focal moment, instance repeated geometry and cap pixel ratio before reducing the detail that tells the story.
4. Distinguish browser play, renderer simulations, sampled frames, automated traces, audio listening and physical-device checks. Report actual coverage and retest affected routes after fixes.

## Check a trace

Log one JSON object per line, in order, using simulation time in seconds. Include a row at every contact, transition and named cue. Use cumulative grounded travel in metres after collisions, excluding teleports and head motion. Increase distance only while moving. Use a new file for each run. The state at a row describes that instant. Include a row for every pause, swim or stop to reset step spacing. Events are optional lists of strings.

```json
{"t":0,"m":0,"state":"walk"}
{"t":0.75,"m":0.78,"state":"walk","events":["step"]}
{"t":1.50,"m":1.56,"state":"walk","events":["step"]}
{"t":2,"m":1.65,"state":"swim"}
{"t":4,"m":1.65,"state":"still","events":["surface"]}
{"t":4.35,"m":1.65,"state":"still","events":["laugh"]}
{"t":5,"m":1.65,"state":"still","events":["turn"]}
```

Run from the skill folder, passing the actual log path.

```sh
python3 scripts/check_trace.py run.jsonl --stride 0.78 --order surface laugh turn
```

States are walk, fast, still, swim, pause and ride. The stride option checks regular walking on a continuous segment. Split deliberately short or altered strides into separate test runs or omit this option. Ordered cues must occur once each in strictly increasing time. Choose names appropriate to the world. This checks recorded event timing, never audible onset, face quality or camera direction.

## If a film is requested

Use the running world and its actual audio graph. Keep requested point of view and aspect ratios. For a continuous shot, drive an uninterrupted simulation with a fixed timestep, render each frame and use the same event timeline for the mix. Check both exports for cropping, frame count, duration, dropped frames, cue alignment and clipping. Listen to the finished tracks. Keep overlays, captions, music, cuts and end cards within the brief. Label any illustrated or simulated material accurately.

## Distribution

Keep a runnable static build separate from editable source and any private gallery. Include relative asset paths, licences, build steps and a configurable game URL. Test extracted archives on a local HTTP server. Preserve language links and existing bookmarks. Keep credentials, account details, private notes, unapproved recordings and third-party material without redistribution permission out of public packages. Protect every private path at the host. Check anonymous access separately for public and private URLs. Never infer privacy from an unlisted URL.
