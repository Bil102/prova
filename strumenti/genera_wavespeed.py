"""Lancia un qualsiasi modello WaveSpeed (immagini o video) e scarica il risultato.
I parametri sono JSON; i valori "file:percorso" (anche dentro liste) vengono caricati su WaveSpeed e sostituiti con l'URL.
La chiave API la inietta il proxy dell'ambiente su api.wavespeed.ai.
uso: python3 strumenti/genera_wavespeed.py modello uscita.(png|mp4) '{"prompt": "...", "images": ["file:scatola.png"]}'
es.: python3 strumenti/genera_wavespeed.py google/veo3.1/image-to-video out.mp4 '{"prompt":"...","image":"file:frame.png","aspect_ratio":"9:16"}'"""
import sys, time, json, os, mimetypes, requests

API = "https://api.wavespeed.ai/api/v3"
H = {"Authorization": "Bearer " + os.environ.get("WAVESPEED_API_KEY", "proxy-injected")}


def carica(path):
    tipo = mimetypes.guess_type(path)[0] or "application/octet-stream"
    with open(path, "rb") as f:
        r = requests.post(f"{API}/media/upload/binary", headers=H, files={"file": (os.path.basename(path), f, tipo)}, timeout=900)
    r.raise_for_status(); d = r.json().get("data", r.json())
    return d.get("download_url") or d.get("url")


def risolvi(v):
    if isinstance(v, str) and v.startswith("file:"): return carica(v[5:])
    if isinstance(v, list): return [risolvi(x) for x in v]
    return v


def main():
    modello, out, par = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
    corpo = {k: risolvi(v) for k, v in par.items()}
    r = requests.post(f"{API}/{modello}", headers={**H, "Content-Type": "application/json"}, json=corpo, timeout=120)
    if not r.ok: raise SystemExit(f"WaveSpeed {r.status_code}: {r.text[:500]}")
    pid = r.json()["data"]["id"]; print("predizione", pid, flush=True)
    t0 = time.time()
    while True:
        time.sleep(5)
        d = requests.get(f"{API}/predictions/{pid}/result", headers=H, timeout=60).json()["data"]
        if d["status"] == "completed": break
        if d["status"] == "failed": raise SystemExit("WaveSpeed: fallito " + json.dumps(d)[:500])
        if time.time() - t0 > 1500: raise SystemExit("WaveSpeed: tempo scaduto " + pid)
    with requests.get(d["outputs"][0], stream=True, timeout=900) as g:
        g.raise_for_status()
        with open(out, "wb") as f:
            for c in g.iter_content(1 << 20): f.write(c)
    print("ok", out, f"{int(time.time()-t0)}s")


if __name__ == "__main__":
    main()
