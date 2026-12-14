"""Every part cut from 2 mm PVC foam board (8 x 4 ft), per team.
Sizes in inches. A part: dict(team, piece, part, w, h, tex, qty, shape, marks, folds, sc).
  tex   : texture printed on the face (see board_tex.py); 'plain' = hidden part, nothing printed
  shape : None (rectangle), ('poly', [(x,y)...]), ('circle',), ('ring', inner_diameter), ('arch', ...)
  marks : list of (kind, x, y, w, h): 'win' = cut out (dashed), 'door' = printed door, 'arch' = cut-out arch,
          'hole' = small hole mark, 'text' handled by tex
  folds : x positions of fold lines (cut halfway on the back, then fold)
  sc    : stone size in inches for the texture (forced perspective: nearer = bigger)
Run make_boards.py to nest and print them.  Used by make_boards.py and make_site.py."""
import math, random

T = 0.08            # board thickness, inches (2 mm)
TEAMS = [  # code, name, blocks, board colour
    ('T5', 'Team 5', 'G', (30, 110, 220)),
    ('T2', 'Team 2', 'C, N', (0, 150, 90)),
    ('T1', 'Team 1', 'E', (200, 90, 30)),
    ('T4', 'Team 4', 'B, K', (200, 50, 140)),
]
PIECE_TEAM = {'G': 'T5', 'C': 'T2', 'N': 'T2', 'E': 'T1', 'B': 'T4', 'K': 'T4'}

P = []          # all parts
NAMES = {}      # piece key -> piece name
STEPS = {}      # piece key -> assembly steps (plain words)
CHECK = {}      # piece key -> check list

def add(piece, part, w, h, tex='plain', qty=1, **kw):
    P.append(dict(team=PIECE_TEAM[piece[0]], piece=piece, part=part, w=round(w, 2), h=round(h, 2), tex=tex, qty=qty,
                  shape=kw.get('shape'), holes=kw.get('holes', []), marks=kw.get('marks', []), folds=kw.get('folds', []), sc=kw.get('sc', 1.5), seed=kw.get('seed', len(P)), text=kw.get('text')))

def rings_and_corners(piece, W, D, H, tag=''):
    """Hidden stiffeners for a 2 mm box: a ring under the roof, a middle ring if taller than 2 ft, and 4 corner angles."""
    n = 2 if H > 24 else 1
    add(piece, f'{tag}stiffener ring, long side (under the roof' + (' and at half height' if n == 2 else '') + ')', W - 2 * T - 0.1, 1, qty=2 * n)
    add(piece, f'{tag}stiffener ring, short side', D - 4 * T - 0.1, 1, qty=2 * n)
    add(piece, f'{tag}corner strip (glue 2 into an L in each inside corner)', 0.75, H - 1.25, qty=8)

def windows(W, H, n, door, s, upper=False):
    """Openings for a wall W x H: windows (cut out) in rows with room for shutters; door printed at the bottom left."""
    out = []; ww, wh = 3.6 * s, 4.8 * s; dw, dh = min(5.4 * s, W * 0.3), min(10.8 * s, H * 0.48)
    if door: out.append(('door', W * 0.12, H - dh, dw, dh))
    cell = ww * 2.0                                   # window + two shutters + gap
    left = n; row = 0
    while left > 0 and row < 3:
        x0 = (W * 0.12 + dw + 1.0) if (row and door) else W * 0.08          # lower rows stay right of the door
        cap = max(1, int((W * 0.92 - x0) / cell)); k = min(cap, left)
        y = H * (0.28 + row * 0.27) - wh / 2
        span = W * 0.92 - x0
        for i in range(k):
            cx = x0 + span * (i + 0.5) / k; out.append(('win', cx - ww / 2, y, ww, wh))
        left -= k; row += 1
    return out

# ---------------- TEAM 5 · G houses, street, well, stall ----------------
HOUSES = [('G1', 'House 1', 19.75, 24.0, 42.0, 6, 1.6, 1.0), ('G2', 'House 2 (outside stair)', 18.0, 18.0, 36.0, 5, 1.4, 0.9),
          ('G3', 'House 3', 16.75, 15.5, 30.0, 4, 1.2, 0.8), ('G4', 'House 4', 14.5, 12.0, 24.0, 3, 1.0, 0.7), ('G5', 'House 5', 12.0, 8.5, 18.0, 2, 0.8, 0.6)]
