"""Hook nuovi di Iter1 e Iter2 C588 (testi del doc, visual nuovi approvati, titoli in stili diversi) e video finali.
1a clip che ferma lo scroll + 2a clip normale, effetti (indovinello, impatto, cerchio, allarme), sottotitoli, voce e musica.
uso: python3 hook_iter_monta.py I1|I2 [H1 H2 ...]"""
import importlib.util, json, os, subprocess, sys
import cv2, numpy as np

S = '/tmp/claude-0/s/055295939840/scratchpad'
HN = '/home/user/prova/progetti/iter2_c588/hook_nuovi'
sys.path.insert(0, '/home/user/prova/strumenti')
import titoli_stili as TS
spec = importlib.util.spec_from_file_location('v', f'{S}/scripts/var1_c588.py'); v = importlib.util.module_from_spec(spec); spec.loader.exec_module(v)
FPS = 30
BR = '/home/user/prova/progetti/iter2_c588/broll'
MUS = f'{S}/c588w/sep/htdemucs_ft/full/no_vocals.wav'

# per ogni hook: 1a clip, 2a clip, effetto, ritaglio (x, y, w, h) sulle clip con scritte rimaste
CFG = {
    'I1': {'H1': ('I1_H1_a', 'I1_H1_b', 'indovinello', (540, 900)),
           'H2': ('I1_H2_a', 'I1_H2_b', 'impatto', None),
           'H3': ('I1_H3_a', 'I1_H3_b', 'taglio', None),
           'H5': ('I1_H5_solo', None, 'taglio', None),
           'H9': ('W', None, 'stop', None),
           'H10': (f'{BR}/insalata_iter1.mp4', 'I1_H10_b', 'taglio', None),
           'H12': ('I1_H12_a', 'I1_H12_b', 'taglio', None)},
    'I2': {'H1': ('I2_H1_a', 'I2_H1_b2', 'taglio', None),
           'H2': ('I2_H2_a', 'I2_H2_b', 'impatto', None),
           'H3': ('I2_H3_a3', 'I2_H3_b3', 'indovinello', (560, 1000)),
           'H5': ('I2_H5_a_lento', None, 'taglio', None),
           'H9': ('W', None, 'allarme', None),
           'H10': (f'{BR}/insalata_iter2.mp4', 'I2_H10_b', 'taglio', None),
           'H12': ('I2_H12_a2', 'I2_H12_b', 'taglio', None)},
}
RITAGLI = {'I1_H1_a': (160, 0, 759, 1350), 'I1_H2_a': (130, 480, 820, 1440), 'I1_H3_a': (237, 770, 647, 1150), 'I1_H3_b': (0, 0, 960, 1707), 'I2_H12_a': (300, 560, 765, 1360)}
MIN_HOOK = 4.5  # durata minima a schermo dell'hook (visual + titolo); la voce del body parte comunque subito
TMP = f'{S}/c588w/hook_iter'; os.makedirs(TMP, exist_ok=True)


def leggi_clip(nome):
    f = nome if nome.startswith('/') else f'{HN}/{nome}.mp4'
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-an', '-vf', 'fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920',
                        '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True, check=True).stdout
    fr = [np.frombuffer(p[i:i + 6220800], np.uint8).reshape(1920, 1080, 3).copy() for i in range(0, len(p), 6220800)]
    if nome in RITAGLI:
        x, y, w, h = RITAGLI[nome]; fr = [cv2.resize(f[y:y + h, x:x + w], (1080, 1920), interpolation=cv2.INTER_CUBIC) for f in fr]
    return [togli_righe(f) for f in fr]


def togli_righe(f):
    """Toglie le righe orizzontali sottili rimaste dai sottotitoli puliti (barre lunghe e spesse pochi pixel)."""
    g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.int16)
    vic = (np.roll(g, 7, 0) + np.roll(g, -7, 0)) // 2
    diff = np.abs(g - vic).astype(np.uint8)
    m = (diff > 38).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (260, 1)))
    if m.sum() == 0: return f
    m = cv2.dilate(m, np.ones((5, 9), np.uint8))
    return cv2.inpaint(f, m, 5, cv2.INPAINT_TELEA)


QUOTA_I2 = {'H2': 0.6, 'H3': 0.42}  # parte della prima clip (H2: la prima deve durare di piu', chiesto dall'utente)


