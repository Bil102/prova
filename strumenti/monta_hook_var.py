"""Var (scalino 1, gancio): monta gli hook nuovi sul body della winner. Scritto per Var1 C588 (23/12/2026);
per un'altra winner cambiare percorsi, TAGLIO (primo fotogramma del body) e la tabella HOOK. uso: python3 monta_hook_var.py [H1 H2 ...]"""
import json, os, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = '/tmp/claude-0/s/055295939840/scratchpad'
P = '/home/user/prova/progetti/var1_c588'
W_IN = f'{S}/dl_c588/winner.in'
A = f'{S}/dl_materiale/ssstik.io_@donatavinciguerra_1778688520752 (1).mp4'
G = f'{S}/gbr05m/v3.mp4'
BG = f'{S}/c588w/sep/htdemucs_ft/testa/no_vocals.wav'
FONT_T = '/home/user/prova/risorse/font/anton-latin-400-normal.woff'
FONT_S = '/home/user/prova/risorse/font/montserrat-latin-700-normal.woff'
OUT = f'{P}/consegna/Var1 C588 IT Trad (TOFU-SA-AutoritàTecnicoAceto) (BucatoPuzza) (ADV-NonnoTecnico)'; TMP = f'{S}/c588w/build'; os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True)
FPS = 30; TAGLIO = 129  # primo fotogramma del body (4,30 s)
PAR = '(BucatoPuzza) (ADV-NonnoTecnico)'

HOOK = {  # clip: (sorgente, inizio s, durata s; l'ultima prende il resto)
    'H1': dict(angle='AutoritàTecnicoAceto', clip=[(A, 40.5, 2.3), (A, 25.6, None)],
               tit=["L'ACETO TOGLIE LA PUZZA", "SOLO PER {UN GIORNO}"]),
    'H2': dict(angle='AutoritàTecnicoAceto', clip=[(G, 194.0, 1.9), (G, 151.0, None)],
               tit=["I {TECNICI} NON METTONO", "L'ACETO IN LAVATRICE"]),
    'H3': dict(angle='AutoritàTecnicoAceto', clip=[(G, 192.0, 1.9), (A, 40.5, 1.6), (G, 127.0, None)],
               tit=["ACETO E PASTIGLIE?", "C'È UN MODO {PIÙ VELOCE}"]),
    'H5': dict(angle='AutoritàTecnicoAceto', clip=[(A, 25.6, 2.2), (G, 200.0, 1.9), (G, 127.0, None)],
               tit=["L'ACETO NON HA FUNZIONATO?", "{NON È COLPA TUA}"]),
    'H9': dict(angle='AutoritàTecnicoAceto', clip=[('W', 0.2, 0.9), ('W', 2.6, None)],
               tit=["L'ACETO IN LAVATRICE", "È UN {ERRORE}"]),
    'H10': dict(angle='AutoritàTecnicoRimedi', clip=[(f'{P}/broll/insalata.mp4', 0.3, None)],
                tit=["L'ACETO VA SULL'{INSALATA},", "NON IN LAVATRICE"]),
    'H12': dict(angle='AutoritàTecnicoRimedi', clip=[(G, 200.0, 1.9), (G, 159.2, None)],
                tit=["PUZZA ANCORA DOPO ACETO", "E PASTIGLIE? {ECCO PERCHÉ}"]),
}
GIALLO = (255, 214, 0)


def run(*a):
    subprocess.run(a, check=True)


def dur(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f],
                                capture_output=True, text=True).stdout)


def titolo(righe, path):
    """Stile della winner: Anton bianco, contorno nero, ombra, parola chiave gialla (tra graffe)."""
    W = 1080; size = 118
    f = ImageFont.truetype(FONT_T, size)
    while max(f.getlength(r.replace('{', '').replace('}', '')) for r in righe) > 980:
        size -= 2; f = ImageFont.truetype(FONT_T, size)
    lh = int(size * 0.98); H = lh * len(righe) + 60
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    om = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for k, r in enumerate(righe):
        pezzi = []
        for i, p in enumerate(r.replace('}', '{').split('{')):
            if p: pezzi.append((p, i % 2 == 1))
        tot = sum(f.getlength(p) for p, _ in pezzi); x = (W - tot) / 2; y = 20 + k * lh
        for p, giallo in pezzi:
            ImageDraw.Draw(om).text((x + 5, y + 7), p, font=f, fill=(0, 0, 0, 170), stroke_width=7, stroke_fill=(0, 0, 0, 170))
            ImageDraw.Draw(im).text((x, y), p, font=f, fill=GIALLO if giallo else (255, 255, 255), stroke_width=6, stroke_fill=(0, 0, 0))
            x += f.getlength(p)
    out = om.filter(ImageFilter.GaussianBlur(6)); out.alpha_composite(im); out.save(path)
    return H


