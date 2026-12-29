"""Tests de teintes — toutes les teintes sont permises, dans toutes les combinaisons de réglage (D263 révisée, L4-11)."""

import copy
import random
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from dunei_theme import checks, model
from dunei_theme.teintes import fautes, toutes

RACINE = Path(__file__).resolve().parent.parent
TOKENS = RACINE / "tokens.toml"


class TestTeintes(unittest.TestCase):
    """Liste des teintes, et contrôle des planchers sur les combinaisons d'accent, d'intensité et de gris."""

    @classmethod
    def setUpClass(cls):
        cls.data = model.load(TOKENS)

    def test_toutes_72(self):
        self.assertEqual(toutes(self.data), list(range(0, 360, 5)))

    def test_aucune_faute(self):
        self.assertEqual(fautes(self.data), [])

    def test_faute_signalee(self):
        data = copy.deepcopy(self.data)
        data["meta"]["planchers"]["knob-accent"] = 73
        lignes = fautes(data)
        self.assertTrue(lignes)
        self.assertTrue(all("knob-accent" in x for x in lignes), lignes[:3])

    def test_faute_de_couleurs_melees(self):
        """Une faute que seul un gris différent de l'accent provoque est vue : le contrôle ne se limite pas à la diagonale."""
        data = copy.deepcopy(self.data)
        f, m = model.defaut(data)
        td = model.theme_data(data, f, m)
        diagonale = min(int(checks.mesures(model.resolve(td, t, i))["accent-standalone"] * 10) / 10
                        for t in toutes(data) for i in data["intensites"])
        data["meta"]["planchers"]["accent-standalone"] = diagonale
        self.assertTrue(any("accent-standalone" in x for x in fautes(data)))

    def test_accord_avec_mesures(self):
        """Des combinaisons tirées au hasard, à graine fixe, tiennent les planchers par le contrôle de référence."""
        hasard = random.Random(4)
        for f, m in model.themes(self.data):
            td = model.theme_data(self.data, f, m)
            for _ in range(60):
                r = hasard.choice(toutes(self.data)), hasard.choice(list(self.data["intensites"])), hasard.choice(toutes(self.data))
                with self.subTest(theme=(f, m), reglage=r):
                    self.assertEqual(checks.planchers(model.resolve(td, *r)), [])

    def test_cli(self):
        for plancher, code in ((None, 0), ('"knob-accent" = 90', 1)):
            src = TOKENS.read_text()
            if plancher:
                src = "\n".join(plancher if x.startswith('"knob-accent"') else x for x in src.split("\n"))
            with tempfile.TemporaryDirectory() as d:
                p = Path(d) / "tokens.toml"
                p.write_text(src)
                r = subprocess.run([sys.executable, "-m", "dunei_theme.teintes", str(p)], cwd=RACINE, capture_output=True, text=True)
            self.assertEqual(r.returncode, code, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
