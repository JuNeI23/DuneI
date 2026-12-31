"""Extraction d'une archive — dunei-extraire sur de vraies archives, avec de faux notify-send et xdg-open (L4-32).

Les mots de passe passent par le vrai pont de l'îlot, dunei-trousseau-prompter, sur un bus de session privé."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "config" / "bin" / "dunei-extraire"
FAUX = {
    "notify-send": 'printf "%s|" "$@" >> "$ESSAI/avis"; echo >> "$ESSAI/avis"\n'
                   'case "$*" in *--wait*) cat "$ESSAI/action" 2>/dev/null;; *-p*) echo 7;; esac',
    "xdg-open": 'echo "$1" >> "$ESSAI/ouverts"',
}

# Joue la coque : lance le pont, puis le script sur l'archive, répond aux demandes par les mots de passe donnés (une annulation
# quand il n'en reste plus) et écrit en JSON le code de sortie du script et les messages du pont.
COQUE = """
import json, subprocess, sys, threading
pont, script, archive, *secrets = sys.argv[1:]
p = subprocess.Popen([pont], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
assert json.loads(p.stdout.readline()) == {"pret": True}
messages = []
def repondre():
    for ligne in p.stdout:
        messages.append(json.loads(ligne))
        if "demande" in messages[-1]:
            p.stdin.write(json.dumps({"reponse": secrets.pop(0)} if secrets else {"annule": True}) + "\\n")
            p.stdin.flush()
fil = threading.Thread(target=repondre)
fil.start()
code = subprocess.run([script, archive], timeout=20).returncode
p.stdin.close()
fil.join()
print(json.dumps({"code": code, "messages": messages}))
"""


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

    def proteger(self, archive: Path, *secrets: str) -> list[dict]:
        """Extrait une archive protégée face au vrai pont. Entrées : archive ; secrets, réponses successives.
        Sortie : les messages reçus par la coque. Erreurs : échec si le code n'est pas 0. Dépendances : COQUE."""
        r = subprocess.run(["dbus-run-session", "--", sys.executable, "-c", COQUE, SCRIPT.with_name("dunei-trousseau-prompter"),
                            SCRIPT, archive, *secrets], env=self.env, capture_output=True, text=True, timeout=40)
        self.assertEqual(r.returncode, 0, r.stderr)
        bilan = json.loads(r.stdout)
        self.assertEqual(bilan["code"], 0, r.stderr)
        return bilan["messages"]

    def test_mot_de_passe(self):
        """La demande reste ouverte après un mot de passe faux : la fermer ferait annoncer « Autorisé » par l'îlot."""
        # 7z ne sait pas fabriquer un ZIP à mot de passe accentué.
        for nom, secret in (("s & % é.zip", "bon%"), ("s & % é.7z", "bon%é")):
            with self.subTest(nom=nom):
                archive = self.archiver(nom, "a.txt", "b.txt", secret=secret)
                messages = self.proteger(archive, "faux", "", secret)
                self.assertEqual([m.get("avertissement", "fin") for m in messages],
                                 ["", "Mot de passe incorrect", "Mot de passe incorrect", "fin"])
                self.assertEqual((messages[0]["titre"], messages[0]["message"]), ("Ouvrir l'archive", f"Mot de passe de « {nom} »"))
                self.assertEqual((self.ici / "s & % é/a.txt").read_text(), "a.txt")
                shutil.rmtree(self.ici / "s & % é")
                archive.unlink()

    def test_mot_de_passe_abandonne(self):
        archive = self.archiver("s.zip", "a.txt", secret="x")
        self.assertEqual(len(self.proteger(archive, "faux")), 3)
        self.assertEqual(list(self.ici.iterdir()), [archive])
        self.assertEqual(self.lire("avis"), "")

    def test_mot_de_passe_puis_extraction_longue(self):
        """Une extraction qui dure rend l'îlot dès qu'elle est annoncée, sans attendre sa fin."""
        archive, vrai = self.archiver("s.zip", "a", "b", secret="x"), shutil.which("7z")
        (self.base / "bin/7z").write_text(f'#!/bin/sh\n[ -e "$ESSAI/lent" ] && sleep 1.3\ntouch "$ESSAI/lent"\nexec {vrai} "$@"\n')
        (self.base / "bin/7z").chmod(0o755)
        self.assertEqual([m.get("demande", "fin") for m in self.proteger(archive, "x")], ["password", "fin"])
        self.assertEqual([l.split("|")[-3] for l in self.lire("avis").splitlines()], ["Extraction en cours", "Archive extraite"])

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
