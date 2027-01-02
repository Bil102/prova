"""Come sostituisci_testo.py ma per scritte su sfondi che cambiano (pannelli trasparenti, dissolvenze):
per ogni fotogramma toglie la scritta vecchia con inpaint *su quel fotogramma* e ridisegna quella nuova.
Più fasi (scene) con il loro fotogramma di riferimento; omografie interpolate dove il tracciamento fallisce.
uso: python3 strumenti/sostituisci_testo_dinamico.py spec.json"""
import json, sys, os, subprocess
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "risorse", "font", "montserrat-latin-{}-normal.woff")
sift = cv2.SIFT_create(4000); bf = cv2.BFMatcher()

def H_di(kd, fr, minimo=12):
    kr, dr = kd; kf, df = sift.detectAndCompute(cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY), None)
    if df is None or dr is None: return None
    good = [m for m, n in bf.knnMatch(dr, df, k=2) if m.distance < 0.75 * n.distance]
    if len(good) < minimo: return None
    H, inl = cv2.findHomography(np.float32([kr[m.queryIdx].pt for m in good]), np.float32([kf[m.trainIdx].pt for m in good]), cv2.RANSAC, 4.0)
    return H / H[2, 2] if H is not None and inl.sum() >= minimo else None

def rendi(fr, q, e, sc=3):
    q = np.float32(q); w = int(np.linalg.norm(q[1] - q[0])); h = int(np.linalg.norm(q[3] - q[0]))
    if w < 6 or h < 4: return fr
    W, Hh = w * sc, h * sc; R = np.float32([[0, 0], [W, 0], [W, Hh], [0, Hh]])
    M = cv2.getPerspectiveTransform(q, R); patch = cv2.warpPerspective(fr, M, (W, Hh), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    g = cv2.cvtColor(patch, cv2.COLOR_BGR2GRAY).astype(np.int16); bg = cv2.medianBlur(patch, (max(3, Hh // 2) | 1)); gb = cv2.cvtColor(bg, cv2.COLOR_BGR2GRAY).astype(np.int16)
    scuro = (gb - g) > e.get("soglia", 18)
    if scuro.sum() > 20:
        px = patch[scuro]; lum = px.mean(1); col = px[lum <= np.percentile(lum, 25)].mean(0)
    else: col = np.array(e.get("colore", [40, 40, 40])[::-1], float)
    # bordo esterno del riquadro escluso dalla maschera (niente cornici)
    b = 2 * sc; scuro[:b] = False; scuro[-b:] = False; scuro[:, :b] = False; scuro[:, -b:] = False
    mk = cv2.dilate(scuro.astype(np.uint8) * 255, np.ones((3, 3), np.uint8), iterations=2 * sc)
    pul = cv2.inpaint(patch, mk, 5, cv2.INPAINT_TELEA)
    if e.get("riempi") == "locale":  # solo i pixel della scritta vecchia, col colore medio della carta intorno (niente aloni né rettangoli)
        w = (mk == 0).astype(np.float32); k = max(9, Hh // 3) | 1
        num = cv2.blur(patch.astype(np.float32) * w[..., None], (k, k)); den = cv2.blur(w, (k, k))[..., None]
        fill = np.where(den > 0.02, num / np.maximum(den, 1e-3), patch).astype(np.float32)
        a = cv2.GaussianBlur(mk.astype(np.float32) / 255, (0, 0), sc)[..., None]
        pul = (patch * (1 - a) + fill * a).astype(np.uint8)
    elif e.get("riempi"):  # cartello a tinta unita: colore mediano dello sfondo, niente aloni della scritta vecchia
        pul = cv2.GaussianBlur(cv2.resize(cv2.resize(pul, (4, 3), interpolation=cv2.INTER_AREA), (W, Hh)), (0, 0), 3)
    im = Image.fromarray(cv2.cvtColor(pul, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im)
    righe = e["righe"]; n = len(righe); fs = int(Hh / n * e.get("scala", 0.72))
    k = e.get("comprimi", 1.0)  # >1: caratteri stretti e alti (testo disegnato largo k volte, poi ristretto)
    if k != 1.0: base = im; W0 = W; W = int(W * k); im = Image.new("RGBA", (W, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    fn = ImageFont.truetype(e.get("font") or FONT.format(e.get("peso", 500)), fs)
    while max(fn.getlength(r) for r in righe) > W * 0.98 and fs > 6: fs -= 1; fn = ImageFont.truetype(e.get("font") or FONT.format(e.get("peso", 500)), fs)
    lh = Hh / n; bb = fn.getbbox("Ag")
    for i, r in enumerate(righe):
        tw = fn.getlength(r); x = {"left": 0, "center": (W - tw) / 2, "right": W - tw}[e.get("allinea", "left")]
        d.text((x, i * lh + (lh - (bb[3] - bb[1])) / 2 - bb[1]), r, font=fn, fill=tuple(int(v) for v in col[::-1]))
    if k != 1.0: lay = im.resize((W0, Hh), Image.LANCZOS); base = base.convert("RGBA"); base.alpha_composite(lay); im = base.convert("RGB"); W = W0
    nuovo = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
    if e.get("sfoca"): nuovo = cv2.GaussianBlur(nuovo, (0, 0), e["sfoca"] * sc)  # per scritte già sfocate nel video
    Mi = cv2.getPerspectiveTransform(R, q); h0, w0 = fr.shape[:2]
    back = cv2.warpPerspective(nuovo, Mi, (w0, h0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    mm = np.zeros((h0, w0), np.uint8); cv2.fillConvexPoly(mm, np.int32(q), 255); mm = cv2.erode(mm, np.ones((3, 3), np.uint8))
    m = cv2.GaussianBlur(mm.astype(np.float32) / 255, (5, 5), 0)[..., None]
    return (fr * (1 - m) + back * m).astype(np.uint8)

def main():
    s = json.load(open(sys.argv[1])); cap = cv2.VideoCapture(s["video"]); fps = cap.get(5)
    def fr(n): cap.set(1, n); return cap.read()[1]
    fasi = []
    for f in s["fasi"]:
        ref = fr(f["rif"]); m = np.zeros(ref.shape[:2], np.uint8); x0, y0, x1, y1 = f["roi"]; m[y0:y1, x0:x1] = 255
        fasi.append(dict(f, kd=sift.detectAndCompute(cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY), m)))
    n0 = min(f["inizio"] for f in fasi); n1 = max(f["fine"] for f in fasi)
    cap.set(1, n0); frames = []; Hs = []
    for n in range(n0, n1):
        ok, im = cap.read(); frames.append(im); fa = next(f for f in fasi if f["inizio"] <= n < f["fine"])
        Hs.append(H_di(fa["kd"], im))
    # interpola le omografie mancanti dentro la stessa fase
    for fa in fasi:
        idx = [i for i in range(len(Hs)) if fa["inizio"] <= n0 + i < fa["fine"]]
        ok = [i for i in idx if Hs[i] is not None]
        for i in idx:
            if Hs[i] is None and ok:
                a = max([j for j in ok if j < i], default=None); b = min([j for j in ok if j > i], default=None)
                if a is None: Hs[i] = Hs[b]
                elif b is None: Hs[i] = Hs[a]
                else: t = (i - a) / (b - a); Hs[i] = Hs[a] * (1 - t) + Hs[b] * t
    print("omografie trovate:", sum(h is not None for h in Hs), "/", len(Hs))
    out = []
    for i, (im, H) in enumerate(zip(frames, Hs)):
        if H is None: out.append(im); continue
        fa = next(f for f in fasi if f["inizio"] <= n0 + i < f["fine"])
        for e in fa["modifiche"]:
            q = cv2.perspectiveTransform(np.float32(e["quad"])[None], H)[0]; im = rendi(im, q, e)
        out.append(im)
    h, w = out[0].shape[:2]
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
                          "-vf", f"setpts=PTS/{s.get('velocita', 1.0)}", "-c:v", "libx264", "-crf", "15", "-pix_fmt", "yuv420p", s["uscita"]], stdin=subprocess.PIPE)
    for im in out: p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait(); print("ok", s["uscita"], len(out), "fotogrammi da", n0, "a", n1)

if __name__ == "__main__":
    main()
