import base64, io, html, subprocess, os
from PIL import Image
src = open("assemble.py", encoding="utf-8").read()
start = src.index("STEPS = ["); end = src.index("]\n", src.index('("Finish"')) + 2
exec(src[start:end])
E = html.escape
cells = ""
for i, (t, txt, keys) in enumerate(STEPS):
    im = Image.open(f"pp/anim/still{i+1}.png").crop((0, 60, 760, 720)).resize((380, 330))
    b = io.BytesIO(); im.save(b, "JPEG", quality=88)
    u = "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
    cells += f'<div class="c"><img src="{u}"><div class="n">{i+1}</div><b>{E(t)}</b><p>{E(txt)}</p></div>'
page = f"""<!doctype html><html><head><meta charset="utf-8"><title>Test House Assembly</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&family=Space+Grotesk:wght@600;700&display=swap">
<style>@page{{size:420mm 297mm;margin:0}}*{{box-sizing:border-box}}html,body{{margin:0;background:#fbfaf6;color:#23222a;font:12px/1.4 Inter,'Segoe UI',Arial,sans-serif}}
.p{{width:420mm;height:297mm;padding:8mm 10mm;overflow:hidden}}
header{{border-bottom:3px solid #23222a;padding-bottom:5px;margin-bottom:5mm;display:flex;justify-content:space-between;align-items:flex-end}}
h1{{font:700 28px 'Space Grotesk',Inter;margin:0}} h1 span{{color:#b07a12}} .sub{{color:#4c4b55;font-size:13px}}
.g{{display:grid;grid-template-columns:repeat(5,1fr);gap:4mm}}
.c{{position:relative;background:#fff;border:1px solid #d9d4c6;border-radius:10px;padding:6px 9px 8px}}
.c img{{width:100%;display:block;border-radius:6px}} .c b{{font:700 14px 'Space Grotesk';display:block;margin-top:4px}} .c p{{margin:3px 0 0;font-size:11.6px}}
.n{{position:absolute;left:12px;top:10px;width:30px;height:30px;border-radius:50%;background:#101426;color:#F2B84B;font:700 16px 'Space Grotesk';display:grid;place-items:center}}
.tips{{margin-top:4mm;display:grid;grid-template-columns:repeat(4,1fr);gap:4mm}} .t{{background:#fff;border:1px solid #d9d4c6;border-radius:10px;padding:7px 10px;font-size:11.6px}} .t b{{display:block;font:700 12.5px 'Space Grotesk';text-transform:uppercase;letter-spacing:.05em;margin-bottom:2px}}
.warn{{background:#fbeeeb;border-color:#a8322c}}</style></head><body><section class="p">
<header><div><h1>Test house <span>· assembly in 10 steps</span></h1><div class="sub">Gold outline = the piece you add in that step. Same steps as the video test-house-assembly.mp4.</div></div><div class="sub">About 1.5 hours after cutting · glue, tape, steel rule, cutter</div></header>
<div class="g">{cells}</div>
<div class="tips"><div class="t"><b>Glue</b>Plastic glue (Fevibond) or superglue gel for PVC. Not PVA or Fevicol white: it will not hold on PVC.</div>
<div class="t"><b>Printed face out</b>Every wall's print faces outward; the roof and lid print faces up. Check before glue.</div>
<div class="t"><b>Square corners</b>Hold each joint against a book or box corner while it sets; masking tape on the inside.</div>
<div class="t warn"><b>No shine</b>After assembly: paint white edges Limestone, sand on the base band, one matte spray.</div></div>
</section></body></html>"""
open("pp/assembly.html", "w", encoding="utf-8").write(page)
print("ok")
