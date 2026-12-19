"""Assembly animation + step stills, textured from the actual board print."""
import math, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT = "pp/anim"; os.makedirs(OUT, exist_ok=True)
BOARD = Image.open("pp/board_print.png").convert("RGB")
PXMM = 200 / 25.4
def crop(x, y, w, h, rot=False):
    im = BOARD.crop((int(x * PXMM) + 3, int(y * PXMM) + 3, int((x + w) * PXMM) - 3, int((y + h) * PXMM) - 3))
    if rot: im = im.rotate(-90, expand=True)
    return im.convert("RGBA")
def alpha_white(im, thr=236):
    a = np.asarray(im.convert("RGB")).astype(int)
    al = np.where(a.min(axis=2) > thr, 0, 255).astype(np.uint8)
    im = im.copy(); im.putalpha(Image.fromarray(al)); return im

TX = {"A": crop(0, 0, 240, 220), "B": crop(245, 0, 240, 220), "C": crop(490, 0, 170, 220), "D": crop(0, 225, 220, 170, True),
      "E": crop(225, 225, 230, 170), "G5": crop(225, 400, 115, 95), "G1": crop(655, 225, 105, 135), "G2": crop(655, 365, 105, 135),
      "G3": crop(0, 400, 135, 75, True), "G4": crop(460, 420, 135, 75, True), "F": crop(460, 225, 190, 190),
      "cat": alpha_white(crop(142, 402, 24, 26)), "jar1": crop(170, 402, 40, 22), "jar2": crop(142, 452, 40, 22), "cloth": crop(412, 402, 35, 28),
      "wood": alpha_white(crop(400, 486, 40, 20)), "grass": alpha_white(crop(462, 226, 120, 10)), "mat": crop(347, 402, 60, 40), "ground": crop(225, 225, 230, 170)}
TR = [crop(665, i * 25, 47, 24) for i in range(8)]; RS = [crop(715, i * 25, 47, 24) for i in range(8)]
# D: make the cut stair gap transparent (u 120..170 mm, top 30 mm)
d = np.asarray(TX["D"]).copy(); h, w = d.shape[:2]
d[: int(h * 30 / 220), int(w * 120 / 170):, 3] = 0; TX["D"] = Image.fromarray(d)
# F: keep only the stepped shape
f = np.asarray(TX["F"]).copy(); h, w = f.shape[:2]
yy, xx = np.mgrid[0:h, 0:w]; um, vm = xx / w * 190, yy / h * 190
step = 190 / 8
f[..., 3] = np.where(190 - vm < (np.floor(um / step) + 1) * step, 255, 0); TX["F"] = Image.fromarray(f)

W, H = 1280, 720
K = 1.0; OX, OY = 125, 525
C30, S30 = math.cos(math.radians(30)), math.sin(math.radians(30))
def iso(p): x, y, z = p; return (OX + (x + y) * C30 * K, OY + ((x - y) * S30 - z) * K)
INNER, EDGE = (233, 229, 219), (246, 244, 238)
def shade(c, k): return tuple(max(0, min(255, int(v * k))) for v in c)

def tex_face(img, tex, O, U, V, glow=None, alpha=1.0):
    o = np.array(iso(O)); u = np.array(iso(tuple(O[i] + U[i] for i in range(3)))) - o; v = np.array(iso(tuple(O[i] + V[i] for i in range(3)))) - o
    tw, th = tex.size
    M = np.array([[u[0] / tw, v[0] / th], [u[1] / tw, v[1] / th]])
    Mi = np.linalg.inv(M)
    data = (Mi[0, 0], Mi[0, 1], -(Mi[0, 0] * o[0] + Mi[0, 1] * o[1]), Mi[1, 0], Mi[1, 1], -(Mi[1, 0] * o[0] + Mi[1, 1] * o[1]))
    layer = tex.transform((W, H), Image.AFFINE, data, Image.BICUBIC)
    pts = [tuple(o), tuple(o + u), tuple(o + u + v), tuple(o + v)]
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon(pts, fill=255)
    am = Image.fromarray((np.minimum(np.asarray(m), np.asarray(layer.split()[3])) * alpha).astype(np.uint8))
    img.paste(layer.convert("RGB"), (0, 0), am)
    if glow: ImageDraw.Draw(img).polygon(pts, outline=glow, width=3)

