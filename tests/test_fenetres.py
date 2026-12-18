"""Calcul des zones de révélation des pastilles de fenêtre (L2-42) : coque/Fenetres/zones.js, éprouvé dans un vrai
Quickshell sans fenêtre par la coque d'essai coque/Fenetres/essai/. Aucune fenêtre réelle n'est lue ni touchée : les
fenêtres et les écrans sont décrits à la main, en coordonnées globales comme celles de Hyprland.
Ignoré sans session Wayland ou sans Quickshell, comme les autres tests de coque.
"""
import json
import os
import subprocess
import unittest

from tests.test_coque_theme import DELAI, QS, ROOT, EssaiCoque

ESSAI = ROOT / "coque" / "Fenetres" / "essai"
# Jetons d'essai : la section [encart] de tokens.toml, et le retrait du premier disque (space.scale[2]).
JETONS = {"bande": 8, "haut": 96, "gauche": 48, "marge": 6, "retrait": 12}
ECRAN = {"nom": "eDP-1", "x": 0, "y": 0, "largeur": 1536, "hauteur": 960, "bureau": "1"}


def fenetre(adresse: str, x: int, y: int, largeur: int = 438, hauteur: int = 476, **autres) -> dict:
    """Décrit une fenêtre comme EtatFenetres la remet à zones.js.

    Entrées : adresse ; x, y, largeur, hauteur — géométrie globale ; autres — champs à remplacer (flottante,
    pleinEcran, classe, bureau, historique).
    Sortie : le dictionnaire complet, tuile du bureau « 1 » par défaut. Erreurs : aucune. Dépendances : aucune.
    """
    return {"adresse": adresse, "x": x, "y": y, "largeur": largeur, "hauteur": hauteur, "flottante": False,
            "pleinEcran": 0, "classe": "kitty", "bureau": "1", "historique": 0, **autres}


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class EssaiFenetres(EssaiCoque, unittest.TestCase):
    """Appelle chaque fonction de zones.js par l'IPC de la coque d'essai des fenêtres."""

    essai = ESSAI
    teintes = (55,)

    def setUp(self):
        super().setUp()
        self.lancer(self.dir)
        self.attendre("essai : prêt")

    def calcul(self, nom: str, *args):
        """Appelle une fonction de zones.js et rend sa valeur décodée du JSON.

        Entrées : nom — fonction exportée par zones.js ; args — ses arguments, transmis dans {"args": [...]}.
        Sortie : la valeur retournée, ou la chaîne « erreur : <message> » si la fonction lève.
        Erreurs : CalledProcessError si l'appel IPC échoue. Dépendances : qs, lancer.
        """
        sortie = subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "essai", "calcul", nom,
                                 json.dumps({"args": list(args)})], check=True, capture_output=True, text=True,
                                timeout=DELAI).stdout.strip()
        return sortie if sortie.startswith("erreur") else json.loads(sortie)

    def test_eligible_exclusions(self):
        ecrans = [ECRAN]
        for nom, f in (("coque", fenetre("a", 8, 36, classe="org.quickshell")),
                       ("plein écran vrai", fenetre("a", 8, 36, pleinEcran=2)),
                       ("accueil", fenetre("a", 8, 36, bureau="special:accueil")),
                       ("bureau non affiché", fenetre("a", 8, 36, bureau="2"))):
            with self.subTest(nom):
                self.assertIs(self.calcul("eligible", f, ecrans), False)
        self.assertIs(self.calcul("eligible", fenetre("a", 8, 36, pleinEcran=1), ecrans), True)

    def test_zones_tuile(self):
        self.assertEqual(self.calcul("zones", fenetre("a", 8, 36), JETONS),
                         [{"x": 8, "y": 28, "largeur": 96, "hauteur": 8}, {"x": 0, "y": 36, "largeur": 8, "hauteur": 48}])

    def test_zones_second_ecran(self):
        second = {**ECRAN, "nom": "HDMI-A-1", "x": 1536, "bureau": "2"}
        f = fenetre("b", 1544, 36, flottante=True, bureau="2")
        zones = self.calcul("zonesFlottantes", [f], second, JETONS)
        self.assertEqual(zones[0], {"adresse": "b", "x": 8, "y": 28, "largeur": 96, "hauteur": 8})
        self.assertEqual(self.calcul("encart", f, second, JETONS), {"x": 14, "y": 42})

    def test_flottante_couverte_sans_zone(self):
        ancienne = fenetre("ancienne", 300, 200, flottante=True, historique=1)
        recente = fenetre("recente", 200, 100, flottante=True, historique=0)
        zones = self.calcul("zonesFlottantes", [ancienne, recente], ECRAN, JETONS)
        self.assertEqual({z["adresse"] for z in zones}, {"recente"})

    def test_cible_priorite_flottante(self):
        tuile = fenetre("tuile", 8, 36, largeur=760, hauteur=916)
        flottante = fenetre("flottante", 60, 36, flottante=True, historique=1)
        self.assertEqual(self.calcul("cible", [tuile, flottante], [ECRAN], 70, 30, JETONS), "flottante")

    def test_cible_hors_zone(self):
        tuile = fenetre("tuile", 8, 36)
        self.assertEqual(self.calcul("cible", [tuile], [ECRAN], 50, 30, JETONS), "tuile")
        self.assertEqual(self.calcul("cible", [tuile], [ECRAN], 50, 27, JETONS), "")
        self.assertEqual(self.calcul("cible", [tuile], [ECRAN], 104, 30, JETONS), "")

    def test_glyphe(self):
        self.assertEqual(self.calcul("glyphe", fenetre("a", 0, 0, flottante=True)), "tuiler")
        self.assertEqual(self.calcul("glyphe", fenetre("a", 0, 0)), "detacher")


if __name__ == "__main__":
    unittest.main()
