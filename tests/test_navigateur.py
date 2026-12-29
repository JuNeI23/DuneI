"""Navigateur (L3-20) — politique de Firefox, feuilles de style, pose dans le profil par défaut et association des PDF."""

import json
import os
import re
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest import mock

import deploy
from tests.test_fichiers import XDG, ini

ROOT = Path(__file__).resolve().parent.parent
POLITIQUE = ROOT / "systeme/etc/firefox/policies/policies.json"
EXTENSIONS = {"uBlock0@raymondhill.net", "firefox@betterttv.net", "{762f9885-5a13-4abd-9c77-433dcd38b8fd}", "@ffn"}


class PolitiqueTest(unittest.TestCase):
    """Contenu de policies.json."""

    def setUp(self):
        self.politiques = json.loads(POLITIQUE.read_text(encoding="utf-8"))["policies"]

    def test_marque(self):
        self.assertTrue(deploy._ours(POLITIQUE, deploy.SYSTEM_MARK))

    def test_reglages(self):
        """Thème du système, feuilles de style, et fenêtre privée qui suit le moment au lieu de rester sombre."""
        attendus = {"browser.theme.native-theme": True, "toolkit.legacyUserProfileCustomizations.stylesheets": True,
                    "browser.theme.dark-private-windows": False}
        self.assertEqual(self.politiques["Preferences"],
                         {nom: {"Value": v, "Status": "default"} for nom, v in attendus.items()})

    def test_extensions(self):
        """Toutes les extensions s'installent seules et restent désactivables ; celles qui recolorent Firefox n'y sont pas."""
        self.assertEqual(set(self.politiques["ExtensionSettings"]), EXTENSIONS)
        for reglage in self.politiques["ExtensionSettings"].values():
            self.assertEqual(reglage["installation_mode"], "normal_installed")
            self.assertRegex(reglage["install_url"], r"^https://addons\.mozilla\.org/firefox/downloads/latest/[^/]+/latest\.xpi$")


class FeuillesTest(unittest.TestCase):
    """Les feuilles n'emploient que des couleurs système."""

    def lire(self, feuille):
        """Texte d'une feuille, commentaires retirés."""
        return re.sub(r"/\*.*?\*/", "", (ROOT / feuille).read_text(encoding="utf-8"), flags=re.S)

    def test_aucune_couleur_en_dur(self):
        for feuille in deploy.FEUILLES_FIREFOX:
            for valeur in re.findall(r"^\s*--[\w-]+:\s*(.+?)\s*!important;", self.lire(feuille), re.M):
                self.assertRegex(valeur, r"^(-moz-[a-z]+|Field|FieldText|Menu|MenuText|AccentColor|AccentColorText)$", feuille)
            self.assertNotRegex(self.lire(feuille), r"#[0-9a-fA-F]{3,8}\b|(rgb|hsl|oklch|light-dark|color-mix)a?\(")

    def test_cadre_efface_devant_un_autre_theme(self):
        """Les couleurs du cadre ne s'appliquent que sous le thème par défaut de Firefox ; la taille du texte, toujours."""
        selecteurs = re.findall(r"^(\S.*) \{", self.lire("config/firefox/userChrome.css"), re.M)
        self.assertEqual(selecteurs, [':root:is(:not([theme-effective-id]), [theme-effective-id="default-theme@mozilla.org"])',
                                       ":root, menupopup, panel, tooltip"])

    def test_taille_du_cadre_sur_l_echelle(self):
        """Le texte du cadre tient l'échelon qui suit la taille de base de tokens.toml (D453)."""
        type_ = tomllib.loads((ROOT / "tokens.toml").read_text(encoding="utf-8"))["type"]
        echelon = type_["scale"][type_["scale"].index(type_["base_size"]) + 1]
        self.assertEqual(re.findall(r"font-size: (\S+)", self.lire("config/firefox/userChrome.css")), [f"{echelon}px"])

    def test_contenu_limite_aux_pages_internes(self):
        """Toute la feuille des contenus tient dans un seul bloc @-moz-document réservé à about:."""
        texte = self.lire("config/firefox/userContent.css").strip()
        self.assertTrue(texte.startswith('@-moz-document url-prefix("about:") {'))
        profondeurs, n = [], 0
        for c in texte:
            n += (c == "{") - (c == "}")
            profondeurs.append(n)
        self.assertEqual(profondeurs.index(0, texte.index("{")), len(texte) - 1)


