"""Dimensioned top view of the 16 x 8 ft stage (16 Dec 2026): what is foam board (by team) and what is other work.
Every position comes from make_views.E (run check_layout.py after any move). Piece sizes are unchanged from the 9 ft plan.
Out: 2026/layout/layout-16x8.png (drawing) and layout-16x8.pdf (drawing + full schedule).   Run: python source/make_layout8.py"""
import os, sys, json, html, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_views as mv, make_blocks as mb, object_guide as og, make_crews as mcr, piece_text as pt

ROOT = mv.ROOT; OUT = os.path.join(ROOT, '2026', 'layout'); os.makedirs(OUT, exist_ok=True)
FB = json.load(open(os.path.join(ROOT, '2026', 'boards', 'boards.json'), encoding='utf8'))
FOAM = {p['key']: t for t in FB['teams'] for p in t['pieces']}
SW, SL = mv.SW, 16.0

KEY = {'upper layer (second level)': 'A1', 'rock hill': 'B2', 'cave': 'B3', 'Holy Family': 'B6', 'guest room': 'C1', 'sheepfold': 'E2', 'watchtower': 'E3',
       'shepherd': 'E10', 'shepherd lying down': 'E10', 'terrace wall': 'E6', 'sheep': 'E11', 'shepherds tent (goat hair)': 'E7', 'boulder': 'E8b', 'thorn bush': 'E8b',
       'stone water trough': 'E8', 'fig tree': 'E9', 'campfire': 'E5', 'hero angel (pipe cleaner)': 'F2', 'small angel (pipe cleaner)': 'F1', 'street': 'G6',
       'house 1 (front, roof terrace)': 'G1', 'house 2 (outside stair)': 'G2', 'house 3': 'G3', 'house 4': 'G4', 'house 5 (back)': 'G5', 'well': 'G7',
       'census table + soldier': 'G8', 'donkeys': 'G9', 'market stall': 'G10', 'palm tree': 'G11', 'chickens': 'G12', 'far-village rock ridge': 'K1', 'far village': 'K2',
       'Magi shelf + caravan': 'K3', 'path of light': 'H3', 'power boards (hatch A)': 'H1', 'night-sky wash flood (on a stand)': 'H4', 'field flood (on a stand)': 'H4',
       'angel lamp (clip lamp)': 'H4', 'star burst': 'I1', 'olive tree (front left)': 'L1', 'olive tree (front right)': 'L1', 'plaque': 'L2', 'rock outcrop': 'N1',
       'shepherd boy with lamb (sitting)': 'N2', 'sleeping dog': 'N5', 'water jar': 'N5', 'front dry-stone wall': 'N3', 'herbs and reeds': 'N5', 'pond (part of the scene)': 'N4'}
# what each non-foam piece is made of (short)
CAT = {'stage': ('#6f6f78', 'Stage (plywood)', 'Stage team'), 'rock': ('#8a5a2b', 'Hand-made rock (mesh + plaster cloth) / real rocks', ''),
       'have': ('#2f7a2a', 'Already have: place only', ''), 'craft': ('#7a4fb0', 'Hand-made craft (not foam board)', ''),
       'light': ('#c98a00', 'Lights (Team 3)', 'Team 3'), 'print': ('#2b3f8a', 'Printed banner', '')}
NONFOAM = {'A': 'stage', 'B2': 'rock', 'B3': 'rock', 'B1': 'stage', 'B4': 'craft', 'B5': 'craft', 'E8b': 'rock', 'N1': 'rock', 'H': 'light', 'I': 'craft', 'J': 'print', 'M': 'craft'}
def cat(k):
    if k in FOAM: return 'foam'
    if k in pt.AVAIL: return 'have'
    return NONFOAM.get(k, NONFOAM.get(k[0], 'craft'))
def tcol(t): return t['colour']

def fi(ft):  # 1.65 -> 1'8"
    n = int(round(abs(ft) * 12)); f, i = divmod(n, 12)
    return (f"{f}'{i}\"" if f else f'{i}"') if i else f"{f}'0\""

