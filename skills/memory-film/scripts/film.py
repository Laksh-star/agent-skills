"""Build a film from scenes. Every scene renders on its own, so scenes can run side by side.

    python3 story.py still 3.2 14.0      look at moments (seconds in the finished film)
    python3 story.py sheet               one frame per shot of the whole film
    python3 story.py render [n n ...]    all scenes, or only these; two at a time
    python3 story.py join sound.wav out.mp4
"""
import sys, os, subprocess, json, math, numpy as np, cv2
import ink, cast as CA
from ink import *
SOAK = 1.0                                              # seconds a new scene takes to soak in
class Line:
    """something spoken. at: seconds into the scene. text: a caption, or [(seconds into the clip, caption), ...] when it changes at a pause"""
    def __init__(s, at, text, wav=None, dur=None, cut=(0, None), own='', font='te'): s.at, s.text, s.wav, s.cut, s.own, s.font = at, text, wav, cut, own, font; s.dur = dur or clip_len(wav, cut)
    def parts(s):
        q = s.text if isinstance(s.text, list) else [(0, s.text)]; return [(s.at+a, (s.at+q[i+1][0]) if i+1 < len(q) else s.at+s.dur+.35, c) for i, (a, c) in enumerate(q)]
def clip_len(wav, cut):
    if not wav: return 2.5
    import soundfile as sf; i = sf.info(wav); d = i.frames/i.samplerate; return (cut[1] or d)-cut[0]
class Scene:
    """A place, people in it, a camera and words. Times are seconds into the scene. The drawing world is 1200 wide, 900 high."""
    dur = 8.; note = None                               # the margin: (word in its own script, name, date, small line[, script 'hi' or 'te'])
    shots = [(0, (600, 470, 1.10), (600, 462, 1.20), '')]   # (starts, camera from, camera to, 'c' cut or 'd' dissolve); camera = centre x, centre y, zoom
    lines = ()
    cues = {}                                           # moments the sound needs too, e.g. {'power': 7.8}; use s.cues['power'] in the drawing and m.cue('power') in the score
    def back(s, t): return ''
    def people(s, t): return ''
    def front(s, t): return ''
    def light(s, t): return None                        # or ((r, g, b) left in the dark, [(x, y, radius, strength, '#colour'), ...])
    def view(s, i, t): return s.back(t), s.people(t), s.front(t), s.light(t)   # override to show something else in shot i
    def draw(s, t, f):
        i = max([j for j, q in enumerate(s.shots) if q[0] <= t+1e-6] or [0]); X = .7
        def one(j):
            a = s.shots[j][0]; b = s.shots[j+1][0] if j+1 < len(s.shots) else s.dur; u = min(1.15, max(-.15, (t-a)/(b-a))); return picture(*s.view(j, t)[:3], tuple(lr(p, q, u) for p, q in zip(s.shots[j][1], s.shots[j][2])), f, s.view(j, t)[3])
        a = one(i)
        if i > 0 and s.shots[i][3] == 'd' and t < s.shots[i][0]+X/2: w = ss(-X/2, X/2, t-s.shots[i][0]); a = cv2.addWeighted(one(i-1), 1-w, a, w, 0)
        if i+1 < len(s.shots) and s.shots[i+1][3] == 'd' and t > s.shots[i+1][0]-X/2: w = ss(-X/2, X/2, t-s.shots[i+1][0]); a = cv2.addWeighted(a, 1-w, one(i+1), w, 0)
        pg = ink.PAPER.copy(); pg[ink.PY:ink.PY+ink.PH, ink.PX:ink.PX+ink.PW] = a
        if s.note: letter(pg, ink.note(*s.note))
        return pg
    def words(s, pg, t):
        for ln in s.lines:
            for a, b, c in ln.parts():
                if a <= t < b: letter(pg, caption(c, ln.own, ln.font), min(1, (t-a)/.15+.1)*(1-ss(b-.15, b, t)))
        return pg
    def page(s, t, f): return s.words(s.draw(t, f), t)
class Card(Scene):
    """a drawing straight on the page: openings, chapters, endings. Give art(t) -> (svg, viewbox) and title=(big, small).
    A wide drawing on a tall page is placed in a band across it. Override letters(pg, t) for anything else."""
    title = None; at = (1., 1.6); size = 104; fresh = False                           # fresh: the pen draws it in from blank paper (use for the first page only)
    def art(s, t): raise NotImplementedError
    def letters(s, pg, t):
        if not s.title: return pg
        tall = ink.H > ink.W; big, small = s.title; y = 1330 if tall else 700; w = big.split(); z = s.size; O = [big]
        if tall and len(big) > 16: k = min(range(1, len(w)), key=lambda i: abs(len(' '.join(w[:i]))-len(' '.join(w[i:])))); O = [' '.join(w[:k]), ' '.join(w[k:])]
        for j, q in enumerate(O): letter(pg, tx(ink.W/2, y+j*z*1.08, q, z, 'bold'), ss(s.at[0], s.at[0]+.6, t))
        return letter(pg, tx(ink.W/2, y+(len(O)-1)*z*1.08+z*.78, small, 44, 'en', RED), ss(s.at[1], s.at[1]+.6, t)) if small else pg
    def draw(s, t, f): v, vb = s.art(t); h = round(ink.W*vb[3]/vb[2]); pg = sketch(ink.PAPER.copy(), v, vb, f, None if abs(h-ink.H) < 40 else (0, 420, ink.W, h), ss(-.7, 1.9, t) if s.fresh and t < 1.9 else 1, .95*ss(.7, 2.6, t) if s.fresh else .95); return s.letters(pg, t)
