"""Tests de l'aide-mémoire des raccourcis (L2-28) : décodage des liaisons, capuchon et module de la coque.

Rôle : éprouve grouper et colonnes dans un vrai Quickshell, par l'IPC de la coque d'essai
coque/Raccourcis/essai/logique, sur la capture réelle de hyprctl binds -j (tests/donnees) et des cas synthétiques ; le
capuchon (essai/capuchon) ; la lecture, la bascule et la forme animée du module (essai/fenetre), hyprctl remplacé
par un faux binaire.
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

CAPTURE = ROOT / "tests" / "donnees" / "hyprctl-binds-caladan.json"


def liaison(description="Groupe : Texte", key="A", modmask=64, keycode=0, submap=""):
    """Construit une liaison au format de hyprctl binds -j.

    Entrées : les champs utiles de la liaison. Sortie : le dictionnaire. Erreurs : aucune. Dépendances : aucune.
    """
    return {"modmask": modmask, "key": key, "keycode": keycode, "submap": submap, "description": description}


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class LogiqueTest(EssaiCoque, unittest.TestCase):
    """La logique de raccourcis.js, appelée par l'IPC d'une coque d'essai sans fenêtre."""

    essai = ROOT / "coque" / "Raccourcis" / "essai" / "logique"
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
        """Appelle une fonction de raccourcis.js et rend sa valeur décodée.

        Entrées : fonction, son nom ; args, ses arguments en JSON. Sortie : la valeur décodée. Erreurs : échec si la
        fonction lève ; CalledProcessError si l'IPC échoue. Dépendances : qs.
        """
        sortie = subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "essai", "appeler", fonction,
                                 json.dumps({"args": list(args)})], check=True, capture_output=True, text=True,
                                timeout=DELAI).stdout.strip()
        self.assertFalse(sortie.startswith("erreur"), sortie)
        return json.loads(sortie)

    def grouper(self, liaisons, disposition="gb"):
        """Appelle grouper sur une liste de liaisons.

        Entrées : liaisons, liste de dictionnaires ; disposition. Sortie : les groupes. Erreurs : voir appeler.
        """
        return self.appeler("grouper", json.dumps(liaisons), disposition)

    def ligne(self, groupes, description):
        """Retrouve une ligne par sa description.

        Entrées : groupes ; description. Sortie : la ligne. Erreurs : échec si absente.
        """
        trouvees = [l for g in groupes for l in g["lignes"] if l["description"] == description]
        self.assertEqual(len(trouvees), 1, description)
        return trouvees[0]

    def test_capture_reelle(self):
        """Vérifie le décodage de la capture réelle de caladan.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : grouper, ligne.
        """
        g = self.appeler("grouper", CAPTURE.read_text(), "gb")
        self.assertEqual([x["nom"] for x in g],
                         ["Fenêtre", "Déplacement", "Bureaux", "Applications", "Capture", "Session"])
        for desc, mods, touches in [("Focus", ["Super"], ["← ↑ → ↓"]),
                                    ("Envoyer, sans suivre", ["Super", "Shift"], ["1–4"]),
                                    ("Bureau occupé voisin", ["Super"], ["Molette"]),
                                    ("Menu de déconnexion", ["Super"], ["Échap"]),
                                    ("Ces raccourcis", ["Super"], ["/"]),
                                    ("Zone", [], ["Impr"])]:
            l = self.ligne(g, desc)
            self.assertEqual(l["touches"], touches, desc)
            self.assertEqual(l["modificateurs"], mods, desc)

    def test_filtre(self):
        """Vérifie qu'une liaison sans description, de submap ou sans « : » est écartée.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : grouper.
        """
        g = self.grouper([liaison(""), liaison(submap="verrou-initial"), liaison("Sans séparateur")])
        self.assertEqual(g, [])

    def test_interrupteurs_ignores(self):
        """Vérifie que les interrupteurs (couvercle) ne créent pas de groupe.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : grouper.
        """
        g = self.grouper([liaison("Couvercle fermé : écran désactivé", key="switch:on:Lid Switch", modmask=0)])
        self.assertEqual(g, [])

    def test_deux_points(self):
        """Vérifie que seule la première occurrence de « : » sépare le groupe.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : grouper.
        """
        g = self.grouper([liaison("Session : Ouvrir : avancé")])
        self.assertEqual(g[0]["nom"], "Session")
        self.assertEqual(g[0]["lignes"][0]["description"], "Ouvrir : avancé")

    def test_json_vide(self):
        """Vérifie qu'un tableau vide donne aucun groupe.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler.
        """
        self.assertEqual(self.appeler("grouper", "[]", "gb"), [])

    def test_json_illisible(self):
        """Vérifie qu'un JSON tronqué donne aucun groupe, sans exception.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler.
        """
        self.assertEqual(self.appeler("grouper", "{", "gb"), [])

    def test_touche_inconnue(self):
        """Vérifie qu'une touche inconnue s'affiche brute.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : grouper.
        """
        g = self.grouper([liaison("A : Calc", key="XF86Calculator"), liaison("A : Code", key="", keycode=94)])
        self.assertEqual(self.ligne(g, "Calc")["touches"], ["XF86Calculator"])
        self.assertEqual(self.ligne(g, "Code")["touches"], ["code:94"])

    def test_entrees_malformees(self):
        """Vérifie qu'un élément non objet est ignoré et qu'une liaison sans key reçoit un nom de code.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler, grouper.
        """
        self.assertEqual(self.appeler("grouper", "[null]", "gb"), [])
        sans_cle = liaison("A : Sans clé", keycode=94)
        del sans_cle["key"]
        self.assertEqual(self.ligne(self.grouper([sans_cle]), "Sans clé")["touches"], ["code:94"])

    def test_pas_de_fusion_entre_modificateurs(self):
        """Vérifie que deux liaisons de même description et de modificateurs différents restent deux lignes.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : grouper.
        """
        g = self.grouper([liaison("A : Même", modmask=64), liaison("A : Même", modmask=65)])
        self.assertEqual(len(g[0]["lignes"]), 2)

    def test_azerty(self):
        """Vérifie le code 60 de la disposition fr, rendu « : ».

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : grouper.
        """
        g = self.grouper([liaison("A : Aide", key="", keycode=60, modmask=65)], "fr")
        self.assertEqual(g[0]["lignes"][0]["modificateurs"], ["Super", "Shift"])
        self.assertEqual(g[0]["lignes"][0]["touches"], [":"])

    def test_colonnes(self):
        """Vérifie la partition contiguë minimisant la plus haute colonne.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : appeler.
        """
        groupes = [{"nom": str(i), "lignes": [{}] * n} for i, n in enumerate([7, 5, 5, 4, 3, 6])]
        self.assertEqual(self.appeler("colonnes", groupes, 4), [[0], [1], [2, 3], [4, 5]])


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class CapuchonTest(EssaiCoque, unittest.TestCase):
    """Le capuchon de touche et le glyphe Super, dans une coque d'essai sans fenêtre."""

    essai = ROOT / "coque" / "Raccourcis" / "essai" / "capuchon"
    teintes = (55,)

    def setUp(self):
        """Lance la coque d'essai et attend qu'elle soit prête.

        Entrées : aucune. Sortie : aucune ; self.proc tient la coque. Erreurs : échec si « essai : prêt » manque.
        Dépendances : EssaiCoque.setUp, installer, lancer, attendre.
        """
        super().setUp()
        self.installer(55)
        self.lancer(self.dir)
        self.attendre("essai : prêt")

    def decrire(self, nom: str) -> dict:
        """Décrit un capuchon de la coque d'essai.

        Entrées : nom, « C » ou « Super ». Sortie : le dictionnaire de la description. Erreurs : CalledProcessError
        si l'IPC échoue. Dépendances : qs.
        """
        sortie = subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "essai", "capuchon", nom],
                                check=True, capture_output=True, text=True, timeout=DELAI).stdout.strip()
        return json.loads(sortie)

    def test_largeur_minimale(self):
        """Une touche d'une lettre prend la largeur minimale du jeton et sa hauteur.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : decrire.
        """
        d = self.decrire("C")
        self.assertEqual((d["largeur"], d["hauteur"]), (22, 20))
        self.assertEqual(d["texteVisible"], 1)

    def test_super_glyphe(self):
        """Le capuchon « Super » montre quatre carrés de 5 px et aucun texte.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : decrire.
        """
        d = self.decrire("Super")
        self.assertEqual((d["carres"], d["texteVisible"], d["cote"]), (4, 0, 5))


