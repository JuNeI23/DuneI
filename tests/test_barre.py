"""Module QML Barre — correspondances d'icônes (icones.js) éprouvées dans un vrai Quickshell sans fenêtre.

Ignoré sans session Wayland ou sans Quickshell pour la partie qui lance qs ; la partie statique ne demande
que le thème DuneI généré.
"""

import json
import os
import re
import signal
import subprocess
import time
import tomllib
import unittest
from pathlib import Path

from phosphor import charger
from tests.test_coque_theme import DELAI, QS, ROOT, EssaiCoque
from tests.test_zone_etat import BUS_PRET, MOTIF_BUS, BusPrive

ESSAI = ROOT / "coque" / "Barre" / "essai"
SYMBOLIQUES = ROOT / "generated" / "icons" / "DuneI" / "symbolic"
# Nom du thème d'icônes, lu dans les tokens (jamais écrit en dur).
THEME = tomllib.loads((ROOT / "tokens.toml").read_text(encoding="utf-8"))["icons"]["xdg_theme"]
# Noms d'icône littéraux des QML de production (propriétés icone: et nom:), hors bancs d'essai et planche.
LITTERAUX_QML = re.compile(r'(?:icone|nom):[^\n]*?"([a-z0-9-]+)"')
# Toutes les icônes que icones.js peut renvoyer, énumérées d'après ses règles.
NIVEAUX = [f"battery-level-{n}{s}" for n in range(0, 101, 10) for s in ("", "-charging") if (n, s) != (100, "-charging")]
ICONES = (NIVEAUX + ["battery-level-100-charged", "network-wireless-disabled", "network-wireless-offline",
                     "bluetooth-disabled", "bluetooth-active", "notifications-disabled",
                     "preferences-system-notifications", "weather-clear-night", "weather-clear",
                     "software-update-available", "screen-shared"]
          + [f"network-wireless-signal-{p}" for p in ("none", "weak", "ok", "good", "excellent")]
         + ["network-wireless-no-route", "network-wireless-hotspot", "network-wired", "network-wired-no-route"])


class BarreStatiqueTest(unittest.TestCase):
    """Chaque nom d'icône de la barre existe, en deux variantes, dans le thème DuneI généré."""

    def test_icones_existent(self):
        manquantes = [f"{n}{s}-symbolic.svg" for n in ICONES for s in ("", "-fill")
                      if not (SYMBOLIQUES / f"{n}{s}-symbolic.svg").is_file()]
        self.assertEqual(manquantes, [])

    def test_icones_js_couvertes(self):
        # Tout littéral rendu par les fonctions d'icône de icones.js, plus les icônes fixes, figure dans la table.
        texte = (ROOT / "coque" / "Barre" / "icones.js").read_text(encoding="utf-8")
        corps = "".join(re.findall(r"^function icone\w+.*?^}", texte, re.S | re.M))
        # Ne sont pas des noms d'icône : « nuit » (argument d'iconeMoment), les cinq paliers du Wi-Fi, les états de
        # connectivité d'iconeReseau et d'iconeForce (« limited », « portal », « full ») et les
        # préfixes ou suffixes que les fonctions concatènent (les noms complets viennent de ICONES).
        litteraux = set(re.findall(r'"([a-z0-9-]+)"', corps)) - {"nuit", "none", "weak", "ok", "good", "excellent", "limited", "portal", "full"}
        litteraux -= {"network-wireless-signal-", "battery-level-", "-charging"}
        fixes = {n for dossier in ("Barre", "Composants") for q in (ROOT / "coque" / dossier).glob("*.qml")
                 for n in LITTERAUX_QML.findall(q.read_text(encoding="utf-8"))} \
            | {n for q in (ROOT / "coque" / "Reseau").glob("*.qml") for n in LITTERAUX_QML.findall(q.read_text(encoding="utf-8"))}
        self.assertGreaterEqual(fixes, {"emblem-system", "network-vpn", "system-search", "edit-clear",
                                        "view-conceal", "web-browser", "network-wireless-encrypted"})
        table = charger(ROOT / "icones" / "correspondances.toml")[1]
        manquants = sorted((litteraux | set(ICONES) | fixes) - set(table))
        self.assertEqual(manquants, [])

    def test_aucune_couleur_dans_icones_js(self):
        texte = (ROOT / "coque" / "Barre" / "icones.js").read_text(encoding="utf-8")
        self.assertIsNone(re.search(r"#[0-9a-fA-F]{6}|oklch|Qt\.", texte))


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class BarreIpc(EssaiCoque):
    """Base des tests qui pilotent la coque d'essai de la barre par IPC (sans fenêtre)."""

    essai = ESSAI
    teintes = (55,)

    def preparer(self) -> None:
        """Dernière occasion de poser un fichier dans le dossier surveillé avant le lancement ; ne fait rien ici.

        Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : aucune.
        """

    def setUp(self):
        super().setUp()
        self.installer(55)
        self.preparer()
        self.lancer(self.dir)
        self.attendre("Theme : chargé, teinte 55")

    def appeler(self, *commande) -> str:
        """Appelle une fonction IPC de la cible « barre » et rend sa valeur de retour, sans espaces de fin.

        Entrée : commande — fonction puis arguments (convertis en texte, booléens en true/false).
        Sortie : texte retourné. Erreurs : CalledProcessError si l'appel échoue. Dépendances : qs, lancer.
        """
        args = [str(a).lower() if isinstance(a, bool) else str(a) for a in commande]
        sortie = subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "barre", *args],
                                check=True, capture_output=True, text=True, timeout=DELAI)
        return sortie.stdout.strip()


class IconesTest(BarreIpc, unittest.TestCase):
    """Appelle chaque fonction de icones.js par l'IPC de la coque d'essai de la barre."""

    def test_normaliser_pourcent(self):
        for entree, attendu in ((0.78, "78"), (78, "78"), (1, "100"), (0, "0"), (100, "100"), (130, "100")):
            self.assertEqual(self.appeler("normaliserPourcent", entree), attendu, entree)

    def test_batterie(self):
        self.assertEqual(self.appeler("iconeBatterie", True, 78, False, False), "battery-level-80")
        self.assertEqual(self.appeler("iconeBatterie", True, 78, True, False), "battery-level-80-charging")
        self.assertEqual(self.appeler("iconeBatterie", True, 100, True, True), "battery-level-100-charged")
        self.assertEqual(self.appeler("iconeBatterie", False, 78, False, False), "")
        self.assertEqual(self.appeler("iconeBatterie", True, 97, True, False), "battery-level-100-charged")
        self.assertEqual(self.appeler("iconeBatterie", True, 97, False, False), "battery-level-100")
        self.assertEqual(self.appeler("texteBatterie", 78), "78\u00a0%")

    def reseau(self, carte=True, radio=True, filaire=False, connecte=True, connectivite="full", facture=False, force=0.9):
        """Appelle iconeReseau avec un état par défaut « Wi-Fi joint, excellent signal, internet joignable ».

        Entrées : les champs de l'état, tous nommés. Sortie : le nom d'icône. Erreurs : CalledProcessError.
        Dépendances : appeler.
        """
        return self.appeler("iconeReseau", carte, radio, filaire, connecte, connectivite, facture, force)

    def test_reseau(self):
        # Priorité : rien, filaire, radio coupée, déconnecté, sans internet, facturé, puis les cinq paliers.
        self.assertEqual(self.reseau(carte=False), "")
        self.assertEqual(self.reseau(filaire=True), "network-wired")
        self.assertEqual(self.reseau(filaire=True, connectivite="limited"), "network-wired-no-route")
        self.assertEqual(self.reseau(filaire=True, connectivite="portal"), "network-wired-no-route")
        self.assertEqual(self.reseau(filaire=True, radio=False), "network-wired")
        self.assertEqual(self.reseau(radio=False), "network-wireless-disabled")
        self.assertEqual(self.reseau(connecte=False), "network-wireless-offline")
        self.assertEqual(self.reseau(connecte=False, connectivite="limited"), "network-wireless-offline")
        self.assertEqual(self.reseau(connectivite="limited"), "network-wireless-no-route")
        self.assertEqual(self.reseau(connectivite="none"), "network-wireless-no-route")
        self.assertEqual(self.reseau(connectivite="portal", facture=True), "network-wireless-no-route")
        self.assertEqual(self.reseau(facture=True), "network-wireless-hotspot")
        self.assertEqual(self.reseau(connectivite="unknown"), "network-wireless-signal-excellent")
        for force, palier in ((0.1, "none"), (0.3, "weak"), (0.5, "ok"), (0.7, "good"), (0.9, "excellent"), (1, "excellent")):
            self.assertEqual(self.reseau(force=force), f"network-wireless-signal-{palier}", force)
        self.assertEqual(self.reseau(force="NaN"), "network-wireless-signal-none")

    def test_reseau_filaire_l_emporte(self):
        # Le lien filaire l'emporte sur tout l'état du Wi-Fi, carte présente.
        for radio, connecte in ((False, False), (True, False), (False, True)):
            self.assertEqual(self.reseau(filaire=True, radio=radio, connecte=connecte), "network-wired")
            self.assertEqual(self.reseau(filaire=True, radio=radio, connecte=connecte, connectivite="limited"),
                             "network-wired-no-route")
            self.assertEqual(self.reseau(filaire=True, radio=radio, connecte=connecte, connectivite="portal"),
                             "network-wired-no-route")

    def test_reseau_sans_carte_filaire(self):
        self.assertEqual(self.reseau(carte=False, filaire=True), "network-wired")
        self.assertEqual(self.reseau(carte=False, filaire=True, connecte=False), "network-wired")
        self.assertEqual(self.reseau(carte=False, filaire=True, connectivite="limited"), "network-wired-no-route")

    def test_bluetooth_notifications_moment(self):
        self.assertEqual(self.appeler("iconeBluetooth", False, True), "")
        self.assertEqual(self.appeler("iconeBluetooth", True, False), "bluetooth-disabled")
        self.assertEqual(self.appeler("iconeBluetooth", True, True), "bluetooth-active")
        for nombre, texte in ((0, ""), (1, "1"), (99, "99"), (100, "99+"), (4000, "99+")):
            self.assertEqual(self.appeler("textePastille", nombre), texte)
        self.assertEqual(self.appeler("iconeMoment", "nuit"), "weather-clear-night")
        self.assertEqual(self.appeler("iconeMoment", "jour"), "weather-clear")

    def test_icone_audio_seuils(self):
        self.assertEqual(self.appeler("iconeAudio", True, False, 0), "audio-volume-muted")
        self.assertEqual(self.appeler("iconeAudio", True, False, 33), "audio-volume-low")
        self.assertEqual(self.appeler("iconeAudio", True, False, 34), "audio-volume-medium")
        self.assertEqual(self.appeler("iconeAudio", True, False, 67), "audio-volume-high")
        self.assertEqual(self.appeler("iconeAudio", True, True, 80), "audio-volume-muted")

    def test_icone_luminosite_seuils(self):
        # L2-29 : soleil atténué sous 50 % perçus, soleil plein à partir de 50.
        for pourcent, nom in ((0, "display-brightness-low"), (49, "display-brightness-low"),
                              (50, "display-brightness-high"), (100, "display-brightness-high")):
            self.assertEqual(self.appeler("iconeLuminosite", pourcent), nom)

    def test_icone_sans_sortie(self):
        self.assertEqual(self.appeler("iconeAudio", False, False, 50), "")

    def test_element_disparait_sans_contenu(self):
        self.assertEqual(self.appeler("elementVisible"), "false")
        self.appeler("regler", "battery-level-80", "")
        self.assertEqual(self.appeler("elementVisible"), "true")
        self.appeler("regler", "", "")
        self.assertEqual(self.appeler("elementVisible"), "false")
        self.appeler("regler", "", "lun. 26 oct. 09:41")
        self.assertEqual(self.appeler("elementVisible"), "true")
        self.assertNotIn("ERROR", self.journal())
        # Sans contrôleur Bluetooth, Quickshell signale l'absence de org.bluez : c'est la machine, pas l'élément.
        self.assertNotIn("WARN", "\n".join(l for l in self.journal().splitlines() if '"org.bluez"' not in l))

    def test_police_du_texte_appliquee(self):
        """Le texte de l'élément suit l'échelon 3 de typo.scale et demande les chiffres tabulaires
        (régression : font.features supplantait la liaison de police de Texte, qui retombait sur la police de
        l'application)."""
        self.appeler("regler", "", "lun. 26 oct. 22:48")
        taille, tnum = self.appeler("policeTexte").split(";")
        echelle = json.loads((ROOT / "generated" / "coque-tokens.json").read_text(encoding="utf-8"))["typo"]["scale"]
        self.assertEqual(taille, str(echelle[3]))
        self.assertEqual(tnum, "1")


INDICATEURS = ("Horloge", "Logo", "Maj", "Partage", "Notifications", "Batterie", "JourNuit", "Reseau", "Vpn", "Bluetooth",
               "Audio", "Parametres")


class ElementBarreStatiqueTest(unittest.TestCase):
    """Le source de l'icône de la barre ne porte aucune valeur de mouvement et choisit le bon ressort."""

    def test_couleur_a_l_appui_et_au_survol(self):
        # L'appui et l'ouverture prennent « overlay », le survol seul garde « state » (lecture du source : un appui ni un
        # survol ne se simulent sans fenêtre).
        element = (ROOT / "coque" / "Barre" / "ElementBarre.qml").read_text(encoding="utf-8")
        self.assertIn("params: element.down || element.ouvert || abaisse.moving ? Theme.motion?.transitions.overlay.in"
                      " : Theme.motion?.transitions.state.in", element)

    def test_aucune_valeur_de_mouvement_dans_l_element(self):
        # La descente et le seuil viennent de motion.json, la transition est « overlay », et le banc d'essai (3 px,
        # seuil 0,02, « reveal ») a disparu.
        element = re.sub(r"//.*", "", (ROOT / "coque" / "Barre" / "ElementBarre.qml").read_text(encoding="utf-8"))
        for valeur in ("icon_travel_px", "rest_threshold_px", 'transition: "overlay"'):
            self.assertIn(valeur, element)
        for reste in ('"reveal"', "0.02", "3 *"):
            self.assertNotIn(reste, element)


