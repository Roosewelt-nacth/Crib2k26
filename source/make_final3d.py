"""Finished-crib 3D picture from the public spot V, built from the REAL printed foam-board faces, the real banner prints
and the blueprint geometry (make_views.E). Figures, trees and angels are simple stand-in shapes (they are statues/crafts).
Out: 2026/images/final-3d/final-3d-day.jpg (and -night.jpg).   Run: python source/make_final3d.py"""
import os, sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('BOARD_DPI', '25')
import make_views as mv, board_parts as bp, board_tex as tx, make_boards as mb

ROOT = mv.ROOT; OUT = os.path.join(ROOT, '2026', 'images', 'final-3d'); os.makedirs(OUT, exist_ok=True)
W, H, SS = 1920, 1080, 1          # output size
IN = 12.0                         # inches per foot

def camera(cam=mv.CAMV, yaw=mv.YAW, hfov=math.radians(76), vshift=-0.07):
    F = W / 2 / math.tan(hfov / 2); fx, fy = math.sin(yaw), -math.cos(yaw); rx, ry = math.cos(yaw), math.sin(yaw)
    def pr(x, y, z):
        dx, dy, dz = x - cam[0], y - cam[1], (z + 2.0) - cam[2]
        fw = dx * fx + dy * fy; rt = dx * rx + dy * ry
        fw2 = max(fw, .05)
        return (W / 2 + F * rt / fw2, H / 2 - F * dz / fw2 + H * vshift, fw)
    pr.F = F; pr.cam = cam
    return pr

# ---------------- textures ----------------
_T = {}
def texture(kind, w_ft, h_ft, sc=1.5, seed=1, ppi=None):
    w_in, h_in = w_ft * IN, h_ft * IN
    ppi = ppi or max(2.0, min(14.0, 1500 / max(w_in, h_in)))
    k = (kind, round(w_in), round(h_in), sc, seed, round(ppi, 1))
    if k not in _T:
        p = dict(tex=kind, sc=sc, seed=seed, marks=[], text=None, part='', piece='', label='', folds=[], shape=None)
        _T[k] = tx.render(p, max(4, int(w_in * ppi)), max(4, int(h_in * ppi)), max(2, int(ppi))).convert('RGBA')
    return _T[k]

def part(piece, start):
    return bp._part(piece, start)

_P = {}
WIN = [(42, 36, 40)]
def part_img(piece, start, ppi=14, fill='win'):
    if fill == 'win': fill = WIN[0]
    k = (piece, start, ppi, fill)
    if k not in _P:
        im = mb.part_image(part(piece, start), ppi)
        if fill is not None:
            a = np.array(im); m = (a[..., 0] == 235) & (a[..., 1] == 235) & (a[..., 2] == 235)
            a[m] = tuple(fill) + ((255,) if a.shape[2] == 4 else ()); im = Image.fromarray(a)
        _P[k] = im
    return _P[k]

def solid(rgb, a=255): return Image.new('RGBA', (8, 8), tuple(rgb) + (a,))

def shade(im, k):
    if abs(k - 1) < .01: return im
    r, g, b, a = im.split(); f = lambda c: max(0, min(255, int(c * k)))
    return Image.merge('RGBA', (r.point(f), g.point(f), b.point(f), a))

# ---------------- drawing ----------------
def homography(src, dst):
    """PIL PERSPECTIVE coefficients mapping output (dst) points to input (src) points."""
    A, B = [], []
    for (x, y), (u, v) in zip(dst, src):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; B += [u, v]
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()

