"""Iter (modo 1) di C588: sostituisce nel body della winner solo le frasi in cui entra la variabile.
Per ogni frase: voce nuova (stessa voce della winner, gia' a x1.32), musica della winner sotto
(Demucs, allungata alla nuova durata), video della winner riallungato con i vecchi sottotitoli cancellati
e i nuovi sopra; nella prima frase la scena nuova (cuscino). Poi si attacca ogni hook della Var1.
uso: python3 iter_frasi.py [H1 H2 ...]"""
import importlib.util, json, os, subprocess, sys
import cv2, numpy as np

S = '/tmp/claude-0/s/055295939840/scratchpad'
P = '/home/user/prova/progetti/iter1_c588'
spec = importlib.util.spec_from_file_location('v', f'{S}/scripts/var1_c588.py'); v = importlib.util.module_from_spec(spec); spec.loader.exec_module(v)
W_IN = f'{S}/dl_c588/winner.in'; FULL = f'{S}/c588w/full.wav'
MUS = f'{S}/c588w/sep/htdemucs_ft/full/no_vocals.wav'; VOC = f'{S}/c588w/sep/htdemucs_ft/full/vocals.wav'
TMP = f'{S}/c588w/iter1'; os.makedirs(TMP, exist_ok=True)
NOME_CART = 'Iter1 C588 IT Trad (TOFU-SA-AutoritàTecnicoAceto) (BucatoPuzza) (ADV-NonnoTecnico)'
OUT = f'{P}/consegna/{NOME_CART}'; os.makedirs(OUT, exist_ok=True)
FPS = 30; TAGLIO = 129
F = f'{P}/frasi'
# (inizio, fine) nella winner, frasi nuove con le pause tra l'una e l'altra, anticipo e coda di silenzio
SEG = [
    dict(a=4.30, b=9.56, voci=['F1'], lead=0.04, coda=0.06, scena='cuscino'),
    dict(a=53.92, b=60.78, voci=['F2', 0.32, 'F3'], lead=0.0, coda=0.02),
    dict(a=211.65, b=215.22, voci=['F4'], lead=0.09, coda=0.08),
    dict(a=222.17, b=224.72, voci=['F5'], lead=0.09, coda=0.06),
    dict(a=261.62, b=264.25, voci=['F6'], lead=0.08, coda=0.05),
]
TAGLIO_SCHIUMA = 245  # nella winner: asciugamani fino a 244, poi schiuma nel cestello


def dur(f): return v.dur(f)


def testo(k): return dict(l.split('|', 1) for l in open(f'{F}/frasi.txt').read().splitlines())[k]


PULITO = f'{P}/pulito_C588_5pezzi.mp4'  # pezzi della winner puliti con WaveSpeed
PEZZI = [(245, 287, 0), (1617, 1824, 42), (6349, 6457, 249), (6665, 6742, 357), (7848, 7928, 434)]
PUL = {}


def togli_sottotitoli(f, n):
    """Al posto dei sottotitoli bruciati mette i pixel della versione pulita, solo intorno al testo
    (WaveSpeed toglie anche le etichette delle scatole: fuori dal testo resta l'originale)."""
    z = f[1060:1320]; g = cv2.cvtColor(z, cv2.COLOR_BGR2GRAY)
    forte = (g > 200).astype(np.uint8) * 255
    largo = cv2.morphologyEx(forte, cv2.MORPH_OPEN, np.ones((19, 19), np.uint8))
    m = cv2.dilate(cv2.subtract(forte, largo), np.ones((23, 23), np.uint8))
    m = cv2.GaussianBlur(m.astype(np.float32) / 255, (15, 15), 0)[..., None]
    c = PUL[n]
    out = f.copy(); out[1060:1320] = (z * (1 - m) + c * m).astype(np.uint8)
    return out


