"""Tests de la transition jour/nuit en vague (L2-86) : logique pure, état et calque de la coque.

Rôle : éprouve cibleDe, rayonFinal, adoucir et signalAtteint dans un vrai Quickshell, par l'IPC de la coque d'essai
coque/Vague/essai/logique ; les phases d'EtatVague (coque/Vague/essai/etat), dunei-theme remplacé par un faux script.
Entrées : aucune. Sorties : résultats unittest. Erreurs : échecs de test.
Dépendances : qs (Quickshell ≥ 0.3), tests.test_coque_theme (EssaiCoque).
"""
import json
import math
import os
import stat
import subprocess
import time
import unittest

from tests.test_coque_theme import DELAI, QS, ROOT, EssaiCoque

COURBE = [0.54, 0, 0.34, 0.99]
# Faux dunei-theme : note son argument, écrit theme.json comme la vraie commande, puis, après FAUX_DELAI secondes,
# applique.json comme le service à la fin de ses rechargements, sauf si FAUX_SANS_SIGNAL vaut 1.
FAUX_THEME = """#!/bin/sh
echo "$1" >> "$FAUX_JOURNAL"
printf '{"famille": "dominante", "moment": "%s"}\\n' "$1" > "$DUNEI_TOKENS_DIR/.theme.tmp"
mv "$DUNEI_TOKENS_DIR/.theme.tmp" "$DUNEI_TOKENS_DIR/theme.json"
[ "$FAUX_SANS_SIGNAL" = 1 ] && exit 0
sleep "${FAUX_DELAI:-0.3}"
printf '{"theme": {"famille": "dominante", "moment": "%s"}}\\n' "$1" > "$DUNEI_ETAT_DIR/.applique.tmp"
mv "$DUNEI_ETAT_DIR/.applique.tmp" "$DUNEI_ETAT_DIR/applique.json"
"""

# Faux service pour --curseur : note le moment montré et l'heure (secondes, horloge monotone de date). Faux hyprctl :
# pointeur à FAUX_POINTEUR (« x,y »), un écran E de 1000 × 1000 à l'échelle 1.
FAUX_APPLIQUER = """#!/bin/sh
echo "$2 $(date +%s.%N)" >> "$FAUX_CURSEUR"
"""
FAUX_HYPRCTL = """#!/bin/sh
case "$2" in
  cursorpos) printf '{"x": %s, "y": %s}' "${FAUX_POINTEUR%,*}" "${FAUX_POINTEUR#*,}" ;;
  monitors) printf '[{"name": "E", "x": 0, "y": 0, "width": 1000, "height": 1000, "scale": 1}]' ;;
esac
"""


