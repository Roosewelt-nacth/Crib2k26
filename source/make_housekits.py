"""SUPERSEDED on 14 Dec 2026 by make_boards.py (2 mm printed foam-board kit for every team). Kept for reference only; do not run."""
"""House kits: every house and the guest room are cut from 5 mm PVC foam board (Sunboard) 8 x 4 ft.
Panels are nested on sheets and drawn at FULL SIZE (page = one sheet, 96 x 48 in) so a print shop can print or the crew can lay it out and cut along the lines.
Run: python source/make_housekits.py -> 2026/crews/house-sheets-fullsize.pdf + 2026/crews/house-kits.pdf (cut list, window and door places, steps)."""
import os, sys, math, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_blocks as mb

OUT = os.path.join(mb.ROOT, '2026', 'crews'); os.makedirs(OUT, exist_ok=True)
# name, W across, D along the wall, H high, windows, has door
HOUSES = [('House 1 (G1)', 1.65, 2.0, 3.5, 6, True), ('House 2 (G2)', 1.5, 1.5, 3.0, 5, True), ('House 3 (G3)', 1.4, 1.3, 2.5, 4, True),
          ('House 4 (G4)', 1.2, 1.0, 2.0, 3, True), ('House 5 (G5)', 1.0, 0.7, 1.5, 2, True), ('Guest room (C)', 4.0, 2.0, 1.5, 3, False)]
T = 5 / 304.8   # board thickness in feet

def panels():
    out = []
    for nm, W, D, H, nwin, door in HOUSES:
        tag = nm.split('(')[1][:-1]
        out += [(f'{tag} front', W, H, 'front'), (f'{tag} back', W, H, 'back'), (f'{tag} left', D, H, 'side'), (f'{tag} right', D, H, 'side'), (f'{tag} roof', W + 0.1, D + 0.1, 'roof')]
    return out

def pack():
    SW, SH = 8.0, 3.8; gap = 0.05
    items = sorted([(n, w, h, k) for n, w, h, k in panels()], key=lambda p: (-p[2], -p[1]))
    sheets = []   # each: list of placed (name,x,y,w,h,kind)
    for n, w, h, k in items:
        if h > w and h <= SW and w <= SH: pass
        if w > SW or w > SW: raise SystemExit('too big ' + n)
        # orient so the long side runs along 8 ft
        rot = False
        placed = False
        for s in sheets:
            for row in s['rows']:
                if h <= row['h'] + 1e-9 and row['x'] + w <= SW + 1e-9:
                    s['items'].append((n, row['x'], row['y'], w, h, k, rot)); row['x'] += w + gap; placed = True; break
            if placed: break
            used = s['rows'][-1]['y'] + s['rows'][-1]['h'] + gap if s['rows'] else 0
            if used + h <= SH + 1e-9:
                s['rows'].append({'y': used, 'h': h, 'x': w + gap}); s['items'].append((n, 0, used, w, h, k, rot)); placed = True; break
        if not placed:
            sheets.append({'rows': [{'y': 0, 'h': h, 'x': w + gap}], 'items': [(n, 0, 0, w, h, k, rot)]})
    return sheets

def openings(n):
    """Door and window rectangles (x from left edge, y from bottom, w, h) in feet for a front or side panel, by house tag."""
    return None