class ElementBarreBase(BarreIpc):
    """Base des tests de mouvement de l'icône de la barre, par IPC sur l'ElementBarre de la coque d'essai."""

    def motion(self) -> dict:
        """Mouvement chargé par la coque d'essai. Sortie : le contenu de motion.json. Erreurs : OSError."""
        return json.loads((self.dir / "motion.json").read_text())

    def decalage(self) -> float:
        """Descente actuelle de l'icône, en pixels. Sortie : réel. Dépendances : appeler."""
        return float(self.appeler("decalageElement"))

    def jusqua_decalage(self, valeur: float) -> None:
        """Attend que l'icône ait fini de descendre ou de remonter à la valeur donnée.

        Entrée : valeur, décalage attendu. Sortie : aucune. Erreurs : échec du test après DELAI. Dépendances : decalage.
        """
        fin = time.monotonic() + DELAI
        while abs(self.decalage() - valeur) > 1e-6:
            self.assertLess(time.monotonic(), fin, f"décalage {self.decalage()} au lieu de {valeur}")
            time.sleep(0.02)


class ElementBarreTest(ElementBarreBase, unittest.TestCase):
    """Mouvement normal : l'icône descend, la couleur suit « overlay » puis revient à « state »."""

    def test_icone_descend(self):
        # Ouvert, la rangée (icône et texte) descend de icon_travel_px, et remonte à la fermeture.
        travel = self.motion()["popover"]["icon_travel_px"]
        self.appeler("regler", "network-wireless-signal-good", "")
        repos = self.decalage()
        self.appeler("ouvrirElement", True)
        self.jusqua_decalage(repos + travel)
        self.appeler("ouvrirElement", False)
        self.jusqua_decalage(repos)

    def test_couleur_ressort(self):
        # Ouvert, puis tant que l'icône remonte, la couleur suit « overlay » ; au repos (sans survol), « state ».
        transitions = self.motion()["transitions"]
        self.appeler("regler", "network-wireless-signal-good", "")
        repos = self.decalage()
        self.assertEqual(float(self.appeler("ressortCouleur")), transitions["state"]["in"]["stiffness"])
        for ouvert in (True, False):
            self.assertEqual(float(self.appeler("ouvrirElement", ouvert)), transitions["overlay"]["in"]["stiffness"])
        self.jusqua_decalage(repos)
        fin = time.monotonic() + DELAI
        while float(self.appeler("ressortCouleur")) != transitions["state"]["in"]["stiffness"]:
            self.assertLess(time.monotonic(), fin, "la couleur n'est pas revenue au ressort « state »")
            time.sleep(0.02)


    def mouvement(self) -> dict:
        """Relevé du mouvement de l'élément d'essai. Sortie : {remplissage, sortant, couleur}. Dépendances : appeler."""
        return json.loads(self.appeler("mouvementElement"))

    def test_pleine_sans_ouverture(self):
        # « pleine » remplit le glyphe sans le descendre ni lui donner l'accent : seul « ouvert » lie au popover.
        self.appeler("regler", "preferences-system-notifications", "")
        repos, couleur = self.decalage(), self.mouvement()["couleur"]
        self.appeler("reglerElement", True, False)
        fin = time.monotonic() + DELAI
        while self.mouvement()["remplissage"] != 1:
            self.assertLess(time.monotonic(), fin, "le glyphe plein n'est pas arrivé")
            self.assertEqual(self.decalage(), repos)
        self.assertEqual(self.mouvement()["couleur"], couleur)

    def test_fondu_d_icone(self):
        self.appeler("regler", "preferences-system-notifications", "")
        self.appeler("reglerElement", False, True)
        self.assertEqual(self.mouvement()["sortant"], 0)
        self.appeler("regler", "notifications-disabled", "")
        vues, fin = [], time.monotonic() + DELAI
        while (v := self.mouvement()["sortant"]) != 0 or not vues:
            self.assertLess(time.monotonic(), fin, f"couche sortante à {v}")
            vues.append(v)
        self.assertTrue(any(0 < v < 1 for v in vues), vues)

    def test_sans_fondu_pas_de_couche_sortante(self):
        self.appeler("regler", "preferences-system-notifications", "")
        self.appeler("regler", "notifications-disabled", "")
        for _ in range(10):
            self.assertEqual(self.mouvement()["sortant"], 0)


class ElementBarreReduitTest(ElementBarreBase, unittest.TestCase):
    """Mouvement réduit : l'icône ne descend pas ; elle garde ses couleurs animées et son fondu."""

    def preparer(self):
        (self.dir / "mouvement.json").write_text('{"reduit": true}')

    def test_icone_descend(self):
        self.appeler("regler", "network-wireless-signal-good", "")
        repos = self.decalage()
        self.appeler("ouvrirElement", True)
        for _ in range(15):
            self.assertEqual(self.decalage(), repos)
            time.sleep(0.02)
        self.appeler("ouvrirElement", False)
        self.assertEqual(self.decalage(), repos)


class IndicateursStatiqueTest(unittest.TestCase):
    """Règles lisibles dans le texte QML des indicateurs : aucun sondage, aucun serveur de notifications."""

    def qml(self):
        return {f.name: f.read_text(encoding="utf-8") for f in (ROOT / "coque" / "Barre").glob("*.qml")}

    def test_dix_indicateurs_inscrits(self):
        qmldir = (ROOT / "coque" / "Barre" / "qmldir").read_text(encoding="utf-8")
        for nom in INDICATEURS:
            self.assertIn(f"{nom} 1.0 {nom}.qml", qmldir)
            self.assertTrue((ROOT / "coque" / "Barre" / f"{nom}.qml").is_file())

    def test_aucun_sondage(self):
        for nom, texte in self.qml().items():
            self.assertNotRegex(texte, r"repeat:\s*true", nom)
            if "Timer" in texte:  # seule la minuterie de relance, à un coup, est permise
                self.assertRegex(texte, r"repeat:\s*false", nom)
            self.assertNotIn("NotificationServer", texte, nom)

    def test_horloge_en_francais(self):
        texte = self.qml()["Horloge.qml"]
        self.assertIn("ddd d MMM HH:mm", texte)
        self.assertIn("fr_FR", texte)

    def test_chiffres_tabulaires_dans_element(self):
        self.assertIn("tabulaire: true", self.qml()["ElementBarre.qml"])

    def test_cliquables(self):
        qml = self.qml()
        self.assertIn("cliquable: true", qml["JourNuit.qml"])
        # La bascule passe par la vague (L2-86), qui fige l'écran avant de lancer dunei-theme.
        self.assertRegex(qml["JourNuit.qml"], r'onClicked:\s*EtatVague\.demander\("bascule"\)')
        self.assertNotIn("Process", qml["JourNuit.qml"])
        self.assertIn("EtatVague.poserOrigine(", qml["JourNuit.qml"])
        self.assertRegex(qml["Barre.qml"], r"JourNuit \{ id: jourNuit; ecran: barre\.screen\?\.name")
        cliquables = sorted(nom for nom in INDICATEURS if "cliquable: true" in qml[f"{nom}.qml"])
        self.assertEqual(cliquables, ["Audio", "Batterie", "Bluetooth", "JourNuit", "Logo", "Maj", "Notifications",
                                      "Parametres", "Partage", "Reseau"])
        # Le logo bascule le menu de déconnexion (L2-23).
        self.assertRegex(qml["Logo.qml"], r"onClicked:\s*Deconnexion\.basculer\(\)")
        # La cloche ouvre le panneau des notifications par son clic gauche et bascule « ne pas déranger » au droit.
        self.assertRegex(qml["Notifications.qml"], r"onClicked:\s*panneau\?\.basculer\(barre\)")
        self.assertRegex(qml["Notifications.qml"], r"acceptedButtons:\s*Qt\.RightButton")
        self.assertRegex(qml["Bluetooth.qml"], r"onClicked:\s*ouvert\s*=\s*!ouvert")
        # Un clic bascule « ouvert », que la barre reporte sur le PopoverReseau (voir test_popover_accroche) ;
        # l'icône vient du singleton.
        self.assertRegex(qml["Reseau.qml"], r"onClicked:\s*ouvert\s*=\s*!ouvert")
        self.assertIn("EtatReseau.icone", qml["Reseau.qml"])

    def test_popover_accroche(self):
        # Le popover du réseau est hébergé par la fenêtre des popovers et ancré sous l'indicateur ; « ouvert » s'affecte
        # dans les deux sens. La barre est associée à la prise du clavier par l'hôte (voir test_hote_accroche).
        barre = self.qml()["Barre.qml"]
        self.assertRegex(barre, r"PopoverReseau \{\s*id: popoverReseau\s*heberge: true\s*ancre: reseau\s*"
                                r"onFerme: reseau\.ouvert = false")
        self.assertIn("onOuvertChanged: popoverReseau.ouvert = ouvert", barre)

    def test_popover_bluetooth_accroche(self):
        # Même accroche que le popover réseau (voir test_popover_accroche), sous l'indicateur Bluetooth.
        barre = self.qml()["Barre.qml"]
        self.assertRegex(barre, r"PopoverBluetooth \{\s*id: popoverBluetooth\s*heberge: true\s*ancre: bluetooth\s*"
                                r"onFerme: bluetooth\.ouvert = false")
        self.assertIn("onOuvertChanged: popoverBluetooth.ouvert = ouvert", barre)

    def test_popover_audio_accroche(self):
        # Même accroche que le popover réseau, sous l'indicateur audio ; l'indicateur tient aussi
        # EtatAudio.tenirPopover, qui retient la presqu'île tant que le popover est ouvert (décision 12).
        qml = self.qml()
        self.assertRegex(qml["Barre.qml"], r"PopoverAudio \{\s*id: popoverAudio\s*heberge: true\s*ancre: audio\s*"
                                           r"onFerme: audio\.ouvert = false")
        self.assertIn("onOuvertChanged: popoverAudio.ouvert = ouvert", qml["Barre.qml"])
        self.assertRegex(qml["Audio.qml"], r"onClicked:\s*ouvert\s*=\s*!ouvert")
        self.assertIn("onOuvertChanged: EtatAudio.tenirPopover(indicateur, ouvert)", qml["Audio.qml"])
        self.assertIn("Component.onDestruction: EtatAudio.tenirPopover(indicateur, false)", qml["Audio.qml"])
        self.assertIn("Icones.iconeAudio(EtatAudio.presente, EtatAudio.muet, EtatAudio.volume)", qml["Audio.qml"])

    def test_popover_energie_accroche(self):
        # Même accroche que le popover réseau, sous l'indicateur de batterie, élément cliquable nommé « batterie ».
        qml = self.qml()
        self.assertRegex(qml["Barre.qml"], r"PopoverEnergie \{\s*id: popoverEnergie\s*heberge: true\s*ancre: batterie\s*"
                                           r"onFerme: batterie\.ouvert = false")
        self.assertRegex(qml["Barre.qml"], r"Batterie \{\s*id: batterie\s*onOuvertChanged: popoverEnergie\.ouvert = ouvert")
        self.assertRegex(qml["Batterie.qml"], r"onClicked:\s*ouvert\s*=\s*!ouvert")

    def test_popover_partage_accroche(self):
        # Même accroche ; l'indicateur, entre l'avis des mises à jour et la cloche, a sa région de saisie.
        qml = self.qml()
        self.assertRegex(qml["Barre.qml"], r"PopoverPartage \{\s*id: popoverPartage\s*heberge: true\s*ancre: partage\s*"
                                           r"onFerme: partage\.ouvert = false")
        self.assertRegex(qml["Barre.qml"], r"Maj \{ id: maj \}\s*Partage \{\s*id: partage\s*"
                                           r"onOuvertChanged: popoverPartage\.ouvert = ouvert\s*\}\s*Notifications")
        self.assertIn("width: partage.visible ? partage.width : 0", qml["Barre.qml"])

    def test_hote_accroche(self):
        # Une seule fenêtre hôte par barre, pour ses cinq popovers.
        self.assertRegex(self.qml()["Barre.qml"], r"HotePopovers \{\s*barre: barre\s*popovers: \[popoverReseau, popoverBluetooth, popoverAudio, popoverEnergie, popoverPartage\]")

    def test_reseau_disparait_sans_materiel(self):
        # Ni carte ni filaire : l'icône est vide, donc l'élément (sans icône, image ni texte) est invisible.
        # iconeReseau rend une chaîne vide sans carte ni filaire : voir test_reseau_sans_carte_filaire et test_reseau.
        self.assertNotRegex(self.qml()["Reseau.qml"], r"\bvisible:\s*true")

    def test_icones_fixes_existent(self):
        for nom in ("emblem-system", "network-vpn"):
            for suffixe in ("", "-fill"):
                self.assertTrue((SYMBOLIQUES / f"{nom}{suffixe}-symbolic.svg").is_file(), nom)


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class RelanceTest(BarreIpc, unittest.TestCase):
    """Les processus résidents sont relancés après leur sortie ; la lecture suit chaque ligne."""

    def test_relance_apres_sortie(self):
        compte = Path(self.tmp.name) / "compte"
        self.appeler("surveillerVpn", f"echo x >> {compte}; exit 0", "true")
        time.sleep(3.2)
        self.assertGreaterEqual(len(compte.read_text().split()), 2)
        self.assertGreaterEqual(int(self.appeler("relancesVpn")), 2)

    def test_surveillance_meurt_avec_la_coque(self):
        """La surveillance ne survit pas à une coque tuée d'un SIGKILL (orphelins de nmcli monitor, décembre 2026).

        Entrées : aucune. Sortie : aucune. Erreurs : échec si le processus de surveillance vit encore deux secondes
        après la mort de la coque. Dépendances : appeler (surveillerVpn), setpriv.
        """
        fichier = Path(self.tmp.name) / "pid"
        self.appeler("surveillerVpn", f"echo $$ > {fichier}; exec sleep 60", "true")
        fin = time.monotonic() + DELAI
        while not fichier.exists() or not fichier.read_text().strip():
            self.assertLess(time.monotonic(), fin, "la surveillance n'a pas démarré")
            time.sleep(0.05)
        pid = int(fichier.read_text())
        self.proc.kill()
        self.proc.wait(timeout=DELAI)
        fin = time.monotonic() + 2
        while Path(f"/proc/{pid}").exists():
            if time.monotonic() > fin:
                os.kill(pid, signal.SIGKILL)
                self.fail("la surveillance a survécu à la coque")
            time.sleep(0.05)

    def valeur_apres_ligne(self, surveiller, etat, avant, apres, lecture, attente, indice):
        """Vérifie qu'une ligne de surveillance déclenche une nouvelle lecture, distincte de la lecture initiale.

        Entrées : surveiller, fonction IPC ; etat, indicateur lu ; avant et apres, contenus successifs du fichier
        lu par la lecture ; lecture, préfixe de la commande de lecture ; attente, durée laissée ; indice, texte de
        etat attendu à la fin. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler.
        """
        fichier = Path(self.tmp.name) / f"etat-{etat}"
        fichier.write_text(avant)
        self.appeler(surveiller, f"sleep 0.7; echo {apres} > {fichier}; echo ligne; sleep 5", f"{lecture}{fichier}")
        time.sleep(0.4)
        self.assertNotIn(indice, self.appeler("etat", etat), "la lecture initiale ne doit pas donner la valeur finale")
        time.sleep(attente)
        self.assertIn(indice, self.appeler("etat", etat))

    def cloche(self) -> dict:
        """État de la cloche de la coque d'essai. Sortie : dictionnaire (voir etatCloche). Dépendances : appeler."""
        return json.loads(self.appeler("etatCloche"))

    def test_cloche_etats(self):
        self.assertEqual(self.cloche(), {"icone": "preferences-system-notifications", "pleine": False,
                                         "cliquable": True, "ouvert": False, "forme": "", "texte": "", "bascules": 0,
                                         "barre": False, "nePasDeranger": False})
        self.appeler("cloche", 3, False)
        e = self.cloche()
        self.assertEqual((e["pleine"], e["forme"], e["texte"]), (True, "nombre", "3"))
        self.appeler("cloche", 150, False)
        self.assertEqual(self.cloche()["texte"], "99+")
        self.appeler("cloche", 3, True)
        e = self.cloche()
        self.assertEqual((e["pleine"], e["forme"]), (True, "boule"))
        self.appeler("cliquerCloche", "droit")
        e = self.cloche()
        # Sous « ne pas déranger », la cloche barrée ne porte ni nombre ni boule (retour de recette de L2-67).
        self.assertEqual((e["icone"], e["forme"], e["texte"], e["nePasDeranger"], e["bascules"]),
                         ("notifications-disabled", "", "", True, 0))
        self.appeler("ouvrirPanneau", True)
        self.assertTrue(self.cloche()["ouvert"])

    def test_logo_ouvre_deconnexion(self):
        """Un clic sur le logo ouvre le menu de déconnexion, un second le referme.

        Entrées : aucune. Sortie : aucune. Erreurs : échec si le logo n'est pas cliquable ou si l'IPC « deconnexion »
        ne dit pas « ouvert » après le clic. Dépendances : appeler (cliquerLogo), qs (cible « deconnexion »).
        """
        def etat() -> bool:
            sortie = subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "deconnexion", "etat"],
                                    check=True, capture_output=True, text=True, timeout=DELAI).stdout
            return json.loads(sortie)["ouvert"]
        self.assertFalse(etat())
        self.assertEqual(json.loads(self.appeler("etatLogo")), {"cliquable": True, "ouvert": False})
        self.appeler("cliquerLogo")
        self.assertTrue(etat())
        self.assertTrue(json.loads(self.appeler("etatLogo"))["ouvert"])
        self.appeler("cliquerLogo")
        self.assertFalse(etat())

    def test_cloche_clics(self):
        self.appeler("cliquerCloche", "gauche")
        e = self.cloche()
        self.assertEqual((e["bascules"], e["barre"], e["nePasDeranger"]), (1, True, False))

    def test_pastille_s_anime(self):
        # L'apparition de la pilule, puis son remplacement par la boule, passent par des opacités intermédiaires.
        def suivre(cle: str, cible: float) -> list[float]:
            vues, fin = [], time.monotonic() + DELAI
            while (v := json.loads(self.appeler("mouvementPastille"))[cle]) != cible:
                self.assertLess(time.monotonic(), fin, f"{cle} à {v} au lieu de {cible}")
                vues.append(v)
            return vues
        self.assertEqual(json.loads(self.appeler("mouvementPastille")), {"pilule": 0, "boule": 0, "ancien": 0})
        self.appeler("cloche", 1, False)
        self.assertTrue(any(0 < v < 1 for v in suivre("pilule", 1)))
        self.appeler("cloche", 1, True)
        self.assertTrue(any(0 < v < 1 for v in suivre("boule", 1)))
        suivre("pilule", 0)

    def test_chiffres_en_fondu(self):
        # Un nombre qui change passe par un fondu croisé : l'ancien texte s'efface pendant que le nouveau paraît.
        self.appeler("cloche", 3, False)
        self.jusqua_pastille(lambda m: m["pilule"] == 1)
        self.appeler("cloche", 4, False)
        vues, fin = [], time.monotonic() + DELAI
        while (v := json.loads(self.appeler("mouvementPastille"))["ancien"]) != 0 or not vues:
            self.assertLess(time.monotonic(), fin, f"ancien texte à {v}")
            vues.append(v)
        self.assertTrue(any(0 < v < 1 for v in vues), vues)
        self.assertEqual(self.cloche()["texte"], "4")

    def test_chiffres_centres(self):
        # Le dessin des chiffres est centré dans la pilule, sans arrondi au pixel logique : à l'échelle 1,25, arrondir
        # la position décalait le « 1 » d'environ 0,75 px physique vers le bas (seconde recette de L2-67).
        for nombre in (1, 7, 42, 150):
            self.appeler("cloche", nombre, False)
            self.jusqua_pastille(lambda m: m["pilule"] == 1)
            time.sleep(0.6)
            dx, dy = json.loads(self.appeler("centrageChiffres"))
            self.assertLessEqual(abs(dx), 0.05, f"{nombre} : décalage horizontal {dx}")
            self.assertLessEqual(abs(dy), 0.05, f"{nombre} : décalage vertical {dy}")

    def jusqua_pastille(self, condition) -> None:
        """Attend un état du mouvement de la pastille. Entrée : condition sur {pilule, boule, ancien}.
        Sortie : aucune. Erreurs : échec du test au délai. Dépendances : appeler."""
        fin = time.monotonic() + DELAI
        while not condition(json.loads(self.appeler("mouvementPastille"))):
            self.assertLess(time.monotonic(), fin, "pastille")
            time.sleep(0.02)

    def test_vpn_lit_apres_ligne(self):
        self.valeur_apres_ligne("surveillerVpn", "vpn", "", "wireguard", "cat ", 1.5, "visible=true")

    def test_ligne_pendant_lecture_non_perdue(self):
        """Deux lignes rapprochées, lecture lente : l'état final reflète la seconde valeur."""
        fichier = Path(self.tmp.name) / "etat-rafale"
        fichier.write_text("")
        self.appeler("surveillerVpn",
                     f"sleep 0.8; echo ligne; sleep 0.2; echo wireguard > {fichier}; echo ligne; sleep 5",
                     f"cat {fichier}; sleep 0.5")
        time.sleep(2.5)
        self.assertIn("visible=true", self.appeler("etat", "vpn"))

    def test_indicateurs_sans_erreur(self):
        for nom in ("horloge", "logo", "batterie", "jourNuit", "reseau", "bluetooth", "parametres"):
            self.assertIn("visible=", self.appeler("etat", nom))
        self.assertIn("cliquable=true", self.appeler("etat", "jourNuit"))
        self.assertIn("cliquable=true", self.appeler("etat", "reseau"))
        self.assertRegex(self.appeler("etat", "horloge"), r"texte=\w+\.? \d+ \w+\.? \d\d:\d\d")
        self.assertIn("icone=emblem-system", self.appeler("etat", "parametres"))
        self.assertNotIn("ERROR", self.journal())