for key, nm, W, D, H, nwin, sc, s in HOUSES:
    NAMES[key] = nm
    nf = math.ceil(nwin / 2); ns = nwin - nf
    add(key, 'front wall (faces the street)', W, H, 'house', sc=sc, marks=windows(W, H, nf, True, s))
    add(key, 'side wall toward the visitors', D - 2 * T, H, 'house', sc=sc, marks=windows(D - 2 * T, H, ns, False, s) + ([('door', (D - 2 * T) * 0.55, H * 0.5 - 7.2 * s, 4.2 * s, 7.2 * s)] if key == 'G2' else []))
    add(key, 'side wall toward the back', D - 2 * T, H, 'house', sc=sc)
    add(key, 'back brace (top and bottom; the back stays open against the wall)', W, 2, qty=2)
    add(key, 'flat roof', W + 1, D + 1, 'roof', sc=sc)
    add(key, 'roof edge, long', W + 1, 1.5, 'house', qty=2, sc=sc)
    add(key, 'roof edge, short', D + 1 - 2 * T, 1.5, 'house', qty=2, sc=sc)
    rings_and_corners(key, W, D, H)
    STEPS[key] = [f'Find the parts marked {key} on your boards. Before cutting, write each label on the BACK in pencil.',
                  'Cut every window marked with a dashed line first (light lamps shine through them). Then cut the outline: 3 light passes with a sharp blade along a steel ruler.',
                  'Glue the corner strips into L shapes (2 strips each). Glue the two side walls to the front wall, with an L in each corner. The back stays open (it stands against the wall): glue the 2 back braces across the back, one at the top and one at the bottom.',
                  'Glue the stiffener ring inside, 1 in below the top edge' + (' and one more at half height.' if H > 24 else '.'),
                  'Glue the roof on top (it overhangs ½ in all round), then the four roof edges standing up on the roof.',
                  'Stand the house on its plywood base and fix it with 4 small screws through the corner strips, or glue.']
    CHECK[key] = [f'Height {H/12:.1f} ft, walls straight and square', 'All windows open (light passes through)', 'Roof flat, edges glued, no gaps at the corners']
STEPS['G2'] = STEPS['G2'][:5] + ['Build the outside stair: cut the stair rectangle in two along the stepped line (printed side faces out, plain side against the house), glue the 6 steps and 6 risers between them, then glue the stair against the side wall up to the upper door.', STEPS['G2'][5]]
def stairline(N, r, h):
    W = (N + 1) * r; pts = [(W, 0)]
    for j in range(N): pts += [(W - r * (j + 1), h * j), (W - r * (j + 1), h * (j + 1))]
    return pts
add('G2', 'outside stair sides: printed outer + plain inner (cut apart along the steps)', 21, 18, 'stone', sc=1.1,
    marks=[('stairs', stairline(6, 3, 3))])
add('G2', 'outside stair step', 5, 3.2, 'stone', qty=6, sc=1.1)
add('G2', 'outside stair riser', 5, 3, 'stone', qty=6, sc=1.1)

NAMES['G6'] = 'Cobbled street'
add('G6', 'street (one piece, wide end at the front)', 15, 81.5, 'cobble', sc=1.5,
    shape=('poly', [(0, 81.5), (15, 81.5), (15 - (15 - 6.6) / 2, 0), ((15 - 6.6) / 2, 0)]))
STEPS['G6'] = ['Cut the street along its outline (it is narrow at one end).', 'Lay it flat on the deck between the houses: WIDE end at the front (y 16), narrow end at the back.', 'Fix it with double-sided tape. The cobbles already get smaller toward the back, so the street looks long.']
CHECK['G6'] = ['Wide end 15 in at the front, narrow end 6½ in at the back', 'Lies flat, no lifted corners']

NAMES['G7'] = 'Well'
add('G7', 'well wall (roll into a ring)', math.pi * 10.75 + 1, 7.25, 'stone', sc=0.9)
add('G7', 'water inside the well', 10.5, 10.5, 'water', shape=('circle',))
add('G7', 'well post (glue 2 into an L, make 2 posts)', 0.75, 13, 'wood', qty=4)
add('G7', 'cross beam', 0.75, 12.5, 'wood', qty=2)
STEPS['G7'] = ['Warm the well wall with a hair dryer and roll it slowly round a bucket about 10½ in wide. Glue the 1 in overlap.',
               'Glue the round water piece inside, 1 in below the top.', 'Glue 2 post strips into an L to make each post; glue the posts outside the ring, opposite each other.',
               'Glue the 2 beam strips together and glue them across the post tops.']
CHECK['G7'] = ['Ring round, about 10¾ in across', 'Posts upright, beam level']

NAMES['G10'] = 'Market stall'
add('G10', 'counter front', 7.75, 5, 'wood', sc=1.0)
add('G10', 'counter side', 4, 5, 'wood', qty=2, sc=1.0)
add('G10', 'counter top', 7.75, 4.2, 'wood', sc=1.0)
add('G10', 'back post (glue 2 into an L, make 2 posts)', 0.75, 13, 'wood', qty=4)
add('G10', 'awning', 9, 6, 'awning')
STEPS['G10'] = ['Glue the counter: front, 2 sides, then the top.', 'Make 2 posts (2 strips glued into an L). Glue them to the back corners of the counter.', 'Glue the awning on the post tops, sloping down to the front.']
CHECK['G10'] = ['Stands without wobbling', 'About 1 ft 6 in tall with the awning']

