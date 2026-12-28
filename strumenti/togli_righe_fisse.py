"""Toglie le righe orizzontali sottili rimaste ferme nella stessa posizione (residui di sottotitoli puliti male).
uso: python3 togli_righe_fisse.py in.mp4 out.mp4"""
import subprocess, sys
import cv2, numpy as np
src, out = sys.argv[1:3]
c = cv2.VideoCapture(src); fr = []
while True:
    ok, f = c.read()
    if not ok: break
    fr.append(f)
acc = np.zeros(fr[0].shape[:2], np.float32)
k = cv2.getStructuringElement(cv2.MORPH_RECT, (120, 1))
for f in fr:
    g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.int16)
    vic = (np.roll(g, 6, 0) + np.roll(g, -6, 0)) // 2
    m = ((np.abs(g - vic)) > 18).astype(np.uint8)
    acc += cv2.morphologyEx(m, cv2.MORPH_OPEN, k)
sel = acc / len(fr) > 0.2
sel[:40] = False; sel[-40:] = False
mask = np.zeros(sel.shape, np.uint8)
righe = np.where(sel.sum(axis=1) > 80)[0]
for y in righe:  # fascia sottile su tutta la lunghezza della riga
    xs = np.where(sel[y])[0]
    mask[max(0, y - 7):y + 8, max(0, xs.min() - 14):xs.max() + 15] = 255
print('pixel maschera', int((mask > 0).sum()), 'righe', sorted(set(np.where(mask.any(axis=1))[0][::8].tolist()))[:20])
p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{fr[0].shape[1]}x{fr[0].shape[0]}', '-r', '30', '-i', '-',
                      '-c:v', 'libx264', '-crf', '14', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
for f in fr: p.stdin.write(cv2.inpaint(f, mask, 6, cv2.INPAINT_TELEA).tobytes())
p.stdin.close(); p.wait()
