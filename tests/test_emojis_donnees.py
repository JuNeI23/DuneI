"""Tests du catalogue d'émojis : sources épinglées et generated/emojis.json (L2-72)."""

import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path

import emojis
import generate_emojis
from generate_emojis import generer, normaliser

RACINE = Path(__file__).resolve().parent.parent
TABLE = {"version": "0.1.0", "emoji_max": 18.0,
         "categories": {"smileys-emotion": "icone-a", "animals-nature": "icone-b"}}
MESSAGES = {"groups": [{"key": "component", "message": "composant", "order": 2},
                       {"key": "smileys-emotion", "message": "visages et émotions", "order": 0},
                       {"key": "animals-nature", "message": "animaux et nature", "order": 3}]}


def reel() -> dict:
    """Catalogue généré depuis les sources versionnées. Entrées : aucune. Sortie : dict. Erreurs : OSError."""
    lire = lambda n: json.loads((RACINE / "emojis/sources" / f"{n}.json").read_text(encoding="utf-8"))
    return generer(TABLE_REELLE(), lire("donnees"), lire("messages"))


def TABLE_REELLE() -> dict:
    """Table réelle. Entrées : aucune. Sortie : dict. Erreurs : OSError. Dépendances : generate_emojis."""
    return generate_emojis.table(RACINE)


class EmojisTest(unittest.TestCase):
    def test_normaliser(self):
        self.assertEqual(normaliser("Cœur"), "coeur")
        self.assertEqual(normaliser("ŒIL"), "oeil")
        self.assertEqual(normaliser("ex\u202faequo"), "ex aequo")
        self.assertEqual(normaliser("aujourd’hui"), "aujourd'hui")
        self.assertEqual(normaliser("Éléphant"), "elephant")

    def test_filtre(self):
        donnees = [
            {"label": "visage", "hexcode": "1", "tags": ["rire"], "emoji": "😀", "order": 1, "group": 0, "version": 1.0},
            {"label": "teinte", "hexcode": "2", "tags": [], "emoji": "🏻", "order": 2, "group": 2, "version": 1.0},
            {"label": "sans groupe", "hexcode": "3", "tags": [], "emoji": "?", "order": 3, "version": 1.0},
            {"label": "futur", "hexcode": "4", "tags": [], "emoji": "!", "order": 4, "group": 0, "version": 19.0},
            {"label": "chien", "hexcode": "5", "tags": [], "emoji": "🐶", "order": 5, "group": 3, "version": 1.0,
             "skins": [{"emoji": "x"}]},
        ]
        messages = {"groups": [{"key": "smileys-emotion", "message": "visages", "order": 0},
                               {"key": "component", "message": "composant", "order": 2},
                               {"key": "animals-nature", "message": "animaux", "order": 3}]}
        genere = generer(TABLE, donnees, messages)
        self.assertEqual([e["c"] for e in genere["emojis"]], ["😀", "🐶"])
        self.assertEqual([c["cle"] for c in genere["categories"]], ["smileys-emotion", "animals-nature"])
        self.assertEqual([c["debut"] for c in genere["categories"]], [0, 1])
        self.assertEqual(genere["categories"][0]["nom"], "Visages")
        self.assertEqual(genere["categories"][0]["icone"], "icone-a")
        self.assertEqual(genere["emojis"][0]["r"], ["visage", "rire"])
        self.assertEqual(list(genere)[0], "_generated")

    def test_genere_reel(self):
        genere = reel()
        self.assertEqual(len(genere["emojis"]), 1923)
        self.assertEqual([c["cle"] for c in genere["categories"]][0], "smileys-emotion")
        self.assertNotIn("component", [c["cle"] for c in genere["categories"]])
        self.assertIn("coeur", " ".join(next(e for e in genere["emojis"] if e["c"] == "❤️")["r"]))

    def test_genere_a_jour(self):
        attendu = generate_emojis.serialiser(reel())
        self.assertEqual((RACINE / "generated/emojis.json").read_text(encoding="utf-8"), attendu)

    def test_somme_refusee(self):
        with self.assertRaises(ValueError):
            emojis.verifier(b"abc", "0" * 64)

    @unittest.skipUnless(shutil.which("fc-query"), "fc-query absent")
    def test_police_couvre(self):
        trouve = subprocess.run(["fc-list", "Noto Color Emoji", "file"], capture_output=True, text=True).stdout
        if not trouve.strip():
            self.skipTest("Noto Color Emoji absente")
        fichier = trouve.split(":")[0]
        sortie = subprocess.run(["fc-query", "--format", "%{charset}", fichier], capture_output=True, text=True).stdout
        couverts = set()
        for plage in sortie.split():
            a, _, b = plage.partition("-")
            couverts.update(range(int(a, 16), int(b or a, 16) + 1))
        manquants = {c for e in reel()["emojis"] for c in e["c"]
                     if ord(c) not in couverts and ord(c) not in (0x200D, 0xFE0F)}
        self.assertEqual(manquants, set())


if __name__ == "__main__":
    unittest.main()
