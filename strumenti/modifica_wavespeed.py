"""Modifica una clip con un modello video-edit di WaveSpeed (default Kling V4.0 Video Edit), con foto di riferimento:
per esempio sostituire le scatole del concorrente con il packaging Revive Drum. Tiene l'audio originale.
La chiave API la inietta il proxy dell'ambiente su api.wavespeed.ai. Clip da 3 a 30 secondi.
uso: python3 strumenti/modifica_wavespeed.py clip.mp4 uscita.mp4 "prompt (@Video1, @Image1…)" foto1.png [foto2.png …]
     [--modello kwaivgi/kling-v4.0/video-edit] [--risoluzione 720p|1080p|4k] [--durata 3-30]"""
import sys, time, json, os, mimetypes, requests

API = "https://api.wavespeed.ai/api/v3"
H = {"Authorization": "Bearer " + os.environ.get("WAVESPEED_API_KEY", "proxy-injected")}


def carica(path):
    tipo = mimetypes.guess_type(path)[0] or "application/octet-stream"
    with open(path, "rb") as f:
        r = requests.post(f"{API}/media/upload/binary", headers=H, files={"file": (os.path.basename(path), f, tipo)}, timeout=900)
    r.raise_for_status(); d = r.json().get("data", r.json())
    return d.get("download_url") or d.get("url")


def opzione(a, nome, default):
    if nome in a:
        i = a.index(nome); v = a[i + 1]; del a[i:i + 2]; return v
    return default


def main():
    a = sys.argv[1:]
    modello = opzione(a, "--modello", "kwaivgi/kling-v4.0/video-edit")
    risoluzione = opzione(a, "--risoluzione", "720p"); opzione(a, "--durata", None)
    vin, vout, prompt, foto = a[0], a[1], a[2], a[3:]
    corpo = {"prompt": prompt, "video": carica(vin), "images": [carica(f) for f in foto],
             "keep_original_sound": True, "resolution": risoluzione}
    if "--durata" in sys.argv: corpo["duration"] = int(sys.argv[sys.argv.index("--durata") + 1])
    print("caricati: video +", len(foto), "foto", flush=True)
    r = requests.post(f"{API}/{modello}", headers={**H, "Content-Type": "application/json"}, json=corpo, timeout=120)
    if not r.ok: raise SystemExit(f"WaveSpeed {r.status_code}: {r.text[:500]}")
    pid = r.json()["data"]["id"]; print("predizione", pid, flush=True)
    t0 = time.time()
    while True:
        time.sleep(10)
        d = requests.get(f"{API}/predictions/{pid}/result", headers=H, timeout=60).json()["data"]
        if d["status"] == "completed": break
        if d["status"] == "failed": raise SystemExit("WaveSpeed: fallito " + json.dumps(d)[:500])
        print(f"  {d['status']} {int(time.time()-t0)}s", flush=True)
    with requests.get(d["outputs"][0], stream=True, timeout=900) as g:
        g.raise_for_status()
        with open(vout, "wb") as f:
            for c in g.iter_content(1 << 20): f.write(c)
    print("ok", vout)


if __name__ == "__main__":
    main()
