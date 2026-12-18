#!/usr/bin/env python3
"""Paquets — aligne les paquets de la machine sur paquets.toml, qui déclare chaque paquet une fois.

paquets.toml est la seule source (L1-02, L1-05) : des groupes communs, des paquets provisoires reliés
au backlog, des listes choisies par le matériel détecté et des listes propres à une machine, qui peut aussi
admettre des dépôts de plus (L2-98).

- détection : processeur et cartes graphiques sont lus sous une racine, le nom d'hôte dans etc/hostname.
- contrôle et plan : dépôts et noms vérifiés, écart entre le voulu et l'installé en cinq catégories.
- lecture : paquets.toml est lu et contrôlé (version, dépôts, noms, unicité) ; une seule erreur
  suffit à tout refuser.
- paquets locaux : un paquet sans code, décrit par un PKGBUILD sous paquets/<nom>/, est construit par makepkg
  et posé par pacman -U avant tout pacman -S, seulement si sa version installée diffère (L2-49).
- dépôts d'une machine : un dépôt déclaré pour la machine et absent de /etc/pacman.conf y est activé, puis
  le système est mis à jour par pacman -Syu, avant tout autre geste (L2-98).
- exécution : installe le manquant, marque, propose de retirer l'excédent, sur confirmation.

    python3 paquets.py [--dry-run]
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import shutil
import tempfile
import tomllib
from collections.abc import Mapping
from pathlib import Path

FICHIER = "paquets.toml"                 # Source unique des paquets, à la racine du dépôt.
VERSION = "0.3.0"                        # Version du format de paquets.toml.
CLES = {"version", "depots", "groupes", "provisoire", "locaux", "materiel", "machines"}   # Clés admises au premier niveau.
DOSSIER_LOCAUX = "paquets"               # paquets/<nom>/PKGBUILD décrit chaque paquet local.
GENRES = ("processeur", "graphique")     # Tables admises sous materiel.
HOTE = re.compile(r"[A-Za-z0-9-]+")      # Nom d'hôte accepté (D24).
DEPOT = re.compile(r"[A-Za-z0-9_-]+")    # Nom de dépôt d'une machine, écrit tel quel dans pacman.conf.
CARTE = re.compile(r"card\d+")           # Une carte de /sys/class/drm, à l'exclusion de ses connecteurs.
PROCESSEURS = {"AuthenticAMD": "amd", "GenuineIntel": "intel"}            # vendor_id de cpuinfo → fabricant.
CARTES = {"0x1002": "amd", "0x8086": "intel", "0x10de": "nvidia"}         # vendor du pilote DRM → fabricant.
PACMAN_CONF = "etc/pacman.conf"          # Configuration de pacman, relative à la racine du système.
MIROIRS = "Include = /etc/pacman.d/mirrorlist"   # Source des miroirs d'un dépôt activé (L2-39).


def lire(repo: Path) -> tuple[dict, list[str]]:
    """Lecture et contrôle de paquets.toml.

    Entrée : repo — racine du dépôt.
    Sortie : (modèle, erreurs). Le modèle est {"depots", "groupes", "provisoire", "locaux", "materiel":
             {"processeur", "graphique"}, "machines", "depots_machines"}, les tables matérielles et de
             machines aplaties en dict[str, list[str]], depots_machines ne gardant que les machines qui
             déclarent des dépôts ; il est vide ({}) dès qu'une erreur existe.
    Erreurs : aucune exception ; fichier illisible, version ou dépôts inattendus, clé inconnue au premier
              niveau ou dans materiel, table groupes absente ou vide, nom vide ou qui n'est
              pas une chaîne, nom déclaré deux fois, liste matérielle qui répète un nom commun,
              provisoire sans élément de backlog, local sans raison ou sans PKGBUILD, dépôts de machine qui
              ne forment pas une liste non vide de noms distincts et valides (DEPOT) ou répètent un dépôt commun
              deviennent des messages.
              Dépendances : tomllib, FICHIER, VERSION, DOSSIER_LOCAUX, DEPOT.
    """
    try:
        with (repo / FICHIER).open("rb") as fh:
            raw = tomllib.load(fh)
    except (OSError, ValueError) as e:   # ValueError couvre la syntaxe TOML et l'encodage.
        return {}, [f"{FICHIER} illisible ({e})"]
    err = []
    if raw.get("version") != VERSION:
        err.append(f"{FICHIER} : version « {raw.get('version')} », {VERSION} attendue")
    err += [f"{FICHIER} : clé « {k} » inconnue" for k in raw if k not in CLES]
    if isinstance(raw.get("materiel"), dict):
        err += [f"{FICHIER} : clé « materiel.{k} » inconnue" for k in raw["materiel"] if k not in GENRES]
    if not (isinstance(raw.get("groupes"), dict) and raw["groupes"]):
        err.append(f"{FICHIER} : la table « groupes » est absente ou vide")
    depots = raw.get("depots")
    if not (isinstance(depots, list) and depots and all(isinstance(d, str) and d.strip() for d in depots)):
        err.append(f"{FICHIER} : depots doit être une liste non vide de noms de dépôts")

    def table(*cle: str) -> dict:
        """Descend de table en table selon cle ; {} si un maillon manque ou n'est pas une table."""
        t = raw
        for k in cle:
            t = t.get(k, {}) if isinstance(t, dict) else {}
        return t if isinstance(t, dict) else {}

    def aplatir(t: dict) -> dict[str, list]:
        """Réduit {nom: {paquets: [...]}} à {nom: [...]} ; une liste absente devient une erreur."""
        out = {}
        for nom, sec in t.items():
            liste = sec.get("paquets") if isinstance(sec, dict) else None
            if not isinstance(liste, list):
                err.append(f"{FICHIER} : {nom} doit contenir une liste « paquets »")
            out[nom] = liste if isinstance(liste, list) else []
        return out

    groupes = dict(table("groupes"))
    provisoire = dict(table("provisoire"))
    locaux = dict(table("locaux"))
    materiel = {k: aplatir(table("materiel", k)) for k in GENRES}
    machines = aplatir(table("machines"))
    depots_machines = {nom: sec["depots"] for nom, sec in table("machines").items()
                       if isinstance(sec, dict) and "depots" in sec}
    for nom, liste in depots_machines.items():
        if not (isinstance(liste, list) and liste and len(set(liste)) == len(liste)
                and all(isinstance(d, str) and DEPOT.fullmatch(d) and d != "options" for d in liste)):
            err.append(f"{FICHIER} : machines.{nom}.depots doit être une liste non vide de noms de dépôts distincts "
                       "(lettres, chiffres, - et _, « options » exclu)")
        elif isinstance(depots, list):
            err += [f"{FICHIER} : machines.{nom}.depots répète le dépôt commun « {d} »" for d in liste if d in depots]
    for nom, liste in groupes.items():
        if not isinstance(liste, list):
            err.append(f"{FICHIER} : groupes.{nom} doit être une liste")
    err += [f"{FICHIER} : provisoire.{nom} doit être l'élément du backlog qui remplacera le paquet (chaîne non vide)"
            for nom, item in provisoire.items() if not (isinstance(item, str) and item.strip())]
    err += [f"{FICHIER} : locaux.{nom} doit dire pourquoi le paquet existe (chaîne non vide)"
            for nom, raison in locaux.items() if not (isinstance(raison, str) and raison.strip())]
    err += [f"{FICHIER} : locaux.{nom} sans {DOSSIER_LOCAUX}/{nom}/PKGBUILD"
            for nom in locaux if not (repo / DOSSIER_LOCAUX / nom / "PKGBUILD").is_file()]
    listes = [liste for liste in (*groupes.values(), *machines.values(),
                                  *(v for m in materiel.values() for v in m.values()))
              if isinstance(liste, list)]
    err += [f"{FICHIER} : « {n} » n'est pas un nom de paquet" for liste in listes for n in liste
            if not (isinstance(n, str) and n.strip())]
    communs = [n for liste in (*groupes.values(), *machines.values()) if isinstance(liste, list)
               for n in liste] + list(provisoire) + list(locaux)
    err += [f"{FICHIER} : « {n} » est déclaré deux fois" for n in sorted({n for n in communs if isinstance(n, str)})
            if communs.count(n) > 1]
    err += [f"{FICHIER} : « {n} » de {genre} répète un paquet commun" for genre, m in materiel.items()
            for liste in m.values() for n in sorted({x for x in liste if isinstance(x, str)} & set(communs))]
    modele = {"depots": depots, "groupes": groupes, "provisoire": provisoire, "locaux": locaux,
              "materiel": materiel, "machines": machines, "depots_machines": depots_machines}
    return ({} if err else modele), err


