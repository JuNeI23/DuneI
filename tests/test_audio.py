"""Bibliothèque audio.js — filtres, pourcentage, icônes et annonces de l'audio (L2-12), éprouvés dans un vrai
Quickshell sans fenêtre. Ignoré sans session Wayland ou sans Quickshell, comme les autres tests de coque.
"""
import json
import re
import shutil
import os
import subprocess
import time
import unittest

from tests.test_coque_theme import DELAI, QS, ROOT, EssaiCoque

ESSAI = ROOT / "coque" / "Audio" / "essai"


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class AudioJsTest(EssaiCoque, unittest.TestCase):
    """Appelle chaque fonction de audio.js par l'IPC de la coque d'essai de l'audio."""

    essai = ESSAI
    teintes = (55,)

    def setUp(self):
        super().setUp()
        self.lancer(self.dir)
        self.attendre("audio : prêt")

    def appeler(self, fonction: str, *args) -> str:
        """Appelle une fonction de audio.js et rend sa valeur encodée en JSON.

        Entrées : fonction — nom exporté par audio.js ; args — ses arguments, transmis en JSON dans {"args": [...]}.
        Sortie : le JSON retourné, ou la chaîne « erreur : <message> » si la fonction lève.
        Erreurs : CalledProcessError si l'appel IPC échoue. Dépendances : qs, lancer.
        """
        return subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "audio", "appeler", fonction,
                               json.dumps({"args": list(args)})], check=True, capture_output=True, text=True,
                              timeout=DELAI).stdout.strip()

    def test_filtres(self):
        sortie = {"audio": {}, "isSink": True, "isStream": False}
        flux = {"audio": {}, "isSink": True, "isStream": True}
        micro = {"audio": {}, "isSink": False, "isStream": False}
        self.assertEqual(self.appeler("estSortie", sortie), "true")
        self.assertEqual(self.appeler("estSortie", flux), "false")
        self.assertEqual(self.appeler("estEntree", micro), "true")
        self.assertEqual(self.appeler("estSortie", {"audio": None, "isSink": True, "isStream": False}), "false")

    def test_pourcent_borne(self):
        self.assertEqual(self.appeler("pourcent", 0.7499847), "75")
        self.assertEqual(self.appeler("pourcent", 1.3), "100")
        self.assertEqual(self.appeler("pourcent", -0.1), "0")
        self.assertEqual(self.appeler("pourcent", None), "0")

    def test_icone_appareil(self):
        ia = lambda n, e: json.loads(self.appeler("iconeAppareil", n, e))
        self.assertEqual(ia({"name": "bluez_output.4C_87_5D", "properties": {}}, False), "audio-headphones")
        self.assertEqual(ia({"name": "alsa_output.pci", "properties": {}}, False), "audio-speakers")
        self.assertEqual(ia({"name": "alsa_input.pci", "description": "Ryzen HD Audio Controller Stereo Microphone",
                             "properties": {}}, True), "audio-headset")
        self.assertEqual(ia({"name": "alsa_input.pci", "description": "Ryzen HD Audio Controller Digital Microphone",
                             "properties": {}}, True), "audio-input-microphone")

    def test_nature_appareil(self):
        # L'aide d'une rangée d'appareil de la page Son (L2-66) : Bluetooth, USB et HDMI par le nom du nœud, la prise
        # casque par l'icône d'audio.js ou le nom de la route, sinon l'appareil intégré, accordé au nom qu'il suit.
        na = lambda n, e: json.loads(self.appeler("natureAppareil", n, e))
        self.assertEqual(na({"name": "bluez_output.4C_87_5D_A2_58_8A.1"}, False), "Bluetooth")
        self.assertEqual(na({"name": "bluez_input.4C:87:5D:A2:58:8A"}, True), "Bluetooth")
        self.assertEqual(na({"name": "alsa_output.usb-Focusrite_Scarlett-00.analog-stereo"}, False), "USB")
        self.assertEqual(na({"name": "alsa_output.pci-0000_33_00.1.HiFi__HDMI1__sink"}, False), "HDMI")
        self.assertEqual(na({"name": "alsa_output.pci-0000_33_00.6.HiFi__Speaker__sink",
                             "description": "Ryzen HD Audio Controller Speaker"}, False), "Intégrés")
        self.assertEqual(na({"name": "alsa_output.pci-0000_33_00.6.HiFi__Headphones__sink"}, False), "Prise casque")
        self.assertEqual(na({"name": "alsa_input.pci-0000_33_00.6.HiFi__Mic1__source",
                             "description": "Ryzen HD Audio Controller Digital Microphone"}, True), "Intégré")
        self.assertEqual(na({"name": "alsa_input.pci-0000_33_00.6.HiFi__Mic2__source",
                             "description": "Ryzen HD Audio Controller Stereo Microphone"}, True), "Prise casque")

    def test_libelle(self):
        # Les appareils internes prennent un nom court, les autres gardent la description de PipeWire (L2-96).
        pci = "alsa_{}.pci-0000_33_00.6.HiFi__{}__{}"
        for nom, description, attendu in (
                (pci.format("output", "Speaker", "sink"), "Ryzen HD Audio Controller Speaker", "Haut-parleurs"),
                (pci.format("output", "Headphones", "sink"), "Ryzen HD Audio Controller Headphones", "Casque"),
                (pci.format("output", "HDMI3", "sink"), "Radeon HDMI / DisplayPort 3 Output", "Écran HDMI 3"),
                (pci.format("input", "Mic1", "source"), "Ryzen HD Audio Controller Digital Microphone", "Micro numérique"),
                (pci.format("input", "Mic2", "source"), "Ryzen HD Audio Controller Stereo Microphone", "Micro du casque"),
                ("bluez_output.4C_87", "Bose NC 700", "Bose NC 700"), ("alsa_output.usb-X__Speaker__sink", "DAC", "DAC")):
            self.assertEqual(json.loads(self.appeler("libelle", {"name": nom, "description": description})), attendu)

    def test_annonce_micro(self):
        a = json.loads(self.appeler("annonce", "micro", None, None, False, True))
        self.assertEqual(a, {"genre": "micro", "appareil": "", "texte": "Micro coupé", "coupe": True})

    def test_annonce_son(self):
        # La bascule de la sourdine de la sortie annonce « Coupé » ou « Son actif » ; le volume seul n'a pas de texte.
        for muet, texte in ((True, "Coupé"), (False, "Son actif")):
            a = json.loads(self.appeler("annonce", "son", None, None, muet, False))
            self.assertEqual(a, {"genre": "son", "appareil": "", "texte": texte, "coupe": muet})
        self.assertEqual(json.loads(self.appeler("annonce", "volume", None, None, False, False))["texte"], "")

    def test_annonce_butee(self):
        # La butée du volume voyage dans l'annonce « volume » ; vide par défaut.
        self.assertEqual(json.loads(self.appeler("annonce", "volume", None, None, False, False, "haut"))["butee"], "haut")
        self.assertEqual(json.loads(self.appeler("annonce", "volume", None, None, False, False))["butee"], "")

    def test_dans_garde(self):
        self.assertEqual(self.appeler("dansGarde", 999, 1000), "true")
        self.assertEqual(self.appeler("dansGarde", 1000, 1000), "false")

    def test_fusion(self):
        self.assertEqual(self.appeler("fusionner", "entree", 0, 999), "true")
        self.assertEqual(self.appeler("fusionner", "entree", 0, 1000), "false")
        self.assertEqual(self.appeler("fusionner", "sortie", 0, 10), "false")

    def test_flux_lecture(self):
        self.assertEqual(self.appeler("estFluxLecture", {"isStream": True, "isSink": True, "audio": {}}), "true")
        self.assertEqual(self.appeler("estFluxLecture", {"isStream": True, "isSink": False, "audio": {}}), "false")
        self.assertEqual(self.appeler("estFluxLecture", {"isStream": False, "isSink": True, "audio": {}}), "false")

    def test_flux_masques(self):
        m = lambda p: self.appeler("fluxMasque", p)
        self.assertEqual(m({"application.name": "Firefox", "media.name": "YouTube"}), "false")
        for p in ({"application.name": "DuneI"}, {"stream.monitor": "true"}, {"media.category": "Monitor"},
                  {"media.category": "Manager"}, {"node.link-group": "x"}, {"node.virtual": "true"},
                  {"media.role": "event"}, {"media.role": "Notification"}):
            self.assertEqual(m(p), "true", p)

    def test_nom_et_aide(self):
        nom = lambda p, n: json.loads(self.appeler("nomFlux", p, n))
        aide = lambda p, n: json.loads(self.appeler("aideFlux", p, n))
        self.assertEqual(nom({"application.name": "Firefox"}, "Firefox"), "Firefox")
        self.assertEqual(nom({}, "spotify"), "spotify")
        self.assertEqual(aide({"application.name": "Firefox", "media.name": "Dune — YouTube"}, "Firefox"), "Dune — YouTube")
        self.assertEqual(aide({"application.name": "Steam", "media.name": "Steam"}, "Steam"), "")
        for generique in ("Playback", "AudioStream", "audio stream", " playback "):
            self.assertEqual(aide({"application.name": "Jeu", "media.name": generique}, "Jeu"), "", generique)

    def test_icone_et_recherche(self):
        self.assertEqual(json.loads(self.appeler("iconeFlux", {"application.icon-name": "firefox"})), "firefox")
        self.assertEqual(json.loads(self.appeler("iconeFlux", {})), "")
        self.assertEqual(json.loads(self.appeler("rechercheFlux", {"application.process.binary": "firefox",
                                                                    "application.name": "Firefox"})), "firefox")
        self.assertEqual(json.loads(self.appeler("rechercheFlux", {"application.name": "Steam"})), "Steam")

    def test_flux_proprietes_absentes(self):
        # Les propriétés d'un nœud peuvent n'être pas encore liées : aucune de ces fonctions ne doit lever.
        self.assertEqual(self.appeler("fluxMasque", None), "false")
        self.assertEqual(json.loads(self.appeler("nomFlux", None, "spotify")), "spotify")
        self.assertEqual(json.loads(self.appeler("aideFlux", None, "spotify")), "")
        self.assertEqual(json.loads(self.appeler("iconeFlux", None)), "")
        self.assertEqual(json.loads(self.appeler("rechercheFlux", None)), "")

    def test_bluetooth(self):
        self.assertEqual(self.appeler("estMicroBluetooth", {"name": "bluez_input.4C:87:5D:A2:58:8A"}), "true")
        self.assertEqual(self.appeler("estMicroBluetooth", {"name": "alsa_input.pci-0000_33_00.6.HiFi__Mic1__source"}), "false")
        self.assertEqual(self.appeler("estMicroBluetooth", {"name": "bluez_output.4C_87_5D_A2_58_8A.1"}), "false")
        self.assertEqual(self.appeler("estMicroBluetooth", None), "false")

    def test_position_niveau(self):
        p = lambda c, plancher=-60: json.loads(self.appeler("positionNiveau", c, plancher))
        self.assertEqual((p(0), p(1), p(1.2), p(0.1), p(-0.5)), (0, 1, 1, 0, 0))
        self.assertAlmostEqual(p(10 ** -0.5), 0.5, places=6)   # crête cubique 0,316 : −30 dB
        # Un plancher nul ou positif ne gradue rien ; une crête qui n'est pas un nombre fini ne donne pas de bande (le
        # JSON de l'appel ne porte ni NaN ni Infinity : un texte et un booléen en tiennent lieu).
        self.assertEqual((p(0.5, 0), p(0.5, 6), p("crête"), p(True)), (0, 0, 0, 0))

    def test_retomber(self):
        r = lambda *a: float(self.appeler("retomber", *a))
        self.assertAlmostEqual(r(0.8, 0.2, 500, 1000), 0.3)
        self.assertEqual((r(0.8, 0.5, 500, 1000), r(0.2, 0.6, 16, 1000), r(0.8, 0.2, 16, 0)), (0.5, 0.6, 0.2))

    def test_presents(self):
        pr = lambda a, t: json.loads(self.appeler("presents", a, t, 500))
        self.assertEqual(pr({"b": 1000, "a": 1200}, 1600), ["b"])
        self.assertEqual(pr({"b": 1000, "a": 1100}, 1600), ["b", "a"])
        self.assertEqual(pr({}, 1600), [])

    def test_flux_caches(self):
        # La carte Applications ne replie que deux flux ou plus : jamais « Afficher les 1 autres… ».
        fc = lambda n: json.loads(self.appeler("fluxCaches", n, 5))
        self.assertEqual([fc(n) for n in (0, 5, 6, 7, 9)], [0, 0, 0, 2, 4])

    def test_ordonner_flux(self):
        o = lambda l, v, f: json.loads(self.appeler("ordonnerFlux", l, v, f))
        L = lambda c, i=False, p=False: {"cle": c, "inerte": i, "part": p}
        self.assertEqual(o([], ["a", "b"], False), [L("a"), L("b")])
        self.assertEqual(o([L("a"), L("b")], ["b", "c"], False), [L("a", p=True), L("b"), L("c")])
        self.assertEqual(o([L("a"), L("b")], ["b", "c"], True), [L("a", i=True), L("b"), L("c")])
        self.assertEqual(o([L("a", i=True), L("b")], ["a", "b"], True), [L("a"), L("b")])
        self.assertEqual(o([L("a", i=True), L("b")], ["b"], False), [L("a", p=True), L("b")])
        self.assertEqual(o([L("a", p=True), L("b")], ["a", "b"], False), [L("a"), L("b")])
        self.assertEqual(o([L("a", p=True), L("b")], ["b"], True), [L("a", p=True), L("b")])


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class PopoverAudioTest(EssaiCoque, unittest.TestCase):
    """Le popover audio, ouvert dans une fenêtre offscreen sur un état et des nœuds factices.

    La coque d'essai remplace EtatAudio par un objet factice : aucune action ne touche PipeWire, chaque action
    journalise « essai : <action> <nom> ». Sorties : « Haut-parleurs » (défaut) et « Bose NC 700 » ; entrées :
    « Micro intégré » (défaut) et « Prise casque ». Volume 50 %, micro 100 %, rien de coupé.
    """

    essai = ESSAI / "popover"
    teintes = (55,)
    environnement = {"QT_QPA_PLATFORM": "offscreen"}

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

    def attendre_panneau(self, test) -> dict:
        """Attend que l'état du panneau vérifie un prédicat (les teintes suivent un fondu).

        Entrée : test, fonction(dict) → bool. Sortie : le dernier état lu. Erreurs : aucune ; l'appelant vérifie.
        """
        fin = time.monotonic() + DELAI
        while not test(p := self.panneau()) and time.monotonic() < fin:
            time.sleep(0.05)
        return p

    def couleurs(self) -> dict:
        """Couleurs du thème par défaut de la teinte 55, en minuscules. Dépendances : vue."""
        return {k: v.lower() for k, v in self.vue(55)["color"].items() if isinstance(v, str)}

    def test_contenu_et_ligne_active(self):
        p = self.ouvrir()
        c = self.couleurs()
        self.assertEqual((p["titre"], p["sousTitre"]), ("Son", "Haut-parleurs · 50 %"))
        # Pas de bascule ronde : l'hôte n'a pas à retenir le disque du popover précédent.
        self.assertFalse(p["disque"])
        self.assertEqual((p["sectionSortie"], p["sectionMicro"]), ("Sortie", "Micro"))
        self.assertEqual([s["nom"] for s in p["sorties"]], ["Haut-parleurs", "Bose NC 700"])
        self.assertEqual([e["nom"] for e in p["entrees"]], ["Micro intégré", "Prise casque"])
        actif, autre = p["sorties"]
        self.assertEqual((actif["pleine"], actif["gras"], actif["icone"]), (True, True, "audio-speakers"))
        self.assertEqual((actif["teinteIcone"], actif["teinteTexte"]), (c["accentStandalone"], c["textEmphasis"]))
        self.assertEqual((autre["pleine"], autre["gras"], autre["icone"]), (False, False, "audio-headphones"))
        self.assertEqual((autre["teinteIcone"], autre["teinteTexte"]), (c["textSecondary"], c["textSecondary"]))
        self.assertEqual(p["jaugeSon"], {"valeur": 50, "coupe": False, "icone": "audio-volume-medium", "pas": 1})
        self.assertEqual(p["jaugeMicro"], {"valeur": 100, "coupe": False, "icone": "microphone-sensitivity-high",
                                           "pas": 1})
        self.assertEqual((p["exclusif"], p["fermeAuDepart"]), (True, True))
        self.assertNotRegex(self.journal(), r"TypeError|ReferenceError|Cannot read|Unable to assign|Binding loop")

    def test_reglages_ouvre_la_page_son(self):
        # La rangée est active ; l'activer ouvre Paramètres sur la page Son et ferme le popover, comme le lien du réseau.
        self.assertEqual(self.ouvrir()["reglages"], {"texte": "Réglages du son…", "actif": True})
        self.assertEqual(json.loads(self.ipc("parametres")), {"page": "notifications", "ouverte": False, "ouvert": True})
        self.ipc("activerReglages")
        self.assertEqual(json.loads(self.ipc("parametres")), {"page": "son", "ouverte": True, "ouvert": False})

    def test_choisir_sortie_et_entree(self):
        self.ouvrir()
        self.ipc("choisir", "sorties", "Bose NC 700")
        self.ipc("choisir", "entrees", "Prise casque")
        self.assertIn("essai : choisirSortie Bose NC 700", self.journal())
        self.assertIn("essai : choisirEntree Prise casque", self.journal())

    def test_icone_bascule_sans_regler(self):
        self.ouvrir()
        self.ipc("cliquerIcone", "jaugeSon")
        self.ipc("cliquerIcone", "jaugeMicro")
        self.assertIn("essai : basculerSon", self.journal())
        self.assertIn("essai : basculerMicro", self.journal())
        self.assertNotIn("reglerVolume", self.journal())
        self.assertNotIn("reglerMicro", self.journal())

    def test_glisser_regle_sans_basculer(self):
        # Pendant le glisser, la poignée suit la souris : le ressort de la valeur ne la ramène pas en arrière.
        self.ouvrir()
        p = json.loads(self.ipc("glisser", "jaugeSon", "20"))
        self.assertEqual(p["jaugeSon"]["valeur"], 20)
        self.assertIn("essai : reglerVolume 20", self.journal())
        self.ipc("glisser", "jaugeMicro", "30")
        self.assertIn("essai : reglerMicro 30", self.journal())
        self.assertNotIn("basculer", self.journal())

    def test_valeur_externe_suivie(self):
        # Un changement venu d'ailleurs (touche F3) fait glisser la jauge jusqu'au nouveau niveau.
        self.ouvrir()
        self.ipc("poser", "volume", "80")
        p = self.attendre_panneau(lambda p: p["jaugeSon"]["valeur"] == 80)
        self.assertEqual((p["jaugeSon"]["valeur"], p["sousTitre"]), (80, "Haut-parleurs · 80 %"))

    def test_pas_clavier_pendant_un_glissement(self):
        # Un pas au clavier pendant que la jauge glisse vers un niveau venu d'ailleurs garde la valeur du pas : le
        # ressort n'est posé que sous le glisser de la souris, sinon il ramènerait la jauge au niveau en vol.
        self.ouvrir()
        self.assertEqual(self.ipc("pasClavier", "jaugeSon", "80"), "51")
        self.assertIn("essai : reglerVolume 51", self.journal())
        p = self.attendre_panneau(lambda p: p["jaugeSon"]["valeur"] == 51)
        self.assertEqual(p["jaugeSon"]["valeur"], 51)

    def test_sourdines(self):
        self.ouvrir()
        c = self.couleurs()
        self.ipc("poser", "muet", "true")
        self.ipc("poser", "micMuet", "true")
        p = self.attendre_panneau(lambda p: p["sorties"][0]["teinteIcone"] == c["error"])
        self.assertEqual(p["sousTitre"], "Coupé")
        self.assertEqual((p["sectionSortie"], p["sectionMicro"]), ("Sortie · son coupé", "Micro · coupé"))
        self.assertEqual((p["couleurSectionSortie"], p["couleurSectionMicro"]), (c["error"], c["error"]))
        self.assertEqual((p["jaugeSon"]["coupe"], p["jaugeSon"]["icone"]), (True, "audio-volume-muted"))
        self.assertEqual((p["jaugeMicro"]["coupe"], p["jaugeMicro"]["icone"]), (True, "microphone-sensitivity-muted"))
        for liste in ("sorties", "entrees"):
            actif, autre = p[liste]
            self.assertEqual((actif["teinteIcone"], actif["teinteTexte"]), (c["error"], c["textTertiary"]), liste)
            self.assertEqual(autre["teinteTexte"], c["textSecondary"], liste)

    def touche(self, *noms: str) -> None:
        """Frappe des touches dans la fenêtre du popover, l'une après l'autre. Dépendances : ipc."""
        for nom in noms:
            self.ipc("touche", nom)

    def attendre_focus(self, attendu: str, message: str = "") -> None:
        """Attend que l'arrêt nommé ait le focus. Erreurs : échec du test au délai, avec le focus lu. Dépendances : ipc."""
        fin = time.monotonic() + DELAI
        while (lu := self.ipc("focus")) != attendu and time.monotonic() < fin:
            time.sleep(0.05)
        self.assertEqual(lu, attendu, message)

    def test_popover_son_tab(self):
        # L2-32 : cinq arrêts, dans l'ordre de lecture et en boucle : la jauge du volume, les sorties, la jauge du micro,
        # les entrées (un groupe, un seul arrêt chacun), puis le groupe des actions du pied (« Réglages du son… »).
        # Hébergé dans la fenêtre d'essai : la fenêtre d'un popover offscreen n'est jamais active, aucune touche ne l'atteint.
        self.ipc("heberger")
        self.ouvrir()
        suite = []
        for _ in range(6):
            self.touche("tab")
            suite.append(self.ipc("focus"))
        self.assertEqual(suite, ["jaugeSon", "Haut-parleurs", "jaugeMicro", "Micro intégré", "Réglages du son…",
                                 "jaugeSon"])
        self.touche("majtab")
        self.assertEqual(self.ipc("focus"), "Réglages du son…", "Maj+Tab revient au groupe précédent")
        self.assertNotRegex(self.journal(), r"TypeError|ReferenceError|Cannot read|Unable to assign|Binding loop")

    def test_popover_son_clavier(self):
        # Les flèches règlent une jauge, Entrée et Espace coupent ou rétablissent ; dans un groupe, les flèches haut et bas
        # parcourent les appareils sans boucler et Entrée en fait l'appareil par défaut.
        self.ipc("heberger")
        self.ouvrir()
        self.touche("tab")
        self.attendre_focus("jaugeSon")
        self.touche("droite")
        self.attendre_journal("essai : reglerVolume 51")
        self.touche("gauche", "gauche")
        self.attendre_journal("essai : reglerVolume 49")
        self.assertNotIn("basculer", self.journal())
        self.touche("entree")
        self.attendre_journal("essai : basculerSon")
        self.touche("espace")
        self.assertEqual(self.journal().count("essai : basculerSon"), 2)
        self.touche("tab")
        self.attendre_focus("Haut-parleurs")
        self.touche("bas")
        self.attendre_focus("Bose NC 700")
        self.touche("bas")
        self.assertEqual(self.ipc("focus"), "Bose NC 700", "les flèches ne bouclent pas")
        self.touche("entree")
        self.attendre_journal("essai : choisirSortie Bose NC 700")
        self.touche("haut", "tab")
        self.attendre_focus("jaugeMicro")
        self.touche("tab")
        self.attendre_focus("Micro intégré")
        self.touche("bas", "espace")
        self.attendre_journal("essai : choisirEntree Prise casque")

    def test_popover_son_marque_jauge(self):
        # Marque d'une jauge (D330) : tant qu'elle porte le curseur du clavier, sa partie remplie passe à l'accent pressé de
        # son état et l'icône garde le sur-accent (jamais l'accent autonome) ; le focus parti, la partie remplie revient au
        # fond de l'état.
        self.ipc("heberger")
        self.ouvrir()

        def attendre(marquee: bool, message: str) -> dict:
            fin = time.monotonic() + DELAI
            while time.monotonic() < fin:
                m = json.loads(self.ipc("marque", "jaugeSon"))
                cible = m["pressee"] if marquee else m["repos"]
                if m["remplie"].lower() == cible.lower() and m["couleur"].lower() == m["sur"].lower():
                    return m
                time.sleep(0.05)
            self.fail(f"{message} : {m}")

        m = attendre(False, "partie remplie marquée avant tout clavier")
        self.assertNotEqual(m["pressee"].lower(), m["repos"].lower(), "l'accent pressé se distingue du repos")
        self.touche("tab")
        self.attendre_focus("jaugeSon")
        m = attendre(True, "partie remplie sans l'accent pressé sous le curseur")
        self.assertNotEqual(m["couleur"].lower(), m["accent"].lower(), "l'icône ne prend plus l'accent autonome")
        self.touche("tab")
        self.attendre_focus("Haut-parleurs")
        attendre(False, "partie remplie restée marquée après le départ du focus")

    def attendre_journal(self, ligne: str) -> None:
        """Attend qu'une ligne paraisse au journal. Entrée : ligne. Erreurs : échec du test au-delà du délai."""
        fin = time.monotonic() + DELAI
        while ligne not in self.journal() and time.monotonic() < fin:
            time.sleep(0.05)
        self.assertIn(ligne, self.journal())

    def test_hauteur_suit_les_appareils(self):
        h = self.ouvrir()["hauteur"]
        p = json.loads(self.ipc("puisLire", "ajouterSortie", "Écouteurs"))
        p = self.attendre_panneau(lambda p: p["hauteur"] > h)
        self.assertEqual([s["nom"] for s in p["sorties"]][-1], "Écouteurs")
        self.assertEqual(p["hauteur"] - h, p["hauteurLigne"])


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS and shutil.which("pw-dump"),
                     "session Wayland, Quickshell et pw-dump requis")
