"""Tests de la localisation du pointeur (L2-36) : position, choix de l'écran et IPC « pointeur » de la coque.

Rôle : éprouve le singleton EtatPointeur dans un vrai Quickshell, par la coque d'essai coque/Pointeur/essai, sous la
plateforme offscreen : la coque d'essai pose deux écrans de substitution, et un faux hyprctl en tête du PATH rend la
position du pointeur écrite par le test, ou échoue.
Entrées : aucune. Sorties : résultats unittest. Erreurs : échecs de test.
Dépendances : qs (Quickshell ≥ 0.3), tests.test_coque_theme (EssaiCoque).
"""
import os
import re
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


class EssaiPointeur(EssaiCoque):
    """Mise en place commune aux essais du module : coque d'essai, faux hyprctl et appels IPC.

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



@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class EtatTest(EssaiPointeur, unittest.TestCase):
    """EtatPointeur sous offscreen : position lue par hyprctl, écran qui la contient, salves et refus."""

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



@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class FormeTest(EssaiPointeur, unittest.TestCase):
    """FormePointeur sous offscreen : ondes au ressort spectacle, relance, extinction et mouvement réduit.

    La coque d'essai porte une FormePointeur liée à EtatPointeur pour l'écran « ESSAI-1 » ; l'IPC « essai » en rend le
    relevé ({px, py, actif, anneaux: [{rayon, opacite}]}) et la préférence de mouvement réduit lue par Theme.
    """

    def releve(self) -> dict:
        """Relevé de la forme d'« ESSAI-1 ». Sortie : {px, py, actif, anneaux}. Erreurs : voir decoder et appel."""
        return self.decoder(lambda: self.appel("essai", "releve"))

    def reduire(self, oui: bool) -> None:
        """Écrit la préférence de mouvement réduit par renommage, comme dunei-mouvement, et attend que Theme la lise.

        Entrée : oui, la préférence voulue. Sortie : aucune. Erreurs : échec au délai si Theme ne la lit pas.
        Dépendances : appel (« essai reduit »), jusqua.
        """
        temp = self.dir / ".mouvement.json.tmp"
        temp.write_text('{"reduit": %s}' % ("true" if oui else "false"))
        os.replace(temp, self.dir / "mouvement.json")
        attendu = "true" if oui else "false"
        self.jusqua(lambda: self.appel("essai", "reduit") == attendu, f"mouvement réduit {attendu} attendu")

    def depart(self) -> dict:
        """Attend que la première onde ait quitté son rayon de départ. Sortie : le relevé à cet instant."""
        return self.jusqua(lambda: (r := self.releve())["anneaux"][0]["rayon"] > 8 and r, "onde 0 partie attendue")

    def test_ondes_partent(self):
        """Juste après le départ, la première onde s'élargit en s'éteignant ; la troisième part après elle : encore
        éteinte, ou d'un rayon moindre, quel que soit l'instant du relevé."""
        self.montrer('{"x": 1200, "y": 300}')
        releve = self.depart()
        self.assertEqual(len(releve["anneaux"]), 3)
        self.assertTrue(releve["actif"])
        self.assertTrue(0 < releve["anneaux"][0]["opacite"] < 0.9, releve)
        premiere, troisieme = releve["anneaux"][0], releve["anneaux"][2]
        self.assertTrue(troisieme["opacite"] == 0 or troisieme["rayon"] < premiere["rayon"], releve)
        self.assertEqual((releve["px"], releve["py"]), (1200, 300))

    def test_ondes_s_eteignent(self):
        """1,6 s après le départ, les trois ondes sont éteintes et la forme est au repos."""
        self.montrer('{"x": 1200, "y": 300}')
        self.salve(1)
        time.sleep(1.6)
        releve = self.releve()
        self.assertFalse(releve["actif"], releve)
        for anneau in releve["anneaux"]:
            self.assertAlmostEqual(anneau["opacite"], 0, delta=0.01)

    def test_relance(self):
        """Une relance pendant les ondes les fait repartir de la nouvelle position, sans empiler deux salves."""
        self.montrer('{"x": 1200, "y": 300}')
        self.depart()
        time.sleep(0.4)
        avant = self.releve()["anneaux"][0]["rayon"]
        self.montrer('{"x": 400, "y": 500}')
        self.salve(2)
        releve = self.releve()
        self.assertEqual((releve["px"], releve["py"]), (400, 500))
        self.assertLess(releve["anneaux"][0]["rayon"], avant, releve)
        self.assertEqual(len(releve["anneaux"]), 3)

    def test_autre_ecran_eteint(self):
        """Une salve sur l'autre écran éteint aussitôt les ondes de celui-ci."""
        self.montrer('{"x": 1200, "y": 300}')
        self.depart()
        self.montrer('{"x": 2000, "y": 100}')
        self.salve(2)
        releve = self.releve()
        self.assertFalse(releve["actif"], releve)
        self.assertTrue(all(a["opacite"] == 0 for a in releve["anneaux"]), releve)

    def test_eteindre(self):
        """« pointeur eteindre », que dunei-capture appelle avant une capture de l'écran entier, efface aussitôt les
        ondes en vol."""
        self.montrer('{"x": 1200, "y": 300}')
        self.depart()
        self.appel("pointeur", "eteindre")
        releve = self.releve()
        self.assertFalse(releve["actif"], releve)
        self.assertTrue(all(a["opacite"] == 0 for a in releve["anneaux"]), releve)
        self.assertEqual(self.etat()["ecran"], "")

    def test_mouvement_reduit(self):
        """En mouvement réduit, un anneau unique au rayon réduit paraît vers 0,9 puis s'efface, sans s'élargir."""
        self.reduire(True)
        self.montrer('{"x": 1200, "y": 300}')
        self.salve(1)
        releves, fin = [], time.monotonic() + DELAI
        while not releves or releves[-1]["actif"]:
            self.assertLess(time.monotonic(), fin, f"extinction attendue\n{self.journal()}")
            releves.append(self.releve())
        self.assertTrue(all(len(r["anneaux"]) == 1 and r["anneaux"][0]["rayon"] == 40 for r in releves), releves)
        self.assertGreater(max(r["anneaux"][0]["opacite"] for r in releves), 0.8, releves)
        self.assertEqual(releves[-1]["anneaux"][0]["opacite"], 0, releves)

    def test_mode_fige_par_salve(self):
        """Le mouvement réduit allumé en vol garde les trois ondes de la salve : posées aussitôt à leur rayon final,
        elles finissent leur fondu au ressort réduit, sans couper d'un coup ; la salve suivante prend le nouveau mode."""
        self.montrer('{"x": 1200, "y": 300}')
        self.depart()
        bascule = self.decoder(lambda: self.appel("essai", "reduire"))
        self.assertTrue(bascule["actif"], bascule)
        self.assertEqual(len(bascule["anneaux"]), 3, bascule)
        self.assertGreater(bascule["anneaux"][0]["opacite"], 0, bascule)
        self.assertTrue(all(a["rayon"] == 72 for a in bascule["anneaux"]), bascule)
        fin = time.monotonic() + DELAI
        while (releve := self.releve())["actif"]:
            self.assertLess(time.monotonic(), fin, f"extinction attendue\n{self.journal()}")
            self.assertEqual(len(releve["anneaux"]), 3, releve)
        self.assertTrue(all(a["opacite"] == 0 for a in releve["anneaux"]), releve)
        self.appel("pointeur", "montrer")
        self.salve(2)
        self.assertEqual(len(self.releve()["anneaux"]), 1)


