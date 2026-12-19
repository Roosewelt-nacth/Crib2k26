"""Printable textures for the 1:12 test house. All sizes in mm; images at 200 dpi."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi

DPI = 200
PX = DPI / 25.4
BLEED = 5.0
def px(mm): return int(round(mm * PX))
def rgb(h): h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float) / 255
LIME, SAND, OCHRE, UMBER, OLIVE, TERRA, NB, GOLD, WARM = (rgb(c) for c in ("#EDE3CB", "#D2BC8C", "#B98A3E", "#8A5A2B", "#7D8A4A", "#A5583A", "#15151A", "#F2B84B", "#FFF1CF"))
STONE = rgb("#D9C9A3")


def fbm(h, w, base_mm, octaves=4, seed=0, aniso=(1, 1)):
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w)); amp = 1.0; tot = 0
    for o in range(octaves):
        cell = max(base_mm / (2 ** o), 0.4)
        gh = max(2, int(h / px(cell * aniso[0])) + 2); gw = max(2, int(w / px(cell * aniso[1])) + 2)
        g = rng.random((gh, gw)).astype(np.float32)
        im = Image.fromarray(g, mode="F").resize((w, h), Image.BICUBIC)
        out += np.asarray(im) * amp; tot += amp; amp *= 0.5
    out /= tot
    return (out - out.min()) / (np.ptp(out) + 1e-9)


def relief(hgt, k):
    gy, gx = np.gradient(hgt)
    return 1 + k * (gx + gy)


def lerp(a, b, t): return a + (b - a) * t[..., None] if np.ndim(t) else a + (b - a) * t


class Canvas:
    """Image covering the piece plus bleed. Coordinates: x mm from the piece's left edge, z mm up from its bottom edge."""
    def __init__(self, w, h, bleed=BLEED):
        self.w, self.h, self.b = w, h, bleed
        self.W, self.H = px(w + 2 * bleed), px(h + 2 * bleed)
        self.img = np.zeros((self.H, self.W, 3))
        yy, xx = np.mgrid[0:self.H, 0:self.W]
        self.X = xx / PX - bleed
        self.Z = (self.H - yy) / PX - bleed
    def P(self, x, z): return (px(x + self.b), self.H - px(z + self.b))
    def rect_mask(self, x0, z0, x1, z1): return (self.X >= x0) & (self.X < x1) & (self.Z >= z0) & (self.Z < z1)
    def blend(self, mask, color, alpha=1.0):
        a = (mask.astype(float) * alpha)[..., None]
        self.img = self.img * (1 - a) + np.asarray(color) * a
    def mul(self, mask, k):
        self.img = self.img * (1 - mask[..., None] * (1 - k))
    def soft(self, mask, sigma_mm):
        return ndi.gaussian_filter(mask.astype(float), px(sigma_mm))
    def image(self):
        return Image.fromarray(np.clip(self.img * 255, 0, 255).astype(np.uint8))


# ------------------------------------------------------------------ base materials
def plaster(c, seed, tint=0.3, dark=1.0):
    H, W = c.H, c.W
    m1 = fbm(H, W, 40, 4, seed); m2 = fbm(H, W, 90, 3, seed + 1)
    base = lerp(LIME, SAND, m2 * tint)
    lum = 0.90 + 0.12 * m1
    trowel = fbm(H, W, 8, 3, seed + 2, aniso=(1, 5))
    lum *= 0.975 + 0.05 * trowel
    rng = np.random.default_rng(seed + 3)
    lum *= 1 + rng.normal(0, 0.022, (H, W))
    hgt = fbm(H, W, 2.2, 3, seed + 6) * 1.0 + fbm(H, W, 0.8, 2, seed + 7) * 0.5 + fbm(H, W, 12, 2, seed + 8) * 1.5
    lum *= np.clip(relief(hgt, 3.2), 0.9, 1.1)
    stains = fbm(H, W, 25, 3, seed + 4)
    lum *= 1 - 0.10 * np.clip((stains - 0.55) * 3, 0, 1)
    c.img = base * (lum * dark)[..., None]
    sp = rng.random((H, W))
    c.blend(sp < 0.006, UMBER * 0.9, 0.55)
    c.blend(sp > 0.996, WARM, 0.6)


