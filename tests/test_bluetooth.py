"""Bibliothèque bluetooth.js — filtre, tri, icônes et résumé du popover Bluetooth (L2-14), éprouvés dans un vrai
Quickshell sans fenêtre. Ignoré sans session Wayland ou sans Quickshell, comme les autres tests de coque.
"""
import json
import os
import shutil
import stat
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

from tests.test_coque_theme import DELAI, QS, ROOT, EssaiCoque

ESSAI = ROOT / "coque" / "Bluetooth" / "essai"


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class BluetoothJsTest(EssaiCoque, unittest.TestCase):
    """Appelle chaque fonction de bluetooth.js par l'IPC de la coque d'essai du Bluetooth."""

    essai = ESSAI
    teintes = (55,)

    def setUp(self):
        super().setUp()
        self.lancer(self.dir)
        self.attendre("bluetooth : prêt")

    def appeler(self, fonction: str, *args):
        """Appelle une fonction de bluetooth.js et rend sa valeur décodée.

        Entrées : fonction — nom exporté par bluetooth.js ; args — ses arguments, transmis en JSON dans {"args": [...]}.
        Sortie : la valeur retournée (décodée du JSON), ou la chaîne « erreur : <message> » si elle lève.
        Erreurs : CalledProcessError si l'appel IPC échoue. Dépendances : qs, lancer.
        """
        sortie = subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "bluetooth", "appeler", fonction,
                                 json.dumps({"args": list(args)})], check=True, capture_output=True, text=True,
                                timeout=DELAI).stdout.strip()
        return sortie if sortie.startswith("erreur") else json.loads(sortie)

    def test_anonyme(self):
        self.assertTrue(self.appeler("anonyme", "CC-61-46-D7-21-45", "CC:61:46:D7:21:45"))
        self.assertTrue(self.appeler("anonyme", "cc:61:46:d7:21:45", "CC:61:46:D7:21:45"))
        self.assertTrue(self.appeler("anonyme", "", "CC:61:46:D7:21:45"))
        self.assertFalse(self.appeler("anonyme", "Daikin", "D4:95:8E:31:AC:B7"))

    def test_trier_appareils(self):
        appareils = [
            {"nom": "Zeta", "adresse": "Z", "appaire": True, "connecte": False},
            {"nom": "Bose", "adresse": "B", "appaire": True, "connecte": True},
            {"nom": "AA-BB", "adresse": "AA:BB", "appaire": True, "connecte": False},
            {"nom": "CC-DD", "adresse": "CC:DD", "appaire": False, "connecte": False},
            {"nom": "b", "adresse": "b1", "appaire": False, "connecte": False},
            {"nom": "A", "adresse": "a1", "appaire": False, "connecte": False},
        ]
        self.assertEqual(self.appeler("trierAppareils", appareils),
                         {"mes": ["B", "AA:BB", "Z"], "proches": ["a1", "b1"]})
        self.assertEqual(self.appeler("trierAppareils", []), {"mes": [], "proches": []})

    def test_icone_appareil(self):
        attendus = {"audio-headset": "audio-headphones", "audio-headphones": "audio-headphones",
                    "audio-card": "audio-speakers", "input-mouse": "input-mouse", "input-keyboard": "input-keyboard",
                    "input-gaming": "input-gaming", "phone": "phone", "computer": "computer",
                    "audio-input-microphone": "microphone-sensitivity-high",
                    "xyz": "bluetooth-active", "": "bluetooth-active"}
        for icone, nom in attendus.items():
            with self.subTest(icone=icone):
                self.assertEqual(self.appeler("iconeAppareil", icone), nom)

    def test_nom_affiche(self):
        for nom, attendu in (("LE-Bose NC 700 Headphones", "Bose NC 700 Headphones"), ("LE_WH-1000XM3", "WH-1000XM3"),
                             ("LE Bose", "Bose"), ("Bose", "Bose"), ("LEGO Hub", "LEGO Hub"), ("", "")):
            with self.subTest(nom=nom):
                self.assertEqual(self.appeler("nomAffiche", nom), attendu)

    def test_transport(self):
        for icone, attendu in (("audio-headset", "bredr"), ("audio-headphones", "bredr"), ("audio-card", "bredr"),
                               ("input-mouse", "auto"), ("", "auto")):
            with self.subTest(icone=icone):
                self.assertEqual(self.appeler("transport", icone), attendu)

    def test_audio_pret(self):
        noms = ["alsa_output.pci-0000_04_00.6.analog-stereo", "bluez_output.4C_87_5D_A2_58_8A.1"]
        self.assertTrue(self.appeler("audioPret", noms, "4C:87:5D:A2:58:8A"))
        self.assertFalse(self.appeler("audioPret", noms, "11:22:33:44:55:66"))
        bose = "4C:87:5D:A2:58:8A"
        entree, sortie = ["bluez_input.4C_87_5D_A2_58_8A.0"], ["bluez_output.4C_87_5D_A2_58_8A.1"]
        # Un micro est prêt par son entrée, tout autre appareil audio par sa sortie (casque en mains libres : pas prêt).
        self.assertTrue(self.appeler("audioPret", entree, bose, "audio-input-microphone"))
        self.assertFalse(self.appeler("audioPret", entree, bose, "audio-headset"))
        self.assertFalse(self.appeler("audioPret", sortie, bose, "audio-input-microphone"))
        self.assertTrue(self.appeler("audioPret", sortie, bose, "audio-headset"))

    def test_est_connecte(self):
        # Un appareil audio n'est connecté que si son audio l'est (recette du 2026-11-03) ; les autres, dès la liaison.
        self.assertTrue(self.appeler("estConnecte", True, "audio-headset", True))
        self.assertFalse(self.appeler("estConnecte", True, "audio-headset", False))
        self.assertTrue(self.appeler("estConnecte", True, "input-mouse", False))
        self.assertFalse(self.appeler("estConnecte", False, "audio-headset", True))

    def test_resume(self):
        self.assertEqual(self.appeler("resume", False, None), "Désactivé")
        self.assertEqual(self.appeler("resume", True, None), "Aucun appareil connecté")
        self.assertEqual(self.appeler("resume", True, {"nom": "Bose NC 700 Headphones", "batterie": None}),
                         "Bose NC 700 Headphones")
        self.assertEqual(self.appeler("resume", True, {"nom": "Bose NC 700 Headphones", "batterie": 0.615}),
                         "Bose NC 700 Headphones · 62 %")
        self.assertEqual(self.appeler("resume", True, {"nom": "LE-Bose", "batterie": None}), "Bose")

    def scenario(self, cle: str) -> dict:
        """Joue un scénario du suivi d'EtatBluetooth sur un appareil factice. Entrée : cle. Sortie : {appels, trusted,
        echecs}. Dépendances : qs."""
        return json.loads(subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "bluetooth", "scenario", cle],
                                         check=True, capture_output=True, text=True, timeout=DELAI).stdout.strip())

    def test_deconnexion_voulue_sans_erreur(self):
        # Une connexion suivie puis une déconnexion voulue : pas d'échec (relecture finale, I1).
        r = self.scenario("deconnexionVoulue")
        self.assertEqual(r["appels"], ["disconnect"])
        self.assertEqual(r["echecs"], [])

    def test_appairage_par_l_executable(self):
        # appairer lance l'exécutable une seule fois malgré un second appel (I2), suspend la recherche pendant
        # l'appairage, et traduit le code 1 en « Appairage impossible » (fiche 0.3, objectif 10).
        r = self.scenario("appairageEchoue")
        self.assertEqual((r["suivi"], r["rechercheVoulue"]), (True, False))
        fin = time.monotonic() + DELAI
        while not (e := json.loads(self.ipc_bt("echecs"))) and time.monotonic() < fin:
            time.sleep(0.1)
        self.assertEqual(e, ["appairageEchoue Appairage impossible"])
        self.assertEqual(json.loads(self.ipc_bt("lancements")), 1)
        self.assertEqual(json.loads(self.ipc_bt("rechercheVoulue")), True)

    def test_executable_introuvable(self):
        # Une commande absente du PATH, derrière setpriv, ne laisse pas l'appairage bloqué : échec « Appairage
        # impossible » et recherche rendue (I4). Le code reçu (127 de setpriv ou du repli) importe peu.
        self.scenario("introuvable")
        fin = time.monotonic() + DELAI
        while not (e := json.loads(self.ipc_bt("echecs"))) and time.monotonic() < fin:
            time.sleep(0.1)
        self.assertEqual(e, ["introuvable Appairage impossible"])
        self.assertEqual(json.loads(self.ipc_bt("rechercheVoulue")), True)

    def test_canal_musique_demande_a_la_connexion(self):
        # Seul un appareil audio connecté fait redemander son canal musique ; ni une souris, ni un casque déconnecté
        # n'ont de commande à lancer (L3-05).
        self.assertEqual(json.loads(self.ipc_bt("musique")), ["dunei-essai-musique", "AA:01"])

    def test_indexer(self):
        # indexer range les appareils par adresse et écarte les entrées nulles (L2-57).
        r = self.appeler("indexer", [{"address": "A"}, None, {"address": "B"}])
        self.assertEqual(sorted(r), ["A", "B"], r)
        self.assertEqual(self.appeler("indexer", []), {})

    def test_oubli_purge_la_connexion(self):
        # Oublier un appareil dont la connexion était suivie purge ce suivi : l'échéance ne lève aucun échec (L2-57).
        r = self.scenario("oubliPurge")
        self.assertEqual(r["appels"], ["connect", "forget"])
        self.assertEqual(r["echecs"], [])
        self.assertEqual(r["connexions"], 0)

    def test_oubli_pendant_l_appairage(self):
        # Oublier un appareil dont l'appairage tourne encore (phase de connexion, où il est déjà appairé et porte
        # « Oublier ») arrête l'exécutable : l'appairage cesse d'être suivi bien avant les 5 s de la commande
        # d'essai, et aucun « Connexion impossible » ne vient de l'appareil oublié (relecture finale, A2). La pause
        # laisse la commande entrer dans son attente.
        cle = "oubliPendantAppairage"
        self.assertTrue(self.scenario(cle)["suivi"])
        time.sleep(0.5)
        self.assertEqual(json.loads(self.ipc_bt("oublierEnAttente")), ["forget"])
        fin = time.monotonic() + 3
        while json.loads(self.ipc_bt("suivi", cle)) and time.monotonic() < fin:
            time.sleep(0.1)
        self.assertFalse(json.loads(self.ipc_bt("suivi", cle)), "appairage encore suivi : l'exécutable tourne")
        self.assertEqual(json.loads(self.ipc_bt("echecs")), [])

    def test_appairage_lie_a_la_coque(self):
        # L'exécutable d'appairage est lancé sous « setpriv --pdeathsig TERM » : un faux setpriv, placé en tête du
        # PATH, relève ses arguments (L2-57).
        dossier = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, dossier, True)
        releve = dossier / "arguments"
        faux = dossier / "setpriv"
        faux.write_text(f"#!/bin/sh\nprintf '%s\\n' \"$@\" > {releve}\n")
        faux.chmod(faux.stat().st_mode | stat.S_IXUSR)
        self.environnement = {"PATH": f"{dossier}:{os.environ['PATH']}"}
        self.lancer(self.dir)
        self.attendre("bluetooth : prêt")
        self.scenario("lien")
        fin = time.monotonic() + DELAI
        while not releve.exists() and time.monotonic() < fin:
            time.sleep(0.1)
        self.assertEqual(releve.read_text().split("\n")[:5],
                         ["--pdeathsig", "TERM", "dunei-commande-essai", "lien", "auto"])

    def test_connexion_audio_suivie_jusqu_au_son(self):
        # Un casque dont la liaison monte sans audio reste suivi ; à l'échéance, « Connexion impossible » (I1).
        r = self.scenario("connexionSansAudio")
        self.assertEqual(r["appels"], ["connect"])
        self.assertEqual(r["echecs"], ["connexionSansAudio Connexion impossible"])

    def ipc_bt(self, fonction: str, *args: str) -> str:
        """Appelle une fonction IPC de la cible « bluetooth ». Sortie : la sortie standard. Dépendances : qs."""
        return subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "bluetooth", fonction, *args],
                              check=True, capture_output=True, text=True, timeout=DELAI).stdout.strip()

    def test_etat_reel_se_charge(self):
        # Le singleton réel se charge et compose une ligne d'état, quel que soit l'état de la radio de la machine.
        sortie = subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "bluetooth", "resume"], check=True,
                                capture_output=True, text=True, timeout=DELAI).stdout.strip()
        self.assertNotEqual(sortie, "", "ligne d'état vide")
        self.assertNotRegex(self.journal(), r"TypeError|ReferenceError|is not a type|Cannot assign")


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class PopoverBluetoothTest(EssaiCoque, unittest.TestCase):
    """Le popover Bluetooth, ouvert dans une fenêtre offscreen sur un état et des appareils factices.

    La coque d'essai remplace EtatBluetooth par un objet factice : aucune action ne touche la radio réelle, chaque
    action journalise « essai : <action> <adresse> ». Appareils : BOSE (appairé, connecté), SOURIS (appairée,
    déconnectée), ENCEINTE (voisine, nommée), ANONYME (voisin dont le nom n'est que l'adresse).
    """

    essai = ESSAI / "popover"
    teintes = (55,)
    environnement = {"QT_QPA_PLATFORM": "offscreen"}
    BOSE, SOURIS, ENCEINTE, ANONYME = "4C:87:5D:A2:58:8A", "11:22:33:44:55:66", "77:88:99:AA:BB:CC", "AA:BB:CC:DD:EE:FF"
    DEMI = "22:33:44:55:66:77"

    def setUp(self):
        super().setUp()
        self.installer(55)
        self.lancer(self.dir)
        self.attendre("essai : prêt")

    def ipc(self, fonction: str, *args: str) -> str:
        """Appelle une fonction IPC de la coque d'essai du popover (cible « popover »).

        Entrées : fonction, args (chaînes). Sortie : la sortie standard. Erreurs : CalledProcessError. Dépendances : qs.
        """
        return subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "popover", fonction, *args],
                              check=True, capture_output=True, text=True, timeout=DELAI).stdout.strip()

    def panneau(self) -> dict:
        """État du panneau du popover, décodé ; {} quand il n'est pas construit. Dépendances : ipc."""
        return json.loads(self.ipc("panneau"))

    def ouvrir(self) -> dict:
        """Ouvre le popover et attend la construction de son panneau. Sortie : l'état du panneau."""
        self.ipc("ouvrir", "true")
        fin = time.monotonic() + DELAI
        while not (p := self.panneau()) and time.monotonic() < fin:
            time.sleep(0.05)
        self.assertTrue(p, self.journal())
        return p

    def attendre_journal(self, ligne: str) -> None:
        """Attend qu'une ligne paraisse au journal. Entrée : ligne. Erreurs : échec du test au-delà du délai."""
        fin = time.monotonic() + DELAI
        while ligne not in self.journal() and time.monotonic() < fin:
            time.sleep(0.05)
        self.assertIn(ligne, self.journal())

    def jusqua(self, condition, message: str = "") -> dict:
        """Attend qu'une condition sur l'état du panneau devienne vraie.

        Entrées : condition, fonction(panneau) → bool ; message, ajouté à l'échec. Sortie : l'état qui la vérifie.
        Erreurs : échec du test au délai, avec l'état. Dépendances : panneau.
        """
        fin = time.monotonic() + DELAI
        while time.monotonic() < fin:
            if condition(p := self.panneau()):
                return p
            time.sleep(0.05)
        self.fail(f"{message}\n{p}")

    def toutes_ouvertes(self) -> dict:
        """Attend que les lignes des deux listes soient entièrement ouvertes et immobiles.

        Sortie : l'état du panneau.
        """
        return self.jusqua(lambda p: p["lignes"] and not p["glisse"]
                           and all(l["apparition"] == 1 for l in p["lignes"].values()), "lignes non ouvertes")

    def touche(self, *noms: str) -> None:
        """Frappe des touches dans la fenêtre du popover, l'une après l'autre. Dépendances : ipc."""
        for nom in noms:
            self.ipc("touche", nom)

    def attendre_focus(self, attendu: str, message: str = "") -> None:
        """Attend que l'arrêt nommé ait le focus.

        Erreurs : échec du test au délai, avec le focus lu. Dépendances : ipc.
        """
        fin = time.monotonic() + DELAI
        while (lu := self.ipc("focus")) != attendu and time.monotonic() < fin:
            time.sleep(0.05)
        self.assertEqual(lu, attendu, message)

    def test_popover_bluetooth_tab(self):
        # L2-32 : les arrêts, dans l'ordre de lecture et en boucle : la bascule, « Mes appareils » (un groupe, sur sa
        # première rangée), le bouton de recherche, « Appareils à proximité » (un groupe). La recherche ne tourne pas à
        # l'ouverture (D329) : le bouton est dans la boucle ; pendant une recherche, Tab le saute.
        # Hébergé dans la fenêtre d'essai : la fenêtre d'un popover offscreen n'est jamais active, aucune touche ne
        # l'atteint.
        self.ipc("heberger")
        self.ouvrir()
        self.toutes_ouvertes()
        suite = []
        for _ in range(5):
            self.touche("tab")
            suite.append(self.ipc("focus"))
        self.assertEqual(suite, ["bascule", "Bose NC 700 Headphones", "recherche", "Enceinte", "bascule"])
        self.touche("majtab", "majtab")
        self.assertEqual(self.ipc("focus"), "recherche", "Maj+Tab revient à l'arrêt précédent")
        self.touche("tab", "bas")
        self.assertEqual(self.ipc("focus"), "Enceinte", "un groupe d'une seule rangée garde le focus")
        self.assertNotRegex(self.journal(), r"TypeError|ReferenceError|Cannot read|Unable to assign|Binding loop")

    def test_popover_bluetooth_marque_bascule(self):
        # Marque P2 de la bascule d'en-tête : sous le curseur du clavier, son glyphe est à l'accent autonome (sans
        # plaque) ; le focus parti, il retrouve la couleur de l'état.
        self.ipc("heberger")
        self.ouvrir()
        self.toutes_ouvertes()

        def attendre(condition, message: str) -> dict:
            fin = time.monotonic() + DELAI
            while time.monotonic() < fin:
                m = {k: v.lower() for k, v in json.loads(self.ipc("marque")).items()}
                if condition(m):
                    return m
                time.sleep(0.05)
            self.fail(f"{message} : {m}")

        # Allumée : le glyphe garde le texte sur accent, c'est le disque qui prend l'accent autonome.
        attendre(lambda m: m["disque"] != m["accent"] and m["couleur"] != m["accent"], "marque avant tout clavier")
        self.touche("tab")
        self.attendre_focus("bascule")
        m = attendre(lambda m: m["disque"] == m["accent"], "disque sans l'accent sous le curseur")
        attendre(lambda m: m["couleur"] == m["texte"] != m["accent"], "glyphe de la bascule allumée changé")
        self.touche("tab")
        self.attendre_focus("Bose NC 700 Headphones")
        attendre(lambda m: m["disque"] != m["accent"], "disque resté à l'accent après le départ du focus")
        # Éteinte : le disque est neutre et le glyphe prend l'accent autonome.
        self.ipc("couper")
        self.jusqua(lambda p: not p["bascule"]["allumee"], "radio non coupée")
        self.touche("tab")
        self.attendre_focus("bascule")
        attendre(lambda m: m["couleur"] == m["accent"] and m["disque"] != m["accent"], "glyphe de la bascule éteinte")

    def test_popover_bluetooth_oublier_au_clavier(self):
        # Le chevron est l'action secondaire de la rangée : flèche droite y entre, gauche en revient, Entrée déplie
        # « Oublier cet appareil », qui devient un membre du groupe, sous sa ligne ; Entrée l'active.
        self.ipc("heberger")
        self.ouvrir()
        self.toutes_ouvertes()
        self.touche("tab", "tab")
        self.attendre_focus("Bose NC 700 Headphones")
        self.touche("droite")
        self.attendre_focus("chevron")
        self.touche("gauche")
        self.attendre_focus("Bose NC 700 Headphones")
        self.touche("droite", "entree")
        self.jusqua(lambda p: p["deplie"] == self.BOSE, "ligne non dépliée")
        self.assertEqual(self.ipc("focus"), "chevron", "le chevron garde le focus en dépliant")
        self.touche("bas")
        self.attendre_focus("Oublier cet appareil")
        self.touche("haut")
        self.attendre_focus("Bose NC 700 Headphones")
        self.touche("bas", "entree")
        self.attendre_journal(f"essai : oublier {self.BOSE}")
        self.jusqua(lambda p: p["deplie"] == "", "ligne restée dépliée")

    def test_popover_bluetooth_recherche_clavier(self):
        # Le bouton de recherche est un arrêt de tabulation : Entrée relance la recherche, et il garde le focus pendant
        # qu'elle tourne (l'indicateur d'activité le recouvre sans le masquer).
        self.ipc("heberger")
        self.ouvrir()
        self.toutes_ouvertes()
        self.ipc("finirRecherche")
        self.touche("tab", "tab", "tab")
        self.attendre_focus("recherche")
        self.assertEqual(self.ipc("recherche"), "false")
        self.touche("entree")
        fin = time.monotonic() + DELAI
        while self.ipc("recherche") != "true" and time.monotonic() < fin:
            time.sleep(0.05)
        self.assertEqual(self.ipc("recherche"), "true")
        self.assertEqual(self.ipc("focus"), "recherche", "focus gardé pendant la recherche")

    def test_temoins_popover_bluetooth(self):
        """Vérifie les deux témoins de défilement du popover (L2-33), « Mes appareils » et « Autres appareils » : ils ne
        prennent jamais le pointeur, restent cachés tant que leur liste tient, et deviennent utiles quand six appareils
        de plus la font dépasser.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : ouvrir, ipc, jusqua.
        """
        p = self.ouvrir()
        for nom in ("temoinMes", "temoinProches"):
            with self.subTest(temoin=nom):
                self.assertIsNotNone(p[nom])
                self.assertEqual((p[nom]["saisie"], p[nom]["souris"], p[nom]["utile"]), (False, False, False))
        self.ipc("remplir")
        p = self.jusqua(lambda p: p["temoinMes"]["utile"], "témoin de « Mes appareils » utile")
        self.assertFalse(p["temoinProches"]["utile"])
        self.ipc("remplirProches")
        p = self.jusqua(lambda p: p["temoinProches"]["utile"], "témoin de « Autres appareils » utile")
        for nom in ("temoinMes", "temoinProches"):
            with self.subTest(temoin=nom):
                self.assertEqual((p[nom]["saisie"], p[nom]["souris"]), (False, False))

    def test_temoins_bluetooth_allumes_a_l_ouverture(self):
        """Vérifie que les deux témoins s'allument à chaque ouverture du popover hébergé, dont le contenu survit aux
        fermetures, quand leurs listes dépassent : éteints après le délai, ils se rallument à la réouverture (L2-33).

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : ipc, ouvrir, jusqua, panneau.
        """
        self.ipc("heberger")
        self.ouvrir()
        self.ipc("remplir")
        self.ipc("remplirProches")
        self.jusqua(lambda p: p["temoinMes"] and p["temoinMes"]["utile"] and p["temoinProches"]["utile"],
                    "témoins utiles")
        self.jusqua(lambda p: not p["temoinMes"]["active"] and not p["temoinProches"]["active"], "témoins éteints")
        self.ipc("ouvrir", "false")
        self.ipc("ouvrir", "true")
        p = self.panneau()
        self.assertEqual((p["temoinMes"]["active"], p["temoinProches"]["active"]), (True, True))

    def test_popover_bluetooth_defile_au_clavier(self):
        # Les flèches vers le bas dans « Mes appareils », plus haut que sa fenêtre, la font défiler en glissant : la
        # rangée du curseur finit entièrement visible.
        self.ipc("heberger")
        self.ouvrir()
        self.ipc("remplir")
        self.jusqua(lambda p: len(p["mes"]) == 9, "appareils non ajoutés")
        self.toutes_ouvertes()
        self.touche("tab", "tab")
        for _ in range(7):
            self.touche("bas")
        nom = self.ipc("focus")
        adresse = next(a for a, l in self.panneau()["lignes"].items() if l["nom"] == nom)
        p = self.jusqua(lambda p: p["defile"] > 0 and abs(p["lignes"][adresse]["y"] + p["hauteurLigne"] - p["defile"]
                                                           - p["hauteurMes"]) < 1,
                        "liste défilée jusqu'à la rangée du curseur")
        self.assertLessEqual(p["lignes"][adresse]["y"] + p["hauteurLigne"], p["defile"] + p["hauteurMes"] + 1)
        # Le ressort arrêté, la liste ne revient pas à sa position d'avant (Binding sans restoreMode). Pause bornée :
        # l'essai vérifie une absence, il n'y a rien à attendre.
        time.sleep(0.8)
        q = self.panneau()
        self.assertGreater(q["defile"], 0, "la liste est revenue en arrière après le défilement")
        self.assertLessEqual(q["lignes"][adresse]["y"] + q["hauteurLigne"], q["defile"] + q["hauteurMes"] + 1)

    def test_popover_bluetooth_defile_proches_au_clavier(self):
        # Même épreuve pour « Autres appareils », dont la vue est fixée à cinq lignes : la rangée du curseur finit
        # entièrement visible.
        self.ipc("heberger")
        self.ouvrir()
        self.ipc("remplirProches")
        self.jusqua(lambda p: len(p["proches"]) == 7, "appareils proches non ajoutés")
        self.toutes_ouvertes()
        # Le focus entre dans « Autres appareils » par une rangée de cette liste (« Enceinte » ou un « Proche »).
        def chez_les_proches() -> bool:
            """Dit si le focus est sur une rangée de « Autres appareils ».

            Entrées : aucune. Sortie : vrai si le libellé du focus est celui d'une ligne proche. Erreurs : échec du
            test sur une réponse IPC illisible. Dépendances : panneau, ipc."""
            p = self.panneau()
            return self.ipc("focus") in [p["lignes"][a]["nom"] for a in p["proches"]]
        for _ in range(6):
            if chez_les_proches():
                break
            self.touche("tab")
        self.assertTrue(chez_les_proches(), "le focus n'atteint pas « Autres appareils »")
        for _ in range(7):
            self.touche("bas")
        nom = self.ipc("focus")
        adresse = next(a for a, l in self.panneau()["lignes"].items() if l["nom"] == nom)
        p = self.jusqua(lambda p: p["defileProches"] > 0 and abs(p["lignes"][adresse]["y"] + p["hauteurLigne"]
                                                                 - p["defileProches"] - p["hauteurVueProches"]) < 1,
                        "liste défilée jusqu'à la rangée du curseur")
        self.assertLessEqual(p["lignes"][adresse]["y"] + p["hauteurLigne"],
                             p["defileProches"] + p["hauteurVueProches"] + 1)
        # Pause bornée : l'essai vérifie l'absence d'un retour en arrière, il n'y a rien à attendre.
        time.sleep(0.8)
        q = self.panneau()
        self.assertGreater(q["defileProches"], 0, "la liste est revenue en arrière après le défilement")
        self.assertLessEqual(q["lignes"][adresse]["y"] + q["hauteurLigne"],
                             q["defileProches"] + q["hauteurVueProches"] + 1)

    def test_en_tete_et_listes(self):
        p = self.ouvrir()
        # L'en-tête « Mes appareils » se pose d'emblée au premier tri, comme les lignes déjà présentes.
        self.assertEqual(self.mesure()["opaciteEntete"], 1)
        self.assertEqual((p["titre"], p["etat"]), ("Bluetooth", "Bose NC 700 Headphones · 62 %"))
        self.assertEqual(p["bascule"], {"actif": True, "allumee": True})
        self.assertEqual(p["mes"], [self.BOSE, self.DEMI, self.SOURIS], "un casque sans audio n'est pas en tête")
        self.assertEqual(p["proches"], [self.ENCEINTE], "l'appareil anonyme n'a pas de ligne")
        self.assertEqual(p["lignes"][self.BOSE]["statut"], "Connecté")
        self.assertEqual(p["lignes"][self.BOSE]["icone"], "audio-headphones")
        self.assertEqual(p["lignes"][self.ENCEINTE]["nom"], "Enceinte", "le préfixe « LE- » est masqué")
        self.assertEqual(p["hauteurProches"], 5 * p["hauteurLigne"], "cinq lignes réservées aux voisins")
        self.assertEqual(p["lignes"][self.DEMI]["statut"], "", "liaison sans audio : pas « Connecté »")
        self.assertEqual((p["exclusif"], p["fermeAuDepart"], p["retenu"]), (True, True, False))
        self.assertNotRegex(self.journal(), r"TypeError|ReferenceError|Cannot read|Unable to assign|Binding loop")

    def test_lignes_sorties_ensemble(self):
        # Plusieurs lignes qui quittent la liste en même temps se retirent toutes du modèle, pas la seule dernière.
        self.ouvrir()
        self.assertTrue(self.panneau()["lignes"])
        self.ipc("vider")
        fin = time.monotonic() + DELAI
        while self.panneau()["lignes"] and time.monotonic() < fin:
            time.sleep(0.02)
        self.assertEqual(self.panneau()["lignes"], {})

    def test_ligne_sortante_reduite_garde_sa_place(self):
        # En mouvement réduit, un appareil qui quitte « Mes appareils » fond sans rendre sa place : sa hauteur et
        # l'ordonnée de la suivante ne bougent pas tant que le fondu n'est pas fini ; la place se rend alors d'un coup.
        self.ipc("reduit", "true")
        self.ouvrir()
        avant = self.toutes_ouvertes()
        premier, suivant = avant["mes"][:2]
        h, y = avant["lignes"][premier]["hauteur"], avant["lignes"][suivant]["y"]
        self.assertGreater(h, 0)
        self.ipc("retirerAppareil", premier)
        fondu = False
        fin = time.monotonic() + DELAI
        while time.monotonic() < fin:
            p = self.panneau()
            ligne = p["lignes"].get(premier)
            if not ligne or ligne["apparition"] == 0:
                break
            self.assertEqual(ligne["hauteur"], h, "la ligne qui fond garde sa hauteur")
            self.assertEqual(p["lignes"][suivant]["y"], y, "la suivante ne bouge pas pendant le fondu")
            fondu = fondu or 0 < ligne["apparition"] < 1
            time.sleep(0.01)
        self.assertTrue(fondu, "au moins un relevé en plein fondu")
        p = self.jusqua(lambda p: premier not in p["lignes"] and not p["glisse"], "la ligne n'est pas partie")
        self.assertEqual(p["lignes"][suivant]["y"], y - h)

    def test_recherche_a_la_demande(self):
        # D329 : la recherche ne part jamais à l'ouverture, seulement au bouton ; la fermeture et la destruction la
        # rendent, et une réouverture ne la relance pas.
        self.assertEqual(self.ipc("recherche"), "false")
        self.ouvrir()
        self.assertEqual(self.ipc("recherche"), "false")
        self.ipc("rechercher")
        self.assertEqual(self.ipc("recherche"), "true")
        self.ipc("ouvrir", "false")
        self.assertEqual(self.ipc("recherche"), "false")
        self.ouvrir()
        self.assertEqual(self.ipc("recherche"), "false", "une réouverture ne relance pas la recherche")
        self.ipc("rechercher")
        self.ipc("detruire")
        self.assertEqual(self.ipc("recherche"), "false")

    def test_recherche_s_arrete_seule(self):
        # D329 : la recherche s'arrête d'elle-même au bout de dureeRecherche (10 s ; raccourcie ici).
        self.ouvrir()
        self.ipc("duree", "300")
        self.ipc("rechercher")
        self.assertEqual(self.ipc("recherche"), "true")
        fin = time.monotonic() + DELAI
        while self.ipc("recherche") != "false" and time.monotonic() < fin:
            time.sleep(0.05)
        self.assertEqual(self.ipc("recherche"), "false")

    def test_reinitialiser(self):
        # Le contenu d'un popover permanent revient à neuf : « Oublier » replié, échec effacé, liste en haut.
        self.ouvrir()
        self.ipc("choisir", self.ENCEINTE)
        self.ipc("echouer", self.ENCEINTE)
        self.assertEqual(self.panneau()["lignes"][self.ENCEINTE]["statut"], "Appairage impossible")
        p = json.loads(self.ipc("puisLire", "deplier", self.SOURIS))
        self.assertEqual(p["deplie"], self.SOURIS)
        self.ipc("remplir")
        # Les lignes ajoutées s'ouvrent en s'étirant : la liste ne peut défiler qu'une fois assez haute.
        fin = time.monotonic() + DELAI
        while self.panneau()["defile"] != 40 and time.monotonic() < fin:
            self.ipc("defiler", "40")
            time.sleep(0.05)
        self.assertEqual(self.panneau()["defile"], 40)
        self.ipc("reinitialiser")
        p = self.panneau()
        self.assertEqual((p["deplie"], p["defile"]), ("", 0))
        self.assertEqual(p["lignes"][self.ENCEINTE]["statut"], "")
        # « Autres appareils » se vérifie après un premier retour à neuf : le repli de « Oublier » ci-dessus remet
        # déjà la colonne en page et ferait croire à un retour en haut que seule la liste doit au second.
        self.ipc("remplirProches")
        fin = time.monotonic() + DELAI
        while self.panneau()["defileProches"] != 40 and time.monotonic() < fin:
            self.ipc("defilerProches", "40")
            time.sleep(0.05)
        self.assertEqual(self.panneau()["defileProches"], 40)
        self.ipc("reinitialiser")
        self.assertEqual(self.panneau()["defileProches"], 0)

    def test_reinitialiser_ne_coupe_pas_un_appairage(self):
        # Un appairage en cours n'est pas annulé : la ligne reste occupée et le popover retenu.
        self.ouvrir()
        p = json.loads(self.ipc("puisLire", "choisir", self.ENCEINTE))
        self.assertTrue(p["occupe"])
        self.ipc("reinitialiser")
        p = self.panneau()
        self.assertEqual((p["occupe"], p["retenu"]), (True, True))
        self.assertEqual(p["lignes"][self.ENCEINTE]["statut"], "Appairage…")

    def test_aucun_glissement_popover_ferme(self):
        # Dans l'arbre hébergé, un popover fermé garde son contenu construit mais invisible : un changement de tri
        # n'y anime plus aucune ligne. Visible, le même changement fait bien glisser les lignes (témoin).
        self.ouvrir()
        self.ipc("connecter", self.SOURIS, "true")
        fin = time.monotonic() + DELAI
        while not self.panneau()["glisse"]:
            self.assertLess(time.monotonic(), fin, "témoin : aucune ligne ne glisse popover ouvert")
            time.sleep(0.01)
        fin = time.monotonic() + DELAI
        while self.panneau()["glisse"]:
            self.assertLess(time.monotonic(), fin, "ligne toujours en mouvement")
            time.sleep(0.05)
        self.ipc("cacherPanneau", "true")
        self.ipc("connecter", self.SOURIS, "false")
        fin = time.monotonic() + 1
        while time.monotonic() < fin:
            self.assertFalse(self.panneau()["glisse"], "une ligne glisse popover fermé")
            time.sleep(0.02)
        self.assertNotRegex(self.journal(), r"TypeError|ReferenceError|Cannot read|Unable to assign|Binding loop")

    def test_fondus(self):
        # Contenu éteint, disque plein : la bascule reste pleine, le reste de l'en-tête disparaît. Par défaut, tout est
        # plein.
        p = self.ouvrir()
        self.assertEqual((p["fonduContenu"], p["fonduDisque"]), (1, 1))
        self.assertEqual(json.loads(self.ipc("fondus", "0", "1")), {"bascule": 1, "titre": 0})
        self.assertEqual(json.loads(self.ipc("fondus", "0", "0")), {"bascule": 0, "titre": 0})
        self.assertEqual(json.loads(self.ipc("fondus", "1", "1")), {"bascule": 1, "titre": 1})

    def test_clics(self):
        self.ouvrir()
        self.ipc("choisir", self.ENCEINTE)
        self.attendre_journal(f"essai : appairer {self.ENCEINTE}")
        self.ipc("choisir", self.BOSE)
        self.attendre_journal(f"essai : basculer {self.BOSE}")

    def test_oublier(self):
        self.ouvrir()
        p = json.loads(self.ipc("puisLire", "deplier", self.SOURIS))
        self.assertEqual(p["deplie"], self.SOURIS)
        self.assertTrue(p["retenu"], "le popover reste ouvert tant que « Oublier » est déplié")
        self.ipc("oublier")
        self.attendre_journal(f"essai : oublier {self.SOURIS}")
        self.assertEqual(self.panneau()["deplie"], "")

    def test_ligne_occupee_et_popover_retenu(self):
        # Pendant un appairage, un second clic ne relance rien, et le popover reste ouvert pour en montrer l'issue
        # (relecture finale, I2 et I3).
        self.ouvrir()
        p = json.loads(self.ipc("puisLire", "choisir", self.ENCEINTE))
        self.assertTrue(p["retenu"])
        self.ipc("choisir", self.ENCEINTE)
        self.assertEqual(self.journal().count(f"essai : appairer {self.ENCEINTE}"), 1)
        p = json.loads(self.ipc("puisLire", "echouer", self.ENCEINTE))
        self.assertFalse(p["retenu"])

    def test_clic_sur_liaison_sans_audio_connecte(self):
        # Un clic sur un casque relié sans audio relance la connexion (le factice journalise basculer ; l'état réel
        # connecte, puisqu'il n'est pas prêt).
        self.ouvrir()
        self.ipc("choisir", self.DEMI)
        self.attendre_journal(f"essai : basculer {self.DEMI}")

    def test_echec_appairage(self):
        self.ouvrir()
        self.ipc("choisir", self.ENCEINTE)
        self.ipc("echouer", self.ENCEINTE)
        self.assertEqual(self.panneau()["lignes"][self.ENCEINTE]["statut"], "Appairage impossible")

    def test_appairage_reussi(self):
        # L'appareil appairé passe des voisins à « Mes appareils ».
        self.ouvrir()
        self.ipc("appaire", self.ENCEINTE)
        fin = time.monotonic() + DELAI
        while self.ENCEINTE not in (p := self.panneau())["mes"] and time.monotonic() < fin:
            time.sleep(0.05)
        self.assertIn(self.ENCEINTE, p["mes"])
        self.assertNotIn(self.ENCEINTE, p["proches"])

    def sans_erreur(self) -> None:
        """Vérifie que le journal ne contient aucune lecture d'objet nul. Erreurs : échec du test sinon."""
        self.assertNotIn("Cannot read", self.journal())

    def tearDown(self):
        """Clôt chaque test de la classe : le journal ne doit pas contenir « Cannot read », puis la coque s'arrête.

        Entrées : aucune. Sortie : aucune. Erreurs : échec du test si le journal en porte un ; la coque est arrêtée
        dans tous les cas. Dépendances : sans_erreur ; le tearDown parent, qui efface le journal (d'où l'ordre).
        """
        try:
            self.sans_erreur()
        finally:
            super().tearDown()

    def mesure(self) -> dict:
        """Gel, hauteurs et clés des deux listes, décodés. Dépendances : ipc."""
        return json.loads(self.ipc("mesure"))

    def attendre_mesure(self, condition, message: str) -> dict:
        """Attend qu'une condition sur la mesure des listes devienne vraie. Erreurs : échec au délai, avec la mesure."""
        fin = time.monotonic() + DELAI
        while time.monotonic() < fin:
            if condition(m := self.mesure()):
                return m
            time.sleep(0.05)
        self.fail(f"{message}\n{m}")

    def test_listes_figees_au_survol(self):
        # L2-57 : le pointeur posé sur une ligne fige les deux listes (clés et hauteurs) ; un appareil trouvé alors ne
        # paraît qu'au départ du pointeur.
        self.ouvrir()
        self.toutes_ouvertes()
        self.ipc("survoler", "Souris")
        avant = self.attendre_mesure(lambda m: m["survol"], "survol des listes non pris")
        self.assertTrue(avant["gel"])
        self.ipc("ajouter", "Clavier", "01:02:03:04:05:06")
        time.sleep(0.5)
        apres = self.mesure()
        self.assertEqual((apres["cleProches"], apres["hauteurProches"], apres["hauteurMes"]),
                         (avant["cleProches"], avant["hauteurProches"], avant["hauteurMes"]))
        self.assertNotIn("01:02:03:04:05:06", apres["cleProches"])
        self.ipc("survoler", "")
        self.attendre_mesure(lambda m: "01:02:03:04:05:06" in m["cleProches"], "« Clavier » absent au départ")

    def test_survol_de_l_entete_intermediaire_fige(self):
        # Passer d'une liste à l'autre traverse l'en-tête « Appareils à proximité » : il fait partie de la zone de gel,
        # sans quoi le tri en attente s'appliquerait pendant le passage.
        self.ouvrir()
        self.toutes_ouvertes()
        self.ipc("survoler", "Appareils à proximité")
        self.attendre_mesure(lambda m: m["survol"], "survol de l'en-tête non pris")
        self.ipc("ajouter", "Clavier", "01:02:03:04:05:06")
        time.sleep(0.5)
        self.assertNotIn("01:02:03:04:05:06", self.mesure()["cleProches"])

    def test_survol_du_bouton_ne_fige_pas(self):
        # Point de vigilance 1 : seul le survol des deux listes fige, jamais celui du bouton de recherche, ici pendant
        # une recherche.
        self.ouvrir()
        self.toutes_ouvertes()
        self.ipc("rechercher")
        self.ipc("survoler", "recherche")
        time.sleep(0.3)
        self.assertFalse(self.mesure()["survol"], "le bouton de recherche fige les listes")
        self.ipc("ajouter", "Clavier", "01:02:03:04:05:06")
        self.attendre_mesure(lambda m: "01:02:03:04:05:06" in m["cleProches"], "« Clavier » absent")

    def test_ligne_disparue_reste_pendant_le_gel(self):
        # Un voisin qui disparaît pendant le gel (BlueZ retire ses appareils temporaires 30 s après une recherche)
        # garde sa ligne, à l'instantané de son nom, jusqu'au départ du pointeur : rien ne remonte sous lui (A3).
        clavier = "01:02:03:04:05:06"
        self.ouvrir()
        self.ipc("ajouter", "Clavier", clavier)
        self.attendre_mesure(lambda m: clavier in m["cleProches"], "« Clavier » absent")
        self.toutes_ouvertes()
        self.ipc("survoler", "Enceinte")
        avant = self.attendre_mesure(lambda m: m["survol"], "survol des listes non pris")
        self.ipc("retirer", clavier)
        time.sleep(0.5)
        apres = self.mesure()
        self.assertEqual((apres["cleProches"], apres["hauteurProches"], apres["hauteurMes"]),
                         (avant["cleProches"], avant["hauteurProches"], avant["hauteurMes"]))
        ligne = self.panneau()["lignes"][clavier]
        self.assertEqual((ligne["nom"], ligne["apparition"]), ("Clavier", 1))
        self.ipc("survoler", "")
        self.jusqua(lambda p: clavier not in p["lignes"], "ligne du « Clavier » restée après le dégel")

    def test_ligne_disparue_inerte(self):
        # Pendant le gel, la ligne d'un appareil disparu ne lance rien : ni Entrée, ni clic, ni chevron (A3). Le gel
        # est tenu ici par « Oublier » déplié sous Bose : hébergé pour recevoir les touches, le popover ne reçoit pas le
        # survol simulé.
        self.ipc("heberger")
        self.ouvrir()
        self.toutes_ouvertes()
        self.touche("tab", "tab", "tab", "tab")
        self.attendre_focus("Enceinte")
        self.ipc("deplier", self.BOSE)
        self.attendre_mesure(lambda m: m["gel"], "listes non gelées")
        self.ipc("retirer", self.ENCEINTE)
        self.ipc("retirer", self.SOURIS)
        self.touche("entree")
        self.ipc("choisir", self.ENCEINTE)
        self.ipc("choisir", self.SOURIS)
        self.ipc("deplier", self.SOURIS)
        time.sleep(0.3)
        p = self.panneau()
        self.assertEqual(p["deplie"], self.BOSE, "le chevron d'une ligne disparue a déplié « Oublier »")
        self.assertEqual([p["lignes"][a]["apparition"] for a in (self.ENCEINTE, self.SOURIS)], [1, 1])
        self.assertNotIn(f"essai : appairer {self.ENCEINTE}", self.journal())
        self.assertNotIn(f"essai : basculer {self.SOURIS}", self.journal())

    def test_oubli_du_dernier_appareil_pendant_le_gel(self):
        # Oublier le dernier appareil appairé, pointeur sur les listes : sa ligne se referme aussitôt, suite du geste
        # de JuneI, et l'en-tête « Mes appareils » s'en va avec elle au lieu de rester au-dessus d'une liste vide
        # (A3).
        self.ouvrir()
        self.ipc("retirer", self.BOSE)
        self.ipc("retirer", self.DEMI)
        self.jusqua(lambda p: p["mes"] == [self.SOURIS] and set(p["lignes"]) == {self.SOURIS, self.ENCEINTE},
                    "appareils non retirés")
        self.toutes_ouvertes()
        self.ipc("survoler", "Souris")
        self.attendre_mesure(lambda m: m["survol"], "survol des listes non pris")
        self.ipc("deplier", self.SOURIS)
        self.ipc("oublier")
        self.attendre_journal(f"essai : oublier {self.SOURIS}")
        m = self.attendre_mesure(lambda m: not m["entete"], "en-tête « Mes appareils » resté sur une liste vide")
        self.assertTrue(m["gel"], "le gel a cessé : l'essai ne prouve rien")
        self.jusqua(lambda p: p["lignes"][self.SOURIS]["apparition"] == 0, "ligne oubliée restée ouverte")

    def test_deux_oublis_dans_un_meme_gel(self):
        # Deux oublis coup sur coup, sans dégel entre eux : la ligne oubliée la première ne revient pas en fantôme
        # inerte quand la seconde se referme, et l'en-tête « Mes appareils » s'en va avec la dernière (relecture
        # ciblée de A3).
        self.ouvrir()
        self.ipc("retirer", self.BOSE)
        self.jusqua(lambda p: p["mes"] == [self.DEMI, self.SOURIS] and self.BOSE not in p["lignes"],
                    "Bose non retiré")
        self.toutes_ouvertes()
        self.ipc("survoler", "Souris")
        self.attendre_mesure(lambda m: m["survol"], "survol des listes non pris")
        self.ipc("deplier", self.SOURIS)
        self.ipc("oublier")
        self.attendre_journal(f"essai : oublier {self.SOURIS}")
        self.jusqua(lambda p: p["lignes"][self.SOURIS]["apparition"] == 0, "Souris non refermée")
        self.ipc("deplier", self.DEMI)
        self.ipc("oublier")
        self.attendre_journal(f"essai : oublier {self.DEMI}")
        m = self.attendre_mesure(lambda m: not m["entete"], "en-tête « Mes appareils » resté pour une ligne fantôme")
        self.assertTrue(m["gel"], "le gel a cessé : l'essai ne prouve rien")
        p = self.jusqua(lambda p: p["lignes"][self.DEMI]["apparition"] == 0, "seconde ligne oubliée restée ouverte")
        self.assertEqual(p["lignes"][self.SOURIS]["apparition"], 0, "la ligne oubliée la première est revenue")

    def test_gel_leve_par_une_ligne_occupee(self):
        # Une ligne occupée par une demande de JuneI lève le gel : l'appareil qu'il vient de choisir gagne sa place.
        self.ouvrir()
        self.toutes_ouvertes()
        self.ipc("survoler", "Souris")
        self.attendre_mesure(lambda m: m["survol"], "survol des listes non pris")
        self.ipc("choisir", self.ENCEINTE)
        self.jusqua(lambda p: p["occupe"], "ligne non occupée")
        self.ipc("ajouter", "Clavier", "01:02:03:04:05:06")
        self.attendre_mesure(lambda m: "01:02:03:04:05:06" in m["cleProches"], "« Clavier » absent")

    def test_echec_en_couleur_d_erreur(self):
        # L2-57 : le message d'un échec s'écrit en color.error ; l'encre rejoint la cible au ressort des états.
        self.ouvrir()
        self.toutes_ouvertes()
        self.ipc("choisir", self.ENCEINTE)
        self.ipc("echouer", self.ENCEINTE)
        fin = time.monotonic() + 2
        while (e := json.loads(self.ipc("echecs", self.ENCEINTE)))["couleur"].lower() != e["erreur"].lower() \
                and time.monotonic() < fin:
            time.sleep(0.05)
        self.assertEqual(e["couleur"].lower(), e["erreur"].lower())

    def test_oublier_efface_l_echec(self):
        # Point de vigilance 3 : l'échec d'un appareil appairé disparaît avec lui quand JuneI l'oublie.
        self.ouvrir()
        self.toutes_ouvertes()
        self.ipc("echouer", self.SOURIS)
        self.assertIn(self.SOURIS, json.loads(self.ipc("echecs", self.SOURIS))["erreurs"])
        self.ipc("deplier", self.SOURIS)
        self.ipc("oublier")
        self.attendre_journal(f"essai : oublier {self.SOURIS}")
        self.assertNotIn(self.SOURIS, json.loads(self.ipc("echecs", self.BOSE))["erreurs"])

    def test_recherche_reste_au_tab(self):
        # L2-57 : pendant une recherche, Tab s'arrête encore sur le bouton ; Entrée n'y relance rien.
        self.ipc("heberger")
        self.ouvrir()
        self.toutes_ouvertes()
        self.ipc("rechercher")
        self.assertEqual(self.ipc("recherche"), "true")
        self.touche("tab", "tab", "tab")
        self.attendre_focus("recherche")
        relances = self.journal().count("essai : recherche")
        self.touche("entree")
        time.sleep(0.3)
        self.assertEqual(self.ipc("recherche"), "true", "la recherche tourne toujours")
        self.assertEqual(self.journal().count("essai : recherche"), relances, "Entrée a relancé une recherche")

    def test_grains_en_sourdine_hors_du_curseur(self):
        # L2-57 : pendant une recherche, les grains sont à l'accent atténué ; le curseur du clavier sur le bouton les
        # rend à l'accent plein. Le ressort de couleur a besoin d'un peu de temps : lecture bornée à 2 s.
        self.ipc("heberger")
        self.ouvrir()
        self.toutes_ouvertes()
        self.ipc("rechercher")

        def attendre(cle: str) -> None:
            fin = time.monotonic() + 2
            while (a := json.loads(self.ipc("activiteRecherche")))["couleur"].lower() != a[cle].lower() \
                    and time.monotonic() < fin:
                time.sleep(0.05)
            self.assertEqual(a["couleur"].lower(), a[cle].lower(), f"grains hors de {cle}")

        attendre("sourdine")
        self.touche("tab", "tab", "tab")
        self.attendre_focus("recherche")
        attendre("active")

    def test_radio_coupee(self):
        self.ouvrir()
        p = json.loads(self.ipc("puisLire", "couper", ""))
        self.assertEqual((p["mes"], p["proches"], p["etat"]), ([], [], "Désactivé"))
        self.assertEqual(p["bascule"]["allumee"], False)
        self.assertEqual(self.ipc("recherche"), "false")
