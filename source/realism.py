"""Realism layer for the printed foam-board parts (from the one-board trial house, Dec 2026).
pre(p, img, dpi): after the base texture, before doors/windows/props are painted:
    lime-plaster relief and stains, plaster fallen off in patches showing the stone under it, cracks,
    rain streaks from the top, a dirty base band; stone gets relief, darker joints and moss; wood gets grain
    relief and a grey, darker foot; roofs get mud stains and straw.
post(p, img, dpi): after everything is painted: soot above doors and windows, beam ends with stain streaks
    on house fronts, one shared fine grain and light variation over the whole part so walls, props and
    doors read as one weathered surface."""
import math, random
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
import textures as T
import board_tex as tx

def _setup(dpi):
    T.PX = dpi / 25.4
    globals()['K'] = dpi          # px per inch

def _arr(img): return np.asarray(img.convert('RGB')).astype(float) / 255
def _img(a): return Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8))
def _grid(H, W):
    yy, xx = np.mgrid[0:H, 0:W]; return xx / K, yy / K      # inches, y down
def _rel(hgt, k_mm):
    # relief strength is defined per mm so it looks the same at any dpi
    return T.relief(hgt, k_mm * (T.PX / 7.874))

def _avoid(p):
    """rectangles (inches, y down) that doors, windows, niches and painted props will cover"""
    out = []
    for mk in p['marks']:
        k = mk[0]
        if k in ('door', 'win', 'niche', 'rug', 'pwin', 'pdoor', 'arch'): _, x, y, w, h = mk[:5]; out.append((x - .8, y - 1.2, w + 1.6, h + 2.4))
        elif k == 'paint': _, kd, x, yb, w, h, ex = mk; out.append((x - .5, yb - h - .5, w + 1, h + 1))
    return out

def _hit(r, x, y, pad=0):
    return any(a - pad < x < a + w + pad and b - pad < y < b + h + pad for a, b, w, h in r)

