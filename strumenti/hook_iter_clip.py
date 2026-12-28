"""Hook Iter1/Iter2 C588: prepara le clip degli hook (pezzi delle sorgenti), le pulisce in un solo invio a WaveSpeed
e le divide di nuovo. Uso: python3 hook_iter_clip.py prepara | dividi"""
import json, subprocess, sys
S = '/tmp/claude-0/s/055295939840/scratchpad'
P = '/home/user/prova/progetti/iter2_c588/hook_nuovi'
L = [l.strip()[2:] for l in open(f'{S}/c588w/lib/cart/lista.txt')]
def c(i): return f'{S}/dl_cartella_clip/' + L[i]
MIX = f'{S}/mixkit/clip'
# (nome, sorgente, inizio, durata, da pulire)
PEZZI = [
    ('I1_H1_a', c(7), 0.5, 3.0, 1), ('I1_H1_b', c(9), 0.3, 2.8, 1),
    ('I1_H2_a', c(43), 2.9, 2.6, 1), ('I1_H2_b', c(33), 0.2, 3.5, 1),
    ('I1_H3_a', c(35), 0.0, 2.5, 1), ('I1_H3_b', c(40), 0.6, 3.5, 1),
    ('I1_H5_a', c(46), 0.0, 2.5, 1), ('I1_H5_b', c(24), 4.4, 3.0, 1),
    ('I1_H10_b', c(8), 0.0, 1.4, 1),
    ('I1_H12_a', c(45), 0.4, 2.0, 1), ('I1_H12_b', c(27), 0.0, 3.5, 1),
    ('I2_H1_a', c(36), 0.0, 2.2, 1), ('I2_H1_b', c(26), 1.8, 3.5, 1),
    ('I2_H2_a', c(34), 2.9, 1.8, 1), ('I2_H2_b', f'{MIX}/lavanderia_fila.mp4', 2.0, 4.0, 0),
    ('I2_H3_a', c(17), 3.1, 1.6, 1), ('I2_H3_b', c(39), 0.4, 3.6, 1),
    ('I2_H5_a', c(37), 0.0, 2.3, 1), ('I2_H5_b', c(38), 0.6, 2.2, 1),
    ('I2_H10_b', c(55), 0.8, 3.4, 1),
    ('I2_H12_a', c(31), 0.6, 2.5, 1), ('I2_H12_b', c(14), 0.0, 3.6, 1),
]
VF = 'fps=30,scale=1080:1920:force_original_aspect_ratio=increase:flags=bicubic,crop=1080:1920,setsar=1'

def prepara():
    idx = []; n0 = 0
    for nome, src, t0, d, pul in PEZZI:
        out = f'{P}/{nome}_sporco.mp4'
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', f'{t0:.3f}', '-i', src, '-t', f'{d:.3f}', '-an', '-vf', VF,
                        '-c:v', 'libx264', '-crf', '14', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', out], check=True)
        n = int(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', out], capture_output=True, text=True).stdout)
        if pul: idx.append((nome, n0, n)); n0 += n
    with open(f'{P}/lista_pulire.txt', 'w') as f:
        for nome, _, _ in idx: f.write(f"file '{P}/{nome}_sporco.mp4'\n")
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{P}/lista_pulire.txt', '-c:v', 'libx264', '-crf', '14',
                    '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', '30', f'{P}/da_pulire_tutti.mp4'], check=True)
    json.dump(idx, open(f'{P}/indice_pulire.json', 'w'))
    print('fotogrammi da pulire', n0, 'secondi', n0 / 30)

def dividi():
    idx = json.load(open(f'{P}/indice_pulire.json'))
    for nome, a, n in idx:
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', f'{P}/pulito_tutti.mp4', '-vf', f"select='between(n\\,{a}\\,{a + n - 1})',setpts=N/30/TB",
                        '-frames:v', str(n), '-an', '-c:v', 'libx264', '-crf', '14', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', '30', f'{P}/{nome}.mp4'], check=True)
    for nome, src, t0, d, pul in PEZZI:
        if not pul: subprocess.run(['cp', f'{P}/{nome}_sporco.mp4', f'{P}/{nome}.mp4'], check=True)
    print('ok', len(PEZZI))

if __name__ == '__main__':
    {'prepara': prepara, 'dividi': dividi}[sys.argv[1]]()
