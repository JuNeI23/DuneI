#!/usr/bin/env python3
"""Déploiement — installe la configuration de DuneI dans le dossier de configuration de l'utilisateur.

Chaque destination de DESTINATIONS planifie ses propres actions ; toutes sont inspectées avant la
moindre modification, et une seule erreur suffit à tout refuser. config/ est déployé par lien
symbolique et generated/ par copie atomique. Le script n'écrase jamais un fichier sans le garder,
sauf rtk, qui appartient à DuneI : un rtk d'une autre version est remplacé (annoncé), un fichier occupant une destination de l'atelier est
mis de côté sous le nom .avant-dunei, et un lien remplacé par un fichier est repris dans le clone.

- hypr : au premier passage, une configuration générique existante est conservée sous le nom
  generique.lua, puis remplacée de façon atomique par le point d'entrée DuneI. Hyprland recharge seul.
  Un script de config/hypr/scripts/ non exécutable est refusé.
- fontconfig : generated/fonts.conf est copié vers fontconfig/conf.d/50-dunei.conf. Les applications
  lancées ensuite le lisent ; aucun fc-cache n'est nécessaire.
- coque : generated/motion.json, generated/energie.json, generated/emojis.json, generated/materiau.frag.qsb et generated/vague.frag.qsb sont copiés vers dunei/
  sous le dossier de configuration ; le singleton Theme de la coque Quickshell lit et surveille le premier, avec
  coque-tokens.json qu'écrit le démon de thème, EtatEnergie lit les seuils d'alerte de la batterie (L2-13), le matériau charge le
  shader compilé (L2-34, L2-04). dunei/bureau.json, JSON pur
  {"origine", "fond"}, dit le fond du bureau : posé avec origine « theme » (réécrit si le thème change),
  préservé avec origine « fond », refusé sous toute autre forme. Le lien quickshell/dunei pointe vers
  coque/ du dépôt : la coque de session se lance par qs -c dunei (L2-08).
- theme : le paquet dunei_theme et tokens.toml sont copiés sous $XDG_DATA_HOME/dunei/theme/ (dossier remplacé d'un
  bloc s'il diffère), où le démon de thème les lit ; gtk-4.0/gtk.css reçoit en tête la ligne qui importe dunei.css ;
  « Code - OSS »/User/settings.json reçoit, si elles manquent, la clé window.autoDetectColorScheme, les deux thèmes
  préférés de DuneI et les boutons de fenêtre masqués (jamais réécrit autrement) ; xdg-desktop-portal/hyprland-portals.conf et hypr/xdph.conf, qui désigne le sélecteur de partage d'écran
  (L3-02), sont copiés et, si l'un change, le portail qui le lit est redémarré, ce qui coupe un partage en cours ;
  enfin dunei-theme-appliquer.service est lancé, qui écrit coque-tokens.json, hyprland-tokens.lua et les autres
  cibles à la teinte choisie ; son échec devient une note et n'arrête pas l'installation. theme.json n'est jamais
  créé (D83). Ces étapes suivent l'installation des unités. Pour que Hyprland et la coque aient leurs jetons avant
  le démon, hypr et coque sèment hyprland-tokens.lua et coque-tokens.json depuis generated/ s'ils manquent (L2-26).
- icones : generated/icons/<thème> (nom lu dans tokens.toml, [icons].xdg_theme), et celui des applications KDE ([icons].kde_theme, L3-12)
  et des applications GTK ([icons].gtk_theme, L3-29), sont liés sous
  $XDG_DATA_HOME/icons (~/.local/share/icons par défaut) ; gtk-3.0/settings.ini et gtk-4.0/settings.ini, sous
  le dossier de configuration, nomment ce thème et retirent les boutons de fenêtre (gtk-decoration-layout=:,
  L2-42) ; ils sont marqués DuneI, et un fichier étranger est refusé, jamais écrasé.
  org.gnome.desktop.interface icon-theme et org.gnome.desktop.wm.preferences button-layout (« : », lu par
  Firefox et les applications GTK sous portail) sont réglés par gsettings s'ils diffèrent. Sans gsettings,
  une note le signale (L4-12). Un icon-theme déjà posé par le démon de thème (<gtk_theme>-A ou -B) est gardé, et
  font-name reçoit la police de l'interface, à la taille de kdeglobals (L3-29).
- syntaxe : les thèmes de coloration de KWrite, un par thème et par teinte, sont écrits sous
  $XDG_DATA_HOME/org.kde.syntax-highlighting/themes/ ; ceux que DuneI ne produit plus sont retirés, les autres fichiers
  du dossier restent, comme ceux que le service de thème écrit pour les réglages particuliers (L4-11). kwrite/anonymous.katesession, où KWrite garde l'état de ses barres, est créé menu masqué s'il manque (L3-13).
- polices : chaque police de polices/ (Fraunces, variable, livrée avec sa licence OFL : D239) est copiée vers
  $XDG_DATA_HOME/fonts/dunei/ (~/.local/share/fonts/dunei par défaut), dossier propre à DuneI, puis le cache
  fontconfig de ce dossier est rafraîchi par fc-cache s'il existe et si une copie a eu lieu.
- applis : la configuration de chaque application de DuneI est liée à sa place sous le dossier de
  configuration ; l'application doit être installée. Les autres fichiers de son dossier sont laissés
  en place. Y figurent kitty, le terminal (L1-18, L3-11), le fragment d'environnement uwsm qui donne
  SSH_AUTH_SOCK à la session et electron-flags.conf, qui range les secrets d'Electron dans le trousseau (L2-25).
- trousseau : credential.helper de git vaut libsecret si aucune aide n'est posée (une aide étrangère est
  gardée) ; une note signale l'absence du trousseau « login » ($XDG_DATA_HOME/keyrings/login.keyring), que
  pam_gnome_keyring crée au premier déverrouillage au mot de passe (L2-25).
- navigateur : les deux feuilles de style de Firefox sont liées dans le dossier chrome/ de son profil par défaut, lu dans
  profiles.ini. Sans profil, un signalement invite à ouvrir Firefox une fois ; un fichier étranger n'est jamais remplacé (L3-20).
- bin : chaque fichier exécutable de config/bin/ est lié dans $XDG_BIN_HOME (~/.local/bin par défaut).
  Un fichier non exécutable, ou un fichier ou lien étranger à sa place, est refusé.
- fonds : le dossier des fonds d'écran, nommé par tokens.toml ([bureau].dossier, relatif à $HOME), est créé
  avec ses parents s'il manque ; DuneI n'y copie jamais d'image (L2-27).
- code : l'extension qui porte les deux thèmes DuneI est posée par « code --install-extension » si elle manque au registre de
  Code - OSS ou a changé ; un refus de Code est signalé sans rien bloquer, et rien n'est fait sans Code (L3-25).
- crochets : core.hooksPath du dépôt vaut .githooks, pour que le crochet pre-commit refuse un generated/
  retouché (L1-21). Absent, il est posé ; une autre valeur est refusée.
- maj : checkupdates, paccache, pacdiff, informant, fakeroot et reflector doivent être installés ; les minuteurs
  dunei-precharge.timer, copié par la destination systeme, et reflector.timer sont activés et démarrés avec sudo
  s'ils ne le sont pas ; tant que la liste des miroirs n'est pas de reflector, son service est lancé une fois (L2-39).
- rtk : l'archive épinglée par atelier.toml est téléchargée et vérifiée pendant l'inspection ; le binaire
  est posé de façon atomique dans $XDG_BIN_HOME. Une somme fausse refuse tout.
- atelier : le dépôt privé dunei-atelier est cloné avec gh, ses plugins Claude Code sont installés, puis
  ses fichiers sont liés sous le dossier personnel ; sans gh, sans accès ou sans clone possible, la
  destination est sautée avec une note.
- services : hyprlock doit être installé ; les unités et surcharges de config/systemd/user/ sont
  copiées, l'autostart XDG d'uwsm est masqué (liste blanche de session.toml) ; chaque service ou socket de la
  liste est activé, démarré, ou redémarré si sa configuration change (daemon-reload d'abord). Chaque
  unité de demarrage.retires est désactivée et arrêtée, puis son fichier copié par DuneI supprimé ; sans
  effet si elle est déjà absente. Un service accroché à la session hors de la liste est signalé, jamais désactivé.
  Cette étape précède les fichiers système : un échec de sudo ne laisse jamais l'ancienne échelle active.
- systeme : chaque fichier de systeme/ est copié sous la racine du système, /etc compris, avec sudo, et
  seulement s'il manque ou diffère ; {utilisateur} est rempli par l'utilisateur courant ; un fichier de
  logind.conf.d recharge logind, sans le redémarrer ; un fichier sous etc/systemd/system recharge systemd ;
  un fichier sous etc/NetworkManager/ recharge NetworkManager, sans couper les connexions. Un fichier de
  paquet tout en commentaires est repris ; tout autre fichier étranger est refusé. Une note signale une pile
  system-auth qui ne concorde plus avec la règle PAM de polkit (L2-24). Le compte courant
  doit appartenir au groupe wheel : le panneau réseau écrit les profils système par polkit (L2-11).
- socle : chaque unité système de services.toml (liste blanche, sur le modèle de session.toml) est activée
  et démarrée avec sudo si elle ne l'est pas ; si ufw.service y figure et que etc/ufw/ufw.conf n'indique
  pas ENABLED=yes, le pare-feu est allumé (ufw --force enable) après l'activation du service (L1-25).
- connexion : greetd et tuigreet doivent être installés ; si display-manager.service ne désigne pas
  greetd, une seule commande, systemctl enable --force, fait pointer l'alias vers greetd, pour le
  démarrage suivant : aucun instant sans gestionnaire. Refus en root.

    python3 deploy.py [--dry-run]
"""

from __future__ import annotations

import argparse
import configparser
import contextlib
import grp
import hashlib
import json
import os
import pwd
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
from collections.abc import Iterable, Mapping
from pathlib import Path

import atelier
import generate_curseurs
from atelier import bin_home
from dunei_theme.emitters import code, syntaxe
from dunei_theme.model import defaut, load

REPO = Path(__file__).resolve().parent
ENTRY = "config/hypr/hyprland.lua"            # Point d'entrée, lié sous hypr/hyprland.lua.
SCRIPTS = "config/hypr/scripts"               # Scripts lancés par Hyprland : chacun doit être exécutable.
LINKS = ("config/hypr/modules", "config/hypr/machines", "config/hypr/donnees",
         SCRIPTS, "config/hypr/hyprlock.conf", "config/hypr/hyprlock-ouverture.conf")   # Écrits à la main, liés sous hypr/ à leur nom.
# Fichiers de generated/ lus par Hyprland. energie.lua et hyprland-layers.lua d'abord : des modules liés, donc
# déjà à jour, en dépendent (regles.lua pour le second), et une recharge déclenchée par une autre copie les trouve
# ainsi déjà en place.
# hyprland-tokens.lua appartient au démon de thème, qui l'écrit à la teinte choisie (L2-26) : il n'est copié (SEMIS)
# que s'il manque, à la première installation, pour que le point d'entrée, qui l'exige, se charge avant le démon.
COPIES = ("energie.lua", "hyprland-layers.lua", "hyprland-rules.lua", "hyprland-binds.lua", "motion.lua")
# Sorties du démon de thème semées depuis generated/ quand elles manquent (teinte par défaut), jamais remplacées
# ensuite : Hyprland sous hypr/generated/, la coque sous dunei/ (L2-26).
SEMIS = {"hypr": "hyprland-tokens.lua", "coque": "coque-tokens.json"}
GENERIC = "generique.lua"                     # Nom donné à la configuration générique de la machine.
TEMP = ".{}.dunei"                            # Nom temporaire, sans extension .lua, invisible pour require.
POLICES = ("fonts", "dunei")                  # Dossier des polices livrées, sous le dossier de données.
FONTCONFIG = ("fonts.conf", "conf.d/50-dunei.conf")  # Fichier de generated/ → chemin sous fontconfig/.
MARK = "GÉNÉRÉ depuis tokens.toml"                    # Avertissement de deuxième ligne : le fichier est à DuneI.
IDLE = ("hypridle.conf", "GÉNÉRÉ depuis energie.toml")       # Fichier de generated/ copié sous hypr/, et sa marque.
# Fichiers de generated/ copiés sous dunei/ : nom, marque de deuxième ligne et cible make qui le produit. Le shader
# compilé est binaire et n'a pas de marque (None) : dans dunei/, dossier propre à DuneI, son nom suffit. coque-tokens.json
# appartient au démon de thème (L2-26).
COQUE = (("motion.json", "GÉNÉRÉ depuis motion.toml", "motion"),
         ("energie.json", "GÉNÉRÉ depuis energie.toml", "energie"),
         ("emojis.json", "GÉNÉRÉ depuis emojis/emojis.toml", "emojis"),
         ("materiau.frag.qsb", None, "shaders"),
         ("vague.frag.qsb", None, "shaders"))