def una_inquadratura(fr, prima=False):
    """Tiene una sola inquadratura della clip (niente cambi di scena dentro l'hook): quella iniziale se e' abbastanza lunga, se no la piu' lunga."""
    tagli = [0]
    for i in range(1, len(fr)):
        a = cv2.resize(fr[i - 1], (54, 96)).astype(int); b = cv2.resize(fr[i], (54, 96)).astype(int)
        if abs(a - b).mean() > 28: tagli.append(i)
    tagli.append(len(fr))
    pezzi = [(tagli[k], tagli[k + 1]) for k in range(len(tagli) - 1)]
    if prima and pezzi[0][1] - pezzi[0][0] >= 30: a, b = pezzi[0]
    else: a, b = max(pezzi, key=lambda x: x[1] - x[0])
    return fr[a:b]


def ricampiona(fr, n):
    return [fr[min(len(fr) - 1, int(j * len(fr) / n))] for j in range(n)]


def zoom(f, s, cx=540, cy=960):
    if s <= 1.0001: return f
    w, h = 1080 / s, 1920 / s
    x0 = min(max(cx - w / 2, 0), 1080 - w); y0 = min(max(cy - h / 2, 0), 1920 - h)
    M = np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]])
    return cv2.warpAffine(f, M, (1080, 1920), flags=cv2.INTER_CUBIC)


def sposta(f, dx, dy):
    return cv2.warpAffine(f, np.float32([[1.06, 0, -32 + dx], [0, 1.06, -57 + dy]]), (1080, 1920))


def video(it, h, N):
    a, b, eff, centro = CFG[it][h]
    if a == 'W':
        fr = v.winner_pulito(0.0, N); fr += [fr[-1]] * (N - len(fr))
    elif b is None:  # una sola clip per tutto l'hook (meno tagli)
        fr = ricampiona(leggi_clip(a), N)
    else:
        A = leggi_clip(a); B = leggi_clip(b)
        if it == 'I2':  # Iter2: due inquadrature in tutto, con il tempo diviso in proporzione al materiale
            A = una_inquadratura(A, prima=True); B = una_inquadratura(B)
            na = QUOTA_I2.get(h) and int(N * QUOTA_I2[h]) or max(int(N * 0.4), min(int(round(N * len(A) / (len(A) + len(B)))), int(N * 0.6)))
            fa = ricampiona(A, na); fa = [zoom(f, 1 + 0.12 * k / max(1, na - 1)) for k, f in enumerate(fa)]  # lenta spinta in avanti: maschera il rallentatore
            fr = fa + ricampiona(B, N - na)
            for k in range(min(5, N - na)): fr[na + k] = zoom(fr[na + k], 1.10 - 0.02 * k)
            return effetti(fr, eff, centro)
        na = min(len(A), int(round(N * (0.55 if 'insalata' in a else 0.5))))
        na = max(na, min(len(A), 36))
        fr = A[:na] + ricampiona(B, N - na) if len(B) < N - na else A[:na] + B[:N - na]
        for k in range(min(5, N - na)):  # piccolo colpo di zoom sul taglio
            fr[na + k] = zoom(fr[na + k], 1.10 - 0.02 * k)
    return effetti(fr, eff, centro)


def effetti(fr, eff, centro):
    """Effetti sull'apertura dell'hook (indovinello, impatto, allarme, cerchio)."""
    rng = np.random.default_rng(3)
    if eff == 'indovinello':  # parte dal dettaglio ingrandito e si allarga in 1 s
        cx, cy = centro
        for k in range(min(30, len(fr))):
            t = k / 30; s = 1 + 2.4 * (1 - t) ** 2.2
            fr[k] = zoom(fr[k], s, cx, cy)
    if eff in ('impatto', 'allarme'):
        for k in range(min(14 if eff == 'impatto' else 20, len(fr))):
            fr[k] = zoom(fr[k], 1.22 - 0.016 * k) if eff == 'impatto' else fr[k]
            fr[k] = sposta(fr[k], *rng.integers(-16, 17, 2))
    if eff == 'allarme':  # bordo rosso che lampeggia
        for k in range(min(24, len(fr))):
            if (k // 4) % 2 == 0:
                o = fr[k].copy(); cv2.rectangle(o, (0, 0), (1079, 1919), (30, 30, 230), 46); fr[k] = cv2.addWeighted(o, 0.75, fr[k], 0.25, 0)
    if eff == 'stop':  # cerchio rosso che si disegna sul cestello dopo mezzo secondo
        for k in range(15, min(len(fr), 83)):  # 83: cambio scena nella winner
            ang = min(360, (k - 15) * 40)
            cv2.ellipse(fr[k], (560, 1010), (330, 300), -90, 0, ang, (40, 40, 235), 16, cv2.LINE_AA)
            if ang >= 360:
                cv2.arrowedLine(fr[k], (980, 1560), (800, 1280), (40, 40, 235), 18, cv2.LINE_AA, tipLength=0.3)
    return fr


def audio(it, h, out):
    if it == 'I1':  # voce di Marco della Var1 con la musica della winner, gia' mixate
        subprocess.run(['cp', f'{S}/c588w/build/{h}_hook.wav', out], check=True)
        return v.dur(out)
    voce = f'/home/user/prova/progetti/iter2_c588/voce/{h}_x1.32.mp3'
    L = round((v.dur(voce) + 0.2) * FPS) / FPS
    gain = json.load(open(f'{S}/c588w/iter2/body.json'))['gain']
    mus = f'atrim={4.3 - L:.3f}:4.3,asetpts=PTS-STARTPTS' if L <= 4.3 else f'atrim=0:4.3,asetpts=PTS-STARTPTS,atempo={4.3 / L:.4f}'
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', voce, '-i', MUS, '-filter_complex',
                    f'[0:a]aresample=44100,aformat=channel_layouts=stereo,volume={gain:.2f}dB,apad=whole_dur={L:.4f},atrim=0:{L:.4f}[v];'
                    f'[1:a]{mus},apad=whole_dur={L:.4f},atrim=0:{L:.4f}[m];[v][m]amix=inputs=2:duration=longest:normalize=0[a]',
                    '-map', '[a]', '-ar', '44100', '-ac', '2', out], check=True)
    return L