class PoseTest(unittest.TestCase):
    """Destination navigateur de deploy.py, dans un dossier de configuration jetable."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.cfg = Path(self.tmp.name) / "cfg"
        self.firefox = self.cfg / "mozilla/firefox"
        env = mock.patch.dict(os.environ, {"HOME": self.tmp.name})
        env.start()
        self.addCleanup(env.stop)

    def profils(self, ini, *dossiers, racine=None):
        """Écrit profiles.ini et crée les dossiers de profil nommés."""
        racine = racine or self.firefox
        for d in dossiers:
            (racine / d).mkdir(parents=True)
        (racine / "profiles.ini").write_text(ini, encoding="utf-8")

    def test_sans_profil_signale(self):
        self.assertEqual(deploy.plan_navigateur(ROOT, self.cfg), ([("navigateur-absent",)], []))
        self.assertIn("navigateur-absent", deploy.NOTES)
        self.assertIn("make install", deploy.describe(("navigateur-absent",)))

    def test_ini_illisible_ou_dossier_absent(self):
        self.firefox.mkdir(parents=True)
        for ini in ("pas un ini", "[Profile0]\nPath=parti\nDefault=1\n"):
            (self.firefox / "profiles.ini").write_text(ini, encoding="utf-8")
            self.assertIsNone(deploy.profil_firefox(self.cfg))

    def test_profil_de_l_installation_d_abord(self):
        self.profils("[Profile1]\nPath=b\nDefault=1\n[InstallAB]\nDefault=a\n", "a", "b")
        self.assertEqual(deploy.profil_firefox(self.cfg), self.firefox / "a")

    def test_profil_par_defaut_sans_installation(self):
        self.profils("[Profile0]\nPath=a\n[Profile1]\nPath=b\nDefault=1\n", "a", "b")
        self.assertEqual(deploy.profil_firefox(self.cfg), self.firefox / "b")

    def test_ancien_emplacement(self):
        ancien = Path(self.tmp.name) / ".mozilla/firefox"
        self.profils("[InstallAB]\nDefault=a\n", "a", racine=ancien)
        self.assertEqual(deploy.profil_firefox(self.cfg), ancien / "a")

    def test_pose_puis_plus_rien(self):
        self.profils("[InstallAB]\nDefault=a\n", "a")
        actions, err = deploy.plan_navigateur(ROOT, self.cfg)
        self.assertEqual((err, [a[0] for a in actions]), ([], ["mkdir", "link", "link"]))
        deploy.apply(actions)
        self.assertEqual((self.firefox / "a/chrome/userChrome.css").resolve(), ROOT / "config/firefox/userChrome.css")
        self.assertEqual(deploy.plan_navigateur(ROOT, self.cfg), ([], []))

    def test_fichier_etranger_refuse(self):
        self.profils("[InstallAB]\nDefault=a\n", "a/chrome")
        etranger = self.firefox / "a/chrome/userChrome.css"
        etranger.write_text("/* à moi */", encoding="utf-8")
        err = deploy.plan_navigateur(ROOT, self.cfg)[1]
        self.assertEqual(len(err), 1)
        self.assertIn(str(etranger), err[0])


class AssociationTest(unittest.TestCase):
    """Documents confiés au navigateur."""

    def test_pdf(self):
        """Les PDF vont à Firefox (L3-15), jamais à LibreOffice Draw, qui les revendique aussi."""
        self.assertEqual(ini(XDG / "hyprland-mimeapps.list")["Default Applications"]["application/pdf"], "firefox.desktop")


if __name__ == "__main__":
    unittest.main()
