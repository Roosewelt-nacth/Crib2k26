"""3D step animations for every foam-board piece, built from the real printed parts.
A model is a list of scenes; a scene is a list of faces (flat rectangles in inches, x right, y back, z up) and the steps it shows.
Each face has acts: (step, kind, ...) where kind is
  fade  - fades in            drop  - falls in from above      rise - swings up from lying flat
  slide - slides in by (dx,dy,dz)   grow - grows up from its bottom edge
  fn    - geometry from a function of t (folding, splitting)   lower - the face is (dx,dy,dz) away before this step, moves into place in it
A face is hidden before its first act; 'until' hides it after that step; 'ghost' makes it see-through in those steps."""
import math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
import board_tex as tx, board_parts as bp, make_boards as mb

def part(key, start):
    for p in bp.P:
        if p['piece'] == key and p['part'].startswith(start): return p
    raise KeyError(f'{key} {start}')

# ---------------- textures ----------------
_TEX = {}
def tex(p, ppi, mask=None, crop=None, plain_stone=False, plain=None):
    """Part picture as RGBA at about ppi px per inch. mask(draw, w, h, s) draws the kept area; crop=(x0, x1) inches."""
    dpi = int(min(70, max(8, ppi * 1.3)))
    if plain_stone: plain = 'stone'
    k = (p['label'], dpi, plain)
    if k not in _TEX:
        if plain: im = tx.render(dict(p, tex=plain, marks=[]), max(2, int(p['w'] * dpi)), max(2, int(p['h'] * dpi)), dpi).convert('RGB')
        al = None
        if not plain:
            pim = mb.part_image(p, dpi)
            if p['shape']: al = pim.split()[3]          # shaped part (rock crest, tent side): keep its outline
            im = pim.convert('RGB')
        a = np.array(im); win = (a[:, :, 0] == 235) & (a[:, :, 1] == 235) & (a[:, :, 2] == 235); a[win] = (28, 30, 48)
        _TEX[k] = Image.fromarray(a).convert('RGBA')
        if al is not None: _TEX[k].putalpha(al)
    im = _TEX[k]
    if crop: im = im.crop((int(crop[0] * dpi), 0, max(int(crop[0] * dpi) + 1, int(crop[1] * dpi)), im.height))
    if mask:
        m = Image.new('L', im.size, 0); mask(ImageDraw.Draw(m), im.width, im.height, dpi); im = im.copy(); im.putalpha(m)
    return im

def solid(rgb): return Image.new('RGBA', (4, 4), tuple(rgb) + (255,))

def shaded(im, s):
    if abs(s - 1) < .01: return im
    r, g, b, a = im.split(); f = lambda c: min(255, int(c * s))
    return Image.merge('RGBA', (r.point(f), g.point(f), b.point(f), a))

# ---------------- faces ----------------
def face(im, O, U, V, acts, shade=None, until=None, ghost=(), bias=0.0, alpha=1.0):
    O, U, V = np.array(O, float), np.array(U, float), np.array(V, float)
    if shade is None:
        if abs(V[2]) < 1e-6 and abs(U[2]) < 1e-6: shade = 1.04          # lying flat
        elif abs(U[0]) >= abs(U[1]): shade = 1.0                       # faces the front
        else: shade = .8                                               # faces the side
    return dict(im=im, O=O, U=U, V=V, acts=[a if isinstance(a, tuple) else (a,) for a in acts], shade=shade, until=until, ghost=set(ghost), bias=bias, alpha=alpha)

def wall(im, x, y, z, w, h, along='x', acts=(), **kw):
    """Standing face; top-left corner at (x, y, z + h); image runs along +x / +y / -x / -y."""
    U = {'x': (w, 0, 0), 'y': (0, w, 0), '-x': (-w, 0, 0), '-y': (0, -w, 0)}[along]
    return face(im, (x, y, z + h), U, (0, 0, -h), acts, **kw)

def flat(im, x, y, z, w, d, acts=(), turn=False, **kw):
    """Lying face covering x..x+w, y..y+d at height z; image top edge at the back."""
    if turn: return face(im, (x, y, z), (0, d, 0), (w, 0, 0), acts, **kw)
    return face(im, (x, y + d, z), (w, 0, 0), (0, -d, 0), acts, **kw)

def box(rgb, x, y, z, dx, dy, dz, acts=(), mirror=False, **kw):
    """Plain coloured block (base, batten, hill frame): front, visible side, top."""
    c = solid(rgb); out = [wall(c, x, y, z, dx, dz, 'x', acts, shade=.92, **kw)]
    sx = x if mirror else x + dx
    out.append(wall(c, sx, y, z, dy, dz, 'y', acts, shade=.75, **kw)); out.append(flat(c, x, y, z + dz, dx, dy, acts, shade=1.05, **kw))
    return out

