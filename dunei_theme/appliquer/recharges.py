"""Rechargements ordonnés des applications après une écriture de sorties (L2-26)."""

from __future__ import annotations

import os
import shutil
import signal
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

SCHEMA = "org.gnome.desktop.interface"
MOUVEMENT = ("org.gnome.desktop.a11y.interface", "reduced-motion")
COMMS_KITTY = ("kitty", ".kitty-wrapped")
DELAI_COMMANDE = 10  # secondes accordées à chaque commande de rechargement : une commande figée ne bloque pas le tour


@dataclass(frozen=True)
class Etape:
    """Étape de rechargement : nom, outil requis (« » si aucun) et action à exécuter."""

    nom: str
    outil: str
    commande: Callable[[], None]


def pids_kitty() -> list[int]:
    """Processus kitty de l'utilisateur courant.

    Entrées : aucune. Sortie : pid dont /proc/<pid>/comm vaut « kitty » ou « .kitty-wrapped ».
    Erreurs : aucune (processus disparu ou illisible ignoré). Dépendances : /proc, os.getuid.
    """
    out = []
    for p in Path("/proc").iterdir():
        try:
            if p.name.isdigit() and p.stat().st_uid == os.getuid() and (p / "comm").read_text().strip() in COMMS_KITTY:
                out.append(int(p.name))
        except OSError:
            pass
    return out


def recharger(changees: set[str], moment: str, emplacement_gtk3: str, icones: str = "", executer=subprocess.run,
              journal=print, lister_kitty=pids_kitty, signaler=os.kill, delai: float = DELAI_COMMANDE) -> list[str]:
    """Recharge les applications dont une sortie a changé, dans l'ordre imposé.

    Entrées : changees — cibles écrites (hyprland, gtk3, gtk4, kde, kitty, icones, …) ; moment — « jour » (clair) ou
              tout autre (sombre) ; emplacement_gtk3 — « A » ou « B » ;
              icones — thème d'icônes GTK à désigner, vide pour laisser l'actuel ; executer — appel de commande (défaut
              subprocess.run) ; journal — fonction de notes ; lister_kitty — pid kitty ; signaler — envoi de
              signal (défaut os.kill) ; delai — secondes accordées à chaque commande (défaut DELAI_COMMANDE, 10 s).
    Sortie : noms des étapes exécutées, dans l'ordre : hyprland, gtk3, icones, color-scheme, pulsation, kde, kitty.
             color-scheme n'est exécutée que si la valeur lue diffère ; rien n'est lancé si changees est vide.
    Erreurs : aucune ; un outil absent saute l'étape (notée), un échec est noté, jamais fatal ; une commande qui
    dépasse le délai est tuée (subprocess.TimeoutExpired, une SubprocessError) : l'étape est notée échouée et
    passée, la suivante a lieu.
    Dépendances : shutil.which, time.sleep, gsettings, hyprctl, gdbus.
    """
    def lancer(*cmd) -> str:
        """Exécute une commande.

        Entrée : cmd — mots de la commande. Sortie : sa sortie standard, sans blancs de bord.
        Erreurs : CalledProcessError, TimeoutExpired (au-delà de delai) ou OSError si la commande échoue.
        Dépendances : executer.
        """
        return executer(list(cmd), capture_output=True, text=True, check=True,
                       timeout=delai).stdout.strip()

    def schema() -> None:
        """Pose color-scheme selon le moment, si la valeur lue diffère.

        Entrées : aucune (moment, via la fermeture). Sortie : aucune ; « color-scheme » est ajouté à actives
        si la valeur a été posée. Erreurs : celles de lancer. Dépendances : lancer, gsettings.
        """
        voulu = "prefer-light" if moment == "jour" else "prefer-dark"
        if voulu not in lancer("gsettings", "get", SCHEMA, "color-scheme"):
            lancer("gsettings", "set", SCHEMA, "color-scheme", voulu)
            actives.append("color-scheme")

    def pulsation() -> None:
        """Bascule reduced-motion (énumération « no-preference » | « reduce », guillemets GVariant retirés), attend 100 ms, rend la valeur lue (même si la bascule échoue).

        Entrées : aucune. Sortie : aucune. Erreurs : celles de lancer, après la restauration.
        Dépendances : lancer, time.sleep, gsettings.
        """
        avant = lancer("gsettings", "get", *MOUVEMENT).strip("'\"")
        try:
            lancer("gsettings", "set", *MOUVEMENT, "reduce" if avant == "no-preference" else "no-preference")
            time.sleep(0.1)
        finally:
            lancer("gsettings", "set", *MOUVEMENT, avant)

    def signal_kitty() -> None:
        """Envoie SIGUSR1 à chaque kitty de l'utilisateur.

        Entrées : aucune. Sortie : aucune. Erreurs : OSError de signaler. Dépendances : lister_kitty, signaler.
        """
        for pid in lister_kitty():
            signaler(pid, signal.SIGUSR1)

    etapes = [(("hyprland" in changees), Etape("hyprland", "hyprctl", lambda: lancer("hyprctl", "reload", "config-only"))),
              ("gtk3" in changees, Etape("gtk3", "gsettings", lambda: lancer(
                  "gsettings", "set", SCHEMA, "gtk-theme", f"DuneI-{emplacement_gtk3}"))),
              (icones and changees & {"gtk3", "icones"}, Etape("icones", "gsettings", lambda: lancer(
                  "gsettings", "set", SCHEMA, "icon-theme", icones))),
              (bool(changees), Etape("color-scheme", "gsettings", schema)),
              ("gtk4" in changees, Etape("pulsation", "gsettings", pulsation)),
              ("kde" in changees, Etape("kde", "gdbus", lambda: lancer(
                  "gdbus", "emit", "--session", "--object-path", "/KGlobalSettings", "--signal",
                  "org.kde.KGlobalSettings.notifyChange", "0", "0"))),
              ("kitty" in changees, Etape("kitty", "", signal_kitty))]
    actives: list[str] = []
    for voulue, e in etapes:
        if not voulue:
            continue
        if e.outil and not shutil.which(e.outil):
            journal(f"étape {e.nom} sautée : {e.outil} absent")
            continue
        try:
            e.commande()
        except (OSError, subprocess.SubprocessError) as err:
            journal(f"étape {e.nom} échouée : {err}")
            continue
        if e.nom != "color-scheme":
            actives.append(e.nom)
    return actives
