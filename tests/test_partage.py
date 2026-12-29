"""Tests du partage d'écran dans la coque (L3-02).

Rôle : éprouve la logique pure de partage.js dans un vrai Quickshell, par la coque d'essai coque/Partage/essai/logique ;
puis la prise et l'état du choix (EtatPartage), avec le vrai script config/bin/dunei-partage, sans fenêtre puis avec la
scène ouverte pour de bon dans la session, sans clavier, par la coque d'essai coque/Partage/essai/fenetre. Ni le portail ni la prise de la coque de session ne sont touchés.
Entrées : aucune. Sorties : résultats unittest. Erreurs : échecs de test.
Dépendances : qs (Quickshell ≥ 0.3), hyprctl, tests.test_coque_theme (EssaiCoque), tests.test_lanceur (plein_ecran).
"""
import json
import os
import socket
import subprocess
import sys
import time
import unittest

from tests.test_coque_theme import DELAI, QS, ROOT, EssaiCoque
from tests.test_lanceur import plein_ecran

SCRIPT = ROOT / "config" / "bin" / "dunei-partage"
# Fenêtres du portail : 7 et 8 sont connues de la coque d'essai (b1 et b2), 9 ne l'est pas.
FENETRES = "".join(f"{i}[HC>]portail[HT>]titre du portail {i}[HE>]{a}[HA>]" for i, a in ((7, 0xb1), (8, 0xb2), (9, 0)))
ECRANS = "5:eDP-1:0:0:1536:960;4:DP-1:1536:0:1920:1080;"


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class LogiqueTest(EssaiCoque, unittest.TestCase):
    """La logique du partage (partage.js), appelée par l'IPC d'une coque d'essai sans fenêtre."""

    essai = ROOT / "coque" / "Partage" / "essai" / "logique"
    teintes = ()

    def setUp(self):
        """Lance la coque d'essai et attend qu'elle soit prête. Entrées, sortie : aucune. Erreurs : échec au délai.
        Dépendances : EssaiCoque."""
        super().setUp()
        self.lancer(self.dir)
        self.attendre("essai : prêt")

    def appeler(self, fonction: str, *args):
        """Appelle une fonction de partage.js. Entrées : fonction, son nom ; args, ses arguments. Sortie : la valeur
        décodée du JSON. Erreurs : échec du test si la fonction lève. Dépendances : qs, lancer."""
        sortie = subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "essai", "appeler", fonction,
                                 json.dumps({"args": list(args)})], check=True, capture_output=True, text=True,
                                timeout=DELAI).stdout.strip()
        self.assertFalse(sortie.startswith("erreur"), sortie)
        return json.loads(sortie)

    def test_lire_demande(self):
        demande = {"fenetres": [], "ecrans": [{"nom": "eDP-1", "x": 0, "y": 0, "largeur": 1536, "hauteur": 960}]}
        self.assertEqual(self.appeler("lireDemande", json.dumps(demande)), demande)
        for ligne in ("", "pas du json", "null", "3", "{}", '{"fenetres": []}', '{"fenetres": 1, "ecrans": []}'):
            with self.subTest(ligne):
                self.assertIsNone(self.appeler("lireDemande", ligne))

    def test_ordonner(self):
        """L'ordre est celui de l'historique ; titre, classe et bureau viennent de la coque, pas du portail, qui
        n'échappe pas les titres ; les inconnues ferment la liste, dans l'ordre du portail."""
        def f(id_, adresse):
            return {"id": id_, "classe": "portail", "titre": "portail", "adresse": adresse}

        def t(adresse, historique):
            return {"adresse": adresse, "classe": "c" + adresse, "titre": "t" + adresse, "bureau": "2",
                    "historique": historique}
        liste = self.appeler("ordonner", [f("1", ""), f("2", "a"), f("3", "b"), f("4", "zz")], [t("a", 5), t("b", 0)])
        self.assertEqual([(x["id"], x["titre"], x["classe"], x["bureau"], x["connue"]) for x in liste],
                         [("3", "tb", "cb", "2", True), ("2", "ta", "ca", "2", True),
                          ("1", "portail", "portail", "", False), ("4", "portail", "portail", "", False)])

    def test_reponse(self):
        zone = {"ecran": "eDP-1", "x": -3.2, "y": 10.6, "largeur": 400.4, "hauteur": 299.5}
        for genre, valeur, attendu in (("fenetres", {"id": "7"}, "window:7"), ("ecran", {"nom": "DP-1"}, "screen:DP-1"),
                                       ("zone", zone, "region:eDP-1@0,11,400,299"), ("fenetres", None, "refus"),
                                       ("fenetres", {"id": ""}, "refus"), ("ecran", {}, "refus"), ("zone", None, "refus"),
                                       ("zone", {**zone, "largeur": 0.2}, "refus"),
                                       # À l'échelle 2, bords droit et bas de l'écran 1536 × 960 : jamais au-delà.
                                       ("zone", {**zone, "x": 1035.5, "y": 659.5, "largeur": 500.5, "hauteur": 300.5},
                                        "region:eDP-1@1036,660,500,300"), ("autre", {"id": "7"}, "refus")):
            with self.subTest(genre=genre, valeur=valeur):
                self.assertEqual(self.appeler("reponse", genre, valeur), attendu)


