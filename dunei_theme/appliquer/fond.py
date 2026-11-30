"""Décision de la teinte du fond : pure, sans accès disque (L2-26)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable


@dataclass
class Decision:
    """Résultat de decider.

    Champs : teinte_a_ecrire — teinte à écrire dans theme.json (None : rien) ; proposition — proposition à
    écrire (None : rien) ; effacer_proposition — supprimer proposition.json ; memoire — mémoire des teintes
    complète après décision, {cle: {"teinte": h, "chemin": chemin ou None}}.
    """

    teinte_a_ecrire: int | None = None
    proposition: dict | None = None
    effacer_proposition: bool = False
    memoire: dict = field(default_factory=dict)


def decider(cle: str | None, image: str | None, teinte: int, teinte_theme: int, theme_change: bool,
            theme_avant: dict | None, theme_maintenant: dict, memoire: dict, proposition: dict | None,
            applique: dict, extraire: Callable[[str], tuple[int, bool]]) -> Decision:
    """Décide ce que le fond courant impose, sans effet de bord.

    Entrées : cle — clé du fond (None : inconnu) ; image — chemin de l'image ; teinte — teinte en vigueur ;
    teinte_theme — theme.hue de tokens.toml (teinte par défaut de la clé « theme ») ; theme_change — theme.json
    réécrit depuis la dernière application ; theme_avant — theme.json enregistré alors (None au premier tour) ;
    theme_maintenant — theme.json actuel ; memoire — teintes.json ; proposition — proposition en attente ;
    applique — applique.json ; extraire — image -> (teinte recalée, achromatique).
    Sortie : Decision. Erreurs : celles de extraire, seulement pour un fond nouveau et inconnu.
    Règles : 1 fond inconnu, rien ; 2 fond changé, teinte connue écrite ou proposition faite ; 3 réponse à la
    proposition (réécriture sans bascule famille ou moment, ou teinte changée) ; 4 teinte rangée sous le fond.
    Dépendances : aucune.
    """
    mem = dict(memoire)
    if cle is None:
        return Decision(memoire=mem)
    connue = mem.get(cle, {}).get("teinte", teinte_theme if cle == "theme" else None)
    if cle != applique.get("fond"):
        if connue is not None:
            return Decision(None if connue == teinte else connue, None, True, mem)
        t, achro = extraire(image)
        return Decision(None, {"image": image, "empreinte": cle, "teinte": t, "achromatique": achro}, False, mem)
    rangee = {"teinte": teinte, "chemin": image}
    if proposition and proposition.get("empreinte") == cle:
        avant = theme_avant or theme_maintenant
        meme_etat = all(avant.get(k) == theme_maintenant.get(k) for k in ("famille", "moment"))
        teinte_changee = avant.get("teinte", teinte_theme) != teinte
        if theme_change and (meme_etat or teinte_changee):
            mem[cle] = rangee
            return Decision(None, None, True, mem)
        return Decision(memoire=mem)
    if connue != teinte or cle not in mem:
        mem[cle] = rangee
    return Decision(memoire=mem)
