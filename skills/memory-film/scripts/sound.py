"""Sound made in code: a small band, the sounds of a house, and a mix that never drops out at a cut.

    m = Mix(json.load(open('timeline.json')))        # length, scene starts, spoken lines
    m.room('night', 0, m.dur)                        # the air: 'room' 'night' 'rain' 'street'. Overlap them; never leave a hole
    m.tune(0.5, 'S - G P | N P G - | S', .42)        # music
    m.fx(crow(), 31.2, .2, pan=.5)
    m.finish('sound.wav')"""
import json, math, subprocess, re, numpy as np, soundfile as sf
from fractions import Fraction
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
from scipy.ndimage import minimum_filter1d, uniform_filter1d
SR = 48000; rng = np.random.RandomState(7)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def tt(d): return np.arange(int(d*SR))/SR
def nz(d): return rng.randn(int(d*SR))
def ir(d, f): n = int(d*SR); h = lp(rng.randn(n)*np.exp(-np.arange(n)/SR/(d/5)), f); return h/np.sqrt((h**2).sum())
ROOM, OPEN = ir(.45, 4200), ir(1.1, 2400)
def wet(x, h=ROOM, w=.2): y = fftconvolve(x, h); y[:len(x)] = y[:len(x)]*w+x*(1-w); y[len(x):] *= w; return y
def load(path, cut=(0, None), rate=1.):
    x, sr = sf.read(path); x = x if x.ndim == 1 else x.mean(1); x = x[int(cut[0]*sr):int(cut[1]*sr) if cut[1] else None]; f = Fraction(SR/sr/rate).limit_denominator(400); return resample_poly(x, f.numerator, f.denominator)
