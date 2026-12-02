"""Tests de l'historique du presse-papiers (L2-31) : logique pure de la coque.

Rôle : éprouve age, libelle et curseurApresOubli dans un vrai Quickshell, par l'IPC de la coque d'essai
coque/PressePapiers/essai/logique.
Entrées : aucune. Sorties : résultats unittest. Erreurs : échecs de test.
Dépendances : qs (Quickshell ≥ 0.3), tests.test_coque_theme (EssaiCoque).
"""
import json
import os
import subprocess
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