def wood(c, seed, planks_vertical=True, n=4, color=None, studs=False):
    H, W = c.H, c.W
    col = OCHRE if color is None else color
    g = fbm(H, W, 30, 4, seed, aniso=((8, 0.12) if planks_vertical else (0.12, 8)))
    c.img = lerp(col * 0.78, col * 1.05, g)
    c.img = lerp(c.img, UMBER * 0.7, fbm(H, W, 25, 2, seed + 5) * 0.35)
    c.img = lerp(c.img, SAND * 0.62, 0.28)  # sun-greyed
    gr = fbm(H, W, 6, 3, seed + 9, aniso=((10, 0.1) if planks_vertical else (0.1, 10)))
    c.img *= np.clip(relief(gr, 8.0), 0.82, 1.18)[..., None]
    c.img *= (0.8 + 0.2 * np.clip(c.Z / max(c.h, 1) * 3, 0, 1))[..., None]
    if planks_vertical:
        for i in range(1, n):
            x = -c.b + (c.w + 2 * c.b) * 0 + c.w * i / n
            c.blend(np.abs(c.X - x) < 0.35, NB, 0.75)
            c.blend((c.X - x > 0.35) & (c.X - x < 0.9), WARM, 0.15)
    else:
        for i in range(1, n):
            z = c.h * i / n
            c.blend(np.abs(c.Z - z) < 0.35, NB, 0.75)
    if studs:
        for z in (c.h * 0.2, c.h * 0.5, c.h * 0.8):
            for x in (c.w * 0.18, c.w * 0.82):
                d = np.hypot(c.X - x, c.Z - z)
                c.blend(d < 1.1, NB * 1.4, 0.9); c.blend((d < 0.5) & (c.X < x) & (c.Z > z), WARM, 0.5)
    edge = np.minimum.reduce([c.X, c.w - c.X, c.Z, c.h - c.Z])
    c.mul(edge < 1.2, 0.7)


def mud(c, seed):
    H, W = c.H, c.W
    m = fbm(H, W, 35, 4, seed)
    c.img = lerp(SAND * 0.97, OCHRE * 1.02, m * 0.55)
    c.img *= (0.93 + 0.1 * fbm(H, W, 6, 3, seed + 1, aniso=(1, 4)))[..., None]
    rng = np.random.default_rng(seed + 2)
    im = c.image(); d = ImageDraw.Draw(im)
    for _ in range(int(c.w * c.h / 9)):
        x, z = rng.uniform(-c.b, c.w + c.b), rng.uniform(-c.b, c.h + c.b)
        a = rng.uniform(0, math.pi); L = rng.uniform(1.5, 4)
        p1 = c.P(x, z); p2 = c.P(x + L * math.cos(a), z + L * math.sin(a))
        d.line([p1, p2], fill=(228, 205, 140) if rng.random() < .7 else (150, 115, 60), width=1)
    for _ in range(int(c.w * c.h / 140)):
        x, z = rng.uniform(-c.b, c.w + c.b), rng.uniform(-c.b, c.h + c.b); r = rng.uniform(0.6, 1.4) * PX
        X, Y = c.P(x, z); d.ellipse([X - r, Y - r * .8, X + r, Y + r * .8], fill=(170, 150, 118))
    c.img = np.asarray(im).astype(float) / 255
    st = fbm(H, W, 30, 3, seed + 7)
    c.img *= (1 - 0.13 * np.clip((st - 0.55) * 3, 0, 1))[..., None]


