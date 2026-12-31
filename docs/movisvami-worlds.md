[Back to Agent Skills](../README.md) · [View SKILL.md](../skills/movisvami-worlds/SKILL.md)

# Movisvami Worlds

*Let the player hear something worth turning towards.*

## Origin

In [Maya Sabha](https://maya-sabha-game.lakshyindy.chatgpt.site/), you walk through the hall as Duryodhana. A crystal floor looks wet. You hesitate, step forward, and find solid ground. The second crossing rewards your new confidence with a plunge.

Underwater, almost everything goes quiet. As you surface, Bhima laughs from where he stands. For a moment you know someone saw you, but you haven't seen his face. You look up. That delay is the scene.

Two production problems shaped the workflow. Steady footsteps over an easing camera made the prince glide. Measuring distance travelled gave each footfall weight. Animating a laughing torso distorted faces, so the heads had to move as rigid pieces. Check both at the middle of the action, where a still frame at either end can hide the problem.

## What It Does

- Find one encounter that needs the player's eyes, ears and agency.
- Distinguish recorded events, later accounts and imagined routes. Test outcomes across choices and languages.
- Direct the camera and spatial mix together. Give each room a sound and each reveal a trigger.
- Check motion and cue order with a [trace checker](../skills/movisvami-worlds/scripts/check_trace.py). Keep production material separate from playable releases.

## What Was Tested

The workflow comes from Maya Sabha MS-12. Its renderer tests covered 32 combinations of route, language and screen shape. Those were simulated runs. The portable checker was tested separately with the [sample trace](../skills/movisvami-worlds/references/release.md) and deliberate errors in step state, spacing and reveal order.

## Known Limits

The skill provides direction and checks. Bring a coding agent and a browser with 3D and audio support for a build. The optional checker uses [Python 3](https://www.python.org/) with the standard library. No companion repository, API key or environment variable is required for the checker. Asset generation and hosting depend on the tools available to the agent. Verify the mix by listening and inspect real devices separately. The linked game's artwork, code and recordings are outside this package.

## Status

- **Last verified:** 2026-12-31
- **Verified against:** MS-12 production workflow and synthetic movement traces
- **Hosts:** agent-agnostic

## Use This Skill

```bash
npx skills add Laksh-star/agent-skills --skill movisvami-worlds
```

> Use $movisvami-worlds to build a railway waiting room at dawn. Let me hear the train through a closed door. I decide when to open it. Keep the train out of sight for the first few seconds.
