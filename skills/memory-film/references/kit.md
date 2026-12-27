# The kit

`people.jpg` and `places.jpg` show most of this. `example/` is a complete 52-second film (`python3 lines.py`, then `story.py`, then `score.py`).

## Scenes (`film.py`)
```python
class Night(Scene):
    dur = 8.0
    note = ('మేడ', 'The roof', 'a little later', 'mats, pillows, one lantern', 'te')   # own word, title, date, small line, script ('hi' or 'te')
    shots = [(0, (560,560,1.18), (660,560,1.22), ''), (3.9, (640,640,1.65), (640,630,1.80), 'd')]   # start, camera from, camera to (centre x, y, zoom), 'c' cut / 'd' dissolve
    lines = [Line(.9, 'They took the mats.', 'v/3.wav')]                                  # Line(at, caption, wav, dur, cut=(from,to), own='మాట', font='te')
    cues  = {'power': 7.8}                                                                # shared with the score
    def back(s,t): return terrace(t)
    def people(s,t): return sitting('grandmother', 640, 730, 1.06, 'lap', smile=1)
    def front(s,t): return ''                                                             # nearer than the people
    def light(s,t): return ((.34,.38,.58), [(230,250,560,.55,'#a9bcff')])                 # or None for plain daylight
```
- A caption that changes at a pause: `Line(1.0, [(0,'The first thing I saw'), (3.0,'was a hand.')], 'v/1.wav')`.
- One clip used in pieces: `cut=(3.0, 6.4)`.
- Different places or people per shot: override `view(s, i, t)` and return `(back, people, front, light)`.
- `Card`: a drawing straight on the page. `art(t)` returns `(svg, (x,y,w,h))`; `title=(big, small)`; `fresh=True` lets the pen draw it in (first page only).
- `Film([...], 'wide')` is 1920x1080, `'tall'` is 1080x1920. Finish with `if __name__=='__main__': main(film)`: scenes render as separate processes.
- Everything is a function of `t` (seconds into the scene). No global counters, no unseeded random.

## People (`cast.py`)
`sitting(name,x,y,k,style,...)`, `standing(name,x,y,k,...)`, `fromback(name,x,y,k)`, `asleep(name,x,y,k,sheet,flip)`, `hanging(...)`; `x,y` is the floor under them, `k` the size (children about 1.0 near the front, adults .85 to .92 on the cot).
- Names: boy girl cousin little father mother grandmother grandfather uncle aunt neighbour oldneighbour neighbourwoman visitor. `add_person('nurse','woman','#f4f1ea','#f7f4ee',1,hs='bunlow')` makes a new one; the shirt colour is their identity and must be unique.
- On the cot: `sitting('father',640,560,.9,floor=False)`; seats at x 500 to 760. In the chair: `chair(x,y,k)+sitting(...,y-38*k,.9*k,floor=False,cot=False)+chair(x,y,k,True)`.
- Styles: knees lap chin back kneeup side (floor); thigh fold edge lap (cot).
- `smile` -1..2 (above 1.6 laughs), `look` -2..2, `up` -1..1, `tilt` degrees, `arms` 0..1, `talk` 0..2, `blink` 0..1, `hug=True`, `hands=[(x,y),(x,y)]` in world units, `rh`/`lh` for standing people in units from the feet (shoulder height about -230, reach about 100).
- Springs smooth everything: set the pose you want at `t` and they get there late, like people. Move `x` over time and a standing person walks, or runs when it is fast.

## Places (`places.py`)
`room(when, clock, calendar, fan, curtain, blackout)`, `MAT`, `tubelight(0..1)`, `fan_at(turn, blur)`; `terrace(t, 'night'|'dawn'|'day')`, `mat(x,y,w,h,colour)`; `lane(t, x, lit, landmark)` (3200 wide, use it in a `Card`, pan by moving the viewbox); `house win door tree lamp pole aerial cycle rickshaw cow crow pot washing muggu charminar chair slipper lantern transistor handfan stars`. Add `DEF2` once at the front of any new place that uses their gradients.

## Sound (`sound.py`)
`m.room(kind,a,b)`, `m.tune(t,notes,beat,g,inst)`, `m.play(sound,t,g)` for music, `m.fx(sound,t,g,pan)` for effects, `m.cue(name)`, `m.finish('sound.wav')`. Sounds: click powerdown fanhum steps crickets crow koel dog cyclebell bell cooker rain static muffled swell pluck flute pad drone drum.

## Looking
`story.py still 3.2 14` (moments), `one 14` (full size), `sheet` (every shot), `render [n ...]`, `join wav mp4`; `check.py film.mp4`; `voice.py say | pauses | hear`.