class Film:
    def __init__(s, scenes, layout='wide', out='seg'):
        ink.setup(layout); s.sc = scenes; s.dir = out; s.start = []; T = 0
        for q in scenes: q.dur = round(q.dur*FP)/FP; s.start.append(T); T += q.dur
        s.dur = T; s._last = {}
    def _run(s, i, a, b, draw=False):
        """bring the springs to frame b by acting the scene from frame a, without painting"""
        CA.SC = i+1
        for f in range(a, b): CA.CLK = f/FP; s.sc[i].view(0, f/FP) if not isinstance(s.sc[i], Card) else s.sc[i].art(f/FP)
    def _paint(s, i, k): CA.SC = i+1; CA.CLK = k/FP; return s.sc[i].page(k/FP, round(s.start[i]*FP)+k)
    def last(s, i):
        if i not in s._last: keep = dict(CA.ST); CA.ST.clear(); n = round(s.sc[i].dur*FP); s._run(i, 0, n-1); s._last = {i: s._paint(i, n-1)}; CA.ST.clear(); CA.ST.update(keep)
        return s._last[i]
    def frame(s, i, k):
        pg = s._paint(i, k)
        if i > 0 and k/FP < SOAK: pg = soak(s.last(i-1), pg, k/FP, SOAK)
        return pg
    def at(s, T):
        i = max(j for j, a in enumerate(s.start) if a <= T+1e-6); k = min(round((T-s.start[i])*FP), round(s.sc[i].dur*FP)-1); CA.ST.clear(); s._run(i, max(0, k-40), k); return s.frame(i, k)
    def render(s, i):
        o = f'{s.dir}/{i:02d}.mp4'; os.makedirs(s.dir, exist_ok=True); CA.ST.clear()
        p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{ink.W}x{ink.H}', '-r', str(FP), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-threads', '1', o+'.tmp.mp4'], stdin=subprocess.PIPE)
        for k in range(round(s.sc[i].dur*FP)): p.stdin.write(s.frame(i, k).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace(o+'.tmp.mp4', o); print('scene', i, 'done', flush=True)
    def timeline(s):
        """what the sound needs: every line with its time in the finished film"""
        return dict(dur=s.dur, starts=s.start, cues={k: s.start[i]+v for i, q in enumerate(s.sc) for k, v in q.cues.items()}, lines=[dict(t=s.start[i]+l.at, wav=l.wav, cut=list(l.cut), dur=l.dur, text=' '.join(c for _, _, c in l.parts()), caps=[[s.start[i]+a, c] for a, _, c in l.parts()]) for i, q in enumerate(s.sc) for l in q.lines])
def tile(ims, cols, path):
    while len(ims) % cols: ims.append(ims[0]*0)
    cv2.imwrite(path, np.vstack([np.hstack(ims[i:i+cols]) for i in range(0, len(ims), cols)]))
def main(film):
    a = sys.argv[1:] or ['sheet']; json.dump(film.timeline(), open('timeline.json', 'w'), indent=1, ensure_ascii=False); z = .5 if ink.W > ink.H else .4
    small = lambda g: cv2.resize(g, None, fx=z, fy=z, interpolation=cv2.INTER_AREA)
    if a[0] == 'still': tile([small(film.at(float(t))) for t in a[1:]], 2 if ink.W > ink.H else 5, 'look.png'); print('look.png')
    elif a[0] == 'one': cv2.imwrite('look.png', film.at(float(a[1]))); print('look.png')
    elif a[0] == 'sheet':
        T = [film.start[i]+x for i, q in enumerate(film.sc) for j, h in enumerate(q.shots if not isinstance(q, Card) else [(0,)]) for x in [min(q.dur-.1, (h[0]+(q.shots[j+1][0] if not isinstance(q, Card) and j+1 < len(q.shots) else q.dur))/2)]]; print('times', [round(t, 1) for t in T]); tile([small(film.at(t)) for t in T], 3 if ink.W > ink.H else 6, 'look.png')
    elif a[0] == 'render':
        ids = [int(x) for x in a[1:]] or list(range(len(film.sc))); run = []
        if len(ids) == 1: return film.render(ids[0])
        for i in sorted(ids, key=lambda i: -film.sc[i].dur):
            while len([p for p in run if p.poll() is None]) >= max(1, (os.cpu_count() or 2)): run[0].poll(); __import__('time').sleep(.5)
            run.append(subprocess.Popen([sys.executable, sys.argv[0], 'render', str(i)]))
        bad = [p for p in run if p.wait()]; print('failed' if bad else 'all scenes done', len(bad) or '')
    elif a[0] == 'join':
        open('list.txt', 'w').write(''.join(f"file '{film.dir}/{i:02d}.mp4'\n" for i in range(len(film.sc)))); wav, out = a[1], a[2]
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'list.txt', '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', out], check=True); print(out)
    else: print(__doc__)