# ---------------- renderer ----------------
class Scene:
    def __init__(self, faces, steps, mirror=False, area=(1280, 720 - 54 - 150), top=54):
        self.faces, self.steps, self.mirror = faces, set(steps), mirror
        for i, f in enumerate(faces): f.setdefault('seq', i)
        s = -1 if mirror else 1
        self.P1 = lambda q: (q[0] + s * q[1] * .5, -q[2] - q[1] * .35)
        pts = []
        for f in faces:
            offs = [np.zeros(3)] + [np.array(a[2], float) for a in f['acts'] if a[1] == 'lower']
            for o in offs:
                for q in (f['O'], f['O'] + f['U'], f['O'] + f['V'], f['O'] + f['U'] + f['V']): pts.append(self.P1(q + o))
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        bw, bh = max(xs) - min(xs), max(ys) - min(ys)
        aw, ah = area[0] - 140, area[1] - 70
        self.k = min(aw / max(bw, 1e-3), ah / max(bh, 1e-3))
        self.ox = (area[0] - bw * self.k) / 2 - min(xs) * self.k
        self.oy = top + 35 + (ah - bh * self.k) / 2 - min(ys) * self.k
        for f in faces:
            c = f['O'] + (f['U'] + f['V']) / 2
            f['key'] = (-c[1] + f['bias'], s * c[0], c[2])
        self.order = sorted(faces, key=lambda f: f['key'])
        self.lift = max(bh, bw) * .35
    def P(self, q):
        x, y = self.P1(q); return (self.ox + x * self.k, self.oy + y * self.k)

    def state(self, f, step, T):
        """Geometry and alpha of face f at time T (0..1) of step."""
        acts = f['acts']
        if not acts or step < acts[0][0]: return None
        if f['until'] is not None and step > f['until']: return None
        O, U, V, a = f['O'].copy(), f['U'].copy(), f['V'].copy(), f['alpha']
        n_in = [x for x in acts if x[0] == step]
        for act in acts:
            st, kind = act[0], act[1]
            # stagger: faces of one step come in one after another
            win = f.get('win', (0, 1)); t = 1.0 if step > st else (0.0 if step < st else min(1, max(0, (T - win[0]) / max(1e-3, win[1] - win[0]))))
            e = t * t * (3 - 2 * t)
            if kind == 'fn': O, U, V = [np.array(q, float) for q in act[2](e)]; continue
            if kind == 'lower': O = O + np.array(act[2]) * (1 - e); continue
            if step != st: continue
            if kind == 'fade': a *= e
            elif kind == 'drop': O = O + np.array((0, 0, self.lift * (1 - e))); a *= min(1, e * 2.5)
            elif kind == 'slide': O = O + np.array(act[2]) * (1 - e); a *= min(1, e * 3)
            elif kind == 'grow': O = O + V * (1 - e); V = V * max(e, .002); a *= min(1, e * 4)
            elif kind == 'rise':
                h = np.linalg.norm(V); B = O + V; up = -V / max(h, 1e-6)
                n = np.array((-U[1], U[0], 0.0)); n /= max(np.linalg.norm(n), 1e-6)
                look = np.array((.4 * (-1 if self.mirror else 1), -1, 0))
                if n @ look < 0: n = -n
                th = e * math.pi / 2; top = B + up * h * math.sin(th) + n * h * math.cos(th)
                O, V = top, B - top; a *= min(1, .3 + e)
        if step in f['ghost']: a *= .22
        return O, U, V, a

    def draw(self, step, T, W=1280, H=720):
        c = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        # windows for staggered acts in this step
        cur = [f for f in self.order if any(x[0] == step and x[1] not in ('lower',) for x in f['acts'])]
        cur.sort(key=lambda f: f.get('seq', 0))
        n = len(cur)
        for i, f in enumerate(cur):
            if n <= 1: f['win'] = (0, 1)
            else: s0 = .6 * i / (n - 1); f['win'] = (s0, s0 + .4)
        for f in self.order:
            st = self.state(f, step, T)
            if not st: continue
            O, U, V, a = st
            if a <= .01: continue
            self.warp(c, f, O, U, V, a)
        return c

    def warp(self, c, f, O, U, V, a):
        p0 = np.array(self.P(O)); pu = np.array(self.P(O + U)) - p0; pv = np.array(self.P(O + V)) - p0
        det = pu[0] * pv[1] - pu[1] * pv[0]
        if abs(det) < .5: return
        cs = [p0, p0 + pu, p0 + pv, p0 + pu + pv]
        x0, y0 = int(max(0, min(q[0] for q in cs)) - 1), int(max(0, min(q[1] for q in cs)) - 1)
        x1, y1 = int(min(c.width, max(q[0] for q in cs)) + 2), int(min(c.height, max(q[1] for q in cs)) + 2)
        if x1 <= x0 or y1 <= y0: return
        src = f.get('_sh')
        if src is None: src = f['_sh'] = shaded(f['im'], f['shade'])
        w, h = src.size; O2 = p0 - (x0, y0)
        i11, i12, i21, i22 = pv[1] / det, -pv[0] / det, -pu[1] / det, pu[0] / det
        data = (w * i11, w * i12, -w * (i11 * O2[0] + i12 * O2[1]), h * i21, h * i22, -h * (i21 * O2[0] + i22 * O2[1]))
        out = src.transform((x1 - x0, y1 - y0), Image.AFFINE, data, Image.BILINEAR)
        if a < .99: out.putalpha(out.split()[3].point(lambda v: int(v * a)))
        c.alpha_composite(out, (x0, y0))