def version_pkgbuild(chemin: Path) -> str:
    """Version d'un paquet local, lue dans son PKGBUILD.

    Entrée : chemin — le PKGBUILD.
    Sortie : "<pkgver>-<pkgrel>", lus dans des affectations simples en début de ligne (pkgver=1).
    Erreurs : ValueError si pkgver ou pkgrel manque ; OSError si le fichier est illisible. Dépendances : re.
    """
    texte = chemin.read_text(encoding="utf-8")
    valeurs = [re.search(rf"^{cle}=([^\s#]+)", texte, re.M) for cle in ("pkgver", "pkgrel")]
    if not all(valeurs):
        raise ValueError(f"{chemin} : pkgver ou pkgrel absent")
    return "-".join(v.group(1) for v in valeurs)


def locaux_a_poser(modele: dict, repo: Path, installees: dict[str, str]) -> list[str]:
    """Paquets locaux à construire et poser.

    Entrées : modele — sortie de lire ; repo — racine du dépôt ; installees — nom → "ver-rel" installée.
    Sortie : noms triés dont la version installée manque ou diffère de celle du PKGBUILD.
    Erreurs : celles de version_pkgbuild. Dépendances : version_pkgbuild, DOSSIER_LOCAUX.
    """
    return sorted(n for n in modele["locaux"]
                  if installees.get(n) != version_pkgbuild(repo / DOSSIER_LOCAUX / n / "PKGBUILD"))


