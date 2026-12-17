"""État des mises à jour — dunei-maj-etat exécuté avec un faux pacman et une racine factice ($DUNEI_SYSROOT)."""

import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "systeme" / "usr" / "local" / "lib" / "dunei" / "dunei-maj-etat"
# Le faux pacman consigne son appel dans $FAKE_LOG, écrit $FAKE_QU et sort avec $FAKE_PACMAN (0 par défaut).
FAKE_PACMAN = 'echo "pacman $*" >> "$FAKE_LOG"\nprintf "%b" "${FAKE_QU:-}"\nexit "${FAKE_PACMAN:-0}"\n'
# Journal pacman : un -Syu réussi le 10, puis un -Syu refusé le 12 (aucune transaction menée à terme).
JOURNAL = """[2026-12-03T15:17:05+0100] [PACMAN] Running 'pacman -S firefox'
[2026-12-10T18:24:00+0100] [PACMAN] starting full system upgrade
[2026-12-10T18:26:02+0100] [ALPM] transaction started
[2026-12-10T18:26:09+0100] [ALPM] transaction completed
[2026-12-11T09:00:00+0100] [ALPM] transaction completed
[2026-12-12T10:00:00+0100] [PACMAN] starting full system upgrade
[2026-12-12T10:00:05+0100] [ALPM] transaction started
"""


class DuneiMajEtatTest(unittest.TestCase):
    """Liste des paquets en attente, date de la dernière mise à jour complète, écriture atomique."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        t = Path(self.tmp.name)
        (t / "bin").mkdir()
        (t / "bin" / "pacman").write_text("#!/bin/sh\n" + FAKE_PACMAN, encoding="utf-8")
        (t / "bin" / "pacman").chmod(0o755)
        self.racine = t / "root"
        self.dossier = self.racine / "var" / "lib" / "dunei"
        (self.dossier / "checkup-db").mkdir(parents=True)
        (self.racine / "var" / "log").mkdir(parents=True)
        self.log = t / "log"
        self.env = {"PATH": f"{t / 'bin'}:{os.environ['PATH']}", "FAKE_LOG": str(self.log),
                    "DUNEI_SYSROOT": str(self.racine)}

    def tearDown(self):
        self.tmp.cleanup()

    def run_script(self) -> dict:
        """Lance le script par bash, vérifie son code 0 et rend le JSON écrit."""
        res = subprocess.run(["bash", str(SCRIPT)], capture_output=True, text=True, env=self.env)
        self.assertEqual(res.returncode, 0, res.stderr)
        return json.loads((self.dossier / "maj.json").read_text())

    def calls(self) -> list[str]:
        """Appels consignés par le faux pacman, dans l'ordre."""
        return self.log.read_text().splitlines() if self.log.exists() else []

    def test_liste(self):
        self.env["FAKE_QU"] = "linux 6.18.2-1 -> 6.18.3-1\\nglibc 2.41-1 -> 2.41-2\\n"
        etat = self.run_script()
        self.assertEqual(etat["paquets"], ["linux 6.18.2-1 -> 6.18.3-1", "glibc 2.41-1 -> 2.41-2"])
        self.assertIn(f"--dbpath {self.dossier / 'checkup-db'}", self.calls()[0])

    def test_ignores_retires(self):
        self.env["FAKE_QU"] = "linux 6.18.2-1 -> 6.18.3-1 [ignoré]\\nglibc 2.41-1 -> 2.41-2\\n"
        self.assertEqual(self.run_script()["paquets"], ["glibc 2.41-1 -> 2.41-2"])

    def test_rien(self):
        self.env["FAKE_PACMAN"] = "1"
        self.assertEqual(self.run_script()["paquets"], [])

    def test_base_absente(self):
        (self.dossier / "checkup-db").rmdir()
        self.assertEqual(self.run_script()["paquets"], [])
        self.assertEqual(self.calls(), [])

    def test_derniere_reussie(self):
        (self.racine / "var" / "log" / "pacman.log").write_text(JOURNAL, encoding="utf-8")
        self.assertEqual(self.run_script()["derniere"], "2026-12-10T18:24:00+01:00")

    def test_derniere_abandonnee(self):
        """Un -Syu abandonné n'est pas validé par une commande pacman réussie qui le suit (relecture finale)."""
        journal = JOURNAL + (
            "[2026-12-14T09:00:00+0100] [PACMAN] Running 'pacman -Syu'\n"
            "[2026-12-14T09:00:00+0100] [PACMAN] starting full system upgrade\n"
            "[2026-12-15T10:00:00+0100] [PACMAN] Running 'pacman -S foo'\n"
            "[2026-12-15T10:00:05+0100] [ALPM] transaction completed\n")
        (self.racine / "var" / "log" / "pacman.log").write_text(journal, encoding="utf-8")
        self.assertEqual(self.run_script()["derniere"], "2026-12-10T18:24:00+01:00")

    def test_derniere_absente(self):
        self.assertIsNone(self.run_script()["derniere"])
        (self.racine / "var" / "log" / "pacman.log").write_text(JOURNAL.splitlines()[0] + "\n", encoding="utf-8")
        self.assertIsNone(self.run_script()["derniere"])

    def test_ecriture(self):
        self.run_script()
        self.assertEqual((self.dossier / "maj.json").stat().st_mode & 0o777, 0o644)
        self.assertEqual(sorted(p.name for p in self.dossier.iterdir()), ["checkup-db", "maj.json"])

    def test_marque(self):
        self.assertIn("Posé par DuneI", SCRIPT.read_text().splitlines()[1])


if __name__ == "__main__":
    unittest.main()