# Faux hyprctl : rend le fichier désigné par FAUX_BINDS pour « binds -j » et la disposition gb pour « getoption ».
FAUX_HYPRCTL = """#!/bin/sh
case "$1" in
    binds) cat "$FAUX_BINDS" ;;
    getoption) echo '{"option": "input:kb_layout", "str": "gb", "set": true}' ;;
    *) exit 1 ;;
esac
"""


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class FenetreTest(EssaiCoque, unittest.TestCase):
    """Le module de l'aide-mémoire sous offscreen : lecture de hyprctl, relecture, bascule et phases de la forme.

    La coque d'essai est lancée dans son propre groupe de processus (groupe), tué en entier à la fin de chaque essai,
    pour que le faux hyprctl ne survive jamais à la coque. Elle ne voit ni le compositeur ni Hyprland : les
    événements de Hyprland sont simulés par l'IPC « essai evenement ».
    """

    essai = ROOT / "coque" / "Raccourcis" / "essai" / "fenetre"
    teintes = (55,)
    groupe = True

    def setUp(self):
        """Pose le faux hyprctl et la capture réelle, lance la coque d'essai et attend la première lecture.

        Entrées : aucune. Sortie : aucune ; self.binds est le fichier rendu par le faux hyprctl.
        Erreurs : échec si la coque ne devient pas prête. Dépendances : EssaiCoque, FAUX_HYPRCTL, CAPTURE.
        """
        super().setUp()
        self.installer(55)
        faux = self.dir.parent / "bin"
        faux.mkdir()
        (faux / "hyprctl").write_text(FAUX_HYPRCTL)
        (faux / "hyprctl").chmod(stat.S_IRWXU)
        self.binds = self.dir.parent / "binds.json"
        self.binds.write_text(CAPTURE.read_text())
        self.environnement = {"QT_QPA_PLATFORM": "offscreen", "WAYLAND_DISPLAY": None, "DISPLAY": None,
                              "HYPRLAND_INSTANCE_SIGNATURE": None, "DBUS_SESSION_BUS_ADDRESS": "disabled:",
                              "PATH": f"{faux}:{os.environ['PATH']}", "FAUX_BINDS": str(self.binds)}
        self.lancer(self.dir)
        self.attendre("essai : prêt")
        self.jusqua(lambda: self.etat()["lectures"] >= 1, "première lecture")

    def appel(self, cible: str, fonction: str, *args: str) -> str:
        """Appelle une fonction IPC de la coque d'essai.

        Entrées : cible, « essai » ou « raccourcis » ; fonction ; args, ses arguments. Sortie : la sortie de qs, sans
        blancs. Erreurs : CalledProcessError si l'IPC échoue. Dépendances : qs.
        """
        return subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", cible, fonction, *args], check=True,
                              capture_output=True, text=True, timeout=DELAI).stdout.strip()

    def etat(self) -> dict:
        """État de la coque d'essai : ouvert, groupes (noms), lectures, phase, phases, charge.

        Entrées : aucune. Sortie : le dictionnaire. Erreurs : voir appel. Dépendances : appel.
        """
        return json.loads(self.appel("essai", "etat"))

    def groupes(self) -> list:
        """Noms des groupes rendus par l'IPC du module (raccourcis etat).

        Entrées : aucune. Sortie : liste des noms. Erreurs : voir appel. Dépendances : appel.
        """
        return [g["nom"] for g in json.loads(self.appel("raccourcis", "etat"))["groupes"]]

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

    def relire(self, texte: str) -> None:
        """Change la sortie du faux hyprctl, simule configreloaded et attend la fin de la relecture.

        Entrées : texte, la nouvelle sortie de « hyprctl binds -j ». Sortie : aucune. Erreurs : voir jusqua.
        Dépendances : appel, etat.
        """
        avant = self.etat()["lectures"]
        self.binds.write_text(texte)
        self.appel("essai", "evenement", "configreloaded")
        self.jusqua(lambda: self.etat()["lectures"] > avant, "relecture")

    def test_groupes_lus(self):
        """Six groupes, dans l'ordre de la table, sont lus au démarrage."""
        self.assertEqual(self.groupes(),
                         ["Fenêtre", "Déplacement", "Bureaux", "Applications", "Capture", "Session"])
        self.assertFalse(json.loads(self.appel("raccourcis", "etat"))["ouvert"])

    def test_bascule_deux_fois(self):
        """Une seconde bascule referme sans rouvrir, et la forme revient au repos (vigilance 5)."""
        self.appel("essai", "marquer")
        self.appel("raccourcis", "basculer")
        self.assertTrue(self.etat()["ouvert"])
        e = self.jusqua(lambda: (e := self.etat())["phase"] == "repos" and e["charge"] and e, "repos ouvert")
        self.assertEqual(e["phases"], ["forme", "entree", "repos"])
        self.assertGreater(e["hauteur"], 0)
        self.appel("essai", "marquer")
        self.appel("raccourcis", "basculer")
        self.assertFalse(self.etat()["ouvert"])
        e = self.jusqua(lambda: (e := self.etat())["phase"] == "repos" and not e["charge"] and e, "repos fermé")
        self.assertEqual((e["ouvert"], e["phases"], e["masque"]), (False, ["sortie", "repos"], [0, 0, 0, 0]))
        self.assertNotRegex(self.journal(), r"TypeError|ReferenceError|Cannot read")

    def test_surface_constante(self):
        """La surface réservée ne change pas pendant l'ouverture : seule la forme bouge (D132, D134)."""
        avant = self.etat()["surface"]
        self.assertGreater(avant, 0)
        self.appel("raccourcis", "ouvrir")
        self.jusqua(lambda: (e := self.etat())["phase"] == "repos" and e["charge"], "repos ouvert")
        e = self.etat()
        self.assertEqual(e["surface"], avant)
        # Le corps ouvert est collé au bord bas de la surface.
        x, y, l, h = e["masque"]
        self.assertEqual(y + h, e["formeHauteur"])
        self.assertGreater(l, 0)

    def test_echap(self):
        """Échap reçu par la forme referme l'aide-mémoire."""
        self.appel("raccourcis", "ouvrir")
        self.jusqua(lambda: self.etat()["charge"], "forme sortie")
        self.appel("essai", "echap")
        self.jusqua(lambda: not self.etat()["ouvert"], "fermé par Échap")

    def test_relecture(self):
        """Un configreloaded relit hyprctl : les groupes suivent la nouvelle sortie."""
        liaisons = [l for l in json.loads(CAPTURE.read_text()) if l.get("description", "").startswith("Session : ")]
        self.relire(json.dumps(liaisons))
        self.assertEqual(self.groupes(), ["Session"])

    def test_json_illisible_garde(self):
        """Une sortie illisible après une lecture valide garde les groupes précédents."""
        self.relire("{")
        self.assertEqual(len(self.groupes()), 6)
