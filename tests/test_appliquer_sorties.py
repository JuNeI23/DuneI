"""Sorties par cible, fusion de kdeglobals et rechargements ordonnés (L2-26, tâche 5)."""

import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from dunei_theme import model
from dunei_theme.appliquer import recharges
from dunei_theme.appliquer.etat import Chemins
from dunei_theme.appliquer.recharges import recharger
from dunei_theme.appliquer.sorties import calculer, fusionner_ini
from dunei_theme.teintes import valides

TOKENS = Path(__file__).resolve().parent.parent / "tokens.toml"
TOUT = {"hyprland", "gtk3", "gtk4", "kde", "kitty"}


class Enregistreur:
    """Exécuteur factice : note chaque commande, répond selon `reponses` (préfixe de commande → sortie)."""

    def __init__(self, reponses=None):
        self.appels, self.reponses = [], reponses or {}

    def __call__(self, cmd, **kw):
        self.appels.append(cmd)
        sortie = next((v for k, v in self.reponses.items() if " ".join(cmd).startswith(k)), "")
        return SimpleNamespace(stdout=sortie, returncode=0)


def lancer(changees, ex, which=lambda o: "/usr/bin/" + o, moment="nuit"):
    """Appelle recharger sans effet réel : outils présents, pause et signaux factices."""
    signaux = []
    with mock.patch.object(recharges.shutil, "which", which), mock.patch.object(recharges.time, "sleep"):
        noms = recharger(changees, moment, "A", executer=ex, journal=lambda m: None,
                         lister_kitty=lambda: [42], signaler=lambda p, s: signaux.append((p, s)))
    return noms, signaux


class TestSorties(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = model.load(TOKENS)

    def rendre(self, f, m, tmp, teinte=None):
        home = Path(tmp)
        xdg = Chemins.depuis_env({"HOME": str(home)})
        return calculer(self.data, f, m, teinte or valides(self.data)[0], home, xdg, "A"), home

    def test_sorties_trois_themes(self):
        with tempfile.TemporaryDirectory() as tmp:
            for f, m in model.themes(self.data):
                sorties, home = self.rendre(f, m, tmp)
                self.assertEqual({s.cible for s in sorties}, {"coque", "hyprland", "kitty", "gtk3", "gtk4", "kde"})
                self.assertTrue(all(s.texte.strip() for s in sorties))
        chemins = {s.cible: s.chemin for s in sorties}
        self.assertEqual(chemins["hyprland"], home / ".config/hypr/generated/hyprland-tokens.lua")
        self.assertEqual(chemins["kitty"], home / ".config/kitty/dunei-couleurs.conf")
        self.assertEqual(chemins["gtk4"], home / ".config/gtk-4.0/dunei.css")
        self.assertEqual(chemins["coque"], home / ".config/dunei/coque-tokens.json")

    def test_teinte_interdite_valueerror(self):
        interdites = [t for t in range(360) if t not in valides(self.data)]
        self.assertTrue(interdites)
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(ValueError):
            self.rendre("dominante", "jour", tmp, interdites[0])

    def test_fusion_garde_lignes_utilisateur(self):
        existant = "# mon réglage\n[KDE]\nwidgetStyle=Breeze\n\n[General]\nColorScheme=Autre\nmaCle=1\n# fin\n"
        ajout = "[General]\nColorScheme=DuneI\nName=T\n\n[Colors:View]\nBackgroundNormal=1,2,3\n"
        out = fusionner_ini(existant, ajout)
        self.assertEqual(out, "# mon réglage\n[KDE]\nwidgetStyle=Breeze\n\n[General]\nColorScheme=DuneI\n"
                              "maCle=1\n# fin\nName=T\n\n[Colors:View]\nBackgroundNormal=1,2,3\n")
        self.assertEqual(fusionner_ini(out, ajout), out)


class TestRecharges(unittest.TestCase):
    def test_ordre_recharges(self):
        ex = Enregistreur({"gsettings get " + recharges.SCHEMA: "'prefer-light'", "gsettings get org.gnome.desktop.a11y": "false"})
        noms, signaux = lancer(TOUT, ex)
        self.assertEqual(noms, ["hyprland", "gtk3", "color-scheme", "pulsation", "kde", "kitty"])
        self.assertEqual(signaux[0][0], 42)
        self.assertEqual(ex.appels[0], ["hyprctl", "reload", "config-only"])
        self.assertIn(["gsettings", "set", recharges.SCHEMA, "gtk-theme", "DuneI-A"], ex.appels)

    def test_rien_si_rien_change(self):
        ex = Enregistreur()
        self.assertEqual(lancer(set(), ex)[0], [])
        self.assertEqual(ex.appels, [])

    def test_outil_absent_saute(self):
        ex = Enregistreur()
        noms, _ = lancer({"hyprland", "kde"}, ex, which=lambda o: None if o in ("hyprctl", "gdbus") else "/x")
        self.assertNotIn("hyprland", noms)
        self.assertNotIn("kde", noms)
        self.assertFalse(any(c[0] in ("hyprctl", "gdbus") for c in ex.appels))

    def test_color_scheme_inchange_pas_d_appel(self):
        ex = Enregistreur({"gsettings get": "'prefer-dark'"})
        noms, _ = lancer({"gtk3"}, ex, moment="nuit")
        self.assertNotIn("color-scheme", noms)
        self.assertFalse(any(c[:2] == ["gsettings", "set"] and "color-scheme" in c for c in ex.appels))


if __name__ == "__main__":
    unittest.main()
