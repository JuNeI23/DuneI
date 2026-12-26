"""Tests de la capture d'écran (L2-30) : logique pure de la sélection et module de la coque.

Rôle : éprouve aligner, rectangle, assezGrand, fenetres, sous et dimensions dans un vrai Quickshell, par l'IPC de la
coque d'essai coque/Capture/essai/logique ; l'ouverture, l'annulation, la sélection d'une zone ou d'une fenêtre et le
rechargement du module (coque/Capture/essai/fenetre), dunei-capture et hyprctl remplacés par de faux scripts.
Entrées : aucune. Sorties : résultats unittest. Erreurs : échecs de test.
Dépendances : qs (Quickshell ≥ 0.3), tests.test_coque_theme (EssaiCoque).
"""
import json
import os
import stat
import subprocess
import time
import unittest

from tests.test_coque_theme import DELAI, QS, ROOT, EssaiCoque

NBSP = "\u00a0"


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class LogiqueTest(EssaiCoque, unittest.TestCase):
    """La logique de capture.js, appelée par l'IPC d'une coque d'essai sans fenêtre."""

    essai = ROOT / "coque" / "Capture" / "essai" / "logique"
    teintes = ()

    def setUp(self):
        """Lance la coque d'essai et attend qu'elle soit prête.

        Entrées : aucune. Sortie : aucune ; self.proc tient la coque. Erreurs : échec si « essai : prêt » manque.
        Dépendances : EssaiCoque.setUp, lancer, attendre.
        """
        super().setUp()
        self.lancer(self.dir)
        self.attendre("essai : prêt")

    def appeler(self, fonction: str, *args):
        """Appelle une fonction de capture.js et rend sa valeur décodée.

        Entrées : fonction, son nom ; args, ses arguments. Sortie : la valeur décodée. Erreurs : échec si la
        fonction lève ; CalledProcessError si l'IPC échoue. Dépendances : qs.
        """
        sortie = subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "essai", "appeler", fonction,
                                 json.dumps({"args": list(args)})], check=True, capture_output=True, text=True,
                                timeout=DELAI).stdout.strip()
        self.assertFalse(sortie.startswith("erreur"), sortie)
        return json.loads(sortie)

    def test_aligner(self):
        """Vérifie l'alignement à 1,25, à 2 et à 1.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler.
        """
        self.assertAlmostEqual(self.appeler("aligner", 101, 1.25), 100.8)
        self.assertEqual(self.appeler("aligner", 10.3, 2), 10.5)
        self.assertEqual(self.appeler("aligner", 10.4, 1), 10)

    def test_rectangle_inverse_et_borne(self):
        """Vérifie la normalisation d'une sélection inversée et son bornage à l'écran.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler.
        """
        r = self.appeler("rectangle", 300, 200, 100, 48, 1.25, 1536, 960)
        self.assertEqual((r["x"], r["y"], r["pw"], r["ph"]), (100, 48, 250, 190))
        r = self.appeler("rectangle", 1500, 900, 1700, 1100, 1.25, 1536, 960)
        self.assertAlmostEqual(r["x"] + r["w"], 1536)
        self.assertAlmostEqual(r["y"] + r["h"], 960)

    def test_rectangle_aux_echelles(self):
        """Vérifie que les bords tombent sur des pixels réels entiers à chaque échelle.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler.
        """
        for e in (1, 1.25, 1.5, 2):
            r = self.appeler("rectangle", 13.37, 21.91, 401.77, 307.13, e, 1536, 960)
            for v in (r["x"] * e, r["y"] * e, r["pw"], r["ph"]):
                self.assertAlmostEqual(v, round(v), delta=1e-9)

    def test_assez_grand(self):
        """Vérifie le seuil de 4 pixels réels.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler.
        """
        self.assertFalse(self.appeler("assezGrand", {"pw": 3, "ph": 100}, 4))
        self.assertTrue(self.appeler("assezGrand", {"pw": 4, "ph": 4}, 4))

    def clients(self):
        """Quatre clients sur un écran à l'origine (100, 50) : un sur un autre bureau, un flottant, un plein écran
        et un tuilé. Sortie : (clients, ecran). Erreurs : aucune. Dépendances : aucune.
        """
        def c(adr, at, size, flottante, plein, rang, bureau):
            return {"address": adr, "at": at, "size": size, "floating": flottante, "fullscreen": plein,
                    "focusHistoryID": rang, "workspace": {"id": bureau}}
        return ([c("0xa", [100, 50], [800, 600], False, 0, 1, 1), c("0xb", [300, 250], [400, 300], True, 0, 0, 1),
                 c("0xc", [100, 50], [1536, 960], False, 2, 3, 1), c("0xd", [0, 0], [100, 100], False, 0, 2, 2)],
                {"x": 100, "y": 50, "activeWorkspace": {"id": 1}})

    def test_fenetres_tri_et_bureau(self):
        """Vérifie le filtre du bureau visible, l'ordre et le repère de l'écran.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler, clients.
        """
        liste = self.appeler("fenetres", *self.clients())
        self.assertEqual([f["adresse"] for f in liste], ["0xc", "0xb", "0xa"])
        self.assertEqual(liste[1], {"x": 200, "y": 200, "w": 400, "h": 300, "adresse": "0xb", "pleinEcran": False})
        self.assertEqual((liste[2]["x"], liste[2]["y"]), (0, 0))
        self.assertTrue(liste[0]["pleinEcran"])

    def test_fenetres_bureau_special(self):
        """Les fenêtres du bureau spécial montré (accueil, identifiant négatif) passent avant celles du bureau
        visible qu'il recouvre ; sans bureau spécial montré, specialWorkspace n'a pas d'identifiant.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler, clients.
        """
        clients, ecran = self.clients()
        clients.append({"address": "0xe", "at": [400, 300], "size": [600, 400], "floating": False, "fullscreen": 0,
                        "focusHistoryID": 4, "workspace": {"id": -98}})
        ecran["specialWorkspace"] = {"id": -98, "name": "special:accueil"}
        self.assertEqual([f["adresse"] for f in self.appeler("fenetres", clients, ecran)], ["0xe", "0xc", "0xb", "0xa"])
        ecran["specialWorkspace"] = {"address": "", "type": "", "name": ""}
        self.assertEqual([f["adresse"] for f in self.appeler("fenetres", clients, ecran)], ["0xc", "0xb", "0xa"])

    def test_fenetres_cachees_ecartees(self):
        """Un onglet de groupe caché (hidden) et une fenêtre démappée (mapped faux) ne sont pas candidats.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler, clients.
        """
        clients, ecran = self.clients()
        clients[0]["hidden"] = True
        clients[1]["mapped"] = False
        clients[2]["hidden"], clients[2]["mapped"] = False, True
        self.assertEqual([f["adresse"] for f in self.appeler("fenetres", clients, ecran)], ["0xc"])

    def test_sous(self):
        """Vérifie qu'une flottante posée sur une tuilée l'emporte, et qu'un point vide rend null.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler.
        """
        liste = [{"x": 200, "y": 200, "w": 400, "h": 300, "adresse": "0xb"},
                 {"x": 0, "y": 0, "w": 800, "h": 600, "adresse": "0xa"}]
        self.assertEqual(self.appeler("sous", 250, 250, liste)["adresse"], "0xb")
        self.assertEqual(self.appeler("sous", 10, 10, liste)["adresse"], "0xa")
        self.assertIsNone(self.appeler("sous", 900, 900, liste))

    def test_dimensions(self):
        """Vérifie l'affichage « L × H » avec espaces insécables.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler.
        """
        self.assertEqual(self.appeler("dimensions", {"pw": 1280, "ph": 720}), f"1280{NBSP}×{NBSP}720")


