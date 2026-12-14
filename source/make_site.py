"""Crew website: landing page = top view blueprint; click or hover a block -> its components; each component shows the final picture, exact size, steps and checks.
Run: python source/make_site.py -> 2026/site/index.html (+ img/). Open index.html in a browser; no server needed. No prices on the site."""
import os, sys, json, shutil, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
import make_blocks as mb
import make_views as mv
import object_guide as og
import piece_text as pt
import make_pieces as mp
import make_crews as mcr
import team_pages as tp
import make_lighting as ml

OUT = os.path.join(mb.ROOT, '2026', 'site'); IMG = os.path.join(OUT, 'img'); os.makedirs(IMG, exist_ok=True)
PIC = os.path.join(mb.ROOT, '2026', 'images', 'pieces')

def rgb(k): return 'rgb(%d,%d,%d)' % mb.COL[k]

def piece_data():
    out = []
    for p in mcr.pieces():
        k = p['block']; idx = [mcr.clean(o[0]) for o in og.O[k]].index(p['name']); key = f'{k}{idx+1}'; o = og.O[k][idx]; box = og.BOX[k][idx]
        has_pic = os.path.exists(os.path.join(PIC, key + '.jpg'))
        if has_pic:
            im = Image.open(os.path.join(PIC, key + '.jpg')).convert('RGB'); im.thumbnail((1000, 1000)); im.save(os.path.join(IMG, key + '.jpg'), quality=82)
        dims = None; svg = ''
        if box and not (key in pt.AVAIL):
            w, d, h = box; dims = [['Across (W)', mp.ftin(w)], ['Front to back (D)', mp.ftin(d)]] + ([['Height (H)', mp.ftin(h)]] if h else [])
            svg = tp.box_svg(box, rgb(k)) if any(box) else ''
        checks = ['Measure with a tape: each size within ¼ in (6 mm), or ½ in (12 mm) for rock and plaster.' if dims else None,
                  'Place: its position matches x and y in the "Where" line (x from the left edge, y from the back wall).',
                  'Look: it matches the picture and the "Final piece looks like" text. Show it to your crew lead.']
        if p['lit']: checks.append('Light: a hole and a 1 ft cable tail are left where the Lights crew says; the light works on its switch.')
        out.append(dict(key=key, no=p['no'], name=p['name'], crew=p['crew'], block=k, due=mcr.fd(p['due']), lit=p['lit'], have=key in pt.AVAIL,
                        look=pt.simple(mp.LOOK.get(key, '')), where=pt.simple(o[1]), mats=('None: you already have it.' if key in pt.AVAIL else pt.simple(o[2])),
                        reuse=('Nothing to buy. Check it is clean and not broken.' if key in pt.AVAIL else pt.simple(o[3])),
                        steps=[pt.simple(s) for s in pt.S[key]], dims=dims, checks=[c for c in checks if c], img=(f'img/{key}.jpg' if has_pic else ''), svg=svg, pos=POS[key]))
    return out

def elements():
    skip = {'deck + skirting'}
    out = []
    for e in mv.E:
        if e['name'] in skip or e.get('hidden') or e['kind'] in ('strands',): continue
        out.append(dict(b=e['b'], n=e['name'], k=e['kind'], p=[[round(x, 2), round(y, 2)] for x, y in e['poly']]))
    return out

COLS = {'warm': ('#F2B84B', 'Lamp gold, warm 2200-2700 K'), 'wwhite': ('#FFF1CF', 'Warm white 2700-3000 K (brightest spot)'), 'neutral': ('#F5E6B8', 'Warm-neutral 3500-4000 K'),
        'cool': ('#DCEBFA', 'Cool white 5000 K'), 'mist': ('#AEBBD9', 'Cool white (pond)'), 'indigo': ('#1A2A78', 'Deep indigo (night-blue sheet over a cool-white flood)')}
LB = [('cave glow', 'B', 'on the cave: above the arch 2.3 ft up and behind the manger 1.5 ft up; dimmer knob'), ('manger spot', 'B', '1.8 ft up, aimed at the baby'),
      ('cross-shadow', 'B', '0.8 ft up behind the Holy Family, always on'), ('house room', 'C', 'in the guest-room ceiling, about 4 ft up'),
      ('window lamps', 'G', 'behind each window of houses 1-5'), ('campfire', 'E', 'inside the campfire, 0.3 ft up'), ('far village', 'K', 'on the far-village houses and the three kings'),
      ('field flood', 'E', 'small stand behind a rock, about 0.8 ft up, aimed at the shepherds'), ('angel lamp', 'F', 'clipped to the sheepfold post, about 2 ft up'), ('pond lights', 'N', 'under the clear sheet of the pond')]
def light_data():
    items = []
    for kind, lab, pts in ml.LIGHTS:
        blk, note = next(((b_, n_) for key, b_, n_ in LB if lab.startswith(key)), ('H', ''))
        items.append(dict(b=blk, lab=lab, col=COLS[kind][0], cn=COLS[kind][1], pts=[[round(x, 2), round(y, 2)] for x, y in pts], note=note, tail=blk != 'H'))
    items.append(dict(b='H', lab='path of light (thin warm strip under the sand)', col=COLS['warm'][0], cn=COLS['warm'][1], pts=[[round(x, 2), round(y, 2)] for x, y in ml.PATH], note='3 m strip, 6 in wide, from the front edge to the cave mouth', tail=False, line=True))
    items.append(dict(b='I', lab='star burst light (ceiling)', col=COLS['warm'][0], cn=COLS['warm'][1], pts=[list(ml.STAR)], note='inside the star, about 12 ft up; the spiral strings (3 x 3 m, warm white) run down to the hill', tail=True))
    items.append(dict(b='J', lab='night-sky wash floods x2', col=COLS['indigo'][0], cn=COLS['indigo'][1], pts=[[round(x, 2), round(y, 2)] for x, y in ml.WASH], note='small stands on the upper level, hidden behind a rock, aimed up at the banners', tail=False))
    leads = [[[round(x, 2), round(y, 2)] for x, y in pts] for nm, pts in ml.TRUNKS]
    return dict(items=items, leads=leads, hatch=dict(A=list(ml.DBOX), B=list(ml.HATCH_B), C=list(ml.HATCH_C)), socket=list(ml.SOCKET))