BUREAU = "bureau.json"                                       # État du fond du bureau lu par la coque, sous dunei/ (L2-08).
FOND = "dune.jpg"                                           # Fond d'écran de DuneI, sous fonds/ : posé dans le dossier des fonds (L4-23).
BUREAU_ORIGINES = ("theme", "fond")                          # Origines reconnues : suit le thème, ou fond choisi (préservé).
SYNTAXE = syntaxe.DOSSIER                                     # Thèmes de coloration, sous $XDG_DATA_HOME (L3-13).
# État des barres de KWrite, sous $XDG_DATA_HOME : absent, KWrite montre son menu quel que soit kwriterc (L3-13).
SESSION_KWRITE = (("kwrite", "anonymous.katesession"), "[MainWindow0 Settings]\nMenuBar=Disabled\n")
SYSTEME = "systeme"                                          # Arborescence copiée sous la racine du système.
SYSTEM_MARK = "Posé par DuneI"                               # Marque de deuxième ligne d'un fichier système.
SERVICE = "hypridle.service"                                 # Service de l'échelle d'inactivité, redémarré si hypridle.conf change.
SESSION = "session.toml"                                     # Liste blanche du démarrage de session (L1-10).
SESSION_VERSION = "0.1.0"
UNITES = "config/systemd/user"                               # Unités et surcharges utilisateur du dépôt, copiées sous systemd/user/.
MASQUE = "systemd/user/wayland-session-xdg-autostart@.target"  # Autostart XDG d'uwsm, masqué : liste blanche.
SESSION_WANTS = "systemd/user/graphical-session.target.wants"  # Services accrochés à la session graphique.
PAM_REGLES = ("etc/pam.d/polkit-1", "etc/pam.d/sudo", "etc/pam.d/hyprlock")  # Piles écrites en toutes lettres (L2-24, L2-37).
PAM_SOURCE = "etc/pam.d/system-auth"                         # Pile du système dont la règle est reprise.
PAM_OPTIONS = "authtok_err=die conv_err=die "                # Seul écart voulu : une annulation ne compte pas.
PAM_AJOUTS = ("pam_fprintd.so", "pam_gnome_keyring.so")      # Modules ajoutés par DuneI, absents de system-auth (L2-37, L2-25).
AIDE_GIT = ("credential.helper", "libsecret")                # Aide d'identifiants de git, posée si aucune ne l'est (L2-25).
COFFRE = "keyrings/login.keyring"                            # Trousseau « login » sous le dossier de données (L2-25).
CHAMP = b"{utilisateur}"                                     # Champ des fichiers système, rempli par l'utilisateur courant.
CONNEXION = ("greetd", "tuigreet")                           # Gestionnaire de connexion et écran provisoire exigés (L1-10).
GESTIONNAIRE = "greetd.service"
DM = "etc/systemd/system/display-manager.service"            # Alias du gestionnaire de connexion actif, sous la racine.
VERROUILLEUR = "hyprlock"                                    # Verrouilleur exigé, lancé par dunei-verrou (L2-22).
# Configuration liée sous le dossier de configuration : (exécutable exigé, paquet, source, cible). Sans exécutable
# (None), le fichier est lié sans contrôle : electron-flags.conf vaut pour toute application Electron installée.
APPLIS = (("kitty", "kitty", "config/kitty/kitty.conf", "kitty/kitty.conf"),   # Terminal (L1-18, L3-11).
          ("uwsm", "uwsm", "config/uwsm/env.d/dunei-ssh-agent", "uwsm/env.d/dunei-ssh-agent"),  # SSH_AUTH_SOCK (L2-25).
          ("uwsm", "uwsm", "config/uwsm/env.d/dunei-curseurs", "uwsm/env.d/dunei-curseurs"),  # Thème de curseurs (L2-43).
          (None, None, "config/electron-flags.conf", "electron-flags.conf"))  # Secrets d'Electron au trousseau (L2-25).
# Feuilles de style de Firefox, liées dans le dossier chrome/ de son profil par défaut (L3-20).
FEUILLES_FIREFOX = ("config/firefox/userChrome.css", "config/firefox/userContent.css")
# Exécutable exigé hors APPLIS → paquet qui le fournit ; paquets.toml doit déclarer chacun de ces paquets.
PAQUETS = {"greetd": "greetd", "tuigreet": "greetd-tuigreet", "hyprlock": "hyprlock", "hypridle": "hypridle",
           "checkupdates": "pacman-contrib", "paccache": "pacman-contrib", "pacdiff": "pacman-contrib",
           "informant": "informant", "fakeroot": "fakeroot", "reflector": "reflector",
           "hyprcursor-util": "hyprcursor", "rsvg-convert": "librsvg", "xcursorgen": "xorg-xcursorgen"}
OUTILS_CURSEURS = ("hyprcursor-util", "rsvg-convert", "xcursorgen")  # Compilation des thèmes de curseurs (L2-43).
OUTILS_MAJ = ("checkupdates", "paccache", "pacdiff", "informant", "fakeroot", "reflector")  # Exécutables de la mise à jour, exigés par la destination maj.
BIN = "config/bin"                                           # Exécutables de l'utilisateur, liés sous bin_home.
SOCLE = "services.toml"                                      # Liste blanche des unités système activées (L1-25).
SOCLE_VERSION = "0.1.0"
SUFFIXES = (".service", ".socket", ".timer")                 # Types d'unité admis dans services.toml.
SUFFIXES_SESSION = (".service", ".socket", ".path")          # Types d'unité admis dans session.toml (gcr-ssh-agent.socket L2-25, dunei-theme.path L2-26).
UFW_CONF = "etc/ufw/ufw.conf"                                # Configuration d'ufw sous la racine : ENABLED=yes si le pare-feu est allumé.
MINUTEURS = ("dunei-precharge.timer", "reflector.timer")    # Préchargement quotidien (posé par systeme/), tri hebdomadaire des miroirs (L2-39).
MIROIRS = "etc/pacman.d/mirrorlist"                          # Liste des miroirs de pacman, sous la racine (L2-39).
MIROIRS_ENTETE = "generated by Reflector"                    # En-tête qu'y écrit reflector : la liste est déjà triée.
MIROIRS_TRI = "reflector.service"                            # Service du tri, lancé une fois sur une liste non triée.
GTK_SETTINGS = ("gtk-3.0/settings.ini", "gtk-4.0/settings.ini")  # Réglages GTK, sous le dossier de configuration, qui nomment le thème d'icônes.
CURSEUR = ("DuneI-Curseurs", 24)                             # Nom stable et taille du curseur (L2-43), comme curseurs.toml.
POLICE = ("org.gnome.desktop.interface", "font-name")          # Police des applications GTK et de l'interface de Firefox (L3-29).
GSETTINGS = ("org.gnome.desktop.interface", "icon-theme")    # Schéma et clé GSettings du thème d'icônes (lus par GTK sous portail).
BOUTONS = ("org.gnome.desktop.wm.preferences", "button-layout", ":")  # Barres GTK et Firefox sans boutons : les pastilles de la coque les remplacent (L2-42).
GROUPE_ADMIN = "wheel"                                       # Groupe exigé : polkit lui laisse écrire les profils réseau système (L2-11).
CROCHETS = ".githooks"                                       # Crochets git du dépôt (L1-21), valeur relative de core.hooksPath.
THEME_LIB = ("dunei", "theme")                               # Dossier du générateur, sous le dossier de données, lu par le démon (L2-26).
THEME_SOURCES = ("dunei_theme", "tokens.toml")               # Ce que le démon y lit : le paquet et les jetons.
DEMON = "dunei-theme-appliquer.service"                      # Service du démon, lancé une fois par make install.
# Sorties du démon déjà posées hors d'un dossier propre à DuneI : chacune doit porter la marque MARK en deuxième ligne,
# sans quoi le démon écraserait un fichier étranger. hyprland-tokens.lua vit sous hypr/generated/, à DuneI, comme COPIES.
SORTIES_DEMON = ("dunei/coque-tokens.json",)
GTK4_CSS = ("gtk-4.0/gtk.css", '@import url("dunei.css");')  # Feuille GTK4 de l'utilisateur et l'import ajouté en tête.
# Réglages de Code : la clé qui suit le portail, le thème préféré de chaque moment, et les boutons de fenêtre masqués, que
# les pastilles de la coque remplacent (L3-25, L2-42).
CODE = ("Code - OSS/User/settings.json", (("window.autoDetectColorScheme", True), ("workbench.preferredLightColorTheme", code.NOMS["jour"]),
                                          ("workbench.preferredDarkColorTheme", code.NOMS["nuit"]), ("window.controlsStyle", "hidden")))
EXTENSIONS_CODE = ".vscode-oss/extensions"                   # Extensions de Code - OSS, sous $HOME.
# Réglages des portails : source, cible, et service redémarré quand le fichier change.
PORTAILS = (("config/xdg-desktop-portal/hyprland-portals.conf", "xdg-desktop-portal/hyprland-portals.conf", "xdg-desktop-portal.service"),
            ("config/hypr/xdph.conf", "hypr/xdph.conf", "xdg-desktop-portal-hyprland.service"))


def config_home(env: Mapping[str, str]) -> Path:
    """Dossier de configuration racine de l'utilisateur.

    Entrée : env — environnement, os.environ en usage normal.
    Sortie : $XDG_CONFIG_HOME, ou ~/.config si la variable est absente ou vide.
    Erreurs : aucune. Dépendances : aucune.
    """
    return Path(env.get("XDG_CONFIG_HOME") or Path(env.get("HOME") or os.path.expanduser("~")) / ".config")


def data_home(env: Mapping[str, str]) -> Path:
    """Dossier de données racine de l'utilisateur.

    Entrée : env — environnement, os.environ en usage normal.
    Sortie : $XDG_DATA_HOME, ou ~/.local/share si la variable est absente ou vide.
    Erreurs : aucune. Dépendances : aucune.
    """
    return Path(env.get("XDG_DATA_HOME") or Path(env.get("HOME") or os.path.expanduser("~")) / ".local" / "share")


def system_root(env: Mapping[str, str]) -> Path:
    """Racine du système où les fichiers de systeme/ sont copiés.

    Entrée : env — environnement, os.environ en usage normal.
    Sortie : $DUNEI_SYSROOT, réservé aux tests, ou / si la variable est absente ou vide.
    Erreurs : aucune. Dépendances : aucune.
    """
    return Path(env.get("DUNEI_SYSROOT") or "/")


def utilisateur() -> str:
    """Nom de l'utilisateur qui lance le déploiement.

    Entrée : aucune. Sortie : nom du compte de l'uid courant.
    Erreurs : KeyError si l'uid n'a pas de compte. Dépendances : pwd.
    """
    return pwd.getpwuid(os.getuid()).pw_name


def groupes_utilisateur() -> list[str]:
    """Noms des groupes du compte courant dans la session en cours.

    Entrée : aucune. Sortie : noms des groupes effectifs du processus (os.getgroups).
    Erreurs : aucune ; un gid sans nom de groupe est ignoré. Dépendances : os, grp.
    """
    noms = []
    for gid in os.getgroups():
        with contextlib.suppress(KeyError):
            noms.append(grp.getgrgid(gid).gr_name)
    return noms


def _links_to(link: Path, target: Path) -> bool:
    """Correspondance exacte d'un lien symbolique avec sa cible attendue.

    Entrées : link — chemin à examiner ; target — cible absolue attendue.
    Sortie : vrai si link est un lien dont la cible est exactement target.
    Erreurs : aucune pour un lien lisible. Dépendances : os.readlink.
    """
    return link.is_symlink() and Path(os.readlink(link)) == target


def _plan_lien(src: Path, link: Path) -> tuple[list[tuple], list[str]]:
    """Inspection d'un lien à poser vers un fichier du dépôt, sans aucune modification.

    Entrées : src — fichier du dépôt ; link — chemin du lien.
    Sortie : (création du dossier parent s'il manque, puis du lien ; rien si le lien est déjà le bon ; erreurs).
    Erreurs : aucune exception ; parent qui n'est pas un dossier réel, fichier ou lien étranger à la place du lien
              deviennent des messages. Dépendances : _links_to.
    """
    if link.parent.is_symlink() or (link.parent.exists() and not link.parent.is_dir()):
        return [], [f"{link.parent} existe mais n'est pas un dossier réel"]
    if link.is_symlink() or link.exists():
        return [], [] if _links_to(link, src) else [f"{link} existe mais n'est pas un lien vers {src} : le déplacer, puis relancer"]
    return ([] if link.parent.exists() else [("mkdir", link.parent)]) + [("link", src, link)], []


def _ours(path: Path, mark: str = MARK) -> bool:
    """Reconnaissance d'un fichier posé par DuneI, à son avertissement de génération.

    Entrées : path — fichier existant à examiner ; mark — texte attendu en deuxième ligne (MARK par défaut).
    Sortie : vrai si la deuxième ligne porte mark ; faux si elle ne le porte pas ou si le fichier
             est illisible (dossier, droits, encodage).
    Erreurs : aucune. Dépendances : MARK.
    """
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError):
        return False
    return len(lines) > 1 and mark in lines[1]


