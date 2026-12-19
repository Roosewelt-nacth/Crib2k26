import math, sys, html
E = html.escape
# ---------------- geometry (mm). Board 762 x 508 (20 x 30 in), 5 mm foam board. Model scale 1:12.
BW, BH, T = 762, 508, 5
# pieces on the board: name, x, y, w, h, label, note
P = [
 ("F", 0, 0, 240, 220, "A  Front wall", "240 × 220"),
 ("B", 245, 0, 240, 220, "B  Back wall", "240 × 220"),
 ("L", 490, 0, 170, 220, "C  Left side", "170 × 220"),
 ("S", 665, 0, 97, 200, "H  Steps", "16 × 47×24"),
 ("R", 0, 225, 220, 170, "D  Right side (rotated)", "170 × 220"),
 ("U3", 0, 400, 135, 75, "G3  Upper side", "75 × 135"),
 ("M1", 140, 400, 80, 108, "J  Door", ""),
 ("RF", 225, 225, 230, 170, "E  Roof slab", "230 × 170"),
 ("UR", 225, 400, 115, 95, "G5  Upper roof", "115 × 95"),
 ("M2", 345, 400, 110, 108, "K  Reveals", ""),
 ("ST", 460, 225, 190, 190, "F  Stair stringer", "190 × 190, 8 steps"),
 ("U4", 460, 420, 135, 75, "G4  Upper side", "75 × 135"),
 ("U1", 655, 225, 105, 135, "G1  Upper front", "105 × 135"),
 ("U2", 655, 365, 105, 135, "G2  Upper back", "105 × 135"),
]
for i, a in enumerate(P):
    assert a[1] >= 0 and a[2] >= 0 and a[1] + a[3] <= BW and a[2] + a[4] <= BH, a[0]
    for b in P[i + 1:]:
        assert a[1] + a[3] <= b[1] or b[1] + b[3] <= a[1] or a[2] + a[4] <= b[2] or b[2] + b[4] <= a[2], (a[0], b[0])
used = sum(p[3] * p[4] for p in P)
print("board use %", round(used / (BW * BH) * 100))

INK, PEN, GOLD, RED, BLUE = "#23222a", "#4c4b55", "#b07a12", "#a8322c", "#2f5aa8"
LIME, SAND, OCHRE, UMBER, OLIVE, TERRA, NB = "#EDE3CB", "#D2BC8C", "#B98A3E", "#8A5A2B", "#7D8A4A", "#A5583A", "#15151A"

# ---------------- isometric 3D view
C30, S30 = math.cos(math.radians(30)), math.sin(math.radians(30))
K = 0.85
OX, OY = 62, 370
def iso(x, y, z): return (OX + (x + y) * C30 * K, OY + ((x - y) * S30 - z) * K)
def pp(pts): return " ".join("%.1f,%.1f" % iso(*p) for p in pts)
def shade(h, k):
    h = h.lstrip("#"); r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(c * k))) for c in (r, g, b))
svg3 = []
def poly(pts, fill, stroke="#00000030", sw=0.8, extra=""):
    svg3.append(f'<polygon points="{pp(pts)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>')
def box(x0, y0, z0, x1, y1, z1, col, tex=True):
    f = ' filter="url(#plaster)"' if tex else ""
    poly([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], shade(col, 1.06), extra=f)
    poly([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], shade(col, 0.97), extra=f)
    poly([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], shade(col, 0.80), extra=f)
def front_rect(x0, x1, z0, z1, y, fill, **k): poly([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], fill, **k)
def right_rect(y0, y1, z0, z1, x, fill, **k): poly([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], fill, **k)