class MajBarreTest(BarreIpc, unittest.TestCase):
    """Avis des mises à jour prêtes dans la barre (L2-38) : apparition selon EtatMaj, pastille, clic.

    La coque d'essai pointe EtatMaj sur maj.json dans le dossier des jetons ; ses fenêtres, son lanceur et son envoi à
    Hyprland sont des faux qui consignent les commandes, sans rien lancer ni rien envoyer.
    """

    # Commande attendue au clic sans terminal ouvert (fiche, section 6).
    COMMANDE = ["uwsm", "app", "--", "kitty", "-1", "--class", "dunei-maj", "-e", "dunei-maj", "--attendre"]

    def ecrire(self, nombre: int, derniere: str | None = None) -> None:
        """Remplace maj.json par renommage, comme dunei-maj-etat, avec des paquets non sensibles.

        Entrées : nombre, le nombre de paquets en attente ; derniere, date ISO de la dernière mise à jour complète,
        nulle par défaut (avis dû). Sortie : aucune. Erreurs : OSError. Dépendances : aucune.
        """
        paquets = [f"paquet{i} 1.0-1 -> 1.1-1" for i in range(nombre)]
        temp = self.dir / ".maj.json.tmp"
        temp.write_text(json.dumps({"paquets": paquets, "derniere": derniere}), encoding="utf-8")
        os.replace(temp, self.dir / "maj.json")

    def maj(self) -> dict:
        """État de l'avis. Sortie : dictionnaire (voir etatMaj de la coque d'essai). Dépendances : appeler."""
        return json.loads(self.appeler("etatMaj"))

    def jusqua(self, **attendu) -> list[dict]:
        """Interroge l'avis jusqu'à ce que les clés données aient les valeurs voulues.

        Entrées : attendu, les clés et leurs valeurs. Sortie : les états vus en chemin, le dernier compris.
        Erreurs : échec du test au délai, avec le dernier état. Dépendances : maj.
        """
        vus, fin = [], time.monotonic() + DELAI
        while True:
            vus.append(e := self.maj())
            if all(e.get(c) == v for c, v in attendu.items()) or time.monotonic() > fin:
                self.assertEqual({c: e.get(c) for c in attendu}, attendu)
                return vus

    def test_absent_sans_avis(self):
        self.assertEqual(self.maj(), {"nombre": 0, "visible": False, "presence": 0, "icone": "", "texte": "",
                                      "lances": [], "envois": []})
        # Mise à jour complète récente, aucun paquet sensible : le nombre est lu, l'avis reste absent.
        maintenant = time.strftime("%Y-%m-%dT%H:%M:%S%z")
        self.ecrire(3, maintenant[:-2] + ":" + maintenant[-2:])
        self.jusqua(nombre=3)
        time.sleep(0.5)
        self.assertEqual({c: self.maj()[c] for c in ("visible", "presence", "icone")},
                         {"visible": False, "presence": 0, "icone": ""})

    def test_parait_et_disparait(self):
        self.ecrire(3)
        vus = self.jusqua(visible=True, presence=1, icone="software-update-available", texte="3")
        self.assertTrue(any(0 < e["presence"] < 1 for e in vus), "apparition sans fondu")
        self.ecrire(120)
        self.jusqua(texte="99+")
        self.ecrire(0)
        vus = self.jusqua(visible=False, presence=0, icone="")
        self.assertTrue(any(0 < e["presence"] < 1 for e in vus), "disparition sans fondu")
        self.assertNotIn("ERROR", self.journal())

    def test_clic_lance_le_terminal(self):
        self.ecrire(1)
        self.jusqua(visible=True)
        self.appeler("cliquerMaj")
        e = self.maj()
        self.assertEqual((e["lances"], e["envois"]), ([self.COMMANDE], []))

    def test_clic_ramene_le_terminal(self):
        self.ecrire(1)
        self.jusqua(visible=True)
        self.appeler("fenetreMaj", "0x5f3a", "dunei-maj")
        self.appeler("cliquerMaj")
        e = self.maj()
        self.assertEqual((e["lances"], e["envois"]), ([], ['hl.dsp.focus({ window = "address:0x5f3a" })']))


class FormeTest(BarreIpc, unittest.TestCase):
    """Appelle chaque fonction de forme.js par l'IPC de la coque d'essai de la barre."""

    def cibles(self, *args) -> dict:
        """Entrée : arguments de cibles(). Sortie : la forme décodée. Dépendances : appeler."""
        return json.loads(self.appeler("cibles", *args))

    def test_cibles(self):
        self.assertEqual(self.cibles(False, 100, 30, 200, 300, 1000, 8), {"gauche": 100, "droite": 130, "hauteur": 0})
        ouvert = self.cibles(True, 950, 30, 200, 300, 1000, 8)
        self.assertEqual(ouvert["droite"], 992)
        self.assertEqual(ouvert["droite"] - ouvert["gauche"], 200)
        self.assertEqual(ouvert["hauteur"], 300)
        nul = self.cibles(True, 400, 0, 200, 300, 1000, 8)
        self.assertTrue(8 <= nul["gauche"] and nul["droite"] <= 992)
        # Plus large que l'écran : le cadre part de la marge gauche (ancrage.js).
        self.assertEqual(self.cibles(True, 400, 30, 1200, 300, 1000, 8), {"gauche": 8, "droite": 1208, "hauteur": 300})

    def test_trajet(self):
        forme = '{"gauche":10,"droite":50,"hauteur":20}'
        self.assertEqual(self.appeler("trajet", forme, forme), "0")
        self.assertEqual(self.appeler("trajet", forme, '{"gauche":10,"droite":80,"hauteur":25}'), "30")
        self.assertEqual(self.appeler("trajet", forme, '{"gauche":0,"droite":50,"hauteur":20}'), "10")

    def test_contenu_permis(self):
        self.assertEqual(self.appeler("contenuPermis", False, 90, 100, 0.65), "true")
        self.assertEqual(self.appeler("contenuPermis", True, 40, 100, 0.65), "false")
        self.assertEqual(self.appeler("contenuPermis", True, 35, 100, 0.65), "true")
        self.assertEqual(self.appeler("contenuPermis", True, 0, 0, 0.65), "true")

    def test_opacite_disque(self):
        self.assertEqual(self.appeler("opaciteDisque", False, True, 0.5, 0.3), "1")
        self.assertEqual(self.appeler("opaciteDisque", False, True, 1, 0.3), "0.3")
        self.assertEqual(self.appeler("opaciteDisque", False, False, 0.5, 0.3), "0.3")
        self.assertEqual(self.appeler("opaciteDisque", True, True, 0.5, 0.3), "0.3")
        self.assertEqual(self.appeler("opaciteDisque", False, True, 0, 0.3), "1")
        self.assertEqual(self.appeler("opaciteDisque", True, True, 0, 0.3), "0.3")

    def test_rayon(self):
        self.assertEqual(self.appeler("rayon", 12, 200, 100), "12")
        self.assertEqual(self.appeler("rayon", 12, 200, 10), "5")
        self.assertEqual(self.appeler("rayon", 12, 8, 100), "4")
        self.assertEqual(self.appeler("rayon", 12, 0, 100), "0")
        self.assertEqual(self.appeler("rayon", 12, -5, 100), "0")


