"""Dress-up props printed on the foam boards: jars, pots, plants, baskets, sacks, firewood, bench, ladder, oven, bucket, hay, stool.
Each prop is a stand-up cut-out: the picture plus a foot tab at the bottom (fold back on the blue line, glue down).
Also wall details for the printed walls: shutters, sills, lintels, door step, vines, niches, base dirt, roof rugs.
Colours stay in the crib palette (terracotta only as the small clay accent)."""
import math, random
from PIL import Image, ImageDraw, ImageFilter
import board_tex as tx

FOOT = 0.7   # inches, foot tab under every stand-up prop
CLAY = tx.mix(tx.TERRA, tx.OCHRE, .45); CLAYD = tx.mix(CLAY, tx.INK, .35); CLAYL = tx.mix(CLAY, tx.WARM, .35)
WOOD = tx.mix(tx.OCHRE, tx.INK, .3); WOODD = tx.mix(WOOD, tx.INK, .35); LEAF = tx.OLIVE; LEAFD = tx.mix(tx.OLIVE, tx.INK, .35); LEAFL = tx.mix(tx.OLIVE, tx.SAND, .4)

def _shade(img, mask, w, h):
    """Soft light from the top-left, dark at the right: makes flat props look round."""
    g = Image.new('L', (w, h)); gd = ImageDraw.Draw(g)
    for x in range(w): gd.line([(x, 0), (x, h)], fill=int(255 * (x / max(1, w - 1)) ** 1.4 * .55))
    dark = Image.new('RGB', (w, h), tx.INK)
    out = Image.composite(dark, img, g)
    hl = Image.new('L', (w, h), 0); ImageDraw.Draw(hl).ellipse([w * .12, h * .12, w * .42, h * .55], fill=70)
    hl = hl.filter(ImageFilter.GaussianBlur(max(1, w / 10)))
    out = Image.composite(Image.new('RGB', (w, h), tx.WARM), out, hl)
    return out

def jar(d, w, h):
    d.ellipse([w * .12, h * .25, w * .88, h * .98], fill=CLAY)           # body
    d.rectangle([w * .34, h * .06, w * .66, h * .35], fill=CLAY)          # neck
    d.ellipse([w * .28, 0, w * .72, h * .12], fill=CLAYD)                 # mouth
    d.ellipse([w * .33, h * .015, w * .67, h * .09], fill=tx.INK)
    for sx in (1, -1):                                                    # handles
        cx = w * (.5 + sx * .3); d.arc([cx - w * .14, h * .12, cx + w * .14, h * .42], 200 if sx < 0 else -20, 340 if sx < 0 else 160, fill=CLAYD, width=max(2, int(w * .06)))
    for y in (.5, .58): d.line([(w * .2, h * y), (w * .8, h * y)], fill=CLAYD, width=max(1, int(h * .012)))

def pot(d, w, h):
    d.ellipse([w * .05, h * .2, w * .95, h * 1.0], fill=CLAY)
    d.rectangle([w * .2, h * .08, w * .8, h * .3], fill=CLAY); d.ellipse([w * .15, 0, w * .85, h * .18], fill=CLAYD)
    d.ellipse([w * .22, h * .03, w * .78, h * .14], fill=tx.INK)
    d.line([(w * .1, h * .55), (w * .9, h * .55)], fill=CLAYD, width=max(1, int(h * .02)))

def plant(d, w, h):
    d.polygon([(w * .25, h * .6), (w * .75, h * .6), (w * .68, h), (w * .32, h)], fill=CLAY)
    d.rectangle([w * .22, h * .56, w * .78, h * .64], fill=CLAYD)
    r = random.Random(int(w * 7 + h))
    for _ in range(26):
        a = r.uniform(math.pi * 1.05, math.pi * 1.95); L = r.uniform(.25, .55) * h
        x0, y0 = w * .5, h * .58; x1, y1 = x0 + math.cos(a) * L * .8, y0 + math.sin(a) * L
        d.line([(x0, y0), (x1, y1)], fill=LEAFD, width=max(1, int(w * .025)))
        d.ellipse([x1 - w * .07, y1 - h * .035, x1 + w * .07, y1 + h * .035], fill=r.choice([LEAF, LEAFL, LEAFD]))