# ---------- geometry ----------
S = 90; OX, OY = 300, 330
def X(x): return OX + x * S
def Y(y): return OY + y * S
def pts(poly): return ' '.join(f'{X(x):.1f},{Y(y):.1f}' for x, y in poly)
def bb(poly): xs = [p[0] for p in poly]; ys = [p[1] for p in poly]; return min(xs), min(ys), max(xs), max(ys)
FONT = "font-family=\"'Segoe UI',Arial,sans-serif\""
def T(x, y, t, size=15, fill='#222', anchor='middle', w='normal', rot=None, halo=False):
    tr = f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot else ''
    st = ' paint-order="stroke" stroke="#fff" stroke-width="4" stroke-linejoin="round"' if halo else ''
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{w}" {FONT}{tr}{st}>{html.escape(t)}</text>'

def dim(x1, y1, x2, y2, text, side=1, col='#b0302c', size=14):
    """A dimension between two stage points (feet), drawn in feet-space already offset; horizontal or vertical."""
    a, b = (X(x1), Y(y1)), (X(x2), Y(y2)); s = f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{col}" stroke-width="1.4"/>'
    hz = abs(y1 - y2) < 1e-6
    for p in (a, b):
        s += (f'<line x1="{p[0]:.1f}" y1="{p[1]-7:.1f}" x2="{p[0]:.1f}" y2="{p[1]+7:.1f}" stroke="{col}" stroke-width="1.6"/>' if hz else
              f'<line x1="{p[0]-7:.1f}" y1="{p[1]:.1f}" x2="{p[0]+7:.1f}" y2="{p[1]:.1f}" stroke="{col}" stroke-width="1.6"/>')
        s += (f'<line x1="{p[0]-4:.1f}" y1="{p[1]+4:.1f}" x2="{p[0]+4:.1f}" y2="{p[1]-4:.1f}" stroke="{col}" stroke-width="2"/>')
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    if hz: s += T(mx, my - 6 if side > 0 else my + 17, text, size, col, w='600', halo=True)
    else: s += T(mx + (8 if side > 0 else -8), my + 5, text, size, col, 'start' if side > 0 else 'end', w='600', halo=True)
    return s
def ext(x1, y1, x2, y2): return f'<line x1="{X(x1):.1f}" y1="{Y(y1):.1f}" x2="{X(x2):.1f}" y2="{Y(y2):.1f}" stroke="#b0302c" stroke-width=".7" stroke-dasharray="3 3"/>'

