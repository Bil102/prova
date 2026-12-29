"""Titoli grafici degli hook in stili diversi (uno per hook), PNG trasparente 1080 px di larghezza.
Marcatura nelle righe: {parola} = colore di evidenza, _parola_ = sottolineata, ~parola~ = barrata in rosso."""
import re
from PIL import Image, ImageDraw, ImageFilter, ImageFont

R = '/home/user/prova/risorse/font/'
ANTON = R + 'anton-latin-400-normal.woff'
MONT = R + 'montserrat-latin-700-normal.woff'
INTER = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
BIANCO, NERO, ROSSO, GIALLO = (255, 255, 255), (0, 0, 0), (226, 27, 35), (255, 214, 0)
BLU, VERDE = (18, 86, 214), (28, 158, 72)

STILI = {
    # nome: font, testo, evidenza, sfondo riga (None = senza box), forma, contorno testo
    'bianco_rosso':   dict(font=MONT, size=74, righe=[(NERO, BIANCO), (BIANCO, ROSSO)], ev=ROSSO, forma='box', raggio=22),
    'fascia_rossa':   dict(font=ANTON, size=96, righe=[(BIANCO, ROSSO)], ev=GIALLO, forma='fascia'),
    'box_blu':        dict(font=MONT, size=70, righe=[(BIANCO, BLU)], ev=GIALLO, forma='box_unico', raggio=26),
    'enorme':         dict(font=ANTON, size=150, righe=[(BIANCO, None), (ROSSO, None)], ev=GIALLO, forma='libero', contorno=9),
    'bianco_giallo':  dict(font=MONT, size=66, righe=[(NERO, BIANCO)], ev=GIALLO, forma='box_unico', raggio=30, ev_sfondo=True),
    'citazione':      dict(font=INTER, size=78, righe=[(BIANCO, None)], ev=(70, 220, 110), forma='libero', contorno=7, virgolette=True),
    'nero_giallo':    dict(font=ANTON, size=104, righe=[(GIALLO, NERO)], ev=BIANCO, forma='box', raggio=0),
    'sfalsati':       dict(font=ANTON, size=100, righe=[(NERO, GIALLO), (NERO, BIANCO)], ev=ROSSO, forma='box', raggio=8, ruota=[-3, 2], sfalsa=[-40, 50]),
    'fascia_gialla':  dict(font=ANTON, size=100, righe=[(NERO, GIALLO)], ev=ROSSO, forma='fascia'),
    'rosso_arrot':    dict(font=MONT, size=78, righe=[(BIANCO, ROSSO)], ev=GIALLO, forma='box', raggio=40),
    'bianco_rossonero': dict(font=INTER, size=80, righe=[(NERO, BIANCO)], ev=ROSSO, forma='box_unico', raggio=18),
    'fascia_sottile': dict(font=ANTON, size=124, righe=[(BIANCO, None)], ev=GIALLO, forma='libero', contorno=8, barretta=ROSSO),
    'domanda_verde':  dict(font=INTER, size=82, righe=[(BIANCO, None)], ev=(70, 220, 110), forma='libero', contorno=8),
    'box_verde':      dict(font=MONT, size=64, righe=[(BIANCO, VERDE)], ev=GIALLO, forma='box_unico', raggio=24),
    'barrato':        dict(font=INTER, size=82, righe=[(NERO, BIANCO)], ev=ROSSO, forma='box', raggio=16),
}


def _pezzi(riga):
    """[(testo, tipo)] con tipo in {'', 'ev', 'sott', 'barr'}."""
    out = []
    for t in re.split(r'(\{[^}]*\}|_[^_]*_|~[^~]*~)', riga):
        if not t: continue
        if t[0] == '{': out.append((t[1:-1], 'ev'))
        elif t[0] == '_': out.append((t[1:-1], 'sott'))
        elif t[0] == '~': out.append((t[1:-1], 'barr'))
        else: out.append((t, ''))
    return out


