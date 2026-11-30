"""Cerca stacchi nella voce: tagli bruschi (il suono passa di colpo da forte a silenzio assoluto, o viceversa,
senza dissolvenza) e frammenti isolati brevissimi tra due silenzi. Le pause normali non vengono segnalate.
uso: python3 strumenti/controlla_stacchi.py voce.mp3 [soglia_picco=0.08]"""
import sys, subprocess, numpy as np
SR = 44100
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                 capture_output=True).stdout, np.float32)
soglia = float(sys.argv[2]) if len(sys.argv) > 2 else 0.08
a = np.abs(x); f = int(SR * 0.004)                      # finestra 4 ms
muto = np.convolve(a, np.ones(f) / f, "same") < 0.0005
bordi = np.flatnonzero(np.diff(muto.astype(np.int8)))   # passaggi suono<->silenzio
sospetti = []
for b in bordi:
    entra = muto[b + 1]                                 # True: da suono a silenzio
    lato = a[max(0, b - f):b] if entra else a[b + 1:b + 1 + f]
    if lato.size and lato.max() > soglia:
        sospetti.append((b / SR, "taglio brusco " + ("in uscita" if entra else "in entrata") + f" (picco {lato.max():.2f})"))
# frammenti isolati: suono < 120 ms tra due silenzi lunghi almeno 50 ms
seg = np.split(np.arange(len(muto)), bordi + 1)
for i in range(1, len(seg) - 1):
    s = seg[i]
    if not muto[s[0]] and len(s) < 0.12 * SR and len(seg[i - 1]) > 0.05 * SR and len(seg[i + 1]) > 0.05 * SR and a[s].max() > 0.02:
        sospetti.append((s[0] / SR, f"frammento isolato {len(s) / SR:.2f}s"))
for t, d in sorted(sospetti): print(f"{int(t // 60)}:{t % 60:05.2f}  {d}")
print("ok, nessuno stacco" if not sospetti else f"{len(sospetti)} punti da controllare")