def basket(d, w, h, fill='grain'):
    top = {'grain': tx.SAND, 'fruit': tx.mix(tx.DUSK, tx.INK, .2), 'olives': LEAFD, 'bread': tx.mix(tx.OCHRE, tx.SAND, .5)}[fill]
    d.ellipse([w * .08, h * .05, w * .92, h * .4], fill=top)
    if fill in ('fruit', 'olives', 'bread'):
        r = random.Random(int(w + h))
        for _ in range(12):
            x, y = r.uniform(w * .15, w * .85), r.uniform(h * .05, h * .3); s = w * .09
            d.ellipse([x - s, y - s, x + s, y + s], fill=tx.mix(top, tx.WARM if fill == 'bread' else tx.MIST, r.uniform(0, .3)))
    d.polygon([(w * .05, h * .25), (w * .95, h * .25), (w * .82, h), (w * .18, h)], fill=tx.mix(tx.OCHRE, tx.SAND, .3))
    for i in range(1, 7):
        y = h * (.25 + .75 * i / 7); d.line([(w * .07 + i * w * .018, y), (w * .93 - i * w * .018, y)], fill=WOOD, width=max(1, int(h * .02)))
    for i in range(1, 8):
        x = w * (.1 + .8 * i / 8); d.line([(x, h * .27), (w * .5 + (x - w * .5) * .75, h * .98)], fill=tx.mix(WOOD, tx.SAND, .3), width=max(1, int(w * .012)))

def sack(d, w, h):
    d.polygon([(w * .15, h * .3), (w * .85, h * .3), (w * .95, h * .85), (w * .78, h), (w * .22, h), (w * .05, h * .85)], fill=tx.mix(tx.SAND, tx.LIME, .3))
    d.polygon([(w * .3, h * .3), (w * .7, h * .3), (w * .6, h * .12), (w * .72, 0), (w * .28, 0), (w * .4, h * .12)], fill=tx.mix(tx.SAND, tx.OCHRE, .2))
    d.line([(w * .3, h * .3), (w * .7, h * .3)], fill=WOODD, width=max(2, int(h * .03)))
    d.line([(w * .2, h * .6), (w * .8, h * .62)], fill=tx.mix(tx.SAND, tx.INK, .25), width=max(1, int(h * .015)))

def firewood(d, w, h):
    rr = h / 6.5; r = random.Random(int(w * 3 + h))
    rows = int(h / (2 * rr))
    for j in range(rows):
        y = h - rr - j * 2 * rr * .9; n = int((w - (j % 2) * rr) / (2 * rr))
        for i in range(n):
            x = rr + i * 2 * rr + (j % 2) * rr; s = rr * r.uniform(.85, 1)
            d.ellipse([x - s, y - s, x + s, y + s], fill=tx.mix(tx.OCHRE, tx.SAND, .3), outline=WOODD, width=max(1, int(rr * .25)))
            d.ellipse([x - s * .35, y - s * .35, x + s * .35, y + s * .35], outline=tx.mix(WOOD, tx.SAND, .2), width=max(1, int(rr * .1)))

def bench(d, w, h):
    d.rectangle([0, h * .25, w, h * .45], fill=WOOD); d.line([(0, h * .25), (w, h * .25)], fill=tx.mix(WOOD, tx.WARM, .3), width=max(1, int(h * .05)))
    for x in (.08, .82): d.rectangle([w * x, h * .45, w * (x + .1), h], fill=WOODD)
    d.rectangle([w * .25, h * .15, w * .45, h * .25], fill=CLAY)   # a small bowl on it

def stool(d, w, h):
    d.ellipse([w * .05, h * .1, w * .95, h * .35], fill=WOOD)
    for x in (.18, .45, .72): d.line([(w * (x + .05), h * .3), (w * (x - .05 if x < .5 else x + .1), h)], fill=WOODD, width=max(2, int(w * .08)))

def ladder(d, w, h):
    lw = max(2, int(w * .14))
    d.line([(w * .15, h), (w * .25, 0)], fill=WOOD, width=lw); d.line([(w * .85, h), (w * .75, 0)], fill=WOOD, width=lw)
    n = int(h / (w * .55))
    for i in range(1, n + 1):
        y = h * i / (n + 1); d.line([(w * .2, y), (w * .8, y)], fill=WOODD, width=max(2, int(w * .09)))