def titolo(righe, stile, path, larghezza_max=960):
    s = STILI[stile]; W = 1080; size = s['size']
    testo = lambda r: ''.join(t for t, _ in _pezzi(r))
    while True:
        f = ImageFont.truetype(s['font'], size)
        if max(f.getlength(testo(r)) for r in righe) <= larghezza_max - 2 * (34 if s['forma'] != 'libero' else 0): break
        size -= 2
    asc, desc = f.getmetrics(); hl = asc + desc
    pad_x, pad_y = (34, int(size * 0.22)) if s['forma'] != 'libero' else (0, 0)
    gap = 14 if s['forma'] in ('box', 'libero') else 0
    if s['forma'] == 'fascia': gap = 0
    line_h = hl + 2 * pad_y
    H = line_h * len(righe) + gap * (len(righe) - 1) + 80 + (30 if s.get('barretta') else 0)
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    y0 = 40 + (30 if s.get('barretta') else 0)
    larg = [f.getlength(testo(r)) for r in righe]
    if s['forma'] == 'box_unico':
        bw = max(larg) + 2 * pad_x; bx = (W - bw) / 2
        d.rounded_rectangle([bx, y0, bx + bw, y0 + line_h * len(righe)], radius=s.get('raggio', 0), fill=s['righe'][0][1])
    if s['forma'] == 'fascia':
        d.rectangle([0, y0, W, y0 + line_h * len(righe)], fill=s['righe'][0][1])
    if s.get('barretta'):
        d.rectangle([W / 2 - 170, y0 - 30, W / 2 + 170, y0 - 14], fill=s['barretta'])
    livelli = []
    for k, r in enumerate(righe):
        col, sf = s['righe'][min(k, len(s['righe']) - 1)]
        y = y0 + k * (line_h + gap); x = (W - larg[k]) / 2 + (s.get('sfalsa') or [0] * 9)[k]
        strato = Image.new('RGBA', (W, line_h + 20), (0, 0, 0, 0)); ds = ImageDraw.Draw(strato)
        if s['forma'] == 'box' and sf:
            ds.rounded_rectangle([x - pad_x, 4, x + larg[k] + pad_x, 4 + line_h], radius=s.get('raggio', 0), fill=sf)
        xx = x; ty = 4 + pad_y
        for t, tipo in _pezzi(r):
            c = s['ev'] if tipo == 'ev' and not s.get('ev_sfondo') else col
            w = f.getlength(t)
            if tipo == 'ev' and s.get('ev_sfondo'):
                ds.rectangle([xx - 6, ty + asc * 0.12, xx + w + 6, ty + hl - desc * 0.3], fill=s['ev'])
            kw = dict(stroke_width=s['contorno'], stroke_fill=NERO) if s.get('contorno') else {}
            ds.text((xx, ty), t, font=f, fill=c, **kw)
            if tipo == 'sott': ds.rectangle([xx, ty + hl - desc * 0.2, xx + w, ty + hl - desc * 0.2 + 7], fill=s['ev'])
            if tipo == 'barr': ds.line([xx - 6, ty + hl * 0.52, xx + w + 6, ty + hl * 0.42], fill=ROSSO, width=11)
            xx += w
        rot = (s.get('ruota') or [0] * 9)[k]
        if rot: strato = strato.rotate(rot, resample=Image.BICUBIC, expand=False)
        livelli.append((strato, y - 4))
    for strato, y in livelli: im.alpha_composite(strato, (0, max(0, y)))
    if s.get('virgolette'):
        fq = ImageFont.truetype(ANTON, int(size * 2.2)); xq = (W - max(larg)) / 2 - fq.getlength('“') - 6
        d.text((xq, y0 - size * 0.55), '“', font=fq, fill=s['ev'], stroke_width=5, stroke_fill=NERO)
    # ombra morbida per staccare dal video
    om = Image.new('RGBA', (W, H), (0, 0, 0, 0)); om.paste((0, 0, 0, 110), (0, 0), im.split()[3])
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0)); out.alpha_composite(om.filter(ImageFilter.GaussianBlur(10)), (4, 8)); out.alpha_composite(im)
    out.save(path)
    return H


TITOLI = {  # v2: titoli che aprono una domanda (approvati il 28/12/2026)
    'I1': {'H1': (["DOVE FINISCE {LA PUZZA}", "QUANDO METTI L'ACETO?"], 'bianco_rosso'),
           'H2': (["PERCHÉ I TECNICI NON", "USANO {MAI} L'ACETO?"], 'fascia_rossa'),
           'H3': (["IL TRUCCO DELL'ACETO HA UN", "PROBLEMA CHE _NESSUNO DICE_"], 'box_blu'),
           'H5': (["PUZZA DI NUOVO DOPO 2 GIORNI?", "IL MOTIVO È {QUI DENTRO}"], 'enorme'),
           'H9': (["GUARDA COSA FA L'ACETO", "DENTRO {LA LAVATRICE}"], 'bianco_giallo'),
           'H10': (["STAI CONDENDO LA LAVATRICE", "COME UN'{INSALATA}?"], 'domanda_verde'),
           'H12': (["SA ANCORA DI CANE BAGNATO?", "GUARDA {DA DOVE VIENE}"], 'nero_giallo')},
    'I2': {'H1': (["IN 18 ANNI DI LAVANDERIA", "HO VISTO L'ACETO FARE {QUESTO}"], 'sfalsati'),
           'H2': (["NELLA MIA LAVANDERIA L'ACETO", "È {VIETATO}. ECCO PERCHÉ"], 'fascia_gialla'),
           'H3': (["IL TRUCCO CHE SBAGLIANO", "{TUTTI} I MIEI CLIENTI"], 'rosso_arrot'),
           'H5': (["PUZZA DI NUOVO DOPO 2 GIORNI?", "IL COLPEVOLE", "{NON È CHI PENSI}"], 'bianco_rossonero'),
           'H9': (["COSA SUCCEDE DAVVERO QUANDO", "METTI L'ACETO IN {LAVATRICE}"], 'fascia_sottile'),
           'H10': (["PERCHÉ NON DEVI TRATTARE", "LA LAVATRICE", "COME UN'{INSALATA}"], 'box_verde'),
           'H12': (["QUESTO ERA IN UNA LAVATRICE", "~PULITA~ CON L'ACETO", "PERCHÉ? {TE LO DICO ALLA FINE}"], 'barrato')},
}

if __name__ == '__main__':
    import sys
    out = sys.argv[1]
    for it, hh in TITOLI.items():
        for h, (righe, st) in hh.items(): titolo(righe, st, f'{out}/titolo_{it}_{h}.png')