# ground plinth
poly([(-30, -45, 0), (310, -45, 0), (310, 215, 0), (-30, 215, 0)], "#cdbf9f", extra='filter="url(#plaster)"')
# main house to parapet top
box(0, 0, 0, 240, 180, 220, LIME)
poly([(5, 5, 205), (235, 5, 205), (235, 175, 205), (5, 175, 205)], shade(SAND, 1.0))  # recessed roof seen inside parapet
# base weathering band and streak
front_rect(0, 240, 0, 16, 0, OCHRE, stroke="none", extra='opacity=".45"')
right_rect(0, 180, 0, 16, 240, shade(OCHRE, .8), stroke="none", extra='opacity=".45"')
front_rect(220, 230, 40, 192, 0, UMBER, stroke="none", extra='opacity=".28"')
# door with lintel, reveal and soot
front_rect(36, 114, 130, 152, 0, NB, stroke="none", extra='opacity=".18"')
front_rect(40, 110, 0, 130, 0, "#3b2a1c")
front_rect(46, 104, 4, 126, -1, OCHRE, extra='filter="url(#wood)"')
front_rect(32, 118, 130, 142, -2, UMBER, extra='filter="url(#wood)"')
# window with lintel and shutter
front_rect(160, 200, 110, 145, 0, "#2a1d14")
front_rect(155, 205, 145, 153, -2, UMBER)
front_rect(200, 222, 110, 145, -1, shade(OCHRE, .95))
# exposed-stone patch
for (sx, sz, w, h) in ((18, 60, 14, 9), (33, 62, 12, 8), (22, 70, 16, 9), (130, 30, 15, 9), (146, 33, 12, 8)):
    front_rect(sx, sx + w, sz, sz + h, -0.5, shade(SAND, .92), stroke="#00000045")
# beam ends (vigas)
for bx in (30, 75, 120, 165, 210):
    X, Y = iso(bx, -1, 182)
    svg3.append(f'<ellipse cx="{X:.1f}" cy="{Y:.1f}" rx="{4.2*K:.1f}" ry="{3.6*K:.1f}" fill="{UMBER}" stroke="#00000055" stroke-width=".6"/>')
# drain spout
box(222, -14, 190, 232, 0, 196, UMBER, tex=False)
# side window (left side not visible) / right side lamp niche
right_rect(60, 90, 95, 120, 240.5, "#3a2a1e")
X, Y = iso(240.5, 75, 103)
svg3.append(f'<circle cx="{X:.1f}" cy="{Y:.1f}" r="3.2" fill="#F2B84B"/><circle cx="{X:.1f}" cy="{Y:.1f}" r="9" fill="#F2B84B" opacity=".25"/>')
right_rect(60, 90, 120, 150, 240.4, NB, stroke="none", extra='opacity=".15"')
# upper room on the roof (back-left), with beam ends and doorway
UX0, UY0, UX1, UY1, UZ0, UZ1 = 15, 85, 120, 170, 205, 325
box(UX0, UY0, UZ0, UX1, UY1, UZ1, LIME)
box(UX0 - 5, UY0 - 5, UZ1, UX1 + 5, UY1 + 5, UZ1 + 7, shade(LIME, .93))
front_rect(45, 90, UZ0, UZ0 + 90, UY0, "#2d2017")
front_rect(42, 93, UZ0 + 90, UZ0 + 98, UY0 - 1, UMBER)
for bx in (25, 50, 75, 100):
    X, Y = iso(bx, UY0 - 6, UZ1 + 3)
    svg3.append(f'<ellipse cx="{X:.1f}" cy="{Y:.1f}" rx="3.4" ry="2.9" fill="{UMBER}"/>')
# jars and a drying cloth line on the roof
for (jx, jy, jh) in ((150, 120, 22), (170, 130, 18)):
    box(jx, jy, 205, jx + 12, jy + 12, 205 + jh, TERRA, tex=False)
X1, Y1 = iso(130, 30, 250); X2, Y2 = iso(220, 30, 250)
svg3.append(f'<line x1="{X1:.1f}" y1="{Y1:.1f}" x2="{X2:.1f}" y2="{Y2:.1f}" stroke="{UMBER}" stroke-width="1"/>')
poly([(150, 30, 250), (185, 30, 250), (185, 30, 222), (150, 30, 226)], "#e9e2d0", stroke="#00000030")
# stair (back step first for painter order)
STEP = 190 / 8
for i in reversed(range(8)):
    y0 = -10 + i * STEP
    box(240, y0, 0, 287, y0 + STEP, (i + 1) * STEP, shade(SAND, 1.02))
# jars at the door
for (jx, jy, jh) in ((118, -24, 26), (132, -30, 20)):
    box(jx, jy, 0, jx + 13, jy + 13, jh, TERRA, tex=False)
# parapet gap for the stair (back-right) drawn as a notch on the top
poly([(235, 130, 220), (240, 130, 220), (240, 180, 220), (235, 180, 220)], shade(SAND, 1.0), stroke="none")
right_rect(130, 180, 192, 220, 240.6, shade(SAND, .9), stroke="none")

