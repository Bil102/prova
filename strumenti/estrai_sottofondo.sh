# Estrae il sottofondo (musica/effetti senza voce) dall'audio di un video con Demucs htdemucs_ft.
# Rispetto al metodo precedente: shifts 2 + overlap 0.5 (separazione più pulita), elaborazione a 32 bit,
# niente filtro antirumore afftdn (dava l'effetto "acquoso"/metallico). Solo normalizzazione del volume.
# uso: bash strumenti/estrai_sottofondo.sh video.mp4 sottofondo.mp3
set -e
IN="$1"; OUT="$2"; T=$(mktemp -d)
ffmpeg -nostdin -v error -y -i "$IN" -vn -ac 2 -ar 44100 "$T/orig.wav"
python3 -m demucs -n htdemucs_ft --two-stems=vocals --shifts 2 --overlap 0.5 --float32 -o "$T" "$T/orig.wav" >/dev/null 2>&1
ffmpeg -nostdin -v error -y -i "$T/htdemucs_ft/orig/no_vocals.wav" -af "loudnorm=I=-20:TP=-1.5" -b:a 320k "$OUT"
rm -rf "$T"
echo "ok $OUT"
