"""Iter2 C588 (modo 3, altro narratore: Giulia della lavanderia). Monta i 7 video:
hook (visual della Var1, titolo, sottotitoli, voce di Giulia) + body tutto in B-roll al posto di Marco
che parla, sottotitoli nuovi, musica della winner, avatar di Giulia nel cerchio per i primi 15 s.
uso: python3 iter2_monta.py [H1 H2 ...]   (ITER2_SOLO_BODY=1 per rifare solo il body)"""
import difflib, importlib.util, json, os, re, subprocess, sys
import cv2, numpy as np

S = '/tmp/claude-0/s/055295939840/scratchpad'
P = '/home/user/prova/progetti/iter2_c588'
spec = importlib.util.spec_from_file_location('v', f'{S}/scripts/var1_c588.py'); v = importlib.util.module_from_spec(spec); spec.loader.exec_module(v)
TMP = f'{S}/c588w/iter2'; os.makedirs(TMP, exist_ok=True)
NOME_CART = 'Iter2 C588 IT Trad (TOFU-SA-AutoritàLavanderiaAceto) (BucatoPuzza) (ADV-NonnoTecnico)'
OUT = f'{P}/consegna/{NOME_CART}'; os.makedirs(OUT, exist_ok=True)
FPS = 30
MAT = f'{S}/dl_materiale'; GB = f'{S}/gbr05m/v3.mp4'; R20 = '/home/user/prova/progetti/uproot_us_w9_r20/video_clean.mp4'
BR = f'{P}/broll'; MUS = f'{S}/c588w/sep/htdemucs_ft/full/no_vocals.wav'
VOCE = f'{P}/voce'
TITOLI = dict(v.HOOK)
TITOLI = {h: dict(c) for h, c in v.HOOK.items()}
TITOLI['H2']['tit'] = ["CHI HA UNA {LAVANDERIA}", "NON USA L'ACETO"]
for h in TITOLI: TITOLI[h]['angle'] = TITOLI[h]['angle'].replace('Tecnico', 'Lavanderia')

def tab(f):
    return {l.split()[0]: (float(l.split()[1]), float(l.split()[2])) for l in open(f)}
SH = {**tab(f'{S}/c588w/lib/gb.txt'), **tab(f'{S}/c588w/lib/r20.txt')}
def g(i, a=0, d=None):  # inquadratura del GB R05 pulito (eventualmente una parte)
    s, e = SH[f'gb{i}']; return (GB, s + a, (d or (e - s - a)))
def r(i, a=0, d=None):
    s, e = SH[f'r{i}']; return (R20, s + a, (d or (e - s - a)))
def m(nome, a, d): return (f'{MAT}/{nome}', a, d)
DR = '/tmp/claude-0/s/055295939840/scratchpad/dl_dream'  # cartella Drive dream outcome dell'utente (10jA_mJD...)
def dr(nome, a, d): return (f'{DR}/{nome}.mp4', a, d)
LAV = '/home/user/prova/progetti/iter2_c588/broll'
def b(nome, a, d): return (f'{BR}/{nome}.mp4', a, d)
MIX = f'{S}/mixkit/clip'
def x(nome, a, d): return (f'{MIX}/{nome}.mp4', a, d)  # clip Mixkit (vere, licenza gratuita)
_CL = [l.strip()[2:] for l in open(f'{S}/c588w/lib/cart/lista.txt')]
def c(i, a, d): return (f'{S}/dl_cartella_clip/' + _CL[i], a, d)  # cartella clip dell'utente
HN = '/home/user/prova/progetti/iter2_c588/hook_nuovi'
ACETO = 'ssstik.io_@donatavinciguerra_1778688520752 (1).mp4'
INS = '/home/user/prova/progetti/var1_c588/broll/insalata.mp4'
WA = f'{BR}/winner_apertura_pulita.mp4'  # winner 4.30-16.83 s, senza sottotitoli