def versions_installees(noms: list[str]) -> dict[str, str]:
    """Versions installées de quelques paquets.

    Entrée : noms — paquets à interroger ; liste vide → {} sans appel.
    Sortie : nom → "ver-rel" lus par pacman -Q ; un nom absent n'y figure pas (pacman rend alors le code 1).
    Erreurs : RuntimeError si pacman rend un code supérieur à 1 ; OSError s'il est introuvable.
    Dépendances : pacman, subprocess.
    """
    if not noms:
        return {}
    r = subprocess.run(["pacman", "-Q", *noms], capture_output=True, text=True)
    if r.returncode > 1:
        raise RuntimeError(f"pacman -Q a échoué (code {r.returncode}) : {r.stderr.strip()}")
    return dict(ligne.split()[:2] for ligne in r.stdout.splitlines() if len(ligne.split()) >= 2)


def construire(repo: Path, nom: str, travail: Path) -> Path:
    """Construit un paquet local par makepkg, sans sudo.

    Entrées : repo — racine du dépôt ; nom — paquet local ; travail — dossier temporaire, vidé par l'appelant.
    Sortie : chemin de l'unique *.pkg.tar.zst produit dans travail. PKGDEST et PKGEXT sont imposés pour que
             la configuration de makepkg de la machine n'envoie pas le paquet ailleurs.
    Erreurs : RuntimeError si makepkg manque, échoue ou ne produit pas exactement un fichier.
    Dépendances : makepkg, shutil, subprocess, DOSSIER_LOCAUX.
    """
    source = travail / nom
    shutil.copytree(repo / DOSSIER_LOCAUX / nom, source)
    env = {**os.environ, "PKGDEST": str(travail), "PKGEXT": ".pkg.tar.zst"}
    try:
        code = subprocess.run(["makepkg", "--force", "--nodeps"], cwd=source, env=env).returncode
    except OSError as e:
        raise RuntimeError(f"makepkg introuvable ({e}) : il est fourni par le paquet pacman") from e
    if code:
        raise RuntimeError(f"makepkg a échoué (code {code}) pour {nom}")
    produits = list(travail.glob("*.pkg.tar.zst"))
    if len(produits) != 1:
        raise RuntimeError(f"makepkg a produit {len(produits)} paquets pour {nom}, un seul attendu")
    return produits[0]