# ------------------------------------------------------------------ details
def stone_patch(c, cx, cz, rx, rz, seed):
    rng = np.random.default_rng(seed)
    pert = fbm(c.H, c.W, 6, 3, seed)
    dist = ((c.X - cx) / rx) ** 2 + ((c.Z - cz) / rz) ** 2
    mask = dist + (pert - 0.5) * 0.9 < 1
    # ashlar stones
    row_h = rng.uniform(6.5, 8.5)
    stones = np.zeros_like(c.X)
    mortar = np.zeros_like(c.X, bool)
    zr = np.floor((c.Z - cz) / row_h)
    off = (zr % 2) * 6.3
    bl = 12.6
    xb = np.floor((c.X - cx + off) / bl)
    rand = (np.sin(zr * 12.9898 + xb * 78.233) * 43758.5453) % 1
    zi = (c.Z - cz) - zr * row_h; xi = (c.X - cx + off) - xb * bl
    mortar = (zi < 0.9) | (xi < 0.9)
    col = lerp(STONE * 0.92, OCHRE * 0.95, rand * 0.75)
    tone = fbm(c.H, c.W, 4, 2, seed + 1)
    rough = fbm(c.H, c.W, 1.0, 2, seed + 2)
    bulge = np.sin(np.clip(zi / row_h, 0, 1) * math.pi) * np.sin(np.clip(xi / bl, 0, 1) * math.pi) * 2 + rough
    st = col * ((0.78 + 0.22 * tone) * np.clip(relief(bulge, 6.0), 0.75, 1.25))[..., None]
    st = np.where(((zi > row_h - 1.6) | (xi > bl - 1.6))[..., None], st * 0.82, st)  # lower/right edge of each block darker
    st = np.where(((zi < 2.0) & (zi >= 0.9))[..., None], st * 1.06, st)
    st = np.where(mortar[..., None], SAND * 0.55, st)
    c.img = np.where(mask[..., None], st, c.img)
    d = px(1.2)
    ms = np.zeros_like(mask); ms[d:, d:] = mask[:-d, :-d]   # mask shifted down-right on screen (z decreases downward)
    ms2 = np.zeros_like(mask); ms2[:-d, :-d] = mask[d:, d:]
    c.mul(mask & ~ms, 0.62)         # shadow cast by plaster edge onto stone (top-left)
    c.blend(ms & ~mask, WARM, 0.55)  # lit plaster edge (bottom-right)
    c.blend(ms2 & ~mask, NB, 0.0)


def crack(c, x, z, length, seed, ang=None):
    rng = random.Random(seed)
    a = ang if ang is not None else rng.uniform(0, 2 * math.pi)
    pts = [(x, z)]
    for _ in range(int(length / 1.2)):
        a += rng.uniform(-0.6, 0.6)
        x += 1.2 * math.cos(a); z += 1.2 * math.sin(a); pts.append((x, z))
        if rng.random() < 0.05:
            crack(c, x, z, length * 0.35, seed + _ + 1)
    im = Image.new("L", (c.W, c.H), 0); d = ImageDraw.Draw(im)
    d.line([c.P(*p) for p in pts], fill=255, width=2)
    m = np.asarray(im) > 0
    c.blend(m, UMBER * 0.55, 0.65)
    sh = np.zeros_like(m); sh[1:, 1:] = m[:-1, :-1]
    c.blend(sh & ~m, WARM, 0.4)


def streak(c, x, z_top, length, width, color, alpha, seed=0):
    t = np.clip((z_top - c.Z) / length, 0, 1)
    wob = (fbm(c.H, c.W, 10, 2, seed) - .5) * width
    m = (np.abs(c.X - x - wob) < width / 2) & (c.Z <= z_top) & (c.Z >= z_top - length)
    mm = c.soft(m, 0.8) * (1 - t) ** 0.7
    c.img = c.img * (1 - mm[..., None] * alpha) + color * (mm[..., None] * alpha)