# ---------------- colours for context (not foam board) ----------------
PLY = tx.mix(tx.OCHRE, tx.SAND, .3); DECK = (60, 58, 66); ROCK = tx.mix(tx.OCHRE, tx.INK, .45); PAPER = (236, 232, 222); STRAW = tx.mix(tx.SAND, tx.OCHRE, .3)
TAPE = (250, 250, 250); GREY = (150, 150, 158)

def ppi_for(size_in): return max(10, min(60, 900 / max(size_in, 1)))

# ---------------- models ----------------
def m_G6():
    p = part('G6', 'street'); r = ppi_for(81.5); pts = p['shape'][1]
    im = tex(p, r, mask=lambda d, w, h, s: d.polygon([(x * s, y * s) for x, y in pts], fill=255))
    F = [flat(im, 0, 0, 0, p['w'], p['h'], [(1, 'slide', (0, -20, 0))])]
    for i, (y, wd) in enumerate([(0, 22), (22, 24), (46, 20), (66, 16)]):          # houses along the right side
        F += box(tx.LIME, 17, y, 0, 10, wd - 2, 14 - i * 2.5, [(1, 'fade')], mirror=True)
    for (x, y) in [(1, 3), (13, 3), (4, 75), (10, 75), (2, 40), (12, 40)]:
        F.append(flat(solid(TAPE), x - 1, y - 1.5, .05, 2, 3, [(2, 'drop')], bias=.5))
    return [Scene(F, [1, 2], mirror=True)]

def m_G7():
    wl, wa, ps, bm = part('G7', 'well wall'), part('G7', 'well water'), part('G7', 'post'), part('G7', 'cross')
    r = wl['w'] / (2 * math.pi) * .97; Hh = wl['h']; N = 28; ppi = ppi_for(34); cx, cy = 0, 0
    F = []
    for i in range(N):
        a0, a1 = math.pi * .5 + 2 * math.pi * i / N, math.pi * .5 + 2 * math.pi * (i + 1) / N
        q0 = np.array((cx + r * math.cos(a0), cy - r * math.sin(a0), Hh)); q1 = np.array((cx + r * math.cos(a1), cy - r * math.sin(a1), Hh))
        im = tex(wl, ppi, crop=(wl['w'] * i / N, wl['w'] * (i + 1) / N))
        back = (q0[1] + q1[1]) / 2 > cy
        f = face(im, q0, q1 - q0, (0, 0, -Hh), [(1, 'fade')], shade=.55 if back else .8 + .2 * abs(math.cos((a0 + a1) / 2)))
        f['seq'] = i; F.append(f)
    wr = r * .95; F.append(face(tex(wa, ppi, mask=lambda d, w, h, s: d.ellipse([0, 0, w - 1, h - 1], fill=255)), (-wr, wr, Hh - 1), (2 * wr, 0, 0), (0, -2 * wr, 0), [(2, 'drop')]))
    for sx in (-1, 1):
        x = sx * (r + .6)
        F.append(wall(tex(ps, ppi), x - .4, 0, 0, .75, ps['h'], 'x', [(3, 'grow')])); F.append(wall(tex(ps, ppi), x + .35, -.4, 0, .75, ps['h'], 'y', [(3, 'grow')]))
    F.append(face(tex(bm, ppi), (-(r + .6) - .4, 0, ps['h'] + .75), (2 * r + 2, 0, 0), (0, 0, -.75), [(4, 'drop')]))
    return [Scene(F, [1, 2, 3, 4])]

