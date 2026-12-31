"""Sorties du démon de thème : texte et destination de chaque cible, fusion de kdeglobals (L2-26)."""

from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

from .. import model as modele
from ..emitters import code, gtk, hyprland, icones_gtk, kde, kitty, quickshell, syntaxe
from ..reglage import Reglage, depuis
from .etat import Chemins


@dataclass(frozen=True)
class Sortie:
    """Fichier à écrire pour une cible.

    Champs : cible — « coque », « hyprland », « kitty », « gtk3 », « gtk4 », « kde », « code », « icones » ou
             « editeur » ; chemin — destination ;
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
    Erreurs : aucune. Dépendances : re (pas de configparser, qui réécrit le fichier). Les fins de ligne
             (CRLF compris) des lignes conservées sont gardées telles quelles.
    """
    lignes = existant.splitlines(keepends=True)

    def eol(i: int) -> str:
        """Fin de ligne à employer près de la ligne i : la sienne, sinon la première du fichier, sinon « \\n »."""
        for l in (lignes[i:i + 1] if i >= 0 else []) + lignes:
            if l.endswith("\r\n"):
                return "\r\n"
            if l.endswith(("\n", "\r")):
                return l[-1]
        return "\n"

    def entete_de(l: str) -> bool:
        """Vrai si la ligne est un en-tête de groupe."""
        return re.match(r"\s*\[.*\]\s*$", l) is not None

    def inserer(i: int, ligne: str) -> None:
        """Insère une ligne à la position i, avec la fin de ligne du voisin (la précédente est complétée)."""
        fin = eol(i - 1)
        if i and not lignes[i - 1].endswith(("\n", "\r")):
            lignes[i - 1] += fin
        lignes.insert(i, ligne + fin)

    for entete, cles in _groupes(ajout):
        debut = next((i for i, l in enumerate(lignes) if l.strip() == entete), None)
        if debut is None:
            if lignes and lignes[-1].strip():
                inserer(len(lignes), "")
            for l in [entete] + cles:
                inserer(len(lignes), l)
            continue
        fin = next((i for i in range(debut + 1, len(lignes)) if entete_de(lignes[i])), len(lignes))
        for ligne in cles:
            nom = ligne.split("=", 1)[0].strip()
            pos = next((i for i in range(debut + 1, fin) if re.match(rf"\s*{re.escape(nom)}\s*=", lignes[i])), None)
            if pos is not None:
                lignes[pos] = ligne + (lignes[pos][len(lignes[pos].rstrip("\r\n")):] or "")
                continue
            dernier = max([i for i in range(debut + 1, fin) if lignes[i].strip()], default=debut)
            inserer(dernier + 1, ligne)
            fin += 1
    return "".join(lignes)


def _lire(p: Path) -> str:
    """Contenu d'un fichier texte, vide s'il est absent ou illisible.

    Entrée : p — fichier. Sortie : son texte, fins de ligne intactes, ou "". Erreurs : aucune. Dépendances : pathlib.
    """
    try:
        with p.open(newline="") as f:
            return f.read()
    except OSError:
        return ""


def theme_icones(data: dict, emplacement: str) -> str:
    """Nom du thème d'icônes GTK d'un emplacement.

    Entrées : data — TOML brut ; emplacement — « A » ou « B ». Sortie : le nom, par exemple « DuneI-GTK-A ».
    Erreurs : KeyError si [icons].gtk_theme manque. Dépendances : aucune.
    """
    return f"{data['icons']['gtk_theme']}-{emplacement}"


def editeur(data: dict, reglages: Iterable[Reglage], xdg: Chemins) -> tuple[list[Sortie], list[Path]]:
    """Thèmes de coloration de KWrite des réglages particuliers retenus par les fonds d'écran (L4-11).

    Entrées : data — TOML brut ; reglages — réglage en vigueur et ceux de la mémoire ; xdg — chemins.
    Sortie : (sorties de cible « editeur », fichiers du service qui ne servent plus) ; rien tant que make install n'a pas
             créé le dossier. Erreurs : celles de syntaxe.particuliers. Dépendances : emitters.syntaxe.
    """
    dossier = xdg.data_dir.joinpath(*syntaxe.DOSSIER)
    if not dossier.is_dir():
        return [], []
    voulus = syntaxe.particuliers(data, reglages)
    return ([Sortie("editeur", dossier / n, t) for n, t in voulus.items()],
            [p for p in dossier.glob(f"{syntaxe.PREFIXE_FOND}*.theme") if p.name not in voulus])


def calculer(data: dict, famille: str, moment: str, reglage: Reglage, xdg: Chemins,
             emplacement_gtk3: str) -> list[Sortie]:
    """Calcule en mémoire toutes les sorties pour l'état lu.

    Entrées : data — TOML brut ; famille, moment — thème actif ; reglage — accent, intensité et gris voulus ; xdg — chemins (le dossier
              de configuration est le parent de coque_dir ; les thèmes GTK3 sont sous data_dir/themes) ; emplacement_gtk3 — « A » ou « B ».
    Sortie : six sorties (cibles coque, hyprland, kitty, gtk3, gtk4, kde), plus index.theme du thème GTK3
             tant qu'il manque, les thèmes de Code - OSS (cible code, aucun sans son extension), et les fichiers du thème d'icônes GTK du même emplacement (cible icones, aucune sans
             Breeze). La coque est résolue au thème par défaut ; le reste, au thème actif.
    Erreurs : ValueError si une valeur du réglage est inconnue (rien n'est rendu) ; KeyError si le TOML est incomplet.
    Dépendances : reglage.depuis, model, emitters, fusionner_ini, theme_icones.
    """
    depuis(reglage.dict(), data)  # refuse une valeur inconnue avant tout calcul
    conf = xdg.coque_dir.parent
    actif = modele.resolve(modele.theme_data(data, famille, moment), *reglage)
    coque = modele.resolve(modele.theme_data(data, *modele.defaut(data)), *reglage)
    gtk3 = xdg.data_dir / "themes" / f"DuneI-{emplacement_gtk3}"
    sorties = [
        Sortie("coque", xdg.coque_dir / "coque-tokens.json", quickshell.emit(coque)),
        Sortie("hyprland", conf / "hypr/generated/hyprland-tokens.lua", hyprland.emit(actif)),
        Sortie("kitty", conf / "kitty/dunei-couleurs.conf", kitty.emit(actif)),
        Sortie("gtk3", gtk3 / "gtk-3.0/gtk.css", gtk.emit_gtk3_theme(actif)),
        Sortie("gtk4", conf / "gtk-4.0/dunei.css", gtk.emit_gtk4(actif)),
        Sortie("kde", conf / "kdeglobals", fusionner_ini(_lire(conf / "kdeglobals"), kde.emit(actif))),
    ]
    if xdg.code.is_dir():
        sorties += [Sortie("code", xdg.code / f"{m}.json", t) for m, t in code.jeu(data, famille, *reglage).items()]
    if not (gtk3 / "index.theme").exists():
        nom = f"DuneI-{emplacement_gtk3}"
        sorties.append(Sortie("gtk3", gtk3 / "index.theme", "[Desktop Entry]\nType=X-GNOME-Metatheme\n"
                              f"Name={nom}\n\n[X-GNOME-Metatheme]\nGtkTheme={nom}\n"))
    nom = theme_icones(data, emplacement_gtk3)
    return sorties + [Sortie("icones", xdg.data_dir / "icons" / nom / rel, texte)
                      for rel, texte in icones_gtk.emettre(actif, nom, xdg.data_dir / "icons").items()]