def plan_hypr(repo: Path, home: Path) -> tuple[list[tuple], list[str]]:
    """Inspection de la destination Hyprland, sans aucune modification.

    Entrées : repo — racine du dépôt ; home — dossier de configuration racine.
    Sortie : (actions dans l'ordre d'exécution, erreurs).
    Erreurs : aucune exception ; chaque problème devient un message, dont un script de SCRIPTS non
              exécutable, que Hyprland ne pourrait pas lancer (spec 3.7).
    Dépendances : _links_to, _ours, os.access.
    """
    dest = home / "hypr"
    actions, err = [], []
    sources = [repo / ENTRY] + [repo / d for d in LINKS] + [repo / "generated" / f for f in (SEMIS["hypr"], *COPIES)]
    sources.append(repo / "generated" / IDLE[0])
    err += [f"source manquante : {s} (lancer make tokens motion energie)" for s in sources if not s.exists()]
    err += [f"{p} n'est pas exécutable : chmod 755 {p}" for p in sorted((repo / SCRIPTS).glob("*"))
            if p.is_file() and not os.access(p, os.X_OK)]
    if dest.is_symlink() or (dest.exists() and not dest.is_dir()):
        return actions, err + [f"{dest} existe mais n'est pas un dossier réel"]
    if not dest.exists():
        actions.append(("mkdir", dest))

    generated = dest / "generated"
    if generated.is_symlink() or (generated.exists() and not generated.is_dir()):
        err.append(f"{generated} existe mais n'est pas un dossier réel")
    elif not generated.exists():
        actions.append(("mkdir", generated))
    semis = generated / SEMIS["hypr"]
    actions += [] if semis.exists() or semis.is_symlink() else [("copy", repo / "generated" / SEMIS["hypr"], semis)]
    actions += [("copy", repo / "generated" / f, generated / f) for f in COPIES]

    idle = dest / IDLE[0]
    if idle.is_symlink() or (idle.exists() and not _ours(idle, IDLE[1])):
        err.append(f"{idle} existe mais n'a pas été posé par DuneI")
    else:
        actions.append(("copy", repo / "generated" / IDLE[0], idle))

    for d in LINKS:
        src, link = repo / d, dest / Path(d).name
        if link.is_symlink() or link.exists():
            if not _links_to(link, src):
                err.append(f"{link} existe mais n'est pas un lien vers {src}"
                           + (f" : il pointe vers {os.readlink(link)}" if link.is_symlink() else ""))
        else:
            actions.append(("link", src, link))

    entry, generic = dest / "hyprland.lua", dest / GENERIC
    if entry.is_symlink():
        if not _links_to(entry, repo / ENTRY):
            err.append(f"{entry} est un lien vers {os.readlink(entry)}, et non vers {repo / ENTRY}")
    elif entry.is_file():
        if generic.is_symlink() or generic.exists():
            err.append(f"{entry} et {generic} existent tous deux : la bascule écraserait l'un d'eux")
        else:
            actions.append(("switch", repo / ENTRY, entry, generic))
    elif entry.exists():
        err.append(f"{entry} existe mais n'est ni un fichier ni un lien")
    elif (dest / "hyprland.conf").exists():
        err.append(f"{dest / 'hyprland.conf'} existe : Hyprland l'ignorerait au profit du point d'entrée DuneI ; "
                   "le convertir en hyprland.lua d'abord")
    else:
        actions.append(("link", repo / ENTRY, entry))
    return actions, err


def plan_fontconfig(repo: Path, home: Path) -> tuple[list[tuple], list[str]]:
    """Inspection de la destination fontconfig, sans aucune modification.

    Entrées : repo — racine du dépôt ; home — dossier de configuration racine.
    Sortie : (actions dans l'ordre d'exécution, erreurs).
    Erreurs : aucune exception ; source absente, dossier qui n'en est pas un, fichier ou lien
              étranger à la place de 50-dunei.conf deviennent des messages.
    Dépendances : _ours, FONTCONFIG.
    """
    src, dest = repo / "generated" / FONTCONFIG[0], home / "fontconfig" / FONTCONFIG[1]
    actions, err = [], []
    if not src.exists():
        err.append(f"source manquante : {src} (lancer make tokens)")
    for d in (dest.parent.parent, dest.parent):
        if d.is_symlink() or (d.exists() and not d.is_dir()):
            return actions, err + [f"{d} existe mais n'est pas un dossier réel"]
        if not d.exists():
            actions.append(("mkdir", d))
    if dest.is_symlink() or (dest.exists() and not _ours(dest)):
        err.append(f"{dest} existe mais n'a pas été posé par DuneI")
    return actions + [("copy", src, dest)], err