# ---------------- TEAM 2 · C guest room, N wall and pond ----------------
NAMES.update({'C1': 'Floor tray', 'C2': 'Two posts', 'C3': 'Back wall and side walls', 'C4': 'Roof with a low edge', 'C6': 'Outside stair'})
add('C1', 'tray floor (glue on the plywood base)', 47.8, 23.8, 'floor', sc=2.5)
add('C1', 'tray rim, long', 48, 1.25, 'house', qty=2, sc=2.5)
add('C1', 'tray rim, short', 23.84, 1.25, 'house', qty=2, sc=2.5)
STEPS['C1'] = ['Glue the tray floor onto the plywood base (Fevicol SR, press flat with books for 1 hour).', 'Glue the 4 rim strips standing up round the edge.']
CHECK['C1'] = ['Floor flat, no bubbles', 'Rim 1¼ in high all round']
add('C2', 'post face, wide (2 per post)', 1.66, 39.5, 'wood', qty=4, sc=1.5)
add('C2', 'post face, narrow (2 per post)', 1.5, 39.5, 'wood', qty=4, sc=1.5)
STEPS['C2'] = ['Each post has a wooden core: a 1½ × 1½ in batten 3 ft 3½ in long (reuse scrap wood). The core carries the weight.', 'Glue 2 narrow and 2 wide faces round each batten.']
CHECK['C2'] = ['Both posts 3 ft 3½ in, upright', 'Faces glued flat, no gaps']
room_marks = [('win', 48 * f - 2.25, 4.5, 4.5, 6) for f in (0.25, 0.5, 0.75)]
add('C3', 'front wall with 3 windows (faces the visitors)', 48, 18, 'house', sc=2.5, marks=room_marks)
add('C3', 'back wall (hidden)', 48, 18)
add('C3', 'side wall with the door (stair side)', 23.84, 18, 'house', sc=2.5, marks=[('door', 9, 5, 6, 13)])
add('C3', 'side wall, plain', 23.84, 18, 'house', sc=2.5)
rings_and_corners('C3', 48, 24, 18)
STEPS['C3'] = ['Cut the 3 windows first (dashed), then the outlines.', 'Glue corner strips into L shapes. Glue front, back and both side walls into a box on the floor tray (sides between front and back).', 'Glue the stiffener ring 1 in below the top edge.', 'Wall texture is already printed: no painting needed (piece C5 is done by the print).']
CHECK['C3'] = ['Box 4 ft × 2 ft, 1 ft 6 in high, square', 'Windows open', 'Whole room under 12 kg']
add('C4', 'roof, top layer', 49, 25, 'roof', sc=2.5)
add('C4', 'roof rib (glue under the roof)', 23.6, 1.5, qty=5)
add('C4', 'low edge, long', 49, 3, 'house', qty=2, sc=2.5)
add('C4', 'low edge, short', 25 - 2 * T, 3, 'house', qty=2, sc=2.5)
STEPS['C4'] = ['Glue the 5 ribs underneath, front to back, about 8 in apart (they keep the roof flat).', 'Glue the 4 low-edge strips standing up round the roof.', 'Glue the roof on the walls. Top of the roof is 4 ft 9½ in above the deck.']
CHECK['C4'] = ['Roof does not sag', 'Low edge 3 in all round']
steps11 = [(48 - 4.36 * (i + 1), 3.59 * i) for i in range(11)]
prof = [(0, 39.5), (48, 39.5), (48, 0)]
for i in range(11): prof += [(48 - 4.36 * (i + 1), 3.59 * i), (48 - 4.36 * (i + 1), 3.59 * (i + 1))]
R6 = 4.36
edge = [(48 - R6 * (i + 1), 3.59 * i) for i in range(11)]
line = [(48, 0)]
for i in range(11): line += [(48 - R6 * (i + 1) + R6, 3.59 * i), (48 - R6 * (i + 1) + R6, 3.59 * (i + 1))]
# rectangle 52.36 x 39.5: printed outer side (lower right, high end on the right) and the plain inner side (upper left), cut apart along the steps
A = [(R6, 39.5), (48 + R6, 39.5)] + [(x + R6 - R6 + R6, y) for x, y in []]
add('C6', 'stair sides: printed outer side + plain inner side (cut apart along the steps)', 48 + R6, 39.5, 'stone', sc=2.2,
    marks=[('stairs', [(x + R6, y) for x, y in prof[2:]] + [(R6, 39.5)])])
