<div align="center">

<p>
  <a href="../README.md"><strong>← Back to Agent Skills</strong></a> &nbsp;·&nbsp;
  <a href="../skills/memory-film/SKILL.md"><strong>View SKILL.md</strong></a> &nbsp;·&nbsp;
  <a href="../skills/memory-film/references/directing.md"><strong>Directing Lessons</strong></a> &nbsp;·&nbsp;
  <a href="../skills/memory-film/example/story.py"><strong>Example Film</strong></a>
</p>

# How We Built `memory-film`

*A family's memories, told by something that stood in the room.*

</div>

---

![A frame from the example film: the family on the terrace during a power cut](../assets/memory-film.jpg)

*From the example in this skill, "The Fan That Stayed Behind". The memory is invented.*

## Origin

The skill comes from a four-minute nostalgia film about a 1980s home, narrated by the family television. It took seven versions, and most of what improved it came from the person whose memories they were, not from the checks: who sat where, what really went wrong with the aerial, which way the children were running. The skill keeps the drawing kit and those lessons, and leaves the film's own story out.

## What It Does

- **Interviews first.** Four questions that find the object, the running trouble, the uninvited visitor and the ending. Every beat is sorted into remembered, guessed or invented, and the person approves the last two.
- **Draws everything in code.** Fourteen storybook people with sprung joints, a room, a terrace and a lane, inked by a wobbling pen and washed in watercolour. No image or video model.
- **Joins scenes like wet paint**, with sound that overlaps at every cut.
- **Makes its own music and house sounds**, and mixes them under the voice.
- **Checks itself:** length, blank frames, loudness, silent gaps, caption reading time, and whether each spoken line can be understood.

## What Broke, and What the Skill Now Does About It

| Trap | What happened | Built into the skill |
|---|---|---|
| Captions ran early | Caption times were estimated, and were up to two seconds off the voice. | `voice.py pauses` prints the real pauses; the guide forbids estimates |
| A gap between scenes | A flash of blank paper and a dip in sound at every cut. | Scenes soak into each other; the air of each place overlaps the next |
| Children ran backwards | Legs and travel disagreed. Fine on a still, wrong in motion. | Walking and running come from the movement itself; look at three frames in a row |
| Elders on the floor | Everyone sat in the same pose, elders included. | Named sitting styles, and seats on the cot and the chair |
| People vanished | Someone left one scene and never arrived in the next. | A head count in the directing list |
| The light went before the word | Picture and score kept separate times. | One `cues` table shared by both |
| A hard ring round the moon | The pen traced soft glows. | `Fx` marks what the pen must skip |

## What Was Tested

- `setup.sh` from nothing, into an empty model folder: 46 seconds.
- The 52-second example rebuilt from a clean copy of the skill: about 3 minutes on two CPU cores, all checks passing, every line recognised.
- The same story file rendered as a 9:16 vertical film: all checks passing.

## Known Limits

- **Tested on Linux with Python 3 only.** Needs `ffmpeg` and `curl` installed; `setup.sh` installs the Python libraries and puts fonts in `~/.fonts`.
- **Downloads on first run:** Kalam and Dhurjati fonts (SIL Open Font Licence, from [Fontsource](https://fontsource.org/)), the [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M) narrator (Apache 2.0) and [Whisper](https://github.com/openai/whisper) (MIT), both through [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx). No API keys.
- **The stand-in narrator speaks English only.** The person's own recording is always better, in any language.
- **The places are one region and time:** a middle-class Telugu home of about 1975 to 1990. Anywhere else must be drawn; the style guide says how.
- **The agent cannot hear.** Someone has to listen to the film before it is shared.
- Expect two or three rounds of corrections. It is somebody's life, and they will notice.

For a story from a book, a verse or a brief, use [`story-to-animated-film`](./story-to-animated-film.md).

## Status

- **Last verified:** 2026-12-27
- **Verified against:** a full wide and vertical render of the example from a clean copy.
- **Hosts:** agent-agnostic

## Use This Skill

```bash
npx skills add Laksh-star/agent-skills
```
