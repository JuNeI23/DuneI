"""Émetteurs de L2-26 — schéma et teintes de la coque, couleurs kitty, thème GTK3 et cibles retirées."""

import json
import re
import unittest
from pathlib import Path

from dunei_theme import model
from dunei_theme.emitters import TARGETS, gtk, kitty, quickshell
from dunei_theme.teintes import valides

TOKENS = Path(__file__).resolve().parent.parent / "tokens.toml"


class TestEmetteursL226(unittest.TestCase):
    """Cibles neuves du démon de thème : coque, kitty, GTK3, et retrait du CSS et du portail."""

    @classmethod
    def setUpClass(cls):
        cls.data = model.load(TOKENS)
        cls.model = model.resolve(cls.data)

    def modeles(self):
        """Un modèle résolu par thème composable, avec la teinte par défaut."""
        return {(f, m): model.resolve(model.theme_data(self.data, f, m), self.model["hue"])
                for f, m in model.themes(self.data)}

    def test_schema_present(self):
        coque = json.loads(quickshell.emit(self.model))
        self.assertEqual(coque["_schema"], 1)
        self.assertEqual(list(coque)[:2], ["_generated", "_schema"])

    def test_teintes_dans_coque(self):
        coque = json.loads(quickshell.emit(self.model))
        self.assertIn(55, coque["teintes"])
        self.assertEqual(coque["teintes"], valides(self.data))

    def test_teintes_fournies_reprises(self):
        coque = json.loads(quickshell.emit(self.model, [55, 60]))
        self.assertEqual(coque["teintes"], [55, 60])

    def test_kitty_marque_ligne_deux(self):
        for theme, m in self.modeles().items():
            with self.subTest(theme=theme):
                self.assertIn("GÉNÉRÉ depuis tokens.toml", kitty.emit(m).splitlines()[1])

    def test_kitty_six_cles(self):
        for theme, m in self.modeles().items():
            with self.subTest(theme=theme):
                lignes = [l for l in kitty.emit(m).splitlines() if l and not l.startswith("#")]
                self.assertEqual([l.split()[0] for l in lignes], ["background", "foreground", "selection_background",
                                 "selection_foreground", "cursor", "cursor_text_color"])
                for l in lignes:
                    self.assertRegex(l.split()[1], r"^#[0-9a-f]{6}$")

    def test_gtk3_theme_importe_adw(self):
        for (f, mo), m in self.modeles().items():
            attendu = "adw-gtk3-dark" if m["raw"]["meta"]["mode"] == "dark" else "adw-gtk3"
            with self.subTest(theme=(f, mo)):
                css = gtk.emit_gtk3_theme(m)
                self.assertTrue(css.startswith(f'@import url("file:///usr/share/themes/{attendu}/gtk-3.0/gtk.css");\n'))
                self.assertIn("@define-color", css)
                self.assertIn("filechooser placessidebar image { color: @accent_color; }", css)

    def test_cibles_retirees(self):
        self.assertNotIn("tokens.css", TARGETS)
        self.assertNotIn("appearance-portal.conf", TARGETS)
        self.assertIn("kitty-couleurs.conf", TARGETS)
