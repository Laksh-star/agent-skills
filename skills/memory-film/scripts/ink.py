"""The look: warm paper, a wobbling pen, colour washed in, and pictures that soak into each other.
Everything here works on BGR uint8 images. Call setup('wide') or setup('tall') once before drawing."""
import math, random, numpy as np, cv2, pyvips
import cast as CA
from cast import ss, lr, cl
cv2.setNumThreads(1)
FP = 25
INK = (44, 38, 46)                       # the pen (BGR)
PAPER_BGR = (205, 229, 242)
LAYOUT = {                               # page size, and where the 4:3 picture sits on it
    'wide': dict(W=1920, H=1080, PX=440, PY=34, PW=1160, PH=870, cap=990, cap2=1052, size=53, cx=1020, note='left'),
    'tall': dict(W=1080, H=1920, PX=30, PY=530, PW=1020, PH=765, cap=1440, cap2=1522, size=58, cx=540, note='top'),
}
L = None

# ---------------------------------------------------------------- pixels
def mix8(a, b, A): return cv2.add(cv2.multiply(a, cv2.bitwise_not(A), scale=1/255.), cv2.multiply(b, A, scale=1/255.))
def over(dst, src, op=1.):
    """lay a BGRA drawing (premultiplied by nothing) on a BGR image, in place"""
    al = src[:, :, 3]; ys = np.where(al.any(1))[0]
    if len(ys) == 0 or op <= .01: return dst
    y1, y2 = ys[0], ys[-1]+1; xs = np.where(al[y1:y2].any(0))[0]; x1, x2 = xs[0], xs[-1]+1
    s = src[y1:y2, x1:x2]; A = cv2.merge([s[:, :, 3]]*3)
    if op < 1: A = cv2.convertScaleAbs(A, alpha=op)
    D = dst[y1:y2, x1:x2]; D[:] = mix8(D, np.ascontiguousarray(s[:, :, :3]), A); return dst
def raster(svg, vb, w, h):
    """SVG text -> BGRA; vb is the viewBox (x, y, w, h)"""
    d = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb[0]:.3f} {vb[1]:.3f} {vb[2]:.3f} {vb[3]:.3f}" width="{w}" height="{h}">{CA.DEFS}{svg}</svg>'
    im = pyvips.Image.svgload_buffer(d.encode(), unlimited=True)
    if im.bands == 3: im = im.bandjoin(255)
    n = np.ndarray(buffer=im.write_to_memory(), dtype=np.uint8, shape=(im.height, im.width, im.bands)); return n[:, :, [2, 1, 0, 3]].copy()
def noise(w, h, s, seed):
    r = np.random.RandomState(seed); n = r.rand(int(h/s)+3, int(w/s)+3).astype(np.float32); return cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)
def paper(w, h):
    n = .5*noise(w, h, 3, 1)+.3*noise(w, h, 40, 2)+.2*noise(w, h, 220, 3); p = np.empty((h, w, 3), np.float32); p[:] = PAPER_BGR; p *= (.955+.075*n)[:, :, None]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); v = np.hypot(xx/w-.5, yy/h-.5); p *= (1-.30*np.clip(v-.42, 0, 1)**1.3)[:, :, None]; return np.clip(p, 0, 255).astype(np.uint8)

