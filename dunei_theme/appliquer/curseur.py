"""Curseur du moment : lien DuneI-Curseurs repointé et curseur d'Hyprland rechargé (L2-43, D400)."""

from __future__ import annotations

import os
import shutil
import subprocess
import time
from pathlib import Path

LIEN = "DuneI-Curseurs"  # nom stable des variables de session (config/uwsm/env.d/dunei-curseurs), comme curseurs.toml
TAILLE = 24              # taille logique du curseur, comme curseurs.toml
DELAI = 10               # secondes accordées à hyprctl et à gsettings
SCHEMA = ("org.gnome.desktop.interface", "cursor-theme")  # clé GSettings du thème de curseurs, lue par GTK
MARQUE = "curseur-vague"  # témoin posé par la vague de la coque (EtatVague), sous le dossier d'état de dunei
FRAICHEUR = 10            # secondes au-delà desquelles un témoin oublié par la coque ne diffère plus rien


def nom_theme(moment: str) -> str:
    """Thème de curseurs d'un moment.

    Entrée : moment — « jour » (clair) ou tout autre (sombre), comme recharger.
    Sortie : « DuneI-Curseurs-Jour » ou « DuneI-Curseurs-Nuit ». Erreurs : aucune. Dépendances : LIEN.
    """
    return f"{LIEN}-{'Jour' if moment == 'jour' else 'Nuit'}"


def differe(marque: Path | None, moment: str, maintenant=time.time) -> bool:
    """Dit si la vague de la coque se charge de montrer le curseur de ce moment.

    Entrées : marque — fichier témoin (None : aucun) ; moment — moment appliqué ; maintenant — horloge (secondes).
    Sortie : vrai si le témoin existe, nomme ce moment et date de moins de FRAICHEUR secondes.
    Erreurs : aucune levée (témoin illisible : faux). Dépendances : FRAICHEUR.
    """
    try:
        return (marque is not None and marque.read_text(encoding="utf-8").strip() == moment
                and maintenant() - marque.stat().st_mtime < FRAICHEUR)
    except OSError:
        return False


def _afficher(nom: str, recharger: bool, executer, journal) -> None:
    """Change le curseur visible : hyprctl setcursor si recharger, puis cursor-theme dans GSettings s'il diffère.

    Entrées : nom — thème réel ; recharger — vrai pour recharger Hyprland ; executer, journal — comme aligner_curseur.
    Sortie : aucune. Erreurs : aucune levée ; outil absent ou en échec noté au journal.
    Dépendances : shutil.which, hyprctl, gsettings, TAILLE, DELAI, SCHEMA.
    """
    def lancer(*cmd: str) -> str:
        """Exécute une commande sous délai.

        Entrée : cmd — mots de la commande. Sortie : sa sortie standard, sans blancs de bord.
        Erreurs : OSError, subprocess.SubprocessError (échec ou délai dépassé). Dépendances : executer, DELAI.
        """
        return executer(list(cmd), capture_output=True, text=True, check=True, timeout=DELAI).stdout.strip()

    for outil, utile, etape in (("hyprctl", recharger, lambda: lancer("hyprctl", "setcursor", nom, str(TAILLE))),
                                ("gsettings", True, lambda: lancer("gsettings", "get", *SCHEMA) != f"'{nom}'"
                                 and lancer("gsettings", "set", *SCHEMA, nom))):
        if not utile:
            continue
        if not shutil.which(outil):
            journal(f"curseur : {outil} absent, étape sautée")
            continue
        try:
            etape()
        except (OSError, subprocess.SubprocessError) as err:
            journal(f"curseur : {outil} a échoué : {err}")


def aligner_curseur(moment: str, icons: Path, marque: Path | None = None, executer=subprocess.run,
                    journal=print) -> bool:
    """Repointe le lien DuneI-Curseurs vers le thème du moment, recharge le curseur d'Hyprland et le déclare à GTK.

    Entrées : moment — moment appliqué ; icons — dossier des thèmes (XDG_DATA_HOME/icons) ; marque — témoin de la
              vague (voir differe) : s'il vise ce moment, seul le lien change, la coque montre le nouveau curseur au
              passage de l'onde (montrer) ; executer — appel de commande (défaut subprocess.run) ; journal — notes.
    Sortie : True si le lien a été repointé, False s'il l'était déjà ou si rien n'a pu être fait.
    Effets : le lien est remplacé d'un bloc (lien temporaire renommé) : un client qui le lit à cet instant trouve
             l'ancien thème ou le nouveau, jamais rien. hyprctl setcursor reçoit alors le nom réel du thème : Hyprland
             recharge son curseur. À chaque appel, la clé GSettings cursor-theme reçoit ce nom réel si elle en diffère
             (Hyprland 0.57 ne l'y recopie pas, malgré cursor:sync_gsettings_theme) : GTK voit la valeur changer et suit.
    Erreurs : aucune levée ; thème non installé, lien remplacé par un fichier ou un dossier, hyprctl ou gsettings
              absents ou en échec sont notés au journal.
    Dépendances : os, differe, _afficher, nom_theme, LIEN.
    """
    nom, lien = nom_theme(moment), icons / LIEN
    if not (icons / nom / "manifest.hl").is_file():
        journal(f"curseur : {nom} n'est pas installé sous {icons} (lancer make install)")
        return False
    if lien.exists() and not lien.is_symlink():
        journal(f"curseur : {lien} n'est pas un lien, laissé tel quel")
        return False

    repointe = not (lien.is_symlink() and os.readlink(lien) == nom)
    if repointe:
        tmp = icons / f".{LIEN}.tmp"
        try:
            tmp.unlink(missing_ok=True)
            tmp.symlink_to(nom)
            os.replace(tmp, lien)
        except OSError as err:
            journal(f"curseur : lien {lien} non repointé : {err}")
            return False
    if not differe(marque, moment):
        _afficher(nom, repointe, executer, journal)
    return repointe


def montrer(moment: str, marque: Path | None, executer=subprocess.run, journal=print) -> None:
    """Change le curseur visible au passage de la vague, puis retire le témoin (dunei-theme-appliquer --curseur).

    Entrées : moment — moment visé par la vague ; marque — témoin à retirer ; executer, journal — comme aligner_curseur.
    Sortie : aucune. Erreurs : aucune levée. Dépendances : _afficher, nom_theme.
    """
    _afficher(nom_theme(moment), True, executer, journal)
    if marque is not None:
        marque.unlink(missing_ok=True)