def _plan_bureau(repo: Path, dossier: Path) -> tuple[list[tuple], list[str]]:
    """Inspection de bureau.json, l'état du fond du bureau que lit la coque (L2-08).

    Entrées : repo — racine du dépôt ; dossier — dossier dunei/ sous la configuration (déjà validé).
    Sortie : (une action ("ecrire", chemin, texte) si le fichier manque, sinon aucune ; erreurs). Un fichier
             existant d'origine « fond » ou « theme » est préservé tel quel : le démon de thème tient le fond
             courant, que generated/ (teinte par défaut) ne connaît pas.
    Erreurs : aucune exception ; tokens absents ou sans bureau.fond (l'absence seule est déjà signalée
              par COQUE), fichier présent illisible, non-objet ou d'origine inconnue deviennent des messages.
    Dépendances : json, BUREAU, BUREAU_ORIGINES.
    """
    src, dest = repo / "generated" / "coque-tokens.json", dossier / BUREAU
    try:
        fond = json.loads(src.read_text(encoding="utf-8"))["bureau"]["fond"]
    except FileNotFoundError:
        return [], []
    except (OSError, ValueError, KeyError, TypeError):
        return [], [f"{src} ne porte pas bureau.fond (lancer make tokens)"]
    texte = json.dumps({"origine": "theme", "fond": fond}, ensure_ascii=False) + "\n"
    if dest.is_symlink() or dest.is_dir():
        return [], [f"{dest} existe mais n'est pas un fichier réel"]
    if not dest.exists():
        return [("ecrire", dest, texte)], []
    try:
        actuel = json.loads(dest.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        actuel = None
    if not isinstance(actuel, dict) or actuel.get("origine") not in BUREAU_ORIGINES:
        return [], [f"{dest} existe mais n'a pas été posé par DuneI (JSON illisible ou origine inconnue)"]
    return [], []


def plan_coque(repo: Path, home: Path) -> tuple[list[tuple], list[str]]:
    """Inspection de la destination de la coque, sans aucune modification (L2-34, L2-08).

    Entrées : repo — racine du dépôt ; home — dossier de configuration racine.
    Sortie : (création de dunei/ s'il manque, copie de chaque fichier de COQUE, semis de coque-tokens.json s'il
             manque (SEMIS), écriture éventuelle de
             bureau.json, puis lien quickshell/dunei vers repo/coque, après création de quickshell/ ;
             erreurs).
    Erreurs : aucune exception ; source absente, dunei ou quickshell qui n'est pas un dossier réel, fichier
              ou lien étranger à la place d'un fichier marqué, d'un lien ou de bureau.json, ou lien à la
              place du shader, deviennent des messages.
    Dépendances : _ours, _links_to, _plan_bureau, COQUE, SEMIS.
    """
    dossier, actions, err = home / "dunei", [], []
    if dossier.is_symlink() or (dossier.exists() and not dossier.is_dir()):
        return actions, [f"{dossier} existe mais n'est pas un dossier réel"]
    if not dossier.exists():
        actions.append(("mkdir", dossier))
    for nom, marque, cible in COQUE:
        src, dest = repo / "generated" / nom, dossier / nom
        if not src.exists():
            err.append(f"source manquante : {src} (lancer make {cible})")
        if dest.is_symlink() or (marque and dest.exists() and not _ours(dest, marque)):
            err.append(f"{dest} existe mais n'a pas été posé par DuneI")
        actions.append(("copy", src, dest))
    src, semis = repo / "generated" / SEMIS["coque"], dossier / SEMIS["coque"]
    if not (semis.exists() or semis.is_symlink()):
        err += [] if src.exists() else [f"source manquante : {src} (lancer make tokens)"]
        actions.append(("copy", src, semis))
    a, e = _plan_bureau(repo, dossier)
    actions, err = actions + a, err + e
    qs, src, link = home / "quickshell", repo / "coque", home / "quickshell" / "dunei"
    if qs.is_symlink() or (qs.exists() and not qs.is_dir()):
        err.append(f"{qs} existe mais n'est pas un dossier réel")
    elif link.is_symlink() or link.exists():
        if not _links_to(link, src):
            err.append(f"{link} existe mais n'est pas un lien vers {src} : le déplacer, puis relancer")
    else:
        actions += ([] if qs.exists() else [("mkdir", qs)]) + [("link", src, link)]
    return actions, err


def _arbre(racine: Path) -> dict[Path, bytes]:
    """Contenu des fichiers de THEME_SOURCES sous une racine, caches Python exclus.

    Entrée : racine — dossier qui contient (ou contiendra) dunei_theme/ et tokens.toml.
    Sortie : chemin relatif à racine → octets, pour chaque fichier hors __pycache__ ; vide si rien n'existe.
    Erreurs : OSError si un fichier existant est illisible. Dépendances : THEME_SOURCES.
    """
    fichiers = [p for n in THEME_SOURCES for p in ([racine / n] if (racine / n).is_file() else (racine / n).rglob("*"))]
    return {p.relative_to(racine): p.read_bytes() for p in fichiers if p.is_file() and "__pycache__" not in p.parts}


def _plan_texte(chemin: Path, nouveau) -> tuple[list[tuple], list[str]]:
    """Écriture planifiée d'un fichier texte de l'utilisateur, créé ou complété sans jamais être écrasé.

    Entrées : chemin — fichier visé ; nouveau — fonction (texte actuel ou None si absent) → texte à écrire, None si
              rien n'est à faire ; elle lève ValueError si le fichier ne peut être complété sans être réécrit.
    Sortie : (création du dossier parent s'il manque, puis ("ecrire", chemin, texte) si nouveau en donne un ; erreurs).
    Erreurs : aucune exception ; parent ou fichier qui n'est pas réel, fichier illisible ou refusé par nouveau
              deviennent des messages. Dépendances : aucune.
    """
    if chemin.parent.is_symlink() and not chemin.parent.is_dir() or chemin.parent.exists() and not chemin.parent.is_dir():
        return [], [f"{chemin.parent} existe mais n'est pas un dossier"]
    if chemin.is_symlink() or chemin.is_dir():
        return [], [f"{chemin} existe mais n'est pas un fichier réel : DuneI ne le complète pas"]
    try:
        texte = nouveau(chemin.read_text(encoding="utf-8") if chemin.exists() else None)
    except (OSError, UnicodeDecodeError, ValueError) as e:
        return [], [f"{chemin} : {e}"]
    if texte is None:
        return [], []
    return ([] if chemin.parent.exists() else [("mkdir", chemin.parent)]) + [("ecrire", chemin, texte)], []


def _import_gtk4(texte: str | None) -> str | None:
    """Ligne d'import de dunei.css ajoutée en tête de gtk.css, si elle manque.

    Entrée : texte — contenu actuel de gtk.css, None s'il est absent.
    Sortie : texte complet à écrire, ou None si une ligne porte déjà l'import. Erreurs : aucune.
    Dépendances : GTK4_CSS.
    """
    if texte is not None and GTK4_CSS[1] in (l.strip() for l in texte.splitlines()):
        return None
    return f"{GTK4_CSS[1]}\n{texte or ''}"


def _cle_code(texte: str | None) -> str | None:
    """Clés de CODE ajoutées aux réglages de Code - OSS, sans réécrire le reste (JSONC).

    Entrée : texte — contenu actuel de settings.json, None s'il est absent.
    Sortie : objet de ces seules clés si le fichier manque ou n'est que blancs ; None si toutes y figurent déjà comme
             chaînes (une mention en commentaire ne compte pas) ; sinon le texte avec les clés manquantes insérées juste
             après l'accolade ouvrante, trouvée après les blancs et commentaires de tête, suivies d'une virgule si l'objet
             n'est pas vide. Le reste, commentaires et fins de ligne compris, reste au caractère près : une clé présente
             garde sa valeur, choix de JuneI.
    Erreurs : ValueError si le premier élément hors blancs et commentaires n'est pas une accolade ouvrante (fichier
              corrompu ou commentaire non fermé). Dépendances : re, json, CODE.
    """
    paires = [(json.dumps(cle), json.dumps(valeur)) for cle, valeur in CODE[1]]
    if texte is None or not texte.strip():
        return "{\n" + ",\n".join(f"  {c}: {v}" for c, v in paires) + "\n}\n"
    # Chaînes et commentaires dans l'ordre du texte : une chaîne n'est jamais lue comme commentaire, ni l'inverse.
    lues = {m.group() for m in re.finditer(r'"(?:\\.|[^"\\])*"|//[^\n]*|/\*.*?\*/', texte, re.S)}
    manquantes = [f"  {c}: {v}" for c, v in paires if c not in lues]
    if not manquantes:
        return None
    i = re.match(r"\ufeff?(?:\s+|//[^\n]*|/\*.*?\*/)*", texte, re.S).end()
    if texte[i:i + 1] != "{":
        raise ValueError("pas d'accolade ouvrante après les commentaires de tête : fichier corrompu, à corriger à la main")
    fin = "\r\n" if "\r\n" in texte else "\n"
    vide = texte[i + 1:].lstrip().startswith("}")
    return f"{texte[:i + 1]}{fin}{f',{fin}'.join(manquantes)}{'' if vide else ','}{fin if vide else ''}{texte[i + 1:]}"


def plan_code(repo: Path, home: Path) -> tuple[list[tuple], list[str]]:
    """Inspection de l'extension de Code - OSS qui porte les thèmes DuneI, sans aucune modification (L3-25).

    Entrées : repo — racine du dépôt ; home — dossier de configuration racine, inutilisé : Code range ses extensions sous $HOME.
    Sortie : (("extension-code", octets de l'archive) si l'extension manque au registre de Code ou si son manifeste a changé,
             rien si elle est à jour ou si Code est absent ; erreurs). Les couleurs, elles, sont l'affaire du démon de thème.
    Erreurs : aucune exception ; registre ou manifeste illisible vaut une extension à poser ; tokens.toml absent ou
              incomplet devient un message. Dépendances : shutil.which, emitters.code, model.load, model.defaut.
    """
    if not shutil.which("code"):
        return [], []
    dossier = Path(os.environ.get("HOME") or os.path.expanduser("~")) / EXTENSIONS_CODE
    try:
        registre = json.loads((dossier / "extensions.json").read_text(encoding="utf-8"))
        pose = json.loads((dossier / code.DOSSIER / "package.json").read_text(encoding="utf-8"))
        if any(e.get("relativeLocation") == code.DOSSIER for e in registre) and pose.get("contributes") == code.MANIFESTE["contributes"]:
            return [], []
    except (OSError, ValueError, AttributeError, TypeError):
        pass
    try:
        data = load(repo / "tokens.toml")
        return [("extension-code", code.paquet(code.jeu(data, defaut(data)[0], data["theme"]["hue"])))], []
    except (OSError, ValueError, KeyError, IndexError, StopIteration) as e:
        return [], [f"thème de Code - OSS : {e!r}"]


def plan_theme(repo: Path, home: Path) -> tuple[list[tuple], list[str]]:
    """Inspection de la destination du démon de thème, sans aucune modification (L2-26).

    Entrées : repo — racine du dépôt ; home — dossier de configuration racine.
    Sortie : (actions, erreurs). Dans l'ordre : création de $XDG_DATA_HOME/dunei/ s'il manque et remplacement du
             dossier theme/ (dunei_theme et tokens.toml) s'il diffère du dépôt ; import de dunei.css en tête de
             gtk-4.0/gtk.css ; clés de CODE dans les réglages de Code - OSS ; copie de
             chaque réglage de PORTAILS suivie du redémarrage de son service s'il change ; enfin ("theme", DEMON),
             lancement non bloquant du démon, qui écrit coque-tokens.json et hyprland-tokens.lua. theme.json n'est jamais visé (D83).
    Erreurs : aucune exception ; source absente, dossier qui n'en est pas un, sortie du démon ou portail sans la
              marque de DuneI, gtk.css ou settings.json non réel ou illisible, settings.json sans accolade
              deviennent des messages.
    Dépendances : data_home, _arbre, _plan_texte, _import_gtk4, _cle_code, _ours, MARK, SYSTEM_MARK, THEME_LIB,
                  THEME_SOURCES, SORTIES_DEMON, GTK4_CSS, CODE, PORTAILS, DEMON.
    """
    lib, actions = data_home(os.environ).joinpath(*THEME_LIB), []
    err = [f"source manquante : {repo / n}" for n in THEME_SOURCES if not (repo / n).exists()]
    err += [f"{home / r} existe mais n'a pas été posé par DuneI : le démon de thème l'écraserait" for r in SORTIES_DEMON
            if (home / r).is_symlink() or ((home / r).exists() and not _ours(home / r))]
    if any(d.is_symlink() or (d.exists() and not d.is_dir()) for d in (lib.parent, lib)):
        err.append(f"{lib} ou son parent existe mais n'est pas un dossier réel")
    elif not err and _arbre(lib) != _arbre(repo):
        actions += ([] if lib.parent.exists() else [("mkdir", lib.parent)]) + [("bibliotheque", repo, lib)]
    for rel, nouveau in ((GTK4_CSS[0], _import_gtk4), (CODE[0], _cle_code)):
        a, e = _plan_texte(home / rel, nouveau)
        actions, err = actions + a, err + e
    for source, cible, service in PORTAILS:
        src, dest = repo / source, home / cible
        if not src.exists():
            err.append(f"source manquante : {src}")
        elif dest.parent.is_symlink() or (dest.parent.exists() and not dest.parent.is_dir()):
            err.append(f"{dest.parent} existe mais n'est pas un dossier réel")
        elif dest.is_symlink() or (dest.exists() and not _ours(dest, SYSTEM_MARK)):
            err.append(f"{dest} existe mais n'a pas été posé par DuneI")
        elif not dest.exists() or dest.read_bytes() != src.read_bytes():
            actions += ([] if dest.parent.exists() else [("mkdir", dest.parent)]) + [("copy", src, dest), ("restart", service)]
    return actions + [("theme", DEMON)], err


def plan_icones(repo: Path, home: Path) -> tuple[list[tuple], list[str]]:
    """Inspection du déploiement du thème d'icônes DuneI, sans aucune modification (L4-12).

    Entrées : repo — racine du dépôt ; home — dossier de configuration racine.
    Sortie : (création de icons/ sous le dossier de données s'il manque, lien icons/<thème> vers
             generated/icons/<thème>, de même pour les thèmes KDE (L3-12) et GTK (L3-29) s'ils sont nommés, création des dossiers GTK manquants, écriture de chaque settings.ini
             GTK s'il manque ou diffère, puis réglage GSettings du thème d'icônes, des boutons de fenêtre
             et de la police pour chaque valeur qui diffère, sauf un thème d'icônes posé par le démon de thème ; erreurs). Sans gsettings, ou s'il ne répond pas, une seule
             note gsettings-absent remplace les réglages.
    Erreurs : aucune exception ; nom de thème ou police illisible dans tokens.toml, source manquante, lien étranger ou
              dossier réel à la place du lien, dossier GTK qui n'est pas un dossier réel, settings.ini
              sans la marque de DuneI, deviennent des messages.
    Dépendances : tomllib, data_home, _plan_lien, _ours, shutil.which, subprocess, MARK, GTK_SETTINGS, GSETTINGS,
                  BOUTONS, POLICE.
    """
    try:
        with (repo / "tokens.toml").open("rb") as fh:
            jetons = tomllib.load(fh)
        icones, nom = jetons["icons"], jetons["icons"]["xdg_theme"]
        police = f"{jetons['type']['interface']} {jetons['type']['base_size'] * 0.75:g}"  # px de Qt en points, comme kde.emit
    except (OSError, tomllib.TOMLDecodeError, KeyError):
        return [], [f"{repo / 'tokens.toml'} ne donne pas [icons].xdg_theme, ou [type].interface et base_size"]
    icons, actions, err = data_home(os.environ) / "icons", [], []
    for theme in (icones[k] for k in ("xdg_theme", "kde_theme", "gtk_theme") if k in icones):
        src = repo / "generated" / "icons" / theme
        if not src.is_dir():
            err.append(f"source manquante : {src} (lancer make icones)")
        a, e = _plan_lien(src, icons / theme)
        actions += [x for x in a if x not in actions]  # Le dossier icons/ n'est créé qu'une fois.
        err += [x for x in e if x not in err]
    texte = (f"# DuneI — thème d'icônes GTK et barres sans boutons\n# {MARK} — NE PAS MODIFIER À LA MAIN\n[Settings]\n"
             f"gtk-icon-theme-name={nom}\ngtk-decoration-layout={BOUTONS[2]}\n"
             f"gtk-cursor-theme-name={CURSEUR[0]}\ngtk-cursor-theme-size={CURSEUR[1]}\n")
    for rel in GTK_SETTINGS:
        ini = home / rel
        if ini.parent.is_symlink() or (ini.parent.exists() and not ini.parent.is_dir()):
            err.append(f"{ini.parent} existe mais n'est pas un dossier réel")
        elif ini.is_symlink() or (ini.exists() and not _ours(ini)):
            err.append(f"{ini} existe mais n'a pas été posé par DuneI")
        elif not ini.exists() or ini.read_text(encoding="utf-8") != texte:
            actions += ([] if ini.parent.exists() else [("mkdir", ini.parent)]) + [("ecrire", ini, texte)]
    du_demon = tuple(f"'{icones['gtk_theme']}-{x}'" for x in "AB") if "gtk_theme" in icones else ()
    for *cle, voulu in ((*GSETTINGS, nom), BOUTONS, (*POLICE, police)):
        lu = subprocess.run(["gsettings", "get", *cle], capture_output=True, text=True) if shutil.which("gsettings") else None
        if lu is None or lu.returncode:
            return actions + [("gsettings-absent", nom)], err
        if lu.stdout.strip() not in (f"'{voulu}'", *(du_demon if tuple(cle) == GSETTINGS else ())):
            actions.append(("gsettings", *cle, voulu))
    return actions, err


def plan_curseurs(repo: Path, home: Path) -> tuple[list[tuple], list[str]]:
    """Inspection des thèmes de curseurs de DuneI, sans aucune modification (L2-43).

    Entrées : repo — racine du dépôt ; home — dossier de configuration racine (inutilisé : les thèmes vivent sous
              le dossier de données).
    Sortie : (une action curseurs par thème dont la version installée n'a pas été compilée depuis l'état de travail
             courant ; erreurs). Le lien DuneI-Curseurs, vers le thème du moment, est posé par le démon de thème.
    Erreurs : aucune exception ; table illisible, état de travail absent, outil de compilation absent, thème ou lien
              qui n'est pas à DuneI deviennent des messages.
    Dépendances : generate_curseurs (table, a_jour), data_home, shutil.which, OUTILS_CURSEURS, PAQUETS, CURSEUR.
    """
    try:
        table = generate_curseurs.table(repo)
    except (OSError, tomllib.TOMLDecodeError) as e:
        return [], [f"{repo / generate_curseurs.TABLE} illisible : {e}"]
    icons, actions, err = data_home(os.environ) / "icons", [], []
    lien = icons / table["lien"]
    if lien.exists() and not lien.is_symlink():
        err.append(f"{lien} existe mais n'est pas un lien : le déplacer, puis relancer")
    for theme in table["themes"].values():
        src, dest = repo / "generated" / "curseurs" / theme["nom"], icons / theme["nom"]
        if not (src / "manifest.hl").is_file():
            err.append(f"source manquante : {src} (lancer make curseurs)")
        elif dest.is_symlink() or (dest.exists() and not (dest / generate_curseurs.EMPREINTE).is_file()):
            err.append(f"{dest} existe mais n'a pas été compilé par DuneI : le déplacer, puis relancer")
        elif not generate_curseurs.a_jour(src, dest):
            actions.append(("curseurs", src, dest, tuple(table["tailles_xcursor"])))
    if actions:
        err += [f"{exe} introuvable : sudo pacman -S --needed {PAQUETS[exe]}" for exe in OUTILS_CURSEURS
                if not shutil.which(exe)]
    return actions, err


def plan_polices(repo: Path, home: Path) -> tuple[list[tuple], list[str]]:
    """Inspection du déploiement des polices livrées par DuneI, sans aucune modification (D239).

    Entrées : repo — racine du dépôt ; home — dossier de configuration racine (inutilisé : les polices
              vivent sous le dossier de données).
    Sortie : (création des dossiers manquants, copie de chaque polices/*.ttf absent ou différent de sa
             destination, puis une action fc-cache sur le dossier s'il y a eu une copie et que fc-cache
             existe ; erreurs). Un dossier déjà à jour ne produit aucune action.
    Erreurs : aucune exception ; dossier source absent ou sans police, dossier de destination qui n'est pas
              un dossier (le dossier de DuneI ne peut être un lien ; ses parents, si), destination qui est un lien ou un
              dossier deviennent des messages.
    Dépendances : data_home, shutil.which, POLICES.
    """
    src, dossier = repo / "polices", data_home(os.environ).joinpath(*POLICES)
    sources = sorted(src.glob("*.ttf"))
    if not sources:
        return [], [f"aucune police dans {src}"]
    actions, err = [], []
    for d in (dossier.parent.parent, dossier.parent, dossier):
        # Un parent peut être un lien vers un dossier (données montées ailleurs) ; le dossier de DuneI, non.
        if (d == dossier and d.is_symlink()) or (d.exists() and not d.is_dir()):
            return [], [f"{d} existe mais n'est pas un dossier réel"]
        if not d.exists():
            actions.append(("mkdir", d))
    copies = 0
    for police in sources:
        dest = dossier / police.name
        if dest.is_symlink() or dest.is_dir():
            err.append(f"{dest} existe mais n'est pas un fichier réel")
        elif not dest.exists() or dest.read_bytes() != police.read_bytes():
            actions.append(("copy", police, dest))
            copies += 1
    if copies and shutil.which("fc-cache"):
        actions.append(("fc-cache", dossier))
    return actions, err


def plan_syntaxe(repo: Path, home: Path) -> tuple[list[tuple], list[str]]:
    """Inspection des thèmes de coloration et de l'état initial de KWrite, sans aucune modification (L3-13).

    Entrées : repo — racine du dépôt ; home — dossier de configuration racine, inutilisé.
    Sortie : (("syntaxe", dossier, {nom : texte à écrire}, [fichiers périmés]) si le jeu posé diffère, puis création de
             anonymous.katesession s'il manque ; erreurs).
    Erreurs : aucune exception ; tokens.toml absent, invalide ou incomplet, dossier ou fichier illisible deviennent des messages.
             Les thèmes de syntaxe.PREFIXE_FOND, écrits par le service de thème, sont ignorés (L4-11).
    Dépendances : syntaxe.jeu, model.load, data_home, _plan_texte, SYNTAXE, SESSION_KWRITE.
    """
    dossier = data_home(os.environ).joinpath(*SYNTAXE)
    try:
        voulu = syntaxe.jeu(load(repo / "tokens.toml"))
        pose = {f.name: f.read_text(encoding="utf-8") for f in dossier.glob(f"{syntaxe.PREFIXE}*.theme")
                if not f.name.startswith(syntaxe.PREFIXE_FOND)}
    except (OSError, ValueError, KeyError, IndexError) as e:
        return [], [f"thèmes de coloration de KWrite : {e!r}"]
    ecrits = {n: t for n, t in voulu.items() if pose.get(n) != t}
    perimes = [dossier / n for n in sorted(pose.keys() - voulu.keys())]
    chemin, texte = SESSION_KWRITE
    a, err = _plan_texte(data_home(os.environ).joinpath(*chemin), lambda t: texte if t is None else None)
    return ([("syntaxe", dossier, ecrits, perimes)] if ecrits or perimes else []) + a, err


def plan_applis(repo: Path, home: Path) -> tuple[list[tuple], list[str]]:
    """Inspection des configurations d'applications, sans aucune modification (L1-18).

    Entrées : repo — racine du dépôt ; home — dossier de configuration racine.
    Sortie : (création du dossier et du lien de chaque application de APPLIS qui en manque ; erreurs).
    Erreurs : aucune exception ; application introuvable (si un exécutable est exigé), source absente, dossier qui n'en est pas un,
              fichier ou lien étranger à la place du lien deviennent des messages.
    Dépendances : shutil.which, _plan_lien, APPLIS.
    """
    actions, err = [], []
    for exe, paquet, source, cible in APPLIS:
        src, link = repo / source, home / cible
        if exe and not shutil.which(exe):
            err.append(f"{exe} introuvable : sudo pacman -S --needed {paquet}")
        if not src.exists():
            err.append(f"source manquante : {src}")
        a, e = _plan_lien(src, link)
        actions, err = actions + a, err + e
    return actions, err


def profil_firefox(home: Path) -> Path | None:
    """Dossier du profil par défaut de Firefox, lu dans profiles.ini (L3-20).

    Entrée : home — dossier de configuration racine ; l'ancien emplacement ~/.mozilla se lit dans $HOME et passe
             devant, comme dans Firefox.
    Sortie : dossier du profil de l'installation (section Install…), sinon du profil marqué Default=1 ;
             None si profiles.ini manque, est illisible, ou ne nomme aucun dossier existant.
    Erreurs : aucune. Dépendances : configparser, os.environ.
    """
    racines = (Path(os.environ.get("HOME") or os.path.expanduser("~")) / ".mozilla/firefox", home / "mozilla/firefox")
    for racine in racines:
        ini = configparser.ConfigParser(interpolation=None, strict=False)
        try:
            ini.read(racine / "profiles.ini", encoding="utf-8")
        except (OSError, UnicodeDecodeError, configparser.Error):
            continue
        sections = [ini[n] for n in ini.sections()]
        chemins = [s.get("Default") for s in sections if s.name.startswith("Install")]
        chemins += [s.get("Path") for s in sections if s.name.startswith("Profile") and s.get("Default") == "1"]
        for chemin in filter(None, chemins):
            if (racine / chemin).is_dir():   # Un chemin absolu (IsRelative=0) remplace la racine.
                return racine / chemin
    return None


def plan_navigateur(repo: Path, home: Path) -> tuple[list[tuple], list[str]]:
    """Inspection des feuilles de style de Firefox, sans aucune modification (L3-20).

    Entrées : repo — racine du dépôt ; home — dossier de configuration racine.
    Sortie : (création de chrome/ et lien de chaque feuille de FEUILLES_FIREFOX qui manque dans le profil par défaut,
             ou le seul signalement ("navigateur-absent") sans profil, qui n'empêche rien ; erreurs).
    Erreurs : aucune exception ; source absente, chrome/ qui n'est pas un dossier réel, fichier ou lien étranger à la
              place d'une feuille deviennent des messages. Dépendances : profil_firefox, _plan_lien, FEUILLES_FIREFOX.
    """
    sources = [repo / f for f in FEUILLES_FIREFOX]
    actions, err = [], [f"source manquante : {s}" for s in sources if not s.exists()]
    profil = profil_firefox(home)
    if profil is None:
        return [("navigateur-absent",)], err
    for src in sources:
        a, e = _plan_lien(src, profil / "chrome" / src.name)
        actions, err = actions + [x for x in a if x not in actions], err + [x for x in e if x not in err]
    return actions, err


def plan_bin(repo: Path, home: Path) -> tuple[list[tuple], list[str]]:
    """Inspection des exécutables de l'utilisateur, sans aucune modification.

    Entrées : repo — racine du dépôt ; home — dossier de configuration racine, inutilisé ici.
    Sortie : (création de bin_home si absent, puis lien de chaque fichier de config/bin/ qui en manque ;
             puis un signalement ("chemin") si bin_home ne figure pas dans $PATH, qui n'empêche rien ; erreurs).
    Erreurs : aucune exception ; fichier non exécutable, dossier qui n'en est pas un, fichier ou lien
              étranger à la place du lien deviennent des messages.
    Dépendances : bin_home, _links_to, os.access, os.environ, BIN.
    """
    dest, actions, err = bin_home(os.environ), [], []
    sources = sorted(p for p in (repo / BIN).glob("*") if p.is_file())
    if dest.is_symlink() or (dest.exists() and not dest.is_dir()):
        return [], [f"{dest} existe mais n'est pas un dossier réel"]
    if sources and not dest.exists():
        actions.append(("mkdir", dest))
    for src in sources:
        link = dest / src.name
        if not os.access(src, os.X_OK):
            err.append(f"{src} n'est pas exécutable : chmod 755 {src}")
        if link.is_symlink() or link.exists():
            if not _links_to(link, src):
                err.append(f"{link} existe mais n'est pas un lien vers {src} : le déplacer, puis relancer")
        else:
            actions.append(("link", src, link))
    if sources and str(dest) not in os.environ.get("PATH", "").split(os.pathsep):
        actions.append(("chemin", dest))
    return actions, err


def plan_fonds(repo: Path, home: Path) -> tuple[list[tuple], list[str]]:
    """Inspection du dossier des fonds d'écran et du fond de DuneI, sans aucune modification (L2-27, L4-23).

    Entrées : repo — racine du dépôt ; home — dossier de configuration racine, où bureau.json dit si un fond a
              déjà été choisi ; le dossier personnel se lit dans $HOME, comme bin_home.
    Sortie : (actions, erreurs). Dans l'ordre : création du dossier [bureau].dossier de tokens.toml, parents compris,
             s'il manque ; copie de FOND s'il y manque, jamais par-dessus un fichier du même nom. Sur une machine
             neuve seulement (bureau.json absent) : réglage du fond à la teinte par défaut du système dans
             teintes.json s'il manque, pour que le premier démarrage ne propose aucune teinte, puis ("fond", image).
    Erreurs : aucune exception ; image ou clé [theme].hue absente, clé illisible dans tokens.toml, ou dossier qui n'en est pas un (fichier,
              lien cassé), deviennent des messages.
    Dépendances : tomllib, hashlib, json, os.environ, BUREAU, FOND.
    """
    try:
        with (repo / "tokens.toml").open("rb") as fh:
            data = tomllib.load(fh)
        rel, teinte = data["bureau"]["dossier"], data["theme"]["hue"]
    except (OSError, tomllib.TOMLDecodeError, KeyError):
        return [], [f"{repo / 'tokens.toml'} ne donne pas [bureau].dossier ou [theme].hue"]
    src = repo / "fonds" / FOND
    if not src.is_file():
        return [], [f"source manquante : {src}"]
    dest = Path(os.environ["HOME"]) / rel
    if dest.is_symlink() and not dest.is_dir() or dest.exists() and not dest.is_dir():
        return [], [f"{dest} existe mais n'est pas un dossier"]
    image = dest / FOND
    present = image.exists() or image.is_symlink()
    actions = ([] if dest.exists() else [("mkdir", dest)]) + ([] if present else [("copy", src, image)])
    if not (home / "dunei" / BUREAU).exists() and not present:
        etat = Path(os.environ.get("XDG_STATE_HOME") or Path(os.environ["HOME"]) / ".local/state") / "dunei"
        if not (etat / "teintes.json").exists():
            memoire = {hashlib.sha256(src.read_bytes()).hexdigest(): {"teinte": teinte, "chemin": str(image)}}
            actions += ([] if etat.exists() else [("mkdir", etat)]) + [("ecrire", etat / "teintes.json", json.dumps(memoire, ensure_ascii=False) + "\n")]
        actions.append(("fond", repo / "config" / "bin" / "dunei-fond", image))
    return actions, []


def plan_crochets(repo: Path, home: Path) -> tuple[list[tuple], list[str]]:
    """Inspection des crochets git du dépôt, sans aucune modification (L1-21).

    Entrées : repo — racine du dépôt ; home — dossier de configuration racine, inutilisé ici.
    Sortie : (activation des crochets si core.hooksPath est absent ; erreurs). Rien si la valeur effective
             est déjà CROCHETS.
    Erreurs : aucune exception ; git absent ou une autre valeur de core.hooksPath deviennent un message,
              qui refuse tout.
    Dépendances : git, shutil.which, subprocess, CROCHETS.
    """
    if not shutil.which("git"):
        return [], ["git introuvable : pacman -S git"]
    valeur = subprocess.run(["git", "-C", str(repo), "config", "--get", "core.hooksPath"], capture_output=True, text=True).stdout.strip()
    if valeur == CROCHETS:
        return [], []
    if valeur:
        return [], [f"core.hooksPath vaut {valeur} : les crochets de DuneI ({CROCHETS}) ne seraient pas lancés ; "
                    f"git config --local core.hooksPath {CROCHETS}, puis relancer"]
    return [("crochets", repo)], []


def plan_trousseau(repo: Path, home: Path) -> tuple[list[tuple], list[str]]:
    """Inspection de la configuration utilisateur du trousseau, sans aucune modification (L2-25).

    Entrées : repo, home — inutilisés, pour l'interface commune de DESTINATIONS ; le dossier de données se lit
              dans l'environnement.
    Sortie : (pose de AIDE_GIT si git ne connaît pas la clé credential.helper, configurations système et
             globale lues hors de tout dépôt ; puis un signalement ("trousseau-absent") si le trousseau « login »
             manque, qui n'empêche rien ; erreurs, toujours vides). Une aide déjà posée, même étrangère, est gardée,
             de même qu'une remise à zéro explicite (credential.helper vide), qui est un choix de l'utilisateur.
             Une configuration git illisible ne planifie rien et devient un signalement ("aide-git-illisible").
    Erreurs : aucune exception ; sans git, l'aide n'est pas examinée (plan_crochets signale déjà son absence).
    Dépendances : git, shutil.which, subprocess, data_home, AIDE_GIT, COFFRE.
    """
    coffre = data_home(os.environ) / COFFRE
    actions = [] if coffre.exists() else [("trousseau-absent", coffre)]
    if not shutil.which("git"):
        return actions, []
    lu = subprocess.run(["git", "config", "--get-all", AIDE_GIT[0]], capture_output=True, text=True, cwd="/")
    if lu.returncode not in (0, 1):   # 0 : clé présente, même vide ; 1 : absente ; au-delà, configuration illisible.
        return [("aide-git-illisible", lu.stderr.strip() or f"code {lu.returncode}")] + actions, []
    return ([("aide-git", *AIDE_GIT)] if lu.returncode == 1 else []) + actions, []


def plan_maj(repo: Path, home: Path) -> tuple[list[tuple], list[str]]:
    """Inspection de la mise à jour, sans aucune modification (spec 3.6).

    Entrées : repo, home — inutilisés, pour l'interface commune de DESTINATIONS.
    Sortie : (activation avec sudo de chaque minuteur de MINUTEURS que systemctl is-enabled ne dit pas « enabled » ;
             puis, si la liste des miroirs ne porte pas l'en-tête de reflector, un premier tri lancé sans l'attendre,
             le minuteur hebdomadaire ne se déclenchant pas avant la semaine suivante (L2-39) ; erreurs).
    Erreurs : aucune exception ; un message par exécutable de OUTILS_MAJ introuvable, avec la commande
              d'installation de son paquet ; une liste illisible est traitée comme non triée.
    Dépendances : shutil.which, system_root, _etat_unite, OUTILS_MAJ, PAQUETS, MINUTEURS, MIROIRS, MIROIRS_ENTETE,
                  MIROIRS_TRI.
    """
    err = [f"{exe} introuvable : sudo pacman -S --needed {PAQUETS[exe]}" for exe in OUTILS_MAJ if not shutil.which(exe)]
    actions = [("sudo-enable", m) for m in MINUTEURS if _etat_unite(m) != "enabled"]
    liste = system_root(os.environ) / MIROIRS
    try:
        triee = MIROIRS_ENTETE in liste.read_text(encoding="utf-8", errors="replace")
    except OSError:
        triee = False
    return actions + ([] if triee else [("sudo-start", MIROIRS_TRI)]), err


def _etat_unite(unite: str) -> str:
    """Rend l'état d'activation d'une unité système.

    Entrée : unite — nom de l'unité. Sortie : la réponse de systemctl is-enabled (« enabled », « disabled »…), ou une
    chaîne vide si systemctl est absent. Erreurs : aucune exception. Dépendances : subprocess.
    """
    try:
        return subprocess.run(["systemctl", "is-enabled", unite], capture_output=True, text=True).stdout.strip()
    except OSError:
        return ""


def _systeme_actif(unite: str) -> bool:
    """Indique si une unité système tourne.

    Entrée : unite — nom d'unité. Sortie : vrai si systemctl is-active répond 0 ; faux si l'unité est
    arrêtée, inconnue, ou si systemctl est absent. Erreurs : aucune. Dépendances : systemctl.
    """
    try:
        return subprocess.run(["systemctl", "is-active", "--quiet", unite]).returncode == 0
    except OSError:
        return False


def _paquet_intact(path: Path) -> bool:
    """Dit si un fichier de configuration appartient à un paquet pacman et n'a pas été modifié depuis.

    Entrée : path — fichier à examiner. Sortie : True seulement si pacman désigne un paquet propriétaire et classe ce
    fichier exact parmi ses fichiers de sauvegarde « unmodified » (forme « <fichier> [unmodified] »).
    Erreurs : aucune exception ; pacman absent, fichier sans propriétaire, code de retour non nul ou fichier absent de la
    liste donnent False, de sorte qu'une machine sans pacman garde le refus. Dépendances : subprocess (pacman).
    """
    # pacman — exécute pacman et rend sa sortie standard.
    # Entrée : args, les arguments de la commande. Sortie : la sortie, ou une chaîne vide si le code de retour n'est pas
    # nul. Erreurs : OSError si pacman est absent (attrapée par l'appelant). Dépendances : subprocess.
    def pacman(*args):
        r = subprocess.run(["pacman", *args], capture_output=True, text=True)
        return r.stdout if r.returncode == 0 else ""
    try:
        paquet = pacman("-Qqo", str(path)).strip()
        mots = pacman("-Qii", paquet).split() if paquet else []
    except OSError:
        return False
    return any(m == str(path) and mots[i + 1].strip("[]").lower() == "unmodified"
               for i, m in enumerate(mots[:-1]))


def _sans_reglage(path: Path) -> bool:
    """Reconnaissance d'un fichier qui ne règle rien : toutes ses lignes sont vides ou en commentaire (#).

    Entrée : path — fichier existant, qui n'est pas un lien. Sortie : vrai s'il ne règle rien ; faux sinon, ou
             s'il est illisible (dossier, droits, encodage).
    Erreurs : aucune. Dépendances : aucune.
    """
    try:
        lignes = path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError):
        return False
    return all(not l.strip() or l.lstrip().startswith("#") for l in lignes)


