"""Miniatures de dossiers de Dolphin remises à la teinte courante (L3-12).

L'image d'un dossier à miniatures est dessinée par un processus de vignettes de KDE, qui garde la palette de son démarrage.
Il faut donc l'arrêter, puis faire recharger la vue ; Dolphin en relance un neuf, à la bonne teinte.
"""

from __future__ import annotations

import os
import re
import shutil
import signal
import subprocess
import time
from pathlib import Path

GREFFON = b"/kf6/kio/thumbnail.so"
DELAI_COMMANDE = 5  # secondes accordées à chaque appel D-Bus
# Pause avant chaque rechargement. Dolphin croit encore vivants les processus arrêtés : le premier rechargement les lui fait
# écarter, au prix d'une miniature perdue par processus, et le second les redessine toutes (éprouvé huit fois sur huit).
PAUSES = (0.3, 0.7)


def pids_vignettes(proc: Path = Path("/proc")) -> list[int]:
    """Processus de vignettes de KDE de l'utilisateur courant.

    Entrée : proc — racine des processus. Sortie : pid dont la ligne de commande charge le greffon thumbnail.so.
    Erreurs : aucune (processus disparu ou illisible ignoré). Dépendances : /proc, os.getuid.
    """
    out = []
    for p in proc.iterdir():
        try:
            if p.name.isdigit() and p.stat().st_uid == os.getuid() and GREFFON in (p / "cmdline").read_bytes():
                out.append(int(p.name))
        except OSError:
            pass
    return out


def rafraichir(journal=print, executer=subprocess.run, lister=pids_vignettes, signaler=os.kill, dormir=time.sleep) -> int:
    """Redessine les dossiers à miniatures de chaque fenêtre Dolphin ouverte ; ne fait rien si aucune ne l'est.

    Entrées : journal — fonction de notes ; executer — appel de commande ; lister — pid des vignettes ; signaler — envoi de
              signal ; dormir — pause. Seul l'onglet visible de chaque fenêtre est rechargé.
    Sortie : nombre de fenêtres rechargées. Erreurs : aucune ; un échec est noté, jamais fatal.
    Dépendances : gdbus (absent : rien n'est fait), pids_vignettes, PAUSES.
    """
    def gdbus(*mots: str) -> str:
        """Appelle gdbus sur le bus de session.

        Entrée : mots — commande et arguments. Sortie : sa sortie standard. Erreurs : OSError, SubprocessError.
        Dépendances : executer.
        """
        return executer(["gdbus", mots[0], "--session", *mots[1:]], capture_output=True, text=True, check=True,
                        timeout=DELAI_COMMANDE).stdout

    if not shutil.which("gdbus"):
        return 0
    try:
        noms = re.findall(r"org\.kde\.dolphin-\d+", gdbus("call", "--dest", "org.freedesktop.DBus", "--object-path",
                          "/org/freedesktop/DBus", "--method", "org.freedesktop.DBus.ListNames"))
        fenetres = [(nom, f) for nom in noms
                    for f in re.findall(r"node (Dolphin_\d+)", gdbus("introspect", "--dest", nom, "--object-path", "/dolphin"))]
        if not fenetres:
            return 0
        for pid in lister():
            try:
                signaler(pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
        for pause in PAUSES:
            dormir(pause)
            for nom, f in fenetres:
                gdbus("call", "--dest", nom, "--object-path", f"/dolphin/{f}", "--method",
                      "org.kde.KMainWindow.activateAction", "view_redisplay")
    except (OSError, subprocess.SubprocessError) as err:
        journal(f"miniatures de Dolphin non rafraîchies : {err}")
        return 0
    return len(fenetres)
