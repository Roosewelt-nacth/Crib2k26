"""One page per piece (76 pieces): what the finished piece looks like, a drawing with exact measurements, materials, steps, and a check list.
Run: python source/make_pieces.py -> 2026/crews/pieces-build.pdf, pieces-craft.pdf, pieces-lights.pdf. Needs make_crews.py (crew + piece list) and object_guide.py."""
import os, sys, re, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_blocks as mb
import object_guide as og
import team_pages as tp
import make_crews as mcr
import piece_text as pt

OUT = mcr.OUT

LOOK = {
 'A1': 'Two identical open-topped wooden boxes standing side by side against the back wall, each a clean square with a flat plywood top. From the front they join into one low platform 9 ft wide. Top is flat, edges straight, screws in neat rows every 6 in, no wobble.',
 'A2': 'A straight plain plywood wall, 9 ft long and 1.5 ft high, running across the full width in front of the two boxes. Smooth, vertical, one clean line, ready to be covered with stone later. A short matching end panel closes the left side.',
 'A3': 'Three loose plywood lids set flush in the floor, each with a round finger hole and a big black letter A, B or C. Each sits level with the floor and lifts out easily.',
 'A4': 'A black pleated skirt hanging from the front and left edges of the rented deck down to the church floor, even folds, no gaps, bottom just touching the floor. Nothing of the deck legs shows.',
 'A5': 'Tape lines on the deck: a 9 × 16 ft rectangle with a number every 1 ft along the left and front edges, and one straight line 11.5 ft from the front where the step will stand.',
 'B1': 'Flat numbered plywood pieces that together form the irregular footprint of the hill, none wider than 4 ft, with a cut-out where the cave floor is. Numbers B1, B2, B3 written underneath.',
 'B2': 'A rugged limestone hill about 7 × 6 ft at the base and 3.3 ft high, back against the step. Horizontal rock layers, cracks and moss patches, darker in the cracks; sand, ochre and olive colours. The top is flat for the house. It comes apart in numbered pieces.',
 'B3': 'A rounded cave opening in the front of the hill, 3 ft wide and 2.5 ft high at floor level, turned 33 degrees toward the public. Inside is near-black rock, deep enough for the Holy Family, with about 10 in of rock above the arch.',
 'B4': 'A simple stone-coloured feeding trough about 1 ft long with a straw-filled top, standing in the middle of the cave between Mary and Joseph.',
 'B5': 'A tiny clay oil lamp, about 3 in long, sitting on a rock ledge inside the cave, with a warm flame light.',
 'B6': 'Mary in blue and cream kneeling, Joseph in ochre standing with a small lantern, baby Jesus in warm white on the straw. Standing figures are 2 ft tall, all turned 33 degrees toward the public and glowing in warm light.',
 'B7': 'A small ox and a donkey, about 1 ft tall each, resting at the back of the cave behind the manger, partly in shadow.',
 'C1': 'A flat plywood floor 4 × 2 ft sitting on top of the hill, level, turned 33 degrees toward the public. Every edge straight; it carries the whole room.',
 'C2': 'Two straight pine posts, each a little under 40 in, standing on the cave base under the room floor, so no weight rests on the rock roof. Cut to the same length.',
 'C3': 'A back wall and two side walls of foam board, each 1.5 ft high, standing square on the floor; the front is open so visitors see inside. Window holes cut as marked, printed stone on the outside.',
 'C4': 'A flat plain roof 4 × 2 ft at 4.8 ft above the deck, with a low 3 in parapet on the back and two sides, plastered plain (no white frosting).',
 'C5': 'All outside walls and parapet covered in a thin putty-and-sand skin and lime-washed warm white, so they look like old stone and plaster. The roof top is plain flat.',
 'C6': 'A stone-look outside stair of 8 even steps, each 5 in high and 6 in deep, climbing up the side of the hill to the room, with a plain edge and no handrail.',
 'C7': 'A crowded guest room: six small sleeping travellers wrapped in blankets on mats, clay jars in the corners, a clay oven, a sleeping child; a cat on the roof. All small and warm in colour.',
 'E1': 'A dry-stone wall 9 ft long and 1.5 ft high across the full width, made of irregular flat stones with real pebbles pressed in. It hides the step and looks like a farmer\'s terrace wall. The hill hides the middle part.',
 'E2': 'A low ring of stacked pebbles about 2 × 1.3 ft and 3 in high, with a 4 in gate of thorn twigs, where the sheep sleep. Sits on the upper level.',
 'E3': 'A small round stone tower, 1 ft across and 1.5 ft tall, with a tiny window and a flat top. Plastered with pebble-clay and weathered.',
 'E4': 'Sand and soil ground with patches of dry grass and moss, covering all open ground on the left side with no bare plywood showing.',
 'E5': 'A tiny campfire about 4 in across and 4 in tall: a ring of pebbles around crossed twigs, with an orange flickering light inside.',
 'E6': 'A short, low dry-stone wall, 1.55 ft long and 6 in high, edging the shepherds\' ground, built from pebbles and plaster.',
 'E7': 'A small goat-hair tent: a dark brown felt or blanket roof over thin poles, 0.9 ft wide, 0.7 ft tall, with the open side facing the field.',
 'E8': 'Three grey-brown boulders 0.3 ft across, a few small thorn bushes about 0.35 ft high, and a stone trough, scattered naturally in the field.',
 'E9': 'A small fig tree 1.6 ft tall with a twisted trunk and a round green-olive crown 0.6 ft across, between the field and the path.',
 'E10': 'Three shepherds 1 ft tall in earth-brown cloaks: an old man with a staff, a young man holding a lamb, one lying down resting. Faces simple and calm.',
 'E11': 'Fourteen small cream-white woolly sheep about 5 in long, some standing, some lying, grouped near the fire, the terrace wall and the upper terrace.',
 'F1': 'A small white pipe-cleaner angel 8–10 in tall: round wooden head, tulle skirt, wings of wire loops filled with tulle, white or silver halo, standing on a thin wire stake. Clearly handmade, light and cheerful.',
 'F2': 'The hero angel, about 2 ft tall, the biggest of the choir: white chenille body, tulle robe, 12 in wings, silver halo, on a 1 ft wire pole, with tiny cool-white lights glowing inside.',
 'F3': 'The ten angels standing among the rocks above the sheepfold at different heights, the hero angel in the middle and the small ones around, like a choir. All white and silver.',
 'G1': 'The tallest village house, 3.5 ft, at the front against the right wall: a foam-board box with a flat roof terrace, 6 windows with warm lamps, a wooden door, printed stone and white walls.',
 'G2': 'A 3 ft foam-board house with an outside stair, 5 windows, flat roof, whitewashed warm limestone walls.',
 'G3': 'A 2.5 ft foam-board house, 4 windows, a wooden door, flat roof, whitewashed limestone walls.',
 'G4': 'A 2 ft foam-board house, 3 windows, flat roof, whitewashed; paler than the houses in front of it.',
 'G5': 'The smallest and farthest house, 1.5 ft tall, 2 windows, pale and cool in colour to look far away.',
 'G6': 'A flat cobbled street of grooved cork or clay in sand and grey, 1.25 ft wide at the front and narrowing to 0.55 ft at the back to look long, with a small drain channel.',
 'G7': 'A round stone well, 11 in across and 7 in high, with a pebble ring wall and a blue plastic-sheet surface for the water.',
 'G8': 'A small wooden table with a scribe sitting and writing on a scroll, and a standing Roman soldier with a plumed helmet and spear beside him. Figures 1 ft tall.',
 'G9': 'Two donkeys, 1.1 ft long with baskets (panniers) on their sides, and two travellers in brown cloaks beside them, 1 ft tall.',
 'G10': 'A little market stall 1.5 ft high with sticks, a cloth awning and tiny baskets of fruit.',
 'G11': 'A palm tree 3.5 ft tall at the end of the street: a thin jute-wrapped trunk and a crown of long paper or card fronds, olive green.',
 'G12': 'A thin washing line between houses 2 and 3 at 2.5 ft with tiny cloths, two small hanging lamps, and three little clay chickens on the street.',
 'H1': 'A small plywood tray under the lid at the back-left corner, holding three labelled switched extension boards (Lamps, Night sky, Glory) and six small 12 V adapters, all tidy, labelled and neatly tied.',
 'H2': 'Thin red-black 12 V leads running along the left edge, the back wall and the right wall, taped flat, each labelled at both ends, with a 1 ft loop at every hatch. Nothing hanging loose.',
 'H3': 'Warm gold lights: a glowing cave, a bright warm-white spot on the baby, small flickering window and house lamps, a campfire glow and a thin gold path of light in the sand. Each light is dimmer than the cave.',
 'H4': 'Small floodlights on stands hidden behind rocks and the backdrop: two with deep night-blue gel aimed up at the banners and two warm-neutral aimed at the shepherds, plus a cool-white clip lamp on the angels.',
 'I1': 'A 2 ft star of foil on card, silver edges, hanging about 1 ft below the ceiling in the back-right corner, with a warm light inside it.',
 'I2': 'A ring 1.8 ft across with 30 clear bead strands hanging 6 ft down like a curtain of light under the star.',
 'I3': 'A 2.5 ft wide spiral of white cotton cloud, three turns, curling down from the star to 4.5 ft above the deck near the hill.',
 'I4': 'Thirty tiny white pipe-cleaner angels, 4–6 in tall, scattered along the spiral like a procession.',
 'I5': 'Five thin gold threads about 10 ft long running from under the star down to the cave roof, 6 in apart at the bottom, like rays pointing at the cave.',
 'I6': 'Three strong hang points on the ceiling with two lines each; the whole piece hangs level and steady, and does not touch the banner or drape.',
 'J1': 'A straight rope or wooden batten 25 ft long at 7 ft above the deck along the back wall and the right wall, level and strong, with a hook every 2 ft.',
 'J2': 'A 9 × 7 ft printed night sky and hills banner, flat and tight on the back wall, bottom edge on the deck, no wrinkles.',
 'J3': 'A 16 × 7 ft printed banner on the right wall that meets the back banner exactly in the corner so the picture runs on without a break.',
 'J4': 'A deep midnight-blue pleated drape hanging from the ceiling track, 6 ft long, 1.5 times as wide as the wall, its hem lapping the top of the banners by 6 in. Even pleats.',
 'J5': 'A sewn pocket along the top of each banner, 4 in deep, hiding a string of lights behind the drape.',
 'J6': '120 gold card stars in sizes 1–3 in scattered in irregular clusters on the blue drape, none in neat rows.',
 'J7': 'Twelve flat 2 ft angels cut from card or foam, painted white and silver, fixed on the drape like a choir in the sky.',
 'K1': 'A pale rock ridge 3.8 ft long, 0.8 ft wide and 3 ft high along the right wall, with rough layers, ready to carry the far village.',
 'K2': 'Twenty tiny cream-white flat-roofed houses, 3–5 in tall, packed along the ridge top with soft blue shadows. Paler and cooler than the houses nearby.',
 'K3': 'A narrow plywood shelf 3 ft long and 0.3 ft wide on the right wall at 3.6 ft, painted like a sandy road.',
 'K4': 'A tiny caravan on the shelf: three kings on camels and a servant, each king carrying a small gold bead lantern.',
 'L1': 'Two gnarled olive trees with twisted dark umber trunks and dull olive-green crowns of dried leaves: one 2.6 ft growing out of the front-left rocks, one 1.8 ft beside the path. Darker than the field behind.',
 'L2': 'A small wooden plaque 2 ft wide with 12 tiny printed icons in rows, set on legs at the front edge, inviting visitors to find 12 details.',
 'L3': 'A jute rope hung on four brass or wooden posts, curved 5 ft from the stage front, with a floor marker for the public viewing spot and a 4 ft clear aisle.',
 'M1': 'A tall 2 × 5 ft free-standing mirror in a plain frame on a weighted base, all edges covered; a visitor at the marked spot sees the crib behind them in it.',
 'M2': 'A large A4 sign "Take a photo, share it" on a stand next to the mirror, with a clear floor marker for where to stand.',
 'N1': 'A rough natural rock outcrop in the front-left corner, 1.7 ft wide, 2.4 ft deep and 1 ft high, real rocks and pebbles on a thermocol core, with moss. Cut back over the hatch so the lid still opens.',
 'N2': 'A shepherd boy 1.3 ft tall sitting on a rock holding a small lamb, facing the cave. Same scale as the Holy Family.',
 'N3': 'A short low dry-stone wall 1.85 ft long and 7 in high, near the front, built from pebbles and plaster.',
 'N4': 'A shallow pond 1.6 × 3 ft set into the field floor with a pebble and sand edge, a few reeds, and a clear sheet over blue cloth as water, glowing softly in cool white. Its long side runs front to back.',
 'N5': 'A small sleeping clay dog, a terracotta water jar 5 in high, and a strip of herbs and reeds along the front.',
}

