"""Tests du lanceur d'applications de la coque (L2-16).

Rôle : éprouve la logique pure de lanceur.js (recherche floue, actions visées, classement) dans un vrai Quickshell,
par l'IPC de la coque d'essai coque/Lanceur/essai/logique.
Entrées : aucune. Sorties : résultats unittest. Erreurs : échecs de test.
Dépendances : qs (Quickshell ≥ 0.3), tests.test_coque_theme (EssaiCoque).
"""
import json
import os
import re
import shutil
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

from tests.test_coque_theme import DELAI, QS, ROOT, EssaiCoque


def res(cle: str, genre: str, pertinence: int, retrait: bool = False, app: str = "") -> dict:
    """Construit un résultat minimal du lanceur.

    Entrées : cle, genre, pertinence ; retrait, vrai pour une fenêtre rangée ; app, clé de son application.
    Sortie : le dictionnaire du résultat, titré par sa clé. Erreurs : aucune. Dépendances : aucune.
    """
    return {"cle": cle, "genre": genre, "titre": cle, "pertinence": pertinence, "retrait": retrait, "app": app}


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class LogiqueTest(EssaiCoque, unittest.TestCase):
    """La logique du lanceur (lanceur.js), appelée par l'IPC d'une coque d'essai sans fenêtre."""

    essai = ROOT / "coque" / "Lanceur" / "essai" / "logique"
    teintes = ()

    def setUp(self):
        """Lance la coque d'essai de la logique et attend qu'elle soit prête.

        Entrées : aucune. Sortie : aucune ; self.proc tient la coque. Erreurs : échec du test si « essai : prêt »
        n'apparaît pas dans le délai. Dépendances : EssaiCoque.setUp, lancer, attendre.
        """
        super().setUp()
        self.lancer(self.dir)
        self.attendre("essai : prêt")

    def appeler(self, fonction: str, *args):
        """Appelle une fonction de lanceur.js et rend sa valeur décodée.

        Entrées : fonction — nom exporté par lanceur.js ; args — ses arguments, transmis en JSON dans
        {"args": [...]}. Sortie : la valeur retournée, décodée du JSON. Erreurs : échec du test si la fonction lève ;
        CalledProcessError si l'appel IPC échoue. Dépendances : qs, lancer.
        """
        sortie = subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "essai", "appeler", fonction,
                                 json.dumps({"args": list(args)})], check=True, capture_output=True, text=True,
                                timeout=DELAI).stdout.strip()
        self.assertFalse(sortie.startswith("erreur"), sortie)
        return json.loads(sortie)

    def test_score_ordre(self):
        """Vérifie l'ordre des scores (début, mot, sous-chaîne, lettres dans l'ordre), l'oubli des accents et la recherche floue.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler.
        """
        self.assertEqual([self.appeler("score", t, "fire") for t in
                          ("Firefox", "Mozilla Firefox", "Campfire", "Ferme")], [4, 3, 2, 0])
        self.assertEqual(self.appeler("score", "Paramètres", "parametres"), 4)   # accents ignorés
        self.assertEqual(self.appeler("score", "LibreOffice Writer", "lowr"), 1)

    def test_action_visee(self):
        """Vérifie qu'une action est visée par son nom ou par application puis action, mais pas par l'application seule.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler.
        """
        self.assertTrue(self.appeler("actionVisee", "Firefox", "Nouvelle fenêtre privée", "privée"))
        self.assertTrue(self.appeler("actionVisee", "Firefox", "Nouvelle fenêtre privée", "fire priv"))
        self.assertFalse(self.appeler("actionVisee", "Firefox", "Nouvelle fenêtre privée", "fire"))

    def test_classer_application_puis_fenetres(self):
        """Vérifie le classement : calcul, application suivie de ses fenêtres par titre (leur poids
        ne compte pas, L2-74 c), puis commandes.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler.
        """
        r = [res("fen:2", "fenetre", 3, retrait=True, app="app:ff"), res("app:kit", "application", 4),
             res("app:ff", "application", 4), res("cmd:x", "commande", 4), res("calc", "calcul", 0),
             res("fen:1", "fenetre", 3, retrait=True, app="app:ff")]
        cles = [x["cle"] for x in self.appeler("classer", r, {"app:ff": 9, "fen:1": 1, "fen:2": 5})]
        self.assertEqual(cles, ["calc", "app:ff", "fen:1", "fen:2", "app:kit", "cmd:x"])

    def test_suivre(self):
        """Vérifie que la sélection suit la clé du résultat, garde sa place bornée quand il a disparu, et revient en
        tête pour un calcul.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler.
        """
        for cles, cle, index, calcul, attendu in (
                (["a", "b", "c"], "c", 1, False, 2), (["x", "a", "b"], "a", 0, False, 1),
                (["a", "b"], "z", 1, False, 1), (["a"], "z", 5, False, 0), ([], "a", 2, False, 0),
                (["calc", "a"], "a", 0, True, 0), (["a", "b"], "", 1, False, 1)):
            with self.subTest(cles=cles, cle=cle, index=index, calcul=calcul):
                self.assertEqual(self.appeler("suivre", cles, cle, index, calcul), attendu)

    def test_noter_et_poids(self):
        """Vérifie que deux notes du jour pèsent 2 et qu'une note vieille de quatorze jours pèse 0,5.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler.
        """
        jour = 86400000
        u = self.appeler("noter", {}, "a", 100 * jour)
        u = self.appeler("noter", u, "a", 100 * jour)
        self.assertEqual(u["a"], {"n": 2, "dernier": 100 * jour})
        self.assertEqual(self.appeler("poids", u, 100 * jour), {"a": 2})
        self.assertEqual(self.appeler("noter", u, "fen:0xa1", 100 * jour), u)
        self.assertAlmostEqual(self.appeler("poids", {"b": {"n": 1, "dernier": 86 * jour}}, 100 * jour)["b"], 0.5)

    def test_frequentes_completees(self):
        """Vérifie qu'un poids vide laisse les rôles en tête, puis les autres applications par titre, six au plus.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler.
        """
        apps = [{"cle": f"app:{c}", "titre": t} for c, t in
                (("dol", "Dolphin"), ("ff", "Firefox"), ("kit", "Kitty"), ("a", "Alpha"), ("b", "Bravo"),
                 ("c", "Charlie"), ("d", "Delta"))]
        self.assertEqual(self.appeler("frequentes", apps, {}, ["app:ff", "app:kit", "app:dol"], 6),
                         ["app:ff", "app:kit", "app:dol", "app:a", "app:b", "app:c"])
        self.assertEqual(self.appeler("frequentes", apps, {"app:d": 3, "app:a": 1}, ["app:ff"], 3),
                         ["app:d", "app:a", "app:ff"])

    def test_lire_roles(self):
        """Vérifie que les rôles demandés sont lus par leur nom, dans l'ordre demandé, par leur premier mot, et que les
        rôles à variantes ou absents sont sautés.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler, config/hypr/donnees/roles.lua.
        """
        texte = (ROOT / "config" / "hypr" / "donnees" / "roles.lua").read_text()
        self.assertEqual(self.appeler("lireRoles", texte, ["navigateur", "terminal", "fichiers"]),
                         ["firefox", "kitty", "dolphin"])
        self.assertEqual(self.appeler("lireRoles", texte, ["capture", "inconnu", "lanceur"]), ["qs"])
        self.assertEqual(self.appeler("lireRoles", "", ["terminal"]), [])

    def test_role_lanceur(self):
        """Vérifie que le rôle « lanceur » de roles.lua appelle l'IPC de la coque, et non plus wofi.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : config/hypr/donnees/roles.lua.
        """
        texte = (ROOT / "config" / "hypr" / "donnees" / "roles.lua").read_text()
        self.assertRegex(texte, r'lanceur\s*=\s*"qs ipc -c dunei call lanceur basculer"')
        self.assertNotIn("wofi", texte)

    def test_usage_corrompu(self):
        """Vérifie que tout relevé qui n'est pas un objet valide est ramené à vide, et les entrées invalides écartées.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler.
        """
        for brut in ("x", [1], {"a": {"n": -1}}, None):
            self.assertEqual(self.appeler("assainir", brut), {})
        self.assertEqual(self.appeler("assainir", {"a": {"n": 2, "dernier": 5}, "b": {"n": 1.5, "dernier": 5},
                                                   "fen:0xa1": {"n": 3, "dernier": 5}}),
                         {"a": {"n": 2, "dernier": 5}})

    def test_deplacer_accueil(self):
        """Vérifie les déplacements de l'accueil : bornes sans bouclage, passage aux puces et retour.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler.
        """
        dispo = {"medaillons": 6, "puces": 4, "lignes": 0, "vignettes": 0, "boutons": 0}
        med = {"zone": "medaillons", "rang": 0, "index": 0}
        self.assertEqual(self.appeler("deplacer", med, "left", dispo)["index"], 0)
        self.assertEqual(self.appeler("deplacer", med, "right", dispo)["index"], 1)
        self.assertEqual(self.appeler("deplacer", med, "down", dispo)["zone"], "puces")
        puce = {"zone": "puces", "rang": 0, "index": 3}
        self.assertEqual(self.appeler("deplacer", puce, "right", dispo)["index"], 3)
        self.assertEqual(self.appeler("deplacer", puce, "up", dispo), {"zone": "medaillons", "rang": 0, "index": 3})
        self.assertEqual(self.appeler("deplacer", med, "down", {**dispo, "puces": 0}), med)

    def test_deplacer_liste_et_apercu(self):
        """Vérifie la liste (bornes, ctrl+j/k), l'entrée dans l'aperçu par tab comme par →, sur le premier bouton, et le
        retour par échap, shift+tab ou ← au bord, à la même ligne.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler.
        """
        dispo = {"medaillons": 0, "puces": 0, "lignes": 5, "vignettes": 2, "boutons": 3}
        liste = {"zone": "liste", "rang": 2, "index": 2}
        self.assertEqual(self.appeler("deplacer", liste, "ctrl+j", dispo)["index"], 3)
        self.assertEqual(self.appeler("deplacer", {**liste, "index": 4, "rang": 4}, "down", dispo)["index"], 4)
        self.assertEqual(self.appeler("deplacer", {**liste, "index": 0, "rang": 0}, "ctrl+k", dispo)["index"], 0)
        self.assertEqual(self.appeler("deplacer", liste, "escape", dispo), liste)
        decalee = {"zone": "liste", "rang": 1, "index": 3}   # rang et index distincts : rien ne doit être recalé
        for touche in ("escape", "left", "inconnue"):
            self.assertEqual(self.appeler("deplacer", decalee, touche, dispo), decalee)
        bouton = {"zone": "apercu", "rang": 2, "index": 0, "rangee": "boutons"}
        for touche in ("tab", "right", "→"):
            self.assertEqual(self.appeler("deplacer", liste, touche, dispo), bouton)
        sans_bouton = {**dispo, "boutons": 0}
        self.assertEqual(self.appeler("deplacer", liste, "tab", sans_bouton), {**bouton, "rangee": "vignettes"})
        self.assertEqual(self.appeler("deplacer", liste, "right", {**dispo, "boutons": 0, "vignettes": 0}), liste)
        ap = self.appeler("deplacer", bouton, "right", dispo)
        self.assertEqual(ap, {**bouton, "index": 1})
        for touche in ("escape", "shift+tab"):
            self.assertEqual(self.appeler("deplacer", ap, touche, dispo), liste)
        self.assertEqual(self.appeler("deplacer", ap, "left", dispo), bouton)
        self.assertEqual(self.appeler("deplacer", bouton, "left", dispo), liste)

    def test_deplacer_grille_de_l_apercu(self):
        """Vérifie la grille de l'aperçu : ↓ ne déplace jamais à l'horizontale, ↑ monte des boutons aux vignettes en
        bornant l'index, ← et → restent dans la rangée, ← au bord d'une rangée revient à la liste.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler.
        """
        dispo = {"medaillons": 0, "puces": 0, "lignes": 5, "vignettes": 2, "boutons": 3}
        b2 = {"zone": "apercu", "rang": 1, "index": 2, "rangee": "boutons"}
        for touche in ("down", "ctrl+j"):
            self.assertEqual(self.appeler("deplacer", b2, touche, dispo), b2)
        v = self.appeler("deplacer", b2, "up", dispo)
        self.assertEqual(v, {**b2, "index": 1, "rangee": "vignettes"})
        self.assertEqual(self.appeler("deplacer", v, "up", dispo), v)
        self.assertEqual(self.appeler("deplacer", v, "right", dispo), v)
        self.assertEqual(self.appeler("deplacer", v, "down", dispo), {**b2, "index": 1})
        v0 = self.appeler("deplacer", v, "left", dispo)
        self.assertEqual(v0, {**v, "index": 0})
        self.assertEqual(self.appeler("deplacer", v0, "left", dispo), {"zone": "liste", "rang": 1, "index": 1})
        self.assertEqual(self.appeler("deplacer", b2, "up", {**dispo, "vignettes": 0}), b2)
        elements = self.appeler("elementsApercu", {"principale": {"libelle": "Amener"}, "secondaires": [{"libelle": "B"}],
                                                   "apercu": {"fenetres": ["0x1", "0x2"]}})
        self.assertEqual(self.appeler("elementApercu", elements, v)["adresse"], "0x2")
        self.assertEqual(self.appeler("elementApercu", elements, {**b2, "index": 1})["action"]["libelle"], "B")
        self.assertIsNone(self.appeler("elementApercu", elements, {"zone": "liste", "rang": 0, "index": 0}))

    def test_filtrer(self):
        """Vérifie que les correspondances par lettres dans l'ordre disparaissent dès qu'un résultat correspond
        franchement, que le calcul reste, et que rien n'est retiré sans correspondance franche.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler, res.
        """
        r = [res("calc", "calcul", 1), res("app:firefox", "application", 4), res("app:impress", "application", 1),
             res("cmd:filaire", "commande", 1), res("fen:0x1", "fenetre", 2)]
        self.assertEqual([x["cle"] for x in self.appeler("filtrer", r)], ["calc", "app:firefox", "fen:0x1"])
        faibles = [res("app:a", "application", 1), res("app:b", "application", 2)]
        self.assertEqual([x["cle"] for x in self.appeler("filtrer", faibles)], ["app:a", "app:b"])

    def test_fichiers_sans_effet_sur_les_autres(self):
        """Un fichier franc n'écarte pas une application trouvée par lettres, passe en dernier et ne se note pas."""
        app = {"cle": "app:a", "genre": "application", "titre": "A", "pertinence": 1}
        recents = [{"cle": "fic:" + t, "genre": "fichier", "titre": t, "pertinence": 4} for t in ("z", "a")]
        self.assertEqual(self.appeler("classer", recents, {}), recents)
        archive = {"cle": "ext:/b", "genre": "extraction", "titre": "b", "pertinence": 4}
        self.assertEqual([r["cle"] for r in self.appeler("classer", [app, archive], {})], ["ext:/b", "app:a"])
        self.assertEqual([self.appeler("duree", c) for c in ("ext:/b", "fic:/a", "app:a")], [False, False, True])
        fichier = {"cle": "fic:/a", "genre": "fichier", "titre": "a", "pertinence": 4}
        self.assertEqual(self.appeler("filtrer", [fichier, app]), [fichier, app])
        self.assertEqual([r["cle"] for r in self.appeler("classer", [fichier, app], {})], ["app:a", "fic:/a"])
        self.assertIs(self.appeler("duree", "fic:/a"), False)

    def test_surligner(self):
        """Vérifie le découpage des lettres trouvées : sous-chaîne d'abord, accents ignorés, puis lettres dans l'ordre.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler.
        """
        self.assertEqual(self.appeler("surligner", "Firefox", "fire"),
                         [{"texte": "Fire", "trouve": True}, {"texte": "fox", "trouve": False}])
        self.assertEqual(self.appeler("surligner", "Éteindre", "ete"),
                         [{"texte": "Éte", "trouve": True}, {"texte": "indre", "trouve": False}])
        self.assertEqual([s["trouve"] for s in self.appeler("surligner", "kitty", "kty")], [True, False, True, False, True])
        self.assertEqual(self.appeler("surligner", "kitty", "zz"), [{"texte": "kitty", "trouve": False}])
        self.assertEqual(self.appeler("expressionLisible", "12*7,5 / 2"), "12 × 7,5 ÷ 2")

    def test_elements_apercu(self):
        """Vérifie l'ordre des éléments de l'aperçu : principale, secondaires, puis une vignette par fenêtre.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler.
        """
        a = lambda libelle: {"libelle": libelle, "genre": "action", "cible": libelle}
        r = {"principale": a("Amener"), "secondaires": [a("Privée")], "apercu": {"fenetres": ["0x1", "0x2"]}}
        e = self.appeler("elementsApercu", r)
        self.assertEqual([(x["genre"], x["action"]["libelle"]) for x in e],
                         [("bouton", "Amener"), ("bouton", "Privée"), ("vignette", "Amener"), ("vignette", "Amener")])
        self.assertEqual(e[3]["action"]["cible"], "0x2")
        self.assertEqual(self.appeler("elementsApercu", None), [])

    def fichiers(self, chemins: list[str], saisie: str) -> list[str]:
        """Cherche une saisie parmi des chemins, du plus récent au plus ancien.

        Entrées : chemins, « type/chemin » ; saisie. Sortie : « pertinence chemin » par résultat. Erreurs : celles d'ipc.
        """
        texte = "\n".join(f"{c.rsplit('/', 1)[1]}/{i}" for i, c in enumerate(chemins)) + "\n\n" + "\n".join(chemins)
        sortie = subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "essai", "chercherFichiers", texte, saisie],
                                check=True, capture_output=True, text=True, timeout=DELAI).stdout
        return [f"{r['pertinence']} {r['chemin']}" for r in json.loads(sortie)]

    def test_fichiers_ordre(self):
        """Début du nom, puis début de mot, puis milieu ; le plus récent d'abord ; cinq au plus."""
        chemins = ["f/a/manufacture.txt", "f/a/ma facture.pdf", "f/b/facture-2.pdf", "f/c/Facture-1.pdf", "d/Factures"]
        self.assertEqual(self.fichiers(chemins, "fact"), ["4 b/facture-2.pdf", "4 c/Facture-1.pdf", "4 Factures",
                                                          "3 a/ma facture.pdf", "2 a/manufacture.txt"])
        self.assertEqual(len(self.fichiers([f"f/x{i}.txt" for i in range(9)] + ["f/note.txt"], "txt")), 5)

    def test_fichiers_nom_exact(self):
        """Un nom exact passe en tête, le moins profond d'abord, sans se répéter."""
        chemins = [f"f/z/dunei-{i}" for i in range(6)] + ["d/a/b/DuneI", "d/DuneI"]
        self.assertEqual(self.fichiers(chemins, "dunei"), ["5 DuneI", "5 a/b/DuneI", "4 z/dunei-0", "4 z/dunei-1",
                                                           "4 z/dunei-2"])

    def test_fichiers_liste_tronquee(self):
        """Un parcours interrompu laisse des noms sans chemin : ils sont ignorés, sans erreur."""
        sortie = subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "essai", "chercherFichiers",
                                 "note.txt/0\nnote/1\nnote b/2\n\nf/a/note.txt\n", "note"],
                                check=True, capture_output=True, text=True, timeout=DELAI).stdout
        self.assertEqual([r["chemin"] for r in json.loads(sortie)], ["a/note.txt"])

    def test_fichiers_saisie(self):
        """Accents et casse ignorés, mots dans n'importe quel ordre, trois lettres au moins, jamais le dossier ni le rang."""
        chemins = ["f/Été/Photo de l'été.jpg", "f/x/<b>note.txt"] + [f"f/y/z{i}" for i in range(130)]
        self.assertEqual(self.fichiers(chemins, "ete"), ["3 Été/Photo de l'été.jpg"])
        self.assertEqual(self.fichiers(chemins, "ÉTÉ pho"), ["3 Été/Photo de l'été.jpg"])
        self.assertEqual(self.fichiers(chemins, "ete chat"), [])
        self.assertEqual(self.fichiers(chemins, "<b>"), ["4 x/<b>note.txt"])
        for rien in ("ph", "p h", "   ", "/12", "zzz"):
            self.assertEqual(self.fichiers(chemins, rien), [], rien)
        self.assertEqual(self.fichiers(["f/abc", "f/note"] * 60, "105"), [])
        self.assertEqual(self.fichiers([], "note"), [])

    def test_fichiers_icone(self):
        """Dossier, extension connue sans égard à la casse, défaut."""
        for chemin, type_, icone in (("a.pdf", "d", "folder"), ("a.PDF", "f", "application-pdf"), ("a", "f", "text-x-generic"),
                                      ("a.tar.gz", "f", "application-zip")):
            sortie = subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "essai", "iconeFichier", chemin, type_],
                                    check=True, capture_output=True, text=True, timeout=DELAI).stdout.strip()
            self.assertEqual(sortie, icone)

    def test_aenvoyer(self):
        """Vérifie qu'une saisie n'est envoyée à qalc que si elle contient un chiffre.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler.
        """
        for s, attendu in (("12*7,5", True), ("kitty", False), ("fire", False), ("10 km en miles", True),
                           ("python3", False), ("7zip", False), ("exit 1", False), ("quit 1", False), (" (2+3)*4", True),
                           ("€5 en $", True), ("1+" * 150 + "1", False), ("sqrt 9", True),
                           ("log(100)", True), ("log2", False), ("login 1", False), ("√9", True)):
            self.assertEqual(self.appeler("aEnvoyer", s), attendu, s)

    def test_traduire(self):
        """Vérifie la traduction : unités françaises, « en » et « vers », pourcentage, cible forcée sauf durée (L2-82).

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler.
        """
        for saisie, attendu in (
                ("10 km en miles", "10 km to -mi"), ("30 °C vers °F", "30 °C to -°F"), ("10 km to mi", "10 km to -mi"),
                ("3 h 20 min en min", "3 h 20 min to min"), ("100 min en heures", "100 min to h"),
                ("20 % de 80", "20% * 80"), ("1,5 + 2,25", "1,5 + 2,25"), ("3 pieds en m", "3 ft to -m"),
                ("5 jours en h", "5 d to h"), ("20 degrés en fahrenheit", "20 °C to -°F"),
                ("50 fahrenheit en degrés", "50 °F to -°C"), ("90 degrés en rad", "90 deg to -rad"),
                ("3 x 4", "3 × 4"), ("10 kWh en MJ", "10 kWh to -MJ"), ("2 kilowattheures en MJ", "2 kWh to -MJ"),
                ("5 ft 3 in en cm", "5 ft 3 in to -cm"), ("€5 en $", "€5 to -$"), ("20 eur en USD", "20 EUR to -USD"),
                ("20 € + 10 %", "20 € + 10%"), ("90 km/h en m/s", "90 km/h to -m/s"), ("3 m² en cm2", "3 m^2 to -cm^2"),
                ("20 mètres carrés en cm²", "20 m^2 to -cm^2"), ("8 Mbit en Mo", "8 Mbit to -MB"),
                ("10 livres en kg", "10 lb to -kg"), ("10 livres sterling en euros", "10 GBP to -EUR"),
                ("3 noeuds en km/h", "3 knot to -km/h"), ("2 sqrt(9)", "2 sqrt(9)"), ("(3+4)*2", "(3+4)*2"),
                ("2 pi", "2 pi"), ("5!", "5!"), ("2^10", "2^10"), ("3 sin(30 degrés)", "3 sin(30 deg)"),
                ("1 500 m en km", "1500 m to -km"), ("1\u202f234,56 €", "1234,56 €"), ("12 500 / 4", "12500 / 4"),
                ("1/2 m en cm", "(1/2) m to -cm"), ("3 * 1/2 m en cm", "3 * (1/2) m to -cm"),
                ("100 km/2 h en km/h", "100 km/2 h to -km/h"),
                ("120 km / 90 km/h en min", "120 km / (90 km/h) to min"),
                ("100 km / 2 h 30 min en km/h", "100 km / (2 h 30 min) to -km/h"),
                ("10 h - 2 h 30 min", "10 h - (2 h 30 min)"),
                ("30 degrés celsius en fahrenheit", "30 °C to -°F"), ("300 degrés kelvin en celsius", "300 K to -°C"),
                ("3 + 4 =", "3 + 4"), ("5 k€ en $", "5 k€ to -$"), ("100 ¥ en €", "100 JPY to -€"),
                ("255 en hex", "255 to hex"), ("2 √9", "2 sqrt(9)"), ("2**10", "2^10"), ("12 V / 4 ohms", "12 V / 4 ohm"),
                ("10 km in miles", "10 km to -mi"), ("10 in in cm", "10 in to -cm"), ("5 Mo en Ko", "5 MB to -kB"),
                ("360 degrés / 2 K", "360 deg / 2 K"),
                ("100 ch en kW", "100 PS to -kW"), ("90 chevaux en kW", "90 PS to -kW"), ("5 kwh en MJ", "5 kWh to -MJ"),
                ("3 millions de", ""), ("2 millions * 3", "2 (10^6) * 3"), ("5 cm au carré en m²", "5 cm^2 to -m^2"),
                ("3 surfaces carrées", ""), ("5 au carré", "5^2"), ("(2+3) au cube", "(2+3)^3"),
                ("20 dollars américains en €", "20 USD to -€"), ("sqrt 9", "sqrt(9)"), ("sin 30 ° + 1", "sin(30 deg) + 1"),
                ("sin 2 pi", ""), ("sqrt 1/4", ""), ("log(100)", "log10(100)"), ("4 atan(1) en °", "4 atan(1) to -deg"), ("3 en °", ""),
                ("1 5/8 in en cm", "(1+5/8) in to -cm"), ("1 5/8", ""),
                ("20 me\u0300tres carre\u0301s en cm²", "20 m^2 to -cm^2")):
            with self.subTest(saisie=saisie):
                self.assertEqual(self.appeler("traduire", saisie), attendu)

    def test_traduire_muette(self):
        """Vérifie qu'une saisie incomprise, inachevée ou de grandeurs incompatibles n'est pas traduite.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler.
        """
        for saisie in ("5 asdfg", "12 pommes + 3", "10 m en bananes", "5 m en s", "90 km/h en kg", "3 cafés", "12 python",
                       "7 zip", "5 mo en Go", "5 +", "10 km en", "3 cm + 2 s", "5 m + 3", "68 degrés en celsius",
                       "20 € en kg", "10 km en 5 m", "3 x", "5 km en m en cm", "2 ; 3", "4 constructor", "",
                       "2x + 3", "5x - 2", "3x4 + 2x - 1", "5 in cm", "192.168.1.1", "24.11.2026", "1,000.5 + 1",
                       "06 12 34 56 78", "20 % 80", "20 % (80)", "1 E3", "5 E", "2 round(3,7 m)", "10 km mod 3 km",
                       "20 degrés / s en K/s", "5 hbar", "255 m en hex"):
            with self.subTest(saisie=saisie):
                self.assertEqual(self.appeler("traduire", saisie), "")

    def test_lire(self):
        """Vérifie qu'une sortie vide, en erreur ou qui répète l'expression est rejetée, et qu'un résultat est gardé.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler.
        """
        self.assertEqual(self.appeler("lire", "1 / 0", "1/0"), "")
        self.assertEqual(self.appeler("lire", "error: x", "x"), "")
        self.assertTrue(self.appeler("avertissement", "  warning: x"))
        self.assertTrue(self.appeler("avertissement", "\x1b[31merror: x"))
        self.assertFalse(self.appeler("avertissement", "6"))
        self.assertEqual(self.appeler("lire", "6,213711922 mi", "10 km to -miles"), "6,213711922 mi")

    def test_memoire_reecrit_un_fichier_corrompu(self):
        """Vérifie qu'un lanceur.json corrompu est réécrit sain au premier lancement noté.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion ; CalledProcessError si l'IPC échoue.
        Dépendances : lancer, attendre, qs, DUNEI_ETAT_DIR (self.dir).
        """
        fichier = self.dir / "lanceur.json"
        fichier.write_text("{")
        self.lancer(self.dir)
        self.attendre("essai : prêt")
        subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "essai", "noter", "app:ff"], check=True,
                       capture_output=True, timeout=DELAI)
        usage = json.loads(fichier.read_text())
        self.assertEqual(list(usage), ["app:ff"])
        self.assertEqual(usage["app:ff"]["n"], 1)

    def test_memoire_ecarte_les_fenetres_lues(self):
        """Vérifie que le relevé lu au démarrage passe par le filtre duree : une clé de fenêtre du fichier est écartée.

        Le filtre garder de MemoireUsage doit être en place quand le FileView bloquant lit le fichier ; sinon la clé
        « fen: » survivrait et serait réécrite au premier lancement noté.
        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion ; CalledProcessError si l'IPC échoue.
        Dépendances : lancer, attendre, qs, DUNEI_ETAT_DIR (self.dir).
        """
        fichier = self.dir / "lanceur.json"
        fichier.write_text(json.dumps({"fen:0xa1": {"n": 3, "dernier": 1}, "app:a": {"n": 1, "dernier": 1}}))
        self.lancer(self.dir)
        self.attendre("essai : prêt")
        subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "essai", "noter", "app:b"], check=True,
                       capture_output=True, timeout=DELAI)
        self.assertEqual(sorted(json.loads(fichier.read_text())), ["app:a", "app:b"])


