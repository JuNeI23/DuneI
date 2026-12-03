"""Tests de la capture d'écran (L2-30) : logique pure de la sélection.

Rôle : éprouve aligner, rectangle, assezGrand, fenetres, sous et dimensions dans un vrai Quickshell, par l'IPC de la
coque d'essai coque/Capture/essai/logique.
Entrées : aucune. Sorties : résultats unittest. Erreurs : échecs de test.
Dépendances : qs (Quickshell ≥ 0.3), tests.test_coque_theme (EssaiCoque).
"""
import json
import os
import subprocess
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
        self.assertEqual(liste[1], {"x": 200, "y": 200, "w": 400, "h": 300, "adresse": "0xb"})
        self.assertEqual((liste[2]["x"], liste[2]["y"]), (0, 0))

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