def P(*pts, r=0.4): return [[round(x - r, 2), round(y - r, 2), round(x + r, 2), round(y + r, 2)] for x, y in pts]
POS = {
 'A1': [[0, 0, 4.5, 4.5], [4.5, 0, 9, 4.5]], 'A2': [[0, 4.35, 9, 4.65]], 'A3': [[0, 0.2, 1.2, 1.0], [1, 3.6, 2, 4.4], [0, 15, 1, 16]], 'A4': [[0, 15.85, 9, 16.1], [-0.15, 0, 0.1, 16]], 'A5': [[0, 0, 9, 16]],
 'B1': [[2, 1.7, 9, 9.9]], 'B2': [[2, 1.7, 9, 9.9]], 'B3': [[2.0, 5.3, 6.8, 9.5]], 'B4': [[4.1, 7.2, 5.0, 7.8]], 'B5': [[3.6, 8.0, 3.9, 8.3]], 'B6': [[2.7, 6.2, 5.9, 8.8]], 'B7': [[4.6, 6.0, 5.8, 6.8]],
 'C1': [[3.0, 4.2, 7.4, 8.1]], 'C2': [[3.2, 6.0, 3.6, 6.4], [6.8, 6.0, 7.2, 6.4]], 'C3': [[3.0, 4.2, 7.4, 8.1]], 'C4': [[3.0, 4.2, 7.4, 8.1]], 'C5': [[3.0, 4.2, 7.4, 8.1]], 'C6': [[2.6, 8.2, 3.6, 9.4]], 'C7': [[3.0, 4.2, 7.4, 8.1]],
 'E1': [[0, 4.35, 9, 4.65]], 'E2': [[0.4, 1.75, 2.4, 3.05]], 'E3': [[2.5, 0.5, 3.5, 1.5]], 'E4': [[0, 0, 2.6, 9.6]], 'E5': [[0.85, 8.15, 1.15, 8.45]], 'E6': [[0, 6.3, 1.55, 6.55]], 'E7': [[0.05, 4.6, 0.95, 5.35]],
 'E8': [[0.1, 4.5, 2.2, 9.2]], 'E9': [[1.95, 9.25, 2.55, 9.85]], 'E10': [[0.2, 5.6, 1.6, 8.3]], 'E11': [[0.3, 4.8, 1.8, 9.6]],
 'F1': [[0.4, 1.0, 2.8, 4.0]], 'F2': [[1.45, 2.25, 1.75, 2.55]], 'F3': [[0.4, 1.0, 2.8, 4.0]],
 'G1': [[7.35, 14, 9, 16]], 'G2': [[7.5, 12.4, 9, 13.9]], 'G3': [[7.6, 11, 9, 12.3]], 'G4': [[7.8, 9.9, 9, 10.9]], 'G5': [[8, 9.15, 9, 9.85]], 'G6': [[6, 9.2, 7.55, 16]], 'G7': [[5.15, 10.75, 6.05, 11.65]],
 'G8': [[4.4, 12.4, 5.8, 13.4]], 'G9': [[3.9, 10.4, 5.0, 11.0]], 'G10': [[5.3, 14.7, 5.95, 15.55]], 'G11': [[6.15, 9.15, 6.85, 9.85]], 'G12': [[4.7, 11.5, 5.0, 11.9]],
 'H1': [[0, 0.2, 1.2, 1.0]], 'H2': [[0.2, 0, 0.45, 16], [0, 0.3, 9, 0.55], [8.6, 0, 8.85, 16]],
 'H3': P((3.7, 8.3), (4.7, 7.0), (4.3, 7.6), (5.1, 6.7), (5.4, 6.0), (1.0, 8.3), (7.5, 15), (7.8, 10.4), (2.9, 11.2), (8.2, 7), r=0.35),
 'H4': P((1.6, 6.4), (2.9, 8.6), (2.0, 0.8), (8.3, 2.0), (1.8, 2.3), (0.9, 11.2), (1.4, 12.4), r=0.4),
 'I1': [[7.3, 0.7, 8.3, 1.7]], 'I2': [[7.0, 0.4, 8.6, 2.0]], 'I3': P((7.8, 1.2), (7.3, 2.2), (6.8, 3.2), (6.4, 4.2), (6.0, 4.9), r=0.45), 'I4': P((7.3, 2.2), (6.8, 3.2), (6.4, 4.2), (6.0, 4.9), r=0.45),
 'I5': P((7.8, 1.2), (6.9, 2.8), (6.1, 4.6), (5.4, 6.2), r=0.3), 'I6': P((7.8, 1.2), (6.8, 3.0), (6.0, 4.9), r=0.4),
 'J1': [[0, -0.1, 9, 0.1], [8.9, 0, 9.1, 16]], 'J2': [[0, -0.15, 9, 0.15]], 'J3': [[8.85, 0, 9.15, 16]],
 'K1': [[7.8, 5.2, 8.6, 9.0]], 'K2': [[7.8, 5.2, 8.6, 9.0]], 'K3': [[8.7, 5.4, 9.0, 8.4]], 'K4': [[8.7, 5.4, 9.0, 8.4]],
 'L1': [[0.4, 14.0, 1.0, 14.6], [3.4, 12.0, 4.0, 12.6]], 'L2': [[3.2, 15.5, 5.2, 15.9]], 'L3': [[-3.5, 18.5, -2.5, 19.5], [-1.3, 15.2, 0.7, 17.3]],
 'M1': [[-7.0, 18.5, -5.0, 19.5]], 'M2': [[-5.0, 19.6, -4.3, 20.4]],
 'N1': [[0, 13.6, 1.7, 16]], 'N2': [[2.5, 14.9, 3.1, 15.4]], 'N3': [[3.4, 14.6, 5.25, 14.9]], 'N4': [[0.35, 10.3, 1.95, 13.3]], 'N5': [[3.0, 14.6, 6.0, 16.0]],
}