class ServeurEssai(EssaiCoque):
    """Harnais commun : la coque d'essai sur une prise temporaire, et le vrai script dunei-partage pour client."""

    essai = ROOT / "coque" / "Partage" / "essai" / "fenetre"
    teintes = ()
    fenetre = ""  # non vide : la scène est construite

    def setUp(self):
        """Lance la coque d'essai sur une prise temporaire. Entrées, sortie : aucune. Erreurs : échec au délai.
        Dépendances : EssaiCoque, demarrer."""
        super().setUp()
        self.prise = self.dir / "dunei-partage.sock"
        self.environnement = {"DUNEI_ESSAI_PRISE": str(self.prise), "DUNEI_ESSAI_FENETRE": self.fenetre}
        self.demarrer()

    def demarrer(self):
        """Lance (ou relance) la coque et attend que sa prise réponde. Entrées, sortie : aucune. Erreurs : échec au
        délai. Dépendances : lancer, attendre, ecoute."""
        self.lancer(self.dir)
        self.attendre("essai : prêt")
        self.jusqua(self.ecoute, "prise ouverte")

    def ecoute(self) -> bool:
        """Dit si quelqu'un écoute sur la prise. Entrées : aucune. Sortie : booléen. Erreurs : aucune.
        Dépendances : socket."""
        with socket.socket(socket.AF_UNIX) as client:
            return client.connect_ex(str(self.prise)) == 0

    def appel(self, cible: str, fonction: str, *args: str) -> str:
        """Appelle une fonction IPC. Entrées : cible, « partage » ou « essai » ; fonction ; args. Sortie : texte rendu.
        Erreurs : CalledProcessError. Dépendances : qs, lancer."""
        return subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", cible, fonction, *args], check=True,
                              capture_output=True, text=True, timeout=DELAI).stdout.strip()

    def etat(self) -> dict:
        """État du partage. Entrées : aucune. Sortie : le JSON de partage.etat. Dépendances : appel."""
        return json.loads(self.appel("partage", "etat"))

    def touches(self, *noms: str):
        """Presse des touches dans l'ordre. Entrées : noms. Sortie : aucune. Dépendances : appel."""
        for nom in noms:
            self.appel("partage", "touche", nom)

    def jusqua(self, condition, message: str):
        """Attend qu'une condition soit vraie. Entrées : condition ; message, ce qui est attendu. Sortie : aucune.
        Erreurs : échec du test au délai, avec le journal. Dépendances : journal."""
        fin = time.monotonic() + DELAI
        while not condition():
            if time.monotonic() > fin:
                self.fail(f"{message} attendu :\n{self.journal()}")
            time.sleep(0.05)

    def script(self, fenetres: str = FENETRES, ecrans: str = ECRANS) -> subprocess.Popen:
        """Lance le vrai script comme le portail. Entrées : fenetres et ecrans, ses listes. Sortie : le processus. Le PATH est vidé
        du sélecteur d'origine : un repli échouerait au lieu d'ouvrir une fenêtre. Dépendances : dunei-partage."""
        env = {**os.environ, "PATH": str(self.dir), "XDG_RUNTIME_DIR": str(self.dir),
               "XDPH_WINDOW_SHARING_LIST": fenetres, "XDPH_OUTPUT_SHARING_LIST": ecrans}
        p = subprocess.Popen([sys.executable, str(SCRIPT)], env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self.addCleanup(p.communicate)
        self.addCleanup(p.kill)
        return p

    def demander(self) -> subprocess.Popen:
        """Lance une demande et attend que le choix puisse être validé. Sortie : le processus. Dépendances : script, etat."""
        p = self.script()
        self.jusqua(lambda: self.etat()["arme"], "choix armé")
        return p

    def rendu(self, p: subprocess.Popen, sortie: str, code: int = 0):
        """Vérifie la fin d'un script. Entrées : p ; sortie et code attendus. Sortie : aucune. Erreurs :
        AssertionError, TimeoutExpired. Dépendances : subprocess."""
        recu, erreur = p.communicate(timeout=DELAI)
        self.assertEqual((recu, p.returncode), (sortie, code), erreur + self.journal())
        self.assertNotIn("Traceback", erreur, "le script s'est replié ou a échoué")

    def refuse(self, p: subprocess.Popen):
        """Vérifie qu'un script est refusé. Entrée : p. Sortie : aucune. Dépendances : rendu."""
        self.rendu(p, "", 1)


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class PriseTest(ServeurEssai, unittest.TestCase):
    """La prise et l'état du choix, sans fenêtre."""

    def test_entree_partage_la_fenetre_choisie(self):
        """La plus récente des fenêtres vient en tête, quel que soit l'ordre du portail."""
        p = self.demander()
        self.assertEqual((self.etat()["onglet"], self.etat()["ids"]), ("fenetres", ["8", "7", "9"]))
        self.touches("droite", "entree")
        self.rendu(p, "[SELECTION]/window:7\n")
        etat = self.etat()
        self.assertEqual((etat["ouvert"], etat["dernier"]), (False, "Terminal"))

    def test_ecran(self):
        """Tab passe à l'onglet « Écran » ; les flèches bornent la sélection."""
        p = self.demander()
        self.touches("onglet", "droite", "droite", "droite", "entree")
        self.rendu(p, "[SELECTION]/screen:DP-1\n")
        self.assertEqual(self.etat()["dernier"], "DP-1")

    def test_onglets_en_boucle(self):
        self.demander()
        vus = []
        for touche in ("onglet", "onglet", "onglet", "ongletInverse"):
            self.touches(touche)
            vus.append(self.etat()["onglet"])
        self.assertEqual(vus, ["ecran", "zone", "fenetres", "zone"])

    def test_sans_fenetre_ouverture_sur_ecran(self):
        self.script("")
        self.jusqua(lambda: self.etat()["ouvert"], "choix ouvert")
        self.assertEqual(self.etat()["onglet"], "ecran")

    def test_echap_refuse(self):
        p = self.demander()
        self.touches("echap")
        self.refuse(p)
        self.assertEqual(self.etat()["dernier"], "")

    def test_script_tue(self):
        self.demander().kill()
        self.jusqua(lambda: not self.etat()["ouvert"], "choix refermé")
        p = self.demander()
        self.touches("entree")
        self.rendu(p, "[SELECTION]/window:8\n")

    def test_seconde_demande_refusee(self):
        p = self.demander()
        self.refuse(self.script())
        self.assertTrue(self.etat()["ouvert"])
        self.touches("entree")
        self.rendu(p, "[SELECTION]/window:8\n")

    def test_verrou(self):
        """Verrouiller pendant le choix refuse ; une demande sous le verrou est refusée aussitôt."""
        p = self.demander()
        self.appel("essai", "verrouiller", "true")
        self.refuse(p)
        self.refuse(self.script())
        self.assertFalse(self.etat()["ouvert"])

    def test_fenetre_fermee_avant_l_envoi(self):
        p = self.demander()
        self.appel("essai", "injecter", json.dumps({"fenetres": []}))
        self.touches("entree")
        self.refuse(p)

    def test_ecran_debranche_avant_l_envoi(self):
        """Un écran parti refuse, qu'il soit choisi en entier ou qu'une zone y soit tracée."""
        p = self.demander()
        self.touches("onglet")
        self.appel("essai", "debrancher", "false")
        self.touches("entree")
        self.refuse(p)
        p = self.vers_la_zone()
        self.tracer()
        self.refuse(p)

    def test_autorisation_en_cours(self):
        """Une demande d'autorisation ouverte n'est pas annulée : c'est le partage qui est refusé."""
        self.appel("essai", "couvrir", "eDP-1")
        self.refuse(self.script())
        self.assertFalse(self.etat()["ouvert"])
        self.appel("essai", "couvrir", "")
        self.demander()

    def test_coque_tuee_puis_relancee(self):
        """Une coque tuée pendant un choix vaut un refus ; la suivante rouvre la même prise."""
        p = self.demander()
        self.arreter()
        self.refuse(p)
        self.assertTrue(self.prise.exists(), "l'essai suppose une prise abandonnée")
        self.demarrer()
        p = self.demander()
        self.touches("entree")
        self.rendu(p, "[SELECTION]/window:8\n")

    def test_rechargement(self):
        """Un rechargement à chaud refuse le choix en cours et rouvre la prise, plusieurs fois de suite."""
        for _ in range(2):
            p = self.demander()
            avant = self.journal().count("essai : prêt")
            self.appel("essai", "recharger")
            self.refuse(p)
            self.jusqua(lambda: self.journal().count("essai : prêt") > avant, "coque rechargée")
            # La prise est rouverte une seconde après, et l'IPC répond « Not ready » jusqu'à environ 1,6 s.
            self.jusqua(lambda: self.appel("partage", "etat").startswith("{"), "IPC de nouveau prête")
            self.assertTrue(self.ecoute(), self.journal())
        p = self.demander()
        self.touches("entree")
        self.rendu(p, "[SELECTION]/window:8\n")

    def vers_la_zone(self) -> subprocess.Popen:
        """Ouvre un choix, passe à l'onglet « Zone » et valide : le tracé commence. Entrées : aucune. Sortie : le
        processus du script, sans réponse. Erreurs : échec au délai. Dépendances : demander, touches, appel."""
        p = self.demander()
        self.touches("ongletInverse", "entree")
        self.jusqua(lambda: self.appel("capture", "etat") == "zone", "tracé ouvert")
        self.assertFalse(self.etat()["ouvert"])
        self.assertIsNone(p.poll(), "réponse partie avant le tracé")
        return p

    def tracer(self, ecran: str = "eDP-1"):
        """Trace la zone de 400 × 300 en (100, 100). Entrée : ecran. Sortie : aucune. Dépendances : appel."""
        self.appel("essai", "appuyer", ecran, "100", "100")
        self.appel("essai", "glisser", "500", "400")
        self.appel("essai", "relacher")

    def test_zone(self):
        """La zone tracée est rendue en pixels logiques ; une nouvelle demande est ensuite servie."""
        p = self.vers_la_zone()
        self.tracer()
        self.rendu(p, "[SELECTION]/region:eDP-1@100,100,400,300\n")
        self.assertEqual((self.etat()["dernier"], self.appel("capture", "etat")), ("Zone de l’écran", ""))
        p = self.demander()
        self.touches("entree")
        self.rendu(p, "[SELECTION]/window:8\n")

    def test_zone_abandonnee(self):
        """Échap, Print, SHIFT + Print, le verrou ou un refus pendant le tracé refusent et referment le calque."""
        for cible, *geste in (("capture", "annuler"), ("capture", "zone"), ("capture", "fenetre"),
                              ("partage", "refuser"), ("essai", "verrouiller", "true")):
            with self.subTest(geste=geste):
                p = self.vers_la_zone()
                self.appel(cible, *geste)
                self.refuse(p)
                self.assertEqual(self.appel("capture", "etat"), "")

    def test_script_tue_pendant_le_trace(self):
        """Le portail relancé pendant le tracé referme le calque ; une seconde demande, elle, est refusée sans le fermer."""
        p = self.vers_la_zone()
        self.refuse(self.script())
        self.assertEqual(self.appel("capture", "etat"), "zone")
        p.kill()
        self.jusqua(lambda: self.appel("capture", "etat") == "", "calque refermé")
        self.demander()

    def test_ligne_illisible(self):
        with socket.socket(socket.AF_UNIX) as client:
            client.settimeout(DELAI)
            client.connect(str(self.prise))
            client.sendall(b"pas du json\n")
            lignes = client.makefile("rb")
            self.assertEqual([lignes.readline(), lignes.readline()], [b"accuse\n", b"refus\n"])
        self.assertFalse(self.etat()["ouvert"])
        self.demander()


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class SceneTest(ServeurEssai, unittest.TestCase):
    """La scène de choix, ouverte brièvement dans la session, sans clavier ni pointeur."""

    teintes = (55,)
    fenetre = "1"

    def setUp(self):
        """Pose les jetons avant le lancement. Entrées, sortie : aucune. Erreurs : test sauté si la fenêtre active est
        en plein écran. Dépendances : plein_ecran, ServeurEssai."""
        if plein_ecran():
            self.skipTest("fenêtre active en plein écran : la scène ne doit pas la couvrir")
        super().setUp()

    def demarrer(self):
        """Pose les jetons, lance la coque et attend le thème. Entrées, sortie : aucune. Erreurs : échec au délai.
        Dépendances : installer, ServeurEssai.demarrer."""
        self.installer(55)
        super().demarrer()
        self.jusqua(lambda: self.appel("essai", "pret") == "true", "jetons chargés")

    def cadre(self) -> dict:
        """État affiché. Entrées : aucune. Sortie : le JSON de essai.cadre. Dépendances : appel."""
        return json.loads(self.appel("essai", "cadre"))

    def calque(self) -> bool:
        """Dit si le calque de la scène est présent. Sortie : booléen. Dépendances : hyprctl."""
        return "dunei-attention-partage" in subprocess.run(["hyprctl", "layers"], capture_output=True, text=True,
                                                           timeout=DELAI).stdout

    def test_choix_rendu_au_retrait_du_calque(self):
        """La réponse ne part qu'une fois le calque retiré : la première image partagée ne montre pas le choix."""
        p = self.demander()
        self.assertTrue(self.calque())
        self.touches("entree")
        self.assertIsNone(p.poll(), "réponse partie avant le retrait")
        self.rendu(p, "[SELECTION]/window:8\n")
        self.assertFalse(self.calque())
        self.assertEqual(self.etat()["dernier"], "DuneI — Firefox")

    def test_aucun_geste_hatif(self):
        """Une frappe ou un clic destiné à l'application, quand le choix s'ouvre ou quand il paraît, ne partage rien."""
        self.appel("essai", "hatif")
        p = self.demander()
        self.assertIn("essai : frappe hâtive", self.journal())
        self.assertIn("essai : geste hâtif", self.journal())
        self.assertTrue(self.etat()["ouvert"])
        self.assertIsNone(p.poll())

    def test_demande_pendant_la_sortie(self):
        """Une demande reçue pendant le fondu de sortie attend sa fin : délai d'affichage et garde s'y appliquent aussi."""
        p = self.demander()
        self.touches("echap")
        self.refuse(p)
        p, vus = self.script(), []
        self.jusqua(lambda: vus.append(self.etat()) or vus[-1]["arme"], "choix armé")
        self.assertTrue(any(e["ouvert"] and not e["montre"] for e in vus), "rouvert sans délai d'affichage")
        self.touches("entree")
        self.rendu(p, "[SELECTION]/window:8\n")

    def test_calque_ferme_par_le_compositeur(self):
        """L'écran du choix est débranché : la demande est refusée, et la suivante est servie."""
        p = self.demander()
        self.appel("essai", "fermer")
        self.refuse(p)
        self.demander()

    def test_disparu_pendant_le_fondu(self):
        """Une fenêtre fermée entre la validation et le retrait du calque n'est pas partagée."""
        p = self.demander()
        self.appel("essai", "debrancher", "true")
        self.refuse(p)

    def test_clics(self):
        """Un clic sur un onglet le montre en fondu ; un clic sur une vignette la partage."""
        p = self.demander()
        self.assertEqual(self.cadre()["ecrans"]["largeurs"], [224, 249])
        self.appel("essai", "cliquer", "onglets", "1")
        self.jusqua(lambda: (self.cadre()["fenetres"]["opacite"], self.cadre()["ecrans"]["opacite"]) == (0, 1), "fondu posé")
        self.appel("essai", "cliquer", "ecrans", "1")
        self.rendu(p, "[SELECTION]/screen:DP-1\n")

    def test_zone(self):
        """Le vrai calque, sans clavier ni pointeur : un clic sur l'onglet l'ouvre au retrait de la scène, et il rend la
        zone une fois effacé."""
        nom = json.loads(subprocess.run(["hyprctl", "monitors", "-j"], capture_output=True, text=True, timeout=DELAI).stdout)[0]["name"]
        p = self.demander()
        self.appel("essai", "cliquer", "onglets", "2")
        self.jusqua(lambda: self.appel("capture", "etat") == "zone", "tracé ouvert")
        self.assertFalse(self.calque(), "calque ouvert sous la scène : l'image figée la montrerait")
        time.sleep(0.5)  # le temps que l'image figée arrive et que le voile paraisse
        self.appel("essai", "appuyer", nom, "100", "100")
        self.appel("essai", "glisser", "500", "400")
        self.appel("essai", "relacher")
        self.rendu(p, f"[SELECTION]/region:{nom}@100,100,400,300\n")
        self.assertNotRegex(self.journal(), "effacé à temps|TypeError|ReferenceError")

    def test_icone_de_l_application(self):
        """La légende porte l'icône de l'application, même si les entrées de bureau arrivent après l'ouverture."""
        self.demander()
        self.jusqua(lambda: "firefox" in self.cadre()["icone"], "icône de Firefox")

    def test_clic_sur_le_voile(self):
        p = self.demander()
        self.appel("essai", "voile")
        self.refuse(p)

    def test_image_de_l_ecran_prise_avant_l_affichage(self):
        """L'écran réel est capturé dès l'ouverture, avant que l'onglet « Écran » soit montré."""
        nom = json.loads(subprocess.run(["hyprctl", "monitors", "-j"], capture_output=True, text=True, timeout=DELAI).stdout)[0]["name"]
        self.script("", f"{len(nom)}:{nom}:0:0:1536:960;")
        self.jusqua(lambda: self.etat()["montre"], "choix montré")
        self.assertEqual(self.cadre()["ecrans"]["capturees"], [True])

    def test_autre_attention(self):
        """Une autre attention qui s'ouvre refuse, même entre la validation et le retrait du calque."""
        for valider in ("false", "true"):
            with self.subTest(valider=valider):
                p = self.demander()
                self.appel("essai", "attention", valider)
                self.refuse(p)


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class TemoinTest(EssaiCoque, unittest.TestCase):
    """L'indicateur de la barre et son popover, offscreen, sur de faux nœuds PipeWire."""

    essai = ROOT / "coque" / "Partage" / "essai" / "temoin"
    teintes = (55,)
    environnement = {"QT_QPA_PLATFORM": "offscreen"}
    PORTAIL = "xdg-desktop-portal-hyprland"

    def setUp(self):
        """Lance la coque d'essai. Entrées, sortie : aucune. Erreurs : échec au délai. Dépendances : EssaiCoque."""
        super().setUp()
        self.installer(55)
        self.lancer(self.dir)
        self.attendre("essai : prêt")

    def appel(self, fonction: str, *args: str) -> str:
        """Appelle l'IPC de la coque d'essai. Entrées : fonction ; args. Sortie : texte. Erreurs : CalledProcessError."""
        return subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "essai", fonction, *args], check=True,
                              capture_output=True, text=True, timeout=DELAI).stdout.strip()

    def noeuds(self, *ids: int, autres: tuple = ()):
        """Pose les nœuds. Entrées : ids, ceux du portail ; autres, des [id, nom, genre]. Sortie : aucune."""
        self.appel("noeuds", json.dumps({"n": [[i, self.PORTAIL, "VideoSource"] for i in ids] + list(autres)}))

    def jusqua(self, condition, message: str) -> list:
        """Lit l'état jusqu'à ce que condition(état) soit vraie. Sortie : les états vus. Erreurs : échec au délai."""
        vus, fin = [], time.monotonic() + DELAI
        while True:
            vus.append(json.loads(self.appel("etat")))
            if condition(vus[-1]):
                return vus
            if time.monotonic() > fin:
                self.fail(f"{message} attendu, vu {vus[-1]}\n{self.journal()}")

    def ouvrir(self, *ids: int):
        """Pose des partages et ouvre le popover. Entrée : ids. Sortie : aucune. Dépendances : noeuds, appel, jusqua."""
        self.noeuds(*ids)
        self.jusqua(lambda e: e["presence"] == 1, "témoin posé")
        self.appel("cliquer")
        self.jusqua(lambda e: e["popover"] and len(e["lignes"]) == len(ids), "popover ouvert")

    def test_absent_sans_partage(self):
        """Ni le son ni la caméra n'allument le témoin."""
        self.noeuds(autres=([5, "alsa_output", "AudioSink"], [6, "v4l2_input", "VideoSource"], [7, self.PORTAIL, "AudioSink"]))
        e = json.loads(self.appel("etat"))
        self.assertEqual((e["partages"], e["visible"], e["presence"], e["icone"]), ([], False, 0, ""))

    def test_parait_et_disparait_en_fondu(self):
        self.noeuds(41)
        vus = self.jusqua(lambda e: e["presence"] == 1, "témoin posé")
        self.assertTrue(any(0 < e["presence"] < 1 for e in vus), "apparition sans fondu")
        self.assertEqual((vus[-1]["icone"], vus[-1]["partages"]), ("screen-shared", [{"id": 41, "libelle": "Écran partagé"}]))
        self.noeuds()
        vus = self.jusqua(lambda e: not e["visible"], "témoin absent")
        self.assertTrue(any(0 < e["presence"] < 1 for e in vus), "disparition sans fondu")

    def test_libelle_du_choix(self):
        """Le partage qui suit un choix en prend le libellé et le garde ; le suivant, sans choix, n'en hérite pas."""
        self.appel("accorder", "journal — Code")
        self.noeuds(41)
        self.noeuds(41, 52, autres=([9, "x", "AudioSink"],))
        self.assertEqual(json.loads(self.appel("etat"))["partages"],
                         [{"id": 41, "libelle": "journal — Code"}, {"id": 52, "libelle": "Écran partagé"}])

    def test_deux_partages(self):
        """Deux lignes, dans l'ordre ; arrêter la première ne vise qu'elle, et sa ligne se replie sans saut."""
        self.ouvrir(41, 52)
        [*_, e] = self.jusqua(lambda e: all(l["opacite"] == 1 for l in e["lignes"]), "lignes posées")
        a, b = e["lignes"]
        self.assertEqual((a["titre"], a["libelle"], a["y"], b["y"]), ("Partage en cours", "Écran partagé", 0, a["hauteur"]))
        self.assertGreater(a["hauteur"], 0)
        self.appel("arreter", "0")
        self.assertEqual(json.loads(self.appel("etat"))["lances"], [["pw-cli", "destroy", "41"]])
        self.noeuds(52)
        vus = self.jusqua(lambda v: len(v["lignes"]) == 1, "ligne repliée")
        self.assertTrue(any(0 < v["lignes"][0]["hauteur"] < a["hauteur"] for v in vus), "ligne retirée d'un coup")
        self.assertTrue(vus[-1]["popover"])
        self.assertAlmostEqual(vus[-1]["hauteur"], e["hauteur"] - a["hauteur"], delta=0.5)

    def test_partage_ajoute_popover_ouvert(self):
        self.ouvrir(41)
        self.noeuds(41, 52)
        vus = self.jusqua(lambda e: len(e["lignes"]) == 2 and e["lignes"][1]["opacite"] == 1, "seconde ligne")
        self.assertTrue(any(len(v["lignes"]) == 2 and 0 < v["lignes"][1]["opacite"] < 1 for v in vus), "arrivée sans fondu")

    def test_identifiant_repris_pendant_le_repli(self):
        """Un nouveau partage qui reprend l'identifiant d'une ligne en train de se replier a sa propre ligne."""
        self.ouvrir(41, 52)
        self.jusqua(lambda e: all(l["opacite"] == 1 for l in e["lignes"]), "lignes posées")
        self.appel("reprendre")
        self.jusqua(lambda e: len(e["lignes"]) == 2 and all(l["opacite"] == 1 for l in e["lignes"]), "deux lignes posées")
        self.appel("arreter", "1")
        self.assertEqual(json.loads(self.appel("etat"))["lances"], [["pw-cli", "destroy", "41"]])

    def test_dernier_partage_ferme(self):
        """Le dernier partage terminé ferme le popover, sans vider son contenu pendant le fondu ; un nouveau repart à neuf."""
        self.ouvrir(41)
        self.noeuds()
        [*_, e] = self.jusqua(lambda e: not e["popover"], "popover fermé")
        self.assertEqual((e["temoin"], len(e["lignes"])), (False, 1))
        self.appel("arreter", "0")
        self.assertEqual(json.loads(self.appel("etat"))["lances"], [], "un partage terminé ne s'arrête plus")
        self.ouvrir(60)
        self.appel("arreter", "0")
        self.assertEqual(json.loads(self.appel("etat"))["lances"], [["pw-cli", "destroy", "60"]])
        self.assertNotRegex(self.journal(), r"TypeError|ReferenceError|Cannot read|Unable to assign|Binding loop")


if __name__ == "__main__":
    unittest.main()