ISO = ('<svg viewBox="0 0 520 520" width="100%" xmlns="http://www.w3.org/2000/svg"><defs>'
       '<filter id="plaster" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="3" seed="4" result="n"/>'
       '<feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .22 0" result="g"/><feComposite in="g" in2="SourceGraphic" operator="in" result="m"/><feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="m"/></feMerge></filter>'
       '<filter id="wood" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".02 .6" numOctaves="2" seed="2" result="n"/>'
       '<feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .35 0" result="g"/><feComposite in="g" in2="SourceGraphic" operator="in" result="m"/><feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="m"/></feMerge></filter>'
       '</defs>' + "".join(svg3) + '</svg>')

# ---------------- board cutting layout
SC = 0.68
def bx_(v): return 10 + v * SC
def by_(v): return 14 + v * SC
L = [f'<rect x="{bx_(0)}" y="{by_(0)}" width="{BW*SC}" height="{BH*SC}" fill="#fff" stroke="{INK}" stroke-width="2"/>']
def hole(px, py, x, z, w, h, rot=False, pieceh=220):
    # x from left, z from bottom of an upright piece placed at px,py
    return f'<rect x="{bx_(px + x):.1f}" y="{by_(py + pieceh - z - h):.1f}" width="{w*SC:.1f}" height="{h*SC:.1f}" fill="#f4e3e1" stroke="{RED}" stroke-width="1" stroke-dasharray="3 2"/>'
for name, x, y, w, h, lab, dim in P:
    fill = "#f3efe4" if name not in ("M1", "M2", "S") else "#ece8f4"
    if name == "ST":
        pts = [(x, y + h)]
        for i in range(8):
            pts += [(x + i * w / 8, y + h - (i + 1) * h / 8), (x + (i + 1) * w / 8, y + h - (i + 1) * h / 8)]
        pts += [(x + w, y + h)]
        L.append(f'<rect x="{bx_(x)}" y="{by_(y)}" width="{w*SC}" height="{h*SC}" fill="none" stroke="#bbb" stroke-dasharray="2 3"/>')
        L.append(f'<polygon points="{" ".join("%.1f,%.1f" % (bx_(a), by_(b)) for a, b in pts)}" fill="{fill}" stroke="{INK}" stroke-width="1.4"/>')
    else:
        L.append(f'<rect x="{bx_(x)}" y="{by_(y)}" width="{w*SC:.1f}" height="{h*SC:.1f}" fill="{fill}" stroke="{INK}" stroke-width="1.4"/>')
    if name in ("F", "B", "L"):
        L.append(f'<line x1="{bx_(x)}" y1="{by_(y+30)}" x2="{bx_(x+w)}" y2="{by_(y+30)}" stroke="{BLUE}" stroke-dasharray="4 3"/>')
    L.append(f'<text x="{bx_(x)+5:.1f}" y="{by_(y)+13:.1f}" font-size="10.5" font-weight="700" fill="{INK}">{E(lab)}</text>')
    if dim: L.append(f'<text x="{bx_(x)+5:.1f}" y="{by_(y)+25:.1f}" font-size="9.5" fill="{PEN}">{E(dim)} mm</text>')
# openings
L.append(hole(0, 0, 40, 0, 70, 130)); L.append(hole(0, 0, 160, 110, 40, 35))
for bxx in (30, 75, 120, 165, 210):
    L.append(f'<circle cx="{bx_(bxx):.1f}" cy="{by_(220-182):.1f}" r="2" fill="{RED}"/>')
L.append(hole(245, 0, 100, 140, 40, 30)); L.append(hole(490, 0, 65, 110, 40, 35))
L.append(f'<rect x="{bx_(170):.1f}" y="{by_(225):.1f}" width="{50*SC:.1f}" height="{30*SC:.1f}" fill="#f4e3e1" stroke="{RED}" stroke-dasharray="3 2"/>')
L.append(hole(655, 225, 30, 0, 45, 90, pieceh=135))
L.append(f'<line x1="{bx_(0)}" y1="{by_(225+30)}" x2="{bx_(220)}" y2="{by_(225+30)}" stroke="{BLUE}" stroke-dasharray="4 3"/>')
for r in range(9):
    L.append(f'<line x1="{bx_(665)}" y1="{by_(r*25):.1f}" x2="{bx_(762)}" y2="{by_(r*25):.1f}" stroke="{PEN}" stroke-width=".7"/>')
