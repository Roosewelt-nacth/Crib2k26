"""One print the size of the foam board (762 x 508 mm, 20 x 30 in), laid out exactly like the cutting layout."""
import os, io, base64, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import textures as T
from textures import px

OUT = "pp"; os.makedirs(OUT, exist_ok=True)
BW, BH = 762, 508
FONT = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", px(2.6))
FONTB = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", px(2.8))
board = Image.new("RGB", (px(BW), px(BH)), (255, 255, 255))
draw = ImageDraw.Draw(board)
CUTS = []

def tex(c):
    im = c.image(); b = px(c.b)
    return im.crop((b, b, im.width - b, im.height - b)).resize((px(c.w), px(c.h)), Image.LANCZOS)

def put(im, x, y, w, h, label=None, rot=False, cut=True, mask=None):
    if rot: im = im.rotate(90, expand=True)
    im = im.resize((px(w), px(h)), Image.LANCZOS)
    if mask is not None: board.paste(im, (px(x), px(y)), mask.resize((px(w), px(h))))
    else: board.paste(im, (px(x), px(y)))
    if cut: CUTS.append((x, y, w, h))
    if label: draw.text((px(x + 1.5), px(y + h + 0.6)), label, fill=(60, 60, 66), font=FONT)

print("walls", flush=True)
A = T.wall(240, 220, 11, [("door", 40, 0, 70, 130), ("window", 160, 110, 40, 35, "right"), ("beams", [30, 75, 120, 165, 210], 182), ("spout", 225, 192)])
Bw = T.wall(240, 220, 12, [("window", 100, 140, 40, 30, None), ("beams", [30, 75, 120, 165, 210], 182)], patches=2)
C = T.wall(170, 220, 13, [("window", 65, 110, 40, 35, "left")], patches=2)
D = T.wall(170, 220, 14, [("niche", 55, 95, 30, 25), ("cut", 120, 190, 171, 221)], patches=2)
E = T.roof(230, 170, 21)
G1 = T.wall(105, 135, 31, [("door", 30, 0, 45, 90), ("beams", [10, 35, 60, 85], 128, 2.6)], parapet=0, patches=1, cracks=2)
G2 = T.wall(105, 135, 32, [("beams", [10, 35, 60, 85], 128, 2.6)], parapet=0, patches=1, cracks=2)
G3 = T.wall(75, 135, 33, [("window", 25, 70, 25, 25, None)], parapet=0, patches=1, cracks=1)
G4 = T.wall(75, 135, 34, [], parapet=0, patches=1, cracks=2)
G5 = T.roof(115, 95, 22)
print("stair + props", flush=True)
F = T.stringer(41)
TR = [T.tread(47, 24, 50 + i) for i in range(8)]; RS = [T.riser(47, 24, 60 + i) for i in range(8)]
P = dict(jar1=T.jar_wrap(1), jar2=T.jar_wrap(2), jar3=T.jar_wrap(3, 30, 18), jar4=T.jar_wrap(4, 30, 18), basket=T.basket_wrap(5), oven=T.tabun(6),
         mat=T.mat(7), cloth1=T.cloth(8), cloth2=T.cloth(9, stripe=T.TERRA), wood=T.firewood(10), cat=T.cat(12), sack=T.sack_net(13),
         grass1=T.grass_strip(15), grass2=T.grass_strip(16))

# --- house pieces at the cutting-layout positions (y measured down from the top edge of the board)
put(tex(A), 0, 0, 240, 220, "A front")
put(tex(Bw), 245, 0, 240, 220, "B back")
put(tex(C), 490, 0, 170, 220, "C left")
for i in range(8):
    put(tex(TR[i]), 665, i * 25, 47, 24); put(tex(RS[i]), 715, i * 25, 47, 24)
draw.text((px(667), px(201)), "H  treads | risers", fill=(60, 60, 66), font=FONT)
put(tex(D), 0, 225, 220, 170, "D right (top of wall faces left)", rot=True)
put(tex(G3), 0, 400, 135, 75, "G3", rot=True)
put(tex(E), 225, 225, 230, 170, "E roof")
put(tex(G5), 225, 400, 115, 95, "G5")
put(tex(G4), 460, 420, 135, 75, "G4", rot=True)
put(tex(G1), 655, 225, 105, 135, "G1")
put(tex(G2), 655, 365, 105, 135, "G2")
# stringer: stepped outline
sim = tex(F)
st = 190 / 8
m = Image.new("L", (px(190), px(190)), 0); md = ImageDraw.Draw(m)
poly = [(0, 190)]
for i in range(8): poly += [(i * st, 190 - (i + 1) * st), ((i + 1) * st, 190 - (i + 1) * st)]
poly += [(190, 190)]
md.polygon([(px(a), px(b)) for a, b in poly], fill=255)
board.paste(sim, (px(460), px(225)), m)
draw.line([(px(460 + a), px(225 + b)) for a, b in poly] + [(px(460), px(415))], fill=(30, 30, 30), width=2)
draw.text((px(462), px(416)), "F stringer", fill=(60, 60, 66), font=FONT)

# --- props in the spare spaces (these are thin prints: cut them out of the board too, or peel the print off for wrapping)
def prop(key, x, y, rot=False, label=None):
    c = P[key]; im = tex(c); w, h = (c.h, c.w) if rot else (c.w, c.h)
    put(im, x, y, w, h, label, rot=rot)
prop("cat", 142, 402, label="cat"); prop("jar1", 170, 402); prop("jar3", 170, 429, label="jars")
prop("jar2", 142, 452, rot=False); prop("jar4", 185, 476)
prop("mat", 347, 402, label="mat"); prop("basket", 347, 448, label="basket")
prop("cloth1", 412, 402); prop("cloth2", 412, 435, label="cloths"); prop("oven", 347, 468, label="oven"); prop("wood", 400, 486)
prop("grass1", 462, 226); prop("grass2", 462, 240, label="grass")
prop("sack", 462, 262, label="sack (fold)")
prop("jar3", 600, 425)

# --- cut lines
for x, y, w, h in CUTS:
    draw.rectangle([px(x), px(y), px(x + w) - 1, px(y + h) - 1], outline=(30, 30, 30), width=2)
# board border, title strip in the unused corner
draw.rectangle([0, 0, px(BW) - 1, px(BH) - 1], outline=(150, 150, 150), width=2)
board.save(f"{OUT}/board_print.png", dpi=(T.DPI, T.DPI))
board.convert("RGB").save(f"{OUT}/board_print.jpg", quality=92, dpi=(T.DPI, T.DPI))
board.resize((1600, int(1600 * BH / BW))).save(f"{OUT}/board_preview.jpg", quality=88)
print("done", flush=True)
