"""Gestionnaire de fichiers (L3-12) — défauts de Dolphin, menu d'applications et association des dossiers."""

import configparser
import os
import shutil
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

import deploy

ROOT = Path(__file__).resolve().parent.parent
XDG = ROOT / "systeme/etc/xdg"
INTERFACE = ROOT / "systeme/usr/local/share/kxmlgui5/dolphin/dolphinui.rc"
MENU = XDG / "menus/hyprland-applications.menu"


def ini(chemin: Path) -> configparser.ConfigParser:
    """Lecture d'un fichier de réglages, casse des clés gardée.

    Entrées : chemin — fichier à lire. Sortie : ses sections. Erreurs : celles de configparser. Dépendances : aucune.
    """
    lu = configparser.ConfigParser(interpolation=None)
    lu.optionxform = str
    lu.read_string(chemin.read_text(encoding="utf-8"))
    return lu


class DefautsTest(unittest.TestCase):
    """Fichiers de défauts posés par la destination systeme."""

    def test_marque(self):
        for f in (XDG / "dolphinrc", XDG / "baloofileinformationrc", XDG / "hyprland-mimeapps.list", MENU, INTERFACE):
            with self.subTest(f=f.name):
                self.assertTrue(deploy._ours(f, deploy.SYSTEM_MARK))

    def test_dossiers(self):
        self.assertEqual(ini(XDG / "hyprland-mimeapps.list")["Default Applications"]["inode/directory"], "org.kde.dolphin.desktop")

    def test_apercus(self):
        """PDF, vidéos, textes, images et bureautique sont tous demandés."""
        greffons = set(ini(XDG / "dolphinrc")["PreviewSettings"]["Plugins"].split(","))
        self.assertTrue({"gsthumbnail", "ffmpegthumbs", "textthumbnail", "imagethumbnail", "opendocumentthumbnail"} <= greffons)
        self.assertNotIn("directorythumbnail", greffons)  # Il figerait la teinte des dossiers.

    @unittest.skipUnless(shutil.which("kbuildsycoca6"), "kservice requis")
    def test_menu(self):
        """Avec le menu de DuneI, KDE voit une application posée dans un dossier de données jetable."""
        with tempfile.TemporaryDirectory() as d:
            racine = Path(d)
            (racine / "data/applications").mkdir(parents=True)
            (racine / "data/applications/essai.desktop").write_text("[Desktop Entry]\nType=Application\nName=Essai\nExec=true\n", encoding="utf-8")
            env = os.environ | {"XDG_MENU_PREFIX": "hyprland-", "XDG_CONFIG_DIRS": str(XDG), "XDG_DATA_DIRS": str(racine / "data"),
                                "XDG_CONFIG_HOME": d + "/conf", "XDG_DATA_HOME": d + "/home", "XDG_CACHE_HOME": d + "/cache", "QT_QPA_PLATFORM": "offscreen"}
            r = subprocess.run(["kbuildsycoca6", "--noincremental", "--menutest"], env=env, capture_output=True, text=True, timeout=30)
        self.assertIn("essai.desktop", r.stdout + r.stderr)


class InterfaceTest(unittest.TestCase):
    """Barre et raccourcis de Dolphin."""

    def setUp(self):
        self.gui = ET.parse(INTERFACE).getroot()
        self.raccourcis = {a.get("name"): a.get("shortcut") for a in self.gui.iter("Action") if a.get("shortcut") is not None}

    def test_barre(self):
        self.assertEqual([a.get("name") for a in self.gui.find("ToolBar").iter("Action")],
                         ["go_back", "go_forward", "url_navigators", "toggle_search", "hamburger_menu"])

    def test_raccourcis(self):
        self.assertEqual(self.raccourcis, {"show_information_panel": "F11; Space", "toggle_selection_mode": "", "open_terminal": "Shift+F4; Ctrl+Alt+T"})

    def test_sans_doublon(self):
        touches = Counter(t.strip() for r in self.raccourcis.values() for t in r.split(";") if t.strip())
        self.assertEqual([t for t, n in touches.items() if n > 1], [])


if __name__ == "__main__":
    unittest.main()