# Montaggio v2 (30/12/2026, correzioni dell'utente): tempi = voce NUOVA di Giulia (body_frasi.json), niente mappatura.
# Le clip seguono le fasi emotive: problema -> meccanismo -> dolore -> rimedi falliti -> scoperta -> PRODOTTO (solo da
# "Mi ha dato una scatola di capsule", 158.9 s) -> risultato (cestelli puliti, gente contenta) -> prova sociale -> offerta.
# Prima del prodotto: niente scatole, capsule, enzimi in azione o cestelli puliti. Mai Marco in video.
CR = (175, 0, 731, 1300)  # ritaglio sopra i sottotitoli bruciati delle clip della cartella
def cc(i, a, d, crop=CR): return (f'{S}/dl_cartella_clip/' + _CL[i], a, d, crop)
EDL = [
    (0.0, 9.2, [(WA, 0.0, 7.75)]),                                    # asciugamani che puzzano, schiuma, melma (apertura winner)
    (9.2, 13.4, [(WA, 7.75, 3.6)]),                                   # "Guarda cosa esce..." (fino a 11.35: poi nella winner compare Marco)
    (13.4, 14.5, [cc(6, 0.9, 1.1)]),                                  # "dietro il cestello"
    (14.5, 16.6, [x('centrifuga', 1.0, 2.0)]),                        # "Prima di dirti che la tua e' a posto"
    (16.6, 24.3, [x('lavanderia_fila', 6.0, 1.3), x('uomo_carica', 4.0, 1.3), x('cestello_gira', 8.0, 1.1), x('donna_aspetta_lavanderia', 1.0, 1.2), x('uomo_cesto', 3.0, 1.4), (f'{LAV}/lav_coperta_cane.mp4', 0.8, 1.4)]),  # Giulia, la lavanderia: tagli rapidi (~1,3 s), non due clip lente
    (24.3, 29.0, [c(10, 0.0, 1.5), c(9, 1.0, 2.1)]),                  # il tecnico tirava fuori la melma
    (29.0, 34.5, [g(44), g(45), r(113)]),                             # ce l'ha anche la tua, non la vedi
    (34.5, 43.6, [cc(51, 0.0, 3.0, (40, 71, 1000, 1778)), x('cestello_si_riempie', 2.0, 1.8), g(48), x('gira_panni_sporchi', 12.0, 2.0)]),  # intercapedine, l'acqua ci passa
    (43.6, 48.7, [m('snaptik_7469050745371757846_v3.mp4', 3.0, 4.6)]),   # ammorbidente, pellicola
    (48.7, 52.3, [x('gatto', 2.0, 2.0), g(52)]),                      # peli degli animali, grasso della pelle
    (52.3, 56.3, [g(53), g(57)]),                                     # sebo che trattiene sapone e calcare (animazione)
    (56.3, 58.2, [cc(7, 3.2, 2.0)]),                                  # attaccati al cestello
    (58.2, 61.8, [x('gira_panni_sporchi', 2.0, 1.8), r(134)]),        # l'acqua riporta pezzetti sulla tua roba: zoom sui germi nel tessuto
    (61.8, 65.6, [cc(40, 2.0, 1.6, (230, 420, 560, 996)), g(96, 0, 1.6)]),  # maglietta, vestiti, asciugamani: chi annusa e si disgusta                                 # maglietta, vestiti, asciugamani: mamma annusa, disgustata
    (65.6, 70.2, [g(93), g(96, 1.0, 1.2), cc(5, 0.35, 0.75)]),                             # odore acido di muffa che non riesci a togliere
    (70.2, 74.7, [g(97), cc(1, 0.0, 2.4, (230, 10, 664, 1180))]),                                     # non e' colpa tua, e' la lavatrice
    (74.7, 77.0, [g(94)]),                                            # la parte che ti dara' fastidio
    (77.0, 84.5, [m('corsia_detersivi_euro.mp4', 0, 2.0), x('lavanderia_fila', 0.5, 2.5), x('carica_panni', 8.0, 2.8)]),  # provate tutte, 12 lavatrici
    (84.5, 86.4, [m(ACETO, 38.2, 1.4)]),                              # l'aceto e' il piu' famoso
    (86.4, 92.5, [(INS, 0.2, 4.8)]),                                  # condimento per l'insalata
    (92.5, 99.6, [m(ACETO, 40.5, 2.4), m(ACETO, 25.6, 2.0), g(59)]),  # acido debole, grasso
    (99.6, 111.7, [m('corsia_detersivi_euro.mp4', 0, 2.0), m('signora_carrello_euro.mp4', 0, 2.8), g(68), g(69), g(32), g(45, 0, 1.2), g(47)]),
    (111.7, 118.9, [g(61), g(46), g(43), r(118, 0, 2.0)]),             # non tocca i peli, l'odore torna
    (118.9, 121.9, [m('ssstik.io_@passionecasa_1778688822107.mp4', 0.5, 3.0)]),  # bicarbonato
    (121.9, 125.2, [g(70), g(71)]),                                   # candeggina sulla guarnizione
    (125.2, 129.3, [x('donna_carica', 3.0, 3.5)]),                    # i miei clienti, lavare da me
    (129.3, 133.7, [g(44, 0, 1.5), cc(7, 0.5, 2.5)]),                                 # niente scioglie quello che cresce davvero (sporco, nessun prodotto)
    (133.7, 139.8, [c(9, 0.0, 3.1), cc(22, 0.2, 2.6)]),              # due possibilita': smontare e raschiare a mano
    (139.8, 142.3, [x('lavanderia_fila', 10.0, 2.5)]),                # oppure l'unica cosa che lo scioglie da sola (ancora niente prodotto)
    (142.3, 149.7, [x('ragazza_carica', 10.0, 3.6), x('donna_aspetta_lavanderia', 6.0, 3.6)]),  # la cliente del sabato con le coperte dei cani
    (149.7, 156.5, [g(99), g(101)]),                                  # l'ho incontrata, la sua lavatrice non puzzava piu'
    (156.5, 158.9, [(f'{LAV}/lav_consiglio.mp4', 0.5, 2.4)]),                                          # le ho chiesto cosa ci avesse fatto passare
    # --- da qui il prodotto ---
    (158.9, 162.6, [m('R16_9m21_scatola_in_mano_IT.mp4', 0.3, 2.0), c(68, 0.0, 1.8)]),   # "Mi ha dato una scatola di capsule"
    (162.6, 164.8, [g(103), g(104)]),                                 # tre enzimi
    (164.8, 166.4, [c(48, 0.0, 1.6)]),                                # Primo, l'amilasi
    (166.4, 175.6, [cc(53, 0.0, 2.8, (40, 71, 1000, 1778)), cc(54, 0.0, 3.9, (40, 71, 1000, 1778)), g(87)]),        # scioglie la pellicola, peli e calcare vengono via
    (175.6, 177.5, [c(50, 0.0, 1.9)]),                                # Secondo, la proteasi
    (177.5, 184.5, [cc(52, 0.0, 2.1, (40, 71, 1000, 1778)), g(60), g(105)]),                 # scompone i peli, cheratina
    (184.5, 189.0, [m(ACETO, 25.6, 2.0), m('signora_carrello_euro.mp4', 0.4, 2.0)]),     # niente nell'aceto o nelle pastiglie
    (189.0, 194.8, [cc(54, 1.5, 2.4, (40, 71, 1000, 1778)), g(85), g(86)]),  # la proteasi rompe i peli, risciacquati via
    (194.8, 196.5, [c(49, 0.0, 1.7)]),                                # Terzo, la lipasi
    (196.5, 204.6, [g(53, 0, 1.5), g(78), g(80), g(36, 0, 1.5)]),   # grasso, batteri, l'odore smette di tornare
    (204.6, 209.4, [m('copy_231A6673-505C-430F-9406-B29CAA6A18E1.mov', 0.0, 2.0), g(109)]),   # i tre enzimi fanno il resto: la capsula nel cestello
    (209.4, 216.6, [g(84), g(85), g(86), g(87), g(88)]),              # schiuma ovunque, guarnizioni, scarico
    (216.6, 220.9, [x('industriale', 1.0, 2.5), c(65, 0.0, 1.8)]),    # la lavatrice peggiore del negozio, quella delle cucce
    (220.9, 224.1, [c(8, 0.0, 1.4)]),                                 # il tecnico due volte
    (224.1, 226.2, [(f'{HN}/body_acqua_nera.mp4', 0.0, 2.2)]),        # acqua NERA
    (226.2, 230.9, [g(95), g(36)]),                                   # tolto il pannello: sporco sparito (dream outcome)
    (230.9, 237.8, [x('cestello_si_riempie', 5.0, 2.5), g(84, 0, 1.5), c(69, 0.0, 1.1), g(81)]),  # sparito; una capsula ha fatto quello che...
    (237.8, 242.2, [('/tmp/claude-0/s/055295939840/scratchpad/dl_sp/social_proof_top.mp4', 0.0, 4.4)]),         # prova sociale: la clip migliore (collage di clienti)
    (242.2, 246.8, [c(56, 0.0, 2.8), g(87)]),   # una sola clip UGC in piu', poi bucato pulito
    (246.8, 254.2, [c(58, 0.0, 2.2), x('cestello_si_riempie', 2.0, 2.6), x('panni_in_lavatrice', 3.0, 2.6)]),   # la signora dei pastori: cane e scatola, poi dream outcome
    (254.2, 263.98, [dr('cestello_pulito_lucido', 0.0, 1.5), (f'{DR}/bambini_coperta_pastore.mp4', 0.0, 3.45), (f'{DR}/chat_pastori.mp4', 0.0, 3.8)]),          # foto e messaggio: cestelli puliti, asciugamani
    (263.98, 271.0, [dr('brilla_lucido', 0.0, 1.5), g(84, 0.0, 1.4), g(100), x('cestello_si_riempie', 12.0, 1.6)]),      # il bucato torna a sapere di pulito
    (271.0, 277.5, [m('broll_pila_scatole_revive_IT.mp4', 0, 3.0), m('R21_2m30_2_pila_lavanderia_IT.mp4', 0, 2.1), m('broll_fila_scatole_lavanderia_IT.mp4', 0, 2.3)]),  # Rivaiv Dram, azienda italiana
    (277.5, 287.2, [m('broll_unboxing_revive_IT.mp4', 0, 3.0), g(104), g(103), m('R13_2m15_scatola_revive_apre_IT.mp4', 0, 2.0)]),  # i tre enzimi insieme
    (287.2, 292.3, [dr('brilla_capsula_lanciata', 0.0, 0.9), dr('capsula_nel_cestello_mano', 0.0, 1.6), dr('tubo_pulito_acqua_blu', 0.0, 0.6), dr('brilla_lucido_spec', 0.0, 1.5)]),  # lavatrice mai pulita, due lavaggi
    (292.3, 301.0, [m('R21_2m33_4_piedistallo_IT.mp4', 0, 1.6), m('R21_2m29_1_scatola_in_mano_IT.mp4', 0, 1.0), dr('brilla_capsula_vuoto', 0.6, 1.4), dr('animazione_lavatrice_trasparente_pulita', 0.0, 1.95)]),  # sicura, carica alto/frontale
    (301.0, 305.4, [g(109), g(82)]),     # nel cestello vuoto, lavaggio a caldo, te ne vai
    (305.4, 310.4, [m('R16_9m26_quattro_scatole_offerta_IT.mp4', 0, 5.0)]),     # offerta 1+1 / 2+2
    (310.4, 317.0, [dr('brilla_capsula_vuoto', 0.0, 2.0), g(101), dr('brilla_lucido', 0.0, 1.5)]),  # garanzia, usala
    (317.0, None, [dr('cta_scatola_compra2_2gratis', 0.0, 4.5)]),  # CTA scelta dall'utente (Drive 1ZchxEKe...); mai R06_cta, R16_9m43, R12_cta
]


