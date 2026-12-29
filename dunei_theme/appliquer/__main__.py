"""Service dunei-theme-appliquer : regroupement, tour d'application et rebouclage (L2-26).

Usage : python3 -m dunei_theme.appliquer [--reproposer] (ou config/bin/dunei-theme-appliquer, lancé par
dunei-theme.path ; --reproposer est la forme de « dunei-theme reproposer »).
"""

from __future__ import annotations

import fcntl
import json
import logging
import os
import sys
import threading
import time
import tomllib
from pathlib import Path
from typing import Mapping, Sequence

from .. import hue, model
from ..color import to_hex
from ..reglage import Reglage, depuis
from ..teintes import toutes
from . import code, dolphin
from .etat import (Chemins, cle_fond, ecrire_atomique, empreinte_entrees, empreinte_fichier, journal, lire_json,
                   supprimer, verrou_theme)
from .fond import Decision, ExtractionImpossible, decider
from .curseur import MARQUE, aligner_curseur, montrer
from .recharges import pids_kitty, recharger
from .sorties import calculer, editeur, theme_icones

TOURS_MAX = 10  # garde contre une boucle d'écriture


def _json(valeur) -> str:
    """Texte JSON des fichiers d'état : indenté, UTF-8 lisible, fin de ligne finale.

    Entrée : valeur — objet sérialisable. Sortie : son texte. Erreurs : TypeError si non sérialisable.
    Dépendances : json.
    """
    return json.dumps(valeur, indent=2, ensure_ascii=False) + "\n"


def _dict(valeur) -> dict:
    """Le dictionnaire lu, ou {} pour tout autre contenu JSON (liste, nombre, chaîne).

    Entrée : valeur — contenu décodé. Sortie : dict. Erreurs : aucune. Dépendances : aucune.
    """
    return valeur if isinstance(valeur, dict) else {}


def choisir_theme(data: dict, famille, moment) -> tuple[str, str]:
    """Thème affiché pour une famille et un moment lus, comme le fait dunei-theme (fonction replier).

    Entrées : data — tokens.toml ; famille, moment — valeurs lues dans theme.json (de tout type).
    Sortie : le couple s'il est permis ; un couple retiré (D102) garde son moment et prend la première famille qui
    l'offre ; une famille ou un moment inconnus, ou un moment qu'aucune famille n'offre, donnent model.defaut.
    Erreurs : KeyError si le TOML est incomplet. Dépendances : model.themes, model.defaut.
    """
    permis = model.themes(data)
    if not (isinstance(famille, str) and famille in data["familles"]
            and isinstance(moment, str) and moment in data["moments"]):
        return model.defaut(data)
    if (famille, moment) in permis:
        return famille, moment
    return next(((f, m) for f, m in permis if m == moment), model.defaut(data))


def _avec_accent(data: dict, famille: str, moment: str, proposition: dict) -> str:
    """Texte JSON d'une proposition portant l'accent du thème actif à sa teinte (la pastille de la coque).

    Entrées : data — tokens.toml ; famille, moment — thème actif ; proposition — proposition (clé « teinte »).
    Sortie : son texte JSON, « accent » en #rrggbb. Erreurs : KeyError si la teinte manque ; ValueError si elle
    est interdite. Dépendances : model.resolve, model.theme_data, color.to_hex, _json.
    """
    accent = model.resolve(model.theme_data(data, famille, moment), proposition["teinte"])["accent"]
    return _json({**proposition, "accent": to_hex(accent)})


def _retenus(data: dict, memoire: dict) -> list[Reglage]:
    """Réglages valides de la mémoire des fonds.

    Entrées : data — tokens.toml ; memoire — teintes.json. Sortie : liste de Reglage, sans les entrées aux valeurs
    inconnues, que tour signale au retour de leur fond. Erreurs : aucune. Dépendances : reglage.depuis.
    """
    out = []
    for entree in memoire.values():
        try:
            out.append(depuis(_dict(entree), data))
        except ValueError:
            continue
    return out


def _lire(p: Path) -> str | None:
    """Texte d'un fichier, None s'il est absent ou illisible.

    Entrée : p — fichier. Sortie : son texte ou None. Erreurs : aucune. Dépendances : pathlib.
    """
    try:
        return p.read_text()
    except OSError:
        return None


