"""Tests de dunei_theme.appliquer.curseur : lien du thème de curseurs et rechargement d'Hyprland (L2-43)."""

import os
import subprocess
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest import mock

from dunei_theme.appliquer.curseur import FRAICHEUR, LIEN, TAILLE, aligner_curseur, differe, montrer, nom_theme

ROOT = Path(__file__).resolve().parent.parent


class AlignerTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.icons = Path(tmp.name)
        for nom in ("DuneI-Curseurs-Jour", "DuneI-Curseurs-Nuit"):
            (self.icons / nom).mkdir()
            (self.icons / nom / "manifest.hl").write_text(f"name = {nom}\n")
        self.appels, self.notes = [], []
        p = mock.patch("dunei_theme.appliquer.curseur.shutil.which", lambda exe: "/faux/" + exe)
        p.start()
        self.addCleanup(p.stop)

        self.gsettings = "'default'"

    def executer(self, cmd, **kw):
        """Faux appel : gsettings get rend la valeur retenue, set la remplace ; hyprctl répond ok."""
        if cmd[:2] == ["gsettings", "get"]:
            return subprocess.CompletedProcess(cmd, 0, self.gsettings + "\n", "")
        self.appels.append(cmd)
        if cmd[:2] == ["gsettings", "set"]:
            self.gsettings = f"'{cmd[4]}'"
        return subprocess.CompletedProcess(cmd, 0, "ok", "")

    def aligner(self, moment):
        return aligner_curseur(moment, self.icons, executer=self.executer, journal=self.notes.append)

    def test_premier_alignement_pose_le_lien_et_recharge(self):
        self.assertTrue(self.aligner("nuit"))
        self.assertEqual(os.readlink(self.icons / LIEN), "DuneI-Curseurs-Nuit")
        self.assertEqual(self.appels, [["hyprctl", "setcursor", "DuneI-Curseurs-Nuit", "24"],
                                       ["gsettings", "set", "org.gnome.desktop.interface", "cursor-theme",
                                        "DuneI-Curseurs-Nuit"]])

    def test_bascule_repointe(self):
        self.aligner("nuit")
        self.assertTrue(self.aligner("jour"))
        self.assertEqual(os.readlink(self.icons / LIEN), "DuneI-Curseurs-Jour")
        self.assertEqual(self.appels[-2][2], "DuneI-Curseurs-Jour")
        self.assertEqual(self.gsettings, "'DuneI-Curseurs-Jour'")
        self.assertFalse((self.icons / f".{LIEN}.tmp").exists())

    def test_deja_aligne_ne_fait_rien(self):
        self.aligner("jour")
        self.assertFalse(self.aligner("jour"))
        self.assertEqual(len(self.appels), 2)

    def test_gsettings_corrige_meme_lien_en_place(self):
        """À l'ouverture de session, le lien est déjà juste : seul GSettings est rattrapé, sans recharger Hyprland."""
        (self.icons / LIEN).symlink_to("DuneI-Curseurs-Nuit")
        self.assertFalse(self.aligner("nuit"))
        self.assertEqual(self.appels, [["gsettings", "set", "org.gnome.desktop.interface", "cursor-theme",
                                        "DuneI-Curseurs-Nuit"]])

    def test_theme_absent_note(self):
        (self.icons / "DuneI-Curseurs-Nuit/manifest.hl").unlink()
        self.assertFalse(self.aligner("nuit"))
        self.assertFalse((self.icons / LIEN).is_symlink())
        self.assertIn("make install", self.notes[0])

    def test_dossier_a_la_place_du_lien_laisse(self):
        (self.icons / LIEN).mkdir()
        self.assertFalse(self.aligner("nuit"))
        self.assertTrue((self.icons / LIEN).is_dir())
        self.assertEqual(self.appels, [])

    def test_echec_de_hyprctl_note_sans_lever(self):
        def echoue(cmd, **kw):
            raise subprocess.CalledProcessError(1, cmd)
        self.assertTrue(aligner_curseur("nuit", self.icons, executer=echoue, journal=self.notes.append))
        self.assertIn("hyprctl a échoué", self.notes[0])
        self.assertEqual(os.readlink(self.icons / LIEN), "DuneI-Curseurs-Nuit")

    def test_vague_differe_le_curseur_visible(self):
        """Témoin de la vague pour ce moment : le lien change, rien de visible ; montrer le fait ensuite."""
        marque = self.icons / "curseur-vague"
        marque.write_text("nuit")
        self.assertTrue(aligner_curseur("nuit", self.icons, marque, executer=self.executer, journal=self.notes.append))
        self.assertEqual(os.readlink(self.icons / LIEN), "DuneI-Curseurs-Nuit")
        self.assertEqual(self.appels, [])
        montrer("nuit", marque, executer=self.executer, journal=self.notes.append)
        self.assertEqual([c[0] for c in self.appels], ["hyprctl", "gsettings"])
        self.assertFalse(marque.exists())

    def test_temoin_d_un_autre_moment_ou_perime_ignore(self):
        marque = self.icons / "curseur-vague"
        marque.write_text("jour")
        self.assertFalse(differe(marque, "nuit"))
        self.assertTrue(differe(marque, "jour"))
        self.assertFalse(differe(marque, "jour", maintenant=lambda: marque.stat().st_mtime + FRAICHEUR + 1))
        self.assertFalse(differe(None, "jour"))
        self.assertFalse(differe(self.icons / "absent", "jour"))

    def test_lien_impossible_note_sans_lever(self):
        (self.icons / f".{LIEN}.tmp").mkdir()
        (self.icons / f".{LIEN}.tmp" / "x").write_text("")
        self.assertFalse(self.aligner("nuit"))
        self.assertIn("non repointé", self.notes[0])

    def test_moment_inconnu_est_sombre(self):
        self.assertEqual(nom_theme("crepuscule"), "DuneI-Curseurs-Nuit")


