"""Clip di una chat (stile app di messaggi, tema scuro): prima "sta scrivendo...", poi compare il messaggio.

Uso: python3 -I strumenti/chat_messaggio.py "NOME CONTATTO" "TESTO DEL MESSAGGIO" DURATA out.mp4
"""
import subprocess, sys, textwrap
from PIL import Image, ImageDraw, ImageFont

R = '/home/user/prova/risorse/font/'
M5, M7 = R + 'montserrat-latin-500-normal.woff', R + 'montserrat-latin-700-normal.woff'
W, H, FPS = 1080, 1920, 30
SF, BAR, BOLLA, GRIGIO = (11, 20, 26), (31, 44, 52), (32, 44, 51), (134, 150, 160)


def base(nome):
    im = Image.new('RGB', (W, H), SF); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 190), fill=BAR)
    d.ellipse((40, 60, 130, 150), fill=(70, 90, 100))
    d.text((160, 62), nome, font=ImageFont.truetype(M7, 50), fill=(235, 240, 242))
    d.text((160, 122), 'online', font=ImageFont.truetype(M5, 34), fill=GRIGIO)
    f = ImageFont.truetype(M5, 32); t = 'Oggi'; tw = d.textlength(t, font=f)
    d.rounded_rectangle(((W - tw) / 2 - 22, 240, (W + tw) / 2 + 22, 296), 16, fill=BAR)
    d.text(((W - tw) / 2, 248), t, font=f, fill=GRIGIO)
    return im


def bolla(im, testo, k=1.0):
    d = ImageDraw.Draw(im); f = ImageFont.truetype(M5, 58)
    righe = textwrap.wrap(testo, 24); lh = 78
    bw = max(d.textlength(r, font=f) for r in righe) + 80; bh = len(righe) * lh + 90
    x0, y0 = 50, 340
    s = 0.85 + 0.15 * k  # piccolo "pop" quando compare
    lay = Image.new('RGBA', (W, H)); dl = ImageDraw.Draw(lay)
    dl.rounded_rectangle((x0, y0, x0 + bw * s, y0 + bh * s), 28, fill=BOLLA + (int(255 * k),))
    fs = ImageFont.truetype(M5, int(58 * s))
    for i, r in enumerate(righe):
        dl.text((x0 + 40 * s, y0 + (30 + i * lh) * s), r, font=fs, fill=(235, 240, 242, int(255 * k)))
    dl.text((x0 + bw * s - 110, y0 + bh * s - 50), '10:41', font=ImageFont.truetype(M5, 28), fill=GRIGIO + (int(255 * k),))
    return Image.alpha_composite(im.convert('RGBA'), lay).convert('RGB')


def puntini(im, t):
    d = ImageDraw.Draw(im); d.rounded_rectangle((50, 340, 230, 440), 28, fill=BOLLA)
    for i in range(3):
        a = 0.35 + 0.65 * max(0, 1 - abs(((t * 3) % 1.5) - i * 0.4) * 2)
        c = tuple(int(GRIGIO[j] * a + BOLLA[j] * (1 - a)) for j in range(3))
        d.ellipse((85 + i * 45, 375, 115 + i * 45, 405), fill=c)
    return im


def main(nome, testo, dur, out):
    n = int(round(float(dur) * FPS)); b = base(nome); scrive = min(0.9, float(dur) * 0.25)
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for j in range(n):
        t = j / FPS; im = b.copy()
        im = puntini(im, t) if t < scrive else bolla(im, testo, min(1, (t - scrive) / 0.2))
        z = 1 + 0.03 * t / float(dur)  # zoom lento, cosi' l'immagine non e' mai ferma
        if z > 1:
            w2, h2 = int(W * z), int(H * z); im = im.resize((w2, h2), Image.BICUBIC).crop(((w2 - W) // 2, 0, (w2 - W) // 2 + W, H))
        p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait()


if __name__ == '__main__':
    main(*sys.argv[1:5])