def m_G10():
    fr, sd, tp, ps, aw = [part('G10', s) for s in ('counter front', 'counter side', 'counter top', 'post', 'awning')]; ppi = 60
    Wd, D, Hh = fr['w'], sd['w'], fr['h']
    F = [wall(tex(sd, ppi), 0, 0, 0, D, Hh, 'y', [(1, 'rise')], shade=.6), wall(tex(fr, ppi), 0, 0, 0, Wd, Hh, 'x', [(1, 'rise')]),
         wall(tex(sd, ppi), Wd, 0, 0, D, Hh, 'y', [(1, 'rise')]), flat(tex(tp, ppi), 0, 0, Hh, Wd, D, [(1, 'drop')])]
    for x in (0, Wd - .75):
        F.append(wall(tex(ps, ppi), x, D, 0, .75, ps['h'], 'x', [(2, 'grow')], bias=-.2)); F.append(wall(tex(ps, ppi), x + .75, D, 0, .75, ps['h'], 'y', [(2, 'grow')], bias=-.2))
    F.append(face(tex(aw, ppi), (-.6, D + .4, ps['h']), (aw['w'], 0, 0), (0, -aw['h'] * .9, -aw['h'] * .4), [(3, 'drop')], shade=1.0, bias=5))
    return [Scene(F, [1, 2, 3])]

def m_C1():
    fl, rl, rs = part('C1', 'floor'), part('C1', 'rim, long'), part('C1', 'rim, short'); ppi = ppi_for(48)
    F = box(PLY, -.1, -.1, -.75, 48.2, 24.1, .75, [(1, 'fade')])
    F.append(flat(tex(fl, ppi), 0, 0, 0, fl['w'], fl['h'], [(1, 'drop')]))
    F += [wall(tex(rl, ppi), 0, 24, 0, 48, 1.25, 'x', [(2, 'rise')], shade=.7), wall(tex(rs, ppi), 0, 0, 0, 24, 1.25, 'y', [(2, 'rise')], shade=.6),
          wall(tex(rs, ppi), 48, 0, 0, 24, 1.25, 'y', [(2, 'rise')]), wall(tex(rl, ppi), 0, 0, 0, 48, 1.25, 'x', [(2, 'rise')])]
    return [Scene(F, [1, 2])]

def m_C2():
    wd, nr = part('C2', 'post face, wide'), part('C2', 'post face, narrow'); ppi = 40; F = []; L = wd['h']
    for x0 in (0, 9):
        F += box(PLY, x0, 0, 0, 1.5, 1.5, L, [(1, 'grow')])
        F.append(wall(tex(nr, ppi), x0 - .08, 1.58, 0, 1.66, L, 'x', [(2, 'slide', (0, 3, 0))], shade=.7))
        F.append(wall(tex(nr, ppi), x0 - .08, -.08, 0, 1.66, L, 'y', [(2, 'slide', (-3, 0, 0))], shade=.6))
        F.append(wall(tex(wd, ppi), x0 + 1.58, -.08, 0, 1.66, L, 'y', [(2, 'slide', (3, 0, 0))]))
        F.append(wall(tex(wd, ppi), x0 - .08, -.08, 0, 1.66, L, 'x', [(2, 'slide', (0, -3, 0))]))
    return [Scene(F, [1, 2])]

def m_C4():
    rf, rb, el, es = part('C4', 'roof, top'), part('C4', 'roof rib'), part('C4', 'low edge, long'), part('C4', 'low edge, short')
    fw, fs = part('C3', 'front wall'), part('C3', 'side wall, door'); ppi = ppi_for(49); Z = 18; up = (0, 0, 16)
    F = [wall(tex(fs, ppi), 0, 0, 0, 24, 18, 'y', [(3, 'fade')], shade=.6), wall(tex(fs, ppi), 48, 0, 0, 24, 18, 'y', [(3, 'fade')]),
         wall(tex(fw, ppi), 0, 0, 0, 48, 18, 'x', [(3, 'fade')])]
    for i in range(5):
        F.append(wall(tex(rb, ppi), 8.5 + 8 * i, .7, Z, 23.6, 1.5, 'y', [(1, 'drop'), (3, 'lower', up)], shade=.75))
    F.append(flat(tex(rf, ppi), -.5, -.5, Z + 1.5, rf['w'], rf['h'], [(1, 'drop'), (3, 'lower', up)]))
    F += [wall(tex(el, ppi), -.5, 24.5, Z + 1.5, 49, 3, 'x', [(2, 'rise'), (3, 'lower', up)], shade=.7),
          wall(tex(es, ppi), -.5, -.5, Z + 1.5, 24.84, 3, 'y', [(2, 'rise'), (3, 'lower', up)], shade=.6),
          wall(tex(es, ppi), 48.5, -.5, Z + 1.5, 24.84, 3, 'y', [(2, 'rise'), (3, 'lower', up)]),
          wall(tex(el, ppi), -.5, -.5, Z + 1.5, 49, 3, 'x', [(2, 'rise'), (3, 'lower', up)])]
    return [Scene(F, [1, 2, 3])]