add('C6', 'cross brace inside the stair', 11.84, 3, qty=4)
add('C6', 'step', 11.84, 4.6, 'stone', qty=11, sc=2.2)
add('C6', 'riser', 11.84, 3.6, 'stone', qty=11, sc=2.2)
STEPS['C6'] = ['Cut the big rectangle, then cut it in two along the stepped line: you get 2 stair sides. The printed one faces the visitors, the white one goes against the hill.', 'Stand the 2 sides 12 in apart and glue the 4 cross braces between them.', 'Glue the 11 risers (upright) and 11 steps (flat) from the bottom up.', 'Place the stair against the hill and house, top step at the guest room door.']
CHECK['C6'] = ['1 ft wide, 4 ft long, 3 ft 3½ in high', 'Every step level']
NAMES['N3'] = 'Front stacked-stone wall'
add('N3', 'wall front', 22.25, 7.25, 'stone', sc=2.6)
add('N3', 'wall back', 22.25, 7.25, 'stone', sc=2.6)
add('N3', 'wall top', 22.25, 3.5, 'stone', sc=2.6)
add('N3', 'wall end', 3.34, 7.25, 'stone', qty=2, sc=2.6)
STEPS['N3'] = ['Glue front, back and the 2 ends into a long box.', 'Stuff crumpled newspaper inside for strength.', 'Glue the top on. Place it at the front-left.']
CHECK['N3'] = ['22¼ × 3½ in, 7¼ in high', 'No gaps at the corners']
NAMES['N4'] = 'Pond'
add('N4', 'pond water (lies on the deck, under the clear sheet)', 19.25, 36, 'water')
add('N4', 'pond rim, long', 36, 1.5, 'stone', qty=2, sc=1.6)
add('N4', 'pond rim, short', 19.25 - 2 * T, 1.5, 'stone', qty=2, sc=1.6)
STEPS['N4'] = ['Lay the printed water flat at x 0.35–1.95 ft, y 10.3–13.3 ft (long side front to back). Tape it down.', 'Lay the clear sheet on top.', 'Glue the 4 rim strips standing up round the edge, holding the clear sheet.', 'Hide the rim with small stones and reeds (N5).']
CHECK['N4'] = ['1 ft 7¼ in × 3 ft, flat', 'No real water anywhere']

# ---------------- TEAM 1 · E field ----------------
NAMES.update({'E1': 'Stacked-stone step wall', 'E2': 'Sheepfold', 'E3': 'Watchtower', 'E6': 'Terrace wall', 'E8': 'Trough'})
add('E1', 'step-wall face (3 side by side = 9 ft)', 36, 18, 'stone', qty=3, sc=3.0)
add('E1', 'left end face of the upper level (2 side by side = 4 ft 6 in)', 27, 18, 'stone', qty=2, sc=3.0)
STEPS['E1'] = ['Cut the 5 panels.', 'Stick the 3 face panels side by side on the front of the upper level (the step), 9 ft in all. Use double-sided foam tape or Fevicol SR on the plywood.', 'Stick the 2 end panels side by side on the open left end of the upper level.', 'Rub dust or a little sand into the joints so they do not show.']
CHECK['E1'] = ['Covers the whole 9 ft × 1 ft 6 in step', 'Joints lined up, no bubbles']
fold_out = [('back', 24), ('side', 15.5), ('side', 15.5), ('front half', 10), ('front half', 10)]
for nm, L in [('back', 24), ('side', 15.5), ('front piece (gate gap 4 in between)', 10)]:
    q = 1 if nm == 'back' else 2
    add('E2', f'outer {nm}', L, 3, 'stone', qty=q, sc=0.9)
    add('E2', f'inner {nm}', L - 2, 3, 'stone', qty=q, sc=0.9)
    add('E2', f'top of the {nm}', L, 1, 'stone', qty=q, sc=0.9)
add('E2', 'gate end', 1, 3, 'stone', qty=2, sc=0.9)
STEPS['E2'] = ['Each wall is a thin box: outer strip, inner strip 1 in inside it, top strip on both.', 'Glue the back, the 2 sides and the 2 front pieces into a U, leaving a 4 in gate in the front.', 'Close the 2 gate ends. Set it on the upper level.']
CHECK['E2'] = ['2 ft × 1 ft 3½ in, walls 3 in high', 'Gate gap 4 in']
add('E3', 'tower front with door and slit window', 12, 18, 'stone', sc=1.0, marks=[('door', 4.5, 12, 3, 6), ('win', 5.5, 4, 1, 3)])
add('E3', 'tower side', 11.84, 18, 'stone', qty=2, sc=1.0, marks=[('win', 5.4, 4, 1, 3)])
add('E3', 'tower back brace (top and bottom; back is open against the wall)', 12, 2, qty=2)
add('E3', 'top platform', 13, 13, 'roof', sc=1.0)
add('E3', 'parapet, long', 13, 2, 'stone', qty=2, sc=1.0)
add('E3', 'parapet, short', 12.84, 2, 'stone', qty=2, sc=1.0)
rings_and_corners('E3', 12, 12, 18)
STEPS['E3'] = ['Cut the slit windows (dashed) first.', 'Glue the front and 2 side walls with L corner strips inside; the back is open against the wall: glue the 2 back braces across it.', 'Glue the ring inside, 1 in below the top, then the platform on top and the 4 parapet strips round it.']
CHECK['E3'] = ['1 × 1 ft, 1 ft 6 in high, upright', 'Slits open']
add('E6', 'terrace front', 18.5, 6, 'stone', sc=1.4)
add('E6', 'terrace back', 18.5, 6, 'stone', sc=1.4)
add('E6', 'terrace top', 18.5, 3, 'stone', sc=1.4)
add('E6', 'terrace end', 2.84, 6, 'stone', qty=2, sc=1.4)
STEPS['E6'] = ['Glue front, back and ends into a box, stuff with newspaper, glue the top on.']
CHECK['E6'] = ['18½ × 3 in, 6 in high']
add('E8', 'trough long side', 6, 2, 'stone', qty=2, sc=0.6)
add('E8', 'trough end', 2.34, 2, 'stone', qty=2, sc=0.6)
add('E8', 'trough bottom', 6, 2.5)
STEPS['E8'] = ['Glue the 2 sides and 2 ends on the bottom. Put a little straw inside.']
CHECK['E8'] = ['6 × 2½ in, 2 in high']

