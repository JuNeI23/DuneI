"""Lanceur parallèle de la suite de tests de DuneI (L2-87).

La suite passe surtout son temps à attendre : démarrage des coques d'essai, ressorts, délais de notification. Elle
est donc découpée en unités indépendantes, une classe de test par processus, et ces unités tournent ensemble sur tous
les cœurs. Une classe dont la durée mesurée dépasse la durée visée est fractionnée en plusieurs paquets de tests.
Les durées du dernier passage, gardées dans tests/.durees.json (hors de git), ordonnent les unités de la plus longue à
la plus courte et décident des fractionnements ; sans elles, chaque classe forme une unité.
Une unité en échec est relancée une fois, seule, après la phase parallèle : plusieurs tests jouent contre des échéances
réelles, que la charge de la phase parallèle peut décaler. Si elle passe seule, le bilan la nomme instable sans faire
échouer la suite ; si elle échoue encore, c'est un échec, rapporté avec sa sortie.

Usage : python3 -m tests.parallele [-j N] [module ...]
        module : nom court (reseau) ou complet (tests.test_reseau) ; sans module, toute la suite.
"""
import argparse
import json
import math
import os
import re
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
DUREES = RACINE / "tests" / ".durees.json"
VIVANTS: set[int] = set()  # groupes des unités en cours, tués si le lanceur est interrompu
PLANCHER = 30.0  # durée visée minimale d'une unité, en secondes : en deçà, fractionner coûte plus qu'il ne rapporte


def tests_par_classe(modules: list[str]) -> dict[str, list[str]]:
    """Recense les tests de la suite, groupés par classe.

    Rôle : charger les modules demandés, ou découvrir toute la suite, et ranger chaque identifiant de test sous sa
    classe. Un module qui ne s'importe pas forme une unité à lui seul, pour que son erreur paraisse au passage.
    Entrées : modules — noms complets de modules ; vide pour toute la suite.
    Sortie : dictionnaire classe (tests.module.Classe) → identifiants de ses tests, dans l'ordre du chargeur.
    Erreurs : aucune ; les échecs d'import sont reportés au passage du module.
    Dépendances : unittest.
    """
    chargeur = unittest.defaultTestLoader
    suite = chargeur.loadTestsFromNames(modules) if modules else chargeur.discover("tests", top_level_dir=str(RACINE))
    classes: dict[str, list[str]] = defaultdict(list)

    def parcourir(s):
        """Descend dans une suite et range chacun de ses tests.

        Entrée : s, une suite de unittest. Sortie : aucune ; classes est rempli. Un nom qui ne se charge pas
        (_FailedTest) devient une unité vide, lancée sous ce nom, pour que unittest y rapporte son erreur.
        Erreurs : aucune. Dépendances : classes.
        """
        for t in s:
            if isinstance(t, unittest.TestSuite):
                parcourir(t)
            elif type(t).__name__ == "_FailedTest":
                classes[t.id().removeprefix("unittest.loader._FailedTest.")] = []
            else:
                classes[t.id().rsplit(".", 1)[0]].append(t.id())
    parcourir(suite)
    return classes


def unites(classes: dict[str, list[str]], durees: dict[str, float], ouvriers: int) -> list[tuple[str, list[str]]]:
    """Découpe la suite en unités de travail, de la plus longue à la plus courte.

    Rôle : une classe forme une unité ; si sa durée connue dépasse la durée visée (le total réparti sur les
    ouvriers, au moins PLANCHER), elle est fractionnée en paquets de tests consécutifs de taille égale.
    Entrées : classes — sortie de tests_par_classe ; durees — durées par classe du dernier passage ; ouvriers —
    nombre de processus simultanés.
    Sortie : liste de couples (classe, arguments de unittest), triée par durée estimée décroissante.
    Erreurs : aucune. Dépendances : math.
    """
    visee = max(PLANCHER, sum(durees.get(c, 0) for c in classes) / ouvriers)
    sortie = []
    for classe, ids in classes.items():
        d = durees.get(classe, 0)
        n = min(max(1, math.ceil(d / visee)), max(1, len(ids)))
        if n == 1:
            sortie.append((d, classe, [classe]))
        else:
            taille = math.ceil(len(ids) / n)
            sortie += [(d / n, classe, ids[i:i + taille]) for i in range(0, len(ids), taille)]
    return [(c, a) for _, c, a in sorted(sortie, key=lambda u: -u[0])]