def sysroot(env: Mapping[str, str]) -> Path:
    """Racine du système à examiner.

    Entrée : env — environnement, os.environ en usage normal.
    Sortie : $DUNEI_SYSROOT, réservé aux tests, ou / si la variable est absente ou vide.
    Erreurs : aucune. Dépendances : aucune.
    """
    return Path(env.get("DUNEI_SYSROOT") or "/")


def nom_hote(root: Path) -> str | None:
    """Nom d'hôte de la machine.

    Entrée : root — racine du système.
    Sortie : contenu de etc/hostname sans blancs, ou None s'il est absent, illisible, vide ou refusé par HOTE.
    Erreurs : aucune exception. Dépendances : HOTE.
    """
    try:
        nom = (root / "etc/hostname").read_text(encoding="utf-8").strip()
    except (OSError, ValueError):
        return None
    return nom if HOTE.fullmatch(nom) else None


def detecter(root: Path) -> tuple[set[str], set[str]]:
    """Détection du matériel.

    Entrée : root — racine du système.
    Sortie : (processeurs, cartes), des ensembles de fabricants ; un fabricant absent des tables
             PROCESSEURS et CARTES devient « inconnu:<valeur> ».
    Erreurs : aucune exception ; un fichier absent ou illisible est ignoré. Dépendances : PROCESSEURS, CARTES, CARTE.
    """
    def lire_texte(chemin: Path) -> str:
        """Contenu du fichier, ou chaîne vide s'il est illisible."""
        try:
            return chemin.read_text(encoding="utf-8")
        except (OSError, ValueError):
            return ""

    vendeurs = {m.group(1) for m in re.finditer(r"^vendor_id\s*:\s*(\S+)", lire_texte(root / "proc/cpuinfo"), re.M)}
    drm = root / "sys/class/drm"
    cartes = {lire_texte(c / "device/vendor").strip()
              for c in (drm.iterdir() if drm.is_dir() else []) if CARTE.fullmatch(c.name)} - {""}
    return ({PROCESSEURS.get(v, f"inconnu:{v}") for v in vendeurs},
            {CARTES.get(v, f"inconnu:{v}") for v in cartes})


def voulus(modele: dict, hote: str | None, processeurs: set[str], cartes: set[str]) -> tuple[set[str], list[str]]:
    """Paquets voulus sur cette machine.

    Entrée : modele — sortie de lire ; hote — nom d'hôte ou None ; processeurs, cartes — sortie de detecter.
    Sortie : (paquets, avertissements) : groupes communs, paquets provisoires et locaux, listes des fabricants
             détectés et section de la machine si elle existe.
    Erreurs : aucune exception ; matériel inconnu, carte NVIDIA sans pilote décidé, carte absente, hôte
              absent ou sans section deviennent des avertissements. Dépendances : aucune.
    """
    mat, avert = modele["materiel"], []
    voulus_ = {p for l in modele["groupes"].values() for p in l} | set(modele["provisoire"]) | set(modele["locaux"])
    for genre, trouves in (("processeur", processeurs), ("graphique", cartes)):
        for f in sorted(trouves):
            if f in mat[genre]:
                voulus_ |= set(mat[genre][f])
                if genre == "graphique" and not mat[genre][f]:
                    avert.append(f"carte {f.upper()} détectée : aucun pilote décidé, voir le journal")
            else:
                avert.append(f"{genre} inconnu « {f} » : aucun paquet ajouté")
    if not cartes:
        avert.append("aucune carte graphique détectée : aucun pilote ajouté")
    if hote is None:
        avert.append("nom d'hôte absent ou invalide : aucune section de machine appliquée")
    elif hote in modele["machines"]:
        voulus_ |= set(modele["machines"][hote])
    else:
        avert.append(f"aucune section de machine pour « {hote} » : groupes communs seulement")
    return voulus_, avert


