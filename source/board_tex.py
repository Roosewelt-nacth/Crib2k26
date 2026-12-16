"""Printed faces for the foam-board parts, drawn here (no downloads), in the crib's twelve colours.
Every function returns an RGB image w x h pixels. dpi = pixels per inch, sc = stone size in inches."""
import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

LIME = (237, 227, 203); SAND = (210, 188, 140); OCHRE = (185, 138, 62); OLIVE = (125, 138, 74); WARM = (255, 241, 207)
GOLD = (242, 184, 75); MARY = (58, 91, 168); MID = (31, 47, 102); DUSK = (91, 74, 154); MIST = (174, 187, 217); TERRA = (165, 88, 58); INK = (21, 21, 26)
FONT = 'C:/Windows/Fonts/'

def font(sz, bold=False, serif=False):
    f = ('georgiab.ttf' if bold else 'georgia.ttf') if serif else ('segoeuib.ttf' if bold else 'segoeui.ttf')
    try: return ImageFont.truetype(FONT + f, max(6, int(sz)))
    except OSError: return ImageFont.load_default()

def mix(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))
def jit(c, r, n):
    o = r.uniform(-n, n)
    return tuple(max(0, min(255, int(v + o + r.uniform(-n, n) * .2))) for v in c)

def mottle(w, h, cell, seed, amp=1.0):
    """Soft noise 0..255 (L image)."""
    sw, sh = max(2, int(w / cell) + 2), max(2, int(h / cell) + 2)
    small = Image.effect_noise((sw, sh), 70 * amp)
    return small.resize((w, h), Image.BICUBIC)

def tint(img, noise, dark, light, strength=0.25):
    """Push img toward dark/light by the noise."""
    d = Image.new('RGB', img.size, dark); l = Image.new('RGB', img.size, light)
    lo = noise.point(lambda v: int(max(0, 128 - v) * 2 * strength)); hi = noise.point(lambda v: int(max(0, v - 128) * 2 * strength))
    img = Image.composite(d, img, lo); return Image.composite(l, img, hi)

def grain(img, seed, cell=3, s=0.12):
    return tint(img, mottle(*img.size, cell, seed), mix(img.getpixel((0, 0)), INK, .4), WARM, s)

