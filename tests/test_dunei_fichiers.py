"""Recherche de fichiers — dunei-fichiers exécuté sur un dossier personnel factice (L2-71)."""

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "config" / "bin" / "dunei-fichiers"


class DuneiFichiersTest(unittest.TestCase):
    """Ordre, exclusions et noms difficiles."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.racine = Path(self.tmp.name)

    def poser(self, chemin: str, date: int = 1000) -> None:
        """Crée un fichier daté. Entrées : chemin relatif ; date, en secondes. Sortie, erreurs : aucune."""
        cible = self.racine / chemin
        cible.parent.mkdir(parents=True, exist_ok=True)
        cible.touch()
        os.utime(cible, (date, date))

    def lister(self) -> list[str]:
        """Lance le script et vérifie que ses deux blocs se répondent. Entrées : aucune. Sortie : les lignes
        « type/chemin ». Erreurs : échec si un nom ou un rang ne correspond pas à son chemin."""
        noms, _, chemins = subprocess.run([SCRIPT, self.racine], check=True, capture_output=True,
                                          text=True).stdout.partition("\n\n")
        lignes = chemins.splitlines()
        self.assertEqual(noms.splitlines(), [f"{l.rsplit('/', 1)[1]}/{i}" for i, l in enumerate(lignes)])
        return lignes

    def test_ordre_et_types(self):
        self.poser("vieux.txt", 1000)
        self.poser("neuf.txt", 3000)
        self.poser("Maison/facture.pdf", 2000)
        os.utime(self.racine / "Maison", (500, 500))
        self.assertEqual(self.lister(), ["f/neuf.txt", "f/Maison/facture.pdf", "f/vieux.txt", "d/Maison"])

    def test_exclusions(self):
        for chemin in (".cache/a", "projet/node_modules/b", "projet/__pycache__/c", "projet/venv/d", "azahar/PKGBUILD",
                       "azahar/src/e.txt", "azahar-notes/f.txt"):
            self.poser(chemin)
        self.assertEqual(sorted(self.lister()), ["d/azahar-notes", "d/projet", "f/azahar-notes/f.txt"])

    def test_noms_difficiles(self):
        noms = ["été à la mer.jpg", "-tiret.txt", "a<b>&'c\".txt", "tab\tulation"]
        for nom in noms + ["saut\nde ligne"]:
            self.poser(nom)
        self.assertEqual(sorted(self.lister()), sorted("f/" + n for n in noms))

    def test_lien_non_suivi(self):
        self.poser("vrai/x.txt")
        (self.racine / "lien").symlink_to(self.racine / "vrai")
        self.assertEqual(sorted(self.lister()), ["d/vrai", "f/vrai/x.txt", "l/lien"])

    def test_dossiers_vides_ou_absents(self):
        self.assertEqual(subprocess.run([SCRIPT, self.racine], capture_output=True, text=True).stdout.strip(), "")
        self.assertEqual(subprocess.run([SCRIPT, self.racine / "absent"], capture_output=True).returncode, 1)

    def test_dossier_illisible(self):
        self.poser("ferme/x")
        self.poser("ouvert.txt")
        (self.racine / "ferme").chmod(0)
        self.addCleanup((self.racine / "ferme").chmod, 0o700)
        self.assertIn("f/ouvert.txt", self.lister())


if __name__ == "__main__":
    unittest.main()