def _pile_auth(texte: str) -> list[str]:
    """Lignes auth et -auth d'un fichier PAM, espaces normalisés, options de DuneI ôtées, ajouts de DuneI omis.

    Les lignes qui nomment un module de PAM_AJOUTS sont ignorées : le doigt (pam_fprintd.so, L2-37) et l'ouverture
    du trousseau (pam_gnome_keyring.so, L2-25) sont des ajouts de DuneI que system-auth ne porte pas.
    Entrée : texte — contenu du fichier. Sortie : lignes dans l'ordre. Erreurs : aucune.
    Dépendances : PAM_OPTIONS, PAM_AJOUTS.
    """
    lignes = (" ".join(l.split()) for l in texte.splitlines())
    return [l.replace(PAM_OPTIONS, "") for l in lignes
            if l.startswith(("auth ", "-auth ")) and not any(m in l for m in PAM_AJOUTS)]


def _derive_pam(repo: Path, root: Path) -> bool:
    """Écart entre la pile d'authentification d'une règle PAM de DuneI et celle de system-auth (L2-24, L2-37).

    Entrées : repo — racine du dépôt ; root — racine du système. Sortie : vrai si l'une des règles présentes dans le
              dépôt diffère de system-auth ; faux si toutes concordent, ou si system-auth est absent ou illisible.
    Erreurs : aucune. Dépendances : _pile_auth, SYSTEME, PAM_REGLES, PAM_SOURCE.
    """
    try:
        source = _pile_auth((root / PAM_SOURCE).read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError):
        return False
    regles = (repo / SYSTEME / r for r in PAM_REGLES)
    return any(_pile_auth(r.read_text(encoding="utf-8")) != source for r in regles if r.is_file())


