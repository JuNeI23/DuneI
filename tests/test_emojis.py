"""Tests du sélecteur d'émojis de la coque (L2-72).

Rôle : éprouve la logique pure d'emojis.js (recherche, récents, bande, sauts de catégorie), la normalisation commune
d'usage.js face à son jumeau Python, et la mémoire d'usage, dans un vrai Quickshell, par l'IPC de la coque d'essai
coque/Emojis/essai/logique.
Entrées : aucune. Sorties : résultats unittest. Erreurs : échecs de test.
Dépendances : qs (Quickshell ≥ 0.3), tests.test_coque_theme (EssaiCoque), generate_emojis (normaliser),
generated/emojis.json (make generes).
"""
import json
import os
import random
import subprocess
import unittest

from generate_emojis import normaliser
from tests.test_coque_theme import DELAI, QS, ROOT, EssaiCoque

CATALOGUE = json.loads((ROOT / "generated" / "emojis.json").read_text(encoding="utf-8"))


def emoji(c: str, *r: str, g: int = 0) -> dict:
    """Construit un émoji minimal du catalogue.

    Entrées : c, le caractère ; r, le nom puis les mots-clés, déjà normalisés ; g, l'indice de sa catégorie.
    Sortie : le dictionnaire {c, n, m, g, r}. Erreurs : aucune. Dépendances : aucune.
    """
    return {"c": c, "n": r[0], "m": list(r[1:]), "g": g, "r": list(r)}


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class LogiqueTest(EssaiCoque, unittest.TestCase):
    """La logique du sélecteur (emojis.js, usage.js), appelée par l'IPC d'une coque d'essai sans fenêtre."""

    essai = ROOT / "coque" / "Emojis" / "essai" / "logique"
    teintes = ()

    def setUp(self):
        """Lance la coque d'essai de la logique et attend qu'elle soit prête.

        Entrées : aucune. Sortie : aucune ; self.proc tient la coque. Erreurs : échec du test si « essai : prêt »
        n'apparaît pas dans le délai. Dépendances : EssaiCoque.setUp, lancer, attendre.
        """
        super().setUp()
        self.lancer(self.dir)
        self.attendre("essai : prêt")

    def ipc(self, *commande: str) -> str:
        """Appelle une fonction IPC de la cible « essai » et rend sa sortie brute.

        Entrée : commande — nom de la fonction IPC puis ses arguments. Sortie : la sortie standard, rognée.
        Erreurs : CalledProcessError si l'appel IPC échoue. Dépendances : qs, lancer.
        """
        return subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "essai", *commande], check=True,
                              capture_output=True, text=True, timeout=DELAI).stdout.strip()

    def appeler(self, fonction: str, *args):
        """Appelle une fonction d'emojis.js (à défaut d'usage.js) et rend sa valeur décodée.

        Entrées : fonction — nom exporté ; args — ses arguments, transmis en JSON dans {"args": [...]} ; la chaîne
        « @emojis » y désigne le tableau des émojis du catalogue, « @categories » celui de ses catégories.
        Sortie : la valeur retournée, décodée du JSON. Erreurs : échec du test si la fonction lève ;
        CalledProcessError si l'appel IPC échoue. Dépendances : ipc.
        """
        sortie = self.ipc("appeler", fonction, json.dumps({"args": list(args)}))
        self.assertFalse(sortie.startswith("erreur"), sortie)
        return json.loads(sortie)

    def test_normaliser_jumeau(self):
        """Vérifie que normaliser rend en JavaScript exactement ce que rend son jumeau Python, sur 50 textes du catalogue.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler, generate_emojis.
        """
        textes = sorted({t for e in CATALOGUE["emojis"] for t in [e["n"], *e["m"]]})
        for texte in random.Random(72).sample(textes, 47) + ["Cœur", "Ægir", "l’été\u202fà\u00a0Noël"]:
            with self.subTest(texte=texte):
                self.assertEqual(self.appeler("normaliser", texte), normaliser(texte))

    def test_ligatures(self):
        """Vérifie que la ligature œ se déplie. Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion.
        Dépendances : appeler.
        """
        self.assertEqual(self.appeler("normaliser", "Cœur"), "coeur")

    def test_rechercher_coeur(self):
        """Vérifie que « coeur » et « cœur » trouvent la même chose, le cœur rouge parmi les tout premiers résultats.

        🫀 « cœur », nom exact, vient en tête ; suivent, au même palier, les noms qui commencent par « cœur » et les
        émojis qui ont « cœur » pour mot-clé exact, dans l'ordre du catalogue, ❤️ « cœur rouge » compris.
        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler.
        """
        a = [e["c"] for e in self.appeler("rechercher", "@emojis", "coeur", {})]
        b = [e["c"] for e in self.appeler("rechercher", "@emojis", "cœur", {})]
        tete = {e["c"] for e in CATALOGUE["emojis"] if e["r"][0].startswith("coeur") or "coeur" in e["r"][1:]}
        self.assertEqual(a, b)
        self.assertEqual(a[0], "🫀")
        self.assertEqual(set(a[:len(tete)]), tete)
        self.assertIn("❤️", tete)

    def test_nom_exact(self):
        """Vérifie que le nom exact passe devant les noms qui commencent par la saisie, même plus tôt au catalogue.

        🫀 « cœur » vient après une dizaine de « cœur … » au catalogue, 🐈 « chat » après 😺 « chat qui sourit » ; un mot-clé
        exact vaut un palier de moins. Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion.
        Dépendances : appeler, emoji.
        """
        for saisie, attendu in (("cœur", "🫀"), ("coeur rouge", "❤️"), ("chat", "🐈")):
            with self.subTest(saisie=saisie):
                self.assertEqual(self.appeler("rechercher", "@emojis", saisie, {})[0]["c"], attendu)
        self.assertEqual(self.appeler("rang", emoji("🐈", "chat"), "chat"), 5)
        self.assertEqual(self.appeler("rang", emoji("🐅", "tigre", "chat"), "chat"), 4)

    def test_rang_nom_avant_motcle(self):
        """Vérifie qu'un émoji dont le nom commence par la saisie passe devant un émoji qui ne l'a qu'en mot-clé.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler, emoji.
        """
        tigre, chat = emoji("🐅", "tigre", "chat"), emoji("🐈", "chat")
        self.assertEqual(self.appeler("rang", tigre, "cha"), 3)
        self.assertEqual(self.appeler("rang", chat, "cha"), 4)
        self.assertEqual([e["c"] for e in self.appeler("rechercher", [tigre, chat], "cha", {})], ["🐈", "🐅"])

    def test_usage_departage(self):
        """Vérifie qu'à rang égal le plus gros poids d'usage passe devant, et qu'à poids égal l'ordre est gardé.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler, emoji.
        """
        a, b = emoji("🅰", "lune"), emoji("🅱", "lune")
        self.assertEqual([e["c"] for e in self.appeler("rechercher", [a, b], "lune", {"🅱": 2})], ["🅱", "🅰"])
        self.assertEqual([e["c"] for e in self.appeler("rechercher", [a, b], "lune", {})], ["🅰", "🅱"])

    def test_recents_ignore_inconnus(self):
        """Vérifie qu'une clé absente du catalogue n'entre pas dans les récents.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler.
        """
        recents = self.appeler("recents", "@emojis", {"❤️": 3, "🦖x": 9}, 16)
        self.assertEqual([e["c"] for e in recents], ["❤️"])

    def test_recents_seize(self):
        """Vérifie que les récents s'arrêtent à seize, par poids décroissant, sans les poids nuls.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler, emoji.
        """
        emojis = [emoji(f"e{i}", f"n{i}") for i in range(22)]
        poids = {f"e{i}": i + 1 for i in range(20)} | {"e20": 0}
        self.assertEqual([e["c"] for e in self.appeler("recents", emojis, poids, 16)],
                         [f"e{i}" for i in range(19, 3, -1)])

    def test_bande_debuts(self):
        """Vérifie que la bande met les récents en tête, puis le catalogue, avec les débuts de catégorie décalés.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler, emoji.
        """
        emojis = [emoji("a", "a"), emoji("b", "b"), emoji("c", "c", g=1)]
        categories = [{"cle": "x", "debut": 0}, {"cle": "y", "debut": 2}]
        bande = self.appeler("bande", emojis, categories, [emojis[2]])
        self.assertEqual([e["c"] for e in bande["elements"]], ["c", "a", "b", "c"])
        self.assertEqual(bande["debuts"], [{"cle": "recents", "index": 0}, {"cle": "x", "index": 1},
                                           {"cle": "y", "index": 3}])
        self.assertEqual(self.appeler("bande", emojis, categories, [])["debuts"],
                         [{"cle": "x", "index": 0}, {"cle": "y", "index": 2}])

    def test_sauter(self):
        """Vérifie Tab et Maj + Tab entre catégories, bornés sans bouclage, ainsi que categorieA et deplacer.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler.
        """
        debuts = [{"cle": "recents", "index": 0}, {"cle": "x", "index": 3}, {"cle": "y", "index": 10}]
        self.assertEqual(self.appeler("sauter", debuts, 5, 1), 10)
        self.assertEqual(self.appeler("sauter", debuts, 12, 1), 12)
        self.assertEqual(self.appeler("sauter", debuts, 5, -1), 3)
        self.assertEqual(self.appeler("sauter", debuts, 3, -1), 0)
        self.assertEqual(self.appeler("sauter", debuts, 0, -1), 0)
        self.assertEqual([self.appeler("categorieA", debuts, i) for i in (0, 2, 3, 11)], ["recents", "recents", "x", "y"])
        self.assertEqual([self.appeler("deplacer", 0, -1, 5), self.appeler("deplacer", 4, 1, 5),
                          self.appeler("deplacer", 2, 1, 5), self.appeler("deplacer", 0, 1, 0)], [0, 4, 3, -1])

    def test_memoire(self):
        """Vérifie que la mémoire d'usage note un émoji par son caractère dans emojis.json de l'essai.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion ; CalledProcessError si l'IPC échoue.
        Dépendances : ipc, DUNEI_ETAT_DIR (self.dir).
        """
        self.ipc("noter", "😀")
        self.ipc("noter", "😀")
        self.assertEqual(json.loads((self.dir / "emojis.json").read_text())["😀"]["n"], 2)


if __name__ == "__main__":
    unittest.main()
