"""Controlla una voce allineata contro le parole dell'originale (parole_en.json):
segnala i tratti in cui l'originale parla e la voce italiana tace (buchi) e quelli in cui l'italiano
parla molto dopo che l'originale ha finito (sforamenti).
uso: python3 strumenti/controlla_sincro.py voce_allineata.(wav|mp3) progetti/<p>/parole_en.json [min_s]"""
import sys, json, subprocess
import numpy as np

SR = 16000
f, pj = sys.argv[1], sys.argv[2]; minimo = float(sys.argv[3]) if len(sys.argv) > 3 else 1.2
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
fr = int(0.05 * SR); env = np.array([np.sqrt(np.mean(x[i:i + fr] ** 2)) for i in range(0, len(x) - fr, fr)])
it = env > 0.01  # voce italiana attiva, a passi di 50 ms
en = np.zeros(len(it), bool)
for a, b, _ in json.load(open(pj)):
    en[int(a / 0.05):int(b / 0.05) + 1] = True
def tratti(m):
    out, s = [], None
    for i, v in enumerate(list(m) + [False]):
        if v and s is None: s = i
        if not v and s is not None: out.append((s * 0.05, i * 0.05)); s = None
    return out
# buco: l'originale parla, l'italiano tace (tolleranza: pause brevi dell'italiano)
from scipy.ndimage import binary_dilation
it_largo = binary_dilation(it, iterations=6)  # ±0.3 s
n = 0
for a, b in tratti(en & ~it_largo):
    if b - a >= minimo: print(f"BUCO      {int(a//60)}:{a%60:05.2f} - {int(b//60)}:{b%60:05.2f}  ({b-a:.1f}s: parla l'originale, l'italiano tace)"); n += 1
en_largo = binary_dilation(en, iterations=20)  # ±1 s
for a, b in tratti(it & ~en_largo):
    if b - a >= minimo: print(f"SFORA     {int(a//60)}:{a%60:05.2f} - {int(b//60)}:{b%60:05.2f}  ({b-a:.1f}s: parla l'italiano, l'originale tace)"); n += 1
print("ok, nessun buco" if n == 0 else f"{n} punti da controllare")