def plan_systeme(repo: Path, home: Path) -> tuple[list[tuple], list[str]]:
    """Inspection des fichiers système, sans aucune modification.

    Entrées : repo — racine du dépôt ; home — dossier de configuration racine, inutilisé ici.
    Sortie : (copies avec sudo des fichiers absents ou différents, une fois {utilisateur} rempli ; puis
             rechargement de logind si l'un d'eux est sous logind.conf.d, de NetworkManager s'il est sous
             etc/NetworkManager et actif (sinon il lira le fichier à son démarrage), et daemon-reload si l'un d'eux est sous etc/systemd/system ; enfin un avis si la pile de system-auth ne
             concorde plus avec les règles PAM de DuneI ; erreurs). Aucune action si tout est identique. Un fichier de paquet
             qui ne règle rien (commentaires seuls) est repris, de même qu'un fichier de paquet resté intact.
    Erreurs : KeyError (par utilisateur) si l'uid n'a pas de compte ; sinon aucune exception, un fichier ou
              un lien étranger à la place d'un fichier de DuneI devient un message. Dépendances : system_root, utilisateur, _ours, _sans_reglage, _paquet_intact, _derive_pam, SYSTEME, SYSTEM_MARK, CHAMP.
    """
    root, actions, err = system_root(os.environ), [], []
    nom = utilisateur().encode()
    for src in sorted(p for p in (repo / SYSTEME).rglob("*") if p.is_file()):
        rel = src.relative_to(repo / SYSTEME)
        dst, contenu = root / rel, src.read_bytes().replace(CHAMP, nom)
        if dst.is_symlink() or (dst.exists() and not _ours(dst, SYSTEM_MARK)
                                            and not _sans_reglage(dst) and not _paquet_intact(dst)):
            err.append(f"{dst} existe mais n'a pas été posé par DuneI")
        elif not dst.exists() or dst.read_bytes() != contenu:
            actions.append(("sudo-copy", src, dst, contenu))
    rels = [a[2].relative_to(root).parts for a in actions]
    if any("logind.conf.d" in p for p in rels):
        actions.append(("sudo-reload", "systemd-logind"))
    if any(p[:2] == ("etc", "NetworkManager") for p in rels) and _systeme_actif("NetworkManager"):
        actions.append(("sudo-reload", "NetworkManager"))
    if any(p[:3] == ("etc", "systemd", "system") for p in rels):
        actions.append(("sudo-daemon-reload",))
    if _derive_pam(repo, root):
        actions.append(("pam-derive", root / PAM_SOURCE))
    return actions, err


def plan_connexion(repo: Path, home: Path) -> tuple[list[tuple], list[str]]:
    """Inspection du gestionnaire de connexion, sans aucune modification (L1-10).

    Entrées : repo, home — inutilisés, pour l'interface commune de DESTINATIONS.
    Sortie : (bascule vers greetd si display-manager.service ne le désigne pas ; erreurs). La bascule
             remplace l'alias en une commande (enable --force), sans désactiver l'ancien gestionnaire
             d'abord ; elle prend effet au démarrage suivant et suit la copie des fichiers système.
    Erreurs : aucune exception ; greetd ou tuigreet absent, ou alias qui ne désigne pas une unité .service,
              devient un message.
    Dépendances : shutil.which, system_root, CONNEXION, GESTIONNAIRE, DM.
    """
    manquants = [b for b in CONNEXION if not shutil.which(b)]
    if manquants:
        return [], [f"{', '.join(manquants)} introuvable : sudo pacman -S --needed greetd greetd-tuigreet"]
    alias = system_root(os.environ) / DM
    actuel = Path(os.readlink(alias)).name if alias.is_symlink() else "aucun"
    if actuel != "aucun" and not actuel.endswith(".service"):
        return [], [f"{alias} pointe vers {os.readlink(alias)}, qui n'est pas une unité .service : "
                    "gestionnaire masqué ou inconnu, à examiner avant de basculer"]
    return ([] if actuel == GESTIONNAIRE else [("sudo-dm", actuel, GESTIONNAIRE)]), []


def lire_session(repo: Path) -> tuple[list[str], list[str]]:
    """Lecture et contrôle de la liste blanche du démarrage de session.

    Entrée : repo — racine du dépôt.
    Sortie : (unités de demarrage.services, dans l'ordre ; erreurs). La liste est vide dès qu'une
             erreur existe.
    Erreurs : aucune exception ; fichier illisible, version inattendue, liste absente ou vide, nom qui
              n'est pas une unité .service ou .socket, doublon deviennent des messages. Dépendances : tomllib,
              SESSION, SESSION_VERSION, SUFFIXES_SESSION.
    """
    try:
        with (repo / SESSION).open("rb") as fh:
            raw = tomllib.load(fh)
    except (OSError, ValueError) as e:   # ValueError couvre la syntaxe TOML et l'encodage.
        return [], [f"{SESSION} illisible ({e})"]
    if raw.get("version") != SESSION_VERSION:
        return [], [f"{SESSION} : version « {raw.get('version')} », {SESSION_VERSION} attendue"]
    services = raw.get("demarrage", {}).get("services") if isinstance(raw.get("demarrage"), dict) else None
    if not isinstance(services, list) or not services:
        return [], [f"{SESSION} : demarrage.services doit être une liste non vide"]
    err = [f"{SESSION} : « {s} » n'est pas un nom d'unité {' ou '.join(SUFFIXES_SESSION)}" for s in services
           if not (isinstance(s, str) and s.endswith(SUFFIXES_SESSION) and "/" not in s)]
    err += [f"{SESSION} : « {s} » apparaît deux fois" for s in sorted({s for s in services if isinstance(s, str)})
            if services.count(s) > 1]
    return ([] if err else services), err


def lire_retires(repo: Path) -> tuple[list[str], list[str]]:
    """Lecture et contrôle des unités retirées du démarrage de session.

    Entrée : repo — racine du dépôt.
    Sortie : (unités de demarrage.retires, dans l'ordre, vide si la clé est absente ; erreurs). La liste
             est vide dès qu'une erreur existe.
    Erreurs : aucune exception ; fichier illisible, clé qui n'est pas une liste, nom qui n'est pas une
              unité .service, doublon, unité aussi présente dans services deviennent des messages.
    Dépendances : tomllib, lire_session, SESSION.
    """
    try:
        with (repo / SESSION).open("rb") as fh:
            demarrage = tomllib.load(fh).get("demarrage")
    except (OSError, ValueError) as e:
        return [], [f"{SESSION} illisible ({e})"]
    retires = demarrage.get("retires", []) if isinstance(demarrage, dict) else []
    if not isinstance(retires, list):
        return [], [f"{SESSION} : demarrage.retires doit être une liste"]
    services = demarrage.get("services", []) if isinstance(demarrage, dict) and isinstance(demarrage.get("services"), list) else []
    err = [f"{SESSION} : retires « {r} » n'est pas un nom d'unité .service" for r in retires
           if not (isinstance(r, str) and r.endswith(".service") and "/" not in r)]
    err += [f"{SESSION} : retires « {r} » figure aussi dans services" for r in retires if r in services]
    err += [f"{SESSION} : retires « {r} » apparaît deux fois" for r in sorted({r for r in retires if isinstance(r, str)})
            if retires.count(r) > 1]
    return ([] if err else retires), err


