"""Step-by-step videos, one per team sheet (MP4, 1280x720, plays on WhatsApp).
For each piece: its picture, its parts lit up on the boards, then the steps. Houses and the watchtower get an
animation of the box going together (corner Ls, walls swing up, braces and rings, roof drops on), made from the
real printed faces. Run after make_boards.py:  python source/make_videos.py [T5 T2 ...]"""
import os, sys, json, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import board_tex as tx, board_parts as bp, make_boards as mb
import imageio_ffmpeg
import video_models as vm

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOARDS = os.path.join(ROOT, '2026', 'boards'); OUT = os.path.join(BOARDS, 'video'); IMG = os.path.join(ROOT, '2026', 'site', 'img')
W, H, FPS = 1280, 720, 24; BAR = 150
DATA = json.load(open(os.path.join(BOARDS, 'boards.json'), encoding='utf8'))
BOX = {'G1': 'flat roof', 'G2': 'flat roof', 'G3': 'flat roof', 'G4': 'flat roof', 'G5': 'flat roof', 'E3': 'top platform', 'C3': None}

def F(sz, b=False): return tx.font(sz, b)
def ease(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)

def wrap(d, text, font, width):
    out, line = [], ''
    for w in text.split():
        t = (line + ' ' + w).strip()
        if d.textlength(t, font=font) <= width: line = t
        else: out.append(line); line = w
    if line: out.append(line)
    return out

class Video:
    def __init__(self, path):
        self.p = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                   '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '24', '-preset', 'medium', '-movflags', '+faststart', path], stdin=subprocess.PIPE)
        self.last = None; self.n = 0
    def frame(self, img):
        img = img.convert('RGB')
        if self.last is not None and self.fade:           # cross-fade into each new scene
            for i in range(1, 7): self.p.stdin.write(Image.blend(self.last, img, i / 7).tobytes()); self.n += 1
            self.fade = False
        self.p.stdin.write(img.tobytes()); self.last = img; self.n += 1
    def hold(self, img, secs):
        img = img.convert('RGB'); self.frame(img); b = img.tobytes()
        for _ in range(int(secs * FPS) - 1): self.p.stdin.write(b); self.n += 1
    fade = False
    def scene(self): self.fade = True
    def close(self): self.p.stdin.close(); self.p.wait()

def bg(top=(232, 236, 245), bot=(206, 214, 232)):
    g = Image.new('RGB', (1, H)); [g.putpixel((0, y), tx.mix(top, bot, y / H)) for y in range(H)]
    return g.resize((W, H))

def frame_base(team, head, step=None, text=None, nsteps=None):
    img = bg(); d = ImageDraw.Draw(img); col = team['rgb']
    d.rectangle([0, 0, W, 54], fill=tx.MID); d.rectangle([0, 0, 14, 54], fill=col)
    d.text((30, 12), f"{team['name']} · {head}", font=F(28, True), fill=tx.WARM)
    if text:
        d.rectangle([0, H - BAR, W, H], fill=tx.INK)
        x = 30
        if step:
            d.ellipse([28, H - BAR + 22, 104, H - BAR + 98], fill=col); s = str(step)
            d.text((66, H - BAR + 60), s, font=F(46, True), fill='white', anchor='mm'); x = 130
            if nsteps: d.text((66, H - BAR + 118), f'of {nsteps}', font=F(20), fill=(180, 180, 190), anchor='mm')
        f = F(34, True); lines = wrap(d, text, f, W - x - 30)
        if len(lines) > 3: f = F(28, True); lines = wrap(d, text, f, W - x - 30)
        y = H - BAR + (BAR - len(lines) * (f.size + 8)) // 2
        for ln in lines: d.text((x, y), ln, font=f, fill='white'); y += f.size + 8
    return img

def fit(im, bw, bh):
    r = min(bw / im.width, bh / im.height); return im.resize((max(1, int(im.width * r)), max(1, int(im.height * r))), Image.LANCZOS)

def picture(key):
    p = os.path.join(IMG, key + '.jpg')
    return Image.open(p).convert('RGB') if os.path.exists(p) else None

