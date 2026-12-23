"""Carica file grandi su Drive (upload resumable). Il token lo inietta il proxy. uso: carica_drive.py ID_CARTELLA file..."""
import json, os, sys, requests
U = 'https://www.googleapis.com/upload/drive/v3/files?uploadType=resumable&supportsAllDrives=true'
H = {'Authorization': 'Bearer proxy-injected'}
cart = sys.argv[1]
for f in sys.argv[2:]:
    n = os.path.basename(f); size = os.path.getsize(f)
    r = requests.post(U, headers={**H, 'Content-Type': 'application/json; charset=UTF-8', 'X-Upload-Content-Type': 'video/mp4',
                                  'X-Upload-Content-Length': str(size)}, data=json.dumps({'name': n, 'parents': [cart]}), timeout=60)
    r.raise_for_status(); loc = r.headers['Location']; CH = 32 * 1024 * 1024; pos = 0
    with open(f, 'rb') as fh:
        while pos < size:
            b = fh.read(CH); fine = pos + len(b) - 1
            for t in range(5):
                try:
                    r = requests.put(loc, headers={**H, 'Content-Range': f'bytes {pos}-{fine}/{size}'}, data=b, timeout=600); break
                except requests.RequestException as e: print('riprovo', e, flush=True)
            if r.status_code in (200, 201): break
            if r.status_code != 308: raise SystemExit(f'{n}: {r.status_code} {r.text[:300]}')
            pos = int(r.headers['Range'].split('-')[1]) + 1 if 'Range' in r.headers else 0; fh.seek(pos)
    print('ok', n, r.json().get('id'), flush=True)