def run(*a): subprocess.run(a, check=True, stdin=subprocess.DEVNULL)


def leggi(src, t0, d, n):
    """n fotogrammi 1080x1920 dalla sorgente, presi su d secondi (rallenta se d < n/30)."""
    k = max(1, int(round(d * FPS)))
    fr = v.leggi(src, t0, k)
    return [fr[min(len(fr) - 1, int(j * len(fr) / n))] for j in range(n)]


def mappa_tempi():
    """L'EDL e' scritto sui tempi della voce vecchia: li converte nei tempi della voce nuova allineando le parole."""
    norm = lambda t: re.sub(r"[^\w]", '', t.lower())
    A = json.load(open(f'{VOCE}/voce_vecchia_gfKK/body_parole.json')); B = json.load(open(f'{VOCE}/body_parole.json'))
    xs, ys = [0.0], [0.0]
    for blk in difflib.SequenceMatcher(None, [norm(w[2]) for w in A], [norm(w[2]) for w in B], autojunk=False).get_matching_blocks():
        for k in range(blk.size):
            if A[blk.a + k][0] > xs[-1] and B[blk.b + k][0] > ys[-1]: xs.append(A[blk.a + k][0]); ys.append(B[blk.b + k][0])
    return lambda t: float(np.interp(t, xs, ys))


