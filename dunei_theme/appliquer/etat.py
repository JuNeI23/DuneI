"""État du démon de thème : chemins, lecture et écriture atomiques, empreintes (L2-26)."""

from __future__ import annotations

import contextlib
import fcntl
import hashlib
import json
import logging
import os
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping

from ..emitters.code import DOSSIER

journal = logging.getLogger("dunei-theme")


@dataclass(frozen=True)
class Chemins:
    """Emplacements des fichiers lus et écrits par le démon.

    Champs : theme, bureau, coque_dir (réglages, sous XDG_CONFIG_HOME/dunei) ; teintes, proposition, applique,
             verrou (état, sous XDG_STATE_HOME/dunei ; le verrou est theme.verrou, car dunei/verrou/ est
             le dossier d'état de l'écran de verrouillage) ; data_dir (XDG_DATA_HOME, thèmes GTK3 dessous) ;
             code (thèmes de l'extension de Code - OSS, que Code range sous $HOME ; absent si elle n'est pas posée).
    """

    theme: Path
    bureau: Path
    coque_dir: Path
    teintes: Path
    proposition: Path
    applique: Path
    verrou: Path
    data_dir: Path
    code: Path

    @classmethod
    def depuis_env(cls, env: Mapping[str, str]) -> "Chemins":
        """Chemins d'un environnement.

        Entrée : env — variables ; HOME requis, XDG_CONFIG_HOME, XDG_STATE_HOME et XDG_DATA_HOME facultatives
        (absentes ou vides : ~/.local/share etc.).
        Sortie : Chemins. Erreurs : KeyError si HOME manque et qu'une variable XDG manque aussi.
        Dépendances : emitters.code.DOSSIER.
        """
        conf = Path(env.get("XDG_CONFIG_HOME") or f"{env['HOME']}/.config") / "dunei"
        etat = Path(env.get("XDG_STATE_HOME") or f"{env['HOME']}/.local/state") / "dunei"
        return cls(conf / "theme.json", conf / "bureau.json", conf, etat / "teintes.json",
                   etat / "proposition.json", etat / "applique.json", etat / "theme.verrou",
                   Path(env.get("XDG_DATA_HOME") or f"{env['HOME']}/.local/share"), Path(env.get("HOME") or os.path.expanduser("~")) / ".vscode-oss/extensions" / DOSSIER / "themes")


def empreinte_fichier(p: Path) -> str:
    """Empreinte d'un fichier d'entrée.

    Entrée : p — fichier. Sortie : SHA-256 hexadécimal de son contenu, de st_ino et de st_mtime_ns ; un fichier
    absent ou illisible a une valeur propre. Une réécriture à l'identique change donc l'empreinte (inode et date).
    Erreurs : aucune (OSError traité comme absence). Dépendances : hashlib.
    """
    try:
        st = p.stat()
        return hashlib.sha256(p.read_bytes() + f"|{st.st_ino}|{st.st_mtime_ns}".encode()).hexdigest()
    except OSError:
        return "absent"


def empreinte_entrees(ch: Chemins) -> str:
    """Empreinte des entrées du démon.

    Entrée : ch — chemins. Sortie : SHA-256 hexadécimal des empreintes de theme.json et de bureau.json
    (voir empreinte_fichier). Erreurs : aucune. Dépendances : hashlib, empreinte_fichier.
    """
    return hashlib.sha256(f"{empreinte_fichier(ch.theme)}|{empreinte_fichier(ch.bureau)}".encode()).hexdigest()


def lire_json(p: Path, defaut):
    """Lit un fichier JSON.

    Entrées : p — fichier ; defaut — valeur rendue si le fichier manque ou est invalide.
    Sortie : le contenu décodé ou defaut. Erreurs : aucune ; un fichier invalide est noté au journal.
    Dépendances : json.
    """
    try:
        return json.loads(p.read_text())
    except FileNotFoundError:
        return defaut
    except (OSError, ValueError) as e:
        journal.error("lecture de %s impossible : %s", p, e)
        return defaut


def ecrire_atomique(p: Path, texte: str) -> bool:
    """Écrit un fichier par fichier temporaire du même dossier puis renommage, en droits 0644.

    Le temporaire créé par mkstemp est en 0600 : ses droits passent à 0644 avant le renommage, pour que le fichier
    reste lisible par les autres lecteurs (la coque, les outils) comme au premier jour.
    Entrées : p — destination (dossiers parents créés) ; texte — contenu.
    Sortie : False, sans rien écrire, si le contenu est déjà identique ; True sinon.
    Erreurs : OSError si l'écriture échoue (le temporaire est alors retiré). Dépendances : tempfile, os.
    """
    if p.exists() and p.read_text() == texte:
        return False
    p.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=p.parent, prefix=f".{p.name}.")
    try:
        with os.fdopen(fd, "w") as f:
            f.write(texte)
        os.chmod(tmp, 0o644)
        os.replace(tmp, p)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise
    return True


@contextlib.contextmanager
def verrou_theme(ch: Chemins):
    """Réserve theme.json le temps d'un bloc, par le verrou que dunei-theme pose sur le même dossier (L4-11).

    Entrée : ch — chemins ; le dossier est créé s'il manque. Sortie : aucune ; le verrou est rendu en fin de bloc.
    Erreurs : OSError si le dossier ne s'ouvre pas. Dépendances : fcntl.flock.
    """
    ch.theme.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(ch.theme.parent, os.O_RDONLY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        os.close(fd)


def supprimer(p: Path) -> None:
    """Supprime un fichier, sans erreur s'il est absent.

    Entrée : p — fichier. Sortie : aucune. Erreurs : OSError autre qu'absence. Dépendances : pathlib.
    """
    p.unlink(missing_ok=True)


def cle_fond(bureau: dict) -> str | None:
    """Clé du fond courant dans la mémoire des teintes.

    Entrée : bureau — contenu de bureau.json.
    Sortie : "theme" pour origine « theme » ; sinon SHA-256 du contenu de l'image ; None si l'image est
    absente, illisible ou non nommée (erreur notée au journal : le fond est alors inconnu).
    Erreurs : aucune. Dépendances : hashlib.
    """
    if bureau.get("origine") == "theme":
        return "theme"
    try:
        return hashlib.sha256(Path(bureau["image"]).read_bytes()).hexdigest()
    except (KeyError, TypeError, OSError) as e:
        journal.error("image du fond illisible (%s) : fond traité comme inconnu", e)
        return None
