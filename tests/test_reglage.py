"""Tests de reglage — les trois valeurs réglées par fond d'écran, et leur effet sur le modèle (L4-11)."""

import unittest
from pathlib import Path

from dunei_theme import model
from dunei_theme.reglage import Reglage, depuis

TOKENS = Path(__file__).resolve().parent.parent / "tokens.toml"
ACCENTS = ("accent", "accent_standalone", "accent_discret", "on_accent", "categorical")


class TestReglage(unittest.TestCase):
    """Effet de l'intensité et de la teinte des gris sur model.resolve, lecture et écriture d'un réglage."""

    @classmethod
    def setUpClass(cls):
        cls.data = model.load(TOKENS)

    def test_defaut_inchange(self):
        self.assertEqual(model.resolve(self.data, 55), model.resolve(self.data, 55, "vive", 55))
        self.assertEqual(model.resolve(self.data), model.resolve(self.data, self.data["theme"]["hue"]))

    def test_gris_separes(self):
        m, gris, accent = model.resolve(self.data, 20, gris=250), model.resolve(self.data, 250), model.resolve(self.data, 20)
        for k in ("ramp", "roles", "elevation", "knob"):
            self.assertEqual(m[k], gris[k], k)
        for k in ACCENTS:
            self.assertEqual(m[k], accent[k], k)

    def test_intensite_accent_seul(self):
        vive, sourde = model.resolve(self.data, 200), model.resolve(self.data, 200, "sourde")
        self.assertEqual({k for k in vive if vive[k] != sourde[k]}, {"accent", "accent_standalone", "accent_discret", "reglage"})
        self.assertAlmostEqual(sourde["accent"].c, self.data["theme"]["accent_chroma"] * 0.45, 3)

    def test_intensite_inconnue(self):
        with self.assertRaises(KeyError):
            model.resolve(self.data, 55, "forte")

    def test_depuis(self):
        self.assertEqual(depuis({}, self.data), Reglage(55, "vive", None))
        self.assertEqual(depuis({"teinte": 20, "intensite": "douce", "gris": 250}, self.data), Reglage(20, "douce", 250))
        self.assertEqual(depuis({"famille": "dominante", "gris": 0}, self.data), Reglage(55, "vive", 0))

    def test_depuis_refuse(self):
        for brut in ({"teinte": 37}, {"teinte": 360}, {"teinte": -5}, {"teinte": True}, {"teinte": "20"}, {"gris": 37}, {"gris": True},
                     {"intensite": "forte"}, {"intensite": ["vive"]}, {"teinte": None}):
            with self.subTest(brut=brut), self.assertRaises(ValueError):
                depuis(brut, self.data)

    def test_dict(self):
        self.assertEqual(Reglage(20).dict(), {"teinte": 20})
        self.assertEqual(Reglage(20, "sourde", 0).dict(), {"teinte": 20, "intensite": "sourde", "gris": 0})


if __name__ == "__main__":
    unittest.main()
