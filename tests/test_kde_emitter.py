"""Cible kdeglobals — couleurs, police en points, style et icônes lus par le thème de plateforme KDE."""

import unittest
from pathlib import Path

from dunei_theme.emitters.kde import emit, taille_points
from dunei_theme.model import load, resolve

ROOT = Path(__file__).resolve().parent.parent


class KdeEmitterTest(unittest.TestCase):
    """Vérifie que kdeglobals parle à Qt dans ses unités et sans promesse fausse."""

    def setUp(self):
        self.data = load(ROOT / "tokens.toml")
        self.text = emit(resolve(self.data, 55.0))
        self.lignes = self.text.splitlines()

    def test_police_en_points(self):
        t = self.data["type"]
        self.assertEqual(9.75, float(taille_points(t["base_size"])))
        self.assertIn(f"font={t['interface']},9.75,-1,5,{t['weight_regular']},0,0,0,0,0,0,0,0,0,0,1", self.lignes)
        self.assertIn(f"fixed={t['mono']},9.75,-1,5,{t['weight_regular']},0,0,0,0,0,0,0,0,0,0,1", self.lignes)

    def test_polices_des_menus_et_barres(self):
        t = self.data["type"]
        for cle in ("menuFont", "toolBarFont"):
            self.assertIn(f"{cle}={t['interface']},9.75,-1,5,{t['weight_regular']},0,0,0,0,0,0,0,0,0,0,1", self.lignes)
        petite = taille_points(t["scale"][0])
        self.assertIn(f"smallestReadableFont={t['interface']},{petite},-1,5,{t['weight_regular']},0,0,0,0,0,0,0,0,0,0,1",
                      self.lignes)

    def test_terminal(self):
        """Dolphin ouvre kitty, et non Konsole, absent (L3-12)."""
        self.assertIn("TerminalApplication=kitty", self.lignes)
        self.assertIn("TerminalService=kitty.desktop", self.lignes)

    def test_taille_points(self):
        self.assertEqual("9.75", taille_points(13))
        self.assertEqual("12", taille_points(16))

    def test_entete_sans_promesses(self):
        self.assertNotIn("color-schemes", self.text)
        self.assertNotIn("kde-gtk-config", self.text)

    def test_style_et_icones(self):
        self.assertIn("widgetStyle=Breeze", self.lignes)
        self.assertIn(f"Theme={self.data['icons']['kde_theme']}", self.lignes)
        self.assertEqual("DuneI-KDE", self.data["icons"]["kde_theme"])


if __name__ == "__main__":
    unittest.main()
