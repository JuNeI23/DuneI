"""Script dunei-volume — exécuté avec un faux wpctl et un faux qs dans le PATH ; la butée n'est annoncée que si le
volume lu avant le réglage est déjà au bout de sa course."""

import os
import signal
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "config" / "bin" / "dunei-volume"

# Faux outils : chaque appel est consigné dans $FAKE_LOG ; wpctl rend $FAKE_AVANT à la première lecture, $FAKE_APRES
# aux suivantes (un fichier d'état compte les lectures) ; qs sort avec $FAKE_QS_CODE (0 par défaut).
FAKES = {
    "wpctl": ('#!/bin/sh\necho "wpctl $*" >> "$FAKE_LOG"\n'
              '[ "$1" = get-volume ] || exit 0\n'
              'if [ -e "$FAKE_LOG.lu" ]; then echo "$FAKE_APRES"; else : > "$FAKE_LOG.lu"; echo "$FAKE_AVANT"; fi\n'),
    "qs": '#!/bin/sh\necho "qs $*" >> "$FAKE_LOG"\nexit "${FAKE_QS_CODE:-0}"\n',
}


class DuneiVolumeTest(unittest.TestCase):
    """Réglage du volume et annonce de la butée par la coque."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        t = Path(self.tmp.name)
        (t / "bin").mkdir()
        for name, body in FAKES.items():
            (t / "bin" / name).write_text(body, encoding="utf-8")
            (t / "bin" / name).chmod(0o755)
        self.log = t / "log"
        self.env = {**os.environ, "PATH": f"{t / 'bin'}:{os.environ['PATH']}", "FAKE_LOG": str(self.log)}

    def tearDown(self):
        self.tmp.cleanup()

    def run_script(self, *args: str, **env: str) -> subprocess.CompletedProcess:
        """Lance le script dans son propre groupe de processus, tué à la fin pour qu'aucun orphelin n'atteigne les vrais outils."""
        p = subprocess.Popen([str(SCRIPT), *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                             env={**self.env, **env}, start_new_session=True)
        try:
            out, err = p.communicate(timeout=10)
        finally:
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        return subprocess.CompletedProcess(p.args, p.returncode, out, err)

    def calls(self) -> list[str]:
        """Appels consignés, dans l'ordre."""
        return self.log.read_text().splitlines() if self.log.exists() else []

    def qs_calls(self) -> list[str]:
        """Appels de qs seulement."""
        return [c for c in self.calls() if c.startswith("qs ")]

    def test_monte_sans_butee(self):
        r = self.run_script("haut", FAKE_AVANT="Volume: 0.40", FAKE_APRES="Volume: 0.45")
        self.assertEqual(r.returncode, 0)
        self.assertIn("wpctl set-volume -l 1 @DEFAULT_AUDIO_SINK@ 5%+", self.calls())
        self.assertEqual(self.qs_calls(), [])

    def test_butee_haut(self):
        self.run_script("haut", FAKE_AVANT="Volume: 1.00", FAKE_APRES="Volume: 1.00")
        self.assertIn("wpctl set-volume -l 1 @DEFAULT_AUDIO_SINK@ 5%+", self.calls())
        self.assertEqual(self.qs_calls(), ["qs -c dunei ipc call audio buter haut"])

    def test_butee_haut_au_dela(self):
        self.run_script("haut", FAKE_AVANT="Volume: 1.20", FAKE_APRES="Volume: 1.20")
        self.assertEqual(self.qs_calls(), ["qs -c dunei ipc call audio buter haut"])

    def test_butee_bas(self):
        self.run_script("bas", FAKE_AVANT="Volume: 0.00", FAKE_APRES="Volume: 0.00")
        self.assertIn("wpctl set-volume -l 1 @DEFAULT_AUDIO_SINK@ 5%-", self.calls())
        self.assertEqual(self.qs_calls(), ["qs -c dunei ipc call audio buter bas"])

    def test_bout_oppose_nest_pas_butee(self):
        self.run_script("bas", FAKE_AVANT="Volume: 1.00", FAKE_APRES="Volume: 0.95")
        self.run_script("haut", FAKE_AVANT="Volume: 0.00", FAKE_APRES="Volume: 0.05")
        self.assertEqual(self.qs_calls(), [])

    def test_relecture_en_retard_nest_pas_butee(self):
        """PipeWire n'a pas encore appliqué la valeur : une relecture la verrait inchangée ; le script ne relit pas."""
        self.run_script("haut", FAKE_AVANT="Volume: 0.40", FAKE_APRES="Volume: 0.40")
        self.assertEqual(self.qs_calls(), [])
        self.assertEqual([c for c in self.calls() if "get-volume" in c], ["wpctl get-volume @DEFAULT_AUDIO_SINK@"])

    def test_sourdine_nest_pas_butee(self):
        self.run_script("bas", FAKE_AVANT="Volume: 0.40 [MUTED]", FAKE_APRES="Volume: 0.35")
        self.assertEqual(self.qs_calls(), [])

    def test_sourdine_en_butee(self):
        self.run_script("bas", FAKE_AVANT="Volume: 0.00 [MUTED]", FAKE_APRES="Volume: 0.00 [MUTED]")
        self.assertEqual(self.qs_calls(), ["qs -c dunei ipc call audio buter bas"])

    def test_qs_absent(self):
        r = self.run_script("haut", FAKE_AVANT="Volume: 1.00", FAKE_APRES="Volume: 1.00", FAKE_QS_CODE="255")
        self.assertEqual(r.returncode, 0)

    def test_argument_invalide(self):
        r = self.run_script("milieu")
        self.assertEqual(r.returncode, 2)
        self.assertIn("usage", r.stderr)
        self.assertEqual(self.calls(), [])


if __name__ == "__main__":
    unittest.main()
