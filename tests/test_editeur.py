"""Éditeur de texte (L3-13) — thèmes de coloration, défauts et interface de KWrite, déploiement."""

import json
import os
import re
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest import mock

import deploy
from dunei_theme.color import apca_lc
from dunei_theme.emitters import kde, syntaxe
from dunei_theme.reglage import Reglage
from dunei_theme.model import load, resolve, theme_data, themes
from dunei_theme.teintes import toutes
from tests.test_fichiers import ROOT, XDG, ini

INTERFACE = ROOT / "systeme/usr/local/share/kxmlgui5/kwrite/kateui.rc"
KATE = ROOT / "systeme/usr/local/share/applications/org.kde.kate.desktop"


def hexa(csv: str) -> str:
    """Couleur « r,g,b » de kdeglobals en #rrggbb. Entrée : csv. Sortie : texte. Erreurs : ValueError. Dépendances : aucune."""
    return "#" + "".join(f"{int(v):02x}" for v in csv.split(","))


class SyntaxeTest(unittest.TestCase):
    """Jeu de thèmes de coloration."""

    @classmethod
    def setUpClass(cls):
        cls.data = load(ROOT / "tokens.toml")
        cls.jeu = {n: json.loads(t) for n, t in syntaxe.jeu(cls.data).items()}

    def test_un_theme_par_teinte(self):
        self.assertEqual(len(self.jeu), len(themes(self.data)) * len(toutes(self.data)))
        self.assertEqual(len({t["metadata"]["name"] for t in self.jeu.values()}), len(self.jeu))

    def test_retrouve_par_la_palette(self):
        """KWrite choisit par le fond et la sélection de kdeglobals : ce couple désigne un seul thème, le bon."""
        cles = {n: (t["editor-colors"]["BackgroundColor"], t["editor-colors"]["TextSelection"]) for n, t in self.jeu.items()}
        self.assertEqual(len(set(cles.values())), len(cles))
        for f, m in themes(self.data):
            for teinte in toutes(self.data):
                k = kde.emit(resolve(theme_data(self.data, f, m), teinte))
                fond = re.search(r"\[Colors:View\]\nBackgroundNormal=(.*)", k)[1]
                sel = re.search(r"\[Colors:Selection\]\nBackgroundNormal=(.*)", k)[1]
                self.assertEqual(cles[f"dunei-{f}-{m}-{teinte:03}.theme"], (hexa(fond), hexa(sel)))

    def test_particuliers(self):
        """Un thème par couple et par réglage particulier, chacun retrouvé par la palette de ce réglage ; un réglage par
        défaut n'en demande aucun, un doublon n'en ajoute pas."""
        r = [Reglage(55), Reglage(55, "douce"), Reglage(55, "vive", 250), Reglage(20, "sourde", 0), Reglage(55, "douce")]
        x = {n: json.loads(t) for n, t in syntaxe.particuliers(self.data, r).items()}
        self.assertEqual(len(x), 3 * len(themes(self.data)))
        self.assertEqual(len({t["metadata"]["name"] for t in x.values()} | {t["metadata"]["name"] for t in self.jeu.values()}),
                         len(x) + len(self.jeu))
        self.assertFalse(x.keys() & self.jeu.keys())
        cles = {(t["editor-colors"]["BackgroundColor"], t["editor-colors"]["TextSelection"]) for t in x.values()}
        for f, m in themes(self.data):
            for reglage in r[1:4]:
                k = kde.emit(resolve(theme_data(self.data, f, m), *reglage))
                self.assertIn(tuple(hexa(re.search(rf"\[Colors:{g}\]\nBackgroundNormal=(.*)", k)[1]) for g in ("View", "Selection")), cles)

    def test_styles_complets(self):
        """Les 31 styles de KSyntaxHighlighting 6 sont donnés : un style absent serait dessiné en noir."""
        t = next(iter(self.jeu.values()))
        self.assertEqual(len(t["text-styles"]), 31)
        self.assertEqual(len(t["editor-colors"]), 28)

    def test_contraste(self):
        """Chaque couleur catégorielle et chaque texte se lit sur le fond : Lc 50 au moins."""
        for f, m in themes(self.data):
            for teinte in toutes(self.data):
                x = resolve(theme_data(self.data, f, m), teinte)
                for c in [x["categorical"][i] for i in set(syntaxe.CATEGORIES.values())] + [x["roles"][r] for r in syntaxe.ROLES.values()]:
                    self.assertGreaterEqual(abs(apca_lc(c, x["elevation"]["e0"])), 50, (f, m, teinte))


class DefautsTest(unittest.TestCase):
    """Fichiers posés par la destination systeme."""

    def test_marque(self):
        for f in (XDG / "kwriterc", INTERFACE, KATE):
            with self.subTest(f=f.name):
                self.assertTrue(deploy._ours(f, deploy.SYSTEM_MARK))

    def test_types(self):
        types = ini(XDG / "hyprland-mimeapps.list")["Default Applications"]
        for t in ("text/plain", "text/markdown", "application/json", "application/toml", "application/yaml"):
            self.assertEqual(types[t], "org.kde.kwrite.desktop")

    def test_kate_masquee(self):
        self.assertEqual(ini(KATE)["Desktop Entry"]["NoDisplay"], "true")

    def test_barre(self):
        gui = ET.parse(INTERFACE).getroot()
        barres = gui.findall("ToolBar")
        self.assertEqual([b.get("name") for b in barres], ["mainToolBar"])
        self.assertEqual(barres[0].get("iconText"), "icononly")
        self.assertEqual([a.get("name") for a in barres[0] if a.tag != "text"],
                         ["file_new", "file_open", "file_operations", "edit_operations", "hamburger_menu"])


class DeploiementTest(unittest.TestCase):
    """Destination syntaxe de make install."""

    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.data = Path(d.name)
        p = mock.patch.dict(os.environ, {"XDG_DATA_HOME": d.name})
        p.start()
        self.addCleanup(p.stop)
        self.themes = self.data / "org.kde.syntax-highlighting/themes"
        self.session = self.data / "kwrite/anonymous.katesession"

    def test_pose_puis_rien(self):
        actions, err = deploy.plan_syntaxe(ROOT, self.data)
        self.assertEqual(err, [])
        deploy.apply(actions)
        self.assertIn("MenuBar=Disabled", self.session.read_text())
        self.assertEqual(deploy.plan_syntaxe(ROOT, self.data), ([], []))

    def test_perimes_et_etrangers(self):
        """Un thème DuneI périmé part ; un thème de JuneI, un thème écrit par le service de thème (L4-11) et l'état de ses barres restent."""
        self.themes.mkdir(parents=True)
        self.session.parent.mkdir()
        self.session.write_text("à moi")
        du_service = next(iter(syntaxe.particuliers(load(ROOT / "tokens.toml"), [Reglage(55, "douce")])))
        for n in ("dunei-ancien.theme", "perso.theme", du_service):
            (self.themes / n).write_text("{}")
        deploy.apply(deploy.plan_syntaxe(ROOT, self.data)[0])
        self.assertFalse((self.themes / "dunei-ancien.theme").exists())
        self.assertTrue((self.themes / "perso.theme").exists())
        self.assertTrue((self.themes / du_service).exists())
        self.assertEqual(self.session.read_text(), "à moi")

    def test_source_absente(self):
        actions, err = deploy.plan_syntaxe(self.data / "rien", self.data)
        self.assertEqual((actions, len(err)), ([], 1))


if __name__ == "__main__":
    unittest.main()
