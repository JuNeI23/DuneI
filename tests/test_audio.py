"""Bibliothèque audio.js — filtres, pourcentage, icônes et annonces de l'audio (L2-12), éprouvés dans un vrai
Quickshell sans fenêtre. Ignoré sans session Wayland ou sans Quickshell, comme les autres tests de coque.
"""
import json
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
        p = lambda c: float(self.appeler("positionNiveau", c, -60))
        self.assertEqual((p(0), p(1), p(1.2), p(0.1), p(-0.5)), (0, 1, 1, 0, 0))
        self.assertAlmostEqual(p(10 ** -0.5), 0.5, places=6)   # crête cubique 0,316 : −30 dB

    def test_retomber(self):
        r = lambda *a: float(self.appeler("retomber", *a))
        self.assertAlmostEqual(r(0.8, 0.2, 500, 1000), 0.3)
        self.assertEqual((r(0.8, 0.5, 500, 1000), r(0.2, 0.6, 16, 1000), r(0.8, 0.2, 16, 0)), (0.5, 0.6, 0.2))

    def test_presents(self):
        pr = lambda a, t: json.loads(self.appeler("presents", a, t, 500))
        self.assertEqual(pr({"b": 1000, "a": 1200}, 1600), ["b"])
        self.assertEqual(pr({"b": 1000, "a": 1100}, 1600), ["b", "a"])
        self.assertEqual(pr({}, 1600), [])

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

    def test_reglages_inactif(self):
        self.assertEqual(self.ouvrir()["reglages"], {"texte": "Réglages du son…", "actif": False})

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
        # L2-32 : quatre arrêts, dans l'ordre de lecture et en boucle : la jauge du volume, les sorties, la jauge du micro,
        # les entrées (un groupe, un seul arrêt chacun). Le groupe des actions, dont l'unique rangée est inactive, est sauté.
        # Hébergé dans la fenêtre d'essai : la fenêtre d'un popover offscreen n'est jamais active, aucune touche ne l'atteint.
        self.ipc("heberger")
        self.ouvrir()
        suite = []
        for _ in range(5):
            self.touche("tab")
            suite.append(self.ipc("focus"))
        self.assertEqual(suite, ["jaugeSon", "Haut-parleurs", "jaugeMicro", "Micro intégré", "jaugeSon"])
        self.touche("majtab")
        self.assertEqual(self.ipc("focus"), "Micro intégré", "Maj+Tab revient au groupe précédent")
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
    par pw-dump les flux « Quickshell Peak Detect » et les compare toujours au compte pris avant, la coque en
    service pouvant avoir ses propres écoutes.
    """

    essai = ESSAI / "niveau"
    teintes = (55,)

    def setUp(self):
        super().setUp()
        self.installer(55)
        self.lancer(self.dir)
        self.attendre("niveau : prêt")
        self.base = self.ecoutes()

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
        """Nombre de flux « Quickshell Peak Detect » que PipeWire montre en ce moment.

        Entrées : aucune. Sortie : entier. Erreurs : CalledProcessError si pw-dump échoue. Dépendances : pw-dump.
        """
        noeuds = json.loads(subprocess.run(["pw-dump"], check=True, capture_output=True, text=True, timeout=DELAI).stdout)
        return sum(1 for o in noeuds if (o.get("info", {}).get("props", {}) or {}).get("application.name") == "Quickshell Peak Detect")

    def attendre_ecoutes(self, attendu: int) -> int:
        """Attend que le compte d'écoutes, relatif à celui d'avant le test, atteigne une valeur.

        Entrée : attendu, écart voulu par rapport à la base. Sortie : l'écart lu en dernier. Erreurs : aucune ;
        l'appelant vérifie. Dépendances : ecoutes.
        """
        fin = time.monotonic() + 2.5
        while (ecart := self.ecoutes() - self.base) != attendu and time.monotonic() < fin:
            time.sleep(0.1)
        return ecart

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
        self.assertEqual(self.ecoutes() - self.base, 0)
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
        """État du banc, décodé : {annonces, presents}. Dépendances : ipc."""
        return json.loads(self.ipc("etat"))

    def test_garde_des_gestes(self):
        self.ipc("emettre")
        self.assertEqual(self.etat()["annonces"], 1, self.journal())
        self.ipc("geste")
        self.ipc("emettre")
        self.assertEqual(self.etat()["annonces"], 1, "annonce émise pendant la garde des gestes")
        time.sleep(1.2)
        self.ipc("emettre")
        self.assertEqual(self.etat()["annonces"], 2, "garde des gestes toujours posée après 1,2 s")

    def test_conditions_declarees(self):
        presents = self.etat()["presents"]
        self.assertIn("sortie", presents, self.journal())
        self.assertIn("micro", presents, self.journal())