def sottotitolo(testo, path):
    """Stile della winner: Montserrat bianco senza box, ombra morbida, due righe centrate."""
    f = ImageFont.truetype(FONT_S, 66); W = 1080
    parole = testo.split(); best = None
    for i in range(1, len(parole) + 1):  # due righe il più possibile bilanciate
        a, b = ' '.join(parole[:i]), ' '.join(parole[i:])
        m = max(f.getlength(a), f.getlength(b) if b else 0)
        if best is None or m < best[0]: best = (m, [a] + ([b] if b else []))
    righe = best[1]; lh = 84; H = lh * len(righe) + 40
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); om = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for k, r in enumerate(righe):
        x = (W - f.getlength(r)) / 2; y = 14 + k * lh
        ImageDraw.Draw(om).text((x + 2, y + 4), r, font=f, fill=(0, 0, 0, 200), stroke_width=3, stroke_fill=(0, 0, 0, 200))
        ImageDraw.Draw(im).text((x, y), r, font=f, fill=(255, 255, 255))
    out = om.filter(ImageFilter.GaussianBlur(5)); out.alpha_composite(im); out.save(path)
    return H


def blocchi_sottotitoli(voce, testo):
    from faster_whisper import WhisperModel
    m = WhisperModel('small', compute_type='int8')
    seg, _ = m.transcribe(voce, language='it', word_timestamps=True)
    w = [(x.start, x.end, x.word.strip()) for s in seg for x in s.words]
    # unisce gli apostrofi staccati da Whisper ("l 'aceto") e usa le parole esatte dello script
    j = []
    for x in w:
        if j and (x[2].startswith("'") or j[-1][2].endswith("'")): j[-1] = (j[-1][0], x[1], j[-1][2] + x[2])
        else: j.append(x)
    w = j; giuste = testo.split()
    if len(giuste) == len(w): w = [(a, b, t) for (a, b, _), t in zip(w, giuste)]
    else: print('ATTENZIONE: parole diverse dallo script', len(w), len(giuste))
    # prima si divide sulle pause della frase (punteggiatura), poi i pezzi lunghi a metà, mai su una parola debole
    DEBOLI = {'in', 'e', 'di', 'del', 'della', 'per', 'il', 'la', 'le', 'lo', 'che', 'chi', 'un', 'una', 'a', 'al', 'non', 'da', 'su'}
    frasi, cur = [], []
    for x in w:
        cur.append(x)
        if x[2][-1:] in '.?!,': frasi.append(cur); cur = []
    if cur: frasi.append(cur)
    out = []
    def dividi(c):
        t = ' '.join(x[2] for x in c)
        if len(t) <= 34 or len(c) < 2: out.append(c); return
        best = None
        for i in range(1, len(c)):
            if c[i - 1][2].lower().strip(",.?!") in DEBOLI: continue
            d = abs(len(' '.join(x[2] for x in c[:i])) - len(' '.join(x[2] for x in c[i:])))
            if best is None or d < best[0]: best = (d, i)
        i = best[1] if best else len(c) // 2
        dividi(c[:i]); dividi(c[i:])
    for f in frasi:
        if out and len(' '.join(x[2] for x in f)) < 10 and len(' '.join(x[2] for x in out[-1] + f)) <= 40: out[-1] = out[-1] + f
        else: dividi(f)
    res = []
    for k, c in enumerate(out):
        a = c[0][0]; b = out[k + 1][0][0] if k + 1 < len(out) else c[-1][1] + 0.25
        res.append((a, b, ' '.join(x[2] for x in c).rstrip('.,')))
    return res


def winner_pulito(t0, n):
    """Fotogrammi della winner senza titolo e sottotitoli (inpaint dei soli pixel del testo)."""
    c = cv2.VideoCapture(W_IN); c.set(cv2.CAP_PROP_POS_FRAMES, int(round(t0 * FPS))); fr = []
    for _ in range(n):
        ok, f = c.read()
        if not ok: break
        hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV); g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        m = np.zeros(g.shape, np.uint8)
        for y0, y1 in ((300, 570), (1090, 1320)):
            z = g[y0:y1]; zh = hsv[y0:y1]
            testo = (z > 232) | ((zh[..., 0] > 18) & (zh[..., 0] < 35) & (zh[..., 1] > 120)) | (z < 45)
            m[y0:y1] = testo.astype(np.uint8) * 255
        m = cv2.dilate(m, np.ones((9, 9), np.uint8))
        fr.append(cv2.inpaint(f, m, 7, cv2.INPAINT_TELEA))
    return fr


def leggi(src, t0, n):
    if src == 'W': return winner_pulito(t0, n)
    # ricerca precisa al fotogramma con ffmpeg (la ricerca di OpenCV su questi file sbaglia di qualche secondo)
    p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t0:.3f}', '-i', src, '-frames:v', str(n), '-an',
                        '-vf', 'fps=30,scale=1080:1920:force_original_aspect_ratio=increase:flags=bicubic,crop=1080:1920',
                        '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True, check=True).stdout
    fr = [np.frombuffer(p[i:i + 1080 * 1920 * 3], np.uint8).reshape(1920, 1080, 3).copy() for i in range(0, len(p), 1080 * 1920 * 3)]
    while len(fr) < n: fr.append(fr[-1])
    return fr


