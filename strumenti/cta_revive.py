"""CTA finale Revive Drum (offerta standard 1+1 / 2+2, spedizione gratuita, garanzia 60 giorni, scade a mezzanotte).

Uso: python3 -I strumenti/cta_revive.py SFONDO.mp4 T0 SCATOLA.png DURATA out.mp4
Sfondo in movimento (sfocato e schiarito) per non dare l'effetto fermo immagine; scatola con zoom lento;
pulsante che pulsa. Lascia libera la fascia dei sottotitoli (y 1140-1270).
"""
import math, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

R = '/home/user/prova/risorse/font/'
ANTON, M9, M7 = R + 'anton-latin-400-normal.woff', R + 'montserrat-latin-900-normal.woff', R + 'montserrat-latin-700-normal.woff'
W, H, FPS = 1080, 1920, 30
TEAL, ROSSO, BIANCO, SCURO = (10, 92, 110), (226, 27, 35), (255, 255, 255), (20, 40, 50)


def sfondo(src, t0, n):
    p = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-ss', str(t0), '-i', src, '-frames:v', str(n), '-vf',
                        f'fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=18:2',
                        '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    fr = [np.frombuffer(p[i:i + W * H * 3], np.uint8).reshape(H, W, 3) for i in range(0, len(p), W * H * 3)]
    return [fr[min(len(fr) - 1, int(j * len(fr) / n))] for j in range(n)]  # rallenta se il materiale e' corto


def centra(d, y, testo, font, colore, contorno=0, col_c=None):
    w = d.textlength(testo, font=font)
    d.text(((W - w) / 2, y), testo, font=font, fill=colore, stroke_width=contorno, stroke_fill=col_c)


def statico():
    """Testi fissi su livello trasparente."""
    L = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(L)
    centra(d, 120, 'REVIVE DRUM', ImageFont.truetype(M9, 78), TEAL)
    f1 = ImageFont.truetype(ANTON, 150)
    centra(d, 905, '1+1 GRATIS', f1, ROSSO, 8, BIANCO)
    centra(d, 1290, 'OPPURE 2+2 GRATIS', ImageFont.truetype(ANTON, 104), TEAL, 6, BIANCO)
    f3 = ImageFont.truetype(M7, 44)
    for i, t in enumerate(['✓ Spedizione gratuita', '✓ Garanzia soddisfatti o rimborsati 60 giorni']):
        t = t.replace('✓ ', '')
        tw = d.textlength(t, font=f3); x = (W - tw) / 2; y = 1440 + i * 66
        d.rounded_rectangle((x - 24, y - 6, x + tw + 24, y + 56), 26, fill=(255, 255, 255, 215))
        d.text((x, y), t, font=f3, fill=SCURO)
    centra(d, 1800, "L'offerta scade a mezzanotte", ImageFont.truetype(M7, 40), SCURO, 3, BIANCO)
    return L


def pulsante(s):
    bw, bh = int(560 * s), int(130 * s)
    L = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(L)
    x0, y0 = (W - bw) // 2, 1610 + (130 - bh) // 2
    d.rounded_rectangle((x0 + 6, y0 + 10, x0 + bw + 6, y0 + bh + 10), bh // 2, fill=(0, 0, 0, 90))
    d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), bh // 2, fill=ROSSO)
    f = ImageFont.truetype(M9, int(56 * s)); t = 'ACQUISTA ORA'
    tw = d.textlength(t, font=f); d.text(((W - tw) / 2, y0 + (bh - 68 * s) / 2), t, font=f, fill=BIANCO)
    return L


def main(src, t0, box, dur, out):
    n = int(round(float(dur) * FPS)); bg = sfondo(src, float(t0), n)
    sc = Image.open(box).convert('RGBA'); testi = statico()
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for j in range(n):
        t = j / FPS
        im = Image.fromarray(bg[j]).convert('RGBA')
        im = Image.alpha_composite(im, Image.new('RGBA', (W, H), (255, 255, 255, 120)))
        entra = min(1, t / 0.5)                     # la scatola entra con un piccolo zoom, poi zoom lento
        s = (0.85 + 0.15 * (1 - (1 - entra) ** 3)) * (1 + 0.04 * t / float(dur))
        bw = int(700 * s); b = sc.resize((bw, int(bw * sc.height / sc.width)), Image.LANCZOS)
        ombra = Image.new('RGBA', (W, H)); ombra.paste((0, 0, 0, 110), (0, 0, b.width, b.height), b)
        ombra = ombra.transform((W, H), Image.AFFINE, (1, 0, -((W - b.width) // 2 + 10), 0, 1, -(560 - b.height // 2 + 18))).filter(ImageFilter.GaussianBlur(16))
        im = Image.alpha_composite(im, ombra)
        im.alpha_composite(b, ((W - b.width) // 2, 560 - b.height // 2))
        im = Image.alpha_composite(im, testi)
        im = Image.alpha_composite(im, pulsante(1 + 0.05 * math.sin(t * 2 * math.pi * 1.2)))
        p.stdin.write(im.convert('RGB').tobytes())
    p.stdin.close(); p.wait()


if __name__ == '__main__':
    main(*sys.argv[1:6])