def grime_base(c, seed, height=16):
    n = fbm(c.H, c.W, 12, 3, seed)
    edge = height + (n - 0.5) * 10
    t = np.clip((edge - c.Z) / height, 0, 1)
    c.img = c.img * (1 - t[..., None] * 0.55) + (OCHRE * 0.85) * (t[..., None] * 0.55)
    t2 = np.clip((5 - c.Z) / 5, 0, 1)
    c.img = c.img * (1 - t2[..., None] * 0.35) + UMBER * 0.6 * (t2[..., None] * 0.35)
    rng = np.random.default_rng(seed + 9)
    spl = (rng.random((c.H, c.W)) < 0.004) & (c.Z < height * 1.6)
    c.blend(ndi.binary_dilation(spl, iterations=1), UMBER * 0.7, 0.35)


def top_weather(c, seed, parapet=30, n_drips=9):
    rng = random.Random(seed)
    for i in range(n_drips):
        x = rng.uniform(4, c.w - 4)
        streak(c, x, c.h, rng.uniform(8, 35), rng.uniform(2, 5), UMBER * 0.7, 0.22, seed + i)
    c.blend(c.Z > c.h - 2.5, WARM, 0.25)
    if parapet:
        z = c.h - parapet
        c.blend(np.abs(c.Z - z) < 0.6, UMBER * 0.8, 0.12)


def ao(c, x0, z0, x1, z1, k=0.3, s=3):
    m = c.rect_mask(x0, z0, x1, z1)
    a = c.soft(m, s)
    c.mul(np.clip(a * 1.6, 0, 1) * (~m), 1 - k)


def lintel(c, x0, z0, w, h, seed):
    sub = Canvas(w, h, 0); wood(sub, seed, planks_vertical=False, n=1, color=UMBER * 1.15)
    paste(c, sub, x0, z0)
    c.mul(c.rect_mask(x0 + 1, z0 - 2, x0 + w + 1, z0), 0.65)


def paste(c, sub, x0, z0):
    X0, Y1 = c.P(x0, z0)
    Y0 = Y1 - sub.H
    a = sub.img
    ys, xs = max(0, Y0), max(0, X0)
    ye, xe = min(c.H, Y0 + sub.H), min(c.W, X0 + sub.W)
    c.img[ys:ye, xs:xe] = a[ys - Y0:ye - Y0, xs - X0:xe - X0]


def door(c, x0, z0, w, h, seed, studs=True):
    ao(c, x0, z0, x0 + w, z0 + h, 0.35, 2.5)
    c.blend(c.rect_mask(x0, z0, x0 + w, z0 + h), LIME * 0.62, 1)
    c.blend(c.rect_mask(x0 + 3, z0, x0 + w, z0 + h - 3), NB * 2, 1)
    inset = 3.0
    sub = Canvas(w - inset, h - inset, 0); wood(sub, seed, True, 4, studs=studs)
    sub.img *= np.clip(0.55 + (sub.X / sub.w) * 0.5, 0.55, 1.0)[..., None] ** 0.6
    paste(c, sub, x0 + inset, z0)
    lintel(c, x0 - 8, z0 + h, w + 16, 11, seed + 3)
    soot = c.soft(c.rect_mask(x0 + w * .2, z0 + h + 11, x0 + w * .8, z0 + h + 30), 6)
    c.mul(soot, 0.82)
    c.blend(c.rect_mask(x0 - 2, z0 - 0.1, x0 + w + 2, z0 + 2.5), STONE * 0.85, 0.9)  # threshold stone