# ---------------- scenes ----------------
def title(v, team):
    img = Image.new('RGB', (W, H), tx.MID); d = ImageDraw.Draw(img)
    for i in range(140):
        x, y = (i * 397) % W, (i * 211) % (H - 200); d.ellipse([x, y, x + 2, y + 2], fill=tx.mix(tx.MIST, tx.WARM, (i % 5) / 5))
    d.rectangle([0, H - 230, W, H], fill=tx.INK); d.rectangle([0, H - 230, W, H - 222], fill=team['rgb'])
    d.text((60, 150), team['name'], font=F(96, True), fill=tx.WARM)
    d.text((64, 270), 'Foam boards: cut and glue, step by step', font=F(40), fill=tx.MIST)
    d.text((64, H - 190), 'That Night in Bethlehem · Crib 2026', font=F(30, True), fill=tx.GOLD)
    for i, ln in enumerate(wrap(d, team['people'], F(28), W - 130)[:2]): d.text((64, H - 140 + i * 38), ln, font=F(28), fill='white')
    v.scene(); v.hold(img, 3.5)

def rules(v, team):
    img = frame_base(team, 'Before you start'); d = ImageDraw.Draw(img)
    y = 100
    d.line([(80, y + 20), (260, y + 20)], fill=(0, 0, 0), width=6); d.text((290, y), 'Black line: cut right through', font=F(36, True), fill=tx.INK)
    y += 80
    for x in range(80, 260, 28): d.line([(x, y + 20), (x + 16, y + 20)], fill=(0, 0, 0), width=6)
    d.text((290, y), 'Black dashes: cut out (windows, arch)', font=F(36, True), fill=tx.INK)
    y += 80
    for x in range(80, 260, 28): d.line([(x, y + 20), (x + 16, y + 20)], fill=(0, 90, 220), width=6)
    d.text((290, y), 'Blue dashes: cut halfway, then fold', font=F(36, True), fill=tx.INK)
    y += 110
    for i, r in enumerate(['Write the label (like G1-03) on the back in pencil.', 'Cut windows first, then the outline. 3 light cuts with a steel ruler.',
                           'Glue with a glue gun. Hold with tape till it sets.', 'White parts go inside. Do not paint the printed side.']):
        d.text((80, y + i * 52), f'{i + 1}.  {r}', font=F(30), fill=tx.INK)
    v.scene(); v.hold(img, 8)

def board_scene(v, team, bd, hi=None, caption=None, secs=3.0, step=None):
    """Board picture; hi = set of labels to light up (others dimmed), with a pulsing gold outline."""
    pv = Image.open(os.path.join(BOARDS, bd['preview'])).convert('RGB')
    area_h = H - 54 - (BAR if caption else 0) - 30
    im = fit(pv, W - 60, area_h); ox, oy = (W - im.width) // 2, 54 + 15 + (area_h - im.height) // 2
    sx = im.width / DATA['sheet'][0]; sy = im.height / DATA['sheet'][1]
    rects = [(i['x'] * sx, i['y'] * sy, (i['x'] + i['w']) * sx, (i['y'] + i['h']) * sy) for i in bd['items'] if hi and i['label'] in hi]
    if hi:
        dim = Image.blend(im, Image.new('RGB', im.size, (40, 40, 50)), .72); m = Image.new('L', im.size, 0); md = ImageDraw.Draw(m)
        for r in rects: md.rectangle(r, fill=255)
        im = Image.composite(im, dim, m)
    base = frame_base(team, f"Board {bd['id']}" + ('  (shared: take only parts marked ' + team['name'] + ')' if hi is None and bd['kind'] == 'shared' else ''), step, caption)
    base.paste(im, (ox, oy))
    v.scene()
    n = int(secs * FPS)
    for f in range(n):
        if not rects and f > 0: v.p.stdin.write(base.tobytes()); v.n += 1; continue
        fr = base.copy(); d = ImageDraw.Draw(fr); a = .5 + .5 * math.sin(f / FPS * 5)
        for r in rects: d.rectangle([ox + r[0] - 3, oy + r[1] - 3, ox + r[2] + 3, oy + r[3] + 3], outline=tx.mix(tx.GOLD, (255, 255, 255), a), width=4)
        v.frame(fr)

