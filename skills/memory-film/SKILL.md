---
name: memory-film
description: >-
  Turn someone's real memories into a short storybook film (wobbling pen, watercolour,
  warm paper) narrated in the first person by an object from that home, such as the TV,
  the ceiling fan or the scooter. Use when the user wants a memory, nostalgia, childhood,
  grandparent or family-history video made from their own recollections.
---

# Memory film

Make a film of 40 seconds to 4 minutes from a person's own memories. It is drawn, animated, scored and mixed in code with the kit in `scripts/`. No image or video model is used.

Use it when the source is somebody's life: a house, a grandmother, a scooter, a summer. For a story from a book, a verse, an app or a product, another film skill fits better.

## What makes it this film and no other
Keep all six. They are the signature.
1. **An object tells it.** The TV, the fan, the radio, the scooter: something that was there, saw everything and could not speak. It talks in the first person, plainly, with a little pride and a little hurt.
2. **It looks like a page.** Wobbling pen line over watercolour on warm paper, a ragged 4:3 picture, a handwritten margin note, captions in the same hand.
3. **Scenes soak into each other** like wet paint. Never fade to blank paper; never let the sound drop at a cut.
4. **People behave.** They breathe, glance, fidget and react late. Someone is always doing something small.
5. **Real details, few words.** 6 to 12 words a line, one line to a scene or shot, long silences with house sounds.
6. **The last line turns it.** One plain sentence that changes what the rest meant ("Nobody came down.").

## Steps
**1. Ask** (`references/interview.md`). Use what they have already told you, then ask at most four questions in one message. Sort every beat into *remembered*, *guessed* or *invented*, and get their yes on the last two. If they are not there to answer, choose, and list the invented parts at the top of your reply.

**2. Write the lines first.** Object, 5 to 12 beats, the last line, one of their own words per scene in its own script. Show the script before drawing unless they asked you to go straight on. Check it: does any line explain a feeling? Cut it.

**3. Set up.** Copy the kit into a working folder, then install:
```bash
mkdir film && cp <skill>/scripts/* film/ && cd film && bash setup.sh
```
About a minute. To see it work first, copy `example/*` in as well and run `python3 lines.py`, then steps 6 and 7 as written. `setup.sh nomodels` skips the stand-in narrator and the recogniser. If a download is refused, say so; do not look for another route.

**4. Voice, then picture.** Best is their own recording: ask for one file, lines read once with a pause between them. Otherwise `voice.py say` (English, synthetic: say so in the credit). Run `python3 voice.py pauses v/*.wav` and cut and caption at the times it prints. Never estimate them.

**5. Write `story.py`** from `example/story.py`; look things up in `references/kit.md` and see `references/people.jpg` and `references/places.jpg`. Draw what the kit lacks (`references/style.md` has the drawing rules). Then `python3 story.py sheet` and look at every shot at full attention, against the list in `references/directing.md`.

**6. Score** (`example/score.py`). One air for every place, overlapping at each join; a tune that changes with the scene; named moments through `cues` so sound and picture cannot drift.

**7. Render and check.**
```bash
python3 story.py render            # about 3.5 s of work per second of film on two cores
python3 score.py && python3 story.py join sound.wav film.mp4
python3 check.py film.mp4 && python3 voice.py hear film.mp4
```
Look at `joins.png`. Fix, and render only the scenes that changed (`render 3 5`). A scene that changes also changes the soak into the next one: render that too. Changing a line's length means rendering its scene and every later start moves, so run the score again.

**8. Deliver** the film, with: length, which moments are invented, whose voice it is, and what you could not check (you cannot hear it: ask them to listen once). Expect notes; two or three rounds are normal. Offer, do not build: a vertical version (same file saved as `story_tall.py`), a companion page, their own voice in place of the stand-in.

## Rules
- **Only true things as true.** Names, dates, brands and shows only if the person gave them or you checked them. An invented scene is credited as invented.
- **Living and dead relatives are people, not props.** Dignity for elders, faith and grief. Ask before showing a death, an illness or a quarrel. If the memory is painful for them now, slow down and ask what they want kept out.
- **Nobody is drawn as a likeness.** The cast is a storybook family; match age, hair, clothes and habits. No known characters, film stills, logos or show footage: name a show in lettering, and draw an invented scene in its spirit.
- **Voices.** Copy a voice only if it is the person's own and they asked. Check the voice model's licence before anyone uses the film for business. Kokoro (the stand-in) is Apache 2.0.
- **Music.** The kit's band is free of rights questions. If they bring a track, they must have the right to use it.
