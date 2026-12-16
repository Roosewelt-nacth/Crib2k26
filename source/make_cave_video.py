"""Step video for the REAL-ROCK cave and hill (Team 4) and the realistic lighting (Team 3).
Cave and hill: batten frame, chicken mesh, crumpled paper, plaster cloth, paint and dry-brush (no foam board).
Lights: hidden warm sources, one cool moon, shown on the night view from the public spot.
Out: 2026/boards/video/cave-and-lights.mp4      Run: python source/make_cave_video.py"""
import os, sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_videos as mv, video_models as vm, board_tex as tx, piece_text as pt, make_final3d as f3
from make_videos import W, H, FPS, F, fit, wrap, frame_base

T4 = dict(name='Team 4', people=next(t['people'] for t in mv.DATA['teams'] if t['code'] == 'T4'), rgb=(200, 50, 140))
T3 = dict(name='Team 3', people='Austin Joel, Richard, Allwyn', rgb=(210, 170, 0))
PPI = 7

# ---------------- textures for the hill skin ----------------
def skin(kind, w_in, h_in, seed, arch=None, crest=4.0, extra=None):
    w, h = max(4, int(w_in * PPI)), max(4, int(h_in * PPI))
    if kind == 'mesh': im = tx.mesh(w, h, PPI, seed)
    elif kind == 'paper':
        im = tx.crag(w, h, PPI, 2.5, seed, 'plaster').convert('RGBA'); d = ImageDraw.Draw(im, 'RGBA'); r = random.Random(seed)
        for _ in range(int(w * h / 900)):
            x, y = r.uniform(0, w), r.uniform(0, h); d.line([(x, y), (x + r.uniform(8, 25), y + r.uniform(-2, 2))], fill=(90, 90, 95, 90), width=1)
        im = Image.blend(im, Image.new('RGBA', im.size, (200, 198, 190, 255)), .25)
    else: im = tx.crag(w, h, PPI, 4.0 if kind != 'crag:final' else 6.0, seed, kind.split(':')[1]).convert('RGBA')
    if extra: extra(im)
    m = Image.new('L', (w, h), 0); d = ImageDraw.Draw(m); r = random.Random(seed + 7)
    top = [(x, r.uniform(0, crest) * PPI) for x in np.linspace(0, w, max(3, int(w_in / 5)))]
    d.polygon(top + [(w, h), (0, h)], fill=255)
    if arch:
        x0, y0, aw, ah = [v * PPI for v in arch]; rr = aw / 2
        d.rectangle([x0, y0 + rr, x0 + aw, y0 + ah], fill=0); d.pieslice([x0, y0, x0 + aw, y0 + 2 * rr], 180, 360, fill=0)
    a = np.array(im.split()[3]) if im.mode == 'RGBA' else np.full((h, w), 255, 'uint8')
    im.putalpha(Image.fromarray(np.minimum(a, np.array(m))))
    return im

def soot_moss(im):
    """Step 4: smoke-dark above the arch, olive-grey in the cracks at the foot."""
    w, h = im.size; lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.ellipse([w * .2, h * .05, w * .8, h * .45], fill=(30, 22, 15, 120))
    for i in range(18):
        x = random.Random(i).uniform(0, w); d.ellipse([x - 25, h - 40, x + 25, h], fill=(95, 105, 70, 90))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(14)))

# ---------------- hill + cave model ----------------
A, B, C, D, E, Fp = (6, 84), (0, 50), (6, 4.4), (46, -9), (98, -9), (138, 6)
HT = 40; ARCH = (8, 10, 36, 30)   # arch in the cave-front skin (x, y from top, w, h), inches
SEGS = [('lb', A, B, 18, 22, None), ('ls', B, C, 0, HT, None), ('fl', C, D, 0, HT, None), ('cv', D, E, 0, HT, ARCH), ('fr', E, Fp, 0, HT, None)]