def piece_card(v, team, key, nparts):
    img = frame_base(team, f'{key} · {bp.NAMES[key]}'); d = ImageDraw.Draw(img)
    pic = picture(key)
    if pic:
        pic = fit(pic, 600, 560); img.paste(pic, (50, 54 + (H - 54 - pic.height) // 2))
    x = 700
    d.text((x, 150), key, font=F(90, True), fill=team['rgb'])
    for i, ln in enumerate(wrap(d, bp.NAMES[key], F(46, True), W - x - 40)): d.text((x, 270 + i * 58), ln, font=F(46, True), fill=tx.INK)
    d.text((x, 420), f'{nparts} parts to cut', font=F(32), fill=tx.mix(tx.INK, tx.MIST, .3))
    d.text((x, 470), 'This is how it looks when done.', font=F(28), fill=tx.mix(tx.INK, tx.MIST, .3))
    v.scene(); v.hold(img, 3.5)

def step_card(v, team, key, i, n, text):
    img = frame_base(team, f'{key} · {bp.NAMES[key]}', i, text, n)
    pic = picture(key)
    if pic:
        pic = fit(pic, W - 100, H - 54 - BAR - 40); img.paste(pic, ((W - pic.width) // 2, 54 + 20))
    v.scene(); v.hold(img, 2.8 + 0.05 * len(text))

def check_card(v, team, key):
    img = frame_base(team, f'{key} · check'); d = ImageDraw.Draw(img)
    pic = picture(key)
    if pic: pic = fit(pic, 520, 520); img.paste(pic, (W - pic.width - 50, 54 + (H - 54 - pic.height) // 2))
    d.text((60, 110), 'Check before you tick MADE', font=F(44, True), fill=tx.INK)
    for i, c in enumerate(bp.CHECK.get(key, []) + ['Looks like the picture']):
        y = 200 + i * 70; d.rectangle([60, y, 100, y + 40], outline=team['rgb'], width=5)
        d.line([(68, y + 20), (78, y + 32), (96, y + 6)], fill=tx.mix(tx.OLIVE, tx.INK, .2), width=6)
        d.text((125, y - 2), c, font=F(34), fill=tx.INK)
    v.scene(); v.hold(img, 3.5)

# ---------------- house box animation ----------------
def face_img(p, px_per_in):
    dpi = max(8, int(px_per_in * 1.5))
    im = mb.part_image(p, dpi).convert('RGB'); a = np.array(im)
    win = (a[:, :, 0] == 235) & (a[:, :, 1] == 235) & (a[:, :, 2] == 235)   # cut-out windows look dark once built
    a[win] = (28, 30, 48)
    return Image.fromarray(a).convert('RGBA')

def warp(canvas, src, O, U, V, shade=1.0, alpha=1.0):
    det = U[0] * V[1] - U[1] * V[0]
    if abs(det) < 1: return
    i11, i12, i21, i22 = V[1] / det, -V[0] / det, -U[1] / det, U[0] / det; w, h = src.size
    data = (w * i11, w * i12, -w * (i11 * O[0] + i12 * O[1]), h * i21, h * i22, -h * (i21 * O[0] + i22 * O[1]))
    if shade != 1.0:
        src = Image.merge('RGBA', [*Image.eval(src.convert('RGB'), lambda c: min(255, int(c * shade))).split(), src.split()[3]])
    out = src.transform(canvas.size, Image.AFFINE, data, Image.BILINEAR)
    if alpha < 1: out.putalpha(out.split()[3].point(lambda v: int(v * alpha)))
    canvas.alpha_composite(out)

def quad(d, pts, fill): d.polygon([tuple(map(float, q)) for q in pts], fill=fill)

class Box:
    def __init__(self, key):
        g = lambda s: next((p for p in bp.P if p['piece'] == key and p['part'].startswith(s)), None)
        self.front = g('front wall') or g('tower front'); self.side = g('side wall, front') or g('side wall, door') or g('tower side')
        self.back = g('side wall, back') or g('side wall, plain') or self.side
        rk = BOX[key]; self.roof = g(rk) if rk else None
        self.edge_l = g('roof edge, long') or g('parapet, long'); self.edge_s = g('roof edge, short') or g('parapet, short')
        self.Wi, self.Hi, self.Di = self.front['w'], self.front['h'], self.side['w']
        self.eh = self.edge_l['h'] if self.edge_l else 0
        area_w, area_h = W - 120, H - 54 - BAR - 50
        objh = self.Hi + self.eh + self.Di * .35
        self.k = min(area_w / (self.Wi + self.Di * .5 + self.Hi * .7), area_h / objh)
        k = self.k
        self.ox = (W - (self.Wi + self.Di * .5) * k) / 2
        self.oy = 54 + 25 + (area_h - objh * k) / 2 + objh * k
        self.tex = {n: face_img(p, k) for n, p in [('front', self.front), ('side', self.side), ('back', self.back), ('roof', self.roof), ('el', self.edge_l), ('es', self.edge_s)] if p}
    def P(self, x, y, z): return (self.ox + x * self.k + y * self.k * .5, self.oy - z * self.k - y * self.k * .35)
    def draw(self, st):
        Wi, Hi, Di, P = self.Wi, self.Hi, self.Di, self.P
        c = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
        # shadow and plywood base
        sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).polygon([P(-1, -1, 0), P(Wi + 3, -1, 0), P(Wi + 5, Di + 3, 0), P(1, Di + 3, 0)], fill=110)
        c.paste((20, 20, 30, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(12)))
        wood = tx.mix(tx.OCHRE, tx.SAND, .3)
        quad(d, [P(-1, -1, 0), P(Wi + 1, -1, 0), P(Wi + 1, Di + 1, 0), P(-1, Di + 1, 0)], wood)
        quad(d, [P(-1, -1, 0), P(Wi + 1, -1, 0), P(Wi + 1, -1, -.75), P(-1, -1, -.75)], tx.mix(wood, tx.INK, .25))
        quad(d, [P(Wi + 1, -1, 0), P(Wi + 1, Di + 1, 0), P(Wi + 1, Di + 1, -.75), P(Wi + 1, -1, -.75)], tx.mix(wood, tx.INK, .4))
        strip = tx.mix(tx.LIME, tx.SAND, .5); lw = max(3, int(self.k * .75))
        # corner Ls grow up
        if st['corners'] > 0:
            for (x, y) in [(0, Di), (Wi, Di), (0, 0), (Wi, 0)]: d.line([P(x, y, 0), P(x, y, Hi * ease(st['corners']))], fill=strip, width=lw)
        # far side wall (x = 0) swings up from the left
        t = ease(st['walls']) * math.pi / 2
        if st['walls'] > 0:
            cc, ss = math.cos(t), math.sin(t); O = P(-Hi * cc, 0, Hi * ss)
            warp(c, self.tex['back'], O, np.subtract(P(-Hi * cc, Di, Hi * ss), O), np.subtract(P(0, 0, 0), O), .6)
        # back braces and ring
        if st['braces'] > 0:
            a = ease(st['braces']); col = tx.mix(strip, (255, 255, 255), 0) + (int(255 * a),)
            for z0 in (0, Hi - 2): quad(d, [P(0, Di, z0), P(Wi, Di, z0), P(Wi, Di, z0 + 2), P(0, Di, z0 + 2)], col)
            zr = Hi - 1.5; d.line([P(.3, .3, zr), P(Wi - .3, .3, zr), P(Wi - .3, Di - .3, zr), P(.3, Di - .3, zr), P(.3, .3, zr)], fill=col, width=lw)
        if st['walls'] > 0:
            cc, ss = math.cos(t), math.sin(t)
            O = P(Wi + Hi * cc, 0, Hi * ss); warp(c, self.tex['side'], O, np.subtract(P(Wi + Hi * cc, Di, Hi * ss), O), np.subtract(P(Wi, 0, 0), O), .8)
            O = P(0, -Hi * cc, Hi * ss); warp(c, self.tex['front'], O, np.subtract(P(Wi, -Hi * cc, Hi * ss), O), np.subtract(P(0, 0, 0), O), 1.0)
        # roof drops on, then the edges
        if self.roof is not None and st['roof'] > 0:
            r = ease(min(1, st['roof'] / .7)); zr = Hi + (1 - r) * Hi * .35; o = .5
            O = P(-o, Di + o, zr); warp(c, self.tex['roof'], O, np.subtract(P(Wi + o, Di + o, zr), O), np.subtract(P(-o, -o, zr), O), 1.05, alpha=min(1, r * 1.5))
            e = ease((st['roof'] - .7) / .3)
            if e > 0 and self.edge_l:
                eh = self.eh; O = P(Wi + o, -o, Hi + eh)
                warp(c, self.tex['es'], O, np.subtract(P(Wi + o, Di + o, Hi + eh), O), np.subtract(P(Wi + o, -o, Hi), O), .8, alpha=e)
                O = P(-o, -o, Hi + eh); warp(c, self.tex['el'], O, np.subtract(P(Wi + o, -o, Hi + eh), O), np.subtract(P(-o, -o, Hi), O), 1.0, alpha=e)
        return c

STAGES = ['corners', 'walls', 'braces', 'roof']
def stage_of(text):
    t = text.lower()
    if 'corner' in t: return 'corners'
    if 'brace' in t or 'ring' in t: return 'braces'
    if 'roof' in t or 'platform' in t: return 'roof'
    if 'wall' in t or 'sides' in t or 'side' in t: return 'walls'
    return None

def box_steps(v, team, key):
    box = Box(key); steps = bp.STEPS[key]; n = len(steps); st = {s: 0.0 for s in STAGES}
    for i, text in enumerate(steps, 1):
        stg = stage_of(text); base = frame_base(team, f'{key} · {bp.NAMES[key]}', i, text, n)
        v.scene()
        if stg:
            done = STAGES[:STAGES.index(stg)]
            for s in done: st[s] = 1.0
            fr_n = int(2.6 * FPS)
            for f in range(fr_n):
                st[stg] = (f + 1) / fr_n; fr = base.copy().convert('RGBA'); fr.alpha_composite(box.draw(st)); v.frame(fr)
        else:
            for s in STAGES: st[s] = 1.0 if (box.roof is not None or s != 'roof') else 0
            fr = base.copy().convert('RGBA'); fr.alpha_composite(box.draw(st))
            pic = picture(key)
            if pic: pic = fit(pic, 300, 260); fr.paste(pic, (W - pic.width - 30, 70))
            v.frame(fr)
        last = v.last
        v.hold(last, 1.6 + 0.04 * len(text))

def model_steps(v, team, key):
    scenes = vm.MODELS[key](); steps = bp.STEPS[key]; n = len(steps)
    for i, text in enumerate(steps, 1):
        sc = next((s for s in scenes if i in s.steps), scenes[-1]); base = frame_base(team, f'{key} · {bp.NAMES[key]}', i, text, n)
        k = sum(1 for f in sc.faces if any(a[0] == i for a in f['acts']))
        v.scene(); fr_n = int(min(5.5, 2.2 + .12 * k) * FPS) if k else 1
        for f in range(fr_n):
            fr = base.copy().convert('RGBA'); fr.alpha_composite(sc.draw(i, (f + 1) / fr_n)); v.frame(fr)
        v.hold(v.last, 1.6 + 0.04 * len(text))

def team_video(code):
    t = next(x for x in DATA['teams'] if x['code'] == code)
    rgb = tuple(int(c) for c in t['colour'][4:-1].split(','))
    team = dict(name=t['name'], people=t['people'], rgb=rgb)
    os.makedirs(OUT, exist_ok=True); path = os.path.join(OUT, f"{code}-{t['name'].replace(' ', '-')}-steps.mp4")
    v = Video(path); boards = {b['id']: b for b in DATA['boards']}
    title(v, team); rules(v, team)
    for b in t['boards']:
        board_scene(v, team, boards[b['id']], caption=('Your board ' if not b['shared'] else 'Shared board ') + b['id'] + (f": take only parts marked {t['name']}" if b['shared'] else ''), secs=3)
    for pc in t['pieces']:
        key = pc['key']; labels = {p['label'] for p in pc['parts']}
        piece_card(v, team, key, sum(p['qty'] for p in pc['parts']))
        for bid in sorted({b for p in pc['parts'] for b in p['boards']}):
            bd = boards[bid]; mine = sorted(i['label'] for i in bd['items'] if i['label'] in labels)
            if not mine: continue
            board_scene(v, team, bd, hi=set(mine), caption=f'Cut {mine[0]}' + (f' to {mine[-1]}' if len(mine) > 1 else '') + f' from board {bid} (lit up)', secs=3.2)
        if key in BOX: box_steps(v, team, key)
        elif key in vm.MODELS: model_steps(v, team, key)
        else:
            for i, s in enumerate(pc['steps'], 1): step_card(v, team, key, i, len(pc['steps']), s)
        check_card(v, team, key)
    end = frame_base(team, 'Done'); d = ImageDraw.Draw(end)
    d.text((W // 2, 300), 'Well done!', font=F(90, True), fill=team['rgb'], anchor='mm')
    d.text((W // 2, 420), 'Tick MADE on the board sheet. Bring the pieces for PLACED.', font=F(34), fill=tx.INK, anchor='mm')
    v.scene(); v.hold(end, 4); v.close()
    print(f"{os.path.relpath(path, ROOT)}: {v.n / FPS / 60:.1f} min, {os.path.getsize(path) / 1e6:.1f} MB")

if __name__ == '__main__':
    for c in (sys.argv[1:] or [x['code'] for x in DATA['teams']]): team_video(c)
