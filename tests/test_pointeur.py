"""Tests de la localisation du pointeur (L2-36) : position, choix de l'écran et IPC « pointeur » de la coque.

Rôle : éprouve le singleton EtatPointeur dans un vrai Quickshell, par la coque d'essai coque/Pointeur/essai, sous la
plateforme offscreen : la coque d'essai pose deux écrans de substitution, et un faux hyprctl en tête du PATH rend la
position du pointeur écrite par le test, ou échoue.
Entrées : aucune. Sorties : résultats unittest. Erreurs : échecs de test.
Dépendances : qs (Quickshell ≥ 0.3), tests.test_coque_theme (EssaiCoque).
"""
import os
import stat
import subprocess
import time
import unittest

from tests.test_coque_theme import DELAI, QS, ROOT, EssaiCoque

# Faux hyprctl : rend le contenu du fichier nommé par FAUX_POSITION, ou sort en code 1 si ce fichier contient « echec ».
FAUX_HYPRCTL = """#!/bin/sh
grep -q echec "$FAUX_POSITION" && exit 1
cat "$FAUX_POSITION"
"""


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class EtatTest(EssaiCoque, unittest.TestCase):
    """EtatPointeur sous offscreen : position lue par hyprctl, écran qui la contient, salves et refus.

    La coque d'essai pose deux écrans côte à côte, « ESSAI-1 » (1536 × 960 points logiques à l'origine) et « ESSAI-2 »
    (1920 × 1080, à x = 1536). Elle est lancée dans son propre groupe de processus, tué en entier à la fin de chaque
    essai, pour qu'aucun faux hyprctl ne lui survive.
    """

    essai = ROOT / "coque" / "Pointeur" / "essai"
    teintes = (55,)
    groupe = True

    def setUp(self):
        """Pose le faux hyprctl, lance la coque d'essai et attend qu'elle soit prête.

        Entrées : aucune. Sortie : aucune ; self.fichier est le fichier lu par le faux hyprctl.
        Erreurs : échec si la coque ne devient pas prête. Dépendances : EssaiCoque, FAUX_HYPRCTL.
        """
        super().setUp()
        self.installer(55)
        faux = self.dir.parent / "bin"
        faux.mkdir()
        (faux / "hyprctl").write_text(FAUX_HYPRCTL)
        (faux / "hyprctl").chmod(stat.S_IRWXU)
        self.fichier = self.dir.parent / "position"
        self.environnement = {"QT_QPA_PLATFORM": "offscreen", "WAYLAND_DISPLAY": None, "DISPLAY": None,
                              "HYPRLAND_INSTANCE_SIGNATURE": None, "DBUS_SESSION_BUS_ADDRESS": "disabled:",
                              "PATH": f"{faux}:{os.environ['PATH']}", "FAUX_POSITION": str(self.fichier)}
        self.lancer(self.dir)
        self.attendre("essai : prêt")

    def appel(self, cible: str, fonction: str) -> str:
        """Appelle une fonction IPC de la coque d'essai.

        Entrées : cible, « pointeur » ou « essai » ; fonction. Sortie : la sortie de qs, sans blancs.
        Erreurs : CalledProcessError si l'IPC échoue. Dépendances : qs.
        """
        return subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", cible, fonction],
                              check=True, capture_output=True, text=True, timeout=DELAI).stdout.strip()

    def etat(self) -> dict:
        """État publié par l'IPC du module. Sortie : {ecran, px, py, salve}. Erreurs : voir decoder et appel."""
        return self.decoder(lambda: self.appel("pointeur", "etat"))

    def montrer(self, position: str) -> None:
        """Écrit la position que rendra le faux hyprctl, puis appelle « pointeur montrer ».

        Entrée : position, texte rendu tel quel par le faux hyprctl (JSON, texte illisible ou « echec »).
        Sortie : aucune. Erreurs : voir appel. Dépendances : self.fichier, appel.
        """
        self.fichier.write_text(position)
        self.appel("pointeur", "montrer")

    def avertissements(self) -> int:
        """Nombre d'avertissements du module au journal. Sortie : les lignes « WARN » qui citent « pointeur : »."""
        return sum("WARN" in l and "pointeur :" in l for l in self.journal().splitlines())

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

    def salve(self, n: int) -> dict:
        """Attend que la salve n soit publiée. Sortie : l'état à cet instant. Erreurs : échec au délai."""
        return self.jusqua(lambda: (e := self.etat())["salve"] == n and e, f"salve {n} attendue")

    def test_premier_ecran(self):
        """Un point du premier écran le désigne, en coordonnées locales, et publie une salve."""
        self.montrer('{"x": 1200.0, "y": 300.0}')
        self.assertEqual(self.salve(1), {"ecran": "ESSAI-1", "px": 1200, "py": 300, "salve": 1})

    def test_second_ecran(self):
        """Un point du second écran le désigne : ses coordonnées locales retranchent son origine."""
        self.montrer('{"x": 2000.5, "y": 100.25}')
        etat = self.salve(1)
        self.assertEqual((etat["ecran"], etat["px"], etat["py"]), ("ESSAI-2", 464.5, 100.25))

    def test_hors_ecran(self):
        """Un point hors de tout écran ne publie rien et le dit au journal."""
        self.montrer('{"x": 5000, "y": 5000}')
        self.jusqua(lambda: self.avertissements() == 1, "avertissement attendu")
        etat = self.etat()
        self.assertEqual((etat["salve"], etat["ecran"]), (0, ""))

    def test_hyprctl_en_echec(self):
        """Un hyprctl en échec puis une réponse illisible ne publient rien ; la coque répond encore."""
        self.montrer("echec")
        self.jusqua(lambda: self.avertissements() == 1, "avertissement attendu après le code 1")
        self.assertEqual(self.etat()["salve"], 0)
        self.montrer("{x")
        self.jusqua(lambda: self.avertissements() == 2, "avertissement attendu après le JSON invalide")
        self.assertEqual(self.etat()["salve"], 0)

    def test_salves_successives(self):
        """Deux appels à la même position publient deux salves."""
        self.montrer('{"x": 1200, "y": 300}')
        self.salve(1)
        self.appel("pointeur", "montrer")
        self.assertEqual(self.salve(2)["ecran"], "ESSAI-1")


if __name__ == "__main__":
    unittest.main()