class Canvas:
    def __init__(s, bg):
        s.im = Image.new('RGBA', (W, H), bg + (255,)); s.items = []; s.dim = 1.0
    def quad(s, pr, pts3, img, k=1.0, alpha=1.0, src=None, bias=0.0):
        pp = [pr(*q) for q in pts3]
        if min(q[2] for q in pp) < .2: return
        depth = sum(q[2] for q in pp) / 4 + bias
        s.items.append((depth, ('quad', [(q[0], q[1]) for q in pp], img, k, alpha, src)))
    def poly(s, pr, pts3, rgb, k=1.0, alpha=1.0, img=None):
        pp = [pr(*q) for q in pts3]
        if min(q[2] for q in pp) < .2: return
        s.items.append((sum(q[2] for q in pp) / len(pp), ('poly', [(q[0], q[1]) for q in pp], rgb, k, alpha, img)))
    def sprite(s, depth, fn, bright=False): s.items.append((depth, ('fn', fn, bright)))
    def render(s):
        for d, it in sorted(s.items, key=lambda t: -t[0]):
            if it[0] == 'quad': s._quad(*it[1:])
            elif it[0] == 'poly': s._poly(*it[1:])
            elif it[2] or s.dim >= .99: it[1](s.im)
            else:
                lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); it[1](lay); s.im.alpha_composite(shade(lay, s.dim))
        return s.im
    def _quad(s, pts, img, k, alpha, src):
        img = shade(img, k)
        x0 = max(0, int(min(p[0] for p in pts)) - 1); y0 = max(0, int(min(p[1] for p in pts)) - 1)
        x1 = min(W, int(max(p[0] for p in pts)) + 2); y1 = min(H, int(max(p[1] for p in pts)) + 2)
        if x1 <= x0 or y1 <= y0: return
        w, h = img.size; srcq = src or [(0, h), (w, h), (w, 0), (0, 0)]       # order: bottom-left, bottom-right, top-right, top-left
        try: c = homography(srcq, [(p[0] - x0, p[1] - y0) for p in pts])
        except np.linalg.LinAlgError: return
        out = img.transform((x1 - x0, y1 - y0), Image.PERSPECTIVE, c, Image.BICUBIC)
        m = Image.new('L', out.size, 0); ImageDraw.Draw(m).polygon([(p[0] - x0, p[1] - y0) for p in pts], fill=int(255 * alpha))
        m = ImageChops.multiply(m, out.split()[3]); s.im.paste(out.convert('RGB'), (x0, y0), m)
    def _poly(s, pts, rgb, k, alpha, img):
        c = tuple(max(0, min(255, int(v * k))) for v in rgb)
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).polygon(pts, fill=c + (int(255 * alpha),))
        s.im.alpha_composite(lay)

def face_k(nx, ny, nz=0.0):
    """Daylight from the front-left and above."""
    l = math.sqrt(nx * nx + ny * ny + nz * nz) or 1
    return .66 + .40 * max(0, (nx * -.45 + ny * .75 + nz * .9) / l)

def prism(cv, pr, poly, z0, z1, side, top=None, side_fn=None, k=1.0):
    """Extruded polygon: each visible side gets a texture (side(edge_len_ft) or side_fn(i, edge) -> img)."""
    n = len(poly); cx = sum(q[0] for q in poly) / n; cy = sum(q[1] for q in poly) / n; cam = pr.cam
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]; mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; nx, ny = b[1] - a[1], -(b[0] - a[0])
        if (mx - cx) * nx + (my - cy) * ny < 0: nx, ny = -nx, -ny
        if (cam[0] - mx) * nx + (cam[1] - my) * ny <= 0: continue
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        img = side_fn(i, (a, b), (nx, ny)) if side_fn else side(L)
        if img is None: continue
        # keep the image upright and reading left to right as seen from the camera
        cross = (b[0] - a[0]) * (cam[1] - my) - (b[1] - a[1]) * (cam[0] - mx)
        A, B = (a, b) if cross < 0 else (b, a)
        cv.quad(pr, [(A[0], A[1], z0), (B[0], B[1], z0), (B[0], B[1], z1), (A[0], A[1], z1)], img, k * face_k(nx, ny))
    if top is not None:
        xs = [q[0] for q in poly]; ys = [q[1] for q in poly]
        if isinstance(top, tuple): cv.poly(pr, [(x, y, z1) for x, y in poly], top, k * 1.08)
        else:
            img = top(max(xs) - min(xs), max(ys) - min(ys))
            if len(poly) == 4: cv.quad(pr, [(x, y, z1) for x, y in (poly[3], poly[2], poly[1], poly[0])], img, k * 1.08)
            else: _tex_poly(cv, pr, poly, z1, img, k * 1.08)

def _tex_poly(cv, pr, poly, z, img, k):
    """Texture an irregular flat polygon: map its bounding box, cut to the polygon."""
    xs = [q[0] for q in poly]; ys = [q[1] for q in poly]; X0, X1, Y0, Y1 = min(xs), max(xs), min(ys), max(ys)
    w, h = img.size; m = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).polygon([((x - X0) / (X1 - X0) * w, (y - Y0) / (Y1 - Y0) * h) for x, y in poly], fill=255)
    img = img.copy(); img.putalpha(m)
    cv.quad(pr, [(X0, Y1, z), (X1, Y1, z), (X1, Y0, z), (X0, Y0, z)], img, k, src=[(0, h), (w, h), (w, 0), (0, 0)])

