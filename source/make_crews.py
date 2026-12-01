"""Three work-type crews (BUILD, CRAFT, LIGHTS): one 2-page card per crew + one tracking board with a row per piece.
Run: python source/make_crews.py -> 2026/crews/ (card-build.pdf, card-craft.pdf, card-lights.pdf, board.pdf). Does not touch 2026/crew or 2026/owner.
Piece list = object_guide.O (77 pieces); shopping rows = make_blocks.B rows (no prices); due dates come from the block windows, capped at 13 Dec."""
import os, sys, re, html, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_blocks as mb
import object_guide as og
import piece_text as pt

ROOT = mb.ROOT; OUT = os.path.join(ROOT, '2026', 'crews'); os.makedirs(OUT, exist_ok=True)
MONTHS = {'Nov': 11, 'Dec': 12}
CAP = dt.date(2026, 12, 13)

CREWS = {
 'BUILD': dict(color='#b9711f', tag='B', one='Everything made of wood, thermocol and plaster.',
   people=['Janet', 'Mithul', 'Yugesh', 'Stephen', 'Alvin', 'Lenin', 'Runo', 'Aarthi', 'Milton', 'Monus', 'Jino', 'Shibi'],
   groups=[('Cave and rock group', 'Janet, Mithul, Yugesh, Stephen, Alvin: stage, rock hill and cave, step wall, boulders, front rocks, far-village ridge'),
           ('Buildings group', 'Lenin, Runo, Aarthi, Milton, Monus, Jino, Shibi: guest room, five village houses (cut from the foam-board sheets), street, well, far-village houses')],
   steps=[('By 5 Dec', 'Stage first (block A): two upper boxes, step face, hatch lids, skirting. Every other crew installs on it.'),
          ('By 8 Dec', 'Cut and number all pieces: hill base, cave, house walls, house roofs. Use screws, not nails, so they come apart for next year.'),
          ('By 13 Dec', 'Finish and paint: rock, house walls, white paint. Leave every light hole and a 1 ft cable tail (the Lights crew gives you the list).'),
          ('14–17 Dec', 'Install in this order: stage, hill and cave, guest room, houses and street, rocks and ridge. Check that every piece fits through the church door first.'),
          ('18–20 Dec', 'Fix gaps, touch up paint, help the Craft and Lights crews.')],
   tools='Saw, jigsaw, drill and screw gun, hot-wire cutter, hot knife, trowel, mesh cutters, glue gun, brushes, spirit level, tape measure, string line, dust mask, clamps'),
 'CRAFT': dict(color='#7a3fb3', tag='C', one='Everything made by hand and placed last.',
   people=['Rufus', 'Sanjeetha', 'Andrew', 'Suja', 'Adrian', 'Deric', 'Vk', 'Samuel'],
   groups=[('Figures and angels group', 'make the pipe-cleaner angels, sheep, shepherds, star and spiral angels; paint figures'),
           ('Decor and backdrop group', 'hang the banners, make trees, plaque, rope, pond dressing, mirror frame')],
   steps=[('By 3 Dec', 'Make ONE pattern angel and ONE pattern sheep. When they look right, copy them. Do not start the batch before.'),
          ('By 10 Dec', 'Assembly line: one person cuts, one twists, one glues. Angels: 9 small, 1 hero, 30 for the spiral. Sheep: 14.'),
          ('By 13 Dec', 'Finish figures, trees, plaque, sign, mirror frame, pond dressing. Banners come from the printer. Use only the colours on your piece page: no red, bright green or pink.'),
          ('14–17 Dec', 'Place AFTER Build is installed: figures into the cave and houses, sheep and shepherds in the field, trees and the banners. Lights go in after you.'),
          ('18–20 Dec', 'Check the whole crib from the public spot V, move figures if hidden, help Lights aim.')],
   tools='Glue guns and sticks, scissors, pliers, wire cutters, sewing machine, needles, brushes, paints, hot knife, string, tape measure'),
 'LIGHTS': dict(color='#c79a00', tag='L', one='Every light and every wire, from one safety plug.',
   people=['Austin Joel', 'Richard', 'Allwyn'],
   groups=[('One crew', 'Austin Joel leads the power tray and thin wires, Richard the ceiling work and banners, Allwyn the light fitting. Borrow helpers from Craft for ceiling days.')],
   steps=[('By 5 Dec', 'Order everything now: banner print, RCCB plug and boards, 12 V adapters, lights. Give every crew the light-hole list.'),
          ('By 10 Dec', 'Build on the workshop table: three switched boards on a tray and six small adapters. Test every light for 10 seconds. Write a name on both ends of every wire.'),
          ('By 13 Dec', 'Cut the thin wires to length and label them. Fix the banner rope if the walls are free.'),
          ('14–17 Dec', 'One ladder day (borrow the church ladder, two people always): banner rope, banners, the 3 hang points, ceiling wire. Then fit the power tray and leads and every light into the holes the others left.'),
          ('18–20 Dec', 'The electrician checks the plug and boards. You aim the lights, set the cave light and test the three switches.'),
          ('21–23 Dec', 'Practise the show: Lamps on low, then Night sky on, then Glory on for 20 to 30 seconds, then all warm, then Night sky off.')],
   tools='Soldering iron, multimeter, wire strippers, screwdrivers, drill, pliers, wire cutters, heat-shrink, ties and labels, plumb line, borrowed ladder, glue gun'),
}