class BarreStructureTest(unittest.TestCase):
    """La barre, la coque de session et son unité respectent les contraintes de la spec (texte seul)."""

    @classmethod
    def setUpClass(cls):
        cls.barre = (ROOT / "coque" / "Barre" / "Barre.qml").read_text(encoding="utf-8")

    def test_geometrie_et_calque(self):
        """La hauteur vient du seul jeton layout.systemBarHeight (L2-62), qui vaut la hauteur réelle de 28 px ; la zone
        réservée la suit, et la fenêtre n'est montrée qu'une fois ce jeton lu."""
        self.assertRegex(self.barre, r"implicitHeight:\s*Theme\.layout\?\.systemBarHeight\b")
        self.assertRegex(self.barre, r"exclusiveZone:\s*implicitHeight\b")
        self.assertRegex(self.barre, r"visible:\s*implicitHeight > 0")
        self.assertEqual(
            json.loads((ROOT / "generated" / "coque-tokens.json").read_text())["layout"]["systemBarHeight"], 28)
        self.assertIn('namespace: "dunei-barre"', self.barre)
        self.assertIn('color: "transparent"', self.barre)
        self.assertIn("WlrKeyboardFocus.None", self.barre)

    def test_masque_ne_couvre_que_les_cliquables(self):
        """Le masque de saisie couvre chaque indicateur cliquable de la barre, et lui seul (D100, recette L2-23).

        Rôle : un élément cliquable absent du masque ne reçoit jamais de clic réel, le compositeur le laissant passer
        au bureau ; les essais qui émettent « clicked » par IPC ne le voient pas (le logo, recette 1 de L2-23).
        Entrées : aucune. Sortie : aucune. Erreurs : échec si un cliquable manque au masque, si une région vise un
        élément d'affichage, ou si une région ne suit pas sa rangée ou la visibilité de son élément.
        Dépendances : Barre.qml, les fichiers QML des indicateurs (cliquable: true).
        """
        masque = re.search(r"mask:\s*Region\s*\{(.*?)\n    \}\n", self.barre, re.S)
        self.assertIsNotNone(masque)
        self.assertNotRegex(self.barre, r"\bitem:")
        # Identifiant de chaque indicateur posé dans la barre, et ceux dont le composant est cliquable.
        poses = dict(re.findall(r"\b(" + "|".join(INDICATEURS) + r")\s*\{\s*id:\s*(\w+)", self.barre))
        cliquables = {nom for nom in INDICATEURS
                      if "cliquable: true" in (ROOT / "coque" / "Barre" / f"{nom}.qml").read_text(encoding="utf-8")}
        self.assertEqual(cliquables - poses.keys(), set(), "indicateur cliquable sans identifiant dans la barre")
        # La rangée des icônes tierces (RangeeZone, L2-15) est cliquable par ses icônes : sa région s'ajoute.
        self.assertRegex(self.barre, r"RangeeZone\s*\{\s*id:\s*zone\b")
        attendus = {poses[nom] for nom in cliquables} | {"zone"}
        # Une Region qui nomme un item ne suit que ses déplacements dans son parent : le masque se calcule par
        # rangée, pour suivre aussi le glissement de la rangée quand une icône apparaît (D100).
        couverts = re.findall(r"x:\s*rangee\.x\s*\+\s*(gauche|droite)\.x\s*\+\s*(\w+)\.x\b", masque.group(1))
        self.assertEqual({nom for _, nom in couverts}, attendus)
        self.assertEqual(len(couverts), len(attendus))
        for rangee, nom in couverts:
            self.assertRegex(masque.group(1), rf"y:\s*rangee\.y\s*\+\s*{rangee}\.y\s*\+\s*{nom}\.y\b")
            self.assertRegex(masque.group(1), rf"height:\s*{nom}\.height\b")
            # Invisible (matériel absent, logo sans jeton), l'indicateur garde sa largeur : le masque ne doit alors
            # rien couvrir. L'interrupteur, toujours visible, porte la région racine.
            if nom == "zone":
                self.assertRegex(masque.group(1), r"width:\s*zone\.visible\s*\?\s*zone\.largeurIcones\s*:\s*0\b")
            elif nom != "jourNuit":
                self.assertRegex(masque.group(1), rf"width:\s*{nom}\.visible\s*\?\s*{nom}\.width\s*:\s*0\b")
        self.assertRegex(self.barre, r"RowLayout\s*\{\s*id:\s*rangee\b")
        self.assertRegex(self.barre, r"RowLayout\s*\{\s*id:\s*gauche\b")
        self.assertRegex(self.barre, r"RowLayout\s*\{\s*id:\s*droite\b")

    def test_survol_reserve_aux_cliquables(self):
        element = (ROOT / "coque" / "Barre" / "ElementBarre.qml").read_text(encoding="utf-8")
        self.assertIn("element.cliquable && element.hovered", element)

    def test_ordre_des_indicateurs(self):
        droite = ["Maj", "Notifications", "Batterie", "JourNuit", "Reseau", "Vpn", "Bluetooth", "Audio", "Parametres"]
        trouves = re.findall(
            r"\b(Logo|Horloge|Maj|Notifications|Batterie|JourNuit|Reseau|Vpn|Bluetooth|Audio|Parametres)\s*\{", self.barre)
        self.assertEqual(trouves, ["Logo", "Horloge"] + droite)

    def test_coque_et_unite(self):
        shell = (ROOT / "coque" / "shell.qml").read_text(encoding="utf-8")
        for pragma in (f"//@ pragma IconTheme {THEME}", "//@ pragma Env QSG_DISTANCEFIELD_ANTIALIASING=gray"):
            self.assertIn(pragma, shell)
        for chemin in ("coque/Barre/essai", "coque/Composants/essai", "coque/outils/planche", "coque/outils/verre"):
            self.assertIn(f"//@ pragma IconTheme {THEME}",
                          (ROOT / chemin / "shell.qml").read_text(encoding="utf-8"), chemin)
        self.assertIn("Variants", shell)
        self.assertIn("Presquile", shell)
        unite = (ROOT / "config" / "systemd" / "user" / "dunei-coque.service").read_text(encoding="utf-8")
        for ligne in ("ExecStart=/usr/bin/qs -n -c dunei", "PartOf=graphical-session.target", "Restart=always",
                      "MemoryTHP=madvise", "UnsetEnvironment=QT_QPA_PLATFORMTHEME",
                      "Environment=UWSM_APP_UNIT_TYPE=service"):
            self.assertIn(ligne, unite)
        self.assertEqual(unite.splitlines()[1].split("—")[0].strip(), "# Posé par DuneI depuis config/")
        self.assertIn("dunei-coque.service", (ROOT / "session.toml").read_text(encoding="utf-8"))


class HoteStatiqueTest(unittest.TestCase):
    """La fenêtre hôte des popovers, qui ne se charge pas sous offscreen, et le retrait de l'essai jetable."""

    BARRE = ROOT / "coque" / "Barre"

    def lire(self, nom: str) -> str:
        """Texte d'un fichier du module Barre. Entrée : nom. Sortie : texte. Erreurs : OSError s'il manque."""
        return (self.BARRE / nom).read_text(encoding="utf-8")

    def test_fenetre(self):
        # Calque à lui, sans zone réservée, à une ligne au repos (D109), au clavier seulement popover ouvert.
        hote = self.lire("HotePopovers.qml")
        for ligne in ('WlrLayershell.namespace: "dunei-popovers"', "exclusionMode: ExclusionMode.Ignore",
                      "WlrLayershell.layer: WlrLayer.Overlay", 'color: "transparent"',
                      "anchors { top: true; left: true; right: true }",
                      "WlrLayershell.keyboardFocus: courant ? WlrKeyboardFocus.OnDemand : WlrKeyboardFocus.None",
                      "implicitHeight: deploye ? (screen?.height ?? 1) : 1"):
            self.assertIn(ligne, hote)

    def test_masque_vide_sans_courant(self):
        # Les clics traversent dès qu'ouvert est faux, sans attendre la fin de la fermeture du cadre.
        hote = self.lire("HotePopovers.qml")
        self.assertRegex(hote, r"mask: Region \{[^}]*width: hote\.courant \? [^}]*height: hote\.courant \? ")

    def test_prise_du_clavier(self):
        # La barre partage la prise : un clic sur une autre icône passe à son popover sans fermeture parasite.
        hote = self.lire("HotePopovers.qml")
        self.assertRegex(hote, r"HyprlandFocusGrab \{\s*windows: hote\.barre \? \[hote, hote\.barre\] : \[hote\]\s*"
                               r"active: hote\.courant !== null\s*onCleared: if \(hote\.courant\) hote\.courant\.ouvert = false")

    def test_aucun_nombre_de_mouvement(self):
        # Hors commentaires, seuls 0, 1 et 2 s'écrivent (indices, ligne de repos, deux retraits) : tout vient de Theme.
        for nom in ("HotePopovers.qml", "CadrePopovers.qml"):
            code = re.sub(r"//.*", "", self.lire(nom))
            self.assertEqual([n for n in re.findall(r"(?<![\w.])\d+(?:\.\d+)?", code) if n not in ("0", "1", "2")], [], nom)

    def test_cadre_lit_les_valeurs_de_mouvement(self):
        cadre = self.lire("CadrePopovers.qml")
        for valeur in ("rest_threshold_px", "passage_content_at", 'transition: "overlay"', 'nature: "fondu"'):
            self.assertIn(valeur, cadre)

    def test_types_declares(self):
        qmldir = self.lire("qmldir")
        self.assertIn("HotePopovers 1.0 HotePopovers.qml", qmldir)
        self.assertIn("CadrePopovers 1.0 CadrePopovers.qml", qmldir)

    def test_overlay_ne_cite_pas_l_hote(self):
        # La primitive ignore la fenêtre qui l'héberge : elle reste réutilisable hors de la barre.
        code = re.sub(r"//.*", "", (ROOT / "coque" / "Composants" / "Overlay.qml").read_text(encoding="utf-8"))
        self.assertNotIn("HotePopovers", code)

    def test_regle_de_calque(self):
        self.assertIn('"^dunei-popovers$"', (ROOT / "generated" / "hyprland-layers.lua").read_text(encoding="utf-8"))

    def test_essai_jetable_retire(self):
        # L'essai validé à l'écran ne laisse derrière lui ni commande de test, ni mesure, ni parcours d'arbre.
        for chemin in (ROOT / "coque").rglob("*.qml"):
            if "essai" in chemin.parts:
                continue
            texte = chemin.read_text(encoding="utf-8")
            for reste in ("essaiBarre", "ESSAI JETABLE", "MESURE", "voiler(", "t0 ="):
                self.assertNotIn(reste, texte, chemin)


@unittest.skipUnless(QS, "Quickshell requis")
class HoteBase(EssaiCoque):
    """Base des essais du chemin hébergé d'Overlay et du cadre des popovers, dans une fenêtre offscreen.

    Le contenu est factice ; les clics et les touches sont synthétisés dans la coque d'essai et n'atteignent pas le
    bureau. Formes attendues : le retrait de 4 px de chaque côté du contenu, a sous son ancre, b serré à 8 px du bord.
    """

    essai = ESSAI / "hote"
    teintes = (55,)
    environnement = {"QT_QPA_PLATFORM": "offscreen"}
    FERME_A = {"gauche": 600, "droite": 628, "hauteur": 0}
    OUVERT_A = {"gauche": 600, "droite": 808, "hauteur": 308}
    OUVERT_B = {"gauche": 704, "droite": 992, "hauteur": 158}
    OUVERT_C = {"gauche": 100, "droite": 228, "hauteur": 408}

    def preparer(self) -> None:
        """Dernière occasion de poser un fichier dans le dossier surveillé avant le lancement ; ne fait rien ici.

        Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : aucune.
        """

    def setUp(self):
        super().setUp()
        self.installer(55)
        self.preparer()
        self.lancer(self.dir)
        self.attendre("essai : prêt true")

    def ipc(self, fonction: str, *args) -> str:
        """Appelle une fonction de la cible « hote ». Entrées : fonction, args (booléens en true/false).

        Sortie : la sortie standard. Erreurs : CalledProcessError si l'appel échoue. Dépendances : qs.
        """
        texte = [str(a).lower() if isinstance(a, bool) else str(a) for a in args]
        return subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "hote", fonction, *texte],
                              check=True, capture_output=True, text=True, timeout=DELAI).stdout.strip()

    def etat(self) -> dict:
        """Relevé de la coque d'essai, décodé. Sortie : dictionnaire.

        Erreurs : échec du test sur une réponse vide, avec l'erreur de la coque (voir decoder).
        Dépendances : ipc, decoder.
        """
        return self.decoder(lambda: self.ipc("etat"))

    def ouvrir(self, nom: str, valeur: bool = True) -> dict:
        """Ouvre ou ferme un Overlay. Entrées : nom, valeur. Sortie : l'état lu dans la même passe.

        Erreurs : échec du test sur une réponse vide, sans rejouer l'appel (voir decoder). Dépendances : ipc, decoder.
        """
        return self.decoder(lambda: self.ipc("ouvrir", nom, valeur), essais=1)

    def jusqua(self, condition, message: str = "") -> dict:
        """Attend qu'une condition sur l'état soit vraie.

        Entrées : condition, fonction de l'état ; message, ajouté à l'échec. Sortie : l'état qui la satisfait.
        Erreurs : échec du test après DELAI, avec le dernier état et le journal. Dépendances : etat.
        """
        fin = time.monotonic() + DELAI
        while True:
            e = self.etat()
            if condition(e):
                return e
            if time.monotonic() > fin:
                self.fail(f"{message} : {e}\n{self.journal()}")
            time.sleep(0.02)

    def panneaux_prets(self):
        """Attend la construction asynchrone des trois panneaux. Sortie : l'état. Dépendances : jusqua."""
        return self.jusqua(lambda e: set(e["panneaux"]) == {"a", "b", "c", "e"}, "panneaux non construits")

    def forme_atteinte(self, forme: dict, nom: str) -> dict:
        """Attend que le cadre ait pris une forme et que le panneau nommé soit plein.

        Entrées : forme ; nom, panneau affiché. Sortie : l'état. Erreurs : échec après DELAI. Dépendances : jusqua.
        """
        return self.jusqua(lambda e: e["cadre"] == forme and e["panneaux"][nom]["contenu"] == 1, f"forme {forme}")

    def ferme_au_repos(self) -> dict:
        """Attend que le cadre soit entièrement refermé. Sortie : l'état. Dépendances : jusqua."""
        return self.jusqua(lambda e: not e["deploye"], "cadre encore déployé")

    def sans_erreur(self):
        """Vérifie que rien d'anormal n'a atteint le journal. Dépendances : journal."""
        for erreur in ("TypeError", "ReferenceError", "Unable to assign", "Cannot read", "is not a function",
                       "Binding loop"):
            self.assertNotIn(erreur, self.journal())