def m_C6():
    sd, br, stp, rs = part('C6', 'stair sides'), part('C6', 'stair brace'), part('C6', 'step'), part('C6', 'riser')
    n, run, rise, Wd = 11, 4.6, 3.6, 11.84; X0 = n * run; Ht = n * rise; ppi = ppi_for(52)
    prof = [(X0, 0), (0, 0)] + [pt for i in range(n) for pt in ((X0 - (n - i) * run, (n - i) * rise), (X0 - (n - i - 1) * run, (n - i) * rise))][:-1]
    prof = [(0, 0), (X0, 0), (X0, rise)]
    for i in range(1, n): prof += [(X0 - i * run, i * rise), (X0 - i * run, (i + 1) * rise)]
    prof += [(0, n * rise)]
    def side_mask(d, w, h, s): d.polygon([(x * s, (Ht - z) * s) for x, z in prof], fill=255)
    def other_mask(d, w, h, s): d.rectangle([0, 0, w, h], fill=255); d.polygon([(x * s, (Ht - z) * s) for x, z in prof], fill=0)
    stone = dict(sd, w=X0, h=Ht)
    A = tex(stone, ppi, mask=side_mask, plain_stone=True); Bm = tex(stone, ppi, mask=other_mask, plain_stone=True)
    S1 = [flat(A, 0, 0, 0, X0, Ht, [(1, 'fn', lambda e: ((0, Ht, 0), (X0, 0, 0), (0, -Ht, 0)))], until=1),
          flat(Bm, 0, 0, 0, X0, Ht, [(1, 'fn', lambda e: ((-6 * e, Ht + 6 * e, 0), (X0, 0, 0), (0, -Ht, 0)))], until=1)]
    F = box(ROCK, -2, Wd + .5, 0, X0 + 4, 8, Ht + 4, [(2, 'fade')])
    F[0] = wall(tx.crag(int((X0 + 4) * 8), int((Ht + 4) * 8), 8, 6.0, 5, 'final').convert('RGBA'), -2, Wd + .5, 0, X0 + 4, Ht + 4, 'x', [(2, 'fade')], shade=.8)
    F.append(wall(A, 0, Wd, 0, X0, Ht, 'x', [(2, 'rise')], shade=.65))
    for i, x in enumerate((6, 18, 30, 42)):
        z = max(1, min(Ht - 4, (X0 - x) / run * rise - 5))
        F.append(wall(tex(br, ppi), x, 0, z, Wd, 3, 'y', [(3, 'drop')], shade=.7))
    for i in range(n):
        f = wall(tex(rs, ppi), X0 - i * run, 0, i * rise, Wd, rise, 'y', [(4, 'fade')]); f['seq'] = 2 * i; F.append(f)
        f = flat(tex(stp, ppi), X0 - (i + 1) * run, 0, (i + 1) * rise, run, Wd, [(4, 'drop')], turn=True); f['seq'] = 2 * i + 1; F.append(f)
    F.append(wall(A, 0, 0, 0, X0, Ht, 'x', [(2, 'rise')]))
    return [Scene(S1, [1]), Scene(F, [2, 3, 4])]

def m_boxwall(key, fr, bk, en, tp, steps_fill=2, straw=False):
    a, b, c, t = part(key, fr), part(key, bk), part(key, en), part(key, tp); Wd, Hh, D = a['w'], a['h'], c['w']
    ppi = ppi_for(max(Wd, 12))
    F = [wall(tex(b, ppi), 0, D, 0, Wd, Hh, 'x', [(1, 'rise')], shade=.7), wall(tex(c, ppi), 0, 0, 0, D, Hh, 'y', [(1, 'rise')], shade=.6),
         wall(tex(c, ppi), Wd, 0, 0, D, Hh, 'y', [(1, 'rise')]), wall(tex(a, ppi), 0, 0, 0, Wd, Hh, 'x', [(1, 'rise')])]
    if straw:
        F.insert(0, flat(tex(t, ppi), 0, 0, 0, Wd, D, [(1, 'fade')]))
        F.append(flat(solid(STRAW), .2, .2, Hh * .75, Wd - .4, D - .4, [(1, 'drop')], bias=-.01))
    else:
        for i in range(4):
            F += box(PAPER, Wd * (.08 + .22 * i), D * .2, 0, Wd * .18, D * .6, Hh * .8, [(steps_fill, 'drop')], bias=-1)
        F.append(flat(tex(t, ppi), 0, 0, Hh, Wd, D, [(steps_fill, 'drop')]))
    return [Scene(F, [1, steps_fill] if not straw else [1])]

