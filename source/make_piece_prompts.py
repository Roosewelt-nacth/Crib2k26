"""Image prompt for every piece (76) -> 2026/docs/piece-prompts.md. Save each generated picture as 2026/images/pieces/<KEY>.jpg (KEY like A1, B3, H2);
make_pieces.py then puts it at the top of that piece's page."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_blocks as mb
import object_guide as og
import piece_text as pt
import make_pieces as mp
import make_crews as mcr

ROOT = mb.ROOT
HEAD = ('Create ONE real, clear studio photograph of a single handmade nativity-crib piece, made by volunteers from plywood, thermocol, plaster, cloth, wire, pipe cleaners and paint. '
        'Real physical object, NOT CGI, NOT an illustration. Shown on its own on a plain light-grey table or floor, soft even light, shot from the front-left at a three-quarter angle, slightly above, '
        'so the whole piece is visible. Put a yellow tape measure lying beside it so its size can be seen. No people, no text, no other props, no Christmas tree, no snow. '
        'Colours: limestone cream, sand, ochre, olive green, midnight blue, mist blue, dusk violet, warm white, with gold only for lamp light; no red, bright green or pink. 4:3.')

def key_of(p):
    for i, o in enumerate(og.O[p['block']]):
        if mcr.clean(o[0]) == p['name']: return f"{p['block']}{i+1}", i
    raise SystemExit('no key ' + p['name'])

def size_line(box):
    if not box: return ''
    w, d, h = box
    t = f'Exact size: {mp.ftin(w)} wide'
    if d and d >= 0.05: t += f', {mp.ftin(d)} deep'
    if h: t += f', {mp.ftin(h)} high'
    return t + '.'

def main():
    P = mcr.pieces(); out = ['# Piece image prompts (76): one picture for every piece', '',
        'How to use: (1) copy the prompt of the piece, (2) paste it into your image model, optionally attaching `2026/images/generated/crib-final-3q.jpg` for the look of the materials, (3) save the picture as `2026/images/pieces/<KEY>.jpg` (the KEY is in the heading, for example `B3`), (4) run `python source/make_pieces.py` and the picture appears at the top of that piece\'s page in the pieces PDF.', '',
        'Each prompt already has the shared instructions, the exact size and the look. The sizes come from the drawings; check the generated picture against the size line before using it.', '']
    for c in mcr.CREWS:
        out += [f'## {c} crew', '']
        for p in [q for q in P if q['crew'] == c]:
            key, i = key_of(p); o = og.O[p['block']][i]; box = og.BOX[p['block']][i]
            look = pt.simple(mp.LOOK[key]); mats = pt.simple(o[2])
            big = (box is None) or max(box[0], box[1]) > 6
            head = HEAD.replace('Shown on its own on a plain light-grey table or floor', 'This piece is long or is a set-up, so show it fully laid out on a plain light-grey workshop floor or hung on a plain wall, seen from a few steps back, whole piece visible') if big else HEAD
            prompt = f'{head}\n\nTHE PIECE: {p["name"]} (part of: {mb.B[p["block"]]["name"]}).\nWHAT IT LOOKS LIKE: {look}\n{size_line(box)}\nMATERIALS: {mats}'
            out += [f'### {key} · {c} #{p["no"]} · {p["name"]}', '', '```', prompt, '```', '']
    open(os.path.join(ROOT, '2026', 'docs', 'piece-prompts.md'), 'w', encoding='utf8').write('\n'.join(out))
    print(len(P), 'prompts')

if __name__ == '__main__':
    main()