def bezier(x: float, courbe: list) -> float:
    """Référence Python de la courbe de la vague : Bézier cubique, abscisse inversée par dichotomie.

    Entrées : x dans [0, 1] ; courbe, [x1, y1, x2, y2]. Sortie : l'ordonnée. Erreurs : aucune. Dépendances : aucune.
    """
    x1, y1, x2, y2 = courbe
    c = lambda a, b, s: 3 * a * s * (1 - s) ** 2 + 3 * b * s * s * (1 - s) + s ** 3
    lo, hi = 0.0, 1.0
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if c(x1, x2, m) < x else (lo, m)
    return c(y1, y2, (lo + hi) / 2)


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class LogiqueTest(EssaiCoque, unittest.TestCase):
    """La logique de vague.js, appelée par l'IPC d'une coque d'essai sans fenêtre."""

    essai = ROOT / "coque" / "Vague" / "essai" / "logique"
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
        """Appelle une fonction de vague.js et rend sa valeur décodée.

        Entrées : fonction, son nom ; args, ses arguments. Sortie : la valeur décodée. Erreurs : échec si la
        fonction lève ; CalledProcessError si l'IPC échoue. Dépendances : qs.
        """
        sortie = subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "essai", "appeler", fonction,
                                 json.dumps({"args": list(args)})], check=True, capture_output=True, text=True,
                                timeout=DELAI).stdout.strip()
        self.assertFalse(sortie.startswith("erreur"), sortie)
        return json.loads(sortie)

    def test_cible(self):
        """La bascule mène au moment opposé ; un moment déjà en place ou une demande inconnue ne mènent à rien."""
        self.assertEqual(self.appeler("cibleDe", "nuit", "bascule"), "jour")
        self.assertEqual(self.appeler("cibleDe", "jour", "bascule"), "nuit")
        self.assertEqual(self.appeler("cibleDe", "jour", "nuit"), "nuit")
        self.assertEqual(self.appeler("cibleDe", "nuit", "nuit"), "")
        self.assertEqual(self.appeler("cibleDe", "jour", "x"), "")

    def test_rayon(self):
        """Le front atteint le coin le plus lointain, crête comprise (deux demi-largeurs au-delà)."""
        self.assertAlmostEqual(self.appeler("rayonFinal", 1778, 17, 1920, 1200, 28), math.hypot(1778, 1183) + 56,
                               places=2)
        self.assertAlmostEqual(self.appeler("rayonFinal", 0, 0, 100, 50, 0), math.hypot(100, 50), places=2)

    def test_adoucir(self):
        """Bornes exactes, valeur médiane égale à la référence, courbe croissante."""
        self.assertEqual(self.appeler("adoucir", 0, COURBE), 0)
        self.assertEqual(self.appeler("adoucir", 1, COURBE), 1)
        self.assertAlmostEqual(self.appeler("adoucir", 0.5, COURBE), bezier(0.5, COURBE), places=4)
        valeurs = [self.appeler("adoucir", i / 20, COURBE) for i in range(21)]
        self.assertEqual(valeurs, sorted(valeurs))

    def test_signal(self):
        """Le signal est atteint quand applique.json porte le moment visé ; un JSON illisible ne l'atteint pas."""
        applique = json.dumps({"empreinte": "x", "theme": {"famille": "dominante", "moment": "nuit"}})
        self.assertTrue(self.appeler("signalAtteint", applique, "nuit"))
        self.assertFalse(self.appeler("signalAtteint", applique, "jour"))
        self.assertFalse(self.appeler("signalAtteint", "{", "nuit"))
        self.assertFalse(self.appeler("signalAtteint", "{}", "nuit"))

    def test_plein_ecran_ecarte(self):
        """Un écran dont le bureau affiché porte une fenêtre en plein écran vrai (2) n'a pas de vague ; une fenêtre
        agrandie (1) ou un plein écran sur un autre bureau ne l'écartent pas."""
        ecrans = [{"nom": "A", "bureau": "1"}, {"nom": "B", "bureau": "2"}, {"nom": "C", "bureau": "3"}]
        fenetres = [{"bureau": "1", "pleinEcran": 2}, {"bureau": "2", "pleinEcran": 1}, {"bureau": "5", "pleinEcran": 2}]
        self.assertEqual(self.appeler("ecransSansPleinEcran", ecrans, fenetres), ["B", "C"])
        self.assertEqual(self.appeler("ecransSansPleinEcran", ecrans, []), ["A", "B", "C"])

    def test_zone_glyphe(self):
        """La zone laissée au pointeur est le carré du glyphe, centré sur l'origine."""
        self.assertEqual(self.appeler("zoneGlyphe", {"x": 100, "y": 15, "cote": 30}),
                         {"x": 85, "y": 0, "largeur": 30, "hauteur": 30})
        self.assertEqual(self.appeler("zoneGlyphe", None), {"x": 0, "y": 0, "largeur": 0, "hauteur": 0})

    def test_delai_passage(self):
        """Le délai inverse la courbe : le front atteint la distance au délai rendu ; bornes à 0 et à la durée."""
        r0, rf = 30, 2000
        for d in (100, 800, 1500):
            ms = self.appeler("delaiPassage", d, r0, rf, COURBE, 1000)
            self.assertAlmostEqual(r0 + bezier(ms / 1000, COURBE) * (rf - r0), d, delta=(rf - r0) * 0.01)
        self.assertEqual(self.appeler("delaiPassage", 10, r0, rf, COURBE, 1000), 0)
        self.assertEqual(self.appeler("delaiPassage", 5000, r0, rf, COURBE, 1000), 1000)
        proche, loin = (self.appeler("delaiPassage", d, r0, rf, COURBE, 1000) for d in (300, 1200))
        self.assertLess(proche, loin)

    def test_delai_curseur(self):
        """Pointeur sur un écran à onde : passage du front, à l'échelle de l'écran ; ailleurs, aussitôt ; fondu : moitié."""
        ecrans = [{"nom": "A", "x": 0, "y": 0, "largeur": 1536, "hauteur": 960, "echelle": 1.25},
                  {"nom": "B", "x": 1536, "y": 0, "largeur": 1920, "hauteur": 1080, "echelle": 1}]
        origines = {"A": {"x": 1500, "y": 15}}
        args = (ecrans, origines, ["A"], 30, 28, COURBE, 1000, False, 100)
        attendu = self.appeler("delaiPassage", math.hypot(1000 * 1.25, 785 * 1.25), 30,
                               self.appeler("rayonFinal", 1875, 18.75, 1920, 1200, 28), COURBE, 1000)
        self.assertEqual(self.appeler("delaiCurseur", {"x": 500, "y": 800}, *args), attendu)
        self.assertGreater(attendu, 0)
        self.assertEqual(self.appeler("delaiCurseur", {"x": 1490, "y": 20}, *args), 0)  # sur le glyphe
        self.assertEqual(self.appeler("delaiCurseur", {"x": 2000, "y": 20}, *args), 0)  # écran B sans onde
        self.assertEqual(self.appeler("delaiCurseur", None, *args), 0)
        self.assertEqual(self.appeler("delaiCurseur", {"x": 500, "y": 800}, *args[:7], True, 100), 50)
        coin = self.appeler("delaiCurseur", {"x": 1700, "y": 500}, ecrans, {}, ["A", "B"], 30, 28, COURBE, 1000,
                            False, 100)  # écran B, origine par défaut au coin haut droit
        self.assertGreater(coin, 0)