# ---------------- stand-in figures (statues the parish already has) ----------------
def figure_sprite(pr, x, y, z, h_ft, kind, night=False):
    X, Y, fw = pr(x, y, z); _, Yt, _ = pr(x, y, z + h_ft); hp = Y - Yt
    if fw < .3 or hp < 2: return None
    r = random.Random(int(x * 100 + y * 10))
    def fn(im):
        d = ImageDraw.Draw(im, 'RGBA'); s = hp
        robe = {'shepherd': (112, 84, 52), 'joseph': (150, 112, 55), 'mary': (58, 91, 168), 'boy': (140, 110, 70), 'soldier': (120, 70, 50),
                'scribe': (200, 185, 150), 'traveller': (130, 100, 70), 'king': (90, 60, 120)}.get(kind, (120, 100, 80))
        if kind in ('sheep', 'lamb'):
            w = s * 1.5; d.ellipse([X - w / 2, Y - s * .8, X + w / 2, Y - s * .1], fill=(236, 230, 214)); d.ellipse([X + w * .3, Y - s * .9, X + w * .62, Y - s * .5], fill=(60, 50, 45))
            for lx in (-.3, -.1, .15, .3): d.line([(X + w * lx, Y - s * .2), (X + w * lx, Y)], fill=(60, 50, 45), width=max(1, int(s * .08)))
            return
        if kind in ('donkey', 'ox', 'camel', 'dog'):
            col = {'donkey': (120, 115, 110), 'ox': (150, 120, 85), 'camel': (190, 160, 110), 'dog': (170, 140, 100)}[kind]; w = s * 1.6
            d.ellipse([X - w / 2, Y - s * .85, X + w / 2, Y - s * .35], fill=col); d.polygon([(X + w * .35, Y - s * .7), (X + w * .65, Y - s * 1.05), (X + w * .75, Y - s * .85), (X + w * .45, Y - s * .5)], fill=col)
            for lx in (-.35, -.2, .2, .35): d.line([(X + w * lx, Y - s * .45), (X + w * lx, Y)], fill=tuple(int(c * .7) for c in col), width=max(1, int(s * .1)))
            return
        if kind == 'angel':
            lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(lay)
            gd.ellipse([X - s * .45, Y - s * 1.05, X + s * .45, Y + s * .05], fill=(225, 232, 255, 120 if night else 45))
            im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(max(1, s * .12))))
            lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(lay)
            for sg in (-1, 1):                                                       # tulle wings, see-through
                gd.polygon([(X + sg * s * .06, Y - s * .7), (X + sg * s * .38, Y - s * .95), (X + sg * s * .42, Y - s * .7), (X + sg * s * .1, Y - s * .5)], fill=(250, 250, 255, 150))
            gd.polygon([(X - s * .2, Y), (X + s * .2, Y), (X + s * .07, Y - s * .72), (X - s * .07, Y - s * .72)], fill=(252, 250, 244, 215))
            gd.ellipse([X - s * .075, Y - s * .88, X + s * .075, Y - s * .73], fill=(255, 252, 245, 255))
            gd.ellipse([X - s * .1, Y - s * .95, X + s * .1, Y - s * .9], outline=(242, 184, 75, 255), width=max(1, int(s * .025)))
            im.alpha_composite(lay)
            return
        bw = s * .32
        d.polygon([(X - bw * .75, Y), (X + bw * .75, Y), (X + bw * .45, Y - s * .78), (X - bw * .45, Y - s * .78)], fill=robe)
        d.polygon([(X - bw * .2, Y - s * .7), (X + bw * .55, Y - s * .25), (X + bw * .3, Y - s * .2)], fill=tuple(int(c * .8) for c in robe))
        d.ellipse([X - s * .1, Y - s * .98, X + s * .1, Y - s * .76], fill=(170, 125, 90))
        head = (235, 225, 200) if kind in ('shepherd', 'boy', 'traveller') else (58, 91, 168) if kind == 'mary' else None
        if head: d.pieslice([X - s * .13, Y - s * 1.02, X + s * .13, Y - s * .74], 180, 360, fill=head)
        if kind == 'shepherd': d.line([(X + bw * .9, Y), (X + bw * .9, Y - s * 1.05)], fill=(90, 65, 40), width=max(1, int(s * .04)))
    return (fw, fn)

