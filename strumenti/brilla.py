"""Effetto "cestello che brilla" per le clip di dream outcome: un riflesso di luce diagonale che attraversa
l'inquadratura e qualche scintillio a stella sui punti piu' chiari del metallo. Tutto in locale (OpenCV + ffmpeg).

Uso: python3 -I strumenti/brilla.py in.mp4 out.mp4 [inizio] [durata] [--specchia]
"""
import subprocess
import sys

import cv2
import numpy as np


def stella(img, x, y, r, a):
    """Scintillio a croce con alone, intensita' a (0-1), sommato in modo additivo."""
    s = np.zeros_like(img, dtype=np.float32)
    c = (255 * a, 255 * a, 255 * a)
    cv2.line(s, (x - r, y), (x + r, y), c, 2, cv2.LINE_AA)
    cv2.line(s, (x, y - r), (x, y + r), c, 2, cv2.LINE_AA)
    r2 = int(r * 0.45)
    cv2.line(s, (x - r2, y - r2), (x + r2, y + r2), c, 1, cv2.LINE_AA)
    cv2.line(s, (x - r2, y + r2), (x + r2, y - r2), c, 1, cv2.LINE_AA)
    s = cv2.GaussianBlur(s, (0, 0), 1.2) + cv2.GaussianBlur(s, (0, 0), 6) * 0.8
    return s


def main():
    a = sys.argv[1:]
    specchia = '--specchia' in a
    a = [x for x in a if x != '--specchia']
    src, out = a[0], a[1]
    t0 = float(a[2]) if len(a) > 2 else 0.0
    dur = float(a[3]) if len(a) > 3 else None
    cap = cv2.VideoCapture(src)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    cap.set(cv2.CAP_PROP_POS_MSEC, t0 * 1000)
    frames = []
    while True:
        ok, fr = cap.read()
        if not ok or (dur and len(frames) >= dur * fps):
            break
        fr = cv2.resize(fr, (1080, 1920))
        frames.append(cv2.flip(fr, 1) if specchia else fr)
    n = len(frames)
    # punti chiari (riflessi del metallo) scelti sul primo fotogramma, lontani tra loro
    g = cv2.cvtColor(frames[0], cv2.COLOR_BGR2GRAY)
    pts = cv2.goodFeaturesToTrack(g, 40, 0.05, 160, mask=(g > np.percentile(g, 92)).astype(np.uint8))
    pts = [] if pts is None else [tuple(map(int, p.ravel())) for p in pts][:7]
    rng = np.random.default_rng(3)
    fasi = rng.uniform(0, 1, len(pts))
    yy, xx = np.mgrid[0:1920, 0:1080].astype(np.float32)
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920',
                          '-r', str(fps), '-i', '-', '-c:v', 'libx264', '-crf', '16', '-preset', 'fast', '-pix_fmt', 'yuv420p', out],
                         stdin=subprocess.PIPE)
    for k, fr in enumerate(frames):
        u = k / max(n - 1, 1)
        f = fr.astype(np.float32) * 1.06 + 4  # un filo piu' luminoso
        # riflesso: banda diagonale morbida che scorre da sinistra in alto a destra in basso
        pos = -900 + u * 3400
        d = (xx * 0.8 + yy * 0.6) - pos
        banda = np.exp(-(d / 120) ** 2) * 0.55 + np.exp(-(d / 30) ** 2) * 0.35
        f += banda[..., None] * 255 * 0.55
        for (x, y), ph in zip(pts, fasi):
            ii = max(0.0, np.sin(2 * np.pi * (u * 1.6 + ph))) ** 3
            if ii > 0.05:
                f += stella(fr, x, y, 46, ii)
        p.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close()
    p.wait()
    print(out, n, 'fotogrammi', len(pts), 'scintillii')


if __name__ == '__main__':
    main()