L.append(f'<line x1="{bx_(713.5)}" y1="{by_(0)}" x2="{bx_(713.5)}" y2="{by_(200)}" stroke="{PEN}" stroke-width=".7"/>')
L.append(f'<text x="{bx_(381)}" y="{by_(508)+16}" font-size="11" text-anchor="middle" fill="{PEN}">762 mm (30 in)</text>')
L.append(f'<text x="{bx_(762)+12}" y="{by_(254)}" font-size="11" fill="{PEN}" transform="rotate(90 {bx_(762)+12} {by_(254)})" text-anchor="middle">508 mm (20 in)</text>')
BOARD = f'<svg viewBox="0 0 548 384" width="100%" xmlns="http://www.w3.org/2000/svg" font-family="Inter,Segoe UI,Arial">{"".join(L)}</svg>'

# ---------------- elevations (front + right), 0.62 px/mm
ES = 0.62
def ex(v, o): return o + v * ES
def ez(v): return 236 - v * ES
EV = []
o = 26
EV.append(f'<rect x="{ex(15,o)}" y="{ez(325)}" width="{105*ES}" height="{120*ES}" fill="{shade(LIME,.92)}" stroke="{INK}"/>')
EV.append(f'<rect x="{ex(10,o)}" y="{ez(332)}" width="{115*ES}" height="{7*ES}" fill="{shade(LIME,.85)}" stroke="{INK}"/>')
EV.append(f'<rect x="{ex(45,o)}" y="{ez(295)}" width="{45*ES}" height="{90*ES}" fill="#3a2a1e"/>')
EV.append(f'<rect x="{ex(0,o)}" y="{ez(220)}" width="{240*ES}" height="{220*ES}" fill="{LIME}" stroke="{INK}" stroke-width="1.4"/>')
EV.append(f'<line x1="{ex(0,o)}" y1="{ez(190)}" x2="{ex(240,o)}" y2="{ez(190)}" stroke="{BLUE}" stroke-dasharray="4 3"/>')
EV.append(f'<rect x="{ex(40,o)}" y="{ez(130)}" width="{70*ES}" height="{130*ES}" fill="{OCHRE}" stroke="{INK}"/>')
EV.append(f'<rect x="{ex(32,o)}" y="{ez(142)}" width="{86*ES}" height="{12*ES}" fill="{UMBER}"/>')
EV.append(f'<rect x="{ex(160,o)}" y="{ez(145)}" width="{40*ES}" height="{35*ES}" fill="#3a2a1e"/>')
EV.append(f'<rect x="{ex(155,o)}" y="{ez(153)}" width="{50*ES}" height="{8*ES}" fill="{UMBER}"/>')
for bxx in (30, 75, 120, 165, 210):
    EV.append(f'<circle cx="{ex(bxx,o)}" cy="{ez(182)}" r="2.6" fill="{UMBER}"/>')
for i in range(8):
    EV.append(f'<rect x="{ex(240,o)}" y="{ez((i+1)*STEP)}" width="{47*ES}" height="{STEP*ES:.1f}" fill="{SAND}" stroke="{PEN}" stroke-width=".6"/>')
def dim_h(x0, x1, y, t, oo):
    return (f'<line x1="{ex(x0,oo)}" y1="{y}" x2="{ex(x1,oo)}" y2="{y}" stroke="{PEN}" marker-start="url(#a)" marker-end="url(#a)"/>'
            f'<text x="{(ex(x0,oo)+ex(x1,oo))/2}" y="{y-4}" font-size="10" text-anchor="middle" fill="{INK}">{t}</text>')
def dim_v(z0, z1, x, t):
    return (f'<line x1="{x}" y1="{ez(z0)}" x2="{x}" y2="{ez(z1)}" stroke="{PEN}" marker-start="url(#a)" marker-end="url(#a)"/>'
            f'<text x="{x-4}" y="{(ez(z0)+ez(z1))/2+3}" font-size="10" text-anchor="end" fill="{INK}">{t}</text>')