# ---------- which crew owns a piece (by block and object name) ----------
def crew_of(block, name):
    n = name.lower()
    if block == 'H': return 'LIGHTS'
    if block == 'A': return 'BUILD'
    if block == 'B': return 'CRAFT' if any(w in n for w in ('mary', 'ox and')) else 'BUILD'
    if block == 'C': return 'CRAFT' if 'dressing' in n else 'BUILD'
    if block == 'E': return 'CRAFT' if any(w in n for w in ('tent', 'fig tree', 'shepherds', 'sheep ×')) else 'BUILD'
    if block == 'F': return 'CRAFT'
    if block == 'G': return 'CRAFT' if any(w in n for w in ('census', 'donkeys', 'market', 'palm', 'washing')) else 'BUILD'
    if block == 'I': return 'LIGHTS' if 'hanging' in n else 'CRAFT'
    if block == 'J': return 'LIGHTS' if 'hanging' in n else 'CRAFT'
    if block == 'K': return 'CRAFT' if 'caravan' in n else 'BUILD'
    if block in ('L', 'M'): return 'CRAFT'
    if block == 'N': return 'CRAFT' if any(w in n for w in ('shepherd boy', 'dog', 'water jar')) else 'BUILD'
    return 'BUILD'

LIT = {('B', 'cave'), ('B', 'manger'), ('C', 'inside dressing'), ('E', 'campfire'), ('F', 'hero angel'), ('F', 'placing'),
       ('I', 'star burst'), ('I', 'cloud spiral'), ('J', 'light pocket'), ('K', 'far village'), ('K', 'magi caravan'),
       ('N', 'pond'), ('G', 'washing line')}
def is_lit(block, name):
    n = name.lower()
    if block == 'H': return True
    if block == 'G' and n.startswith('house'): return True
    return any(b == block and w in n for b, w in LIT)

def window_end(k):
    m = re.search(r'→ (\d+) (Nov|Dec)', mb.B[k]['window'])
    return min(dt.date(2026, MONTHS[m.group(2)], int(m.group(1))), CAP)

HAVE = ' <span style="color:#3f7a22">(have it: place only)</span>'
def fd(d): return f'{d.day} {d.strftime("%b")}'

def clean(n):
    n = re.sub(r'\s*\((wood|front|back)[^)]*\)', '', n).replace(' (make 1 pattern, then 8 more)', ' (1 pattern, then 8)').strip()
    for a, b in (('Stone texture and whitewash', 'Wall texture and white paint'), ('Roof slab with parapet', 'Roof with a low edge'), ('Dry-stone step wall', 'Stacked-stone step wall'),
                 ('Front dry-stone wall', 'Front stacked-stone wall'), ('Power boards and RCCB plug', 'Power boards and safety plug'), ('Boulders, thorn bushes and trough', 'Boulders, thorn bushes and trough')):
        n = n.replace(a, b)
    return n