def prepara_segmento(i, s):
    """Audio e video del segmento i (relativi), con sottotitoli nuovi."""
    parti, t, subs = [], s['lead'], []
    for x in s['voci']:
        if isinstance(x, float): t += x; continue
        f = f'{F}/{x}_x1.32.mp3'; d = dur(f)
        for a, b, tx in v.blocchi_sottotitoli(f, testo(x)): subs.append((a + t, b + t, tx))
        parti.append((f, t)); t += d
    n = int(round((t + s['coda']) * FPS)); L = n / FPS
    # audio: voce al livello della winner + musica della winner allungata
    inp, fc, mix = [], [], []
    for k, (f, t0) in enumerate(parti):
        inp += ['-i', f]; fc.append(f'[{k}:a]aresample=44100,aformat=channel_layouts=stereo,volume={VOL:.2f}dB,adelay={int(t0 * 1000)}|{int(t0 * 1000)},apad=whole_dur={L:.4f},atrim=0:{L:.4f}[v{k}]'); mix.append(f'[v{k}]')
    k = len(parti); inp += ['-i', MUS]
    fc.append(f"[{k}:a]atrim={s['a']:.4f}:{s['b']:.4f},asetpts=PTS-STARTPTS,atempo={(s['b'] - s['a']) / L:.5f},apad=whole_dur={L:.4f},atrim=0:{L:.4f}[m]"); mix.append('[m]')
    fc.append(''.join(mix) + f'amix=inputs={len(mix)}:duration=longest:normalize=0[o]')
    wa = f'{TMP}/seg{i}.wav'
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', *inp, '-filter_complex', ';'.join(fc), '-map', '[o]', '-ar', '44100', '-ac', '2', wa], check=True)
    # video
    fa, fb = int(round(s['a'] * FPS)), int(round(s['b'] * FPS))
    if s.get('scena') == 'cuscino':
        sch = FRAMES_W(TAGLIO_SCHIUMA, fb)                       # schiuma della winner, ripulita
        cus = v.leggi(f'{P}/broll/cuscino.mp4', 0.0, 200)[:150]  # 5 s del cuscino
        ncus = n - len(sch)
        fr = [cus[min(len(cus) - 1, int(j * len(cus) / ncus))] for j in range(ncus)] + sch
    else:
        src = FRAMES_W(fa, fb)
        fr = [src[min(len(src) - 1, int(j * len(src) / n))] for j in range(n)]
    json.dump(subs, open(f'{TMP}/seg{i}_sub.json', 'w'), ensure_ascii=False)
    return dict(n=n, L=L, fr=fr, subs=subs, wa=wa, fa=fa, fb=fb)


CACHE = {}
def FRAMES_W(a, b):
    out = []
    for n in range(a, b): out.append(togli_sottotitoli(CACHE[n], n))
    return out


