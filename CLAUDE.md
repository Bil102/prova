# Pipeline di localizzazione video EN → IT

Adattamento di video pubblicitari americani al mercato italiano. Pipeline a step, ognuno
eseguibile da riga di comando con `python3 localizza.py <step> progetti/<nome>`; tra uno step
e l'altro l'utente può intervenire a mano sui file del progetto.

**Pulizia sottotitoli: solo quando l'utente lo chiede**, con `python3 strumenti/pulisci_wavespeed.py in.mp4 pulito.mp4` (WaveSpeed video-watermark-remover, ~0,01 $/s, chiave iniettata dal proxy su api.wavespeed.ai; max 10 min a video). Il modello toglie anche altre scritte nell'inquadratura (etichette, adesivi): segnalarlo. Prima l'utente puliva da sé con Vmake/WaveSpeed. **Se serve un video pulito, chiederlo prima all'utente** (lo pulisce lui a mano con Vmake; **mai usare Vmake via API**, ne esaurisce i crediti — quindi non lanciare `localizza.py pulisci` con metodo "vmake"): WaveSpeed costa, va usato il meno possibile (R06 W9: lanciato senza chiedere, l'utente l'ha segnalato).

**Ordine dei video (dal 18/12/2026, W11):** si lavorano in ordine crescente di numero, R01 → R25 (es. W11: R01, R07, R08, R19).

**Preparare in anticipo i video successivi** (20/12/2026, l'utente l'aveva già chiesto): appena arriva una cartella, scaricare e trascrivere subito **tutti** i video (e bozza dell'adattamento), mentre si lavora sul primo; non aspettare di arrivarci.

**Non mandare gli audio (né altri file) appena pronti** (2/1/2027): si preparano in background e si mandano solo quando l'utente li chiede. Messaggi brevi: dire solo cosa serve.

**Drive: mai spostare, cestinare, rinominare o cancellare file se l'utente non lo chiede** (29/12/2026: avevo cestinato le versioni vecchie dopo il caricamento delle nuove; l'utente: "non muovere cose se non te lo chiedo"). Caricare = solo aggiungere i file nuovi; le versioni vecchie restano dove sono (es. in "da correggere").

Divisione del lavoro: Claude gestisce gli step 2–5 (pulizia sottotitoli, trascrizione,
adattamento, voce); montaggio, B-roll, musica ed export li fa l'utente in CapCut. Non lanciare
`monta`/`musica`/`esporta` salvo richiesta esplicita.

**Formazione Editing V2 (Filicom):** sintesi in `riferimenti/formazione_editing_v2.md` (ritmo clip, zone emotive, hook, sottotitoli, CTA). Leggerla prima di montare un body o degli hook.

## Variazioni e iterazioni (Var / Iter) — dal 23/12/2026
Oltre alle traduzioni, l'utente porta anche Var e Iter di una winner. Per queste vale
@regole_variazioni_iterazioni.md (una variabile alla volta, comanda la winner, si parte dal file della
winner, **la voce della winner non si cambia** nelle Var: si clona con ElevenLabs; Iter in coppia,
di base Iter1 = altro momento, Iter2 = altro narratore solo voce fuori campo). Il testo italiano segue
comunque @regole_adattamento.md. Prima di lavorare leggere la scheda (INDICAZIONI EDITOR) e dire
all'utente quale scalino o modo si sta facendo e cosa resta identico; se la scheda non c'è, chiederla.
Nomi di file e cartelle: `python3 strumenti/nome_creativa.py componi|controlla|cartella` (nomenclatura Filicom).

Dal PDF "Processi Editor & Traduzioni" (valgono anche per le traduzioni): il titolo grafico è a sua volta
un hook, non deve spoilerare, stesso livello di consapevolezza e stesso funnel (TOFU/MOFU/BOFU) dell'hook
verbale; più hook
= voce del body generata una volta sola, un file per hook in una cartella col nome senza l'hook.

## Regole di adattamento — SEMPRE valide

Ogni volta che traduci, adatti o correggi un testo italiano per questo progetto (in chat o
modificando `script_it.txt`), applica **tutte** le regole in @regole_adattamento.md senza che
l'utente debba ripeterle. In particolare, prima di procedere:
- se il genere del narratore non è chiaro dal contesto o da `[narratore] genere` in
  `progetto.toml`, chiedilo;
- se sostituisci un nome di persona con uno non già presente in `[nomi]` di `progetto.toml`,
  segnalalo e attendi conferma.

Dopo aver scritto o modificato `script_it.txt`, lancia `python3 localizza.py verifica <progetto>`.

