"""Sortie de veille — dunei-reveil exécuté avec de faux hyprctl, systemctl et qs dans le PATH."""

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "config" / "hypr" / "scripts" / "dunei-reveil"
# systemctl rend « deactivating » pendant $FAKE_TOURS appels, puis $FAKE_FIN (« inactive » par défaut).
FAKES = {
    "hyprctl": 'echo "hyprctl $*" >> "$FAKE_LOG"\n',
    "qs": 'echo "qs $*" >> "$FAKE_LOG"\nexit "${FAKE_QS:-0}"\n',
    "systemctl": 'n=$(cat "$FAKE_LOG.n" 2>/dev/null || echo 0); echo $((n + 1)) > "$FAKE_LOG.n"\n'
                 'echo "systemctl" >> "$FAKE_LOG"\n'
                 '[ "$n" -lt "${FAKE_TOURS:-0}" ] && echo deactivating || echo "${FAKE_FIN:-inactive}"\n',
}
REVEIL = "qs ipc -c dunei call verrou reveil"


class DuneiReveilTest(unittest.TestCase):
    """Écran rallumé, coque prévenue une fois fprintd arrêté, attente bornée."""

    def run_script(self, **env: str) -> list[str]:
        """Lance le script avec les faux outils. Entrée : env, réglages des faux. Sortie : les appels consignés."""
        with tempfile.TemporaryDirectory() as tmp:
            for nom, corps in FAKES.items():
                (Path(tmp) / nom).write_text("#!/bin/sh\n" + corps, encoding="utf-8")
                (Path(tmp) / nom).chmod(0o755)
            log = Path(tmp) / "log"
            res = subprocess.run([str(SCRIPT)], capture_output=True, text=True, timeout=20,
                                 env={**os.environ, **env, "PATH": f"{tmp}:{os.environ['PATH']}", "FAKE_LOG": str(log)})
            self.assertEqual(res.returncode, 0, res.stderr)
            return log.read_text(encoding="utf-8").splitlines()

    def test_ecran_et_coque(self):
        appels = self.run_script()
        self.assertIn('hyprctl dispatch hl.dsp.dpms({ action = "on" })', appels)
        self.assertEqual(appels.count(REVEIL), 1)

    def test_attend_l_arret_de_fprintd(self):
        appels = self.run_script(FAKE_TOURS="3")
        self.assertEqual(appels[:appels.index(REVEIL)].count("systemctl"), 4)

    def test_attente_bornee(self):
        self.assertEqual(self.run_script(FAKE_TOURS="1000").count(REVEIL), 1)

    def test_coque_absente(self):
        self.assertEqual(self.run_script(FAKE_QS="255").count(REVEIL), 1)


if __name__ == "__main__":
    unittest.main()