def verifier_wheel(groupes: Iterable[str]) -> list[str]:
    """Contrôle de l'appartenance au groupe administrateur.

    Entrée : groupes — noms des groupes du compte courant.
    Sortie : liste vide si GROUPE_ADMIN en fait partie, sinon un message qui dit pourquoi il est exigé
             (polkit n'autorise l'écriture des profils réseau système qu'à ce groupe) et comment l'ajouter.
    Erreurs : aucune. Dépendances : GROUPE_ADMIN.
    """
    if GROUPE_ADMIN in groupes:
        return []
    return [f"le compte n'appartient pas au groupe {GROUPE_ADMIN} : sans lui, polkit refuse au panneau réseau "
            "d'écrire les profils système de NetworkManager (mot de passe Wi-Fi, IP fixe, DNS). "
            f"Remède : sudo usermod -aG {GROUPE_ADMIN} <compte>, puis se reconnecter, puis relancer make install"]


def _etat(service: str) -> tuple[str, bool]:
    """État d'un service utilisateur auprès de systemd.

    Entrée : service — nom d'unité. Sortie : (réponse de is-enabled, vrai s'il tourne) ; ("", False) si
             systemctl est absent. Erreurs : aucune. Dépendances : systemctl.
    """
    try:
        state = subprocess.run(["systemctl", "--user", "is-enabled", service], capture_output=True, text=True).stdout.strip()
        active = subprocess.run(["systemctl", "--user", "is-active", service], capture_output=True).returncode == 0
    except OSError:
        return "", False
    return state, active


def plan_services(repo: Path, home: Path) -> tuple[list[tuple], list[str]]:
    """Inspection du démarrage de session, sans aucune modification (L1-09, L1-10).

    Entrées : repo — racine du dépôt ; home — dossier de configuration racine.
    Sortie : (actions, erreurs). Dans l'ordre : copie des unités et surcharges du dépôt absentes ou
             différentes, masque de l'autostart XDG s'il manque, daemon-reload si l'un ou l'autre change ;
             puis pour chaque service de la liste blanche : activation s'il ne l'est pas, redémarrage si
             son unité, sa surcharge ou (pour hypridle) hypridle.conf change, démarrage s'il est arrêté ;
             avant le daemon-reload, pour chaque unité de demarrage.retires encore active ou activée,
             désactivation avec arrêt, puis suppression de son fichier s'il a été posé par DuneI (rien si
             elle est déjà absente) ; enfin un signalement ("hors-liste") par service accroché à la session hors de la liste.
    Erreurs : aucune exception ; liste fautive, verrouilleur absent, unité introuvable, fichier ou lien
              étranger deviennent des messages. Dépendances : lire_session, lire_retires, _etat, _ours, _links_to,
              shutil.which, SERVICE, VERROUILLEUR, UNITES, MASQUE, SESSION_WANTS, IDLE, SYSTEM_MARK.
    """
    services, err = lire_session(repo)
    retires, err_retires = lire_retires(repo)
    err += err_retires
    if not shutil.which(VERROUILLEUR):
        err.append(f"{VERROUILLEUR} introuvable : sans verrouilleur la machine dormirait déverrouillée "
                   "(sudo pacman -S hypridle hyprlock)")
    actions, changes, dossiers = [], set(), set()

    def dossier(d: Path) -> None:
        """Planifie la création de d une seule fois, ou signale un faux dossier."""
        if d.is_symlink() or (d.exists() and not d.is_dir()):
            err.append(f"{d} existe mais n'est pas un dossier")
        elif not d.exists() and d not in dossiers:
            dossiers.add(d)
            actions.append(("mkdir", d))

    for src in sorted(p for p in (repo / UNITES).rglob("*") if p.is_file()):
        rel = src.relative_to(repo / UNITES)
        dst = home / "systemd" / "user" / rel
        if dst.is_symlink() or (dst.exists() and not _ours(dst, SYSTEM_MARK)):
            err.append(f"{dst} existe mais n'a pas été posé par DuneI")
        elif not dst.exists() or dst.read_bytes() != src.read_bytes():
            dossier(dst.parent)
            actions.append(("copy", src, dst))
            changes.add(rel.parts[0].removesuffix(".d"))
    masque = home / MASQUE
    if masque.is_symlink() or masque.exists():
        if not _links_to(masque, Path("/dev/null")):
            err.append(f"{masque} existe mais ne masque pas l'autostart XDG")
    else:
        dossier(masque.parent)
        actions.append(("link", Path("/dev/null"), masque))
        changes.add(masque.name)
    for r in retires:
        fichier = home / "systemd" / "user" / r
        etat, actif = _etat(r)
        if fichier.is_symlink() or (fichier.exists() and not _ours(fichier, SYSTEM_MARK)):
            err.append(f"{fichier} existe mais n'a pas été posé par DuneI : {r} est retirée de session.toml")
            continue
        if etat == "enabled" or actif:
            actions.append(("desactiver", r))
        if fichier.exists():
            actions.append(("supprimer", fichier))
            changes.add(r)
    if changes:
        actions.append(("daemon-reload",))

    idle_src, idle_dst = repo / "generated" / IDLE[0], home / "hypr" / IDLE[0]
    if idle_src.exists() and (not idle_dst.exists() or idle_dst.read_bytes() != idle_src.read_bytes()):
        changes.add(SERVICE)
    for s in services:
        state, active = _etat(s)
        if state not in ("enabled", "disabled") and not (repo / UNITES / s).exists():
            err.append(f"{s} introuvable ({state or 'systemctl sans réponse'}) : installer le paquet qui le "
                       "fournit, ou écrire son unité dans config/systemd/user/")
        elif state != "enabled":
            actions.append(("enable", s))
        elif s in changes:
            actions.append(("restart", s))
        elif not active:
            actions.append(("start", s))
    wants = home / SESSION_WANTS
    if wants.is_dir():
        actions += [("hors-liste", p.name) for p in sorted(wants.iterdir()) if p.name not in services + retires]
    return actions, err


def lire_services(repo: Path) -> tuple[list[str], list[str]]:
    """Lecture et contrôle de la liste blanche des unités système.

    Entrée : repo — racine du dépôt.
    Sortie : (unités de systeme.unites, dans l'ordre ; erreurs). La liste est vide dès qu'une erreur existe.
    Erreurs : aucune exception ; fichier illisible, version inattendue, liste absente ou vide, nom sans
              suffixe .service, .socket ou .timer, doublon deviennent des messages. Dépendances : tomllib,
              SOCLE, SOCLE_VERSION, SUFFIXES.
    """
    try:
        with (repo / SOCLE).open("rb") as fh:
            raw = tomllib.load(fh)
    except (OSError, ValueError) as e:
        return [], [f"{SOCLE} illisible ({e})"]
    if raw.get("version") != SOCLE_VERSION:
        return [], [f"{SOCLE} : version « {raw.get('version')} », {SOCLE_VERSION} attendue"]
    unites = raw.get("systeme", {}).get("unites") if isinstance(raw.get("systeme"), dict) else None
    if not isinstance(unites, list) or not unites:
        return [], [f"{SOCLE} : systeme.unites doit être une liste non vide"]
    err = [f"{SOCLE} : « {u} » n'est pas un nom d'unité {'/'.join(SUFFIXES)}" for u in unites
           if not (isinstance(u, str) and u.endswith(SUFFIXES) and "/" not in u)]
    err += [f"{SOCLE} : « {u} » apparaît deux fois" for u in sorted({u for u in unites if isinstance(u, str)})
            if unites.count(u) > 1]
    return ([] if err else unites), err


def _etat_systeme(unite: str) -> tuple[str, bool]:
    """État d'une unité système auprès de systemd.

    Entrée : unite — nom d'unité. Sortie : (réponse de is-enabled, vrai si elle tourne) ; ("", False) si
             systemctl est absent. Erreurs : aucune. Dépendances : systemctl.
    """
    try:
        state = subprocess.run(["systemctl", "is-enabled", unite], capture_output=True, text=True).stdout.strip()
        active = subprocess.run(["systemctl", "is-active", unite], capture_output=True).returncode == 0
    except OSError:
        return "", False
    return state, active


def plan_socle(repo: Path, home: Path) -> tuple[list[tuple], list[str]]:
    """Inspection des services système de services.toml, sans aucune modification (L1-25).

    Entrées : repo — racine du dépôt ; home — dossier de configuration racine, inutilisé ici.
    Sortie : (activation avec sudo de chaque unité qui n'est pas activée ou ne tourne pas ; puis, si
             ufw.service figure dans la liste et que UFW_CONF n'a pas ENABLED=yes, ("sudo-ufw",) ; erreurs).
    Erreurs : aucune exception ; liste fautive, ou unité introuvable (paquet à déclarer dans paquets.toml),
              devient un message. Dépendances : lire_services, _etat_systeme, system_root, UFW_CONF.
    """
    unites, err = lire_services(repo)
    actions = []
    for u in unites:
        state, active = _etat_systeme(u)
        if state not in ("enabled", "disabled"):
            err.append(f"{u} introuvable ({state or 'systemctl sans réponse'}) : déclarer le paquet qui le "
                       "fournit dans paquets.toml, puis l'installer")
        elif state != "enabled" or not active:
            actions.append(("sudo-enable", u))
    conf = system_root(os.environ) / UFW_CONF
    allume = conf.is_file() and "ENABLED=yes" in conf.read_text(encoding="utf-8", errors="replace").split()
    if "ufw.service" in unites and not allume:
        actions.append(("sudo-ufw",))
    return actions, err


NOTES = ("hors-liste", "chemin", "rtk-remplace", "atelier-saute", "atelier-sans-claude", "atelier-plugins-echec", "gsettings-absent", "pam-derive", "trousseau-absent", "aide-git-illisible", "navigateur-absent", "code-echec", "fond-echec")  # Signalements affichés après le bilan : ils n'agissent pas et ne bloquent pas.
DESTINATIONS = {"hypr": plan_hypr, "fontconfig": plan_fontconfig, "coque": plan_coque, "icones": plan_icones, "curseurs": plan_curseurs, "syntaxe": plan_syntaxe, "polices": plan_polices, "applis": plan_applis, "navigateur": plan_navigateur,
                "bin": plan_bin, "fonds": plan_fonds, "crochets": plan_crochets, "trousseau": plan_trousseau, "rtk": atelier.plan_rtk, "atelier": atelier.plan_atelier, "services": plan_services, "code": plan_code, "theme": plan_theme, "systeme": plan_systeme, "socle": plan_socle, "maj": plan_maj,
                "connexion": plan_connexion}  # Nom → planification, dans l'ordre d'exécution (sudo en dernier). theme suit
# services, qui a posé les liens de bin et installé l'unité du démon, et précède les fichiers système.


def plan(repo: Path, home: Path) -> tuple[list[tuple], list[str]]:
    """Inspection de toutes les destinations, sans aucune modification.

    Entrées : repo — racine du dépôt ; home — dossier de configuration racine.
    Sortie : (actions de toutes les destinations, dans l'ordre de DESTINATIONS ; erreurs).
             Une seule erreur suffit à tout refuser.
    Erreurs : aucune exception ; chaque problème devient un message. Dépendances : DESTINATIONS.
    """
    if os.getuid() == 0:
        return [], ["make install ne se lance pas en root : les fichiers système nommeraient root, et les "
                    "fichiers utilisateur iraient dans /root"]
    actions, err = [], verifier_wheel(groupes_utilisateur())
    if (repo / ".git").is_file():
        err.append(f"{repo} est un arbre de travail secondaire : les liens disparaîtraient avec lui, "
                   "lancer make install depuis le dépôt principal")
    for plan_one in DESTINATIONS.values():
        a, e = plan_one(repo, home)
        actions, err = actions + a, err + e
    return actions, err


