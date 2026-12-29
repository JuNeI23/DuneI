"""État du démon de thème et décision de la teinte du fond (L2-26, tâche 4)."""

import json
import os
import stat
import tempfile
import unittest
from pathlib import Path

from dunei_theme.appliquer.etat import (Chemins, cle_fond, ecrire_atomique, empreinte_entrees, lire_json,
                                        supprimer)
from dunei_theme.appliquer.fond import ExtractionImpossible, decider
from dunei_theme.reglage import Reglage

THEME = {"famille": "dune", "moment": "nuit"}


def extraire(image):
    """Extracteur factice : teinte 120, chromatique."""
    return 120, False


def illisible(image):
    """Extracteur factice d'une image que l'on ne sait pas décoder."""
    raise ExtractionImpossible(image)


def decide(cle="k", image="/x.png", teinte=55, intensite="vive", gris=None, theme_change=False, avant=THEME,
           maintenant=THEME, memoire=None, proposition=None, applique=None, teinte_theme=55, extraire=extraire):
    """Appelle decider avec des valeurs par défaut : même fond, rien en attente."""
    return decider(cle, image, Reglage(teinte, intensite, gris), Reglage(teinte_theme), theme_change, avant, maintenant,
                   {} if memoire is None else memoire, proposition,
                   {"fond": "k"} if applique is None else applique, extraire)


class TestFond(unittest.TestCase):
    def test_fond_connu_ecrit_teinte(self):
        d = decide(applique={"fond": "z"}, memoire={"k": {"teinte": 200, "chemin": None}}, proposition={"x": 1})
        self.assertEqual((d.reglage_a_ecrire, d.proposition, d.effacer_proposition), (Reglage(200), None, True))

    def test_fond_theme_defaut_55(self):
        d = decide(cle="theme", applique={"fond": "z"}, teinte=120)
        self.assertEqual(d.reglage_a_ecrire, Reglage(55))
        self.assertIsNone(decide(cle="theme", applique={"fond": "z"}, teinte=55).reglage_a_ecrire)

    def test_fond_oublie_repropose_sans_toucher_la_teinte(self):
        """Entrée oubliée et fond mémorisé vidé (--reproposer) : proposition, même si la teinte extraite égale celle
        en vigueur ; ni teinte écrite ni proposition effacée."""
        d = decide(applique={"fond": None}, teinte=120)
        self.assertEqual((d.proposition["teinte"], d.reglage_a_ecrire, d.effacer_proposition), (120, None, False))

    def test_fond_inconnu_propose(self):
        d = decide(applique={"fond": "z"})
        self.assertIsNone(d.reglage_a_ecrire)
        self.assertEqual(d.extraite, 120)
        self.assertEqual(d.proposition, {"image": "/x.png", "empreinte": "k", "teinte": 120, "achromatique": False})

    def test_garder_meme_valeur_repond(self):
        p = {"empreinte": "k"}
        d = decide(theme_change=True, proposition=p, teinte=55, memoire={})
        self.assertTrue(d.effacer_proposition)
        self.assertEqual(d.memoire["k"], {"teinte": 55, "chemin": "/x.png", "extraite": 120})

    def test_adopter_repond(self):
        d = decide(theme_change=True, proposition={"empreinte": "k"}, teinte=120,
                   maintenant={**THEME, "teinte": 120})
        self.assertTrue(d.effacer_proposition)
        self.assertEqual(d.memoire["k"]["teinte"], 120)

    def test_bascule_moment_ne_repond_pas(self):
        d = decide(theme_change=True, proposition={"empreinte": "k"},
                   maintenant={"famille": "dune", "moment": "jour"})
        self.assertFalse(d.effacer_proposition)
        self.assertEqual(d.memoire, {})

    def test_teinte_main_memorisee(self):
        d = decide(teinte=90, memoire={"k": {"teinte": 55, "chemin": "/x.png"}})
        self.assertEqual(d.memoire["k"], {"teinte": 90, "chemin": "/x.png", "extraite": 120})

    def test_image_absente_rien(self):
        d = decide(cle=None, applique={"fond": "z"})
        self.assertEqual((d.reglage_a_ecrire, d.proposition, d.effacer_proposition, d.memoire, d.extraite),
                         (None, None, False, {}, None))
        with tempfile.TemporaryDirectory() as t:
            self.assertIsNone(cle_fond({"origine": "fond", "image": f"{t}/absente.png"}))
        self.assertEqual(cle_fond({"origine": "theme"}), "theme")

    def test_aller_retour_rend_les_trois_reglages(self):
        """Un réglage particulier est rangé sous son fond et rendu entier à son retour."""
        mem = decide(teinte=90, intensite="douce", gris=250).memoire
        self.assertEqual(mem["k"], {"teinte": 90, "intensite": "douce", "gris": 250, "chemin": "/x.png", "extraite": 120})
        d = decide(applique={"fond": "z"}, memoire=mem)
        self.assertEqual((d.reglage_a_ecrire, d.extraite), (Reglage(90, "douce", 250), 120))

    def test_seule_l_intensite_ou_le_gris_change(self):
        """Une différence d'intensité ou de gris suffit, au retour d'un fond comme dans la mémoire."""
        mem = {"k": {"teinte": 55, "chemin": "/x.png", "extraite": 120}}
        for r in ({"intensite": "sourde"}, {"gris": 0}):
            with self.subTest(r=r):
                self.assertEqual(decide(applique={"fond": "z"}, memoire=mem, **r).reglage_a_ecrire, Reglage(55))
                self.assertEqual(decide(memoire=mem, **r).memoire["k"], mem["k"] | r)

    def test_ancienne_entree(self):
        """Une entrée à la teinte seule vaut « vive » et des gris qui suivent l'accent ; extraite s'y ajoute au retour."""
        mem = {"k": {"teinte": 200, "chemin": "/x.png"}}
        d = decide(applique={"fond": "z"}, memoire=mem, intensite="douce", gris=20)
        self.assertEqual(d.reglage_a_ecrire, Reglage(200))
        self.assertEqual(d.memoire["k"], {"teinte": 200, "chemin": "/x.png", "extraite": 120})
        self.assertNotIn("extraite", mem["k"])

    def test_extraite_connue_ni_relue(self):
        """La teinte extraite rangée, même 0, n'est pas extraite de nouveau."""
        d = decide(memoire={"k": {"teinte": 55, "chemin": "/x.png", "extraite": 0}}, extraire=illisible)
        self.assertEqual(d.extraite, 0)

    def test_extraite_de_la_proposition(self):
        d = decide(theme_change=True, proposition={"empreinte": "k", "teinte": 300}, extraire=illisible)
        self.assertEqual((d.extraite, d.memoire["k"]["extraite"]), (300, 300))

    def test_image_illisible_d_un_fond_connu(self):
        """Le réglage du fond est rendu quand même ; la teinte extraite est nulle et rien n'est ajouté à l'entrée."""
        mem = {"k": {"teinte": 200, "chemin": "/x.png"}}
        d = decide(applique={"fond": "z"}, memoire=mem, extraire=illisible)
        self.assertEqual((d.reglage_a_ecrire, d.extraite, d.memoire), (Reglage(200), None, mem))

    def test_fond_theme_sans_extraite(self):
        d = decide(cle="theme", image=None, applique={"fond": "theme"}, extraire=illisible)
        self.assertIsNone(d.extraite)
        self.assertNotIn("extraite", d.memoire["theme"])

    def test_garder_un_reglage_particulier(self):
        """« Garder » réécrit theme.json à l'identique : les trois réglages en vigueur sont rangés sous le fond."""
        theme = {**THEME, "teinte": 90, "intensite": "douce", "gris": 250}
        d = decide(theme_change=True, proposition={"empreinte": "k", "teinte": 120}, teinte=90, intensite="douce",
                   gris=250, avant=theme, maintenant=theme)
        self.assertTrue(d.effacer_proposition)
        self.assertEqual(d.memoire["k"], {"teinte": 90, "intensite": "douce", "gris": 250, "chemin": "/x.png",
                                          "extraite": 120})

    def test_bascule_avec_reglage_particulier_ne_repond_pas(self):
        theme = {**THEME, "teinte": 90, "intensite": "douce"}
        d = decide(theme_change=True, proposition={"empreinte": "k", "teinte": 120}, teinte=90, intensite="douce",
                   avant=theme, maintenant={**theme, "moment": "jour"})
        self.assertFalse(d.effacer_proposition)