# Valeur attendue de chaque unité de unites.js (hors monnaies), par unité de référence.
FACTEURS = {
    "m": {"m": 1, "in": 0.0254, "ft": 0.3048, "yd": 0.9144, "mi": 1609.344, "nmi": 1852, "ly": 9.4607304725808e15,
          "au": 149597870700, "pc": 3.0856775814914e16},
    "m^2": {"ha": 1e4, "acre": 4046.8564224},
    "L": {"L": 1, "gal": 3.785411784, "cup": 0.24, "fl_oz": 0.0295735295625},
    "g": {"g": 1, "t": 1e6, "lb": 453.59237, "oz": 28.349523125, "stone": 6350.29318},
    "s": {"s": 1, "min": 60, "h": 3600, "d": 86400, "week": 604800, "month": 2629800, "year": 31557600},
    "m/s": {"km/h": 1 / 3.6, "mi/h": 0.44704, "knot": 1852 / 3600},
    "K": {"°C": 1, "°F": 1, "K": 1},
    "rad": {"deg": 0.017453292519943, "rad": 1, "gon": 0.015707963267949, "turn": 6.2831853071796},
    "Hz": {"Hz": 1}, "N": {"N": 1},
    "J": {"J": 1, "Wh": 3600, "kWh": 3.6e6, "cal": 4.184, "eV": 1.602176634e-19},
    "W": {"W": 1, "hp": 745.69987158227, "PS": 735.49875},
    "Pa": {"Pa": 1, "bar": 1e5, "mbar": 100, "kbar": 1e8, "atm": 101325, "psi": 6894.757293168, "mmHg": 133.322387415},
    "A": {"A": 1}, "A*s": {"Ah": 3600}, "V": {"V": 1}, "ohm": {"ohm": 1},
    "B": {"B": 1, "bit": 0.125, "kB": 1000}, "B/s": {"bit/s": 0.125},
}


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class CalculTest(EssaiCoque, unittest.TestCase):
    """Le calcul du lanceur (Calcul.qml), éprouvé sur une vraie coque d'essai sans fenêtre."""

    essai = ROOT / "coque" / "Lanceur" / "essai" / "calcul"
    teintes = ()

    def demarrer(self, path: str | None = None) -> None:
        """Lance la coque d'essai du calcul et attend qu'elle soit prête.

        Entrée : path, valeur de PATH pour la coque (celle du test si None). Sortie : aucune ; self.proc tient la coque.
        Erreurs : échec du test si « essai : prêt » n'apparaît pas. Dépendances : lancer, attendre.
        """
        if path is not None:
            self.environnement = {"PATH": path}
        self.lancer(self.dir)
        self.attendre("essai : prêt")

    def etat(self) -> dict:
        """Lit l'état du calcul par l'IPC de la coque d'essai.

        Entrées : aucune. Sortie : dictionnaire {expression, valeur, disponible}. Erreurs : CalledProcessError si
        l'appel IPC échoue. Dépendances : qs, lancer.
        """
        return json.loads(subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "essai", "etat"], check=True,
                                         capture_output=True, text=True, timeout=DELAI).stdout.strip())

    def demander(self, saisie: str) -> None:
        """Soumet une saisie au calcul par l'IPC.

        Entrée : saisie. Sortie : aucune. Erreurs : CalledProcessError si l'appel IPC échoue. Dépendances : qs, lancer.
        """
        subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "essai", "demander", saisie], check=True,
                       capture_output=True, timeout=DELAI)

    def valeur_apres(self, saisie: str) -> str:
        """Demande une saisie et rend la valeur publiée quand elle n'est plus vide.

        Entrée : saisie. Sortie : la valeur. Erreurs : échec du test si rien n'est publié dans le délai.
        Dépendances : demander, etat.
        """
        self.demander(saisie)
        fin = time.monotonic() + DELAI
        while time.monotonic() < fin:
            valeur = self.etat()["valeur"]
            if valeur:
                return valeur
            time.sleep(0.05)
        self.fail(f"aucune valeur pour {saisie!r} :\n{self.journal()}")

    @unittest.skipUnless(shutil.which("qalc"), "qalc requis")
    def test_conversions_reelles(self):
        """Vérifie un calcul, une conversion forcée en une unité et une virgule décimale, par un vrai qalc.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : demarrer, valeur_apres.
        """
        self.demarrer()
        for saisie, attendu in (("12*7,5", "90"), ("3 pieds en m", "0,9144 m"), ("5 jours en h", "120 h"),
                                ("20 degrés en fahrenheit", "68 °F"), ("10 kWh en MJ", "36 MJ"),
                                ("2 h 30 min en min", "150 min"), ("15 % de 80", "12"),
                                ("5 ft 3 in en cm", "160,02 cm"),
                                ("90 km/h en m/s", "25 m/s"), ("3 x 4", "12"), ("3 noeuds en km/h", "5,556 km/h"),
                                ("10 livres en kg", "4,5359237 kg"), ("8 Mbit en Mo", "1 MB"),
                                ("1 500 m en km", "1,5 km"), ("1/2 m en cm", "50 cm"), ("255 en hex", "0xFF"),
                                ("120 km / 90 km/h en min", "80 min"), ("12 V / 4 ohms", "3 A"), ("2 √9", "6"),
                                ("100 km / 2 h 30 min en km/h", "40 km/h"), ("10 h - 2 h 30 min", "7 h + 30 min"),
                                ("10 in in cm", "25,4 cm"), ("3 * 5 €", "€15"), ("20 € + 10 %", "€22"),
                                ("3 * 5 $", "$15"), ("2 millions * 3", "6000000"), ("100 ch en kW", "73,549875 kW"),
                                ("sqrt 9", "3"), ("log(100)", "2"), ("1 5/8 in en cm", "4,1275 cm"),
                                ("sin 30 ° + 1", "1,5"), ("5 au carré", "25")):
            with self.subTest(saisie=saisie):
                self.assertEqual(self.valeur_apres(saisie), attendu)
        valeur = self.valeur_apres("10 km en miles")
        self.assertTrue(valeur.startswith("6,21") and valeur.endswith("mi"), valeur)
        self.assertEqual(self.valeur_apres("1,5 + 2,25"), "3,75")

    @unittest.skipUnless(shutil.which("qalc"), "qalc requis")
    def test_saisie_incomprise(self):
        """Vérifie qu'une saisie incomprise n'envoie rien à qalc et efface la réponse précédente.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : demarrer, valeur_apres, etat.
        """
        self.demarrer()
        self.valeur_apres("2+2")
        self.demander("5 asdfg")
        time.sleep(0.3)
        self.assertEqual(self.etat(), {"expression": "", "valeur": "", "disponible": True})
        self.assertEqual(self.valeur_apres("2+3"), "5")   # les requêtes restent appariées à leurs réponses

    @unittest.skipUnless(shutil.which("qalc"), "qalc requis")
    def test_reglages_du_terminal(self):
        """Vérifie que les réglages de qalc enregistrés au terminal n'ont pas d'effet et ne sont jamais réécrits.

        Entrées : aucune (un qalc.cfg piégé, où « 10 kWh en MJ » vaudrait 0,00001 MJ). Sortie : aucune.
        Erreurs : échec d'assertion. Dépendances : demarrer, valeur_apres.
        """
        reglages = Path(tempfile.mkdtemp(dir=self.tmp.name))
        fichier = reglages / "qalculate" / "qalc.cfg"
        fichier.parent.mkdir()
        fichier.write_text("[General]\nversion=5.13.1\n[Mode]\nlimit_implicit_multiplication=1\n")
        avant = fichier.read_text()
        self.environnement = {"XDG_CONFIG_HOME": str(reglages)}
        self.demarrer()
        self.assertEqual(self.valeur_apres("10 kWh en MJ"), "36 MJ")
        self.proc.terminate()
        self.proc.wait(DELAI)
        self.assertEqual(fichier.read_text(), avant)

    @unittest.skipUnless(shutil.which("qalc"), "qalc requis")
    def test_vocabulaire_reel(self):
        """Vérifie qu'un vrai qalc lit chaque unité de unites.js à sa valeur, préfixes compris, dans les deux sens.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion, qui nomme l'unité ; les cours des monnaies
        varient, seule leur lecture est vérifiée. Dépendances : qalc, unites.js, FACTEURS.
        """
        petits = {"p": 1e-12, "n": 1e-9, "µ": 1e-6, "m": 1e-3, "c": 1e-2, "d": 1e-1, "da": 10, "h": 100}
        grands = {"k": 1e3, "M": 1e6, "G": 1e9, "T": 1e12, "P": 1e15}
        binaires = {"Ki": 2**10, "Mi": 2**20, "Gi": 2**30, "Ti": 2**40}
        prefixes = {"": {}, "si": petits | grands, "k": grands, "bi": grands | binaires}
        lignes = re.findall(r'^    \["([^"]+)", "([^"]+)", "[^"]*", "[^"]*", "(\w*)"\],$',
                            (ROOT / "coque/Lanceur/unites.js").read_text(), re.M)
        self.assertEqual({u for u, g, _ in lignes if g != "E"}, {u for us in FACTEURS.values() for u in us})
        facteurs = {u: (ref, f) for ref, us in FACTEURS.items() for u, f in us.items()}
        cas = []
        for u, g, p in lignes:
            ref, f = ("EUR", None) if g == "E" else facteurs[u]
            for symbole, n in [("", 1)] + list(prefixes[p].items()):
                cas += [(f"1 {symbole + u} to -{ref}", f and f * n), (f"1 {ref} to -{symbole + u}", f and 1 / (f * n))]
        sortie = subprocess.run(["qalc", "-t", "-defaults", "-s", "color 0"], input="".join(c + "\n" for c, _ in cas),
                                capture_output=True, text=True, timeout=120).stdout
        reponses = re.findall(r"^> .*\n\s*\n?\s*(\S.*)$", sortie, re.M)
        self.assertEqual(len(reponses), len(cas), sortie)
        for (saisie, attendu), reponse in zip(cas, reponses):
            with self.subTest(saisie=saisie):
                self.assertNotRegex(reponse, r"[()]")
                lu = re.match(r"[^\d()·×]*(\d[\d.]*(?:E[−-]?\d+)?)", reponse)
                self.assertTrue(lu, reponse)
                if attendu and "K" not in saisie.split()[-1] and "°" not in saisie:
                    self.assertAlmostEqual(float(lu[1].replace("−", "-")) / attendu, 1, 5, reponse)

    @unittest.skipUnless(shutil.which("qalc"), "qalc requis")
    def test_reponse_perimee_ignoree(self):
        """Vérifie que la réponse d'une saisie remplacée dans le même appel (avant toute réponse) n'est jamais publiée.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : demarrer, demander, etat.
        """
        self.demarrer()
        subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "essai", "demanderDeux", "2^10", "2^3"],
                       check=True, capture_output=True, timeout=DELAI)
        self.attendre("valeur : 8")
        time.sleep(0.5)
        self.assertNotIn("valeur : 1024", self.journal())
        self.assertEqual(self.etat()["valeur"], "8")

    def test_avertissement_saute(self):
        """Vérifie qu'une ligne d'avertissement de qalc ne prend pas la place du résultat qui la suit (faux qalc).

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : demarrer, valeur_apres.
        """
        faux = Path(tempfile.mkdtemp(dir=self.tmp.name)) / "qalc"
        faux.write_text("#!/bin/sh\nwhile read -r l; do printf '> %s\\n\\n  warning: x\\n\\n  42\\n\\n' \"$l\"; done\n")
        faux.chmod(0o755)
        self.demarrer(f"{faux.parent}:{os.environ['PATH']}")
        self.assertEqual(self.valeur_apres("12*7,5"), "42")

    def test_qalc_absent(self):
        """Vérifie que sans qalc le calcul se déclare indisponible, sans relance ni erreur hors l'avertissement unique.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : demarrer, demander, etat.
        """
        vide = tempfile.mkdtemp(dir=self.tmp.name)
        self.demarrer(vide)
        self.demander("12*7,5")
        time.sleep(0.5)
        self.assertEqual(self.etat(), {"expression": "", "valeur": "", "disponible": False})
        self.assertLessEqual(self.journal().count("qalc"), 1, self.journal())
        self.assertNotIn("ERROR", self.journal())


