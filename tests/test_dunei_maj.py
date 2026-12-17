"""Mise à jour — dunei-maj exécuté avec de faux informant, sudo, pacman, pacdiff et uname dans le PATH."""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "config" / "bin" / "dunei-maj"
# Chaque faux outil consigne son appel dans $FAKE_LOG. informant répond $FAKE_NEWS à « list », pacdiff
# répond $FAKE_PACNEW ; informant et pacdiff sortent avec $FAKE_INFORMANT et $FAKE_PACDIFF, pacman sort avec $FAKE_PACMAN (0 par défaut), uname rend « 1.0 ». sudo consigne puis
# exécute la commande qu'il reçoit, qui est donc l'un des autres faux.
FAKES = {
    "informant": 'echo "informant $*" >> "$FAKE_LOG"\nif [ "$1" = list ]; then\n  printf "%s" "${FAKE_NEWS:-}"\n  exit "${FAKE_INFORMANT:-0}"\nfi\n',
    "sudo": 'echo "sudo $*" >> "$FAKE_LOG"\nexec "$@"\n',
    "pacman": 'echo "pacman $*" >> "$FAKE_LOG"\nexit "${FAKE_PACMAN:-0}"\n',
    "pacdiff": 'echo "pacdiff $*" >> "$FAKE_LOG"\nprintf "%s" "${FAKE_PACNEW:-}"\nexit "${FAKE_PACDIFF:-0}"\n',
    "uname": 'echo 1.0\n',
    "python3": 'echo "python3 $*" >> "$FAKE_LOG"\nexit "${FAKE_PYTHON3:-0}"\n',
}


class DuneiMajTest(unittest.TestCase):
    """Les quatre étapes dans l'ordre, et l'arrêt au premier échec."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        t = Path(self.tmp.name)
        (t / "bin").mkdir()
        (t / "sys").mkdir()
        for name, body in FAKES.items():
            (t / "bin" / name).write_text("#!/bin/sh\n" + body, encoding="utf-8")
            (t / "bin" / name).chmod(0o755)
        # Strict nécessaire : l'interpréteur du script et env pour sa première ligne ; rien d'autre.
        for name in ("bash", "env", "readlink"):
            (t / "sys" / name).symlink_to(shutil.which(name))
        self.log = t / "log"
        (t / "root" / "usr" / "lib" / "modules").mkdir(parents=True)
        self.modules = t / "root" / "usr" / "lib" / "modules"
        self.env = {"PATH": f"{t / 'bin'}:{t / 'sys'}", "FAKE_LOG": str(self.log), "DUNEI_SYSROOT": str(t / "root")}

    def tearDown(self):
        self.tmp.cleanup()

    def run_script(self, *args: str, entree: str | None = None) -> subprocess.CompletedProcess:
        """Lance le script avec les faux outils, sans rien d'autre dans le PATH.

        Entrées : les arguments du script, puis le texte donné sur son entrée standard (None : entrée fermée).
        Sortie : le processus terminé, sorties captées."""
        return subprocess.run([str(SCRIPT), *args], capture_output=True, text=True, env=self.env,
                              input=entree, stdin=None if entree is not None else subprocess.DEVNULL)

    def calls(self) -> list[str]:
        """Appels consignés, dans l'ordre."""
        return self.log.read_text().splitlines() if self.log.exists() else []

    def test_sans_actualite(self):
        (self.modules / "1.0").mkdir()
        res = self.run_script()
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertNotIn("informant read", " ".join(self.calls()))
        self.assertIn("sudo pacman -Syu", self.calls())

    def test_actualite_lue_d_abord(self):
        self.env["FAKE_NEWS"] = "0: Intervention manuelle\n"
        res = self.run_script()
        self.assertEqual(res.returncode, 0, res.stderr)
        calls = self.calls()
        self.assertIn("sudo informant read", calls)
        self.assertLess(calls.index("informant read"), calls.index("pacman -Syu"))

    def test_pacnew_liste(self):
        self.env["FAKE_PACNEW"] = "/etc/a.pacnew\n"
        res = self.run_script()
        self.assertIn("/etc/a.pacnew", res.stdout)
        self.assertIn("sudo pacdiff", res.stdout)

    def test_noyau_change(self):
        res = self.run_script()
        self.assertIn("redémarre", res.stdout)

    def test_noyau_inchange(self):
        (self.modules / "1.0").mkdir()
        res = self.run_script()
        self.assertNotIn("redémarre", res.stdout)

    def test_echec_pacman(self):
        self.env["FAKE_PACMAN"] = "7"
        res = self.run_script()
        self.assertEqual(res.returncode, 7)
        self.assertNotIn("pacdiff -o", self.calls())
        self.assertTrue(res.stderr)

    def test_echec_pacdiff(self):
        self.env["FAKE_PACDIFF"] = "5"
        res = self.run_script()
        self.assertEqual(res.returncode, 5)
        self.assertIn("la liste des .pacnew a échoué (code 5)", res.stderr)

    def test_echec_liste_des_actualites(self):
        self.env["FAKE_INFORMANT"] = "3"
        res = self.run_script()
        self.assertEqual(res.returncode, 3)
        self.assertIn("la liste des actualités a échoué (code 3)", res.stderr)
        self.assertNotIn("sudo pacman -Syu", self.calls())

    def test_signale_l_atelier(self):
        res = self.run_script()
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(self.calls()[-1], f"python3 {ROOT / 'atelier.py'} --etat")

    def test_echec_du_releve_sans_effet(self):
        self.env["FAKE_PYTHON3"] = "9"
        self.assertEqual(self.run_script().returncode, 0)

    def test_attendre_reussite(self):
        # Sous --attendre, le terminal flottant reste ouvert jusqu'à Entrée, et le code reste celui du script.
        (self.modules / "1.0").mkdir()
        res = self.run_script("--attendre", entree="\n")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertTrue(res.stdout.rstrip().endswith("Entrée pour fermer."), res.stdout)

    def test_attendre_echec(self):
        self.env["FAKE_PACMAN"] = "1"
        res = self.run_script("--attendre", entree="\n")
        self.assertEqual(res.returncode, 1)
        self.assertIn("la mise à jour a échoué (code 1)", res.stderr)
        self.assertTrue(res.stdout.rstrip().endswith("Entrée pour fermer."), res.stdout)

    def test_sans_attendre(self):
        # Sans l'option, rien n'est lu sur l'entrée et l'invite n'apparaît pas.
        (self.modules / "1.0").mkdir()
        res = self.run_script(entree="reste\n")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertNotIn("Entrée pour fermer.", res.stdout)


if __name__ == "__main__":
    unittest.main()
