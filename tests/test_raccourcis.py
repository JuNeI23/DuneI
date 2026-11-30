"""Tests du décodage des liaisons de l'aide-mémoire des raccourcis (L2-28) : logique pure de raccourcis.js.

Rôle : éprouve grouper et colonnes dans un vrai Quickshell, par l'IPC de la coque d'essai
coque/Raccourcis/essai/logique, sur la capture réelle de hyprctl binds -j (tests/donnees) et des cas synthétiques.
Entrées : aucune. Sorties : résultats unittest. Erreurs : échecs de test.
Dépendances : qs (Quickshell ≥ 0.3), tests.test_coque_theme (EssaiCoque).
"""
import json
import os
import subprocess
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
