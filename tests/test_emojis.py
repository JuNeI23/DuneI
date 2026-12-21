"""Tests du sélecteur d'émojis de la coque (L2-72).

Rôle : éprouve la logique pure d'emojis.js (recherche, récents, bande, sauts de catégorie, défilement), la
normalisation commune d'usage.js face à son jumeau Python, et la mémoire d'usage, dans un vrai Quickshell, par l'IPC de
la coque d'essai coque/Emojis/essai/logique ; puis le module Emojis, monté par sa vraie ouvreuse (OuvreuseEmojis) sur
deux presqu'îles d'essai de la coque coque/Emojis/essai, sous la plateforme offscreen (rien à l'écran), à côté d'une
vraie ouvreuse de la galerie.
Entrées : aucune. Sorties : résultats unittest. Erreurs : échecs de test.
Dépendances : qs (Quickshell ≥ 0.3), tests.test_coque_theme (EssaiCoque), generate_emojis (normaliser),
generated/emojis.json (make generes).
"""
import json
import os
import subprocess
import time
import unittest
from pathlib import Path

from generate_emojis import normaliser
from tests.test_coque_theme import DELAI, QS, ROOT, EssaiCoque

ESSAI = ROOT / "coque" / "Emojis" / "essai"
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
        """Vérifie que normaliser rend en JavaScript exactement ce que rend son jumeau Python, sur tous les noms et
        mots-clés du catalogue (par tranches de 300 émojis, une réponse IPC trop longue étant coupée) puis sur quelques
        textes choisis (ligatures, espaces insécables, sélecteur de variante).

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : ipc, appeler, generate_emojis.
        """
        emojis = CATALOGUE["emojis"]
        js = [r for d in range(0, len(emojis), 300) for r in json.loads(self.ipc("normaliserCatalogue", str(d), "300"))]
        self.assertEqual(len(js), len(emojis))
        ecarts = {t: v for e, r in zip(emojis, js)
                  for t, v in zip([e["n"], *e["m"]], r, strict=True) if v != normaliser(t)}
        self.assertEqual(ecarts, {})
        for texte in ["Cœur", "Ægir", "l’été\u202fà\u00a0Noël", "❤\ufe0f cœur"]:
            with self.subTest(texte=texte):
                self.assertEqual(self.appeler("normaliser", texte), normaliser(texte))

    def test_ligatures(self):
        """Vérifie que la ligature œ se déplie. Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion.
        Dépendances : appeler.
        """
        self.assertEqual(self.appeler("normaliser", "Cœur"), "coeur")

    def test_rechercher_coeur(self):
        """Vérifie que « coeur » et « cœur » trouvent la même chose, les noms en « cœur » avant tout mot-clé.

        🫀 « cœur », nom exact, vient en tête ; suivent tous les émojis dont le nom commence par « cœur » (rang 8), avant
        ceux qui n'ont « cœur » qu'en mot-clé, même exact (rang 7). Entrées : aucune. Sortie : aucune.
        Erreurs : échec d'assertion. Dépendances : appeler.
        """
        a = [e["c"] for e in self.appeler("rechercher", "@emojis", "coeur", {})]
        b = [e["c"] for e in self.appeler("rechercher", "@emojis", "cœur", {})]
        noms = {e["c"] for e in CATALOGUE["emojis"] if e["r"][0].startswith("coeur")}
        self.assertEqual(a, b)
        self.assertEqual(a[0], "🫀")
        self.assertEqual(set(a[:len(noms)]), noms)
        self.assertIn("❤️", noms)

    def test_nom_exact(self):
        """Vérifie que le nom exact passe devant les noms qui commencent par la saisie, même plus tôt au catalogue.

        🫀 « cœur » vient après une dizaine de « cœur … » au catalogue, 🐈 « chat » après 😺 « chat qui sourit » ; un mot-clé
        exact (rang 7) ne rejoint pas un nom exact (rang 10). Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion.
        Dépendances : appeler, emoji.
        """
        for saisie, attendu in (("cœur", "🫀"), ("coeur rouge", "❤️"), ("chat", "🐈")):
            with self.subTest(saisie=saisie):
                self.assertEqual(self.appeler("rechercher", "@emojis", saisie, {})[0]["c"], attendu)
        self.assertEqual(self.appeler("rang", emoji("🐈", "chat"), "chat"), 10)
        self.assertEqual(self.appeler("rang", emoji("🐅", "tigre", "chat"), "chat"), 7)

    def test_rang_nom_avant_motcle(self):
        """Vérifie qu'un émoji dont le nom commence par la saisie passe devant un émoji qui ne l'a qu'en mot-clé.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler, emoji.
        """
        tigre, chat = emoji("🐅", "tigre", "chat"), emoji("🐈", "chat")
        self.assertEqual(self.appeler("rang", tigre, "cha"), 5)
        self.assertEqual(self.appeler("rang", chat, "cha"), 8)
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

    def test_defilement(self):
        """Vérifie la position de la bande : un pas de marge garde le curseur visible aux flèches, un saut met la
        cible au bord gauche, et la position reste dans [0, n × pas − largeur].

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler.
        """
        # pas 40, largeur 400 (dix emplacements), 100 éléments : position maximale 3 600.
        self.assertEqual(self.appeler("defilement", 0, 5, 40, 400, 100, False), 0)
        self.assertEqual(self.appeler("defilement", 0, 9, 40, 400, 100, False), 40)
        self.assertEqual(self.appeler("defilement", 400, 10, 40, 400, 100, False), 360)
        self.assertEqual(self.appeler("defilement", 400, 0, 40, 400, 100, False), 0)
        self.assertEqual(self.appeler("defilement", 0, 50, 40, 400, 100, True), 2000)
        self.assertEqual(self.appeler("defilement", 0, 99, 40, 400, 100, True), 3600)
        self.assertEqual(self.appeler("defilement", 900, 3, 40, 400, 5, False), 0)
        self.assertEqual(self.appeler("defilement", 120, -1, 40, 400, 0, False), 0)

    def test_memoire(self):
        """Vérifie que la mémoire d'usage note un émoji par son caractère dans emojis.json de l'essai.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion ; CalledProcessError si l'IPC échoue.
        Dépendances : ipc, DUNEI_ETAT_DIR (self.dir).
        """
        self.ipc("noter", "😀")
        self.ipc("noter", "😀")
        self.assertEqual(json.loads((self.dir / "emojis.json").read_text())["😀"]["n"], 2)


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class EssaiModule(EssaiCoque):
    """Base des tests du module : coque d'essai coque/Emojis/essai sous la plateforme offscreen, deux presqu'îles
    d'essai (écrans « A » et « B », l'écran actif étant « B »), l'ouvreuse des émojis pilotée par sa vraie cible IPC
    « emojis », wl-copy remplacé par un script qui ajoute chaque argument reçu, suivi d'un octet nul, à un fichier.
    Attribut de classe : delai, délai d'abandon en millisecondes écrit dans les jetons de l'essai (None : celui des
    jetons)."""

    essai = ESSAI
    teintes = (55,)
    environnement = {"QT_QPA_PLATFORM": "offscreen"}
    delai = None

    def setUp(self):
        """Pose jetons et catalogue, écrit le faux wl-copy, lance la coque d'essai et attend le catalogue lu.

        Entrées : aucune. Sortie : aucune ; self.copies est le fichier du faux wl-copy. Erreurs : échec du test si la
        coque ou le catalogue ne sont pas prêts dans le délai. Dépendances : EssaiCoque, installer, lancer, regler.
        """
        super().setUp()
        self.installer(55)
        if self.delai is not None:
            jetons = json.loads((self.dir / "coque-tokens.json").read_text(encoding="utf-8"))
            jetons["emojis"]["delai"] = self.delai
            (self.dir / "coque-tokens.json").write_text(json.dumps(jetons), encoding="utf-8")
        self.copies = Path(self.tmp.name) / "copies.bin"
        self.script = Path(self.tmp.name) / "wl-copy.sh"
        self.script.write_text(f"#!/bin/sh\nprintf '%s\\0' \"$1\" >> '{self.copies}'\n", encoding="utf-8")
        self.script.chmod(0o755)
        self.addCleanup(self.arreter)
        self.lancer(self.dir)
        self.attendre("Theme : chargé, teinte 55")
        self.attendre("essai : prêt")
        self.regler()
        self.sonder(lambda: self.json("catalogue")["pret"], "catalogue lu")

    def appeler(self, *commande, cible: str = "emojis-essai") -> str:
        """Appelle une fonction IPC de la coque d'essai et rend sa valeur, sans espaces de fin.

        Entrées : commande — fonction puis arguments (booléens en true/false) ; cible — « emojis-essai » (défaut) ou
        « emojis », la vraie cible de l'ouvreuse. Sortie : texte rendu. Erreurs : CalledProcessError si l'appel
        échoue. Dépendances : qs, lancer.
        """
        args = [str(a).lower() if isinstance(a, bool) else str(a) for a in commande]
        return subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", cible, *args], check=True,
                              capture_output=True, text=True, timeout=DELAI).stdout.strip()

    def json(self, *commande, cible: str = "emojis-essai"):
        """Comme appeler, mais décode le JSON rendu. Sortie : valeur Python. Erreurs : celles d'appeler et de json."""
        return json.loads(self.appeler(*commande, cible=cible))

    def regler(self, plein: bool = False) -> None:
        """Règle l'écran actif (« B »), le plein écran simulé et la commande de copie (le faux wl-copy).
        Entrée : plein. Sortie : aucune. Erreurs : celles d'appeler. Dépendances : appeler, script."""
        self.appeler("regler", "B", plein, str(self.script))

    def basculer(self) -> None:
        """Appelle basculer() par la vraie cible IPC « emojis ». Erreurs : CalledProcessError."""
        self.appeler("basculer", cible="emojis")

    def sonder(self, condition, quoi: str):
        """Attend qu'une condition devienne vraie, réévaluée toutes les 50 ms.

        Entrées : condition, fonction sans argument ; quoi, description pour l'échec. Sortie : la dernière valeur de
        la condition. Erreurs : échec du test au délai DELAI dépassé, avec le journal. Dépendances : time.
        """
        fin = time.monotonic() + DELAI
        while time.monotonic() < fin:
            valeur = condition()
            if valeur:
                return valeur
            time.sleep(0.05)
        self.fail(f"{quoi} : délai dépassé\n{self.journal()}")

    def presquile(self, nom: str = "B") -> dict:
        """La presqu'île d'essai d'un écran. Sortie : {nom, module (« emojis », « galerie » ou « bureaux »), phase}."""
        return next(p for p in self.json("presquiles") if p["nom"] == nom)

    def attendre_module(self, module: str, nom: str = "B") -> dict:
        """Attend qu'une presqu'île porte un module au repos. Entrées : module ; nom, l'écran.
        Sortie : la presqu'île. Erreurs : échec du test au délai dépassé. Dépendances : presquile, sonder."""
        return self.sonder(lambda: (p := self.presquile(nom))["module"] == module and p["phase"] == "repos" and p,
                           f"{module} au repos sur {nom}")

    def ouvrir(self) -> dict:
        """Ouvre le sélecteur et attend qu'il soit au repos. Sortie : l'état du module (voir module)."""
        self.basculer()
        self.attendre_module("emojis")
        return self.module()

    def module(self) -> dict:
        """Photographie du module monté (voir l'IPC module de la coque d'essai), None s'il n'y en a pas."""
        return self.json("module")

    def copies_recues(self) -> list[str]:
        """Arguments reçus par le faux wl-copy, dans l'ordre. Sortie : liste de textes décodés en UTF-8."""
        if not self.copies.exists():
            return []
        return [c.decode("utf-8") for c in self.copies.read_bytes().split(b"\0")[:-1]]


