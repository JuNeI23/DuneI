"""Service dunei-theme-appliquer : regroupement, tour d'application et rebouclage (L2-26).

Usage : python3 -m dunei_theme.appliquer (ou config/bin/dunei-theme-appliquer, lancé par dunei-theme.path).
"""

from __future__ import annotations

import fcntl
import json
import logging
import os
import sys
import time
import tomllib
from pathlib import Path
from typing import Mapping

from .. import hue, model
from ..teintes import recaler, valides
from .etat import (Chemins, cle_fond, ecrire_atomique, empreinte_entrees, empreinte_fichier, journal, lire_json,
                   supprimer)
from .fond import Decision, decider
from .recharges import pids_kitty, recharger
from .sorties import calculer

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


def tour(ch: Chemins, data: dict, emp: str, env: Mapping[str, str]) -> None:
    """Un tour d'application : lecture, décision du fond, sorties, rechargements, mémoire de l'état appliqué.

    Entrées : ch — chemins ; data — tokens.toml ; emp — empreinte des entrées lue par regrouper ; env — variables
    (DUNEI_THEME_SANS_KITTY=1, réservée aux tests, vide la liste des kitty à signaler).
    Sortie : aucune. Effets : teintes.json, proposition.json, theme.json (seulement pour la teinte connue d'un
    fond, le tour s'arrêtant alors pour que le suivant l'applique), sorties changées, applique.json.
    Erreurs : aucune levée ; une teinte interdite, une extraction ou une écriture impossibles sont notées au journal
    (teinte interdite : rien n'est écrit). Dépendances : decider, calculer, recharger, hue, teintes.
    """
    applique = _dict(lire_json(ch.applique, {}))
    theme, bureau = _dict(lire_json(ch.theme, {})), _dict(lire_json(ch.bureau, {}))
    famille, moment = theme.get("famille"), theme.get("moment")
    if (famille, moment) not in model.themes(data):
        if theme:
            journal.warning("thème %s/%s inconnu ou retiré : thème par défaut", famille, moment)
        famille, moment = model.defaut(data)
    teinte = theme.get("teinte")
    if not isinstance(teinte, int) or isinstance(teinte, bool):
        teinte = data["theme"]["hue"]
    if teinte not in valides(data):
        journal.error("teinte %s interdite dans %s : rien n'est appliqué", teinte, ch.theme)
        return

    def extraire(image: str) -> tuple[int, bool]:
        """Teinte d'une image, recalée sur les teintes permises.

        Entrée : image — chemin. Sortie : (teinte, achromatique). Erreurs : OSError, ImportError (Pillow, numpy).
        Dépendances : hue.from_image, hue.decide, recaler.
        """
        r = hue.decide(hue.from_image(Path(image), data["extraction"]), data)
        return recaler(r.hue, valides(data)), r.achromatic

    memoire, proposition = _dict(lire_json(ch.teintes, {})), lire_json(ch.proposition, None)
    cle, emp_theme = cle_fond(bureau), empreinte_fichier(ch.theme)
    arguments = (bureau.get("image"), teinte, data["theme"]["hue"], emp_theme != applique.get("empreinte_theme"),
                 applique.get("theme"), theme, memoire, proposition if isinstance(proposition, dict) else None,
                 applique, extraire)
    try:
        d = decider(cle, *arguments)
    except (OSError, ImportError, ValueError) as e:
        journal.error("extraction de la teinte du fond impossible (%s) : fond traité comme inconnu", e)
        cle, d = None, Decision(memoire=memoire)
    if d.memoire != memoire:
        ecrire_atomique(ch.teintes, _json(d.memoire))
    if d.proposition:
        ecrire_atomique(ch.proposition, _json(d.proposition))
    if d.effacer_proposition:
        supprimer(ch.proposition)
    if d.teinte_a_ecrire is not None:
        ecrire_atomique(ch.theme, _json({"famille": theme.get("famille", famille),
                                         "moment": theme.get("moment", moment), "teinte": d.teinte_a_ecrire}))
        return

    emplacement = applique.get("emplacement_gtk3", "A")
    sorties = calculer(data, famille, moment, teinte, ch, emplacement)
    css = next(s for s in sorties if s.cible == "gtk3" and s.chemin.name == "gtk.css")
    alterne = not css.chemin.exists() or css.chemin.read_text() != css.texte
    if alterne:  # le CSS change : il va dans l'autre emplacement, que gtk-theme désignera
        emplacement = "B" if emplacement == "A" else "A"
        sorties = calculer(data, famille, moment, teinte, ch, emplacement)
    changees = {"gtk3"} if alterne else set()
    for s in sorties:
        try:
            if ecrire_atomique(s.chemin, s.texte):
                changees.add(s.cible)
        except OSError as e:
            journal.error("écriture de %s impossible : %s", s.chemin, e)
    actives = recharger(changees, moment, emplacement, journal=journal.warning,
                        lister_kitty=(lambda: []) if env.get("DUNEI_THEME_SANS_KITTY") == "1" else pids_kitty)
    if changees:
        journal.info("sorties changées : %s ; rechargements : %s", " ".join(sorted(changees)), " ".join(actives))
    ecrire_atomique(ch.applique, _json({"empreinte": emp, "empreinte_theme": emp_theme, "fond": cle,
                                        "theme": theme, "emplacement_gtk3": emplacement}))


def main(env: Mapping[str, str] = os.environ) -> int:
    """Point d'entrée du service : verrou, regroupement, puis tours jusqu'à stabilité des entrées.

    Entrée : env — variables (HOME, XDG_*, DUNEI_THEME_LIB : dossier de tokens.toml, défaut
    $XDG_DATA_HOME/dunei/theme).
    Sortie : 0 ; 1 si tokens.toml est illisible ou incomplet (rien n'est fait).
    Erreurs : notées au journal (sortie d'erreur, recueillie par journald). Au-delà de dix tours sans que les
    entrées se stabilisent, le service s'arrête et le note. Dépendances : fcntl.flock, regrouper, tour.
    """
    if not journal.handlers:
        h = logging.StreamHandler(sys.stderr)
        h.setFormatter(logging.Formatter("dunei-theme : %(levelname)s %(message)s"))
        journal.addHandler(h)
        journal.setLevel(logging.INFO)
    ch = Chemins.depuis_env(env)
    data_dir = env.get("XDG_DATA_HOME") or f"{env['HOME']}/.local/share"
    toml = Path(env.get("DUNEI_THEME_LIB") or f"{data_dir}/dunei/theme") / "tokens.toml"
    try:
        data = model.load(toml)
        valides(data)
    except (OSError, tomllib.TOMLDecodeError, KeyError) as e:
        journal.error("%s illisible : %s", toml, e)
        return 1
    ch.verrou.parent.mkdir(parents=True, exist_ok=True)
    with open(ch.verrou, "a") as verrou:
        fcntl.flock(verrou, fcntl.LOCK_EX)
        for _ in range(TOURS_MAX):
            emp = regrouper(ch)
            tour(ch, data, emp, env)
            if empreinte_entrees(ch) == emp:
                return 0
        journal.error("entrées encore changeantes après %d tours : arrêt", TOURS_MAX)
    return 0


if __name__ == "__main__":
    sys.exit(main())