# ---------------- TEAM 4 · B cave (only some parts), K far village and shelf ----------------
NAMES.update({'B3': 'Cave', 'B4': 'Manger', 'K2': 'Far village ×20 houses', 'K3': 'Magi shelf'})
add('B3', 'cave front face with the arch (small parts are printed inside the arch: cut them out too)', 52, 40, 'rock', sc=3.0, marks=[('arch', 8, 10, 36, 30)],
    holes=[(8.4, 28.0, 35.2, 11.6), (11.5, 18.0, 29.0, 21.6)])
add('B3', 'face back layer: left and right leg (glue behind the face)', 8, 40, qty=2)
add('B3', 'face back layer: top piece over the arch', 36, 10)
add('B3', 'cave inside back wall', 46, 30, 'rockdark', sc=3.0)
add('B3', 'cave inside side wall', 29, 30, 'rockdark', qty=2, sc=3.0)
add('B3', 'cave floor (earth and straw)', 46, 29, 'floor', sc=3.0)
STEPS['B3'] = ['The rock hill and its wooden frame stay as planned: they carry the weight. The board only gives the cave its faces.',
               'Cut the arch out of the face (dashed). Glue the 2 legs and the top piece behind it, round the arch, to make it stiff.',
               'Lay the floor on the deck. Glue the back wall and the 2 side walls standing on it.',
               'No board ceiling: visitors look down into the cave, so paint the underside of the hill frame dark brown.',
               'Fix the front face to the hill frame, arch over the cave mouth. Blend the edges into the hill with plaster cloth.']
CHECK['B3'] = ['Arch 3 ft wide, 2 ft 6 in high', 'Front face upright and turned toward the public spot', 'Hill frame underside painted dark']
add('B4', 'manger side', 12, 6, 'limestone', qty=2, sc=1.2)
add('B4', 'manger end', 5.84, 6, 'limestone', qty=2, sc=1.2)
add('B4', 'manger bottom (hidden)', 11.84, 5.84)
STEPS['B4'] = ['A stone feeding trough. Glue the 2 sides and 2 ends round the bottom.', 'Fill with straw; lay baby Jesus on top.']
CHECK['B4'] = ['1 ft × 6 in, 6 in high, stands level']
rnd = random.Random(7)
for i in range(20):
    W = round(rnd.uniform(2.0, 3.5) * 4) / 4; D = round(rnd.uniform(2.0, 3.0) * 4) / 4; H = round(rnd.uniform(2.5, 4.75) * 4) / 4
    L = 2 * (W + D) + 0.4
    mk = [('pwin', W * 0.3, H * 0.3, 0.45, 0.6), ('pwin', W + D * 0.4, H * 0.3, 0.45, 0.6), ('pdoor', W * 0.6, H - 1.0, 0.55, 1.0)]
    add('K2', f'house {i+1}: walls in one strip (fold on the 4 lines)', L, H, 'farhouse', sc=0.35, folds=[W, W + D, 2 * W + D, 2 * W + 2 * D], marks=mk, seed=100 + i)
    add('K2', f'house {i+1}: roof', W + 0.2, D + 0.2, 'farroof', sc=0.35, seed=200 + i)
STEPS['K2'] = ['Each house is one strip plus a roof.', 'Cut HALFWAY through along each blue line (one light pass on the printed side).', 'Fold the strip into a box so the cuts open on the outside corners and the print stays outside. Glue the ½ in end flap inside.', 'Glue the roof on. Group the 20 houses on the ridge, biggest at the front.']
CHECK['K2'] = ['20 houses, 2½–4¾ in high', 'Folds clean, print outside']
add('K3', 'shelf, top layer', 36, 3.5, 'rock', sc=0.8)
add('K3', 'shelf, lower layers (glue under the top)', 36, 3.5, qty=2)
add('K3', 'shelf front lip', 36, 1, 'rock', sc=0.8)
add('K3', 'brackets: 2 triangles in a square, cut on the diagonal (glue 2 together, make 3)', 3, 3, qty=3, marks=[('diag',)])
STEPS['K3'] = ['Glue the 3 shelf layers together, press flat for 1 hour.', 'Glue the lip along the front edge.', 'Make 3 brackets (2 triangles glued together). Fix the shelf to the right wall with 2 small L-brackets and screws, the triangles underneath.', 'Only the light Magi caravan goes on it.']
CHECK['K3'] = ['3 ft long, level', 'Firm when pressed lightly']

