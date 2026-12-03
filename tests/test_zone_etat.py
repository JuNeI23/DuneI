"""Zone d'état des applications tierces (L2-15) : zone.js et EtatZone, éprouvés dans un vrai Quickshell sans fenêtre
contre un élément SNI factice (tests/sni_factice.py). Tout passe par un bus de session privé : ni Steam ni Bitwarden
ouverts sur le vrai bus, ni la vraie coque qui tient le veilleur, ne sont jamais vus ni touchés.
Ignoré sans session Wayland ou sans Quickshell, comme les autres tests de coque.
"""
import json
import os
import signal
import subprocess
import sys
import time
import unittest

from tests.test_coque_theme import DELAI, QS, ROOT, EssaiCoque

ESSAI = ROOT / "coque" / "ZoneEtat" / "essai"
FACTICE = ROOT / "tests" / "sni_factice.py"


class BusPrive:
    """Classe à mêler aux tests : un bus de session privé par classe, et des éléments SNI factices lancés dessus.

    Elle n'est pas un test elle-même. Elle pose DBUS_SESSION_BUS_ADDRESS dans l'environnement de la coque d'essai et
    dans celui des factices, jamais dans celui du test. À mêler avant EssaiCoque, dont elle étend setUpClass.
    """

    @classmethod
    def setUpClass(cls):
        """Lance dbus-daemon --session et retient son adresse et son pid.

        Entrées : aucune. Sortie : aucune ; cls.bus_adresse, cls.bus_pid, cls.environnement mis à jour.
        Erreurs : CalledProcessError si dbus-daemon échoue. Dépendances : dbus-daemon, EssaiCoque.setUpClass.
        """
        super().setUpClass()
        sortie = subprocess.run(["dbus-daemon", "--session", "--fork", "--print-address=1", "--print-pid=1"],
                                check=True, capture_output=True, text=True).stdout.split()
        cls.bus_adresse, cls.bus_pid = sortie[0], int(sortie[1])
        cls.environnement = {**cls.environnement, "DBUS_SESSION_BUS_ADDRESS": cls.bus_adresse}

    @classmethod
    def tearDownClass(cls):
        """Tue le démon du bus privé. Entrées, sortie : aucune. Erreurs : aucune (démon déjà mort toléré)."""
        try:
            os.kill(cls.bus_pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
        super().tearDownClass()

    def setUp(self):
        """Prépare la liste des factices lancés par le test. Entrées, sortie : aucune."""
        super().setUp()
        self.factices = []

    def tearDown(self):
        """Tue chaque factice par groupe de processus, puis arrête la coque. Entrées, sortie : aucune.

        Erreurs : aucune. Dépendances : os.killpg ; mémoire « Faux binaires orphelins ».
        """
        for f in self.factices:
            try:
                os.killpg(f.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            f.wait(timeout=DELAI)
        super().tearDown()

    def lancer_factice(self, *options: str) -> subprocess.Popen:
        """Lance un élément SNI factice sur le bus privé, dans son propre groupe de processus.

        Entrée : options — celles de tests/sni_factice.py. Sortie : le processus, sa sortie standard lisible par
        ligne (journal du factice). Erreurs : OSError si python3 ne démarre pas. Dépendances : sni_factice.py.
        """
        env = {**os.environ, "DBUS_SESSION_BUS_ADDRESS": self.bus_adresse}
        f = subprocess.Popen([sys.executable, str(FACTICE), *options], env=env, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, text=True, start_new_session=True)
        self.factices.append(f)
        return f


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class ZoneEtatBase(BusPrive, EssaiCoque):
    """Base des tests de coque de la zone : lance la coque « etat » sur le bus privé et porte l'IPC « zone »."""

    essai = ESSAI / "etat"
    teintes = (55,)
    groupe = True

    def setUp(self):
        """Pose les tokens, lance la coque d'essai sur le bus privé et attend « zone : prêt ».

        Entrées, sortie : aucune. Erreurs : échec du test si la coque s'arrête ou n'annonce pas qu'elle est prête.
        Dépendances : installer, lancer, attendre.
        """
        super().setUp()
        self.installer(55)
        self.lancer(self.dir)
        self.attendre("zone : prêt")

    def zone(self, fonction: str, *args: str) -> str:
        """Appelle une fonction IPC de la cible « zone ».

        Entrées : fonction, args (chaînes). Sortie : la sortie standard. Erreurs : CalledProcessError.
        Dépendances : qs.
        """
        return subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "zone", fonction, *args],
                              check=True, capture_output=True, text=True, timeout=DELAI).stdout.strip()

    def lister(self) -> list:
        """Éléments de la zone, décodés : [{nom, attention, icone, menu}]. Dépendances : zone."""
        return json.loads(self.zone("lister"))

    def attendre_liste(self, condition) -> list:
        """Attend que la liste des éléments vérifie une condition.

        Entrée : condition — fonction de la liste vers un booléen. Sortie : la liste vérifiant la condition.
        Erreurs : échec du test au délai, avec la dernière liste et le journal. Dépendances : lister.
        """
        fin = time.monotonic() + DELAI
        while time.monotonic() < fin:
            liste = self.lister()
            if condition(liste):
                return liste
            time.sleep(0.1)
        self.fail(f"liste inattendue : {liste}\n{self.journal()}")