EV.append(dim_h(0, 240, 254, "240", o)); EV.append(dim_v(0, 190, 20, "190")); EV.append(dim_v(190, 220, 20, "30"))
EV.append(dim_h(40, 110, ez(130) - 6, "door 70 × 130", o))
EV.append(f'<text x="{ex(120,o)}" y="{ez(0)+34}" font-size="11" font-weight="700" text-anchor="middle" fill="{INK}">FRONT</text>')
# right elevation
o2 = 250
def ey(v): return o2 + (v + 10) * ES
EV.append(f'<rect x="{ey(85)}" y="{ez(325)}" width="{85*ES}" height="{120*ES}" fill="{shade(LIME,.92)}" stroke="{INK}"/>')
EV.append(f'<rect x="{ey(80)}" y="{ez(332)}" width="{95*ES}" height="{7*ES}" fill="{shade(LIME,.85)}" stroke="{INK}"/>')
EV.append(f'<rect x="{ey(0)}" y="{ez(220)}" width="{180*ES}" height="{220*ES}" fill="{shade(LIME,.95)}" stroke="{INK}" stroke-width="1.4"/>')
EV.append(f'<rect x="{ey(130)}" y="{ez(220)}" width="{50*ES}" height="{30*ES}" fill="#fff" stroke="{RED}" stroke-dasharray="3 2"/>')
EV.append(f'<line x1="{ey(0)}" y1="{ez(190)}" x2="{ey(180)}" y2="{ez(190)}" stroke="{BLUE}" stroke-dasharray="4 3"/>')
EV.append(f'<rect x="{ey(60)}" y="{ez(120)}" width="{30*ES}" height="{25*ES}" fill="#3a2a1e"/>')
pts = [(ey(-10), ez(0))]
for i in range(8):
    pts += [(ey(-10 + i * STEP), ez((i + 1) * STEP)), (ey(-10 + (i + 1) * STEP), ez((i + 1) * STEP))]
pts += [(ey(180), ez(0))]
EV.append(f'<polygon points="{" ".join("%.1f,%.1f" % p for p in pts)}" fill="{SAND}" stroke="{INK}" stroke-width="1.2"/>')
EV.append(f'<text x="{ey(85)}" y="{ez(0)+34}" font-size="11" font-weight="700" text-anchor="middle" fill="{INK}">RIGHT SIDE (stair)</text>')
EV.append(f'<line x1="{ey(-10)}" y1="254" x2="{ey(180)}" y2="254" stroke="{PEN}" marker-start="url(#a)" marker-end="url(#a)"/><text x="{(ey(-10)+ey(180))/2}" y="250" font-size="10" text-anchor="middle">stair run 190, 8 steps × 23.75</text>')
EV.append(f'<text x="{ey(155)}" y="{ez(226)}" font-size="9.5" text-anchor="middle" fill="{RED}">stair gap 50</text>')
EV.append(dim_v(205, 332, ey(-10) - 6, "upper 135"))
ELEV = ('<svg viewBox="0 0 400 285" width="100%" xmlns="http://www.w3.org/2000/svg" font-family="Inter,Segoe UI,Arial">'
        f'<defs><marker id="a" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1L10 5L0 9z" fill="{PEN}"/></marker></defs>'
        f'<line x1="10" y1="{ez(0)}" x2="395" y2="{ez(0)}" stroke="{INK}" stroke-width="1.5"/>' + "".join(EV) + '</svg>')

# ---------------- text blocks
MAT = [("Foam board 5 mm, 20 × 30 in", "1", "120–180"), ("Plaster of Paris (PoP)", "1 kg", "60"), ("White cement or tile grout", "1 kg", "80"),
       ("Fine sand (sieved)", "1 cup", "0"), ("PVA / Fevicol SH", "250 g", "90"), ("Acrylic: white, yellow ochre, burnt umber, black, olive, terracotta", "6 small", "300"),
       ("Bamboo skewers (beam ends)", "1 pack", "30"), ("Ice-cream sticks (door, lintels)", "20", "40"), ("Warm 3 V LED + coin cell", "1", "60"),
       ("Clay or putty for jars", "small", "40"), ("Cutter blades, steel rule, masking tape", "-", "80")]
