"""Nomenclatura Filicom delle creative: compone un nome corretto o controlla un nome esistente.

uso:
  python3 strumenti/nome_creativa.py controlla "Var1 H2 C428 IT Trad (TOFU-PA-AutoritàIdraulico) (OdoreLavatrice)"
  python3 strumenti/nome_creativa.py componi --versione "Var1" --hook 2 --codice C428 --trad IT \
      --parentesi "TOFU-PA-AutoritàIdraulico" "OdoreLavatrice"
  python3 strumenti/nome_creativa.py cartella "Var1 H2 C428 IT Trad (TOFU-PA-Autorità) (OdoreLavatrice)"
Ordine: [VarN/IterN …] [HN] Codice [PAESE Trad] — senza versione l'hook va dopo il codice (C356 H1 IT Trad)
       (Funnel-Consapevolezza-Angle) (Problema) [(Landing)]
"""
import re
import sys

FUNNEL = {"TOFU", "MOFU", "BOFU"}
CONSAPEVOLEZZA = {"U", "PA", "SA", "PT"}
LANDING = {"PDP", "LST", "ADV", "QZ", "VSLP", "PRE", "COL", "ALT"}
PAROLA = r"[A-ZÀ-Ý0-9][A-Za-zÀ-ÿ0-9]*"  # iniziale maiuscola, parole attaccate
RE_NOME = re.compile(
    r"^(?P<versioni>(?:(?:Var|Iter)[1-9]\d* )*)"
    r"(?P<hook>H[1-9]\d* )?"
    r"(?P<codice>[CNS][1-9]\d*)"
    r"(?P<hook2> H[1-9]\d*)?"
    r"(?P<trad> [A-Z]{2} Trad)?"
    r"(?P<parentesi>(?: \([^()]+\))*)$")


def controlla(nome):
    """Restituisce l'elenco degli errori (vuoto se il nome è corretto)."""
    n = re.sub(r"\.(mp4|mov|png|jpg)$", "", nome, flags=re.I)
    err = []
    if "  " in n or n != n.strip():
        err.append("spazi doppi o ai bordi: un solo spazio tra i pezzi")
    if "." in n:
        err.append("niente punti nel nome (solo prima dell'estensione)")
    if "_" in n:
        err.append("niente trattini bassi: i pezzi si separano con uno spazio")
    if re.search(r"[\[\]{}]", n):
        err.append("solo parentesi tonde")
    if re.search(r"\)\(", n):
        err.append("uno spazio tra una parentesi e l'altra")
    m = RE_NOME.match(n)
    if not m:
        if re.search(r"\b(VAR|ITER|var|iter)\s?\d", n) or re.search(r"\bTRAD\b|\btrad\b", n):
            err.append("Var, Iter e Trad con solo l'iniziale maiuscola")
        if re.search(r"\b[CNS] \d", n) or re.search(r"\b(Var|Iter|H) \d", n):
            err.append("niente spazi tra lettera e numero (C356, Var1, H1)")
        if re.search(r"(?<![A-Z] )\bTrad\b", n) and not re.search(r"\b[A-Z]{2} Trad\b", n):
            err.append("manca la sigla del paese prima di Trad (IT Trad)")
        if re.search(r"\b[cns]\d", n):
            err.append("codice e paese in maiuscolo")
        if re.search(r"[CNS]\d+(?: [A-Z]{2} Trad)? H\d", n) or re.search(r"\bH\d+ (?:Var|Iter)", n):
            err.append("ordine: Versione, Hook, Codice, Paese + Trad, parentesi")
        return err or ["nome non riconosciuto: ordine [VarN/IterN] [HN] Codice [IT Trad] (…) (…)"]
    if m.group("versioni") and m.group("hook2"):
        err.append("con Var/Iter l'hook va dopo la versione: Var1 H2 C428 …")
    if not m.group("versioni") and m.group("hook"):
        err.append("senza Var/Iter l'hook va dopo il codice: C356 H1 IT Trad …")
    par = re.findall(r"\(([^()]+)\)", m.group("parentesi"))
    if not par:
        err.append("mancano le parentesi della task (Funnel-Consapevolezza-Angle) (Problema)")
    for i, p in enumerate(par):
        if " " in p:
            err.append(f"({p}): dentro le parentesi niente spazi, solo trattini")
            continue
        pezzi = p.split("-")
        if i == 0 and pezzi[0].upper() in FUNNEL:
            if pezzi[0] not in FUNNEL or (len(pezzi) > 1 and pezzi[1] not in CONSAPEVOLEZZA):
                err.append(f"({p}): funnel e consapevolezza in maiuscolo (TOFU-PA-…)")
            elif len(pezzi) > 2 and not all(re.fullmatch(PAROLA, x) for x in pezzi[2:]):
                err.append(f"({p}): angle con l'iniziale maiuscola")
        elif pezzi[0] in LANDING:
            if len(pezzi) < 2 or not re.fullmatch(PAROLA, pezzi[1]):
                err.append(f"({p}): landing = tipo + nome breve (LST-5Errori)")
        elif not re.fullmatch(PAROLA, p):
            err.append(f"({p}): parole attaccate, ognuna con l'iniziale maiuscola (OdoreLavatrice)")
    return err


def componi(versione="", hook=None, codice="", trad="", parentesi=()):
    pezzi = [versione.strip()] if versione.strip() else []
    h = [f"H{int(hook)}"] if hook else []
    pezzi += h + [codice.strip()] if pezzi else [codice.strip()] + h
    if trad:
        pezzi.append(f"{trad.strip().upper()} Trad")
    pezzi += [f"({p.strip()})" for p in parentesi if p.strip()]
    nome = " ".join(pezzi)
    e = controlla(nome)
    if e:
        raise ValueError(f"{nome}: " + "; ".join(e))
    return nome


def cartella(nome):
    """Nome della cartella per una creativa con più hook: lo stesso nome senza l'hook."""
    return re.sub(r" H[1-9]\d*\b", "", nome, count=1)


def main(a):
    if not a or a[0] not in ("controlla", "componi", "cartella"):
        print(__doc__); return 2
    if a[0] == "controlla":
        ko = 0
        for n in a[1:]:
            e = controlla(n); ko |= bool(e)
            print(("✓ " if not e else "✗ ") + n + "".join(f"\n   - {x}" for x in e))
        return 1 if ko else 0
    if a[0] == "cartella":
        print(cartella(a[1])); return 0
    opt = {"--versione": "", "--hook": None, "--codice": "", "--trad": ""}; par = []
    i = 1
    while i < len(a):
        if a[i] == "--parentesi":
            par = a[i + 1:]; break
        opt[a[i]] = a[i + 1]; i += 2
    print(componi(opt["--versione"], opt["--hook"], opt["--codice"], opt["--trad"], par)); return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
