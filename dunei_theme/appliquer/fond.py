"""Décision des couleurs du fond : pure, sans accès disque (L2-26, L4-11)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

from ..reglage import INTENSITE, Reglage


class ExtractionImpossible(Exception):
    """Extraction de la teinte d'une image en échec (image illisible, Pillow ou numpy absents)."""


@dataclass
class Decision:
    """Résultat de decider.

    Champs : reglage_a_ecrire — réglage à écrire dans theme.json (None : rien) ; proposition — proposition à
    écrire (None : rien) ; effacer_proposition — supprimer proposition.json ; memoire — mémoire des réglages
    complète après décision, {cle: {"teinte": h, "intensite"?, "gris"?, "chemin": chemin ou None, "extraite"?}} ;
    extraite — teinte extraite de l'image du fond courant (None : pas d'image, ou image illisible).
    """

    reglage_a_ecrire: Reglage | None = None
    proposition: dict | None = None
    effacer_proposition: bool = False
    memoire: dict = field(default_factory=dict)
    extraite: int | None = None


def _reglage(brut: dict, teinte: int) -> Reglage:
    """Réglage d'une entrée de la mémoire ou de theme.json, sans contrôle : l'appelant a déjà validé ses valeurs.

    Entrées : brut — objet lu ; teinte — teinte qui vaut quand il n'en porte pas. Sortie : Reglage ; une clé absente
    prend son défaut (« vive », gris qui suivent l'accent). Erreurs : aucune. Dépendances : reglage.
    """
    return Reglage(brut.get("teinte", teinte), brut.get("intensite", INTENSITE), brut.get("gris"))


def _extraite(cle: str, image: str | None, entree: dict, proposition: dict | None,
              extraire: Callable[[str], tuple[int, bool]]) -> int | None:
    """Teinte extraite de l'image d'un fond connu ou en attente de réponse, relue de l'image en dernier recours.

    Entrées : cle, image, proposition, extraire — voir decider ; entree — entrée du fond dans la mémoire, ou {}.
    Sortie : la teinte rangée avec le fond, sinon celle de sa proposition, sinon celle de l'image ; None pour la clé
    « theme », qui n'a pas d'image, et quand l'extraction échoue : le réglage du fond reste valable sans elle.
    Erreurs : aucune. Dépendances : ExtractionImpossible.
    """
    if cle == "theme":
        return None
    for source, nom in ((entree, "extraite"),
                        (proposition if proposition and proposition.get("empreinte") == cle else {}, "teinte")):
        if source.get(nom) is not None:
            return source[nom]
    try:
        return extraire(image)[0]
    except ExtractionImpossible:
        return None


def decider(cle: str | None, image: str | None, reglage: Reglage, reglage_theme: Reglage, theme_change: bool,
            theme_avant: dict | None, theme_maintenant: dict, memoire: dict, proposition: dict | None,
            applique: dict, extraire: Callable[[str], tuple[int, bool]]) -> Decision:
    """Décide ce que le fond courant impose, sans effet de bord.

    Entrées : cle — clé du fond (None : inconnu) ; image — chemin de l'image ; reglage — réglage en vigueur ;
    reglage_theme — réglage par défaut (teinte theme.hue de tokens.toml), celui de la clé « theme » ; theme_change —
    theme.json réécrit depuis la dernière application ; theme_avant — theme.json enregistré alors (None au premier
    tour) ; theme_maintenant — theme.json actuel ; memoire — teintes.json ; proposition — proposition en attente ;
    applique — applique.json ; extraire — image -> (teinte recalée, achromatique).
    Sortie : Decision. Erreurs : ExtractionImpossible, seulement pour un fond nouveau et inconnu.
    Règles : 1 fond inconnu, rien ; 2 fond changé, réglage connu écrit ou proposition faite ; 3 réponse à la
    proposition (réécriture sans bascule famille ou moment, ou réglage changé) ; 4 réglage rangé sous le fond. La
    teinte extraite accompagne l'entrée du fond : une entrée antérieure à L4-11 la reçoit au retour de son fond.
    Dépendances : _reglage, _extraite.
    """
    mem = dict(memoire)
    if cle is None:
        return Decision(memoire=mem)
    entree = mem.get(cle, {})
    connu = _reglage(entree, reglage_theme.teinte) if entree or cle == "theme" else None
    if connu is None and cle != applique.get("fond"):
        t, achro = extraire(image)
        return Decision(None, {"image": image, "empreinte": cle, "teinte": t, "achromatique": achro}, False, mem, t)
    extraite = _extraite(cle, image, entree, proposition, extraire)
    ajout = {} if extraite is None else {"extraite": extraite}
    if cle != applique.get("fond"):
        if entree:
            mem[cle] = {**entree, **ajout}
        return Decision(None if connu == reglage else connu, None, True, mem, extraite)
    rangee = {**reglage.dict(), "chemin": image, **ajout}
    if proposition and proposition.get("empreinte") == cle:
        avant = theme_avant or theme_maintenant
        meme_etat = all(avant.get(k) == theme_maintenant.get(k) for k in ("famille", "moment"))
        if theme_change and (meme_etat or _reglage(avant, reglage_theme.teinte) != reglage):
            mem[cle] = rangee
            return Decision(None, None, True, mem, extraite)
        return Decision(memoire=mem, extraite=extraite)
    mem[cle] = rangee
    return Decision(memoire=mem, extraite=extraite)