def blocks(w, h, dpi, sc, seed, base=LIME, joint=SAND, wash=0.0):
    """Cut limestone blocks in courses; wash = how much whitewash (0..1)."""
    r = random.Random(seed); img = Image.new('RGB', (w, h), joint); d = ImageDraw.Draw(img)
    ch = max(4, int(sc * dpi)); y = -r.randint(0, ch); g = max(1, int(ch * 0.07))
    while y < h:
        x = -r.randint(0, ch * 2)
        while x < w:
            bw = int(ch * r.uniform(1.3, 2.6)); c = jit(mix(base, SAND, r.uniform(0, .45)), r, 8)
            d.rectangle([x + g, y + g, x + bw - g, y + ch - g], fill=c); x += bw
        y += ch
    img = tint(img, mottle(w, h, max(6, ch * 0.6), seed + 1), mix(SAND, OCHRE, .5), WARM, .22)
    img = grain(img, seed + 2, max(2, dpi // 30))
    if wash:
        wn = mottle(w, h, max(10, ch * 3), seed + 3).point(lambda v: int(min(255, max(0, (v - 128) * 3 + 255 * wash))))
        img = Image.composite(Image.new('RGB', (w, h), mix(WARM, LIME, .35)), img, wn)
        img = grain(img, seed + 4, max(2, dpi // 25), .07)
    return img

def stones(w, h, dpi, sc, seed, base=LIME, gap=(92, 78, 58)):
    """Stacked (dry) stone: irregular stones with dark gaps."""
    r = random.Random(seed); img = Image.new('RGB', (w, h), gap); d = ImageDraw.Draw(img)
    s = max(5, int(sc * dpi)); y = -r.randint(0, s // 2)
    while y < h:
        rh = int(s * r.uniform(.55, 1.0)); x = -r.randint(0, s)
        while x < w:
            sw = int(s * r.uniform(.8, 1.8)); p = max(1, int(s * .06))
            pts = [(x + p + r.randint(0, p * 2), y + p + r.randint(0, p * 2)), (x + sw - p - r.randint(0, p * 2), y + p + r.randint(0, p)),
                   (x + sw - p + r.randint(-p, 0), y + rh - p - r.randint(0, p * 2)), (x + p + r.randint(0, p), y + rh - p + r.randint(-p, 0))]
            c = jit(mix(base, r.choice([SAND, SAND, OCHRE, LIME, LIME, mix(SAND, OLIVE, .4)]), r.uniform(.1, .45)), r, 14)
            d.polygon(pts, fill=c); x += sw
        y += rh
    img = tint(img, mottle(w, h, max(5, s * .5), seed + 1), mix(OCHRE, INK, .3), WARM, .2)
    return grain(img, seed + 2, max(2, dpi // 30), .14)

def cobbles(w, h, dpi, sc, seed, taper=True):
    """Cobbles that get smaller toward the top (far end) when taper is on."""
    r = random.Random(seed); img = Image.new('RGB', (w, h), (110, 95, 70)); d = ImageDraw.Draw(img)
    y = h
    while y > 0:
        f = (0.45 + 0.55 * y / h) if taper else 1.0
        s = max(4, int(sc * dpi * f)); x = -r.randint(0, s)
        while x < w:
            c = jit(mix(SAND, r.choice([LIME, OCHRE, SAND]), r.uniform(.1, .5)), r, 12); p = max(1, s // 10)
            d.rounded_rectangle([x + p, y - s + p, x + s * r.uniform(.9, 1.3) - p, y - p], radius=s // 3, fill=c); x += int(s * 1.1)
        y -= s
    img = tint(img, mottle(w, h, max(6, int(sc * dpi)), seed + 1), mix(OCHRE, INK, .35), WARM, .18)
    return grain(img, seed + 2, max(2, dpi // 30))

def rock(w, h, dpi, sc, seed, dark=False, pale=False):
    base = mix(OCHRE, SAND, .35) if not dark else mix(OCHRE, INK, .45)
    if pale: base = mix(mix(SAND, LIME, .45), MIST, .3)      # far away: paler and cooler
    img = Image.new('RGB', (w, h), base)
    for i, (cell, st) in enumerate([(sc * dpi * 3, .45), (sc * dpi, .35), (sc * dpi * .3, .25), (max(2, dpi / 25), .15)]):
        img = tint(img, mottle(w, h, max(2, cell), seed + i), mix(base, INK, .6), mix(base, LIME if not dark else SAND, .6), st)
    r = random.Random(seed); d = ImageDraw.Draw(img); cc = mix(base, INK, .65)
    for _ in range(int(w * h / (sc * dpi) ** 2 * .35)):
        x, y = r.uniform(0, w), r.uniform(0, h); pts = [(x, y)]
        for _ in range(r.randint(3, 7)):
            x += r.uniform(-1, 1) * sc * dpi * .5; y += r.uniform(-.3, 1) * sc * dpi * .5; pts.append((x, y))
        d.line(pts, fill=cc, width=max(1, dpi // 40))
    return img.filter(ImageFilter.GaussianBlur(max(0.5, dpi / 120)))

def tent(w, h, dpi, seed):
    """Goat-hair tent cloth: near-black with woven brown stripes along the length."""
    base = mix(INK, OCHRE, .22); img = Image.new('RGB', (w, h), base); d = ImageDraw.Draw(img); sw = max(3, int(dpi * 1.1))
    for i, x in enumerate(range(0, w, sw)):
        d.rectangle([x, 0, x + sw - 1, h], fill=mix(INK, OCHRE, (.10, .30, .18)[i % 3]))
        d.line([(x, 0), (x, h)], fill=mix(INK, OCHRE, .05), width=max(1, dpi // 30))
    img = tint(img, mottle(w, h, max(2, dpi * 2), seed), mix(base, INK, .6), mix(base, SAND, .35), .3)
    return grain(img, seed, cell=max(2, dpi // 20), s=.2)

def cliff(w, h, dpi, sc, seed, pale=False):
    """Layered limestone cliff: wandering rock layers, each lit on top and shadowed under its overhang,
    with joints, cracks, a little moss and darker weathering toward the foot (rock hill, ridge)."""
    import numpy as np
    r = random.Random(seed); u = sc * dpi
    base = np.array(mix(SAND, LIME, .3) if not pale else mix(mix(SAND, LIME, .55), MIST, .35), float)
    ink = np.array(INK, float); warm = np.array(WARM, float); ochre = np.array(OCHRE, float)
    X = np.arange(w, dtype=float); Y = np.arange(h, dtype=float)[:, None]
    def wave(amp):
        f = [(r.uniform(.2, .9) / u, r.uniform(0, 6.3), r.uniform(.4, 1)) for _ in range(3)] + [(r.uniform(2.5, 6) / u, r.uniform(0, 6.3), .18) for _ in range(3)]
        jag = np.interp(X, np.arange(0, w + u * .4, u * .4), [r.uniform(-.12, .12) for _ in np.arange(0, w + u * .4, u * .4)])
        return amp * sum(a * np.sin(X * k + ph) for k, ph, a in f) / 2 + jag * u
    bounds = []; y = -u; tilt = r.uniform(-.04, .04)
    while y < h + 2 * u:
        bounds.append(y + wave(u * .3) + X * tilt); y += r.uniform(.8, 2.4) * u
    out = np.zeros((h, w, 3)); top = np.full(w, -1e9)
    for i in range(len(bounds) - 1):
        b0, b1 = bounds[i], np.maximum(bounds[i + 1], bounds[i] + u * .3)
        m = (Y >= b0) & (Y < b1)
        t = np.clip((Y - b0) / (b1 - b0), 0, 1)
        tone = base * (1 - r.uniform(0, .22)) + (ochre if r.random() < .5 else warm) * r.uniform(0, .22)
        light = 1.10 - .32 * t ** 1.6                                   # lit on top, darker toward the overhang
        col = tone[None, None, :] * light[..., None]
        out = np.where(m[..., None], col, out)
    for b in bounds:                                                    # ledge: dark shadow line with a lit lip above it
        d = Y - b
        sh = np.exp(-(d / (u * .07)) ** 2) * (d < 0) * .55 + np.exp(-((d - u * .05) / (u * .04)) ** 2) * -.25
        out = out * (1 - sh[..., None]) + ink * np.clip(sh, 0, 1)[..., None] * .0
    out = np.clip(out, 0, 255).astype('uint8'); img = Image.fromarray(out)
    dk = mix(tuple(int(v) for v in base), INK, .6); lt = mix(tuple(int(v) for v in base), WARM, .6)
    img = tint(img, mottle(w, h, max(2, u * 4), seed + 1), dk, lt, .45)
    img = tint(img, mottle(w, h, max(2, u * .6), seed + 2), dk, lt, .16)
    d = ImageDraw.Draw(img)
    for i in range(len(bounds) - 1):                                     # vertical joints between blocks
        x = r.uniform(0, 3) * u
        while x < w:
            xi = int(min(w - 1, max(0, x))); y0, y1 = bounds[i][xi], bounds[i + 1][xi]
            if y1 - y0 > u * .3:
                d.line([(x, y0 + u * .05), (x + r.uniform(-.2, .2) * u, (y0 + y1) / 2), (x + r.uniform(-.2, .2) * u, y1)], fill=mix(dk, INK, .3), width=max(1, int(dpi * .07)))
            x += r.uniform(2, 6) * u
    for _ in range(int(w * h / u ** 2 * .08)):                          # hairline cracks
        x, yy = r.uniform(0, w), r.uniform(0, h); pts = [(x, yy)]
        for _ in range(r.randint(2, 4)): x += r.uniform(-.2, .2) * u; yy += r.uniform(.1, .4) * u; pts.append((x, yy))
        d.line(pts, fill=mix(dk, INK, .2), width=max(1, dpi // 30))
    moss = mix(OLIVE, INK, .3) if not pale else mix(OLIVE, MIST, .55)
    mm = mottle(w, h, max(2, u * .45), seed + 4).point(lambda v: 95 if v > 215 else 0).filter(ImageFilter.GaussianBlur(max(1, u * .08)))
    img = Image.composite(Image.new('RGB', (w, h), moss), img, mm)
    g = Image.linear_gradient('L').resize((w, h)).point(lambda v: int(max(0, v - 120) * .55))
    img = Image.composite(Image.new('RGB', (w, h), mix(tuple(int(v) for v in base), INK, .45)), img, g)
    return grain(img.filter(ImageFilter.GaussianBlur(max(.5, dpi / 150))), seed, cell=max(2, dpi // 25), s=.1)

def crag(w, h, dpi, sc, seed, stage='final'):
    """Hand-sculpted plaster-cloth rock (cave and hill): folds and ledges lit from the top left.
    stage: 'plaster' (white, wet), 'dark' (dark brown base coat), 'final' (dry-brushed sand and cream, moss, cracks)."""
    import numpy as np
    rng = np.random.default_rng(seed); u = max(2.0, sc * dpi)
    def noise(cell):
        sw, sh = max(2, int(w / cell) + 3), max(2, int(h / cell) + 3)
        a = Image.fromarray((rng.random((sh, sw)) * 255).astype('uint8')).resize((w, h), Image.BICUBIC)
        return np.asarray(a, float) / 255
    n1, n2, n3 = noise(u * 3.5), noise(u * 1.3), noise(u * .45)
    ridge = 1 - np.abs(2 * n2 - 1)                                   # sharp folds
    Hh = .55 * n1 + .3 * ridge + .15 * n3
    Hh += np.linspace(0, .25, h)[:, None] * 0                         # (flat on average)
    gy, gx = np.gradient(Hh * u * 1.3)
    L = np.array([-.5, -.65, .58]); L /= np.linalg.norm(L)
    nz = 1 / np.sqrt(gx ** 2 + gy ** 2 + 1)
    sh = np.clip((-gx * L[0] - gy * L[1] + L[2]) * nz, 0, 1)
    sh = .5 + .65 * sh
    cav = np.clip((Hh - np.asarray(Image.fromarray((Hh * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(u * .8)), float) / 255) * 6 + .5, 0, 1)   # high-pass: bumps vs hollows
    if stage == 'plaster':
        base = np.array([236, 232, 222], float)[None, None] * (0.55 + .45 * sh)[..., None]
    else:
        dark = np.array(mix(OCHRE, INK, .62), float); sand = np.array(SAND, float); cream = np.array(LIME, float)
        col = dark[None, None] * np.ones((h, w, 1))
        if stage == 'final':      # painted: limestone layers and colour, with the sculpted folds' light and shade
            col = np.asarray(cliff(w, h, dpi, sc * .6, seed), float)
            col = col * (.82 + .3 * (cav - .5))[..., None]
        base = col * (0.45 + .6 * sh)[..., None]
        crack = np.clip((.08 - ridge) * 12, 0, 1)                       # thin dark cracks in the folds
        base = base * (1 - crack[..., None] * .6)
    img = Image.fromarray(np.clip(base, 0, 255).astype('uint8'))
    return img.filter(ImageFilter.GaussianBlur(max(.4, dpi / 200)))

def mesh(w, h, dpi, seed):
    """Chicken mesh (hexagons) on a see-through background, RGBA."""
    img = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(img); c = max(4, int(dpi * 1.0)); col = (150, 150, 158, 255)
    for j in range(-1, int(h / (c * .87)) + 2):
        for i in range(-1, int(w / c) + 2):
            x, y = i * c + (c / 2 if j % 2 else 0), j * c * .87
            pts = [(x + c / 2 * math.cos(a), y + c / 2 * math.sin(a)) for a in [k * math.pi / 3 + math.pi / 6 for k in range(7)]]
            d.line(pts, fill=col, width=max(1, dpi // 40))
    return img

def floor(w, h, dpi, sc, seed):
    img = Image.new('RGB', (w, h), mix(SAND, OCHRE, .4))
    img = tint(img, mottle(w, h, sc * dpi, seed), mix(OCHRE, INK, .35), SAND, .3)
    img = grain(img, seed + 1, max(2, dpi // 25), .15)
    r = random.Random(seed); d = ImageDraw.Draw(img)
    for _ in range(int(w * h / dpi ** 2 * 2.5)):
        x, y = r.uniform(0, w), r.uniform(0, h); a = r.uniform(0, math.pi); L = r.uniform(.4, 1.4) * dpi
        d.line([(x, y), (x + L * math.cos(a), y + L * math.sin(a))], fill=jit(mix(SAND, WARM, .5), r, 15), width=max(1, dpi // 50))
    return img

def roof(w, h, dpi, sc, seed, pale=False):
    base = mix(SAND, LIME, .5 if not pale else .8)
    img = Image.new('RGB', (w, h), base)
    img = tint(img, mottle(w, h, sc * dpi * 2, seed), mix(SAND, OCHRE, .5), LIME, .25)
    return grain(img, seed + 1, max(2, dpi // 25), .12)

def wood(w, h, dpi, sc, seed, vertical=None):
    if vertical is None: vertical = h >= w
    W_, H_ = (w, h) if vertical else (h, w)
    r = random.Random(seed); img = Image.new('RGB', (W_, H_), mix(OCHRE, INK, .25)); d = ImageDraw.Draw(img)
    pw = max(4, int(dpi * .9 * sc)); x = 0
    while x < W_:
        c = jit(mix(OCHRE, TERRA, r.uniform(0, .35)), r, 10); d.rectangle([x + 1, 0, x + pw - 2, H_], fill=c)
        for _ in range(5): gx = x + r.uniform(2, pw - 2); d.line([(gx, 0), (gx + r.uniform(-3, 3), H_)], fill=mix(c, INK, .25), width=1)
        x += pw
    img = grain(img, seed + 1, max(2, dpi // 30), .1)
    return img if vertical else img.rotate(90, expand=True)

def water(w, h, dpi, seed):
    img = Image.new('RGB', (w, h), MID)
    img = tint(img, mottle(w, h, dpi * 3, seed), mix(MID, INK, .5), DUSK, .35)
    r = random.Random(seed); d = ImageDraw.Draw(img)
    for _ in range(int(w * h / dpi ** 2 * .15)):
        x, y = r.uniform(0, w), r.uniform(0, h); L = r.uniform(1.5, 4) * dpi
        d.arc([x - L, y - L * .25, x + L, y + L * .25], 200, 340, fill=mix(MIST, MID, r.uniform(.3, .7)), width=max(1, dpi // 40))
    return img.filter(ImageFilter.GaussianBlur(dpi / 80))

def gold(w, h, dpi, seed):
    img = Image.new('RGB', (w, h), GOLD); d = ImageDraw.Draw(img); cx, cy = w / 2, h / 2; R = math.hypot(cx, cy)
    for i in range(48):
        a = 2 * math.pi * i / 48; d.polygon([(cx, cy), (cx + R * math.cos(a - .03), cy + R * math.sin(a - .03)), (cx + R * math.cos(a + .03), cy + R * math.sin(a + .03))], fill=mix(GOLD, WARM, .35))
    glow = Image.new('L', (w, h), 0); ImageDraw.Draw(glow).ellipse([cx - R * .3, cy - R * .3, cx + R * .3, cy + R * .3], fill=255)
    glow = glow.filter(ImageFilter.GaussianBlur(R * .15))
    return Image.composite(Image.new('RGB', (w, h), WARM), img, glow)

def awning(w, h, dpi, seed):
    img = Image.new('RGB', (w, h), SAND); d = ImageDraw.Draw(img); s = int(dpi * .9)
    for i, x in enumerate(range(0, w, s)): d.rectangle([x, 0, x + s, h], fill=[SAND, mix(OCHRE, SAND, .3), LIME][i % 3])
    return grain(img, seed, max(2, dpi // 30), .12)

def text_panel(w, h, dpi, title, lines, seed, base=LIME, ink=(70, 52, 30), cols=1, sub=None):
    img = blocks(w, h, dpi, 3.0, seed, base=base, wash=0.6); d = ImageDraw.Draw(img)
    m = int(.5 * dpi); d.rectangle([m // 2, m // 2, w - m // 2, h - m // 2], outline=mix(ink, base, .3), width=max(2, dpi // 30))
    tf = font(min(h * .16, w / max(8, len(title)) * 1.7), True, True); tw = d.textlength(title, font=tf)
    d.text(((w - tw) / 2, m * .9), title, font=tf, fill=ink); y0 = m * .9 + tf.size * 1.35
    if sub:
        sf = font(tf.size * .5, False, True); sw = d.textlength(sub, font=sf); d.text(((w - sw) / 2, y0), sub, font=sf, fill=ink); y0 += sf.size * 1.5
    if lines:
        rows = math.ceil(len(lines) / cols); colw = (w - 2.8 * m) / cols * .92; sz = (h - y0 - m) / rows * .72
        while sz > 6 and max(d.textlength(t, font=font(sz, False, True)) for t in lines) > colw: sz *= .93
        lf = font(sz, False, True)
        for i, t in enumerate(lines):
            c, rr = divmod(i, rows); d.text((m * 1.4 + c * (w - 2 * m) / cols, y0 + rr * lf.size * 1.32), t, font=lf, fill=ink)
    return img

def render(p, w, h, dpi):
    t, sc, sd = p['tex'], p['sc'], p['seed']
    if t == 'plain': return Image.new('RGB', (w, h), (255, 255, 255))
    if t == 'house': return blocks(w, h, dpi, sc, sd, wash=.7)
    if t == 'limestone': return blocks(w, h, dpi, sc, sd, wash=.25)
    if t == 'stone': return stones(w, h, dpi, sc, sd)
    if t == 'cobble': return cobbles(w, h, dpi, sc, sd)
    if t == 'rock': return rock(w, h, dpi, sc, sd)
    if t == 'rockdark': return rock(w, h, dpi, sc, sd, dark=True)
    if t == 'rockpale': return rock(w, h, dpi, sc, sd, pale=True)
    if t == 'cliff': return cliff(w, h, dpi, sc, sd)
    if t.startswith('crag'): return crag(w, h, dpi, sc, sd, (t.split(':') + ['final'])[1])
    if t == 'cliffpale': return cliff(w, h, dpi, sc, sd, pale=True)
    if t == 'tent': return tent(w, h, dpi, sd)
    if t == 'floor': return floor(w, h, dpi, sc, sd)
    if t == 'roof': return roof(w, h, dpi, sc, sd)
    if t == 'farroof': return roof(w, h, dpi, sc, sd, pale=True)
    if t == 'farhouse':
        img = blocks(w, h, dpi, sc, sd, wash=.8)
        return Image.blend(img, Image.new('RGB', (w, h), MIST), .18)
    if t == 'wood': return wood(w, h, dpi, sc, sd)
    if t == 'water': return water(w, h, dpi, sd)
    if t == 'gold': return gold(w, h, dpi, sd)
    if t == 'awning': return awning(w, h, dpi, sd)
    if t == 'ground': return floor(w, h, dpi, sc, sd)
    if t == 'plaque': return text_panel(w, h, dpi, 'Can you find these 12 details?', [f'{i+1}. {s}' for i, s in enumerate(p['text'])], sd, cols=2)
    if t == 'selfie': return text_panel(w, h, dpi, 'Selfie mirror', ['Stand on the mark,', 'turn your back', 'to the mirror and', 'take your photo with', 'Bethlehem behind you.', '', 'Please do not touch', 'the mirror.'], sd)
    if t == 'standhere':
        img = Image.new('RGB', (w, h), MID); d = ImageDraw.Draw(img)
        for i, (s, f) in enumerate([('Please stand here', .085), ('the best view', .07)]):
            ft = font(w * f, i == 0, True); tw = d.textlength(s, font=ft); d.text(((w - tw) / 2, h * (.36 + i * .17)), s, font=ft, fill=WARM)
        d.ellipse([w * .06, h * .06, w * .94, h * .94], outline=GOLD, width=max(3, dpi // 12)); return img
    if t == 'mirrortitle':
        img = blocks(w, h, dpi, sc, sd, wash=.25); d = ImageDraw.Draw(img); s = 'That Night in Bethlehem · 2026'
        ft = font(h * .5, True, True); tw = d.textlength(s, font=ft); d.text(((w - tw) / 2, h * .2), s, font=ft, fill=(70, 52, 30)); return img
    if t == 'label3':
        img = Image.new('RGB', (w, h), INK); d = ImageDraw.Draw(img)
        for i, s in enumerate(['1  LAMPS', '2  NIGHT SKY', '3  GLORY']):
            ft = font(min(h * .3, w / 3 / max(1, len(s)) * 1.5), True); x = w * (i / 3) + w / 6; tw = d.textlength(s, font=ft); d.text((x - tw / 2, h / 2 - ft.size * .65), s, font=ft, fill=WARM)
            if i: d.line([(w * i / 3, h * .15), (w * i / 3, h * .85)], fill=GOLD, width=max(2, dpi // 25))
        return img
    if t == 'warn':
        img = Image.new('RGB', (w, h), GOLD); d = ImageDraw.Draw(img)
        for i, s in enumerate(['POWER INSIDE', 'Lights crew only.', 'Do not open.']):
            ft = font(h * (.2 if i == 0 else .14), i == 0); tw = d.textlength(s, font=ft); d.text(((w - tw) / 2, h * (.15 + i * .27)), s, font=ft, fill=INK)
        return img
    return Image.new('RGB', (w, h), (255, 255, 255))

def door(img, x, y, w, h, dpi, seed):
    """Printed wooden door with a round top."""
    d0 = wood(int(w), int(h), dpi, .35, seed); m = Image.new('L', d0.size, 0); md = ImageDraw.Draw(m)
    md.rectangle([0, w / 2, w, h], fill=255); md.pieslice([0, 0, w, w], 180, 360, fill=255)
    img.paste(d0, (int(x), int(y)), m)
    ImageDraw.Draw(img).arc([x, y, x + w, y + w], 180, 360, fill=mix(OCHRE, INK, .5), width=max(1, dpi // 30))