def regrouper(ch: Chemins, calme: float = 0.1, plafond: float = 0.5, pas: float = 0.02) -> str:
    """Attend la fin d'une rafale d'écritures des entrées.

    Entrées : ch — chemins ; calme — durée sans changement exigée (100 ms) ; plafond — attente maximale (500 ms) ;
    pas — intervalle de sonde (20 ms).
    Sortie : l'empreinte des entrées au moment de la sortie. Erreurs : aucune.
    Dépendances : empreinte_entrees, time.
    """
    debut = stable = time.monotonic()
    emp = empreinte_entrees(ch)
    while (t := time.monotonic()) - stable < calme and t - debut < plafond:
        time.sleep(pas)
        if (e := empreinte_entrees(ch)) != emp:
            emp, stable = e, time.monotonic()
    return emp


def _patienter(ch: Chemins, emp: str, duree: float, pas: float = 0.05) -> bool:
    """Attend une durée, ou moins si les entrées changent : un nouveau thème n'attend pas la fin du précédent.

    Entrées : ch — chemins ; emp — empreinte des entrées du tour ; duree, pas — secondes.
    Sortie : vrai si les entrées ont changé. Erreurs : aucune. Dépendances : empreinte_entrees, time.
    """
    fin = time.monotonic() + duree
    while empreinte_entrees(ch) == emp:
        if time.monotonic() >= fin:
            return False
        time.sleep(pas)
    return True