def window(c, x0, z0, w, h, seed, shutter="right", glow=False):
    ao(c, x0, z0, x0 + w, z0 + h, 0.35, 2)
    m = c.rect_mask(x0, z0, x0 + w, z0 + h)
    t = np.clip((c.Z - z0) / h, 0, 1)
    inner = lerp(NB, UMBER * 0.45, 1 - t)
    if glow:
        g = np.exp(-(((c.X - x0 - w / 2) / (w * .4)) ** 2 + ((c.Z - z0 - h * .3) / (h * .5)) ** 2))
        inner = inner + (GOLD - inner) * (g[..., None] * 0.55)
    c.img = np.where(m[..., None], inner, c.img)
    c.blend(c.rect_mask(x0, z0 + h - 3, x0 + w, z0 + h), NB, 0.6)
    c.blend(c.rect_mask(x0 - 1, z0 - 2.5, x0 + w + 1, z0), STONE * 1.02, 0.95)
    c.mul(c.rect_mask(x0 - 1, z0 - 3.5, x0 + w + 1, z0 - 2.5), 0.7)
    lintel(c, x0 - 5, z0 + h, w + 10, 7, seed)
    if shutter:
        sw = w * 0.5
        sx = x0 + w + 1 if shutter == "right" else x0 - sw - 1
        sub = Canvas(sw, h, 0); wood(sub, seed + 4, False, 4, color=OCHRE * .95)
        c.mul(c.rect_mask(sx + 1.5, z0 - 1.5, sx + sw + 1.5, z0 + h - 1.5), 0.7)
        paste(c, sub, sx, z0)


def beam_end(c, x, z, r=3.5, seed=0):
    d = np.hypot(c.X - x, c.Z - z)
    sh = np.hypot(c.X - x - 1.0, c.Z - z + 1.2) < r
    c.mul(sh & (d >= r), 0.6)
    rings = 0.82 + 0.18 * np.cos(d * 4.5 + fbm(c.H, c.W, 3, 1, seed) * 3)
    m = d < r
    col = lerp(OCHRE, UMBER, np.clip(d / r, 0, 1) * 0.6) * rings[..., None]
    c.img = np.where(m[..., None], col, c.img)
    c.blend((d < r) & (d > r - 0.6), UMBER * 0.6, 0.8)
    streak(c, x + 0.5, z - r, 22, 3, UMBER * 0.8, 0.13, seed + 3)


def spout(c, x, z):
    streak(c, x, z, z - 4, 7, UMBER * 0.75, 0.3, 77)
    m = c.rect_mask(x - 3, z - 2, x + 3, z + 3)
    c.mul(c.rect_mask(x - 2, z - 4.5, x + 4, z - 2), 0.6)
    sub = Canvas(6, 5, 0); wood(sub, 5, False, 1, color=UMBER * 1.1); paste(c, sub, x - 3, z - 2)


def niche(c, x0, z0, w, h, glow=True):
    arch = ((c.X - x0 - w / 2) / (w / 2)) ** 2 + ((c.Z - z0 - h + w / 2) / (w / 2)) ** 2 < 1
    m = c.rect_mask(x0, z0, x0 + w, z0 + h - w / 2) | (arch & (c.Z >= z0 + h - w / 2))
    a = c.soft(m, 2.0); c.mul(np.clip(a * 1.6, 0, 1) * (~m), 0.7)
    c.img = np.where(m[..., None], UMBER * 0.45, c.img)
    if glow:
        g = np.exp(-(((c.X - x0 - w / 2) / 4) ** 2 + ((c.Z - z0 - 5) / 5) ** 2))
        c.img = c.img + (GOLD * 1.05 - c.img) * (g * m)[..., None] * 0.9
        c.blend(np.hypot(c.X - x0 - w / 2, c.Z - z0 - 4) < 1.6, WARM, 1)
        c.blend(c.rect_mask(x0 + w / 2 - 3.5, z0, x0 + w / 2 + 3.5, z0 + 2.6), TERRA, 1)
    soot = c.soft(c.rect_mask(x0 + w * .25, z0 + h, x0 + w * .75, z0 + h + 22), 5)
    c.mul(soot, 0.8)


def cutout(c, x0, z0, x1, z1):
    m = c.rect_mask(x0, z0, x1, z1)
    c.img = np.where(m[..., None], np.array([1.0, 1, 1]), c.img)
    hatch = ((c.X + c.Z) % 4 < 0.5) & m
    c.blend(hatch, np.array([0.8, 0.3, 0.3]), 0.6)


