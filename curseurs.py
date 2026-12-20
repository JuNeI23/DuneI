#!/usr/bin/env python3
"""Sources des thèmes de curseurs : téléchargement vérifié et extraction limitée (L2-43, D401).

Lit curseurs/curseurs.toml, télécharge chaque archive épinglée, vérifie sa somme sha256, puis n'en garde que
les chemins nommés, sous curseurs/sources/<source>/ ; les liens symboliques de l'archive deviennent des fichiers.
Seule cette commande, lancée à la main, touche au réseau.

    python3 curseurs.py
"""

from __future__ import annotations

import hashlib
import io
import posixpath
import shutil
import sys
import tarfile
import tomllib
import urllib.request
from pathlib import Path

TABLE = Path("curseurs/curseurs.toml")
DEST = Path("curseurs/sources")


def verifier(donnees: bytes, attendue: str) -> None:
    """Contrôle de la somme sha256 d'une archive.

    Entrées : donnees — octets de l'archive ; attendue — somme hexadécimale de la table.
    Sortie : aucune. Erreurs : ValueError si la somme diffère (la somme réelle est indiquée).
    Dépendances : hashlib.
    """
    somme = hashlib.sha256(donnees).hexdigest()
    if somme != attendue:
        raise ValueError(f"somme sha256 inattendue : {somme} (table : {attendue or 'vide'})")


def extraire(donnees: bytes, source: dict, dest: Path) -> list[str]:
    """Extraction des seuls chemins nommés d'une archive tar.gz, liens résolus en fichiers.

    Entrées : donnees — octets de l'archive ; source — section de la table (racine, chemins : fichiers ou
              dossiers relatifs à la racine) ; dest — dossier de destination, vidé puis rempli.
    Sortie : liste des fichiers écrits, relatifs à dest.
    Erreurs : ValueError si un chemin nommé ne donne aucun fichier, ou si un lien sort de l'archive ou mène à
              un membre absent ; tarfile.TarError si l'archive est illisible.
    Dépendances : tarfile, posixpath, shutil.
    """
    racine, chemins = source["racine"], source["chemins"]
    ecrits: list[str] = []
    shutil.rmtree(dest, ignore_errors=True)
    with tarfile.open(fileobj=io.BytesIO(donnees), mode="r:gz") as tar:
        membres = {m.name: m for m in tar.getmembers()}

        def lister(nom: str, sauts: int = 0) -> list[tuple[str, tarfile.TarInfo]]:
            """Fichiers sous un nom de l'archive, liens symboliques suivis (dix sauts au plus).

            Entrées : nom — chemin dans l'archive ; sauts — liens déjà suivis. Sortie : [(suffixe relatif à nom,
            membre fichier)] ; vide si rien n'existe sous ce nom. Erreurs : ValueError si un lien sort de la racine,
            dépasse dix sauts ou mène à un membre absent. Dépendances : membres, racine, posixpath.
            """
            m = membres.get(nom)
            if m is not None and m.issym():
                cible = posixpath.normpath(posixpath.join(posixpath.dirname(nom), m.linkname))
                if sauts >= 10 or not cible.startswith(racine + "/"):
                    raise ValueError(f"lien hors de l'archive : {nom}")
                trouves = lister(cible, sauts + 1)
                if not trouves:
                    raise ValueError(f"lien vers un membre absent : {nom}")
                return trouves
            if m is not None and m.isfile():
                return [("", m)]
            enfants = sorted({n[len(nom) + 1:].split("/")[0] for n in membres if n.startswith(nom + "/")})
            return [(f"/{e}{s}", f) for e in enfants for s, f in lister(f"{nom}/{e}", sauts)]

        for chemin in chemins:
            trouves = lister(f"{racine}/{chemin}")
            if not trouves:
                raise ValueError(f"chemin absent de l'archive : {chemin}")
            for suffixe, m in trouves:
                rel = chemin + suffixe
                (dest / rel).parent.mkdir(parents=True, exist_ok=True)
                (dest / rel).write_bytes(tar.extractfile(m).read())  # type: ignore[union-attr]  (m est un fichier)
                ecrits.append(rel)
    return ecrits


def rafraichir(repo: Path) -> list[str]:
    """Téléchargement et extraction de toutes les sources de la table.

    Entrée : repo — racine du dépôt. Sortie : chemins écrits, relatifs au dépôt.
    Erreurs : ValueError (somme, chemin absent, lien), OSError, urllib.error.URLError (réseau).
    Dépendances : verifier, extraire, urllib, tomllib.
    """
    table = tomllib.loads((repo / TABLE).read_text(encoding="utf-8"))
    ecrits: list[str] = []
    for nom, source in table["sources"].items():
        with urllib.request.urlopen(source["url"], timeout=120) as r:
            donnees = r.read()
        verifier(donnees, source.get("sha256", ""))
        ecrits += [str(DEST / nom / f) for f in extraire(donnees, source, repo / DEST / nom)]
    return ecrits


def main() -> int:
    """Point d'entrée de `make sources-curseurs`.

    Entrée : aucune. Sortie : 0 si succès, 1 sinon. Erreurs : message sur la sortie d'erreur.
    Dépendances : rafraichir.
    """
    try:
        ecrits = rafraichir(Path(__file__).resolve().parent)
    except (OSError, ValueError, tarfile.TarError) as e:
        print(f"curseurs : {e}", file=sys.stderr)
        return 1
    print(f"{len(ecrits)} fichiers écrits sous {DEST}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