def admis(modele: dict, hote: str | None) -> list[str]:
    """Dépôts admis sur cette machine.

    Entrée : modele — sortie de lire ; hote — nom d'hôte ou None.
    Sortie : les dépôts communs, suivis de ceux que la section de la machine déclare (L2-98).
    Erreurs : aucune. Dépendances : aucune.
    """
    return modele["depots"] + modele["depots_machines"].get(hote, [])


def activer_depots(texte: str, depots: list[str]) -> str:
    """Active des dépôts dans le texte de pacman.conf.

    Entrée : texte — contenu de /etc/pacman.conf ; depots — dépôts à activer, absents de la configuration.
    Sortie : le texte modifié. Une section livrée en commentaire par pacman (« #[multilib] » suivie de sa ligne
             « #Include ») est décommentée à sa place ; sinon la section est ajoutée en fin de fichier, avec
             la liste de miroirs commune (MIROIRS).
    Erreurs : aucune. Dépendances : re, MIROIRS.
    """
    for d in depots:
        texte, n = re.subn(rf"^#\[{re.escape(d)}\]\n#\s*(Include\s*=.*)$", rf"[{d}]\n\1", texte, count=1, flags=re.M)
        if not n:
            texte = texte.rstrip("\n") + f"\n\n[{d}]\n{MIROIRS}\n"
    return texte


def controler(modele: dict, hote: str | None, depots_configures: list[str], noms_sync: set[str]) -> list[str]:
    """Contrôle des dépôts configurés et des noms déclarés.

    Entrée : modele — sortie de lire ; hote — nom d'hôte ou None ; depots_configures — dépôts de pacman-conf ;
             noms_sync — noms connus des dépôts admis et configurés (pacman -Sl).
    Sortie : liste d'erreurs, vide si tout va bien. Les noms vérifiés sont les groupes, les provisoires, les
             listes matérielles de tous les fabricants et les sections des machines dont tous les dépôts propres
             sont admis ici et configurés : la section d'une autre machine, ou celle-ci avant l'activation de
             ses dépôts, n'est pas vérifiable. Les paquets locaux, absents des dépôts par nature, n'y sont pas cherchés.
    Erreurs : aucune exception ; dépôt configuré hors des dépôts admis, noms introuvables, ou base jamais
              synchronisée (noms_sync vide, une seule erreur) deviennent des messages. Dépendances : admis.
    """
    ici = admis(modele, hote)
    err = [f"dépôt « {d} » non admis : retirer sa section de /etc/pacman.conf"
           for d in depots_configures if d not in ici]
    if not noms_sync:
        return err + ["base de paquets non synchronisée : lancer sudo pacman -Syu"]
    lus = set(ici) & set(depots_configures)
    listes = [*modele["groupes"].values(), *(liste for m, liste in modele["machines"].items()
                                             if set(modele["depots_machines"].get(m, [])) <= lus)]
    listes += [liste for par_fabricant in modele["materiel"].values() for liste in par_fabricant.values()]
    declares = {nom for liste in listes for nom in liste}
    inconnus = sorted((declares | set(modele["provisoire"])) - noms_sync)
    return err + ([f"introuvables dans {', '.join(d for d in ici if d in lus)} : {', '.join(inconnus)} ; "
                    f"corriger ou retirer ces noms dans {FICHIER}"] if inconnus else [])