def drawing():
    E = mv.E; o = []
    defs = '<defs>' + ''.join(f'<pattern id="h-{c}" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="8" height="8" fill="#fbfaf6"/><path d="M0 0V8" stroke="{v[0]}" stroke-width="2.2" stroke-opacity=".55"/></pattern>' for c, v in CAT.items()) + '</defs>'
    # deck, grid, upper layer
    o.append(f'<rect x="{X(0)}" y="{Y(0)}" width="{SW*S}" height="{SL*S}" fill="#efe6cf" stroke="#15151a" stroke-width="3"/>')
    o.append(f'<rect x="{X(0)}" y="{Y(0)}" width="{SW*S}" height="{4.5*S}" fill="#e2d6b8"/>')
    for i in range(1, int(SW)): o.append(f'<line x1="{X(i)}" y1="{Y(0)}" x2="{X(i)}" y2="{Y(SL)}" stroke="#c9bda0" stroke-width=".8"/>')
    for j in range(1, int(SL)): o.append(f'<line x1="{X(0)}" y1="{Y(j)}" x2="{X(SW)}" y2="{Y(j)}" stroke="#c9bda0" stroke-width=".8"/>')
    for i in range(int(SW) + 1): o.append(T(X(i), Y(0) - 120, f"{i}'", 12, '#777'))
    for j in range(int(SL) + 1): o.append(T(X(0) - 150, Y(j) + 4, f"{j}'", 12, '#777', 'end'))
    # walls
    o.append(f'<rect x="{X(0)}" y="{Y(-0.18)}" width="{SW*S}" height="{0.18*S}" fill="#2b3f8a"/><rect x="{X(SW)}" y="{Y(0)}" width="{0.18*S}" height="{SL*S}" fill="#2b3f8a"/>')
    o.append(T(X(SW / 2), Y(-0.18) - 6, 'ALTAR (BACK) WALL · J2 banner 8 × 7 ft', 13, '#2b3f8a', w='700'))
    o.append(T(X(SW) + 30, Y(SL / 2), 'RIGHT WALL · J3 banner 16 × 7 ft', 13, '#2b3f8a', w='700', rot=90))
    o.append(T(X(SW / 2), Y(SL) + 26, 'OPEN FRONT (black skirting) · public side', 13, '#333', w='700'))
    o.append(T(X(0) - 12, Y(10), 'OPEN LEFT SIDE (black skirting)', 13, '#333', w='700', rot=-90))
    o.append(f'<line x1="{X(0)}" y1="{Y(4.5)}" x2="{X(SW)}" y2="{Y(4.5)}" stroke="#4a3a20" stroke-width="3" stroke-dasharray="12 6"/>')
    # elements
    seen = set(); labels = []
    def fill_of(k):
        c = cat(k)
        if c == 'foam': return tcol(FOAM[k]), 1
        return f'url(#h-{c})', 1
    order = [e for e in E if e['b'] not in 'JM' and e['name'] not in ('deck + skirting', 'upper layer (second level)') and e['kind'] not in ('strands', 'spiral', 'star')]
    order.sort(key=lambda e: (e['name'] != 'rock hill', e['name'] != 'path of light', e['z0'] > 3, e['z1']))
    for e in order:
        k = KEY.get(e['name'], '?'); c = cat(k)
        if e['name'] == 'path of light':
            o.append(f'<polygon points="{pts(e["poly"])}" fill="#F2B84B" fill-opacity=".85" stroke="#a87a10" stroke-width="1.2"/>'); continue
        f, _ = fill_of(k); stroke = CAT[c][0] if c != 'foam' else '#15151a'
        op = ' fill-opacity=".88"' if e['name'] == 'guest room' else ''
        dash = ' stroke-dasharray="6 4"' if e.get('hidden') or e['z0'] >= 3.5 else ''
        o.append(f'<polygon points="{pts(e["poly"])}" fill="{f}"{op} stroke="{stroke}" stroke-width="{2.2 if c != "foam" else 1.4}"{dash}/>')
        if e['name'] == 'far village': continue
        x0, y0, x1, y1 = bb(e['poly']); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        if e['name'] in seen: continue
        seen.add(e['name'])
        labels.append((e, k, cx, cy, x1 - x0, y1 - y0))
    # C6 stair on the hill face, C2 posts on the guest-room front corners (not in E: drawn here)
    st = [(2.15, 5.75), (2.75, 5.75), (2.75, 6.85), (2.15, 6.85)]
    o.append(f'<polygon points="{pts(st)}" fill="{tcol(FOAM["C6"])}" stroke="#15151a" stroke-width="1.4"/>'); labels.append((None, 'C6', 2.45, 6.3, .6, 1.1))
    gr = [e for e in E if e['name'] == 'guest room'][0]['poly']
    for p in (gr[0], gr[1]): o.append(f'<rect x="{X(p[0])-5:.1f}" y="{Y(p[1])-5:.1f}" width="10" height="10" fill="{tcol(FOAM["C2"])}" stroke="#111"/>')
    # star and spiral (hang above)
    o.append(f'<circle cx="{X(mv.HANG[0])}" cy="{Y(mv.HANG[1])}" r="{1.0*S}" fill="none" stroke="#7a4fb0" stroke-width="2" stroke-dasharray="8 5"/>')
    o.append(f'<line x1="{X(mv.HANG[0])}" y1="{Y(mv.HANG[1])}" x2="{X(mv.LND[0]):.1f}" y2="{Y(mv.LND[1]):.1f}" stroke="#7a4fb0" stroke-width="2" stroke-dasharray="3 5"/>')
    o.append(T(X(mv.HANG[0]), Y(mv.HANG[1]) + 5, 'I1 star (hangs 10 ft up)', 13, '#7a4fb0', w='700', halo=True))
    o.append(T(X(5.0), Y(3.0), 'I2–I4 spiral, hangs above', 12, '#7a4fb0', halo=True))
    # labels
    for e, k, cx, cy, w, d in labels:
        name = e['name'] if e else 'outside stair'
        many = sum(1 for q in E if e and q['name'] == e['name'])
        big = w * d >= 0.9 or k in ('G5', 'G7', 'G10', 'N3', 'E6', 'L2', 'E7')
        dy = {'B3': 0.55, 'B6': 0.05, 'C1': -0.25, 'B2': -2.4, 'K1': 0, 'G6': 2.6, 'H3': 0}.get(k, 0)
        if k == 'B2': cx, cy = 6.6, 4.1
        if k == 'H3': cx, cy = 2.55, 13.0
        if k == 'G6': cy = 13.4
        lab = {'C1': 'C1–C4 guest room (on hill top)', 'H3': 'H3 path of light'}.get(k, k.replace('E8b', 'E8') + (f' ×{many}' if many > 1 else ''))
        col = '#111'
        o.append(T(X(cx), Y(cy + dy) + (0 if big else 4), lab, 15 if big else 11.5, col, w='800', halo=True))
        if big and k not in ('H3',):
            sz = f'{fi(w)} × {fi(d)}' if k not in ('B2',) else 'rock hill, sculpted'
            o.append(T(X(cx), Y(cy + dy) + 16, sz, 11.5, '#333', halo=True))
    o.append(T(X(1.0), Y(2.7) + 46, 'F1 ×9, F2: angel choir', 11.5, '#111', w='700', halo=True))
    o.append(T(X(4.6), Y(0.75), 'FREE BACK SPACE', 15, '#6b5a32', w='800', halo=True))
    o.append(T(X(4.6), Y(0.75) + 17, '(floods + star only)', 11.5, '#6b5a32', halo=True))
    o.append(T(X(4.0), Y(4.5) - 8, 'STEP: upper layer +1\'6" above (back 4\'6")  ·  E1 foam face on the step', 12.5, '#4a3a20', w='700', halo=True))
    # cave centre cross
    cx, cy = mv.C
    o.append(f'<path d="M{X(cx)-9} {Y(cy)}h18M{X(cx)} {Y(cy)-9}v18" stroke="#fff" stroke-width="2.5"/>')
    # ---------- dimensions ----------
    d = []
    # overall
    d.append(dim(0, -1.75, SW, -1.75, f"{fi(SW)} stage width (back wall)", 1, '#15151a', 16)); d += [ext(0, 0, 0, -1.9), ext(SW, 0, SW, -1.9)]
    d.append(dim(-1.45, 0, -1.45, SL, f"{fi(SL)}", -1, '#15151a', 16)); d += [ext(0, 0, -1.6, 0), ext(0, SL, -1.6, SL)]
    d.append(dim(-0.75, 0, -0.75, 4.5, "4'6\" upper", -1)); d.append(dim(-0.75, 4.5, -0.75, SL, "11'6\" lower deck", -1))
    # back row (top chain)
    for a, b, t in ((0.4, 2.4, 'E2 2\'0"'), (2.5, 3.5, 'E3 1\'0"'), (3.5, SW, f'free {fi(SW-3.5)}')):
        d.append(dim(a, -0.85, b, -0.85, t, 1))
    d += [ext(0.4, 1.75, 0.4, -1.0), ext(2.4, 1.75, 2.4, -1.0), ext(2.5, 0.5, 2.5, -1.0), ext(3.5, 0.5, 3.5, -1.0)]
    # front row (bottom chain) x positions at the front edge
    fr = [(0, 1.6, 'N1'), (1.75, 2.05, 'path'), (2.2, 4.2, 'L2'), (4.3, 4.9, 'N5'), (5.0, 6.25, 'G6'), (6.35, SW, 'G1')]
    for a, b, t in fr:
        d.append(dim(a, SL + 0.55, b, SL + 0.55, f'{t} {fi(b-a)}', -1, size=12)); d += [ext(a, SL, a, SL + 0.7), ext(b, SL, b, SL + 0.7)]
    for i in range(len(fr) - 1):
        g = fr[i + 1][0] - fr[i][1]
    xs = [0] + [v for a, b, _ in fr for v in (a, b)]
    d.append(T(X(SW / 2), Y(SL + 2.0), 'Front edge, left → right: ' + ' · '.join(f'{t} at {fi(a)}–{fi(b)}' for a, b, t in fr), 12, '#b0302c'))
    # right wall chain (y): ridge + houses
    rw = [(5.2, 9.0, 'K1 ridge 3\'10"'), (9.15, 9.85, 'G5 8"'), (9.9, 10.9, 'G4 1\'0"'), (11.0, 12.3, 'G3 1\'4"'), (12.4, 13.9, 'G2 1\'6"'), (14.0, 16.0, 'G1 2\'0"')]
    for a, b, t in rw:
        d.append(dim(SW + 0.75, a, SW + 0.75, b, t, 1, size=12))
    d.append(dim(SW + 2.6, 0, SW + 2.6, 5.2, "5'2\" to ridge", 1, size=12))
    # houses' depth from the wall, street, cave, pond etc. (single dims)
    d.append(dim(0, 11.8, 0.35, 11.8, '4"', 1, size=11)); d.append(dim(0.35, 13.45, 1.95, 13.45, "N4 1'7\"", 1, size=11))
    d.append(dim(0, mv.C[1], mv.C[0], mv.C[1], f"cave centre {fi(mv.C[0])} from left", 1, '#5a2d0c', 12))
    d.append(dim(mv.C[0] + .05, 0, mv.C[0] + .05, mv.C[1], f"{fi(mv.C[1])} from back", 1, '#5a2d0c', 12))
    # public spot V
    vx, vy = X(0) - 3 * S * .32, Y(SL) + 3 * S * .32
    d.append(f'<line x1="{X(0)}" y1="{Y(SL)}" x2="{vx:.0f}" y2="{vy:.0f}" stroke="#2f7a2a" stroke-width="2" stroke-dasharray="6 4"/><circle cx="{vx:.0f}" cy="{vy:.0f}" r="9" fill="#2f7a2a"/>')
    d.append(T(vx - 14, vy + 30, "Public spot V: 3 ft left + 3 ft in front of this corner", 12.5, '#2f7a2a', 'start', '700'))
    return defs + ''.join(o) + ''.join(d)

