"""Tests de l'agent du trousseau de la coque (L2-25) : AgentTrousseau et FluxTrousseau.

Rôle : lance la coque d'essai coque/Autorisation/essai/trousseau, dont l'agent parle au faux pont
tests/donnees/trousseau/faux-pont, qui rejoue des séquences relevées face au démon réel ; vérifie l'enregistrement, la
réponse et la réussite, la redemande après un mot de passe refusé, l'annulation, la fin sans réponse, la mort du pont,
la création en deux saisies et l'absence de la réponse dans l'IPC et les journaux ; puis l'îlot d'Autorisation servi par
ce même agent (coque d'essai coque/Autorisation/essai/fenetre) : textes, confirmation, échec sans faillock, pont perdu
reconstruit. Aucun essai ne lance le vrai pont ni ne prend le nom du prompter système.
Entrées : aucune. Sorties : résultats unittest. Erreurs : échecs de test.
Dépendances : qs (Quickshell ≥ 0.3), tests.test_coque_theme (EssaiCoque), python3.
"""
import json
import os
import signal
import subprocess
import time
import unittest

from tests import test_autorisation
from tests.test_coque_theme import DELAI, QS, ROOT, EssaiCoque

FAUX_PONT = ROOT / "tests" / "donnees" / "trousseau" / "faux-pont"
SECRET = "factice-7d1f"     # Mot de passe factice, qui ne doit paraître dans aucun journal ni dans l'IPC.
INCORRECT = "The unlock password was incorrect"


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class AgentTrousseauTest(EssaiCoque, unittest.TestCase):
    """L'agent et son flux, face au faux pont, par l'IPC de la coque d'essai sans fenêtre."""

    essai = ROOT / "coque" / "Autorisation" / "essai" / "trousseau"
    teintes = ()
    environnement = {"DUNEI_FAUX_PONT": str(FAUX_PONT)}

    def setUp(self):
        """Lance la coque d'essai et attend qu'elle soit prête.

        Entrées : aucune. Sortie : aucune ; self.proc tient la coque. Erreurs : échec du test si « essai : prêt »
        n'apparaît pas dans le délai. Dépendances : EssaiCoque.setUp, lancer, attendre.
        """
        super().setUp()
        self.lancer(self.dir)
        self.attendre("essai : prêt")

    def tearDown(self):
        """Arrête la coque, puis tue le groupe de processus de chaque faux pont lancé : aucun orphelin ne survit.

        Entrées : aucune. Sortie : aucune. Erreurs : aucune ; un groupe déjà éteint est ignoré.
        Dépendances : EssaiCoque.tearDown, pont.
        """
        self.arreter()
        for ligne in self.pont().splitlines():
            if ligne.startswith("lancement "):
                try:
                    os.killpg(int(ligne.split()[1]), signal.SIGKILL)
                except ProcessLookupError:
                    pass
        super().tearDown()

    def pont(self) -> str:
        """Journal du faux pont : lancements et lignes reçues, sans mot de passe.

        Entrées : aucune. Sortie : texte, vide avant le premier lancement. Erreurs : aucune. Dépendances : faux-pont.
        """
        journal = self.dir / "faux-pont.log"
        return journal.read_text(encoding="utf-8") if journal.exists() else ""

    def appel(self, *commande: str) -> str:
        """Appelle une fonction IPC de la coque d'essai et rend sa sortie.

        Entrée : commande, nom de la fonction et arguments. Sortie : texte rendu. Erreurs : CalledProcessError.
        Dépendances : qs.
        """
        return subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "essai", *commande], check=True,
                              capture_output=True, text=True, timeout=DELAI).stdout.strip()

    def etat(self) -> dict:
        """État de l'agent et du flux courant. Entrées : aucune. Sortie : dict. Erreurs : JSONDecodeError."""
        return json.loads(self.appel("etat"))

    def jusqua(self, condition, message: str) -> dict:
        """Attend qu'une condition sur l'état soit vraie.

        Entrées : condition, fonction de l'état ; message, rappel en cas d'échec. Sortie : l'état qui la remplit.
        Erreurs : échec du test au délai, avec le dernier état et les journaux. Dépendances : etat.
        """
        fin = time.monotonic() + DELAI
        while time.monotonic() < fin:
            e = self.etat()
            if condition(e):
                return e
            time.sleep(0.05)
        self.fail(f"{message} : {e}\n{self.journal()}\n{self.pont()}")

    def demarrer(self, scenario: str) -> dict:
        """Lance l'agent sur un scénario du faux pont et attend la demande ouverte.

        Entrée : scenario. Sortie : l'état, flux ouvert. Erreurs : échec du test. Dépendances : appel, jusqua.
        """
        self.appel("lancer", scenario)
        return self.jusqua(lambda e: e["enregistre"] and e["flux"] and e["flux"]["isResponseRequired"],
                           "demande ouverte attendue")

    def reponses(self) -> list[str]:
        """Réponses reçues par le faux pont. Entrées : aucune. Sortie : lignes « reponse reçue n ». Erreurs : aucune."""
        return [l for l in self.pont().splitlines() if l.startswith("reponse reçue")]

    def test_pret_enregistre(self):
        """Vérifie l'enregistrement après « pret » et la forme du flux d'une ouverture. Erreurs : assertion."""
        f = self.demarrer("ouvrir")["flux"]
        self.assertEqual((f["genre"], f["demande"], f["titre"], f["bouton"], f["actionId"]),
                         ("trousseau", "password", "Ouvrir le trousseau", "Ouvrir", ""))
        self.assertEqual(f["message"], "Authentication required")
        self.assertFalse(f["nouveau"] or f["repondu"] or f["isCompleted"] or f["isCancelled"], f)
        self.assertNotIn("dunei-trousseau-prompter", self.journal())

    def test_ouverture_reponse_succes(self):
        """Vérifie qu'une réponse part au pont et que la fin qui suit accorde la demande. Erreurs : assertion."""
        self.demarrer("ouvrir")
        self.appel("soumettre", SECRET)
        e = self.jusqua(lambda e: e["flux"] is None, "flux retiré attendu")
        self.assertEqual((e["succes"], e["accordes"], e["annules"], e["echecs"]), (1, 1, 0, 0))
        self.assertEqual(self.reponses(), [f"reponse reçue {len(SECRET)}"])

    def test_redemande_apres_echec(self):
        """Vérifie qu'une seconde demande après une réponse est un échec, puis une saisie rouverte sans fermer la
        demande, et que la réponse suivante l'accorde. Erreurs : assertion."""
        self.demarrer("echec")
        self.appel("soumettre", "faux")
        e = self.jusqua(lambda e: e["echecs"] == 1 and e["flux"]["isResponseRequired"], "redemande attendue")
        self.assertEqual(e["flux"]["avertissement"], INCORRECT)
        self.assertFalse(e["flux"]["isCompleted"] or e["flux"]["repondu"], e)
        self.assertEqual((e["annules"], e["accordes"]), (0, 0))
        self.appel("soumettre", SECRET)
        e = self.jusqua(lambda e: e["flux"] is None, "flux retiré attendu")
        self.assertEqual((e["succes"], e["echecs"], e["annules"]), (1, 1, 0))
        self.assertEqual(self.reponses(), ["reponse reçue 4", f"reponse reçue {len(SECRET)}"])

    def test_annulation_envoie_annule(self):
        """Vérifie que l'annulation envoie {"annule": true} et clôt la demande sans réussite. Erreurs : assertion."""
        self.demarrer("ouvrir")
        self.appel("annuler")
        e = self.jusqua(lambda e: e["flux"] is None, "flux retiré attendu")
        self.assertEqual((e["annules"], e["succes"], e["accordes"]), (1, 0, 0))
        self.assertIn('{"annule": true}', self.pont())
        self.assertEqual(self.reponses(), [])

    def test_fin_sans_reponse_annule(self):
        """Vérifie qu'une fin de session sans réponse annule le flux. Erreurs : assertion."""
        self.demarrer("fin")
        (self.dir / "fin").touch()
        e = self.jusqua(lambda e: e["flux"] is None, "flux retiré attendu")
        self.assertEqual((e["annules"], e["succes"], e["accordes"]), (1, 0, 0))

    def test_pont_mort_en_demande(self):
        """Vérifie que la mort du pont annule la demande ouverte, sans réussite, puis que l'agent relance le pont et
        se réenregistre. Erreurs : assertion."""
        self.demarrer("mort")
        (self.dir / "mort").touch()
        self.attendre("essai : clos")
        e = self.jusqua(lambda e: self.pont().count("lancement ") == 2 and e["enregistre"], "relance attendue")
        self.assertEqual((e["annules"], e["succes"], e["accordes"]), (1, 0, 0))
        self.assertIsNone(e["flux"])

    def test_creation_deux_saisies(self):
        """Vérifie la création : la première saisie reste dans la coque sous « Confirmer », la seconde, égale, part
        au pont et la fin accorde la demande. Erreurs : assertion."""
        f = self.demarrer("creer")["flux"]
        self.assertEqual((f["titre"], f["message"], f["nouveau"]), ("Créer le trousseau", "Mot de passe de session", True))
        self.appel("soumettre", SECRET)
        f = self.jusqua(lambda e: e["flux"]["titre"] == "Confirmer", "« Confirmer » attendu")["flux"]
        self.assertTrue(f["isResponseRequired"])
        self.assertFalse(f["repondu"])
        self.assertEqual(self.reponses(), [])
        self.appel("soumettre", SECRET)
        e = self.jusqua(lambda e: e["flux"] is None, "flux retiré attendu")
        self.assertEqual((e["succes"], e["echecs"]), (1, 0))
        self.assertEqual(self.reponses(), [f"reponse reçue {len(SECRET)}"])

    def test_creation_saisies_differentes(self):
        """Vérifie que deux saisies différentes donnent un échec et le retour à la première, sans rien envoyer, puis
        que deux saisies égales aboutissent. Erreurs : assertion."""
        self.demarrer("creer")
        self.appel("soumettre", SECRET)
        self.appel("soumettre", "autre")
        f = self.jusqua(lambda e: e["echecs"] == 1, "échec attendu")["flux"]
        self.assertEqual(f["titre"], "Créer le trousseau")
        self.assertTrue(f["isResponseRequired"])
        self.assertFalse(f["isCompleted"])
        self.assertEqual(self.reponses(), [])
        self.appel("soumettre", SECRET)
        self.appel("soumettre", SECRET)
        e = self.jusqua(lambda e: e["flux"] is None, "flux retiré attendu")
        self.assertEqual((e["succes"], e["echecs"]), (1, 1))
        self.assertEqual(self.reponses(), [f"reponse reçue {len(SECRET)}"])

    def test_creation_puis_confirmation(self):
        """Vérifie la séquence de gnome-keyring pour un mot de passe vide : password-new, puis confirm dans la même
        session. Le même flux se poursuit, ni clos ni échoué, et la confirmation envoie {"confirme": true} avant la
        réussite. Erreurs : assertion."""
        self.demarrer("confirmer")
        self.appel("soumettre", SECRET)
        self.appel("soumettre", SECRET)
        e = self.jusqua(lambda e: e["flux"]["demande"] == "confirm" and e["flux"]["isResponseRequired"],
                        "confirmation attendue")
        self.assertFalse(e["flux"]["isCompleted"] or e["flux"]["repondu"] or e["flux"]["nouveau"], e)
        self.assertEqual((e["echecs"], e["succes"], e["annules"], e["accordes"]), (0, 0, 0, 0))
        self.appel("soumettre", "x")
        e = self.jusqua(lambda e: e["flux"] is None, "flux retiré attendu")
        self.assertEqual((e["succes"], e["accordes"], e["annules"]), (1, 1, 0))
        self.assertIn('{"confirme": true}', self.pont())
        self.assertEqual(self.reponses(), [f"reponse reçue {len(SECRET)}"])
        self.assertNotIn("TypeError", self.journal())

    def test_fin_apres_redemande_annule(self):
        """Vérifie qu'une fin de session après une redemande restée sans réponse annule le flux : le client a lâché
        après un mot de passe faux, rien n'est accordé. Erreurs : assertion."""
        self.demarrer("lache")
        self.appel("soumettre", "faux")
        self.jusqua(lambda e: e["echecs"] == 1 and e["flux"]["isResponseRequired"], "redemande attendue")
        (self.dir / "fin").touch()
        e = self.jusqua(lambda e: e["flux"] is None, "flux retiré attendu")
        self.assertEqual((e["annules"], e["succes"], e["accordes"]), (1, 0, 0))

    def test_pont_mort_apres_reponse(self):
        """Vérifie que la mort du pont après une réponse, avant la fin, annule la demande sans jamais l'accorder.
        Erreurs : assertion."""
        self.demarrer("mortreponse")
        self.appel("soumettre", SECRET)
        e = self.jusqua(lambda e: e["flux"] is None, "flux retiré attendu")
        self.assertEqual((e["annules"], e["succes"], e["accordes"]), (1, 0, 0))
        self.assertNotIn("essai : réussi", self.journal())

    def test_perdu_sans_relance(self):
        """Vérifie qu'un pont qui perd le nom, puis sort, annule la demande et n'est pas relancé par l'agent : la
        relance revient aux reprises d'Autorisation. Erreurs : assertion."""
        self.demarrer("perdu")
        (self.dir / "perdu").touch()
        e = self.jusqua(lambda e: e["flux"] is None and not e["enregistre"], "perte attendue")
        self.assertEqual((e["annules"], e["succes"]), (1, 0))
        time.sleep(1)   # Plus de trois fois la reprise de l'essai (300 ms).
        self.assertEqual(self.pont().count("lancement "), 1, self.pont())
        self.assertFalse(self.etat()["enregistre"])

    def test_pont_jamais_enregistre(self):
        """Vérifie qu'un pont qui sort sans jamais être prêt laisse enregistre à faux, sans flux ni relance.
        Erreurs : assertion."""
        self.appel("lancer", "muet")
        self.jusqua(lambda e: "lancement " in self.pont(), "lancement attendu")
        time.sleep(1)   # Plus de trois fois la reprise de l'essai (300 ms).
        e = self.etat()
        self.assertFalse(e["enregistre"])
        self.assertIsNone(e["flux"])
        self.assertEqual(self.pont().count("lancement "), 1, self.pont())

    def verifier_tout(self) -> None:
        """Vérifie que ni l'état choisi ni le relevé de toutes les propriétés de l'agent et du flux ne portent SECRET.

        Entrées : aucune. Sortie : aucune. Erreurs : assertion, aussi si le relevé n'a pas lu le flux et l'agent
        (garde contre un relevé vide qui passerait sans rien prouver). Dépendances : appel.
        """
        tout = json.loads(self.appel("tout"))
        self.assertTrue({"titre", "isResponseRequired", "canal"} <= tout["flux"].keys(), tout)
        self.assertTrue({"commande", "flux", "pont"} <= tout["agent"].keys(), tout)
        for texte in (self.appel("etat"), json.dumps(tout, ensure_ascii=False)):
            self.assertNotIn(SECRET, texte)

    def test_reponse_jamais_en_ipc(self):
        """Vérifie que la réponse ne paraît ni dans l'IPC (état choisi et relevé de toutes les propriétés de l'agent
        et du flux) ni dans les journaux de la coque et du faux pont, en création (première saisie gardée) comme après
        un refus. Erreurs : assertion."""
        self.demarrer("creer")
        self.appel("soumettre", SECRET)
        self.jusqua(lambda e: e["flux"]["titre"] == "Confirmer", "« Confirmer » attendu")
        self.verifier_tout()
        self.appel("soumettre", SECRET)
        self.jusqua(lambda e: e["flux"] is None, "flux retiré attendu")
        self.lancer(self.dir)
        self.attendre("essai : prêt")
        self.demarrer("echec")
        self.appel("soumettre", SECRET)
        self.jusqua(lambda e: e["echecs"] == 1, "redemande attendue")
        self.verifier_tout()
        self.appel("soumettre", SECRET)
        self.jusqua(lambda e: e["flux"] is None, "flux retiré attendu")
        for texte in (self.appel("etat"), self.journal(), self.pont()):
            self.assertNotIn(SECRET, texte)


