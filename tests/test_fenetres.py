"""Calcul des zones de révélation des pastilles de fenêtre (L2-42) : coque/Fenetres/zones.js, éprouvé dans un vrai
Quickshell sans fenêtre par la coque d'essai coque/Fenetres/essai/. Aucune fenêtre réelle n'est lue ni touchée : les
fenêtres et les écrans sont décrits à la main, en coordonnées globales comme celles de Hyprland.
Ignoré sans session Wayland ou sans Quickshell, comme les autres tests de coque.
"""
import json
import os
import subprocess
import time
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

    def test_bande_decoupee_par_une_flottante_recente(self):
        """Une flottante plus récente qui couvre une partie de la bande haute d'une plus ancienne, sans couvrir son coin,
        n'y laisse que la partie libre : la fenêtre de devant garde tous ses pixels (L2-100 a)."""
        ancienne = fenetre("ancienne", 300, 200, flottante=True, historique=1)
        recente = fenetre("recente", 350, 100, flottante=True, historique=0)
        zones = [z for z in self.calcul("zonesFlottantes", [ancienne, recente], ECRAN, JETONS)
                 if z["adresse"] == "ancienne"]
        self.assertEqual(zones, [{"adresse": "ancienne", "x": 300, "y": 192, "largeur": 50, "hauteur": 8},
                                 {"adresse": "ancienne", "x": 292, "y": 200, "largeur": 8, "hauteur": 48}])
        self.assertEqual(self.calcul("cible", [ancienne, recente], [ECRAN], 320, 195, JETONS), "ancienne")
        self.assertEqual(self.calcul("cible", [ancienne, recente], [ECRAN], 360, 195, JETONS), "")

    def test_soustraire(self):
        bande = {"x": 0, "y": 0, "largeur": 96, "hauteur": 8}
        self.assertEqual(self.calcul("soustraire", bande, {"x": 40, "y": -10, "largeur": 10, "hauteur": 30}),
                         [{"x": 0, "y": 0, "largeur": 40, "hauteur": 8}, {"x": 50, "y": 0, "largeur": 46, "hauteur": 8}])
        self.assertEqual(self.calcul("soustraire", bande, {"x": 200, "y": 0, "largeur": 10, "hauteur": 8}), [bande])
        self.assertEqual(self.calcul("soustraire", bande, {"x": -1, "y": -1, "largeur": 100, "hauteur": 10}), [])

    def test_plein_ecran_ecarte_le_bureau(self):
        """Sous un plein écran vrai, aucune fenêtre du bureau ne garde de zone : le calque Top n'y reçoit plus le
        pointeur (éprouvé dans un Hyprland imbriqué), et ses bandes ne décriraient que des fenêtres cachées (L2-100 c)."""
        plein = fenetre("plein", 0, 0, 1536, 960, pleinEcran=2)
        flottante = fenetre("flo", 300, 200, flottante=True, historique=1)
        ailleurs = fenetre("ailleurs", 300, 200, flottante=True, bureau="2")
        second = {**ECRAN, "nom": "HDMI-A-1", "x": 1536, "bureau": "2"}
        fenetres = [plein, flottante, ailleurs]
        self.assertIs(self.calcul("eligible", flottante, [ECRAN], fenetres), False)
        self.assertEqual(self.calcul("zonesFlottantes", fenetres, ECRAN, JETONS), [])
        self.assertIs(self.calcul("eligible", ailleurs, [ECRAN, second], fenetres), True)

    def test_cache(self):
        """Un événement ne cache l'encart que s'il touche la fenêtre visée, son bureau ou son écran (L2-100 b)."""
        visee = fenetre("abc1", 8, 36)
        voisine = fenetre("def2", 800, 36)
        autre = fenetre("ghi3", 1544, 36, bureau="2")
        second = {**ECRAN, "nom": "HDMI-A-1", "x": 1536, "bureau": "2"}
        fenetres, ecrans = [visee, voisine, autre], [ECRAN, second]
        for nom, donnees, actif, attendu in (
                ("closewindow", "abc1", "", True), ("closewindow", "0xabc1", "", True),
                ("closewindow", "def2", "", False),
                ("movewindowv2", "abc1,2,2", "", True), ("movewindowv2", "def2,2,2", "", False),
                ("changefloatingmode", "abc1,1", "", True), ("changefloatingmode", "def2,1", "", False),
                ("fullscreen", "1", "def2", True), ("fullscreen", "1", "ghi3", False), ("fullscreen", "1", "", True),
                ("activespecialv2", "-98,special:accueil,eDP-1", "", True),
                ("activespecialv2", "-98,special:accueil,HDMI-A-1", "", False),
                ("workspacev2", "3,3", "", False), ("openwindow", "jkl4,1,kitty,", "", False)):
            with self.subTest(f"{nom} {donnees} {actif}"):
                self.assertIs(self.calcul("cache", nom, donnees, "abc1", fenetres, ecrans, actif), attendu)
        self.assertIs(self.calcul("cache", "workspacev2", "3,3", "disparue", fenetres, ecrans, ""), True)

    def test_agrandie_sur_le_calque(self):
        # Hyprland envoie le pointeur à une fenêtre agrandie jusque dans les gouttières : sa zone passe sur le calque.
        agrandie = fenetre("agr", 8, 36, pleinEcran=1)
        self.assertEqual(self.calcul("zonesFlottantes", [agrandie], ECRAN, JETONS),
                         [{"adresse": "agr", "x": 8, "y": 28, "largeur": 96, "hauteur": 8},
                          {"adresse": "agr", "x": 0, "y": 36, "largeur": 8, "hauteur": 48}])
        self.assertEqual(self.calcul("zonesFlottantes", [fenetre("tuile", 8, 36)], ECRAN, JETONS), [])
        self.assertEqual(self.calcul("glyphe", agrandie), "detacher")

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


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class EtatFenetresTest(EssaiCoque, unittest.TestCase):
    """Le singleton EtatFenetres, nourri d'un substitut de fenêtres et d'écrans : cible posée au survol, géométrie
    relue, délai de grâce, événements, commandes consignées au lieu d'être envoyées à Hyprland.

    Le substitut tient lieu de l'état de Hyprland : le changer ne touche pas la géométrie connue du singleton, que seul
    l'appel miseAJour relit, comme la mise à jour qui suit un refreshToplevels.
    """

    essai = ESSAI
    teintes = (55,)
    tuile = fenetre("abc1", 8, 36)
    accueil = fenetre("acc1", 8, 36, bureau="special:accueil")

    def setUp(self):
        super().setUp()
        self.installer(55)
        self.lancer(self.dir)
        self.attendre("essai : prêt")
        self.jusqua(lambda: self.appel("pret") == "true", "jetons chargés")
        self.poser([self.tuile])

    def appel(self, nom: str, *args: str) -> str:
        """Appelle une fonction IPC de la coque d'essai et rend sa sortie.

        Entrées : nom ; args, ses arguments déjà en texte. Sortie : la sortie de « qs ipc call », sans blancs autour.
        Erreurs : CalledProcessError si l'appel échoue. Dépendances : qs, lancer.
        """
        return subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "essai", nom, *args], check=True,
                              capture_output=True, text=True, timeout=DELAI).stdout.strip()

    def jusqua(self, condition, quoi: str, delai: float = DELAI) -> None:
        """Attend qu'une condition devienne vraie, ou échoue au délai.

        Entrées : condition, fonction sans argument ; quoi, ce qu'on attend (message d'échec) ; delai, en secondes.
        Sortie : aucune. Erreurs : échec du test au délai. Dépendances : aucune.
        """
        fin = time.monotonic() + delai
        while not condition():
            if time.monotonic() > fin:
                self.fail(f"délai dépassé : {quoi}")
            time.sleep(0.05)

    def poser(self, fenetres: list, relire: bool = True) -> None:
        """Pose le substitut de Hyprland, l'écran ECRAN et ces fenêtres ; le relit aussitôt si relire est vrai.

        Entrées : fenetres, descriptions de fenetre() ; relire. Sortie : aucune. Erreurs : celles d'appel.
        Dépendances : appel.
        """
        self.appel("substituer", json.dumps({"fenetres": fenetres, "ecrans": [ECRAN]}))
        if relire:
            self.appel("miseAJour")

    def etat(self) -> dict:
        """État publié par le singleton : cible, encart, glyphe, demandes de relecture et commandes consignées.

        Entrées : aucune. Sortie : le dictionnaire décodé. Erreurs : celles d'appel. Dépendances : appel.
        """
        return json.loads(self.appel("etat"))

    def test_survol_fond_pose_cible(self):
        demandes = self.etat()["demandes"]
        self.appel("survolFond", "50", "30")
        self.appel("miseAJour")
        etat = self.etat()
        self.assertEqual(etat["cible"], "abc1")
        self.assertEqual(etat["encart"], {"x": 14, "y": 42})
        self.assertEqual(etat["glyphe"], "detacher")
        self.assertGreater(etat["demandes"], demandes)

    def test_geometrie_relue_a_l_entree(self):
        self.appel("survolFond", "50", "30")
        self.assertEqual(self.etat()["encart"], {"x": 14, "y": 42})
        self.appel("quitterFond")
        self.appel("cacher")
        # Redimensionnement au clavier : Hyprland n'émet rien, seule la relecture à l'entrée voit la nouvelle place.
        self.poser([fenetre("abc1", 8, 60)], relire=False)
        demandes = self.etat()["demandes"]
        self.appel("survolFond", "50", "54")
        self.assertGreater(self.etat()["demandes"], demandes)
        self.appel("miseAJour")
        etat = self.etat()
        self.assertEqual(etat["cible"], "abc1")
        self.assertEqual(etat["encart"], {"x": 14, "y": 66})

    def test_grace_entre_zone_et_encart(self):
        self.appel("survolFond", "50", "30")
        self.appel("quitterFond")
        self.appel("survolEncart", "true")
        time.sleep(0.4)
        self.assertEqual(self.etat()["cible"], "abc1")
        self.appel("survolEncart", "false")
        self.assertEqual(self.etat()["cible"], "abc1")
        self.jusqua(lambda: self.etat()["cible"] == "", "encart caché après le délai de grâce", 1.0)

    def test_evenement_cache(self):
        self.appel("survolFond", "50", "30")
        self.assertEqual(self.etat()["cible"], "abc1")
        demandes = self.etat()["demandes"]
        self.appel("evenement", "closewindow", "zzz9")
        etat = self.etat()
        self.assertEqual(etat["cible"], "abc1")
        self.assertGreater(etat["demandes"], demandes)
        self.appel("evenement", "closewindow", "abc1")
        self.assertEqual(self.etat()["cible"], "")

    def test_changement_de_bureau(self):
        """Un changement de bureau ne cache l'encart qu'une fois la relecture faite, et seulement si le bureau de la
        fenêtre visée n'est plus affiché : celui de l'autre écran le laisse en place (L2-100 b)."""
        second = {**ECRAN, "nom": "HDMI-A-1", "x": 1536, "bureau": "2"}
        self.appel("substituer", json.dumps({"fenetres": [self.tuile], "ecrans": [ECRAN, second]}))
        self.appel("miseAJour")
        self.appel("survolFond", "50", "30")
        self.appel("evenement", "workspacev2", "3,3")
        self.appel("substituer", json.dumps({"fenetres": [self.tuile], "ecrans": [ECRAN, {**second, "bureau": "3"}]}))
        self.appel("miseAJour")
        self.assertEqual(self.etat()["cible"], "abc1")
        self.appel("evenement", "workspacev2", "4,4")
        self.appel("substituer", json.dumps({"fenetres": [self.tuile], "ecrans": [{**ECRAN, "bureau": "4"}, second]}))
        self.appel("miseAJour")
        self.assertEqual(self.etat()["cible"], "")

    def test_plein_ecran_de_la_fenetre_active(self):
        self.appel("evenement", "activewindowv2", "abc1")
        self.appel("survolFond", "50", "30")
        self.appel("evenement", "fullscreen", "1")
        self.assertEqual(self.etat()["cible"], "")

    def test_jetons_sans_valeurs_recopiees(self):
        """Les jetons manquants donnent un repli neutre, sans recopie de tokens.toml ni de motion.toml (L2-100 d)."""
        texte = (ROOT / "coque" / "Fenetres" / "EtatFenetres.qml").read_text(encoding="utf-8")
        for recopie in ("bande: 8", "haut: 96", "?? 250", "?? 12"):
            with self.subTest(recopie):
                self.assertNotIn(recopie, texte)

    def test_fermeture_cache_l_encart(self):
        self.appel("survolFond", "50", "30")
        self.appel("agir", "fermer")
        etat = self.etat()
        self.assertEqual(etat["envois"], ['hl.dsp.window.close({ window = "address:0xabc1" })'])
        self.assertEqual(etat["cible"], "")
        # Fenêtre fermée au clavier pendant que son encart est affiché : il se cache, et rien ne part.
        self.appel("survolFond", "50", "30")
        self.assertEqual(self.etat()["cible"], "abc1")
        self.poser([])
        self.assertEqual(self.etat()["cible"], "")
        self.appel("agir", "fermer")
        self.assertEqual(len(self.etat()["envois"]), 1)

    def test_agir_flottant_agrandir(self):
        self.appel("survolFond", "50", "30")
        self.appel("agir", "flottant")
        self.appel("survolFond", "50", "31")
        self.appel("agir", "agrandir")
        self.assertEqual(self.etat()["envois"], [
            'hl.dsp.window.float({ window = "address:0xabc1", action = "toggle" })',
            'hl.dsp.window.fullscreen({ window = "address:0xabc1", mode = "maximized", action = "toggle" })'])

    def test_flottante_glyphe_et_zone(self):
        self.poser([fenetre("flo1", 300, 200, flottante=True)])
        self.appel("survolZone", "flo1")
        etat = self.etat()
        self.assertEqual((etat["cible"], etat["glyphe"]), ("flo1", "tuiler"))
        self.appel("quitterZone", "flo1")
        self.jusqua(lambda: self.etat()["cible"] == "", "encart caché après la sortie de la zone", 1.0)

    def test_zone_relue_a_l_entree_seulement(self):
        """Un nouveau survol de la même zone ne relance pas de relecture : sinon la relecture recrée les zones, Qt
        renvoie un survol au délégué neuf, et la boucle tourne tant que le pointeur reste dans la bande."""
        self.poser([fenetre("flo1", 300, 200, flottante=True)])
        avant = self.etat()["demandes"]
        self.appel("survolZone", "flo1")
        self.appel("survolZone", "flo1")
        self.assertEqual(self.etat()["demandes"], avant + 1)

    def test_relecture_identique_sans_changement(self):
        """Une relecture qui rapporte la même géométrie ne réaffecte rien : les zones et leurs délégués restent."""
        avant = self.etat()["changements"]
        self.appel("miseAJour")
        self.assertEqual(self.etat()["changements"], avant)
        self.poser([fenetre("abc1", 8, 40)])
        self.assertEqual(self.etat()["changements"], avant + 1)

    def test_zone_detruite_rend_le_survol(self):
        """Un délégué de zone détruit sous le pointeur rapporte la sortie : sans elle, la zone périmée l'emporterait
        sur le fond et l'encart resterait sur l'ancienne fenêtre (relecture finale, I1)."""
        texte = (ROOT / "coque" / "Fenetres" / "CalqueZones.qml").read_text(encoding="utf-8")
        self.assertIn("Component.onDestruction: if (survol.hovered) EtatFenetres.quitterZone(modelData.adresse)", texte)

    def test_accueil_sans_encart(self):
        ecran = {**ECRAN, "bureau": "special:accueil"}
        self.appel("substituer", json.dumps({"fenetres": [self.tuile, self.accueil], "ecrans": [ecran]}))
        self.appel("miseAJour")
        self.appel("survolFond", "50", "30")
        self.assertEqual(self.etat()["cible"], "")


if __name__ == "__main__":
    unittest.main()