def m_N4():
    wa, rl, rs = part('N4', 'pond water'), part('N4', 'pond rim, long'), part('N4', 'pond rim, short'); ppi = ppi_for(36); Wd, D = wa['w'], wa['h']
    F = [flat(solid(DECK), -8, -6, -.05, Wd + 16, D + 12, [(1, 'fade')], bias=-50)]
    F.append(flat(tex(wa, ppi), 0, 0, 0, Wd, D, [(1, 'drop')]))
    sheet = flat(solid((235, 245, 255)), -.3, -.3, .1, Wd + .6, D + .6, [(2, 'drop')], alpha=.35); F.append(sheet)
    F += [wall(tex(rl, ppi), 0, 0, 0, D, 1.5, 'y', [(3, 'rise')], shade=.6), wall(tex(rs, ppi), 0, D, 0, Wd, 1.5, 'x', [(3, 'rise')], shade=.7),
          wall(tex(rl, ppi), Wd, 0, 0, D, 1.5, 'y', [(3, 'rise')]), wall(tex(rs, ppi), 0, 0, 0, Wd, 1.5, 'x', [(3, 'rise')])]
    import random; r = random.Random(4)
    for i in range(10):
        x = r.choice([r.uniform(-2.5, 0), r.uniform(Wd, Wd + 2.5)]); y = r.uniform(0, D)
        F += box(tx.mix(GREY, tx.SAND, .4), x, y, 0, 2, 1.6, 1.2, [(3, 'drop')])
    return [Scene(F, [1, 2, 3])]

def m_E1():
    pn, en = part('E1', 'step-wall panel'), part('E1', 'end panel'); ppi = 12
    F = box(PLY, 0, 0, 0, 108, 54, 18, [(1, 'fade')], mirror=True)
    for i in range(3): f = wall(tex(pn, ppi), 36 * i, -.1, 0, 36, 18, 'x', [(1, 'slide', (0, -14, 0))]); f['seq'] = i; F.append(f)
    for i in range(2): f = wall(tex(en, ppi), -.1, 27 * i, 0, 27, 18, 'y', [(2, 'slide', (-14, 0, 0))], shade=.85); f['seq'] = i; F.append(f)
    for x in (36, 72): F.append(wall(solid(tx.SAND), x - .4, -.2, 0, .8, 18, 'x', [(3, 'grow')], bias=1))
    F.append(wall(solid(tx.SAND), -.2, 26.6, 0, .8, 18, 'y', [(3, 'grow')], bias=1))
    return [Scene(F, [1, 2, 3], mirror=True)]

def m_E2():
    g = lambda s: part('E2', s); ppi = ppi_for(24)
    ob, ib, tb, os_, is_, ts, of, if_, tf, ge = [g(s) for s in ('outer back', 'inner back', 'top of the back', 'outer side', 'inner side', 'top of the side', 'outer front', 'inner front', 'top of the front', 'gate end')]
    F = []
    def trio(outer, inner, top, st, seq0):
        for j, f in enumerate([outer, inner, top]): f['seq'] = seq0 + j; F.append(f)
    trio(wall(tex(ob, ppi), 0, 15.5, 0, 24, 3, 'x', [(1, 'rise')], shade=.7), wall(tex(ib, ppi), 1, 14.5, 0, 22, 3, 'x', [(1, 'rise')]),
         flat(tex(tb, ppi), 0, 14.5, 3, 24, 1, [(1, 'drop')]), 1, 0)
    sq = 0
    for x0, xi in ((0, 1), (24, 23)):
        trio(wall(tex(os_, ppi), x0, 0, 0, 15.5, 3, 'y', [(2, 'rise')], shade=.6 if x0 == 0 else .82), wall(tex(is_, ppi), xi, 1, 0, 13.5, 3, 'y', [(2, 'rise')], shade=.82 if x0 == 0 else .6),
             flat(tex(ts, ppi), min(x0, xi), 0, 3, 1, 15.5, [(2, 'drop')], turn=True), 2, sq); sq += 3
    for x0 in (0, 14):
        trio(wall(tex(if_, ppi), x0 + 1 if x0 == 0 else x0, 1, 0, 8 if x0 == 0 else 9, 3, 'x', [(2, 'rise')], shade=.7), wall(tex(of, ppi), x0, 0, 0, 10, 3, 'x', [(2, 'rise')]),
             flat(tex(tf, ppi), x0, 0, 3, 10, 1, [(2, 'drop')]), 2, sq); sq += 3
    F.append(wall(tex(ge, ppi), 10, 0, 0, 1, 3, 'y', [(3, 'slide', (3, 0, 0))])); F.append(wall(tex(ge, ppi), 14, 0, 0, 1, 3, 'y', [(3, 'slide', (-3, 0, 0))], shade=.6))
    F += box(PLY, -4, -4, -2, 32, 24, 2, [(3, 'fade')], bias=-40)
    return [Scene(F, [1, 2, 3])]

