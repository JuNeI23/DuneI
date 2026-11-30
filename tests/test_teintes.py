"""Tests de teintes — liste des teintes permises et recalage."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from dunei_theme import model
from dunei_theme.teintes import echecs, recaler, valides

RACINE = Path(__file__).resolve().parent.parent
TOKENS = RACINE / "tokens.toml"


class TestTeintes(unittest.TestCase):
    """Teintes permises par les planchers de contraste, et recalage sur la plus proche."""

    @classmethod
    def setUpClass(cls):
        cls.data = model.load(TOKENS)
        cls.permises = valides(cls.data)

    def test_defaut_et_repli_permis(self):
        for t in (55, 255):
            self.assertIn(t, self.permises, echecs(self.data, t))

    def test_interdites_connues(self):
        for t in (10, 75, 80, 150, 290, 350):
            self.assertNotIn(t, self.permises)

    def test_recaler_plus_proche(self):
        self.assertEqual(recaler(77, [55, 70, 85]), 70)

    def test_recaler_egalite_plus_basse(self):
        self.assertEqual(recaler(77.5, [70, 85]), 70)

    def test_recaler_cercle(self):
        self.assertEqual(recaler(358, [5, 340]), 5)

    def test_recaler_vide(self):
        with self.assertRaises(ValueError):
            recaler(10, [])

    def test_cli_echoue_si_defaut_interdit(self):
        src = TOKENS.read_text().replace("hue = 55 ", "hue = 10 ", 1)
        self.assertIn("hue = 10 ", src)
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "tokens.toml"
            p.write_text(src)
            r = subprocess.run([sys.executable, "-m", "dunei_theme.teintes", str(p)], cwd=RACINE,
                               capture_output=True, text=True)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)

    def test_cli_reussit_sur_tokens(self):
        r = subprocess.run([sys.executable, "-m", "dunei_theme.teintes", str(TOKENS)], cwd=RACINE,
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