def ftin(x):
    """Feet as '4 ft 6 in' to the nearest 1/4 in."""
    if x is None: return ''
    q = round(x * 12 * 4) / 4; ft = int(q // 12); inch = q - ft * 12
    s = f'{inch:g}'.replace('.25', '¼').replace('.5', '½').replace('.75', '¾')
    return (f'{ft} ft ' if ft else '') + (f'{s} in' if inch or not ft else '').strip()

CSS = mcr.CSS + """.pc h1{margin:0;font-size:25px}.pcsub{font-size:13px;margin:2px 0 0}.draw{border:1px solid #cfc9b8;border-radius:8px;padding:8px;text-align:center}.draw svg{width:100%;height:auto}
.look{font-size:14.5px;line-height:1.5}.meas td{font-size:14px;padding:5px 8px}.meas td:first-child{font-weight:700;width:90px}.num{margin:0;padding-left:22px;font-size:13px}.num li{margin-bottom:5px}
.wp .box{margin-top:6px;padding:6px 10px}.wp .num{font-size:12px}.wp .num li{margin-bottom:3px}.wp .chk li{font-size:12px;margin-bottom:2px}.wp .draw svg{max-height:70px}.ticks{display:flex;gap:26px;margin-top:8px;font-size:15px;font-weight:700}.two{display:grid;grid-template-columns:1fr 1.15fr;gap:10px}.chk{margin:0;padding:0}.chk li{list-style:none;font-size:13px;margin-bottom:4px}.chk li:before{content:'\\2610  '}"""

def page(p):
    k = p['block']; idx = None
    names = [o[0] for o in og.O[k]]
    for i, nm in enumerate(names):
        if mcr.clean(nm) == p['name']: idx = i; break
    o = og.O[k][idx]; key = f'{k}{idx+1}'; box = og.BOX[k][idx]; col = mb.rgb(k)
    d = mcr.CREWS[p['crew']]; look = pt.simple(LOOK[key])
    pic = os.path.join(mcr.ROOT, '2026', 'images', 'pieces', f'{key}.jpg')
    pic_html = (f'<div class="box"><h2>What it looks like (picture)</h2><img src="file:///{pic.replace(chr(92), "/")}" style="width:100%;max-height:50mm;object-fit:contain;border-radius:6px"></div>') if os.path.exists(pic) else ''
    dr = tp.box_svg(box, col) if box and any(box) else ''
    if box and box[2] == 0 and box[1] > 0: dr = tp.box_svg((box[0], box[1], None), col)
    if box:
        w, dd, h = box
        rows = f'<tr><td>Across (W)</td><td>{ftin(w)} &nbsp;<span class="small">({w:g} ft)</span></td></tr><tr><td>Front to back (D)</td><td>{ftin(dd)} &nbsp;<span class="small">({dd:g} ft)</span></td></tr>' + (f'<tr><td>Height (H)</td><td>{ftin(h)} &nbsp;<span class="small">({h:g} ft)</span></td></tr>' if h else '')
    else:
        rows = '<tr><td>Size</td><td>See the place and size line below; no single box.</td></tr>'
    checks = []
    if key in pt.AVAIL: box = None
    if box and box[0] >= 0.5 and box[1] >= 0.5 and not (box[0] > 8 or box[1] > 8): checks.append('Measure across, front to back and height with a tape: each within ¼ in (6 mm) of the table.')
    elif box: checks.append('Measure each size in the table with a tape: within ¼ in (6 mm), or ½ in (12 mm) for rock and plaster.')
    soft = any(w in p['name'].lower() for w in ('rock', 'hill', 'outcrop', 'ground', 'tree', 'pond', 'mary', 'ox and', 'shepherd', 'sheep', 'angel', 'donkey', 'census', 'cave', 'sheepfold', 'tent', 'boulder'))
    if box and not soft and box[0] >= 1.5 and box[1] >= 1.5 and box[2] and box[2] <= 4: checks.append('Square: the two diagonals of the base are equal within ¼ in.')
    if box and box[2] and box[2] >= 1.5: checks.append('Upright: a spirit level on each side shows it is vertical, no lean.')
    checks += ['Place: its position matches x and y in the Place and size box (x from the left edge, y from the back wall).',
               'Look: it matches the "Final piece" description above; show it to your crew lead.']
    if p['lit']: checks.append('Light: a hole and a 1 ft cable tail are left where the Lights crew says; the light works on its switch.')
    steps = ''.join(f'<li>{html.escape(pt.simple(s))}</li>' for s in pt.S[key])
    have = key in pt.AVAIL
    mat_txt = 'None: you already have it.' if have else html.escape(pt.simple(o[2]))
    save_txt = 'Nothing to buy. Check it is clean and not broken.' if have else html.escape(pt.simple(o[3]))
    banner = '<div class="box" style="background:#e7f3df;border-color:#5b8a3c"><b>ALREADY AVAILABLE. Do not make it. Do not buy it. Only place it.</b></div>' if have else ''
    lit = '<span>☐ LIT</span>' if p['lit'] else '<span style="color:#aaa">no light</span>'
    return (f'<section class="pg pc{" wp" if pic_html else ""}"><div class="head" style="background:{d["color"]}"><h1>{p["crew"]} #{p["no"]} · {html.escape(p["name"])}</h1>'
            f'<p class="pcsub">Block {k} · {html.escape(mb.B[k]["name"])} · made by {mcr.fd(p["due"])}</p></div>'
            f'{banner}<div class="box"><h2>The final piece looks like</h2><div class="look">{html.escape(look)}</div></div>'
            f'{pic_html}'
            f'<div class="two"><div class="box"><h2>Drawing and exact size</h2><div class="draw">{dr}</div><table class="meas" style="margin-top:6px">{rows}</table></div>'
            f'<div class="box"><h2>Place and size (x from the left edge, y from the back wall, feet)</h2><p style="margin:0;font-size:13px">{html.escape(pt.simple(o[1]))}</p>'
            f'<h2 style="margin-top:8px">Materials</h2><p style="margin:0;font-size:13px">{mat_txt}</p><h2 style="margin-top:8px">Save money</h2><p style="margin:0;font-size:13px">{save_txt}</p></div></div>'
            f'<div class="box"><h2>{"Steps: place it" if have else "Steps: do these in order"}</h2><ol class="num">{steps}</ol></div>'
            f'<div class="box"><h2>Check before you tick MADE</h2><ul class="chk">' + ''.join(f'<li>{html.escape(c)}</li>' for c in checks) + f'</ul>'
            f'<div class="ticks"><span>☐ MADE</span><span>☐ PLACED</span>{lit}<span style="font-weight:400;font-size:12px;margin-left:auto">Checked by: ____________</span></div></div></section>')

def main():
    P = mcr.pieces()
    for c in mcr.CREWS:
        body = ''.join(page(p) for p in P if p['crew'] == c)
        hp = os.path.join(OUT, f'pieces-{c.lower()}.html')
        open(hp, 'w', encoding='utf8').write(f'<!doctype html><meta charset="utf-8"><title>pieces {c}</title><style>{CSS}</style>{body}')
        mb.pdf(hp, os.path.join(OUT, f'pieces-{c.lower()}.pdf')); os.remove(hp); print(c, sum(1 for p in P if p['crew'] == c))

if __name__ == '__main__':
    main()
