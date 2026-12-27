"""Partage d'écran — dunei-partage exécuté contre une fausse prise de la coque et un faux sélecteur de secours (L3-02).

Ni la vraie coque ni le vrai portail ne sont touchés : XDG_RUNTIME_DIR désigne un dossier temporaire.
"""

import json
import os
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "config" / "bin" / "dunei-partage"
FENETRES = "7[HC>]kitty[HT>]a [x] é[HE>]255[HA>]8[HC>]c[HT>][HE>]0[HA>]"
ECRANS = "5:eDP-1:0:0:1536:960;"
SECOURS = """#!/bin/sh
printf '%s\\n' "$*" "$XDPH_WINDOW_SHARING_LIST" > "$TEMOIN"
echo '[SELECTION]/secours'
"""


def charger_script():
    """Charge le script comme module, pour en appeler les fonctions de lecture.

    Entrées : aucune. Sortie : le module. Erreurs : FileNotFoundError si le script manque.
    Dépendances : importlib.
    """
    chargeur = SourceFileLoader("dunei_partage", str(SCRIPT))
    module = module_from_spec(spec_from_loader("dunei_partage", chargeur))
    chargeur.exec_module(module)
    return module


class LectureTest(unittest.TestCase):
    """Lecture des listes que le portail passe par l'environnement."""

    @classmethod
    def setUpClass(cls):
        cls.script = charger_script()

    def test_fenetres(self):
        self.assertEqual(self.script.lire_fenetres(FENETRES), [
            {"id": "7", "classe": "kitty", "titre": "a [x] é", "adresse": "ff"},
            {"id": "8", "classe": "c", "titre": "", "adresse": ""}])

    def test_fenetres_titres_hostiles(self):
        """Un séparateur ou un retour à la ligne dans un titre ne décale pas les fenêtres suivantes."""
        lues = self.script.lire_fenetres("7[HC>]k[HT>]a[HE>]b\nc[HE>]16[HA>]8[HC>]c[HT>]d[HE>]17[HA>]")
        self.assertEqual([(f["id"], f["titre"], f["adresse"]) for f in lues], [("7", "a[HE>]b\nc", "10"), ("8", "d", "11")])

    def test_fenetres_vide_ou_tronquee(self):
        self.assertEqual(self.script.lire_fenetres(""), [])
        self.assertEqual([f["id"] for f in self.script.lire_fenetres(FENETRES[:-4])], ["7"])

    def test_ecrans(self):
        self.assertEqual(self.script.lire_ecrans(ECRANS),
                         [{"nom": "eDP-1", "x": 0, "y": 0, "largeur": 1536, "hauteur": 960}])

    def test_ecrans_nom_lu_par_sa_longueur_en_octets(self):
        lus = self.script.lire_ecrans("6:é:;:a:-1920:0:1920:1080;" + ECRANS)
        self.assertEqual([(e["nom"], e["x"]) for e in lus], [("é:;:a", -1920), ("eDP-1", 0)])

    def test_ecrans_liste_tronquee(self):
        self.assertEqual([e["nom"] for e in self.script.lire_ecrans(ECRANS + "4:DP-1:0:0:19")], ["eDP-1"])
        self.assertEqual(self.script.lire_ecrans(""), [])


