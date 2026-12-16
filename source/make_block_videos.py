"""One explainer video per block (owner view): what the block is, where it sits on the 16 x 8 ft stage, every piece
(picture, size, place, materials, foam board / hand-made / already have), the steps (3D build animations where they exist)
and the 'done when' checks.
Out: 2026/boards/video/blocks/<letter>.mp4      Run: python source/make_block_videos.py [A B ...]"""
import os, sys, math, json
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_videos as mv, video_models as vm, board_parts as bp, board_tex as tx, piece_text as pt
import make_blocks as mb, object_guide as og, make_crews as mcr, make_views as V, make_final3d as f3, make_cave_video as cv
from make_videos import W, H, FPS, F, fit, wrap, frame_base, BAR

OUT = os.path.join(mv.OUT, 'blocks'); os.makedirs(OUT, exist_ok=True)
FOAM = {p['key']: t for t in mv.DATA['teams'] for p in t['pieces']}
MUTE = tx.mix(tx.INK, tx.MIST, .35)
_pic = mv.picture
def _picture(key): return None if key in NOPIC else _pic(key)
mv.picture = _picture

def fi(ft):
    n = int(round(abs(ft) * 12)); f, i = divmod(n, 12)
    return (f"{f}'{i}\"" if f else f'{i}"') if i else f"{f}'0\""

def lean(rows):
    s = 0
    for r in rows:
        try: s += int(str(r[3]).replace(',', ''))
        except ValueError: pass
    return s

def pieces(k):
    out = []
    for i, o in enumerate(og.O[k]):
        key = f'{k}{i+1}'; box = og.BOX[k][i]
        kind = KIND.get(key) or ('foam' if key in FOAM else 'have' if key in pt.AVAIL else 'make')
        out.append(dict(key=key, name=mcr.clean(o[0]), where=pt.simple(o[1]), mats=pt.simple(o[2]), box=box, kind=kind, steps=pt.S.get(key, [])))
    return out

NOPIC = {'A2', 'A3'}   # old pictures show the built boxes (riser since 16 Dec)
KIND = {'A1': 'rent', 'A2': 'none'}
CHIP = {'rent': ((176, 96, 20), 'RENT · from the stage supplier'), 'none': ((110, 110, 118), 'NOTHING TO BUILD'), 'foam': ((30, 110, 220), 'FOAM BOARD'), 'have': ((47, 122, 42), 'ALREADY HAVE · place only'), 'make': ((122, 79, 176), 'MAKE BY HAND')}
def chip(d, x, y, kind, extra='', size=22):
    col, t = CHIP[kind]; t = t + extra; w = d.textlength(t, font=F(size, True)) + 24
    d.rounded_rectangle([x, y, x + w, y + size + 14], radius=(size + 14) // 2, fill=col); d.text((x + 12, y + 6), t, font=F(size, True), fill='white')
    return w

def lines(d, x, y, label, text, width, n=3, size=26):
    d.text((x, y), label, font=F(20, True), fill=MUTE); y += 28
    for ln in wrap(d, text, F(size), width)[:n]: d.text((x, y), ln, font=F(size), fill=tx.INK); y += size + 8
    return y + 10

# ---------------- top view ----------------
def topview(k, S=30):
    w, h = int(V.SW * S) + 40, int(16 * S) + 40; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); o = 20
    P = lambda x, y: (o + x * S, o + y * S)
    d.rectangle([P(0, 0), P(V.SW, 16)], fill=(239, 230, 207), outline=(20, 20, 26), width=3)
    d.rectangle([P(0, .5), P(V.SW, 4.5)], fill=(222, 210, 180))
    for i in range(1, int(V.SW)): d.line([P(i, 0), P(i, 16)], fill=(210, 198, 170))
    for j in range(1, 16): d.line([P(0, j), P(V.SW, j)], fill=(210, 198, 170))
    col = tuple(mb.COL[k]) if hasattr(mb, 'COL') else V.COL[k]
    els = [e for e in V.E if e['name'] not in ('deck + skirting',) and e['kind'] not in ('strands', 'spiral', 'star') and e['b'] != 'M']
    for mine in (False, True):
        for e in els:
            if (e['b'] == k) != mine: continue
            if e['name'] == 'upper layer (second level)' and k != 'A': continue
            pts = [P(*q) for q in e['poly']]
            if mine: d.polygon(pts, fill=col + (235,), outline=(20, 20, 26))
            else: d.polygon(pts, fill=(196, 190, 176, 255), outline=(160, 154, 140))
    if k == 'J':
        d.rectangle([P(0, -.35), P(V.SW, 0)], fill=col + (255,)); d.rectangle([P(V.SW, 0), P(V.SW + .35, 16)], fill=col + (255,))
    if k == 'I':
        c = P(*V.HANG); d.ellipse([c[0] - S, c[1] - S, c[0] + S, c[1] + S], outline=col + (255,), width=4)
    d.text((o + V.SW * S / 2, o + 16 * S + 4), 'FRONT (public)', font=F(16, True), fill=tx.INK, anchor='mt')
    return im