SFX = {'indovinello': ('rivelazione', 0.0), 'impatto': ('impatto', 0.0), 'stop': ('stop', 0.5), 'allarme': ('allarme', 0.0)}


def hook(it, h):
    wav0 = f'{TMP}/{it}_{h}_voce.wav'; L = audio(it, h, wav0)
    LV = max(L, MIN_HOOK); N = int(round(LV * FPS)); E = N / FPS - L  # E: secondi in cui l'hook resta sopra l'inizio del body
    fr = video(it, h, N)
    noa = f'{TMP}/{it}_{h}_noa.mp4'
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', '30', '-i', '-',
                          '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', noa], stdin=subprocess.PIPE)
    for f in fr: p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait()
    # titolo e sottotitoli
    righe, stile = TS.TITOLI[it][h]; tp = f'{TMP}/{it}_{h}_titolo.png'; TS.titolo(righe, stile, tp)
    if it == 'I1': subs = json.load(open(f'{S}/c588w/build/{h}_sottotitoli.json'))
    else:
        testo = dict(json.load(open('/home/user/prova/progetti/iter2_c588/voce/testi.json')))[h]
        subs = v.blocchi_sottotitoli(f'/home/user/prova/progetti/iter2_c588/voce/{h}_x1.32.mp3', testo)
        subs = [(x, y, t.replace('diciotto', '18')) for x, y, t in subs]  # nei sottotitoli i numeri in cifre, come nel body
    ins = ['-i', noa, '-i', tp]; fc = ['[0:v][1:v]overlay=0:230[v0]']; prev = 'v0'
    for k, (a, b, t) in enumerate(subs):
        sp = f'{TMP}/{it}_{h}_s{k}.png'; hh = v.sottotitolo(t, sp); ins += ['-i', sp]
        fc.append(f"[{prev}][{k + 2}:v]overlay=0:{1196 - hh // 2}:enable='between(t,{a:.3f},{min(b, L):.3f})'[v{k + 1}]"); prev = f'v{k + 1}'
    if E > 0.05:  # sottotitoli del body nei secondi in cui l'hook e' ancora a schermo
        if it == 'I1': bs = [(t0 + a, t0 + b, t) for t0, ss in json.load(open(f'{S}/c588w/iter1/tempi.json')) for a, b, t in ss]
        else: bs = json.load(open(f'{S}/c588w/iter2/body_sub.json'))
        for j, (a, b, t) in enumerate([x for x in bs if x[0] < E]):
            sp = f'{TMP}/{it}_{h}_bs{j}.png'; hh = v.sottotitolo(t, sp); ins += ['-i', sp]
            fc.append(f"[{prev}][{len(ins) // 2 - 1}:v]overlay=0:{1196 - hh // 2}:enable='between(t,{L + a:.3f},{L + min(b, E):.3f})'[b{j}]"); prev = f'b{j}'
    graf = f'{TMP}/{it}_{h}_graf.mp4'
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', f'[{prev}]', '-c:v', 'libx264', '-crf', '16',
                    '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', '30', graf], check=True)
    # effetto sonoro sopra voce e musica
    eff = CFG[it][h][2]; wav = f'{TMP}/{it}_{h}.wav'
    if eff in SFX:
        nome, t0 = SFX[eff]; vol_sfx = {'H9': -25.5, 'H1': -15, 'H2': -15, 'H3': -15}.get(h, -9)  # abbassati su richiesta: H9 -70% e poi -50%, H1 e H2 -50%
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', wav0, '-i', f'{HN}/sfx/{nome}.mp3', '-filter_complex',
                        f'[1:a]aresample=44100,aformat=channel_layouts=stereo,volume={vol_sfx}dB,adelay={int(t0 * 1000)}|{int(t0 * 1000)}[s];'
                        f'[0:a][s]amix=inputs=2:duration=first:normalize=0[a]', '-map', '[a]', '-ar', '44100', '-ac', '2', wav], check=True)
    else: subprocess.run(['cp', wav0, wav], check=True)
    return graf, wav, L, E