# ------------------------------------------------------------------ pieces
def wall(w, h, seed, feats, parapet=30, patches=3, cracks=4, base=True):
    c = Canvas(w, h)
    plaster(c, seed)
    rng = random.Random(seed)
    for i in range(patches):
        for _ in range(40):
            cx, cz = rng.uniform(15, w - 15), rng.uniform(18, h - parapet - 14)
            if not any(f[0] in ("door", "window", "niche") and f[1] - 16 < cx < f[1] + f[3] + 16 and f[2] - 14 < cz < f[2] + f[4] + 24 for f in feats):
                break
        stone_patch(c, cx, cz, rng.uniform(9, 17), rng.uniform(6, 11), seed * 10 + i)
    for i in range(cracks):
        f = [f for f in feats if f[0] in ("door", "window")]
        if f and i % 2 == 0:
            ff = f[i % len(f)]; x, z = ff[1] + ff[3] + 1, ff[2] + ff[4] + 1
            crack(c, x, z, rng.uniform(14, 30), seed + i * 7, ang=rng.uniform(0.3, 1.2))
        else:
            crack(c, rng.uniform(5, w - 5), rng.uniform(h * .3, h - 4), rng.uniform(12, 28), seed + i * 13)
    top_weather(c, seed, parapet)
    if base: grime_base(c, seed)
    for f in feats:
        k = f[0]
        if k == "door": door(c, f[1], f[2], f[3], f[4], seed + 31)
        elif k == "window": window(c, f[1], f[2], f[3], f[4], seed + 41, shutter=f[5] if len(f) > 5 else "right", glow=f[6] if len(f) > 6 else False)
        elif k == "beams":
            for x in f[1]: beam_end(c, x, f[2], f[3] if len(f) > 3 else 3.5, seed + int(x))
        elif k == "spout": spout(c, f[1], f[2])
        elif k == "niche": niche(c, f[1], f[2], f[3], f[4])
        elif k == "cut": cutout(c, f[1], f[2], f[3], f[4])
    # very faint overall vignette toward the bleed so corners read as aged
    edge = np.minimum.reduce([c.X + c.b, c.w + c.b - c.X, c.Z + c.b, c.h + c.b - c.Z])
    c.mul(np.clip(1 - edge / 12, 0, 1), 0.9)
    return c


def roof(w, h, seed, beams_edge=None):
    c = Canvas(w, h); mud(c, seed)
    # drainage fall toward the spout corner (front-right): darker wet line
    t = np.clip(1 - np.hypot(c.X - w, c.Z) / 60, 0, 1)
    c.img *= (1 - 0.12 * t)[..., None]
    rng = random.Random(seed)
    for _ in range(int((w + h) / 9)):
        side = rng.choice("tblr"); u = rng.uniform(0, 1)
        x, z = {"t": (u * w, h - 2), "b": (u * w, 2), "l": (2, u * h), "r": (w - 2, u * h)}[side]
        tuft(c, x, z, seed + _)
    return c


def tuft(c, x, z, seed, n=9, L=4):
    rng = random.Random(seed)
    im = c.image(); d = ImageDraw.Draw(im)
    for i in range(n):
        a = math.pi / 2 + rng.uniform(-0.9, 0.9); l = rng.uniform(L * .5, L)
        col = tuple(int(v * 255) for v in (OLIVE * rng.uniform(.75, 1.15)).clip(0, 1))
        d.line([c.P(x, z), c.P(x + l * math.cos(a), z + l * math.sin(a))], fill=col, width=2)
    c.img = np.asarray(im).astype(float) / 255


def tread(w, h, seed):
    c = Canvas(w, h, 2)
    plaster(c, seed, tint=0.7, dark=0.97)
    wear = np.exp(-(((c.X - w / 2) / (w * .28)) ** 2))
    c.img = c.img * (1 + 0.08 * wear)[..., None]
    c.mul(c.Z > h - 2, 0.8)  # front nosing worn dark
    crack(c, random.Random(seed).uniform(5, w - 5), h * .5, 8, seed)
    return c