# ---- the band
SCALE = {'s': .5, 'r': 9/16, 'R,': 9/16, 'g': 5/8, 'm': 2/3, 'p': 3/4, 'd': 5/6, 'n': 15/16, 'S': 1, 'R': 9/8, 'G': 5/4, 'M': 4/3, 'P': 3/2, 'D': 5/3, 'N': 15/8, 'S*': 2, 'R*': 9/4, 'G*': 5/2, 'P*': 3}
_pl = {}
def pluck(f, d=1.4, b=.5):
    if (f, d, b) not in _pl:
        p = int(SR/f); buf = lp(np.random.RandomState(int(f)).randn(p+400), 5200*b+800)[400:]; o = []
        for _ in range(int(d*SR)//p+1): o.append(buf); buf = .4985*(buf+np.roll(buf, -1))
        x = np.concatenate(o)[:int(d*SR)]; x[-900:] *= np.linspace(1, 0, 900); _pl[(f, d, b)] = x/np.abs(x).max()
    return _pl[(f, d, b)]
def flute(f, d): t = tt(d); e = np.clip(t/.07, 0, 1)*np.clip((d-t)/.16, 0, 1); ph = np.cumsum(f*(1+.005*np.sin(2*np.pi*5.1*t)*np.clip(t*3-.6, 0, 1)))/SR; return (np.sin(2*np.pi*ph)+.2*np.sin(4*np.pi*ph)+.05*bp(nz(d), f*.8, min(f*2.5, 20000)))*e
def pad(fs, d): t = tt(d); e = np.clip(t/1., 0, 1)*np.clip((d-t)/1., 0, 1); return lp(sum(np.sin(2*np.pi*f*q*t+i)*a for i, f in enumerate(fs) for q, a in((1, 1), (2.003, .35), (3.001, .12))), 1800)*e/len(fs)
def drone(f, d): t = tt(d); x = sum(np.sin(2*np.pi*f*r*k*t+k*r)*a/k*(1+.4*np.sin(2*np.pi*(.17+.05*k)*t+r)) for r, a in((.5, .8), (.75, .6), (1, 1)) for k in range(1, 7)); return lp(x, 2200)*np.clip(t/2, 0, 1)*np.clip((d-t)/2, 0, 1)/4
def drum(f=95, d=.32): t = tt(d); return np.sin(2*np.pi*(f*t+2.2*(1-np.exp(-t*40))))*np.exp(-t*15)
def bell(f=880, d=2.5): t = tt(d); return sum(np.sin(2*np.pi*f*r*t)*np.exp(-t*z)*a for r, z, a in((1, 1.6, 1), (2.02, 2.6, .5), (2.74, 3.8, .35), (4.1, 6, .2)))/2
# ---- a house and a lane
def click():                                               # a switch, a knob, a latch
    t = tt(.35); x = np.sin(2*np.pi*78*t)*np.exp(-t*22)
    for d, a in((0, 1), (.052, .75)): k = int(d*SR); m = len(t)-k; u = np.arange(m)/SR; x[k:] += a*(bp(rng.randn(m), 900, 5200)*np.exp(-u*130)*2.4+sum(np.sin(2*np.pi*f*u)*np.exp(-u*z)*.22 for f, z in((1240, 60), (2310, 80), (3480, 110))))
    return x*.6
def powerdown(d=2.2): t = tt(d); f = 95*np.exp(-t*1.3)+14; return (np.sin(2*np.pi*np.cumsum(f)/SR)+.4*np.sin(4*np.pi*np.cumsum(f)/SR))*np.exp(-t*1.5)*np.clip(t/.02, 0, 1)
def fanhum(turns): """turns: fan speed 0..1 for every sample"""; ph = np.cumsum(.8+3.4*turns)/SR*3; n = len(turns); return (bp(rng.randn(n), 110, 620)*(.55+.45*np.sin(2*np.pi*ph))+.10*np.sin(2*np.pi*100*np.arange(n)/SR))*turns
def steps(n=8, gap=.27, hard=1.): x = np.zeros(int((n*gap+.4)*SR)); return _put(x, [(i*gap+rng.uniform(-.02, .02), bp(nz(.16), 90, 700*hard)*np.exp(-tt(.16)*34)*rng.uniform(.7, 1)) for i in range(n)])
def _put(x, L):
    for t, y in L: i = max(0, int(t*SR)); y = y[:len(x)-i]; x[i:i+len(y)] += y
    return x
def crickets(d):
    t = tt(d); x = np.zeros(len(t))
    for f, r, p, a in((4300, 2.1, 0, 1), (4750, 1.7, .4, .7), (3900, 2.6, .8, .5)): x += np.sin(2*np.pi*f*t)*np.clip(np.sin(2*np.pi*r*t+p*6), 0, 1)**2*(.5+.5*np.sin(2*np.pi*34*t))*a
    return x*.35
def crow(n=3): x = np.zeros(int((n*.42+.4)*SR)); return _put(x, [(i*.42, (lambda t: np.tanh(3*np.sin(2*np.pi*np.cumsum(620-260*t/.26+40*np.sin(2*np.pi*70*t))/SR)+bp(rng.randn(len(t)), 500, 2600)*1.2)*np.sin(np.pi*t/.26)**.6)(tt(.26))*.5) for i in range(n)])
def koel(n=3): x = np.zeros(int((n*.8+.6)*SR)); return _put(x, [(i*.8, (lambda t: np.sin(2*np.pi*np.cumsum(820+(520+i*70)*np.clip(t/.32, 0, 1)**1.5)/SR)*np.sin(np.pi*t/.42)**.7)(tt(.42))*.5) for i in range(n)])
def dog(n=2): x = np.zeros(int((n*.5+.4)*SR)); return _put(x, [(i*.45, (lambda t: np.tanh(4*np.sin(2*np.pi*np.cumsum(330-160*t/.16)/SR)+bp(rng.randn(len(t)), 300, 1800))*np.exp(-t*16)*np.clip(t/.008, 0, 1))(tt(.2))*.5) for i in range(n)])
def cyclebell(): x = np.zeros(int(1.6*SR)); return _put(x, [(i*.085, bell(2350, .8)*.5) for i in range(6)])
def cooker(d=1.5): t = tt(d); e = np.clip(t/.25, 0, 1)*np.clip((d-t)/.35, 0, 1); f = 2150+260*np.clip(t/.4, 0, 1)+18*np.sin(2*np.pi*11*t); return lp((np.sin(2*np.pi*np.cumsum(f)/SR)*.5+bp(nz(d), 2000, 7000)*.9)*e, 3600)
def rain(d): return bp(nz(d), 700, 8000)*.35+bp(nz(d), 150, 500)*.3
def static(d): x = nz(d); return bp(x*(1+2*(rng.rand(len(x)) > .9996)), 900, 7000)*.4
def muffled(paths, d, f=520):
    """voices heard through a wall or a ceiling, made from any speech clips; the words cannot be made out"""
    x = np.zeros(int(d*SR))
    for i, p in enumerate(paths): y = load(p, rate=1+.09*(i % 4-1.5)); y = lp(y/np.abs(y).max(), f, 4); _put(x, [(q, y) for q in np.arange(i*.63, d, len(y)/SR+.5+.31*i)])
    return x
def swell(x, a=.6, b=.6): n = len(x); t = np.arange(n)/SR; return x*np.clip(t/a, 0, 1)*np.clip((n/SR-t)/b, 0, 1)
class Mix:
    BASE = 220.                                            # S. 196 is warmer, 247 brighter
    def __init__(s, tl): s.tl = tl; s.dur = tl['dur']; s.n = int(s.dur*SR); s.mus = np.zeros((s.n, 2)); s.sfx = np.zeros((s.n, 2)); s.air = np.zeros((s.n, 2)); s.start = tl['starts']
    def cue(s, name): return s.tl['cues'][name]
    def _add(s, B, x, t, g, pan):
        i = int(t*SR)
        if i < 0: x = x[-i:]; i = 0
        x = x[:max(0, s.n-i)]; a = (pan+1)*np.pi/4; B[i:i+len(x), 0] += x*g*np.cos(a)*1.41; B[i:i+len(x), 1] += x*g*np.sin(a)*1.41
    def fx(s, x, t, g=.3, pan=0., space=ROOM, w=.2): s._add(s.sfx, wet(x, space, w), t, g, pan)
    def play(s, x, t, g=.2, pan=0., w=.25): s._add(s.mus, wet(x, ROOM, w), t, g, pan)
    def room(s, kind, a, b, g=1.):
        """the air of a place, from a to b (it fades over .7 s at each end: start and stop it .5 s outside the cut so that places overlap)"""
        d = b-a; t = tt(d)
        for ch in(0, 1):
            x = bp(nz(d), 90, 620)*(1+.3*np.sin(2*np.pi*.4*t))*.010
            if kind in('night', 'street'): x = bp(nz(d), 140, 1400)*(1+.35*np.sin(2*np.pi*.13*t+ch))*.009
            if kind == 'night': x = x+crickets(d)*(.020 if ch else .015)
            if kind == 'rain': x = x+rain(d)*.05
            x = swell(x, .7, .7)*g; i = max(0, int(a*SR)); x = x[max(0, -int(a*SR)):][:s.n-i]; s.air[i:i+len(x), ch] += x
    def tune(s, t0, notes, beat, g=.10, inst='pluck', base=None, pan=-.15, hold=1.5):
        """notes: S R G M P D N, lower octave s r g m p d n, upper S* R* G* P*; '-' rests one beat, '_' holds the note on, '|' is ignored.
        Kafi, Yaman and the rest: change SCALE['G'] = 6/5 and so on before you start."""
        q = [c for c in notes.split() if c != '|']; B = base or s.BASE
        for i, c in enumerate(q):
            if c in '-_': continue
            k = 1
            while i+k < len(q) and q[i+k] == '_': k += 1
            f = B*SCALE[c]; t = t0+i*beat+rng.uniform(-.008, .008); v = g*rng.uniform(.86, 1.05)
            if inst == 'pluck': s.play(pluck(f, hold+k*beat*.5), t, v, pan)
            elif inst == 'flute': s.play(flute(f*2, k*beat*1.12), t, v*.55, pan, .35)
            elif inst == 'bell': s.play(bell(f*4, 1.6), t, v*.3, pan, .4)
    def finish(s, path='sound.wav', duck=.74, fade=.9):
        """voice on top, everything else steps back for it; -16 LUFS, peak about -2 dB"""
        t = np.arange(s.n)/SR; d = np.ones(s.n); d2 = np.ones(s.n); seg = lambda a, b, f: np.clip((t-a)/f, 0, 1)*np.clip((b-t)/f, 0, 1)
        for l in s.tl['lines']:
            if l['wav']: q = seg(l['t']-.08, l['t']+l['dur']+.05, .2); d -= duck*q; d2 -= .5*q
        M = s.mus*np.maximum(.26, d)[:, None]+s.sfx*np.maximum(.42, d2)[:, None]+s.air; bed = M.mean(1).copy()
        for l in s.tl['lines']:
            if not l['wav']: continue
            x = load(l['wav'], l['cut']); x = bp(x, 75, 15000); x = x+.18*bp(x, 2200, 5200); r = np.sqrt((x[np.abs(x) > .02*np.abs(x).max()]**2).mean()); x *= .155/r; k = int(.025*SR); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k)
            i = int(l['t']*SR); b = np.sqrt((bed[i:i+len(x)]**2).mean()+1e-12); print(f"{l['text'][:44]:46s} {20*np.log10(.155/b):5.1f} dB above the rest"); s._add(M, wet(x, ROOM, .06), l['t'], 1/1.0, 0)
        k = int(fade*SR); M[-k:] *= np.linspace(1, 0, k)[:, None]; sf.write(path, M*.5, SR, subtype='FLOAT'); lu = loudness(path)[0]; M *= .5*10**((-15.9-lu)/20)
        p = np.abs(M).max(1); g = np.minimum(1, .60/np.maximum(p, 1e-6)); n = int(.004*SR); g = uniform_filter1d(minimum_filter1d(g, 2*n+1), 2*n+1); M *= np.minimum(1, g)[:, None]; sf.write(path, M, SR, subtype='PCM_24')
        h = SR//10; e = [20*np.log10(np.sqrt((M[q:q+h]**2).mean())+1e-9) for q in range(SR//2, s.n-SR, h)]; print('quietest tenth of a second: %.0f dB at %.1f s (keep above -50)' % (min(e), .5+e.index(min(e))*.1)); return path
def loudness(path): o = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+)', o)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+|-inf)', o)[-1])