def passer(arguments: list[str]) -> tuple[int, str, float]:
    """Lance une unité dans son propre processus et son propre groupe de processus.

    Rôle : exécuter unittest sur les arguments, puis tuer le groupe entier, pour qu'aucune coque d'essai ni aucun
    faux binaire laissé par un test ne survive à son unité. La sortie va dans un fichier, non dans un tube : un
    descendant qui la garde ouverte ne retient pas l'unité, qui finit avec son processus unittest.
    Entrées : arguments — noms de classes ou identifiants de tests pour unittest.
    Sortie : (code de retour, sortie combinée, durée en secondes).
    Erreurs : aucune ; un échec de lancement se lit dans le code de retour et la sortie.
    Dépendances : python, unittest, tempfile, os.killpg, VIVANTS.
    """
    debut = time.monotonic()
    with tempfile.TemporaryFile("w+") as journal:
        p = subprocess.Popen([sys.executable, "-m", "unittest", *arguments], cwd=RACINE, stdout=journal,
                             stderr=subprocess.STDOUT, text=True, start_new_session=True)
        VIVANTS.add(p.pid)
        p.wait()
        tuer(p.pid)
        journal.seek(0)
        return p.returncode, journal.read(), time.monotonic() - debut


def tuer(groupe: int) -> None:
    """Tue un groupe de processus d'unité, s'il vit encore, et l'ôte des vivants.

    Entrée : groupe, l'identifiant du groupe (celui du processus unittest). Sortie : aucune.
    Erreurs : aucune ; un groupe déjà éteint est ignoré. Dépendances : os.killpg, VIVANTS.
    """
    VIVANTS.discard(groupe)
    try:
        os.killpg(groupe, signal.SIGKILL)
    except ProcessLookupError:
        pass


def main() -> int:
    """Point d'entrée : découpe, lance en parallèle, rend compte, retient les durées.

    Entrées : la ligne de commande (voir l'en-tête du module).
    Sortie : 0 si toutes les unités réussissent, en parallèle ou relancées seules ; 1 sinon. La sortie complète des
             unités en échec, puis un bilan qui nomme aussi les unités instables.
    Erreurs : aucune propre ; celles des tests sont rapportées. Interrompu (Ctrl-C), il tue les unités en cours et
             rend 130.
    Dépendances : tests_par_classe, unites, passer, tuer.
    """
    parseur = argparse.ArgumentParser(description="Suite de tests de DuneI, en parallèle.")
    parseur.add_argument("-j", type=int, default=os.cpu_count() or 1, help="processus simultanés (défaut : les cœurs)")
    parseur.add_argument("modules", nargs="*", help="modules à lancer (reseau ou tests.test_reseau)")
    args = parseur.parse_args()
    modules = [m if m.startswith("tests.") else f"tests.test_{m}" for m in args.modules]
    try:
        durees = json.loads(DUREES.read_text())
    except (OSError, ValueError):
        durees = {}  # absent (premier passage, contrôle GitHub) ou illisible : chaque classe forme une unité
    travail = unites(tests_par_classe(modules), durees, args.j)
    debut = time.monotonic()
    ex = ThreadPoolExecutor(args.j)
    try:
        resultats = list(ex.map(lambda u: (u[0], *passer(u[1])), travail))
    except KeyboardInterrupt:
        # Les unités, dans leur propre session, ne reçoivent pas le Ctrl-C du terminal : elles sont tuées ici.
        ex.shutdown(wait=False, cancel_futures=True)
        for groupe in list(VIVANTS):
            tuer(groupe)
        return 130
    ex.shutdown()
    mesure: dict[str, float] = defaultdict(float)
    total, echecs, instables = 0, [], []
    for (classe, arguments), (_, code, sortie, duree) in zip(travail, resultats):
        mesure[classe] += duree
        total += sum(int(n) for n in re.findall(r"^Ran (\d+) tests?", sortie, re.M))
        if code:
            code, seule, _ = passer(arguments)
            if code:
                echecs.append(classe)
                print(f"\n===== {classe} =====\n{sortie}\n----- relancée seule -----\n{seule}", end="")
            else:
                instables += re.findall(r"^(?:FAIL|ERROR): \S+ \(([^)]+)\)", sortie, re.M) or [classe]
    provisoire = DUREES.with_suffix(f".{os.getpid()}")
    provisoire.write_text(json.dumps({**durees, **mesure}, indent=0, sort_keys=True))
    provisoire.replace(DUREES)  # remplacement atomique : un passage simultané ne lit jamais un fichier à moitié écrit
    bilan = f"{total} tests, {len(travail)} unités sur {args.j} processus, {time.monotonic() - debut:.0f} s"
    if instables:
        print(f"\ninstables (échec en parallèle, succès seuls) : {', '.join(sorted(set(instables)))}")
    print(f"\n{bilan} : {'ÉCHEC dans ' + ', '.join(sorted(set(echecs))) if echecs else 'OK'}")
    return 1 if echecs else 0


if __name__ == "__main__":
    sys.exit(main())
