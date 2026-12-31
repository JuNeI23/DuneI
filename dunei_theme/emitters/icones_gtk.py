"""Cible GTK — dossiers de Breeze à la teinte de DuneI (L3-29) et grandes icônes de dialogue (L4-18), pour les applications GTK.

KDE recolore lui-même ces images ; GTK ne recolore que les pictogrammes symboliques. Le démon de thème écrit donc les
dossiers et les dialogues déjà colorés, dans un thème d'icônes qui hérite du thème fixe [icons].gtk_theme.
"""

from __future__ import annotations

import re
from pathlib import Path

from ..color import to_hex

BREEZE = Path("/usr/share/icons/breeze-dark/places/64")
# Nom demandé par GTK = image de Breeze. GTK cherche un dossier ordinaire sous « inode-directory » ; un nom absent d'ici,
# comme folder-projects, retombe sur « folder ».
DOSSIERS = {n: n for n in ("folder", "folder-open", "folder-documents", "folder-download", "folder-music", "folder-pictures",
                           "folder-videos", "folder-publicshare", "folder-templates", "folder-remote", "user-home")}
DOSSIERS |= {"inode-directory": "folder", "user-desktop": "folder-desktop"}

# Icônes de dialogue = couleur sémantique des jetons ; le mot de passe ne signale aucun état et prend la couleur du texte.
DIALOGUES = {"dialog-information": "info", "dialog-question": "info", "dialog-warning": "warning", "dialog-error": "error",
             "dialog-password": None}


def dialogues(model: dict, icones: Path) -> dict[str, str]:
    """Grandes icônes de dialogue, aux couleurs du moment.

    Entrées : model — sortie de model.resolve ; icones — dossier des thèmes d'icônes installés.
    Sortie : {nom freedesktop: SVG plein}, sans les images absentes du dossier.
    Erreurs : KeyError si une couleur manque au modèle ; OSError ou UnicodeDecodeError si une image présente est illisible.
    Dépendances : color.to_hex, DIALOGUES, re.
    """
    dossier = icones / model["raw"]["icons"]["xdg_theme"] / "symbolic"
    return {n: re.sub(r"(\.ColorScheme-Text\{color:)#[0-9a-fA-F]+",
                      rf"\g<1>{to_hex(model['semantic'][c] if c else model['roles']['text-primary'])}", f.read_text(encoding="utf-8"))
            for n, c in DIALOGUES.items() if (f := dossier / f"{n}-fill-symbolic.svg").is_file()}


def emettre(model: dict, nom: str, icones: Path, breeze: Path = BREEZE) -> dict[str, str]:
    """Thème d'icônes des dossiers et des dialogues colorés.

    Entrées : model — sortie de model.resolve ; nom — nom du thème ; icones — dossier des thèmes d'icônes installés, où
             lire les dialogues ; breeze — dossier des images d'origine.
    Sortie : {chemin relatif au thème: contenu}, index.theme compris ; vide si Breeze n'a pas l'image « folder », et sans
             les autres images qui lui manquent.
    Erreurs : KeyError si [icons] est incomplet ; OSError ou UnicodeDecodeError si une image présente est illisible.
    Dépendances : color.to_hex, dialogues, DOSSIERS, re.
    """
    if not (breeze / "folder.svg").is_file():
        return {}
    noms, accent = model["raw"]["icons"], to_hex(model["accent"])
    herite = ",".join([noms["gtk_theme"], noms["xdg_theme"], *noms["xdg_inherits"]])
    return {"index.theme": f"[Icon Theme]\nName={nom}\nComment=Dossiers et dialogues à la teinte de DuneI\nInherits={herite}\n"
                           "Directories=dossiers,dialogues\n"
                           + "".join(f"\n[{d}]\nSize={t}\nMinSize=8\nMaxSize=512\nType=Scalable\n" for d, t in (("dossiers", 64), ("dialogues", 48))),
            **{f"dialogues/{n}.svg": svg for n, svg in dialogues(model, icones).items()},
            **{f"dossiers/{cible}.svg": re.sub(r"(\.ColorScheme-Accent\s*\{\s*color:\s*)#[0-9a-fA-F]+", rf"\g<1>{accent}",
                                               (breeze / f"{source}.svg").read_text(encoding="utf-8"))
               for cible, source in DOSSIERS.items() if (breeze / f"{source}.svg").is_file()}}