def flat(img, pts3, col, glow=None):
    pts = [iso(p) for p in pts3]
    ImageDraw.Draw(img).polygon(pts, fill=col)
    if glow: ImageDraw.Draw(img).polygon(pts, outline=glow, width=3)

def box(img, x0, y0, z0, x1, y1, z1, front=None, right=None, top=None, col=INNER, glow=None):
    """draw top, front (y0) and right (x1) faces"""
    if top is not None: tex_face(img, top, (x0, y1, z1), (x1 - x0, 0, 0), (0, y0 - y1, 0), glow)
    else: flat(img, [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], shade(col, 1.03), glow)
    if front is not None: tex_face(img, front, (x0, y0, z1), (x1 - x0, 0, 0), (0, 0, z0 - z1), glow)
    else: flat(img, [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], shade(col, 0.97), glow)
    if right is not None: tex_face(img, right, (x1, y0, z1), (0, y1 - y0, 0), (0, 0, z0 - z1), glow)
    else: flat(img, [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], shade(col, 0.86), glow)

STEP = 190 / 8
# objects: key -> draw(img, offset(dx,dy,dz), glow)
def mk_wall(key):
    def f(img, o, g):
        dx, dy, dz = o
        if key == "B": box(img, 0 + dx, 175 + dy, 0 + dz, 240 + dx, 180 + dy, 220 + dz, glow=g)
        if key == "C": box(img, 0 + dx, 5 + dy, 0 + dz, 5 + dx, 175 + dy, 220 + dz, glow=g)
        if key == "D":
            flat(img, [(235 + dx, 5 + dy, 220 + dz), (240 + dx, 5 + dy, 220 + dz), (240 + dx, 125 + dy, 220 + dz), (235 + dx, 125 + dy, 220 + dz)], EDGE)
            tex_face(img, TX["D"], (240 + dx, 5 + dy, 220 + dz), (0, 170, 0), (0, 0, -220), g)
        if key == "E": box(img, 5 + dx, 5 + dy, 185 + dz, 235 + dx, 175 + dy, 190 + dz, top=TX["E"], glow=g)
        if key == "A":
            box(img, 0 + dx, 0 + dy, 0 + dz, 240 + dx, 5 + dy, 220 + dz, front=TX["A"], glow=g)
    return f
UX0, UY0, UX1, UY1, UZ0 = 15, 85, 120, 170, 190
def mk_upper(key):
    def f(img, o, g):
        dx, dy, dz = o
        if key == "G2": box(img, UX0 + dx, UY1 - 5 + dy, UZ0 + dz, UX1 + dx, UY1 + dy, UZ0 + 135 + dz, glow=g)
        if key == "G3": box(img, UX0 + dx, UY0 + 5 + dy, UZ0 + dz, UX0 + 5 + dx, UY1 - 5 + dy, UZ0 + 135 + dz, glow=g)
        if key == "G4":
            flat(img, [(UX1 - 5 + dx, UY0 + 5 + dy, UZ0 + 135 + dz), (UX1 + dx, UY0 + 5 + dy, UZ0 + 135 + dz), (UX1 + dx, UY1 - 5 + dy, UZ0 + 135 + dz), (UX1 - 5 + dx, UY1 - 5 + dy, UZ0 + 135 + dz)], EDGE)
            tex_face(img, TX["G4"], (UX1 + dx, UY0 + 5 + dy, UZ0 + 135 + dz), (0, 75, 0), (0, 0, -135), g)
        if key == "G1": box(img, UX0 + dx, UY0 + dy, UZ0 + dz, UX1 + dx, UY0 + 5 + dy, UZ0 + 135 + dz, front=TX["G1"], glow=g)
        if key == "G5": box(img, UX0 - 5 + dx, UY0 - 5 + dy, UZ0 + 135 + dz, UX1 + 5 + dx, UY1 + 5 + dy, UZ0 + 142 + dz, top=TX["G5"], col=(214, 204, 180), glow=g)
    return f
