"""Teintes permises — celles dont tous les thèmes tiennent les planchers de contraste.

Sert au démon de thème : toute teinte proposée ou lue est recalée sur une teinte permise.
Usage : python3 -m dunei_theme.teintes [tokens.toml]
"""

from __future__ import annotations

import sys
from pathlib import Path

from . import model
from .checks import contrast, planchers

# Cache de valides, par identité du dictionnaire : (data, résultat). Un seul TOML est suivi à la fois.
_cache: tuple[dict, list[int]] | None = None


def echecs(data: dict, teinte: int) -> list[str]:
    """Échecs de plancher d'une teinte, sur tous les thèmes composables.

    Entrées : data — TOML brut ; teinte — teinte d'essai, en degrés.
    Sortie : messages de checks.planchers et de checks.contrast portant sur le plancher (pas sur la cible),
             préfixés « famille/moment : ». Liste vide : teinte permise.
    Erreurs : KeyError si le TOML est incomplet.
    Dépendances : model.themes, model.theme_data, model.resolve, checks.planchers, checks.contrast.
    """
    out = []
    for f, mo in model.themes(data):
        m = model.resolve(model.theme_data(data, f, mo), teinte)
        out += [f"{f}/{mo} : {w}" for w in planchers(m) + contrast(m) if "plancher" in w]
    return out


def valides(data: dict) -> list[int]:
    """Teintes permises, de 0 à 355 par pas de extraction.hue_step.

    Entrée : data — TOML brut (résultat mis en cache tant que le même objet est repassé).
    Sortie : teintes triées dont echecs est vide.
    Erreurs : KeyError si le TOML est incomplet. Dépendances : echecs.
    """
    global _cache
    if _cache is None or _cache[0] is not data:
        _cache = (data, [t for t in range(0, 360, data["extraction"]["hue_step"]) if not echecs(data, t)])
    return _cache[1]


def recaler(teinte: float, permises: list[int]) -> int:
    """Teinte permise la plus proche sur le cercle.

    Entrées : teinte — degrés ; permises — teintes permises.
    Sortie : la plus proche ; à égalité, la plus basse.
    Erreurs : ValueError si permises est vide. Dépendances : aucune.
    """
    if not permises:
        raise ValueError("aucune teinte permise")
    return min(permises, key=lambda p: (abs((p - teinte + 180) % 360 - 180), p))


def main(argv: list[str]) -> int:
    """Point d'entrée : imprime les teintes interdites.

    Entrée : argv — [chemin de tokens.toml] (défaut : tokens.toml).
    Sortie : 1 si theme.hue ou theme.fallback_hue est interdite, sinon 0.
    Erreurs : FileNotFoundError ou TOMLDecodeError si le TOML est illisible. Dépendances : model.load, valides.
    """
    data = model.load(Path(argv[0] if argv else "tokens.toml"))
    ok = valides(data)
    print("teintes interdites :", " ".join(str(t) for t in range(0, 360, data["extraction"]["hue_step"]) if t not in ok) or "aucune")
    mauvaises = [k for k in ("hue", "fallback_hue") if data["theme"][k] not in ok]
    for k in mauvaises:
        print(f"erreur : theme.{k} = {data['theme'][k]} est une teinte interdite", file=sys.stderr)
    return 1 if mauvaises else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