class IlotTrousseauTest(test_autorisation.ControleurTest):
    """L'îlot d'Autorisation servi par le vrai AgentTrousseau, sur le faux pont, sans fenêtre ni clavier."""

    environnement = {"DUNEI_FAUX_PONT": str(FAUX_PONT)}

    def tearDown(self):
        """Arrête la coque, puis tue le groupe de processus de chaque faux pont lancé. Entrées : aucune. Sortie : aucune.
        Erreurs : aucune ; un groupe déjà éteint est ignoré. Dépendances : EssaiCoque.tearDown, pont."""
        self.arreter()
        for ligne in self.pont().splitlines():
            if ligne.startswith("lancement "):
                try:
                    os.killpg(int(ligne.split()[1]), signal.SIGKILL)
                except ProcessLookupError:
                    pass
        super().tearDown()

    pont = AgentTrousseauTest.pont
    reponses = AgentTrousseauTest.reponses

    def ouvrir(self, scenario: str, titre: str) -> dict:
        """Démarre l'agent sur un scénario du faux pont et attend la demande ouverte dans l'îlot. Entrées : scenario,
        titre attendu. Sortie : l'état. Erreurs : échec du test au délai. Dépendances : appel, jusqua."""
        self.appel("pont", scenario)
        return self.jusqua(lambda: (e := self.etat())["ouvert"] and e["trousseau"] and e["titre"] == titre and e,
                           f"« {titre} » attendu")

    def test_ilot_bout_a_bout(self):
        """Une ouverture du trousseau monte dans l'îlot avec « Ouvrir » ; la réponse part au pont, la fin l'accorde et
        l'îlot dit « Autorisé » avant de se fermer ; la réponse ne paraît nulle part. Erreurs : assertion."""
        e = self.ouvrir("ouvrir", "Ouvrir le trousseau")
        self.assertEqual((e["bouton"], e["confirmation"]), ("Ouvrir", False))
        self.saisie()
        self.appel("soumettre", SECRET)
        self.jusqua(lambda: self.etat()["etat"] == "succes", "« Autorisé » attendu")
        self.jusqua(lambda: not self.etat()["ouvert"], "fermeture")
        self.assertEqual(self.reponses(), [f"reponse reçue {len(SECRET)}"])
        for texte in (self.appel("etat", cible="autorisation"), self.journal(), self.pont()):
            self.assertNotIn(SECRET, texte)

    def test_ilot_creation_confirmation(self):
        """Création puis confirmation : « Créer le trousseau », « Confirmer », puis la confirmation sans texte, bouton
        « Autoriser », qui part au pont et accorde la demande. Erreurs : assertion."""
        self.ouvrir("confirmer", "Créer le trousseau")
        self.saisie()
        self.appel("soumettre", SECRET)
        self.assertEqual(self.etat()["titre"], "Confirmer")
        self.appel("soumettre", SECRET)
        e = self.jusqua(lambda: (e := self.etat())["confirmation"] and e["etat"] == "saisie" and e, "confirmation attendue")
        self.assertEqual((e["titre"], e["bouton"]), ("Confirmer", "Autoriser"))
        self.appel("soumettre", "")
        self.jusqua(lambda: '{"confirme": true}' in self.pont(), "confirmation reçue par le pont")
        self.jusqua(lambda: self.etat()["etat"] == "succes", "« Autorisé » attendu")

    def test_trousseau_sans_faillock(self):
        """Ouverture, mot de passe refusé puis annulation : l'échec se montre et la saisie se rouvre, l'annulation part au
        pont, et aucun relevé de faillock n'est lancé. Erreurs : assertion."""
        self.ouvrir("echec", "Ouvrir le trousseau")
        self.saisie()
        self.appel("soumettre", SECRET)
        self.jusqua(lambda: (e := self.etat())["ligne"]["erreur"] and e["etat"] == "saisie", "échec montré")
        self.appel("annuler")
        self.jusqua(lambda: '{"annule": true}' in self.pont(), "annulation reçue par le pont")
        self.assertFalse(self.etat()["ouvert"])
        self.assertEqual(self.appel("releves"), "0")

    def test_pont_perdu_reconstruit(self):
        """Le pont qui perd son nom en demande : l'îlot se ferme sans « Autorisé », et les reprises d'Autorisation
        reconstruisent l'agent, que le pont relancé enregistre. Erreurs : assertion."""
        self.ouvrir("perdu", "Ouvrir le trousseau")
        (self.dir / "perdu").touch()
        self.jusqua(lambda: not self.etat()["ouvert"], "fermeture")
        self.assertNotEqual(self.etat()["etat"], "succes")
        self.jusqua(lambda: self.pont().count("lancement ") == 2 and self.etat()["trousseau"], "pont relancé")

    def test_pont_mort_relance_unique(self):
        """Le pont enregistré qui meurt en demande : l'îlot se ferme sans « Autorisé », et le pont est relancé une seule
        fois, par l'agent, sans reconstruction concurrente d'Autorisation. Erreurs : assertion."""
        self.ouvrir("mort", "Ouvrir le trousseau")
        (self.dir / "mort").touch()
        self.jusqua(lambda: not self.etat()["ouvert"], "fermeture")
        self.assertNotEqual(self.etat()["etat"], "succes")
        self.jusqua(lambda: self.pont().count("lancement ") == 2 and self.etat()["trousseau"], "pont relancé")
        time.sleep(1.2)     # Deux fois la reprise de l'agent (600 ms), plus de trois fois la vérification (300 ms).
        self.assertEqual(self.pont().count("lancement "), 2, self.pont())
        self.assertEqual(json.loads(self.appel("trousseauEtat"))["trousseaux"], 1)     # Agent jamais reconstruit.


# L'îlot hérite des outils du contrôleur, pas de ses essais.
for _nom in [n for n in vars(test_autorisation.ControleurTest) if n.startswith("test_")]:
    setattr(IlotTrousseauTest, _nom, None)


if __name__ == "__main__":
    unittest.main()
