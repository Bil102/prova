"""Nomenclatura Filicom: esempi giusti e sbagliati presi dal PDF "Processi Editor & Traduzioni"."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "strumenti"))
from nome_creativa import cartella, componi, controlla  # noqa: E402

GIUSTI = [
    "C356 IT Trad (MOFU-PT-Dimostrazione) (OdoreLavatrice)",
    "C356 H1 IT Trad (MOFU-PT-Dimostrazione) (OdoreLavatrice)",
    "C102 H1 (TOFU-U-Complotto) (SporcoNascosto)",
    "Var1 H2 C428 IT Trad (TOFU-PA-AutoritàIdraulico) (OdoreLavatrice)",
    "Var2 H1 C102 (TOFU-U-Complotto) (SporcoNascosto)",
    "Iter2 H1 C333 IT Trad (TOFU-U-Broad) (BucatoPuzza)",
    "Var1 Iter2 C333 IT Trad (TOFU-U-Broad) (BucatoPuzza)",
    "N12 IT Trad (TOFU-PA-Moraxella) (PelleIrritata)",
    "Iter1 S5 IT Trad (MOFU-PT-Offerta) (OdoreLavatrice)",
    "C356 (MOFU-PT-Dimostrazione) (OdoreLavatrice) (LST-5Errori)",
    "Var1 C333 IT Trad (TOFU-U-Broad) (BucatoPuzza).mp4",
]
SBAGLIATI = [
    "C356 Trad (TOFU-PA-Autorità) (OdoreLavatrice)",
    "C 356 IT Trad (TOFU-PA-Autorità) (OdoreLavatrice)",
    "Var 1 H 2 C428 IT Trad (TOFU-PA-Autorità) (OdoreLavatrice)",
    "C356  IT  Trad (TOFU-PA-Autorità) (OdoreLavatrice)",
    "C356 IT Trad (TOFU - PA - Autorità) (OdoreLavatrice)",
    "C356 IT Trad (TOFU-PA-Autorità)(OdoreLavatrice)",
    "c356 it trad (TOFU-PA-Autorità) (OdoreLavatrice)",
    "VAR1 ITER2 C333 IT TRAD (TOFU-PA-Autorità) (OdoreLavatrice)",
    "C356 IT Trad (tofu-pa-autorità) (OdoreLavatrice)",
    "C356 IT Trad (TOFU-PA-Autorità) (odore lavatrice)",
    "C356. IT Trad (TOFU-PA-Autorità) (OdoreLavatrice)",
    "C356_IT_Trad (TOFU-PA-Autorità) (OdoreLavatrice)",
    "C356 IT Trad H1 (TOFU-PA-Autorità) (OdoreLavatrice)",
    "C428 Var1 IT Trad (TOFU-PA-Autorità) (OdoreLavatrice)",
    "C356 IT Trad [TOFU-PA-Autorità] {OdoreLavatrice}",
]


@pytest.mark.parametrize("nome", GIUSTI)
def test_giusti(nome):
    assert controlla(nome) == []


@pytest.mark.parametrize("nome", SBAGLIATI)
def test_sbagliati(nome):
    assert controlla(nome)


def test_componi_e_cartella():
    n = componi("Var1", 2, "C428", "IT", ["TOFU-PA-AutoritàIdraulico", "OdoreLavatrice"])
    assert n == "Var1 H2 C428 IT Trad (TOFU-PA-AutoritàIdraulico) (OdoreLavatrice)"
    assert cartella(n) == "Var1 C428 IT Trad (TOFU-PA-AutoritàIdraulico) (OdoreLavatrice)"
    with pytest.raises(ValueError):
        componi("VAR1", None, "C428", "IT", ["TOFU-PA-X", "Odore"])


def test_hook_senza_versione():
    assert componi("", 1, "C356", "IT", ["MOFU-PT-Dimostrazione", "OdoreLavatrice"]) == \
        "C356 H1 IT Trad (MOFU-PT-Dimostrazione) (OdoreLavatrice)"
    assert cartella("C356 H1 IT Trad (MOFU-PT-Dimostrazione) (OdoreLavatrice)") == \
        "C356 IT Trad (MOFU-PT-Dimostrazione) (OdoreLavatrice)"
    assert controlla("H1 C356 IT Trad (MOFU-PT-Dimostrazione) (OdoreLavatrice)")
    assert controlla("Var1 C428 H2 IT Trad (TOFU-PA-Autorità) (OdoreLavatrice)")