MATROWS = "".join(f"<tr><td>{E(a)}</td><td>{E(b)}</td><td class='n'>{E(c)}</td></tr>" for a, b, c in MAT)
STEPS = [
 ("Mark and cut", "Copy the layout in pencil (mm). Cut with a fresh blade in 3 light passes. Cut openings before assembly. Bevel the four wall corners at 45° so no white foam edge shows."),
 ("Seal", "Brush 1:1 PVA and water on BOTH faces of every piece and let dry flat under a book: this stops the paper face warping under wet plaster."),
 ("Thicken the walls", "Glue 12 mm strips (from K) inside every door and window opening as reveals. Real walls are 1.5 ft thick; 5 mm reads like paper."),
 ("Assemble", "Front and back overlap the sides. Roof slab E sits 30 mm below the top (blue line) to make the parapet. Fix with PVA plus pins; hot glue only inside."),
 ("Plaster coat", "Mix PoP 2 : grout 1 : sand 1 with PVA water to yoghurt. Dab on with a sponge, 2–3 mm. Round every edge with a wet finger."),
 ("Stone patches", "While wet, scrape 3 or 4 small patches back and scribe stones with a toothpick, as if old plaster has fallen off."),
 ("Stair, beams, door", "Build the stair from F and the H strips against the right wall; wear the centre of each tread with sandpaper. Push 5 skewer ends 6 mm out at the holes. Door from ice-cream sticks."),
 ("Colour", "Base Limestone. Thin burnt-umber wash into every crack and corner, wipe back. Dry-brush Limestone + white on edges. Ochre-sand band 15 mm at the base."),
 ("Weather", "Umber streak below the spout, faint soot above door and lamp, a little olive green at the base corners. Matt varnish (or none): no shine."),
 ("Light and dress", "Warm LED in the side niche, two terracotta jars, cloth on a line on the roof."),
]
STEPHTML = "".join(f"<li><b>{E(a)}.</b> {E(b)}</li>" for a, b in STEPS)
REAL = ["Thick walls at openings", "No straight white edges", "Rounded, hand-made corners", "Timber lintels over openings", "Beam ends through the wall",
        "Parapet with a stair gap", "Spout and its water stain", "Darker, dirtier base", "Soot above door and lamp", "Worn stair treads",
        "Plaster fallen off in patches", "Small props for scale"]
REALHTML = "".join(f"<li>{E(r)}</li>" for r in REAL)
TEST = ["From 10 ft at 5 ft eye height, under the hall tube lights: does it read as stone and lime plaster, not board?",
        "Lights off with only the warm LED: does the texture catch the light and show depth?",
        "Phone photo at arm's length: would a stranger think it is a real building?",
        "Hold a 1:12 figure (6 in) at the door: does the scale feel right?",
        "Note the time each step took and paint used, then scale up for the 1:6 village (×4 area)."]
TESTHTML = "".join(f"<li>{E(r)}</li>" for r in TEST)
SW = "".join(f'<span class="sw"><i style="background:{c}"></i>{n}</span>' for n, c in (("Limestone", LIME), ("Sand", SAND), ("Ochre", OCHRE), ("Umber", UMBER), ("Olive", OLIVE), ("Terracotta", TERRA), ("Lamp gold", "#F2B84B")))

