# Movement and mix

Reference for the method when available
https://developers.openai.com/blog/how-to-make-your-3d-worlds-sound-better

## Give the camera weight

Choose an eye height, vehicle or mount consistent with the role. A chariot needs wheel and axle reactions tied to speed and terrain. A walker needs planted steps. Do not drive both with a generic sine wave.

For a measured human walk start near 1.3 m/s and 0.78 m per contact, about 0.60 seconds. For story pacing try 1.04 m/s, around 0.75 seconds. A faster walk might be 2.16 m/s with 0.88 m per contact. Tune for the person and setting. Keep the gaze independent of travel.

1. Integrate actual horizontal distance after collision response. Exclude head bob, moving platforms, teleports and scripted resets. Accumulate distance only during grounded motion.
2. At the next stride threshold, schedule one left or right contact. Carry the small distance remainder forward. Trigger a subtle dip and recovery from the same phase. Let the last sound decay at rest. Stop triggering during pause, swimming, falls or a blocked move.
3. Choose the next stride length with slight bounded variation. Avoid consecutive identical takes. Let confidence, wet clothing, surface and fatigue change the sound. Slow by moving less per second. Put spare time into looking and waiting.
4. Reset accumulators on jumps in position or time. Clamp long frame deltas and avoid catch-up bursts. Reduced motion removes roll and bob without muting orientation cues.

## Give sound a location

- Collect a sound list by place, moving object, material contact, body and transition. Describe each requested take by source, distance, texture, attack, decay and what must remain silent. Prefer clean isolated mono point sources for spatialisation and low-level stereo beds for air. Keep a take log with acceptance reasons.
- Unlock audio from a user gesture. Cache decoded clips, handle delayed loads and missing assets. Use a single listener matching the camera position, forward vector and up vector. Keep emitters at scene coordinates and transform them with their objects. Check the sign of the forward axis. Turn 180 degrees to verify left and right invert.
- Use distance attenuation and compatible spatial panning such as HRTF. Blend room sends across thresholds. Avoid adding a second room tail to already reverberant recordings. Allow tails to overlap without retriggering attacks.
- Use a shared simulation clock and audio scheduling clock. Re-anchor on pause and resume. Cancel scheduled future cues on skips and resets. Never play a cue twice on a branch rejoin.
- For a reveal, map the event to a real state transition. An example is surface crossing, then the first laugh from its owner, then the turn, then group laughter. Suppress exterior detail under water and restore it gradually. Let silence do the work before adding a score.
- Listen to each selected take alone and again inside the running scene. Redo weak takes when permitted. Keep audition files outside the game. If generation or playback is unavailable, report what remains provisional. Avoid claiming headphone checks based only on waveforms.

## Controlled comparison

Keep one build unchanged. Lock route, scene seed, event clocks, camera, graphics, playback device and duration. Compare the same section at matched perceived loudness. Test localisation, distance, material, step sync, transitions and emotional clarity. Log which tools were actually available. Report any changed variables. A difference between two builds alone cannot establish that one host or model is superior.