def pieces():
    out = []; i = 0
    for k in mb.ORDER:
        for (name, size, mats, reuse, steps) in og.O.get(k, []):
            i += 1
            out.append(dict(have=f'{k}{ [x[0] for x in og.O[k]].index(name)+1 }' in pt.AVAIL, no=i, block=k, name=clean(name), crew=crew_of(k, name), lit=is_lit(k, name), due=window_end(k), where=pt.simple(re.split(r'\.\s|;', size)[0][:75])))
    cnt = {}
    for p in out:
        cnt[p['crew']] = cnt.get(p['crew'], 0) + 1; p['no'] = cnt[p['crew']]
    return out

# ---------- shopping rows per crew (no prices) ----------
CRAFT_WORDS = ('figure', 'holy family', 'ox and', 'wool sheep', 'shepherd', 'census', 'donkeys', 'travellers', 'caravan', 'angel', 'wool', 'olive', 'plaque', 'star base', 'polyfill', 'bead', 'gold', 'banner', 'drape', 'tulle', 'chenille', 'wooden beads', 'sleeping', 'props', 'palm', 'market', 'washing', 'dog', 'herbs', 'mirror', 'sign', 'rope', 'sambrani', 'extinguisher', 'glue-gun', 'stitching', 'eyelets', 'tent')
LIGHT_ROW_WORDS = ('curtain track', 'banner hanging', 'fishing line', 'ladder', 'scaffold')
def row_crew(k, name):
    n = name.lower()
    if k == 'H': return 'LIGHTS'
    if any(w in n for w in LIGHT_ROW_WORDS): return 'LIGHTS'
    if k in ('F', 'L', 'M', 'I', 'J'): return 'CRAFT'
    if any(w in n for w in CRAFT_WORDS): return 'CRAFT'
    return 'BUILD'

def shopping(crew):
    rows = []
    for k in mb.ORDER:
        for r in mb.B[k]['rows']:
            if r[0] == 'Total': continue
            if row_crew(k, r[0]) == crew: rows.append((k, pt.simple(re.sub(r'₹\s*[\d,]+', '', r[0])), r[1]))
    return rows

CSS = """@page{size:A4 portrait;margin:9mm}*{box-sizing:border-box}body{margin:0;font:12.5px/1.4 'Segoe UI',Arial,sans-serif;color:#1d1d22}
.pg{page-break-after:always}.pg:last-child{page-break-after:auto}
.head{color:#fff;border-radius:8px;padding:12px 16px}.head h1{margin:0;font-size:34px;letter-spacing:.02em}.head p{margin:2px 0 0;font-size:14px}
.box{border:1px solid #cfc9b8;border-radius:7px;padding:8px 12px;margin-top:9px}.box h2{margin:0 0 5px;font-size:12px;letter-spacing:.07em;text-transform:uppercase;color:#555}
.ppl{display:flex;flex-wrap:wrap;gap:5px}.ppl span{background:#efece3;border-radius:999px;padding:3px 11px;font-weight:600}
table{border-collapse:collapse;width:100%}th,td{border-bottom:1px solid #e3ddcc;padding:4px 6px;text-align:left;vertical-align:top}th{background:#efece3;font-size:11px;text-transform:uppercase;letter-spacing:.05em}
.steps td:first-child{width:78px;font-weight:700;white-space:nowrap}.cols{columns:2;column-gap:14px;font-size:11.5px}.cols div{break-inside:avoid;margin-bottom:2px}
.rules li{margin-bottom:3px}.bx{display:inline-block;width:14px;height:14px;border:1.6px solid #333;border-radius:3px;vertical-align:-2px}
.na{background:#ddd;border-color:#bbb}.small{font-size:11px;color:#555}.board td{padding:3px 5px;font-size:11px}.board td.c{text-align:center;width:44px}.board th{font-size:10px}
.sec td{background:#f4f1e6;font-weight:700}.ck li{list-style:none;margin-left:-18px}.ck li:before{content:'\\2610  '}"""