ORDER = ['G1', 'G2', 'G3', 'G4', 'G5', 'G6', 'G7', 'G10', 'C1', 'C2', 'C3', 'C4', 'C6', 'N3', 'N4', 'E1', 'E2', 'E3', 'E6', 'E8',
         'B3', 'B4', 'K2', 'K3']

def label_parts():
    n = {}
    for p in P:
        n[p['piece']] = n.get(p['piece'], 0) + 1
        p['label'] = f"{p['piece']}-{n[p['piece']]:02d}"
label_parts()

# ---------------- SHORT VERSION (14 Dec, user: few words, clear steps) ----------------
import re as _re
_SHORT = [('stiffener ring, long side', 'ring, long'), ('stiffener ring, short side', 'ring, short'), ('stair sides: printed outer side + plain inner side', 'stair sides'),
          ('outside stair sides: printed outer + plain inner', 'stair sides'), ('cave front face with the arch', 'cave front'), ('face back layer: left and right leg', 'arch back leg'),
          ('face back layer: top piece over the arch', 'arch back top'), ('front wall with 3 windows', 'front wall'), ('side wall with the door', 'side wall, door'),
          ('side wall toward the visitors', 'side wall, front'), ('side wall toward the back', 'side wall, back'), ('front wall', 'front wall'),
          ('step-wall face', 'step-wall panel'), ('left end face of the upper level', 'end panel'), ('tower front with door and slit window', 'tower front'),
          ('brackets: 2 triangles in a square, cut on the diagonal', 'bracket pair'), ('walls in one strip', 'walls'), ('tray floor', 'floor'), ('tray rim', 'rim'),
          ('post face, wide', 'post face, wide'), ('cave inside', 'inside'), ('cave floor', 'cave floor'), ('pond water', 'pond water'), ('well wall', 'well wall'),
          ('water inside the well', 'well water'), ('well post', 'post strip'), ('back post', 'post strip'), ('street', 'street'), ('shelf, lower layers', 'shelf, under'),
          ('shelf, top layer', 'shelf, top'), ('cross brace inside the stair', 'stair brace'), ('roof rib', 'roof rib'), ('outside stair step', 'step'), ('outside stair riser', 'riser')]
for _p in P:
    n = _re.sub(r'\s*\([^)]*\)', '', _p['part']).strip()
    for a, b in _SHORT:
        if n.startswith(a): n = b + n[len(a):]; break
    _p['part'] = n.split(':')[0] if n.startswith('house ') else n

