#!/usr/bin/env python3
"""Sources du catalogue d'émojis : téléchargement vérifié (L2-72).

Lit emojis/emojis.toml, télécharge chaque source épinglée, vérifie sa somme sha256, puis l'écrit telle quelle sous
emojis/sources/<nom>.json. Seule cette commande, lancée à la main, touche au réseau.

    python3 emojis.py
"""

from __future__ import annotations

import sys
import tomllib
import urllib.request
from pathlib import Path

from curseurs import verifier  # Même contrôle de somme que les sources de curseurs.

TABLE = Path("emojis/emojis.toml")
DEST = Path("emojis/sources")

__all__ = ["verifier", "rafraichir", "main"]


def rafraichir(repo: Path) -> list[str]:
    """Téléchargement et écriture de toutes les sources de la table.

    Entrée : repo — racine du dépôt. Sortie : chemins écrits, relatifs au dépôt.
    Erreurs : ValueError (somme), OSError, urllib.error.URLError (réseau).
    Dépendances : verifier, urllib, tomllib.
    """
    table = tomllib.loads((repo / TABLE).read_text(encoding="utf-8"))
    (repo / DEST).mkdir(parents=True, exist_ok=True)
    ecrits: list[str] = []
    for nom, source in table["sources"].items():
        with urllib.request.urlopen(source["url"], timeout=120) as r:
            donnees = r.read()
        verifier(donnees, source.get("sha256", ""))
        (repo / DEST / f"{nom}.json").write_bytes(donnees)
        ecrits.append(str(DEST / f"{nom}.json"))
    return ecrits


def main() -> int:
    """Point d'entrée de `make sources-emojis`.

    Entrée : aucune. Sortie : 0 si succès, 1 sinon. Erreurs : message sur la sortie d'erreur.
    Dépendances : rafraichir.
    """
    try:
        ecrits = rafraichir(Path(__file__).resolve().parent)
    except (OSError, ValueError) as e:
        print(f"emojis : {e}", file=sys.stderr)
        return 1
    print(f"{len(ecrits)} fichiers écrits sous {DEST}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