class CoqueTest(unittest.TestCase):
    """Vérifie, sans Quickshell, que la coque de session porte le module : ses calques et son IPC dès le démarrage."""

    def test_coque_publie_l_ipc(self):
        # La coque de session importe le module, pose ses calques après ceux de la capture (et de la vague, que le halo
        # domine) et réveille EtatPointeur à
        # son démarrage : sans cette référence, le singleton ne naîtrait qu'avec le premier calque, et l'IPC
        # « pointeur » que Hyprland appelle manquerait tant qu'aucun écran n'est présent.
        coque = re.sub(r"//.*", "", (ROOT / "coque/shell.qml").read_text(encoding="utf-8"))
        self.assertIn('import "Pointeur"', coque)
        self.assertRegex(coque, r"FenetreCapture \{\}\s*(FenetreVague \{\}\s*)?FenetrePointeur \{\}")
        demarrage = re.search(r"\n    Component\.onCompleted:\s*\{([^}]*)\}", coque)
        self.assertIsNotNone(demarrage)
        self.assertRegex(demarrage.group(1), r"\bEtatPointeur\.")
        qmldir = (ROOT / "coque/Pointeur/qmldir").read_text(encoding="utf-8").splitlines()
        for nom in ("CalquePointeur", "FenetrePointeur"):
            self.assertIn(f"{nom} 1.0 {nom}.qml", qmldir)


if __name__ == "__main__":
    unittest.main()
