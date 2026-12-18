"""Générateur — cibles produites, et refus sans écriture quand la source est invalide."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run(src: Path, out: Path) -> subprocess.CompletedProcess:
    """Lance generate_motion.py sur une source et un dossier de sortie."""
    return subprocess.run([sys.executable, str(ROOT / "generate_motion.py"), "--src", str(src), "--out", str(out)],
                          capture_output=True, text=True, cwd=ROOT)


class GenerateTest(unittest.TestCase):
    """Comportement de la ligne de commande."""

    def test_writes_both_targets(self):
        with tempfile.TemporaryDirectory() as tmp:
            res = run(ROOT / "motion.toml", Path(tmp))
            self.assertEqual(res.returncode, 0, res.stderr)
            data = json.loads((Path(tmp) / "motion.json").read_text(encoding="utf-8"))
            self.assertEqual(data["transitions"]["navigate"]["in"]["settle_ms"], 353)
            self.assertEqual((data["delays"], data["periods"]), ({"tooltip": 500, "scan": 6000, "copied": 1500, "stable": 5000, "dismiss": 1500, "liste": 30, "alerte": 4000, "selecteur": 150, "garde": 1000, "gardeFrappe": 400, "autorise": 800, "verrouAttente": 1500, "verrouRelais": 50, "verrouRelaisMax": 250, "verrouChampRepos": 8000, "verrouMessage": 3000, "verrouPam": 10000, "verrouReprise": 3000, "verrouSecousse": 420, "verrouRefus": 900, "verrouRetrait": 200, "empreinteRelance": 1000, "empreinteBlocage": 60000, "defilement": 800, "encart": 250}, {"spinner": 1200}))
            # La pose de repos et la courbe de l'indicateur d'activité viennent du mouvement, non du QML.
            self.assertEqual(data["spinner"], {"rest_scale": 0.6, "rest_opacity": 0.35, "easing": "InOutSine"})
            self.assertEqual(data["vague"], {"transition": "spectacle", "duree_ms": 1000, "courbe": [0.54, 0, 0.34, 0.99],
                                             "marge_ms": 1100, "plafond_ms": 2000, "gel_ms": 500, "anneau_px": 34, "formation_ms": 180, "respiration_ms": 1100, "crete_px": 28, "deplacement_px": 14,
                                             "adoucissement_px": 18, "frange": 0.4})
            # Les trois valeurs du mouvement des popovers sont émises telles quelles.
            self.assertEqual(data["popover"], {"icon_travel_px": 3, "rest_threshold_px": 0.5, "passage_content_at": 0.65})
            # Le pas, la durée et la courbe de la molette lissée sont émis tels quels.
            self.assertEqual(data["wheel"], {"step": 110, "duration": 260, "easing": "OutCubic"})
            # La surface de couche 3 est plus ferme que l'ancien réglage (400, 44).
            self.assertEqual(data["transitions"]["overlay"]["in"]["stiffness"], 600)
            # L'indicateur d'activité s'anime en continu sur le fil de rendu : plus aucune cadence par pas.
            self.assertNotIn("cadences", data)
            lua = (Path(tmp) / "motion.lua").read_text(encoding="utf-8")
            self.assertIn('["dunei-state-out"] = { type = "spring", mass = 1, stiffness = 4489.8, dampening = 142.86 },', lua)
            self.assertIn('{ leaf = "borderangle", enabled = false },', lua)

    def test_errors_write_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, out = Path(tmp) / "motion.toml", Path(tmp) / "out"
            src.write_text((ROOT / "motion.toml").read_text(encoding="utf-8").replace('version = "0.1.0"', 'version = "9"'),
                           encoding="utf-8")
            out.mkdir()
            (out / "motion.lua").write_text("ancien", encoding="utf-8")
            res = run(src, out)
            self.assertEqual(res.returncode, 1)
            self.assertIn("version 9 inconnue", res.stderr)
            self.assertEqual([p.name for p in out.iterdir()], ["motion.lua"])
            self.assertEqual((out / "motion.lua").read_text(encoding="utf-8"), "ancien")

    def test_unreadable_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "motion.toml"
            src.write_text("version = \n", encoding="utf-8")
            res = run(src, Path(tmp) / "out")
            self.assertEqual(res.returncode, 1)
            self.assertIn("source illisible", res.stderr)
            self.assertNotIn("Traceback", res.stderr)
            self.assertFalse((Path(tmp) / "out").exists())

    def test_wrong_encoding(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "motion.toml"
            src.write_bytes((ROOT / "motion.toml").read_text(encoding="utf-8").encode("latin-1", errors="replace"))
            res = run(src, Path(tmp) / "out")
            self.assertEqual(res.returncode, 1)
            self.assertIn("source illisible", res.stderr)
            self.assertNotIn("Traceback", res.stderr)

    def test_wrong_type_reports_without_traceback(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "motion.toml"
            src.write_text((ROOT / "motion.toml").read_text(encoding="utf-8").replace("stiffness  = 1100", 'stiffness  = "1100"'),
                           encoding="utf-8")
            res = run(src, Path(tmp) / "out")
            self.assertEqual(res.returncode, 1)
            self.assertIn("stiffness", res.stderr)
            self.assertNotIn("Traceback", res.stderr)


if __name__ == "__main__":
    unittest.main()