def entree(ident: str, nom: str, **champs) -> dict:
    """Construit une fausse entrée de bureau, aux noms de champs de DesktopEntry.

    Entrées : ident, id de l'entrée ; nom, son nom ; champs, champs à remplacer (genericName, keywords, actions…).
    Sortie : le dictionnaire de l'entrée. Erreurs : aucune. Dépendances : aucune.
    """
    return {"id": ident, "name": nom, "genericName": "", "keywords": [], "icon": ident, "comment": "",
            "startupClass": "", "runInTerminal": False, "actions": [], **champs}


ENTREES = [
    entree("firefox", "Firefox", genericName="Navigateur web", startupClass="firefox",
           actions=[{"id": "new-window", "name": "Nouvelle fenêtre", "icon": ""},
                    {"id": "new-private-window", "name": "Nouvelle fenêtre privée", "icon": ""}]),
    # Deuxième entrée de même classe : ses fenêtres sont déjà rangées sous Firefox et ne doivent pas se répéter.
    entree("firefox-esr", "Firefox ESR", startupClass="firefox"),
    entree("kitty", "kitty", genericName="Terminal"),
    entree("org.kde.dolphin", "Dolphin", genericName="Gestionnaire de fichiers"),
] + [entree(n.lower(), n) for n in ("Alpha", "Bravo", "Charlie", "Delta", "Echo")]