PAGE = f"""<!doctype html><html><head><meta charset="utf-8"><title>Test House</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&family=Space+Grotesk:wght@600;700&display=swap">
<style>
@page{{size:420mm 297mm;margin:0}}
*{{box-sizing:border-box}}
html,body{{margin:0;background:#fbfaf6;color:{INK}}}
body{{font:11.6px/1.42 Inter,'Segoe UI',Arial,sans-serif}}
.pg{{width:1587px;height:1122px;padding:22px 28px;display:grid;grid-template-columns:500px 560px 1fr;grid-template-rows:auto 1fr;gap:12px 22px;overflow:hidden}}
header{{grid-column:1/-1;display:flex;justify-content:space-between;align-items:flex-end;border-bottom:3px solid {INK};padding-bottom:8px}}
h1{{font:700 30px 'Space Grotesk',Inter,sans-serif;margin:0;letter-spacing:-.02em}}
h1 span{{color:{GOLD}}}
h2{{font:700 13px 'Space Grotesk',Inter,sans-serif;letter-spacing:.06em;text-transform:uppercase;margin:0 0 5px;border-bottom:1.5px solid {INK};padding-bottom:2px}}
.sub{{color:{PEN};font-size:13px;margin-top:3px}}
.chips{{display:flex;gap:8px}}
.chip{{border:1.5px solid {INK};border-radius:8px;padding:4px 10px;text-align:center;background:#fff;line-height:1.2;font-size:11px}}
.chip b{{display:block;font-size:15px}}
.col{{display:flex;flex-direction:column;gap:12px;min-height:0}}
.card{{background:#fff;border:1px solid #d9d4c6;border-radius:10px;padding:10px 12px}}
.warn{{background:#fbeeeb;border-color:{RED}}}
.warn b{{color:{RED}}}
table{{border-collapse:collapse;width:100%;font-size:11px}}
td,th{{border-bottom:1px solid #e3dfd3;padding:2.5px 4px;text-align:left;vertical-align:top}}
td.n,th.n{{text-align:right;white-space:nowrap}}
tr.t td{{font-weight:700;border-top:1.5px solid {INK}}}
ol,ul{{margin:0;padding-left:17px}}
li{{margin-bottom:2.5px}}
.real{{columns:2;column-gap:14px}}
.sw{{display:inline-flex;align-items:center;gap:4px;margin:0 8px 3px 0;font-size:10.5px}}
.sw i{{width:16px;height:12px;border-radius:3px;border:1px solid #0003;display:inline-block}}
.cap{{font-size:10.5px;color:{PEN}}}
</style></head><body><div class="pg">
<header><div><h1>Test house <span>· one foam board</span></h1><div class="sub">A complete flat-roofed Judean house with stair, roof room, beams and weathered lime plaster, to test texture, finish and light before the full crib.</div></div>
<div class="chips"><div class="chip">Scale<b>1:12</b></div><div class="chip">Size<b>24 × 18 × 33 cm</b></div><div class="chip">Board<b>20 × 30 in, 5 mm</b></div><div class="chip">Cost<b>₹ 900–1,000</b></div><div class="chip">Time<b>2 evenings</b></div></div></header>

<div class="col">
 <div class="card" style="padding:4px 8px">{ISO}<div class="cap" style="margin:-8px 0 2px">Finished model, seen from the front-right. Real size at 1:12: 9.4 × 7.1 ft house, 7.5 ft walls, low 5 ft door.</div></div>
 <div class="card"><h2>What this test proves</h2><ul>
  <li>The plaster and stone finish reads as a real building, in hall light and in the dark.</li>
  <li>The team learns the full recipe once: cut, seal, plaster, colour, weather.</li>
  <li>Real cost and time per house, before buying for the whole village.</li>
  <li>Nothing is wasted: it becomes a 1:12 house near the shepherds' terraces (tier C).</li></ul></div>
 <div class="card"><h2>Colours (from the crib palette only)</h2>{SW}</div>
 <div style="display:grid;grid-template-columns:1fr 1.25fr;gap:12px">
  <div class="card"><h2>Makes it look real</h2><ul>{REALHTML}</ul></div>
  <div class="card"><h2>Judge it</h2><ol>{TESTHTML}</ol></div>
 </div>
</div>

<div class="col">
 <div class="card"><h2>Cutting layout · one board, {round(used/(BW*BH)*100)}% used</h2>{BOARD}
  <div class="cap">All sizes in mm. Red dashed = cut out. Blue dashed = roof level (30 mm below the top: parapet). Red dots = 5 mm holes for beam ends. G1 gets a 45 × 90 door. D gets a 50 × 30 gap at the back end of the parapet for the stair.</div></div>
 <div class="card"><h2>Elevations</h2>{ELEV}</div>
</div>

<div class="col">
 <div class="card"><h2>Build and finish, in order</h2><ol>{STEPHTML}</ol></div>
 <div class="card"><h2>Materials</h2><table><tr><th>Item</th><th>Qty</th><th class="n">₹</th></tr>{MATROWS}<tr class="t"><td>Total (paints may already be at hand)</td><td></td><td class="n">~900–1,000</td></tr></table></div>
 <div class="card warn"><b>Before you start:</b> buy a 5 mm board (not 3 mm), seal both faces before plastering, and dry each coat overnight. Show the finished house at the next team meeting next to the 3D view on this sheet.</div>
</div>
</div></body></html>"""
open(sys.argv[1], "w", encoding="utf-8").write(PAGE)
print("ok")
