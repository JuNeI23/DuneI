"""Bibliothèque luminosite.js — courbe perceptive, grille de pas et états du clavier (L2-29), éprouvés dans un vrai
Quickshell sans fenêtre. Ignoré sans session Wayland ou sans Quickshell, comme les autres tests de coque.
"""
import json
import os
import subprocess
import unittest

from tests.test_coque_theme import DELAI, QS, ROOT, EssaiCoque

ESSAI = ROOT / "coque" / "Luminosite" / "essai"


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class LuminositeJsTest(EssaiCoque, unittest.TestCase):
    """Appelle chaque fonction de luminosite.js par l'IPC de la coque d'essai de la luminosité."""

    essai = ESSAI
    teintes = (55,)

    def setUp(self):
        super().setUp()
        self.lancer(self.dir)
        self.attendre("luminosite : prêt")

    def appeler(self, fonction: str, *args):
        """Appelle une fonction de luminosite.js et rend sa valeur décodée du JSON.

        Entrées : fonction — nom exporté par luminosite.js ; args — ses arguments, transmis en JSON dans
        {"args": [...]}. Sortie : la valeur décodée, ou la chaîne « erreur : <message> » si la fonction lève.
        Erreurs : CalledProcessError si l'appel IPC échoue. Dépendances : qs, lancer. La cible IPC est « essai »,
        car la cible « luminosite » appartient au singleton de production.
        """
        sortie = subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "essai", "appeler", fonction,
                                 json.dumps({"args": list(args)})], check=True, capture_output=True, text=True,
                                timeout=DELAI).stdout.strip()
        return sortie if sortie.startswith("erreur") else json.loads(sortie)

    def test_courbe(self):
        for p, brut in ((0, 2), (5, 92), (50, 14264), (55, 17592), (100, 65535)):
            self.assertEqual(self.appeler("versBrut", p, 65535, 2), brut)
        self.assertEqual(round(self.appeler("versPercu", 7146, 65535, 2), 2), 36.52)
        self.assertEqual(self.appeler("versPercu", 1, 65535, 2), 0)
        self.assertEqual(self.appeler("versPercu", 70000, 65535, 2), 100)

    def test_pas(self):
        pas = lambda p, s: self.appeler("pasSuivant", p, s)
        self.assertEqual(pas(36.52, 1), {"p": 40, "butee": ""})
        self.assertEqual(pas(36.52, -1), {"p": 35, "butee": ""})
        self.assertEqual(pas(40, 1), {"p": 45, "butee": ""})
        self.assertEqual(pas(100, 1), {"p": 100, "butee": "haut"})
        self.assertEqual(pas(0, -1), {"p": 0, "butee": "bas"})
        self.assertEqual(pas(97, 1), {"p": 100, "butee": ""})
        self.assertEqual(pas(2, -1), {"p": 0, "butee": ""})

    def test_etats_clavier(self):
        for maxi, etats in ((0, []), (1, [0, 1]), (2, [0, 1, 2]), (3, [0, 1, 2, 3]), (255, [0, 128, 255])):
            self.assertEqual(self.appeler("etatsClavier", maxi), etats)
