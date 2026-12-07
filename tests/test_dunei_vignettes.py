"""Miniatures de la galerie — dunei-vignettes exécuté sur un dossier et un cache temporaires (L2-63)."""

import os
import subprocess
import tempfile
import unittest
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "config" / "bin" / "dunei-vignettes"
TAILLE = (320, 180)


def charger_script():
    """Charge le script comme module, pour en appeler la fonction cle.

    Entrées : aucune. Sortie : le module. Erreurs : FileNotFoundError si le script manque.
    Dépendances : importlib.
    """
    chargeur = SourceFileLoader("dunei_vignettes", str(SCRIPT))
    module = module_from_spec(spec_from_loader("dunei_vignettes", chargeur))
    chargeur.exec_module(module)
    return module


class DuneiVignettesTest(unittest.TestCase):
    """Fabrication, recadrage, redressement, transparence, reprise, purge et refus des entrées invalides."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.images = Path(self.tmp.name) / "images"
        self.images.mkdir()
        self.cache = Path(self.tmp.name) / "cache" / "dunei" / "vignettes"

    def lancer(self, *args: str) -> subprocess.CompletedProcess:
        """Lance le script. Entrées : les arguments, par défaut le dossier, le cache et 320 × 180.

        Sortie : le processus terminé (code, sorties). Erreurs : aucune (le code est vérifié par le test).
        Dépendances : subprocess, SCRIPT.
        """
        args = args or (str(self.images), str(self.cache), *map(str, TAILLE))
        return subprocess.run([str(SCRIPT), *args], capture_output=True, text=True, timeout=60)

    def miniature(self, nom: str) -> Path:
        """Chemin attendu de la miniature d'une image du dossier, d'après la clé du script.

        Entrée : nom de fichier de l'image. Sortie : chemin dans le cache. Erreurs : OSError si l'image manque.
        Dépendances : charger_script.
        """
        info = (self.images / nom).stat()
        return self.cache / charger_script().cle(nom, info.st_mtime, info.st_size, *TAILLE)

    def test_fabrique(self):
        Image.new("RGB", (1600, 900), "red").save(self.images / "large.jpg")
        Image.new("RGB", (900, 1600), "blue").save(self.images / "haute.png")
        Image.new("RGB", (1600, 900), "green").save(self.images / "MAJ.JPG", "JPEG")
        (self.images / "notes.txt").write_text("rien", encoding="utf-8")
        r = self.lancer()
        self.assertEqual(r.returncode, 0, r.stderr)
        attendus = {self.miniature(n) for n in ("large.jpg", "haute.png", "MAJ.JPG")}
        self.assertEqual(set(self.cache.iterdir()), attendus)
        for chemin in attendus:
            with Image.open(chemin) as im:
                self.assertEqual((im.format, im.size), ("WEBP", TAILLE))

    def test_recadrage_centre(self):
        im = Image.new("RGB", (2000, 900), (255, 0, 0))
        im.paste((0, 255, 0), (0, 0, 200, 900))
        im.paste((0, 255, 0), (1800, 0, 2000, 900))
        im.save(self.images / "bandes.png")
        self.assertEqual(self.lancer().returncode, 0)
        with Image.open(self.miniature("bandes.png")) as v:
            v = v.convert("RGB")
            for x in (0, TAILLE[0] - 1):
                for y in range(0, TAILLE[1], 30):
                    self.assertLess(v.getpixel((x, y))[1], 40, (x, y))

    def test_exif(self):
        # Image enregistrée en portrait, haut rouge et bas bleu, que l'orientation 6 fait pivoter de 90° à droite :
        # une fois redressée, elle est en paysage, le rouge à droite et le bleu à gauche.
        im = Image.new("RGB", (900, 1600), (255, 0, 0))
        im.paste((0, 0, 255), (0, 800, 900, 1600))
        exif = Image.Exif()
        exif[0x0112] = 6
        im.save(self.images / "tourne.jpg", exif=exif)
        self.assertEqual(self.lancer().returncode, 0)
        with Image.open(self.miniature("tourne.jpg")) as v:
            v = v.convert("RGB")
            gauche, droite = v.getpixel((20, 90)), v.getpixel((300, 90))
        self.assertGreater(gauche[2], 200)
        self.assertGreater(droite[0], 200)

    def test_transparence(self):
        Image.new("RGBA", (1600, 900), (0, 0, 0, 0)).save(self.images / "vide.png")
        self.assertEqual(self.lancer().returncode, 0)
        with Image.open(self.miniature("vide.png")) as v:
            self.assertEqual(v.mode, "RGBA")
            self.assertEqual(v.getpixel((160, 90))[3], 0)

    def test_deja_faite(self):
        Image.new("RGB", (1600, 900), "red").save(self.images / "a.jpg")
        self.assertEqual(self.lancer().returncode, 0)
        avant = self.miniature("a.jpg").stat().st_mtime_ns
        self.assertEqual(self.lancer().returncode, 0)
        self.assertEqual(self.miniature("a.jpg").stat().st_mtime_ns, avant)

    def test_purge(self):
        Image.new("RGB", (1600, 900), "red").save(self.images / "a.jpg")
        self.cache.mkdir(parents=True)
        (self.cache / "orphelin.webp").write_bytes(b"x")
        (self.cache / "travail.part").write_bytes(b"x")
        self.assertEqual(self.lancer().returncode, 0)
        self.assertFalse((self.cache / "orphelin.webp").exists())
        self.assertTrue((self.cache / "travail.part").exists())
        self.assertTrue(self.miniature("a.jpg").exists())

    def test_dossier_absent(self):
        self.cache.mkdir(parents=True)
        (self.cache / "garde.webp").write_bytes(b"x")
        r = self.lancer(str(self.images / "absent"), str(self.cache), *map(str, TAILLE))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue((self.cache / "garde.webp").exists())

    def test_dossier_vide(self):
        # Un disque démonté laisse son point de montage, vide mais lisible : le cache doit survivre.
        self.cache.mkdir(parents=True)
        (self.cache / "garde.webp").write_bytes(b"x")
        r = self.lancer()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue((self.cache / "garde.webp").exists())

    def test_nom_non_utf8(self):
        # Un nom venu d'une vieille archive (octet Latin-1) ne s'encode pas en UTF-8 : l'image est sautée, les autres
        # sont traitées et la purge a lieu.
        Image.new("RGB", (1600, 900), "red").save(self.images / "a.jpg")
        Image.new("RGB", (1600, 900), "blue").save(os.fsdecode(os.fsencode(self.images) + b"/caf\xe9.jpg"), "JPEG")
        self.cache.mkdir(parents=True)
        (self.cache / "orphelin.webp").write_bytes(b"x")
        r = self.lancer()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(list(self.cache.iterdir()), [self.miniature("a.jpg")])

    def test_illisible(self):
        Image.new("RGB", (1600, 900), "red").save(self.images / "a.jpg")
        (self.images / "casse.jpg").write_bytes(b"pas une image")
        r = self.lancer()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(list(self.cache.iterdir()), [self.miniature("a.jpg")])
        self.assertIn("dunei-vignettes : casse.jpg illisible", r.stderr)

    def test_arguments(self):
        for args in ((str(self.images), str(self.cache), "320"),
                     (str(self.images), str(self.cache), "0", "180"),
                     (str(self.images), str(self.cache), "abc", "180")):
            self.assertEqual(self.lancer(*args).returncode, 2, args)

    def test_cache_inscriptible(self):
        Image.new("RGB", (1600, 900), "red").save(self.images / "a.jpg")
        fichier = Path(self.tmp.name) / "fichier"
        fichier.write_text("", encoding="utf-8")
        self.assertEqual(self.lancer(str(self.images), str(fichier), *map(str, TAILLE)).returncode, 1)


if __name__ == "__main__":
    unittest.main()
