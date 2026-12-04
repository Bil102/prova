"""Titolo grafico a box impilati (bianco/rosso), stile approvato dall utente.
uso: python3 strumenti/banner_box.py out.png "TESTO RIGA|PAROLE,CHIAVE|b" "ALTRA RIGA|CHIAVE|r" ...  (b = box bianco, r = box rosso)"""
import sys
from PIL import Image, ImageDraw, ImageFont
F = "/home/user/prova/risorse/font/montserrat-latin-900-normal.woff"
W = 1080; d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
# argomenti: out, poi gruppi "testo|chiavi|stile" (stile b = box bianco, r = box rosso)
out, righe = sys.argv[1], [a.split("|") for a in sys.argv[2:]]
size = 96
while max(d.textlength(t, font=ImageFont.truetype(F, size)) for t, _, _ in righe) > W * 0.84: size -= 2
f = ImageFont.truetype(F, size); asc, desc = f.getmetrics(); px, py = int(size * .42), int(size * .26)
pezzi = []
for i, (t, k, s) in enumerate(righe):
    fondo, col, colk = ((255, 255, 255, 255), (0, 0, 0), (225, 20, 30)) if s == "b" else ((225, 20, 30, 255), (255, 255, 255), (255, 222, 0))
    lw = d.textlength(t, font=f); im = Image.new("RGBA", (int(lw) + 2 * px, asc + desc // 3 + 2 * py), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    dr.rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius=int(size * .3), fill=fondo); x = px
    for p in t.split():
        dr.text((x, py), p, font=f, fill=colk if p.strip(",.?!:") in k.split(",") else col); x += d.textlength(p + " ", font=f)
    pezzi.append(im.rotate([0.8, -0.8, 1.2][i % 3], expand=True, resample=Image.BICUBIC))
H = sum(p.height for p in pezzi) - 14 * (len(pezzi) - 1); Wb = max(p.width for p in pezzi)
im = Image.new("RGBA", (Wb, H), (0, 0, 0, 0)); y = 0
for p in pezzi: im.alpha_composite(p, ((Wb - p.width) // 2, y)); y += p.height - 14
im.save(out)