def legend(x0, y0):
    o = [T(x0, y0, 'WHAT IS WHAT', 20, '#15151a', 'start', '800')]
    y = y0 + 30; o.append(T(x0, y, 'FOAM BOARD (printed, cut + glue)', 14, '#15151a', 'start', '700')); y += 12
    for t in FB['teams']:
        keys = ', '.join(p['key'] for p in t['pieces'])
        o.append(f'<rect x="{x0}" y="{y}" width="30" height="20" fill="{tcol(t)}" stroke="#111"/>'); o.append(T(x0 + 40, y + 15, f"{t['name']}: {keys}", 13, '#222', 'start')); y += 28
    y += 10; o.append(T(x0, y, 'NOT FOAM BOARD: extra work', 14, '#15151a', 'start', '700')); y += 12
    for c, (col, nm, _) in CAT.items():
        o.append(f'<rect x="{x0}" y="{y}" width="30" height="20" fill="url(#h-{c})" stroke="{col}" stroke-width="2.2"/>'); o.append(T(x0 + 40, y + 15, nm, 13, '#222', 'start')); y += 28
    o.append(f'<rect x="{x0}" y="{y}" width="30" height="14" fill="#F2B84B"/>'); o.append(T(x0 + 40, y + 12, 'Path of light (H3, warm strip)', 13, '#222', 'start')); y += 26
    o.append(f'<line x1="{x0}" y1="{y}" x2="{x0+30}" y2="{y}" stroke="#7a4fb0" stroke-width="2" stroke-dasharray="8 5"/>'); o.append(T(x0 + 40, y + 5, 'Dashed = hangs above (star, spiral, Magi shelf)', 13, '#222', 'start')); y += 30
    o.append(T(x0, y, 'Grid = 1 ft. x from the open left edge, y from the back wall.', 12.5, '#555', 'start')); y += 20
    o.append(T(x0, y, 'Piece sizes unchanged; the 1 ft came out of the free back', 12.5, '#555', 'start')); y += 18
    o.append(T(x0, y, 'space and the gaps by the street and houses.', 12.5, '#555', 'start'))
    return ''.join(o), y

