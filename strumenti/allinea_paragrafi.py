"""Allinea un voiceover a un solo narratore ai tempi dell'originale, paragrafo per paragrafo.
Ogni paragrafo di script_it.txt viene ritagliato dal voiceover (tempi delle parole da Whisper, parole_it.json)
e messo dove nell'originale inizia la frase inglese corrispondente (ancore: prime parole inglesi o secondi,
una per paragrafo, cercate in ordine in parole_en.json). Se un paragrafo non ci sta prima del successivo
viene accelerato (max `--max`, default 1.25); i paragrafi più corti restano a velocità naturale.
uso: python3 strumenti/allinea_paragrafi.py progetti/<p> ancore.json uscita.wav [--max 1.25]"""
import sys, json, re, difflib, subprocess, unicodedata
import numpy as np

SR = 44100


def norm(s):
    s = unicodedata.normalize("NFD", s.lower()); s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9 ]", "", re.sub(r"[-]", " ", s))


def leggi(f):
    x = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(x, np.float32).copy()


def atempo(x, f):
    if abs(f - 1) < 0.01: return x
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"atempo={f:.4f}", "-f", "f32le", "-"], input=x.tobytes(), capture_output=True)
    return np.frombuffer(p.stdout, np.float32).copy()


def main():
    P, anc, out = sys.argv[1:4]
    vmax = float(sys.argv[sys.argv.index("--max") + 1]) if "--max" in sys.argv else 1.25
    voce = leggi(P + "/voiceover_it.mp3")
    pit = json.load(open(P + "/parole_it.json")); pen = json.load(open(P + "/parole_en.json"))
    durata = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", P + "/originale.mp4"], capture_output=True, text=True).stdout)
    paragrafi = [p for p in re.split(r"\n\s*\n", open(P + "/script_it.txt").read()) if p.strip() and not re.fullmatch(r"\[[^\]]*\]", p.strip())]
    # parole dello script (con il paragrafo di appartenenza) abbinate alle parole di Whisper
    sw, sp = [], []
    for k, p in enumerate(paragrafi):
        for w in norm(re.sub(r"\[[^\]]*\]", "", p)).split(): sw.append(w); sp.append(k)
    ww = [norm(w[2]).strip() for w in pit]
    sm = difflib.SequenceMatcher(None, sw, ww, autojunk=False); mappa = {}
    for a, b, n in sm.get_matching_blocks():
        for j in range(n): mappa[a + j] = b + j
    inizio_par = []
    for k in range(len(paragrafi)):
        idx = [i for i in range(len(sw)) if sp[i] == k and i in mappa]
        if not idx: raise SystemExit(f"paragrafo {k+1} non trovato nella voce")
        inizio_par.append(mappa[idx[0]])
    # ancore inglesi
    pn = [norm(w[2]).strip() for w in pen]; ancore = json.load(open(anc)); tempi = []; da = 0
    assert len(ancore) == len(paragrafi), (len(ancore), len(paragrafi))
    for a in ancore:
        if isinstance(a, (int, float)): tempi.append(float(a)); continue
        q = norm(a).split()
        for k in range(da, len(pn)):
            if pn[k:k + len(q)] == q: tempi.append(pen[k][0]); da = k + 1; break
        else: raise SystemExit(f"ancora non trovata: {a}")

    def quieto(t0, t1):
        """punto più silenzioso tra fine di una parola e inizio della successiva"""
        a_, b_ = int(max(0, t0 - 0.03) * SR), int((t1 + 0.1) * SR)
        if b_ - a_ < 200: return (t0 + t1) / 2
        e = np.convolve(np.abs(voce[a_:b_]), np.ones(220) / 220, "same"); return (a_ + int(np.argmin(e))) / SR

    tagli = [max(0.0, pit[inizio_par[0]][0] - 0.15)]
    for k in range(1, len(paragrafi)):
        j = inizio_par[k]; tagli.append(quieto(pit[j - 1][1], pit[j][0]))
    tagli.append(len(voce) / SR)
    traccia = np.zeros(int((durata + 3) * SR), np.float32); fine_prec = 0.0
    for k in range(len(paragrafi)):
        seg = voce[int(tagli[k] * SR):int(tagli[k + 1] * SR)].copy()
        # tolgo il silenzio in testa e in coda
        e = np.convolve(np.abs(seg), np.ones(441) / 441, "same"); v = np.where(e > 0.008)[0]
        if len(v): seg = seg[max(0, v[0] - 441):v[-1] + 2205]
        n_ = int(0.008 * SR); seg[:n_] *= np.linspace(0, 1, n_); seg[-n_:] *= np.linspace(1, 0, n_)
        t0 = max(tempi[k], fine_prec + 0.15)
        prossimo = tempi[k + 1] if k + 1 < len(paragrafi) else durata - 1.0
        spazio = prossimo - t0 - 0.12; d = len(seg) / SR; f = 1.0
        if d > spazio > 0.5:
            f = min(d / spazio, vmax); seg = atempo(seg, f)
        a_ = int(t0 * SR); traccia[a_:a_ + len(seg)] += seg[:len(traccia) - a_]; fine_prec = t0 + len(seg) / SR
        nota = "  <-- sfora" if fine_prec > prossimo + 0.3 else ""
        print(f"P{k+1:02d} ancora {tempi[k]:6.1f}  parte {t0:6.1f}  dura {d:5.1f}  x{f:.2f}  fine {fine_prec:6.1f}  prossimo {prossimo:6.1f}{nota}")
    traccia = traccia[:int(durata * SR)]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", out], input=np.clip(traccia, -1, 1).tobytes())


if __name__ == "__main__":
    main()