class HoteTest(HoteBase, unittest.TestCase):
    """Mouvement normal : le cadre naît de l'icône, passe d'une forme à l'autre au ressort, et le verre n'est jamais estompé."""

    def test_overlay_non_heberge_inchange(self):
        # Un Overlay ordinaire crée toujours sa fenêtre à l'ouverture, la détruit à la fermeture et échappe au cadre.
        self.panneaux_prets()
        self.ouvrir("ordinaire")
        self.jusqua(lambda e: e["ordinaire"]["fenetre"], "fenêtre du contextuel ordinaire absente")
        e = self.etat()
        self.assertEqual((e["registre"], e["courant"], e["deploye"]), (None, None, False))
        self.ouvrir("ordinaire", False)
        self.jusqua(lambda e: not e["ordinaire"]["fenetre"], "fenêtre du contextuel ordinaire restée")
        self.sans_erreur()

    def test_overlay_heberge_sans_fenetre(self):
        # Hébergé : aucun objet dans le chargeur ; ouvert, ferme() et l'exclusion fonctionnent.
        self.panneaux_prets()
        e = self.ouvrir("a")
        self.assertEqual((e["registre"], e["a"]["ouvert"], e["a"]["fenetre"]), ("a", True, False))
        time.sleep(0.2)
        self.assertFalse(self.etat()["a"]["fenetre"])
        e = self.ouvrir("b")
        self.assertEqual((e["registre"], e["a"]["ouvert"], e["b"]["ouvert"]), ("b", False, True))
        self.attendre("essai : ferme a")
        e = self.ouvrir("b", False)
        self.assertEqual((e["registre"], e["b"]["ouvert"]), (None, False))
        self.attendre("essai : ferme b")
        self.sans_erreur()

    def test_repos(self):
        # Au repos, rien ne dépasse : ni déploiement, ni cadre dessiné, ni contenu visible.
        e = self.panneaux_prets()
        self.assertEqual((e["courant"], e["affiche"], e["deploye"], e["cadreVisible"]), (None, None, False, False))
        self.assertTrue(all(not p["visible"] for p in e["panneaux"].values()))
        # Le haut du cadre est fixe, à l'écart habituel sous la barre.
        self.assertEqual(e["cadreY"], 32)

    def test_ouverture_et_fermeture(self):
        self.panneaux_prets()
        # Le cadre naît de l'icône, sans animation ; le contenu reste à sa place sur l'écran pendant toute l'ouverture.
        e = self.ouvrir("a")
        self.assertEqual(e["cadre"], self.FERME_A)
        self.assertTrue(e["deploye"])
        self.assertEqual(e["sens"], "in")
        # Le verre n'est jamais estompé en mouvement normal : le cadre reste à pleine opacité, ouvert comme refermé.
        self.assertEqual(e["cadreOpacite"], 1)
        depart = e["panneaux"]["a"]["xEcran"]
        e = self.forme_atteinte(self.OUVERT_A, "a")
        self.assertEqual(e["panneaux"]["a"]["xEcran"], depart)
        self.assertEqual(e["panneaux"]["a"]["xEcran"], 604)
        self.assertEqual(e["panneaux"]["a"]["disque"], 1)
        # À la fermeture, le déploiement dure jusqu'à la fin du retour dans l'icône, puis le cadre disparaît.
        e = self.ouvrir("a", False)
        self.assertEqual((e["courant"], e["affiche"], e["deploye"], e["sens"]), (None, None, True, "out"))
        self.assertEqual(e["cadreOpacite"], 1)
        e = self.ferme_au_repos()
        self.assertEqual((e["cadre"], e["cadreVisible"]), (self.FERME_A, False))
        self.sans_erreur()

    def test_reinitialisation_une_fois_fermee(self):
        # Jamais pendant que le contenu est encore visible : seulement quand il a fini de s'effacer.
        self.panneaux_prets()
        self.ouvrir("a")
        self.forme_atteinte(self.OUVERT_A, "a")
        e = self.ouvrir("a", False)
        self.assertEqual(e["panneaux"]["a"]["remises"], 0)
        # Le cadre refermé, plus rien ne se voit : la traîne du fondu n'a pas à être attendue, et une seule remise suffit.
        e = self.ferme_au_repos()
        self.assertEqual(e["panneaux"]["a"]["remises"], 1)
        e = self.jusqua(lambda e: not e["panneaux"]["a"]["visible"], "contenu encore visible")
        self.assertEqual(e["panneaux"]["a"]["remises"], 1)
        self.assertEqual((e["panneaux"]["b"]["remises"], e["panneaux"]["c"]["remises"]), (0, 0))

    def test_passage(self):
        # Le cadre glisse sans se refermer ; le nouveau contenu attend 65 % du trajet ; l'ancien disque reste plein
        # jusqu'à être recouvert ; le nouveau est au-dessus de l'ancien.
        self.panneaux_prets()
        self.ouvrir("a")
        depuis = self.forme_atteinte(self.OUVERT_A, "a")["cadre"]
        self.ipc("marquer")
        e = self.ouvrir("b")
        self.assertEqual((e["affiche"], e["passage"], e["sens"]), ("b", True, "in"))
        self.assertEqual(e["panneaux"]["b"]["contenu"], 0)
        self.assertEqual(e["panneaux"]["a"]["remises"], 0)
        self.assertGreater(e["panneaux"]["b"]["z"], e["panneaux"]["a"]["z"])
        # Pendant tout le passage, l'ancien disque ne bouge pas tant que le nouveau n'est pas plein.
        fin = time.monotonic() + DELAI
        while (e := self.etat())["panneaux"]["b"]["contenu"] < 1 and time.monotonic() < fin:
            if e["panneaux"]["b"]["contenu"] < 0.99:
                self.assertEqual(e["panneaux"]["a"]["disque"], 1, e)
                self.assertTrue(e["panneaux"]["a"]["visible"], e)
            time.sleep(0.005)
        e = self.jusqua(lambda e: e["cadre"] == self.OUVERT_B and e["panneaux"]["a"]["disque"] == 0, "passage inachevé")
        # Le cadre ne s'est jamais refermé, et le nouveau contenu n'a commencé qu'après 65 % du trajet.
        self.assertGreater(e["hauteurMin"], 100)
        ecart = lambda f, g: max(abs(f[k] - g[k]) for k in f)
        # Le seuil vient de motion.json (part restante 1 - passage_content_at), avec une marge d'échantillonnage.
        reste = 1 - json.loads((self.dir / "motion.json").read_text())["popover"]["passage_content_at"]
        self.assertLessEqual(ecart(e["premierFondu"]["b"], self.OUVERT_B) / ecart(depuis, self.OUVERT_B), reste + 0.1)
        self.assertGreater(ecart(e["premierFondu"]["b"], self.OUVERT_B), 0)
        # L'ancien contenu, éteint, n'est remis à neuf qu'une fois, et seulement maintenant.
        e = self.jusqua(lambda e: not e["panneaux"]["a"]["visible"], "ancien contenu encore visible")
        self.assertEqual(e["panneaux"]["a"]["remises"], 1)
        self.sans_erreur()

    def test_passage_vers_un_contenu_sans_disque(self):
        # Le nouveau contenu n'a pas de bascule ronde (popover du son) : rien ne recouvrira l'ancien disque, qui
        # s'efface donc avec son contenu, aussitôt, au lieu d'attendre que le nouveau soit plein.
        self.panneaux_prets()
        self.ouvrir("a")
        self.forme_atteinte(self.OUVERT_A, "a")
        self.ipc("sansDisque", "b")
        self.ouvrir("b")
        fin, eteint = time.monotonic() + DELAI, False
        while (e := self.etat())["panneaux"]["b"]["contenu"] < 1 and time.monotonic() < fin:
            a = e["panneaux"]["a"]
            self.assertEqual(a["disque"], a["contenu"], e)
            eteint = eteint or a["disque"] == 0
            time.sleep(0.005)
        self.assertTrue(eteint, "ancien disque encore visible quand le nouveau contenu est plein")
        self.sans_erreur()

    def test_passage_interrompu(self):
        # Une troisième icône repart de la forme courante, sans file d'attente, et l'ancien disque tient jusqu'au bout.
        self.panneaux_prets()
        self.ouvrir("a")
        self.forme_atteinte(self.OUVERT_A, "a")
        self.ouvrir("b")
        self.jusqua(lambda e: e["passage"] and e["cadre"] != self.OUVERT_A, "passage non entamé")
        e = self.ouvrir("c")
        self.assertEqual((e["affiche"], e["registre"], e["b"]["ouvert"]), ("c", "c", False))
        self.assertNotEqual(e["cadre"], self.OUVERT_C)
        self.assertEqual(e["panneaux"]["a"]["disque"], 1)
        e = self.forme_atteinte(self.OUVERT_C, "c")
        e = self.jusqua(lambda e: not e["panneaux"]["a"]["visible"] and not e["panneaux"]["b"]["visible"], "anciens visibles")
        self.assertEqual((e["panneaux"]["a"]["remises"], e["panneaux"]["c"]["remises"]), (1, 0))
        self.sans_erreur()

    def test_fermeture_pendant_un_passage(self):
        # Fermé en plein passage : rien ne reste retenu et une ouverture suivante part de l'icône, sans passage.
        self.panneaux_prets()
        self.ouvrir("a")
        self.forme_atteinte(self.OUVERT_A, "a")
        self.ouvrir("b")
        e = self.ouvrir("b", False)
        self.assertEqual((e["passage"], e["affiche"]), (False, None))
        e = self.ferme_au_repos()
        self.jusqua(lambda e: all(not p["visible"] for p in e["panneaux"].values()), "contenu resté visible")
        e = self.ouvrir("c")
        self.assertEqual((e["passage"], e["panneaux"]["a"]["disque"], e["panneaux"]["b"]["disque"]), (False, 0, 0))
        self.forme_atteinte(self.OUVERT_C, "c")

    def test_cadre_attend_le_contenu(self):
        # Un contenu pas encore prêt ne fixe pas la forme : au passage, le cadre garde l'ancienne, le disque reste plein.
        self.panneaux_prets()
        self.ipc("pretAMontrer", "b", "false")
        self.ouvrir("a")
        self.forme_atteinte(self.OUVERT_A, "a")
        e = self.ouvrir("b")
        self.assertEqual((e["courant"], e["affiche"]), ("b", "a"))
        fin = time.monotonic() + 0.15
        while time.monotonic() < fin:
            e = self.etat()
            self.assertEqual(e["affiche"], "a")
            self.assertEqual(e["panneaux"]["a"]["disque"], 1, e)
            self.assertEqual(e["panneaux"]["b"]["contenu"], 0, e)
            time.sleep(0.01)
        self.ipc("pretAMontrer", "b", "true")
        self.jusqua(lambda e: e["affiche"] == "b" and e["panneaux"]["b"]["contenu"] == 1, "contenu prêt jamais montré")
        self.sans_erreur()

    def test_ouverture_attend_le_contenu(self):
        # Depuis l'état fermé, le cadre ne se déploie pas avant que le contenu soit prêt.
        self.panneaux_prets()
        self.ipc("pretAMontrer", "a", "false")
        e = self.ouvrir("a")
        self.assertEqual((e["courant"], e["affiche"], e["cadreVisible"]), ("a", None, False))
        self.ipc("pretAMontrer", "a", "true")
        self.forme_atteinte(self.OUVERT_A, "a")
        self.sans_erreur()

    def test_passage_sans_boucle_de_liaison(self):
        # La fin d'un passage lève l'attente du contenu sans que la distance restante se réévalue pendant sa notification.
        self.panneaux_prets()
        self.ouvrir("a")
        self.forme_atteinte(self.OUVERT_A, "a")
        self.ouvrir("b")
        self.jusqua(lambda e: not e["passage"], "passage resté en cours")
        self.sans_erreur()

    def test_passage_aller_retour(self):
        # A, B, puis A de nouveau en plein passage : le disque de A ne quitte pas le plein tant que son contenu ne l'est pas.
        self.panneaux_prets()
        self.ouvrir("a")
        self.forme_atteinte(self.OUVERT_A, "a")
        self.ouvrir("b")
        self.jusqua(lambda e: e["passage"] and e["cadre"] != self.OUVERT_A, "passage non entamé")
        e = self.ouvrir("a")
        self.assertEqual((e["affiche"], e["panneaux"]["a"]["disque"]), ("a", 1))
        fin = time.monotonic() + DELAI
        while (e := self.etat())["panneaux"]["a"]["contenu"] < 1 and time.monotonic() < fin:
            self.assertEqual(e["panneaux"]["a"]["disque"], 1, e)
            time.sleep(0.005)
        e = self.forme_atteinte(self.OUVERT_A, "a")
        # Le contenu plein, plus rien n'est retenu : le disque suit de nouveau le fondu à la fermeture.
        self.assertEqual(e["panneaux"]["a"]["disque"], 1)
        self.ouvrir("a", False)
        self.jusqua(lambda e: e["panneaux"]["a"]["disque"] == 0, "disque resté plein après la fermeture")
        self.sans_erreur()

    def test_fermeture_du_passage_sans_saut(self):
        # Fermé en plein passage : le disque retenu s'efface sans saut, sans remontée, et finit éteint.
        self.panneaux_prets()
        self.ouvrir("a")
        self.forme_atteinte(self.OUVERT_A, "a")
        self.ouvrir("b")
        self.jusqua(lambda e: e["passage"] and e["cadre"] != self.OUVERT_A, "passage non entamé")
        e = self.ouvrir("b", False)
        self.assertEqual(e["panneaux"]["a"]["disque"], 1)
        precedent = 1
        fin = time.monotonic() + DELAI
        while (d := self.etat()["panneaux"]["a"]["disque"]) > 0 and time.monotonic() < fin:
            self.assertLessEqual(d, precedent)
            precedent = d
            time.sleep(0.005)
        self.assertEqual(d, 0)

    def passage_ferme_a_mi_course(self):
        """Ouvre a puis b, ferme b en plein passage et attend que le disque de a soit entre 0 et 1.

        Sortie : le relevé pris à cet instant, où a est retenu. Erreurs : AssertionError si le passage n'est pas
        entamé, si le disque de a n'est jamais entre 0 et 1 ou si a n'est pas retenu.
        Dépendances : panneaux_prets, ouvrir, forme_atteinte, jusqua."""
        self.panneaux_prets()
        self.ouvrir("a")
        self.forme_atteinte(self.OUVERT_A, "a")
        self.ouvrir("b")
        self.jusqua(lambda e: e["passage"] and e["cadre"] != self.OUVERT_A, "passage non entamé")
        self.ouvrir("b", False)
        e = self.jusqua(lambda e: 0 < e["panneaux"]["a"]["disque"] < 1, "disque de a jamais à mi-course")
        self.assertTrue(e["panneaux"]["a"]["retenu"], e)
        return e

    def test_reouverture_pendant_la_fermeture_d_un_passage(self):
        # Rouvert en plein repli d'un passage : le disque de l'ancien contenu reste plein jusqu'à être recouvert.
        e = self.passage_ferme_a_mi_course()
        self.assertTrue(0 < e["panneaux"]["a"]["disque"] < 1, e)
        e = self.ouvrir("b")
        self.assertTrue(e["panneaux"]["a"]["retenu"], e)
        self.assertGreater(e["panneaux"]["a"]["disque"], 0)
        precedent = e["panneaux"]["a"]["disque"]
        fin = time.monotonic() + DELAI
        while (e := self.etat())["panneaux"]["b"]["contenu"] < 1 and time.monotonic() < fin:
            self.assertGreaterEqual(e["panneaux"]["a"]["disque"], precedent - 0.05, e)
            precedent = e["panneaux"]["a"]["disque"]
            time.sleep(0.005)
        self.assertGreaterEqual(e["panneaux"]["b"]["contenu"], 1, e)
        e = self.forme_atteinte(self.OUVERT_B, "b")
        self.assertFalse(e["panneaux"]["a"]["retenu"], e)
        self.sans_erreur()

    def test_reouverture_de_a_pendant_la_fermeture_d_un_passage(self):
        # a puis b, fermé en plein passage, puis a rouvert : a recouvre son propre disque, qui ne se vide pas en route.
        self.passage_ferme_a_mi_course()
        e = self.ouvrir("a")
        self.assertTrue(e["panneaux"]["a"]["retenu"], e)
        self.assertGreater(e["panneaux"]["a"]["disque"], 0, e)
        precedent = e["panneaux"]["a"]["disque"]
        fin = time.monotonic() + DELAI
        while (e := self.etat())["panneaux"]["a"]["contenu"] < 1 and time.monotonic() < fin:
            self.assertGreaterEqual(e["panneaux"]["a"]["disque"], precedent - 0.05, e)
            precedent = e["panneaux"]["a"]["disque"]
            time.sleep(0.005)
        self.assertGreaterEqual(e["panneaux"]["a"]["contenu"], 1, e)
        e = self.forme_atteinte(self.OUVERT_A, "a")
        self.assertFalse(e["panneaux"]["a"]["retenu"], e)
        self.assertEqual(e["panneaux"]["a"]["disque"], 1, e)
        self.sans_erreur()

    def test_reouverture_pendant_la_fermeture_vers_un_contenu_sans_disque(self):
        # Rouvert vers un contenu sans bascule ronde : il ne recouvrira jamais l'ancien disque, rien n'est retenu.
        self.ipc("sansDisque", "c")
        self.passage_ferme_a_mi_course()
        e = self.ouvrir("c")
        self.assertFalse(e["panneaux"]["a"]["retenu"], e)
        self.sans_erreur()

    def test_infobulle_du_contenu_ferme(self):
        # Pointeur immobile sur une infobulle ouverte, Échap : le contenu n'est plus détruit, mais la bulle ne lui survit pas.
        self.panneaux_prets()
        self.ouvrir("a")
        self.forme_atteinte(self.OUVERT_A, "a")
        self.ipc("survoler", True)
        self.jusqua(lambda e: e["panneaux"]["a"]["bulle"], "infobulle non ouverte")
        self.ipc("echap")
        self.jusqua(lambda e: not e["a"]["ouvert"], "Échap sans effet")
        self.ferme_au_repos()
        self.assertFalse(self.etat()["panneaux"]["a"]["bulle"])
        # Rien ne la rouvre tant que le pointeur n'est pas reparti, et le contenu rouvert sans pointeur reste sobre.
        time.sleep(1.2)
        self.assertFalse(self.etat()["panneaux"]["a"]["bulle"])
        self.ipc("survoler", False)
        self.ouvrir("a")
        self.forme_atteinte(self.OUVERT_A, "a")
        self.ipc("survoler", True)
        self.jusqua(lambda e: e["panneaux"]["a"]["bulle"], "infobulle morte après une réouverture")
        self.sans_erreur()

    def test_passage_sans_trajet(self):
        # Sans trajet réel, le contenu apparaît aussitôt, et l'ancien disque tient quand même jusqu'à être recouvert.
        self.panneaux_prets()
        self.ouvrir("a")
        self.forme_atteinte(self.OUVERT_A, "a")
        e = self.ouvrir("e")
        self.assertEqual((e["affiche"], e["passage"], e["panneaux"]["a"]["disque"]), ("e", False, 1))
        self.forme_atteinte(self.OUVERT_A, "e")
        self.jusqua(lambda e: e["panneaux"]["a"]["disque"] == 0, "ancien disque resté plein")

    def test_reouverture_pendant_la_fermeture(self):
        # Rouvert en plein retour : le cadre repart de sa forme courante, et le contenu retrouve le sien, sans remise à neuf.
        self.panneaux_prets()
        self.ouvrir("a")
        self.forme_atteinte(self.OUVERT_A, "a")
        self.ouvrir("a", False)
        time.sleep(0.03)
        e = self.ouvrir("a")
        self.assertGreater(e["cadre"]["hauteur"], 0)
        self.assertFalse(any(p["retenu"] for p in e["panneaux"].values()), e)
        e = self.forme_atteinte(self.OUVERT_A, "a")
        self.assertEqual(e["panneaux"]["a"]["remises"], 0)

    def test_repli_normal_fini_malgre_le_reglage(self):
        # Une sortie commencée en mouvement normal finit en mouvement normal, même si la préférence devient réduite :
        # le cadre ne remonte pas à sa forme ouverte et le verre n'est jamais estompé.
        self.panneaux_prets()
        self.ouvrir("a")
        self.forme_atteinte(self.OUVERT_A, "a")
        self.ouvrir("a", False)
        e = self.jusqua(lambda e: 0 < e["cadre"]["hauteur"] < self.OUVERT_A["hauteur"], "repli non entamé")
        plafond = e["cadre"]["hauteur"]
        self.ipc("reduit", True)
        fin = time.monotonic() + DELAI
        while (e := self.etat())["deploye"] and time.monotonic() < fin:
            self.assertLessEqual(e["cadre"]["hauteur"], plafond, e)
            if e["cadreVisible"]:
                self.assertEqual(e["cadreOpacite"], 1, e)
            time.sleep(0.005)
        self.assertFalse(e["deploye"], e)
        self.assertEqual(e["cadre"], self.FERME_A)
        self.sans_erreur()

    def test_reglage_change_popover_ouvert(self):
        # La préférence change pendant que le popover est ouvert : le cadre reste plein et opaque dans les deux sens.
        self.panneaux_prets()
        self.ouvrir("a")
        self.forme_atteinte(self.OUVERT_A, "a")
        for valeur in (True, False):
            e = self.decoder(lambda: self.ipc("reduit", valeur), essais=1)
            self.assertEqual((e["cadre"], e["cadreOpacite"]), (self.OUVERT_A, 1), e)
        self.sans_erreur()

    def test_clic_pendant_la_construction(self):
        # Ouvert avant que le contenu soit construit : le clic n'est pas perdu, le popover s'ouvre quand il est prêt.
        self.panneaux_prets()
        self.ipc("detruireHote")
        self.jusqua(lambda e: not e["panneaux"], "panneaux non détruits")
        self.ouvrir("a")
        self.ipc("construire")
        self.forme_atteinte(self.OUVERT_A, "a")
        self.assertEqual(self.etat()["affiche"], "a")
        self.sans_erreur()

    def test_hote_detruit_popover_ouvert(self):
        # La fenêtre hôte disparaît seule (écran débranché) : l'Overlay se ferme et le registre ne le retient pas.
        self.panneaux_prets()
        self.ouvrir("a")
        self.forme_atteinte(self.OUVERT_A, "a")
        self.ipc("detruireHote")
        e = self.etat()
        self.assertEqual((e["registre"], e["a"]["ouvert"]), (None, False))
        self.attendre("essai : ferme a")
        self.sans_erreur()

    def test_barre_detruite_popover_ouvert(self):
        # La barre entière disparaît d'un bloc : ni registre périmé, ni erreur au journal, ferme() émis.
        self.ipc("construireBarre")
        self.jusqua(lambda e: "d" in e["panneaux"], "panneau de la barre factice non construit")
        self.ipc("ouvrirBarre")
        self.jusqua(lambda e: e["registre"] == "d", "popover de la barre factice non retenu")
        self.ipc("detruireBarre")
        self.assertIsNone(self.etat()["registre"])
        self.attendre("essai : ferme d")
        self.sans_erreur()

    def test_ancre_invisible_ferme(self):
        self.panneaux_prets()
        self.ouvrir("a")
        self.forme_atteinte(self.OUVERT_A, "a")
        self.ipc("cacherAncre")
        e = self.etat()
        self.assertEqual((e["a"]["ouvert"], e["registre"]), (False, None))
        self.attendre("essai : ferme a")
        # Le cadre se referme à une place valide, sur l'ancre retenue.
        e = self.ferme_au_repos()
        self.assertEqual(e["cadre"], self.FERME_A)

    def test_survol_revient_a_faux(self):
        # Pointeur sur le cadre : le survol est reporté ; à la fermeture, il revient à faux malgré le pointeur immobile.
        self.panneaux_prets()
        self.ouvrir("a")
        self.forme_atteinte(self.OUVERT_A, "a")
        self.ipc("survoler", True)
        self.jusqua(lambda e: e["a"]["survol"], "survol non reporté")
        e = self.ouvrir("a", False)
        self.assertFalse(e["a"]["survol"])
        self.ferme_au_repos()
        self.assertFalse(self.etat()["a"]["survol"])

    def test_survol_suit_le_passage(self):
        # Le pointeur reste sur le cadre pendant un passage : le nouveau popover compte comme survolé d'emblée.
        self.panneaux_prets()
        self.ouvrir("a")
        self.forme_atteinte(self.OUVERT_A, "a")
        self.ipc("survoler", True)
        self.jusqua(lambda e: e["a"]["survol"], "survol non reporté")
        e = self.ouvrir("b")
        self.assertEqual((e["a"]["survol"], e["b"]["survol"]), (False, True))

    def test_contenu_ferme_ne_recoit_aucun_clic(self):
        # Un contenu encore visible mais fermé (ancien pendant un passage) n'attrape rien ; le contenu ouvert, si.
        self.panneaux_prets()
        self.ouvrir("a")
        self.forme_atteinte(self.OUVERT_A, "a")
        self.ipc("cliquer", "a")
        self.assertEqual(self.jusqua(lambda e: e["panneaux"]["a"]["clics"] == 1, "clic perdu")["panneaux"]["a"]["clics"], 1)
        e = self.ouvrir("c")
        self.assertTrue(e["panneaux"]["a"]["visible"])
        self.ipc("cliquer", "a")
        time.sleep(0.05)
        self.assertEqual(self.etat()["panneaux"]["a"]["clics"], 1)
        # À la fermeture, de même.
        e = self.forme_atteinte(self.OUVERT_C, "c")
        self.ipc("cliquer", "c")
        self.jusqua(lambda e: e["panneaux"]["c"]["clics"] == 1, "clic perdu")
        self.ouvrir("c", False)
        self.ipc("cliquer", "c")
        time.sleep(0.05)
        self.assertEqual(self.etat()["panneaux"]["c"]["clics"], 1)

    def test_echap_ferme(self):
        self.panneaux_prets()
        self.ouvrir("a")
        self.forme_atteinte(self.OUVERT_A, "a")
        self.ipc("echap")
        e = self.jusqua(lambda e: not e["a"]["ouvert"], "Échap sans effet")
        self.assertIsNone(e["registre"])
        self.attendre("essai : ferme a")

    def test_focus_suit_le_popover_ouvert(self):
        self.panneaux_prets()
        self.ouvrir("a")
        e = self.forme_atteinte(self.OUVERT_A, "a")
        self.assertEqual((e["panneaux"]["a"]["focus"], e["panneaux"]["b"]["focus"]), (True, False))
        e = self.ouvrir("b")
        self.assertEqual((e["panneaux"]["a"]["focus"], e["panneaux"]["b"]["focus"]), (False, True))

    def curseur(self, nom: str = "a") -> dict:
        """Arrêt qui a le focus et élément qui porte le curseur du contenu nommé. Dépendances : ipc, decoder."""
        return self.decoder(lambda: self.ipc("curseur", nom))

    def curseur_jusqua(self, condition, message: str, nom: str = "a") -> dict:
        """Attend que le relevé de curseur vérifie une condition. Erreurs : échec du test au délai, avec le relevé."""
        fin = time.monotonic() + DELAI
        while time.monotonic() < fin:
            if condition(c := self.curseur(nom)):
                return c
            time.sleep(0.05)
        self.fail(f"{message} : {c}")

    def test_popover_ouvert_souris_sans_marque(self):
        # L2-32 : un popover ouvert à la souris donne le focus à son premier arrêt sans montrer de curseur ; la première
        # touche Tab montre le curseur sur ce premier arrêt, la suivante avance au second, Maj+Tab revient.
        self.panneaux_prets()
        self.ipc("avecArrets", "a")
        self.ouvrir("a")
        self.forme_atteinte(self.OUVERT_A, "a")
        c = self.curseur_jusqua(lambda c: c["focus"] == "arret1", "premier arrêt sans focus")
        self.assertEqual(c["porteur"], "", "aucune marque tant qu'aucune touche n'a servi")
        # Pause bornée : l'essai vérifie une absence (la marque ne paraît pas d'elle-même), il n'y a rien à attendre.
        time.sleep(0.3)
        self.assertEqual(self.curseur()["porteur"], "")
        self.ipc("tab")
        c = self.curseur_jusqua(lambda c: c["porteur"] == "arret1", "la touche Tab ne montre pas le curseur")
        self.assertEqual(c["focus"], "arret1", "la première touche Tab ne fait que montrer le curseur")
        self.ipc("tab")
        c = self.curseur_jusqua(lambda c: c["focus"] == "arret2", "Tab n'avance pas")
        self.curseur_jusqua(lambda c: c["porteur"] == "arret2", "le curseur ne suit pas le focus")
        self.sans_erreur()

    def test_premiere_touche_ne_fait_que_montrer(self):
        # L2-32, D321 amendée : ouvert à la souris, le premier arrêt est silencieux ; la première touche (ici Espace,
        # qui activerait le bouton) ne fait que montrer le curseur et est avalée, la seconde agit.
        for nom in ("espace", "entree", "droite", "bas", "majtab"):
            with self.subTest(nom):
                self.panneaux_prets()
                self.ipc("avecArrets", "a")
                self.ouvrir("a")
                self.forme_atteinte(self.OUVERT_A, "a")
                self.curseur_jusqua(lambda c: c["focus"] == "arret1" and c["porteur"] == "", "arrêt silencieux")
                avant = self.curseur()["actions"]
                self.ipc("touche", nom)
                c = self.curseur_jusqua(lambda c: c["porteur"] == "arret1", "la première touche ne montre pas le curseur")
                self.assertEqual((c["focus"], c["actions"]), ("arret1", avant), "la première touche ne doit rien faire")
                self.ipc("touche", "espace")
                self.curseur_jusqua(lambda c: c["actions"] == avant + 1, "la seconde touche n'agit pas")
                self.ouvrir("a", False)
                self.ferme_au_repos()
        self.sans_erreur()

    def test_focaliser_une_fois_par_ouverture(self):
        # L2-91 : focaliser est idempotent par ouverture. Un second appel, quand le focus est resté dans le contenu,
        # n'efface pas la marque qu'une touche a déjà révélée et ne rend pas l'arrêt silencieux : la touche suivante
        # agit au lieu d'être avalée. Rouvert, le contenu reprend un premier arrêt silencieux.
        self.panneaux_prets()
        self.ipc("avecArrets", "a")
        self.ouvrir("a")
        self.forme_atteinte(self.OUVERT_A, "a")
        self.curseur_jusqua(lambda c: c["focus"] == "arret1" and c["porteur"] == "", "arrêt silencieux")
        self.ipc("touche", "tab")
        self.curseur_jusqua(lambda c: c["porteur"] == "arret1", "Tab ne montre pas le curseur")
        self.ipc("refocaliser", "a")
        avant = self.curseur()["actions"]
        self.ipc("touche", "espace")
        c = self.curseur()
        self.assertEqual((c["porteur"], c["actions"]), ("arret1", avant + 1), "le second appel a rendu l'arrêt muet")
        self.ouvrir("a", False)
        self.ferme_au_repos()
        self.ouvrir("a")
        self.forme_atteinte(self.OUVERT_A, "a")
        self.curseur_jusqua(lambda c: c["focus"] == "arret1" and c["porteur"] == "",
                            "arrêt silencieux à la réouverture")
        self.sans_erreur()