def riser(w, h, seed):
    c = Canvas(w, h, 2); plaster(c, seed, dark=0.9)
    c.mul(c.Z < 3, 0.8); c.mul(c.Z > h - 2, 0.85)
    return c


def stringer(seed):
    w = h = 190
    c = Canvas(w, h)
    plaster(c, seed)
    for i in range(3): stone_patch(c, 40 + i * 45, 25 + i * 30, 11, 7, seed + i)
    grime_base(c, seed)
    step = h / 8
    inside = np.zeros_like(c.X, bool)
    for i in range(8):
        inside |= (c.X >= i * step) & (c.X < (i + 1) * step) & (c.Z < (i + 1) * step + c.b * (i == 7))
    inside |= (c.X < 0) & (c.Z < step + c.b)
    inside |= (c.X >= w)
    # keep a 5 mm bleed along the stepped edge
    dil = ndi.binary_dilation(inside, iterations=px(BLEED))
    c.img = np.where(dil[..., None], c.img, 1.0)
    edge = dil & ~ndi.binary_erosion(dil, iterations=1)
    c.blend(edge, np.array([.6, .6, .6]), 1)
    c.step_mask = inside
    return c


# ------------------------------------------------------------------ props
def jar_wrap(seed, w=40, h=22):
    c = Canvas(w, h, 1); H, W = c.H, c.W
    c.img = lerp(TERRA * 0.85, TERRA * 1.1, fbm(H, W, 6, 3, seed))
    for z in (h * .72, h * .78): c.blend(np.abs(c.Z - z) < .5, UMBER * 0.7, .8)
    zig = np.abs(((c.X / 3) % 2) - 1) * 2 + h * .55
    c.blend(np.abs(c.Z - zig) < .4, UMBER * .7, .7)
    shade = 0.75 + 0.35 * np.sin(np.clip(c.X / w, 0, 1) * math.pi)
    c.img *= shade[..., None]
    c.blend(c.Z > h - 3, TERRA * 1.15, .5)
    return c


def basket_wrap(seed, w=45, h=15):
    c = Canvas(w, h, 1)
    weave = ((np.floor(c.X / 2) + np.floor(c.Z / 1.5)) % 2)
    c.img = lerp(OCHRE * 1.05, SAND * .9, weave)
    c.img *= (0.85 + 0.25 * fbm(c.H, c.W, 4, 2, seed))[..., None]
    c.blend((c.X % 2 < .3) | (c.Z % 1.5 < .25), UMBER * .8, .6)
    return c


def mat(seed, w=60, h=40):
    c = Canvas(w, h, 1)
    c.img = lerp(SAND, OCHRE, ((np.floor(c.Z / 1.2) % 2) * 0.35))
    c.img *= (0.85 + 0.25 * fbm(c.H, c.W, 3, 2, seed, aniso=(1, 6)))[..., None]
    for z in (4, h - 4):
        c.blend(np.abs(c.Z - z) < 1.5, TERRA, .8)
    c.blend((c.X < 1.5) | (c.X > w - 1.5), UMBER, .5)
    return c


def cloth(seed, w=35, h=28, stripe=OLIVE):
    c = Canvas(w, h, 1)
    c.img = np.ones_like(c.img) * WARM * 0.97
    c.img *= (0.9 + 0.12 * fbm(c.H, c.W, 5, 3, seed))[..., None]
    for x in (w * .2, w * .8):
        c.blend(np.abs(c.X - x) < 1.4, stripe, .85)
    folds = 0.92 + 0.1 * np.sin(c.X * 1.1 + fbm(c.H, c.W, 8, 2, seed) * 3)
    c.img *= folds[..., None]
    c.blend(c.Z > h - 1.5, UMBER, .3)
    return c


def firewood(seed, w=40, h=20):
    c = Canvas(w, h, 1); c.img[:] = np.array([1.0, 1, 1])
    rng = random.Random(seed)
    for row in range(4):
        for k in range(7):
            x = 3 + k * 5.4 + (row % 2) * 2.7; z = 3 + row * 4.6
            if x > w - 2: continue
            beam_end(c, x, z, 2.3, seed + row * 9 + k)
    return c


