"""TRIAL BOARD T0 (19 Dec 2026): one 2 mm, 8 x 4 ft printed foam board with six COMPLETE pieces from the real kit,
to test print, finish and fit before the rest of the kit is ordered. Same parts, sizes and steps as board_parts.py,
plus the realism layer (realism.py) from the one-board trial house.
Run: python source/make_trial_board.py   (BOARD_DPI env sets the print resolution, default 100)
Out: 2026/trial-board/  T0-trial-board-print.pdf (96 x 48 in, full size), preview, parts list, order sheet."""
import os, sys, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
import make_boards as M
import board_parts as bp
import board_tex as tx
import realism as R

PIECES = ['G4', 'G7', 'G10', 'E2', 'E7', 'E8']
OUT = os.path.join(M.mb.ROOT, '2026', 'trial-board'); os.makedirs(OUT, exist_ok=True)

_render, _part = tx.render, M.part_image
def render(p, w, h, dpi): return R.pre(p, _render(p, w, h, dpi), dpi)
def part_image(p, dpi): return R.post(p, _part(p, dpi), dpi)
tx.render = render; M.part_image = part_image

def board():
    UW, UH = M.UWH()
    ps = [p for p in bp.P if p['piece'] in PIECES]
    (n, _), items = M.best_pack(M.expand(ps), UW, UH, maxbins=1)
    assert n == 1
    return dict(kind='own', teams=['T5'], items=[dict(i, x=M.MX + i['x'], y=M.MTOP + i['y'], team=i['p']['team']) for i in items]), ps

if __name__ == '__main__':
    bd, ps = board()
    img = M.board_image(bd, 'TRIAL BOARD T0 · House 4, well, market stall, sheepfold, tent, trough', M.DPI)
    img.save(os.path.join(OUT, 'T0-trial-board-print.pdf'), resolution=M.DPI, quality=88)
    img.resize((2400, 1200), Image.LANCZOS).save(os.path.join(OUT, 'T0-trial-board-preview.jpg'), quality=86)
    used = round(100 * sum(i['w'] * i['h'] for i in bd['items']) / (M.SW * M.SH))
    rows = [(p['piece'], bp.NAMES[p['piece']], p['label'], p['part'], M.frac(p['w']), M.frac(p['h']), p['qty']) for p in ps]
    with open(os.path.join(OUT, 'parts.tsv'), 'w', encoding='utf8') as f:
        f.write('piece\tname\tlabel\tpart\tw_in\th_in\tqty\n'); f.writelines('\t'.join(map(str, r)) + '\n' for r in rows)
    print('used', used, '%  parts', len(bd['items']))