def m_K2():
    nets = [p for p in bp.P if p['piece'] == 'K2' and p['tex'] == 'farhouse']; roofs = [p for p in bp.P if p['piece'] == 'K2' and p['tex'] == 'farroof']
    p, rf = nets[0], roofs[0]; folds = p['folds']; ppi = 60; Hh = p['h']
    cuts = [0] + folds; ws = [cuts[i + 1] - cuts[i] for i in range(4)]
    S1 = []
    for i in range(4):
        im = tex(p, ppi, crop=(cuts[i], cuts[i + 1]))
        def fn(e, i=i):
            th = [j * e * math.pi / 2 for j in range(4)]; q = np.zeros(2)
            for j in range(i): q = q + ws[j] * np.array((math.cos(th[j]), math.sin(th[j])))
            d = ws[i] * np.array((math.cos(th[i]), math.sin(th[i])))
            return (q[0], q[1], Hh), (d[0], d[1], 0), (0, 0, -Hh)
        f = face(im, (0, 0, Hh), (ws[i], 0, 0), (0, 0, -Hh), [(1, 'fade'), (2, 'fn', fn)], shade=[1, .8, .6, .6][i]); f['bias'] = [0, -.5, -2, -1][i]; S1.append(f)
    S1.append(flat(tex(rf, ppi), -.1, -.1, Hh, ws[0] + .2, ws[1] + .2, [(3, 'drop')]))
    S2 = box(ROCK, -2, -2, -4, 46, 22, 4, [(4, 'fade')])
    import random; r = random.Random(7); i = 0
    for row in range(3):
        for col in range(7):
            if i >= len(nets): break
            n, rr = nets[i], roofs[i]; fs = [0] + n['folds']; a, b = fs[1] - fs[0], fs[2] - fs[1]; h = n['h']
            x, y = 1 + col * 6 + r.uniform(-.6, .6) + row * 1.5, 1 + row * 6
            q = 18
            fa = face(tex(n, q, crop=(fs[0], fs[1])), (x, y, h), (a, 0, 0), (0, 0, -h), [(4, 'drop')]); fb = face(tex(n, q, crop=(fs[1], fs[2])), (x + a, y, h), (0, b, 0), (0, 0, -h), [(4, 'drop')], shade=.8)
            ft = flat(tex(rr, q), x - .1, y - .1, h, a + .2, b + .2, [(4, 'drop')])
            for f in (fa, fb, ft): f['seq'] = i
            S2 += [fa, fb, ft]; i += 1
    return [Scene(S1, [1, 2, 3]), Scene(S2, [4])]

def m_K3():
    """Close-up of one 13 in section of the 3 ft shelf (one bracket), so the layers, lip and bracket read clearly."""
    tp, un, lp, br = [part('K3', s) for s in ('shelf, top', 'shelf, under', 'shelf front lip', 'bracket pair')]; ppi = 60; D, L = 3.5, 13; Z = 8
    top = tex(tp, ppi, crop=(0, L)); lip = tex(lp, ppi, crop=(0, L))
    F = [wall(solid(tx.mix(tx.LIME, tx.MIST, .3)), -1, D + .05, 3.5, L + 2, 6.5, 'x', [(4, 'fade')], shade=1, bias=-30)]
    for j in range(2):
        f = box((240, 240, 240), 0, 0, Z + j * .25, L, D, .25, [(1, 'drop')]); [ff.__setitem__('seq', j) for ff in f]; F += f
    f = flat(top, 0, 0, Z + .5, L, D, [(1, 'drop')]); f['seq'] = 3; F.append(f)
    F.append(wall(lip, 0, -.05, Z - .25, L, 1, 'x', [(2, 'rise')]))
    tri = lambda d, w, h, s: d.polygon([(w, 0), (w, h), (0, 0)], fill=255)
    F.append(face(tex(br, ppi, mask=tri), (6, 0, Z), (0, D, 0), (0, 0, -3), [(3, 'slide', (0, 0, -3))], shade=.85))
    for x in (2.5, 10):
        F += box(GREY, x, D - .35, Z - 2.2, .5, .35, 2.2, [(4, 'drop')])
    return [Scene(F, [1, 2, 3, 4])]