def frame_faces(step_in):
    F_ = [vm.flat(vm.solid(vm.DECK), -20, -30, -.05, 185, 140, [(0, 'fade')], bias=-80)]
    F_ += vm.box(tx.mix(vm.GREY, vm.DECK, .3), -4, 54, 0, 145, 40, 18, [(0, 'fade')], bias=-40)
    posts = [(1, 52), (2, 27), (6, 5), (26, -2), (46, -8), (98, -8), (118, -2), (136, 5)]
    for i, (x, y) in enumerate(posts):
        f = vm.box(vm.PLY, x, y, 0, 1.5, 1.5, HT, [(step_in, 'grow')]); [q.__setitem__('seq', i) for q in f]; F_ += f
    F_ += vm.box(vm.PLY, 2, -8, HT - 1.5, 136, 1.5, 1.5, [(step_in, 'grow')], bias=-1)
    F_.append(vm.flat(vm.solid(tx.mix(vm.PLY, tx.INK, .1)), 20, 4, HT, 96, 46, [(step_in, 'drop')], bias=-20))
    return F_

def skin_faces(kind, acts, bias, extra=None, seed0=0):
    out = []
    for i, (nm, P0, P1, z, hh, arch) in enumerate(SEGS):
        L = math.dist(P0, P1); im = skin(kind, L, hh, seed0 + i, arch, extra=extra if nm == 'cv' else None)
        f = vm.seg(im, P0, P1, z, hh, acts, bias=bias); f['seq'] = i; out.append(f)
    return out

def interior(acts):
    """Inside the cave: back wall, floor with soil and straw (seen through the arch)."""
    bw = skin('crag:dark', 44, 30, 41, crest=0)
    floor = Image.new('RGBA', (200, 140), (105, 82, 55, 255)); d = ImageDraw.Draw(floor)
    for i in range(160):
        r = random.Random(i); x, y = r.uniform(0, 200), r.uniform(0, 140); d.line([(x, y), (x + r.uniform(-8, 8), y + r.uniform(-3, 3))], fill=(214, 186, 120, 255), width=2)
    return [vm.seg(bw, (52, 22), (96, 22), 0, 30, acts, bias=-6), vm.flat(floor, 52, -8, .1, 44, 30, acts, bias=-7)]

def scene_hill():
    Fc = frame_faces(1)
    Fc += skin_faces('mesh', [(2, 'slide', (0, -16, 0))], 1, seed0=10)
    Fc += skin_faces('paper', [(3, 'fade')], 1.5, seed0=20)
    Fc += skin_faces('crag:plaster', [(4, 'fade')], 2, seed0=30)
    r = random.Random(2)
    for i in range(14):
        x = r.uniform(4, 134); y = -12 if 40 < x < 100 else (-5 if x < 40 else 3); s = r.uniform(3, 6)
        f = vm.box(tx.mix(vm.GREY, tx.SAND, .3), x, y, 0, s, s * .8, s * .6, [(4, 'drop')], bias=4); [q.__setitem__('seq', i) for q in f]; Fc += f
    return vm.Scene(Fc, [1, 2, 3, 4])

def scene_cave():
    Fc = frame_faces(0)
    Fc += skin_faces('crag:plaster', [(0, 'fade')], 2, seed0=30)
    Fc += interior([(1, 'fade')])
    Fc += skin_faces('crag:dark', [(2, 'fade')], 2.5, seed0=30)
    Fc += skin_faces('crag:final', [(3, 'fade')], 3, seed0=30)
    Fc += skin_faces('crag:final', [(4, 'fade')], 3.5, extra=soot_moss, seed0=30)
    return vm.Scene(Fc, [1, 2, 3, 4])

def scene_manger():
    wd = lambda w, h, s, k=1.0: vm.shaded(tx.render(dict(tex='wood', sc=1, seed=s, marks=[], text=None), int(w * 20), int(h * 20), 20).convert('RGBA'), k)
    L_, D_, Hh = 12, 6, 6; Fm = [vm.flat(vm.solid(vm.DECK), -4, -4, -.05, 20, 14, [(0, 'fade')], bias=-50)]
    for k_, st, b in ((1.0, 1, 0), (.62, 2, .3)):
        acts = [(st, 'rise')] if st == 1 else [(st, 'fade')]
        Fm += [vm.wall(wd(L_, Hh, 3, k_), 0, D_, 1.5, L_, Hh - 1.5, 'x', acts, shade=.7, bias=-3 + b), vm.wall(wd(D_, Hh, 4, k_), 0, 0, 1.5, D_, Hh - 1.5, 'y', acts, shade=.6, bias=b),
               vm.wall(wd(D_, Hh, 5, k_), L_, 0, 1.5, D_, Hh - 1.5, 'y', acts, bias=b), vm.wall(wd(L_, Hh, 6, k_), 0, 0, 1.5, L_, Hh - 1.5, 'x', acts, bias=b + .1)]
    for x in (1, L_ - 2):
        Fm += vm.box(tx.mix(tx.OCHRE, tx.INK, .5), x, .5, 0, 1, D_ - 1, 1.5, [(1, 'grow')], bias=-1)
    Fm.append(vm.flat(vm.solid(vm.STRAW), .3, .3, Hh - .6, L_ - .6, D_ - .6, [(3, 'drop')], bias=2))
    Fm += vm.box(tx.WARM, 4, 1.8, Hh - .5, 4, 2.2, 1.2, [(3, 'drop')], bias=3)
    return vm.Scene(Fm, [1, 2, 3])