def oven(d, w, h):
    d.chord([0, h * .05, w, h * 1.9], 180, 360, fill=tx.mix(CLAY, tx.SAND, .35))
    d.rectangle([0, h * .95, w, h], fill=tx.mix(CLAY, tx.INK, .2))
    d.chord([w * .35, h * .5, w * .65, h * 1.3], 180, 360, fill=tx.INK)
    d.ellipse([w * .42, h * .02, w * .58, h * .12], fill=CLAYD)
    for i in range(4):
        d.arc([w * (.05 + i * .02), h * (.12 + i * .1), w * (.95 - i * .02), h * 1.9], 200, 340, fill=tx.mix(CLAY, tx.INK, .15), width=max(1, int(h * .01)))

def bucket(d, w, h):
    d.polygon([(w * .12, h * .35), (w * .88, h * .35), (w * .78, h), (w * .22, h)], fill=WOOD)
    for x in (.3, .5, .7): d.line([(w * x, h * .36), (w * (.5 + (x - .5) * .8), h)], fill=WOODD, width=max(1, int(w * .02)))
    for y in (.5, .85): d.line([(w * .14, h * y), (w * .86, h * y)], fill=tx.mix(tx.INK, tx.SAND, .3), width=max(2, int(h * .04)))
    d.arc([w * .14, 0, w * .86, h * .7], 180, 360, fill=tx.mix(tx.INK, tx.SAND, .4), width=max(2, int(w * .04)))

def hay(d, w, h):
    d.rounded_rectangle([0, h * .08, w, h], radius=int(min(w, h) * .12), fill=tx.mix(tx.SAND, tx.OCHRE, .25))
    r = random.Random(int(w + h * 3))
    for _ in range(int(w * h / 40)):
        x, y = r.uniform(0, w), r.uniform(h * .1, h); a = r.uniform(-.4, .4); L = r.uniform(.08, .2) * w
        d.line([(x, y), (x + L * math.cos(a), y + L * math.sin(a))], fill=r.choice([tx.SAND, tx.WARM, tx.OCHRE]), width=1)
    for x in (.3, .7): d.line([(w * x, h * .08), (w * x, h)], fill=WOODD, width=max(2, int(w * .03)))

def amphorae(d, w, h):
    """Two jars side by side."""
    for x0 in (0, .5):
        sub = Image.new('RGBA', (int(w * .5), int(h)), (0, 0, 0, 0)); jar(ImageDraw.Draw(sub), int(w * .5), int(h))
        d._image.paste(sub, (int(w * x0), 0), sub)

DRAW = dict(jar=jar, pot=pot, plant=plant, basket=basket, sack=sack, firewood=firewood, bench=bench, stool=stool, ladder=ladder, oven=oven, bucket=bucket, hay=hay, amphorae=amphorae)
NAME = dict(jar='water jar', pot='cooking pot', plant='potted plant', basket='basket', sack='grain sack', firewood='firewood stack', bench='bench', stool='stool', ladder='ladder',
            oven='bread oven', bucket='bucket', hay='hay bundle', amphorae='2 jars')