DURATE = {}


def body_video(L):
    out = f'{TMP}/body_noa.mp4'
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', '30', '-i', '-',
                          '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    fatti = 0; log = []
    for a, bb, shots in EDL:
        bb = L if bb is None else bb
        n_tot = int(round(bb * FPS)) - fatti
        shots = [sh if len(sh) == 4 else (*sh, None) for sh in shots]
        disp = sum(sh[2] for sh in shots)
        quote = [sh[2] / disp * n_tot for sh in shots]
        ns = [int(round(sum(quote[:i + 1]))) - int(round(sum(quote[:i]))) for i in range(len(shots))]
        for (src, t0, d, crop), n in zip(shots, ns):
            disp_src = DURATE.setdefault(src, v.dur(src)) - t0 - 0.07  # mai oltre la fine della clip (se no l'immagine si ferma)
            dd = max(0.2, min(d, n / FPS, disp_src))  # se c'e' piu' materiale del necessario si taglia, altrimenti si rallenta
            for f in leggi(src, t0, dd, n):
                if crop: x0, y0, w0, h0 = crop; f = cv2.resize(f[y0:y0 + h0, x0:x0 + w0], (1080, 1920), interpolation=cv2.INTER_CUBIC)
                p.stdin.write(f.tobytes())
            log.append((round(fatti / FPS, 2), os.path.basename(src), round(t0, 2), round(dd, 2), n, round(dd * FPS / n, 2)))
            fatti += n
    p.stdin.close(); p.wait()
    json.dump(log, open(f'{TMP}/edl_log.json', 'w'), ensure_ascii=False, indent=0)
    lenti = [x for x in log if x[5] < 0.8]
    print('inquadrature', len(log), 'rallentate sotto 0.8x:', lenti)
    return out, fatti