def finale(it, h):
    graf, wav, L, E = hook(it, h)
    tb = f'[1:v]trim=start={E:.4f},setpts=PTS-STARTPTS[b];[0:v][b]concat=n=2:v=1:a=0'
    if it == 'I1':
        body, bwa = f'{S}/c588w/iter1/body_sub.mp4', f'{S}/c588w/iter1/body.wav'
        ang = v.HOOK[h]['angle']
        cart = 'Iter1 C588 IT Trad (TOFU-SA-AutoritàTecnicoAceto) (BucatoPuzza) (ADV-NonnoTecnico)'
        out = f'/home/user/prova/progetti/iter1_c588/consegna/{cart}/Iter1 {h} C588 IT Trad (TOFU-SA-{ang}) (BucatoPuzza) (ADV-NonnoTecnico).mp4'
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', graf, '-i', body, '-i', wav, '-i', bwa,
                        '-filter_complex', tb + '[v];[2:a][3:a]concat=n=2:v=0:a=1[a]', '-map', '[v]', '-map', '[a]',
                        '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', out], check=True)
    else:
        body, bwa = f'{S}/c588w/iter2/body_sub.mp4', f'{S}/c588w/iter2/body.wav'
        ang = v.HOOK[h]['angle'].replace('Tecnico', 'Lavanderia')
        cart = 'Iter2 C588 IT Trad (TOFU-SA-AutoritàLavanderiaAceto) (BucatoPuzza) (ADV-NonnoTecnico)'
        out = f'/home/user/prova/progetti/iter2_c588/consegna/{cart}/Iter2 {h} C588 IT Trad (TOFU-SA-{ang}) (BucatoPuzza) (ADV-NonnoTecnico).mp4'
        av = avatar(h, L)
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', graf, '-i', body, '-i', wav, '-i', bwa, '-i', av,
                        '-filter_complex', tb + '[c];[4:v]setpts=PTS-STARTPTS[av];[c][av]overlay=770:640:eof_action=pass[v];[2:a][3:a]concat=n=2:v=0:a=1[a]',
                        '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', out], check=True)
    print(it, h, round(v.dur(out), 2), os.path.basename(out), flush=True)


def avatar(h, Lh, D=270):
    """Giulia nel cerchio per i primi 15 s: pezzo del suo hook + inizio del body (stessa animazione, voce nuova)."""
    A = '/home/user/prova/progetti/iter2_c588/avatar/anim2'
    tj = json.load(open(f'{A}/tempi.json')); h0 = tj[h][0]; b0 = tj['body']
    out = f'{TMP}/I2_{h}_avatar.mov'
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', f'{A}/giulia_parla.mp4', '-filter_complex',
                    f"[0:v]trim={h0:.3f}:{h0 + Lh:.3f},setpts=PTS-STARTPTS,fps=30[a];[0:v]trim={b0:.3f}:{b0 + 15 - Lh + 0.1:.3f},setpts=PTS-STARTPTS,fps=30[c];"
                    f"[a][c]concat=n=2:v=1:a=0,crop=544:544:0:30,scale={D}:{D},format=rgba,"
                    f"geq=r='if(gt(hypot(X-{D / 2},Y-{D / 2}),{D / 2 - 7}),255,r(X,Y))':g='if(gt(hypot(X-{D / 2},Y-{D / 2}),{D / 2 - 7}),255,g(X,Y))':b='if(gt(hypot(X-{D / 2},Y-{D / 2}),{D / 2 - 7}),255,b(X,Y))':"
                    f"a='if(gt(hypot(X-{D / 2},Y-{D / 2}),{D / 2 - 1}),0,255)'[o]", '-map', '[o]', '-t', '15', '-c:v', 'qtrle', out], check=True)
    return out


if __name__ == '__main__':
    it = sys.argv[1]
    for h in (sys.argv[2:] or list(CFG[it])): finale(it, h)
