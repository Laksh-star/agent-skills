"""python3 check.py film.mp4   length, blank paper, dead sound, loudness, captions, and a contact sheet of every join (joins.png)"""
import sys, json, re, subprocess, numpy as np, cv2, soundfile as sf
from sound import loudness
if len(sys.argv) < 2 or sys.argv[1] in ('-h', '--help'): print(__doc__); sys.exit()
F = sys.argv[1]; tl = json.load(open('timeline.json')); c = cv2.VideoCapture(F); W, H = int(c.get(3)), int(c.get(4)); i = 0; bl = []; s = None; J = []; want = {round((a+u)*25) for a in tl['starts'][1:] for u in(.3, .5)}; bad = []
while c.grab():
    if i in want: J.append(cv2.resize(c.retrieve()[1], None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA))
    if i % 5 == 0:
        g = cv2.cvtColor(cv2.resize(c.retrieve()[1], (320, 180), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(float); e = g.std() < 12
        if e and s is None: s = i/25
        if not e and s is not None: bl.append((s, round(i/25-s, 1))); s = None
    i += 1
say = lambda ok, t: (print('ok ' if ok else '?? ', t), None if ok else bad.append(t))
say(abs(i-round(tl['dur']*25)) <= 1, f'{i} frames, {i/25:.1f} s (planned {tl["dur"]:.1f})'); say(all(a < .3 for a, _ in bl), f'nearly blank paper: {bl or "none"}')
lu, pk = loudness(F); say(-17 < lu < -15, f'loudness {lu} LUFS (aim -16)'); say(pk <= -1, f'peak {pk} dB (keep under -1)')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', F, '-ac', '1', '-ar', '16000', '/tmp/_c.wav'], check=True); x, sr = sf.read('/tmp/_c.wav'); h = sr//10; e = [20*np.log10(np.sqrt((x[k:k+h]**2).mean())+1e-9) for k in range(sr//2, len(x)-sr, h)]; dead = [round(.5+k*.1, 1) for k, v in enumerate(e) if v < -50]; say(not dead, f'dead sound at {dead}' if dead else f'sound never drops out (quietest {min(e):.0f} dB)')
for l in tl['lines']:
    n = len(l['text']); say(n/max(.1, l['dur']+.35) < 21, f'readable: {l["text"][:50]!r} {n/(l["dur"]+.35):.0f} letters a second') if n/max(.1, l['dur']+.35) >= 21 else None
    if l['wav']: k = [a for a in tl['starts'] if a <= l['t']][-1]; q = [a for a in tl['starts'] if a > k]; end = q[0] if q else tl['dur']; say(l['t']+l['dur'] < end+.05, f'line runs past its scene: {l["text"][:40]!r}') if l['t']+l['dur'] >= end+.05 else None
if J:
    n = 6 if W > H else 10
    while len(J) % n: J.append(J[0]*0)
    cv2.imwrite('joins.png', np.vstack([np.hstack(J[k:k+n]) for k in range(0, len(J), n)])); print('look at joins.png')
print('all clear' if not bad else f'{len(bad)} to fix'); sys.exit(bool(bad))
