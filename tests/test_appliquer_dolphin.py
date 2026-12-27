"""Miniatures de dossiers de Dolphin remises à la teinte courante (L3-12)."""

import subprocess
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from dunei_theme.appliquer import dolphin

NOMS = "(['org.freedesktop.DBus', ':1.7', 'org.kde.dolphin-12', 'org.kde.dolphin-34'],)"


def essai(noms=NOMS, echec=False):
    """Appelle rafraichir sans effet réel. Sortie : (résultat, suite des effets, notes)."""
    suite, notes = [], []

    def executer(cmd, **kw):
        if "ListNames" in cmd[-1]:
            return SimpleNamespace(stdout=noms)
        if cmd[1] == "introspect":
            return SimpleNamespace(stdout="node /dolphin {\n  node Dolphin_1 {\n  };\n};")
        if echec:
            raise subprocess.TimeoutExpired(cmd, 5)
        suite.append(("recharge", cmd[cmd.index("--dest") + 1], cmd[-1]))
        return SimpleNamespace(stdout="(true,)")

    with mock.patch.object(dolphin.shutil, "which", lambda o: "/usr/bin/" + o):
        n = dolphin.rafraichir(notes.append, executer, lambda: [7, 8], lambda p, s: suite.append(("arret", p)),
                               lambda d: suite.append(("pause", d)))
    return n, suite, notes


class DolphinTest(unittest.TestCase):
    def test_ordre(self):
        """Les processus s'arrêtent d'abord, puis chaque fenêtre est rechargée deux fois."""
        n, suite, _ = essai()
        tour = [("recharge", f"org.kde.dolphin-{p}", "view_redisplay") for p in (12, 34)]
        self.assertEqual(n, 2)
        self.assertEqual(suite, [("arret", 7), ("arret", 8), ("pause", 0.3), *tour, ("pause", 0.7), *tour])

    def test_aucune_fenetre(self):
        """Sans Dolphin ouvert, aucun processus n'est arrêté et rien n'attend."""
        self.assertEqual(essai(noms="(['org.freedesktop.DBus'],)"), (0, [], []))

    def test_echec_note(self):
        """Un Dolphin figé est noté, sans interrompre le démon."""
        n, _, notes = essai(echec=True)
        self.assertEqual(n, 0)
        self.assertEqual(len(notes), 1)

    def test_pids(self):
        """Seuls les processus du greffon de vignettes sont retenus."""
        with tempfile.TemporaryDirectory() as d:
            for pid, ligne in (("10", b"kioworker\0/usr/lib/qt6/plugins/kf6/kio/thumbnail.so\0"), ("11", b"kitty\0"), ("sys", b"")):
                (Path(d) / pid).mkdir()
                (Path(d) / pid / "cmdline").write_bytes(ligne)
            self.assertEqual(dolphin.pids_vignettes(Path(d)), [10])


if __name__ == "__main__":
    unittest.main()