def centroid(k):
    if k == 'I': return (V.HANG[0], V.HANG[1], 8.0)
    if k == 'J': return (4.0, 0.05, 4.0)
    if k == 'A': return (4.0, 3.0, 1.5)
    els = [e for e in V.E if e['b'] == k and e['kind'] not in ('spiral', 'strands')]
    if not els: return None
    xs = [sum(q[0] for q in e['poly']) / len(e['poly']) for e in els]; ys = [sum(q[1] for q in e['poly']) / len(e['poly']) for e in els]
    zs = [(e['z0'] + e['z1']) / 2 for e in els]
    return (sum(xs) / len(xs), sum(ys) / len(ys), sum(zs) / len(zs))

# ---------------- scenes ----------------
def title(v, k, team, ps, cost):
    img = Image.new('RGB', (W, H), tx.MID); d = ImageDraw.Draw(img)
    for i in range(140):
        x, y = (i * 397) % W, (i * 211) % (H - 200); d.ellipse([x, y, x + 2, y + 2], fill=tx.mix(tx.MIST, tx.WARM, (i % 5) / 5))
    d.rectangle([0, H - 230, W, H], fill=tx.INK); d.rectangle([0, H - 230, W, H - 222], fill=team['rgb'])
    d.text((60, 90), f'Block {k}', font=F(54, True), fill=team['rgb'])
    for i, ln in enumerate(wrap(d, V.NAMES[k], F(76, True), W - 120)[:2]): d.text((60, 160 + i * 88), ln, font=F(76, True), fill=tx.WARM)
    n = {c: sum(1 for p in ps if p['kind'] == c) for c in CHIP}
    d.text((64, H - 300), f"{len(ps)} pieces:  {n['foam']} foam board · {n['make']} make by hand · {n['have']} already have", font=F(30), fill=tx.MIST)
    d.text((64, H - 190), f"{team['name']}  ·  about ₹{cost:,} (lean)".replace(',', ','), font=F(32, True), fill=tx.GOLD)
    for i, ln in enumerate(wrap(d, team['people'], F(28), W - 130)[:2]): d.text((64, H - 140 + i * 38), ln, font=F(28), fill='white')
    v.scene(); v.hold(img, 4.5)

def where(v, k, team, b):
    tv = topview(k); text = pt.simple(b['where']).split('. ')[0].rstrip('.') + '.'
    base = frame_base(team, 'Where it goes on the stage', None, text); d = ImageDraw.Draw(base)
    area = H - 54 - BAR - 16; tv = fit(tv, 330, area); base.paste(tv, (30, 62), tv)
    day = Image.open(os.path.join(f3.OUT, 'final-3d-day.jpg')).convert('RGB'); pic = fit(day, W - 400, area); px, py = 380, 62 + (area - pic.height) // 2
    base.paste(pic, (px, py))
    c = centroid(k); pts = []
    if c:
        pr = f3.camera(); X, Y, fw = pr(*c); s = pic.width / f3.W
        if fw > 0: pts = [(px + X * s, py + Y * s)]
    n = int(7 * FPS)
    for f in range(n):
        fr = base.copy(); dd = ImageDraw.Draw(fr); a = .5 + .5 * math.sin(f / FPS * 5)
        for X, Y in pts:
            if px < X < W and py < Y < py + pic.height:
                R = 46 + 10 * a; dd.ellipse([X - R, Y - R, X + R, Y + R], outline=tx.mix(team['rgb'], (255, 255, 255), a), width=6)
        if f == 0: v.scene()
        v.frame(fr)

