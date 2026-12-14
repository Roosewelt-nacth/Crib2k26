"""Foam-board kit: nests every part from board_parts.py onto 2 mm PVC foam boards (8 x 4 ft), one set of boards per team,
prints each board FULL SIZE (96 x 48 in) with the face artwork, cut lines and labels, and writes the packs.
Run: python source/make_boards.py
Out: 2026/boards/print/<team>/<team>-board-<n>.pdf (full size, for the print shop)
     2026/boards/foam-board-pack.pdf (everything), <team>-pack.pdf (one per team), print-shop-order.pdf
     2026/boards/foam-board-print-files.zip, boards.json (read by make_site.py), preview/ (small pictures)"""
import os, sys, json, math, html, shutil, zipfile
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_blocks as mb
import board_parts as bp
import board_tex as tx

DPI = int(os.environ.get('BOARD_DPI', 100))
SW, SH = 96.0, 48.0
MX, MTOP, MBOT = 0.4, 2.4, 0.4        # margins: sides, header band, bottom
GAP, TAG = 0.25, 0.5                  # cutting gap between parts, label band above each part
OUT = os.path.join(mb.ROOT, '2026', 'boards'); PRINT = os.path.join(OUT, 'print'); PREV = os.path.join(OUT, 'preview')
for d in (OUT, PRINT, PREV, os.path.join(PREV, 'parts')): os.makedirs(d, exist_ok=True)
TEAM_KEY = {'T5': 'G', 'T2': 'C', 'T1': 'E', 'T4': 'B'}

def people(code): return mb.TEAMS[TEAM_KEY[code]].split(': ', 1)[1].replace(' (with helpers for the craft)', '')

def frac(x):
    """Inches as 19¾."""
    q = round(x * 4) / 4; i = int(q); f = {0: '', .25: '¼', .5: '½', .75: '¾'}[round(q - i, 2)]
    return (f'{i}{f}' if i else (f or '0'))

def ftin(x):
    ft, inch = divmod(round(x * 4) / 4, 12)
    return (f"{int(ft)} ft {frac(inch)} in" if ft and inch else f"{int(ft)} ft" if ft else f"{frac(inch)} in")

# ---------------- one part as a picture ----------------
def shape_mask(p, w, h, k):
    m = Image.new('L', (w, h), 0); d = ImageDraw.Draw(m); sh = p['shape']
    if not sh: d.rectangle([0, 0, w - 1, h - 1], fill=255)
    elif sh[0] == 'poly': d.polygon([(x * k, y * k) for x, y in sh[1]], fill=255)
    elif sh[0] == 'circle': d.ellipse([0, 0, w - 1, h - 1], fill=255)
    elif sh[0] == 'ring':
        d.ellipse([0, 0, w - 1, h - 1], fill=255); r = (p['w'] - sh[1]) / 2 * k; d.ellipse([r, r, w - 1 - r, h - 1 - r], fill=0)
    return m

def dashed_rect(d, x0, y0, x1, y1, col, wd, dash):
    for (a, b) in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))): dashed_line(d, a, b, col, wd, dash)

def dashed_line(d, a, b, col, wd, dash):
    L = math.dist(a, b); n = max(1, int(L / dash))
    for i in range(0, n, 2):
        t0, t1 = i / n, min(1, (i + 1) / n)
        d.line([(a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0), (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)], fill=col, width=wd)