class DuneiPartageTest(unittest.TestCase):
    """Dialogue avec la coque, refus et repli, sur le script réellement exécuté."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.temoin = self.base / "temoin"
        self.recu = []
        secours = self.base / "hyprland-share-picker"
        secours.write_text(SECOURS)
        secours.chmod(0o755)

    def coque(self, *lignes: str, attente: float = 0, muette: bool = False):
        """Ouvre une fausse prise de la coque, servie par un fil pour une seule demande.

        Entrées : lignes, les lignes répondues ; attente, les secondes entre la première et les suivantes ; muette,
        vrai pour garder la connexion ouverte sans rien fermer jusqu'au départ du script. Sortie : aucune ; la demande
        reçue va dans self.recu. Erreurs : celles de socket. Dépendances : socket, threading.
        """
        serveur = socket.socket(socket.AF_UNIX)
        self.addCleanup(serveur.close)
        serveur.bind(str(self.base / "dunei-partage.sock"))
        serveur.listen()

        def servir():
            """Sert la demande. Entrées, sortie, erreurs : aucune. Dépendances : self.recu, serveur."""
            client, _ = serveur.accept()
            with client:
                self.recu.append(client.makefile("rb").readline())
                for rang, ligne in enumerate(lignes):
                    if rang == 1:
                        time.sleep(attente)
                    client.sendall(ligne.encode() + b"\n")
                if muette:
                    client.recv(1)

        fil = threading.Thread(target=servir, daemon=True)
        fil.start()
        self.addCleanup(fil.join, 5)

    def lancer(self, *args: str) -> subprocess.CompletedProcess:
        """Exécute le script comme le portail. Entrées : args, ses arguments. Sortie : le processus terminé, sorties en
        texte. Erreurs : TimeoutExpired au-delà de 10 s. Dépendances : subprocess."""
        env = {**os.environ, "PATH": f"{self.base}:{os.environ['PATH']}", "XDG_RUNTIME_DIR": str(self.base),
               "TEMOIN": str(self.temoin), "XDPH_WINDOW_SHARING_LIST": FENETRES, "XDPH_OUTPUT_SHARING_LIST": ECRANS}
        return subprocess.run([sys.executable, SCRIPT, *args], env=env, capture_output=True, text=True, timeout=10)

    def verifier_refus(self):
        """Vérifie un refus : rien sur la sortie, code 1, aucun repli. Entrées, sortie : aucune.
        Erreurs : AssertionError. Dépendances : lancer."""
        fini = self.lancer()
        self.assertEqual((fini.stdout, fini.returncode), ("", 1), fini.stderr)
        self.assertFalse(self.temoin.exists())

    def verifier_repli(self):
        """Vérifie que le sélecteur d'origine est exécuté avec les arguments et l'environnement du portail, et que sa
        réponse est rendue. Entrées, sortie : aucune. Erreurs : AssertionError. Dépendances : lancer."""
        fini = self.lancer("--allow-token")
        self.assertEqual((fini.stdout, fini.returncode), ("[SELECTION]/secours\n", 0), fini.stderr)
        self.assertEqual(self.temoin.read_text(), f"--allow-token\n{FENETRES}\n")

    def test_choix_rendus(self):
        for choix in ("screen:eDP-1", "window:7", "region:eDP-1@10,20,400,300"):
            with self.subTest(choix):
                (self.base / "dunei-partage.sock").unlink(missing_ok=True)
                self.coque("accuse", choix)
                fini = self.lancer("--allow-token")
                self.assertEqual((fini.stdout, fini.returncode), (f"[SELECTION]/{choix}\n", 0), fini.stderr)
        self.assertFalse(self.temoin.exists())

    def test_demande_en_une_ligne_json(self):
        self.coque("accuse", "refus")
        self.lancer()
        demande = json.loads(self.recu[0])
        self.assertEqual(demande["fenetres"][0], {"id": "7", "classe": "kitty", "titre": "a [x] é", "adresse": "ff"})
        self.assertEqual(demande["ecrans"], [{"nom": "eDP-1", "x": 0, "y": 0, "largeur": 1536, "hauteur": 960}])

    def test_refus_et_reponses_inconnues(self):
        """Tout ce qui ne désigne pas exactement un élément de la demande vaut un refus."""
        for reponse in ("refus", "", "screen:", "screen:DP-9", "window:99", "window:", "region:eDP-1@0,0,0,10",
                        "region:eDP-1@0,0,1.5,10", "region:DP-9@0,0,10,10", "autre"):
            with self.subTest(reponse):
                (self.base / "dunei-partage.sock").unlink(missing_ok=True)
                self.coque("accuse", reponse)
                self.verifier_refus()

    def test_coque_tombee_apres_l_accuse(self):
        self.coque("accuse")
        self.verifier_refus()

    def test_choix_tardif_accepte(self):
        """Aucun délai de garde après l'accusé : JuneI prend le temps de choisir."""
        self.coque("accuse", "screen:eDP-1", attente=3)
        self.assertEqual(self.lancer().stdout, "[SELECTION]/screen:eDP-1\n")

    def test_prise_absente(self):
        self.verifier_repli()

    def test_prise_abandonnee(self):
        """Fichier de prise laissé par une coque tuée : plus personne n'écoute."""
        with socket.socket(socket.AF_UNIX) as morte:
            morte.bind(str(self.base / "dunei-partage.sock"))
        self.verifier_repli()

    def test_coque_muette(self):
        self.coque(muette=True)
        self.verifier_repli()

    def test_coque_fermee_sans_accuse(self):
        self.coque()
        self.verifier_repli()


if __name__ == "__main__":
    unittest.main()