class HoteReduitTest(HoteBase, unittest.TestCase):
    """Mouvement réduit : le cadre paraît à sa forme finale et s'efface en fondu court ; le verre n'est estompé que là."""

    def preparer(self):
        (self.dir / "mouvement.json").write_text('{"reduit": true}')

    def fondu_court(self, e: dict) -> bool:
        """Vrai si le cadre est entre le transparent et le plein, donc en plein fondu. Entrée : état. Sortie : bool."""
        return 0 < e["cadreOpacite"] < 1

    def test_ouverture_posee_et_fondue(self):
        # Le cadre est à sa forme finale dès la première image, transparent, puis plein en environ 100 ms ; sa forme
        # ne bouge pas pendant le fondu, et le contenu ne change pas de place.
        self.panneaux_prets()
        e = self.ouvrir("a")
        self.assertEqual(e["cadre"], self.OUVERT_A)
        self.assertLess(e["cadreOpacite"], 1)
        depart = time.monotonic()
        formes, opacites = [], []
        while (e := self.etat())["cadreOpacite"] < 1 and time.monotonic() - depart < DELAI:
            formes.append(e["cadre"])
            opacites.append(e["cadreOpacite"])
            time.sleep(0.005)
        duree = time.monotonic() - depart
        self.assertEqual(e["cadre"], self.OUVERT_A)
        self.assertTrue(all(f == self.OUVERT_A for f in formes), formes)
        self.assertLess(duree, 0.4, f"fondu trop long : {duree:.3f} s")
        self.assertEqual(opacites, sorted(opacites), "l'opacité ne doit que monter")
        e = self.forme_atteinte(self.OUVERT_A, "a")
        self.assertEqual((e["cadreOpacite"], e["panneaux"]["a"]["xEcran"]), (1, 604))
        self.sans_erreur()

    def test_fermeture_reduite_finie_malgre_le_reglage(self):
        # Une sortie commencée en mouvement réduit finit en fondu, même si la préférence redevient normale : le cadre
        # garde sa forme ouverte tant qu'il s'estompe, et son opacité ne remonte jamais.
        self.panneaux_prets()
        self.ouvrir("a")
        self.forme_atteinte(self.OUVERT_A, "a")
        self.ouvrir("a", False)
        e = self.decoder(lambda: self.ipc("reduit", False), essais=1)
        self.assertLess(e["cadreOpacite"], 1, e)
        self.assertEqual(e["cadre"], self.OUVERT_A)
        derniere = e["cadreOpacite"]
        fin = time.monotonic() + DELAI
        while (e := self.etat())["deploye"] and time.monotonic() < fin:
            if e["cadre"] == self.OUVERT_A:
                self.assertLess(e["cadreOpacite"], 1, e)
            self.assertLessEqual(e["cadreOpacite"], derniere, e)
            derniere = e["cadreOpacite"]
            time.sleep(0.005)
        self.assertFalse(e["deploye"], e)
        self.assertEqual((e["cadre"], e["cadreVisible"]), (self.FERME_A, False))
        self.sans_erreur()

    def test_fermeture_fondue_sur_place(self):
        # À la fermeture, le cadre garde sa forme pendant son fondu, puis se replie sur l'icône, sans mouvement.
        self.panneaux_prets()
        self.ouvrir("a")
        self.forme_atteinte(self.OUVERT_A, "a")
        e = self.ouvrir("a", False)
        self.assertEqual((e["deploye"], e["cadre"]), (True, self.OUVERT_A))
        depart = time.monotonic()
        vus = 0
        while (e := self.etat())["deploye"] and time.monotonic() - depart < DELAI:
            self.assertEqual(e["cadre"], self.OUVERT_A, e)
            vus += self.fondu_court(e)
            time.sleep(0.005)
        self.assertFalse(e["deploye"], e)
        self.assertLess(time.monotonic() - depart, 0.5)
        self.assertGreater(vus, 0, "aucune image de fondu observée")
        self.assertEqual((e["cadre"], e["cadreVisible"]), (self.FERME_A, False))
        self.assertEqual(self.ferme_au_repos()["panneaux"]["a"]["remises"], 1)
        self.sans_erreur()

    def test_passage_pose_et_croise(self):
        # Le cadre se pose à la nouvelle forme ; les contenus se croisent en fondu court ; le disque de l'ancien reste
        # plein tant que le nouveau n'est pas plein (même règle qu'en mouvement normal).
        self.panneaux_prets()
        self.ouvrir("a")
        self.forme_atteinte(self.OUVERT_A, "a")
        e = self.ouvrir("b")
        self.assertEqual((e["cadre"], e["affiche"]), (self.OUVERT_B, "b"))
        depart = time.monotonic()
        while (e := self.etat())["panneaux"]["b"]["contenu"] < 1 and time.monotonic() - depart < DELAI:
            self.assertEqual(e["cadre"], self.OUVERT_B, e)
            self.assertEqual(e["cadreOpacite"], 1)
            if e["panneaux"]["b"]["contenu"] < 0.99:
                self.assertEqual(e["panneaux"]["a"]["disque"], 1, e)
            time.sleep(0.005)
        self.assertLess(time.monotonic() - depart, 0.5)
        e = self.jusqua(lambda e: not e["panneaux"]["a"]["visible"], "ancien contenu encore visible")
        self.assertEqual(e["panneaux"]["a"]["remises"], 1)
        self.sans_erreur()

    def test_interruption_en_plein_fondu(self):
        # Rouvrir pendant la fermeture reprend le cadre là où il est, sans saut de forme ni erreur.
        self.panneaux_prets()
        self.ouvrir("a")
        self.forme_atteinte(self.OUVERT_A, "a")
        self.ouvrir("a", False)
        e = self.ouvrir("a")
        self.assertEqual(e["cadre"], self.OUVERT_A)
        e = self.forme_atteinte(self.OUVERT_A, "a")
        self.assertEqual(e["cadreOpacite"], 1)
        self.sans_erreur()


