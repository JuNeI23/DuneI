"""Curseur du moment : lien DuneI-Curseurs repointé et curseur d'Hyprland rechargé (L2-43, D400)."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

LIEN = "DuneI-Curseurs"  # nom stable des variables de session (config/uwsm/env.d/dunei-curseurs), comme curseurs.toml
TAILLE = 24              # taille logique du curseur, comme curseurs.toml
DELAI = 10               # secondes accordées à hyprctl


def nom_theme(moment: str) -> str:
    """Thème de curseurs d'un moment.

    Entrée : moment — « jour » (clair) ou tout autre (sombre), comme recharger.
    Sortie : « DuneI-Curseurs-Jour » ou « DuneI-Curseurs-Nuit ». Erreurs : aucune. Dépendances : LIEN.
    """
    return f"{LIEN}-{'Jour' if moment == 'jour' else 'Nuit'}"


def aligner_curseur(moment: str, icons: Path, executer=subprocess.run, journal=print) -> bool:
    """Repointe le lien DuneI-Curseurs vers le thème du moment, puis recharge le curseur d'Hyprland.

    Entrées : moment — moment appliqué ; icons — dossier des thèmes (XDG_DATA_HOME/icons) ; executer — appel de
              commande (défaut subprocess.run) ; journal — fonction de notes.
    Sortie : True si le lien a été repointé, False s'il l'était déjà ou si rien n'a pu être fait.
    Effets : le lien est remplacé d'un bloc (lien temporaire renommé) : un client qui le lit à cet instant trouve
             l'ancien thème ou le nouveau, jamais rien. hyprctl setcursor reçoit le nom réel du thème : Hyprland
             recharge son curseur et, par cursor:sync_gsettings_theme, écrit ce nom dans GSettings, ce que GTK suit.
    Erreurs : aucune levée ; thème non installé, lien remplacé par un fichier ou un dossier, hyprctl absent ou en
              échec sont notés au journal.
    Dépendances : os, shutil.which, hyprctl, nom_theme, LIEN, TAILLE, DELAI.
    """
    nom, lien = nom_theme(moment), icons / LIEN
    if not (icons / nom / "manifest.hl").is_file():
        journal(f"curseur : {nom} n'est pas installé sous {icons} (lancer make install)")
        return False
    if lien.is_symlink() and os.readlink(lien) == nom:
        return False
    if lien.exists() and not lien.is_symlink():
        journal(f"curseur : {lien} n'est pas un lien, laissé tel quel")
        return False
    tmp = icons / f".{LIEN}.tmp"
    tmp.unlink(missing_ok=True)
    tmp.symlink_to(nom)
    os.replace(tmp, lien)
    if not shutil.which("hyprctl"):
        journal("curseur : hyprctl absent, le curseur affiché change à la prochaine session")
        return True
    try:
        executer(["hyprctl", "setcursor", nom, str(TAILLE)], capture_output=True, text=True, check=True, timeout=DELAI)
    except (OSError, subprocess.SubprocessError) as err:
        journal(f"curseur : hyprctl setcursor {nom} a échoué : {err}")
    return True