def calculer(voulus: set[str], installes: set[str], explicites: set[str], non_requis: set[str],
             orphelins: set[str]) -> dict[str, list[str]]:
    """Plan en cinq catégories (spec 3.4).

    Entrée : voulus — sortie de voulus ; installes — pacman -Qq ; explicites — pacman -Qqe ;
             non_requis — pacman -Qqett ; orphelins — pacman -Qqdt.
    Sortie : dict de listes triées : manquants (voulus non installés), a_expliciter (voulus installés comme
             dépendances), excedent_requis (explicites non voulus que quelque chose requiert),
             excedent_libre (explicites non voulus que rien ne requiert), orphelins (hors voulus).
    Erreurs : aucune. Dépendances : aucune.
    """
    exces = explicites - voulus
    return {"manquants": sorted(voulus - installes), "a_expliciter": sorted((voulus & installes) - explicites),
            "excedent_requis": sorted(exces - non_requis), "excedent_libre": sorted(exces & non_requis),
            "orphelins": sorted(orphelins - voulus)}


def etat(depots: list[str]) -> tuple[list[str], set[str], set[str], set[str], set[str], set[str]]:
    """État de pacman, seule fonction qui l'interroge.

    Entrée : depots — dépôts admis (sortie de admis) ; seuls ceux qui sont configurés sont interrogés par pacman -Sl.
    Sortie : (dépôts configurés, noms des dépôts admis et configurés, installés, explicites, explicites non requis,
             orphelins, paquets en retard sur les bases), lus par pacman-conf --repo-list, pacman -Sl, -Qq, -Qqe,
             -Qqett, -Qqdt et -Qqu.
    Erreurs : RuntimeError lisible (commande, code, message) si une commande échoue autrement que par le
              code 1 sans aucune sortie (ni stdout ni stderr), réponse de pacman quand rien ne correspond ;
              RuntimeError aussi pour un dépôt lu dont pacman -Sl ne rend aucune ligne, base jamais téléchargée
              (pacman ne fait alors qu'avertir). Le programme appelant
              l'affiche au lieu d'une trace. Dépendances : pacman, pacman-conf, subprocess.
    """
    def lignes(*cmd: str) -> list[str]:
        """Lignes de sortie de la commande ; [] pour le code 1 sans aucune sortie."""
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode and not (r.returncode == 1 and not r.stdout.strip() and not r.stderr.strip()):
            raise RuntimeError(f"{' '.join(cmd)} a échoué (code {r.returncode}) : {r.stderr.strip()}")
        return [ligne for ligne in r.stdout.splitlines() if ligne.strip()]

    configures = lignes("pacman-conf", "--repo-list")
    lus = [d for d in depots if d in configures]   # pacman -Sl sans dépôt les lirait tous.
    sl = [ligne.split() for ligne in lignes("pacman", "-Sl", *lus)] if lus else []
    if vides := [d for d in lus if d not in {l[0] for l in sl}]:
        raise RuntimeError(f"base de {', '.join(vides)} non synchronisée : lancer sudo pacman -Syu")
    sync = {l[1] for l in sl}
    return (configures, sync, *(set(lignes("pacman", o)) for o in ("-Qq", "-Qqe", "-Qqett", "-Qqdt", "-Qqu")))


def demander(question: str) -> bool:
    """Question oui/non, « non » par défaut.

    Entrée : question — texte affiché, terminé par « [o/N] ».
    Sortie : True seulement si l'entrée standard est un terminal et que la réponse, blancs et casse
             ignorés, est « o » ou « oui » ; False sinon, sans lire hors terminal.
    Erreurs : fin de fichier pendant la saisie vaut « non ». Dépendances : sys.stdin, input.
    """
    if not sys.stdin.isatty():
        return False
    try:
        return input(question).strip().lower() in ("o", "oui")
    except EOFError:
        return False


