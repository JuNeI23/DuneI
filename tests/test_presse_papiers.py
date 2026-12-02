"""Tests de l'historique du presse-papiers (L2-31) : logique pure et module de la coque.

Rôle : éprouve age, libelle et curseurApresOubli dans un vrai Quickshell, par l'IPC de la coque d'essai
coque/PressePapiers/essai/logique ; la lecture, le clavier, l'oubli, l'état vide et la forme du module
(essai/fenetre), dunei-presse-papiers remplacé par un faux script.
Entrées : aucune. Sorties : résultats unittest. Erreurs : échecs de test.
Dépendances : qs (Quickshell ≥ 0.3), tests.test_coque_theme (EssaiCoque).
"""
import json
import os
import stat
import subprocess
import time
import unittest

from tests.test_coque_theme import DELAI, QS, ROOT, EssaiCoque

NBSP = " "


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class LogiqueTest(EssaiCoque, unittest.TestCase):
    """La logique de pressepapiers.js, appelée par l'IPC d'une coque d'essai sans fenêtre."""

    essai = ROOT / "coque" / "PressePapiers" / "essai" / "logique"
    teintes = ()

    def setUp(self):
        """Lance la coque d'essai et attend qu'elle soit prête.

        Entrées : aucune. Sortie : aucune ; self.proc tient la coque. Erreurs : échec si « essai : prêt » manque.
        Dépendances : EssaiCoque.setUp, lancer, attendre.
        """
        super().setUp()
        self.lancer(self.dir)
        self.attendre("essai : prêt")

    def appeler(self, fonction: str, *args):
        """Appelle une fonction de pressepapiers.js et rend sa valeur décodée.

        Entrées : fonction, son nom ; args, ses arguments. Sortie : la valeur décodée. Erreurs : échec si la
        fonction lève ; CalledProcessError si l'IPC échoue. Dépendances : qs.
        """
        sortie = subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "essai", "appeler", fonction,
                                 json.dumps({"args": list(args)})], check=True, capture_output=True, text=True,
                                timeout=DELAI).stdout.strip()
        self.assertFalse(sortie.startswith("erreur"), sortie)
        return json.loads(sortie)

    def texte(self, apercu):
        """Libellé d'une entrée texte. Entrée : l'aperçu. Sortie : le libellé. Erreurs : voir appeler."""
        return self.appeler("libelle", {"mime": "text/plain", "image": False, "apercu": apercu}, [[1920, 1200]])

    def image(self, l, h):
        """Libellé d'une image de l × h sur un écran de 1920 × 1200. Sortie : le libellé. Erreurs : voir appeler."""
        return self.appeler("libelle", {"mime": "image/png", "image": True, "largeur": l, "hauteur": h, "apercu": ""},
                            [[1920, 1200]])

    def test_age(self):
        """Vérifie les seuils d'âge, et l'horodatage inconnu.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler.
        """
        for s, attendu in [(0, "à l'instant"), (59, "à l'instant"), (60, "il y a 1 min"),
                           (3599, "il y a 59 min"), (3600, "il y a 1 h"), (86399, "il y a 23 h"),
                           (86400, "hier"), (172800, "il y a 2 j")]:
            self.assertEqual(self.appeler("age", 1000, 1000 + s), attendu, s)
        self.assertEqual(self.appeler("age", None, 1000), "")

    def test_libelle_capture(self):
        """Une image aux dimensions d'un écran est une capture. Entrées/sortie : aucune. Erreurs : assertion."""
        self.assertEqual(self.image(1920, 1200), f"Capture 1920{NBSP}×{NBSP}1200")

    def test_libelle_image(self):
        """Une autre image est une image. Entrées/sortie : aucune. Erreurs : assertion."""
        self.assertEqual(self.image(640, 480), f"Image 640{NBSP}×{NBSP}480")

    def test_libelle_texte(self):
        """Le libellé d'un texte est sa première ligne non vide. Entrées/sortie : aucune. Erreurs : assertion."""
        self.assertEqual(self.texte("\n  git log\nsuite"), "git log")

    def test_libelle_blanc(self):
        """Un texte blanc se dit « Texte vide ». Entrées/sortie : aucune. Erreurs : assertion."""
        self.assertEqual(self.texte("\n \t\n"), "Texte vide")

    def test_libelle_long(self):
        """Une ligne de 10 000 caractères reste une seule ligne. Entrées/sortie : aucune. Erreurs : assertion."""
        r = self.texte("a" * 10000)
        self.assertNotIn("\n", r)
        self.assertTrue(r.startswith("aaa"))

    def test_curseur_apres_oubli(self):
        """Le curseur garde son rang, recule en fin de liste, ou vaut -1. Entrées/sortie : aucune. Erreurs : assertion."""
        self.assertEqual(self.appeler("curseurApresOubli", 1, 4), 1)
        self.assertEqual(self.appeler("curseurApresOubli", 4, 4), 3)
        self.assertEqual(self.appeler("curseurApresOubli", 0, 0), -1)