class TestEtat(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.addCleanup(self.t.cleanup)
        self.ch = Chemins.depuis_env({"HOME": self.t.name})

    def test_chemins_defauts_et_xdg(self):
        self.assertEqual(self.ch.theme, Path(self.t.name, ".config/dunei/theme.json"))
        self.assertEqual(self.ch.verrou, Path(self.t.name, ".local/state/dunei/theme.verrou"))
        ch = Chemins.depuis_env({"HOME": "/h", "XDG_CONFIG_HOME": "/c", "XDG_STATE_HOME": "/s"})
        self.assertEqual((ch.bureau, ch.coque_dir, ch.teintes), (Path("/c/dunei/bureau.json"), Path("/c/dunei"),
                                                                 Path("/s/dunei/teintes.json")))

    def test_ecrire_atomique_droits_0644(self):
        # Le temporaire de mkstemp est en 0600 : le fichier écrit, neuf ou remplacé, doit rester en 0644.
        p = self.ch.theme
        ecrire_atomique(p, "a")
        self.assertEqual(stat.S_IMODE(p.stat().st_mode), 0o644)
        os.chmod(p, 0o600)
        ecrire_atomique(p, "b")
        self.assertEqual(stat.S_IMODE(p.stat().st_mode), 0o644)

    def test_ecrire_atomique_identique_false(self):
        p = self.ch.teintes
        self.assertTrue(ecrire_atomique(p, "a"))
        self.assertFalse(ecrire_atomique(p, "a"))
        self.assertTrue(ecrire_atomique(p, "b"))
        self.assertEqual(p.read_text(), "b")
        supprimer(p)
        supprimer(p)
        self.assertEqual(lire_json(p, {"d": 1}), {"d": 1})

    def test_lire_json_invalide(self):
        ecrire_atomique(self.ch.theme, "{pas du json")
        self.assertEqual(lire_json(self.ch.theme, None), None)

    def test_empreinte_change_si_inode_change(self):
        ecrire_atomique(self.ch.theme, json.dumps(THEME))
        avant = empreinte_entrees(self.ch)
        self.assertEqual(avant, empreinte_entrees(self.ch))
        p = self.ch.theme
        ino = p.stat().st_ino
        tmp = p.with_name("tmp")
        tmp.write_text(p.read_text())
        os.replace(tmp, p)
        self.assertNotEqual(ino, p.stat().st_ino)
        self.assertNotEqual(avant, empreinte_entrees(self.ch))


if __name__ == "__main__":
    unittest.main()