def describe(action: tuple) -> str:
    """Phrase décrivant une action, pour l'affichage.

    Entrée : action — tuple produit par plan. Sortie : texte. Erreurs : KeyError si le type est inconnu.
    Dépendances : aucune.
    """
    kind, *args = action
    return {
        "mkdir": "créer le dossier {0}",
        "copy": "copier {0} vers {1}",
        "link": "lier {1} à {0}",
        "fc-cache": "rafraîchir le cache de polices de {0}",
        "curseurs": "compiler le thème de curseurs {0} vers {1}",
        "bibliotheque": "remplacer {1} par dunei_theme et tokens.toml de {0}",
        "theme": "appliquer le thème ({0})",
        "theme-echec": "{0} a échoué : le thème n'est pas appliqué ; voir journalctl --user -u {0}, puis relancer make install",
        "ecrire": "écrire {0}",
        "fond": "afficher le fond d'écran {1}",
        "fond-echec": "dunei-fond a échoué : le bureau garde l'aplat du thème ; choisir un fond dans la galerie (SUPER + W)",
        "syntaxe": "mettre à jour les thèmes de coloration de KWrite dans {0}",
        "extension-code": "poser le thème DuneI dans Code - OSS",
        "code-echec": "Code - OSS a refusé le thème DuneI : il garde ses couleurs ; relancer make install (L3-25)",
        "gsettings": "régler {0} {1} à {2}",
        "gsettings-absent": "gsettings introuvable ou muet : le thème d'icônes {0} et les barres sans boutons ne sont pas déclarés à GSettings (les settings.ini GTK les déclarent déjà)",
        "switch": "conserver {1} sous le nom {2}, puis lier {1} à {0}",
        "sudo-copy": "copier {0} vers {1}, avec sudo",
        "sudo-reload": "recharger {0}, avec sudo",
        "sudo-daemon-reload": "recharger les unités système de systemd, avec sudo",
        "sudo-enable": "activer et démarrer {0}, avec sudo",
        "sudo-start": "lancer {0} une fois, sans l'attendre, avec sudo",
        "sudo-ufw": "allumer le pare-feu ufw, avec sudo",
        "sudo-dm": "remplacer le gestionnaire de connexion {0} par {1} au prochain démarrage, avec sudo",
        "daemon-reload": "recharger les unités utilisateur de systemd",
        "start": "démarrer {0}",
        "enable": "activer et démarrer {0}",
        "restart": "redémarrer {0}",
        "desactiver": "désactiver et arrêter {0}, retirée du démarrage de session",
        "supprimer": "supprimer {0}",
        "crochets": "activer les crochets du dépôt ({0}/.githooks)",
        "aide-git-illisible": "configuration git illisible ({0}) : l'aide d'identifiants libsecret n'est pas posée ; corriger la configuration, puis relancer make install",
        "aide-git": "poser l'aide d'identifiants de git ({0} = {1}, configuration globale)",
        "trousseau-absent": "{0} manque : verrouiller puis déverrouiller une fois au mot de passe, pam_gnome_keyring crée alors le trousseau « login » (L2-25)",
        "chemin": "{0} n'est pas encore dans le PATH de cette session : /etc/profile.d/dunei-bin.sh l'y met à la prochaine connexion",
        "rtk-pose": "poser rtk (archive {0}) dans {2}",
        "rtk-remplace": "{0} contient déjà un autre rtk ; remplacé par la version épinglée {1}",
        "atelier-saute": "atelier non posé : {0}",
        "atelier-clone": "cloner {0} dans {1}",
        "atelier-plugins": "déclarer les marchés puis installer les plugins Claude Code de {0}/claude/settings.json",
        "atelier-include": "inclure {0} dans ~/.gitconfig",
        "atelier-sans-claude": "claude est absent du PATH : les plugins ne sont pas installés ; installer Claude Code puis relancer make install",
        "atelier-plugins-echec": "plugins Claude Code non installés ({0}) : lancer claude plugin install pour chaque plugin de enabledPlugins, puis relancer make install",
        "atelier-lien": "lier {1} à {0}",
        "atelier-repris": "{0} avait remplacé son lien : son contenu est repris dans le clone (git status le montre) et le lien est remis",
        "atelier-repris-garde": "{0} avait une modification non validée dans le clone : conservée sous le nom {1} avant la reprise",
        "atelier-garde": "{0} existait déjà : conservé sous le nom {1}, remplacé par le lien de l'atelier",
        "pam-derive": "la pile auth de {0} ne concorde plus avec les règles PAM de DuneI (polkit-1, sudo, hyprlock) : les revoir (L2-24, L2-37)",
        "navigateur-absent": "Firefox n'a pas encore de profil : l'ouvrir une fois, puis relancer make install pour poser ses feuilles de style (L3-20)",
        "hors-liste": "{0} est accroché à la session sans figurer dans session.toml ; laissé en place",
    }[kind].format(*args)


def apply(actions: list[tuple]) -> None:
    """Exécution des actions, dans l'ordre fourni par plan.

    Le lancement du démon de thème (theme) ne lève jamais : son échec devient la note theme-echec de
    atelier.NOTES_APPLIQUEES. Les copies et les écritures de texte (ecrire) passent par un fichier temporaire renommé par os.replace ; la bascule donne un
    second nom au fichier générique (os.link), puis remplace hyprland.lua par un lien temporaire
    renommé par os.replace. hyprland.lua existe ainsi à chaque instant. Les actions système passent par
    sudo, les services par systemctl --user. La bascule du gestionnaire de connexion est une seule
    commande, systemctl enable --force, qui remplace le lien display-manager.service : un échec laisse
    l'ancien gestionnaire en place.
    Entrée : actions — liste produite par plan, sans erreur.
    Sortie : aucune. Erreurs : OSError si le système de fichiers refuse une opération ou si une commande
             est absente ; subprocess.CalledProcessError si une commande échoue.
    Dépendances : os, shutil, subprocess (systemctl, gsettings, fc-cache, git…), tempfile, TEMP, THEME_SOURCES.
    """
    for kind, *args in actions:
        if kind == "mkdir":
            args[0].mkdir(parents=True, exist_ok=True)
        elif kind == "copy":
            src, dst = args
            tmp = dst.with_name(TEMP.format(dst.name))
            tmp.write_bytes(src.read_bytes())
            os.replace(tmp, dst)
        elif kind == "curseurs":
            generate_curseurs.compiler(args[0], args[1], list(args[2]))
            # Thème du moment recompilé : Hyprland garde sinon en mémoire l'ancien jusqu'à la bascule suivante.
            lien = args[1].parent / CURSEUR[0]
            if lien.is_symlink() and os.readlink(lien) == args[1].name and shutil.which("hyprctl"):
                subprocess.run(["hyprctl", "setcursor", args[1].name, str(CURSEUR[1])], capture_output=True)
        elif kind == "ecrire":
            dst = args[0]
            tmp = dst.with_name(TEMP.format(dst.name))
            tmp.write_text(args[1], encoding="utf-8")
            os.replace(tmp, dst)
        elif kind == "fond":
            # Non bloquant : sans image, le bureau garde l'aplat du thème, et l'installation va au bout.
            try:
                echec = subprocess.run([str(args[0]), str(args[1])], stdout=subprocess.DEVNULL).returncode
            except OSError:
                echec = True
            if echec:
                atelier.NOTES_APPLIQUEES.append(("fond-echec",))
        elif kind == "bibliotheque":
            # Dossier complet construit à côté, puis échangé par deux renommages : le démon ne lit jamais un mélange
            # d'ancien et de nouveau ; lancé dans l'intervalle de quelques microsecondes, il échoue et est relancé ensuite.
            src, dst = args
            tmp, vieux = dst.with_name(TEMP.format(dst.name)), dst.with_name(f".{dst.name}.ancien")
            for d in (tmp, vieux):
                shutil.rmtree(d, ignore_errors=True)
            shutil.copytree(src / THEME_SOURCES[0], tmp / THEME_SOURCES[0], ignore=shutil.ignore_patterns("__pycache__"))
            shutil.copyfile(src / THEME_SOURCES[1], tmp / THEME_SOURCES[1])
            if dst.exists():
                os.rename(dst, vieux)
            os.rename(tmp, dst)
            shutil.rmtree(vieux, ignore_errors=True)
        elif kind == "theme":
            # Non bloquant : un démon en échec laisse le thème en place, sans priver l'installation des étapes sudo.
            try:
                echec = subprocess.run(["systemctl", "--user", "start", args[0]]).returncode
            except OSError:
                echec = True
            if echec:
                atelier.NOTES_APPLIQUEES.append(("theme-echec", args[0]))
        elif kind == "extension-code":
            # Non bloquant, comme le démon de thème : Code garde ses couleurs, et l'installation va au bout.
            with tempfile.NamedTemporaryFile(prefix="dunei-", suffix=".vsix") as tmp:
                tmp.write(args[0])
                tmp.flush()
                try:
                    echec = subprocess.run(["code", "--install-extension", tmp.name, "--force"], timeout=60, capture_output=True).returncode
                except (OSError, subprocess.TimeoutExpired):
                    echec = True
            if echec:
                atelier.NOTES_APPLIQUEES.append(("code-echec",))
        elif kind == "gsettings":
            subprocess.run(["gsettings", "set", *args], check=True)
        elif kind == "syntaxe":
            args[0].mkdir(parents=True, exist_ok=True)
            for nom, texte in args[1].items():
                (args[0] / nom).write_text(texte, encoding="utf-8")
            for perime in args[2]:
                perime.unlink(missing_ok=True)
        elif kind == "fc-cache":
            subprocess.run(["fc-cache", str(args[0])], check=True)
        elif kind == "link":
            args[1].symlink_to(args[0])
        elif kind == "switch":
            target, entry, generic = args
            tmp = entry.with_name(TEMP.format(entry.name))
            os.link(entry, generic)
            tmp.unlink(missing_ok=True)
            tmp.symlink_to(target)
            os.replace(tmp, entry)
        elif kind == "sudo-copy":
            with tempfile.NamedTemporaryFile(prefix="dunei-") as tmp:
                tmp.write(args[2])
                tmp.flush()
                subprocess.run(["sudo", "install", "-D", "-m", "644", tmp.name, str(args[1])], check=True)
        elif kind == "sudo-daemon-reload":
            subprocess.run(["sudo", "systemctl", "daemon-reload"], check=True)
        elif kind == "sudo-dm":
            subprocess.run(["sudo", "systemctl", "enable", "--force", args[1]], check=True)
        elif kind == "sudo-enable":
            subprocess.run(["sudo", "systemctl", "enable", "--now", args[0]], check=True)
        elif kind == "sudo-start":
            subprocess.run(["sudo", "systemctl", "start", "--no-block", args[0]], check=True)
        elif kind == "sudo-ufw":
            subprocess.run(["sudo", "ufw", "--force", "enable"], check=True)
        elif kind == "sudo-reload":
            subprocess.run(["sudo", "systemctl", "reload", args[0]], check=True)
        elif kind == "enable":
            subprocess.run(["systemctl", "--user", "enable", "--now", args[0]], check=True)
        elif kind == "desactiver":
            subprocess.run(["systemctl", "--user", "disable", "--now", args[0]], check=True)
        elif kind == "supprimer":
            args[0].unlink(missing_ok=True)
        elif kind in ("restart", "start"):
            subprocess.run(["systemctl", "--user", kind, args[0]], check=True)
        elif kind == "daemon-reload":
            subprocess.run(["systemctl", "--user", "daemon-reload"], check=True)
        elif kind == "crochets":
            subprocess.run(["git", "-C", str(args[0]), "config", "--local", "core.hooksPath", CROCHETS], check=True)
        elif kind == "aide-git":
            subprocess.run(["git", "config", "--global", *args], check=True)
        elif kind not in NOTES and not atelier.appliquer((kind, *args)):
            raise OSError(f"action inconnue : {kind}")


def main() -> int:
    """Déploiement complet, ou simple affichage avec --dry-run.

    Entrée : argument de ligne de commande --dry-run.
    Sortie : code de retour 0 si succès, 1 si la destination est douteuse ou si une opération échoue.
    Erreurs : messages sur la sortie d'erreur ; en cas de refus, rien n'est modifié.
    Dépendances : config_home, plan, describe, apply, atelier.
    """
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true", help="affiche les actions prévues sans les effectuer")
    args = ap.parse_args()

    home = config_home(os.environ)
    actions, err = plan(REPO, home)
    if err:
        for e in err:
            print(f"  erreur : {e}", file=sys.stderr)
        print(f"\n{len(err)} erreur(s) : rien n'a été modifié dans {home}.", file=sys.stderr)
        return 1

    if not args.dry_run:
        try:
            apply(actions)
        except (OSError, subprocess.CalledProcessError) as e:
            print(f"déploiement interrompu : {e}", file=sys.stderr)
            for a in atelier.NOTES_APPLIQUEES:
                print(f"  attention : {describe(a)}", file=sys.stderr)
            if isinstance(e, subprocess.CalledProcessError) and e.cmd[0] == "sudo":
                print("La configuration utilisateur est installée ; seuls les fichiers système restent à poser : "
                      "relancer make install dans un terminal.", file=sys.stderr)
            return 1
    notes = [a for a in actions if a[0] in NOTES]
    actions = [a for a in actions if a[0] not in NOTES]
    for a in actions:
        print(f"  {'prévu' if args.dry_run else 'fait'} : {describe(a)}")
    print(f"\n{home} : {len(actions)} action(s) {'prévue(s)' if args.dry_run else 'effectuée(s)'}.")
    for a in notes + atelier.NOTES_APPLIQUEES:
        print(f"  attention : {describe(a)}")
    for ligne in atelier.etat_atelier(REPO):
        print(f"  atelier : {ligne}")
    if any(a[0] == "switch" for a in actions):
        # Hyprland surveille le fichier générique lui-même, qui survit sous un autre nom : la bascule
        # ne déclenche donc pas le rechargement automatique. Les passages suivants le déclenchent.
        print("Première bascule : lancer hyprctl reload une fois pour charger le point d'entrée DuneI.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
