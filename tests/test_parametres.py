"""Application Paramètres — logique pure de recherche.js, éprouvée dans un vrai Quickshell sans fenêtre, et
coquille (fenêtre, barre latérale, conteneur de page), éprouvée dans une coque offscreen.

Ignoré sans session Wayland ou sans Quickshell (comme les autres tests de coque) : le JavaScript tourne dans le
moteur de Quickshell, jamais dans un interpréteur de substitution.
"""

import json
import os
import shutil
import subprocess
import time
import unittest

from PIL import Image

from tests.test_coque_theme import DELAI, QS, ROOT, EssaiCoque
from tests.test_ecrans import DEUX, FAUX
from tests.test_luminosite import FAUX_BUSCTL, vers_brut

ESSAI = ROOT / "coque" / "Parametres" / "essai"
# Index factice : deux réglages de la page Wi-Fi, dont un qui exige un réseau joint, et un de la page VPN.
INDEX = [
    {"page": "wifi", "chemin": ["wifi", "masque"], "libelle": "Réseau masqué", "motsCles": ["caché", "SSID"], "exige": ""},
    {"page": "wifi", "chemin": ["wifi", "details", "ip"], "libelle": "Adresse IP", "motsCles": ["IPv4", "réseau local"],
     "exige": "joint"},
    {"page": "vpn", "chemin": ["vpn", "demarrage"], "libelle": "Connexion au démarrage", "motsCles": ["automatique"],
     "exige": ""},
]


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class RechercheTest(EssaiCoque, unittest.TestCase):
    """Appelle chaque fonction de recherche.js par l'IPC de la coque d'essai des paramètres."""

    essai = ESSAI
    teintes = ()

    def setUp(self):
        super().setUp()
        self.lancer(self.dir)
        self.attendre("parametres : prêt")

    def appeler(self, fonction: str, *args):
        """Appelle une fonction de recherche.js et rend sa valeur décodée.

        Entrées : fonction — nom exporté par recherche.js ; args — ses arguments, transmis en JSON dans
        {"args": [...]} (un tableau nu serait déformé par la ligne de commande de qs ipc).
        Sortie : la valeur retournée (décodée du JSON), ou la chaîne « erreur : <message> » si elle lève.
        Erreurs : CalledProcessError si l'appel IPC échoue. Dépendances : qs, lancer.
        """
        sortie = subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "parametres", "appeler", fonction,
                                 json.dumps({"args": list(args)})], check=True, capture_output=True, text=True,
                                timeout=DELAI).stdout.strip()
        return sortie if sortie.startswith("erreur") else json.loads(sortie)

    def test_recherche_sans_accent(self):
        self.assertEqual(self.appeler("normaliser", "Réseau MASQUÉ"), "reseau masque")
        self.assertEqual(self.appeler("chercher", INDEX, "reseau", []),
                         [{"page": "wifi", "chemin": ["wifi", "masque"], "libelle": "Réseau masqué"}])
        self.assertEqual([r["libelle"] for r in self.appeler("chercher", INDEX, "DÉMARRAGE", [])], ["Connexion au démarrage"])

    def test_recherche_mot_cle(self):
        self.assertEqual([r["libelle"] for r in self.appeler("chercher", INDEX, "ssid", [])], ["Réseau masqué"])
        self.assertEqual([r["libelle"] for r in self.appeler("chercher", INDEX, "cache", [])], ["Réseau masqué"])
        self.assertEqual(self.appeler("chercher", INDEX, "bluetooth", ["joint"]), [])

    def test_cible_absente_non_proposee(self):
        self.assertEqual(self.appeler("chercher", INDEX, "adresse", []), [])
        self.assertEqual(self.appeler("chercher", INDEX, "adresse", ["joint"]),
                         [{"page": "wifi", "chemin": ["wifi", "details", "ip"], "libelle": "Adresse IP"}])
        # L'ordre de l'index est conservé : « réseau » est un libellé puis un mot-clé.
        self.assertEqual([r["libelle"] for r in self.appeler("chercher", INDEX, "réseau", ["joint"])],
                         ["Réseau masqué", "Adresse IP"])

    def test_terme_vide(self):
        self.assertEqual(self.appeler("chercher", INDEX, "", ["joint"]), [])
        self.assertEqual(self.appeler("chercher", INDEX, "  ", ["joint"]), [])


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class CoquilleTest(EssaiCoque, unittest.TestCase):
    """La coquille de l'application Paramètres, ouverte dans une coque offscreen sur ses pages provisoires.

    La fenêtre s'ouvre et se ferme par l'IPC réelle (cible « parametres ») ; la cible « essai » du banc lit son état
    et y joue les gestes de l'utilisateur (saisie, molette, touches).
    """

    essai = ESSAI / "fenetre"
    teintes = (55,)
    # La page Écran lance un faux busctl : la coque tourne dans son propre groupe, tué en entier à l'arrêt.
    groupe = True
    # Sous offscreen, Qt Quick Controls n'active pas le survol par défaut, que la session active.
    environnement = {"QT_QPA_PLATFORM": "offscreen", "QT_QUICK_CONTROLS_HOVER_ENABLED": "1"}

    def setUp(self):
        super().setUp()
        self.installer(55)
        self.lancer(self.dir)
        self.attendre("essai : prêt")
        jetons = self.vue(55)
        self.entree = jetons["reglages"]["entryHeight"]
        self.pas = json.loads((self.dir / "motion.json").read_text(encoding="utf-8"))["wheel"]["step"]

    def ipc(self, cible: str, fonction: str, *args: str) -> str:
        """Appelle une fonction IPC de la coque d'essai.

        Entrées : cible (« parametres » ou « essai »), fonction, args (chaînes). Sortie : la sortie standard.
        Erreurs : CalledProcessError si l'appel échoue. Dépendances : qs, lancer.
        """
        return subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", cible, fonction, *args],
                              check=True, capture_output=True, text=True, timeout=DELAI).stdout.strip()

    def etat(self) -> dict:
        """État de la coquille, décodé (voir la fonction etat du banc). Dépendances : ipc."""
        return json.loads(self.ipc("essai", "etat"))

    def jusqua(self, condition, message: str = "") -> dict:
        """Attend qu'une condition sur l'état devienne vraie.

        Entrées : condition, fonction(état) → bool ; message, ajouté à l'échec. Sortie : l'état qui la vérifie.
        Erreurs : échec du test au délai, avec l'état et le journal. Dépendances : etat.
        """
        fin = time.monotonic() + DELAI
        while time.monotonic() < fin:
            e = self.etat()
            if condition(e):
                return e
            time.sleep(0.05)
        self.fail(f"{message}\n{e}\n{self.journal()}")

    def ouvrir(self, page: str = "") -> dict:
        """Ouvre l'application par l'IPC réelle et attend sa fenêtre. Entrée : page, vide pour la dernière vue.
        Sortie : l'état, fenêtre construite. Dépendances : ipc, jusqua."""
        self.ipc("parametres", "ouvrir", page)
        return self.jusqua(lambda e: e["fenetre"] and e["chargees"], "fenêtre construite")

    def tearDown(self):
        # Aucune erreur de liaison ni de type ne doit paraître au journal du banc.
        journal = self.journal() if self.proc else ""
        super().tearDown()
        for motif in ("TypeError", "ReferenceError", "is not a type", "Unable to assign", "Binding loop"):
            self.assertNotIn(motif, journal)

    def test_registre_wifi(self):
        # Le registre nomme la vraie page Wi-Fi (le banc la remplace par une page factice pour ne pas lire le réseau
        # de la machine) et déclare son index : l'interrupteur, le réseau joint et ses tuiles, qui exigent un réseau
        # joint, les réseaux enregistrés et le réseau masqué.
        notifications, son, ecran, apparence, wifi, filaire, vpn = json.loads(self.ipc("essai", "registre"))
        self.assertTrue(wifi["composant"].endswith("/Reseau/PageWifi.qml"), wifi["composant"])
        self.assertTrue((ROOT / "coque" / "Reseau" / "PageWifi.qml").is_file())
        self.assertEqual([(e["chemin"], e["exige"]) for e in wifi["index"]], [
            (["wifi", "radio"], ""), (["wifi", "joint"], "joint"), (["wifi", "joint", "ip"], "joint"),
            (["wifi", "joint", "routeur"], "joint"), (["wifi", "joint", "depuis"], "joint"),
            (["wifi", "enregistres"], ""), (["wifi", "masque"], "")])
        self.assertTrue(all(e["page"] == "wifi" and e["libelle"] and e["motsCles"] for e in wifi["index"]))
        # Filaire et VPN nomment les vraies pages du module Reseau, avec leurs ancres.
        self.assertTrue(filaire["composant"].endswith("/Reseau/PageFilaire.qml") and vpn["composant"].endswith("/Reseau/PageVpn.qml"))
        self.assertEqual([e["chemin"] for e in filaire["index"] + vpn["index"]],
                         [["filaire", "ethernet"], ["filaire", "profils"], ["vpn", "connexions"]])
        # La page Notifications (L2-67) déclare « ne pas déranger », le son (L2-68) et les applications retirées.
        self.assertTrue(notifications["composant"].endswith("/Notifications/PageNotifications.qml"))
        self.assertTrue((ROOT / "coque" / "Notifications" / "PageNotifications.qml").is_file())
        self.assertEqual([e["chemin"] for e in notifications["index"]],
                         [["notifications", "ne-pas-deranger"], ["notifications", "son"], ["notifications", "retirees"]])
        self.assertTrue(all(e["page"] == "notifications" and e["libelle"] and e["motsCles"] and e["exige"] == ""
                            for e in notifications["index"]))
        # La page Écran (L2-29) vit dans le module Luminosite et déclare la disposition et les réglages des écrans
        # (L2-102), la luminosité et le clavier ; la disposition et Identifier exigent plusieurs écrans.
        self.assertTrue(ecran["composant"].endswith("/Luminosite/PageEcran.qml"), ecran["composant"])
        self.assertEqual([(e["chemin"][1], e["libelle"], e["exige"]) for e in ecran["index"]], [
            ("disposition", "Disposition", "ecrans-plusieurs"), ("identifier", "Identifier", "ecrans-plusieurs"),
            ("resolution", "Résolution", ""), ("frequence", "Fréquence", ""), ("echelle", "Échelle", ""),
            ("rotation", "Rotation", ""), ("luminosite", "Luminosité", "ecran"),
            ("clavier", "Rétroéclairage du clavier", "clavier")])
        self.assertTrue(all(e["page"] == "ecran" and e["chemin"][0] == "ecran" and e["motsCles"] for e in ecran["index"]))

    def test_registre_son(self):
        # La page Son (L2-66) vit dans le module Audio, dans le groupe « Système » entre Notifications et Écran, à la
        # sixième teinte de la palette catégorielle ; son index déclare le volume et les sorties (proposés seulement
        # quand une sortie existe : le volume mène dans la section Sortie), le micro (seulement quand une entrée existe)
        # et les applications.
        pages = json.loads(self.ipc("essai", "registre"))
        self.assertEqual([p["id"] for p in pages], ["notifications", "son", "ecran", "apparence", "wifi", "filaire", "vpn"])
        son = pages[1]
        self.assertEqual((son["groupe"], son["libelle"], son["glyphe"], son["teinte"]),
                         ("Système", "Son", "audio-volume-high", 5))
        self.assertTrue(son["composant"].endswith("/Audio/PageSon.qml"), son["composant"])
        self.assertTrue((ROOT / "coque" / "Audio" / "PageSon.qml").is_file())
        self.assertEqual([(e["chemin"], e["exige"]) for e in son["index"]], [
            (["son", "volume"], "sortie"), (["son", "sortie"], "sortie"), (["son", "micro"], "micro"),
            (["son", "applications"], "")])
        self.assertTrue(all(e["page"] == "son" and e["libelle"] and e["motsCles"] for e in son["index"]))

    def test_registre_apparence(self):
        # La page Apparence (L2-52) ferme le groupe « Système », après Écran, à la septième teinte de la palette.
        page = json.loads(self.ipc("essai", "registre"))[3]
        self.assertEqual((page["groupe"], page["libelle"], page["glyphe"], page["teinte"]),
                         ("Système", "Apparence", "preferences-desktop-theme", 6))
        self.assertTrue(page["composant"].endswith("/Apparence/PageApparence.qml"), page["composant"])
        self.assertEqual([e["chemin"][1] for e in page["index"]], ["theme", "nuit", "fond", "accent", "intensite", "gris", "barre", "mouvement"])
        self.assertTrue(all(e["page"] == "apparence" and e["libelle"] and e["motsCles"] for e in page["index"]))

    def test_recherche_mixeur(self):
        # « mixeur » trouve les applications de la page Son, et elles seules.
        self.ouvrir("vpn")
        self.ipc("essai", "saisir", "mixeur")
        self.assertEqual(self.etat()["resultats"], [{"libelle": "Applications", "origine": "Son"}])

    def test_recherche_ne_pas_deranger(self):
        self.ouvrir("vpn")
        self.ipc("essai", "saisir", "deranger")
        self.assertEqual(self.etat()["resultats"], [{"libelle": "Ne pas déranger", "origine": "Notifications"}])
        self.ipc("essai", "saisir", "remettre")
        self.assertEqual(self.etat()["resultats"], [{"libelle": "Applications retirées", "origine": "Notifications"}])

    def sysfs(self, clavier: bool = True) -> None:
        """Pose le faux sysfs et le faux busctl de la page Écran dans le dossier de la coque d'essai, que le banc donne
        pour racines à EtatLuminosite : un écran ecran0 à 50 % perçus et, si clavier est vrai, un clavier
        clavier::kbd_backlight de maximum 2 au niveau 1. Le repérage a lieu à l'ouverture de la page.
        Entrée : clavier. Sortie : aucune. Erreurs : OSError. Dépendances : FAUX_BUSCTL, vers_brut (test_luminosite).
        """
        fichiers = {"backlight/ecran0/max_brightness": 65535, "backlight/ecran0/brightness": vers_brut(50)}
        if clavier:
            fichiers |= {"leds/clavier::kbd_backlight/max_brightness": 2, "leds/clavier::kbd_backlight/brightness": 1}
        for chemin, valeur in fichiers.items():
            (self.dir / chemin).parent.mkdir(parents=True, exist_ok=True)
            (self.dir / chemin).write_text(f"{valeur}\n", encoding="utf-8")
        busctl = self.dir / "busctl"
        busctl.write_text(FAUX_BUSCTL, encoding="utf-8")
        busctl.chmod(0o755)

    def ecran(self) -> dict:
        """État de la page Écran ouverte (voir la fonction ecran du banc), décodé. Dépendances : ipc."""
        return json.loads(self.ipc("essai", "ecran"))

    def test_ouvrir_page_ecran(self):
        # La page Écran, repérée à son ouverture, montre une jauge de luminosité non cliquable à 50 % et trois onglets
        # pour le clavier, celui du niveau courant coché ; choisir un onglet écrit le niveau du clavier.
        self.sysfs()
        self.ouvrir("ecran")
        e = self.jusqua(lambda e: e["page"] == "ecran" and "ecran" in e["chargees"], "page Écran construite")
        fin = time.monotonic() + DELAI
        while not (p := self.ecran())["libelles"] and time.monotonic() < fin:
            time.sleep(0.05)
        self.assertEqual((p["jauge"], p["iconeCliquable"], round(p["valeur"])), (True, False, 50))
        self.assertEqual((p["libelles"], p["coche"], p["clavier"]), (["Éteint", "Bas", "Haut"], 1, True))
        # Le segment se montre coché, ce que son rang seul ne dit pas (L2-102).
        self.assertEqual(p["marques"], ["Bas"])
        self.ipc("essai", "cocherClavier", "2")
        fin = time.monotonic() + DELAI
        while (self.dir / "leds/clavier::kbd_backlight/brightness").read_text().strip() != "2" and time.monotonic() < fin:
            time.sleep(0.05)
        self.assertEqual((self.dir / "leds/clavier::kbd_backlight/brightness").read_text().strip(), "2")

    def test_page_ecran_sans_clavier(self):
        # Sans rétroéclairage de clavier (racine des LEDs vide), la page montre la jauge, aucun onglet ni section
        # Clavier, et aucune erreur au journal (vérifiée par tearDown).
        self.sysfs(clavier=False)
        self.ouvrir("ecran")
        self.jusqua(lambda e: "ecran" in e["chargees"], "page Écran construite")
        fin = time.monotonic() + DELAI
        while not (p := self.ecran())["jauge"] and time.monotonic() < fin:
            time.sleep(0.05)
        self.assertEqual((p["jauge"], p["libelles"], p["clavier"]), (True, [], False))

    def test_jauge_luminosite_sans_plaque(self):
        # Recette de L2-97 : la plaque de la zone débordait de la jauge ; elle disparaît, comme dans les popovers
        # (D199). Au survol, la zone ne prend pas le curseur et rien ne déborde ; au clavier, la jauge se marque
        # elle-même, sa partie remplie passant à l'accent pressé, et l'icône garde le texte de l'état, quel que soit
        # l'ordre des gestes.
        self.sysfs()
        self.ouvrir("ecran")
        self.jusqua(lambda e: "ecran" in e["chargees"], "page Écran construite")
        fin = time.monotonic() + DELAI
        while not self.ecran()["jauge"] and time.monotonic() < fin:
            time.sleep(0.05)
        for modes in (("survol", "clavier"), ("clavier", "survol")):
            for mode in modes:
                self.ipc("essai", "marqueJauge", "rien")
                signe = "survol" if mode == "survol" else "marquee"
                fin = time.monotonic() + DELAI
                while True:
                    m = json.loads(self.ipc("essai", "marqueJauge", mode))
                    if (m[signe] and m["icone"] == m["neutre"]) or time.monotonic() > fin:
                        break
                    time.sleep(0.05)
                self.assertTrue(m["marquePropre"])
                self.assertEqual((m["zone"], m["plaque"], m["marquee"]), (False, 0, mode == "clavier"), mode)
                self.assertEqual(m["icone"], m["neutre"], mode)
            self.ipc("essai", "marqueJauge", "rien")

    def test_recherche_retroeclairage(self):
        # « clavier » trouve le rétroéclairage du clavier, sur la page Écran, une fois le clavier repéré.
        self.sysfs()
        self.ipc("essai", "reperer")
        self.jusqua(lambda e: "clavier" in json.loads(self.ipc("essai", "presents")), "clavier déclaré")
        self.ouvrir("vpn")
        self.ipc("essai", "saisir", "clavier")
        self.assertEqual(self.etat()["resultats"], [{"libelle": "Rétroéclairage du clavier", "origine": "Écran"}])

    def test_recherche_suit_le_materiel(self):
        # L2-88 : sans écran ni clavier réglables, la recherche ne propose ni la luminosité ni le rétroéclairage ; le
        # matériel repéré (branchement à chaud), les deux sont déclarés aux Paramètres et proposés ; le clavier retiré,
        # seule la luminosité reste.
        self.ouvrir("vpn")
        self.assertFalse({"ecran", "clavier"} & set(json.loads(self.ipc("essai", "presents"))))
        for terme in ("luminosite", "clavier"):
            self.ipc("essai", "saisir", terme)
            self.assertEqual(self.etat()["resultats"], [], terme)
        self.sysfs()
        self.ipc("essai", "reperer")
        self.jusqua(lambda e: {"ecran", "clavier"} <= set(json.loads(self.ipc("essai", "presents"))), "matériel déclaré")
        self.ipc("essai", "saisir", "luminosite")
        self.assertEqual(self.etat()["resultats"], [{"libelle": "Luminosité", "origine": "Écran"}])
        shutil.rmtree(self.dir / "leds")
        self.ipc("essai", "reperer")
        self.jusqua(lambda e: "clavier" not in json.loads(self.ipc("essai", "presents")), "clavier retiré")
        self.ipc("essai", "saisir", "clavier")
        self.assertEqual(self.etat()["resultats"], [])

    def test_carte_clavier_disparait_au_ressort(self):
        # L2-88, D296 : le clavier retiré page ouverte, sa carte ne disparaît pas d'un saut : sa hauteur passe par des
        # valeurs intermédiaires, puis la carte est cachée et ne prend plus de place.
        self.sysfs()
        self.ouvrir("ecran")
        self.jusqua(lambda e: "ecran" in e["chargees"], "page Écran construite")
        fin = time.monotonic() + DELAI
        while not ((p := self.ecran())["clavier"] and p["progressionClavier"] == 1) and time.monotonic() < fin:
            time.sleep(0.05)
        self.assertEqual((p["clavier"], p["progressionClavier"]), (True, 1))
        plein = p["hauteurClavier"]
        shutil.rmtree(self.dir / "leds")
        self.ipc("essai", "reperer")
        vues = []
        fin = time.monotonic() + DELAI
        while (p := self.ecran())["clavier"] and time.monotonic() < fin:
            vues.append(p["hauteurClavier"])
        self.assertEqual((p["clavier"], p["hauteurClavier"]), (False, 0))
        self.assertTrue(any(0 < h < plein for h in vues), vues)

    def test_attend_le_repli_du_popover(self):
        # D174 : demandée depuis un popover, la fenêtre n'est construite qu'une fois ce popover replié ; une fois
        # ouverte, un popover qui s'ouvre ne la détruit pas.
        self.ipc("essai", "deployer", "1")
        self.ipc("parametres", "ouvrir", "wifi")
        time.sleep(0.4)
        e = self.etat()
        self.assertEqual((e["ouverte"], e["fenetre"]), (True, False))
        self.ipc("essai", "deployer", "0")
        self.jusqua(lambda e: e["fenetre"], "fenêtre construite après le repli")
        self.ipc("essai", "deployer", "1")
        time.sleep(0.3)
        self.assertTrue(self.etat()["fenetre"])

    def test_montrer_ouvre(self):
        """« montrer » rouvre l'application fermée sur la dernière page vue ; ouverte, elle la laisse en place (L2-32)."""
        self.ouvrir("vpn")
        self.ipc("parametres", "fermer")
        self.jusqua(lambda e: not e["ouverte"] and not e["fenetre"], "application fermée")
        self.ipc("parametres", "montrer")
        e = self.jusqua(lambda e: e["fenetre"] and e["chargees"], "fenêtre reconstruite")
        self.assertEqual((e["ouverte"], e["page"]), (True, "vpn"))
        self.ipc("parametres", "montrer")
        self.assertEqual((self.etat()["ouverte"], self.etat()["page"]), (True, "vpn"))

    def test_ouvrir_page(self):
        e = self.etat()
        # Notifications est la page par défaut, la plus légère, et le groupe « Système » vient en tête (D328).
        self.assertEqual((e["ouverte"], e["fenetre"], e["page"]), (False, False, "notifications"))
        e = self.ouvrir("vpn")
        self.assertEqual((e["ouverte"], e["page"], e["titre"]), (True, "vpn", "Paramètres"))
        # Seule la page affichée est construite ; les autres le sont à leur première visite, puis gardées.
        self.assertEqual(e["chargees"], ["vpn"])
        self.assertEqual(e["entrees"], ["Notifications", "Son", "Écran", "Apparence", "Wi-Fi", "Filaire", "VPN"])
        self.assertEqual(e["groupes"], ["Système", "Réseau"])
        self.ipc("parametres", "ouvrir", "wifi")
        e = self.jusqua(lambda e: e["page"] == "wifi" and len(e["chargees"]) == 2, "seconde page construite")
        self.assertEqual(e["chargees"], ["wifi", "vpn"])
        # Une page inconnue laisse la page courante.
        self.ipc("parametres", "ouvrir", "inconnue")
        self.assertEqual(self.etat()["page"], "wifi")

    def test_derniere_page(self):
        self.assertEqual(self.ouvrir()["page"], "notifications")
        self.ipc("parametres", "ouvrir", "filaire")
        self.ipc("parametres", "fermer")
        self.jusqua(lambda e: not e["fenetre"], "fenêtre détruite")
        self.assertEqual(self.ouvrir()["page"], "filaire")

    def test_fermer_detruit(self):
        self.ouvrir("wifi")
        self.ipc("parametres", "fermer")
        e = self.jusqua(lambda e: not e["fenetre"], "fenêtre détruite")
        self.assertFalse(e["ouverte"])
        # Fermer une application déjà fermée ne fait rien.
        self.ipc("parametres", "fermer")
        self.assertEqual((self.etat()["ouverte"], self.etat()["fenetre"]), (False, False))

    def test_plaque_suit_la_page(self):
        e = self.ouvrir("wifi")
        ys = e["ys"]
        # Les entrées du groupe « Réseau » sont aux rangs 4, 5 et 6, sous le groupe « Système » (D328, L2-66, L2-52).
        self.assertEqual([ys[5] - ys[4], ys[6] - ys[5]], [self.entree, self.entree])
        # Sous charge, la plaque peut ne pas être encore posée au premier relevé : on attend sa première pose.
        e = self.jusqua(lambda e: e["plaque"]["hauteur"] == self.entree, "plaque posée")
        self.assertEqual((e["plaque"]["y"], e["plaque"]["hauteur"], e["gras"]), (ys[4], self.entree, "Wi-Fi"))
        self.ipc("parametres", "ouvrir", "vpn")
        # La plaque vise aussitôt la nouvelle entrée, puis la rejoint par son ressort.
        e = self.etat()
        self.assertEqual((e["plaque"]["cible"], e["gras"]), (ys[6], "VPN"))
        self.jusqua(lambda e: e["plaque"]["y"] == ys[6], "plaque arrivée")
        # Les flèches du clavier changent de page, comme une barre latérale de macOS.
        self.ipc("essai", "touche", "haut")
        e = self.jusqua(lambda e: e["page"] == "filaire", "page suivie au clavier")
        self.assertEqual(e["plaque"]["cible"], ys[5])

    def test_page_courante_sans_ombre(self):
        # La page courante est marquée par la seule plaque de la liste, au fond neutre, sans ombre (D195).
        e = self.ouvrir("filaire")
        c = e["curseur"]
        self.assertEqual(c["ombres"], 0)
        self.assertEqual((c["pages"]["courant"], c["pages"]["dedans"], c["pages"]["teinte"]), (5, False, c["neutre"]))

    def test_barre_laterale_un_curseur(self):
        # Le survol d'une autre entrée y porte la plaque d'accent, sans ouvrir sa page.
        self.ouvrir("filaire")
        self.ipc("essai", "survoler", "3")
        e = self.jusqua(lambda e: e["curseur"]["pages"]["courant"] == 3, "plaque sur l'entrée survolée")
        p = e["curseur"]["pages"]
        self.assertEqual((p["dedans"], e["page"]), (True, "filaire"))
        self.assertNotEqual(p["teinte"], e["curseur"]["neutre"])
        # Le pointeur sorti de la liste, la plaque revient, neutre, à la page courante, et non à la dernière survolée.
        self.ipc("essai", "survoler", "-1")
        e = self.jusqua(lambda e: e["curseur"]["pages"]["courant"] == 5, "plaque rendue à la page courante")
        self.assertEqual((e["curseur"]["pages"]["dedans"], e["curseur"]["pages"]["teinte"]),
                         (False, e["curseur"]["neutre"]))
        # Au clavier, la flèche ouvre la page voisine, qui porte la plaque d'accent.
        self.ipc("essai", "touche", "haut")
        e = self.jusqua(lambda e: e["page"] == "wifi", "page suivie au clavier")
        self.assertEqual((e["curseur"]["pages"]["courant"], e["curseur"]["pages"]["dedans"]), (4, True))
        # Après le clavier, le survol déplace encore le curseur seul : il n'ouvre aucune page.
        self.ipc("essai", "survoler", "0")
        e = self.jusqua(lambda e: e["curseur"]["pages"]["courant"] == 0, "plaque sur l'entrée survolée")
        time.sleep(0.2)
        self.assertEqual(self.etat()["page"], "wifi")
        self.ipc("essai", "survoler", "-1")
        e = self.jusqua(lambda e: e["curseur"]["pages"]["courant"] == 4, "plaque rendue à la page courante")
        self.assertEqual((e["page"], e["curseur"]["pages"]["dedans"]), ("wifi", False))

    def test_resultat_retenu_porte_le_curseur(self):
        # Le résultat qu'Entrée ouvrirait porte la plaque d'accent, comme au lanceur.
        self.ouvrir("vpn")
        self.ipc("essai", "saisir", "reseau")
        e = self.etat()
        self.assertGreaterEqual(len(e["resultats"]), 2)
        r = e["curseur"]["resultats"]
        self.assertEqual((r["courant"], r["dedans"]), (0, True))
        self.assertNotEqual(r["teinte"], e["curseur"]["neutre"])
        self.ipc("essai", "touche", "bas")
        e = self.jusqua(lambda e: e["curseur"]["resultats"]["courant"] == 1, "résultat suivant")
        self.assertTrue(e["curseur"]["resultats"]["dedans"])
        # Le pointeur qui survole puis quitte un résultat laisse le curseur au résultat courant.
        self.ipc("essai", "survoler", "0")
        self.jusqua(lambda e: e["curseur"]["resultats"]["courant"] == 0, "résultat survolé")
        self.ipc("essai", "survoler", "-1")
        time.sleep(0.2)
        r = self.etat()["curseur"]["resultats"]
        self.assertEqual((r["courant"], r["dedans"]), (0, True))

    def test_recherche_filtre_et_ouvre(self):
        self.ouvrir("vpn")
        self.ipc("essai", "saisir", "masque")
        e = self.etat()
        self.assertEqual(e["resultats"], [{"libelle": "Réseau masqué", "origine": "Wi-Fi"}])
        self.assertFalse(e["entreesVisibles"])
        # Un mot-clé, sans accent, trouve le même réglage ; un terme inconnu ne rend rien.
        self.ipc("essai", "saisir", "cache")
        self.assertEqual([r["libelle"] for r in self.etat()["resultats"]], ["Réseau masqué"])
        self.ipc("essai", "saisir", "bluetooth")
        self.assertEqual(self.etat()["resultats"], [])
        # Échap vide le champ et rend la liste des pages.
        self.ipc("essai", "touche", "echap")
        e = self.etat()
        self.assertEqual((e["champ"], e["entreesVisibles"], e["fenetre"]), ("", True, True))
        # Entrée ouvre le premier résultat : la page, puis le réglage, vers lequel elle défile et qu'elle met en évidence.
        self.ipc("essai", "saisir", "masque")
        self.ipc("essai", "touche", "entree")
        e = self.jusqua(lambda e: e["page"] == "wifi" and e["evidence"] == "masque", "réglage atteint")
        self.assertEqual((e["champ"], e["entreesVisibles"], e["chemin"]), ("", True, []))
        self.assertGreater(e["defilement"]["cible"], 0)
        self.jusqua(lambda e: e["defilement"]["y"] == e["defilement"]["cible"], "défilement arrivé")
        self.jusqua(lambda e: e["evidence"] == "", "évidence éteinte")
        # Un résultat qui vit dans une sous-page l'ouvre.
        self.ipc("essai", "saisir", "enregistres")
        self.ipc("essai", "activer", "0")
        e = self.jusqua(lambda e: e["niveau"] == 1, "sous-page ouverte")
        self.assertEqual(e["retour"], "‹ Wi-Fi")

    def test_molette_cible(self):
        self.ouvrir("wifi")
        # La hauteur de la page n'est connue qu'une fois sa carte mise en page.
        maxi = self.jusqua(lambda e: e["defilement"]["max"] > 3 * self.pas and
                           e["defilement"]["max"] == self.etat()["defilement"]["max"], "page mise en page")["defilement"]["max"]
        # Un cran de souris vise un pas plus loin, rejoint par l'animation.
        self.ipc("essai", "molette", "-120", "0")
        self.assertEqual(self.etat()["defilement"]["cible"], self.pas)
        self.ipc("essai", "molette", "-120", "0")
        self.assertEqual(self.etat()["defilement"]["cible"], 2 * self.pas)
        self.jusqua(lambda e: e["defilement"]["y"] == 2 * self.pas, "cible rejointe")
        # La cible est bornée en haut comme en bas.
        for _ in range(4):
            self.ipc("essai", "molette", "120", "0")
        self.assertEqual(self.etat()["defilement"]["cible"], 0)
        for _ in range(int(maxi / self.pas) + 3):
            self.ipc("essai", "molette", "-120", "0")
        self.assertEqual(self.etat()["defilement"]["cible"], maxi)
        self.jusqua(lambda e: e["defilement"]["y"] == maxi, "bas de page")
        # Le pavé tactile suit le doigt au pixel, sans animation.
        self.ipc("essai", "molette", "0", "37")
        e = self.etat()
        self.assertEqual((e["defilement"]["y"], e["defilement"]["anime"]), (maxi - 37, False))

    def test_temoin_barre_laterale(self):
        """Le témoin de défilement de la liste des pages (L2-33) : il ne prend jamais le pointeur, reste caché tant que
        les pages tiennent dans la barre latérale, et s'allume quand douze pages de plus la font dépasser."""
        t = self.ouvrir("wifi")["temoin"]
        self.assertIsNotNone(t)
        self.assertEqual((t["saisie"], t["souris"], t["utile"]), (False, False, False))
        self.ipc("essai", "allonger", "12")
        t = self.jusqua(lambda e: e["temoin"]["utile"], "témoin utile")["temoin"]
        self.assertEqual((t["saisie"], t["souris"], t["active"]), (False, False, True))

    def test_molette_barre_laterale(self):
        """La liste des pages, quand elle dépasse la barre latérale, défile à la molette (D373) : un cran la fait
        glisser d'un pas et allume le témoin, la position reste bornée en bas comme en haut."""
        self.ouvrir("wifi")
        self.ipc("essai", "allonger", "20")
        self.jusqua(lambda e: e["pages"]["course"] > 2 * self.pas, "pages qui dépassent")
        self.assertEqual(self.etat()["pages"]["y"], 0)
        self.ipc("essai", "moletteBarre", "-120")
        e = self.jusqua(lambda e: abs(e["pages"]["y"] - self.pas) < 1, "un cran plus bas")
        self.assertTrue(e["temoin"]["active"])
        for _ in range(30):
            self.ipc("essai", "moletteBarre", "-120")
        self.jusqua(lambda e: abs(e["pages"]["y"] - e["pages"]["course"]) < 1, "bas de la liste")
        for _ in range(30):
            self.ipc("essai", "moletteBarre", "120")
        self.jusqua(lambda e: abs(e["pages"]["y"]) < 1, "haut de la liste")

    def test_molette_barre_laterale_sans_saut(self):
        """Après la molette, ni le survol d'une entrée coupée par le bord de la vue ni le départ du pointeur ne font
        sauter la liste des pages (D373) ; une flèche ramène l'entrée de la page suivante dans la vue, par l'animation
        de la molette."""
        self.ouvrir("wifi")
        self.ipc("essai", "allonger", "20")
        self.jusqua(lambda e: e["pages"]["course"] > 2 * self.pas, "pages qui dépassent")
        self.ipc("essai", "moletteBarre", "-120")
        e = self.jusqua(lambda e: abs(e["pages"]["y"] - self.pas) < 0.01, "un cran plus bas")
        y, bas, h = e["pages"]["y"], e["pages"]["y"] + e["pages"]["hauteur"], e["pages"]["hauteurCourant"]
        coupee = next(i for i, haut in enumerate(e["ys"]) if 0 <= haut < bas < haut + h)
        self.ipc("essai", "survoler", str(coupee))
        # Pauses bornées : l'essai vérifie une absence (la liste ne saute pas), il n'y a rien à attendre.
        time.sleep(0.5)
        self.assertAlmostEqual(self.etat()["pages"]["y"], y, delta=0.01, msg="le survol n'a pas fait défiler la liste")
        self.ipc("essai", "survolerPage")
        time.sleep(0.5)
        self.assertAlmostEqual(self.etat()["pages"]["y"], y, delta=0.01, msg="le départ du pointeur non plus")
        for _ in range(30):
            self.ipc("essai", "moletteBarre", "-120")
        y = self.jusqua(lambda e: abs(e["pages"]["y"] - e["pages"]["course"]) < 0.01, "bas de la liste")["pages"]["y"]
        self.ipc("essai", "touche", "bas")
        p = self.jusqua(lambda e: e["page"] != "wifi" and e["pages"]["courant"] >= e["pages"]["y"] - 0.5 and
                        e["pages"]["courant"] + e["pages"]["hauteurCourant"] <= e["pages"]["y"] + e["pages"]["hauteur"] + 0.5,
                        "entrée de la page suivante dans la vue")["pages"]
        self.assertLess(p["y"], y)

    def test_barre_conteneur(self):
        """La barre complète de Paramètres : saisissable, large d'une marge de page, collée au bord droit de la vue,
        montrée à chaque changement de page et immobile quand la page défile sous elle."""
        self.ouvrir("vpn")
        self.ouvrir("wifi")
        b = self.jusqua(lambda e: e["barre"]["utile"] and not e["barre"]["active"], "barre éteinte")["barre"]
        self.assertEqual((b["saisie"], b["zone"]), (True, self.vue(55)["reglages"]["pageMargin"]))
        self.assertEqual(b["droite"], b["vueDroite"])
        # Revenir sur une page déjà construite la montre, bien que ni la position retrouvée ni l'utilité de la
        # barre ne changent (à la première visite, la page en construction la rallume d'elle-même).
        b = self.ouvrir("vpn")["barre"]
        self.assertEqual((b["utile"], b["active"]), (True, True))
        # La page défile sous la barre, qui reste posée sur la vue.
        self.ipc("essai", "molette", "0", "-200")
        e = self.etat()
        self.assertEqual((e["defilement"]["y"], e["barre"]["haut"]), (200, e["barre"]["vueHaut"]))

    def test_barre_tirer_arrete_elan(self):
        """Tirer la pilule pendant que la molette lissée anime encore la page arrête l'animation, sans retour en
        arrière : la page reste là où la pilule l'a posée."""
        self.ouvrir("wifi")
        maxi = self.jusqua(lambda e: e["defilement"]["max"] > 3 * self.pas and
                           e["defilement"]["max"] == self.etat()["defilement"]["max"], "page mise en page")["defilement"]["max"]
        g = json.loads(self.ipc("essai", "glisserBarre", "40", "true"))
        self.assertTrue(g["animait"])
        b = g["barre"]
        attendu = g["avant"] + 40 * maxi / (b["hauteur"] - 4 * b["retrait"] - b["pouce"]["h"])
        self.assertAlmostEqual(g["apres"], attendu, places=3)
        self.assertFalse(g["anime"])
        # Au-delà de la durée de l'animation de la molette, la page n'a pas bougé.
        duree = json.loads((self.dir / "motion.json").read_text(encoding="utf-8"))["wheel"]["duration"]
        time.sleep(2 * duree / 1000)
        e = self.etat()["defilement"]
        self.assertEqual((e["y"], e["cible"], e["anime"]), (g["apres"], g["apres"], False))

    def test_barre_page_courte(self):
        """Une page qui tient dans la fenêtre, après une page qui dépassait : ni barre ni zone de saisie."""
        self.ouvrir("wifi")
        self.jusqua(lambda e: e["barre"]["utile"], "page qui dépasse")
        self.ipc("essai", "pousserCourte")
        e = self.jusqua(lambda e: e["niveau"] == 1, "sous-page courte posée")
        b = e["barre"]
        self.assertEqual((e["defilement"]["max"], b["utile"], b["souris"], b["apparition"]), (0, False, False, 0))

    def test_sous_page_et_retour(self):
        self.ouvrir("wifi")
        self.ipc("essai", "molette", "-120", "0")
        self.ipc("essai", "molette", "-120", "0")
        self.jusqua(lambda e: e["defilement"]["y"] == 2 * self.pas, "page défilée")
        self.ipc("essai", "atteindre", "wifi", json.dumps({"chemin": ["wifi", "enregistres"]}))
        e = self.jusqua(lambda e: e["niveau"] == 1 and not e["glisse"], "sous-page posée")
        self.assertEqual((e["retour"], e["defilement"]["y"]), ("‹ Wi-Fi", 0))
        # Le défilement de chaque page est conservé pendant la session, sous-page comprise.
        self.ipc("parametres", "ouvrir", "filaire")
        self.assertEqual((self.etat()["niveau"], self.etat()["defilement"]["y"]), (0, 0))
        self.ipc("parametres", "ouvrir", "wifi")
        self.assertEqual(self.etat()["niveau"], 1)
        # Échap revient à la page mère, dont le défilement est retrouvé.
        self.ipc("essai", "touche", "echap")
        e = self.jusqua(lambda e: e["niveau"] == 0 and not e["glisse"], "retour à la page mère")
        self.assertEqual((e["retour"], e["defilement"]["y"]), ("", 2 * self.pas))