def render(kind, w, h, dpi, extra=None):
    """Stand-up prop: returns (rgb, mask). w, h in pixels include the foot tab at the bottom."""
    fh = int(FOOT * dpi); ph = h - fh
    art = Image.new('RGBA', (w, ph), (0, 0, 0, 0)); d = ImageDraw.Draw(art)
    if kind == 'basket': basket(d, w, ph, extra or 'grain')
    else: DRAW[kind](d, w, ph)
    a = art.split()[3].point(lambda v: 255 if v > 20 else 0)
    rgb = _shade(art.convert('RGB'), a, w, ph)
    rgb = tx.grain(rgb, w + ph, max(2, dpi // 30), .08)
    img = Image.new('RGB', (w, h), (255, 255, 255)); img.paste(rgb, (0, 0), a)
    m = Image.new('L', (w, h), 0); m.paste(a.filter(ImageFilter.MaxFilter(3)), (0, 0))
    fw = int(w * .6); ImageDraw.Draw(m).rectangle([(w - fw) // 2, ph - 2, (w + fw) // 2, h - 1], fill=255)
    ImageDraw.Draw(img).rectangle([(w - fw) // 2, ph, (w + fw) // 2, h - 1], fill=(250, 250, 250))
    return img, m, ph

# ---------------- wall details ----------------
def shutters(img, x0, y0, x1, y1, dpi, blue=True):
    """Wooden shutters beside a cut-out window, a stone sill and a lintel."""
    d = ImageDraw.Draw(img); ww = x1 - x0; sw = ww * .4; hh = y1 - y0
    for sx in (x0 - sw - ww * .08, x1 + ww * .08):
        d.rectangle([sx, y0, sx + sw, y1], fill=tx.mix(tx.MARY, tx.MID, .35) if blue else WOOD)
        for k in range(1, 4): d.line([(sx, y0 + hh * k / 4), (sx + sw, y0 + hh * k / 4)], fill=tx.mix(tx.INK, tx.SAND, .3), width=max(1, dpi // 40))
        d.rectangle([sx, y0, sx + sw, y1], outline=tx.mix(tx.INK, tx.SAND, .25), width=max(1, dpi // 40))
    d.rectangle([x0 - ww * .15, y1 + hh * .02, x1 + ww * .15, y1 + hh * .12], fill=tx.mix(tx.LIME, tx.SAND, .4))   # sill
    d.rectangle([x0 - ww * .1, y0 - hh * .14, x1 + ww * .1, y0 - hh * .03], fill=tx.mix(tx.SAND, tx.OCHRE, .3))   # lintel

def door_frame(img, x, y, w, h, dpi):
    d = ImageDraw.Draw(img); b = w * .14
    d.rectangle([x - b, y + w / 2 - b * .2, x, y + h], fill=tx.mix(tx.SAND, tx.LIME, .4))
    d.rectangle([x + w, y + w / 2 - b * .2, x + w + b, y + h], fill=tx.mix(tx.SAND, tx.LIME, .4))
    d.pieslice([x - b, y - b, x + w + b, y + w + b], 180, 360, fill=tx.mix(tx.SAND, tx.LIME, .4))
    d.rectangle([x - b * 1.6, y + h - b * .9, x + w + b * 1.6, y + h], fill=tx.mix(tx.SAND, tx.INK, .15))     # step

def vine(img, side, dpi, seed):
    """Climbing vine from a bottom corner."""
    w, h = img.size; d = ImageDraw.Draw(img); r = random.Random(seed)
    x = w * (.06 if side == 'left' else .94); y = h; pts = [(x, y)]
    for _ in range(int(h / (dpi * .8))):
        x += r.uniform(-.5, .5) * dpi * .5; x = min(max(x, w * .03), w * .1) if side == 'left' else min(max(x, w * .9), w * .97)
        y -= dpi * r.uniform(.5, .9); pts.append((x, y))
        if y < h * .25: break
    d.line(pts, fill=tx.mix(WOODD, tx.OLIVE, .3), width=max(2, dpi // 20), joint='curve')
    for (px, py) in pts[1:]:
        for _ in range(9):
            lx, ly = px + r.uniform(-1, 1) * dpi * .7, py + r.uniform(-1, 1) * dpi * .5; s = dpi * r.uniform(.12, .22)
            d.ellipse([lx - s, ly - s * .7, lx + s, ly + s * .7], fill=r.choice([LEAF, LEAFL, LEAFD]))

def niche(img, x, y, w, h, dpi):
    d = ImageDraw.Draw(img)
    d.rectangle([x, y + w / 2, x + w, y + h], fill=tx.mix(tx.OCHRE, tx.INK, .55)); d.pieslice([x, y, x + w, y + w], 180, 360, fill=tx.mix(tx.OCHRE, tx.INK, .55))
    d.rectangle([x - w * .1, y + h, x + w * 1.1, y + h + w * .12], fill=tx.mix(tx.LIME, tx.SAND, .4))
    jw = w * .45; d.ellipse([x + (w - jw) / 2, y + h - jw * 1.1, x + (w + jw) / 2, y + h], fill=CLAY)

def base_dirt(img, frac=.14):
    w, h = img.size; g = Image.new('L', (w, h), 0); gd = ImageDraw.Draw(g)
    for yy in range(int(h * (1 - frac)), h): gd.line([(0, yy), (w, yy)], fill=int(120 * max(0.0, (yy - h * (1 - frac)) / (h * frac)) ** 1.5))
    return Image.composite(Image.new('RGB', (w, h), tx.mix(tx.OCHRE, tx.INK, .4)), img, g)

def rug(img, x, y, w, h, dpi, seed):
    d = ImageDraw.Draw(img); r = random.Random(seed); cols = [tx.mix(tx.MARY, tx.MID, .3), tx.SAND, tx.OCHRE, tx.LIME, tx.mix(tx.TERRA, tx.OCHRE, .5)]
    d.rectangle([x, y, x + w, y + h], fill=cols[0]); n = 7
    for i in range(n): d.rectangle([x, y + h * i / n, x + w, y + h * (i + .45) / n], fill=cols[1 + (i + seed) % 4])
    for i in range(int(w / (dpi * .25))): d.line([(x + i * dpi * .25, y + h), (x + i * dpi * .25, y + h + dpi * .25)], fill=tx.SAND, width=1)

# ---------------- PAINTED-IN props (user 14 Dec: no cut-outs, printed into the design with a 3D look) ----------------
def _soft(mask, r):
    return mask.filter(ImageFilter.GaussianBlur(max(1, r)))

def _paste_shadow(img, mask, ox, oy, alpha, blur):
    sh = Image.new('L', img.size, 0); sh.paste(mask, (int(ox), int(oy)))
    sh = _soft(sh, blur).point(lambda v: int(v * alpha / 255))
    img.paste(Image.new('RGB', img.size, tx.mix(tx.INK, tx.OCHRE, .15)), (0, 0), sh)

def paint_front(img, kind, x, yb, w, h, dpi, extra=None):
    """An object standing in front of the wall: cast shadow on the wall (light from top-left), contact shadow, rounded shading."""
    W, H = max(2, int(w)), max(2, int(h)); x, yb = int(x), int(yb)
    art = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(art)
    if kind == 'basket': basket(d, W, H, extra or 'grain')
    else: DRAW[kind](d, W, H)
    a = art.split()[3].point(lambda v: 255 if v > 20 else 0)
    rgb = _shade(art.convert('RGB'), a, W, H); rgb = tx.grain(rgb, W + H, max(2, dpi // 30), .08)
    # wall shadow: same outline pushed right and a little up, soft
    _paste_shadow(img, a, x + W * .16, yb - H - H * .03, 120, W * .06)
    # contact shadow on the ground line
    c = Image.new('L', (int(W * 1.3), max(2, int(H * .16))), 0); ImageDraw.Draw(c).ellipse([0, 0, c.width - 1, c.height - 1], fill=255)
    cl = Image.new('L', img.size, 0); cl.paste(c, (int(x - W * .1), int(yb - c.height * .6)))
    img.paste(Image.new('RGB', img.size, tx.INK), (0, 0), _soft(cl, H * .04).point(lambda v: int(v * .55)))
    # thin dark rim so it reads from 10 ft
    rim = a.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(3))
    rgb.paste(tx.mix(tx.INK, tx.OCHRE, .2), (0, 0), rim)
    img.paste(rgb, (x, yb - H), a)

def _radial(img, a, s):
    """Top-left highlight and bottom-right shade on a top-view object."""
    W, H = img.size; g = Image.new('L', (W, H), 0); gd = ImageDraw.Draw(g)
    gd.ellipse([W * .5, H * .5, W * 1.4, H * 1.4], fill=150); g = _soft(g, W / 5)
    out = Image.composite(Image.new('RGB', (W, H), tx.INK), img, g)
    hl = Image.new('L', (W, H), 0); ImageDraw.Draw(hl).ellipse([W * .1, H * .1, W * .45, H * .45], fill=90); hl = _soft(hl, W / 8)
    return Image.composite(Image.new('RGB', (W, H), tx.WARM), out, hl)

def top_art(kind, s, extra=None):
    """Seen from above (roofs, floors, counter tops)."""
    W = H = max(4, int(s)); art = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(art); r = random.Random(W * 13 + len(kind))
    if kind in ('jar', 'pot', 'amphorae'):
        def one(cx, cy, rr):
            d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=CLAY)
            m = rr * (.42 if kind != 'pot' else .7); d.ellipse([cx - m * 1.25, cy - m * 1.25, cx + m * 1.25, cy + m * 1.25], fill=CLAYD)
            d.ellipse([cx - m, cy - m, cx + m, cy + m], fill=tx.INK)
        if kind == 'amphorae': one(W * .3, H * .5, W * .27); one(W * .72, H * .5, W * .25)
        else: one(W / 2, H / 2, W * .46)
    elif kind == 'basket':
        top = {'grain': tx.SAND, 'fruit': tx.mix(tx.DUSK, tx.INK, .2), 'olives': LEAFD, 'bread': tx.mix(tx.OCHRE, tx.SAND, .5)}[extra or 'grain']
        d.ellipse([0, 0, W - 1, H - 1], fill=tx.mix(tx.OCHRE, tx.SAND, .3))
        for i in range(1, 5): d.ellipse([W * i * .04, H * i * .04, W * (1 - i * .04), H * (1 - i * .04)], outline=WOOD, width=max(1, W // 40))
        d.ellipse([W * .2, H * .2, W * .8, H * .8], fill=top)
        if extra in ('fruit', 'olives', 'bread'):
            for _ in range(10):
                cx, cy = r.uniform(W * .28, W * .72), r.uniform(H * .28, H * .72); q = W * .07
                d.ellipse([cx - q, cy - q, cx + q, cy + q], fill=tx.mix(top, tx.WARM, r.uniform(0, .35)))
    elif kind == 'plant':
        d.ellipse([W * .25, H * .25, W * .75, H * .75], fill=CLAYD)
        for _ in range(34):
            a = r.uniform(0, 6.28); L = r.uniform(.12, .45) * W; cx, cy = W / 2 + math.cos(a) * L, H / 2 + math.sin(a) * L; q = W * r.uniform(.05, .09)
            d.ellipse([cx - q, cy - q * .7, cx + q, cy + q * .7], fill=r.choice([LEAF, LEAFL, LEAFD]))
    elif kind == 'firewood':
        n = 6
        for i in range(n):
            y = H * (.15 + .7 * i / (n - 1)); q = H * .07
            d.rounded_rectangle([W * .05, y - q, W * .95, y + q], radius=int(q), fill=tx.mix(WOOD, tx.SAND, r.uniform(0, .3)))
            d.ellipse([W * .9 - q, y - q, W * .9 + q, y + q], fill=tx.mix(tx.OCHRE, tx.SAND, .35), outline=WOODD)
        d.line([(W * .3, H * .08), (W * .3, H * .92)], fill=WOODD, width=max(1, W // 30)); d.line([(W * .65, H * .08), (W * .65, H * .92)], fill=WOODD, width=max(1, W // 30))
    elif kind == 'hay':
        d.rounded_rectangle([0, H * .15, W, H * .85], radius=int(H * .12), fill=tx.mix(tx.SAND, tx.OCHRE, .25))
        for _ in range(int(W * H / 30)):
            x, y = r.uniform(0, W), r.uniform(H * .17, H * .83); L = r.uniform(.05, .15) * W; aa = r.uniform(-.3, .3)
            d.line([(x, y), (x + L * math.cos(aa), y + L * math.sin(aa))], fill=r.choice([tx.SAND, tx.WARM, tx.OCHRE]), width=1)
        for x in (.3, .7): d.line([(W * x, H * .15), (W * x, H * .85)], fill=WOODD, width=max(1, W // 30))
    elif kind == 'sack':
        d.rounded_rectangle([W * .1, H * .1, W * .9, H * .9], radius=int(W * .3), fill=tx.mix(tx.SAND, tx.LIME, .3))
        d.ellipse([W * .38, H * .38, W * .62, H * .62], fill=tx.mix(tx.SAND, tx.OCHRE, .3)); d.ellipse([W * .45, H * .45, W * .55, H * .55], fill=WOODD)
    elif kind == 'bucket':
        d.ellipse([W * .08, H * .08, W * .92, H * .92], fill=WOOD); d.ellipse([W * .18, H * .18, W * .82, H * .82], fill=tx.mix(tx.MID, tx.INK, .3))
        d.arc([W * .05, H * .3, W * .95, H * .7], 0, 360, fill=tx.mix(tx.INK, tx.SAND, .4), width=max(1, W // 30))
    return art

def paint_top(img, kind, cx, cy, s, dpi, extra=None):
    art = top_art(kind, s, extra); a = art.split()[3].point(lambda v: 255 if v > 20 else 0)
    rgb = _radial(art.convert('RGB'), a, s); rgb = tx.grain(rgb, int(s), max(2, dpi // 30), .07)
    x, y = int(cx - s / 2), int(cy - s / 2)
    _paste_shadow(img, a, x + s * .14, y + s * .14, 140, s * .06)
    img.paste(rgb, (x, y), a)