# Faux dunei-presse-papiers : journalise chaque appel dans FAUX_JOURNAL ; « liste » rend le fichier FAUX_LISTE, en
# marquant son début et sa fin dans FAUX_LECTURES, après une attente (0,15 s, ou la durée écrite dans FAUX_ATTENTE) qui
# laisse des lectures se chevaucher si la coque en lançait deux à la fois ; « oublier » retire l'entrée de FAUX_LISTE ;
# « remettre » rend 1 pour un identifiant inconnu, comme le vrai script.
FAUX_SCRIPT = """#!/bin/sh
echo "$*" >> "$FAUX_JOURNAL"
case "$1" in
    liste) echo debut >> "$FAUX_LECTURES"; sleep "$(cat "$FAUX_ATTENTE" 2>/dev/null || echo 0.15)"
           cat "$FAUX_LISTE"; echo fin >> "$FAUX_LECTURES" ;;
    remettre) grep -q "\\"id\\": \\"$2\\"" "$FAUX_LISTE" ;;
    oublier) python3 -c 'import json, sys
d = json.load(open(sys.argv[1])); d["entrees"] = [e for e in d["entrees"] if e["id"] != sys.argv[2]]
json.dump(d, open(sys.argv[1], "w"))' "$FAUX_LISTE" "$2" ;;
    *) exit 1 ;;
esac
"""