def ladder(seed, w=30, h=110):
    c = Canvas(w, h, 1); c.img[:] = np.array([1.0, 1, 1])
    for x0 in (2, w - 6):
        sub = Canvas(4, h, 0); wood(sub, seed + x0, True, 1, color=OCHRE * .9); paste(c, sub, x0, 0)
    for z in np.arange(10, h - 4, 14):
        sub = Canvas(w - 8, 3, 0); wood(sub, seed + int(z), False, 1, color=OCHRE); paste(c, sub, 4, z)
    return c


def cat(seed, w=24, h=26):
    c = Canvas(w, h, 1); c.img[:] = np.array([1.0, 1, 1])
    body = ((c.X - 11) / 7) ** 2 + ((c.Z - 9) / 8) ** 2 < 1
    head = np.hypot(c.X - 11, c.Z - 19.5) < 4.6
    ear = ((c.Z > 21) & (c.Z < 26) & (np.abs(c.X - 8.2) < (26 - c.Z) * .45)) | ((c.Z > 21) & (c.Z < 26) & (np.abs(c.X - 13.8) < (26 - c.Z) * .45))
    tail = (np.abs(np.hypot(c.X - 16, c.Z - 4) - 4.5) < 1.1) & (c.X > 16)
    base_ = c.rect_mask(3, 0, 21, 2)
    m = body | head | ear | tail | base_
    fur = lerp(UMBER * .55, SAND * .8, fbm(c.H, c.W, 5, 3, seed))
    c.img = np.where(m[..., None], fur, c.img)
    for ex in (9.3, 12.7): c.blend(np.hypot(c.X - ex, c.Z - 20) < .7, GOLD, 1)
    c.blend(c.rect_mask(-1, -2, w + 1, 0), np.array([.8, .8, .8]), 1)
    return c


def sack_net(seed, a=16, b=12, d=10):
    W, Hh = 2 * (a + d), b + 2 * d
    c = Canvas(W, Hh, 1); c.img[:] = np.array([1.0, 1, 1])
    tex = lerp(SAND * .95, WARM * .9, fbm(c.H, c.W, 2, 2, seed))
    tex *= (0.9 + 0.12 * (((np.floor(c.X / .8) + np.floor(c.Z / .8)) % 2)))[..., None]
    m = c.rect_mask(0, d, W, d + b) | c.rect_mask(d, 0, d + a, Hh)
    c.img = np.where(m[..., None], tex, c.img)
    c.blend(c.rect_mask(d + a * .3, d + 2, d + a * .7, d + 4), UMBER, .6)
    for x in (d, d + a, 2 * d + a):
        c.blend((np.abs(c.X - x) < .25) & c.rect_mask(0, d, W, d + b), np.array([.55, .55, .55]), 1)
    return c


def grass_strip(seed, w=120, h=10):
    c = Canvas(w, h, 0.5); c.img[:] = np.array([1.0, 1, 1])
    c.blend(c.Z < 2, OCHRE * .8, 1)
    rng = random.Random(seed)
    x = 1
    while x < w - 1:
        tuft(c, x, 1.5, seed + int(x * 10), n=7, L=rng.uniform(5, 8)); x += rng.uniform(3, 6)
    return c


def lamp_glow(w=30, h=30):
    c = Canvas(w, h, 0.5)
    g = np.exp(-((c.X - w / 2) ** 2 + (c.Z - h / 2) ** 2) / 60)
    c.img = np.ones_like(c.img) * (1 - g[..., None]) + GOLD * g[..., None]
    return c


def tabun(seed, w=50, h=15):
    c = Canvas(w, h, 1)
    plaster(c, seed, tint=.9, dark=.85)
    c.img *= (0.72 + 0.35 * np.sin(np.clip(c.X / w, 0, 1) * math.pi))[..., None]
    c.blend(c.Z > h - 3, NB, .5)
    return c