class ModuleTest(EssaiModule, unittest.TestCase):
    """Le module Emojis dans sa presqu'île : ouverture, clavier, recherche, copie, usage et remplacement."""

    def test_ouvrir_fermer(self):
        """Basculer ouvre puis referme ; Échap et un clic hors de l'encoche (levée de la prise du clavier, simulée)
        referment aussi, sans rien copier."""
        self.ouvrir()
        e = self.json("etat", cible="emojis")
        self.assertEqual((e["ouvert"], e["montee"], e["focus"], e["copie"]), (True, True, True, ""))
        self.assertEqual(self.presquile("A")["module"], "bureaux")
        self.basculer()
        self.attendre_module("bureaux")
        self.assertFalse(self.json("etat", cible="emojis")["ouvert"])
        self.ouvrir()
        self.appeler("cle", "echap")
        self.attendre_module("bureaux")
        self.ouvrir()
        self.appeler("dehors")
        self.attendre_module("bureaux")
        e = self.json("etat", cible="emojis")
        self.assertEqual((e["ouvert"], e["montee"]), (False, False))
        self.assertIsNone(self.json("popover"))
        self.assertEqual(self.copies_recues(), [])

    def test_plein_ecran_muet(self):
        """En plein écran, rien ne s'ouvre ; un plein écran qui commence referme le sélecteur."""
        self.regler(plein=True)
        self.basculer()
        time.sleep(0.5)
        self.assertFalse(self.json("etat", cible="emojis")["ouvert"])
        self.assertEqual([(p["module"], p["phase"]) for p in self.json("presquiles")], [("bureaux", "repos")] * 2)
        self.regler()
        self.ouvrir()
        self.regler(plein=True)
        self.assertFalse(self.json("etat", cible="emojis")["ouvert"])
        self.attendre_module("bureaux")

    def test_frappe_sans_clic(self):
        """De vraies touches tapées sans clic remplissent le champ ; le curseur part sur le premier résultat."""
        self.ouvrir()
        self.appeler("taper", "coeur")
        m = self.sonder(lambda: (m := self.module())["saisie"] == "coeur" and m, "saisie « coeur »")
        self.assertEqual(m["index"], 0)
        self.assertTrue(any("coeur" in t for t in m["premiers"][0]["r"]), m["premiers"][0])
        self.assertEqual(self.json("etat", cible="emojis")["saisie"], "coeur")

    def test_saisie_sans_resultat(self):
        """Une saisie sans résultat vide la bande, annonce « Aucun émoji », et Entrée ne copie rien."""
        self.ouvrir()
        self.appeler("taper", "zzzz")
        m = self.sonder(lambda: (m := self.module())["saisie"] == "zzzz" and m, "saisie « zzzz »")
        self.assertEqual((m["nombre"], m["index"], m["libelle"]), (0, -1, "Aucun émoji"))
        self.appeler("cle", "entree")
        time.sleep(0.3)
        self.assertEqual(self.module()["copie"], "")
        self.assertTrue(self.json("etat", cible="emojis")["ouvert"])
        self.assertEqual(self.copies_recues(), [])

    def test_fleches_tab(self):
        """Les flèches déplacent le curseur ; Tab et Maj + Tab sautent d'une catégorie à l'autre."""
        m = self.ouvrir()
        self.assertEqual(m["index"], 0)
        for _ in range(3):
            self.appeler("cle", "droite")
        self.assertEqual(self.module()["index"], 3)
        self.appeler("cle", "tab")
        m = self.module()
        self.assertEqual(m["index"], m["debuts"][1]["index"])
        self.assertEqual(m["categorie"], m["debuts"][1]["cle"])
        self.appeler("cle", "majtab")
        m = self.module()
        self.assertEqual(m["index"], m["debuts"][0]["index"])
        self.appeler("cle", "gauche")
        self.assertEqual(self.module()["index"], 0)

    def test_tab_sans_cible_immobile(self):
        """Maj + Tab au début de la bande et Tab dans la dernière catégorie ne bougent ni le curseur ni la bande."""
        m = self.ouvrir()
        self.appeler("cle", "majtab")
        self.assertEqual((self.module()["index"], self.module()["defil"]), (0, m["defil"]))
        while (m := self.module())["index"] != m["debuts"][-1]["index"]:
            self.appeler("cle", "tab")
        for _ in range(3):
            self.appeler("cle", "droite")
        m = self.module()
        self.appeler("cle", "tab")
        n = self.module()
        self.assertEqual((n["index"], n["defil"]), (m["index"], m["defil"]))

    def test_molette_deplace_le_curseur(self):
        """De vrais crans de molette, sur la ligne du haut comme sur la bande, déplacent le curseur d'un pas par cran,
        et la bande le suit comme aux flèches : il reste visible."""
        m = self.ouvrir()
        for _ in range(3):
            self.appeler("molette", m["largeur"] / 2, 20, -120)
        self.assertEqual(self.module()["index"], 3)
        for _ in range(30):
            self.appeler("molette", m["largeur"] / 2, 20, -120)
        m = self.module()
        self.assertEqual(m["index"], 33)
        x = m["index"] * m["pas"] - m["defil"]
        self.assertTrue(0 <= x <= m["largeurBande"] - m["pas"], m)
        self.appeler("molette", 100, m["hauteur"] - 20, 120)
        self.assertEqual(self.module()["index"], 32)

    def test_copie_multipoints(self):
        """Un émoji de plusieurs points de code (sélecteur de variante, ZWJ, drapeau) arrive intact à wl-copy, puis
        « Copié » tient et la presqu'île revient aux bureaux."""
        for c in ("❤️", "👨\u200d👩\u200d👧", "🇫🇷"):
            with self.subTest(c=c):
                self.ouvrir()
                self.appeler("valider", c)
                self.assertEqual(self.json("etat", cible="emojis")["copie"], c)
                self.attendre_module("bureaux")
        self.assertEqual(self.copies_recues(), ["❤️", "👨\u200d👩\u200d👧", "🇫🇷"])

    def test_apres_validation_inerte(self):
        """Après la validation, ni touche ni seconde validation n'agissent : une seule copie."""
        self.ouvrir()
        self.appeler("valider", "🦊")
        self.appeler("cle", "droite")
        self.appeler("valider", "🐺")
        self.appeler("cle", "echap")
        m = self.module()
        self.assertEqual(m["copie"], "🦊")
        self.attendre_module("bureaux")
        self.assertEqual(self.copies_recues(), ["🦊"])

    def test_copie_note_usage(self):
        """Une copie compte un usage : l'émoji a un poids et ouvre la bande des récents à la réouverture."""
        self.ouvrir()
        self.appeler("valider", "🦊")
        self.attendre_module("bureaux")
        self.assertGreater(self.json("poids").get("🦊", 0), 0)
        m = self.ouvrir()
        self.assertEqual(m["premiers"][0]["c"], "🦊")
        self.assertEqual(m["debuts"][0], {"cle": "recents", "index": 0})
        self.assertEqual(m["categorie"], "recents")

    def test_catalogue_absent(self):
        """Sans catalogue, le module le dit, se referme normalement, sans avertissement QML."""
        self.appeler("cheminCatalogue", "")
        self.sonder(lambda: self.json("catalogue")["absent"], "catalogue absent")
        m = self.ouvrir()
        self.assertEqual((m["nombre"], m["libelle"]), (0, "Catalogue d'émojis absent"))
        self.appeler("cle", "echap")
        self.attendre_module("bureaux")
        for motif in ("TypeError", "ReferenceError", "Error:", "WARN qml", "WARN scene"):
            self.assertNotIn(motif, self.journal())

    def test_hauteur_egale_galerie(self):
        """Le sélecteur a la hauteur du module de la galerie : la réserve de la surface ne change pas."""
        m = self.ouvrir()
        hauteur = self.json("hauteurGalerie")
        self.assertGreater(hauteur, 0)
        self.assertEqual(m["hauteur"], hauteur)
        self.assertEqual(m["largeur"], self.json("jeton", "largeur"))

    def test_remplacement_sans_saut(self):
        """La galerie et le sélecteur se remplacent l'un l'autre d'un seul changement de module, sans repasser par
        les bureaux ; le remplacé se retrouve fermé et hors du registre Overlays (repris de test_galerie)."""
        self.ouvrir()
        debut = len(self.json("modules"))
        self.appeler("basculerGalerie")
        self.attendre_module("galerie")
        e = self.json("etat", cible="emojis")
        self.assertEqual((e["ouvert"], self.json("popover")), (False, "galerie"))
        self.assertEqual(self.json("modules")[debut:], [{"nom": "B", "module": "galerie"}])
        debut = len(self.json("modules"))
        self.ouvrir()
        e = self.json("etat", cible="emojis")
        self.assertEqual((e["ouvert"], e["focus"], self.json("popover")), (True, True, "emojis"))
        self.assertEqual(self.json("modules")[debut:], [{"nom": "B", "module": "emojis"}])


class DelaiTest(EssaiModule, unittest.TestCase):
    """Le délai d'abandon, ramené à 3 s dans les jetons de l'essai."""

    delai = 3000

    def test_delai_relance(self):
        """Une touche avant l'échéance repousse l'abandon ; sans geste, le sélecteur se referme sans rien copier.
        La touche part au plus 1,7 s après l'entrée (attente du repos et appels IPC compris), le contrôle 2 s après
        elle : plus de 3 s après l'entrée, moins de 3 s après la touche."""
        self.ouvrir()
        time.sleep(1.0)
        self.appeler("cle", "droite")
        time.sleep(2.0)
        self.assertTrue(self.json("etat", cible="emojis")["ouvert"], "une touche n'a pas relancé le délai")
        self.attendre_module("bureaux")
        self.assertEqual(self.copies_recues(), [])


if __name__ == "__main__":
    unittest.main()
