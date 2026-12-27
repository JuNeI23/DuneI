"""Cible GTK — dossiers de Breeze à la teinte de DuneI, pour les applications GTK (L3-29).

KDE recolore lui-même ces images ; GTK ne recolore que les pictogrammes symboliques. Le démon de thème écrit donc les
dossiers déjà colorés, dans un thème d'icônes qui hérite du thème fixe [icons].gtk_theme.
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


def emettre(model: dict, nom: str, breeze: Path = BREEZE) -> dict[str, str]:
    """Thème d'icônes des dossiers colorés.

    Entrées : model — sortie de model.resolve ; nom — nom du thème ; breeze — dossier des images d'origine.
    Sortie : {chemin relatif au thème: contenu}, index.theme compris ; vide si Breeze n'a pas l'image « folder », et sans
             les autres images qui lui manquent.
    Erreurs : KeyError si [icons] est incomplet ; OSError ou UnicodeDecodeError si une image présente est illisible.
    Dépendances : color.to_hex, DOSSIERS, re.
    """
    if not (breeze / "folder.svg").is_file():
        return {}
    icones, accent = model["raw"]["icons"], to_hex(model["accent"])
    herite = ",".join([icones["gtk_theme"], icones["xdg_theme"], *icones["xdg_inherits"]])
    return {"index.theme": f"[Icon Theme]\nName={nom}\nComment=Dossiers à la teinte de DuneI\nInherits={herite}\n"
                           "Directories=dossiers\n\n[dossiers]\nSize=64\nMinSize=8\nMaxSize=512\nType=Scalable\n",
            **{f"dossiers/{cible}.svg": re.sub(r"(\.ColorScheme-Accent\s*\{\s*color:\s*)#[0-9a-fA-F]+", rf"\g<1>{accent}",
                                               (breeze / f"{source}.svg").read_text(encoding="utf-8"))
               for cible, source in DOSSIERS.items() if (breeze / f"{source}.svg").is_file()}}