def allinea(voce_json, testo):
    """Tempi delle parole dello script (testo esatto) dalle parole di Whisper."""
    w = json.load(open(voce_json))
    norm = lambda s: re.sub(r"[^\w]", '', s.lower().replace('à', 'a').replace('è', 'e').replace('é', 'e').replace('ì', 'i').replace('ò', 'o').replace('ù', 'u'))
    sw = testo.split(); A = [norm(x[2]) for x in w]; B = [norm(x) for x in sw]
    t = [None] * len(sw)
    for blk in difflib.SequenceMatcher(None, A, B, autojunk=False).get_matching_blocks():
        for k in range(blk.size): t[blk.b + k] = (w[blk.a + k][0], w[blk.a + k][1])
    # interpolazione per le parole non riconosciute
    for i in range(len(t)):
        if t[i] is None:
            pa = next((t[j][1] for j in range(i - 1, -1, -1) if t[j]), 0.0)
            j2 = next((j for j in range(i + 1, len(t)) if t[j]), None)
            nx = t[j2][0] if j2 is not None else pa + 0.4
            gap = (j2 - i + 1) if j2 is not None else 2
            t[i] = (pa + (nx - pa) * 0.1, pa + (nx - pa) / gap)
    return [(a, bb, s) for (a, bb), s in zip(t, sw)]