def main(hooks):
    global VOL
    if os.environ.get('SOLO_HOOK'):
        return attacca(hooks)
    # livello medio della voce nel body della winner
    mv = float(subprocess.run(['ffmpeg', '-nostdin', '-ss', '211.74', '-to', '215.14', '-i', VOC, '-af', 'volumedetect', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('mean_volume: ')[1].split(' ')[0])
    nv = float(subprocess.run(['ffmpeg', '-nostdin', '-i', f'{F}/F1_x1.32.mp3', '-af', 'volumedetect', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('mean_volume: ')[1].split(' ')[0])
    VOL = mv - nv; print('voce winner', mv, 'nuova', nv, 'guadagno', VOL)
    need = set()
    for s in SEG: need |= set(range(int(round(s['a'] * FPS)), int(round(s['b'] * FPS))))
    c = cv2.VideoCapture(W_IN); n = 0
    while True:
        ok, f = c.read()
        if not ok: break
        if n in need: CACHE[n] = f
        n += 1
    c = cv2.VideoCapture(PULITO); idx = {i0 + k: a0 + k for a0, b0, i0 in PEZZI for k in range(b0 - a0)}; k = 0
    while True:
        ok, f = c.read()
        if not ok: break
        if idx[k] in need: PUL[idx[k]] = f[1060:1320].copy()
        k += 1
    segs = [prepara_segmento(i, s) for i, s in enumerate(SEG)]
    # video del body: winner da TAGLIO, segmenti sostituiti; i sottotitoli si aggiungono dopo con overlay
    body = f'{TMP}/body.mp4'
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', '30', '-i', '-',
                          '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', body], stdin=subprocess.PIPE)
    c = cv2.VideoCapture(W_IN); n = 0; k = 0; tempi = []; pos = 0; audio = []; last = TAGLIO
    while True:
        ok, f = c.read()
        if not ok: break
        if n < TAGLIO: n += 1; continue
        if n in (TAGLIO, TAGLIO + 1): f = None  # 129-130: titolo vecchio, come nella Var1 si usa il 131
        if k < len(segs) and n == segs[k]['fa']:
            s = segs[k]; pos_seg = pos
            if n > last: audio.append(('w', last / FPS, n / FPS))
            for x in s['fr']: p.stdin.write(x.tobytes())
            tempi.append((pos_seg / FPS, s)); pos += s['n']; audio.append(('s', s['wa'])); last = s['fb']
            # salta i fotogrammi del segmento
            for _ in range(s['fb'] - n - 1): c.read()
            n = s['fb']; k += 1; continue
        if f is None: n += 1; continue
        if n == TAGLIO + 2: p.stdin.write(f.tobytes()); p.stdin.write(f.tobytes()); pos += 2
        p.stdin.write(f.tobytes()); pos += 1; n += 1
    p.stdin.close(); p.wait(); audio.append(('w', last / FPS, None))
    # audio del body
    inp, fc = [], []
    for j, x in enumerate(audio):
        if x[0] == 's': inp += ['-i', x[1]]; fc.append(f'[{j}:a]anull[a{j}]')
        else:
            inp += ['-i', FULL]; fc.append(f'[{j}:a]atrim=start={x[1]:.4f}' + (f':end={x[2]:.4f}' if x[2] else '') + f',asetpts=PTS-STARTPTS[a{j}]')
    fc.append(''.join(f'[a{j}]' for j in range(len(audio))) + f'concat=n={len(audio)}:v=0:a=1[o]')
    bwa = f'{TMP}/body.wav'
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', *inp, '-filter_complex', ';'.join(fc), '-map', '[o]', '-ar', '44100', '-ac', '2', bwa], check=True)
    # sottotitoli nuovi sul body
    ins, fc, prev, q = ['-i', body], [], '0:v', 1
    for t0, s in tempi:
        for a, b, tx in s['subs']:
            sp = f'{TMP}/sub{q}.png'; hh = v.sottotitolo(tx, sp); ins += ['-i', sp]
            fc.append(f"[{prev}][{q}:v]overlay=0:{1196 - hh // 2}:enable='between(t,{t0 + a:.3f},{t0 + min(b, s['L']):.3f})'[s{q}]"); prev = f's{q}'; q += 1
    body2 = f'{TMP}/body_sub.mp4'
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', f'[{prev}]', '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', body2], check=True)
    print('body', dur(body2), dur(bwa), [(round(t, 2), s['L']) for t, s in tempi])
    json.dump([(t, s['subs']) for t, s in tempi], open(f'{TMP}/tempi.json', 'w'), ensure_ascii=False)
    attacca(hooks)


def attacca(hooks):
    body2 = f'{TMP}/body_sub.mp4'; bwa = f'{TMP}/body.wav'
    for h in hooks:
        a = v.HOOK[h]['angle']
        out = f"{OUT}/Iter1 {h} C588 IT Trad (TOFU-SA-{a}) (BucatoPuzza) (ADV-NonnoTecnico).mp4"
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', f'{v.TMP}/{h}_hook_graf.mp4', '-i', body2, '-i', f'{v.TMP}/{h}_hook.wav', '-i', bwa,
                        '-filter_complex', '[0:v][1:v]concat=n=2:v=1:a=0[v];[2:a][3:a]concat=n=2:v=0:a=1[a]', '-map', '[v]', '-map', '[a]',
                        '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', out], check=True)
        print(h, round(dur(out), 2), out, flush=True)


if __name__ == '__main__':
    main(sys.argv[1:] or list(v.HOOK))