def head(c):
    d = CREWS[c]; return f'<div class="head" style="background:{d["color"]}"><h1>{c} CREW</h1><p>{html.escape(d["one"])}</p></div>'

def card(c):
    d = CREWS[c]; P = [p for p in pieces() if p['crew'] == c]
    ppl = ''.join(f'<span>{html.escape(x)}</span>' for x in d['people'])
    grp = ''.join(f'<tr><td style="width:150px"><b>{html.escape(a)}</b></td><td>{html.escape(b)}</td></tr>' for a, b in d['groups'])
    stp = ''.join(f'<tr><td>{a}</td><td>{html.escape(b)}</td></tr>' for a, b in d['steps'])
    byb = {}
    for p in P: byb.setdefault(p['block'], []).append(p)
    own = ''.join(f'<div><b>{k}</b> {html.escape(mb.B[k]["name"])}: ' + ', '.join(html.escape(p['name']) + (' (have it)' if p['have'] else '') + (' (lit)' if p['lit'] else '') for p in v) + '</div>' for k, v in byb.items())
    lit_n = sum(1 for p in P if p['lit'])
    p1 = (f'<section class="pg">{head(c)}'
          f'<div class="box"><h2>Your crew</h2><div class="ppl">{ppl}</div><p style="margin:6px 0 0">Crew lead: ________________ &nbsp;&nbsp; Phone: ________________</p><table style="margin-top:6px">{grp}</table></div>'
          f'<div class="box"><h2>Order of work (opening is 24 Dec)</h2><table class="steps">{stp}</table></div>'
          f'<div class="box"><h2>The three ticks on the board</h2><p style="margin:0">Each piece has three boxes. <b>MADE</b> = finished in the workshop. <b>PLACED</b> = installed and dressed on the stage. <b>LIT</b> = its light is fitted and works (grey if the piece has no light). You have <b>{len(P)} pieces</b>, {lit_n} with lights.</p></div>'
          f'<div class="box"><h2>Rules for everyone</h2><ol class="rules" style="margin:0;padding-left:18px"><li>Build, then Craft, then Lights. Never fit a light before the piece is placed.</li><li>Leave a light hole and a 1 ft cable tail where the Lights crew says. Do not drill later.</li><li>Use only the colours on your piece page. No red, bright green, pink or colourful lights. Gold only in the cave, star, path, lamps and the three kings.</li><li>Reuse first: 2023 plywood, figures, lights. Screw, do not nail, so it all comes apart for next year.</li><li>Check-ins: Monday, Thursday and Saturday, 10 minutes. Each lead says only which ticks moved and what is stuck.</li></ol></div>'
          f'<div class="box"><h2>Your pieces</h2><div class="cols">{own}</div></div></section>')
    sh = shopping(c)
    rows = ''.join(f'<tr><td><span class="bx"></span></td><td>{html.escape(n)}</td><td>{html.escape(q)}</td><td>{k}</td></tr>' for k, n, q in sh)
    p2 = (f'<section class="pg">{head(c)}<div class="box"><h2>What to bring: shopping list (tick when bought; no prices here)</h2>'
          f'<table><tr><th></th><th>Item</th><th>Qty</th><th>Block</th></tr>{rows}</table></div>'
          f'<div class="box"><h2>Tools to bring</h2>{html.escape(d["tools"])}</div>'
          f'<div class="box"><h2>If you are stuck or finished early</h2><ul style="margin:0;padding-left:18px"><li>Stuck: tell your lead at once; do not wait for the next check-in.</li><li>Finished early: ask the board which crew is behind and help them. Anything not MADE by 8 Dec gets extra helpers.</li></ul></div></section>')
    return p1 + p2

def checkins():
    out = []; d = dt.date(2026, 12, 3)
    while d <= dt.date(2026, 12, 23):
        if d.weekday() in (0, 3, 5): out.append(fd(d) + ' ' + d.strftime('%a'))
        d += dt.timedelta(days=1)
    return out

