"""Thèmes de Code - OSS relus après une bascule entre jour et nuit (L3-25).

Code garde en mémoire un thème déjà chargé et ne surveille que celui qu'il affiche. Réécrit pendant qu'il était inactif, un
thème reviendrait donc à l'ancienne teinte : un changement de date du fichier, une fois la bascule faite, le lui fait relire.
"""

from __future__ import annotations

import os
import time
from pathlib import Path

PAUSES = (0.3, 0.7)  # secondes avant chaque passage : le premier suit la bascule de Code, le second rattrape un Code occupé


def redater(themes: Path, dormir=time.sleep) -> None:
    """Redate les thèmes de l'extension, une fois par pause, sans en changer le contenu.

    Entrées : themes — dossier des thèmes de l'extension ; dormir — pause, qui rend vrai pour abandonner la suite.
    Sortie : aucune, et aucune attente sans thème.
    Erreurs : aucune (fichier disparu ou refusé ignoré). Dépendances : os.utime, PAUSES.
    """
    fichiers = list(themes.glob("*.json"))
    for pause in PAUSES if fichiers else ():
        if dormir(pause):
            return
        for f in fichiers:
            try:
                os.utime(f)
            except OSError:
                pass