# ---------------- cards ----------------
def title(v):
    img = Image.new('RGB', (W, H), tx.MID); d = ImageDraw.Draw(img)
    for i in range(140):
        x, y = (i * 397) % W, (i * 211) % (H - 200); d.ellipse([x, y, x + 2, y + 2], fill=tx.mix(tx.MIST, tx.WARM, (i % 5) / 5))
    d.rectangle([0, H - 230, W, H], fill=tx.INK); d.rectangle([0, H - 230, W, H - 222], fill=tx.GOLD)
    d.text((60, 120), 'The cave and the lights', font=F(80, True), fill=tx.WARM)
    d.text((64, 230), 'Real rock, made by hand. Real-looking light.', font=F(40), fill=tx.MIST)
    d.text((64, H - 190), 'That Night in Bethlehem · Crib 2026', font=F(30, True), fill=tx.GOLD)
    d.text((64, H - 140), 'Team 4: cave, hill, manger      Team 3: lights', font=F(30), fill='white')
    v.scene(); v.hold(img, 4)

def goal(v, which, cap):
    img = frame_base(T4, 'The goal (from the public spot)', None, cap)
    pic = Image.open(os.path.join(f3.OUT, f'final-3d-{which}.jpg')).convert('RGB'); pic = fit(pic, W - 40, H - 54 - mv.BAR - 20)
    img.paste(pic, ((W - pic.width) // 2, 60)); v.scene(); v.hold(img, 5)

def list_card(v, team, head, title_, items, secs=9, cols=2):
    img = frame_base(team, head); d = ImageDraw.Draw(img)
    d.text((60, 80), title_, font=F(42, True), fill=tx.INK)
    per = math.ceil(len(items) / cols); cw = (W - 120) // cols
    for i, it in enumerate(items):
        x = 60 + (i // per) * cw; y = 150 + (i % per) * 62
        d.rectangle([x, y + 6, x + 30, y + 36], outline=team['rgb'], width=4)
        for j, ln in enumerate(wrap(d, it, F(27), cw - 60)[:2]): d.text((x + 46, y + j * 30), ln, font=F(27), fill=tx.INK)
    v.scene(); v.hold(img, secs)

def play(v, team, head, sc, steps):
    n = len(steps)
    for i, text in enumerate(steps, 1):
        base = frame_base(team, head, i, text, n)
        k = sum(1 for f in sc.faces if any(a[0] == i for a in f['acts']))
        v.scene(); fr_n = int(min(5.5, 2.4 + .05 * k) * FPS)
        for f in range(fr_n):
            fr = base.copy().convert('RGBA'); fr.alpha_composite(sc.draw(i, (f + 1) / fr_n)); v.frame(fr)
        v.hold(v.last, 2.0 + 0.045 * len(text))

# ---------------- lights on the night view ----------------
LIGHTS = {
 'cave': [(4.3, 7.9, 2.2)], 'lamp': [(3.7, 8.2, .4)],
 'windows': [(6.35, 15.0, 2.2), (6.35, 15.0, 1.2), (6.5, 13.2, 1.6), (6.6, 11.6, 1.4), (6.8, 10.4, 1.1), (4.7, 6.9, 4.0)],
 'fire': [(1.0, 8.35, .1)], 'path': [(1.9, 15.6, 0), (2.4, 13.6, 0), (3.0, 11.2, 0)],
 'moon': [(-.6, 9.0, 6.0)], 'sky': [(2.2, .95, 1.9), (7.5, 2.15, 1.9)], 'angels': [(1.95, 2.45, 2.2)], 'all': [],
}
H3_KEYS = ['cave', 'lamp', 'windows', 'fire']; H4_KEYS = ['moon', 'sky', 'angels', 'all']

def light_steps(v, keys, steps, head):
    night = Image.open(os.path.join(f3.OUT, 'final-3d-night.jpg')).convert('RGB')
    area_h = H - 54 - mv.BAR - 10; pic = fit(night, W, area_h); s = pic.width / f3.W; ox = (W - pic.width) // 2; oy = 54 + 5
    pr = f3.camera(); n = len(steps)
    for i, (key, text) in enumerate(zip(keys, steps), 1):
        base = frame_base(T3, head, i, text, n); base.paste(pic, (ox, oy))
        pts = [pr(*q) for q in LIGHTS[key]]
        v.scene(); nf = int((3.0 + .05 * len(text)) * FPS)
        for f in range(nf):
            fr = base.copy(); d = ImageDraw.Draw(fr, 'RGBA'); a = .5 + .5 * math.sin(f / FPS * 5)
            for X, Y, _ in pts:
                X, Y = ox + X * s, oy + Y * s; R = 22 + 6 * a
                d.ellipse([X - R, Y - R, X + R, Y + R], outline=tx.mix(tx.GOLD, (255, 255, 255), a) + (255,), width=5)
            v.frame(fr)

def main():
    path = os.path.join(mv.OUT, 'cave-and-lights.mp4'); v = mv.Video(path)
    title(v)
    goal(v, 'day', 'This is what we are making. The cave and hill are real rock, made by hand.')
    list_card(v, T4, 'What you need: cave, hill, manger', 'Get these ready first', [
        'Pine battens 2 × 2 in, about 70 ft, screws', '12 mm plywood: base + top for the guest room', 'Chicken mesh 3 ft wide, 30 ft + binding wire',
        'Pliers and gloves (mesh is sharp)', 'Newspaper: a big pile', 'Old cotton cloth or jute, torn in 4 in strips',
        'Plaster of Paris, 3 bags + a bucket + a mug', 'Real stones, soil and straw', 'Paint: dark brown, sand, cream, olive-grey',
        '2 old brushes, rags, water', 'Wood offcuts + small nails (manger)', 'Old sheet to cover the floor'])
    list_card(v, T4, 'Plaster: how to', 'Plaster cloth in 4 rules', [
        'Mix small: 2 mugs plaster into 1 mug water. Use it in 10 minutes.', 'Dip a cloth strip, squeeze it, lay it on. Overlap half.',
        'Squeeze folds and ledges while wet: real rock is never smooth.', 'Never pour plaster down a drain. Gloves on.'], secs=8, cols=1)
    play(v, T4, 'B2 · Rock hill (real rock)', scene_hill(), pt.S['B2'])
    play(v, T4, 'B3 · Cave (real rock)', scene_cave(), pt.S['B3'])
    play(v, T4, 'B4 · Manger (old wood)', scene_manger(), pt.S['B4'])
    list_card(v, T3, 'Lights: the rules', 'Real-looking light', [
        'You see the light, never the bulb. Hide every source.', 'Warm (2200–2700 K) for lamps, fire, cave, windows.',
        'One cool moon from high left. Nothing else cool.', 'Flicker only in flames. No colour change, no flashing.',
        'The cave is the brightest spot. Dim the rest to half.', 'Mains only by the electrician. Lights are 12 V.'], secs=9, cols=1)
    light_steps(v, H3_KEYS, pt.S['H3'], 'H3 · Warm lights')
    light_steps(v, H4_KEYS, pt.S['H4'], 'H4 · Moon, sky, angels')
    goal(v, 'night', 'At night: the cave glows warm, windows and lamps flicker, the moon is cool and soft.')
    end = frame_base(T4, 'Done'); d = ImageDraw.Draw(end)
    d.text((W // 2, 300), 'Start with the frame!', font=F(80, True), fill=T4['rgb'], anchor='mm')
    d.text((W // 2, 420), 'Tick MADE on the board sheet when each step is done.', font=F(34), fill=tx.INK, anchor='mm')
    v.scene(); v.hold(end, 4); v.close()
    print(f"{os.path.relpath(path, mv.ROOT)}: {v.n / FPS / 60:.1f} min, {os.path.getsize(path) / 1e6:.1f} MB")

if __name__ == '__main__':
    main()