def part_image(p, dpi):
    k = dpi; w, h = max(2, round(p['w'] * k)), max(2, round(p['h'] * k))
    img = tx.render(p, w, h, dpi); d = ImageDraw.Draw(img)
    lw = max(2, dpi // 25); dash = max(4, dpi // 6); blue = (0, 90, 220)
    for mk in p['marks']:
        kind, x = mk[0], (mk[1] if len(mk) > 1 else None)
        if kind == 'diag': d.line([(0, h), (w, 0)], fill=(0, 0, 0), width=lw); continue
        if kind == 'gline':
            ax, step, n = mk[1], mk[2], mk[3]
            for j in range(1, n):
                if ax == 'y': d.line([(0, j * step * k), (w, j * step * k)], fill=(0, 0, 0), width=lw)
                else: d.line([(j * step * k, 0), (j * step * k, h)], fill=(0, 0, 0), width=lw)
            continue
        if kind != 'stairs': _, x, y, mw, mh = mk; X0, Y0, X1, Y1 = x * k, y * k, (x + mw) * k, (y + mh) * k
        if kind == 'door': tx.door(img, X0, Y0, mw * k, mh * k, dpi, p['seed'])
        elif kind == 'win':
            b = max(2, int(.35 * k * min(1, mw / 3)))
            d.rectangle([X0 - b, Y0 - b, X1 + b, Y1 + b], fill=tx.mix(tx.SAND, tx.OCHRE, .4))
            d.rectangle([X0, Y0, X1, Y1], fill=(235, 235, 235)); dashed_rect(d, X0, Y0, X1, Y1, (0, 0, 0), lw, dash)
        elif kind == 'arch':
            r = mw / 2 * k; m2 = Image.new('L', img.size, 0); dm = ImageDraw.Draw(m2)
            dm.rectangle([X0, Y0 + r, X1, Y1], fill=255); dm.pieslice([X0, Y0, X1, Y0 + 2 * r], 180, 360, fill=255)
            img.paste((235, 235, 235), (0, 0), m2); d = ImageDraw.Draw(img)
            dashed_line(d, (X0, Y1), (X0, Y0 + r), (0, 0, 0), lw, dash); dashed_line(d, (X1, Y1), (X1, Y0 + r), (0, 0, 0), lw, dash)
            for i in range(0, 36, 2): d.arc([X0, Y0, X1, Y0 + 2 * r], 180 + i * 5, 185 + i * 5, fill=(0, 0, 0), width=lw)
            d.text((X0 + r * .6, Y0 + r * 1.3), 'CUT OUT', font=tx.font(k * 1.2, True), fill=(120, 120, 120))
        elif kind == 'hole':
            d.ellipse([X0, Y0, X1, Y1], outline=(0, 0, 0), width=max(1, lw // 2)); cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
            d.line([(cx - mw * k, cy), (cx + mw * k, cy)], fill=(0, 0, 0), width=1); d.line([(cx, cy - mh * k), (cx, cy + mh * k)], fill=(0, 0, 0), width=1)
        elif kind == 'pwin':
            d.rectangle([X0, Y0, X1, Y1], fill=tx.GOLD if p['seed'] % 4 == 0 else tx.mix(tx.MID, tx.INK, .3))
        elif kind == 'stairs':   # p['marks'] entry is ('stairs', pts): white out the upper-left piece, draw the stepped cut
            pts = [(a * k, b * k) for a, b in x]; poly = pts + [(0, h), (0, 0), (pts[0][0], 0)]
            d.polygon(poly, fill=(255, 255, 255)); d.line(pts, fill=(0, 0, 0), width=lw)
            d.text((k * 2, k * 2), 'inner side (plain, against the hill)', font=tx.font(k * 1.1), fill=(170, 170, 170))
        elif kind == 'pdoor':
            d.rectangle([X0, Y0, X1, Y1], fill=tx.mix(tx.OCHRE, tx.INK, .45))
    for fx in p['folds']:
        dashed_line(d, (fx * k, 0), (fx * k, h), blue, lw, dash // 2)
    if p['tex'] == 'plain':   # hidden part: say so lightly
        for s in (f"{p['label']}  {p['part']}  {frac(p['w'])} × {frac(p['h'])} in", f"{p['label']}  {frac(p['w'])} × {frac(p['h'])}", p['label']):
            f = tx.font(min(h * .55, k * .4))
            if d.textlength(s, font=f) < w * .94: break
        d.text((w / 2 - d.textlength(s, font=f) / 2, h / 2 - f.size * .6), s, font=f, fill=(90, 90, 90))
    m = shape_mask(p, w, h, k)
    out = Image.new('RGBA', (w, h), (255, 255, 255, 0)); out.paste(img, (0, 0), m)
    # outline (solid = cut), on the mask edge
    od = ImageDraw.Draw(out); sh = p['shape']; blk = (0, 0, 0, 255)
    if not sh: od.rectangle([0, 0, w - 1, h - 1], outline=blk, width=lw)
    elif sh[0] == 'poly': od.line([(x * k, y * k) for x, y in sh[1]] + [(sh[1][0][0] * k, sh[1][0][1] * k)], fill=blk, width=lw, joint='curve')
    elif sh[0] == 'circle': od.ellipse([0, 0, w - 1, h - 1], outline=blk, width=lw)
    elif sh[0] == 'ring':
        od.ellipse([0, 0, w - 1, h - 1], outline=blk, width=lw); r = (p['w'] - sh[1]) / 2 * k
        for i in range(0, 72, 2): od.arc([r, r, w - 1 - r, h - 1 - r], i * 5, i * 5 + 5, fill=blk, width=lw)
    for fx in p['folds']:   # blue ticks just outside the edge so the fold line can be found again
        for yy in (0, h - 1): od.line([(fx * k, yy), (fx * k, yy + (-1 if yy else 1) * k * .25)], fill=(0, 90, 220, 255), width=lw * 2)
    return out

# ---------------- nesting (MaxRects, best short side fit, both ways round) ----------------
class Bin:
    def __init__(s, W, H): s.W, s.H = W, H; s.free = [(0, 0, W, H)]
    def find(s, w, h):
        best = None
        for (x, y, fw, fh) in s.free:
            if w <= fw + 1e-6 and h <= fh + 1e-6:
                sc = (min(fw - w, fh - h), max(fw - w, fh - h))
                if best is None or sc < best[0]: best = (sc, x, y)
        return best
    def place(s, x, y, w, h):
        nf = []
        for (fx, fy, fw, fh) in s.free:
            if x >= fx + fw - 1e-9 or x + w <= fx + 1e-9 or y >= fy + fh - 1e-9 or y + h <= fy + 1e-9: nf.append((fx, fy, fw, fh)); continue
            if x > fx: nf.append((fx, fy, x - fx, fh))
            if x + w < fx + fw: nf.append((x + w, fy, fx + fw - x - w, fh))
            if y > fy: nf.append((fx, fy, fw, y - fy))
            if y + h < fy + fh: nf.append((fx, y + h, fw, fy + fh - y - h))
        nf = list(dict.fromkeys(a for a in nf if a[2] > .5 and a[3] > .5))
        s.free = [a for i, a in enumerate(nf) if not any(j != i and a[0] >= b[0] - 1e-9 and a[1] >= b[1] - 1e-9 and a[0] + a[2] <= b[0] + b[2] + 1e-9 and a[1] + a[3] <= b[1] + b[3] + 1e-9 for j, b in enumerate(nf))]

def tag(p): return 0 if p['tex'] == 'plain' else TAG     # hidden parts carry their label inside

def orients(it):
    p = it['p']; o = [(False, p['w'], p['h'])]
    if abs(p['w'] - p['h']) > .01: o.append((True, p['h'], p['w']))
    # a printed part needs room for its label above it: never stand it on a side narrower than 2 in
    return [x for x in o if tag(p) == 0 or x[1] >= 2 or len(o) == 1]

def UWH(): return SW - 2 * MX, SH - MTOP - MBOT

def _pack(items, W, H, maxbins=None):
    bins = []
    for it in items:
        p = it['p']; t = tag(p); done = False
        for bi, b in enumerate(bins + [None]):
            if b is None:
                if maxbins and len(bins) >= maxbins: return None
                bins.append(Bin(W + GAP, H + GAP)); b = bins[-1]
            best = None
            for rot, w, h in orients(it):
                f = b.find(w + GAP, h + t + GAP)
                if f and (best is None or f[0] < best[0][0]): best = (f, rot, w, h)
            if best:
                (sc, x, y), rot, w, h = best; b.place(x, y, w + GAP, h + t + GAP)
                it.update(board=bi + 1, x=x, y=y, rot=rot, w=w, h=h); done = True
                for (hx, hy, hw, hh) in p.get('holes', []):     # waste inside a cut-out: offer it to smaller parts
                    if rot: hx, hy, hw, hh = hy, p['w'] - hx - hw, hh, hw
                    b.free.append((x + hx, y + t + hy, hw, hh))
                break
        if not done:
            if maxbins: return None
            raise SystemExit('cannot place ' + p['label'])
    return len(bins)

KEYS = (lambda it: -max(it['p']['w'], it['p']['h']), lambda it: -it['p']['w'] * it['p']['h'], lambda it: -min(it['p']['w'], it['p']['h']),
        lambda it: (-it['p']['h'], -it['p']['w']), lambda it: (-it['p']['w'], -it['p']['h']))

def gang(p):
    """Identical thin strips are printed side by side as one panel with shared cut lines (no gap wasted between them)."""
    m = min(p['w'], p['h'])
    if p['qty'] < 2 or m > 3 or p['shape']: return None
    n = p['qty']
    while n * m > 44: n -= 1
    if n < 2: return None
    g = dict(p); g['qty'] = 1; g['gang'] = n; g['orig'] = p
    if p['w'] >= p['h']: g['h'] = round(n * p['h'], 2); g['marks'] = p['marks'] + [('gline', 'y', p['h'], n)]
    else: g['w'] = round(n * p['w'], 2); g['marks'] = p['marks'] + [('gline', 'x', p['w'], n)]
    g['part'] = f"{n} × {p['part']} (one panel: cut into {n} strips along the lines)"
    return g

def expand(parts):
    out = []
    for p in parts:
        q = p['qty']; c = 0
        while q > 0:
            g = gang(dict(p, qty=q))
            if g:
                g['orig'] = p; out.append(dict(p=g, copy=c + 1)); q -= g['gang']; c += g['gang']
            else:
                out.append(dict(p=p, copy=c + 1)); q -= 1; c += 1
    return out

def best_pack(items, W, H, maxbins=None):
    best = None
    for key in KEYS:
        trial = [dict(i) for i in items]; trial.sort(key=key); n = _pack(trial, W, H, maxbins)
        if n is None: continue
        last = sum(i['w'] * i['h'] for i in trial if i['board'] == n)
        if best is None or (n, last) < best[0]: best = ((n, last), trial)
    return best

def plan():
    """Own boards per team (only well-filled ones); every team's leftover parts are pooled on shared boards.
    Tries several fill limits and keeps the plan with the fewest boards."""
    UW, UH = UWH(); per = {}
    for code, *_ in bp.TEAMS:
        per[code] = best_pack(expand([p for p in bp.P if p['team'] == code]), UW, UH)[1]
    best = None
    for thr in (0.7, 0.75, 0.8, 0.85, 0.9, 1.01):
        boards = []; pool = []
        for code, *_ in bp.TEAMS:
            items = per[code]; n = max(i['board'] for i in items)
            for k in range(1, n + 1):
                its = [i for i in items if i['board'] == k]
                if sum(i['w'] * i['h'] for i in its) / (UW * UH) >= thr:
                    boards.append(dict(kind='own', teams=[code], items=[dict(i, x=MX + i['x'], y=MTOP + i['y'], team=code) for i in its]))
                else:
                    pool += [dict(p=i['p'], copy=i['copy'], team=code) for i in its]
        if pool:
            (n, _), its = best_pack(pool, UW, UH)
            for k in range(1, n + 1):
                bi = [dict(i, x=MX + i['x'], y=MTOP + i['y']) for i in its if i['board'] == k]
                boards.append(dict(kind='shared', teams=[c for c, *_ in bp.TEAMS if any(i['team'] == c for i in bi)], items=bi))
        squeeze(boards)
        score = (len(boards), -sum(1 for b in boards if b['kind'] == 'own'))
        if best is None or score < best[0]: best = (score, boards)
    return best[1]

def rebuild(bd):
    UW, UH = UWH(); b = Bin(UW + GAP, UH + GAP)
    for it in bd['items']:
        b.place(it['x'] - MX, it['y'] - MTOP, it['w'] + GAP, it['h'] + tag(it['p']) + GAP)
    for it in bd['items']:
        p = it['p']; t = tag(p)
        for (hx, hy, hw, hh) in p.get('holes', []):
            if it['rot']: hx, hy, hw, hh = hy, p['w'] - hx - hw, hh, hw
            r = (it['x'] - MX + hx, it['y'] - MTOP + t + hy, hw, hh)
            if not any(o is not it and o['x'] - MX < r[0] + r[2] and r[0] < o['x'] - MX + o['w'] and o['y'] - MTOP < r[1] + r[3] and r[1] < o['y'] - MTOP + o['h'] + tag(o['p']) for o in bd['items']):
                b.free.append(r)
    return b

def squeeze(boards):
    """Empty the emptiest board into the free space of the others, while that works."""
    import copy
    while len(boards) > 1:
        UW, UH = UWH()
        fill = lambda bd: sum(i['w'] * i['h'] for i in bd['items'])
        victim = min(boards, key=fill); others = [bd for bd in boards if bd is not victim]
        trial = copy.copy(others); bins = [rebuild(bd) for bd in others]; moved = []
        ok = True
        for it in sorted(victim['items'], key=lambda i: -i['w'] * i['h']):
            placed = False
            for bd, b in zip(others, bins):
                best = None
                for rot, w, h in orients(it):
                    f = b.find(w + GAP, h + tag(it['p']) + GAP)
                    if f and (best is None or f[0] < best[0][0]): best = (f, rot, w, h)
                if best:
                    (sc, x, y), rot, w, h = best; b.place(x, y, w + GAP, h + tag(it['p']) + GAP)
                    moved.append((bd, dict(it, x=MX + x, y=MTOP + y, rot=rot, w=w, h=h))); placed = True; break
            if not placed: ok = False; break
        if not ok: return
        for bd, it in moved: bd['items'].append(it)
        for bd in others:
            bd['teams'] = sorted(set(bd['teams']) | {i['team'] for i in bd['items']}, key=lambda c: [t[0] for t in bp.TEAMS].index(c)) if bd['kind'] == 'shared' else bd['teams']
        boards.remove(victim)

TEAMD = {c: dict(code=c, name=n, blocks=b, colour=col) for c, n, b, col in bp.TEAMS}

# ---------------- board pictures ----------------
def board_image(bd, title, dpi):
    W, H = int(SW * dpi), int(SH * dpi); img = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W - 1, H - 1], outline=(150, 150, 150), width=max(1, dpi // 50))
    col = TEAMD[bd['teams'][0]]['colour'] if bd['kind'] == 'own' else (200, 30, 30)
    d.rectangle([0, 0, int(1.0 * dpi), int((MTOP - .3) * dpi)], fill=col)
    f1, f2 = tx.font(.6 * dpi, True), tx.font(.34 * dpi)
    d.text((1.3 * dpi, .15 * dpi), f'{title} · 2 mm foam board 8 × 4 ft · FULL SIZE: print at 100 %, no scaling', font=f1, fill=(0, 0, 0))
    d.text((1.3 * dpi, .95 * dpi), 'Solid black = cut.  Dashed black = cut out (window, arch, ring centre).  Blue = cut HALFWAY and fold.  Write labels on the back in pencil BEFORE cutting.', font=f2, fill=(40, 40, 40))
    d.text((1.3 * dpi, 1.38 * dpi), 'White parts are hidden inside (label printed on them). Small parts inside an arch or ring: cut them out too, they are not waste.', font=f2, fill=(40, 40, 40))
    x0, y0 = 84 * dpi, 1.2 * dpi
    d.line([(x0, y0), (x0 + 10 * dpi, y0)], fill=(0, 0, 0), width=max(2, dpi // 25))
    for i in range(11): d.line([(x0 + i * dpi, y0 - .2 * dpi * (1.6 if i % 5 == 0 else 1)), (x0 + i * dpi, y0)], fill=(0, 0, 0), width=max(1, dpi // 40))
    d.text((x0, y0 + .1 * dpi), 'Check: this bar = exactly 10 in', font=tx.font(.3 * dpi), fill=(0, 0, 0))
    ft = tx.font(.34 * dpi, True); fs = tx.font(.27 * dpi)
    for it in bd['items']:
        p = it['p']; im = part_image(p, dpi)
        if it['rot']: im = im.rotate(90, expand=True)
        t = tag(p); X, Y = int(it['x'] * dpi), int((it['y'] + t) * dpi)
        img.paste(im, (X, Y), im)
        foreign = bd['kind'] == 'shared' or it['team'] != bd['teams'][0]
        if foreign:   # team colour mark on every part that is not the board team's
            c = TEAMD[it['team']]['colour']; d.rectangle([X, Y, X + int(.35 * dpi), Y + int(.35 * dpi)], fill=c)
        if not t: continue
        lab = (TEAMD[it['team']]['name'] + ' · ' if foreign else '') + p['label'] + (f" ({it['copy']}/{p['orig']['qty']})" if 'orig' in p else '')
        txt = f"{lab}  {p['part']}  ·  {frac(p['w'])} × {frac(p['h'])} in" + ('  · sideways' if it['rot'] else '')
        maxw = it['w'] * dpi
        for s, f in ((txt, fs), (f"{lab}  {frac(p['w'])} × {frac(p['h'])} in", fs), (lab, ft), (p['label'], fs)):
            if d.textlength(s, font=f) <= maxw + GAP * dpi * .6: break
        d.text((X, int((it['y'] + .05) * dpi)), s, font=f, fill=(0, 0, 0))
    return img

# ---------------- run ----------------
def main():
    data = {'dpi': DPI, 'board': '2 mm PVC foam board (Sunboard), 8 × 4 ft', 'teams': []}
    shutil.rmtree(PRINT, ignore_errors=True); os.makedirs(PRINT)
    for f in os.listdir(PREV):
        if f.endswith('.jpg'): os.remove(os.path.join(PREV, f))
    boards = plan(); allfiles = []; UW, UH = UWH()
    own_n = {}; sh_n = 0
    for bd in boards:
        if bd['kind'] == 'own':
            c = bd['teams'][0]; own_n[c] = own_n.get(c, 0) + 1; bd['id'] = f'{c}-{own_n[c]}'
        else:
            sh_n += 1; bd['id'] = f'S{sh_n}'
    for bd in boards:
        if bd['kind'] == 'own':
            c = bd['teams'][0]; t = TEAMD[c]; tot = own_n[c]; n = int(bd['id'].split('-')[1])
            title = f"{t['name'].upper()} · BOARD {n} of {tot}"; sub = c; fn = f"{c}-{t['name'].replace(' ', '-')}-board-{n}.pdf"
        else:
            title = f"SHARED BOARD {bd['id']} · parts for " + ', '.join(TEAMD[c]['name'] for c in bd['teams']); sub = 'shared'; fn = f"shared-board-{bd['id']}.pdf"
        img = board_image(bd, title, DPI); os.makedirs(os.path.join(PRINT, sub), exist_ok=True)
        img.save(os.path.join(PRINT, sub, fn), resolution=DPI, quality=82); allfiles.append(os.path.join(PRINT, sub, fn))
        img.resize((1600, 800), Image.LANCZOS).save(os.path.join(PREV, bd['id'] + '.jpg'), quality=80)
        bd['file'] = f'print/{sub}/{fn}'; bd['preview'] = f"preview/{bd['id']}.jpg"
        bd['used'] = round(100 * sum(i['w'] * i['h'] for i in bd['items']) / (SW * SH))
        print(f"{title}: {len(bd['items'])} parts, {bd['used']}% of the board used")
    for code, name, blocks, colour in bp.TEAMS:
        parts = [p for p in bp.P if p['team'] == code]
        mine = [bd for bd in boards if code in bd['teams']]
        blist = []
        for bd in mine:
            note = '' if bd['kind'] == 'own' else ('Shared with ' + ', '.join(TEAMD[c]['name'] for c in bd['teams'] if c != code) + f': cut this board together; take the parts whose label says {name} (coloured square in your team colour).')
            blist.append(dict(id=bd['id'], shared=bd['kind'] == 'shared', note=note, file=bd['file'], preview=bd['preview'], used=bd['used'],
                              parts=sorted({i['p']['label'] for i in bd['items'] if i['team'] == code})))
        pieces = []
        for key in [k for k in bp.ORDER if bp.PIECE_TEAM[k[0]] == code]:
            pl = []
            for p in [q for q in parts if q['piece'] == key]:
                th = part_image(p, 10 if max(p['w'], p['h']) < 40 else 5).convert('RGB')
                th.thumbnail((160, 110)); tn = f"preview/parts/{p['label']}.jpg"; th.save(os.path.join(OUT, tn), quality=80)
                pl.append(dict(label=p['label'], part=p['part'], w=frac(p['w']), h=frac(p['h']), qty=p['qty'], printed=p['tex'] != 'plain', thumb=tn,
                               boards=sorted({bd['id'] for bd in boards for i in bd['items'] if i['p']['label'] == p['label']})))
            pieces.append(dict(key=key, name=bp.NAMES[key], steps=bp.STEPS[key], check=bp.CHECK[key], parts=pl))
        data['teams'].append(dict(code=code, name=name, people=people(code), blocks=blocks, colour='rgb(%d,%d,%d)' % colour, boards=blist, pieces=pieces,
                                  count=sum(p['qty'] for p in parts), own=sum(1 for b in blist if not b['shared'])))
    data['boards'] = [dict(id=bd['id'], kind=bd['kind'], teams=[TEAMD[c]['name'] for c in bd['teams']], file=bd['file'], preview=bd['preview'], used=bd['used']) for bd in boards]
    data['total'] = len(boards)
    data['area_used'] = round(100 * sum(p['w'] * p['h'] * p['qty'] for p in bp.P) / (len(boards) * SW * SH))
    with open(os.path.join(OUT, 'boards.json'), 'w', encoding='utf8') as f: json.dump(data, f, ensure_ascii=False, indent=1)
    zp = os.path.join(OUT, 'foam-board-print-files.zip')
    with zipfile.ZipFile(zp, 'w', zipfile.ZIP_STORED) as z:
        for fpath in allfiles: z.write(fpath, os.path.relpath(fpath, PRINT))
    packs(data)
    print('boards total', len(boards), 'parts area', data['area_used'], '% of all boards')

# ---------------- packs (A4) ----------------
CSS = '''@page{size:A4;margin:12mm}body{font-family:'Segoe UI',Arial;font-size:11.5pt;color:#1a1a1a;margin:0}
h1{font-size:24pt;margin:0 0 4mm}h2{font-size:17pt;margin:0 0 3mm}h3{font-size:13pt;margin:5mm 0 2mm}.pg{page-break-after:always}
table{border-collapse:collapse;width:100%;margin:2mm 0}td,th{border:1px solid #bbb;padding:1.5mm 2mm;vertical-align:top;text-align:left;font-size:10.5pt}th{background:#eee}
.bar{color:#fff;padding:4mm 6mm;border-radius:3mm;margin-bottom:4mm}.bar h1,.bar h2{margin:0}.muted{color:#555}
img.bd{width:100%;border:1px solid #999;margin:1mm 0}img.th{max-width:34mm;max-height:22mm}ol li,ul li{margin:1mm 0}.pc{page-break-inside:avoid;margin-bottom:5mm}
.big{font-size:14pt}.box{border:2px solid #333;padding:3mm 5mm;border-radius:2mm;margin:3mm 0}.legend span{display:inline-block;margin-right:6mm}'''

def esc(s): return html.escape(str(s))

def rules_page():
    return '''<div class="pg"><h2>How to cut and glue (every team)</h2>
<div class="box legend"><b>Lines on the boards:</b><br><span>━━ solid black = cut the outline</span><span>┅┅ dashed black = cut out (window, arch, ring centre)</span><span style="color:#0050dc">┅┅ blue = cut halfway, then fold</span><br>
White parts are hidden inside the model: nothing is printed on them. Each part has a label above it (like <b>G1-03</b>) and the label band is thrown away after cutting.</div>
<h3>Tools for each team</h3><ul><li>Cutter with snap-off blades + 10 spare blades (change the blade when it starts to drag)</li><li>Steel ruler 1 m (or a straight aluminium strip) and a pencil</li>
<li>Cutting surface: old plywood or a cutting mat. Never cut on the church floor or the deck.</li><li>Hot-glue gun + sticks (most joints), Fevicol SR (rubber glue) for gluing two layers flat</li><li>Masking tape, dressmaker pins, a few heavy books, a hair dryer (only Team 5, for the well)</li></ul>
<h3>Eight rules</h3><ol><li>Check the print first: the 10 in bar at the top of each board must measure exactly 10 in.</li><li>Before cutting, write each part's label on the back in pencil.</li>
<li>Cut windows and arches (dashed) first, then the outline.</li><li>Cut in 3 light passes along the steel ruler. Do not press hard in one go.</li><li>Hold the ruler on the part, so if the blade slips it goes into the waste.</li>
<li>Glue walls at right angles with the L-shaped corner strips inside. Hold with pins or tape until the glue sets.</li><li>Big flat pieces glued in layers: spread Fevicol SR thin on both, wait 10 minutes, press together, put books on top for 1 hour.</li>
<li>Keep finished pieces flat and dry. Do not paint the printed faces; only touch up a white cut edge with a matching paint pen if needed.</li></ol>
<h3>What stays as planned (not foam board)</h3><p>All Stage team and Team 3 work (hatch lids, plaque, mirror, signs, star, bead ring, lights), all figures and angels, the rock hill and the rock ridge and outcrop (paper and plaster), the plywood upper box, the hill base and the house bases (they carry weight), banners, lights, skirting, rope barrier.</p></div>'''

def shop_page(data):
    rows = ''.join(f'<tr><td><b>{b["id"]}</b></td><td>{esc(", ".join(b["teams"]))}</td><td>{esc(os.path.basename(b["file"]))}</td></tr>' for b in data['boards'])
    tot = data['total']
    return f'''<div class="pg"><h1>Print-shop order</h1><p class="big">Please UV-print <b>{tot} boards</b> of <b>2 mm white PVC foam board (Sunboard), 8 × 4 ft</b>, one file per board.</p>
<div class="box"><ul><li>Each file is one full board: page size <b>96 × 48 in</b> (8 × 4 ft). Print at <b>100 %</b>: no scaling, no fit-to-page, no extra margin.</li>
<li>Direct UV print on the face, colour (CMYK). One side only. The back stays blank.</li><li>Do <b>not</b> cut the boards: the teams cut them.</li>
<li>Check one board: the 10 in bar at the top must measure exactly 10 in (25.4 cm).</li><li>Write the file name (team and board number) on the back of each board with a marker.</li>
<li>Files: <b>foam-board-print-files.zip</b> (all {tot}) or one by one from the website (Foam boards page).</li><li>Ready first: Team 5 and Team 2 (houses and guest room).</li></ul></div>
<table><tr><th>Board</th><th>For</th><th>File</th></tr>{rows}<tr><td><b>Total</b></td><td colspan="2"><b>{tot} boards</b></td></tr></table></div>'''

def team_pages(t):
    out = [f'<div class="pg"><div class="bar" style="background:{t["colour"]}"><h1>{esc(t["name"])}: foam-board kit</h1><div>{esc(t["people"])} · blocks {esc(t["blocks"])}</div></div>',
           f'<p class="big">Your parts are on <b>{len(t["boards"])} board{"s" if len(t["boards"]) > 1 else ""}</b> ({t["count"]} parts). Your work: cut along the lines, then glue. No painting, no measuring.</p>']
    for b in t['boards']:
        out.append(f'<h3>Board {b["id"]}{" (shared)" if b["shared"] else ""} · {b["used"]} % of the board used</h3>' + (f'<p>{esc(b["note"])}</p>' if b['note'] else '') + f'<img class="bd" src="{b["preview"]}">')
    out.append('</div>')
    for pc in t['pieces']:
        rows = ''.join(f'<tr><td><img class="th" src="{p["thumb"]}"></td><td><b>{p["label"]}</b></td><td>{esc(p["part"])}</td><td>{p["w"]} × {p["h"]} in</td><td>{p["qty"]}</td><td>{", ".join(map(str, p["boards"]))}</td></tr>' for p in pc['parts'])
        out.append(f'<div class="pc"><h2>{pc["key"]} · {esc(pc["name"])}</h2><table><tr><th></th><th>Label</th><th>Part</th><th>Size</th><th>Make</th><th>Board</th></tr>{rows}</table>'
                   f'<h3>Steps</h3><ol>' + ''.join(f'<li>{esc(s)}</li>' for s in pc['steps']) + '</ol><h3>Check</h3><ul>' + ''.join(f'<li>☐ {esc(s)}</li>' for s in pc['check']) + '</ul></div>')
    out.append('<div class="pg"></div>')
    return ''.join(out)

def write_pdf(name, body):
    hp = os.path.join(OUT, name + '.html')
    with open(hp, 'w', encoding='utf8') as f: f.write(f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{body}</body></html>')
    mb.pdf(hp, os.path.join(OUT, name + '.pdf')); os.remove(hp)

def packs(data):
    tot = data['total']
    rows = ''.join(f'<tr><td><span style="display:inline-block;width:4mm;height:4mm;background:{t["colour"]}"></span> <b>{esc(t["name"])}</b></td><td>{esc(t["people"])}</td><td>{esc(t["blocks"])}</td><td>' +
                   ', '.join(f'{p["key"]} {esc(p["name"])}' for p in t['pieces']) + f'</td><td>' + ', '.join(b['id'] for b in t['boards']) + '</td></tr>' for t in data['teams'])
    cover = f'''<div class="pg"><h1>Foam-board kit · That Night in Bethlehem 2026</h1><p class="big">Every house, wall, stair, shelf and sign is cut from <b>2 mm PVC foam board, 8 × 4 ft</b>, printed full size with its stone, plaster, wood or water look already on it.
Each team gets its own boards: <b>cut and glue only</b>.</p><table><tr><th>Team</th><th>People</th><th>Blocks</th><th>Pieces on foam board</th><th>Boards</th></tr>{rows}<tr><td colspan="4"><b>Total boards to print</b></td><td><b>{tot}</b></td></tr></table>
<div class="box"><b>Nothing wasted:</b> {data['area_used']} % of the board area becomes parts. Hidden backs are left open, thin strips share their cut lines, triangles and stair sides are cut in pairs, and small parts are printed inside the cave arch and the bead ring.
Boards marked S are <b>shared</b>: cut them in one sitting with the teams together; every part's label starts with its team name and has a square in the team colour.</div>
<h3>Order of work</h3><ol><li>Send <b>foam-board-print-files.zip</b> and the print-shop page to the print shop (Team 5 and Team 2 first).</li><li>Give each team its pages from this pack (or its own team PDF).</li>
<li>Teams cut and glue; the board pictures show where each part is.</li><li>Tick MADE on the board sheet, then place the pieces on the stage.</li></ol>
<p class="muted">Same parts and steps on the website, Foam boards page. Board files are made by source/make_boards.py.</p></div>'''
    write_pdf('foam-board-pack', cover + shop_page(data) + rules_page() + ''.join(team_pages(t) for t in data['teams']))
    write_pdf('print-shop-order', shop_page(data))
    for t in data['teams']:
        write_pdf(f'{t["code"]}-{t["name"].replace(" ", "-")}-pack', team_pages(t).replace('<div class="pg"></div>', '') + rules_page())

if __name__ == '__main__':
    main()