def plaster(p, img, dpi, seed):
    a = _arr(img); H, W = a.shape[:2]; X, Y = _grid(H, W); wi, hi = p['w'], p['h']
    hgt = T.fbm(H, W, 4.0, 3, seed + 6) + .5 * T.fbm(H, W, 1.6, 2, seed + 7) + 1.5 * T.fbm(H, W, 24, 2, seed + 8)
    lum = np.clip(_rel(hgt, 1.7), .93, 1.07)
    lum *= 1 - .09 * np.clip((T.fbm(H, W, 60, 3, seed + 4) - .55) * 3, 0, 1)
    lum *= .95 + .07 * T.fbm(H, W, 90, 2, seed + 5)
    a = a * lum[..., None]
    # plaster fallen off: show the unwashed stone of the same wall underneath
    big = wi * hi > 90
    if big:
        raw = _arr(tx.blocks(W, H, dpi, p['sc'], p['seed'], wash=0.0))
        raw = (raw * .62 + np.array(T.OCHRE) * .3) * (.85 + .2 * T.fbm(H, W, 6, 2, seed + 9))[..., None]
        rng = random.Random(seed); av = _avoid(p); n = 3 if wi * hi > 250 else 2
        for i in range(n):
            for _ in range(60):
                cx, cy = rng.uniform(1.2, wi - 1.2), rng.uniform(1.8, hi - 2.2)
                if not _hit(av, cx, cy, 1.0): break
            rx, ry = rng.uniform(.9, 1.7), rng.uniform(.6, 1.1)
            pert = T.fbm(H, W, 10, 3, seed + 20 + i)
            m = ((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2 + (pert - .5) * .9 < 1
            a = np.where(m[..., None], raw, a)
            d = max(1, int(.09 * K))
            ms = np.zeros_like(m); ms[d:, d:] = m[:-d, :-d]
            a[m & ~ms] *= .45                                   # plaster edge casts a shadow into the hole (top-left)
            a[ms & ~m] = a[ms & ~m] * .5 + np.array(T.WARM) * .5  # lit plaster rim (bottom-right)
    img = _img(a)
    # cracks
    rng = random.Random(seed + 3); dr = ImageDraw.Draw(img); av = _avoid(p)
    for i in range(2 if big else 1):
        x, y = rng.uniform(.5, wi - .5), rng.uniform(.6, hi * .7); ang = rng.uniform(0, 2 * math.pi); pts = [(x * K, y * K)]
        for _ in range(rng.randint(14, 30)):
            ang += rng.uniform(-.6, .6); x += .09 * math.cos(ang); y += .09 * math.sin(ang); pts.append((x * K, y * K))
        dr.line(pts, fill=(118, 86, 52), width=max(1, K // 60))
        dr.line([(px + 1, py + 1) for px, py in pts], fill=(250, 240, 214), width=1)
    a = _arr(img)
    # rain streaks from the top edge
    for i in range(int(wi / 1.6)):
        x = rng.uniform(.2, wi - .2); L = rng.uniform(1, min(4.5, hi * .45)); wd = rng.uniform(.12, .35)
        wob = (T.fbm(H, W, 30, 2, seed + 40 + i) - .5) * wd
        m = (np.abs(X - x - wob) < wd / 2) & (Y < L)
        s = ndi.gaussian_filter(m.astype(float), max(1, .04 * K)) * (1 - np.clip(Y / L, 0, 1)) ** .7
        a = a * (1 - s[..., None] * .22) + np.array(T.UMBER) * .7 * (s[..., None] * .22)
    # dirty base band (splash) with a ragged edge
    band = min(1.6, hi * .2); edge = band + (T.fbm(H, W, 20, 3, seed + 50) - .5) * band * .8
    t = np.clip((Y - (hi - edge)) / band, 0, 1)
    a = a * (1 - t[..., None] * .5) + np.array(T.OCHRE) * .85 * (t[..., None] * .5)
    return _img(a)

def stone(p, img, dpi, seed):
    a = _arr(img); H, W = a.shape[:2]; X, Y = _grid(H, W)
    lum = np.clip(_rel(T.fbm(H, W, 3.0, 3, seed) + T.fbm(H, W, 14, 2, seed + 1), 7.0), .82, 1.18)
    dark = a.mean(axis=2) < .55                                  # joints
    lum[dark] *= .8
    a = a * lum[..., None]
    a *= (.92 + .1 * T.fbm(H, W, 40, 2, seed + 2))[..., None]
    # moss and damp in the lower joints and foot
    moss = (T.fbm(H, W, 8, 3, seed + 3) > .62) & (Y > p['h'] * .55)
    mm = ndi.gaussian_filter(moss.astype(float), max(1, .03 * K)) * np.clip((Y - p['h'] * .5) / (p['h'] * .5), 0, 1)
    a = a * (1 - mm[..., None] * .45) + np.array(T.OLIVE) * .8 * (mm[..., None] * .45)
    t = np.clip((Y - p['h'] * .8) / (p['h'] * .2), 0, 1)
    a *= (1 - .18 * t)[..., None]
    a[:max(1, int(.05 * K))] = a[:max(1, int(.05 * K))] * .7 + np.array(T.WARM) * .3   # lit top edge
    return _img(a)

def wood(p, img, dpi, seed):
    a = _arr(img); H, W = a.shape[:2]; X, Y = _grid(H, W)
    vert = p['h'] >= p['w']
    g = T.fbm(H, W, 10, 3, seed, aniso=((12, .12) if vert else (.12, 12)))
    a = a * np.clip(_rel(g, 8.0), .84, 1.16)[..., None]
    a = a * .78 + np.array(T.SAND) * .6 * .22                    # sun-greyed
    t = np.clip((Y - p['h'] * .7) / (p['h'] * .3 + 1e-6), 0, 1)
    a *= (1 - .2 * t)[..., None]
    return _img(a)

def roof(p, img, dpi, seed):
    a = _arr(img); H, W = a.shape[:2]
    a = a * np.clip(_rel(T.fbm(H, W, 5, 3, seed) + T.fbm(H, W, 30, 2, seed + 1), 3.0), .9, 1.1)[..., None]
    a *= (1 - .14 * np.clip((T.fbm(H, W, 70, 3, seed + 2) - .55) * 3, 0, 1))[..., None]
    img = _img(a); d = ImageDraw.Draw(img); r = random.Random(seed)
    for _ in range(int(p['w'] * p['h'] * 4)):
        x, y = r.uniform(0, W), r.uniform(0, H); ang = r.uniform(0, math.pi); L = r.uniform(.06, .18) * K
        d.line([(x, y), (x + L * math.cos(ang), y + L * math.sin(ang))], fill=(228, 205, 140) if r.random() < .7 else (150, 115, 60), width=1)
    return img

def cloth(p, img, dpi, seed):
    a = _arr(img); H, W = a.shape[:2]
    a = a * np.clip(_rel(T.fbm(H, W, 18, 3, seed), 4.0), .85, 1.15)[..., None]
    a *= (.9 + .12 * T.fbm(H, W, 40, 2, seed + 1))[..., None]
    return _img(a)

def pre(p, img, dpi):
    _setup(dpi); t = p['tex']; s = p['seed'] * 7 + 11
    if t in ('house', 'limestone') and min(p['w'], p['h']) >= 3: return plaster(p, img, dpi, s)
    if t in ('house', 'limestone'): return cloth(p, img, dpi, s)
    if t == 'stone': return stone(p, img, dpi, s)
    if t == 'wood': return wood(p, img, dpi, s)
    if t in ('roof', 'floor', 'ground'): return roof(p, img, dpi, s)
    if t in ('tent', 'awning'): return cloth(p, img, dpi, s)
    return img

def post(p, im, dpi):
    """im: RGBA part image from make_boards.part_image"""
    _setup(dpi)
    if p['tex'] == 'plain' or p['tex'].startswith('prop:'): return im
    a = np.asarray(im).astype(float) / 255; rgb = a[..., :3]; al = a[..., 3]
    H, W = rgb.shape[:2]; X, Y = _grid(H, W); s = p['seed'] * 13 + 5
    keep = (al > 0) & ~np.all(np.abs(rgb - 235 / 255) < .004, axis=2) & (rgb.max(axis=2) > .03)   # not the cut-outs, not the black cut line
    if p['tex'] in ('house', 'limestone'):
        for mk in p['marks']:
            if mk[0] in ('door', 'win', 'niche'):
                _, x, y, w, h = mk[:5]
                m = (X > x + w * .1) & (X < x + w * .9) & (Y < y - .1) & (Y > y - 1.6 - h * .15)
                sm = ndi.gaussian_filter(m.astype(float), max(1, .35 * K)) * (.75 if mk[0] == 'door' else .5)
                rgb = rgb * (1 - sm[..., None] * .35)
                # contact shadow round the opening
                r = (X > x - .25) & (X < x + w + .25) & (Y > y - .25) & (Y < y + h + .15)
                rs = ndi.gaussian_filter(r.astype(float), max(1, .12 * K)); rgb = rgb * (1 - (rs * (~r))[..., None] * .25)
        if 'front wall' in p['part'] and p['h'] >= 10:
            n = max(3, int(p['w'] / 2.8)); y = .9
            for i in range(n):
                x = p['w'] * (i + .5) / n; d = np.hypot(X - x, Y - y); r = .24
                sh = np.hypot(X - x - .06, Y - y - .07) < r; rgb[sh & (d >= r)] *= .6
                rings = .82 + .18 * np.cos(d * 60)
                col = (np.array(T.OCHRE) * (1 - np.clip(d / r, 0, 1)[..., None] * .4) + np.array(T.UMBER) * np.clip(d / r, 0, 1)[..., None] * .4) * rings[..., None]
                rgb = np.where((d < r)[..., None], col, rgb)
                st = (np.abs(X - x) < .08) & (Y > y + r) & (Y < y + r + 1.4)
                ss = ndi.gaussian_filter(st.astype(float), max(1, .04 * K)) * (1 - np.clip((Y - y - r) / 1.4, 0, 1))
                rgb = rgb * (1 - ss[..., None] * .2) + np.array(T.UMBER) * (ss[..., None] * .2)
    if p['tex'] in ('house', 'limestone'):
        for mk in p['marks']:
            if mk[0] != 'win': continue
            _, x, y, w, h = mk[:5]
            zone = (X > x - w * .9) & (X < x + w * 1.9) & (Y > y - .1) & (Y < y + h + .1)
            brown = zone & (rgb[..., 0] > rgb[..., 2] + .12) & (rgb.max(axis=2) < .7)
            if brown.any():
                g = T.fbm(H, W, 8, 3, s + 70, aniso=(.12, 10))
                rel = np.clip(_rel(g, 9.0), .8, 1.2) * (.9 + .15 * T.fbm(H, W, 30, 2, s + 71))
                rgb = np.where(brown[..., None], (rgb * .8 + np.array(T.SAND) * .55 * .2) * rel[..., None], rgb)
    # one shared grain and light over the whole face
    g = (.965 + .06 * T.fbm(H, W, 35, 2, s)) * (1 + np.random.default_rng(s).normal(0, .014, (H, W)))
    rgb = np.where(keep[..., None], rgb * g[..., None], rgb)
    a[..., :3] = np.clip(rgb, 0, 1)
    return Image.fromarray((a * 255).astype(np.uint8), 'RGBA')