class NiveauTest(EssaiCoque, unittest.TestCase):
    """L'écoute de niveau d'un nœud, éprouvée sur le vrai PipeWire de la machine, sans toucher à aucun réglage.

    Le banc pose un Niveau sur la sortie ou l'entrée par défaut, ou sur un nœud factice Bluetooth ; le test compte
    par pw-dump les flux « Quickshell Peak Detect » du seul processus du banc (le client PipeWire de son pid), la
    coque en service pouvant avoir ses propres écoutes, ouvertes ou fermées pendant le test (sa page Son montrée).
    """

    essai = ESSAI / "niveau"
    teintes = (55,)

    def setUp(self):
        super().setUp()
        self.installer(55)
        self.lancer(self.dir)
        self.attendre("niveau : prêt")

    def ipc(self, fonction: str, *args: str) -> str:
        """Appelle une fonction IPC du banc de Niveau (cible « niveau »). Sortie : la sortie standard. Erreurs :
        CalledProcessError. Dépendances : qs.
        """
        return subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "niveau", fonction, *args],
                              check=True, capture_output=True, text=True, timeout=DELAI).stdout.strip()

    def etat(self) -> dict:
        """État du Niveau du banc, décodé : {valeur, ecoute, nom}. Dépendances : ipc."""
        return json.loads(self.ipc("etat"))

    def exiger(self, cible: str) -> None:
        """Pose le nœud d'une cible du banc et saute le test quand la machine n'en offre pas un d'écoutable.

        Entrée : cible, « sortie » ou « entree » (appareil par défaut). Sortie : aucune. Erreurs : SkipTest, en
        français, quand l'appareil par défaut manque après 3 s ou que c'est un micro Bluetooth, dont le niveau ne
        se rend jamais ; une sortie Bluetooth s'écoute. Dépendances : ipc, etat.
        """
        self.ipc("poser", cible)
        fin = time.monotonic() + 3
        while not (nom := self.etat()["nom"]) and time.monotonic() < fin:
            time.sleep(0.1)
        if not nom:
            self.skipTest(f"aucun appareil par défaut pour « {cible} » sur cette machine")
        if nom.startswith("bluez_input"):
            self.skipTest("l'entrée par défaut est un micro Bluetooth, dont le niveau ne s'écoute jamais")

    def ecoutes(self) -> int:
        """Nombre de flux « Quickshell Peak Detect » que le processus du banc a ouverts, selon PipeWire.

        Rôle : ne compte que les nœuds du client PipeWire dont application.process.id est le pid du banc (le nœud
        porte client.id, le client porte le pid) ; les écoutes de la coque en service (sa page Son) ne faussent pas le
        compte. Entrées : aucune. Sortie : entier. Erreurs : CalledProcessError si pw-dump échoue. Dépendances :
        pw-dump, self.proc.
        """
        objets = json.loads(subprocess.run(["pw-dump"], check=True, capture_output=True, text=True, timeout=DELAI).stdout)
        props = lambda o: (o.get("info") or {}).get("props") or {}
        clients = {o["id"] for o in objets if o.get("type") == "PipeWire:Interface:Client"
                   and str(props(o).get("application.process.id")) == str(self.proc.pid)}
        return sum(1 for o in objets if props(o).get("application.name") == "Quickshell Peak Detect"
                   and props(o).get("client.id") in clients)

    def attendre_ecoutes(self, attendu: int) -> int:
        """Attend que le compte des écoutes du banc atteigne une valeur, 2,5 s au plus.

        Entrée : attendu, nombre d'écoutes voulu. Sortie : le nombre lu en dernier. Erreurs : aucune ; l'appelant
        vérifie. Dépendances : ecoutes.
        """
        fin = time.monotonic() + 2.5
        while (nombre := self.ecoutes()) != attendu and time.monotonic() < fin:
            time.sleep(0.1)
        return nombre

    def test_niveau_ecoute_et_libere(self):
        self.exiger("sortie")
        self.ipc("activer", "true")
        self.assertEqual(self.attendre_ecoutes(1), 1, self.journal())
        self.assertTrue(self.etat()["ecoute"])
        self.ipc("activer", "false")
        self.assertEqual(self.attendre_ecoutes(0), 0, self.journal())
        etat = self.etat()
        self.assertEqual((etat["valeur"], etat["ecoute"]), (0, False))

    def test_niveau_change_de_noeud(self):
        self.exiger("sortie")
        self.ipc("activer", "true")
        self.assertEqual(self.attendre_ecoutes(1), 1, self.journal())
        self.exiger("entree")
        time.sleep(0.5)
        self.assertEqual(self.attendre_ecoutes(1), 1, self.journal())
        self.assertTrue(self.etat()["ecoute"])

    def test_niveau_bluetooth_sans_ecoute(self):
        self.ipc("poser", "bluetooth")
        self.ipc("activer", "true")
        time.sleep(0.8)
        self.assertEqual(self.ecoutes(), 0)
        etat = self.etat()
        self.assertEqual((etat["valeur"], etat["ecoute"], etat["nom"]), (0, False, "bluez_input.X"))


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class EtatFluxTest(EssaiCoque, unittest.TestCase):
    """La liste vivante des flux de lecture (EtatFlux), éprouvée hors écran sur des nœuds factices.

    Le banc pose un EtatFlux non lié (« lier » faux) sur des nœuds factices que le test ajoute, change sur place et
    retire par IPC (cible « flux ») ; un changement sur place ne remplace jamais la liste des nœuds, comme pour un
    vrai PwNode. Le banc journalise « essai : insertion <clé> » et « essai : retrait <clé> » à chaque ligne insérée
    dans le modèle ou ôtée de lui. La présence minimale vaut 500 ms (jeton son.presence). EtatFlux n'est construit
    qu'à la commande « ouvrir », comme la page qui le porte ; chaque test commence une fois passée sa fenêtre
    d'ouverture, pendant laquelle un flux lisible paraît sans attendre.
    """

    essai = ESSAI / "flux"
    teintes = (55,)
    environnement = {"QT_QPA_PLATFORM": "offscreen"}

    def setUp(self):
        super().setUp()
        self.installer(55)
        self.lancer(self.dir)
        self.attendre("essai : prêt")
        self.ipc("ouvrir", "true")
        time.sleep(0.6)

    def ipc(self, fonction: str, *args: str) -> str:
        """Appelle une fonction IPC du banc de EtatFlux (cible « flux »). Sortie : la sortie standard. Erreurs :
        CalledProcessError. Dépendances : qs.
        """
        return subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "flux", fonction, *args],
                              check=True, capture_output=True, text=True, timeout=DELAI).stdout.strip()

    def ajouter(self, ident: int, proprietes: dict | None, **champs) -> str:
        """Ajoute un nœud factice, par défaut un flux de lecture lié.

        Entrées : ident, identifiant du nœud ; proprietes, sa table « properties » (None : aucune) ; champs, membres
        qui remplacent ceux par défaut (ready, isSink…). Sortie : la clé de sa ligne. Erreurs : CalledProcessError.
        Dépendances : ipc.
        """
        noeud = {"id": ident, "name": f"noeud.{ident}", "isStream": True, "isSink": True, "audio": True,
                 "ready": True, "properties": proprietes, **champs}
        self.ipc("ajouter", json.dumps(noeud))
        return str(ident)

    def etat(self) -> dict:
        """État du modèle, décodé : {lignes: [{cle, inerte, part, nom, aide, image}], nombre}. Dépendances : ipc."""
        return self.decoder(lambda: self.ipc("etat"))

    def attendre_etat(self, test) -> dict:
        """Relit l'état toutes les 50 ms jusqu'à ce qu'il satisfasse un test. Entrée : test, fonction de l'état.
        Sortie : l'état. Erreurs : échec du test au-delà du délai. Dépendances : etat.
        """
        fin = time.monotonic() + DELAI
        while not test(e := self.etat()) and time.monotonic() < fin:
            time.sleep(0.05)
        self.assertTrue(test(e), f"{e}\n{self.journal()[-2000:]}")
        return e

    def compter(self, genre: str, cle: str) -> int:
        """Nombre de lignes « essai : <genre> <clé> » du journal. Entrées : genre, « insertion » ou « retrait » ;
        cle. Sortie : entier. Erreurs : aucune. Dépendances : journal.
        """
        return sum(1 for l in self.journal().splitlines() if l.endswith(f"essai : {genre} {cle}"))

    def test_flux_masques_et_ordre(self):
        # Firefox arrive d'abord mais porte l'identifiant le plus grand : l'ordre suit l'arrivée, pas l'identifiant.
        firefox = self.ajouter(120, {"application.name": "Firefox"})
        steam = self.ajouter(110, {"application.name": "Steam"})
        self.ajouter(130, {"application.name": "DuneI"})
        self.ajouter(140, {"application.name": "OBS"}, isSink=False)
        time.sleep(0.6)
        e = self.etat()
        self.assertEqual([(l["cle"], l["nom"]) for l in e["lignes"]], [(firefox, "Firefox"), (steam, "Steam")],
                         self.journal()[-2000:])
        self.assertEqual(e["nombre"], 2)

    def test_flux_presents_a_l_ouverture(self):
        # EtatFlux est reconstruit sur un flux qui joue déjà : sa ligne paraît aussitôt, marquée initiale.
        self.ipc("ouvrir", "false")
        initial = self.ajouter(200, {"application.name": "Firefox"})
        self.ipc("ouvrir", "true")
        ouverture = time.monotonic()
        e = self.attendre_etat(lambda e: e["nombre"] == 1)
        self.assertLess(time.monotonic() - ouverture, 0.3)
        self.assertEqual([(l["cle"], l["initiale"]) for l in e["lignes"]], [(initial, True)])
        # Fenêtre d'ouverture passée : un flux neuf attend sa présence et n'est pas initial.
        time.sleep(0.6)
        tardif = self.ajouter(201, {"application.name": "Steam"})
        ajout = time.monotonic()
        e = self.attendre_etat(lambda e: e["nombre"] == 2)
        self.assertGreaterEqual(time.monotonic() - ajout, 0.45)
        self.assertEqual([(l["cle"], l["initiale"]) for l in e["lignes"]], [(initial, True), (tardif, False)])

    def test_son_bref_jamais_montre(self):
        # La fenêtre d'ouverture est passée (setUp) : le son bref est soumis au délai de présence.
        cle = self.ajouter(150, {"application.name": "Discord"})
        debut, retire = time.monotonic(), False
        while (ecoule := time.monotonic() - debut) < 1.0:
            if ecoule >= 0.3 and not retire:
                self.ipc("enlever", cle)
                retire = True
            self.assertEqual(self.etat()["lignes"], [], f"paru après {ecoule:.2f} s")
            time.sleep(0.05)
        self.assertEqual(self.compter("insertion", cle), 0)

    def test_depart_et_gel(self):
        cle = self.ajouter(160, {"application.name": "Firefox"})
        self.attendre_etat(lambda e: e["nombre"] == 1)
        self.ipc("figer", "true")
        self.ipc("enlever", cle)
        e = self.attendre_etat(lambda e: e["nombre"] == 0)
        self.assertEqual([(l["cle"], l["inerte"], l["part"], l["nom"]) for l in e["lignes"]],
                         [(cle, True, False, "Firefox")])
        self.ipc("figer", "false")
        e = self.attendre_etat(lambda e: e["lignes"] and e["lignes"][0]["part"])
        self.assertEqual([(l["cle"], l["inerte"], l["part"]) for l in e["lignes"]], [(cle, False, True)])
        self.ipc("retirer", cle)
        self.attendre_etat(lambda e: e["lignes"] == [])
        self.assertEqual(self.compter("retrait", cle), 1)

    def test_id_reemploye_pendant_le_gel(self):
        # PipeWire redonne l'id 165 à une autre application pendant le gel : la rangée inerte ne revit pas (L2-96).
        cle = self.ajouter(165, {"application.name": "Firefox", "object.serial": "900"})
        self.attendre_etat(lambda e: e["nombre"] == 1)
        self.ipc("figer", "true")
        self.ipc("enlever", cle)
        self.attendre_etat(lambda e: e["nombre"] == 0)
        self.ajouter(165, {"application.name": "Steam", "object.serial": "901"})
        e = self.attendre_etat(lambda e: e["nombre"] == 1)
        self.assertEqual([(l["cle"], l["inerte"], l["nom"]) for l in e["lignes"]],
                         [("s900", True, "Firefox"), ("s901", False, "Steam")])

    def test_flux_lu_tardivement(self):
        cle = self.ajouter(170, None, ready=False)
        time.sleep(0.8)
        self.assertEqual(self.etat()["lignes"], [])
        self.ipc("changer", cle, json.dumps({"properties": {"application.name": "Firefox"}, "ready": True}))
        lisible = time.monotonic()
        e = self.attendre_etat(lambda e: e["lignes"])
        ecoule = time.monotonic() - lisible
        self.assertEqual([(l["cle"], l["nom"]) for l in e["lignes"]], [(cle, "Firefox")])
        self.assertGreaterEqual(ecoule, 0.45)
        self.assertLess(ecoule, 0.9)

    def test_aide_mise_a_jour_sur_place(self):
        cle = self.ajouter(180, {"application.name": "Firefox", "media.name": "Vidéo A"})
        e = self.attendre_etat(lambda e: e["nombre"] == 1)
        self.assertEqual(e["lignes"][0]["aide"], "Vidéo A")
        self.ipc("changer", cle, json.dumps({"properties": {"application.name": "Firefox", "media.name": "Vidéo B"}}))
        self.attendre_etat(lambda e: e["lignes"][0]["aide"] == "Vidéo B")
        self.assertEqual((self.compter("insertion", cle), self.compter("retrait", cle)), (1, 0), self.journal())

    def test_image_et_repli(self):
        firefox = self.ajouter(190, {"application.name": "Firefox", "application.icon-name": "firefox"})
        inconnue = self.ajouter(191, {"application.name": "Zqxw inconnue"})
        e = self.attendre_etat(lambda e: e["nombre"] == 2)
        images = {l["cle"]: l["image"] for l in e["lignes"]}
        self.assertEqual(images[firefox], self.ipc("icone", "firefox"))
        self.assertEqual(images[inconnue], self.ipc("icone", "application-x-executable"))
        self.assertTrue(images[inconnue])


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class EtatAudioTest(EssaiCoque, unittest.TestCase):
    """La garde des gestes et les conditions de recherche de EtatAudio, sur le vrai PipeWire de la machine.

    Le banc charge le vrai EtatAudio et compte ses signaux annoncer (cible « etatAudio ») ; aucun volume, aucune
    sourdine ni aucun appareil par défaut n'est modifié : le test appelle emettre directement.
    """

    essai = ESSAI / "etat"
    teintes = (55,)
    environnement = {"QT_QPA_PLATFORM": "offscreen"}

    def setUp(self):
        super().setUp()
        self.installer(55)
        self.lancer(self.dir)
        self.attendre("essai : prêt")

    def ipc(self, fonction: str, *args: str) -> str:
        """Appelle une fonction IPC du banc de EtatAudio (cible « etatAudio »). Sortie : la sortie standard. Erreurs :
        CalledProcessError. Dépendances : qs.
        """
        return subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "etatAudio", fonction, *args],
                              check=True, capture_output=True, text=True, timeout=DELAI).stdout.strip()

    def etat(self) -> dict:
        """État du banc, décodé : {annonces, presents, sorties, entrees}. Dépendances : ipc."""
        return json.loads(self.ipc("etat"))

    def test_garde_des_gestes(self):
        self.ipc("emettre")
        self.assertEqual(self.etat()["annonces"], 1, self.journal())
        # La garde et la demande dans un même appel : sous la suite complète, deux appels IPC peuvent tomber à plus
        # d'une seconde l'un de l'autre.
        self.ipc("emettreApresGeste")
        self.assertEqual(self.etat()["annonces"], 1, "annonce émise pendant la garde des gestes")
        time.sleep(1.2)
        self.ipc("emettre")
        self.assertEqual(self.etat()["annonces"], 2, "garde des gestes toujours posée après 1,2 s")

    def test_conditions_declarees(self):
        # Les appareils de PipeWire arrivent un instant après le démarrage : le test les attend 3 s, puis saute sur une
        # machine sans sortie ou sans entrée, où la condition correspondante est fausse à bon droit.
        fin = time.monotonic() + 3
        while not ((e := self.etat())["sorties"] and e["entrees"]) and time.monotonic() < fin:
            time.sleep(0.1)
        if not (e["sorties"] and e["entrees"]):
            self.skipTest("cette machine n'a pas de sortie ou pas d'entrée audio")
        self.assertIn("sortie", e["presents"], self.journal())
        self.assertIn("micro", e["presents"], self.journal())