class OptionCurseurTest(unittest.TestCase):
    def test_main_curseur_montre_sans_tour(self):
        """dunei-theme-appliquer --curseur nuit : montrer avec le témoin du dossier d'état, code 0."""
        from dunei_theme.appliquer import __main__ as service
        with tempfile.TemporaryDirectory() as d, mock.patch.object(service, "montrer") as m:
            self.assertEqual(service.main({"HOME": d}, ["--curseur", "nuit"]), 0)
        m.assert_called_once()
        self.assertEqual(m.call_args.args[0], "nuit")
        self.assertEqual(m.call_args.args[1], Path(d) / ".local/state/dunei/curseur-vague")

    def test_main_curseur_moment_inconnu(self):
        from dunei_theme.appliquer import __main__ as service
        with tempfile.TemporaryDirectory() as d, mock.patch.object(service, "montrer") as m:
            self.assertEqual(service.main({"HOME": d}, ["--curseur", "aube"]), 2)
        m.assert_not_called()


class CoherenceTest(unittest.TestCase):
    def test_noms_et_taille_comme_la_table(self):
        table = tomllib.loads((ROOT / "curseurs/curseurs.toml").read_text(encoding="utf-8"))
        self.assertEqual(table["lien"], LIEN)
        self.assertEqual(table["taille"], TAILLE)
        self.assertEqual({m: t["nom"] for m, t in table["themes"].items()},
                         {m: nom_theme(m) for m in ("jour", "nuit")})

    def test_variables_de_session(self):
        env = (ROOT / "config/uwsm/env.d/dunei-curseurs").read_text(encoding="utf-8")
        for var in ("XCURSOR_THEME", "HYPRCURSOR_THEME"):
            self.assertIn(f"export {var}={LIEN}\n", env)
        for var in ("XCURSOR_SIZE", "HYPRCURSOR_SIZE"):
            self.assertIn(f"export {var}={TAILLE}\n", env)


if __name__ == "__main__":
    unittest.main()