FENETRES = [
    {"adresse": "0xa1", "classe": "firefox", "titre": "Accueil — Mozilla Firefox", "bureau": "1", "historique": 1},
    {"adresse": "0xa2", "classe": "firefox", "titre": "Arch Wiki — Mozilla Firefox", "bureau": "2", "historique": 0},
    {"adresse": "0xa3", "classe": "firefox", "titre": "Courriel — Mozilla Firefox", "bureau": "3", "historique": 2},
    {"adresse": "0xb1", "classe": "kitty", "titre": "~", "bureau": "2", "historique": 3},
]


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class SourcesTest(EssaiCoque, unittest.TestCase):
    """Les sources du lanceur (Sources.qml), nourries de fausses entrées et de fausses fenêtres par IPC."""

    essai = ROOT / "coque" / "Lanceur" / "essai" / "sources"
    teintes = ()
    # Ni compositeur ni écran : les sources ne doivent rien lire de la session de JuneI.
    environnement = {"WAYLAND_DISPLAY": None, "QT_QPA_PLATFORM": "offscreen"}

    def setUp(self):
        """Lance la coque d'essai des sources, attend qu'elle soit prête et y injecte les fausses données.

        Entrées : aucune. Sortie : aucune ; self.proc tient la coque. Erreurs : échec du test si « essai : prêt »
        n'apparaît pas ; CalledProcessError si l'injection échoue. Dépendances : EssaiCoque.setUp, lancer, attendre,
        ipc, ENTREES, FENETRES.
        """
        super().setUp()
        self.lancer(self.dir)
        self.attendre("essai : prêt")
        self.ipc("injecter", json.dumps({
            "entrees": ENTREES, "fenetres": FENETRES,
            "cheminRoles": str(ROOT / "config" / "hypr" / "donnees" / "roles.lua"),
            "ipc": [QS, "ipc", "--pid", str(self.proc.pid), "call"]}))

    def ipc(self, fonction: str, *args: str):
        """Appelle une fonction de la cible « essai » et rend sa sortie décodée du JSON (None si elle est vide).

        Entrées : fonction, son nom ; args, ses arguments en chaînes. Sortie : la valeur décodée. Erreurs :
        CalledProcessError si l'appel IPC échoue. Dépendances : qs, lancer.
        """
        sortie = subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "essai", fonction, *args],
                                check=True, capture_output=True, text=True, timeout=DELAI).stdout.strip()
        return json.loads(sortie) if sortie else None

    def chercher(self, saisie: str) -> list:
        """Rend les résultats d'une saisie, classés par lanceur.js (classer, sans poids).

        Entrée : saisie. Sortie : liste de résultats. Erreurs : celles d'ipc. Dépendances : ipc.
        """
        return self.ipc("classes", saisie)

    def lister_fichiers(self, *chemins: str) -> None:
        """Pose un faux dunei-fichiers et fait relire la liste.

        Entrées : chemins, « type/chemin », du plus récent au plus ancien. Sortie : aucune. Erreurs : échec si la liste
        n'arrive pas. Dépendances : ipc.
        """
        texte = "".join(f"{c.rsplit('/', 1)[1]}/{i}\n" for i, c in enumerate(chemins)) + "\n" + "\n".join(chemins) + "\n"
        (self.dir / "liste").write_text(texte)
        self.ipc("injecter", json.dumps({"commandeFichiers": ["cat", str(self.dir / "liste")], "maison": "/maison"}))
        self.ipc("rafraichir")
        fin = time.monotonic() + DELAI
        while not self.ipc("nombreFichiers"):
            self.assertLess(time.monotonic(), fin, "liste des fichiers jamais lue")
            time.sleep(0.02)

    def test_fichiers_apres_le_reste(self):
        """Les fichiers viennent en dernier, avec leurs deux actions, et ne changent rien aux autres résultats."""
        avant = self.chercher("fire")
        self.lister_fichiers("f/Documents/Notes/firefox astuces.txt", "d/Fire")
        apres = self.chercher("fire")
        self.assertEqual(apres[:len(avant)], avant)
        fichier, dossier = sorted(apres[len(avant):], key=lambda r: r["cle"])
        self.assertEqual([r["genre"] for r in (fichier, dossier)], ["fichier"] * 2)
        self.assertEqual((fichier["titre"], fichier["sousTitre"], fichier["type"], fichier["icone"]),
                         ("firefox astuces.txt", "Fichier · Documents/Notes", "Notes", "text-x-generic"))
        self.assertEqual(fichier["principale"], {"libelle": "Ouvrir", "genre": "ouvrir",
                                                 "cible": "/maison/Documents/Notes/firefox astuces.txt"})
        self.assertEqual(fichier["secondaires"], [{"libelle": "Ouvrir le dossier", "genre": "ouvrir",
                                                   "cible": "/maison/Documents/Notes"}])
        self.assertEqual((dossier["type"], dossier["sousTitre"], dossier["icone"], dossier["secondaires"][0]["cible"]),
                         ("~", "Dossier · Dossier personnel", "folder", "/maison"))

    def test_fichiers_sans_calcul(self):
        """Une saisie comprise comme un calcul ne cherche pas de fichier."""
        self.lister_fichiers("f/12*7 brouillon.txt", "f/facture 120.txt")
        self.assertEqual([r for r in self.chercher("12*7") if r["genre"] == "fichier"], [])
        self.assertEqual(len([r for r in self.chercher("facture 120") if r["genre"] == "fichier"]), 1)

    def test_fichiers_nommes_par_une_date(self):
        """Un nombre ou une date seuls cherchent aussi des fichiers, calcul ou non."""
        self.lister_fichiers("f/IMG_20241012.jpg", "f/releve 2024-05.pdf")
        for saisie, titre in (("20241012", "IMG_20241012.jpg"), ("2024-05", "releve 2024-05.pdf")):
            self.assertEqual([r["titre"] for r in self.chercher(saisie) if r["genre"] == "fichier"], [titre])

    def test_archive_par_son_nom(self):
        """Une archive s'ouvre par défaut et s'extrait en deuxième action ; un dossier du même nom, non (L4-32)."""
        self.lister_fichiers("f/Reçus/projet $1.tar.gz", "d/projet.zip")
        dossier, archive = sorted((r for r in self.chercher("projet") if r["genre"] == "fichier"), key=lambda r: r["titre"], reverse=True)
        self.assertEqual([archive["principale"]["libelle"]] + [a["libelle"] for a in archive["secondaires"]],
                         ["Ouvrir", "Extraire", "Ouvrir le dossier"])
        self.assertEqual(archive["secondaires"][0], {"libelle": "Extraire", "genre": "extraire", "cible": "/maison/Reçus/projet $1.tar.gz"})
        self.assertEqual([a["libelle"] for a in dossier["secondaires"]], ["Ouvrir le dossier"])

    def test_archive_par_le_verbe(self):
        """« extraire » propose les archives en tête, les plus récentes d'abord, puis filtre dès une lettre (L4-32)."""
        self.lister_fichiers("f/b/zèbre.ZIP", "f/note.txt", "f/a/alpha.7z", "d/dossier.zip", *(f"f/v{i}.rar" for i in range(6)))
        titres = lambda s: [r["titre"] for r in self.chercher(s) if r["genre"] == "extraction"]
        for verbe in ("extraire", "Dézipper ", "décompresser"):
            self.assertEqual(titres(verbe), ["zèbre.ZIP", "alpha.7z", "v0.rar", "v1.rar", "v2.rar"], verbe)
        self.assertEqual(titres("extraire ze"), ["zèbre.ZIP"])
        self.assertEqual(titres("extraire a"), ["alpha.7z"] + [f"v{i}.rar" for i in range(4)])
        for rien in ("extrait", "extraire zzz", "zebre", "extraires"):
            self.assertEqual(titres(rien), [], rien)
        r = self.chercher("extraire")[0]
        self.assertEqual((r["genre"], r["principale"]["genre"], [a["libelle"] for a in r["secondaires"]]),
                         ("extraction", "extraire", ["Ouvrir", "Ouvrir le dossier"]))

    def test_fichiers_commande_absente(self):
        """Sans dunei-fichiers, le reste du lanceur marche ; lanceur fermé, la liste est rendue."""
        self.lister_fichiers("f/firefox.txt")
        self.ipc("injecter", json.dumps({"actif": False}))
        self.assertEqual(self.ipc("nombreFichiers"), 0)
        self.ipc("injecter", json.dumps({"actif": True, "commandeFichiers": ["/absent/dunei-fichiers"]}))
        self.ipc("rafraichir")
        time.sleep(0.3)
        self.assertEqual([r["genre"] for r in self.chercher("fire") if r["genre"] == "fichier"], [])
        self.assertTrue(self.chercher("fire"))

    def test_fire_donne_firefox_puis_ses_fenetres(self):
        """Vérifie que « fire » donne Firefox ouverte (« 3 fenêtres », amenée sur la plus récente) puis ses trois
        fenêtres en retrait (par titre, faute de poids), sans ses actions de bureau, que « fire priv » vise la fenêtre privée, et qu'une
        application fermée se lance.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : chercher.
        """
        r = self.chercher("fire")
        self.assertEqual([x["cle"] for x in r[:4]], ["app:firefox", "fen:0xa1", "fen:0xa2", "fen:0xa3"])
        self.assertEqual(len({x["cle"] for x in r}), len(r))
        self.assertEqual(r[0]["type"], "3 fenêtres")
        self.assertEqual(r[0]["principale"], {"libelle": "Amener", "genre": "amener", "cible": "0xa2"})
        self.assertEqual([a["cible"] for a in r[0]["secondaires"]], ["firefox:new-window", "firefox:new-private-window"])
        self.assertEqual(r[0]["apercu"]["fenetres"], ["0xa2", "0xa1", "0xa3"])
        self.assertTrue(all(x["retrait"] and x["app"] == "app:firefox" and x["genre"] == "fenetre" for x in r[1:4]))
        self.assertEqual(r[2]["type"], "bureau 2")
        self.assertNotIn("action", [x["genre"] for x in r])
        self.assertIn("act:firefox:new-private-window", [x["cle"] for x in self.chercher("fire priv")])
        dolphin = self.chercher("dolph")[0]
        self.assertEqual((dolphin["type"], dolphin["principale"]["genre"], dolphin["principale"]["cible"]),
                         ("Application", "lancer", "org.kde.dolphin"))

    def test_nouvelle_fenetre(self):
        """Vérifie qu'une application ouverte sans action « new-window » (kitty) propose « Nouvelle fenêtre » juste après
        Amener, qu'une application qui déclare cette action (Firefox) n'a pas le bouton générique, et qu'une application
        fermée (Dolphin) n'en a pas.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : chercher.
        """
        kitty = [x for x in self.chercher("kitty") if x["cle"] == "app:kitty"][0]
        self.assertEqual(kitty["principale"]["genre"], "amener")
        self.assertEqual(kitty["secondaires"], [{"libelle": "Nouvelle fenêtre", "genre": "nouvelle", "cible": "kitty"}])
        firefox = self.chercher("fire")[0]
        self.assertNotIn("nouvelle", [a["genre"] for a in firefox["secondaires"]])
        self.assertEqual(self.chercher("dolph")[0]["secondaires"], [])

    def test_titre_seul_donne_une_fenetre_isolee(self):
        """Vérifie que « wiki », qui ne désigne que le titre d'une fenêtre, donne cette fenêtre seule, de type
        « Fenêtre », sans son application.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : chercher.
        """
        r = self.chercher("wiki")
        self.assertEqual([x["cle"] for x in r], ["fen:0xa2"])
        self.assertEqual((r[0]["type"], r[0]["retrait"], r[0]["sousTitre"], r[0]["apercu"]["bureau"]),
                         ("Fenêtre", False, "Firefox", "2"))
        self.assertEqual(r[0]["principale"]["genre"], "amener")

    def test_commandes_et_pages(self):
        """Vérifie que « wi-fi » trouve la page Wi-Fi de Paramètres, que « déranger » trouve la commande avec son état
        lu par IPC, et qu'« éteindre » ouvre le menu de déconnexion par IPC, sans confirmation propre.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : ipc, chercher, attendre.
        """
        wifi = [x for x in self.chercher("wi-fi") if x["genre"] == "commande"]
        self.assertEqual(wifi[0]["titre"], "Paramètres › Wi-Fi")
        self.ipc("rafraichir")
        self.attendre("essai : état Activé")
        dnd = [x for x in self.chercher("déranger") if x["cle"] == "cmd:ne-pas-deranger"][0]
        self.assertEqual((dnd["type"], dnd["apercu"]["etat"]), ("Commande", "Activé"))
        eteindre = [x for x in self.chercher("éteindre") if x["cle"] == "cmd:eteindre"][0]
        self.assertEqual(eteindre["principale"], {"libelle": "Exécuter", "genre": "commande", "cible": "eteindre"})
        # Les trois commandes de session passent par l'IPC du menu, déjà armé, et ne portent aucune commande directe.
        cmds = {c["id"]: c for c in json.loads((ROOT / "coque/Lanceur/commandes.json").read_text())}
        for i in ("redemarrer", "eteindre", "quitter"):
            self.assertEqual((cmds[i]["ipc"], cmds[i]["commande"]), (["deconnexion", "ouvrir", i], None))
            self.assertNotIn("confirmer", cmds[i])
        # Les thèmes jour et nuit passent par la vague (L2-86), qui fige l'écran avant de lancer dunei-theme.
        for i, moment in (("theme-jour", "jour"), ("theme-nuit", "nuit")):
            self.assertEqual((cmds[i]["ipc"], cmds[i]["commande"]), (["vague", moment], None))
        # « Quitter Hyprland » porte le logo de Hyprland et se trouve par ses quatre mots-clés (recette 1 de L2-23).
        self.assertEqual((cmds["quitter"]["libelle"], cmds["quitter"]["icone"], cmds["quitter"]["motsCles"]),
                         ("Quitter Hyprland", "hyprland", ["quitter", "hyprland", "session", "logout"]))
        self.assertIn("cmd:quitter", [x["cle"] for x in self.chercher("hyprland")])

    def test_ligne_de_commande(self):
        """Vérifie la ligne que realiser lancerait pour « eteindre » avec le préfixe IPC de la session, sans rien
        exécuter : l'appel deconnexion ouvrir eteindre de la coque dunei ; un id inconnu ne donne aucune ligne.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : ipc.
        """
        self.ipc("injecter", json.dumps({"ipc": ["qs", "ipc", "-c", "dunei", "call"]}))
        self.assertEqual(self.ipc("ligne", "eteindre"),
                         ["qs", "ipc", "-c", "dunei", "call", "deconnexion", "ouvrir", "eteindre"])
        self.assertIsNone(self.ipc("ligne", "inconnu"))

    def test_calcul_courant(self):
        """Vérifie que la ligne de calcul n'apparaît que si le calcul publié répond à la saisie présente.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : ipc, chercher.
        """
        self.ipc("calculer", "2+2", "4")
        r = self.chercher("2+2")
        self.assertEqual((r[0]["cle"], r[0]["titre"], r[0]["principale"]["genre"]), ("calc", "4", "copier"))
        self.assertNotIn("calc", [x["cle"] for x in self.chercher("2+3")])

    def test_accueil_six_medaillons_trois_puces(self):
        """Vérifie l'accueil : l'application la plus utilisée, puis les rôles navigateur, terminal et fichiers de
        roles.lua, puis l'ordre alphabétique,
        six médaillons ; trois puces, la commande utilisée d'abord, puis l'ordre du fichier.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : ipc.
        """
        self.ipc("injecter", json.dumps({"poids": {"app:echo": 2, "cmd:veille": 1}}))
        a = self.ipc("accueil")
        self.assertEqual([m["cle"] for m in a["medaillons"]],
                         ["app:echo", "app:firefox", "app:kitty", "app:org.kde.dolphin", "app:alpha", "app:bravo"])
        self.assertEqual(a["medaillons"][1]["type"], "3 fenêtres")
        self.assertEqual([p["cle"] for p in a["puces"]], ["cmd:veille", "cmd:ne-pas-deranger", "cmd:theme-jour"])