STEPS = {
 'G1': ['Make 4 corner Ls: glue 2 corner strips into an L.', 'Glue front + 2 side walls. L in each corner. Back stays open.', 'Glue 2 back braces (top, bottom) and the rings inside.', 'Glue roof on top, then 4 roof edges. Fix on plywood base.'],
 'G6': ['Lay flat between the houses. Wide end at the front.', 'Fix with double-sided tape.'],
 'G7': ['Warm the well wall with a hair dryer. Roll round a bucket. Glue the overlap.', 'Glue the water disc inside, 1 in below the top.', 'Glue 2 post strips into an L. Make 2 posts. Glue opposite.', 'Glue the 2 beam strips together, across the post tops.'],
 'G10': ['Glue counter: front, 2 sides, top.', 'Glue 2 post strips into an L. Make 2. Glue at the back.', 'Glue the awning on the posts, sloping to the front.'],
 'C1': ['Glue the floor on the plywood base. Books on top, 1 hour.', 'Glue the 4 rim strips standing round the edge.'],
 'C2': ['Core: a wooden batten 1½ × 1½ in, 3 ft 3½ in long.', 'Glue 4 faces round each batten.'],
 'C3': ['Make 4 corner Ls (2 strips each).', 'Glue 4 walls into a box on the floor tray. L in each corner.', 'Glue the rings inside, 1 in below the top.'],
 'C4': ['Glue 5 ribs under the roof, 8 in apart.', 'Glue 4 low edges round the top.', 'Rest the roof on the walls. No glue (lifts off).'],
 'C5': ['Nothing to do. Stone and white are printed.'],
 'C6': ['Cut the big piece in 2 along the step line.', 'Printed side faces out. White side against the hill.', 'Stand them 12 in apart. Glue 4 braces between.', 'Glue risers and steps, bottom to top.'],
 'N3': ['Glue front, back, 2 ends into a box.', 'Fill with crumpled paper. Glue the top on.'],
 'N4': ['Lay the water flat (x 0.35–1.95 ft, y 10.3–13.3 ft). Tape it.', 'Lay the clear sheet on top.', 'Glue the 4 rim strips round it. Hide with stones and reeds.'],
 'E1': ['Stick 3 panels across the front of the upper level (9 ft).', 'Stick 2 panels on its open left end.', 'Use double-sided foam tape. Rub sand in the joints.'],
 'E2': ['Each wall: outer strip, inner strip 1 in inside, top strip on both.', 'Make a U: back, 2 sides, 2 front pieces. Leave a 4 in gate.', 'Close the gate ends. Set on the upper level.'],
 'E3': ['Make 4 corner Ls (2 strips each).', 'Glue front + 2 sides. L in each corner. Back stays open.', 'Glue 2 back braces and the ring inside.', 'Glue platform on top, then 4 parapets.'],
 'E6': ['Glue front, back, 2 ends into a box.', 'Fill with paper. Glue the top on.'],
 'E8': ['Glue 2 sides + 2 ends on the bottom. Add straw.'],
 'B3': ['Glue arch legs and top behind the cave front.', 'Lay the floor. Glue back wall + 2 side walls on it.', 'Fix the front to the hill frame, arch over the mouth.', 'Paint the hill frame underside dark brown.'],
 'B4': ['Glue 2 sides + 2 ends round the bottom. Fill with straw.'],
 'K2': ['Cut halfway along each blue line.', 'Fold into a box, print outside. Glue the flap.', 'Glue the roof on. Make all 20.', 'Group on the ridge, big ones in front.'],
 'K3': ['Glue 3 shelf layers. Books on top, 1 hour.', 'Glue the lip on the front edge.', 'Cut each bracket pair on the diagonal. Glue 2 together. Make 3.', 'Screw to the right wall with 2 L-brackets.'],
}
for _k in ('G2', 'G3', 'G4', 'G5'): STEPS[_k] = list(STEPS['G1'])
STEPS['G2'] = STEPS['G1'] + ['Stair: cut the stair piece in 2 on the step line. Glue 6 steps + 6 risers between. Put against the side wall.']
CHECK = {k: [] for k in STEPS}
CHECK.update({'G1': ['3 ft 6 in tall, square'], 'G2': ['3 ft tall, square'], 'G3': ['2 ft 6 in tall, square'], 'G4': ['2 ft tall, square'], 'G5': ['1 ft 6 in tall, square'],
  'G6': ['Lies flat'], 'G7': ['Round, posts upright'], 'G10': ['Stands steady'], 'C1': ['Flat, rim all round'], 'C2': ['Both upright'], 'C3': ['4 × 2 ft box, windows open'],
  'C4': ['Roof flat'], 'C5': [], 'C6': ['Every step level'], 'N3': ['No gaps'], 'N4': ['No real water'], 'E1': ['Whole step covered'], 'E2': ['Gate 4 in'],
  'E3': ['1 ft 6 in tall, upright'], 'E6': ['No gaps'], 'E8': ['Stands level'], 'B3': ['Arch 3 ft wide, 2 ft 6 in high'], 'B4': ['Stands level'], 'K2': ['20 houses'], 'K3': ['Level, firm']})

# ---------------- DRESS-UP, PRINTED IN (14 Dec, user: jars, pots, household things printed into the design with a 3D look; nothing to cut or paste) ----------------
def _part(piece, start):
    for p in P:
        if p['piece'] == piece and p['part'].startswith(start): return p
    raise SystemExit(f'no part {piece} {start}')
def mark(piece, start, mk): _part(piece, start)['marks'].append(mk)
def row(piece, start, items, x=None, gap=0.5, base=0.25):
    """Objects standing at the foot of a wall, left to right; starts just right of the printed door."""
    p = _part(piece, start)
    if x is None:
        dr = [m for m in p['marks'] if m[0] == 'door']
        x = dr[0][1] + dr[0][3] + 0.9 if dr else 0.8
    for it in items:
        kind, w, h = it[:3]; extra = it[3] if len(it) > 3 else None; yb = it[4] if len(it) > 4 else p['h'] - base
        if x + w > p['w'] - 0.4: raise SystemExit(f'row overflow {piece} {start} {kind}')
        p['marks'].append(('paint', kind, x, yb, w, h, extra)); x += w + gap
def top(piece, start, kind, cx, cy, s, extra=None): _part(piece, start)['marks'].append(('top', kind, cx, cy, s, extra))

