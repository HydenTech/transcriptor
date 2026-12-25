# -*- coding: utf-8 -*-
"""Consignes propres à une matière (Consignes\\Année\\Matières), fiches encadrées
dans Word (docx.cartes) et schémas dessinés par l'app (cercles, frise,
pyramide, cycle, continuum).

    python -m pytest tests/test_fiches_matiere.py -q
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
sys.path.insert(0, str(ICI.parent / "scripts"))
import annee as an  # noqa: E402
import entete  # noqa: E402
import schemas  # noqa: E402
import suivi  # noqa: E402
from simulation import attendre  # noqa: E402
from test_annee_bout_en_bout import AUDIOS, _annee, _entrees, _environnement  # noqa: E402

MODELES = ICI.parent / "consignes" / "annee"
DOCX = ICI.parent / "scripts" / "generate_docx.py"

FICHES = """## Les valeurs

### Respect

> **Définition** : respecter la **dignité** et la **liberté** de l'autre.

> **Exemple (élève, validé)** : un résident refuse le petit-déjeuner en groupe. L'éducatrice respecte son choix.

> **À éviter** : la phrase générale.

**Autre libellé** : une ligne hors citation.

### Ouverture

> **Définition** : ouverture à la **différence**.

| Égalité | Équité |
|---|---|
| la même chose pour tous | selon les besoins |

## Les systèmes

### Vue d'ensemble