@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class EtatTest(EssaiCoque, unittest.TestCase):
    """Les phases d'EtatVague, sans calque : gel, attente du signal, onde, repos ; plafond, appuis, interruption."""

    essai = ROOT / "coque" / "Vague" / "essai" / "etat"
    teintes = (55,)
    groupe = True

    def setUp(self):
        """Pose les jetons, le thème de nuit et le faux dunei-theme, sans lancer la coque (demarrer la lance).

        Entrées : aucune. Sortie : aucune ; self.appels est le journal du faux dunei-theme. Erreurs : OSError.
        Dépendances : EssaiCoque, FAUX_THEME.
        """
        super().setUp()
        self.installer(55)
        self.choisir("dominante", "nuit")
        faux = self.dir.parent / "bin"
        faux.mkdir()
        (faux / "dunei-theme").write_text(FAUX_THEME)
        (faux / "dunei-theme").chmod(stat.S_IRWXU)
        for nom, texte in (("dunei-theme-appliquer", FAUX_APPLIQUER), ("hyprctl", FAUX_HYPRCTL)):
            (faux / nom).write_text(texte)
            (faux / nom).chmod(stat.S_IRWXU)
        self.appels = self.dir.parent / "appels"
        self.curseurs = self.dir.parent / "curseurs"
        self.environnement = {"QT_QPA_PLATFORM": "offscreen", "PATH": f"{faux}:{os.environ['PATH']}",
                              "FAUX_JOURNAL": str(self.appels), "FAUX_CURSEUR": str(self.curseurs),
                              "FAUX_POINTEUR": "0,999"}

    def demarrer(self, **variables) -> None:
        """Lance la coque d'essai avec des variables de plus pour le faux binaire, et attend qu'elle soit prête.
        Entrées : variables, ajoutées à l'environnement. Sortie : aucune. Erreurs : échec si elle n'est pas prête.
        Dépendances : lancer, attendre."""
        self.environnement = {**self.environnement, **variables}
        self.lancer(self.dir)
        self.attendre("essai : prêt")

    def appel(self, fonction: str) -> str:
        """Appelle une fonction de l'IPC « vague ». Entrée : fonction. Sortie : la sortie de qs, sans blancs.
        Erreurs : CalledProcessError si l'IPC échoue. Dépendances : qs."""
        return subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "vague", fonction], check=True,
                              capture_output=True, text=True, timeout=DELAI).stdout.strip()

    def etat(self) -> dict:
        """État courant de la vague. Sortie : {phase, cible, progres, reduit, gels}. Erreurs : voir appel."""
        return json.loads(self.appel("etat"))

    def journal_appels(self) -> list:
        """Moments reçus par le faux dunei-theme, un par ligne. Sortie : la liste. Erreurs : aucune."""
        return self.appels.read_text().splitlines() if self.appels.exists() else []

    def jusqua_phase(self, phase: str, delai: float = DELAI) -> float:
        """Attend une phase et rend le temps écoulé. Entrées : phase ; delai, en secondes. Sortie : secondes.
        Erreurs : échec au délai, avec le journal de la coque. Dépendances : etat, journal."""
        debut = time.monotonic()
        while self.etat()["phase"] != phase:
            if time.monotonic() - debut > delai:
                self.fail(f"phase {phase} jamais atteinte : {self.etat()}\n{self.journal()}")
            time.sleep(0.02)
        return time.monotonic() - debut

    def curseurs_montres(self) -> list:
        """Curseurs montrés par le faux service : [(moment, heure en secondes)]. Erreurs : aucune."""
        if not self.curseurs.exists():
            return []
        return [(m, float(h)) for m, h in (l.split() for l in self.curseurs.read_text().splitlines())]

    def onde_sur_e(self, **variables) -> float:
        """Bascule avec un écran E à onde ; rend l'heure (date +%s.%N) du départ observé de l'onde."""
        self.demarrer(**variables)
        self.appel_avec("essai", "attendre", json.dumps({"ecrans": ["E"]}))
        self.appel("bascule")
        self.appel_avec("essai", "image", "E")
        self.jusqua_phase("onde", 3.0)
        return time.time()

    def appel_avec(self, cible: str, fonction: str, *args: str) -> None:
        """Appelle une fonction IPC d'une autre cible. Erreurs : CalledProcessError si l'IPC échoue."""
        subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", cible, fonction, *args], check=True,
                       capture_output=True, text=True, timeout=DELAI)

    def test_curseur_au_passage_du_front(self):
        """Pointeur au coin opposé à l'origine : le curseur change tard dans l'onde, une seule fois, au moment visé ;
        le témoin nomme ce moment pour le service de thème."""
        depart = self.onde_sur_e()
        self.assertEqual((self.dir / "curseur-vague").read_text().strip(), "jour")  # DUNEI_ETAT_DIR de l'essai
        self.jusqua_phase("repos", 3.0)
        montres = self.curseurs_montres()
        self.assertEqual([m for m, _ in montres], ["jour"])
        self.assertGreater(montres[0][1] - depart, 0.45)

    def test_curseur_pres_du_glyphe_aussitot(self):
        """Pointeur sur l'origine (coin haut droit par défaut) : le curseur change dès le départ de l'onde."""
        depart = self.onde_sur_e(FAUX_POINTEUR="999,0")
        self.jusqua_phase("repos", 3.0)
        montres = self.curseurs_montres()
        self.assertEqual([m for m, _ in montres], ["jour"])
        self.assertLess(montres[0][1] - depart, 0.35)

    def test_terminer_montre_le_curseur(self):
        """Une fin anticipée montre aussitôt le curseur encore en attente."""
        self.onde_sur_e()
        self.appel("terminer")
        time.sleep(0.3)
        self.assertEqual([m for m, _ in self.curseurs_montres()], ["jour"])
        self.assertFalse(self.etat()["curseurEnAttente"])

    def test_terminer_pendant_l_attente_montre_le_curseur(self):
        """Échap pendant l'attente : le témoin est écrit, le service ne montrera rien ; la vague montre le curseur."""
        self.demarrer(FAUX_DELAI="1")
        self.appel("bascule")
        self.assertEqual(self.etat()["phase"], "attente")
        self.appel("terminer")
        time.sleep(0.3)
        self.assertEqual([m for m, _ in self.curseurs_montres()], ["jour"])

    def test_meme_moment(self):
        """En pleine nuit, « nuit » ne fige rien et ne lance pas le service."""
        self.demarrer()
        self.appel("nuit")
        time.sleep(0.3)
        self.assertEqual(self.etat()["phase"], "repos")
        self.assertEqual(self.journal_appels(), [])

    def test_deroule(self):
        """Bascule : attente du signal, onde vers le jour, puis repos ; le service est appelé une fois, vers le jour."""
        self.demarrer()
        self.appel("bascule")
        self.assertEqual(self.etat()["phase"], "attente")
        self.assertEqual(self.etat()["cible"], "jour")
        self.jusqua_phase("onde", 2.0)
        self.jusqua_phase("repos", 2.0)
        self.assertEqual(self.journal_appels(), ["jour"])

    def test_plafond(self):
        """Sans signal de fin, l'onde part au plafond de 2 s, et l'écart est noté au journal."""
        self.demarrer(FAUX_SANS_SIGNAL="1")
        self.appel("bascule")
        attente = self.jusqua_phase("onde", 4.0)
        self.assertGreater(attente, 1.8)
        self.assertLess(attente, 2.5)
        self.assertIn("signal de fin absent", self.journal())

    def test_appui_pendant_attente_ignore(self):
        """Deux appuis rapprochés ne lancent le service qu'une fois."""
        self.demarrer()
        self.appel("bascule")
        time.sleep(0.05)
        self.appel("bascule")
        self.jusqua_phase("repos", 4.0)
        self.assertEqual(self.journal_appels(), ["jour"])

    def test_interruption(self):
        """Un appui pendant l'onde l'interrompt : nouveau gel vers le moment opposé."""
        self.demarrer()
        self.appel("bascule")
        self.jusqua_phase("onde", 2.0)
        gels = self.etat()["gels"]
        self.appel("bascule")
        e = self.etat()
        self.assertEqual((e["phase"], e["cible"], e["gels"]), ("attente", "nuit", gels + 1))
        self.assertEqual(e["progres"], 0)
        self.jusqua_phase("repos", 4.0)
        self.assertEqual(self.journal_appels(), ["jour", "nuit"])

    def test_reduit(self):
        """Sous mouvement réduit, la vague garde ses phases mais l'onde ne dure que le fondu réduit."""
        (self.dir / "mouvement.json").write_text('{"reduit": true}')
        self.demarrer()
        self.appel("bascule")
        self.jusqua_phase("onde", 2.0)
        self.assertTrue(self.etat()["reduit"])
        self.assertLess(self.jusqua_phase("repos", 1.0), 0.4)

    def simuler(self, fonction: str, *args) -> None:
        """Appelle l'IPC « essai » de la coque d'essai. Entrées : fonction, args. Sortie : aucune.
        Erreurs : CalledProcessError si l'IPC échoue. Dépendances : qs."""
        subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "essai", fonction, *args], check=True,
                       capture_output=True, text=True, timeout=DELAI)

    def test_gel_plafonne(self):
        """Un écran attendu qui ne fournit jamais son image ne bloque pas le gel : au plafond du gel, la bascule part
        avec les écrans prêts, l'écart est noté, et la saisie n'est plus retenue pour lui."""
        self.demarrer()
        self.simuler("attendre", '{"ecrans": ["A", "FANTOME"]}')
        self.appel("bascule")
        self.simuler("image", "A")
        self.assertEqual(self.etat()["phase"], "gel")
        attente = self.jusqua_phase("attente", 2.0)
        self.assertLess(attente, 1.0)
        self.assertEqual(self.etat()["attendus"], ["A"])
        self.assertIn("image absente", self.journal())
        self.jusqua_phase("repos", 4.0)
        self.assertEqual(self.journal_appels(), ["jour"])

    def test_liste_figee_a_la_demande(self):
        """La liste des écrans attendus est figée à l'appui : un écran qui apparaît pendant le gel n'est pas attendu."""
        self.demarrer()
        self.simuler("attendre", '{"ecrans": ["A"]}')
        self.appel("bascule")
        self.simuler("attendre", '{"ecrans": ["A", "B"]}')
        self.simuler("image", "A")
        self.assertEqual(self.etat()["phase"], "attente")

    def test_signal_perime(self):
        """Un applique.json déjà au moment visé, resté d'un tour précédent, ne fait pas partir l'onde : seule une
        réécriture après la bascule compte."""
        (self.dir / "applique.json").write_text('{"empreinte": "ancienne", "theme": {"moment": "jour"}}')
        self.demarrer(FAUX_DELAI="0.8")
        self.appel("bascule")
        self.assertGreater(self.jusqua_phase("onde", 3.0), 0.7)

    def test_anneau_pendant_le_chargement(self):
        """Dès la bascule, une crête se forme autour du glyphe et respire, sans rien révéler ; l'onde part de son rayon."""
        self.demarrer(FAUX_DELAI="0.9")
        self.appel("bascule")
        e = self.etat()
        self.assertEqual(e["phase"], "attente")
        time.sleep(0.5)
        e = self.etat()
        self.assertGreater(e["rayonAnneau"], 30)
        self.assertLessEqual(e["rayonAnneau"], 34)
        self.assertGreater(e["amplitudeAnneau"], 0.4)
        self.assertLessEqual(e["amplitudeAnneau"], 1)
        self.jusqua_phase("onde", 3.0)
        self.assertGreater(self.etat()["r0"], 30)

    def test_anneau_absent_en_mouvement_reduit(self):
        """Sous mouvement réduit, aucune crête ne se forme : l'onde part d'un rayon nul, en fondu."""
        (self.dir / "mouvement.json").write_text('{"reduit": true}')
        self.demarrer(FAUX_DELAI="0.5")
        self.appel("bascule")
        time.sleep(0.3)
        self.assertEqual(self.etat()["amplitudeAnneau"], 0)
        self.jusqua_phase("onde", 3.0)
        self.assertEqual(self.etat()["r0"], 0)

    def test_terminer(self):
        """terminer ramène aussitôt au repos, en pleine onde."""
        self.demarrer()
        self.appel("bascule")
        self.jusqua_phase("onde", 2.0)
        self.appel("terminer")
        self.assertEqual(self.etat()["phase"], "repos")