class ZoneJsTest(ZoneEtatBase, unittest.TestCase):
    """Les fonctions pures de zone.js, appelées par l'IPC sur des objets simulés."""

    def appeler(self, fonction: str, element: dict) -> object:
        """Appelle une fonction de zone.js sur un objet simulé. Sortie : la valeur décodée. Dépendances : zone."""
        return json.loads(self.zone("appeler", fonction, json.dumps(element)))

    def test_nom(self):
        self.assertEqual(self.appeler("nom", {"title": "Steam"}), "Steam")
        self.assertEqual(self.appeler("nom", {"title": "", "tooltipTitle": "Bitwarden", "id": "chrome_status_icon_1"}),
                         "Bitwarden")
        self.assertEqual(self.appeler("nom", {"title": "", "tooltipTitle": "", "id": "x"}), "x")

    def test_attention(self):
        for statut, attendu in ((0, False), (1, False), (2, True)):
            self.assertIs(self.appeler("attention", {"status": statut}), attendu)

    def test_clic_ouvre_menu(self):
        self.assertIs(self.appeler("clicOuvreMenu", {"hasMenu": True}), True)
        self.assertIs(self.appeler("clicOuvreMenu", {"hasMenu": False}), False)


class EtatZoneTest(ZoneEtatBase, unittest.TestCase):
    """EtatZone suit les éléments SNI du bus privé."""

    def test_arrivee(self):
        self.lancer_factice()
        liste = self.attendre_liste(lambda l: len(l) == 1)
        self.assertEqual(liste[0]["nom"], "Factice")
        self.assertFalse(liste[0]["attention"])
        self.assertTrue(liste[0]["menu"])

    def test_nom_infobulle(self):
        self.lancer_factice("titre-vide")
        self.assertEqual(self.attendre_liste(lambda l: len(l) == 1)[0]["nom"], "Factice")

    def test_attention_bascule(self):
        f = self.lancer_factice()
        self.attendre_liste(lambda l: len(l) == 1)
        f.send_signal(signal.SIGUSR1)
        self.attendre_liste(lambda l: l and l[0]["attention"])
        f.send_signal(signal.SIGUSR1)
        self.attendre_liste(lambda l: l and not l[0]["attention"])

    def test_attention_pixmap(self):
        # Icône en pixmap et bascules rapides : la coque reste vivante et l'élément reste listé.
        f = self.lancer_factice("pixmap", "attention")
        self.attendre_liste(lambda l: len(l) == 1)
        for _ in range(10):
            f.send_signal(signal.SIGUSR1)
            time.sleep(0.1)
        self.assertIsNone(self.proc.poll(), self.journal())
        self.assertEqual(len(self.lister()), 1)

    def test_depart(self):
        f = self.lancer_factice()
        self.attendre_liste(lambda l: len(l) == 1)
        os.killpg(f.pid, signal.SIGKILL)
        self.attendre_liste(lambda l: l == [])

    def test_ordre_arrivee(self):
        premier = self.lancer_factice("nom=Alpha")
        self.attendre_liste(lambda l: len(l) == 1)
        self.lancer_factice("nom=Beta")
        liste = self.attendre_liste(lambda l: len(l) == 2)
        self.assertEqual([e["nom"] for e in liste], ["Alpha", "Beta"])
        self.assertIsNone(premier.poll())

    def test_sans_menu(self):
        self.lancer_factice("sans-menu")
        self.assertFalse(self.attendre_liste(lambda l: len(l) == 1)[0]["menu"])


if __name__ == "__main__":
    unittest.main()
