# Variazioni e Iterazioni (Var / Iter) — regole di lavoro

Fonte: PDF Filicom "Variazioni & Iterazioni" e "Processi Editor & Traduzioni" (dicembre 2026).
Valgono insieme a `regole_adattamento.md` (il testo italiano segue sempre quelle regole).

## Chi è chi
**PM (Project Manager) = Diego** (Diego S.): assegna le task su ClickUp, scrive le schede nel doc
"VSL Script", approva i video in DA APPROVARE, gestisce le correzioni, dà gli ok intermedi (es. foto
avatar). In chat chiamarlo Diego.

## Le basi
Tutto parte da una **winner**: una creativa che in test ha funzionato.
- **Variazione (Var):** stesso video, cambia **un solo pezzo**, scelto tra i 7 scalini.
  Serve a capire quale pezzo fa vincere o perdere il video.
- **Iterazione (Iter):** stessa idea, cambia **una sola variabile** (momento, prova, narratore,
  formato); il video si ricostruisce intorno a quella variabile. Serve a trovare una nuova winner.

## Regole d'oro (sempre, per Var e Iter)
1. **Una variabile alla volta.** Due cambi insieme = non si capisce quale ha funzionato.
2. **Comanda la winner.** Quello che c'è nella winner resta; quello che non c'è non si aggiunge
   (offerta, sconto, garanzia, scene, claim, grafiche). Prevale sulle regole di adattamento che
   aggiungerebbero qualcosa (es. offerta standard: si usa solo se la winner ha già un'offerta).
3. **Si parte sempre dal file della winner** (link in cima alla scheda del doc), non dalla reference.
4. **Cambiare solo la musica non è una variazione:** è un duplicato.

## Variazioni: i 7 scalini
Ogni Var lavora su **uno scalino**; tutto il resto identico alla winner. Si sale dal basso.
**La voce non si cambia mai** in nessuna variazione: se serve rifare o aggiungere una frase,
clonare la voce della winner con ElevenLabs (o chiedere la voce all'editor che l'ha montata).

| # | Scalino | Quando (sintomo) | Cambia | Resta identico |
|---|---|---|---|---|
| 1 | Gancio (di solito Var1, primi ~3 s) | hook rate basso | hook verbale, titolo grafico, visual d'apertura | voce, musica, body |
| 2 | Visual d'apertura (di solito Var2) | hook rate basso | solo cosa si vede nei primi secondi | hook verbale, titolo, voce, musica, body |
| 3 | Intensità | hook rate basso | intensità/valenza dell'apertura, musica, ritmo tagli, effetti, SFX | voce, testo, titolo |
| 4 | Ordine dei blocchi | hold rate basso | l'ordine dei blocchi del body | voce, testo dei blocchi, hook, musica* |
| 5 | Prova | guardano ma non cliccano | solo il blocco della prova (dimostrazione, confronto, testimonianza) | voce, hook, resto del body, musica* |
| 6 | Chiusura (ultimi 3-5 s) | carrello senza acquisto | solo CTA e ultimi secondi | voce, hook, body, musica* |
| 7 | Angolo nuovo | altri scalini finiti | la leva con cui il video convince | voce, tutto ciò che la scheda non indica |

\* salvo indicazioni nella scheda.

**Intensità e valenza** (scalino 3, mappa del mood): intensità = energia, da bassa (calmo, lento)
ad alta (concitato, veloce, teso: musica incalzante, tagli rapidi, suoni forti). Valenza = tipo
di emozione, negativa (paura, ansia, disgusto, rabbia) o positiva (sollievo, speranza,
soddisfazione, allegria). Es.: musica tesa + tagli veloci = intensità alta, valenza negativa.

Nella scheda, per ogni Var, le indicazioni dicono quale scalino e cosa cambia; il resto identico.

## Iterazioni: i 4 modi
Le frasi in cui entra la variabile si adattano; il resto del body resta quello della winner.

| Modo | Resta | Cambia | Esempio |
|---|---|---|---|
| 1 · Stesso problema, altro momento | problema, meccanismo, struttura | la scena in cui chi guarda vive il problema | bucato che puzza appena steso → vestiti che puzzano in palestra |
| 2 · Stessa promessa, altra prova | promessa, struttura | la prova, che diventa il centro del video | da un numero → a una dimostrazione dal vivo |
| 3 · Stesso corpo, altro narratore | contenuto, scene, B-roll, ordine | chi racconta (cliente, tecnico, esperto, scettico convertito…) | dalla cliente → all'idraulico |
| 4 · Stesso angolo, altro formato | angolo e motivo per cui ha vinto | la forma del video | da VSL lunga → video da 90 s o UGC |

**Le Iter si fanno sempre in coppia.** Salvo indicazioni nella task, la prima coppia è:
**Iter1 = Modo 1 (altro momento)**, **Iter2 = Modo 3 (altro narratore)**.

**Modo 3:** struttura, ordine dei blocchi, scene e B-roll identici alla winner. Il nuovo narratore
è **solo voce fuori campo** sulle clip esistenti: non compare mai in video, non si gira niente.
Seguire l'indicazione **AVATAR PNG 15S** della scheda. Il testo va riscritto in prima persona del
nuovo narratore (genere, esperienza, lessico: vedi "Genere e persona" nelle regole di adattamento);
voce nuova coerente col personaggio (per un uomo nuovo chiedere quale voce, come da CLAUDE.md).

## La scheda nel doc
1. **Titolo** — nome della creativa (es. "Var1 C333 IT Trad").
2. **VARIAZIONE DI / ITERAZIONE DI** — link alla winner da cui partire.
3. **INDICAZIONI EDITOR** — riquadro grigio, testo verde: cosa cambia e cosa tenere. Si legge per primo.
4. **HOOK · H1…H12** — gli hook da montare: un file per hook.
5. **BODY** — testo del video, uguale per tutti gli hook.

## Titolo grafico
Anche in Var e Iter il titolo grafico è **un hook**: deve fermare chi scorre, senza spoilerare.
Stesso livello di consapevolezza (U, PA, SA, PT) e stesso funnel (TOFU, MOFU, BOFU) dell'hook verbale.
Nelle Var che non toccano il gancio (scalini 2, 4, 5, 6) **resta quello della winner**.

## Più hook
Un file per hook (H1, H2…), tutti in una cartella con lo stesso nome senza l'hook.
Il body si genera **una volta sola**: voce degli hook a parte, poi si monta ogni hook sul body.

## Nomenclatura (`python3 strumenti/nome_creativa.py`)
Ordine: `[VarN/IterN …] [HN] Codice [HN] [IT Trad] (Funnel-Consapevolezza-Angle) (Problema) [(Landing)]`
- Versione: `Var1`, `Iter2`, anche annidate (`Var1 Iter2 C333 …`). Solo per Var/Iter.
- Hook: `H1`, `H2`… solo se la versione ha più hook. Con Var/Iter va dopo la versione
  (`Var1 H2 C428 …`); senza, dopo il codice (`C356 H1 IT Trad …`).
- Codice: C (video), N (native), S (statica) + numero, senza spazi (`C356`). Il numero non cambia.
- `IT Trad` solo se il concept di partenza è tradotto ("Trad" senza paese è sbagliato).
- Parentesi tonde, una spazio tra l'una e l'altra, dentro solo trattini: `(TOFU-PA-AutoritàIdraulico)`.
  Funnel TOFU/MOFU/BOFU, consapevolezza U/PA/SA/PT, angle e problema attaccati con le iniziali
  maiuscole (`(OdoreLavatrice)`). Le parentesi le indica la task; di base quelle della winner.
- Landing (solo se serve): PDP, LST, ADV, QZ, VSLP, PRE, COL, ALT + nome breve (`(LST-5Errori)`).
- Un solo spazio tra i pezzi, niente punti (solo prima dell'estensione), niente `_` o `-` tra i pezzi;
  `Var`, `Iter`, `Trad` con solo l'iniziale maiuscola; codice e paese in maiuscolo.

Esempi: `Var1 H2 C428 IT Trad (TOFU-PA-AutoritàIdraulico) (OdoreLavatrice)`,
`Iter1 C102 (TOFU-U-Complotto) (SporcoNascosto)`, `Var1 Iter2 C333 IT Trad (TOFU-U-Broad) (BucatoPuzza)`.

## Checklist
**Prima:** leggere tutte le INDICAZIONI EDITOR; scaricare e guardare la winner; capire scalino (Var) o modo (Iter).
**Durante:** tutto identico alla winner tranne quanto indicato; body uguale per tutti gli hook, non
tagliare niente; niente scene, claim, grafiche, offerte o garanzie che la winner non ha; non cambiare
due cose insieme; nelle Iter modo 3 niente scene nuove (solo voce).
**Alla consegna:** nomi file e cartella secondo la nomenclatura; tutto in DA APPROVARE (lo carica
l'utente, anche le correzioni).

## Divisione del lavoro (come per le traduzioni)
Claude: lettura della scheda, testo (hook nuovi, frasi adattate, riscrittura per il nuovo narratore),
proposte di titoli grafici, voce (ElevenLabs), banner su richiesta, piccole modifiche grafiche locali,
nomi dei file. L'utente: montaggio in CapCut, export, caricamento su Drive/ClickUp.
Tool: API solo con ElevenLabs; gli altri tool (Vmake, WaveSpeed…) dal sito, non via API, salvo richiesta.