def mk_step(i):
    def f(img, o, g):
        dx, dy, dz = o; y0 = -10 + i * STEP; z = (i + 1) * STEP
        box(img, 240 + dx, y0 + dy, 0 + dz, 287 + dx, y0 + STEP + dy, z + dz, front=RS[i], top=TR[i], col=(214, 200, 168), glow=g)
    return f
def F_obj(img, o, g):
    dx, dy, dz = o
    tex_face(img, TX["F"], (287 + dx, -10 + dy, 190 + dz), (0, 190, 0), (0, 0, -190), g)
def props(img, o, g):
    dx, dy, dz = o
    tex_face(img, TX["mat"], (140 + dx, 160 + dy, 190.5 + dz), (60, 0, 0), (0, -40, 0))
    for (jx, jy, jh, t) in ((150, 120, 22, "jar1"), (172, 132, 18, "jar2"), (-14 + dx, -22, 22, "jar1"), (4 + dx, -30, 22, "jar2")):
        z0 = 190 if jy > 0 else 0
        box(img, jx + (dx if jy > 0 else 0), jy + dy, z0 + dz, jx + 12 + (dx if jy > 0 else 0), jy + 12 + dy, z0 + jh + dz, front=TX[t].resize((60, 40)), col=(165, 88, 58))
    x1, y1 = iso((130, 30, 240 + dz)); x2, y2 = iso((222, 30, 240 + dz))
    ImageDraw.Draw(img).line([(x1, y1), (x2, y2)], fill=(90, 60, 34), width=2)
    tex_face(img, TX["cloth"], (150, 30, 240 + dz), (35, 0, 0), (0, 0, -28))
    tex_face(img, TX["cat"], (22, 2, 246 + dz), (24, 0, 0), (0, 0, -26))
    tex_face(img, TX["wood"], (122, -18 + dy, 20 + dz), (40, 0, 0), (0, 0, -20))
    tex_face(img, TX["grass"], (-4, -1, 10 + dz), (120, 0, 0), (0, 0, -10))

ORDER = ["B", "C", "E", "G2", "G3", "G4", "G1", "G5", "D", "A"] + [f"S{i}" for i in reversed(range(8))] + ["F", "P"]
OBJ = {k: mk_wall(k) for k in ("A", "B", "C", "D", "E")}
OBJ.update({k: mk_upper(k) for k in ("G1", "G2", "G3", "G4", "G5")})
OBJ.update({f"S{i}": mk_step(i) for i in range(8)}); OBJ["F"] = F_obj; OBJ["P"] = props
FROM = {"B": (0, 0, 160), "C": (-160, 0, 0), "D": (160, 0, 0), "E": (0, 0, 200), "A": (0, -180, 0), "G2": (0, 0, 160), "G3": (0, 0, 160), "G4": (0, 0, 160),
        "G1": (0, 0, 160), "G5": (0, 0, 120), "F": (120, 0, 0), "P": (0, 0, 60)}
for i in range(8): FROM[f"S{i}"] = (90, 0, 0)