class MouvementReduitStatiqueTest(unittest.TestCase):
    """Aucun ressort de déplacement ne porte une opacité : un fondu se déclare, et seul un fondu suit « reduced »."""

    COQUE = ROOT / "coque"
    RESSORT = re.compile(r"Ressort\s*\{(?P<corps>[^{}]*)\}", re.S)

    def ressorts(self):
        """Les ressorts de la coque, hors Theme et hors coques d'essai.

        Entrées : aucune. Sortie : liste de (fichier, texte du fichier, identifiant, corps du ressort).
        Erreurs : OSError si un fichier est illisible. Dépendances : COQUE, RESSORT.
        """
        trouves = []
        for chemin in sorted(self.COQUE.rglob("*.qml")):
            if "essai" in chemin.parts or "Theme" in chemin.parts:
                continue
            texte = chemin.read_text(encoding="utf-8")
            code = re.sub(r"//.*", "", texte)
            for m in self.RESSORT.finditer(code):
                ident = re.search(r"\bid:\s*(\w+)", m["corps"])
                if ident:
                    trouves.append((chemin.relative_to(self.COQUE), code, ident[1], m["corps"]))
        return trouves

    def porte_une_opacite(self, code: str, ident: str) -> bool:
        """Vrai si la valeur du ressort alimente une opacité du même fichier.

        Règle : une ligne qui mentionne « opac » (opacity, opacite…) et contient `<ident>.value`, ou bien une propriété
        du fichier définie par `<ident>.value` (un seul rang d'indirection) dont le nom figure sur une telle ligne.
        Limites : une opacité alimentée à travers deux propriétés intermédiaires ou une fonction, ou par un ressort
        d'un autre fichier, n'est pas vue ; un ressort dont la valeur sert d'abord à une taille et ensuite seulement à une
        opacité l'est (il doit alors déclarer « fondu », ou séparer les deux usages). Un faux positif se corrige en
        séparant l'usage, jamais en assouplissant la règle.
        Entrées : code, le fichier sans commentaires ; ident, l'identifiant du ressort. Sortie : booléen.
        Erreurs : aucune. Dépendances : aucune.
        """
        lignes = code.splitlines()
        direct = [l for l in lignes if re.search(rf"\b{ident}\.value\b", l) and re.search(r"opac", l, re.I)]
        relais = [m[1] for l in lignes if re.search(rf"\b{ident}\.value\b", l)
                  for m in [re.search(r"property\s+\w+\s+(\w+)\s*:", l)] if m]
        indirect = [l for r in relais for l in lignes if re.search(r"opac", l, re.I) and re.search(rf"\b{r}\b", l)
                    and not re.search(rf"property\s+\w+\s+{r}\b", l)]
        return bool(direct or indirect)

    def test_ressort_d_opacite_declare_fondu(self):
        # Un ressort d'opacité déclare « nature: "fondu" » ; sinon le mouvement réduit le poserait d'un coup et le fondu
        # exigé par la bible disparaîtrait. Contre-épreuve : on exige d'en trouver quelques-uns.
        opacites = [(f, i) for f, code, i, corps in self.ressorts() if self.porte_une_opacite(code, i)]
        self.assertGreaterEqual(len(opacites), 4, opacites)
        manquants = [(f, i) for f, code, i, corps in self.ressorts()
                     if self.porte_une_opacite(code, i) and 'nature: "fondu"' not in corps]
        self.assertEqual(manquants, [])

    def test_fondu_ne_porte_pas_de_deplacement(self):
        # Réciproque : un ressort « fondu » ne sert ni de hauteur, ni de position, ni de largeur (il suivrait « reduced »
        # au lieu de se poser).
        for f, code, i, corps in self.ressorts():
            if 'nature: "fondu"' not in corps:
                continue
            usages = [l for l in code.splitlines() if re.search(rf"\b{i}\.value\b", l)
                      and re.search(r"\b(?:x|y|width|height|implicitWidth|implicitHeight)\s*:", l)
                      and not re.search(r"opac", l, re.I)]
            self.assertEqual(usages, [], (f, i))

    def test_detection_a_des_dents(self):
        # La règle repère un ressort d'opacité sans déclaration (faux fichier), directement et par une propriété relais.
        directe = "Ressort { id: r; cible: 1 }\nItem { opacity: 1 - r.value }"
        relais = "Ressort { id: r; cible: 1 }\nreadonly property real alpha: r.value\nItem { opacity: alpha }"
        neutre = "Ressort { id: r; cible: 1 }\nItem { width: r.value }"
        self.assertTrue(self.porte_une_opacite(directe, "r"))
        self.assertTrue(self.porte_une_opacite(relais, "r"))
        self.assertFalse(self.porte_une_opacite(neutre, "r"))