def tree_sprite(pr, x, y, h_ft, kind):
    X, Y, fw = pr(x, y, 0); _, Yt, _ = pr(x, y, h_ft); hp = Y - Yt
    if fw < .3: return None
    r = random.Random(int(x * 31 + y * 7))
    def fn(im):
        d = ImageDraw.Draw(im, 'RGBA'); s = hp
        if kind == 'palm':
            d.line([(X, Y), (X + s * .05, Y - s * .5), (X - s * .02, Y - s)], fill=(120, 95, 65), width=max(2, int(s * .05)))
            for i in range(9):
                a = -math.pi / 2 + (i - 4) * .38; L = s * r.uniform(.32, .42)
                pts = [(X - s * .02, Y - s)];
                for t in (.35, .7, 1): pts.append((X - s * .02 + math.cos(a) * L * t, Y - s + math.sin(a) * L * t + (t * t) * L * .55))
                d.line(pts, fill=(105, 122, 70), width=max(2, int(s * .035)))
            return
        d.line([(X, Y), (X - s * .05, Y - s * .45), (X + s * .03, Y - s * .62)], fill=(95, 80, 60), width=max(2, int(s * .07)))
        col = (125, 138, 74) if kind != 'thorn' else (120, 105, 70)
        lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        for i in range(60 if kind != 'thorn' else 14):
            cx, cy = X + r.uniform(-.26, .26) * s, Y - s * (.66 if kind != 'thorn' else .25) + r.uniform(-.22, .16) * s; rr = s * r.uniform(.025, .06)
            k = r.uniform(.7, 1.2); ld.ellipse([cx - rr, cy - rr * .7, cx + rr, cy + rr * .7], fill=tuple(int(c * k) for c in col) + (215,))
        for j in range(5):
            a = -math.pi / 2 + (j - 2) * .45; ld.line([(X, Y - s * .45), (X + math.cos(a) * s * .25, Y - s * .45 + math.sin(a) * s * .3)], fill=(95, 80, 60, 255), width=max(1, int(s * .02)))
        im.alpha_composite(lay)
    return (fw, fn)

# ---------------- the scene ----------------
def cave_face(night):
    """Cave front print with the arch opened onto a warm lit interior: manger, Holy Family, ox and donkey (stand-ins)."""
    ppi = 14; im = texture('crag:final', 52 / IN, 40 / IN, 5.0, 9, ppi=ppi).copy()
    om = Image.new('L', im.size, 0); r_ = random.Random(4)      # sculpted, uneven outline (no straight edges)
    top = [(x, r_.uniform(0, 5) * ppi) for x in np.linspace(0, im.width, 14)]
    ImageDraw.Draw(om).polygon([(0, im.height)] + [(r_.uniform(0, 2) * ppi, im.height * .4)] + top + [(im.width - r_.uniform(0, 2) * ppi, im.height * .4), (im.width, im.height)], fill=255)
    im.putalpha(om)
    X0, Y0, X1, Y1 = [v * ppi for v in (8, 10, 44, 40)]; w, h = int(X1 - X0), int(Y1 - Y0)
    inner = Image.new('RGBA', (w, h), (60, 40, 25, 255)); d = ImageDraw.Draw(inner, 'RGBA')
    rk = texture('crag:dark', w / ppi / IN, h / ppi / IN, sc=2.0, seed=19, ppi=ppi)
    inner.paste(rk.resize((w, h)), (0, 0))
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    gd.ellipse([w * .15, h * .25, w * .85, h * 1.2], fill=(242, 184, 75, 150 if night else 90)); inner.alpha_composite(glow.filter(ImageFilter.GaussianBlur(w * .12)))
    d.rectangle([0, h * .86, w, h], fill=(120, 95, 60, 255))
    for i in range(40): x = random.Random(i).uniform(0, w); d.line([(x, h * .86), (x + 6, h * .83)], fill=(210, 180, 110, 255), width=2)
    f = lambda xc, s, kind: figure_sprite(lambda x, y, z: (xc, h * .93 - z * s, 5), xc, 0, 0, 1, kind)
    for xc, kind, s in ((w * .2, 'donkey', h * .32), (w * .82, 'ox', h * .3)):
        fn = figure_sprite(lambda x, y, z, xc=xc, s=s: (xc, h * .9 - z * s, 5), 0, 0, 0, 1, kind); fn and fn[1](inner)
    mg = (w * .5, h * .9); d.rectangle([mg[0] - w * .1, mg[1] - h * .16, mg[0] + w * .1, mg[1]], fill=(205, 192, 160, 255))
    d.rectangle([mg[0] - w * .1, mg[1] - h * .18, mg[0] + w * .1, mg[1] - h * .14], fill=(210, 180, 110, 255))
    d.ellipse([mg[0] - w * .05, mg[1] - h * .22, mg[0] + w * .05, mg[1] - h * .15], fill=(255, 241, 207, 255))
    for xc, kind, s in ((w * .32, 'mary', h * .5), (w * .68, 'joseph', h * .62)):
        fn = figure_sprite(lambda x, y, z, xc=xc, s=s: (xc, h * .92 - z * s, 5), 0, 0, 0, 1, kind); fn and fn[1](inner)
    m = Image.new('L', (w, h), 0); dm = ImageDraw.Draw(m); r = w / 2
    dm.rectangle([0, r, w, h], fill=255); dm.pieslice([0, 0, w, 2 * r], 180, 360, fill=255)
    im.paste(inner, (int(X0), int(Y0)), m)
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).pieslice([X0 - 8, Y0 - 8, X1 + 8, Y0 + w + 8], 180, 360, outline=(30, 20, 12, 200), width=int(ppi * 1.2))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(ppi * .6)))
    return im