def tour(ch: Chemins, data: dict, emp: str, env: Mapping[str, str]) -> bool:
    """Un tour d'application : lecture, décision du fond, sorties, rechargements, mémoire de l'état appliqué.

    Entrées : ch — chemins ; data — tokens.toml ; emp — empreinte des entrées lue par regrouper ; env — variables
    (DUNEI_THEME_SANS_KITTY=1, réservée aux tests, vide la liste des kitty à signaler).
    Sortie : vrai si le tour s'est arrêté sur l'écriture de theme.json, à appliquer au suivant. Effets : teintes.json, proposition.json (avec l'accent du thème actif à la teinte proposée,
    « accent » en #rrggbb, pour la pastille de la coque ; une proposition en attente pour le fond courant est
    réécrite quand le thème change, son accent suivant le thème actif, sans effet si le contenu est identique), theme.json (seulement pour le réglage connu d'un
    fond, le tour s'arrêtant alors pour que le suivant l'applique), sorties changées, applique.json
    (« extraite » y porte la teinte de l'image du fond, null sans image lisible).
    Erreurs : aucune levée ; une valeur inconnue de theme.json, une extraction ou une écriture impossibles sont notées au journal
    (valeur inconnue : rien n'est écrit ; dans teintes.json, l'entrée est oubliée). Le lien du thème de curseurs suit le moment (aligner_curseur).
    Dépendances : reglage.depuis, decider, calculer, editeur, recharger, aligner_curseur, code.redater, dolphin.rafraichir, hue, teintes, model, color.to_hex.
    """
    applique, emp_theme = _dict(lire_json(ch.applique, {})), empreinte_fichier(ch.theme)  # empreinte avant lecture
    theme, bureau = _dict(lire_json(ch.theme, {})), _dict(lire_json(ch.bureau, {}))
    famille, moment = choisir_theme(data, theme.get("famille"), theme.get("moment"))
    if theme and (famille, moment) == model.defaut(data) != (theme.get("famille"), theme.get("moment")):
        journal.warning("thème %s/%s inconnu : thème par défaut", theme.get("famille"), theme.get("moment"))
    try:
        reglage = depuis(theme, data)
    except ValueError as e:
        journal.error("%s dans %s : rien n'est appliqué", e, ch.theme)
        return False

    def extraire(image: str) -> tuple[int, bool]:
        """Teinte d'une image, au pas des teintes.

        Entrée : image — chemin. Sortie : (teinte, achromatique).
        Erreurs : ExtractionImpossible si l'image est illisible ou si Pillow ou numpy manquent.
        Dépendances : hue.from_image, hue.decide.
        """
        try:
            r = hue.decide(hue.from_image(Path(image), data["extraction"]), data)
        except (OSError, ImportError, ValueError) as e:
            raise ExtractionImpossible(e) from e
        return r.hue, r.achromatic

    memoire, proposition = _dict(lire_json(ch.teintes, {})), lire_json(ch.proposition, None)
    cle = cle_fond(bureau)
    if cle in memoire:
        memoire[cle] = _dict(memoire[cle])
        try:
            depuis(memoire[cle], data)
        except ValueError as e:
            journal.error("%s dans %s : fond traité comme nouveau", e, ch.teintes)
            del memoire[cle]
    arguments = (bureau.get("image"), reglage, Reglage(data["theme"]["hue"]), emp_theme != applique.get("empreinte_theme"),
                 applique.get("theme"), theme, memoire, proposition if isinstance(proposition, dict) else None,
                 applique, extraire)
    try:
        d = decider(cle, *arguments)
    except ExtractionImpossible as e:
        journal.error("extraction de la teinte du fond impossible (%s) : fond traité comme inconnu", e)
        cle, d = None, Decision(memoire=memoire)
    if d.memoire != memoire:
        ecrire_atomique(ch.teintes, _json(d.memoire))
    if d.proposition:  # la pastille de la coque : l'accent du thème actif à la teinte proposée, jamais calculé en QML
        ecrire_atomique(ch.proposition, _avec_accent(data, famille, moment, d.proposition))
    elif d.effacer_proposition:
        supprimer(ch.proposition)
    elif cle is not None and isinstance(proposition, dict) and proposition.get("empreinte") == cle \
            and proposition.get("teinte") in toutes(data):  # proposition en attente : l'accent suit le thème actif
        ecrire_atomique(ch.proposition, _avec_accent(data, famille, moment, proposition))
    if d.reglage_a_ecrire is not None:
        with verrou_theme(ch):
            # theme.json changé pendant l'extraction (une bascule, un autre réglage) : ce choix l'emporte, et main,
            # qui voit l'entrée changée, refait un tour à partir de lui.
            if empreinte_fichier(ch.theme) == emp_theme:
                ecrire_atomique(ch.theme, _json({"famille": theme.get("famille", famille),
                                                 "moment": theme.get("moment", moment), **d.reglage_a_ecrire.dict()}))
        return True

    emplacement = applique.get("emplacement_gtk3", "A")
    sorties = calculer(data, famille, moment, reglage, ch, emplacement)
    css = next(s for s in sorties if s.cible == "gtk3" and s.chemin.name == "gtk.css")
    alterne = _lire(css.chemin) != css.texte
    if alterne:  # le CSS change : il va dans l'autre emplacement, que gtk-theme désignera
        emplacement = "B" if emplacement == "A" else "A"
        sorties = calculer(data, famille, moment, reglage, ch, emplacement)
    themes_editeur, perimes = editeur(data, [reglage, *_retenus(data, d.memoire)], ch)
    sorties += themes_editeur
    changees = {"gtk3"} if alterne else set()
    for s in sorties:
        try:
            if ecrire_atomique(s.chemin, s.texte):
                changees.add(s.cible)
        except OSError as e:
            journal.error("écriture de %s impossible : %s", s.chemin, e)
    for p in perimes:
        try:
            supprimer(p)
        except OSError as e:
            journal.error("suppression de %s impossible : %s", p, e)
    icones = theme_icones(data, emplacement) if any(s.cible == "icones" for s in sorties) else ""
    if changees and not icones:
        journal.warning("dossiers de Breeze introuvables : le thème d'icônes GTK reste inchangé")
    actives = recharger(changees, moment, emplacement, icones, journal=journal.warning,
                        lister_kitty=(lambda: []) if env.get("DUNEI_THEME_SANS_KITTY") == "1" else pids_kitty)
    if aligner_curseur(moment, ch.data_dir / "icons", ch.applique.parent / MARQUE, journal=journal.warning):
        actives.append("curseur")
    if changees:
        journal.info("sorties changées : %s ; rechargements : %s", " ".join(sorted(changees)), " ".join(actives))
    ecrire_atomique(ch.applique, _json({"empreinte": emp, "empreinte_theme": emp_theme, "fond": cle,
                                        "theme": theme, "emplacement_gtk3": emplacement, "extraite": d.extraite}))
    fil = threading.Thread(target=code.redater, args=(ch.code, lambda duree: _patienter(ch, emp, duree)))
    if "color-scheme" in actives:  # en même temps que Dolphin : Code relit le thème de l'autre moment (L3-25)
        fil.start()
    if "kde" in changees:  # après applique.json, que la coque attend : ce rafraîchissement dure une seconde
        dolphin.rafraichir(journal.warning)
    if fil.ident:  # attendu : une entrée changée d'ici là est reprise par main, l'unité .path ne la verrait pas
        fil.join()
    return False