# House 1 (nearest, biggest)
row('G1', 'front wall', [('amphorae', 5, 4.4), ('basket', 2.6, 2.2, 'grain')])
row('G1', 'side wall, front', [('bench', 7, 3.4), ('plant', 3.6, 5.4)], x=8)
mark('G1', 'side wall, front', ('paint', 'basket', 10.2, 42 - 0.25 - 2.55, 2.4, 2.1, 'bread'))   # bread basket on the bench
row('G1', 'side wall, back', [('ladder', 3.2, 16)], x=17)
mark('G1', 'side wall, front', ('vine', 'left')); mark('G1', 'flat roof', ('rug', 3, 6, 9, 6))
top('G1', 'flat roof', 'plant', 16.5, 4, 4.2); top('G1', 'flat roof', 'firewood', 16, 18.5, 6); top('G1', 'flat roof', 'basket', 6, 18, 3.5, 'grain')
# House 2 (outside stair on the side)
row('G2', 'front wall', [('jar', 2.8, 4.8), ('plant', 3.2, 4.6), ('sack', 2.6, 3)])
row('G2', 'side wall, back', [('ladder', 3, 13)], x=12.5)
mark('G2', 'flat roof', ('rug', 2, 3, 9, 6)); mark('G2', 'front wall', ('niche', 8.2, 24.5, 2.2, 3.2))
top('G2', 'flat roof', 'amphorae', 14.5, 5, 4.5); top('G2', 'flat roof', 'plant', 4, 15, 3.4)
# House 3
row('G3', 'front wall', [('sack', 2.6, 3.1), ('sack', 2.4, 2.8), ('pot', 3, 2.6)])
row('G3', 'side wall, front', [('oven', 5.5, 4)], x=2.5)
mark('G3', 'front wall', ('vine', 'right')); mark('G3', 'flat roof', ('rug', 2, 2, 8, 5))
top('G3', 'flat roof', 'basket', 13.5, 4, 3, 'grain'); top('G3', 'flat roof', 'jar', 13.5, 12.5, 2.8)
# Houses 4 and 5 (far: smaller)
row('G4', 'front wall', [('jar', 2.2, 3.9), ('stool', 2.2, 2)])
mark('G4', 'side wall, front', ('niche', 2, 14, 1.8, 2.6)); row('G4', 'side wall, front', [('plant', 2.6, 3.6)], x=6.5)
top('G4', 'flat roof', 'plant', 3, 3, 2.8); top('G4', 'flat roof', 'basket', 12, 9.5, 2.4, 'olives')
row('G5', 'front wall', [('jar', 1.9, 3.3)]); top('G5', 'flat roof', 'basket', 9.5, 6.5, 2, 'olives')
# Well and stall
row('G7', 'well wall', [('bucket', 2.6, 2.9)], x=4); row('G7', 'well wall', [('jar', 2.6, 4.6)], x=20)
row('G10', 'counter front', [('sack', 2.4, 3), ('amphorae', 3.6, 3.2)], x=0.6, gap=0.4)
for i, f in enumerate(('fruit', 'olives', 'bread')): top('G10', 'counter top', 'basket', 1.4 + i * 2.5, 2.1, 2.2, f)
# Guest room (hero size)
row('C3', 'front wall', [('amphorae', 6, 5.5), ('plant', 4.4, 6)], x=2)
row('C3', 'front wall', [('basket', 3.6, 3, 'grain'), ('sack', 3.4, 4)], x=37)
row('C3', 'side wall, plain', [('firewood', 7, 5)], x=8); mark('C3', 'front wall', ('vine', 'right'))
mark('C4', 'roof, top layer', ('rug', 6, 6, 16, 11)); top('C4', 'roof, top layer', 'amphorae', 34, 8, 7); top('C4', 'roof, top layer', 'firewood', 42, 18, 7)
top('C4', 'roof, top layer', 'plant', 30, 19, 5)
mark('C1', 'floor', ('rug', 4, 4, 16, 10)); mark('C1', 'floor', ('rug', 26, 8, 16, 10))
top('C1', 'floor', 'jar', 44, 4, 4); top('C1', 'floor', 'basket', 22, 18, 4, 'bread'); top('C1', 'floor', 'pot', 44, 19, 4)
# Cave (hero size)
row('B3', 'inside back wall', [('hay', 10, 6.5), ('pot', 5.5, 4.5), ('jar', 4.2, 7.5)], x=2)
row('B3', 'inside side wall', [('bucket', 4.5, 5), ('hay', 8, 5.5)], x=3)
mark('B3', 'inside back wall', ('niche', 34, 6, 5, 7))
top('B3', 'cave floor', 'hay', 8, 6, 9); top('B3', 'cave floor', 'bucket', 38, 22, 4.5); top('B3', 'cave floor', 'jar', 41, 6, 4)
# Field
row('E2', 'inner back', [('hay', 3.2, 2.1)], x=4, base=0.15); row('E2', 'inner side', [('bucket', 1.5, 1.7)], x=9, base=0.15)
row('E3', 'tower front', [('ladder', 2.6, 13)], x=8.6); row('E3', 'tower side', [('jar', 1.8, 3)], x=2)
top('E3', 'top platform', 'jar', 3, 3, 2.4); top('E3', 'top platform', 'basket', 10, 10, 2.2, 'grain')
CHECK.setdefault('G1', [])
for _k in ('G1', 'G2', 'G3', 'G4', 'G5', 'C3', 'C4', 'B3'):
    CHECK[_k] = CHECK.get(_k, []) + ['Printed jars and pots face the visitors']