def house_faces(key, fac):
    ppi = 12
    def fn(i, edge, n):
        nx, ny = n
        if abs(nx) > abs(ny): return part_img(key, 'front wall', ppi) if nx < 0 else None
        return part_img(key, 'side wall, front', ppi) if ny > 0 else part_img(key, 'side wall, back', ppi)
    return fn

def build(night=False, pr=None):
    pr = pr or camera()
    bg = (58, 54, 52) if not night else (14, 14, 20)
    cv = Canvas(bg); k = 1.0 if not night else .28; cv.dim = 1.0 if not night else .35
    # church: floor, walls above the banners
    cv.poly(pr, [(-12, 30, -2), (20, 30, -2), (20, -3, -2), (-12, -3, -2)], (78, 72, 66), k * .9)
    cv.quad(pr, [(-6, 0, 7), (9, 0, 7), (9, 0, 13), (-6, 0, 13)], solid((120, 112, 100)), k * .8)
    cv.quad(pr, [(9, 0, 7), (9, 22, 7), (9, 22, 13), (9, 0, 13)], solid((120, 112, 100)), k * .7)
    cv.quad(pr, [(-6, 0, -2), (0, 0, -2), (0, 0, 7), (-6, 0, 7)], solid((110, 102, 92)), k * .7)
    cv.quad(pr, [(9, 16, -2), (9, 22, -2), (9, 22, 7), (9, 16, 7)], solid((110, 102, 92)), k * .6)
    # banners (the real print files)
    bdir = os.path.join(ROOT, '2026', 'banners')
    for fn_, q in (('back-banner-9x7ft.jpg', [(0, -.02, 0), (9, -.02, 0), (9, -.02, 7), (0, -.02, 7)]), ('right-banner-16x7ft.jpg', [(8.98, 0, 0), (8.98, 16, 0), (8.98, 16, 7), (8.98, 0, 7)])):
        b = Image.open(os.path.join(bdir, fn_)).convert('RGBA'); b.thumbnail((1800, 1800)); cv.quad(pr, q, b, k * (1 if not night else 1.6))
    for e in mv.E:
        nm, b, z0, z1, poly = e['name'], e['b'], e['z0'], e['z1'], e['poly']
        if e.get('hidden') or b in ('M', 'J') or nm.startswith(('night-sky', 'field flood', 'angel lamp')): continue
        if nm == 'deck + skirting':
            prism(cv, pr, poly, z0, z1, lambda L: solid((22, 22, 26)), top=lambda w, h: texture('ground', w, h, 2.0, 5), k=k)
        elif nm.startswith('upper layer'):
            prism(cv, pr, poly, z0, z1, lambda L: texture('stone', L, 1.5, 3.0, 7), top=lambda w, h: texture('ground', w, h, 2.0, 6), k=k)
        elif nm == 'rock hill':
            prism(cv, pr, poly, z0, z1, lambda L: texture('crag:final', L, 3.3, 6.0, int(L * 10)), top=(96, 76, 52), k=k)
        elif nm == 'cave':
            cf = cave_face(night); a, b = poly[0], poly[1]; n = (-.54, .84); o = .75
            A, B = (a[0] + n[0] * o, a[1] + n[1] * o), (b[0] + n[0] * o, b[1] + n[1] * o)
            cv.quad(pr, [(A[0], A[1], 0), (B[0], B[1], 0), (B[0], B[1], 3.33), (A[0], A[1], 3.33)], cf, (k if not night else .9) * 1.02, bias=-1.5)
        elif nm == 'Holy Family': continue
        elif nm == 'guest room':
            def gfn(i, edge, n):
                L = math.dist(*edge); return part_img('C3', 'front wall', 12) if L > 3 else part_img('C3', 'side wall, door', 12)
            prism(cv, pr, poly, z0, z1, None, side_fn=gfn, top=lambda w, h: part_img('C4', 'roof, top layer', 12), k=k)
        elif nm.startswith('house'):
            key = 'G' + nm.split()[1]
            prism(cv, pr, poly, z0, z1, None, side_fn=house_faces(key, None), top=lambda w, h, key=key: part_img(key, 'flat roof', 12), k=k)
        elif nm == 'street':
            st = part_img('G6', 'street', 8).rotate(180, expand=True)
            cv.quad(pr, [(poly[0][0], poly[0][1], .06), (poly[1][0], poly[1][1], .06), (poly[2][0], poly[2][1], .06), (poly[3][0], poly[3][1], .06)], st, k * 1.05)
        elif nm == 'well': prism(cv, pr, poly, z0, z1, lambda L: texture('stone', L, .6, .9, 3), top=lambda w, h: texture('water', w, h, 1, 3), k=k)
        elif nm == 'market stall':
            prism(cv, pr, poly, 0, .45, lambda L: part_img('G10', 'counter front', 14), top=lambda w, h: part_img('G10', 'counter top', 14), k=k)
            prism(cv, pr, [(x, y) for x, y in poly], 1.2, 1.3, lambda L: texture('awning', L, .1, 1, 2), top=lambda w, h: texture('awning', w, h, 1, 2), k=k)
        elif nm in ('sheepfold',): prism(cv, pr, poly, z0, z0 + .25, lambda L: texture('stone', L, .25, .9, 4), top=lambda w, h: texture('ground', w, h, 1, 2), k=k)
        elif nm == 'watchtower':
            sq = [(2.5, .5), (3.5, .5), (3.5, 1.5), (2.5, 1.5)]
            prism(cv, pr, sq, z0, z1, lambda L: part_img('E3', 'tower front', 12), top=lambda w, h: part_img('E3', 'top platform', 12), k=k)
        elif nm in ('terrace wall', 'stone water trough', 'front dry-stone wall'):
            prism(cv, pr, poly, z0, z1, lambda L: texture('stone', L, z1 - z0, 1.4, 5), top=lambda w, h: texture('stone', w, h, 1.4, 6), k=k)
        elif nm.startswith('shepherds tent'):
            prism(cv, pr, poly, 0, .6, lambda L: texture('tent', L, .6, 1, 4), top=lambda w, h: texture('tent', w, h, 1, 5), k=k)
        elif nm == 'far-village rock ridge':
            prism(cv, pr, poly, z0, z1, lambda L: texture('cliffpale', L, 3, 1.4, 8), top=lambda w, h: texture('cliffpale', w, h, 1.4, 9), k=k)
        elif nm == 'far village':
            r = random.Random(3)
            for i in range(10):
                x, y = 7.85 + r.uniform(0, .45), 5.3 + i * .36; s = r.uniform(.2, .32)
                prism(cv, pr, [(x, y), (x + s, y), (x + s, y + s * .8), (x, y + s * .8)], 3.0, 3.0 + s, lambda L: texture('farhouse', L, .3, .35, i), top=(225, 220, 205), k=k)
        elif nm.startswith('Magi shelf'):
            prism(cv, pr, poly, 3.6, 3.68, lambda L: texture('rock', L, .1, .8, 2), top=lambda w, h: texture('rock', w, h, .8, 2), k=k)
            for i in range(5):
                f = figure_sprite(pr, 8.85, 5.6 + i * .55, 3.68, .28, 'camel' if i % 2 else 'king', night); f and cv.sprite(f[0], f[1])
        elif nm.startswith('pond'):
            prism(cv, pr, poly, 0, .1, lambda L: texture('stone', L, .1, .6, 1), top=lambda w, h: texture('water', w, h, 1, 7), k=k)
        elif nm == 'rock outcrop':
            r = random.Random(21)
            for j in range(14):
                cx, cy = r.uniform(.15, 1.45), r.uniform(13.75, 15.85); rad = r.uniform(.25, .5); hh = r.uniform(.25, .95) * (1.15 if cy < 15 else .7)
                if cx < 1.05 and cy > 15: continue                      # hatch C stays clear
                pts = [(cx + rad * r.uniform(.7, 1.1) * math.cos(t), cy + rad * r.uniform(.7, 1.1) * math.sin(t)) for t in [i * 2 * math.pi / 7 for i in range(7)]]
                prism(cv, pr, pts, 0, hh, lambda L, j=j: texture('rock', L, .8, .5, 30 + j), top=lambda w, h, j=j: texture('rock', w, h, .5, 50 + j), k=k * r.uniform(.75, .95))
        elif nm == 'boulder': prism(cv, pr, poly, z0, z1, lambda L: texture('rock', L, .3, .6, 13), top=(140, 128, 110), k=k)
        elif nm == 'plaque': prism(cv, pr, [(3.2, 15.8), (5.2, 15.8), (5.2, 15.85), (3.2, 15.85)], .4, .82, lambda L: texture('wood', L, .42, 1, 2), top=(150, 115, 70), k=k)
        elif nm == 'path of light':
            cv.poly(pr, [(x, y, .04) for x, y in poly], (242, 184, 75), 1.0 if not night else 1.15, .85)
        elif e['kind'] == 'tree':
            kind = 'palm' if 'palm' in nm else 'thorn' if 'thorn' in nm else 'olive'
            cx = sum(q[0] for q in poly) / len(poly); cy = sum(q[1] for q in poly) / len(poly)
            t = tree_sprite(pr, cx, cy, z1, kind); t and cv.sprite(t[0], t[1])
        elif e['kind'] == 'star':
            cx = sum(q[0] for q in poly) / len(poly); cy = sum(q[1] for q in poly) / len(poly); X, Y, fw = pr(cx, cy, 11.5); R = 1.0 * pr.F / fw
            def star(im, X=X, Y=Y, R=R):
                g = Image.new('RGBA', im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
                gd.ellipse([X - R * 1.6, Y - R * 1.6, X + R * 1.6, Y + R * 1.6], fill=(255, 220, 140, 120 if night else 50)); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(R * .5)))
                pts = [(X + (R if i % 2 == 0 else R * .4) * math.cos(-math.pi / 2 + i * math.pi / 5), Y + (R if i % 2 == 0 else R * .4) * math.sin(-math.pi / 2 + i * math.pi / 5)) for i in range(10)]
                ImageDraw.Draw(im).polygon(pts, fill=(242, 184, 75))
            cv.sprite(fw, star, True)
            for j in range(5):            # gold rays star -> cave roof
                a, bb = pr(cx, cy, 11.5), pr(4.4 + j * .3, 7.4 + j * .15, 3.3)
                cv.sprite(min(a[2], bb[2]), lambda im, a=a, bb=bb: ImageDraw.Draw(im, 'RGBA').line([a[:2], bb[:2]], fill=(242, 200, 110, 140), width=2), True)
        elif e['kind'] == 'strands':
            cx = sum(q[0] for q in poly) / len(poly); cy = sum(q[1] for q in poly) / len(poly)
            for i in range(18):
                an = 2 * math.pi * i / 18; A = pr(cx + .9 * math.cos(an), cy + .9 * math.sin(an), z1); B = pr(cx + .9 * math.cos(an), cy + .9 * math.sin(an), z0)
                cv.sprite(A[2], lambda im, A=A, B=B: ImageDraw.Draw(im, 'RGBA').line([A[:2], B[:2]], fill=(235, 235, 245, 150), width=1))
        elif e['kind'] == 'spiral':
            a, bb = poly
            for i in range(90):
                t = i / 89; px = a[0] + (bb[0] - a[0]) * t; py = a[1] + (bb[1] - a[1]) * t; dx, dy = bb[0] - a[0], bb[1] - a[1]; ln = math.hypot(dx, dy)
                o = 1.25 * math.sin(2 * math.pi * 3 * t); X, Y, fw = pr(px - dy / ln * o, py + dx / ln * o, z1 - (z1 - z0) * t); R = .3 * pr.F / max(fw, .5)
                def puff(im, X=X, Y=Y, R=R):
                    g = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([X - R, Y - R * .7, X + R, Y + R * .7], fill=(240, 242, 250, 150)); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(R * .3)))
                cv.sprite(fw, puff, True)
                if i % 3 == 0:
                    f = figure_sprite(pr, px - dy / ln * o, py + dx / ln * o, z1 - (z1 - z0) * t - .2, .35, 'angel', night); f and cv.sprite(f[0] - .01, f[1], True)
        elif nm == 'campfire':
            X, Y, fw = pr(1.0, 8.35, .05)
            def fire(im, X=X, Y=Y, s=pr.F / fw):
                g = Image.new('RGBA', im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g); gd.ellipse([X - s * .5, Y - s * .5, X + s * .5, Y + s * .2], fill=(242, 150, 60, 170 if night else 70)); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(s * .15)))
                ImageDraw.Draw(im).polygon([(X - s * .1, Y), (X, Y - s * .25), (X + s * .1, Y)], fill=(242, 184, 75))
            cv.sprite(fw, fire, True)
        else:   # figures and animals (already available statues): stand-in shapes
            cx = sum(q[0] for q in poly) / len(poly); cy = sum(q[1] for q in poly) / len(poly)
            if nm == 'sheep': f = [figure_sprite(pr, cx, cy, 0, .35, 'sheep', night)]
            elif nm == 'shepherd': f = [figure_sprite(pr, cx, cy, 0, 1.0, 'shepherd', night)]
            elif nm.startswith('shepherd lying'): f = [figure_sprite(pr, cx, cy, 0, .3, 'sheep', night)]
            elif 'angel' in nm: f = [figure_sprite(pr, cx, cy, z0, z1 - z0, 'angel', night)]
            elif nm.startswith('census'): f = [figure_sprite(pr, cx - .3, cy, 0, 1.0, 'soldier', night), figure_sprite(pr, cx + .3, cy, 0, .8, 'scribe', night)]
            elif nm == 'donkeys': f = [figure_sprite(pr, cx - .3, cy, 0, .7, 'donkey', night), figure_sprite(pr, cx + .3, cy + .1, 0, 1.0, 'traveller', night)]
            elif nm.startswith('shepherd boy'): f = [figure_sprite(pr, cx, cy, 0, 1.2, 'boy', night), figure_sprite(pr, cx + .3, cy + .2, 0, .3, 'lamb', night)]
            elif nm == 'sleeping dog': f = [figure_sprite(pr, cx, cy, 0, .25, 'dog', night)]
            elif nm == 'water jar': prism(cv, pr, poly, 0, .4, lambda L: solid((165, 88, 58)), top=(120, 60, 40), k=k); f = []
            elif nm == 'herbs and reeds': t = tree_sprite(pr, cx, cy, .5, 'olive'); f = [t]
            elif nm == 'chickens': f = [figure_sprite(pr, cx, cy, 0, .12, 'dog', night)]
            else: f = []
            for q in f:
                if q: cv.sprite(q[0], q[1], 'angel' in nm)
    im = cv.render().convert('RGB')
    if night:   # warm windows and lamps glow a little
        im = Image.blend(im, im.filter(ImageFilter.GaussianBlur(6)), .15)
    return im

def label(im, text):
    d = ImageDraw.Draw(im); f = tx.font(26, True)
    d.rectangle([0, H - 52, W, H], fill=(20, 20, 26)); d.text((24, H - 42), text, font=f, fill=(255, 241, 207))
    return im

if __name__ == '__main__':
    day = build(False); label(day, 'From the public spot · hand-sculpted rock cave and hill, printed foam-board houses, real banner prints · figures as simple shapes')
    p = os.path.join(OUT, 'final-3d-day.jpg'); day.save(p, quality=90); print(p)
    WIN[0] = (242, 184, 75); _P.clear(); _T.clear()
    night = build(True); label(night, 'Night: lamps, windows, cave and path of light lit (gold), the rest dim')
    p = os.path.join(OUT, 'final-3d-night.jpg'); night.save(p, quality=90); print(p)
