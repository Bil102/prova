"""Corregge una doppia letta come scempia ("bagneto" → "bagnetto") allungando la chiusura della consonante.

uso: python3 strumenti/allunga_doppia.py voce.mp3 PAROLA [--ms 130] [--out voce_ok.mp3]
Trova PAROLA con faster-whisper (timestamp per parola), cerca dentro la parola il tratto più lungo
di quasi-silenzio (la chiusura di t/p/c/d/b/g) e lo allunga fino a --ms, ripetendo il silenzio a metà.
Il resto dell'audio non viene toccato. Senza --out sovrascrive il file (prima ne fa una copia .bak).
"""
import argparse, shutil, subprocess, sys, tempfile, os
import numpy as np, soundfile as sf

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('audio'); ap.add_argument('parola')
    ap.add_argument('--ms', type=float, default=130); ap.add_argument('--out'); ap.add_argument('--tutte', action='store_true')
    a = ap.parse_args()
    tmp = tempfile.mkdtemp(); wav = os.path.join(tmp, 'v.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a.audio, '-ac', '1', '-ar', '44100', wav], check=True)
    x, sr = sf.read(wav)
    from faster_whisper import WhisperModel
    m = WhisperModel('large-v3', compute_type='int8')
    seg, _ = m.transcribe(wav, language='it', word_timestamps=True)
    cerca = a.parola.lower().strip('.,!?')
    trovate = [(w.start, w.end, w.word) for s in seg for w in s.words
               if w.word.lower().strip(' .,!?"\'') .startswith(cerca[:-3]) ]
    if not trovate: sys.exit(f'"{a.parola}" non trovata')
    if not a.tutte: trovate = trovate[:1]
    tagli = []
    for t0, t1, w in trovate:
        i0, i1 = int((t0 + 0.15) * sr), int((t1 + 0.10) * sr)   # la chiusura della doppia cade verso la fine della parola
        h = int(0.005 * sr); e = np.array([np.sqrt(np.mean(x[k:k+h]**2)) for k in range(i0, i1 - h, h)])
        soglia = max(e.max() * 0.03, 1e-4); basso = e < soglia
        best, cur, bs = (0, 0), 0, 0
        for k, b in enumerate(basso):
            cur = cur + 1 if b else 0
            if cur > best[0]: best = (cur, k - cur + 1)
        n, k0 = best
        if n == 0: print(f'{w}: nessuna chiusura trovata'); continue
        dur = n * 5; manca = a.ms - dur
        print(f'{w.strip()} @ {t0:.2f}s: chiusura {dur:.0f} ms', '→ allungo di %.0f ms' % manca if manca > 0 else '(già lunga)')
        if manca > 0:
            mid = i0 + (k0 + n // 2) * h
            tagli.append((mid, int(manca / 1000 * sr)))
    for mid, add in sorted(tagli, reverse=True):
        pezzo = np.zeros(add) + x[mid - 1] * 0  # silenzio
        x = np.concatenate([x[:mid], pezzo, x[mid:]])
    out = a.out or a.audio
    if not a.out: shutil.copy(a.audio, a.audio + '.bak')
    sf.write(os.path.join(tmp, 'o.wav'), x, sr)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(tmp, 'o.wav'), '-b:a', '192k', out], check=True)
    print('✓', out)

if __name__ == '__main__':
    main()
