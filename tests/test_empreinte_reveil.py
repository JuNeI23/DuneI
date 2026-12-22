"""Réveil du lecteur d'empreinte : fprintd est arrêté à chaque sortie de veille, la coque le relance neuf."""

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UNITES = ROOT / "systeme" / "etc" / "systemd" / "system"
SERVICE = UNITES / "dunei-empreinte-reveil.service"
RATTACHE = UNITES / "sleep.target.d" / "10-dunei.conf"


def lignes(f):
    """Lit un fichier d'unité ; sortie : ses lignes, commentaires exclus."""
    return [l for l in f.read_text(encoding="utf-8").splitlines() if l and not l.startswith("#")]


class EmpreinteReveilTest(unittest.TestCase):
    """L'unité vit le temps de la veille ; c'est son arrêt, au réveil, qui arrête fprintd."""

    def test_marque(self):
        for f in (SERVICE, RATTACHE):
            with self.subTest(fichier=f.name):
                self.assertIn("Posé par DuneI", f.read_text(encoding="utf-8").splitlines()[1])

    def test_rattachement(self):
        self.assertEqual(lignes(RATTACHE), ["[Unit]", "Wants=dunei-empreinte-reveil.service"])

    def test_service(self):
        l = lignes(SERVICE)
        for attendu in ("Before=sleep.target", "StopWhenUnneeded=yes", "Type=oneshot", "RemainAfterExit=yes",
                        "ExecStop=/usr/bin/systemctl stop fprintd.service"):
            self.assertIn(attendu, l)

    def test_bouton_marche_sans_effet(self):
        """Le bouton marche ne met plus en veille (D409) : logind l'ignore, plus rien ne le lie dans la session."""
        logind = (ROOT / "systeme/etc/systemd/logind.conf.d/10-dunei.conf").read_text(encoding="utf-8")
        self.assertIn("HandlePowerKey=ignore", lignes(ROOT / "systeme/etc/systemd/logind.conf.d/10-dunei.conf"))
        self.assertNotIn("HandlePowerKey=suspend", logind)
        self.assertNotIn("XF86PowerOff", (ROOT / "config/hypr/donnees/raccourcis.lua").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