def entree(ident: str, apercu: str = "texte", image: bool = False, vignette=None) -> dict:
    """Construit une entrée au format de « dunei-presse-papiers liste ».

    Entrées : ident, l'identifiant ; apercu ; image, vrai pour une image 1920 × 1200 ; vignette, son chemin ou None.
    Sortie : le dictionnaire. Erreurs : aucune. Dépendances : aucune.
    """
    return {"id": ident, "horodatage": 1000, "mime": "image/png" if image else "text/plain", "image": image,
            "largeur": 1920 if image else None, "hauteur": 1200 if image else None, "apercu": apercu,
            "vignette": vignette}


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class FenetreTest(EssaiCoque, unittest.TestCase):
    """Le module de l'historique sous offscreen : lecture, clavier, oubli, état vide et forme de taille constante.

    La coque d'essai est lancée dans son propre groupe de processus (groupe), tué en entier à la fin de chaque essai,
    pour que le faux script ne survive jamais à la coque. Le faux dunei-presse-papiers et un faux hyprctl sont en tête
    du PATH : le vrai script n'est jamais appelé.
    """

    essai = ROOT / "coque" / "PressePapiers" / "essai" / "fenetre"
    teintes = (55,)
    groupe = True

    def setUp(self):
        """Pose les faux binaires et une liste de deux entrées, lance la coque d'essai et attend qu'elle soit prête.

        Entrées : aucune. Sortie : aucune ; self.liste, self.appels et self.lectures sont les fichiers du faux script.
        Erreurs : échec si la coque ne devient pas prête. Dépendances : EssaiCoque, FAUX_SCRIPT.
        """
        super().setUp()
        self.installer(55)
        faux = self.dir.parent / "bin"
        faux.mkdir()
        (faux / "dunei-presse-papiers").write_text(FAUX_SCRIPT)
        (faux / "hyprctl").write_text("#!/bin/sh\nexit 1\n")
        for nom in ("dunei-presse-papiers", "hyprctl"):
            (faux / nom).chmod(stat.S_IRWXU)
        self.liste = self.dir.parent / "liste.json"
        self.appels = self.dir.parent / "appels"
        self.lectures = self.dir.parent / "lectures"
        self.ecrire([entree("12", "git log"), entree("9", "https://example.org")])
        self.environnement = {"QT_QPA_PLATFORM": "offscreen", "WAYLAND_DISPLAY": None, "DISPLAY": None,
                              "HYPRLAND_INSTANCE_SIGNATURE": None, "DBUS_SESSION_BUS_ADDRESS": "disabled:",
                              "PATH": f"{faux}:{os.environ['PATH']}", "FAUX_LISTE": str(self.liste),
                              "FAUX_JOURNAL": str(self.appels), "FAUX_LECTURES": str(self.lectures),
                              "FAUX_ATTENTE": str(self.dir.parent / "attente")}
        self.lancer(self.dir)
        self.attendre("essai : prêt")

    def ecrire(self, entrees: list) -> None:
        """Change la sortie de « liste » du faux script. Entrée : les entrées. Sortie : aucune. Erreurs : aucune."""
        self.liste.write_text(json.dumps({"max": 10, "entrees": entrees}))

    def appel(self, cible: str, fonction: str, *args: str) -> str:
        """Appelle une fonction IPC de la coque d'essai.

        Entrées : cible, « essai » ou « pressepapiers » ; fonction ; args. Sortie : la sortie de qs, sans blancs.
        Erreurs : CalledProcessError si l'IPC échoue. Dépendances : qs.
        """
        return subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", cible, fonction, *args], check=True,
                              capture_output=True, text=True, timeout=DELAI).stdout.strip()

    def etat(self) -> dict:
        """État de la coque d'essai (voir son IpcHandler). Sortie : le dictionnaire. Erreurs : voir appel."""
        return json.loads(self.appel("essai", "etat"))

    def journal_appels(self) -> list:
        """Appels reçus par le faux script, un par ligne. Sortie : la liste. Erreurs : aucune."""
        return self.appels.read_text().splitlines() if self.appels.exists() else []

    def jusqua(self, condition, message: str):
        """Attend qu'une condition devienne vraie.

        Entrées : condition, fonction sans argument ; message, ajouté à l'échec. Sortie : la première valeur vraie.
        Erreurs : échec au délai, avec le journal de la coque. Dépendances : journal.
        """
        fin = time.monotonic() + DELAI
        while not (valeur := condition()):
            if time.monotonic() > fin:
                self.fail(f"{message}\n{self.journal()}")
            time.sleep(0.02)
        return valeur

    def ouvrir(self) -> dict:
        """Ouvre la surface par l'IPC du module et attend la fin de la lecture.

        Entrées : aucune. Sortie : l'état de la coque d'essai. Erreurs : voir jusqua. Dépendances : appel, etat.
        """
        avant = self.etat()["lectures"]
        self.appel("pressepapiers", "ouvrir")
        return self.jusqua(lambda: (e := self.etat())["lectures"] > avant and not e["lecture"] and e, "lecture")

    def module(self) -> dict:
        """État rendu par l'IPC du module (pressepapiers etat). Sortie : le dictionnaire. Erreurs : voir appel."""
        return json.loads(self.appel("pressepapiers", "etat"))

    def test_ouvrir_lit(self):
        """L'ouverture lit la liste une fois ; le curseur est sur la première des deux entrées."""
        self.ouvrir()
        self.assertEqual(self.journal_appels(), ["liste"])
        self.assertEqual(self.module(), {"ouvert": True, "curseur": 0, "entrees": 2})

    def test_clavier(self):
        """Flèches, chiffre, Entrée et Échap : curseur, remise de l'entrée choisie et fermeture."""
        self.ecrire([entree("12", "git log"), entree("9", "https://example.org"), entree("7", "trois")])
        self.ouvrir()
        for cle in ("Down", "Down", "Up"):
            self.appel("essai", "touche", cle)
        self.assertEqual(self.module()["curseur"], 1)
        self.appel("essai", "touche", "2")
        self.jusqua(lambda: "remettre 9" in self.journal_appels(), "remettre par la touche 2")
        self.assertFalse(self.module()["ouvert"])
        self.ouvrir()
        self.appel("essai", "touche", "Down")
        self.appel("essai", "touche", "Return")
        self.jusqua(lambda: self.journal_appels().count("remettre 9") == 2, "remettre par Entrée")
        self.assertFalse(self.module()["ouvert"])
        self.ouvrir()
        n = len(self.journal_appels())
        self.appel("essai", "touche", "Escape")
        self.assertFalse(self.module()["ouvert"])
        time.sleep(0.3)
        self.assertEqual(len(self.journal_appels()), n)

    def test_touche_zero(self):
        """Avec dix entrées, la touche 0 remet la dixième, et la touche 9 la neuvième."""
        self.ecrire([entree(str(i), f"t{i}") for i in range(10)])
        self.ouvrir()
        self.appel("essai", "touche", "0")
        self.jusqua(lambda: "remettre 9" in self.journal_appels(), "remettre par la touche 0")
        self.ouvrir()
        self.appel("essai", "touche", "9")
        self.jusqua(lambda: "remettre 8" in self.journal_appels(), "remettre par la touche 9")

    def test_oublier(self):
        """Suppr sur le dernier rang : oubli, relecture, surface ouverte, curseur au rang qui reste."""
        self.ouvrir()
        self.appel("essai", "touche", "Down")
        avant = self.etat()["lectures"]
        self.appel("essai", "touche", "Delete")
        self.jusqua(lambda: (e := self.etat())["lectures"] > avant and not e["lecture"], "relecture après oubli")
        self.assertEqual(self.journal_appels(), ["liste", "oublier 9", "liste"])
        self.assertEqual(self.module(), {"ouvert": True, "curseur": 0, "entrees": 1})
        self.jusqua(lambda: len(self.etat()["rangees"]) == 1, "une rangée")

    def test_vide(self):
        """Sans copie : la mention « Aucune copie pour l'instant » et aucune rangée."""
        self.ecrire([])
        e = self.ouvrir()
        self.assertEqual((e["vide"], e["rangees"]), ("Aucune copie pour l'instant", []))
        self.assertEqual(self.module()["curseur"], -1)
        self.assertNotRegex(self.journal(), r"TypeError|ReferenceError|Cannot read")

    def test_vignette_absente(self):
        """Une image sans vignette garde sa rangée et son libellé, sans image chargée."""
        self.ecrire([entree("4", "[[ binary data ]]", image=True)])
        e = self.ouvrir()
        self.assertEqual(len(e["rangees"]), 1)
        self.assertRegex(e["rangees"][0]["libelle"], r"^(Capture|Image) 1920 × 1200$")
        self.assertFalse(e["rangees"][0]["vignette"])
        self.assertEqual(e["vide"], "")

    def test_bascule_rapide(self):
        """Cinq bascules d'affilée : jamais deux lectures à la fois, et la surface finit ouverte."""
        for _ in range(5):
            self.appel("pressepapiers", "basculer")
        self.jusqua(lambda: (e := self.etat())["lectures"] >= 1 and not e["lecture"], "lectures achevées")
        time.sleep(0.4)
        self.jusqua(lambda: not self.etat()["lecture"], "lectures achevées")
        marques = self.lectures.read_text().split()
        self.assertEqual(marques, ["debut", "fin"] * (len(marques) // 2))
        self.assertTrue(self.module()["ouvert"])

    def test_bascule_paire(self):
        """Quatre bascules pendant une lecture lente : la surface finit fermée, sans lecture retenue rejouée."""
        (self.dir.parent / "attente").write_text("1")
        for _ in range(4):
            self.appel("pressepapiers", "basculer")
        self.jusqua(lambda: (e := self.etat())["lectures"] >= 1 and not e["lecture"], "lecture achevée")
        time.sleep(0.4)
        self.assertEqual(self.lectures.read_text().split(), ["debut", "fin"])
        self.assertFalse(self.module()["ouvert"])

    def test_contenu_attend_la_lecture(self):
        """Rouvrir pendant une lecture lente : rien n'est montré avant la fin, puis les nouvelles entrées."""
        self.ouvrir()
        self.appel("pressepapiers", "fermer")
        self.jusqua(lambda: not self.etat()["charge"], "forme rentrée")
        self.ecrire([entree("30", "neuf")])
        (self.dir.parent / "attente").write_text("1")
        avant = self.etat()["lectures"]
        self.appel("pressepapiers", "ouvrir")
        while (e := self.etat())["lectures"] == avant:
            self.assertFalse(e["lu"] or e["montre"], e)
            time.sleep(0.05)
        e = self.jusqua(lambda: (e := self.etat())["montre"] and e, "contenu montré")
        self.assertEqual([r["libelle"] for r in e["rangees"]], ["neuf"])
        self.assertEqual(self.module()["curseur"], 0)

    def test_survol_sans_mouvement(self):
        """Un survol sans mouvement du pointeur ne déplace pas le curseur ; un mouvement réel, si."""
        self.ecrire([entree(str(i), f"t{i}") for i in range(5)])
        self.ouvrir()
        e = self.jusqua(lambda: (e := self.etat())["phase"] == "repos" and e["montre"] and e, "repos ouvert")
        x, y = e["rangees"][4]["centre"]
        self.appel("essai", "pointeur", str(x), str(y))
        self.appel("essai", "pointeur", str(x), str(y))
        self.assertEqual(self.module()["curseur"], 0)
        x, y = e["rangees"][2]["centre"]
        self.appel("essai", "pointeur", str(x), str(y))
        self.assertEqual(self.module()["curseur"], 2)

    def test_rouvrir_relit(self):
        """Ouvrir, fermer, changer la liste, rouvrir : les nouvelles entrées remplacent les anciennes."""
        self.ouvrir()
        self.appel("pressepapiers", "fermer")
        self.ecrire([entree("20", "nouveau"), entree("19", "b"), entree("18", "c")])
        e = self.ouvrir()
        self.assertEqual([r["libelle"] for r in e["rangees"]], ["nouveau", "b", "c"])
        self.assertEqual(self.module()["entrees"], 3)

    def test_hauteur_constante(self):
        """La hauteur du corps de la forme est la même sans copie et avec 1, 2 ou 10 copies."""
        hauteurs = set()
        for n in (0, 1, 2, 10):
            self.ecrire([entree(str(i), f"t{i}") for i in range(n)])
            self.ouvrir()
            hauteurs.add(self.etat()["hauteur"])
            self.appel("pressepapiers", "fermer")
        self.assertEqual(len(hauteurs), 1, hauteurs)
        self.assertGreater(hauteurs.pop(), 0)