@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class FenetreTest(EssaiCoque, unittest.TestCase):
    """Les calques de la vague se construisent sur l'écran réel, transparents et sans saisie au repos."""

    essai = ROOT / "coque" / "Vague" / "essai" / "fenetre"
    teintes = (55,)

    def setUp(self):
        """Pose les jetons et le shader de la vague, puis lance la coque d'essai.
        Entrées : aucune. Sortie : aucune. Erreurs : échec si elle n'est pas prête. Dépendances : EssaiCoque."""
        super().setUp()
        self.installer(55)
        (self.dir / "vague.frag.qsb").write_bytes((ROOT / "generated" / "vague.frag.qsb").read_bytes())
        self.lancer(self.dir)
        self.attendre("essai : prêt")

    def test_calques_construits(self):
        """Aucun calque indisponible ni erreur QML, et chaque écran sans plein écran est attendu."""
        time.sleep(0.5)
        journal = self.journal()
        self.assertNotIn("indisponible", journal)
        self.assertNotRegex(journal, r"(TypeError|ReferenceError|is not a type|Cannot assign)")
        attendus = json.loads(subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "essai", "attendus"],
                                             check=True, capture_output=True, text=True, timeout=DELAI).stdout)
        self.assertTrue(attendus, journal)


if __name__ == "__main__":
    unittest.main()