def plein_ecran() -> bool:
    """Dit si la fenêtre active de la session est en plein écran, pour ne jamais couvrir JuneI pendant qu'il regarde
    une vidéo ou travaille en plein écran.

    Entrées : aucune. Sortie : vrai si hyprctl rend une fenêtre active au plein écran non nul ; faux sinon, ou si
    hyprctl manque ou échoue. Erreurs : aucune. Dépendances : hyprctl.
    """
    try:
        sortie = subprocess.run(["hyprctl", "activewindow", "-j"], capture_output=True, text=True, timeout=DELAI).stdout
        return bool(json.loads(sortie or "{}").get("fullscreen"))
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return False


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class FenetreTest(EssaiCoque, unittest.TestCase):
    """La fenêtre d'attention du lanceur, ouverte pour de bon dans la session, sans clavier (clavierExclusif faux),
    pilotée par l'IPC « lanceur » (taper, touche) et nourrie de fausses sources. Chaque essai est court : la coque est
    tuée à la fin, ce qui retire la fenêtre."""

    essai = ROOT / "coque" / "Lanceur" / "essai" / "fenetre"
    teintes = (55,)

    def setUp(self):
        """Lance la coque d'essai de la fenêtre, attend les jetons et injecte les fausses sources.

        Entrées : aucune. Sortie : aucune ; self.proc tient la coque. Erreurs : test sauté si la fenêtre active est
        en plein écran ; échec si la coque n'est pas prête dans le délai. Dépendances : plein_ecran, installer,
        lancer, attendre, jusqua, ENTREES, FENETRES.
        """
        if plein_ecran():
            self.skipTest("fenêtre active en plein écran : la fenêtre du lanceur ne doit pas la couvrir")
        super().setUp()
        self.installer(55)
        self.lancer(self.dir)
        self.attendre("essai : prêt")
        self.jusqua(lambda: self.essai_ipc("pret") == "true", "jetons chargés")
        self.injecter(entrees=ENTREES, fenetres=FENETRES,
                      cheminRoles=str(ROOT / "config" / "hypr" / "donnees" / "roles.lua"),
                      ipc=[QS, "ipc", "--pid", str(self.proc.pid), "call"])

    def appel(self, cible: str, fonction: str, *args: str) -> str:
        """Appelle une fonction IPC de la coque d'essai et rend sa sortie brute.

        Entrées : cible, « lanceur » ou « essai » ; fonction ; args, ses arguments en chaînes. Sortie : texte rendu.
        Erreurs : CalledProcessError si l'appel échoue. Dépendances : qs, lancer.
        """
        return subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", cible, fonction, *args], check=True,
                              capture_output=True, text=True, timeout=DELAI).stdout.strip()

    def essai_ipc(self, fonction: str, *args: str) -> str:
        """Appelle la cible « essai ». Entrées : fonction, args. Sortie : texte rendu. Dépendances : appel."""
        return self.appel("essai", fonction, *args)

    def lanceur(self, fonction: str, *args: str) -> str:
        """Appelle la cible « lanceur ». Entrées : fonction, args. Sortie : texte rendu. Dépendances : appel."""
        return self.appel("lanceur", fonction, *args)

    def injecter(self, **valeurs) -> None:
        """Remplace des entrées des sources du lanceur. Entrées : valeurs, propriétés de Sources. Sortie : aucune.
        Dépendances : essai_ipc."""
        self.essai_ipc("injecter", json.dumps(valeurs))

    def etat(self) -> dict:
        """État du lanceur décodé du JSON de lanceur.etat. Sortie : dictionnaire. Dépendances : lanceur."""
        return json.loads(self.lanceur("etat"))

    def jusqua(self, condition, message: str):
        """Attend qu'une condition rende une valeur vraie et la rend.

        Entrées : condition, fonction sans argument ; message, ce qui est attendu. Sortie : la valeur rendue.
        Erreurs : échec du test au délai, avec le journal. Dépendances : journal.
        """
        fin = time.monotonic() + DELAI
        while time.monotonic() < fin:
            valeur = condition()
            if valeur:
                return valeur
            time.sleep(0.05)
        self.fail(f"{message} attendu :\n{self.journal()}")

    def ouvrir(self) -> dict:
        """Ouvre le lanceur et attend que son cadre soit posé à la taille de l'accueil.

        Entrées : aucune. Sortie : l'état. Erreurs : échec au délai. Dépendances : lanceur, etat, jusqua.
        """
        self.lanceur("ouvrir")
        return self.jusqua(lambda: (e := self.etat())["fenetre"] and abs(e["largeur"] - 700) < 1 and e, "accueil posé")

    def taper(self, texte: str) -> None:
        """Ajoute du texte à la saisie. Entrée : texte. Sortie : aucune. Dépendances : lanceur."""
        self.lanceur("taper", texte)

    def touche(self, *noms: str) -> None:
        """Presse des touches dans l'ordre. Entrée : noms (« down », « tab », « escape »…). Dépendances : lanceur."""
        for nom in noms:
            self.lanceur("touche", nom)

    def test_ouvre_sur_accueil(self):
        """Vérifie que le lanceur s'ouvre sur l'accueil, la plaque sur le premier médaillon, et qu'Entrée y lance
        l'application la plus utilisée (ici la première des rôles, Firefox, ouverte : elle est amenée), note l'usage et
        ferme.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : ouvrir, touche, etat, attendre.
        """
        e = self.ouvrir()
        self.assertEqual((e["vue"], e["saisie"], e["sel"]["zone"], e["sel"]["index"]), ("accueil", "", "medaillons", 0))
        self.assertEqual(e["medaillons"][:3], ["app:firefox", "app:kitty", "app:org.kde.dolphin"])
        self.assertEqual(len(e["puces"]), 3)
        self.assertAlmostEqual(e["hauteur"], 330, delta=1)
        self.touche("return")
        self.attendre("essai : exécuté amener 0xa2")
        self.jusqua(lambda: not self.etat()["ouvert"], "lanceur fermé")
        self.assertEqual(json.loads((self.dir / "lanceur.json").read_text())["app:firefox"]["n"], 1)

    def test_premiere_lettre_scinde(self):
        """Vérifie que la première lettre scinde le cadre : vue « scission », largeur qui rejoint 900 au ressort en
        passant par des tailles intermédiaires, hauteur 470, plaque sur la première ligne.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : ouvrir, taper, etat, jusqua.
        """
        self.ouvrir()
        self.essai_ipc("marquer")
        self.taper("f")
        e = self.jusqua(lambda: (e := self.etat())["vue"] == "scission" and abs(e["largeur"] - 900) < 1 and e,
                        "cadre de la scission")
        self.assertAlmostEqual(e["hauteur"], 470, delta=1)
        self.assertEqual((e["sel"]["zone"], e["sel"]["index"]), ("liste", 0))
        largeurs = json.loads(self.essai_ipc("largeurs"))
        self.assertGreaterEqual(len([l for l in largeurs if 720 < l < 880]), 3, largeurs)

    def test_aucun_resultat(self):
        """Vérifie qu'une saisie qui ne trouve rien laisse l'aperçu vide, qu'Entrée n'exécute rien et que le lanceur
        reste ouvert.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : ouvrir, taper, touche, etat,
        jusqua, journal.
        """
        self.ouvrir()
        self.taper("zzzz")
        e = self.jusqua(lambda: (e := self.etat())["saisie"] == "zzzz" and e, "saisie prise en compte")
        self.assertEqual((e["cles"], e["apercu"], e["principal"]), ([], [], ""))
        self.touche("return")
        time.sleep(0.5)
        e = self.etat()
        self.assertEqual((e["ouvert"], e["saisie"]), (True, "zzzz"))
        self.assertNotIn("essai : exécuté", self.journal())

    def test_effacer_revient_a_l_accueil(self):
        """Vérifie qu'Échap vide d'abord la saisie (retour à l'accueil, lanceur ouvert), puis ferme sur un champ vide.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : ouvrir, taper, touche, etat.
        """
        self.ouvrir()
        self.taper("fire")
        self.assertEqual(self.etat()["vue"], "scission")
        self.touche("escape")
        e = self.etat()
        self.assertEqual((e["ouvert"], e["saisie"], e["vue"], e["sel"]["zone"]), (True, "", "accueil", "medaillons"))
        self.touche("escape")
        self.assertFalse(self.etat()["ouvert"])

    def test_tab_entre_dans_l_apercu(self):
        """Vérifie que Tab fait entrer la sélection dans l'aperçu (bouton principal, puis → vers le suivant), qu'Échap
        la ramène sur la ligne retenue, et qu'Entrée dans l'aperçu exécute l'élément choisi.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : ouvrir, taper, touche, etat.
        """
        self.ouvrir()
        self.taper("fire")
        e = self.etat()
        self.assertEqual(e["cles"][0], "app:firefox")
        self.assertEqual(e["apercu"], ["bouton", "bouton", "bouton", "vignette", "vignette", "vignette"])
        self.touche("tab")
        self.assertEqual(self.etat()["sel"], {"zone": "apercu", "rang": 0, "index": 0, "rangee": "boutons"})
        self.touche("right")
        self.assertEqual(self.etat()["sel"]["index"], 1)
        self.touche("escape")
        e = self.etat()
        self.assertEqual((e["ouvert"], e["saisie"], e["sel"]["zone"], e["sel"]["index"]), (True, "fire", "liste", 0))
        self.touche("tab", "right", "return")
        self.attendre("essai : exécuté action firefox:new-window")

    def test_eteindre_ouvre_le_menu(self):
        """Vérifie qu'Entrée sur « Éteindre » exécute aussitôt la commande « eteindre » (dont l'IPC est
        « deconnexion ouvrir eteindre », voir test_commandes_et_pages) sans second Entrée, et ferme le lanceur : le
        menu de déconnexion porte seul l'armement. L'exécuteur d'essai journalise l'action, rien n'est lancé.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : ouvrir, taper, touche, etat, attendre.
        """
        self.ouvrir()
        self.taper("éteindre")
        e = self.etat()
        self.touche(*["down"] * e["cles"].index("cmd:eteindre"))
        e = self.etat()
        self.assertEqual((e["cles"][e["sel"]["index"]], e["principal"]), ("cmd:eteindre", "Exécuter"))
        self.touche("return")
        self.attendre("essai : exécuté commande eteindre")
        self.jusqua(lambda: not self.etat()["ouvert"], "lanceur fermé")

    def test_fenetre_disparue(self):
        """Vérifie qu'une fenêtre fermée pendant l'ouverture quitte la liste et l'aperçu sans erreur, et que la
        sélection, posée en dernière ligne, est bornée à la nouvelle dernière ligne.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : ouvrir, taper, touche, etat,
        injecter, jusqua, journal.
        """
        self.ouvrir()
        self.taper("fire")
        cles = self.etat()["cles"]
        self.assertEqual(cles[:4], ["app:firefox", "fen:0xa1", "fen:0xa2", "fen:0xa3"])
        self.jusqua(lambda: self.etat()["vignettes"] == 3, "trois vignettes affichées")
        self.touche(*["down"] * (len(cles) - 1))
        self.assertEqual(self.etat()["sel"]["index"], len(cles) - 1)
        self.injecter(fenetres=[f for f in FENETRES if f["adresse"] != "0xa3"])
        e = self.jusqua(lambda: (e := self.etat()) and "fen:0xa3" not in e["cles"] and e, "fenêtre retirée")
        self.assertEqual(len(e["cles"]), len(cles) - 1)
        self.assertEqual((e["sel"]["zone"], e["sel"]["index"], e["sel"]["rang"]), ("liste", len(cles) - 2, len(cles) - 2))
        self.touche(*["up"] * len(cles))
        e = self.etat()
        self.assertEqual((e["cles"][e["sel"]["index"]], e["vignettes"]), ("app:firefox", 2))
        time.sleep(0.3)
        for motif in ("TypeError", "ReferenceError", "Error:", "WARN scene", "WARN qml"):
            self.assertNotIn(motif, self.journal())

    def choisie(self) -> str:
        """Clé du résultat retenu dans la liste. Entrées : aucune. Sortie : la clé. Dépendances : etat."""
        e = self.etat()
        return e["cles"][e["sel"]["index"]]

    def test_selection_suit_le_resultat(self):
        """Vérifie que la sélection reste sur la fenêtre visée quand une autre, placée avant elle, disparaît puis
        revient.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : ouvrir, taper, touche, injecter,
        choisie, etat, jusqua.
        """
        self.ouvrir()
        self.taper("fire")
        self.touche("down", "down")
        self.assertEqual(self.choisie(), "fen:0xa2")
        self.injecter(fenetres=[f for f in FENETRES if f["adresse"] != "0xa1"])
        self.jusqua(lambda: "fen:0xa1" not in self.etat()["cles"], "fenêtre retirée")
        self.assertEqual((self.choisie(), self.etat()["sel"]["index"]), ("fen:0xa2", 1))
        self.injecter(fenetres=FENETRES)
        self.jusqua(lambda: "fen:0xa1" in self.etat()["cles"], "fenêtre revenue")
        self.assertEqual((self.choisie(), self.etat()["sel"]["index"]), ("fen:0xa2", 2))

    def test_frappe_remet_en_tete(self):
        """Vérifie qu'une nouvelle frappe remet la sélection en tête, même si le résultat retenu reste dans la liste,
        et que le résultat de tête est ensuite suivi.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : ouvrir, taper, touche, injecter,
        choisie, etat, jusqua.
        """
        self.ouvrir()
        self.taper("fir")
        self.touche("down", "down")
        self.taper("e")
        self.assertEqual((self.etat()["sel"]["index"], self.choisie()), (0, "app:firefox"))
        self.injecter(entrees=[entree("fire", "Fire"), *ENTREES])
        self.jusqua(lambda: "app:fire" in self.etat()["cles"], "application ajoutée")
        self.assertEqual(self.choisie(), "app:firefox")

    def test_vignette_suivie(self):
        """Vérifie que la vignette choisie dans l'aperçu garde sa fenêtre quand une vignette placée avant elle disparaît.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : ouvrir, taper, touche, injecter,
        etat, jusqua, attendre.
        """
        self.ouvrir()
        self.taper("fire")
        self.touche("tab", "up", "right")
        self.assertEqual(self.etat()["sel"], {"zone": "apercu", "rang": 0, "index": 1, "rangee": "vignettes"})
        self.injecter(fenetres=[f for f in FENETRES if f["adresse"] != "0xa2"])
        self.jusqua(lambda: "fen:0xa2" not in self.etat()["cles"], "fenêtre retirée")
        self.assertEqual(self.etat()["sel"], {"zone": "apercu", "rang": 0, "index": 0, "rangee": "vignettes"})
        self.touche("return")
        self.attendre("essai : exécuté amener 0xa1")

    def test_apercu_disparu_revient_a_la_liste(self):
        """Vérifie que la disparition du résultat dont on parcourt l'aperçu ramène la sélection à la liste, sans
        désigner l'aperçu du voisin.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : ouvrir, taper, touche, injecter,
        etat, jusqua.
        """
        self.ouvrir()
        self.taper("fire")
        self.touche("down", "tab")
        self.assertEqual(self.etat()["sel"]["zone"], "apercu")
        self.injecter(fenetres=[f for f in FENETRES if f["adresse"] != "0xa1"])
        self.jusqua(lambda: "fen:0xa1" not in self.etat()["cles"], "fenêtre retirée")
        self.assertEqual(self.etat()["sel"], {"zone": "liste", "rang": 1, "index": 1})

    def test_calcul_prend_la_tete(self):
        """Vérifie qu'un calcul arrivé en tête prend la sélection tant que rien n'a bougé, et la laisse au résultat
        retenu sinon.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : ouvrir, taper, touche, injecter,
        choisie, etat, jusqua.
        """
        fenetres = [dict(FENETRES[3], adresse=a, titre=t) for a, t in (("0xc1", "12*3 devis"), ("0xc2", "12*3 facture"))]
        muet, parle = {"valeur": "", "expression": ""}, {"valeur": "36", "expression": "12*3"}
        self.injecter(entrees=[], fenetres=fenetres, calcul=muet)
        self.ouvrir()
        self.taper("12*3")
        self.assertEqual(self.choisie(), "fen:0xc1")
        self.injecter(calcul=parle)
        self.jusqua(lambda: "calc" in self.etat()["cles"], "calcul arrivé")
        self.assertEqual(self.choisie(), "calc")
        self.injecter(calcul=muet)
        self.jusqua(lambda: "calc" not in self.etat()["cles"], "calcul parti")
        self.touche("down")
        self.assertEqual(self.choisie(), "fen:0xc2")
        self.injecter(calcul=parle)
        self.jusqua(lambda: "calc" in self.etat()["cles"], "calcul revenu")
        self.assertEqual(self.choisie(), "fen:0xc2")

    def test_frappe_change_la_tete(self):
        """Vérifie qu'une frappe qui change la tête de liste y pose la sélection, quand l'ancienne tête reste plus bas,
        et que la nouvelle tête est la ligne suivie ensuite.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : ouvrir, taper, injecter, choisie,
        etat, jusqua.
        """
        noms = [entree("fa-fi", "Fa Fi"), entree("fichiers", "Fichiers"), entree("firefox", "Firefox")]
        self.injecter(entrees=noms, fenetres=[])
        self.ouvrir()
        self.taper("f")
        self.assertEqual(self.choisie(), "app:fa-fi")
        self.taper("i")
        time.sleep(0.2)   # un tour de boucle au moins : la sélection suivie ne doit pas bouger après coup
        self.assertEqual((self.etat()["sel"]["index"], self.choisie()), (0, "app:fichiers"))
        self.injecter(entrees=[entree("fiche", "Fiche"), *noms])
        self.jusqua(lambda: "app:fiche" in self.etat()["cles"], "application ajoutée")
        self.assertEqual(self.choisie(), "app:fichiers")

    def test_voisin_herite_suivi(self):
        """Vérifie que le voisin qui prend la place d'un résultat disparu est suivi à son tour.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : ouvrir, taper, injecter, choisie,
        etat, jusqua.
        """
        fen = lambda a, t: dict(FENETRES[3], adresse=a, titre=t)
        a, b, c = fen("0xd1", "zed b"), fen("0xd2", "zed c"), fen("0xd3", "zed a")
        self.injecter(entrees=[], fenetres=[a, b])
        self.ouvrir()
        self.taper("zed")
        self.assertEqual(self.choisie(), "fen:0xd1")
        self.injecter(fenetres=[b])
        self.jusqua(lambda: self.etat()["cles"] == ["fen:0xd2"], "fenêtre retirée")
        self.injecter(fenetres=[b, c])
        self.jusqua(lambda: len(self.etat()["cles"]) == 2, "fenêtre ajoutée")
        self.assertEqual(self.choisie(), "fen:0xd2")

    def test_action_apres_retrait_du_calque(self):
        """Vérifie qu'à la fermeture la fenêtre reste le temps de son fondu de sortie (sortant), puis est déchargée et
        son calque retiré ; qu'une réouverture pendant la sortie reprend la même fenêtre ; et qu'une action choisie ne
        part qu'une fois le calque retiré par Hyprland (closelayer), quand le clavier du lanceur est rendu : c'est ce
        qui laisse à la galerie, ouverte depuis le lanceur, le clavier qu'elle prend (recette 2).

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : ouvrir, lanceur, taper, touche,
        etat, attendre, jusqua, journal.
        """
        self.ouvrir()
        self.lanceur("fermer")
        e = self.etat()
        self.assertEqual((e["ouvert"], e["sortant"], e["fenetre"]), (False, True, True))
        self.attendre("essai : calque retiré")
        self.assertEqual((self.etat()["sortant"], self.etat()["fenetre"]), (False, False))
        self.ouvrir()
        self.lanceur("fermer")
        self.lanceur("ouvrir")
        e = self.etat()
        self.assertEqual((e["ouvert"], e["sortant"], e["fenetre"]), (True, False, True))
        self.ouvrir()
        self.taper("galerie")
        self.assertEqual(self.etat()["cles"][0], "cmd:galerie")
        self.touche("return")
        self.attendre("essai : exécuté commande galerie")
        # L'action part dans la notification même du retrait : la coque d'essai, abonnée après le lanceur au même
        # événement, écrit « calque retiré » juste après « exécuté », sans autre ligne entre les deux.
        lignes = self.journal().splitlines()
        i = max(n for n, l in enumerate(lignes) if "exécuté commande galerie" in l)
        self.assertIn("essai : calque retiré", lignes[i + 1] if i + 1 < len(lignes) else "", lignes[i - 2:])
        self.assertFalse(self.etat()["differee"])

    def test_reouverture_annule_l_action(self):
        """Vérifie qu'une réouverture pendant la sortie annule l'action qui attendait le retrait du calque : Entrée
        sur « Galerie » ferme le lanceur et met l'action en attente ; rouvert aussitôt, il n'a plus d'action en attente,
        et rien n'est exécuté, ni au retrait d'un calque ni à la garde d'une seconde.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion ; test sauté si le calque a été retiré avant la
        réouverture (session trop lente pour le scénario). Dépendances : ouvrir, taper, touche, lanceur, etat, journal.
        """
        self.ouvrir()
        self.taper("galerie")
        self.assertEqual(self.etat()["cles"][0], "cmd:galerie")
        self.touche("return")
        self.lanceur("ouvrir")
        e = self.etat()
        if "essai : exécuté" in self.journal():
            self.skipTest("calque retiré avant la réouverture : le scénario n'a pas pu être joué")
        self.assertEqual((e["ouvert"], e["sortant"], e["differee"]), (True, False, False))
        time.sleep(1.3)
        self.assertNotIn("essai : exécuté", self.journal())
        self.assertTrue(self.etat()["ouvert"])

    def test_ferme_libere(self):
        """Vérifie qu'après fermeture la fenêtre du lanceur n'existe plus (LazyLoader), et qu'elle se reconstruit à la
        réouverture sur l'accueil, saisie vide.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : ouvrir, taper, lanceur, etat.
        """
        self.ouvrir()
        self.taper("kit")
        self.lanceur("fermer")
        e = self.jusqua(lambda: (e := self.etat()) and not e["fenetre"] and e, "fenêtre détruite")
        self.assertFalse(e["ouvert"])
        e = self.ouvrir()
        self.assertEqual((e["saisie"], e["vue"]), ("", "accueil"))

    def test_namespace_propre(self):
        """Vérifie que le calque du lanceur porte son propre namespace, dunei-attention-lanceur, et que son action en
        attente ne part pas au retrait d'un calque dunei-attention (la galerie) mais à celui de son propre calque
        (L2-74 g). Le retrait de la galerie est simulé par l'IPC evenement, qui appelle Scene.surEvenement comme le
        ferait Hyprland.rawEvent ; celui du lanceur est le vrai.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion ; test sauté si le calque du lanceur a été
        retiré avant la simulation (session trop lente pour le scénario). Dépendances : ouvrir, taper, touche,
        essai_ipc, etat, attendre, journal, hyprctl.
        """
        self.ouvrir()
        calques = subprocess.run(["hyprctl", "layers", "-j"], capture_output=True, text=True, timeout=DELAI).stdout
        self.assertIn('"namespace": "dunei-attention-lanceur"', calques)
        self.assertNotIn('"namespace": "dunei-attention"', calques)
        self.taper("galerie")
        self.touche("return")
        if self.essai_ipc("evenement", "closelayer", "dunei-attention") != "ok":
            self.skipTest("calque retiré avant la simulation : le scénario n'a pas pu être joué")
        self.assertNotIn("essai : exécuté", self.journal())
        self.attendre("essai : exécuté commande galerie")
        self.assertIn("essai : calque retiré", self.journal())

    def test_saisie_gardee_pendant_le_fondu(self):
        """Vérifie que la saisie survit au fondu de sortie, pour que le cadre ne repasse pas à l'accueil en s'effaçant,
        et qu'elle n'est vidée qu'au retrait du calque.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : ouvrir, taper, lanceur, etat,
        attendre, jusqua.
        """
        self.ouvrir()
        self.taper("kit")
        self.lanceur("fermer")
        e = self.etat()
        self.assertEqual((e["ouvert"], e["sortant"], e["saisie"], e["vue"]), (False, True, "kit", "scission"))
        self.attendre("essai : calque retiré")
        self.jusqua(lambda: self.etat()["saisie"] == "", "saisie vidée après le fondu")

    def test_position_au_tiers(self):
        """Vérifie que le cadre du lanceur est tenu au tiers haut de l'écran, bord haut fixe : son haut vaut
        max(cotes.retrait, round(hauteur / 3 − cotes.scission.height / 2)), à l'accueil comme à la scission.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : ouvrir, taper, etat, jusqua,
        hyprctl (moniteur focalisé), generated/coque-tokens.json (space.scale).
        """
        moniteurs = json.loads(subprocess.run(["hyprctl", "monitors", "-j"], capture_output=True, text=True,
                                              timeout=DELAI).stdout)
        m = next(m for m in moniteurs if m["focused"])
        hauteur = (m["width"] if m["transform"] % 2 else m["height"]) / m["scale"]
        retrait = json.loads((ROOT / "generated" / "coque-tokens.json").read_text())["space"]["scale"][2]
        attendu = max(retrait, round(hauteur / 3 - 470 / 2))
        self.assertEqual(self.ouvrir()["haut"], attendu)
        self.taper("fire")
        self.jusqua(lambda: abs(self.etat()["largeur"] - 900) < 1, "scission posée")
        self.assertEqual(self.etat()["haut"], attendu)


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class ClavierTest(FenetreTest):
    """Le chemin réel des touches (champ, Keys, Recherche, Lanceur.touche), pressées par QtTest dans un CadreLanceur
    hors écran (plateforme offscreen, sans compositeur) : aucun clavier de la session n'est pris."""

    essai = ROOT / "coque" / "Lanceur" / "essai" / "clavier"
    environnement = {"WAYLAND_DISPLAY": None, "HYPRLAND_INSTANCE_SIGNATURE": None, "QT_QPA_PLATFORM": "offscreen"}

    def setUp(self):
        """Lance la coque hors écran sans la garde du plein écran (rien ne s'affiche).

        Entrées : aucune. Sortie : aucune. Erreurs : échec si la coque n'est pas prête. Dépendances : EssaiCoque.setUp,
        installer, lancer, attendre, injecter, ENTREES, FENETRES.
        """
        EssaiCoque.setUp(self)
        self.installer(55)
        self.lancer(self.dir)
        self.attendre("essai : prêt")
        self.injecter(entrees=ENTREES, fenetres=FENETRES,
                      cheminRoles=str(ROOT / "config" / "hypr" / "donnees" / "roles.lua"),
                      ipc=[QS, "ipc", "--pid", str(self.proc.pid), "call"])

    def cle(self, *noms: str) -> None:
        """Presse de vraies touches dans le cadre. Entrée : noms. Sortie : aucune. Dépendances : essai_ipc."""
        for nom in noms:
            self.essai_ipc("cle", nom)

    def test_namespace_propre(self):
        """Sans objet hors écran : aucune fenêtre de calque n'y est construite."""

    def test_position_au_tiers(self):
        """Sans objet hors écran : aucune fenêtre de calque n'y est construite."""

    def test_saisie_gardee_pendant_le_fondu(self):
        """Sans objet hors écran : aucune fenêtre de calque n'y est construite."""

    def test_touches_ignorees_lanceur_ferme(self):
        """Vérifie, par de vraies touches, qu'un cadre encore affiché lanceur fermé (le fondu de sortie) ne traite
        aucune touche : ni la frappe ni la sélection ne changent (L2-74 b). La coque d'essai garde son cadre après la
        fermeture (IPC tenir), comme FenetreScene le garde pendant le fondu.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : lanceur, essai_ipc, cle, etat,
        jusqua.
        """
        self.essai_ipc("tenir")
        self.lanceur("ouvrir")
        self.jusqua(lambda: self.etat()["ouvert"], "lanceur ouvert")
        self.lanceur("fermer")
        sel = self.etat()["sel"]
        self.cle("a")
        self.cle("return")
        e = self.etat()
        self.assertEqual((e["ouvert"], e["saisie"], e["sel"]), (False, "", sel))
        self.assertNotIn("essai : exécuté", self.journal())

    def test_echap_par_le_vrai_chemin(self):
        """Vérifie, par de vraies touches, qu'Échap ramène l'aperçu à la liste sans vider le champ, puis vide la saisie
        et le champ (accueil), puis ferme ; Tab entre dans l'aperçu au lieu de déplacer le focus.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : lanceur, taper, cle, etat, jusqua.
        """
        self.lanceur("ouvrir")
        self.jusqua(lambda: self.etat()["ouvert"], "lanceur ouvert")
        self.taper("fire")
        self.cle("tab")
        self.assertEqual(self.etat()["sel"]["zone"], "apercu")
        self.assertEqual(self.essai_ipc("focus"), "true")
        self.cle("escape")
        e = self.etat()
        self.assertEqual((e["ouvert"], e["saisie"], e["sel"]["zone"]), (True, "fire", "liste"))
        self.cle("escape")
        e = self.etat()
        self.assertEqual((e["ouvert"], e["saisie"], e["vue"]), (True, "", "accueil"))
        self.cle("escape")
        self.assertFalse(self.etat()["ouvert"])

    def test_plaque_suit_la_liste_qui_defile(self):
        """Vérifie qu'après une rafale de ↓ sans attente sur une liste plus haute que la vue, une fois les ressorts posés,
        la plaque coïncide avec la ligne retenue à 1 px près, à sa hauteur, et que la ligne est visible.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : lanceur, taper, etat, essai_ipc, jusqua, QS.
        """
        self.lanceur("ouvrir")
        self.jusqua(lambda: self.etat()["ouvert"], "lanceur ouvert")
        self.taper("e")
        reperes = lambda: json.loads(self.essai_ipc("reperes") or "null")
        r = self.jusqua(lambda: (r := reperes()) and abs(r["largeur"] - 900) < 1 and r, "scission posée")
        n = len(self.etat()["cles"])
        visibles = (r["bas"] - r["haut"]) / 44
        self.assertGreater(n, visibles + 2, r)
        # Rafale : les appels partent sans attendre la réponse du précédent, comme une répétition du clavier.
        rafale = [subprocess.Popen([QS, "ipc", "--pid", str(self.proc.pid), "call", "lanceur", "touche", "down"])
                  for _ in range(n + 3)]
        for p in rafale:
            p.wait(timeout=DELAI)
        cible = n - 1
        for essai in range(2):
            self.jusqua(lambda: self.etat()["sel"]["rang"] == cible, "dernière ligne retenue")
            time.sleep(1.5)
            r = reperes()
            self.assertIsNotNone(r["ligne"], r)
            self.assertAlmostEqual(r["plaque"], r["ligne"], delta=1, msg=r)
            self.assertAlmostEqual(r["hauteur"], 44, delta=1, msg=r)
            self.assertGreaterEqual(r["ligne"], r["haut"] - 1, r)
            self.assertLessEqual(r["ligne"] + 44, r["bas"] + 1, r)
            # Puis la rafale inverse, jusqu'à la première ligne.
            rafale = [subprocess.Popen([QS, "ipc", "--pid", str(self.proc.pid), "call", "lanceur", "touche", "up"])
                      for _ in range(n + 3)]
            for p in rafale:
                p.wait(timeout=DELAI)
            cible = 0

    def test_ligne_suivie_visible(self):
        """Vérifie que la ligne retenue reste visible sous la plaque quand des résultats apparaissent avant elle, sans
        touche, sur une liste plus haute que la vue.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : lanceur, taper, touche, etat,
        injecter, essai_ipc, jusqua.
        """
        fen = lambda i, t: dict(FENETRES[3], adresse=f"0xe{i:02d}", titre=f"zed {t} {i:02d}")
        bas = [fen(i, "m") for i in range(14)]
        self.injecter(entrees=[], fenetres=bas)
        self.lanceur("ouvrir")
        self.taper("zed")
        self.jusqua(lambda: len(self.etat()["cles"]) == 14, "quatorze fenêtres")
        self.touche(*["down"] * 13)
        self.injecter(fenetres=bas + [fen(i, "a") for i in range(20, 25)])
        self.jusqua(lambda: self.etat()["sel"]["rang"] == 18, "ligne suivie")
        time.sleep(1.5)
        r = json.loads(self.essai_ipc("reperes"))
        self.assertIsNotNone(r["ligne"], r)
        self.assertAlmostEqual(r["plaque"], r["ligne"], delta=1, msg=r)
        self.assertGreaterEqual(r["ligne"], r["haut"] - 1, r)
        self.assertLessEqual(r["ligne"] + 44, r["bas"] + 1, r)

    def test_fleches_et_nouvelle_instance(self):
        """Vérifie, par de vraies touches, que → entre dans l'aperçu sur le premier bouton, que ↑ monte aux vignettes,
        que ← au bord revient à la liste, et que Ctrl + Entrée sur kitty lance une nouvelle instance et ferme.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : lanceur, taper, cle, etat,
        attendre, jusqua, journal.
        """
        self.lanceur("ouvrir")
        self.jusqua(lambda: self.etat()["ouvert"], "lanceur ouvert")
        self.taper("fire")
        self.cle("right")
        self.assertEqual(self.etat()["sel"], {"zone": "apercu", "rang": 0, "index": 0, "rangee": "boutons"})
        self.cle("up")
        self.assertEqual(self.etat()["sel"]["rangee"], "vignettes")
        self.cle("left")
        self.assertEqual(self.etat()["sel"], {"zone": "liste", "rang": 0, "index": 0})
        self.touche("escape")
        self.taper("kitty")
        e = self.etat()
        self.assertEqual((e["cles"][0], e["boutons"]), ("app:kitty", ["Amener", "Nouvelle fenêtre"]))
        self.cle("ctrl+return")
        self.attendre("essai : exécuté nouvelle kitty")
        self.jusqua(lambda: not self.etat()["ouvert"], "lanceur fermé")
        for motif in ("TypeError", "ReferenceError", "Error:", "WARN qml"):
            self.assertNotIn(motif, self.journal())

    def test_ctrl_entree_extrait_l_archive(self):
        """Par de vraies touches : Ctrl + Entrée extrait l'archive trouvée par son nom, Entrée celle demandée par le verbe (L4-32)."""
        (self.dir / "liste").write_text("photos.zip/0\n\nf/Reçus/photos.zip\n")
        self.essai_ipc("injecter", json.dumps({"commandeFichiers": ["cat", str(self.dir / "liste")], "maison": "/maison"}))
        for saisie, cle, boutons, touche in (("photos.zip", "fic:", ["Ouvrir", "Extraire", "Ouvrir le dossier"], "ctrl+return"),
                                             ("extraire", "ext:", ["Extraire", "Ouvrir", "Ouvrir le dossier"], "return")):
            with self.subTest(saisie=saisie):
                vus = self.journal().count("essai : exécuté extraire /maison/Reçus/photos.zip")
                self.lanceur("ouvrir")
                self.jusqua(lambda: self.etat()["ouvert"], "lanceur ouvert")
                self.taper(saisie)
                self.jusqua(lambda: self.etat()["cles"][:1] == [cle + "Reçus/photos.zip"], "archive en tête")
                self.assertEqual(self.etat()["boutons"], boutons)
                self.cle(touche)
                self.jusqua(lambda: self.journal().count("essai : exécuté extraire /maison/Reçus/photos.zip") > vus, "extraction lancée")
                self.jusqua(lambda: not self.etat()["ouvert"], "lanceur fermé")
        for motif in ("TypeError", "ReferenceError", "Error:", "WARN qml"):
            self.assertNotIn(motif, self.journal())

    def test_ligne_discrete_dans_l_apercu(self):
        """Vérifie, par de vraies touches, que la plaque de la ligne retenue vise la plaque neutre K2 (jamais l'accent)
        et que l'icône prend l'accent tant que le curseur est dans la liste, puis qu'une fois → entré dans l'aperçu la
        plaque garde seulement le fond neutre du survol, sans touche d'accent, et que ← ramène la marque.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : lanceur, taper, cle, essai_ipc,
        jusqua.
        """
        self.lanceur("ouvrir")
        self.jusqua(lambda: self.etat()["ouvert"], "lanceur ouvert")
        self.taper("fire")
        reperes = lambda: json.loads(self.essai_ipc("reperes") or "null")
        r = self.jusqua(reperes, "liste affichée")
        self.assertEqual((r["neutre"], r["sousCurseur"], r["toucheAccent"]), (True, True, True))
        self.cle("right")
        r = reperes()
        self.assertEqual((r["pleine"], r["neutre"], r["sousCurseur"], r["toucheAccent"]), (False, False, False, False))
        self.cle("left")
        r = reperes()
        self.assertEqual((r["neutre"], r["sousCurseur"], r["toucheAccent"]), (True, True, True))

    def test_liste_lanceur_p2(self):
        """Vérifie la marque P2 de la liste des résultats : sous le curseur, la plaque est la plaque neutre K2 et jamais
        l'aplat d'accent, le libellé prend le texte de K2 (jamais le sur-accent) et l'icône prend color.accentStandalone.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : lanceur, taper, essai_ipc, jusqua.
        """
        self.lanceur("ouvrir")
        self.jusqua(lambda: self.etat()["ouvert"], "lanceur ouvert")
        self.taper("fire")
        reperes = lambda: json.loads(self.essai_ipc("reperes") or "null")
        r = self.jusqua(reperes, "liste affichée")
        self.assertFalse(r["pleine"], r)
        self.assertTrue(r["neutre"], r)
        self.assertEqual(r["marquees"], [r["rang"]], r)
        self.assertTrue(r["texteNeutre"], r)
        self.assertTrue(r["toucheAccent"], r)

    def test_survol_retient_la_ligne(self):
        """Vérifie que seul un mouvement réel du pointeur retient la ligne survolée (D461) : le premier événement ne fait
        que situer le pointeur, un événement sans déplacement ne reprend pas la sélection au clavier, et la ligne
        survolée est la seule marquée.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : lanceur, taper, touche, etat,
        essai_ipc, jusqua.
        """
        self.lanceur("ouvrir")
        self.jusqua(lambda: self.etat()["ouvert"], "lanceur ouvert")
        self.taper("e")
        self.jusqua(lambda: json.loads(self.essai_ipc("reperes") or "null"), "liste affichée")
        rang = lambda: self.etat()["sel"]["rang"]
        self.essai_ipc("pointer", "2", "10")
        self.assertEqual(rang(), 0)
        self.essai_ipc("pointer", "2", "14")
        self.assertEqual(rang(), 2)
        self.assertEqual(json.loads(self.essai_ipc("reperes"))["marquees"], [2])
        self.touche("down")
        self.essai_ipc("pointer", "2", "14")
        self.assertEqual(rang(), 3)

    def temoin(self) -> dict | None:
        """État du témoin de défilement de la liste des résultats (voir l'IPC essai.temoin).

        Entrées : aucune. Sortie : dictionnaire, ou None lanceur fermé. Erreurs : échec sur une réponse illisible.
        Dépendances : essai_ipc.
        """
        return json.loads(self.essai_ipc("temoin") or "null")

    def test_temoin_lanceur(self):
        """Vérifie le témoin de défilement de la liste des résultats (L2-33) : il ne prend jamais le pointeur, reste
        caché tant que les résultats tiennent, et s'allume dès que trente résultats font dépasser la liste.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : injecter, lanceur, taper, temoin,
        jusqua, entree, ENTREES.
        """
        self.injecter(entrees=ENTREES + [entree(f"essai{i:02}", f"Essai {i:02}") for i in range(30)])
        self.lanceur("ouvrir")
        self.jusqua(lambda: self.etat()["ouvert"], "lanceur ouvert")
        self.taper("fire")
        t = self.jusqua(lambda: (t := self.temoin()) and self.etat()["cles"] and t, "liste affichée")
        self.assertEqual((t["saisie"], t["souris"], t["utile"]), (False, False, False))
        self.lanceur("fermer")
        self.lanceur("ouvrir")
        self.jusqua(lambda: self.etat()["ouvert"], "lanceur rouvert")
        self.taper("essai")
        t = self.jusqua(lambda: (t := self.temoin()) and t["utile"] and t, "témoin utile")
        self.assertEqual((t["saisie"], t["souris"], t["active"]), (False, False, True))

    def test_temoin_lanceur_en_bas(self):
        """Vérifie que la pilule du témoin touche le bas de sa piste quand la ligne retenue est le dernier résultat,
        quelle que soit l'origine de la ListView (point de vigilance 3 de L2-33) : son bord bas est à deux retraits du
        bas de la vue.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : injecter, lanceur, taper, cle,
        temoin, etat, jusqua, entree, ENTREES.
        """
        self.injecter(entrees=ENTREES + [entree(f"essai{i:02}", f"Essai {i:02}") for i in range(30)])
        self.lanceur("ouvrir")
        self.jusqua(lambda: self.etat()["ouvert"], "lanceur ouvert")
        self.taper("essai")
        self.jusqua(lambda: (t := self.temoin()) and t["utile"], "témoin utile")
        self.cle(*["down"] * 29)
        self.jusqua(lambda: self.etat()["sel"]["rang"] == 29, "dernier résultat retenu")
        t = self.jusqua(lambda: (t := self.temoin()) and abs(t["pouceBas"] - (t["hauteur"] - 2 * t["retrait"])) < 0.5
                        and t, "pilule au bas de la piste")
        self.assertAlmostEqual(t["pouceBas"], t["hauteur"] - 2 * t["retrait"], delta=0.5)

    def test_puce_curseur_sans_aplat(self):
        """Vérifie que la puce de l'accueil sous le curseur grandit, prend color.accentStandalone pour son contenu sans
        aucun aplat d'accent, et que la puce voisine reste au texte secondaire.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : lanceur, cle, essai_ipc, jusqua.
        """
        self.lanceur("ouvrir")
        self.jusqua(lambda: self.etat()["ouvert"], "lanceur ouvert")
        self.cle("down")
        puce = lambda: json.loads(self.essai_ipc("puce") or "null")
        p = self.jusqua(lambda: (lambda q: q if q and q["accent"] and q["echelle"] > 1 else None)(puce()), "puce en couleur")
        self.assertFalse(p["aplat"], p)
        self.assertTrue(p["voisineGrise"], p)

    def test_puce_eteindre_ouvre_le_menu(self):
        """Vérifie que la puce « Éteindre » de l'accueil, placée en tête des suggestions par un faux poids d'usage,
        n'a plus de confirmation : ↓ puis Entrée exécutent aussitôt la commande « eteindre » (dont l'IPC ouvre le menu
        de déconnexion) et ferment le lanceur ; la puce reste neutre avant l'appui.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : lanceur, injecter, cle, etat,
        essai_ipc, jusqua, attendre.
        """
        self.injecter(poids={"cmd:eteindre": 5})
        self.lanceur("ouvrir")
        self.jusqua(lambda: self.etat()["ouvert"], "lanceur ouvert")
        self.assertEqual(self.etat()["puces"][0], "cmd:eteindre")
        self.cle("down")
        self.assertEqual(self.etat()["sel"]["zone"], "puces")
        self.assertEqual(json.loads(self.essai_ipc("puce") or "null")["texte"], "Éteindre")
        self.cle("return")
        self.attendre("essai : exécuté commande eteindre")
        self.jusqua(lambda: not self.etat()["ouvert"], "lanceur fermé")

    test_ouvre_sur_accueil = test_premiere_lettre_scinde = test_effacer_revient_a_l_accueil = test_aucun_resultat = None
    test_tab_entre_dans_l_apercu = test_eteindre_ouvre_le_menu = test_fenetre_disparue = test_ferme_libere = None
    test_action_apres_retrait_du_calque = test_reouverture_annule_l_action = None
    test_selection_suit_le_resultat = test_frappe_remet_en_tete = test_vignette_suivie = None
    test_apercu_disparu_revient_a_la_liste = test_calcul_prend_la_tete = None
    test_frappe_change_la_tete = test_voisin_herite_suivi = None


class CommandesTest(unittest.TestCase):
    """Le fichier des commandes déclarées du lanceur, lu sans coque : ce test tourne aussi hors session Wayland."""

    def test_commandes_json_valide(self):
        """Vérifie que chaque commande déclarée a tous ses champs et exactement un moyen d'exécution (ipc ou commande).

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : coque/Lanceur/commandes.json.
        """
        commandes = json.loads((ROOT / "coque" / "Lanceur" / "commandes.json").read_text())
        champs = {"id", "libelle", "motsCles", "icone", "ipc", "commande", "etat"}
        for c in commandes:
            with self.subTest(c.get("id")):
                self.assertEqual(set(c), champs)
                self.assertEqual((c["ipc"] is None) + (c["commande"] is None), 1)
        self.assertEqual(len({c["id"] for c in commandes}), len(commandes))


if __name__ == "__main__":
    unittest.main()
