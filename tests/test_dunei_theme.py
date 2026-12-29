"""Thèmes — dunei-theme exécuté dans un dossier temporaire désigné par DUNEI_TOKENS_DIR."""

import json
import os
import shutil
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "config" / "bin" / "dunei-theme"


class DuneiThemeTest(unittest.TestCase):
    """Lecture de l'état, écriture atomique du choix et refus des noms inconnus."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.choix = self.dir / "theme.json"
        subprocess.run(["python3", "generate_tokens.py", "--out", str(self.dir), "--hue", "250"],
                       cwd=ROOT, check=True, capture_output=True)

    def tearDown(self):
        self.tmp.cleanup()

    def lance(self, *args: str, dossier: Path | None = None) -> subprocess.CompletedProcess:
        """Lance dunei-theme avec le dossier d'essai (ou celui donné) ; HOME reste dans le dossier temporaire."""
        env = {**os.environ, "DUNEI_TOKENS_DIR": str(dossier or self.dir), "HOME": str(self.dir / "home")}
        env.pop("XDG_CONFIG_HOME", None)
        return subprocess.run([str(SCRIPT), *args], capture_output=True, text=True, env=env)

    def test_etat_par_defaut(self):
        res = self.lance()
        self.assertEqual((res.returncode, res.stdout), (0, "thematisee nuit\n"))
        self.assertFalse(self.choix.exists())

    def test_jour_garde_la_famille(self):
        self.lance("famille", "dominante")
        res = self.lance("jour")
        self.assertEqual((res.returncode, res.stdout), (0, "dominante jour\n"))

    def test_bascule_aller_retour(self):
        """Depuis la thématisée de nuit, bascule mène à la dominante de jour (jour thématisé retiré, D102), puis
        rend la nuit thématisée, que theme.json a retenue (L2-52)."""
        self.assertEqual(self.lance("bascule").stdout, "dominante jour\n")
        self.assertEqual(json.loads(self.choix.read_text()), {"famille": "thematisee", "moment": "jour"})
        self.assertEqual(self.lance("bascule").stdout, "thematisee nuit\n")

    def test_nuit_retenue(self):
        """La famille choisie pendant le jour vaut pour la nuit suivante, par « nuit » comme par « bascule »."""
        self.lance("jour")
        for famille in ("dominante", "thematisee"):
            self.assertEqual(self.lance("famille", famille).stdout, "dominante jour\n")
            self.assertEqual(self.lance("nuit").stdout, f"{famille} nuit\n")
            self.assertEqual(self.lance("jour").stdout, "dominante jour\n")
            self.assertEqual(self.lance("bascule").stdout, f"{famille} nuit\n")
            self.lance("jour")

    def test_theme_retire_replie(self):
        """Une demande du couple retiré, directe, par la famille ou lue dans theme.json, garde le moment et prend
        la première famille qui l'offre ; theme.json garde la famille demandée (L2-52)."""
        self.lance("jour")
        self.assertEqual(self.lance("famille", "thematisee").stdout, "dominante jour\n")
        self.assertEqual(self.lance("thematisee", "jour").stdout, "dominante jour\n")
        self.assertEqual(json.loads(self.choix.read_text()), {"famille": "thematisee", "moment": "jour"})
        self.choix.write_text('{"famille": "thematisee", "moment": "jour"}')
        self.assertEqual(self.lance().stdout, "dominante jour\n")

    def test_famille(self):
        res = self.lance("famille", "dominante")
        self.assertEqual((res.returncode, res.stdout), (0, "dominante nuit\n"))
        self.assertEqual(json.loads(self.choix.read_text()), {"famille": "dominante", "moment": "nuit"})

    def test_nom_inconnu(self):
        self.lance("jour")
        avant = self.choix.read_text()
        for args in (("famille", "rose"), ("famille",), ("bbizarre",)):
            res = self.lance(*args)
            self.assertEqual(res.returncode, 2, args)
            self.assertIn("Usage", res.stderr)
        self.assertEqual(self.choix.read_text(), avant)

    def test_sans_tokens(self):
        vide = self.dir / "vide"
        vide.mkdir()
        res = self.lance("jour", dossier=vide)
        self.assertEqual(res.returncode, 1)
        self.assertIn("coque-tokens.json", res.stderr)
        self.assertEqual(list(vide.iterdir()), [])

    def test_ecriture_atomique(self):
        avant = set(self.dir.iterdir())
        self.lance("jour")
        self.assertEqual(set(self.dir.iterdir()) - avant, {self.choix})

    def test_droits_du_fichier(self):
        """Le fichier écrit est lisible par tous (0644), non le 0600 hérité de mktemp."""
        self.lance("jour")
        self.assertEqual(stat.S_IMODE(self.choix.stat().st_mode), 0o644)

    def test_deux_noms_une_ecriture(self):
        """<famille> <moment> choisit les deux d'un coup ; un nom inconnu n'écrit rien."""
        res = self.lance("dominante", "jour")
        self.assertEqual((res.returncode, res.stdout), (0, "dominante jour\n"))
        avant = self.choix.read_text()
        for args in (("rose", "nuit"), ("thematisee", "aube")):
            self.assertEqual(self.lance(*args).returncode, 2, args)
        self.assertEqual(self.choix.read_text(), avant)

    def test_sans_jq(self):
        """Sans jq dans le PATH, message clair et code 1, rien d'écrit."""
        bin_ = self.dir / "bin"
        bin_.mkdir()
        (bin_ / "bash").symlink_to(shutil.which("bash"))
        env = {**os.environ, "DUNEI_TOKENS_DIR": str(self.dir), "PATH": str(bin_)}
        res = subprocess.run([str(SCRIPT), "jour"], capture_output=True, text=True, env=env)
        self.assertEqual(res.returncode, 1)
        self.assertIn("jq est introuvable", res.stderr)
        self.assertFalse(self.choix.exists())

    def test_reproposer_lance_le_service(self):
        """La forme reproposer exécute dunei-theme-appliquer --reproposer, sans jq ni tokens, et rend son code."""
        faux = self.dir / "faux"
        faux.mkdir()
        (faux / "dunei-theme-appliquer").write_text(f'#!/bin/sh\necho "$*" > "{self.dir}/appel"\nexit 3\n')
        (faux / "dunei-theme-appliquer").chmod(0o755)
        env = {**os.environ, "PATH": f"{faux}:{os.environ['PATH']}", "DUNEI_TOKENS_DIR": str(self.dir / "absent")}
        res = subprocess.run([str(SCRIPT), "reproposer"], capture_output=True, text=True, env=env)
        self.assertEqual(res.returncode, 3, res.stderr)
        self.assertEqual((self.dir / "appel").read_text(), "--reproposer\n")
        res = subprocess.run([str(SCRIPT), "reproposer", "x"], capture_output=True, text=True, env=env)
        self.assertEqual(res.returncode, 2)

    def test_usage_cite_reproposer(self):
        self.assertIn("reproposer", self.lance("zut").stderr)

    def test_json_valide(self):
        self.lance("jour")
        self.assertEqual(set(json.loads(self.choix.read_text())), {"famille", "moment"})

    def test_teinte_quantifiee(self):
        """Une teinte décimale ou hors tour est ramenée au multiple de 5 le plus proche (égalité vers le bas)."""
        for arg, attendu in (("57", 55), ("57.5", 55), ("57.6", 60), ("415", 55), ("-5", 355), ("250", 250)):
            with self.subTest(arg=arg):
                res = self.lance("teinte", arg)
                self.assertEqual(res.returncode, 0, res.stderr)
                self.assertEqual(json.loads(self.choix.read_text())["teinte"], attendu)
        self.assertEqual(list(json.loads(self.choix.read_text())), ["famille", "moment", "teinte"])

    def test_teinte_non_numerique_refusee(self):
        """Une teinte non numérique donne le code 2 et laisse theme.json intact."""
        self.lance("teinte", "55")
        avant = self.choix.read_text()
        for arg in ("abc", "", "1e2", "vive"):
            with self.subTest(arg=arg):
                res = self.lance("teinte", arg)
                self.assertEqual(res.returncode, 2)
                self.assertTrue(res.stderr)
                self.assertEqual(self.choix.read_text(), avant)
        self.assertEqual(self.lance("teinte").returncode, 2)

    def test_bascule_garde_teinte(self):
        """Les autres formes recopient la teinte présente ; sans teinte posée, la clé reste absente."""
        self.lance("jour")
        self.assertNotIn("teinte", json.loads(self.choix.read_text()))
        self.lance("teinte", "250")
        for args in (("bascule",), ("jour",), ("famille", "dominante")):
            self.lance(*args)
            self.assertEqual(json.loads(self.choix.read_text())["teinte"], 250)

    def test_teinte_sans_theme_json(self):
        """Sans theme.json, famille et moment viennent du défaut des tokens."""
        defaut = json.loads((self.dir / "coque-tokens.json").read_text())["defaut"]
        res = self.lance("teinte", "55")
        self.assertEqual(res.stdout.strip(), f"{defaut['famille']} {defaut['moment']}")
        self.assertEqual(json.loads(self.choix.read_text()),
                         {"famille": defaut["famille"], "moment": defaut["moment"], "teinte": 55})

    def test_teinte_reecrit_meme_valeur(self):
        """Redemander la même teinte réécrit le fichier : contenu identique, inode changé."""
        self.lance("teinte", "55")
        contenu, inode = self.choix.read_text(), self.choix.stat().st_ino
        self.lance("teinte", "55")
        self.assertEqual(self.choix.read_text(), contenu)
        self.assertNotEqual(self.choix.stat().st_ino, inode)

    def reglage(self) -> dict:
        """Réglages de couleur présents dans theme.json, sans la famille ni le moment."""
        return {k: v for k, v in json.loads(self.choix.read_text()).items() if k not in ("famille", "moment")}

    def test_intensite_et_gris(self):
        """Chaque forme écrit sa clé et garde les autres ; la valeur par défaut retire la clé."""
        for args, attendu in ((("teinte", "250"), {"teinte": 250}),
                              (("intensite", "douce"), {"teinte": 250, "intensite": "douce"}),
                              (("gris", "57.6"), {"teinte": 250, "intensite": "douce", "gris": 60}),
                              (("gris", "0"), {"teinte": 250, "intensite": "douce", "gris": 0}),
                              (("teinte", "20"), {"teinte": 20, "intensite": "douce", "gris": 0}),
                              (("intensite", "vive"), {"teinte": 20, "gris": 0}),
                              (("gris", "accent"), {"teinte": 20})):
            with self.subTest(args=args):
                res = self.lance(*args)
                self.assertEqual(res.returncode, 0, res.stderr)
                self.assertEqual(self.reglage(), attendu)

    def test_configuration(self):
        """Les trois réglages d'un coup, les valeurs par défaut étant omises."""
        self.assertEqual(self.lance("configuration", "57", "sourde", "250").returncode, 0)
        self.assertEqual(self.reglage(), {"teinte": 55, "intensite": "sourde", "gris": 250})
        self.assertEqual(self.lance("configuration", "20", "vive", "accent").returncode, 0)
        self.assertEqual(self.reglage(), {"teinte": 20})

    def test_configuration_une_ecriture(self):
        """La forme configuration ne remplace theme.json qu'une fois."""
        faux = self.dir / "faux"
        faux.mkdir()
        (faux / "mv").write_text(f'#!/bin/sh\necho x >> "{self.dir}/appels"\nexec {shutil.which("mv")} "$@"\n')
        (faux / "mv").chmod(0o755)
        env = {**os.environ, "PATH": f"{faux}:{os.environ['PATH']}", "DUNEI_TOKENS_DIR": str(self.dir)}
        subprocess.run([str(SCRIPT), "configuration", "55", "douce", "20"], check=True, capture_output=True, env=env)
        self.assertEqual((self.dir / "appels").read_text(), "x\n")

    def test_appels_simultanes(self):
        """Trois réglages lancés ensemble sont tous retenus : aucun n'efface celui d'un autre."""
        env = {**os.environ, "DUNEI_TOKENS_DIR": str(self.dir)}
        for _ in range(5):
            self.lance("configuration", "20", "vive", "accent")
            for p in [subprocess.Popen([str(SCRIPT), *a], env=env, stdout=subprocess.DEVNULL)
                      for a in (("teinte", "90"), ("intensite", "douce"), ("gris", "250"))]:
                self.assertEqual(p.wait(), 0)
            self.assertEqual(self.reglage(), {"teinte": 90, "intensite": "douce", "gris": 250})

    def test_reglages_invalides_refuses(self):
        """Nom, degré ou nombre d'arguments invalide : code 2, usage et theme.json inchangé."""
        self.lance("configuration", "55", "douce", "250")
        avant = self.choix.read_text()
        for args in (("intensite",), ("intensite", "forte"), ("intensite", ""), ("gris",), ("gris", "bleu"), ("gris", "1e2"),
                     ("configuration", "55"), ("configuration", "accent", "douce", "20"),
                     ("configuration", "55", "forte", "20"), ("configuration", "55", "douce", "bleu"),
                     ("configuration", "55", "douce", "20", "x")):
            with self.subTest(args=args):
                res = self.lance(*args)
                self.assertEqual(res.returncode, 2)
                self.assertIn("Usage", res.stderr)
                self.assertEqual(self.choix.read_text(), avant)

    def test_moment_garde_les_trois_reglages(self):
        """Changer de moment ou de famille recopie accent, intensité et gris."""
        self.lance("configuration", "55", "douce", "250")
        for args in (("jour",), ("bascule",), ("famille", "dominante"), ("thematisee", "nuit")):
            self.lance(*args)
            self.assertEqual(self.reglage(), {"teinte": 55, "intensite": "douce", "gris": 250}, args)

    def test_intensite_inconnue_dans_le_fichier(self):
        """Une intensité que les tokens ne connaissent pas disparaît à l'écriture suivante."""
        self.choix.write_text('{"famille": "dominante", "moment": "nuit", "teinte": 55, "intensite": "forte"}')
        self.lance("jour")
        self.assertEqual(self.reglage(), {"teinte": 55})

    def test_tokens_sans_intensites(self):
        """Avec des tokens antérieurs à L4-11, les anciennes formes marchent et intensite est refusée proprement."""
        tokens = self.dir / "coque-tokens.json"
        d = json.loads(tokens.read_text())
        del d["intensites"]
        tokens.write_text(json.dumps(d))
        self.assertEqual(self.lance("teinte", "55").returncode, 0)
        res = self.lance("jour")
        self.assertEqual((res.returncode, res.stderr), (0, ""))
        self.assertEqual(self.lance("intensite", "douce").returncode, 2)
        self.assertEqual(self.lance("configuration", "20", "vive", "accent").returncode, 0)
        self.assertEqual(self.reglage(), {"teinte": 20})


if __name__ == "__main__":
    unittest.main()