STEPS = [
 ("Back wall and left side", "Stand back wall B. Glue left side C to its end, printed face out. Use plastic glue; hold 1 minute.", ["B", "C"]),
 ("Right side", "Glue right side D the same way. The cut stair gap goes at the back, top.", ["D"]),
 ("Roof slab", "Slide roof E in, printed side up, 30 mm below the top edge. Glue all round from below.", ["E"]),
 ("Front wall", "Close the box with front wall A. Check it is square; tape until dry.", ["A"]),
 ("Roof room walls", "Back G2, left G3, right G4, front G1, printed faces out. Glue at the back-left of the roof.", ["G2", "G3", "G4", "G1"]),
 ("Roof room lid", "Lid G5 on top, printed side up, overhanging about 5 mm all round.", ["G5"]),
 ("Stair side", "Glue stair side F against the right wall, its front end 10 mm past the front.", ["F"]),
 ("Steps", "Glue the treads and risers H between F and the wall, bottom step first.", [f"S{i}" for i in range(8)]),
 ("Props", "Jars, mat and cloth line on the roof, cat on the front parapet, firewood and jars at the door, grass along the base.", ["P"]),
 ("Finish", "Paint every white edge Limestone. Matte medium and fine sand on the base band, then one matte spray. Done.", []),
]
FT = lambda s, b=False: ImageFont.truetype("C:/Windows/Fonts/" + ("segoeuib.ttf" if b else "segoeui.ttf"), s)
GOLD = (242, 184, 75)

def ground(img):
    tex_face(img, TX["ground"], (-40, 215, 0), (360, 0, 0), (0, -270, 0))

def frame(placed, moving=None, t=1.0, glow_keys=(), si=0, total=len(STEPS)):
    img = Image.new("RGB", (W, H), (251, 250, 246))
    ground(img)
    for k in ORDER:
        if k in placed or k == moving:
            off = (0, 0, 0)
            if k == moving:
                e = 1 - (1 - t) ** 3
                off = tuple(v * (1 - e) for v in FROM[k])
            OBJ[k](img, off, GOLD if k in glow_keys or k == moving else None)
    dr = ImageDraw.Draw(img)
    dr.rectangle([760, 0, W, H], fill=(16, 20, 38))
    title, text, _ = STEPS[si]
    dr.text((800, 60), f"STEP {si+1} OF {total}", font=FT(22, True), fill=GOLD)
    dr.text((800, 96), title, font=FT(40, True), fill=(255, 255, 255))
    words = text.split(); lines = []; cur = ""
    for wd in words:
        if dr.textlength(cur + " " + wd, font=FT(24)) > 430: lines.append(cur); cur = wd
        else: cur = (cur + " " + wd).strip()
    lines.append(cur)
    for i, l in enumerate(lines): dr.text((800, 170 + i * 36), l, font=FT(24), fill=(214, 220, 238))
    for i in range(total):
        x = 800 + i * 42
        dr.rounded_rectangle([x, 640, x + 32, 648], 4, fill=GOLD if i <= si else (60, 66, 90))
    dr.text((800, 600), "Test house · 1:12 · one printed foam board", font=FT(18), fill=(150, 158, 185))
    return img

FPS = 15
frames = []; stills = []
placed = []
for si, (title, text, keys) in enumerate(STEPS):
    for _ in range(int(FPS * 0.8)): frames.append(frame(placed, None, 1, (), si))
    for k in keys:
        n = 7 if k.startswith("S") else 16
        for j in range(1, n + 1): frames.append(frame(placed, k, j / n, (), si))
        placed.append(k)
    hold = frame(placed, None, 1, tuple(keys), si)
    for _ in range(int(FPS * (2.2 if si < len(STEPS) - 1 else 4))): frames.append(hold)
    stills.append(frame(placed, None, 1, tuple(keys), si))
print("frames", len(frames), flush=True)
for i, fr in enumerate(frames): fr.save(f"{OUT}/f{i:04d}.png")
for i, s in enumerate(stills): s.save(f"{OUT}/still{i+1}.png")
ff = r"C:\Users\amduser2\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin\ffmpeg.exe"
subprocess.run([ff, "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{OUT}/f%04d.png", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "pp/test-house-assembly.mp4"], check=True)
print("video ok", flush=True)