def overview(v, k, team, ps):
    img = frame_base(team, 'What is in this block'); d = ImageDraw.Draw(img)
    n = len(ps); cols = 3 if n <= 6 else 4; rows = math.ceil(n / cols); cw = (W - 40) // cols; ch = min(200, (H - 74) // rows)
    for i, p in enumerate(ps):
        x = 20 + (i % cols) * cw; y = 66 + (i // cols) * ch
        d.rounded_rectangle([x + 4, y + 4, x + cw - 4, y + ch - 6], radius=10, fill=(252, 250, 245), outline=(210, 204, 190))
        pic = mv.picture(p['key']); tw = min(150, ch - 20)
        if pic: pic = fit(pic, tw, ch - 20); img.paste(pic, (x + 12, y + 12))
        tx0 = x + 12 + (tw + 12 if pic else 0)
        d.text((tx0, y + 12), p['key'], font=F(30, True), fill=team['rgb'])
        yy = y + 50
        for ln in wrap(d, p['name'], F(21, True), x + cw - 14 - tx0)[:2]: d.text((tx0, yy), ln, font=F(21, True), fill=tx.INK); yy += 26
        col, t = CHIP[p['kind']]; t = {'foam': 'FOAM', 'have': 'HAVE IT', 'make': 'MAKE', 'rent': 'RENT', 'none': 'NOTHING'}[p['kind']]
        w = d.textlength(t, font=F(17, True)) + 18; d.rounded_rectangle([tx0, yy + 4, tx0 + w, yy + 30], radius=12, fill=col); d.text((tx0 + 9, yy + 8), t, font=F(17, True), fill='white')
    v.scene(); v.hold(img, 3 + .6 * n)

def piece(v, k, team, p):
    img = frame_base(team, f"{p['key']} · {p['name']}"); d = ImageDraw.Draw(img)
    pic = mv.picture(p['key'])
    if pic: pic = fit(pic, 560, H - 100); img.paste(pic, (40, 54 + (H - 54 - pic.height) // 2))
    x = 640 if pic else 60; wdt = W - x - 40
    d.text((x, 76), p['key'], font=F(64, True), fill=team['rgb'])
    extra = f" · {FOAM[p['key']]['name']}" if p['kind'] == 'foam' else ''
    chip(d, x + d.textlength(p['key'], font=F(64, True)) + 24, 96, p['kind'], extra)
    y = 160
    for ln in wrap(d, p['name'], F(36, True), wdt)[:2]: d.text((x, y), ln, font=F(36, True), fill=tx.INK); y += 44
    y += 8
    if p['box']: y = lines(d, x, y, 'SIZE (W × D × H)', ' × '.join(fi(q) for q in p['box']), wdt, 1, 30)
    y = lines(d, x, y, 'WHERE', p['where'], wdt, 5, 22)
    if p['kind'] not in ('have', 'none'): y = lines(d, x, y, 'MATERIALS', p['mats'], wdt, 4, 22)
    v.scene(); v.hold(img, 6.5)

def step_cards(v, team, p):
    n = len(p['steps'])
    for i, s in enumerate(p['steps'], 1):
        img = frame_base(team, f"{p['key']} · {p['name']}", i, s, n); pic = mv.picture(p['key'])
        if pic: pic = fit(pic, W - 100, H - 54 - BAR - 30); img.paste(pic, ((W - pic.width) // 2, 64))
        v.scene(); v.hold(img, 2.8 + 0.05 * len(s))

def steps(v, k, team, p):
    key = p['key']
    if p['kind'] == 'have': return step_cards(v, team, p)
    if key == 'B2': return cv.play(v, team, f'{key} · Rock hill', cv.scene_hill(), p['steps'])
    if key == 'B3': return cv.play(v, team, f'{key} · Cave', cv.scene_cave(), p['steps'])
    if key == 'B4': return cv.play(v, team, f'{key} · Manger', cv.scene_manger(), p['steps'])
    if key in ('H3', 'H4'):
        keys = cv.H3_KEYS if key == 'H3' else cv.H4_KEYS
        return cv.light_steps(v, keys[:len(p['steps'])], p['steps'], f"{key} · {p['name']}")
    if p['kind'] == 'foam':
        if key in mv.BOX: return mv.box_steps(v, team, key)
        if key in vm.MODELS: return mv.model_steps(v, team, key)
    step_cards(v, team, p)

def done(v, k, team, b, nxt):
    img = frame_base(team, 'Done when'); d = ImageDraw.Draw(img)
    d.text((60, 90), 'Check before you call the block finished', font=F(40, True), fill=tx.INK)
    y = 170
    for c in b['done'][:7]:
        ls = wrap(d, pt.simple(c), F(28), W - 200)[:2]
        d.rectangle([60, y + 2, 98, y + 40], outline=team['rgb'], width=5)
        for j, ln in enumerate(ls): d.text((120, y + j * 34), ln, font=F(28), fill=tx.INK)
        y += 34 * len(ls) + 24
    if nxt: d.text((60, H - 60), f'Next: block {nxt} · {V.NAMES[nxt]}', font=F(28, True), fill=MUTE)
    v.scene(); v.hold(img, 3 + 1.2 * min(7, len(b['done'])))

def block_video(k):
    b = mb.B[k]; tn, _, ppl = b['team'].partition(':')
    team = dict(name=tn.strip(), people=ppl.strip() or tn, rgb=tuple(V.COL[k]))
    ps = pieces(k); path = os.path.join(OUT, f'{k}.mp4'); v = mv.Video(path)
    title(v, k, team, ps, lean(b['rows'])); where(v, k, team, b); overview(v, k, team, ps)
    for p in ps:
        piece(v, k, team, p); steps(v, k, team, p)
    order = mb.ORDER; nxt = order[order.index(k) + 1] if order.index(k) + 1 < len(order) else None
    done(v, k, team, b, nxt); v.close()
    print(f"{os.path.relpath(path, mv.ROOT)}: {v.n / FPS / 60:.1f} min, {os.path.getsize(path) / 1e6:.1f} MB")

if __name__ == '__main__':
    for k in (sys.argv[1:] or mb.ORDER): block_video(k)
