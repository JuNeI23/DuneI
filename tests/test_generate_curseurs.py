"""Tests de generate_curseurs.py : état de travail hyprcursor des thèmes de curseurs de DuneI (L2-43)."""

import re
import tempfile
import tomllib
import unittest
from pathlib import Path

from generate_curseurs import ENTETE, composer, formes, generer, lire_meta, recolorer, retirer_roue

ROOT = Path(__file__).resolve().parent.parent
TABLE = tomllib.loads((ROOT / "curseurs/curseurs.toml").read_text(encoding="utf-8"))


class GenererTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = Path(tempfile.mkdtemp())
        cls.ecrits = generer(ROOT, cls.out)
        cls.jour = cls.out / "curseurs/DuneI-Curseurs-Jour"
        cls.nuit = cls.out / "curseurs/DuneI-Curseurs-Nuit"

    def test_deux_themes_et_leur_manifeste(self):
        for d, nom in ((self.jour, "DuneI-Curseurs-Jour"), (self.nuit, "DuneI-Curseurs-Nuit")):
            manifeste = (d / "manifest.hl").read_text(encoding="utf-8")
            self.assertIn(f"name = {nom}\n", manifeste)
            self.assertIn("cursors_directory = hyprcursors\n", manifeste)
            self.assertTrue(manifeste.startswith(ENTETE))
            self.assertIn(f"Name={nom}\n", (d / "index.theme").read_text(encoding="utf-8"))

    def test_toutes_les_formes_de_bibata(self):
        attendues = {c["x11_name"] for c in formes(ROOT).values()}
        self.assertEqual({p.name for p in (self.jour / "hyprcursors").iterdir()}, attendues)
        self.assertIn("left_ptr", attendues)

    def test_point_chaud_normalise_et_alias(self):
        meta = lire_meta(self.jour / "hyprcursors/left_ptr/meta.hl")
        self.assertAlmostEqual(meta["hotspot_x"], 55 / 256, places=4)
        self.assertAlmostEqual(meta["hotspot_y"], 17 / 256, places=4)
        self.assertEqual(meta["alias"], ["arrow", "default", "top_left_arrow"])
        self.assertEqual(meta["images"], [("left_ptr.svg", 0)])

    def test_point_chaud_par_defaut_au_centre(self):
        meta = lire_meta(self.jour / "hyprcursors/wait/meta.hl")
        self.assertEqual((meta["hotspot_x"], meta["hotspot_y"]), (0.5, 0.5))

    def test_couleurs_par_moment(self):
        jour = (self.jour / "hyprcursors/left_ptr/left_ptr.svg").read_text()
        nuit = (self.nuit / "hyprcursors/left_ptr/left_ptr.svg").read_text()
        self.assertIn('fill="#000000" stroke="#FFFFFF"', jour)
        self.assertIn('fill="#FFFFFF" stroke="#000000"', nuit)
        for svg in (jour, nuit):
            self.assertNotRegex(svg, r"(?i)#(00FF00|0000FF|FF0000)")

    def test_attente_animee_de_quarante_images(self):
        for forme in ("wait", "left_ptr_watch"):
            meta = lire_meta(self.nuit / f"hyprcursors/{forme}/meta.hl")
            self.assertEqual(len(meta["images"]), TABLE["attente"]["images"])
            self.assertEqual({d for _, d in meta["images"]}, {TABLE["attente"]["delai"]})
            for f, _ in meta["images"]:
                self.assertTrue((self.nuit / "hyprcursors" / forme / f).is_file())

    def test_attente_composee_dans_l_anneau(self):
        svg = (self.jour / "hyprcursors/left_ptr_watch/left_ptr_watch-01.svg").read_text()
        self.assertIn('<circle cx="118" cy="162" r="70.5" fill="#000000" stroke="#FFFFFF"', svg)
        self.assertIn("translate(118 162)", svg)
        self.assertNotIn("#F05024", svg)  # secteurs de la roue de Bibata retirés
        self.assertIn("linearGradient", svg)  # roue de macOS
        ids = re.findall(r'id="([^"]+)"', svg)
        self.assertEqual(len(ids), len(set(ids)))
        for ref in re.findall(r"url\(#([^)]+)\)", svg):
            self.assertIn(ref, ids)

    def test_generation_reproductible(self):
        autre = Path(tempfile.mkdtemp())
        generer(ROOT, autre)
        for f in self.ecrits:
            self.assertEqual((self.out / f).read_bytes(), (autre / f).read_bytes(), f)

    def test_ancienne_forme_retiree(self):
        out = Path(tempfile.mkdtemp())
        perime = out / "curseurs/DuneI-Curseurs-Jour/hyprcursors/perime"
        perime.mkdir(parents=True)
        generer(ROOT, out)
        self.assertFalse(perime.exists())


class FonctionsTest(unittest.TestCase):
    def test_recolorer_sans_casse(self):
        self.assertEqual(recolorer('fill="#00ff00"', [{"match": "#00FF00", "replace": "#000000"}]), 'fill="#000000"')

    def test_retirer_roue_garde_les_codes(self):
        svg = '<svg><path d="a" fill="#FF0000"/><path d="b" fill="#F05024" fill-opacity="0.8"/></svg>'
        self.assertEqual(retirer_roue(svg), '<svg><path d="a" fill="#FF0000"/></svg>')

    def test_composer_prefixe_les_identifiants(self):
        base = '<svg width="256"><g filter="url(#f)"><path fill="#FF0000"/></g><defs><filter id="f"/></defs></svg>'
        roue = '<svg width="256"><path fill="url(#p)"/><defs><linearGradient id="p"/></defs></svg>'
        svg = composer(base, roue, (128, 128, 90), (127.6, 127.7), 111.3, "w01_")
        self.assertIn('id="w01_p"', svg)
        self.assertIn("url(#w01_p)", svg)
        self.assertIn('id="f"', svg)
        self.assertLess(svg.index("translate(128 128)"), svg.index("<defs>"))


if __name__ == "__main__":
    unittest.main()