def seg(im, A, B, z, h, acts, **kw):
    """Standing face from plan point A to B (inches), bottom at z, height h."""
    return face(im, (A[0], A[1], z + h), (B[0] - A[0], B[1] - A[1], 0), (0, 0, -h), acts, **kw)

def m_K1():
    """Rock ridge: front and front end (an L), cardboard braces, top, far houses."""
    fr, en, tp = part('K1', 'ridge front'), part('K1', 'ridge end'), part('K1', 'ridge top'); ppi = 18; W, D, H = fr['w'], en['w'], 36
    CARD = tx.mix(tx.SAND, tx.OCHRE, .45)
    F = [wall(solid(tx.mix(tx.LIME, tx.MIST, .3)), -4, D + .1, 0, W + 8, 44, 'x', [(1, 'fade')], shade=1, bias=-30)]
    F.append(wall(tex(fr, ppi), 0, 0, 0, W, fr['h'], 'x', [(1, 'rise')], bias=3))
    F.append(wall(tex(en, ppi), 0, 0, 0, D, H, 'y', [(1, 'rise')], shade=.8, bias=2))
    for i, x in enumerate((W - .3, 33, 21, 9)):
        f = wall(solid(CARD), x, 0, 0, D, H - .2, 'y', [(2, 'slide', (0, 0, 20))], shade=.7, bias=-5); f['seq'] = i; F.append(f)
    F.append(flat(tex(tp, ppi), 0, 0, H, W, D, [(3, 'drop')], bias=-2))
    import random; r = random.Random(5)
    for i in range(8):
        w, d, h = r.uniform(2.5, 4), r.uniform(2.5, 3.5), r.uniform(3, 5)
        f = box(tx.mix(tx.LIME, tx.MIST, .35), 2 + i * 5.3, 2 + r.uniform(0, 3), H, w, d, h, [(4, 'drop')]); [q.__setitem__('seq', i) for q in f]; F += f
    return [Scene(F, [1, 2, 3, 4])]

def m_E7():
    """Goat-hair tent: 2 sides on the back, roof bent over, 2 skewer poles in front."""
    rf, bk, sl, sr = [part('E7', s) for s in ('tent roof', 'tent back', 'tent side, left', 'tent side, right')]; ppi = 50; W, D = bk['w'], 9
    F = [flat(solid(tx.mix(tx.SAND, tx.OLIVE, .35)), -6, -5, -.05, W + 12, D + 10, [(1, 'fade')], bias=-50)]
    F.append(wall(tex(bk, ppi), 0, D, 0, W, 6, 'x', [(1, 'rise')], shade=.7, bias=-3))
    F.append(wall(tex(sl, ppi), 0, 0, 0, D, 8.4, 'y', [(1, 'rise')], shade=.6))
    F.append(wall(tex(sr, ppi, ), W, D, 0, D, 8.4, '-y', [(1, 'rise')], shade=.85))
    F.append(face(tex(rf, ppi), (-.4, -.6, 8.6), (W + .8, 0, 0), (0, D + 1.2, -2.6), [(2, 'drop')], shade=1.05, bias=-1))
    for x in (.3, W - .6):
        F += box(tx.mix(tx.SAND, tx.OCHRE, .3), x, -.4, 0, .3, .3, 8.6, [(3, 'grow')], bias=1)
    return [Scene(F, [1, 2, 3])]

MODELS = {'G6': m_G6, 'G7': m_G7, 'G10': m_G10, 'C1': m_C1, 'C2': m_C2, 'C4': m_C4, 'C6': m_C6,
          'N3': lambda: m_boxwall('N3', 'wall front', 'wall back', 'wall end', 'wall top'),
          'E6': lambda: m_boxwall('E6', 'terrace front', 'terrace back', 'terrace end', 'terrace top'),
          'E8': lambda: m_boxwall('E8', 'trough long', 'trough long', 'trough end', 'trough bottom', straw=True),
          'N4': m_N4, 'E1': m_E1, 'K1': m_K1, 'E7': m_E7, 'E2': m_E2, 'K2': m_K2, 'K3': m_K3}