def monta(h):
    cfg = HOOK[h]
    voce = f'{P}/consegna/Var1 {h} C588 voce hook x1.32.mp3'
    L = dur(voce) + 0.2; N = int(round(L * FPS)); L = N / FPS
    # 1) video dell'hook
    clip = cfg['clip']; fr = []
    for i, (src, t0, d) in enumerate(clip):
        n = N - len(fr) if d is None else int(round(d * FPS))
        fr += leggi(src, t0, n)
    fr = fr[:N]
    hv = f'{TMP}/{h}_hook_noa.mp4'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', '30', '-i', '-',
                          '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', hv], stdin=subprocess.PIPE)
    for f in fr: p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait()
    # 2) titolo e sottotitoli
    tp = f'{TMP}/{h}_titolo.png'; titolo(cfg['tit'], tp)
    testo = dict(l.split('|', 1) for l in open(f'{P}/hook_it.txt').read().splitlines() if '|' in l)[h]
    subs = blocchi_sottotitoli(voce, testo); ins = ['-i', hv, '-i', tp]; fc = ['[0:v][1:v]overlay=0:318[v0]']; prev = 'v0'
    for k, (a, b, t) in enumerate(subs):
        sp = f'{TMP}/{h}_s{k}.png'; hh = sottotitolo(t, sp); ins += ['-i', sp]
        fc.append(f"[{prev}][{k + 2}:v]overlay=0:{1196 - hh // 2}:enable='between(t,{a:.3f},{min(b, L):.3f})'[v{k + 1}]"); prev = f'v{k + 1}'
    hv2 = f'{TMP}/{h}_hook_graf.mp4'
    run('ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', f'[{prev}]', '-c:v', 'libx264', '-crf', '16',
        '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', '30', hv2)
    json.dump(subs, open(f'{TMP}/{h}_sottotitoli.json', 'w'), ensure_ascii=False)
    # 3) audio dell'hook: voce al livello della winner + musica della winner che si aggancia al body
    if L <= 4.3: musica = f'atrim={4.3 - L:.3f}:4.3,asetpts=PTS-STARTPTS'
    else: musica = f'atrim=0:4.3,asetpts=PTS-STARTPTS,atempo={4.3 / L:.4f}'
    vol = -20.0 - float(subprocess.run(['ffmpeg', '-i', voce, '-af', 'volumedetect', '-f', 'null', '-'], capture_output=True, text=True)
                        .stderr.split('mean_volume: ')[1].split(' ')[0])
    ha = f'{TMP}/{h}_hook.wav'
    run('ffmpeg', '-v', 'error', '-y', '-i', voce, '-i', BG, '-filter_complex',
        f'[0:a]aresample=44100,aformat=channel_layouts=stereo,volume={vol:.2f}dB,apad=whole_dur={L:.4f},atrim=0:{L:.4f}[v];'
        f'[1:a]{musica},apad=whole_dur={L:.4f},atrim=0:{L:.4f}[m];'
        f'[v][m]amix=inputs=2:duration=longest:normalize=0[a]', '-map', '[a]', '-ar', '44100', '-ac', '2', ha)
    # 4) hook + body della winner (dal fotogramma 129; titolo residuo sui fotogrammi 129-130 tolto)
    body = f'{TMP}/body.mp4'
    if not os.path.exists(body):
        c = cv2.VideoCapture(W_IN); c.set(cv2.CAP_PROP_POS_FRAMES, TAGLIO)
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', '30', '-i', '-',
                              '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', body], stdin=subprocess.PIPE)
        n = TAGLIO
        while True:
            ok, f = c.read()
            if not ok: break
            if n <= 130: rit = f; n += 1; continue      # 129-130 hanno ancora il titolo vecchio:
            if n == 131: [p.stdin.write(f.tobytes()) for _ in range(2)]  # al loro posto il 131 (stessa ripresa)
            p.stdin.write(f.tobytes()); n += 1
        p.stdin.close(); p.wait()
        run('ffmpeg', '-v', 'error', '-y', '-ss', f'{TAGLIO / FPS:.4f}', '-i', W_IN, '-vn', '-ar', '44100', '-ac', '2', f'{TMP}/body.wav')
    nome = f"Var1 {h} C588 IT Trad (TOFU-SA-{cfg['angle']}) {PAR}"
    out = f'{OUT}/{nome}.mp4'
    run('ffmpeg', '-v', 'error', '-y', '-i', hv2, '-i', body, '-i', ha, '-i', f'{TMP}/body.wav', '-filter_complex',
        '[0:v][1:v]concat=n=2:v=1:a=0[v];[2:a][3:a]concat=n=2:v=0:a=1[a]', '-map', '[v]', '-map', '[a]',
        '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', out)
    print(h, f'hook {L:.2f}s', round(dur(out), 2), out)


if __name__ == '__main__':
    for h in sys.argv[1:] or HOOK: monta(h)