def labels():
    out = {}
    for b in 'ABCEFGHIJKLM':
        pts = []
        for e in mv.E:
            if e['b'] != b or e.get('hidden') or e['kind'] in ('spiral', 'strands', 'flat'): continue
            xs = [q[0] for q in e['poly']]; ys = [q[1] for q in e['poly']]; pts.append(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2))
        if b == 'A': pts = [(4.5, 13.2)]
        if b == 'H': pts = [(2.9, 11.6)]
        if b == 'I': pts = [mv.HANG]
        if b == 'J': pts = [(4.5, 0.1)]
        if b == 'B': pts = [mv.C]
        if pts: out[b] = [round(sum(p[0] for p in pts) / len(pts), 2), round(sum(p[1] for p in pts) / len(pts), 2)]
    return out

def blocks():
    out = {}
    for k in mb.ORDER:
        b = mb.B[k]
        out[k] = dict(name=mv.NAMES[k], color=rgb(k), team=b['team'], window=b['window'], where=pt.simple(b['where']), hands=b['hands'], done=b['done'], before=[mcr.nop(x) if hasattr(mcr, 'nop') else x for x in b['before']])
    return out

PAGE = r'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Crib 2026 · That Night in Bethlehem · build site</title>
<style>
:root{--bg:#f6f4ee;--panel:#fffdf8;--fg:#25242b;--mute:#5d5b66;--line:#d9d4c6;--acc:#8a5a12;--chip:#ece7d8}
@media (prefers-color-scheme:dark){:root{--bg:#17171c;--panel:#202027;--fg:#ebe8df;--mute:#a4a1ad;--line:#3a3a45;--acc:#e0a64a;--chip:#2c2c36}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.5 'Segoe UI',Arial,sans-serif}
header{padding:14px 18px;border-bottom:1px solid var(--line);display:flex;gap:14px;align-items:center;flex-wrap:wrap}
header h1{margin:0;font-size:20px}header a{color:var(--acc);text-decoration:none;font-weight:600}header .sp{flex:1}
input[type=search]{padding:8px 12px;border:1px solid var(--line);border-radius:999px;background:var(--panel);color:var(--fg);min-width:200px;font:inherit}
main{max-width:1280px;margin:0 auto;padding:14px 18px 40px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:14px 16px}
.chips{display:flex;gap:6px;flex-wrap:wrap;margin:8px 0}.chip{background:var(--chip);border-radius:999px;padding:3px 12px;font-size:13px;border:0;color:var(--fg);cursor:pointer;font:inherit;font-size:13px}.chip.on{outline:2px solid var(--acc)}
.land{display:grid;grid-template-columns:minmax(300px,1.1fr) 1fr;gap:16px}@media(max-width:860px){.land,.blk{grid-template-columns:1fr!important}}
svg.top{width:100%;height:auto;background:var(--panel);border:1px solid var(--line);border-radius:12px}
.poly{stroke:#333;stroke-width:.04;opacity:.78;cursor:pointer;transition:opacity .15s}.poly.dim{opacity:.18}.poly.hl{opacity:1;stroke-width:.09}
.lab{font:700 .8px 'Segoe UI';text-anchor:middle;paint-order:stroke;stroke:#fff;stroke-width:.2;fill:#111;pointer-events:none}
#tip{position:fixed;pointer-events:none;background:#222;color:#fff;padding:6px 10px;border-radius:8px;font-size:13px;display:none;z-index:9;max-width:260px}
.legend{display:grid;grid-template-columns:1fr 1fr;gap:6px 12px}@media(max-width:560px){.legend{grid-template-columns:1fr}}
.legend a{display:flex;gap:8px;align-items:center;text-decoration:none;color:var(--fg);padding:6px 8px;border:1px solid var(--line);border-radius:8px;background:var(--panel)}.legend i{width:16px;height:16px;border-radius:4px;border:1px solid #0004;flex:none}.legend small{color:var(--mute)}
.blk{display:grid;grid-template-columns:340px 1fr;gap:16px}
.menu{display:flex;flex-direction:column;gap:6px}details>summary{list-style:none}.fbt td,.fbt th{font-size:14px;padding:4px 6px}details>summary::-webkit-details-marker{display:none}.mi{display:flex;gap:10px;align-items:center;padding:8px 10px;border:1px solid var(--line);border-radius:10px;background:var(--panel);cursor:pointer}.mi:hover,.mi.on{outline:2px solid var(--acc)}.mi img{width:54px;height:40px;object-fit:cover;border-radius:6px;background:var(--chip)}.mi .ph{width:54px;height:40px;border-radius:6px;background:var(--chip);flex:none}.mi b{display:block;font-size:14px;line-height:1.25}.mi small{color:var(--mute)}
.det h2{margin:.1em 0 .2em;font-size:24px}.pic{width:100%;max-height:430px;object-fit:contain;border-radius:10px;border:1px solid var(--line);background:#fff}
.have{background:#e7f3df;border:1px solid #5b8a3c;color:#25401a;border-radius:10px;padding:8px 12px;font-weight:700;margin:8px 0}
table{border-collapse:collapse;width:100%}td,th{border-bottom:1px solid var(--line);padding:5px 8px;text-align:left}td:first-child{font-weight:700;width:150px}
ol.st{padding-left:24px}ol.st li{margin-bottom:8px;font-size:17px}ul.ck{list-style:none;padding:0}ul.ck li:before{content:'\2610  '}
h3{margin:16px 0 4px;font-size:13px;letter-spacing:.07em;text-transform:uppercase;color:var(--mute)}
.mini{max-width:360px}.crew{display:inline-block;border-radius:999px;padding:2px 10px;color:#fff;font-size:12px;font-weight:700}
.empty{color:var(--mute);padding:30px 6px}
@media(max-width:700px){body{font-size:17px}main{padding:10px 12px 30px}header{padding:10px 12px;gap:8px}header h1{font-size:18px;flex-basis:100%}input[type=search]{flex:1;min-width:0}
.chip,button.chip{padding:9px 14px;font-size:15px;min-height:40px;display:inline-flex;align-items:center}.legend a{padding:10px}.mi{padding:10px}.mi img,.mi .ph{width:64px;height:48px}.mi b{font-size:16px}
.blk>div:first-child .mini{display:none}.menu{display:grid;grid-template-columns:1fr 1fr;gap:8px}.mi{flex-direction:column;align-items:flex-start}.mi img,.mi .ph{width:100%;height:84px}
td:first-child{width:105px}.det h2{font-size:22px}ol.st li{font-size:17px}.det .mini{max-width:280px}.mini{max-width:none}.card{padding:12px}#qres .card{left:12px!important;right:12px!important;top:104px!important;min-width:0!important}}
@media(max-width:700px){.fbt td:first-child{width:52px}.fbt img{max-width:48px!important;max-height:40px!important}.fbt td:nth-child(2),.fbt td:nth-child(4){white-space:nowrap}.fbt td,.fbt th{font-size:13px;padding:3px 4px}}</style></head><body>
<header><h1>Crib 2026 · That Night in Bethlehem</h1><a href="#">Top view</a><a href="#gallery">All pictures</a><a href="#boards">Foam boards</a><span class="sp"></span><input type="search" id="q" placeholder="Search a piece (cave, house, angel...)"><div id="qres"></div></header>
<main id="app"></main><div id="tip"></div>
<script>
const D=__DATA__;
const CREWC={BUILD:'#b9711f',CRAFT:'#7a3fb3',LIGHTS:'#a98200'};
const app=document.getElementById('app'),tip=document.getElementById('tip');
const byBlock={};D.pieces.forEach(p=>(byBlock[p.block]=byBlock[p.block]||[]).push(p));
function esc(s){return String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]))}
function topSVG(hl,clickable,hi){
  const wide=!(innerWidth<700)||(hi&&hi.some(r=>r[0]<-1||r[3]>16.6));const X0=wide?-8.5:-2,Y0=wide?-2:-1.6,W=wide?19.5:13,H=wide?23.5:18.9;let s=`<svg class="top" viewBox="${X0} ${Y0} ${W} ${H}">`;
  s+=`<rect x="-6.5" y="17" width="13" height="5" fill="#0000" /><rect x="0" y="0" width="9" height="16" fill="#e9d3a2" stroke="#222" stroke-width=".1"/>`;
  s+=`<rect x="0" y="0" width="9" height="4.5" fill="#d0ab6a" opacity=".9"/><line x1="0" y1="4.5" x2="9" y2="4.5" stroke="#6b5a36" stroke-width=".12" stroke-dasharray=".5 .3"/>`;
  s+=`<rect x="-.25" y="-.25" width="9.5" height=".25" fill="#2f3f90"/><rect x="9" y="-.25" width=".25" height="16.25" fill="#2f3f90"/>`;
  for(let i=0;i<=9;i++)s+=`<line x1="${i}" y1="0" x2="${i}" y2="16" stroke="#0001" stroke-width=".03"/><text x="${i}" y="-.35" font-size=".5" text-anchor="middle" fill="#666">${i}</text>`;
  for(let j=0;j<=16;j++)s+=`<line x1="0" y1="${j}" x2="9" y2="${j}" stroke="#0001" stroke-width=".03"/><text x="-.3" y="${j+.18}" font-size=".5" text-anchor="end" fill="#666">${j}</text>`;
  s+=`<text x="4.5" y="16.9" font-size=".6" text-anchor="middle" fill="#555">FRONT 9 ft (public side)</text><text x="-1.4" y="8" font-size=".6" text-anchor="middle" fill="#555" transform="rotate(-90 -1.4 8)">LEFT 16 ft</text>`;
  s+=`<line x1="0" y1="16" x2="9" y2="16" stroke="#111" stroke-width=".18"/><line x1="0" y1="0" x2="0" y2="16" stroke="#111" stroke-width=".18"/>`;
  D.els.forEach(e=>{const c=D.blocks[e.b]?D.blocks[e.b].color:'#999';const cls='poly'+(hl&&hl!==e.b?' dim':'')+(hl===e.b?' hl':'');
    if(e.k==='spiral'){s+=`<line class="${cls}" data-b="${e.b}" data-n="${esc(e.n)}" x1="${e.p[0][0]}" y1="${e.p[0][1]}" x2="${e.p[1][0]}" y2="${e.p[1][1]}" stroke="${c}" stroke-width=".35" stroke-dasharray=".2 .3"/>`;return}
    if(e.k==='star'){const cx=e.p.reduce((a,q)=>a+q[0],0)/e.p.length,cy=e.p.reduce((a,q)=>a+q[1],0)/e.p.length;s+=`<circle class="${cls}" data-b="${e.b}" data-n="${esc(e.n)}" cx="${cx}" cy="${cy}" r=".6" fill="${c}"/>`;return}
    s+=`<polygon class="${cls}" data-b="${e.b}" data-n="${esc(e.n)}" points="${e.p.map(q=>q.join(',')).join(' ')}" fill="${c}"/>`});
  Object.entries(D.labels).forEach(([b,q])=>{if(!hl||hl===b)s+=`<text class="lab" x="${q[0]}" y="${q[1]+.28}">${b}</text>`});
  if(hi)hi.forEach(r=>{s+=`<rect x="${r[0]}" y="${r[1]}" width="${r[2]-r[0]}" height="${r[3]-r[1]}" fill="#e5191e" fill-opacity=".4" stroke="#e5191e" stroke-width=".14"/>`});
  if(window.PON&&!hi)D.pieces.forEach(p=>{if(hl&&p.block!==hl)return;const r=p.pos[0],cx=(r[0]+r[2])/2,cy=(r[1]+r[3])/2;s+=`<g class="pin" data-k="${p.key}" data-b="${p.block}" style="cursor:pointer"><circle cx="${cx}" cy="${cy}" r=".42" fill="${p.img?'#fff':'#ffe9a8'}" stroke="#222" stroke-width=".07"/><text x="${cx}" y="${cy+.15}" font-size=".38" font-weight="700" text-anchor="middle" fill="#111" style="pointer-events:none">${p.key}</text></g>`});
  if(window.LON){const L=D.lights;L.leads.forEach(l=>{s+=`<polyline points="${l.map(q=>q.join(',')).join(' ')}" fill="none" stroke="#444" stroke-width=".12" stroke-dasharray=".4 .25" opacity=".8"/>`});
    L.items.forEach(it=>{const dim=hl&&hl!==it.b;if(it.line){s+=`<polyline class="lt" data-i="${esc(it.lab)}" data-c="${esc(it.cn)}" data-b="${it.b}" points="${it.pts.map(q=>q.join(',')).join(' ')}" fill="none" stroke="${it.col}" stroke-width=".35" stroke-linecap="round" opacity="${dim?.25:1}"/>`;return}
      it.pts.forEach(q=>{s+=`<circle class="lt" data-i="${esc(it.lab)}" data-c="${esc(it.cn)}" data-b="${it.b}" cx="${q[0]}" cy="${q[1]}" r=".3" fill="${it.col}" stroke="#222" stroke-width=".07" opacity="${dim?.25:1}"/>`})});
    Object.entries(L.hatch).forEach(([n,q])=>{s+=`<rect x="${q[0]-.45}" y="${q[1]-.35}" width=".9" height=".7" fill="#fff2c8" stroke="#a8322c" stroke-width=".09" stroke-dasharray=".2 .12"/><text x="${q[0]}" y="${q[1]+.2}" font-size=".55" font-weight="700" text-anchor="middle" fill="#a8322c">${n}</text>`});
    s+=`<circle cx="-.4" cy="-.4" r=".3" fill="#a8322c"/><text x="-.8" y="-.75" font-size=".5" fill="#a8322c" text-anchor="end">church socket</text>`}
  if(wide)s+=`<circle cx="-3" cy="19" r=".45" fill="#a8322c"/><text x="-2.3" y="19.2" font-size=".55" fill="#a8322c">V: public spot</text>`;
  s+=`</svg>`;return s}
function wireLights(root){root.querySelectorAll('.lt').forEach(el=>{el.addEventListener('mousemove',ev=>{tip.style.display='block';tip.style.left=(ev.clientX+14)+'px';tip.style.top=(ev.clientY+14)+'px';tip.innerHTML=`<b>Light: ${esc(el.dataset.i)}</b><br>${esc(el.dataset.c)}<br>Block ${el.dataset.b}`});el.addEventListener('mouseleave',()=>{tip.style.display='none'})})}
function lightsBtn(){return `<button class="chip ${window.LON?'on':''}" onclick="toggleLights()">${window.LON?'Hide lights':'Show lights'}</button>`}
function toggleLights(){window.LON=!window.LON;route()}
function lightsCard(k){const it=D.lights.items.filter(i=>i.b===k);if(!it.length)return '';return `<details class="card" style="margin:10px 0"><summary style="cursor:pointer;font-weight:700">Lights in this block (${it.length}): tap to open</summary><p style="margin:6px 0">The Lights crew fits them. Leave a hole and a 1 ft cable tail.</p>${it.map(i=>`<div style="display:flex;gap:8px;align-items:flex-start;margin:6px 0"><i style="width:16px;height:16px;border-radius:50%;background:${i.col};border:1px solid #222;flex:none;margin-top:4px"></i><div><b>${esc(i.lab)}</b> <small style="color:var(--mute)">(${esc(i.cn)})</small><br>${esc(i.note)}<br><small style="color:var(--mute)">${i.pts.map(q=>'x '+q[0]+', y '+q[1]).join(' · ')}</small></div></div>`).join('')}<small style="color:var(--mute)">Show lights on the top view to see where they are. A, B, C are the hatches: A holds the power boards (back-left), B the field junction, C the front-left junction.</small></details>`}
function wirePins(root){root.querySelectorAll('.pin').forEach(el=>{const p=D.pieces.find(x=>x.key===el.dataset.k);el.addEventListener('mousemove',ev=>{tip.style.display='block';tip.style.left=(ev.clientX+14)+'px';tip.style.top=(ev.clientY+14)+'px';tip.innerHTML=(p.img?`<img src="${p.img}" style="width:170px;border-radius:6px;display:block;margin-bottom:4px">`:'')+`<b>${p.key} · ${esc(p.name)}</b><br>${p.crew}`});el.addEventListener('mouseleave',()=>{tip.style.display='none'});el.addEventListener('click',()=>{location.hash='#'+p.block+'/'+p.key})})}
function piecesBtn(){return `<button class="chip ${window.PON?'on':''}" onclick="togglePins()">${window.PON?'Hide pieces':'Show pieces'}</button>`}
function togglePins(){window.PON=!window.PON;route()}
function gallery(){const rows=Object.entries(D.blocks).map(([k,b])=>{const ps=byBlock[k]||[];return `<h2 style="margin:22px 0 8px"><span class="chip" style="background:${b.color};color:#fff">${k}</span> ${esc(b.name)} <small style="color:var(--mute);font-size:14px">${esc(b.team)}</small></h2><div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:10px">${ps.map(p=>{const r=p.pos[0];return `<a href="#${k}/${p.key}" style="text-decoration:none;color:inherit" class="card"><div style="height:130px;background:var(--chip);border-radius:8px;overflow:hidden">${p.img?`<img src="${p.img}" style="width:100%;height:100%;object-fit:cover">`:''}</div><b>${p.key} · ${esc(p.name)}</b><br><small style="color:var(--mute)">${p.crew}${p.have?' · have it':''} · on the stage at x ${r[0]} to ${r[2]}, y ${r[1]} to ${r[3]}</small></a>`}).join('')}</div>`}).join('');app.innerHTML=`<h1 style="margin:.2em 0">All pictures, by block</h1><p class="empty" style="padding:0">Each picture is the finished piece. Open one to see exactly where it goes on the stage plan.</p>${rows}`}
function wireTop(root,onClick){wireLights(root);wirePins(root);root.querySelectorAll('.poly').forEach(el=>{
  el.addEventListener('mousemove',ev=>{tip.style.display='block';tip.style.left=(ev.clientX+14)+'px';tip.style.top=(ev.clientY+14)+'px';const b=el.dataset.b;tip.innerHTML=`<b>${b} · ${esc(D.blocks[b].name)}</b><br>${esc(el.dataset.n)}<br><span style="opacity:.8">${esc(D.blocks[b].team)}</span>`;
    root.querySelectorAll('.poly').forEach(o=>{o.classList.toggle('dim',o.dataset.b!==b);o.classList.toggle('hl',o.dataset.b===b)})});
  el.addEventListener('mouseleave',()=>{tip.style.display='none';root.querySelectorAll('.poly').forEach(o=>o.classList.remove('dim','hl'))});
  if(onClick)el.addEventListener('click',()=>{location.hash='#'+el.dataset.b})})}
function home(){
  let leg=Object.entries(D.blocks).map(([k,b])=>`<a href="#${k}"><i style="background:${b.color}"></i><div><b>${k} · ${esc(b.name)}</b><br><small>${(byBlock[k]||[]).length} pieces · ${esc(b.team.split(':')[0])}</small></div></a>`).join('');
  app.innerHTML=`<div class="land"><div><div class="chips">${piecesBtn()}${lightsBtn()}<a class="chip" href="#gallery" style="text-decoration:none">All pictures</a></div>${topSVG(null,true)}<p class="empty" style="padding:6px 2px">Top view of the stage (the mirror M and the public spot V stand on the church floor to the left and in front; see their pages): 9 ft wide × 16 ft long. Hover a part to see what it is. Click it to open its block. Press Show lights to see every light, its colour and the thin 12 V leads.</p></div>
  <div><div class="card"><h2 style="margin:0 0 6px">Pick your block</h2><div class="legend">${leg}</div></div>
  <div class="card" style="margin-top:12px"><h3 style="margin-top:0">The finished crib</h3><img class="pic" src="img/final-3q.jpg" onerror="this.style.display='none'"><p class="empty" style="padding:6px 0 0">Back wall at the top of the plan. The step (dashed line) is 11.5 ft from the front; the back 4.5 ft is raised 1.5 ft.</p></div></div></div>`;
  wireTop(app,true)}
const FB=D.boards||null,BPK={};if(FB)FB.teams.forEach(t=>t.pieces.forEach(pc=>BPK[pc.key]={team:t,pc}));
function partsTable(pc){return `<div style="overflow-x:auto"><table class="fbt"><tr><th></th><th>Label</th><th>Part</th><th>Size (in)</th><th>Make</th><th>Board</th></tr>${pc.parts.map(x=>`<tr><td><img src="${x.thumb}" style="max-width:90px;max-height:60px" loading="lazy"></td><td><b>${x.label}</b></td><td>${esc(x.part)}</td><td>${x.w} × ${x.h}</td><td>${x.qty}</td><td>${x.boards.join(', ')}</td></tr>`).join('')}</table></div>`}
function boardsPage(team){if(!FB){app.innerHTML='<p>No foam-board kit yet.</p>';return}
  const dl=`<div class="chips"><a class="chip" href="${FB.base}foam-board-print-files.zip">All ${FB.total} print files (zip, for the print shop)</a><a class="chip" href="${FB.base}print-shop-order.pdf">Print-shop order (1 page)</a><a class="chip" href="${FB.base}foam-board-pack.pdf">Full kit pack (PDF)</a>${FB.teams.map(t=>`<a class="chip" href="${FB.base}${t.code}-${t.name.replace(' ','-')}-pack.pdf">${esc(t.name)} pack</a>`).join('')}</div>`;
  const bl=FB.boards.map(b=>`<a class="card" href="${FB.base}${b.file}" style="text-decoration:none;color:inherit"><img src="${b.preview}" style="width:100%;border-radius:6px" loading="lazy"><b>${b.id}</b> · ${b.kind==='shared'?'shared: ':''}${esc(b.teams.join(', '))}<br><small style="color:var(--mute)">${b.used} % of the board becomes parts · tap to open the full-size print file</small></a>`).join('');
  const ts=FB.teams.map(t=>`<section id="fb-${t.code}" style="margin-top:26px"><h2 style="margin:0 0 6px"><span class="chip" style="background:${t.colour};color:#fff">${esc(t.name)}</span> ${esc(t.people)} <small style="color:var(--mute)">blocks ${esc(t.blocks)} · ${t.count} parts on ${t.boards.length} board${t.boards.length>1?'s':''}</small></h2>
   ${t.boards.filter(b=>b.shared).map(b=>`<p class="empty" style="padding:0">Board ${b.id}: ${esc(b.note)}</p>`).join('')}
   ${t.pieces.map(pc=>`<details class="card" style="margin:8px 0"><summary style="cursor:pointer"><b>${pc.key} · ${esc(pc.name)}</b> <small style="color:var(--mute)">${pc.parts.reduce((a,x)=>a+x.qty,0)} parts · boards ${[...new Set(pc.parts.flatMap(x=>x.boards))].join(', ')}</small></summary>${partsTable(pc)}<h3>Steps</h3><ol class="st">${pc.steps.map(x=>`<li>${esc(x)}</li>`).join('')}</ol><h3>Check</h3><ul class="ck">${pc.check.map(x=>`<li>${esc(x)}</li>`).join('')}</ul></details>`).join('')}</section>`).join('');
  app.innerHTML=`<h1 style="margin:.2em 0">Foam-board kit: print, cut, glue</h1>
  <div class="card"><p style="margin-top:0"><b>${FB.total} boards</b> of ${esc(FB.board)}, printed full size with the stone, plaster, wood and water already on them. ${FB.area} % of the board area becomes parts: hidden backs are left open, thin strips share their cut lines, stair sides and triangles are cut in pairs, small parts sit inside the cave arch.</p>
  <p><b>Lines:</b> solid black = cut · dashed black = cut out (windows, arch) · blue = cut halfway and fold. Write each label on the back in pencil before cutting. White parts are hidden inside.</p>
  <p style="margin-bottom:0"><b>Shared boards (S):</b> cut them with the teams together; each part's label starts with its team name and has a square in the team colour. Hatch lids, plaque, mirror, signs, star and lights are not on foam board.</p>${dl}</div>
  <h2 style="margin:22px 0 8px">The ${FB.total} boards</h2><div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:12px">${bl}</div>${ts}`;
  if(team){const e=document.getElementById('fb-'+team);if(e)setTimeout(()=>e.scrollIntoView(),50)}}
function fbCard(key){const r=BPK[key];if(!r)return '';return `<h3>Foam-board parts (${esc(r.team.name)})</h3><p>Cut from board ${[...new Set(r.pc.parts.flatMap(x=>x.boards))].join(', ')}. <a href="#boards/${r.team.code}" style="color:var(--acc)">Open the foam-board kit</a></p>${partsTable(r.pc)}<ol class="st">${r.pc.steps.map(x=>`<li>${esc(x)}</li>`).join('')}</ol>`}
function pieceDetail(p){
  const crew=`<span class="crew" style="background:${CREWC[p.crew]}">${p.crew}</span>`;
  let h=`<div class="det"><div>${crew} <span class="chip">${p.key}</span> <span class="chip">made by ${esc(p.due)}</span> ${p.lit?'<span class="chip">has a light</span>':''}</div><h2>${esc(p.name)}</h2>`;
  if(p.have)h+=`<div class="have">ALREADY AVAILABLE. Do not make it. Do not buy it. Only place it.</div>`;
  h+=`<h3>Where it goes on the stage (red)</h3><div class="mini">${topSVG(p.block,false,p.pos)}</div>`;
  h+=p.img?`<img class="pic" src="${p.img}" alt="${esc(p.name)}">`:(p.svg?`<div class="card" style="max-width:340px">${p.svg}</div>`:'');
  h+=`<h3>The final piece looks like</h3><p>${esc(p.look)}</p>`;
  if(p.dims)h+=`<h3>Exact size</h3><table>${p.dims.map(r=>`<tr><td>${r[0]}</td><td>${esc(r[1])}</td></tr>`).join('')}</table>`;
  h+=`<h3>Where it goes (x from the left edge, y from the back wall, feet)</h3><p>${esc(p.where)}</p>`;
  h+=`<h3>Materials</h3><p>${esc(p.mats)}</p><h3>Save money</h3><p>${esc(p.reuse)}</p>`;
  h+=fbCard(p.key);
  h+=`<h3>Steps: do these in order</h3><ol class="st">${p.steps.map(s=>`<li>${esc(s)}</li>`).join('')}</ol>`;
  h+=`<h3>Check before you tick MADE</h3><ul class="ck">${p.checks.map(c=>`<li>${esc(c)}</li>`).join('')}</ul></div>`;return h}
function block(k,pin){
  const b=D.blocks[k];if(!b){home();return}const ps=byBlock[k]||[];let pinned=pin&&ps.find(p=>p.key===pin)?pin:(ps[0]&&ps[0].key);let shown=pinned;
  app.innerHTML=`<p><a href="#" style="color:var(--acc)">← Top view</a></p><div class="chips"><span class="chip" style="background:${b.color};color:#fff">${k}</span><span class="chip">${esc(b.team)}</span><span class="chip">build ${esc(b.window)}</span>${FB&&FB.teams.some(t=>t.pieces.some(pc=>pc.key[0]===k))?`<a class="chip" href="#boards/${FB.teams.find(t=>t.pieces.some(pc=>pc.key[0]===k)).code}" style="text-decoration:none">Foam-board parts</a>`:''}</div><h1 style="margin:.1em 0">${esc(b.name)}</h1>
  <p>${esc(b.where)}</p>${lightsCard(k)}<div class="blk"><div><div class="menu" id="menu">${ps.map(p=>`<div class="mi" data-k="${p.key}">${p.img?`<img src="${p.img}" alt="">`:'<div class="ph"></div>'}<div><b>${esc(p.name)}</b><small>${p.crew}${p.have?' · have it':''}${p.lit?' · light':''}</small></div></div>`).join('')}</div>
  <div class="mini" style="margin-top:14px"><div class="chips">${piecesBtn()}${lightsBtn()}</div>${topSVG(k,false)}</div></div><div class="card" id="det"></div></div>`;
  const det=document.getElementById('det');
  function show(key){shown=key;const p=ps.find(x=>x.key===key);det.innerHTML=p?pieceDetail(p):'';document.querySelectorAll('.mi').forEach(m=>m.classList.toggle('on',m.dataset.k===key))}
  show(pinned);
  document.querySelectorAll('.mi').forEach(m=>{m.addEventListener('mouseenter',()=>show(m.dataset.k));m.addEventListener('click',()=>{pinned=m.dataset.k;history.replaceState(null,'','#'+k+'/'+pinned);show(pinned);if(innerWidth<860)det.scrollIntoView({behavior:'smooth'})})});
  document.getElementById('menu').addEventListener('mouseleave',()=>show(pinned))}
function route(){const h=location.hash.slice(1);window.scrollTo(0,0);if(!h)return home();if(h==='gallery')return gallery();if(h.startsWith('boards'))return boardsPage(h.split('/')[1]);const [k,p]=h.split('/');block(k,p)}
addEventListener('hashchange',route);route();
const q=document.getElementById('q'),qr=document.getElementById('qres');
q.addEventListener('input',()=>{const t=q.value.trim().toLowerCase();if(t.length<2){qr.innerHTML='';return}
  const r=D.pieces.filter(p=>p.name.toLowerCase().includes(t)||p.look.toLowerCase().includes(t)).slice(0,8);
  qr.innerHTML=`<div class="card" style="position:absolute;right:18px;top:60px;z-index:5;min-width:260px">${r.map(p=>`<div><a href="#${p.block}/${p.key}" style="color:var(--acc)" onclick="q.value='';qr.innerHTML=''">${p.key} · ${esc(p.name)}</a></div>`).join('')||'No match'}</div>`});
</script></body></html>'''

def board_data():
    """Foam-board kit from make_boards.py: previews copied into the site, print files linked from ../boards/."""
    src = os.path.join(mb.ROOT, '2026', 'boards'); jf = os.path.join(src, 'boards.json')
    if not os.path.exists(jf): return None
    import shutil
    b = json.load(open(jf, encoding='utf8')); dst = os.path.join(OUT, 'boards')
    shutil.rmtree(dst, ignore_errors=True); shutil.copytree(os.path.join(src, 'preview'), dst)
    fix = lambda pth: 'boards/' + pth[len('preview/'):] if pth.startswith('preview/') else pth
    for bd in b['boards']: bd['preview'] = fix(bd['preview'])
    for t in b['teams']:
        for bd in t['boards']: bd['preview'] = fix(bd['preview'])
        for pc in t['pieces']:
            for x in pc['parts']: x['thumb'] = fix(x['thumb'])
    return dict(base='../boards/', total=b['total'], area=b['area_used'], board=b['board'], boards=b['boards'], teams=b['teams'])

def main():
    if os.path.exists(os.path.join(mb.ROOT, '2026', 'images', 'generated', 'crib-final-lit.jpg')):
        im = Image.open(os.path.join(mb.ROOT, '2026', 'images', 'generated', 'crib-final-lit.jpg')).convert('RGB'); im.thumbnail((1200, 1200)); im.save(os.path.join(IMG, 'final-3q.jpg'), quality=82)
    data = dict(lights=light_data(), pieces=piece_data(), els=elements(), labels=labels(), blocks=blocks(), boards=board_data())
    js = json.dumps(data, ensure_ascii=False).replace('</', '<\\/')
    open(os.path.join(OUT, 'index.html'), 'w', encoding='utf8').write(PAGE.replace('__DATA__', js))
    print('site', len(data['pieces']), 'pieces,', len(os.listdir(IMG)), 'images')

if __name__ == '__main__':
    main()
