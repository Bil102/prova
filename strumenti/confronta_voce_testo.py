"""Trascrive la voce finale con Whisper e la confronta parola per parola con il testo: stampa i punti diversi.
uso: python3 strumenti/confronta_voce_testo.py voce.mp3 script_it.txt"""
import sys, re, difflib
from faster_whisper import WhisperModel
norm = lambda t: re.sub(r"[^a-zàèéìòù0-9 ]", " ", t.lower().replace("rivàiv dram", "revivedrum").replace("revive drum", "revivedrum").replace("cìclo","ciclo").replace("proteàsi","proteasi").replace("lipàsi","lipasi").replace("amilàsi","amilasi")).split()
ref = norm(re.sub(r"\[[^\]]*\]", "", open(sys.argv[2]).read()))
seg, _ = WhisperModel("large-v3", compute_type="int8").transcribe(sys.argv[1], language="it", word_timestamps=True)
W = [w for s in seg for w in s.words]; hyp = norm(" ".join(w.word for w in W))
tw = []
for w in W: tw += [w.start] * len(norm(w.word))
for op, a, b, c, d in difflib.SequenceMatcher(None, ref, hyp, autojunk=False).get_opcodes():
    if op != "equal":
        t = tw[min(c, len(tw) - 1)]
        print(f"{int(t//60)}:{t%60:05.2f}  testo: {' '.join(ref[a:b])!r:40} voce: {' '.join(hyp[c:d])!r}")
