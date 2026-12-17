"""Fichiers système du tri des miroirs (L2-39) — configuration de reflector, complément du service, règle du .pacnew."""

import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SYS = ROOT / "systeme" / "etc"
CONF = SYS / "xdg" / "reflector" / "reflector.conf"
DROPIN = SYS / "systemd" / "system" / "reflector.service.d" / "10-dunei.conf"
HOOK = SYS / "pacman.d" / "hooks" / "dunei-miroirs.hook"
PRECHARGE = SYS / "systemd" / "system" / "dunei-precharge.service"


def lignes(f):
    """Lit un fichier de configuration ; entrée : chemin ; sortie : ses lignes utiles, commentaires exclus."""
    return [l for l in f.read_text(encoding="utf-8").splitlines() if l and not l.startswith("#")]


class SystemeMiroirsTest(unittest.TestCase):
    """La liste des miroirs est triée chaque semaine par reflector, dans les mêmes conditions que le préchargement."""

    def test_marque(self):
        for f in (CONF, DROPIN, HOOK):
            with self.subTest(fichier=f.name):
                self.assertIn("Posé par DuneI", f.read_text(encoding="utf-8").splitlines()[1])

    def test_configuration(self):
        """Miroirs HTTPS, complets, frais de moins de douze heures, triés au score, sans mesure de débit."""
        l = lignes(CONF)
        for x in ("--save /etc/pacman.d/mirrorlist", "--country France,Germany,Switzerland", "--protocol https",
                  "--age 12", "--completion-percent 100", "--latest 20", "--sort score", "--number 10"):
            self.assertIn(x, l)
        self.assertFalse(any("rate" in x or "--fastest" in x for x in l))

    def test_complement_comme_le_prechargement(self):
        """Attente du réseau, abstention sur connexion mesurée et relances : identiques à dunei-precharge (D377)."""
        attendu = [x for x in lignes(PRECHARGE) if x.startswith(("ExecCondition=", "Restart", "StartLimit"))]
        obtenu = [x for x in lignes(DROPIN) if x.startswith(("ExecCondition=", "Restart", "StartLimit"))]
        self.assertEqual([x.replace("ExecCondition=+", "ExecCondition=") for x in obtenu], attendu)

    def test_conditions_hors_du_bac_a_sable(self):
        """Le bac à sable du paquet pourrait rendre NetworkManager muet : une réponse illisible vaudrait « non mesurée »."""
        conds = [x for x in lignes(DROPIN) if x.startswith("ExecCondition=")]
        self.assertEqual(len(conds), 2)
        self.assertTrue(all(x.startswith("ExecCondition=+/usr/bin/sh -c ") for x in conds))

    def test_complement_sections(self):
        """Les limites de relance vont dans [Unit], le reste dans [Service]."""
        texte = DROPIN.read_text(encoding="utf-8")
        unite, service = texte.split("[Unit]", 1)[1].split("[Service]", 1)
        self.assertIn("StartLimitBurst=6", unite)
        self.assertIn("Restart=on-failure", service)

    def test_regle_pacnew(self):
        l = lignes(HOOK)
        for x in ("Operation = Install", "Operation = Upgrade", "Type = Path", "Target = etc/pacman.d/mirrorlist",
                  "When = PostTransaction", "Exec = /usr/bin/rm -f /etc/pacman.d/mirrorlist.pacnew"):
            self.assertIn(x, l)

    @unittest.skipUnless(shutil.which("systemd-analyze") and Path("/usr/lib/systemd/system/reflector.service").exists(),
                         "systemd-analyze et reflector requis")
    def test_complement_valide(self):
        """Le service du paquet, complété, passe la vérification de systemd."""
        r = subprocess.run(["systemd-analyze", "verify", "/usr/lib/systemd/system/reflector.service"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)


if __name__ == "__main__":
    unittest.main()