def schedule_rows():
    rows = []
    for k in og.O:
        for i, ob in enumerate(og.O[k]):
            key = f'{k}{i+1}'; nm = mcr.clean(ob[0]); box = og.BOX[k][i]
            els = [e for e in mv.E if KEY.get(e['name']) == key or (key == 'E8' and KEY.get(e['name']) == 'E8b')]
            if els:
                xs = [p[0] for e in els for p in e['poly']]; ys = [p[1] for e in els for p in e['poly']]
                where = f"x {fi(min(xs))}–{fi(max(xs))}, y {fi(min(ys))}–{fi(max(ys))}"
            else: where = {'A': 'whole stage', 'C': 'in the guest room on the hill', 'H': 'see lights plan', 'I': 'hangs above the back-right', 'J': 'on the walls', 'M': 'church floor, left of the queue', 'L': 'outside the stage, at V'}.get(k, 'see piece page')
            if key == 'C6': where = "on the hill face, x 2'2\"–2'9\", y 5'9\"–6'10\""
            if key in ('C2', 'C3', 'C4', 'C5', 'C7'): where = 'guest room on the hill top (+3\'4")'
            if key in ('A2', 'E1'): where = "along the step, y 4'6\", full 8'0\""
            if key == 'J2': box = (8.0, 0.02, 7.0)
            if key in ('A2', 'E1'): box = (8.0,) + tuple(box[1:])
            if key == 'A5': box = (8.0, 16.0, 0)
            size = ' × '.join(fi(v) for v in box) if box else '—'
            c = cat(key)
            if c == 'foam':
                t = FOAM[key]; made = f"FOAM BOARD · {t['name']}"; col = tcol(t)
            else:
                col = CAT[c][0]; made = CAT[c][1]
                if key == 'E8': made = 'Trough: FOAM (Team 1); boulders + thorns: real stones, twigs'
                if key == 'B4': made = 'Old wood offcuts'
                if key == 'B1': made = 'Plywood (stage)'
            if key == 'E8': made = 'Trough: FOAM BOARD · Team 1; boulders + thorns: real stones, twigs'
            rows.append((key, nm, size, where, made, col, c))
    return rows