# Erreurs de liaison et de type qu'aucun banc de la page Son ne doit écrire tant que ses écoutes sont éteintes.
ERREURS = r"TypeError|ReferenceError|Cannot read|Unable to assign|Binding loop|is not a type"


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class PageSonTest(EssaiCoque, unittest.TestCase):
    """La page Son des Paramètres (L2-66), ouverte dans une fenêtre offscreen sur un état et des flux factices.

    La coque d'essai passe à la page l'état factice du banc du popover, qui journalise chaque action (« essai :
    choisirSortie <nom> »…) et la garde des gestes (« essai : poserGardeGeste ») : aucune action ne touche PipeWire.
    Les flux de lecture sont des nœuds factices que le test ajoute et retire par IPC (cible « page ») ; leur volume et
    leur sourdine vivent dans la coque d'essai. Les écoutes de niveau sont éteintes (« ecoute » faux), sauf dans les
    tests qui les allument sur ces seuls nœuds factices. Sorties : « Haut-parleurs » (défaut) et « Bose NC 700 » ;
    entrées : « Micro intégré » (défaut) et « Prise casque ». Volume 50 %, micro 100 %, rien de coupé. Un flux ne
    paraît qu'après 500 ms de présence (jeton son.presence).
    """

    essai = ESSAI / "page"
    teintes = (55,)
    # Sous offscreen, Qt Quick Controls n'active pas le survol par défaut, que la session active.
    environnement = {"QT_QPA_PLATFORM": "offscreen", "QT_QUICK_CONTROLS_HOVER_ENABLED": "1"}

    def setUp(self):
        super().setUp()
        self.installer(55)
        self.lancer(self.dir)
        self.attendre("essai : prêt")

    def ipc(self, fonction: str, *args: str) -> str:
        """Appelle une fonction IPC du banc de la page Son (cible « page »). Sortie : la sortie standard.
        Erreurs : CalledProcessError. Dépendances : qs.
        """
        return subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "page", fonction, *args],
                              check=True, capture_output=True, text=True, timeout=DELAI).stdout.strip()

    def etat(self) -> dict:
        """État de la page, décodé (voir la fonction etat du banc). Dépendances : ipc, decoder."""
        return self.decoder(lambda: self.ipc("etat"))

    def attendre_etat(self, test, message: str = "") -> dict:
        """Relit l'état de la page toutes les 50 ms jusqu'à ce qu'il satisfasse un test (les couleurs et les replis
        suivent un ressort). Entrées : test, fonction de l'état ; message. Sortie : l'état. Erreurs : échec du test
        au-delà du délai, avec l'état et la fin du journal. Dépendances : etat.
        """
        fin = time.monotonic() + DELAI
        while not test(e := self.etat()) and time.monotonic() < fin:
            time.sleep(0.05)
        self.assertTrue(test(e), f"{message}\n{e}\n{self.journal()[-2000:]}")
        return e

    def attendre_journal(self, ligne: str) -> None:
        """Attend qu'une ligne paraisse au journal. Entrée : ligne. Erreurs : échec du test au-delà du délai."""
        fin = time.monotonic() + DELAI
        while ligne not in self.journal() and time.monotonic() < fin:
            time.sleep(0.05)
        self.assertIn(ligne, self.journal())

    def actions(self) -> list:
        """Actions journalisées par l'état factice, dans l'ordre : le texte qui suit « essai : », hors « prêt ».
        Dépendances : journal."""
        return [m.group(1) for l in self.journal().splitlines() if (m := re.search(r"essai : (.+)$", l))
                and m.group(1) != "prêt"]

    def couleurs(self) -> dict:
        """Couleurs du thème par défaut de la teinte 55, en minuscules. Dépendances : vue."""
        return {k: v.lower() for k, v in self.vue(55)["color"].items() if isinstance(v, str)}

    def ajouter(self, ident: int, nom: str, media: str | None = None, volume: float = 0.5) -> str:
        """Ajoute un flux de lecture factice, lié, au volume donné et non coupé.

        Entrées : ident, identifiant du nœud ; nom, application.name ; media, media.name (absent si None) ; volume.
        Sortie : la clé de sa rangée. Erreurs : CalledProcessError. Dépendances : ipc.
        """
        proprietes = {"application.name": nom, **({"media.name": media} if media else {})}
        self.ipc("ajouter", json.dumps({"id": ident, "name": f"noeud.{ident}", "volume": volume,
                                        "properties": proprietes}))
        return str(ident)

    def flux(self, cle: str) -> dict:
        """Volume et sourdine d'un nœud factice, décodés : {volume, muted}. Dépendances : ipc."""
        return json.loads(self.ipc("flux", cle))

    @staticmethod
    def montrees(e: dict) -> list:
        """Rangées d'applications montrées (ni repliées ni parties) de l'état e, dans l'ordre."""
        return [a for a in e["applications"] if a["montre"]]

    def test_contenu(self):
        c = self.couleurs()
        typo = self.vue(55)["typo"]
        e = self.attendre_etat(lambda e: len(e["sorties"]) == 2, "sorties construites")
        self.assertEqual(e["phrase"], "Haut-parleurs · 50 %")
        self.assertEqual(e["sections"], ["Sortie", "Micro", "Applications"])
        actif, autre = e["sorties"]
        # La sortie en service est un indicateur : glyphe plein à l'accent autonome, titre moyen au texte accentué.
        self.assertEqual((actif["nom"], actif["aide"], actif["pleine"], actif["glyphe"]),
                         ("Haut-parleurs", "Intégrés", True, c["accentStandalone"]))
        self.assertEqual((actif["poids"], actif["teinteTitre"]), (typo["weightMedium"], c["textEmphasis"]))
        self.assertEqual((autre["nom"], autre["aide"], autre["pleine"], autre["glyphe"]),
                         ("Bose NC 700", "Bluetooth", False, c["textSecondary"]))
        self.assertEqual((autre["poids"], autre["teinteTitre"]), (typo["weightRegular"], c["textPrimary"]))
        self.assertEqual([l["nom"] for l in e["entrees"]], ["Micro intégré", "Prise casque"])
        self.assertEqual(e["jaugeSortie"], {"valeur": 50, "coupe": False, "icone": "audio-volume-medium",
                                            "niveau": -1, "texte": "50 %"})
        self.assertEqual(e["jaugeMicro"], {"valeur": 100, "coupe": False, "icone": "microphone-sensitivity-high",
                                           "niveau": -1, "texte": "100 %"})
        self.assertEqual((e["applications"], e["vide"], e["plus"]), ([], "Aucune application ne joue de son.", ""))
        self.assertNotRegex(self.journal(), ERREURS)

    def test_sourdine(self):
        c = self.couleurs()
        self.attendre_etat(lambda e: len(e["sorties"]) == 2)
        self.ipc("cliquerIcone", "jaugeSortie")
        self.attendre_journal("essai : basculerSon")
        self.assertEqual(self.actions(), ["poserGardeGeste", "basculerSon"])
        e = self.attendre_etat(lambda e: e["couleurSortie"] == c["error"], "titre de section au rouge")
        self.assertEqual((e["sections"][0], e["phrase"]), ("Sortie · son coupé", "Son coupé"))
        self.assertEqual((e["jaugeSortie"]["coupe"], e["jaugeSortie"]["icone"]), (True, "audio-volume-muted"))
        self.assertNotIn("reglerVolume", self.journal())

    def test_choisir_appareils(self):
        self.attendre_etat(lambda e: len(e["sorties"]) == 2 and len(e["entrees"]) == 2)
        self.ipc("choisir", "sortie", "Bose NC 700")
        self.ipc("choisir", "micro", "Prise casque")
        self.attendre_journal("essai : choisirEntree Prise casque")
        self.assertEqual(self.actions(), ["poserGardeGeste", "choisirSortie Bose NC 700",
                                          "poserGardeGeste", "choisirEntree Prise casque"])

    def test_glisser_sans_retour_en_arriere(self):
        # Review Focus 4 : PipeWire renvoie le volume en retard. Le banc retient l'écho jusqu'à « renvoyer » : la jauge
        # garde la valeur du doigt pendant le glisser et après le relâchement, sans jamais revenir à 50.
        self.attendre_etat(lambda e: e["jaugeSortie"]["valeur"] == 50)
        self.ipc("poser", "differe", "true")
        self.assertEqual(self.ipc("tenir", "jaugeSortie", "80"), "80")
        self.assertIn("essai : reglerVolume 80", self.journal())
        lus = []
        for _ in range(5):
            time.sleep(0.05)
            lus.append(self.ipc("valeur", "jaugeSortie"))
        self.ipc("lacher", "jaugeSortie")
        for _ in range(5):
            time.sleep(0.05)
            lus.append(self.ipc("valeur", "jaugeSortie"))
        self.assertEqual(lus, ["80"] * 10)
        self.ipc("renvoyer")
        self.assertEqual(self.etat()["jaugeSortie"]["valeur"], 80)
        # L'écho rendu, la jauge suit de nouveau l'état : un volume venu d'ailleurs la fait glisser jusqu'à lui.
        self.ipc("poser", "volume", "30")
        self.attendre_etat(lambda e: e["jaugeSortie"]["valeur"] == 30, "jauge rendue à l'état")
        self.assertEqual(self.actions().count("poserGardeGeste"), 1)

    def test_applications(self):
        firefox = self.ajouter(120, "Firefox", "Dune — YouTube")
        steam = self.ajouter(121, "Steam")
        # Une rangée naît sur le volume de son flux : sa jauge ne glisse pas depuis 0.
        e = self.attendre_etat(lambda e: e["applications"], "première rangée")
        self.assertEqual({a["valeur"] for a in e["applications"]}, {50})
        e = self.attendre_etat(lambda e: len(self.montrees(e)) == 2, "deux rangées")
        self.assertEqual([(a["cle"], a["nom"], a["aide"]) for a in self.montrees(e)],
                         [(firefox, "Firefox", "Dune — YouTube"), (steam, "Steam", "")])
        self.assertEqual([a["valeur"] for a in self.montrees(e)], [50, 50])
        e = self.attendre_etat(lambda e: e["vide"] == "", "rangée vide repliée")
        # Six flux : un seul serait caché, la carte les montre tous, sans rangée « Afficher… ».
        for ident in range(122, 126):
            self.ajouter(ident, f"Application {ident}")
        e = self.attendre_etat(lambda e: len(self.montrees(e)) == 6, "six rangées")
        self.assertEqual((len(e["applications"]), e["plus"]), (6, ""))
        # Sept flux : cinq rangées, puis « Afficher les 2 autres… ».
        self.ajouter(126, "Application 126")
        e = self.attendre_etat(lambda e: len(e["applications"]) == 7 and e["plus"] == "Afficher les 2 autres…",
                               "cinq rangées et la rangée « Afficher… »")
        self.assertEqual(len(self.montrees(e)), 5)
        self.ipc("afficher")
        e = self.attendre_etat(lambda e: len(self.montrees(e)) == 7, "sept rangées")
        self.assertEqual(e["plus"], "Réduire la liste")
        self.assertNotRegex(self.journal(), ERREURS)

    def test_flux_cache_retire(self):
        # Une rangée cachée derrière « Afficher… » (déjà repliée) dont le flux part quitte aussi le modèle : le départ
        # ne dépend pas d'un repli qui, pour elle, n'a jamais lieu.
        for ident in range(120, 127):
            self.ajouter(ident, f"Application {ident}")
        self.attendre_etat(lambda e: len(e["applications"]) == 7 and e["plus"] == "Afficher les 2 autres…")
        self.ipc("enlever", "126")
        e = self.attendre_etat(lambda e: "126" not in [a["cle"] for a in e["applications"]], "rangée cachée retirée")
        self.assertEqual(len(self.montrees(e)), 6)
        self.assertEqual(e["plus"], "")
        self.assertNotRegex(self.journal(), ERREURS)

    def test_texte_long_sur_une_ligne(self):
        # Un titre de média de 200 caractères (un chemin, un titre d'onglet) et un nom d'application trop long ne
        # passent pas à la ligne : la rangée garde la hauteur d'une rangée à aide courte, titre et aide sont élidés.
        # Les deux rangées comparées suivent la première : elles portent toutes deux un filet.
        self.ajouter(120, "Firefox")
        court = self.ajouter(121, "Steam", "Dune")
        long = self.ajouter(122, "Lecteur " + "très " * 30 + "long", ("Dune partie deux bande originale " * 7)[:200])
        e = self.attendre_etat(lambda e: len(self.montrees(e)) == 3, "trois rangées")
        rangees = {a["cle"]: a for a in e["applications"]}
        self.assertEqual(rangees[long]["hauteurPleine"], rangees[court]["hauteurPleine"], e)
        self.assertEqual((rangees[long]["titreElide"], rangees[long]["aideElidee"]), (True, True), e)
        self.assertEqual((rangees[court]["titreElide"], rangees[court]["aideElidee"]), (False, False), e)
        self.assertNotRegex(self.journal(), ERREURS)

    def test_ouverture_sans_animation(self):
        # Un flux qui devient lisible juste après l'ouverture (le liage des nœuds est asynchrone) jouait déjà : sa
        # rangée (« initiale ») paraît sans animation, et la rangée vide, posée à l'ouverture, se replie d'un coup et
        # finit repliée. Le banc relève chacune de leurs hauteurs : aucune n'est intermédiaire.
        cle = self.ajouter(120, "Firefox")
        e = self.attendre_etat(lambda e: len(self.montrees(e)) == 1, "rangée du flux")
        if not e["applications"][0]["initiale"]:
            self.skipTest("le flux est arrivé après la fenêtre d'ouverture (machine trop chargée)")
        e = self.attendre_etat(lambda e: e["vide"] == "" and e["hauteurVide"] == 0, "rangée vide repliée")
        intermediaires = lambda releves, pleine: [h for h in releves if 0.5 < h < pleine - 0.5]
        self.assertGreater(e["videPleine"], 0)
        self.assertEqual(intermediaires(e["relevesVide"], e["videPleine"]), [],
                         f"rangée vide repliée au ressort : {e['relevesVide']}")
        rangee = e["applications"][0]
        self.assertEqual((rangee["cle"], rangee["hauteur"]), (cle, rangee["hauteurPleine"]))
        self.assertEqual(intermediaires(e["relevesFlux"][cle], rangee["hauteurPleine"]), [],
                         f"rangée initiale dépliée au ressort : {e['relevesFlux'][cle]}")
        # Seule l'ouverture est exemptée : un flux arrivé après elle (fenêtre de 500 ms, jeton son.presence) se déplie
        # toujours au ressort.
        time.sleep(0.6)
        tard = self.ajouter(121, "Lecteur")
        cherche = lambda e: next((r for r in e["applications"] if r["cle"] == tard), None)
        e = self.attendre_etat(lambda e: (r := cherche(e)) is not None and r["hauteur"] == r["hauteurPleine"] > 0,
                               "rangée tardive dépliée")
        rangee = cherche(e)
        self.assertFalse(rangee["initiale"], e)
        self.assertNotEqual(intermediaires(e["relevesFlux"][tard], rangee["hauteurPleine"]), [],
                            f"rangée tardive parue sans ressort : {e['relevesFlux'][tard]}")
        self.assertNotRegex(self.journal(), ERREURS)

    def test_appareil_parait_et_part(self):
        # Une sortie qui paraît se déplie au ressort ; quand elle part et que son nœud est détruit, sa rangée, inchangée,
        # se replie puis quitte la carte : la hauteur de la carte ne saute jamais.
        self.attendre_etat(lambda e: len(e["sorties"]) == 2)
        self.ipc("brancher", "sortie", "Casque USB")
        hauteurs, fin = [], time.monotonic() + DELAI
        while time.monotonic() < fin:
            neuf = [s for s in self.etat()["sorties"] if s["nom"] == "Casque USB"]
            if neuf:
                hauteurs.append((neuf[0]["hauteur"], neuf[0]["hauteurPleine"]))
                if neuf[0]["hauteur"] == neuf[0]["hauteurPleine"]:
                    break
            time.sleep(0.02)
        self.assertTrue(hauteurs and hauteurs[-1][0] == hauteurs[-1][1], f"rangée jamais dépliée : {hauteurs}")
        self.assertTrue(any(h < plein for h, plein in hauteurs), f"rangée parue sans se déplier : {hauteurs}")
        self.assertEqual(self.etat()["sorties"][2]["aide"], "USB")
        self.ipc("debrancher", "sortie", "Casque USB")
        vus, fin = [], time.monotonic() + DELAI
        while time.monotonic() < fin:
            casque = [s for s in self.etat()["sorties"] if s["nom"] == "Casque USB"]
            if not casque:
                break
            vus.append((casque[0]["montre"], casque[0]["aide"]))
            time.sleep(0.02)
        self.assertEqual([s["nom"] for s in self.etat()["sorties"]], ["Haut-parleurs", "Bose NC 700"])
        self.assertIn((False, "USB"), vus, "rangée retirée sans se replier, ou changée en partant")
        self.assertNotRegex(self.journal(), ERREURS)

    def test_sourdine_application(self):
        c = self.couleurs()
        estompe = self.vue(55)["son"]["appliCoupeeOpacite"]
        cle = self.ajouter(120, "Firefox")
        e = self.attendre_etat(lambda e: len(self.montrees(e)) == 1)
        self.assertEqual((e["applications"][0]["opacite"], e["applications"][0]["teinteTitre"]),
                         (1, c["textPrimary"]))
        self.ipc("cliquerIcone", "jaugeFlux:Firefox")
        self.assertEqual(self.flux(cle), {"volume": 0.5, "muted": True})
        self.assertEqual(self.actions(), ["poserGardeGeste"])
        e = self.attendre_etat(lambda e: abs(e["applications"][0]["opacite"] - estompe) < 1e-6
                               and e["applications"][0]["teinteTitre"] == c["textSecondary"], "icône estompée")
        self.assertEqual((e["applications"][0]["coupee"], e["applications"][0]["desaturee"]), (True, True))
        self.assertNotRegex(self.journal(), ERREURS)

    def test_depart_sous_le_pointeur(self):
        cle = self.ajouter(120, "Firefox")
        self.attendre_etat(lambda e: len(self.montrees(e)) == 1)
        self.ipc("survoler", "applications")
        self.attendre_etat(lambda e: e["fige"], "liste figée sous le pointeur")
        self.ipc("enlever", cle)
        e = self.attendre_etat(lambda e: e["applications"] and e["applications"][0]["inerte"], "rangée inerte")
        time.sleep(0.6)
        a = self.etat()["applications"]
        self.assertEqual([(x["nom"], x["montre"], x["inerte"], x["actif"], x["valeur"]) for x in a],
                         [("Firefox", True, True, False, 50)])
        # Le pointeur parti, la rangée se replie au ressort (on la lit encore, cachée), puis quitte le modèle.
        self.ipc("survoler", "entete")
        vus, fin = [], time.monotonic() + DELAI
        while (e := self.etat())["applications"] and time.monotonic() < fin:
            vus.append(e["applications"][0]["montre"])
            time.sleep(0.02)
        self.assertEqual(e["applications"], [], "rangée jamais retirée")
        self.assertIn(False, vus, "rangée retirée sans se replier")
        self.attendre_etat(lambda e: e["vide"] == "Aucune application ne joue de son.", "rangée vide revenue")
        self.assertNotRegex(self.journal(), ERREURS)

    def test_micro_bluetooth_sans_bande(self):
        # Un micro Bluetooth n'est jamais écouté : sa jauge n'a pas de bande, même écoutes allumées.
        self.ipc("ecouter", "true")
        self.ipc("defaut", "entree", "bluez_input.X")
        e = self.attendre_etat(lambda e: e["niveaux"]["micro"]["nom"] == "bluez_input.X", "micro Bluetooth posé")
        self.assertLess(e["jaugeMicro"]["niveau"], 0)
        self.assertFalse(e["niveaux"]["micro"]["ecoute"])

    def test_ecoutes_suivent_la_page(self):
        # Review Focus 5 : les écoutes de la page (sortie, micro, chaque flux montré) ne vivent que page montrée.
        self.ajouter(120, "Firefox")
        self.attendre_etat(lambda e: len(self.montrees(e)) == 1)
        actifs = lambda e: ([n["actif"] for n in (e["niveaux"]["sortie"], e["niveaux"]["micro"])]
                            + [a["niveau"] for a in e["applications"]])
        self.assertEqual(actifs(self.etat()), [False] * 3, "écoutes allumées alors que le banc les éteint")
        self.ipc("ecouter", "true")
        self.attendre_etat(lambda e: actifs(e) == [True] * 3, "écoutes allumées, page montrée")
        self.ipc("montrer", "false")
        self.attendre_etat(lambda e: actifs(e) == [False] * 3, "écoutes arrêtées, fenêtre cachée")
        self.ipc("montrer", "true")
        self.attendre_etat(lambda e: actifs(e) == [True] * 3, "écoutes rallumées, fenêtre rouverte")
        # Une autre page montrée (la page Son cachée par le conteneur) les arrête aussi.
        self.ipc("cacher", "true")
        self.attendre_etat(lambda e: actifs(e) == [False] * 3, "écoutes arrêtées, page cachée")

    def touche(self, *noms: str) -> None:
        """Frappe des touches dans la fenêtre du banc, l'une après l'autre. Dépendances : ipc."""
        for nom in noms:
            self.ipc("touche", nom)

    def attendre_focus(self, attendu: str) -> None:
        """Attend que l'arrêt nommé ait le focus. Erreurs : échec du test au délai, avec le focus lu. Dépendances : ipc."""
        fin = time.monotonic() + DELAI
        while (lu := self.ipc("focus")) != attendu and time.monotonic() < fin:
            time.sleep(0.05)
        self.assertEqual(lu, attendu)

    def test_jauges_sans_plaque(self):
        # Recette de L2-97 : aucune plaque ne déborde autour d'une jauge de la page, comme dans les popovers (D199). Au
        # survol, la zone qui porte chaque jauge ne prend pas le curseur et sa plaque reste transparente ; au focus du
        # clavier, la jauge se marque elle-même (partie remplie à l'accent pressé), toujours sans plaque.
        self.ajouter(120, "Firefox")
        self.attendre_etat(lambda e: len(self.montrees(e)) == 1)

        def lire(nom: str, mode: str, signe: str) -> dict:
            fin = time.monotonic() + DELAI
            while not (m := json.loads(self.ipc("marqueJauge", nom, mode)))[signe] and time.monotonic() < fin:
                time.sleep(0.05)
            return m

        for nom in ("jaugeSortie", "jaugeMicro", "jaugeFlux:Firefox"):
            m = lire(nom, "survol", "survol")
            self.assertEqual((m["survol"], m["zone"], m["plaque"], m["marquee"]), (True, False, 0, False), nom)
        self.ipc("marqueJauge", "jaugeSortie", "rien")
        self.touche("tab")
        self.attendre_focus("jaugeSortie")
        m = lire("jaugeSortie", "lire", "marquee")
        self.assertEqual((m["marquee"], m["zone"], m["plaque"]), (True, False, 0))

    def test_clavier(self):
        self.ajouter(120, "Firefox")
        steam = self.ajouter(121, "Steam")
        self.attendre_etat(lambda e: len(self.montrees(e)) == 2)
        suite = []
        for _ in range(5):
            self.touche("tab")
            suite.append(self.ipc("focus"))
        self.assertEqual(suite, ["jaugeSortie", "Haut-parleurs", "jaugeMicro", "Micro intégré", "jaugeFlux:Firefox"])
        self.touche("bas")
        self.attendre_focus("jaugeFlux:Steam")
        self.touche("droite")
        fin = time.monotonic() + DELAI
        while abs(self.flux(steam)["volume"] - 0.51) > 1e-6 and time.monotonic() < fin:
            time.sleep(0.05)
        self.assertAlmostEqual(self.flux(steam)["volume"], 0.51, places=6)
        self.touche("entree")
        fin = time.monotonic() + DELAI
        while not self.flux(steam)["muted"] and time.monotonic() < fin:
            time.sleep(0.05)
        self.assertTrue(self.flux(steam)["muted"])
        self.assertEqual(self.actions(), ["poserGardeGeste", "poserGardeGeste"])
        self.assertNotRegex(self.journal(), ERREURS)
