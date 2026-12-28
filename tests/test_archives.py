"""Gestionnaire d'archives (L3-16) — défauts et barre d'Ark, association des archives."""

import unittest
import xml.etree.ElementTree as ET

import deploy
from tests.test_fichiers import ROOT, XDG, ini

INTERFACE = ROOT / "systeme/usr/local/share/kxmlgui5/ark/ark_part.rc"


class ArchivesTest(unittest.TestCase):
    """Fichiers posés par la destination systeme."""

    def test_marque(self):
        for f in (XDG / "arkrc", INTERFACE):
            with self.subTest(f=f.name):
                self.assertTrue(deploy._ours(f, deploy.SYSTEM_MARK))

    def test_types(self):
        types = ini(XDG / "hyprland-mimeapps.list")["Default Applications"]
        for t in ("zip", "x-7z-compressed", "vnd.rar", "x-tar", "x-compressed-tar", "x-xz-compressed-tar", "x-zstd-compressed-tar", "gzip"):
            self.assertEqual(types[f"application/{t}"], "org.kde.ark.desktop")

    def test_defauts(self):
        rc = ini(XDG / "arkrc")
        self.assertEqual(rc["General"]["defaultOpenAction"], "Preview")
        self.assertEqual(rc["Extraction"]["extractToSubfolder"], "true")
        self.assertEqual(rc["MainWindow"]["MenuBar"], "Disabled")
        self.assertEqual(rc["General"]["ShowSidebar"], "false")  # showInfoPanel est sans effet.

    def test_barre(self):
        gui = ET.parse(INTERFACE).getroot()
        self.assertEqual([a.get("name") for a in gui.find("ToolBar").iter("Action")],
                         ["extract", "preview", "edit_find", "show-infopanel", "hamburger_menu"])


if __name__ == "__main__":
    unittest.main()
