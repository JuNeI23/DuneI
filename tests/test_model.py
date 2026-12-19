"""Modèle résolu — l'accent, le sur-accent et les sémantiques suivent les tokens explicites."""

import unittest
from pathlib import Path

from dunei_theme.color import to_hex
from dunei_theme.checks import check, mesures
from dunei_theme.model import defaut, load, resolve, theme_data, themes

ROOT = Path(__file__).resolve().parent.parent
HUES = (0, 55, 200, 265)


class ModelTest(unittest.TestCase):
    """Contrats du moteur de thème, vérifiés sur plusieurs teintes."""

    @classmethod
    def setUpClass(cls):
        cls.data = load(ROOT / "tokens.toml")
        cls.steps = cls.data["lightness"]["steps"]
        cls.models = {h: resolve(cls.data, h) for h in HUES}

    def test_themes_conformes(self):
        """Chaque thème, à chaque teinte de référence, passe tous les contrôles (planchers et ordre compris)."""
        for f, m in themes(self.data):
            for h in HUES:
                with self.subTest(famille=f, moment=m, hue=h):
                    self.assertEqual(check(resolve(theme_data(self.data, f, m), h)), [])

    # Planchers qui diffèrent légitimement de la base, par moment, chacun consigné : sans cette liste blanche, une
    # surcharge de meta glissée dans un autre thème abaisserait la règle de la bible sans que rien ne le voie.
    DEROGATIONS = {
        "jour": {
            "knob-off": "le knob blanc sur la piste éteinte grise du jour : la nuit, sur fond sombre, mesure Lc 98 (D83)",
            "on-accent-muted": "accent muet du jour validé à 0,78 par Nicolas : état inactif volontairement atténué (D83)",
        },
    }

    def test_seuils_de_la_bible(self):
        """Chaque thème garde la cible, le plancher absolu et les planchers de la base ; seules les dérogations
        listées ci-dessus, propres à un moment, peuvent s'en écarter (celle du jour thématisé, D84, est tombée avec
        lui, D102)."""
        base = self.data["meta"]
        for f, m in themes(self.data):
            meta = theme_data(self.data, f, m)["meta"]
            with self.subTest(famille=f, moment=m):
                self.assertEqual(meta["contrast_target_body"], base["contrast_target_body"])
                self.assertEqual(meta["contrast_floor"], base["contrast_floor"])
                permis = set(self.DEROGATIONS.get(m, {}))
                ecarts = {k for k in base["planchers"] if meta["planchers"].get(k) != base["planchers"][k]}
                self.assertLessEqual(ecarts, permis, "plancher abaissé hors dérogation consignée")
                self.assertEqual(set(meta["planchers"]), set(base["planchers"]))

    def test_profil_de_mauvaise_longueur(self):
        """Un neutral_profile qui n'a pas autant de facteurs que d'échelons est refusé, jamais tronqué."""
        data = {**self.data, "lightness": {**self.data["lightness"], "neutral_profile": [1.0, 1.0]}}
        with self.assertRaises(ValueError):
            resolve(data, 55)

    def test_accent_steps(self):
        acc = self.data["accent"]
        for h, m in self.models.items():
            with self.subTest(hue=h):
                self.assertEqual(m["accent"].l, self.steps[acc["fill_step"]])
                self.assertEqual(m["accent_standalone"].l, self.steps[acc["standalone_step"]])
                self.assertEqual(m["accent"].h, h)

    def test_accent_independent_of_categorical(self):
        data = {**self.data, "categorical": {**self.data["categorical"], "lightness_step": 2}}
        self.assertEqual(resolve(data, 55)["accent"], self.models[55]["accent"])

    def test_on_accent_matches_tokens(self):
        acc = self.data["accent"]
        for h, m in self.models.items():
            with self.subTest(hue=h):
                self.assertEqual((m["on_accent"].l, m["on_accent"].c), (acc["on_lightness"], acc["on_chroma"]))

    def test_semantic_not_capped(self):
        for h, m in self.models.items():
            for name, col in m["semantic"].items():
                with self.subTest(hue=h, role=name):
                    self.assertEqual(tuple(col), tuple(self.data["semantic"][name][k] for k in "lch"))

    def test_lightness_invariant_across_hues(self):
        ref = [c.l for c in self.models[HUES[0]]["ramp"]]
        self.assertEqual(ref, self.steps)
        for h, m in self.models.items():
            with self.subTest(hue=h):
                self.assertEqual([c.l for c in m["ramp"]], ref)
                self.assertEqual([c.l for c in m["categorical"]], [c.l for c in self.models[HUES[0]]["categorical"]])
                self.assertEqual(m["accent"].l, self.models[HUES[0]]["accent"].l)

    def test_elevation_reads_tokens(self):
        for name, lvl in self.data["elevation"].items():
            with self.subTest(level=name):
                self.assertEqual(self.models[55]["elevation"][name], self.models[55]["ramp"][lvl["step"]])

    def test_nuit_thematisee_identique(self):
        for h in HUES:
            ref, got = resolve(self.data, h), resolve(theme_data(self.data, "thematisee", "nuit"), h)
            for cle in ("ramp", "roles", "elevation", "accent", "accent_standalone", "accent_discret",
                        "on_accent", "categorical", "semantic"):
                with self.subTest(hue=h, cle=cle):
                    self.assertEqual(got[cle], ref[cle])

    def test_accent_discret(self):
        """L'accent discret garde la teinte de l'accent, avec 0,6 fois sa chroma et la luminosité de [accent]."""
        for h in HUES:
            m = self.models[h]
            with self.subTest(hue=h):
                self.assertEqual(m["accent_discret"].l, self.data["accent"]["discret_lightness"])
                self.assertAlmostEqual(m["accent_discret"].c, m["accent"].c * 0.6)
                self.assertEqual(m["accent_discret"].h, m["accent"].h)

    def test_themes_et_defaut(self):
        """Vérifie les trois thèmes composables (le jour thématisé est retiré, D102) et le défaut."""
        self.assertEqual(themes(self.data), [("thematisee", "nuit"), ("dominante", "nuit"), ("dominante", "jour")])
        self.assertEqual(defaut(self.data), ("thematisee", "nuit"))

    def test_theme_retire(self):
        """Vérifie qu'un couple de [theme] exclus n'est ni composé ni composable, même nommé directement."""
        with self.assertRaisesRegex(KeyError, "thème retiré : thematisee/jour"):
            theme_data(self.data, "thematisee", "jour")
        data = {**self.data, "theme": {**self.data["theme"], "exclus": []}}
        self.assertIn(("thematisee", "jour"), themes(data))

    def _jour(self, famille, h=55):
        """Modèle résolu du jour pour une famille, à une teinte."""
        return resolve(theme_data(self.data, famille, "jour"), h)

    def test_jour_monte_vers_le_blanc(self):
        e = self._jour("dominante")["elevation"]
        self.assertTrue(e["e0"].l < e["e1"].l < e["e2"].l < e["e3"].l)
        self.assertEqual((e["e3"].l, e["e3"].c), (1.0, 0))

    def test_jour_controle_blanc(self):
        self.assertEqual(self._jour("dominante")["roles"]["control-raised"].l, 1.0)

    def test_knob_jour(self):
        k = self._jour("dominante")["knob"]
        self.assertEqual((k.l, k.c), (1.0, 0))

    def test_semantiques_par_moment(self):
        nuit = resolve(theme_data(self.data, "thematisee", "nuit"), 55)["semantic"]
        for f, h in (("dominante", 55), ("dominante", 200)):
            jour = self._jour(f, h)["semantic"]
            for k, c in nuit.items():
                with self.subTest(famille=f, hue=h, k=k):
                    self.assertAlmostEqual(jour[k].h, c.h, places=6)
                    self.assertAlmostEqual(jour[k].c, c.c, places=6)
                    self.assertLess(jour[k].l, c.l)

    def test_dominante_neutres(self):
        m = resolve(theme_data(self.data, "dominante", "nuit"), 55)
        self.assertTrue(all(c.c == 0 for c in m["ramp"]))
        self.assertEqual(m["accent"], self.models[55]["accent"])

    def test_palette_des_pages(self):
        """La palette catégorielle porte sept teintes (L2-66, L2-52) : les cinq premières sont inchangées, la sixième, décalée de
        -30 degrés, vaut #ee857e la nuit et #a03f3c le jour (famille dominante, teinte 55)."""
        attendu = {"nuit": ["#e69052", "#c1a637", "#66be7b", "#01bbda", "#e783ac", "#ee857e", "#d18ad5"],
                   "jour": ["#974c00", "#766200", "#137738", "#006f83", "#9a3e67", "#a03f3c", "#87458b"]}
        for moment, hexes in attendu.items():
            with self.subTest(moment=moment):
                cat = resolve(theme_data(self.data, "dominante", moment), 55)["categorical"]
                self.assertEqual([to_hex(c) for c in cat], hexes)

    def test_fusion_profonde(self):
        data = {"a": {"x": 1, "y": 2}, "moments": {"m": {"a": {"x": 3}}}, "familles": {"f": {}}}
        self.assertEqual(theme_data(data, "f", "m")["a"], {"x": 3, "y": 2})
        self.assertEqual(data["a"], {"x": 1, "y": 2})

    def test_fusion_croisee(self):
        """Vérifie l'ordre base, moment, famille, famille × moment ; la table croisée ne vaut que pour son moment
        et ne se fusionne pas dans [moments]."""
        data = {"a": {"x": 1, "y": 1, "z": 1}, "moments": {"m": {"a": {"x": 2, "y": 2}}, "n": {}},
                "familles": {"f": {"a": {"y": 3}, "moments": {"m": {"a": {"y": 5, "z": 4}}}}}}
        self.assertEqual(theme_data(data, "f", "m")["a"], {"x": 2, "y": 5, "z": 4})
        self.assertEqual(theme_data(data, "f", "n")["a"], {"x": 1, "y": 3, "z": 1})
        self.assertEqual(theme_data(data, "f", "m")["moments"], data["moments"])
        data["familles"]["f"]["moments"]["aube"] = {}
        with self.assertRaisesRegex(KeyError, "moment inconnu : aube"):
            theme_data(data, "f", "n")

    def test_dominante_nuit_plus_sombre(self):
        """Vérifie que la dominante de nuit descend ses surfaces et son contrôle de 0,03 (border-subtle, au même échelon
        que le contrôle, les suit) sans toucher aux textes."""
        th, do = (resolve(theme_data(self.data, f, "nuit"), 55)["roles"] for f in ("thematisee", "dominante"))
        for r in th:
            with self.subTest(role=r):
                ecart = 0.03 if r.startswith("surface-") or r in ("control-raised", "control-off", "border-subtle") else 0
                self.assertAlmostEqual(do[r].l, th[r].l - ecart, places=6)

    def test_jour_dominant_neutre(self):
        """Vérifie que la dominante de jour reste strictement neutre à chaque teinte de référence."""
        for h in HUES:
            with self.subTest(hue=h):
                self.assertTrue(all(c.c == 0 for c in self._jour("dominante", h)["ramp"]))

    def test_piste_eteinte(self):
        """Vérifie le rôle control-off : à la nuit, la piste éteinte d'aujourd'hui sur un panneau (surface-raised) ;
        au jour, un gris clair tranché à l'écran par Nicolas (L 0,80 à 0,90) sur lequel le knob blanc se détache
        (|Lc| ≥ 15)."""
        for f in ("thematisee", "dominante"):
            nuit = resolve(theme_data(self.data, f, "nuit"), 55)
            with self.subTest(famille=f):
                self.assertEqual(nuit["roles"]["control-off"], nuit["roles"]["surface-raised"])
                for h in HUES if f == "dominante" else ():
                    jour = self._jour(f, h)
                    self.assertTrue(0.80 <= jour["roles"]["control-off"].l <= 0.90)
                    self.assertEqual(check(jour), [])
                    self.assertGreaterEqual(mesures(jour)["knob-off"], 15)

    def test_piste_du_jour_composee(self):
        """Vérifie que, le jour, control-off est text-primary à controls.off_fill_opacity posé sur surface-raised (le
        gris plein d'aujourd'hui, #dbdbdb, à toutes les teintes), et que la nuit garde l'échelon de son rôle."""
        for h in HUES:
            with self.subTest(hue=h):
                self.assertEqual(to_hex(self._jour("dominante", h)["roles"]["control-off"]), "#dbdbdb")
                # Le rôle suit l'opacité : à 0,24, le gris de la pression d'aujourd'hui.
                donnees = theme_data(self.data, "dominante", "jour")
                donnees["controls"] = {**donnees["controls"], "off_fill_opacity": 0.24}
                self.assertEqual(to_hex(resolve(donnees, h)["roles"]["control-off"]), "#cacaca")
                nuit = resolve(theme_data(self.data, "thematisee", "nuit"), h)
                self.assertEqual(nuit["roles"]["control-off"], nuit["roles"]["surface-raised"])

    def test_theme_inconnu(self):
        with self.assertRaisesRegex(KeyError, "famille inconnue : verre"):
            theme_data(self.data, "verre", "nuit")
        with self.assertRaisesRegex(KeyError, "moment inconnu : aube"):
            theme_data(self.data, "thematisee", "aube")

    def test_knob_nuit(self):
        for famille in ("thematisee", "dominante"):
            m = resolve(theme_data(self.data, famille, "nuit"), 55)
            with self.subTest(famille=famille):
                self.assertEqual(m["knob"], m["roles"]["text-emphasis"])


if __name__ == "__main__":
    unittest.main()