# ---------------------------------------------------------------- the pen
class Pen:
    """traces a flat drawing: contours, then hatching where the colour is dark; three wobbles, changed every 7 frames"""
    def __init__(s, w, h):
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); s.f = []
        for k in range(3): s.f.append((xx+(noise(w, h, 64, 20+k)-.5)*4.2+(noise(w, h, 17, 60+k)-.5)*1.3, yy+(noise(w, h, 64, 40+k)-.5)*4.2+(noise(w, h, 17, 70+k)-.5)*1.3))
        wob = (noise(w, h, 60, 71)-.5)*14; s.hx = []
        for ang, p in ((math.radians(52), 10.5), (math.radians(-38), 11)): d = (xx*math.cos(ang)+yy*math.sin(ang)+wob)/p; s.hx.append((np.abs((d % 1)-.5)*2*255).astype(np.uint8))
        s.n = np.clip(.55*noise(w, h, 90, 5)+.3*noise(w, h, 28, 6)+.15*noise(w, h, 7, 7), 0, 1); s.sw = (.62*xx/w+.38*s.n).astype(np.float32); s.var = np.clip((noise(w, h, 44, 301)-.42)*3.2, 0, 1).astype(np.float32)
    def ink(s, flat, f):
        g = cv2.morphologyEx(flat, cv2.MORPH_GRADIENT, np.ones((2, 2), np.uint8)); e = cv2.max(cv2.max(g[:, :, 0], g[:, :, 1]), g[:, :, 2]); e = cv2.convertScaleAbs(cv2.subtract(e, 16), alpha=4.2)
        g = cv2.GaussianBlur(cv2.cvtColor(flat, cv2.COLOR_BGR2GRAY), (0, 0), 1.2)
        h1 = cv2.convertScaleAbs(cv2.subtract(cv2.convertScaleAbs(cv2.subtract(np.full_like(g, 128), g), alpha=1.7), s.hx[0]), alpha=3.2)
        h2 = cv2.convertScaleAbs(cv2.subtract(cv2.convertScaleAbs(cv2.subtract(np.full_like(g, 86), g), alpha=3.4), s.hx[1]), alpha=3.2)
        fx, fy = s.f[(f//7) % 3]; e = cv2.remap(e, fx, fy, cv2.INTER_LINEAR); e = cv2.max(e, (cv2.dilate(e, np.ones((2, 2), np.uint8))*s.var).astype(np.uint8)); return e, cv2.remap(cv2.max(h1, h2), fx, fy, cv2.INTER_LINEAR)
    def reveal(s, u, soft=.16, m=None): return np.clip((u*(1+soft)-(s.sw if m is None else m))/soft, 0, 1)
def lay_ink(img, e, h, op_e=.92, op_h=.55):
    d = cv2.max(cv2.convertScaleAbs(e, alpha=op_e), cv2.convertScaleAbs(h, alpha=op_h)); return mix8(img, np.full_like(img, INK), cv2.merge([d]*3))

# ---------------------------------------------------------------- the page
def setup(kind='wide'):
    global L, W, H, PX, PY, PW, PH, PAPER, P, PF, EDGE, EDGE8, BORD, GRAM, LUTG, LUTD, BLOOM, xxp
    L = LAYOUT[kind]; W, H, PX, PY, PW, PH = (L[k] for k in('W', 'H', 'PX', 'PY', 'PW', 'PH'))
    PAPER = paper(W, H); P = Pen(PW, PH); PF = None
    yy, xxp = np.mgrid[0:PH, 0:PW].astype(np.float32); ed = np.minimum(np.minimum(xxp, PW-1-xxp), np.minimum(yy, PH-1-yy)); ed = ed-(noise(PW, PH, 190, 81)-.2)*13+(noise(PW, PH, 40, 83)-.5)*3
    EDGE = np.clip((ed-3)/5, 0, 1); EDGE8 = (EDGE*255).astype(np.uint8); BORD = np.clip(1-np.abs(ed-5)/2., 0, 1)*np.clip(noise(PW, PH, 50, 82)*1.6, .35, 1)
    GRAM = np.clip(.90+.14*noise(PW, PH, 2.2, 91)+.06*(noise(PW, PH, 60, 92)-.5), 0, 1.1)
    LUTG = np.array([min(255, 255*(.045+.985*(i/255)**.66)) for i in range(256)], np.uint8); LUTD = np.array([min(255, 255*(.02+.985*(i/255)**.92)) for i in range(256)], np.uint8)
    n = np.clip(.62*noise(W, H, 420, 11)+.26*noise(W, H, 130, 12)+.12*noise(W, H, 34, 13), 0, 1); q = np.sort(n.ravel())[::997]; BLOOM = np.interp(n, q, np.linspace(0, 1, len(q))).astype(np.float32)   # where the wet paint gets to first
def pagepen():
    global PF
    if PF is None: PF = Pen(W, H)
    return PF

# ---------------------------------------------------------------- light, then watercolour
def light(img, amb=(1, 1, 1), glows=(), cur=(0, 0, 1200, 900)):
    """amb: how much red, green, blue is left where no light falls. glows: (x, y, radius, strength, '#colour') in the drawing's own units"""
    if amb == (1, 1, 1) and not glows: return img
    q = 4; h, w = img.shape[:2]; yy, xx = np.mgrid[0:h//q+1, 0:w//q+1].astype(np.float32); ux = cur[0]+xx*q/w*cur[2]; uy = cur[1]+yy*q/h*cur[3]
    m = np.empty(ux.shape+(3,), np.float32); m[:] = (amb[2], amb[1], amb[0]); add = np.zeros_like(m)
    for x, y, r, s, c in glows:
        d = np.clip(1-np.hypot(ux-x, (uy-y)*1.15)/r, 0, 1); d = d*d*(3-2*d)*s; col = np.array([int(c[i:i+2], 16)/255 for i in(5, 3, 1)], np.float32)
        m += d[:, :, None]*(col-0*m)*(1-m*.55); add += (d*.10)[:, :, None]*col
    m = cv2.resize(np.clip(m, 0, 1.12), (w, h)); add = cv2.resize(add, (w, h)); return np.clip(img.astype(np.float32)*m+add*110, 0, 255).astype(np.uint8)
def colour(lit):
    w_ = float(np.clip((cv2.resize(lit, (32, 24), interpolation=cv2.INTER_AREA).mean()-95)/55, 0, 1)); x = cv2.addWeighted(cv2.LUT(lit, LUTG), 1-w_, cv2.LUT(lit, LUTD), w_, 0); f = x.astype(np.float32); g = (f[:, :, 0]*.114+f[:, :, 1]*.587+f[:, :, 2]*.299)[:, :, None]; f = g+(f-g)*1.05; u = g/255.
    f += (1-u)**2*np.array((30, 6, 8), np.float32)+u*u*np.array((-5, 1, 5), np.float32)          # indigo in the shadows, lamplight above
    h, w = lit.shape[:2]; q = cv2.resize(np.clip(f-150, 0, 255), (w//6, h//6), interpolation=cv2.INTER_AREA); q = cv2.GaussianBlur(q, (0, 0), 7); f += cv2.resize(q, (w, h))*.34*np.array((.75, .95, 1.08), np.float32)
    f *= GRAM[:, :, None]*np.array((.93, .985, 1.02), np.float32); return np.clip(f, 0, 255).astype(np.uint8)
def viewbox(cam):
    cx, cy, z = cam; w, h = 1200/z, 900/z; return (min(1200-w, max(0, cx-w/2)), min(900-h, max(0, cy-h/2)), w, h)
def picture(back, ppl, front, cam, f, lit=None, ink=1., wash=1., shade=.42):
    """one 4:3 picture. back: the place. ppl: people (they throw soft shadows). front: anything nearer. All SVG in a 1200x900 world."""
    v = viewbox(cam); z = PW/v[2]; b = raster(back, v, PW, PH)[:, :, :3].copy(); p = raster(ppl+front, v, PW, PH); a = p[:, :, 3]; q = 6
    sm = cv2.resize(a, (PW//q, PH//q), interpolation=cv2.INTER_AREA); M_ = np.float32([[1.03, 0, -.015*PW/q+2.5*z/q], [0, 1.02, -9*z/q]]); sh = cv2.GaussianBlur(cv2.warpAffine(sm, M_, (PW//q, PH//q)), (0, 0), max(1.2, 7*z/q)); k = 255-cv2.convertScaleAbs(cv2.resize(sh, (PW, PH)), alpha=shade)
    b0 = raster(CA.plain(back), v, PW, PH)[:, :, :3]; flat = np.ascontiguousarray(b0).copy(); p0 = raster(CA.plain(ppl+front), v, PW, PH); over(flat, p0)
    c = cv2.multiply(b, cv2.merge([k, k, k]), scale=1/255.); over(c, p); fine = cv2.max(cv2.min(cv2.convertScaleAbs(cv2.subtract(cv2.cvtColor(p0, cv2.COLOR_BGRA2GRAY), cv2.cvtColor(p, cv2.COLOR_BGRA2GRAY)), alpha=2.5), a), 0)
    c = light(c, *(lit or ((1, 1, 1), ())), cur=v)
    e, h = P.ink(flat, f); ap = cv2.GaussianBlur(a, (0, 0), 1.5); e = cv2.multiply(e, cv2.convertScaleAbs(ap, alpha=.38, beta=158), scale=1/255.); h = cv2.multiply(h, cv2.subtract(np.full_like(ap, 235), cv2.convertScaleAbs(ap, alpha=.62*min(1, wash))), scale=1/255.)
    fx, fy = P.f[(f//7) % 3]; e = cv2.max(e, cv2.convertScaleAbs(cv2.remap(fine, fx, fy, cv2.INTER_LINEAR), alpha=lr(1., .12, min(1, wash))))
    if ink < 1: r = P.reveal(ink); e = (e*r).astype(np.uint8); h = (h*r).astype(np.uint8)
    base = PAPER[PY:PY+PH, PX:PX+PW].copy()
    if wash > 0: m = EDGE if wash >= 1 else EDGE*P.reveal(wash, .22, P.n*.75+.25*np.abs(xxp/PW-.5)*2); base = mix8(base, colour(c), cv2.merge([(m*255).astype(np.uint8)]*3))
    e = cv2.multiply(e, EDGE8, scale=1/255.); h = cv2.multiply(h, EDGE8, scale=1/255.); e = cv2.max(e, (BORD*200*(1 if ink >= 1 else P.reveal(ink))).astype(np.uint8)); return lay_ink(base, e, h, .9, lr(.62, .20, wash))

# ---------------------------------------------------------------- a drawing straight on the page, fading at its edges (openings, chapters, endings)
CARDS = {}
def sketch(pg, svg, vb, f, box=None, ink=1., wash=.95):
    """draw svg over the whole page, or in box=(x, y, w, h), with no frame"""
    x0, y0, w, h = box or (0, 0, W, H); K = (w, h)
    if K not in CARDS:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); r = np.maximum(np.abs(xx/w-.5)*2, np.abs(yy/h-.5)*2); CARDS[K] = (pagepen() if K == (W, H) else Pen(w, h), np.clip((1.-r+(noise(w, h, 70, 33)-.5)*.16)/.12, 0, 1))
    pen, vg = CARDS[K]; full = np.ascontiguousarray(raster(svg, vb, w, h)[:, :, :3]); flat = np.ascontiguousarray(raster(CA.plain(svg), vb, w, h)[:, :, :3]); e, hh = pen.ink(flat, f)
    fn = cv2.convertScaleAbs(cv2.subtract(cv2.cvtColor(flat, cv2.COLOR_BGR2GRAY), cv2.cvtColor(full, cv2.COLOR_BGR2GRAY)), alpha=2.4); fx, fy = pen.f[(f//7) % 3]; e = cv2.max(e, cv2.remap(fn, fx, fy, cv2.INTER_LINEAR))
    r = vg*(1 if ink >= 1 else pen.reveal(ink)); e = (e*r).astype(np.uint8); hh = (hh*r).astype(np.uint8); b = pg[y0:y0+h, x0:x0+w].copy()
    if wash > 0: c = cv2.multiply(cv2.addWeighted(full, .86, np.full_like(full, 255), .14, 0), b, scale=1/255.); b = mix8(b, c, cv2.merge([(vg*min(1, wash)*255).astype(np.uint8)]*3))
    pg[y0:y0+h, x0:x0+w] = lay_ink(b, e, hh, 1.05, .42); return pg
def soak(old, new, u, dur=1.):
    """the join: the new page spreads through the old like wet paint. u: seconds since the join"""
    q = ss(0, dur, u)*1.24-.12; m = np.clip((q-BLOOM)/.10+.5, 0, 1); m = m*m*(3-2*m); m8 = (m*255).astype(np.uint8); a = mix8(old, new, cv2.merge([m8]*3)); w, h = W//4, H//4
    df = cv2.absdiff(cv2.resize(old, (w, h), interpolation=cv2.INTER_AREA), cv2.resize(new, (w, h), interpolation=cv2.INTER_AREA)).max(2); df = cv2.resize(cv2.GaussianBlur(cv2.threshold(df, 14, 255, cv2.THRESH_BINARY)[1], (0, 0), 3), (W, H))   # pigment gathers at the edge only where the pictures differ
    rim = cv2.multiply(cv2.multiply(m8, 255-m8, scale=4/255.), df, scale=1/255.); return cv2.multiply(a, cv2.merge([255-cv2.convertScaleAbs(rim, alpha=k) for k in(.13, .17, .14)]), scale=1/255.)

# ---------------------------------------------------------------- lettering
DARK, RED = '#33282b', '#a8442f'
FONT = {'en': 'KalamLat', 'bold': 'KalamLatB', 'hi': 'KalamDevB', 'te': 'DhurjatiT'}
def esc(s): return s.replace('&', '&amp;').replace('<', '&lt;').replace("'", '’')
def tx(x, y, s, size, font='en', fill=DARK, rot=0, anchor='middle'): return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{FONT.get(font, font)}" font-size="{size}" fill="{fill}" transform="rotate({rot} {x} {y})">{esc(s)}</text>'
LAYERS = {}
def letter(pg, svg, al=1.):
    if al > .01:
        if svg not in LAYERS: LAYERS[svg] = raster(svg, (0, 0, W, H), W, H)
        over(pg, LAYERS[svg], min(1, al))
    return pg
def note(own='', title='', when='', small='', font='hi'):
    """the handwritten margin note: a word in its own script, the name, the date, one small line"""
    if L['note'] == 'left':
        x, y, s = 222, 360, ''
        if own: s += tx(x, y, own, 80, font); y += 74
        if title: s += tx(x, y, title, 54 if len(title) < 12 else 46 if len(title) < 15 else 40, 'bold'); y += 20
        if own or title: s += f'<path d="M100,{y} q60,-9 118,-1 t128,-4" stroke="{RED}" stroke-width="4" fill="none" stroke-linecap="round"/>'; y += 52
        s += tx(x, y, when, 42 if len(when) < 17 else 34, 'en', '#5a4a48'); y += 48; ln = ''; O = []
        for w in small.split():
            if len(ln+w) > 18: O.append(ln); ln = ''
            ln += w+' '
        for q in O+[ln]: s += tx(x, y, q.strip(), 33, 'en', '#6e5a55'); y += 40
        return f'<g transform="rotate(-2.5 222 420)">{s}</g>'
    s = tx(540, 300, own, 110, font, rot=-1.5) if own else ''; s += tx(540, 400 if own else 370, title, 62 if own else 92, 'bold', RED if own else DARK, -1.5); return s+tx(540, 472, ' · '.join(q for q in(when, small) if q), 44, 'en', '#5a4a48')
def caption(text, own='', font='te'):
    """one spoken line; own: the same line in its own script, shown above"""
    c, s = L['cx'], L['size']
    if own: return tx(c, L['cap']-15, own, round(s*1.28), font, RED)+tx(c, L['cap']+42, text, round(s*.76))
    if L['note'] == 'left' or len(text) < 36: return tx(c, L['cap'], text, s)
    w = text.split(); k = min(range(1, len(w)), key=lambda i: abs(len(' '.join(w[:i]))-len(' '.join(w[i:])))); return tx(c, L['cap'], ' '.join(w[:k]), s)+tx(c, L['cap2'], ' '.join(w[k:]), s)