def sheet_svg(s, idx, total):
    P = 96  # px per ft at 96 dpi -> page 768 x 384 px = 8 x 4 ft ... use 12 px per inch
    k = 12 * 12   # 144 px per ft is huge; use 96 px/in? keep 1 unit = 1 in at 96 dpi
    ppf = 1152.0   # px per foot at 96 dpi: 12 in x 96
    W, H = 8 * ppf, 4 * ppf
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H:.0f}" viewBox="0 0 {W:.0f} {H:.0f}" font-family="Segoe UI,Arial">', f'<rect width="{W:.0f}" height="{H:.0f}" fill="#fff" stroke="#999" stroke-width="12"/>']
    o.append(f'<text x="40" y="150" font-size="95" fill="#c33" font-weight="700">SHEET {idx} of {total}: 5 mm foam board 8 x 4 ft, FULL SIZE. Solid = cut. Dashed = cut out the opening. Print at 100 percent.</text>')
    for n, x, y, w, h, kind, rot in s['items']:
        X, Y, ww, hh = x * ppf, y * ppf + 220, w * ppf, h * ppf
        o.append(f'<rect x="{X:.1f}" y="{Y:.1f}" width="{ww:.1f}" height="{hh:.1f}" fill="#f6efe0" stroke="#111" stroke-width="12"/>')
        tag = n.split(' ')[0]; part = n.split(' ')[1]
        # door and windows on front/back/side
        hse = next(hh_ for hh_ in HOUSES if hh_[0].endswith(f'({tag})'))
        nm_, Wd, Dd, Hd, nwin, door = hse
        if part in ('front', 'back', 'left', 'right'):
            pw, ph = (Wd, Hd) if part in ('front', 'back') else (Dd, Hd)
            if rot: pass
            wins = []
            if part == 'front':
                if door: wins.append(('door', pw * 0.12, 0.0, min(0.45, pw * 0.3), min(0.9, ph * 0.5)))
                nw = math.ceil(nwin / 2) if nwin > 1 else nwin
                for i in range(nw): wins.append(('window', pw * (0.12 + 0.76 * (i + 0.5) / nw) - 0.15, ph * 0.62, 0.3, 0.4))
            elif part in ('left', 'right') and nwin > 1:
                for i in range(1 if part == 'left' else 0, 1 if part == 'left' else (nwin - math.ceil(nwin / 2) + 0)): wins.append(('window', pw * 0.5 - 0.15, ph * 0.5, 0.3, 0.4))
            for kind2, ox, oy, ow, oh in wins:
                if rot:  # panel drawn turned 90 degrees: x along the 8 ft side
                    rx, ry, rw, rh = oy, ox, oh, ow
                    ry = ph and ry
                    rx_, ry_ = rx * ppf, ry * ppf; rw_, rh_ = rw * ppf, rh * ppf
                    o.append(f'<rect x="{X + rx_:.1f}" y="{Y + ry_:.1f}" width="{rw_:.1f}" height="{rh_:.1f}" fill="none" stroke="#c33" stroke-width="12" stroke-dasharray="60 36"/>')
                else:
                    rx_, ry_ = ox * ppf, (ph - oy - oh) * ppf; rw_, rh_ = ow * ppf, oh * ppf
                    o.append(f'<rect x="{X + rx_:.1f}" y="{Y + ry_:.1f}" width="{rw_:.1f}" height="{rh_:.1f}" fill="none" stroke="#c33" stroke-width="12" stroke-dasharray="60 36"/>')
            if part == 'front': o.append(f'<text x="{X + 8:.1f}" y="{Y + 22:.1f}" font-size="90" fill="#555">top edge</text>' if not rot else '')
        label = f'{n}  {w * 12:.1f} x {h * 12:.1f} in' + (' (turned)' if rot else '')
        o.append(f'<text x="{X + ww / 2:.1f}" y="{Y + hh / 2 + 6:.1f}" font-size="100" font-weight="700" text-anchor="middle" fill="#222">{html.escape(label)}</text>')
    o.append('</svg>')
    return '\n'.join(o)

def main():
    sheets = pack(); n = len(sheets); area = sum(w * h for nm, w, h, k in panels() if k in ('front', 'back', 'side'))
    for i, s in enumerate(sheets, 1):
        pg = (f'<!doctype html><meta charset="utf-8"><style>@page{{size:96in 48in;margin:0}}html,body{{margin:0}}svg{{display:block}}</style>' + sheet_svg(s, i, n))
        hp = os.path.join(OUT, f'_sheet{i}.html'); open(hp, 'w', encoding='utf8').write(pg); mb.pdf(hp, os.path.join(OUT, f'_sheet{i}.pdf')); os.remove(hp)
    try:
        import pypdfium2 as p
        from PIL import Image
        imgs = [p.PdfDocument(os.path.join(OUT, f'_sheet{i}.pdf'))[0].render(scale=0.35).to_pil().convert('RGB') for i in range(1, n + 1)]
        imgs[0].save(os.path.join(OUT, 'house-sheets-preview.pdf'), save_all=True, append_images=imgs[1:])
    except Exception as e: print('preview', e)
    print('sheets', n, 'face area sq ft', round(area, 1))
    return n, area

if __name__ == '__main__':
    main()
