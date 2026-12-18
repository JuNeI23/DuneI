"""Tests de la transition jour/nuit en vague (L2-86) : logique pure, état et calque de la coque.

Rôle : éprouve cibleDe, rayonFinal, adoucir et signalAtteint dans un vrai Quickshell, par l'IPC de la coque d'essai
coque/Vague/essai/logique.
Entrées : aucune. Sorties : résultats unittest. Erreurs : échecs de test.
Dépendances : qs (Quickshell ≥ 0.3), tests.test_coque_theme (EssaiCoque).
"""
import json
import math
import os
import subprocess
import unittest

from tests.test_coque_theme import DELAI, QS, ROOT, EssaiCoque

COURBE = [0.54, 0, 0.34, 0.99]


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


if __name__ == "__main__":
    unittest.main()
