#!/usr/bin/env python3
"""Catalogue d'émojis de DuneI : generated/emojis.json (L2-72).

Lit emojis/emojis.toml et les sources versionnées sous emojis/sources/ (Emojibase, français), garde les émojis
dont le groupe est proposé et dont la version ne dépasse pas emoji_max, puis écrit le catalogue lu par le
sélecteur d'émojis de la coque. Jamais de réseau.

    python3 generate_emojis.py --out generated
"""

from __future__ import annotations

import argparse
import json
import sys
import tomllib
import unicodedata
from pathlib import Path

TABLE = Path("emojis/emojis.toml")
SOURCES = Path("emojis/sources")
MARQUE = "GÉNÉRÉ depuis emojis/emojis.toml par generate_emojis.py. Ne pas modifier à la main."


def normaliser(texte: str) -> str:
    """Forme de recherche d'un texte : minuscules, ligatures dépliées, espaces insécables en espaces, sans accents.

    Entrée : texte — chaîne quelconque. Sortie : chaîne normalisée. Erreurs : aucune. Dépendances : unicodedata.
    """
    t = texte.lower().replace("œ", "oe").replace("æ", "ae").replace("\u202f", " ").replace("\u00a0", " ")
    t = t.replace("’", "'")
    return "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn")


def table(repo: Path) -> dict:
    """Lecture de la table des émojis. Entrée : repo — racine du dépôt. Sortie : dict. Erreurs : OSError, tomllib.TOMLDecodeError. Dépendances : tomllib."""
    return tomllib.loads((repo / TABLE).read_text(encoding="utf-8"))


def generer(table: dict, donnees: list[dict], messages: dict) -> dict:
    """Construction du catalogue à partir de la table et des sources.

    Entrées : table — emojis.toml lu ; donnees — data.json d'Emojibase ; messages — messages.json (groupes).
    Sortie : dict prêt à écrire (clé _generated en premier). Erreurs : KeyError si une source est mal formée.
    Dépendances : normaliser.
    """
    groupes = {g["order"]: g for g in sorted(messages["groups"], key=lambda g: g["order"])}
    gardes = sorted((e for e in donnees if groupes.get(e.get("group"), {}).get("key") in table["categories"]
                     and e["version"] <= table["emoji_max"]), key=lambda e: e["order"])
    cles = [g["key"] for g in groupes.values() if g["key"] in table["categories"]
            and any(groupes[e["group"]]["key"] == g["key"] for e in gardes)]
    indice = {c: i for i, c in enumerate(cles)}
    gardes.sort(key=lambda e: (indice[groupes[e["group"]]["key"]], e["order"]))
    categories = []
    for cle in cles:
        message = next(g["message"] for g in groupes.values() if g["key"] == cle)
        categories.append({"cle": cle, "nom": message[:1].upper() + message[1:], "icone": table["categories"][cle],
                           "debut": next(i for i, e in enumerate(gardes) if groupes[e["group"]]["key"] == cle)})
    return {"_generated": MARQUE, "version": table["version"], "emoji": str(table["emoji_max"]),
            "categories": categories,
            "emojis": [{"c": e["emoji"], "n": e["label"], "m": e.get("tags", []),
                        "g": indice[groupes[e["group"]]["key"]],
                        "r": [normaliser(e["label"])] + [normaliser(k) for k in e.get("tags", [])]} for e in gardes]}


def serialiser(catalogue: dict) -> str:
    """Texte JSON du catalogue : UTF-8 non échappé, sans indentation, une ligne par clé de tête.

    Entrée : catalogue — dict de generer. Sortie : texte terminé par un saut de ligne. Erreurs : TypeError si non sérialisable.
    Dépendances : json.
    """
    return json.dumps(catalogue, ensure_ascii=False, separators=(",", ":")).replace('{"_generated"', '{\n"_generated"', 1) \
        .replace(',"version"', ',\n"version"', 1) + "\n"


def main() -> int:
    """Point d'entrée de `make emojis`.

    Entrée : argument --out. Sortie : 0 si succès, 1 si une source manque ou est illisible. Erreurs : message sur la sortie d'erreur.
    Dépendances : table, generer, serialiser.
    """
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default=Path("generated"), type=Path)
    out = ap.parse_args().out
    repo = Path(__file__).resolve().parent
    try:
        lire = lambda n: json.loads((repo / SOURCES / f"{n}.json").read_text(encoding="utf-8"))
        catalogue = generer(table(repo), lire("donnees"), lire("messages"))
    except (OSError, ValueError, KeyError) as e:
        print(f"emojis : {e} (lancer make sources-emojis ?)", file=sys.stderr)
        return 1
    out.mkdir(parents=True, exist_ok=True)
    (out / "emojis.json").write_text(serialiser(catalogue), encoding="utf-8")
    print(f"  écrit {out / 'emojis.json'} : {len(catalogue['emojis'])} émojis")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