def blocchi(w):
    DEBOLI = {'in', 'e', 'di', 'del', 'della', 'per', 'il', 'la', 'le', 'lo', 'che', 'chi', 'un', 'una', 'a', 'al', 'non', 'da', 'su', 'ti', 'mi', 'ci', 'si', 'ne', 'i', 'gli', "l'", 'nel', 'nella', 'dei', 'delle', 'sulla', 'sul', 'con', 'o'}
    frasi, cur = [], []
    for x in w:
        cur.append(x)
        if x[2][-1:] in '.?!,:;»': frasi.append(cur); cur = []
    if cur: frasi.append(cur)
    out = []
    def dividi(c):
        if len(' '.join(x[2] for x in c)) <= 30 or len(c) < 2: out.append(c); return
        best = None
        for i in range(1, len(c)):
            if c[i - 1][2].lower().strip(",.?!:;«»") in DEBOLI or c[i - 1][2].endswith("'"): continue
            dlt = abs(len(' '.join(x[2] for x in c[:i])) - len(' '.join(x[2] for x in c[i:])))
            if best is None or dlt < best[0]: best = (dlt, i)
        i = best[1] if best else len(c) // 2
        dividi(c[:i]); dividi(c[i:])
    for f in frasi:
        if out and len(' '.join(x[2] for x in f)) < 10 and len(' '.join(x[2] for x in out[-1] + f)) <= 36 and f[0][0] - out[-1][-1][1] < 0.3: out[-1] = out[-1] + f
        else: dividi(f)
    res = []
    for k, c in enumerate(out):
        a = c[0][0]; nx = out[k + 1][0][0] if k + 1 < len(out) else c[-1][1] + 0.3
        bb = min(nx, c[-1][1] + 0.6)
        res.append((a, bb, ' '.join(x[2] for x in c).rstrip('.,;:').replace('«', '').replace('»', '')))
    return res


SCHERMO = {'amilàsi': 'amilasi', 'proteàsi': 'proteasi', 'lipàsi': 'lipasi', 'Rivàiv Dram': 'Revive Drum', 'Rivàiv': 'Revive', 'cìclo': 'ciclo', 'bìofilm': 'biofilm'}
def schermo(t):
    """Nei sottotitoli si scrive normale: gli accenti servono solo alla voce di ElevenLabs."""
    for a, b in SCHERMO.items(): t = t.replace(a, b).replace(a.capitalize(), b.capitalize())
    return t


CTA_T = 317.0  # inizio della CTA finale nel body (vedi EDL)