**Banner/immagine del titolo grafico: solo su richiesta esplicita dell'utente** (le proposte di frase
invece sempre). Stile preferito recente: box bianco arrotondato con testo nero e parola chiave rossa,
sotto box rosso con testo bianco e una parola evidenziata in giallo (script `banner_box.py`).
**Cambiare stile a ogni video, sempre, senza che l'utente lo ripeta** (19/12/2026: "non serve che te lo dico tutte le volte"; ribadito il 22/12). Prima di farne uno nuovo, leggi `riferimenti/stili_banner_usati.md` e scegli uno stile diverso dagli ultimi; poi aggiungilo lì. Quando li chiede, **libertà creativa**: variare layout, colori, evidenziazioni e box tra un video e
l'altro (l'utente lo ha ribadito in R01 W9: "cambia gli stili ogni tanto"; R01 W9 = box bianco/rosso) prendendo spunto dagli esempi in `riferimenti/banner_esempi/` (box impilati, fasce, parole
chiave colorate o evidenziate, citazioni tra virgolette), sempre leggibili e coerenti con l'hook.

Dopo ogni adattamento proponi sempre all'utente 3-5 titoli grafici per l'hook (vedi "Titoli
grafici" nelle regole) e salvali in `progetti/<nome>/titoli_grafici.md`.

Titolo grafico, dopo `pulisci`: lancia `localizza.py titolo <progetto>`. Se trova un titolo
nell'originale, leggi `titolo_originale.png`, traducilo in modo sensato e mettilo tra le
proposte (come frase unica). Scelta la frase, dividila nelle stesse righe dell'originale e
crea il banner con `localizza.py titolo <progetto> "RIGA 1" "RIGA 2"` → `banner_titolo.png`
(stessi colori, banda e proporzioni; durata a schermo in `titolo_stile.json` → "fine").
Senza titolo nell'originale il banner usa lo stile predefinito approvato. Consegna all'utente
solo il PNG del banner, non il video con il titolo sovrapposto.

**WaveSpeed solo quando serve davvero** (sostituzione scatole, scene complesse, B-roll nuovi): le piccole modifiche
(una parola da tradurre, un'etichetta, un numero) si fanno in locale con PIL/OpenCV/ffmpeg (inpaint + testo
ridisegnato seguendo il movimento), per non consumare crediti.

Accelerazione della voce: l'utente vuole **mp3cut.net**, non ElevenLabs né Rubber Band ("voce
sdoppiata"). Ordine: voce a velocità 1.0 → pause tagliate (step `voce`) → fattore = durata voce /
durata del video accelerato dall'utente → `node strumenti/mp3cut_velocizza.js in.mp3 FATTORE out.mp3`.
Il video lo accelera l'utente con il suo programma: non accelerarlo.
Quando l'utente dà la durata del video, consegna **solo** la voce accelerata (non anche quella a velocità 1.0).

**Sottofondo (23/12/2026): di base si estrae dalla reference**, così restano musica e suoni originali:
`bash strumenti/estrai_sottofondo.sh reference.mp4 sottofondo.mp3` (Demucs, toglie la voce), poi stesso
volume relativo alla voce che ha nella reference e stessa velocità del montaggio dell'utente. Se il
risultato è di qualità pessima (voce inglese che resta, suono acquoso/metallico), dirlo all'utente e
proporre una musica ElevenLabs coerente col mood, come prima. Così vale anche la regola "musica coerente
con la reference" del PDF processi.

## Voci ElevenLabs fisse
- **Tecnico / idraulico** (il personaggio che ripara lavatrici e spiega l'accumulo): `AoQcyQ0uBn3qwl32V08U`.
- Narratrice femminile: `gfKKsLN1k0oYYN9n2dXX`, **modello eleven_v4** (con multilingual_v2 e v3 sbaglia le doppie: "gato", "omagio"). Se una doppia resta sbagliata, sostituire la parola (es. "gatto" → "micio").
- **Voci da NON usare più** (bocciate dall'utente): `1rizDTVuzexhIfbT7aqj`, `litDcG1avVppv4R90BLu`, `201hPjDVu4Q5DUV7tMQJ`, `GRjgv3Z8Gg3RY82Qo6FW` (narratore uomo dei tecnici W4/W5 e di R12BF W9, bocciato il 17/12/2026).
- Per un narratore uomo nuovo: chiedere all'utente quale voce usare.

## Editing grafico del video pulito — SEMPRE valido
Quando l'utente fornisce il video pulito (senza sottotitoli), oltre a quanto chiede esplicitamente:
- **Prezzi in sterline (o dollari) → euro**, stessa cifra, su cartelli e cartellini visibili
  (scene di supermercato), senza bisogno che venga richiesto.
- **Inquadrature di Londra** (bus rossi a due piani, Big Ben, taxi neri, ecc.) → eliminarle con un
  taglio netto sui cambi di scena (il video deve restare fluido). Controllo: ogni volta che la
  trascrizione nomina Londra/London, guardare le inquadrature intorno a quel punto; in più scorrere
  i fotogrammi di tutte le scene.
- Scatola del concorrente in mano a persone, se non adattabile bene → sostituire l'inquadratura con
  una foto del nostro prodotto (`risorse/prodotto/`).
- CTA finale del concorrente → sostituirla con una delle nostre CTA (`risorse/cta/`).
- **Struttura del body (Iter2 C588, 30/12/2026):** le clip seguono le fasi emotive del cliente. Prima del nome del prodotto
  nello script niente scatole, capsule, enzimi in azione o cestelli puliti. Dopo il prodotto solo dream outcome (cestelli
  splendenti, gente contenta che annusa il bucato), mai più cestelli sporchi né lavatrici che girano con sporco/schiuma scura (eccezione, W13 GB R02: va bene lo sporco che esce dai tubi *dopo* aver usato il prodotto, perché mostra il risultato) (Iter2 C588: "verso la fine cestelli puliti che brillano"); effetto brillio locale: `strumenti/brilla.py`. Prova sociale: poche clip (la migliore è il
  collage di clienti `social_proof_top.mp4`, Drive 1TqAaqp6tH0Y_Sfomq4qacdT0GoYUKxeF, + al massimo 1-2 altre). Non serve
  seguire lo script alla lettera. **Una sola CTA alla fine**; mai `R16_9m43_cta_finale_IT.mp4`, `R06_cta_revive_IT.mp4` né `R12_cta_*` (scatola
  inglese "Ultra"): CTA finale: `cta_scatola_compra2_2gratis.mp4` (Drive 1ZchxEKeg9tVe1eUWWPDWhu2F4sruvgy6, scelta dall'utente 30/12; la mia `cta_revive.py` bocciata). Dream outcome: cartella Drive 10jA_mJDMsRUwhjk3pUa8LNpz629XFRJf (cestelli puliti, schiuma, capsule; gdown non va, scaricare col connettore Drive). La signora che annusa l'asciugamano (GB R05) al massimo una volta. Mai `broll_uomo_scatola_revive_IT` né `veo_scatola_in_mano_IT` (uomo che parla),
  mai clip di supermercato dopo che il prodotto è presentato, B-roll AI non richiesti nel body: proporli e chiedere (l'insalata nel body di Iter2 C588 l'utente l'ha tenuta, 30/12). Niente clip con un tecnico che parla se il tecnico non è nominato. Mai far fermare una clip (materiale
  troppo corto = fermo immagine).
- **Montaggi dell'utente: controllare sempre le scatole dei concorrenti** (22/12/2026). A volte restano
  pochi fotogrammi per tagli imprecisi: segnalarli all'utente (o toglierli tenendo fermo il fotogramma
  buono accanto, se chiede di sistemare). **Prime Drum (PrimeDrum, packaging viola/blu tipo
  "Washing Machine Cleaner Pro") non si deve vedere mai**, nemmeno un fotogramma; **Uproot si può lasciare.**
  Caso GB R01 Cartella B: 1:23.9 e 2:02.2.
- Il titolo grafico dell'hook va ricreato nello stesso stile dell'originale (banda, colori, font).
- Packaging **Uproot Clean** accettato (quasi uguale a Revive Drum): i B-roll Uproot si possono usare
  come sostituti; nei video con packaging Uproot le clip originali restano, salvo scatola troppo in
  primo piano.
- Foto prodotto, B-roll e CTA stanno nella cartella Drive dell'utente: si scaricano col link
  (`gdown --folder`) quando servono; nel repository solo l'elenco (`risorse/README.md`), non i video.
- Video pulito oltre i 5 minuti: arriva in due parti (limite di Vmake Smart Pro, se usato); unirle allineandole
  fotogramma per fotogramma alla reference (niente fotogrammi doppi o mancanti).

## Struttura
- `localizza.py` — CLI (un sottocomando per step, `tutto` per eseguirli in sequenza)
- `pipeline/` — un modulo per step: `pulisci`, `trascrivi`, `traduci`, `verifica`, `voce`,
  `grafica`, `monta`, `musica`, `esporta`; `config.py` contiene i nomi file standard
- `pipeline/modello_progetto.toml` — modello di configurazione copiato da `init`
- `progetti/<nome>/` — un video per cartella (non versionata): `progetto.toml` + file di lavoro
- Chiavi API in `.env` (vedi `.env.example`), mai nel codice

## Convenzioni
- Codice, messaggi e commenti in italiano; nomi file di output come da specifica
  (`video_clean.mp4`, `transcript_en.txt`, `script_it.txt`, `voiceover_it.mp3`,
  `overlay_*.png`, `video_finale_it.mp4`).
- ffmpeg viene chiamato solo tramite `pipeline/ff.py`.
- Test: `python3 -m pytest -q tests` (media sintetici, API simulate; nessun costo).
