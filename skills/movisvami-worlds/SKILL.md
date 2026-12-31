---
name: movisvami-worlds
description: Create, direct, improve or test immersive first-person browser worlds with spatial audio, especially playable epics, sacred journeys, historical reconstructions and original places. Use when the user asks for an interactive scene with a prompt like “build a Maya Sabha-style experience”, “let me walk through this place”, or “turn this scene into a playable 3D world”. Also supports a matching continuous gameplay film or an audio-only comparison when requested. For a standalone article, illustration or ordinary website, use a more relevant workflow.
---

# Movisvami Worlds

Build around a moment the visitor experiences through their own eyes and ears. In Maya Sabha, hearing Bhima before seeing him gives the player a reason to turn. Find the equivalent moment in the new world. Never impose the palace, characters or particular sequence on unrelated stories.

## 1. Decide what the visitor will experience

- Respect the requested stage. For ideas, rank by emotional clarity, interaction and feasibility. For a review, diagnose before changing anything. For a build, proceed through a working playable result unless the user asks for approval gates.
- From even a one-line brief, determine the viewpoint, a place, what the visitor expects, what changes, and the final sensory detail. Give a short creative direction and proceed. Ask only when an unresolved decision would materially change the experience.
- Read [world briefs](references/worlds.md) for source discipline, examples, and how to handle a sacred, historical or imagined setting. For a named tradition or place, consult credible sources and distinguish attested events, later retellings and creative choices. Keep a source note available off the main view.
- Check existing files, target devices, rendering, sound generation, listening, browser testing and hosting capabilities. Preserve working features in revisions. Identify the user's current baseline and work on a copy when comparing versions. Never assume access to a past project or to private materials.

## 2. Make a playable scene first

- Write a compact beat sheet in the working project. For each beat, record visitor action, eye position and direction, visible landmark, sound source, trigger, permitted branches and exit condition. Specify what must remain true on every path.
- Build one complete encounter before extending the map. Use the existing stack or a browser 3D engine with real depth, world-space positions, interactive gaze, collision and scale. Use metres and seconds. Test near objects for parallax. A moving crop of a painting cannot substitute for walking through a space.
- Give the visitor one meaningful action early. Make the principal mode obvious. Include free exploration or a guided route when appropriate. Preserve pause, resume, replay, mute, reduced motion, keyboard and touch input. Avoid burying the world under interface text.
- Default to English and Telugu for Indian epic and pilgrimage projects unless directed otherwise. For other projects use the requested language or the visitor's language. Translate controls, choices, notices and accessible labels. Keep language switching independent of story state. Test fonts and line breaks.
- Use concept images for direction or clearly labelled illustrated fallback. Match architecture, plants, costume and light to the period. Keep faces rigid across animation and reflections. Use individual head pivots or still faces and move the torso. Inspect the narrowest viewport before accepting a group composition.

## 3. Direct movement and sound together

Read [movement and mix](references/direction.md) before implementing sound or camera motion. Generate and audition original material with available sound tools. Follow the user's established workflow. Bind the listener to the camera, place emitters in the scene and tie events to actual movement. Aim for a recognisable place with music muted. Keep narration separate from dialogue text and audition new voices before adding them unless full recording is already requested. Do not silently substitute a different generation service.

## 4. Test and deliver

Use [release checks](references/release.md) before calling a build complete. Run the project, exercise routes and correct defects. Use the bundled Python 3 checker with real timing traces when movement or cue order matters. It has no external dependencies. A passing trace cannot verify visual or sound quality.

Deliver the playable link or runnable files, controls, what changed, evidence of checks, limitations and any unverified device assumptions. Keep private production material separate from public files. Follow the requested audience. Do not make a site public simply because it is called a release. Create a film, large asset archive or voice track only when wanted.