def agir(cmd: list[str]) -> int:
    """Lance une commande qui modifie le système, par sudo.

    Entrée : cmd — pacman et ses arguments, jamais vides de noms (l'appelant ne lance rien pour une liste vide),
             ou install, qui pose la configuration de pacman.
    Sortie : 0 si elle réussit ; sinon son code de sortie (1 si sudo est introuvable), après un message
             sur la sortie d'erreur qui rappelle informant.
    Erreurs : aucune exception. Dépendances : sudo, subprocess.
    """
    try:
        code = subprocess.run(["sudo", *cmd]).returncode
    except OSError as e:
        print(f"erreur : sudo introuvable ({e})", file=sys.stderr)
        return 1
    if code:
        print(f"erreur : {' '.join(['sudo', *cmd])} a échoué (code {code}). "
              "Si informant a bloqué la transaction : sudo informant read, puis relancer.", file=sys.stderr)
    return code


def main(argv: list[str] | None = None) -> int:
    """Aligne les paquets de la machine sur paquets.toml.

    Entrée : argv — arguments, sys.argv[1:] par défaut ; --dry-run affiche le plan et s'arrête.
    Ordre : dépôts de la machine absents de pacman.conf activés, puis pacman -Syu (jamais en --dry-run, qui
            les annonce seulement), fakeroot s'il manque et qu'un paquet local est à poser, paquets locaux construits par makepkg et
            posés par pacman -U, puis manquants par pacman -S, ou -Syu si des paquets sont en retard sur les bases,
            marquages, et retraits sur confirmation. Un nom local ne part jamais dans pacman -S.
    Sortie : 0 en cas de succès ou de --dry-run ; 1 si une vérification échoue (rien n'est modifié) ou si
             makepkg échoue (rien n'est posé ensuite) ;
             sinon le code de la commande sudo pacman qui a échoué, sans autre question ensuite ;
             130 sur Ctrl-C. La question de retrait n'est jamais posée si la détection a produit un
             avertissement (matériel ou hôte incomplet) : le retrait est destructeur.
    Erreurs : messages sur la sortie d'erreur, sans trace Python (pacman ou pacman-conf introuvable ou en
              échec compris, pacman.conf illisible ou fichier temporaire impossible, dépôt toujours absent après
              son activation).
              Dépendances : lire, sysroot, nom_hote, detecter, voulus, admis, activer_depots, etat, controler,
              calculer, versions_installees, locaux_a_poser, construire, demander, agir.
    """
    ap = argparse.ArgumentParser(description="Aligne les paquets sur paquets.toml.")
    ap.add_argument("--dry-run", action="store_true", help="affiche le plan sans rien modifier")
    args = ap.parse_args(argv)
    repo = Path(__file__).resolve().parent
    modele, erreurs = lire(repo)
    if erreurs:
        print("\n".join(f"erreur : {e}" for e in erreurs), file=sys.stderr)
        return 1
    root = sysroot(os.environ)
    processeurs, cartes, hote = *detecter(root), nom_hote(root)
    ici, active = admis(modele, hote), False
    while True:
        try:
            configures, noms, installes, explicites, non_requis, orphelins, en_retard = etat(ici)
            a_poser = locaux_a_poser(modele, repo, versions_installees(sorted(modele["locaux"])))
        except (RuntimeError, OSError, ValueError) as e:
            print(f"erreur : {e}", file=sys.stderr)
            return 1
        erreurs = controler(modele, hote, configures, noms)
        a_activer = [d for d in modele["depots_machines"].get(hote, []) if d not in configures]
        if active and a_activer:
            erreurs.append(f"dépôt {', '.join(a_activer)} toujours absent de /{PACMAN_CONF} après son activation")
        if erreurs:
            print("\n".join(f"erreur : {e}" for e in erreurs), file=sys.stderr)
            return 1
        if not a_activer or args.dry_run:
            break
        # Un dépôt neuf ne se lit qu'après synchronisation, et pacman -Sy seul laisserait une mise à jour partielle.
        print(f"dépôt à activer dans /{PACMAN_CONF} : {', '.join(a_activer)}, puis mise à jour complète")
        conf = root / PACMAN_CONF
        try:
            with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".conf") as neuf:
                neuf.write(activer_depots(conf.read_text(encoding="utf-8"), a_activer))
                neuf.flush()
                if code := agir(["install", "-m", "644", neuf.name, str(conf)]) or agir(["pacman", "-Syu"]):
                    return code
        except (OSError, ValueError) as e:
            print(f"erreur : activation impossible, /{PACMAN_CONF} intact ({e})", file=sys.stderr)
            return 1
        except KeyboardInterrupt:
            print("interrompu : rien d'autre n'a été modifié", file=sys.stderr)
            return 130
        active = True
    veut, avertissements = voulus(modele, hote, processeurs, cartes)
    plan = calculer(veut, installes, explicites, non_requis, orphelins)
    plan["manquants"] = [n for n in plan["manquants"] if n not in modele["locaux"]]
    print(f"matériel : processeur {', '.join(sorted(processeurs)) or 'aucun'}, "
          f"graphique {', '.join(sorted(cartes)) or 'aucun'}")
    if avertissements:
        print("\n".join(f"avertissement : {a}" for a in avertissements))
    titres = {"manquants": "à installer", "a_expliciter": "à marquer explicites",
              "excedent_requis": "excédent requis par un autre paquet (marquable comme dépendance)",
              "excedent_libre": "excédent libre (retirable)", "orphelins": "orphelins (retirables)"}
    for cle, titre in titres.items():
        print(f"{titre} : {len(plan[cle])}" + (f" — {', '.join(plan[cle])}" if plan[cle] else ""))
    print(f"paquets locaux à poser : {len(a_poser)}" + (f" — {', '.join(a_poser)}" if a_poser else ""))
    if a_activer:
        print(f"dépôts à activer, puis pacman -Syu : {', '.join(a_activer)} (noms de la machine non vérifiés avant)")
    if args.dry_run:
        return 0
    retirables = sorted({*plan["excedent_libre"], *plan["orphelins"]})
    if retirables and avertissements:
        print("retraits non proposés : détection incomplète, voir les avertissements ci-dessus")
        retirables = []
    try:
        # makepkg exige fakeroot, que pacstrap ne pose pas : sur une machine neuve, il passe avant tout.
        if a_poser and not shutil.which("fakeroot") and (code := agir(["pacman", "-S", "--needed", "fakeroot"])):
            return code
        for nom in a_poser:
            with tempfile.TemporaryDirectory() as travail:
                try:
                    fichier = construire(repo, nom, Path(travail))
                except (RuntimeError, OSError) as e:
                    print(f"erreur : {e}", file=sys.stderr)
                    return 1
                if code := agir(["pacman", "-U", "--needed", str(fichier)]):
                    return code
        # Des bases plus neuves que le système (un -Syu interrompu) feraient d'un -S une mise à jour partielle.
        for cmd in (["pacman", "-Syu" if en_retard else "-S", "--needed", *plan["manquants"]] if plan["manquants"] else None,
                    ["pacman", "-D", "--asexplicit", *plan["a_expliciter"]] if plan["a_expliciter"] else None):
            if cmd and (code := agir(cmd)):
                return code
        for cibles, question, cmd in (
                (plan["excedent_requis"], "Marquer ces {n} paquets comme dépendances ? [o/N] ",
                 ["pacman", "-D", "--asdeps"]),
                (retirables, "Retirer ces {n} paquets ? [o/N] ", ["pacman", "-Rns"])):
            if cibles and demander(question.format(n=len(cibles))) and (code := agir([*cmd, *cibles])):
                return code
    except KeyboardInterrupt:
        print("interrompu : rien d'autre n'a été modifié", file=sys.stderr)
        return 130
    if modele["provisoire"]:
        print(f"{len(modele['provisoire'])} paquets provisoires : "
              + ", ".join(f"{p} → {item}" for p, item in sorted(modele["provisoire"].items())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
