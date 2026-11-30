"""Sorties du démon de thème : texte et destination de chaque cible, fusion de kdeglobals (L2-26)."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from .. import model as modele
from ..emitters import gtk, hyprland, kde, kitty, quickshell
from ..teintes import valides
from .etat import Chemins


@dataclass(frozen=True)
class Sortie:
    """Fichier à écrire pour une cible.

    Champs : cible — « coque », « hyprland », « kitty », « gtk3 », « gtk4 » ou « kde » ; chemin — destination ;
             texte — contenu complet.
    """

    cible: str
    chemin: Path
    texte: str


def _groupes(texte: str) -> list[tuple[str, list[str]]]:
    """Découpe un INI en groupes de lignes « clé=valeur » (commentaires et lignes vides ignorés).

    Entrée : texte — contenu INI. Sortie : [(en-tête « [x] », [lignes de clés])] dans l'ordre.
    Erreurs : aucune. Dépendances : aucune.
    """
    out: list[tuple[str, list[str]]] = []
    for ligne in texte.splitlines():
        if re.match(r"\s*\[.*\]\s*$", ligne):
            out.append((ligne.strip(), []))
        elif out and "=" in ligne and not ligne.lstrip().startswith(("#", ";")):
            out[-1][1].append(ligne)
    return out


def fusionner_ini(existant: str, ajout: str) -> str:
    """Fusionne les clés DuneI dans un INI de l'utilisateur sans toucher au reste.

    Entrées : existant — contenu actuel (peut être vide) ; ajout — contenu DuneI (groupes et clés).
    Sortie : le texte existant, où chaque clé de l'ajout remplace sa ligne dans son groupe ou, à défaut, est
             ajoutée en fin de groupe ; un groupe absent est ajouté en fin de fichier. Toute autre ligne
             (commentaires, ordre, autres groupes) reste identique au caractère près.
    Erreurs : aucune. Dépendances : re (pas de configparser, qui réécrit le fichier).
    """
    lignes = existant.splitlines()
    for entete, cles in _groupes(ajout):
        debut = next((i for i, l in enumerate(lignes) if l.strip() == entete), None)
        if debut is None:
            if lignes and lignes[-1].strip():
                lignes.append("")
            lignes += [entete] + cles
            continue
        fin = next((i for i in range(debut + 1, len(lignes)) if re.match(r"\s*\[.*\]\s*$", lignes[i])), len(lignes))
        for ligne in cles:
            nom = ligne.split("=", 1)[0].strip()
            pos = next((i for i in range(debut + 1, fin) if re.match(rf"\s*{re.escape(nom)}\s*=", lignes[i])), None)
            if pos is not None:
                lignes[pos] = ligne
                continue
            dernier = max([i for i in range(debut + 1, fin) if lignes[i].strip()], default=debut)
            lignes.insert(dernier + 1, ligne)
            fin += 1
    return "\n".join(lignes) + ("" if existant and not existant.endswith("\n") and lignes == existant.splitlines() else "\n")


def _lire(p: Path) -> str:
    """Contenu d'un fichier texte, vide s'il est absent ou illisible.

    Entrée : p — fichier. Sortie : son texte ou "". Erreurs : aucune. Dépendances : pathlib.
    """
    try:
        return p.read_text()
    except OSError:
        return ""


def calculer(data: dict, famille: str, moment: str, teinte: int, home: Path, xdg: Chemins,
             emplacement_gtk3: str) -> list[Sortie]:
    """Calcule en mémoire toutes les sorties pour l'état lu.

    Entrées : data — TOML brut ; famille, moment — thème actif ; teinte — teinte voulue ; home — dossier
              personnel (thèmes GTK3 sous .local/share/themes) ; xdg — chemins (le dossier de configuration est
              le parent de coque_dir) ; emplacement_gtk3 — « A » ou « B ».
    Sortie : six sorties (cibles coque, hyprland, kitty, gtk3, gtk4, kde), plus index.theme du thème GTK3
             tant qu'il manque. La coque est résolue au thème par défaut ; le reste, au thème actif.
    Erreurs : ValueError si la teinte n'est pas permise (rien n'est rendu) ; KeyError si le TOML est incomplet.
    Dépendances : teintes.valides, model, emitters, fusionner_ini.
    """
    if teinte not in valides(data):
        raise ValueError(f"teinte {teinte} non permise")
    conf = xdg.coque_dir.parent
    actif = modele.resolve(modele.theme_data(data, famille, moment), teinte)
    coque = modele.resolve(modele.theme_data(data, *modele.defaut(data)), teinte)
    gtk3 = home / ".local/share/themes" / f"DuneI-{emplacement_gtk3}"
    sorties = [
        Sortie("coque", xdg.coque_dir / "coque-tokens.json", quickshell.emit(coque)),
        Sortie("hyprland", conf / "hypr/generated/hyprland-tokens.lua", hyprland.emit(actif)),
        Sortie("kitty", conf / "kitty/dunei-couleurs.conf", kitty.emit(actif)),
        Sortie("gtk3", gtk3 / "gtk-3.0/gtk.css", gtk.emit_gtk3_theme(actif)),
        Sortie("gtk4", conf / "gtk-4.0/dunei.css", gtk.emit_gtk4(actif)),
        Sortie("kde", conf / "kdeglobals", fusionner_ini(_lire(conf / "kdeglobals"), kde.emit(actif))),
    ]
    if not (gtk3 / "index.theme").exists():
        nom = f"DuneI-{emplacement_gtk3}"
        sorties.append(Sortie("gtk3", gtk3 / "index.theme", "[Desktop Entry]\nType=X-GNOME-Metatheme\n"
                              f"Name={nom}\n\n[X-GNOME-Metatheme]\nGtkTheme={nom}\n"))
    return sorties