def sottotitoli(video, subs, out):
    """Sottotitoli in un solo passaggio: una traccia di PNG trasparenti (concat con durate) sovrapposta al video."""
    from PIL import Image
    vuoto = f'{TMP}/s_vuoto.png'; Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)).save(vuoto)
    righe, t = [], 0.0
    for q, (a, bb, tx) in enumerate(subs):
        tx = schermo(tx)
        sp = f'{TMP}/s_{q}.png'; hh = v.sottotitolo(tx, sp)
        im = Image.open(sp); full = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); yc = 200 if a >= CTA_T - 0.05 else 1196  # sulla CTA finale in alto, per non coprire le scritte della scatola
        full.alpha_composite(im, (0, yc - hh // 2)); full.save(sp)
        if a > t: righe += [f"file '{vuoto}'", f'duration {a - t:.3f}']
        righe += [f"file '{sp}'", f'duration {bb - max(a, t):.3f}']; t = bb
    righe += [f"file '{vuoto}'", 'duration 1.0', f"file '{vuoto}'"]
    open(f'{TMP}/subs_lista.txt', 'w').write('\n'.join(righe) + '\n')
    run('ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', video, '-f', 'concat', '-safe', '0', '-i', f'{TMP}/subs_lista.txt', '-filter_complex',
        '[1:v]fps=30,format=rgba[s];[0:v][s]overlay=0:0:eof_action=pass:shortest=0[v]', '-map', '[v]', '-c:v', 'libx264', '-crf', '17',
        '-preset', 'veryfast', '-pix_fmt', 'yuv420p', out)


def livello(f, a=None, bb=None):
    cmd = ['ffmpeg', '-nostdin'] + (['-ss', str(a), '-to', str(bb)] if a is not None else []) + ['-i', f, '-af', 'volumedetect', '-f', 'null', '-']
    return float(subprocess.run(cmd, capture_output=True, text=True).stderr.split('mean_volume: ')[1].split(' ')[0])


def body():
    voce = f'{VOCE}/body_x1.32.mp3'; L = v.dur(voce) + 0.3
    vid = f'{TMP}/body_noa.mp4'
    if os.environ.get('ITER2_RIUSA_SCENE') and os.path.exists(vid): nfr = int(round(v.dur(vid) * FPS))  # scene gia' montate
    else: vid, nfr = body_video(L)
    L = nfr / FPS
    testo = open(f'{P}/script_it.txt').read().replace('\n', ' ')
    subs = blocchi(allinea(f'{VOCE}/body_parole.json', testo))
    json.dump(subs, open(f'{TMP}/body_sub.json', 'w'), ensure_ascii=False, indent=0)
    sottotitoli(vid, subs, f'{TMP}/body_sub.mp4')
    # audio: voce al livello della voce della winner + musica della winner (4,3 s -> fine) allungata
    gain = livello(f'{S}/c588w/sep/htdemucs_ft/full/vocals.wav', 211.74, 215.14) - livello(voce, 0, 8)
    mdur = v.dur(MUS)
    run('ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', voce, '-i', MUS, '-filter_complex',
        f'[0:a]aresample=44100,aformat=channel_layouts=stereo,volume={gain:.2f}dB,apad=whole_dur={L:.4f},atrim=0:{L:.4f}[v];'
        f'[1:a]atrim=4.3:{mdur:.3f},asetpts=PTS-STARTPTS,atempo={(mdur - 4.3) / L:.5f},apad=whole_dur={L:.4f},atrim=0:{L:.4f}[m];'
        f'[v][m]amix=inputs=2:duration=longest:normalize=0[a]', '-map', '[a]', '-ar', '44100', '-ac', '2', f'{TMP}/body.wav')
    json.dump({'L': L, 'gain': gain}, open(f'{TMP}/body.json', 'w'))
    print('body', L, v.dur(f'{TMP}/body_sub.mp4'), v.dur(f'{TMP}/body.wav'))


def hook(h):
    cfg = TITOLI[h]; voce = f'{VOCE}/{h}_x1.32.mp3'
    L = v.dur(voce) + 0.2; N = int(round(L * FPS)); L = N / FPS
    fr = []
    for i, (src, t0, d) in enumerate(cfg['clip']):
        n = N - len(fr) if d is None else int(round(d * FPS))
        fr += v.leggi(src, t0, n)
    fr = fr[:N]
    hv = f'{TMP}/{h}_noa.mp4'
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', '30', '-i', '-',
                          '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', hv], stdin=subprocess.PIPE)
    for f in fr: p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait()
    tp = f'{TMP}/{h}_titolo.png'; v.titolo(cfg['tit'], tp)
    testo = {k: t for k, t in json.load(open(f'{VOCE}/testi.json'))}[h]
    subs = v.blocchi_sottotitoli(voce, testo)
    ins = ['-i', hv, '-i', tp]; fc = ['[0:v][1:v]overlay=0:318[v0]']; prev = 'v0'
    for k, (a, bb, t) in enumerate(subs):
        sp = f'{TMP}/{h}_s{k}.png'; hh = v.sottotitolo(t, sp); ins += ['-i', sp]
        fc.append(f"[{prev}][{k + 2}:v]overlay=0:{1196 - hh // 2}:enable='between(t,{a:.3f},{min(bb, L):.3f})'[v{k + 1}]"); prev = f'v{k + 1}'
    run('ffmpeg', '-nostdin', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', f'[{prev}]', '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', '30', f'{TMP}/{h}_graf.mp4')
    gain = json.load(open(f'{TMP}/body.json'))['gain']
    musica = f'atrim={4.3 - L:.3f}:4.3,asetpts=PTS-STARTPTS' if L <= 4.3 else f'atrim=0:4.3,asetpts=PTS-STARTPTS,atempo={4.3 / L:.4f}'
    run('ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', voce, '-i', MUS, '-filter_complex',
        f'[0:a]aresample=44100,aformat=channel_layouts=stereo,volume={gain:.2f}dB,apad=whole_dur={L:.4f},atrim=0:{L:.4f}[v];'
        f'[1:a]{musica},apad=whole_dur={L:.4f},atrim=0:{L:.4f}[m];[v][m]amix=inputs=2:duration=longest:normalize=0[a]',
        '-map', '[a]', '-ar', '44100', '-ac', '2', f'{TMP}/{h}.wav')
    return L


def avatar(h, Lh):
    """Avatar nel cerchio per i primi 15 s: pezzo del suo hook + inizio del body (stessa animazione)."""
    tj = json.load(open(f'{P}/avatar/anim/tempi.json')); h0 = tj[h][0]; b0 = tj['body']
    out = f'{TMP}/{h}_avatar.mov'; D = 400
    run('ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', f'{P}/avatar/anim/giulia_parla.mp4', '-filter_complex',
        f"[0:v]trim={h0:.3f}:{h0 + Lh:.3f},setpts=PTS-STARTPTS,fps=30[a];[0:v]trim={b0:.3f}:{b0 + 15 - Lh + 0.1:.3f},setpts=PTS-STARTPTS,fps=30[c];"
        f"[a][c]concat=n=2:v=1:a=0,crop=544:544:0:30,scale={D}:{D},format=rgba,"
        f"geq=r='if(gt(hypot(X-{D / 2},Y-{D / 2}),{D / 2 - 9}),255,r(X,Y))':g='if(gt(hypot(X-{D / 2},Y-{D / 2}),{D / 2 - 9}),255,g(X,Y))':b='if(gt(hypot(X-{D / 2},Y-{D / 2}),{D / 2 - 9}),255,b(X,Y))':"
        f"a='if(gt(hypot(X-{D / 2},Y-{D / 2}),{D / 2 - 1}),0,255)'[o]", '-map', '[o]', '-t', '15', '-c:v', 'qtrle', out)
    return out


def finale(h):
    Lh = hook(h); av = avatar(h, Lh)
    nome = f"Iter2 {h} C588 IT Trad (TOFU-SA-{TITOLI[h]['angle']}) (BucatoPuzza) (ADV-NonnoTecnico)"
    out = f'{OUT}/{nome}.mp4'
    run('ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', f'{TMP}/{h}_graf.mp4', '-i', f'{TMP}/body_sub.mp4', '-i', f'{TMP}/{h}.wav', '-i', f'{TMP}/body.wav', '-i', av,
        '-filter_complex', "[0:v][1:v]concat=n=2:v=1:a=0[c];[4:v]setpts=PTS-STARTPTS[av];[c][av]overlay=50:1430:eof_action=pass[v];[2:a][3:a]concat=n=2:v=0:a=1[a]",
        '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', out)
    print(h, round(v.dur(out), 2), out, flush=True)


if __name__ == '__main__':
    hooks = [a for a in sys.argv[1:]] or list(TITOLI)
    if not os.path.exists(f'{TMP}/body_sub.mp4') or os.environ.get('ITER2_SOLO_BODY'): body()
    if os.environ.get('ITER2_SOLO_BODY'): sys.exit()
    for h in hooks: finale(h)