def board():
    P = pieces()
    intro = ('<section class="pg"><div class="head" style="background:#2b2a33"><h1>CRIB 2026 BOARD</h1><p>One row per piece. Three ticks each. Opens 24 December.</p></div>'
             '<div class="box"><h2>How to use it</h2><ol class="rules" style="margin:0;padding-left:18px"><li>Find your crew section (BUILD, CRAFT or LIGHTS).</li><li>Tick <b>MADE</b> when the piece is finished in the workshop, <b>PLACED</b> when it is installed and dressed on the stage, <b>LIT</b> when its light works (grey box = no light).</li><li>Leads read the board aloud at each check-in; anything late is marked in the Note column.</li><li>Each piece has its own page (what it looks like, exact size, steps, checks) in the <b>pieces</b> PDF of your crew, in the same order as this board.</li></ol></div>'
             '<div class="box"><h2>Fixed dates</h2><table class="steps"><tr><td>8 Dec</td><td>Stage built, big pieces cut and numbered</td></tr><tr><td>13 Dec</td><td>Everything MADE</td></tr><tr><td>14–17 Dec</td><td>Install and PLACED (stage, hill, houses, rocks, then figures, drape, then lights)</td></tr><tr><td>18–20 Dec</td><td>LIT: lights fitted and aimed; electrician check</td></tr><tr><td>21–23 Dec</td><td>Rehearsal and fixes</td></tr><tr><td>24 Dec</td><td>Open</td></tr></table></div>'
             f'<div class="box"><h2>Check-ins (10 minutes, leads only)</h2><p style="margin:0">{" · ".join(checkins())}</p></div>'
             '<div class="box"><h2>Progress count (fill in each check-in)</h2><table><tr><th>Crew</th><th>Pieces</th><th>MADE</th><th>PLACED</th><th>LIT</th></tr>' +
             ''.join(f'<tr><td><b>{c}</b></td><td>{sum(1 for p in P if p["crew"] == c)}</td><td>___ / {sum(1 for p in P if p["crew"] == c)}</td><td>___ / {sum(1 for p in P if p["crew"] == c)}</td><td>___ / {sum(1 for p in P if p["crew"] == c and p["lit"])}</td></tr>' for c in CREWS) +
             f'<tr><td><b>All</b></td><td>{len(P)}</td><td>___ / {len(P)}</td><td>___ / {len(P)}</td><td>___ / {sum(1 for p in P if p["lit"])}</td></tr></table></div></section>')
    body = intro
    for c in CREWS:
        rows = []; last = None
        for p in [q for q in P if q['crew'] == c]:
            if p['block'] != last:
                rows.append(f'<tr class="sec"><td colspan="8">{p["block"]} · {html.escape(mb.B[p["block"]]["name"])}</td></tr>'); last = p['block']
            lit = '<span class="bx"></span>' if p['lit'] else '<span class="bx na"></span>'
            rows.append(f'<tr><td>{p["no"]}</td><td><b>{html.escape(p["name"])}</b>{HAVE if p["have"] else ""}<div class="small">{html.escape(p["where"])}</div></td><td>{fd(p["due"])}</td><td class="c"><span class="bx"></span></td><td class="c"><span class="bx"></span></td><td class="c">{lit}</td><td style="width:34%"></td></tr>')
        body += (f'<section class="pg">{head(c)}<table class="board" style="margin-top:8px"><tr><th>#</th><th>Piece (and where it goes)</th><th>Made by</th><th>MADE</th><th>PLACED</th><th>LIT</th><th>Note</th></tr>'
                 + ''.join(rows) + '</table></section>')
    return body

def write(name, body):
    hp = os.path.join(OUT, name + '.html')
    open(hp, 'w', encoding='utf8').write(f'<!doctype html><meta charset="utf-8"><title>{name}</title><style>{CSS}</style>{body}')
    mb.pdf(hp, os.path.join(OUT, name + '.pdf')); os.remove(hp)

if __name__ == '__main__':
    for c in CREWS: write('card-' + c.lower(), card(c)); print(c)
    write('board', board()); print('board')
    P = pieces(); print(len(P), {c: sum(1 for p in P if p['crew'] == c) for c in CREWS})