def main():
    W, H = 2350, 2080
    body, _ = legend(1520, 250)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="#fbfaf6"/>'
           + T(40, 60, 'NEW LAYOUT · stage 16 ft × 8 ft · top view with all dimensions', 34, '#15151a', 'start', '800')
           + T(40, 98, 'Solid colour = built from the printed foam boards. Hatched = everything else still to make, buy or place.', 18, '#444', 'start')
           + drawing() + body + '</svg>')
    # count summary
    rows = schedule_rows()
    nf = sum(1 for r in rows if r[6] == 'foam'); counts = {c: sum(1 for r in rows if r[6] == c) for c in CAT}
    summ = [f'{nf} pieces from foam board', f'{len(rows)-nf} pieces are other work:'] + [f'  {counts[c]} · {CAT[c][1]}' for c in CAT]
    y = 860; extra = T(1520, y, 'COUNT', 20, '#15151a', 'start', '800')
    for i, s_ in enumerate(summ): extra += T(1520, y + 30 + i * 22, s_, 14, '#222', 'start', '700' if i < 2 else 'normal')
    todo = [('Team 4', 'B2 hill + B3 cave: frame, mesh, paper, plaster cloth, paint'), ('Team 4', 'B4 manger from old wood'), ('Stage team', 'A1–A5 plywood upper layer, step, hatches, skirting'),
            ('Team 2', 'N1 rock outcrop (real rocks), N5 dog, jar, herbs'), ('Team 3', 'H1–H4 lights, I1–I6 star, beads, spiral'), ('Team 1', 'E4 ground, E5 campfire, E8 boulders + thorns, E9 fig tree'),
            ('Team 5', 'G11 palm, G12 chickens + washing line'), ('Craft', 'F1–F3 angel choir, L1 olives, L2 plaque'), ('Print', 'J2 back banner now 8 × 7 ft (was 9)'),
            ('Have it', 'Figures: B6, B7, E10, E11, G8, G9, K4, N2 (place only)')]
    y2 = y + 30 + len(summ) * 22 + 30; extra += T(1520, y2, 'TO DO BESIDES THE FOAM BOARDS', 20, '#15151a', 'start', '800')
    for i, (who, what) in enumerate(todo):
        extra += T(1520, y2 + 30 + i * 24, f'{who}:', 14, '#b0302c', 'start', '700') + T(1620, y2 + 30 + i * 24, what, 14, '#222', 'start')
    svg = svg.replace('</svg>', extra + '</svg>')
    png = os.path.join(OUT, 'layout-16x8.png'); mv.png(svg, W, H, png)
    # PDF: page 1 drawing, page 2+ schedule
    tr = ''.join(f'<tr class="{c}"><td><b>{k}</b></td><td>{html.escape(n)}</td><td>{s}</td><td>{html.escape(w)}</td><td><span class="sw" style="background:{col}"></span>{html.escape(m)}</td></tr>'
                 for k, n, s, w, m, col, c in rows)
    css = ('@page{size:420mm 297mm;margin:8mm}body{margin:0;font:12.5px/1.35 "Segoe UI",Arial,sans-serif;color:#1d1d22}.pg{page-break-after:always}'
           'img{display:block;margin:0 auto;max-width:100%;max-height:276mm;width:auto;height:auto}h1{font-size:22px;margin:0 0 6px}table{border-collapse:collapse;width:100%}td,th{border:1px solid #d5cfbf;padding:3px 6px;text-align:left;vertical-align:top}'
           'th{background:#efe9da}tr.foam td{background:#eef4ff}.sw{display:inline-block;width:12px;height:12px;margin-right:6px;vertical-align:-1px;border:1px solid #333}')
    page2 = (f'<h1>Every piece on the 16 × 8 ft stage: size, place and what it is made of</h1><p>Sizes are W × D × H (ft and in). x is from the open left edge, y from the back wall. '
             f'Blue rows = foam board ({nf}). White rows = other work ({len(rows)-nf}).</p><table><tr><th>Key</th><th>Piece</th><th>Size</th><th>Where on the stage</th><th>Made of / who</th></tr>{tr}</table>')
    hp = os.path.join(OUT, '_layout.html')
    open(hp, 'w', encoding='utf8').write(f'<!doctype html><meta charset="utf-8"><style>{css}</style><div class="pg"><img src="layout-16x8.png"></div>{page2}')
    mb.pdf(hp, os.path.join(OUT, 'layout-16x8.pdf')); os.remove(hp)
    print(png, nf, len(rows) - nf)

if __name__ == '__main__':
    main()