```cercles
centre : L'enfant | son âge
Microsystème | famille, école
Macrosystème | culture
```
*Schéma — Du plus proche au plus large*
"""


# ----------------------------------------------------------------------
# Lecture des schémas
# ----------------------------------------------------------------------
def test_lecture_des_schemas():
    lire = schemas.lire
    c = lire("cercles", "centre : La personne | son âge\nMicrosystème | famille\n"
                        "- Mésosystème | liens\ntemps : Chronosystème | époque")
    assert [x[0] for x in c["cercles"]] == ["La personne", "Microsystème", "Mésosystème"]
    assert c["temps"] == ("Chronosystème", "époque")
    # donné de l'extérieur vers le centre : remis dans l'ordre
    c = lire("cercles", "Macrosystème | culture\nMicrosystème | famille\ncentre : Lucas")
    assert [x[0] for x in c["cercles"]] == ["Lucas", "Microsystème", "Macrosystème"]

    f = lire("frise", "0-2 ans | Sensori-moteur | sens et actions\n2-7 ans | Préopératoire")
    assert f["etapes"] == [("0-2 ans", "Sensori-moteur", "sens et actions"), ("2-7 ans", "Préopératoire", "")]
    p = lire("pyramide", "1. Besoins physiologiques | survivre\n2. Sécurité : se sentir à l'abri")
    assert p["niveaux"] == [("Besoins physiologiques", "survivre"), ("Sécurité", "se sentir à l'abri")]
    b = lire("cycle", "centre : L'attachement\nBase | stable\nExploration | découvre\nRetour | contact")
    assert b["centre"] == "L'attachement" and len(b["etapes"]) == 3
    k = lire("continuum", "pôles : Score faible | Score élevé\nOuverture | prudente | curieuse")
    assert k["poles"] == ("Score faible", "Score élevé") and k["axes"] == [("Ouverture", "prudente", "curieuse")]

    assert schemas.genre_de_bloc("Systèmes") == "cercles" and schemas.genre_de_bloc("boucle") == "cycle"
    assert schemas.genre_de_bloc("mermaid") == "mermaid" and not schemas.genre_de_bloc("python")
    for genre, code in (("cercles", "centre : seul"), ("cycle", "a | b\nc | d"), ("pyramide", "un seul"),
                        ("continuum", "Ouverture | prudente"), ("frise", "")):
        with pytest.raises(ValueError):
            lire(genre, code)
    for genre, donnees in (("cercles", c), ("frise", f), ("pyramide", p), ("cycle", b), ("continuum", k)):
        entetes, lignes = schemas.en_lignes(genre, donnees)          # repli sans Chromium
        assert lignes and all(len(l) == len(entetes) for l in lignes), genre


# ----------------------------------------------------------------------
# Word : fiches encadrées
# ----------------------------------------------------------------------
def _word(tmp: Path, md: str, *options: str):
    import docx
    (tmp / "f.md").write_text(md, encoding="utf-8")
    sortie = tmp / "f.docx"
    env = dict(os.environ, TRANSCRIPTOR_HORS_LIGNE="1")
    env.pop("TRANSCRIPTOR_CHROMIUM", None)
    r = subprocess.run([sys.executable, str(DOCX), str(tmp / "f.md"), "--sortie", str(sortie),
                        "--titre", "Terminologie", "--couleur", "#FFF2CC", *options],
                       capture_output=True, text=True, encoding="utf-8", env=env)
    assert r.returncode == 0, r.stderr[-800:]
    return docx.Document(str(sortie)), json.loads(r.stdout.strip().splitlines()[-1])


def _cartes(doc) -> list:
    """Les tableaux dont la première rangée porte un Titre 2 : les fiches."""
    return [t for t in doc.tables if t.rows[0].cells[0].paragraphs[0].style.name == "Heading 2"]


def test_word_une_fiche_par_notion():
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        # Sans consignes de matière : la mise en page d'avant, aucun encadré de fiche.
        doc, _ = _word(tmp, FICHES, "--consignes", str(MODELES / "Fiches matière.md"))
        assert not _cartes(doc)

        doc, bilan = _word(tmp, FICHES, "--consignes", str(MODELES / "Fiches matière.md"),
                           "--consignes-matiere", str(MODELES / "matieres" / "Terminologie.md"))
        cartes = _cartes(doc)
        assert [c.rows[0].cells[0].text for c in cartes] == ["Respect", "Ouverture", "Vue d'ensemble"]
        respect = cartes[0]
        libelles = [r.cells[0].text for r in respect.rows[1:]]
        assert libelles == ["Définition", "Exemple\nélève, validé", "À éviter", "Autre libellé"], libelles
        assert respect.rows[1].cells[-1].text.startswith("Respecter la dignité")   # majuscule en tête
        assert respect.rows[0].cells[-1].text == "Les valeurs"                     # rappel de la catégorie
        xml = respect._tbl.xml
        assert xml.count("w:cantSplit") == len(respect.rows) and "w:keepNext" in xml
        # Tableau et schéma (image, ou tableau sans Chromium) restent dans leur fiche.
        assert "selon les besoins" in cartes[1]._tbl.xml
        xml = cartes[2]._tbl.xml
        assert ("w:drawing" in xml or "Microsystème" in xml) and "Du plus proche au plus large" in xml
        assert bilan


def test_entete_de_matiere_complete_celui_des_fiches():
    general = entete.lire(MODELES / "Fiches matière.md")
    assert general.docx["cartes"] is False and not general.avertissements
    for nom in ("Terminologie", "Psychologie"):
        c = entete.lire(MODELES / "matieres" / f"{nom}.md")
        assert not c.avertissements, c.avertissements
        r, avert = entete.reglages_docx(c.meta, base=dict(general.docx, taille_texte=12.0))
        assert not avert and r["cartes"] is True and r["couleurs"] == "categories"
        assert r["nouvelle_page"] is False and r["taille_texte"] == 12.0      # le reste vient des fiches


# ----------------------------------------------------------------------
# Consignes d'une matière dans l'app
# ----------------------------------------------------------------------
def test_consignes_de_matiere():
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        tr = _environnement(tmp)
        termino = an.Matiere("Terminologie et communication professionnelle écrite", "Terminologie")
        psycho = an.Matiere("Psychologie", "Psychologie", dossier="Psycho")
        droit = an.Matiere("Droit", "Droit")

        c = tr.consignes_de_matiere(termino)
        dossier = tr.CONSIGNES_ANNEE / tr.MATIERES
        assert c.chemin == dossier / "Terminologie.md" and c.chemin.is_file()
        assert "Exemple refusé" in c.notes and "## Une fiche" not in c.notes
        assert c.fiches.startswith("Le document est fait") and "Exemple refusé" not in c.fiches
        assert "```pyramide" in c.fiches
        assert "```cercles" in tr.consignes_de_matiere(psycho).fiches
        assert tr.consignes_de_matiere(droit) is None

        # Modifié : jamais écrasé. Le nom du dossier convient aussi. Sans titre # : pour les fiches.
        (dossier / "Psychologie.md").unlink()
        (dossier / "psycho.md").write_text("Des fiches très courtes.\n", encoding="utf-8")
        c = tr.consignes_de_matiere(psycho)
        assert c.chemin.name == "psycho.md" and c.fiches == "Des fiches très courtes." and not c.notes
        # Supprimé : retour aux consignes communes, le modèle livré ne revient pas.
        (dossier / "Terminologie.md").unlink()
        assert tr.consignes_de_matiere(termino) is None
        assert not (dossier / "Terminologie.md").exists() and not (dossier / "Psychologie.md").exists()

        # Dans l'entrée de Claude, et dans son prompt (cmd.exe : ni chevron, ni guillemet droit…).
        assert "<consignes_matiere>" not in tr.bloc_consignes("A", "")
        assert tr.bloc_consignes("A", "B").index("</consignes>") < \
            tr.bloc_consignes("A", "B").index("<consignes_matiere>")
        for genre in ("notes", "fiches", "fiches_ajout"):
            avec, sans = tr.consigne_annee(genre, True), tr.consigne_annee(genre)
            assert "consignes_matiere" in avec and "consignes_matiere" not in sans
            assert not set('<>"&|^%') & set(avec), genre


def test_annee_avec_consignes_de_matiere():
    """Terminologie a ses propres consignes, Éthique non : seules les premières
    vont à Claude, et son Word est fait de fiches."""
    import docx
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        tr = _environnement(tmp)
        racine = _annee(tmp)
        p = tr.Passerelle()
        p.ouvrir_annee(str(racine))
        p.lire_horaire_annee({})
        attendre(p._chantier)
        p.preparer_dossiers_annee()
        m = {x["court"]: x["consignes"] for x in p.etat_annee()["matieres"]}
        assert m == {"Psychologie": "Psychologie.md", "Terminologie": "Terminologie.md",
                     "Éthique et déontologie": "", "Droit": ""}
        p.lancer_annee({"modele": "large-v3"})
        attendre(p._chantier, 300)
        assert all(x["statut"] == "fait" for x in p._chantier.instantane()["taches"])

        for genre, attendu in (("notes", "Exemple refusé"), ("fiches", "pas de catégorie Lexique")):
            entrees = list(_entrees(tmp, genre).values())
            termino = [e for e in entrees if "Matière : Terminologie" in e]
            ethique = [e for e in entrees if "Matière : Approche" in e]
            assert termino and ethique, genre
            assert all("<consignes_matiere>" in e and attendu in e for e in termino), genre
            assert not any("<consignes_matiere>" in e for e in ethique), genre
        assert not any("<consignes_matiere>" in e for e in _entrees(tmp, "infos").values())

        def word(dossier: str, nom: str):
            return docx.Document(str(racine / dossier / f"{nom}.docx"))
        assert _cartes(word("Terminologie", "Terminologie - Fiches résumés"))
        assert not _cartes(word("Terminologie", "Terminologie - Infos importantes"))
        d = next(x["dossier"] for x in p.etat_annee()["matieres"] if x["court"].startswith("Éthique"))
        assert not _cartes(word(d, "Éthique et déontologie - Fiches résumés"))

        # « Refaire les Word » garde les fiches ; sans le fichier, mise en page commune.
        p.refaire_word_annee("")
        attendre(p._chantier)
        assert _cartes(word("Terminologie", "Terminologie - Fiches résumés"))
        (tr.CONSIGNES_ANNEE / tr.MATIERES / "Terminologie.md").unlink()
        p.refaire_word_annee("")
        attendre(p._chantier)
        assert not _cartes(word("Terminologie", "Terminologie - Fiches résumés"))


def test_seance_reclassee_signalee_une_fois():
    """Une séance reclassée dans une autre matière : l'avis (« Tout réécrire »)
    est donné une fois, pas à chaque passage ; elle n'est pas rajoutée."""
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        tr = _environnement(tmp)
        racine = _annee(tmp)
        p = tr.Passerelle()
        p.ouvrir_annee(str(racine))
        p.lire_horaire_annee({})
        attendre(p._chantier)
        p.preparer_dossiers_annee()
        p.lancer_annee({"modele": "large-v3"})
        attendre(p._chantier, 300)
        for e in p.etat_annee()["enregistrements"]:
            if e["nom"] in AUDIOS[:2]:                       # la séance de Psychologie du 8 septembre
                p.classer_audio_annee(e["relatif"], "Droit")
        avant = (racine / "Psycho" / "_Transcriptor" / "fiches.md").read_text("utf-8")
        avis = []
        for _ in range(2):
            p.lancer_annee({"modele": "large-v3"})
            attendre(p._chantier, 300)
            avis.append(sum("n'ont plus d'enregistrement ici" in r for r in p._chantier.remarques))
        assert avis == [1, 0], avis
        assert (racine / "Psycho" / "_Transcriptor" / "fiches.md").read_text("utf-8") == avant
        droit = suivi.EtatMatiere.charger(racine / "Droit" / "_Transcriptor", {}, {})
        assert "2026-09-08" in droit.fiches.seances
        # Reclassée ici : déjà dans les fiches, rien à refaire.
        for e in p.etat_annee()["enregistrements"]:
            if e["nom"] in AUDIOS[:2]:
                p.classer_audio_annee(e["relatif"], "Psychologie")
        p.lancer_annee({"modele": "large-v3", "matieres": ["Psychologie"]})
        attendre(p._chantier, 300)
        assert not p._chantier.instantane()["taches"], p._chantier.instantane()["taches"]


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