FAUX_CAPTURE = """#!/bin/sh
echo "$*" >> "$FAUX_JOURNAL"
case "$1" in
    chemin) echo "$FAUX_DOSSIER/Capture_2026-12-03_10-00-00.png" ;;
    annoncer) ;;
    *) exit 1 ;;
esac
"""

# Faux hyprctl : le pointeur en (350, 300), sur la flottante ; deux fenêtres sur le bureau 1 de l'écran ESSAI-1, une tuilée (0xa, 800 × 600 à l'origine) et une
# flottante posée dessus (0xb, 400 × 300 en (300, 248), soit 375 × 310 px réels à l'échelle 1,25) ; le rayon 12.
FAUX_NOTIFY = """#!/bin/sh
echo "notify-send $*" >> "$FAUX_JOURNAL"
"""

FAUX_HYPRCTL = """#!/bin/sh
case "$2" in
    clients) echo '[{"address": "0xa", "at": [0, 0], "size": [800, 600], "floating": false, "fullscreen": 0,
                     "focusHistoryID": 0, "workspace": {"id": 1}},
                    {"address": "0xb", "at": [300, 248], "size": [400, 300], "floating": true, "fullscreen": 0,
                     "focusHistoryID": 1, "workspace": {"id": 1}}]' ;;
    monitors) echo '[{"name": "ESSAI-1", "x": 0, "y": 0, "activeWorkspace": {"id": 1},
                      "specialWorkspace": {"address": "", "type": "", "name": ""}}]' ;;
    cursorpos) echo '{"x": 350, "y": 300}' ;;
    *) echo '{"option": "decoration:rounding", "int": 12, "set": true }' ;;
esac
"""


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class FenetreTest(EssaiCoque, unittest.TestCase):
    """Le module de capture sous offscreen : ouverture, bascule, annulation, zone, fenêtre et rechargement.

    La coque d'essai injecte un écran de 1536 × 960 points logiques à l'échelle 1,25 (« ESSAI-1 ») ; le faux hyprctl
    rend deux fenêtres (une tuilée, une flottante posée dessus). Elle n'a pas de calque (fenetree faux) : elle observe
    le signal enregistrer et simule l'écriture du fichier. Elle est lancée dans son propre groupe de processus, tué en entier à
    la fin de chaque essai ; les faux dunei-capture et hyprctl sont en tête du PATH.
    """

    essai = ROOT / "coque" / "Capture" / "essai" / "fenetre"
    teintes = (55,)
    groupe = True

    def setUp(self):
        """Pose les faux binaires, lance la coque d'essai et attend qu'elle soit prête.

        Entrées : aucune. Sortie : aucune ; self.appels est le journal du faux dunei-capture.
        Erreurs : échec si la coque ne devient pas prête. Dépendances : EssaiCoque, FAUX_CAPTURE, FAUX_HYPRCTL.
        """
        super().setUp()
        self.installer(55)
        faux = self.dir.parent / "bin"
        faux.mkdir()
        for nom, texte in (("dunei-capture", FAUX_CAPTURE), ("hyprctl", FAUX_HYPRCTL), ("notify-send", FAUX_NOTIFY)):
            (faux / nom).write_text(texte)
            (faux / nom).chmod(stat.S_IRWXU)
        self.appels = self.dir.parent / "appels"
        self.chemin = f"{self.dir.parent}/Capture_2026-12-03_10-00-00.png"
        self.environnement = {"QT_QPA_PLATFORM": "offscreen", "WAYLAND_DISPLAY": None, "DISPLAY": None,
                              "HYPRLAND_INSTANCE_SIGNATURE": None, "DBUS_SESSION_BUS_ADDRESS": "disabled:",
                              "PATH": f"{faux}:{os.environ['PATH']}", "FAUX_JOURNAL": str(self.appels),
                              "FAUX_DOSSIER": str(self.dir.parent)}
        self.lancer(self.dir)
        self.attendre("essai : prêt")

    def appel(self, cible: str, fonction: str, *args) -> str:
        """Appelle une fonction IPC de la coque d'essai.

        Entrées : cible, « essai » ou « capture » ; fonction ; args, convertis en texte. Sortie : la sortie de qs, sans
        blancs. Erreurs : CalledProcessError si l'IPC échoue. Dépendances : qs.
        """
        return subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", cible, fonction, *map(str, args)],
                              check=True, capture_output=True, text=True, timeout=DELAI).stdout.strip()

    def mode(self) -> str:
        """Mode rendu par l'IPC du module (capture etat). Sortie : « zone », « fenetre » ou « ». Erreurs : voir appel."""
        return self.appel("capture", "etat")

    def enregistrements(self) -> list:
        """Signaux enregistrer observés par la coque d'essai. Sortie : liste de {ecran, selection, chemin}.
        Erreurs : voir appel. Dépendances : appel.
        """
        return json.loads(self.appel("essai", "enregistrements"))

    def journal_appels(self) -> list:
        """Appels reçus par le faux dunei-capture, un par ligne. Sortie : la liste. Erreurs : aucune."""
        return self.appels.read_text().splitlines() if self.appels.exists() else []

    def jusqua(self, condition, message: str):
        """Attend qu'une condition devienne vraie.

        Entrées : condition, fonction sans argument ; message, ajouté à l'échec. Sortie : la première valeur vraie.
        Erreurs : échec au délai, avec le journal de la coque. Dépendances : journal.
        """
        fin = time.monotonic() + DELAI
        while not (valeur := condition()):
            if time.monotonic() > fin:
                self.fail(f"{message}\n{self.journal()}")
            time.sleep(0.02)
        return valeur

    def test_ouvrir_zone(self):
        """La touche de zone ouvre le calque en mode zone, au prix d'un seul gel."""
        self.appel("capture", "zone")
        self.assertEqual(self.mode(), "zone")
        self.assertEqual(self.appel("essai", "gels"), "1")

    def test_meme_touche_annule(self):
        """Un second appui sur la même touche, calque ouvert, l'annule."""
        self.appel("capture", "zone")
        self.appel("capture", "zone")
        self.assertEqual(self.mode(), "")

    def test_autre_variante(self):
        """Une autre variante, calque ouvert, change de mode sans nouveau gel."""
        self.appel("capture", "zone")
        self.appel("capture", "fenetre")
        self.assertEqual(self.mode(), "fenetre")
        self.assertEqual(self.appel("essai", "gels"), "1")

    def test_echap_annule(self):
        """Échap ferme le calque sans rien demander au script."""
        self.appel("capture", "zone")
        self.appel("essai", "touche", "Escape")
        self.assertEqual(self.mode(), "")
        time.sleep(0.3)
        self.assertEqual(self.journal_appels(), [])

    def test_clic_simple_garde_ouvert(self):
        """Un clic sans glisser n'enregistre rien et laisse le calque ouvert."""
        self.appel("capture", "zone")
        self.appel("essai", "appuyer", "ESSAI-1", 100, 48)
        self.appel("essai", "relacher")
        time.sleep(0.3)
        self.assertEqual(self.mode(), "zone")
        self.assertEqual(self.journal_appels(), [])
        self.assertEqual(self.enregistrements(), [])

    def tracer(self) -> None:
        """Ouvre en zone et trace la zone de (100, 48) à (300, 200), soit 250 × 190 px réels en (125, 60).
        Entrées : aucune. Sortie : aucune. Erreurs : voir appel. Dépendances : appel.
        """
        self.appel("capture", "zone")
        self.appel("essai", "appuyer", "ESSAI-1", 100, 48)
        self.appel("essai", "glisser", 300, 200)
        self.appel("essai", "relacher")

    def survoler_flottante(self) -> None:
        """Survole la flottante dès que le relevé des fenêtres est arrivé. Erreurs : voir jusqua."""
        def survol():
            self.appel("essai", "survoler", "ESSAI-1", 350, 300)
            return json.loads(self.appel("essai", "survol"))
        self.assertEqual(self.jusqua(survol, "relevé des fenêtres")["adresse"], "0xb")

    def test_zone_enregistre(self):
        """Une zone tracée demande un chemin, émet enregistrer, fait rogner en pixels réels, puis ferme."""
        self.tracer()
        self.jusqua(lambda: len(self.journal_appels()) == 2, "chemin puis rogner")
        self.assertEqual(self.journal_appels(), ["chemin", f"rogner {self.chemin}.plein.png {self.chemin} 125 60 250 190"])
        [e] = self.enregistrements()
        self.assertEqual((e["ecran"], e["chemin"]), ("ESSAI-1", self.chemin))
        self.assertEqual((e["selection"]["x"], e["selection"]["y"]), (100, 48))
        self.assertEqual((e["selection"]["pw"], e["selection"]["ph"]), (250, 190))
        self.assertEqual(self.mode(), "")
        self.assertNotRegex(self.journal(), r"TypeError|ReferenceError|Cannot read")

    def test_fenetre_survol_et_clic(self):
        """Survol de la flottante puis clic, ou Entrée : la région de la flottante est enregistrée."""
        attendue = {"x": 300, "y": 248, "w": 400, "h": 300, "pw": 500, "ph": 375}
        for geste in ("cliquer", "Return"):
            with self.subTest(geste=geste):
                avant = len(self.enregistrements())
                self.appel("capture", "fenetre")
                self.survoler_flottante()
                if geste == "cliquer":
                    self.appel("essai", "cliquer")
                else:
                    self.appel("essai", "touche", "Return")
                self.jusqua(lambda: len(self.enregistrements()) > avant and self.mode() == "", "enregistrement")
                self.assertEqual(self.enregistrements()[-1]["selection"], attendue)
                self.jusqua(lambda: f"rogner {self.chemin}.plein.png {self.chemin} 375 310 500 375" in self.journal_appels(), "rogner")
        self.assertNotRegex(self.journal(), r"TypeError|ReferenceError|Cannot read")

    def test_fenetre_au_clavier(self):
        """L2-32 : les flèches, Tab et Maj+Tab parcourent les fenêtres dans l'ordre de l'écran ; Entrée enregistre celle du curseur."""
        adresse = lambda: (json.loads(self.appel("essai", "survol")) or {}).get("adresse")
        self.appel("capture", "fenetre")
        self.survoler_flottante()
        self.appel("essai", "touche", "Up")
        self.jusqua(lambda: adresse() == "0xa", "↑ passe à la fenêtre du dessus")
        self.appel("essai", "touche", "Up")
        self.assertEqual(adresse(), "0xa", "aux extrémités, la fenêtre reste")
        self.appel("essai", "touche", "Down")
        self.jusqua(lambda: adresse() == "0xb", "↓ revient à la flottante")
        self.appel("essai", "touche", "Left")
        self.jusqua(lambda: adresse() == "0xa", "← précède")
        self.appel("essai", "touche", "Tab")
        self.jusqua(lambda: adresse() == "0xb", "Tab suit")
        self.appel("essai", "touche", "Backtab")
        self.jusqua(lambda: adresse() == "0xa", "Maj+Tab précède")
        avant = len(self.enregistrements())
        self.appel("essai", "touche", "Return")
        self.jusqua(lambda: len(self.enregistrements()) > avant and self.mode() == "", "enregistrement")
        self.assertEqual(self.enregistrements()[-1]["selection"], {"x": 0, "y": 0, "w": 800, "h": 600, "pw": 1000, "ph": 750})
        self.appel("capture", "fenetre")
        self.appel("essai", "touche", "Down")
        self.appel("essai", "touche", "Escape")
        self.jusqua(lambda: self.mode() == "", "Échap annule")
        self.assertNotRegex(self.journal(), r"TypeError|ReferenceError|Cannot read")

    def test_survol_sans_mouvement(self):
        """Pointeur posé en mode zone, puis bascule vers le mode fenêtre : la fenêtre sous lui est découpée au relevé
        ou à la bascule, sans nouveau survol."""
        self.appel("capture", "zone")
        self.appel("essai", "survoler", "ESSAI-1", 350, 300)
        self.appel("capture", "fenetre")
        self.jusqua(lambda: (json.loads(self.appel("essai", "survol")) or {}).get("adresse") == "0xb", "découpe")

    def test_pointeur_releve(self):
        """Pointeur immobile sur la flottante à l'ouverture (hyprctl cursorpos) : elle est découpée sans aucun survol."""
        self.appel("capture", "fenetre")
        self.jusqua(lambda: (json.loads(self.appel("essai", "survol")) or {}).get("adresse") == "0xb", "découpe")

    def test_fenetre_dans_le_vide(self):
        """Hors de toute fenêtre, le clic ne fait rien et le calque reste ouvert."""
        self.appel("capture", "fenetre")
        self.survoler_flottante()
        self.appel("essai", "survoler", "ESSAI-1", 1200, 800)
        self.appel("essai", "cliquer")
        time.sleep(0.3)
        self.assertEqual(self.mode(), "fenetre")
        self.assertEqual(self.journal_appels(), [])

    def test_annule_pendant_l_ecriture(self):
        """Échap entre le signal enregistrer et l'image : rien n'est écrit, rognage et annonce ne partent pas."""
        self.appel("essai", "differer", "true")
        self.tracer()
        self.jusqua(lambda: self.enregistrements(), "enregistrer")
        self.appel("essai", "touche", "Escape")
        self.appel("essai", "terminer")
        time.sleep(0.3)
        self.assertEqual(self.journal_appels(), ["chemin"])
        self.assertEqual(self.mode(), "")

    def zones(self) -> list:
        """Zones rendues au demandeur, null pour un abandon. Sortie : la liste. Erreurs : voir appel."""
        return json.loads(self.appel("essai", "zones"))

    def tracer_demandee(self) -> None:
        """Demande une zone et trace celle de 400 × 300 en (100, 100). Erreurs : voir appel. Dépendances : appel."""
        self.appel("essai", "demanderZone")
        self.assertEqual(self.mode(), "zone")
        self.appel("essai", "appuyer", "ESSAI-1", 100, 100)
        self.appel("essai", "glisser", 500, 400)
        self.appel("essai", "relacher")

    def test_zone_demandee(self):
        """L3-02 : la zone n'est rendue qu'au calque effacé, une seule fois, sans chemin ni image."""
        self.tracer_demandee()
        self.assertEqual((self.mode(), self.zones()), ("", []))
        self.appel("essai", "effacer")
        self.appel("essai", "effacer")
        self.assertEqual(self.zones(), [{"ecran": "ESSAI-1", "x": 100, "y": 100, "w": 400, "h": 300}])
        time.sleep(1.2)  # au-delà de la garde
        self.assertEqual((len(self.zones()), self.journal_appels(), self.enregistrements()), (1, [], []))
        self.tracer()
        self.jusqua(lambda: len(self.journal_appels()) == 2, "capture ordinaire ensuite")
        self.assertEqual(len(self.zones()), 1)

    def test_zone_demandee_sans_effacement(self):
        """Un calque qui ne s'annonce jamais effacé (écran débranché) : la garde rend la zone."""
        self.tracer_demandee()
        self.jusqua(lambda: len(self.zones()) == 1, "zone rendue par la garde")
        self.assertIn("effacé à temps", self.journal())

    def test_zone_demandee_abandonnee(self):
        """Échap, clic droit, Print et SHIFT + Print rendent null une fois ; un clic simple garde le calque."""
        for i, geste in enumerate((("essai", "touche", "Escape"), ("essai", "clicDroit"), ("capture", "zone"),
                                   ("capture", "fenetre")), 1):
            with self.subTest(geste=geste):
                self.appel("essai", "demanderZone")
                self.appel("essai", "appuyer", "ESSAI-1", 100, 100)
                self.appel("essai", "relacher")
                self.assertEqual(self.mode(), "zone")
                self.appel(*geste)
                self.appel("essai", "effacer")
                self.assertEqual((self.mode(), self.zones()), ("", [None] * i))
        self.assertEqual(self.journal_appels(), [])

    def test_zone_demandee_pendant_une_capture(self):
        """Une capture déjà ouverte n'est pas prise : la demande est rendue vide et la capture continue."""
        self.appel("capture", "zone")
        self.appel("essai", "demanderZone")
        self.assertEqual((self.mode(), self.zones()), ("zone", [None]))

    def test_script_absent(self):
        """dunei-capture qui ne démarre pas : la capture s'annule, et une nouvelle touche rouvre le calque."""
        (self.dir.parent / "bin" / "dunei-capture").chmod(stat.S_IRUSR)
        self.tracer()
        self.jusqua(lambda: self.mode() == "", "annulation faute de script")
        self.jusqua(lambda: any(c.startswith("notify-send -u critical Capture échouée") for c in self.journal_appels()),
                    "notification de l'échec")
        self.appel("capture", "fenetre")
        self.assertEqual(self.mode(), "fenetre")

    def test_rechargement_annule(self):
        """Un rechargement à chaud de la coque, calque ouvert, le ferme."""
        self.appel("capture", "zone")
        self.appel("essai", "recharger")
        self.attendre("essai : prêt", 2)
        self.assertEqual(self.jusqua(lambda: (m := self.mode()) != "Not ready to accept queries yet." and [m],
                                     "IPC de la coque rechargée"), [""])