def oublier_fond(ch: Chemins) -> bool:
    """Rend le fond courant inconnu du service, pour que le prochain tour le propose de nouveau.

    Entrée : ch — chemins. Sortie : False, sans rien modifier, si le fond n'a pas de clé propre (origine « theme »,
    image absente ou illisible) ; True sinon. Effets : retire de teintes.json l'entrée du fond (aucune entrée : rien
    à retirer) et vide le fond mémorisé dans applique.json, de sorte que decider traite le fond comme changé et
    inconnu : il écrit la proposition sans toucher à la teinte en vigueur ni au thème. Si l'extraction donne la
    teinte déjà en vigueur, la proposition est écrite quand même : decider ne compare pas une teinte extraite.
    Erreurs : OSError si une écriture échoue. Dépendances : cle_fond, lire_json, ecrire_atomique.
    """
    cle = cle_fond(_dict(lire_json(ch.bureau, {})))
    if cle in (None, "theme"):
        return False
    memoire = _dict(lire_json(ch.teintes, {}))
    if memoire.pop(cle, None) is not None:
        ecrire_atomique(ch.teintes, _json(memoire))
    applique = _dict(lire_json(ch.applique, {}))
    if applique:
        ecrire_atomique(ch.applique, _json({**applique, "fond": None}))
    return True


def main(env: Mapping[str, str] = os.environ, args: Sequence[str] = ()) -> int:
    """Point d'entrée du service : verrou, regroupement, puis tours jusqu'à stabilité des entrées.

    Entrées : env — variables (HOME, XDG_*, DUNEI_THEME_LIB : dossier de tokens.toml, défaut
    $XDG_DATA_HOME/dunei/theme) ; args — arguments (aucun par défaut, le lanceur passe sys.argv[1:]) : « --reproposer » oublie d'abord le fond
    actuel (oublier_fond, sous le verrou) pour que le tour en refasse la proposition ; « --curseur <moment> » change
    seulement le curseur visible et retire le témoin de la vague (curseur.montrer, appelé par la coque au passage de
    l'onde), sans verrou ni tour.
    Sortie : 0 ; 1 si tokens.toml est illisible ou incomplet, ou si le verrou ne s'ouvre pas (rien n'est fait),
    ou si --reproposer n'a pas de fond (message sur la sortie d'erreur, rien n'est modifié) ; 2 pour un argument
    inconnu.
    Erreurs : notées au journal (sortie d'erreur, recueillie par journald). Au-delà de dix écritures de theme.json par le
    service sans que les entrées se stabilisent, le service s'arrête et le note. Dépendances : fcntl.flock, regrouper, tour,
    curseur.montrer.
    """
    if not journal.handlers:
        h = logging.StreamHandler(sys.stderr)
        h.setFormatter(logging.Formatter("dunei-theme : %(levelname)s %(message)s"))
        journal.addHandler(h)
        journal.setLevel(logging.INFO)
    args = list(args)
    ch = Chemins.depuis_env(env)
    if len(args) == 2 and args[0] == "--curseur" and args[1] in ("jour", "nuit"):
        montrer(args[1], ch.applique.parent / MARQUE, journal=journal.warning)
        return 0
    if args not in ([], ["--reproposer"]):
        journal.error("argument inconnu : %s (seuls --reproposer et --curseur jour|nuit sont connus)", " ".join(args))
        return 2
    data_dir = env.get("XDG_DATA_HOME") or f"{env['HOME']}/.local/share"
    toml = Path(env.get("DUNEI_THEME_LIB") or f"{data_dir}/dunei/theme") / "tokens.toml"
    try:
        data = model.load(toml)
    except (OSError, tomllib.TOMLDecodeError, KeyError) as e:
        journal.error("%s illisible : %s", toml, e)
        return 1
    try:
        ch.verrou.parent.mkdir(parents=True, exist_ok=True)
        verrou = open(ch.verrou, "a")
    except OSError as e:
        journal.error("ouverture du verrou %s impossible : %s", ch.verrou, e)
        return 1
    with verrou:
        fcntl.flock(verrou, fcntl.LOCK_EX)
        supprimer(ch.applique.with_name("teintes-permises.json"))  # cache des versions antérieures à L4-11
        if args and not oublier_fond(ch):
            journal.error("le fond actuel n'a pas d'image propre : rien à proposer")
            return 1
        ecritures = 0  # seules celles du service peuvent boucler ; les choix enchaînés de JuneI sont tous suivis
        while ecritures < TOURS_MAX:
            emp = regrouper(ch)
            ecritures += tour(ch, data, emp, env)
            if empreinte_entrees(ch) == emp:
                return 0
        journal.error("theme.json réécrit %d fois par le service sans se stabiliser : arrêt", TOURS_MAX)
    return 0


if __name__ == "__main__":
    sys.exit(main(os.environ, sys.argv[1:]))
