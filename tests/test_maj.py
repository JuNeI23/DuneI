"""Avis des mises à jour prêtes (L2-38) : logique pure de maj.js et singleton EtatMaj, éprouvés dans un vrai
Quickshell sans fenêtre. Ignoré sans session Wayland ou sans Quickshell, comme les autres tests de coque.
"""
import json
import os
import subprocess
import time
import unittest
from datetime import datetime, timedelta, timezone

from tests.test_coque_theme import DELAI, QS, ROOT, EssaiCoque

ESSAI = ROOT / "coque" / "Maj" / "essai"
MOTIFS = ["linux", "linux-firmware*", "systemd"]


def iso(instant: datetime) -> str:
    """Date au format ISO 8601 avec fuseau, comme l'écrit dunei-maj-etat.

    Entrée : instant, une date avec fuseau. Sortie : la chaîne ISO, à la seconde. Erreurs : aucune. Dépendances : aucune.
    """
    return instant.isoformat(timespec="seconds")


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class MajTest(EssaiCoque, unittest.TestCase):
    """Appelle maj.js et interroge EtatMaj par l'IPC de la coque d'essai de l'avis."""

    essai = ESSAI
    teintes = (55,)

    def setUp(self):
        super().setUp()
        self.installer(55)
        self.lancer(self.dir)
        self.attendre("maj : prêt")

    def appeler(self, fonction: str, *args):
        """Appelle une fonction de maj.js et rend sa valeur décodée du JSON.

        Entrées : fonction, nom exporté par maj.js ; args, ses arguments, transmis en JSON dans {"args": [...]}.
        Sortie : la valeur décodée, ou la chaîne « erreur : <message> » si la fonction lève.
        Erreurs : CalledProcessError si l'appel IPC échoue. Dépendances : qs, lancer.
        """
        sortie = subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "essai", "appeler", fonction,
                                 json.dumps({"args": list(args)})], check=True, capture_output=True, text=True,
                                timeout=DELAI).stdout.strip()
        return sortie if sortie.startswith("erreur") else json.loads(sortie)

    def etat(self) -> dict:
        """État du singleton EtatMaj. Entrées : aucune. Sortie : { nombre, sensibles, visible }.
        Erreurs : CalledProcessError si l'appel IPC échoue. Dépendances : qs, lancer.
        """
        return json.loads(subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "essai", "etat"], check=True,
                                         capture_output=True, text=True, timeout=DELAI).stdout)

    def attendre_etat(self, **attendu) -> dict:
        """Interroge EtatMaj jusqu'à ce que les clés données aient les valeurs voulues.

        Entrées : attendu, les clés et leurs valeurs. Sortie : l'état atteint.
        Erreurs : échec du test si le délai expire, avec le dernier état. Dépendances : etat.
        """
        fin = time.monotonic() + DELAI
        while True:
            e = self.etat()
            if all(e.get(cle) == valeur for cle, valeur in attendu.items()) or time.monotonic() > fin:
                self.assertEqual({cle: e.get(cle) for cle in attendu}, attendu)
                return e
            time.sleep(0.05)

    def ecrire(self, texte: str) -> None:
        """Remplace maj.json par renommage, comme dunei-maj-etat.

        Entrée : texte, le contenu écrit tel quel. Sortie : aucune. Erreurs : OSError. Dépendances : aucune.
        """
        temp = self.dir / ".maj.json.tmp"
        temp.write_text(texte, encoding="utf-8")
        os.replace(temp, self.dir / "maj.json")

    def test_est_sensible(self):
        self.assertIs(self.appeler("estSensible", "linux-firmware-amd", ["linux-firmware*"]), True)
        self.assertIs(self.appeler("estSensible", "linux-api-headers", ["linux"]), False)
        self.assertIs(self.appeler("estSensible", "linux", ["linux"]), True)
        self.assertEqual(self.appeler("nomPaquet", "linux 6.18.1.arch1-1 -> 6.18.2.arch1-1"), "linux")

    def test_visible(self):
        maintenant = datetime(2026, 12, 17, 12, tzinfo=timezone.utc)
        vis = lambda paquets, derniere: self.appeler("visible", paquets, derniere, iso(maintenant), 4, MOTIFS)
        recent = iso(maintenant - timedelta(hours=1))
        self.assertIs(vis(["linux 1-1 -> 2-1"], recent), True)
        self.assertIs(vis(["vim 1-1 -> 2-1"], iso(maintenant - timedelta(days=3, hours=23))), False)
        self.assertIs(vis(["vim 1-1 -> 2-1"], iso(maintenant - timedelta(days=4))), True)
        self.assertIs(vis(["vim 1-1 -> 2-1"], None), True)
        self.assertIs(vis([], None), False)

    def test_etat_suit_le_fichier(self):
        """Absent, l'état est vide ; chaque remplacement par renommage est relu."""
        self.assertEqual(self.etat(), {"nombre": 0, "sensibles": [], "visible": False})
        ancienne = iso(datetime.now(timezone.utc) - timedelta(days=5))
        self.ecrire(json.dumps({"paquets": ["vim 1-1 -> 2-1"], "derniere": ancienne}))
        self.attendre_etat(nombre=1, visible=True)
        recente = iso(datetime.now(timezone.utc))
        self.ecrire(json.dumps({"paquets": ["vim 1-1 -> 2-1", "linux-firmware-amd 1-1 -> 2-1"], "derniere": recente}))
        self.attendre_etat(nombre=2, sensibles=["linux-firmware-amd"], visible=True)
        self.ecrire(json.dumps({"paquets": ["vim 1-1 -> 2-1", "git 1-1 -> 2-1"], "derniere": recente}))
        self.attendre_etat(nombre=2, sensibles=[], visible=False)

    def test_json_invalide(self):
        """Un contenu invalide ou vide rend l'état vide, sans plantage ni erreur au journal."""
        self.ecrire(json.dumps({"paquets": ["vim 1-1 -> 2-1"], "derniere": None}))
        self.attendre_etat(nombre=1, visible=True)
        self.ecrire("{pas du json")
        self.attendre_etat(nombre=0, visible=False)
        self.ecrire(json.dumps({"paquets": "vim", "derniere": 3}))
        self.ecrire("")
        self.attendre_etat(nombre=0, visible=False)
        self.assertIsNone(self.proc.poll())
        self.assertNotIn("Error", self.journal())

    def test_horloge(self):
        """Après une veille, l'horloge avancée par la minuterie fait paraître l'avis sans relire le fichier."""
        derniere = datetime.now(timezone.utc) - timedelta(days=3, hours=23)
        self.ecrire(json.dumps({"paquets": ["vim 1-1 -> 2-1"], "derniere": iso(derniere)}))
        self.attendre_etat(nombre=1, visible=False)
        subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "essai", "fixerMaintenant",
                        iso(derniere + timedelta(days=4))], check=True, capture_output=True, timeout=DELAI)
        self.attendre_etat(visible=True)


if __name__ == "__main__":
    unittest.main()