@unittest.skipUnless(BUS_PRET, MOTIF_BUS)
class ZoneBarreTest(BusPrive, BarreIpc, unittest.TestCase):
    """Rangée des icônes tierces de la barre (L2-15), éprouvée sur un bus de session privé (jamais le bus réel)."""

    environnement = {"QT_QPA_PLATFORM": "offscreen"}

    def zone(self, fonction: str, *args) -> str:
        """Appelle une fonction de la cible « zone », qui n'existe qu'une fois la fenêtre offscreen construite.

        Entrées : fonction ; args, ses arguments (booléens en true/false). Sortie : texte retourné. Erreurs : échec du
        test au délai si la cible reste absente. Dépendances : qs.
        """
        texte = [str(a).lower() if isinstance(a, bool) else str(a) for a in args]
        fin = time.monotonic() + DELAI
        while True:
            r = subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "zone", fonction, *texte],
                               capture_output=True, text=True, timeout=DELAI)
            if r.returncode == 0:
                return r.stdout.strip()
            if time.monotonic() > fin:
                self.fail(f"cible zone absente : {r.stderr}\n{self.journal()}")
            time.sleep(0.1)

    def etat_zone(self) -> dict:
        """Relevé JSON de la rangée d'essai. Entrées : aucune. Sortie : dictionnaire. Erreurs : échec au délai."""
        return json.loads(self.zone("etatZone"))

    def attendre_zone(self, condition) -> dict:
        """Attend que le relevé de la rangée vérifie une condition.

        Entrée : condition — fonction du relevé vers un booléen. Sortie : le relevé qui la vérifie. Erreurs : échec du
        test au délai, avec le dernier relevé. Dépendances : etat_zone.
        """
        fin = time.monotonic() + DELAI
        while time.monotonic() < fin:
            etat = self.etat_zone()
            if condition(etat):
                return etat
            time.sleep(0.1)
        self.fail(f"rangée inattendue : {etat}\n{self.journal()}")

    def attendre_stable(self) -> dict:
        """Attend que la largeur de la rangée ne bouge plus (ressorts posés). Sortie : le relevé stable."""
        dernier = self.etat_zone()
        stable = 0
        fin = time.monotonic() + DELAI
        while time.monotonic() < fin:
            time.sleep(0.15)
            etat = self.etat_zone()
            stable = stable + 1 if etat["largeur"] == dernier["largeur"] else 0
            dernier = etat
            if stable >= 3:
                return etat
        self.fail(f"largeur instable : {dernier}")

    def test_barre_essai_sans_icone_reelle(self):
        # Une application publie son icône sur le bus, sans que la barre d'essai ne lise SystemTray : rien ne paraît.
        self.lancer_factice()
        time.sleep(1.5)
        etat = self.etat_zone()
        self.assertEqual((etat["enfants"], etat["visibles"], etat["vide"]), (0, 0, True))

    def test_rangee_avant_cloche(self):
        self.zone("injecterZone")
        self.lancer_factice()
        etat = self.attendre_stable_avec(1)
        self.assertLess(etat["xRangee"], etat["xFilet"])
        self.assertLess(etat["xFilet"], etat["xCloche"])
        self.assertGreater(etat["opaciteFilet"], 0.3)

    def attendre_stable_avec(self, n: int) -> dict:
        """Attend n icônes puis une largeur stable. Entrée : n. Sortie : le relevé stable. Dépendances : attendre_zone."""
        self.attendre_zone(lambda e: e["enfants"] == n and e["visibles"] == n)
        return self.attendre_stable()

    def test_rangee_vide_sans_espace(self):
        etat = self.etat_zone()
        self.assertFalse(etat["visible"])
        self.assertEqual(etat["largeur"], 0)
        self.assertEqual(etat["opaciteFilet"], 0)
        self.assertEqual(etat["xCloche"], etat["xClocheSans"])

    def test_arrivee_animee(self):
        self.zone("injecterZone")
        self.lancer_factice()
        finale = self.attendre_stable_avec(1)["largeur"]
        self.assertGreater(finale, 0)
        trace = self.etat_zone()["trace"]
        self.assertTrue(any(0 < w < finale for w in trace), trace)
        self.assertEqual(max(trace), finale)

    def test_depart_anime_puis_vide(self):
        self.zone("injecterZone")
        f = self.lancer_factice("pixmap")
        pleine = self.attendre_stable_avec(1)["largeur"]
        avant = len(self.etat_zone()["trace"])
        os.killpg(f.pid, signal.SIGKILL)
        etat = self.attendre_zone(lambda e: e["enfants"] == 0)
        self.assertFalse(etat["visible"])
        self.assertEqual(etat["xCloche"], etat["xClocheSans"])
        trace = etat["trace"][avant:]
        self.assertTrue(any(0 < w < pleine for w in trace), trace)
        # L'image du délégué sortant s'efface au ressort : valeurs strictement entre 0 et le repos, jamais d'un coup.
        opacites = [o for o in etat["traceOpacite"][avant:] if o >= 0]
        self.assertTrue(any(0 < o < 1 for o in opacites), opacites)
        # Elle garde ses pixels déjà chargés : l'image est prête (status 1) jusqu'au bout, sa source inchangée.
        self.assertEqual(etat["imageFin"][0], 1, etat["imageFin"])

    def test_masque_suit_rangee(self):
        # Statique : la région de la barre reprend le cadre de la rangée, à largeur nulle quand elle est invisible.
        barre = (ROOT / "coque" / "Barre" / "Barre.qml").read_text(encoding="utf-8")
        self.assertRegex(barre, r"Region \{\s*x: rangee\.x \+ droite\.x \+ zone\.x\s*y: rangee\.y \+ droite\.y \+ zone\.y\s*"
                                r"width: zone\.visible \? zone\.largeurIcones : 0\s*height: zone\.height\s*\}")
        self.assertIn("readonly property alias rangeeZone: zone", barre)
        self.assertIn("property var sourceZone: null", barre)
        # Dynamique : vide, la rangée n'a ni largeur ni visibilité ; remplie, elle a un cadre non nul.
        self.assertEqual((self.etat_zone()["visible"], self.etat_zone()["largeur"]), (False, 0))
        self.zone("injecterZone")
        self.lancer_factice()
        etat = self.attendre_stable_avec(1)
        self.assertTrue(etat["visible"])
        self.assertGreater(etat["largeur"], 0)

    def test_arrivee_ne_recree_pas(self):
        self.zone("injecterZone")
        self.lancer_factice("nom=Alpha")
        premier = self.attendre_stable_avec(1)["ids"][0]
        self.lancer_factice("nom=Beta")
        etat = self.attendre_stable_avec(2)
        self.assertEqual(etat["ids"][0], premier)

    # --- Un popover par icône dans le cadre des popovers (tâche 6) ---

    def cadre(self) -> dict:
        """Relevé JSON du cadre des popovers de la coque d'essai. Sortie : dictionnaire. Dépendances : zone."""
        return json.loads(self.zone("etatCadre"))

    def attendre_cadre(self, condition, message: str = "") -> dict:
        """Attend que le relevé du cadre vérifie une condition.

        Entrées : condition, fonction du relevé ; message, ajouté à l'échec. Sortie : le relevé qui la vérifie.
        Erreurs : échec du test au délai, avec le dernier relevé et le journal. Dépendances : cadre.
        """
        fin = time.monotonic() + DELAI
        while True:
            e = self.cadre()
            if condition(e):
                return e
            if time.monotonic() > fin:
                self.fail(f"{message} : {e}\n{self.journal()}")
            time.sleep(0.03)

    def pose_sous(self, nom: str, ancre_x: float) -> dict:
        """Attend que le popover nommé soit le courant et que le cadre se soit posé sous l'ancre donnée.

        Entrées : nom (« son », « zone<i> ») ; ancre_x, abscisse de l'ancre dans la fenêtre. Sortie : le relevé posé.
        Erreurs : échec au délai. Dépendances : attendre_cadre. Le cadre est posé quand son bord gauche atteint la
        cible visée, la hauteur non nulle, sur deux relevés successifs identiques.
        """
        precedent = {}

        def pose(e):
            nonlocal precedent
            ok = (e["courant"] == nom and e["affiche"] == nom and abs(e["ancreX"] - ancre_x) < 0.5
                  and abs(e["gauche"] - e["visee"]) < 0.5 and e["hauteur"] > 0
                  and (e["gauche"], e["hauteur"]) == (precedent.get("gauche"), precedent.get("hauteur")))
            precedent = e
            return ok
        return self.attendre_cadre(pose, f"cadre non posé sous {nom}")

    def assert_glissement(self, trace: list, depuis: float, vers: float):
        """Vérifie que la trace du bord gauche passe par des valeurs strictement intermédiaires entre deux repos.

        Entrées : trace, bords gauches successifs ; depuis, vers, les deux repos. Erreurs : échec du test sinon.
        """
        bas, haut = sorted((depuis, vers))
        self.assertGreater(haut - bas, 1, (depuis, vers))
        self.assertTrue(any(bas + 0.5 < g < haut - 0.5 for g in trace), trace)
        self.assertAlmostEqual(trace[-1], vers, delta=0.5)

    def test_passage_entre_tiers(self):
        # Statique : la barre ajoute les popovers de la rangée à ceux de l'hôte, après les quatre fixes.
        barre = (ROOT / "coque" / "Barre" / "Barre.qml").read_text(encoding="utf-8")
        self.assertIn("popovers: [popoverReseau, popoverBluetooth, popoverAudio, popoverEnergie, popoverPartage].concat(zone.popovers)",
                      barre)
        self.zone("injecterZone")
        self.lancer_factice("nom=Alpha")
        self.attendre_stable_avec(1)
        self.lancer_factice("nom=Beta")
        self.attendre_stable_avec(2)
        icones = self.cadre()["icones"]
        self.zone("cliquerIcone", 0)
        a = self.pose_sous("zone0", icones[0]["x"])
        self.zone("marquerCadre")
        self.zone("cliquerIcone", 1)
        b = self.pose_sous("zone1", icones[1]["x"])
        self.assertTrue(b["deploye"])
        self.assert_glissement(b["trace"], a["gauche"], b["gauche"])
        # Le cadre ne s'est jamais refermé : le passage est une transformation, pas une fermeture suivie d'une ouverture.
        self.assertEqual([i["ouvert"] for i in b["icones"]], [False, True])
        self.assertEqual([i["popover"] for i in b["icones"]], [False, True])

    def test_passage_vers_son(self):
        self.zone("injecterZone")
        self.lancer_factice("nom=Alpha")
        self.attendre_stable_avec(1)
        x = self.cadre()["icones"][0]["x"]
        self.zone("cliquerIcone", 0)
        a = self.pose_sous("zone0", x)
        self.zone("marquerCadre")
        self.zone("ouvrirSon", True)
        s = self.pose_sous("son", a["xSon"])
        self.assert_glissement(s["trace"], a["gauche"], s["gauche"])
        self.assertEqual((s["icones"][0]["ouvert"], s["icones"][0]["popover"]), (False, False))
        # Et retour : du son au menu tiers, même transformation.
        self.zone("marquerCadre")
        self.zone("cliquerIcone", 0)
        r = self.pose_sous("zone0", x)
        self.assert_glissement(r["trace"], s["gauche"], r["gauche"])
        self.assertFalse(r["son"])

    def test_eclair_sans_fantome(self):
        # Un élément parti avant la première image de son arrivée : sa présence reste à 0, et son délégué, son
        # PopoverZone et son MenuZone doivent partir quand même.
        self.zone("eclair")
        self.attendre_zone(lambda e: e["enfants"] == 0 and e["vide"])
        self.attendre_cadre(lambda e: e["popovers"] == 0, "popover fantôme")
        self.assertNotIn("TypeError", self.journal())

    def test_depart_menu_ouvert(self):
        self.zone("injecterZone")
        f = self.lancer_factice("nom=Alpha")
        self.attendre_stable_avec(1)
        self.zone("cliquerIcone", 0)
        self.pose_sous("zone0", self.cadre()["icones"][0]["x"])
        os.killpg(f.pid, signal.SIGKILL)
        # Dès que l'icône est marquée partante, son popover est fermé ; puis le délégué part et la liste se vide.
        fin = time.monotonic() + DELAI
        partants = 0
        while (e := self.cadre())["icones"] or e["popovers"]:
            for i in e["icones"]:
                if i["partant"]:
                    partants += 1
                    self.assertEqual((i["ouvert"], i["popover"]), (False, False), e)
            self.assertLess(time.monotonic(), fin, f"délégué resté : {e}\n{self.journal()}")
            time.sleep(0.02)
        # L'assertion ci-dessus doit avoir porté sur au moins un relevé du délégué partant.
        self.assertGreater(partants, 0)
        self.assertIsNone(e["courant"])
        self.attendre_cadre(lambda e: not e["deploye"] and e["hauteur"] == 0, "cadre orphelin")
        journal = self.journal()
        for erreur in ("TypeError", "Cannot read property", "ReferenceError"):
            self.assertNotIn(erreur, journal)

    def son_immobile(self, changement, nombre: int):
        """Vérifie que le popover du son, ouvert, ne bouge pas pendant une arrivée ou un départ d'icône tierce.

        Rôle : ouvre le son, marque le cadre, déclenche le changement, puis relève le cadre jusqu'à 1,5 s après que la
        rangée compte le nombre d'icônes attendu, ce qui couvre le fondu d'arrivée ou de départ. Tout le temps, le son
        reste ouvert, courant, posé sous son ancre, sans reconstruction de son contenu, et le bord gauche du cadre ne
        bouge jamais : l'ancre du son est sœur de la rangée dans la RowLayout de droite, comme dans la vraie barre, et
        une abscisse transitoire pendant le recalcul des mises en page ferait trembler le cadre.
        Entrées : changement, fonction sans argument qui lance ou tue un factice ; nombre, icônes attendues ensuite.
        Sortie : aucune. Erreurs : échec du test au délai ou au premier mouvement. Dépendances : cadre, pose_sous, zone.
        """
        self.zone("ouvrirSon", True)
        avant = self.pose_sous("son", self.cadre()["xSon"])
        self.zone("marquerCadre")
        changement()
        fin = time.monotonic() + DELAI
        atteint = None
        releves = 0
        while atteint is None or time.monotonic() < atteint + 1.5:
            e = self.cadre()
            releves += 1
            self.assertEqual((e["son"], e["courant"], e["affiche"]), (True, "son", "son"), e)
            self.assertEqual((e["contenuSon"], e["remisesSon"]), (avant["contenuSon"], avant["remisesSon"]), e)
            self.assertAlmostEqual(e["gauche"], avant["gauche"], delta=0.5)
            self.assertAlmostEqual(e["xSon"], avant["xSon"], delta=0.5)
            if atteint is None and len(e["icones"]) == nombre and e["popovers"] == nombre:
                atteint = time.monotonic()
            self.assertLess(time.monotonic(), fin, f"changement inachevé : {e}")
            time.sleep(0.03)
        self.assertGreater(releves, 1)
        # Aucun mouvement parasite du cadre : le bord gauche n'a jamais bougé, et l'ancre retenue n'a jamais changé.
        # Une abscisse transitoire des mises en page, reprise dans la même image, ne déplace pas toujours le cadre,
        # mais rien ne le garantit : c'est l'ancre retenue qui ne doit jamais la suivre.
        e = self.cadre()
        self.assertEqual((e["trace"], e["traceAncre"]), ([], []))
        self.assertNotIn("TypeError", self.journal())

    def test_arrivee_popover_ouvert(self):
        self.zone("injecterZone")
        self.lancer_factice("nom=Alpha")
        self.attendre_stable_avec(1)
        self.son_immobile(lambda: self.lancer_factice("nom=Beta"), 2)

    def test_depart_popover_ouvert(self):
        self.zone("injecterZone")
        self.lancer_factice("nom=Alpha")
        beta = self.lancer_factice("nom=Beta")
        self.attendre_stable_avec(2)
        self.son_immobile(lambda: os.killpg(beta.pid, signal.SIGKILL), 1)

    def test_cadre_suit_icone_decalee(self):
        # Menu de A ouvert ; B arrive à sa droite et la rangée, calée à droite, décale A vers la gauche : le cadre et
        # son contenu suivent A au ressort, sans saut, et se posent sous sa nouvelle place.
        self.zone("injecterZone")
        self.lancer_factice("nom=Alpha")
        self.attendre_stable_avec(1)
        self.zone("cliquerIcone", 0)
        a = self.pose_sous("zone0", self.cadre()["icones"][0]["x"])
        self.zone("marquerCadre")
        self.lancer_factice("nom=Beta")
        self.attendre_stable_avec(2)
        x = self.cadre()["icones"][0]["x"]
        self.assertLess(x, a["ancreX"] - 1)
        e = self.pose_sous("zone0", x)
        self.assert_glissement(e["trace"], a["gauche"], e["gauche"])
        # Le contenu reste aligné sur le cadre pendant tout le trajet, et au repos exactement au retrait.
        ecarts = [abs(d - e["retrait"]) for d in e["traceContenu"]]
        self.assertTrue(ecarts and max(ecarts) <= 1.0, e["traceContenu"])
        self.assertAlmostEqual(e["decalage"], e["retrait"], delta=0.01)
        self.assertEqual((e["icones"][0]["ouvert"], e["icones"][0]["popover"]), (True, True))


if __name__ == "__main__":
    unittest.main()
