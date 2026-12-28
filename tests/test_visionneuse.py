"""Visionneuse d'images (L3-14) — défauts, barre et raccourcis de Gwenview, association des images."""

import unittest
import xml.etree.ElementTree as ET

import deploy
from tests.test_fichiers import ROOT, XDG, ini

INTERFACE = ROOT / "systeme/usr/local/share/kxmlgui5/gwenview/gwenviewui.rc"


class VisionneuseTest(unittest.TestCase):
    """Fichiers posés par la destination systeme."""

    def test_marque(self):
        for f in (XDG / "gwenviewrc", INTERFACE):
            with self.subTest(f=f.name):
                self.assertTrue(deploy._ours(f, deploy.SYSTEM_MARK))

    def test_types(self):
        """Les formats courants, ceux que rien n'ouvrait et les RAW vont à Gwenview."""
        types = ini(XDG / "hyprland-mimeapps.list")["Default Applications"]
        for t in ("png", "jpeg", "webp", "avif", "heif", "jxl", "tiff", "gif", "svg+xml", "x-canon-cr2", "x-adobe-dng"):
            self.assertEqual(types[f"image/{t}"], "org.kde.gwenview.desktop")

    def test_defauts(self):
        rc = ini(XDG / "gwenviewrc")
        self.assertEqual(rc["ImageView"]["MouseWheelBehavior"], "MouseWheelBehavior::Zoom")
        self.assertEqual(rc["General"]["BackgroundColorMode"], "DocumentView::Auto")
        self.assertEqual(rc["General"]["FullScreenBackground"], "FullScreenBackground::Image")  # Fond noir : valeurs interverties par Gwenview.
        self.assertEqual(rc["General"]["SideBarPage[$i]"], "information")

    def test_barre(self):
        gui = ET.parse(INTERFACE).getroot()
        self.assertEqual([a.get("name") for a in gui.find("ToolBar").iter("Action")],
                         ["go_previous", "go_next", "toggle_sidebar", "toggle_operations_sidebar", "fullscreen", "hamburger_menu"])

    def test_raccourcis(self):
        gui = ET.parse(INTERFACE).getroot()
        self.assertEqual({a.get("name"): a.get("shortcut") for a in gui.iter("Action") if a.get("shortcut")},
                         {"go_previous": "PgUp", "go_next": "PgDown", "toggle_sidebar": "F4; I"})


if __name__ == "__main__":
    unittest.main()
