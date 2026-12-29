"""Teintes — leur liste, et le contrôle des planchers de contraste sur toutes les combinaisons de réglage.

Toute teinte du pas est permise (D263 révisée) : ce contrôle, joué par `make check`, garantit à la construction ce que le
démon de thème n'a donc plus à vérifier.
Usage : python3 -m dunei_theme.teintes [tokens.toml]
"""

from __future__ import annotations

import sys
from pathlib import Path

from . import model
from .checks import SURFACES, contrast, planchers
from .color import apca_lc


def toutes(data: dict) -> list[int]:
    """Teintes qu'un réglage peut prendre, de 0 à 355 par pas de extraction.hue_step.

    Entrée : data — TOML brut. Sortie : teintes triées. Erreurs : KeyError si le pas manque. Dépendances : aucune.
    """
    return list(range(0, 360, data["extraction"]["hue_step"]))


def fautes(data: dict) -> list[str]:
    """Combinaisons d'accent, d'intensité et de gris qui font tomber un plancher, sur tous les thèmes composables.

    Un contraste entre deux gris, ou entre deux couleurs d'accent, ne dépend que d'une teinte : checks le mesure sur chaque
    teinte. Seules les paires mêlant les deux (accent autonome et catégorielles sur les surfaces, bouton sur l'accent) sont
    parcourues en entier, une fois par couple de couleurs distinctes.

    Entrée : data — TOML brut. Sortie : une ligne par faute, préfixée « famille/moment : » ; liste vide : tout est permis.
    Erreurs : KeyError si le TOML est incomplet.
    Dépendances : model (themes, theme_data, resolve), checks (planchers, contrast, SURFACES), color.apca_lc.
    """
    out = []
    for f, mo in model.themes(data):
        td = model.theme_data(data, f, mo)
        accents = {(t, i): model.resolve(td, t, i) for i in data["intensites"] for t in toutes(data)}
        seuils = td["meta"]["planchers"]
        lignes = [f"accent {t} {i} : {w}" for (t, i), m in accents.items() for w in planchers(m) + contrast(m) if "plancher" in w]
        fonds = {m["roles"][s]: f"{s} {t}" for (t, _), m in accents.items() for s in SURFACES}
        boutons = {m["knob"]: f"knob {t}" for (t, _), m in accents.items()}
        dessus = {}
        for (t, i), m in accents.items():
            dessus |= {m["accent_standalone"]: ("accent-standalone", f"{t} {i}")} | {c: ("categorical", f"{t}") for c in m["categorical"]}
        paires = [(cle, qui, sur, apca_lc(c, fond)) for c, (cle, qui) in dessus.items() for fond, sur in fonds.items()]
        paires += [("knob-accent", f"{t} {i}", qui, apca_lc(b, m["accent"])) for b, qui in boutons.items() for (t, i), m in accents.items()]
        lignes += [f"{cle} {qui} avec {sur} : Lc {int(abs(lc) * 10) / 10} sous le plancher Lc {seuils[cle]}"
                   for cle, qui, sur, lc in paires if int(abs(lc) * 10) / 10 < seuils[cle]]
        out += [f"{f}/{mo} : {x}" for x in lignes]
    return out


def main(argv: list[str]) -> int:
    """Point d'entrée : imprime les fautes de contraste.

    Entrée : argv — [chemin de tokens.toml] (défaut : tokens.toml). Sortie : 1 s'il y a une faute, sinon 0.
    Erreurs : FileNotFoundError ou TOMLDecodeError si le TOML est illisible. Dépendances : model.load, fautes.
    """
    lignes = fautes(model.load(Path(argv[0] if argv else "tokens.toml")))
    print("\n".join(lignes[:20] + ([f"… et {len(lignes) - 20} autres"] if len(lignes) > 20 else [])) or "teintes : toutes les combinaisons tiennent")
    return 1 if lignes else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
