"""Extraction d'une archive — dunei-extraire sur de vraies archives, avec de faux notify-send, pinentry et xdg-open (L4-32)."""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "config" / "bin" / "dunei-extraire"
FAUX = {
    "notify-send": 'printf "%s|" "$@" >> "$ESSAI/avis"; echo >> "$ESSAI/avis"\n'
                   'case "$*" in *--wait*) cat "$ESSAI/action" 2>/dev/null;; *-p*) echo 7;; esac',
    "xdg-open": 'echo "$1" >> "$ESSAI/ouverts"',
    # Rend un mot de passe par appel, pris en tête du fichier « secrets » ; sans secret, la demande est abandonnée.
    "pinentry-gnome3": 'cat >> "$ESSAI/demandes"; s=$(head -n1 "$ESSAI/secrets"); sed -i 1d "$ESSAI/secrets"\n'
                       'if [ -n "$s" ]; then echo "D $s"; else echo "ERR 83886179 cancelled"; fi',
}


@unittest.skipUnless(shutil.which("7z") and shutil.which("bsdtar"), "7z et bsdtar requis")
class DuneiExtraireTest(unittest.TestCase):
    """Nom du résultat, collisions, mots de passe, échecs et annonces."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.ici, self.src, faux = (self.base / n for n in ("Téléchargements", "src", "bin"))
        for d in (self.ici, self.src, faux):
            d.mkdir()
        for nom, corps in FAUX.items():
            (faux / nom).write_text("#!/bin/sh\n" + corps + "\n")
            (faux / nom).chmod(0o755)
        self.env = {**os.environ, "PATH": f"{faux}:{os.environ['PATH']}", "ESSAI": str(self.base)}

    def archiver(self, nom: str, *fichiers: str, secret: str = "") -> Path:
        """Fabrique une archive. Entrées : nom ; fichiers, chemins relatifs à créer ; secret, mot de passe.
        Sortie : son chemin. Erreurs : CalledProcessError. Dépendances : 7z, bsdtar."""
        for f in fichiers:
            (self.src / f).parent.mkdir(parents=True, exist_ok=True)
            (self.src / f).write_text(f)
        cible, racines = self.ici / nom, sorted({f.split("/")[0] for f in fichiers})
        commande = (["bsdtar", "-caf", cible] if ".tar" in nom else
                    ["7z", "a", *([f"-p{secret}"] if secret else []), *(["-mhe=on"] if secret and nom.endswith("7z") else []), "--", cible])
        subprocess.run([*commande, *racines], cwd=self.src, check=True, stdout=subprocess.DEVNULL)
        return cible

    def extraire(self, archive: Path, code: int = 0) -> list[str]:
        """Lance le script. Entrées : archive ; code attendu. Sortie : les noms du dossier, archive exclue.
        Erreurs : échec si le code diffère. Dépendances : SCRIPT."""
        r = subprocess.run([SCRIPT, archive], env=self.env, capture_output=True, text=True, timeout=20)
        self.assertEqual(r.returncode, code, r.stderr)
        return sorted(p.name for p in self.ici.iterdir() if p != archive)

    def lire(self, nom: str) -> str:
        """Contenu d'un journal des faux binaires. Entrée : nom. Sortie : texte, vide s'il manque. Erreurs : aucune."""
        f = self.base / nom
        return f.read_text() if f.exists() else ""

    def test_plusieurs_elements_dans_un_dossier(self):
        for nom in ("rapport v1.2.zip", "rapport v1.2.7z", "rapport v1.2.tar.gz", "rapport v1.2.tar.zst"):
            with self.subTest(nom=nom):
                archive = self.archiver(nom, "a.txt", "d/b.txt")
                self.assertEqual(self.extraire(archive), ["rapport v1.2"])
                dossier = self.ici / "rapport v1.2"
                self.assertEqual((dossier / "d/b.txt").read_text(), "d/b.txt")
                self.assertEqual(dossier.stat().st_mode, self.src.stat().st_mode)
                shutil.rmtree(dossier)
                archive.unlink()

    def test_element_unique_garde_son_nom(self):
        self.assertEqual(self.extraire(self.archiver("x.zip", "projet/a", "projet/b")), ["projet"])

    def test_rien_n_est_ecrase(self):
        archive = self.archiver("x.zip", "note.txt")
        (self.ici / "note.txt").write_text("à garder")
        self.assertEqual(self.extraire(archive), ["note (2).txt", "note.txt"])
        self.assertEqual(self.extraire(archive), ["note (2).txt", "note (3).txt", "note.txt"])
        self.assertEqual((self.ici / "note.txt").read_text(), "à garder")

    def test_nom_difficile(self):
        self.assertEqual(self.extraire(self.archiver("-y & <b> $A.zip", "a", "b")), ["-y & <b> $A"])
        self.assertIn("-y &amp; &lt;b> $A · Téléchargements", self.lire("avis"))

    def test_mot_de_passe(self):
        # 7z ne sait pas fabriquer un ZIP à mot de passe accentué.
        for nom, secret in (("s.zip", "bon%"), ("s.7z", "bon%é")):
            with self.subTest(nom=nom):
                (self.base / "secrets").write_text("faux\n" + secret.replace("%", "%25") + "\n")
                (self.base / "demandes").unlink(missing_ok=True)
                archive = self.archiver(nom, "a.txt", "b.txt", secret=secret)
                self.assertEqual(self.extraire(archive), ["s"])
                self.assertEqual((self.ici / "s/a.txt").read_text(), "a.txt")
                self.assertEqual(self.lire("demandes").count("GETPIN"), 2)
                self.assertEqual(self.lire("demandes").count("SETERROR"), 1)
                shutil.rmtree(self.ici / "s")
                archive.unlink()

    def test_mot_de_passe_abandonne(self):
        (self.base / "secrets").write_text("")
        self.assertEqual(self.extraire(self.archiver("s.zip", "a.txt", secret="x")), [])
        self.assertEqual(self.lire("avis"), "")

    def test_echecs(self):
        archive = self.archiver("x.zip", "a", "b")
        archive.write_bytes(archive.read_bytes()[:90])
        self.assertEqual(self.extraire(archive, 1), [])
        self.assertIn("abîmée", self.lire("avis"))
        archive.unlink()
        self.assertEqual(self.extraire(archive, 1), [])
        self.assertIn("introuvable", self.lire("avis"))

    def test_dossier_sans_droit(self):
        archive = self.archiver("x.zip", "a")
        self.ici.chmod(0o500)
        self.addCleanup(self.ici.chmod, 0o700)
        self.assertEqual(self.extraire(archive, 1), [])
        self.assertIn("Extraction échouée", self.lire("avis"))

    def test_actions(self):
        (self.base / "action").write_text("dossier")
        self.extraire(self.archiver("x.zip", "note.txt"))
        self.assertIn("dossier=Dossier", self.lire("avis"))
        self.assertEqual(self.lire("ouverts"), f"{self.ici}\n")
        (self.base / "action").write_text("ouvrir")
        shutil.rmtree(self.src)
        self.src.mkdir()
        self.extraire(self.archiver("y.zip", "a", "b"))
        self.assertEqual(self.lire("ouverts").splitlines()[1], f"{self.ici}/y")

    def test_extraction_longue_annoncee(self):
        faux = self.base / "bin/7z"
        faux.write_text(f'#!/bin/sh\nsleep 1.3\nexec {shutil.which("7z")} "$@"\n')
        archive = self.archiver("x.zip", "a", "b")
        faux.chmod(0o755)
        self.extraire(archive)
        avis = self.lire("avis").splitlines()
        self.assertEqual(len(avis), 2)
        self.assertIn("Extraction en cours", avis[0])
        self.assertIn("-r|7|", avis[1])


if __name__ == "__main__":
    unittest.main()
