"""Exécutable dunei-bluetooth-musique — redemande le canal musique (A2DP) d'un appareil audio connecté (L3-05), éprouvé
avec un faux busctl : aucun essai ne touche la vraie radio.
"""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "config" / "bin" / "dunei-bluetooth-musique"
ADRESSE = "AA:BB:CC:DD:EE:FF"
A2DP = "0000110b-0000-1000-8000-00805f9b34fb"
# Faux busctl : l'arbre, Connected et UUIDs viennent de l'environnement ; ConnectProfile échoue REFUS fois, puis réussit.
FAUX = """#!/bin/sh
case "$*" in
    *tree*) printf '/org/bluez\\n/org/bluez/hci1\\n/org/bluez/hci1/dev_AA_BB_CC_DD_EE_FF\\n' ;;
    *Connected*) echo "b $CONNECTE" ;;
    *UUIDs*) echo "as 1 \\"$UUIDS\\"" ;;
    *ConnectProfile*) echo "$*" >> "$JOURNAL"; [ "$(wc -l < "$JOURNAL")" -gt "$REFUS" ] ;;
esac
"""


class BluetoothMusiqueTest(unittest.TestCase):
    """Lance l'exécutable avec un faux busctl et relève ses demandes."""

    def lancer(self, *args, connecte="true", uuids=A2DP, refus=0):
        """Lance l'exécutable. Entrées : args, ses arguments ; connecte, uuids et refus, l'état joué par le faux busctl.
        Sortie : (code, demandes), demandes étant les lignes ConnectProfile reçues. Erreurs : TimeoutExpired après 10 s.
        Dépendances : FAUX, SCRIPT."""
        with tempfile.TemporaryDirectory() as d:
            faux, journal = Path(d) / "busctl", Path(d) / "journal"
            faux.write_text(FAUX)
            faux.chmod(0o755)
            journal.touch()
            env = os.environ | {"PATH": f"{d}:{os.environ['PATH']}", "JOURNAL": str(journal), "CONNECTE": connecte,
                                "UUIDS": uuids, "REFUS": str(refus), "DUNEI_BT_PAUSE": "0"}
            code = subprocess.run([SCRIPT, *args], env=env, capture_output=True, timeout=10).returncode
            return code, journal.read_text().splitlines()

    def test_demande_le_canal(self):
        code, demandes = self.lancer(ADRESSE)
        self.assertEqual((code, len(demandes)), (0, 1))
        self.assertIn("/org/bluez/hci1/dev_AA_BB_CC_DD_EE_FF", demandes[0])
        self.assertIn(A2DP, demandes[0])

    def test_insiste_apres_un_refus(self):
        code, demandes = self.lancer(ADRESSE, refus=2)
        self.assertEqual((code, len(demandes)), (0, 3))

    def test_abandonne_apres_trois_refus(self):
        code, demandes = self.lancer(ADRESSE, refus=9)
        self.assertEqual((code, len(demandes)), (1, 3))

    def test_ne_reconnecte_pas_un_appareil_deconnecte(self):
        self.assertEqual(self.lancer(ADRESSE, connecte="false"), (0, []))

    def test_ignore_un_appareil_sans_canal_musique(self):
        self.assertEqual(self.lancer(ADRESSE, uuids="00001108-0000-1000-8000-00805f9b34fb"), (0, []))

    def test_adresse_invalide(self):
        self.assertEqual(self.lancer("abc"), (64, []))


if __name__ == "__main__":
    unittest.main()
