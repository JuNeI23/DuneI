"""Cible kitty — couleurs du terminal, incluses par la configuration de l'utilisateur (L2-26).

Seules six clés sont émises, toutes tirées du modèle : le reste du fichier kitty appartient à l'utilisateur.
"""

from __future__ import annotations

from ..color import to_hex
from ..model import role_text


def emit(model: dict) -> str:
    """Couleurs de kitty pour le thème du modèle.

    Entrée : model — sortie de model.resolve sur les données d'un thème (model.theme_data).
    Sortie : contenu de kitty-couleurs.conf (marque « GÉNÉRÉ depuis tokens.toml » en ligne 2) : fond (surface E0), texte (rôle role_text de ce fond), sélection
             (accent et on_accent) et curseur (accent), au format `#rrggbb`.
    Erreurs : KeyError si un rôle ou le niveau E0 manque.
    Dépendances : model.role_text, color.to_hex.
    """
    texte = model["roles"][role_text(model["raw"], "surface-base")]
    cles = {"background": model["elevation"]["e0"], "foreground": texte,
            "selection_background": model["accent"], "selection_foreground": model["on_accent"],
            "cursor": model["accent"], "cursor_text_color": model["on_accent"]}
    return "\n".join(["# DuneI — couleurs de kitty (L2-26)", "# GÉNÉRÉ depuis tokens.toml — NE PAS MODIFIER À LA MAIN"]
                     + [f"{k} {to_hex(v)}" for k, v in cles.items()]) + "\n"