# Relevé de caladan avec les modèles, dont la page tire les noms.
ECRANS = [dict(DEUX[0], model="0x403D"), dict(DEUX[1], model="TERRA 6422W")]


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class PageApparenceTest(EssaiCoque, unittest.TestCase):
    """Page Apparence (L2-52) dans la coque d'essai des Paramètres, avec de fausses commandes : le faux dunei-theme est le
    vrai script, qui écrit dans le dossier d'essai ; chaque appel est noté dans le fichier « appels »."""

    essai = ESSAI / "fenetre"
    teintes = (55,)
    groupe = True
    environnement = CoquilleTest.environnement

    ipc = CoquilleTest.ipc
    etat = CoquilleTest.etat
    jusqua = CoquilleTest.jusqua
    ouvrir = CoquilleTest.ouvrir

    def setUp(self):
        super().setUp()
        self.installer(55)
        for nom in ("dunei-theme", "dunei-fond", "dunei-mouvement", "qs"):
            suite = f'exec "{ROOT / "config" / "bin" / nom}" "$@"' if nom != "qs" else ""
            (self.dir / nom).write_text(f"""#!/bin/sh
echo "{nom} $*" >> "{self.dir}/appels"
[ -e "{self.dir}/panne" ] && exit 1
{suite}
""", encoding="utf-8")
            (self.dir / nom).chmod(0o755)
        # Le vrai dunei-mouvement recharge Hyprland : un faux hyprctl l'en empêche.
        (self.dir / "bin").mkdir()
        (self.dir / "bin" / "hyprctl").write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        (self.dir / "bin" / "hyprctl").chmod(0o755)
        self.environnement = {**CoquilleTest.environnement, "PATH": f"{self.dir / 'bin'}:{os.environ['PATH']}"}
        self.lancer(self.dir)
        self.attendre("essai : prêt")
        self.ouvrir("apparence")
        self.jusqua(lambda e: "apparence" in e["chargees"], "page Apparence construite")

    def tearDown(self):
        # Aucune erreur de liaison ni de type ne doit paraître au journal du banc.
        journal = self.journal() if self.proc else ""
        super().tearDown()
        for motif in ("TypeError", "ReferenceError", "is not a type", "Unable to assign", "Binding loop"):
            self.assertNotIn(motif, journal)

    def page(self) -> dict:
        """État de la page (fonction apparence du banc), décodé. Dépendances : ipc."""
        return json.loads(self.ipc("essai", "apparence"))

    def attente(self, condition, message: str) -> dict:
        """Attend qu'une condition sur l'état de la page devienne vraie. Entrées : condition, fonction(page) → bool ;
        message. Sortie : l'état qui la vérifie. Erreurs : échec au délai. Dépendances : page."""
        fin = time.monotonic() + DELAI
        while time.monotonic() < fin:
            p = self.page()
            if condition(p):
                return p
            time.sleep(0.05)
        self.fail(f"{message}\n{p}\n{self.journal()}")

    def appels(self) -> str:
        """Commandes notées par les faux outils. Sortie : le texte, vide sans appel. Erreurs : aucune."""
        chemin = self.dir / "appels"
        return chemin.read_text(encoding="utf-8") if chemin.exists() else ""

    def test_nuit_choisie_le_jour(self):
        # Le jour, l'interrupteur ne change que la vignette Nuit ; la nuit suivante prend la famille choisie.
        p = self.page()
        self.assertEqual((p["phrase"], p["choisies"], p["nuit"]), ("Nuit thématisée", [False, True], True))
        self.ipc("essai", "presser", "vignetteJour")
        self.attente(lambda p: p["phrase"] == "Jour" and p["choisies"] == [True, False] and p["nuit"], "jour choisi")
        self.ipc("essai", "presser", "interrupteurNuit")
        self.attente(lambda p: p["phrase"] == "Jour" and p["familleNuit"] == "dominante" and not p["nuit"], "nuit neutre retenue")
        fin = time.monotonic() + DELAI
        while json.loads((self.dir / "theme.json").read_text())["famille"] != "dominante" and time.monotonic() < fin:
            time.sleep(0.05)
        self.assertEqual(json.loads((self.dir / "theme.json").read_text()), {"famille": "dominante", "moment": "jour"})

    def test_suit_les_fichiers(self):
        # Un thème, un fond et un mouvement changés hors de la page s'y voient, sans aucune commande de sa part.
        (self.dir / "theme.json").write_text('{"famille": "dominante", "moment": "nuit"}', encoding="utf-8")
        (self.dir / "mouvement.json").write_text('{"reduit": true}', encoding="utf-8")
        Image.new("RGB", (64, 40), "#336699").save(self.dir / "dune.png")
        (self.dir / "bureau.json").write_text(json.dumps({"origine": "fond", "fond": "#336699",
                                                          "image": str(self.dir / "dune.png"), "taille": [64, 40]}), encoding="utf-8")
        self.attente(lambda p: p["phrase"] == "Nuit" and not p["nuit"] and p["mouvement"]
                     and (p["nom"], p["taille"]) == ("dune.png", "64 × 40"), "fichiers suivis")
        self.assertEqual(self.appels(), "")

    def test_fond_absent(self):
        p = self.page()
        self.assertEqual((p["nom"], p["taille"]), ("Aucune image", ""))
        self.ipc("essai", "presser", "boutonFond")
        fin = time.monotonic() + DELAI
        while "galerie" not in self.appels() and time.monotonic() < fin:
            time.sleep(0.05)
        self.assertEqual(self.appels(), "qs galerie basculer\n")

    def test_commande_en_echec(self):
        # Une commande qui échoue rend l'interrupteur à l'état réel et le dit au journal.
        (self.dir / "panne").touch()
        self.ipc("essai", "presser", "interrupteurMouvement")
        self.attendre("a échoué (1)")
        self.attente(lambda p: not p["mouvement"], "état réel rendu")
        (self.dir / "panne").unlink()
        self.ipc("essai", "presser", "interrupteurMouvement")
        self.attente(lambda p: p["mouvement"], "mouvement réduit")

    def test_derniere_demande(self):
        # Deux clics rapprochés : la dernière demande l'emporte.
        self.ipc("essai", "presser", "interrupteurNuit")
        self.ipc("essai", "presser", "interrupteurNuit")
        time.sleep(1)
        self.assertTrue(self.page()["nuit"])
        self.assertEqual(json.loads((self.dir / "theme.json").read_text())["famille"], "thematisee")

    def couleurs(self) -> dict:
        """État des couleurs du fond (fonction couleursFond du banc), décodé. Dépendances : ipc."""
        return json.loads(self.ipc("essai", "couleursFond"))

    def attente_couleurs(self, condition, message: str) -> dict:
        """Comme attente, sur l'état des couleurs du fond. Dépendances : couleurs."""
        fin = time.monotonic() + DELAI
        while time.monotonic() < fin:
            c = self.couleurs()
            if condition(c):
                return c
            time.sleep(0.05)
        self.fail(f"{message}\n{c}\n{self.journal()}")

    def ecrit(self, **attendu) -> None:
        """Attend que theme.json porte exactement ces réglages de couleur. Erreurs : échec au délai. Dépendances : aucune."""
        fin = time.monotonic() + DELAI
        lu = None
        while time.monotonic() < fin:
            if (self.dir / "theme.json").exists():
                lu = {k: v for k, v in json.loads((self.dir / "theme.json").read_text()).items() if k not in ("famille", "moment")}
                if lu == attendu:
                    return
            time.sleep(0.05)
        self.assertEqual(lu, attendu)

    def test_couleurs_du_fond(self):
        # Chaque geste écrit son réglage et garde les autres ; la teinte 55, hors des dix, est portée par le chevron, et
        # la pastille de l'image n'existe pas sans teinte extraite.
        jetons = json.loads((self.dir / "coque-tokens.json").read_text())
        vifs, gris = jetons["nuancier"]["accent"]["nuit"]["vive"], jetons["nuancier"]["gris"]
        c = self.couleurs()
        self.assertEqual((c["accent"]["choisies"], c["accent"]["origine"], c["accent"]["couleurs"][1]), ([11], False, vifs[11]))
        self.assertEqual((c["gris"]["valeur"], c["gris"]["choisies"], c["gris"]["couleurs"][0]), ("accent", [0], gris[11]))
        self.assertEqual((c["intensite"], c["replie"]), (2, 1))
        self.ipc("essai", "pastille", "nuancierAccent", "3")
        self.attente_couleurs(lambda c: c["accent"]["choisies"] == [3] and c["gris"]["couleurs"][0] == gris[16], "accent choisi")
        self.ecrit(teinte=80)
        self.ipc("essai", "segmentIntensite", "0")
        self.ecrit(teinte=80, intensite="sourde")
        self.ipc("essai", "pastille", "nuancierGris", "7")
        self.attente_couleurs(lambda c: c["gris"]["choisies"] == [7] and c["intensite"] == 0, "gris choisis")
        self.ecrit(teinte=80, intensite="sourde", gris=235)
        self.ipc("essai", "pastille", "nuancierGris", "0")
        self.ecrit(teinte=80, intensite="sourde")
        self.assertEqual([a.split(" ", 1)[1] for a in self.appels().splitlines()], ["teinte 80", "intensite sourde", "gris 235", "gris accent"])

    def test_teinte_de_l_image(self):
        # La pastille de l'image paraît avec la teinte extraite, et porte seule l'anneau quand elle est aussi l'une des dix.
        (self.dir / "applique.json").write_text('{"fond": "k", "extraite": 235}', encoding="utf-8")
        self.attente_couleurs(lambda c: c["accent"]["origine"], "pastille de l'image")
        self.ipc("essai", "pastille", "nuancierAccent", "0")
        self.attente_couleurs(lambda c: c["accent"]["choisies"] == [0], "accent de l'image")
        self.ecrit(teinte=235)
        (self.dir / "applique.json").unlink()
        self.attente_couleurs(lambda c: not c["accent"]["origine"] and c["accent"]["choisies"] == [7], "teinte extraite perdue")

    def test_rangee_sans_zone_morte(self):
        # Chaque point de la rangée choisit une teinte : ni l'écart entre deux pastilles, ni le dessus, ni le dessous ne
        # perdent un clic (recette du 29 décembre 2026 : 36 % seulement répondaient).
        entendus, clics = self.ipc("essai", "balayageRangee").strip().split("/")
        self.assertGreater(int(clics), 500)
        self.assertEqual(entendus, clics)

    def test_texte_de_la_barre(self):
        # Le choix passe par dunei-fond, s'écrit dans bureau.json et suit un changement fait ailleurs ; auto le retire.
        self.assertEqual(self.couleurs()["barre"], 0)
        for rang, texte in ((1, "blanc"), (2, "noir"), (0, None)):
            self.ipc("essai", "segmentBarre", str(rang))
            fin = time.monotonic() + DELAI
            while time.monotonic() < fin and json.loads((self.dir / "bureau.json").read_text() if (self.dir / "bureau.json").exists() else "{}").get("texte", "") != (texte or ""):
                time.sleep(0.05)
            self.assertEqual(json.loads((self.dir / "bureau.json").read_text()).get("texte"), texte)
            self.attente_couleurs(lambda c: c["barre"] == rang, "segment coché")
        (self.dir / "bureau.json").write_text('{"origine": "theme", "fond": "#000000", "texte": "noir"}', encoding="utf-8")
        self.attente_couleurs(lambda c: c["barre"] == 2, "fichier suivi")

    def test_clics_rapides(self):
        # Le dernier clic l'emporte et la pastille ne revient jamais sur un choix précédent.
        for rang in (1, 4, 6, 9):
            self.ipc("essai", "pastille", "nuancierAccent", str(rang))
        fin = time.monotonic() + 1.5
        while time.monotonic() < fin:
            self.assertEqual(self.couleurs()["accent"]["choisies"], [9])
        self.ecrit(teinte=305)

    def test_reglages_simultanes(self):
        # Trois réglages différents changés coup sur coup sont tous retenus.
        self.ipc("essai", "pastille", "nuancierAccent", "2")
        self.ipc("essai", "segmentIntensite", "1")
        self.ipc("essai", "pastille", "nuancierGris", "5")
        self.ecrit(teinte=50, intensite="douce", gris=155)

    def test_grille(self):
        # Le chevron déplie la grille, dont une case choisit toute teinte ; replié, elle n'existe plus.
        haut = self.couleurs()["accent"]["hauteur"]
        self.ipc("essai", "pastille", "nuancierAccent", "11")
        self.attente_couleurs(lambda c: c["accent"]["rang"] == c["accent"]["anneau"] == 11 and c["accent"]["hauteur"] > haut + 60, "grille dépliée")
        time.sleep(0.5)
        self.ipc("essai", "caseTeinte", "nuancierAccent", "71")
        self.attente_couleurs(lambda c: c["accent"]["rang"] == c["accent"]["anneau"] == 71 and c["accent"]["choisies"] == [11], "case choisie")
        self.ecrit(teinte=355)
        self.ipc("essai", "caseTeinte", "nuancierAccent", "0")
        self.ecrit(teinte=0)
        self.ipc("essai", "pastille", "nuancierAccent", "11")
        self.attente_couleurs(lambda c: c["accent"]["rang"] is None and c["accent"]["hauteur"] == haut, "grille repliée")

    def test_anneau_des_gris(self):
        # Des gris qui suivent l'accent n'ont pas de case choisie ; l'anneau rejoint la première case qu'ils prennent.
        self.ipc("essai", "pastille", "nuancierGris", "11")
        self.attente_couleurs(lambda c: c["gris"]["rang"] == -1, "grille des gris sans choix")
        self.ipc("essai", "pastille", "nuancierGris", "7")
        self.attente_couleurs(lambda c: c["gris"]["rang"] == c["gris"]["anneau"] == 47, "anneau posé")

    def test_gris_replies_avec_la_nuit_neutre(self):
        # Nuit neutre : la rangée se replie et sa valeur est gardée.
        self.ipc("essai", "pastille", "nuancierGris", "7")
        self.ecrit(gris=235)
        self.ipc("essai", "presser", "interrupteurNuit")
        self.attente_couleurs(lambda c: c["replie"] == 0 and c["gris"]["valeur"] == 235, "gris repliés")
        self.ipc("essai", "presser", "interrupteurNuit")
        self.attente_couleurs(lambda c: c["replie"] == 1 and c["gris"]["choisies"] == [7], "gris rendus")

    def test_couleur_refusee(self):
        # Une commande en échec rend la pastille et le segment à l'état réel.
        (self.dir / "panne").touch()
        self.ipc("essai", "pastille", "nuancierAccent", "3")
        self.ipc("essai", "segmentIntensite", "0")
        self.attente_couleurs(lambda c: c["accent"]["choisies"] == [11] and c["intensite"] == 2, "état réel rendu")
        self.attendre("a échoué (1)", 2)

    def test_jetons_sans_nuancier(self):
        # Avec des jetons antérieurs à L4-11, les trois rangées manquent et la page ne se plaint de rien (tearDown).
        d = json.loads((self.dir / "coque-tokens.json").read_text())
        del d["nuancier"], d["intensites"]
        (self.dir / "coque-tokens.json").write_text(json.dumps(d), encoding="utf-8")
        self.attente_couleurs(lambda c: c["replie"] == 0, "gris absents")

    def test_clavier_des_couleurs(self):
        # Les flèches parcourent la rangée ; dans la grille, elles vont d'une case ou d'une ligne à l'autre, sans boucle.
        self.ipc("essai", "entrerNuancier", "nuancierAccent", "false")
        self.attente_couleurs(lambda c: c["accent"]["curseurs"] == [1], "curseur sur la première teinte")
        self.ipc("essai", "touche", "droite")
        self.attente_couleurs(lambda c: c["accent"]["curseurs"] == [2], "curseur sur la deuxième")
        self.ipc("essai", "touche", "entree")
        self.ecrit(teinte=50)
        self.ipc("essai", "pastille", "nuancierAccent", "11")
        self.attente_couleurs(lambda c: c["accent"]["rang"] == 10, "grille dépliée")
        self.ipc("essai", "entrerNuancier", "nuancierAccent", "true")
        c = self.attente_couleurs(lambda c: c["accent"]["grille"], "curseur sur la grille")
        self.assertEqual((c["accent"]["vise"], c["accent"]["curseurs"]), (10, []))
        for touche, vise in (("bas", 34), ("droite", 35), ("bas", 59), ("bas", 59), ("haut", 35)):
            self.ipc("essai", "touche", touche)
            self.assertEqual(self.couleurs()["accent"]["vise"], vise)
        self.ipc("essai", "touche", "entree")
        self.ecrit(teinte=175)

    def test_clavier(self):
        # Les flèches passent d'une vignette à l'autre, Entrée choisit ; un seul curseur à la fois.
        self.ipc("essai", "entrerThemes")
        self.attente(lambda p: p["curseurs"] == [True, False], "curseur sur Jour")
        self.ipc("essai", "touche", "droite")
        self.attente(lambda p: p["curseurs"] == [False, True], "curseur sur Nuit")
        self.ipc("essai", "touche", "gauche")
        self.ipc("essai", "touche", "entree")
        self.attente(lambda p: p["phrase"] == "Jour", "jour choisi au clavier")


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class PageEcranTest(EssaiCoque, unittest.TestCase):
    """Disposition et réglages des écrans sur la page Écran (L2-102), dans la coque d'essai des Paramètres, avec les faux
    outils de test_ecrans : aucun réglage n'atteint Hyprland ni systemd."""

    essai = ESSAI / "fenetre"
    teintes = (55,)
    groupe = True
    environnement = CoquilleTest.environnement

    ipc = CoquilleTest.ipc
    etat = CoquilleTest.etat
    jusqua = CoquilleTest.jusqua
    ouvrir = CoquilleTest.ouvrir

    def preparer(self, moniteurs: list = ECRANS, capot: bool = False) -> None:
        """Pose les faux outils et le relevé, lance la coque et ouvre la page Écran.

        Entrées : moniteurs, le relevé de Hyprland ; capot, vrai pour un couvercle fermé. Sortie : aucune.
        Erreurs : échec au délai. Dépendances : FAUX, ouvrir, attente.
        """
        self.installer(55)
        for nom, texte in FAUX.items():
            (self.dir / nom).write_text(texte, encoding="utf-8")
            (self.dir / nom).chmod(0o755)
        self.relever(moniteurs)
        if capot:
            (self.dir / "capot").write_text("b true\n", encoding="utf-8")
        self.lancer(self.dir)
        self.attendre("essai : prêt")
        self.ouvrir("ecran")
        self.jusqua(lambda e: "ecran" in e["chargees"], "page Écran construite")
        self.attente(lambda p: p["noms"] == [m["name"] for m in moniteurs] and p["capot"] == capot, "écrans lus")

    def tearDown(self):
        # Aucune erreur de liaison ni de type ne doit paraître au journal du banc.
        journal = self.journal() if self.proc else ""
        super().tearDown()
        for motif in ("TypeError", "ReferenceError", "is not a type", "Unable to assign", "Binding loop"):
            self.assertNotIn(motif, journal)

    def relever(self, moniteurs: list) -> None:
        """Écrit le relevé rendu par le faux hyprctl. Entrée : moniteurs. Sortie : aucune. Erreurs : OSError."""
        (self.dir / "monitors.json").write_text(json.dumps(moniteurs), encoding="utf-8")

    def page(self) -> dict:
        """État des sections des écrans (fonction ecrans du banc), décodé. Dépendances : ipc."""
        return json.loads(self.ipc("essai", "ecrans"))

    def attente(self, condition, message: str) -> dict:
        """Attend qu'une condition sur l'état de la page devienne vraie. Entrées : condition, fonction(page) → bool ;
        message. Sortie : l'état qui la vérifie. Erreurs : échec au délai. Dépendances : page."""
        fin = time.monotonic() + DELAI
        while time.monotonic() < fin:
            p = self.page()
            if condition(p):
                return p
            time.sleep(0.05)
        self.fail(f"{message}\n{p}\n{self.journal()}")

    def appels(self) -> str:
        """Commandes notées par les faux outils. Sortie : le texte, vide sans appel. Erreurs : aucune."""
        chemin = self.dir / "appels"
        return chemin.read_text(encoding="utf-8") if chemin.exists() else ""

    def test_un_ecran_sans_disposition(self):
        self.preparer(ECRANS[:1])
        p = self.page()
        self.assertEqual((p["phrase"], p["titre"]), ("Écran intégré · 1920 × 1200", "Affichage"))
        self.assertEqual((p["disposition"], p["allume"]["visible"]), (False, False))
        self.assertEqual((p["resolutions"][p["resolution"]], p["frequences"][p["frequence"]]), ("1920 × 1200 (native)", "60 Hz"))
        for terme in ("disposition", "identifier"):
            self.ipc("essai", "saisir", terme)
            self.assertEqual(self.etat()["resultats"], [], terme)

    def test_deux_ecrans_phrase(self):
        self.preparer()
        p = self.page()
        self.assertEqual(p["phrase"], "2 écrans · Écran intégré et TERRA 6422W")
        self.assertEqual((p["disposition"], p["titre"], p["allume"]["visible"]), (True, "Écran intégré", True))
        self.ipc("essai", "choisirEcran", "HDMI-A-1")
        p = self.attente(lambda p: p["titre"] == "TERRA 6422W", "écran choisi")
        self.assertEqual((p["resolutions"][p["resolution"]], p["frequences"][p["frequence"]]), ("1680 × 1050 (native)", "59,95 Hz"))

    def test_recherche_atteint_rotation(self):
        self.preparer()
        for terme, libelle, ancre in (("rotation", "Rotation", "rotation"), ("disposition", "Disposition", "disposition"),
                                      ("identifier", "Identifier", "identifier")):
            self.ipc("essai", "saisir", terme)
            self.assertEqual(self.etat()["resultats"], [{"libelle": libelle, "origine": "Écran"}])
            self.ipc("essai", "activer", "0")
            self.jusqua(lambda e: e["evidence"] == ancre, f"{ancre} mise en évidence")

    def test_echelles_filtrees_dans_la_page(self):
        # 1920 × 1200 ne se divise pas par 1,75 ; 1680 × 1050 accepte les cinq échelles.
        self.preparer()
        p = self.page()
        self.assertEqual((p["echelles"], p["echelle"]), (["100 %", "125 %", "150 %", "200 %"], 1))
        self.assertEqual((p["rotations"], p["rotation"]), (["0°", "90°", "180°", "270°"], 0))
        self.assertEqual(p["marques"], [["125 %"], ["0°"]])
        self.ipc("essai", "choisirEcran", "HDMI-A-1")
        p = self.attente(lambda p: len(p["echelles"]) == 5, "échelles du TERRA")
        self.assertEqual((p["echelles"], p["echelle"]), (["100 %", "125 %", "150 %", "175 %", "200 %"], 0))
        self.attente(lambda p: p["marques"] == [["100 %"], ["0°"]], "segments cochés du TERRA")
        time.sleep(0.3)  # changer d'écran choisi n'est pas un réglage
        self.assertNotIn("eval", self.appels())

    def test_regler_ouvre_le_dialogue(self):
        self.preparer()
        self.ipc("essai", "reglerEcran", "echelle", "2")
        p = self.attente(lambda p: p["dialogue"]["presence"] == 1, "dialogue ouvert")
        self.assertEqual(p["dialogue"]["titre"], "Garder ce réglage ?")
        self.assertRegex(p["dialogue"]["texte"], r"^Échelle : 150 %\. L'ancien réglage revient dans 1\d s\.$")
        self.assertEqual(p["dialogue"]["voile"], p["dialogue"]["fenetre"])
        self.assertIn("echelle = 1.5", self.appels())
        self.assertLess(self.page()["dialogue"]["part"], 1)  # l'anneau se vide
        self.ipc("essai", "touche", "entree")
        self.attente(lambda p: not p["dialogue"]["ouvert"], "dialogue fermé")
        self.jusqua(lambda e: (self.dir / "etat" / "ecrans.lua").exists(), "réglage écrit")

    def test_chaque_reglage_se_transmet(self):
        self.preparer()
        self.ipc("essai", "choisirEcran", "HDMI-A-1")
        self.attente(lambda p: len(p["echelles"]) == 5, "écran choisi")
        for controle, rang, attendu in (("resolution", "1", 'mode = "1280x1024@75.03"'), ("rotation", "3", "rotation = 3"),
                                        ("allume", "0", "allume = false")):
            self.ipc("essai", "reglerEcran", controle, rang)
            self.jusqua(lambda e: attendu in self.appels(), attendu)
            self.ipc("essai", "touche", "echap")
            self.attente(lambda p: not p["dialogue"]["ouvert"], "dialogue fermé")

    def test_frequence_de_la_resolution(self):
        self.preparer([ECRANS[0], dict(ECRANS[1], width=1280, height=1024, refreshRate=75.025)])
        self.ipc("essai", "choisirEcran", "HDMI-A-1")
        p = self.attente(lambda p: len(p["frequences"]) == 2, "fréquences")
        self.assertEqual((p["frequences"], p["frequence"]), (["75,03 Hz", "60,02 Hz"], 0))
        self.ipc("essai", "reglerEcran", "frequence", "1")
        self.jusqua(lambda e: 'mode = "1280x1024@60.02"' in self.appels(), "fréquence transmise")

    def test_fleche_regle(self):
        # Au clavier, une flèche sur un contrôle segmenté règle comme un clic.
        self.preparer()
        self.ipc("essai", "reglerEcran", "flecheRotation", "0")
        self.jusqua(lambda e: "rotation = 1" in self.appels(), "rotation transmise")

    def test_echap_retablit(self):
        # Échap rétablit l'ancien réglage, ferme le dialogue et non la fenêtre, et les contrôles reviennent au réel.
        self.preparer()
        self.ipc("essai", "reglerEcran", "echelle", "2")
        self.attente(lambda p: p["dialogue"]["presence"] == 1 and "echelle = 1.5" in self.appels(), "essai")
        self.ipc("essai", "touche", "echap")
        self.attente(lambda p: not p["dialogue"]["ouvert"], "dialogue fermé")
        self.jusqua(lambda e: "\nhyprctl reload" in self.appels(), "ancien réglage rétabli")
        self.attente(lambda p: p["echelle"] == 1 and p["marques"][0] == ["125 %"], "échelle réelle montrée")
        self.assertTrue(self.etat()["fenetre"])
        self.assertFalse((self.dir / "etat" / "ecrans.lua").exists())

    def test_reglage_refuse_revient(self):
        # Hyprland refuse l'application : le contrôle ne reste pas sur la valeur refusée.
        self.preparer()
        (self.dir / "echec").write_text("", encoding="utf-8")
        self.ipc("essai", "reglerEcran", "rotation", "1")
        self.jusqua(lambda e: "eval" in self.appels(), "application demandée")
        self.attente(lambda p: p["rotation"] == 0 and p["marques"] == [["125 %"], ["0°"]], "rotation réelle montrée")

    def test_dernier_allume_inactif(self):
        self.preparer([ECRANS[0], dict(ECRANS[1], disabled=True)])
        a = self.page()["allume"]
        self.assertEqual((a["coche"], a["actif"], a["bulle"]), (True, False, "Le dernier écran allumé ne peut pas être éteint"))
        self.assertEqual(self.page()["phrase"], "Écran intégré · 1920 × 1200")
        self.ipc("essai", "choisirEcran", "HDMI-A-1")  # l'écran éteint se rallume, mais ne se règle pas
        p = self.attente(lambda p: p["titre"] == "TERRA 6422W", "écran éteint choisi")
        self.assertEqual((p["allume"]["coche"], p["allume"]["actif"], p["allume"]["bulle"], p["reglable"]), (False, True, "", False))

    def test_capot_ferme_inactif(self):
        self.preparer([dict(ECRANS[0], disabled=True), ECRANS[1]], capot=True)
        self.assertEqual(self.page()["titre"], "TERRA 6422W")  # le premier écran allumé est choisi
        self.ipc("essai", "choisirEcran", "eDP-1")
        a = self.attente(lambda p: p["titre"] == "Écran intégré", "écran interne choisi")["allume"]
        self.assertEqual((a["coche"], a["actif"], a["bulle"]), (False, False, "Capot fermé"))
