"""Zone d'état des applications tierces (L2-15) : zone.js et EtatZone, éprouvés dans un vrai Quickshell sans fenêtre
contre un élément SNI factice (tests/sni_factice.py). Tout passe par un bus de session privé : ni Steam ni Bitwarden
ouverts sur le vrai bus, ni la vraie coque qui tient le veilleur, ne sont jamais vus ni touchés.
Ignoré sans session Wayland ou sans Quickshell, comme les autres tests de coque.
"""
import json
import os
import select
import shutil
import signal
import subprocess
import sys
import time
import unittest

from tests.test_coque_theme import DELAI, QS, ROOT, EssaiCoque

ESSAI = ROOT / "coque" / "ZoneEtat" / "essai"
FACTICE = ROOT / "tests" / "sni_factice.py"
# Garde des classes sous BusPrive : session Wayland, Quickshell, et dbus-daemon pour le bus privé.
BUS_PRET = bool(os.environ.get("WAYLAND_DISPLAY") and QS and shutil.which("dbus-daemon"))
MOTIF_BUS = "session Wayland, Quickshell et dbus-daemon requis"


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
        """Tue chaque factice par groupe de processus, ferme sa sortie, puis arrête la coque, même après une erreur.

        Entrées, sortie : aucune.

        Erreurs : aucune. Dépendances : os.killpg ; mémoire « Faux binaires orphelins ».
        """
        try:
            for f in self.factices:
                try:
                    os.killpg(f.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                f.wait(timeout=DELAI)
                f.stdout.close()
        finally:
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


@unittest.skipUnless(BUS_PRET, MOTIF_BUS)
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


@unittest.skipUnless(BUS_PRET, MOTIF_BUS)
class IconeTierceTest(BusPrive, EssaiCoque, unittest.TestCase):
    """IconeTierce : image intacte, clic, molette, pastille d'attention, opacité et taille, contre le factice."""

    essai = ESSAI / "icone"
    teintes = (55,)
    groupe = True

    def setUp(self):
        """Pose les tokens, lance la coque « icone » sur le bus privé et attend « icone : prêt ».

        Entrées, sortie : aucune. Erreurs : échec du test si la coque s'arrête. Dépendances : installer, lancer.
        """
        super().setUp()
        self.installer(55)
        self.lancer(self.dir)
        self.attendre("icone : prêt")

    def icone(self, fonction: str, *args: str) -> str:
        """Appelle une fonction IPC de la cible « icone ». Sortie : la sortie standard. Erreurs :
        CalledProcessError. Dépendances : qs."""
        return subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "icone", fonction, *args],
                              check=True, capture_output=True, text=True, timeout=DELAI).stdout.strip()

    def etat(self, condition=lambda e: True) -> dict:
        """État de l'icône, une fois la condition vérifiée.

        Entrée : condition — fonction de l'état vers un booléen. Sortie : l'état. Erreurs : échec du test au délai,
        avec le dernier état et le journal. Dépendances : icone.
        """
        fin = time.monotonic() + DELAI
        while time.monotonic() < fin:
            e = json.loads(self.icone("etat"))
            if e.get("present") and condition(e):
                return e
            time.sleep(0.1)
        self.fail(f"état inattendu : {e}\n{self.journal()}")

    def attendre_factice(self, f, texte: str, fois: int = 1) -> str:
        """Attend une ligne du journal du factice.

        Entrées : f, le factice ; texte ; fois. Sortie : tout ce que le factice a écrit jusque-là. Erreurs : échec au
        délai.
        """
        fin = time.monotonic() + DELAI
        lues = []
        while time.monotonic() < fin and sum(texte in l for l in lues) < fois:
            lues.append(f.stdout.readline())
        self.assertGreaterEqual(sum(texte in l for l in lues), fois, "".join(lues))
        return "".join(lues)

    def test_image_intacte(self):
        self.lancer_factice("pixmap")
        e = self.etat()
        self.assertEqual(e["source"], e["icone"])
        self.assertEqual(e["colorisation"], 0)
        source = (ROOT / "coque" / "ZoneEtat" / "IconeTierce.qml").read_text()
        self.assertNotIn("colorizationColor", source)
        self.assertNotIn("colorization:", source)

    def test_clic_ouvre(self):
        f = self.lancer_factice()
        self.etat()
        self.icone("cliquer", "gauche")
        self.assertTrue(self.etat(lambda e: e["ouvert"])["ouvert"])
        self.icone("cliquer", "droit")
        self.assertFalse(self.etat(lambda e: not e["ouvert"])["ouvert"])
        self.icone("defiler", "120")
        self.assertNotIn("SNI Activate", self.attendre_factice(f, "SNI Scroll"))

    def test_sans_menu_active(self):
        f = self.lancer_factice("sans-menu")
        self.etat()
        self.icone("cliquer", "gauche")
        self.attendre_factice(f, "SNI Activate")
        self.assertFalse(self.etat()["ouvert"])

    def test_molette(self):
        f = self.lancer_factice()
        self.etat()
        self.icone("defiler", "120")
        self.attendre_factice(f, "SNI Scroll")

    def test_molette_accumule(self):
        # Trois événements de pavé tactile (40) font un cran ; puis un cran franc : deux lignes en tout, jamais de 0.
        f = self.lancer_factice()
        self.etat()
        for _ in range(3):
            self.icone("defiler", "40")
        self.icone("defiler", "120")
        lignes = self.attendre_factice(f, "SNI Scroll", 2)
        self.assertEqual(lignes.count("SNI Scroll"), 2, lignes)
        self.assertNotIn("SNI Scroll (0,", lignes)

    def test_molette_fine_seule_muette(self):
        # Un événement de 40 seul n'envoie rien : le Scroll suivant est celui du cran franc, et il vaut 1 (40 + 120
        # accumulés font un seul cran, le reste de 40 attend).
        f = self.lancer_factice()
        self.etat()
        self.icone("defiler", "40")
        self.icone("defiler", "120")
        lignes = self.attendre_factice(f, "SNI Scroll")
        self.assertEqual(lignes.count("SNI Scroll"), 1, lignes)
        self.assertIn("SNI Scroll (1,", lignes)

    def test_pastille_attention(self):
        f = self.lancer_factice()
        b = self.etat()["boule"]
        self.assertEqual((b["largeur"], b["x"], b["y"]), (8, 10, -2))
        self.assertEqual(b["couleur"], b["encre"])
        self.assertEqual(b["opacite"], 0)
        f.send_signal(signal.SIGUSR1)
        e = self.etat(lambda e: e["boule"]["opacite"] == 1)
        self.etat(lambda e: abs(e["opacite"] - 0.82) < 0.01)
        # Au repos (opacité d'état 0,82), la boule reste pleine : ses ancêtres ne l'atténuent pas.
        self.assertAlmostEqual(e["boule"]["effective"], 1, places=2)
        f.send_signal(signal.SIGUSR1)
        self.etat(lambda e: e["boule"]["opacite"] == 0)

    def test_opacite_repos_survol(self):
        self.lancer_factice()
        e = self.etat(lambda e: e["presence"] == 1)
        self.assertAlmostEqual(e["cible"], 0.82)
        self.assertAlmostEqual(self.etat(lambda e: abs(e["opacite"] - 0.82) < 0.01)["opacite"], 0.82, places=2)
        self.icone("ouvrir", "true")
        e = self.etat(lambda e: e["opacite"] > 0.99)
        self.assertEqual(e["cible"], 1)
        # Le survol et l'appui se lisent dans la source : un survol ne se simule pas sans fenêtre.
        source = (ROOT / "coque" / "ZoneEtat" / "IconeTierce.qml").read_text()
        self.assertIn("icone.hovered || icone.down || icone.ouvert", source)

    def test_descente_menu_ouvert(self):
        self.lancer_factice()
        repos = self.etat()["descente"]
        self.icone("ouvrir", "true")
        e = self.etat(lambda e: abs(e["descente"] - repos - 3) < 0.05)
        self.assertAlmostEqual(e["descente"] - repos, 3, delta=0.05)

    def test_taille_dense(self):
        self.lancer_factice()
        e = self.etat()
        self.assertEqual((e["largeur"], e["hauteur"]), (16, 16))


@unittest.skipUnless(BUS_PRET, MOTIF_BUS)
class MenuZoneTest(BusPrive, EssaiCoque, unittest.TestCase):
    """PopoverZone et MenuZone hébergés par un CadrePopovers dans une fenêtre offscreen, contre le factice.

    Menu par défaut du factice : Ouvrir ; séparateur ; Bibliothèque ▸ (Jeux, Musique désactivée) ; Rester connecté
    (case cochée) ; Quitter. Les clics, les touches et le pointeur sont de vrais événements de la fenêtre d'essai.
    """

    essai = ESSAI / "menu"
    teintes = (55,)
    groupe = True
    environnement = {"QT_QPA_PLATFORM": "offscreen"}

    def setUp(self):
        """Pose les tokens et lance la coque « menu » sur le bus privé ; aucun factice n'est encore lancé.

        Entrées, sortie : aucune. Erreurs : échec du test si la coque s'arrête. Dépendances : installer, lancer.
        """
        super().setUp()
        self.installer(55)
        self.lancer(self.dir)
        self.attendre("menu : prêt")

    def menu(self, fonction: str, *args: str) -> str:
        """Appelle une fonction IPC de la cible « menu ». Sortie : la sortie standard. Erreurs : CalledProcessError.
        Dépendances : qs."""
        return subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "menu", fonction, *args],
                              check=True, capture_output=True, text=True, timeout=DELAI).stdout.strip()

    def etat(self, condition=lambda e: True) -> dict:
        """État du popover, une fois la condition vérifiée.

        Entrée : condition — fonction de l'état vers un booléen. Sortie : l'état. Erreurs : échec du test au délai,
        avec le dernier état et le journal. Dépendances : menu.
        """
        fin = time.monotonic() + DELAI
        while time.monotonic() < fin:
            e = json.loads(self.menu("etat"))
            if condition(e):
                return e
            time.sleep(0.05)
        self.fail(f"état inattendu : {e}\n{self.journal()}")

    def ouvrir(self, *options: str) -> tuple:
        """Lance le factice, ouvre son popover et attend les lignes du menu dans un cadre au repos.

        Un clic envoyé pendant que le cadre se forme peut tomber hors de lui et se perdre : l'attente porte sur l'état
        « repos » de la coque d'essai, jamais sur un délai fixe, qui céderait sous la charge de la suite parallèle.
        Entrée : options du factice. Sortie : (factice, état). Erreurs : échec au délai. Dépendances : etat.
        """
        f = self.lancer_factice(*options)
        self.etat(lambda e: e["present"])
        self.menu("ouvrir", "true")
        return f, self.etat(lambda e: e.get("construit") and e["ouvert"] and e["lignes"][0]["texte"] != ""
                            and e["repos"])

    def textes(self, e: dict) -> list:
        """Libellés des lignes d'un état, « - » pour un séparateur. Sortie : liste de chaînes."""
        return ["-" if l["separateur"] else l["texte"] for l in e["lignes"]]

    def attendre_factice(self, f, texte: str) -> str:
        """Attend une ligne du journal du factice. Entrées : f, le factice ; texte. Sortie : tout ce qu'il a écrit
        jusque-là. Erreurs : échec au délai, sans jamais bloquer sur un factice muet. Dépendances : select."""
        # Lecture brute du descripteur : le tampon de l'objet texte cacherait à select des lignes déjà reçues.
        fin = time.monotonic() + DELAI
        lu = ""
        while time.monotonic() < fin and texte not in lu:
            if select.select([f.stdout], [], [], 0.1)[0]:
                lu += os.read(f.stdout.fileno(), 65536).decode(errors="replace")
        self.assertIn(texte, lu)
        return lu

    def test_lignes(self):
        _, e = self.ouvrir()
        self.assertEqual(self.textes(e), ["Ouvrir", "-", "Bibliothèque", "Rester connecté", "Quitter"])
        lignes = {l["texte"]: l for l in e["lignes"]}
        self.assertTrue(lignes["Bibliothèque"]["enfants"])
        self.assertEqual((lignes["Rester connecté"]["type"], lignes["Rester connecté"]["coche"]), ("case", True))
        self.assertEqual(lignes["Ouvrir"]["type"], "simple")
        self.assertEqual((e["niveaux"], e["enTete"]), (1, {"retour": False, "texte": "Factice"}))
        self.assertFalse(e["aucuneAction"])
        self.assertNotRegex(self.journal(), r"TypeError|ReferenceError|Cannot read|Unable to assign|Binding loop")

    def test_ligne_desactivee(self):
        self.ouvrir()
        self.menu("cliquer", "Bibliothèque")
        # Le survol attend la fin du glissement : envoyé pendant, il tomberait hors de la page qui entre.
        e = self.etat(lambda e: e["niveaux"] == 2 and len(e["lignes"]) == 2 and e["repos"])
        musique = next(l for l in e["lignes"] if l["texte"] == "Musique")
        self.assertFalse(musique["actif"])
        # Ni le pointeur ni le clavier ne donnent le curseur à la ligne désactivée.
        self.menu("survolerLigne", "Jeux")
        self.assertEqual(self.etat(lambda e: e["curseur"] == "Jeux")["courant"], "Jeux")
        self.menu("survolerLigne", "Musique")
        time.sleep(0.2)
        # Comme dans un menu de macOS, le curseur quitte Jeux sans se poser sur Musique.
        e = self.etat()
        self.assertEqual(e["courant"], "Jeux")
        self.assertNotEqual(e["curseur"], "Musique")
        self.menu("touche", "bas")
        time.sleep(0.1)
        self.assertEqual(self.etat()["courant"], "Jeux")

    def test_clic_ferme(self):
        f, _ = self.ouvrir()
        self.menu("cliquer", "Ouvrir")
        self.assertIn("MENU Event (1, 'clicked'", self.attendre_factice(f, "MENU Event (1, 'clicked'"))
        self.etat(lambda e: not e["ouvert"])
        self.assertIn("menu : ferme", self.journal())

    def test_case_suit_etat(self):
        f, _ = self.ouvrir()
        self.menu("cliquer", "Rester connecté")
        self.attendre_factice(f, "MENU Event (4, 'clicked'")
        e = self.etat(lambda e: not next(l for l in e["lignes"] if l["texte"] == "Rester connecté")["coche"])
        case = next(l for l in e["lignes"] if l["texte"] == "Rester connecté")
        self.assertTrue(e["ouvert"])
        self.assertEqual(case["type"], "case")
        self.menu("cliquer", "Rester connecté")
        e = self.etat(lambda e: next(l for l in e["lignes"] if l["texte"] == "Rester connecté")["coche"])
        self.assertEqual(next(l for l in e["lignes"] if l["texte"] == "Rester connecté")["type"], "case")
        self.assertTrue(e["ouvert"])

    def test_pousser_remonter(self):
        self.ouvrir()
        self.menu("cliquer", "Bibliothèque")
        e = self.etat(lambda e: e["niveaux"] == 2 and len(e["lignes"]) == 2)
        self.assertEqual(self.textes(e), ["Jeux", "Musique"])
        self.assertEqual(e["enTete"], {"retour": True, "texte": "Bibliothèque"})
        self.assertTrue(e["ouvert"])
        self.menu("touche", "echap")
        self.assertEqual(self.etat(lambda e: e["niveaux"] == 1)["enTete"]["texte"], "Factice")
        self.assertTrue(self.etat()["ouvert"])
        self.menu("touche", "echap")
        self.etat(lambda e: not e["ouvert"])

    def test_en_tete_remonte(self):
        self.ouvrir()
        self.menu("cliquer", "Bibliothèque")
        # Le clic attend la fin du glissement : envoyé pendant, il tomberait hors de l'en-tête qui entre.
        self.etat(lambda e: e["niveaux"] == 2 and e["repos"])
        self.menu("cliquerEnTete")
        self.assertTrue(self.etat(lambda e: e["niveaux"] == 1)["ouvert"])

    def test_clavier(self):
        self.ouvrir()
        self.assertEqual(self.etat()["courant"], "Ouvrir")
        self.menu("touche", "bas")
        self.assertEqual(self.etat(lambda e: e["courant"] != "Ouvrir")["courant"], "Bibliothèque")
        self.menu("touche", "bas")
        self.assertEqual(self.etat(lambda e: e["courant"] != "Bibliothèque")["courant"], "Rester connecté")
        self.menu("touche", "haut")
        self.assertEqual(self.etat(lambda e: e["courant"] == "Bibliothèque")["curseur"], "Bibliothèque")
        self.menu("touche", "entree")
        e = self.etat(lambda e: e["niveaux"] == 2 and len(e["lignes"]) == 2)
        self.assertEqual(e["courant"], "Jeux")
        self.menu("touche", "gauche")
        self.etat(lambda e: e["niveaux"] == 1)
        self.menu("touche", "bas")
        self.etat(lambda e: e["courant"] == "Bibliothèque")
        self.menu("touche", "droite")
        self.assertEqual(self.etat(lambda e: e["niveaux"] == 2)["enTete"]["texte"], "Bibliothèque")
        self.assertTrue(self.etat()["ouvert"])

    def test_menu_vide(self):
        self.lancer_factice("menu-vide")
        self.etat(lambda e: e["present"])
        self.menu("ouvrir", "true")
        e = self.etat(lambda e: e.get("construit") and e["aucuneAction"])
        self.assertEqual(len(e["lignes"]), 1)
        self.assertEqual((e["lignes"][0]["texte"], e["lignes"][0]["actif"]), ("Aucune action", False))

    def test_menu_vide_sans_curseur(self):
        # Aucune ligne active : ni les flèches ni Entrée ne donnent le curseur à la ligne « Aucune action ».
        self.lancer_factice("menu-vide")
        self.etat(lambda e: e["present"])
        self.menu("ouvrir", "true")
        self.etat(lambda e: e.get("construit") and e["aucuneAction"])
        for touche in ("bas", "haut", "entree", "droite"):
            self.menu("touche", touche)
        time.sleep(0.2)
        e = self.etat()
        self.assertIsNone(e["curseur"])
        self.assertTrue(e["ouvert"])

    def test_sortante_coupee_par_le_cadre(self):
        # Poussée de 5 lignes vers 2 : le conteneur des pages garde la hauteur de la page qui sort, et c'est le cadre,
        # qui raccourcit progressivement, qui la coupe ; jamais une coupe nette à la hauteur du nouveau niveau.
        self.ouvrir()
        self.menu("suivre", "Bibliothèque", "12")
        self.etat(lambda e: e["niveaux"] == 2 and e["x"] == 0)
        r = [p for p in json.loads(self.menu("releves")) if p["sortanteActive"]]
        self.assertTrue(r)
        self.assertTrue(all(p["conteneur"] >= p["hauteurSortante"] for p in r), r)
        self.assertTrue(any(p["cadre"] < r[0]["hauteurSortante"] for p in r) or len({p["cadre"] for p in r}) > 1, r)

    def test_menu_hauteur_suit_chargement(self):
        self.lancer_factice("lent")
        self.etat(lambda e: e["present"])
        self.etat(lambda e: e.get("construit"))
        self.menu("marquer")
        self.menu("ouvrir", "true")
        attente = self.etat(lambda e: e["ouvert"])["hauteur"]
        self.assertGreater(attente, 0)
        e = self.etat(lambda e: e["lignes"][0]["texte"] == "Ouvrir")
        self.assertGreater(e["hauteur"], attente)
        self.assertTrue(e["hauteurs"], e)
        self.assertNotIn(0, e["hauteurs"])
        self.assertEqual(e["hauteurs"][-1], e["hauteur"])
        self.assertTrue(all(h >= attente for h in e["hauteurs"]), e["hauteurs"])

    def test_glissement_pile(self):
        self.ouvrir()
        self.menu("suivre", "Bibliothèque", "12")
        self.etat(lambda e: e["niveaux"] == 2)
        self.etat(lambda e: e["x"] == 0)
        r = json.loads(self.menu("releves"))
        xs = [p["x"] for p in r]
        self.assertTrue(any(0 < x < 280 for x in xs), xs)
        self.assertTrue(any(-280 < p["xSortante"] < 0 for p in r), r)
        # Mouvement réduit : la page ne bouge pas, elle paraît en fondu court.
        self.menu("touche", "echap")
        self.etat(lambda e: e["niveaux"] == 1 and e["x"] == 0)
        self.menu("reduit", "true")
        self.menu("suivre", "Bibliothèque", "6")
        self.etat(lambda e: e["niveaux"] == 2)
        time.sleep(0.3)
        r = json.loads(self.menu("releves"))
        self.assertTrue(all(p["x"] == 0 and p["xSortante"] == 0 for p in r), r)
        self.assertTrue(any(0 < p["opacite"] < 1 for p in r), r)

    def test_popover_zone_tab(self):
        # L2-32 : la Liste du menu est l'unique arrêt. Ouvert à la souris, le popover lui donne le focus sans curseur ; la
        # première touche Tab montre le curseur sur sa première ligne active, la suivante boucle sur elle (aucun autre arrêt).
        self.ouvrir()
        e = self.etat(lambda e: e["focus"])
        self.assertEqual((e["curseur"], e["retenu"]), (None, False), "ouvert à la souris : aucune marque")
        # Pause bornée : l'essai vérifie une absence (la marque ne paraît pas d'elle-même), il n'y a rien à attendre.
        time.sleep(0.3)
        self.assertIsNone(self.etat()["curseur"])
        for _ in range(2):
            self.menu("touche", "tab")
            e = self.etat(lambda e: e["curseur"] == "Ouvrir")
            self.assertTrue(e["focus"])
        self.assertTrue(e["retenu"], "au clavier, le départ du pointeur ne ferme plus")
        self.assertNotRegex(self.journal(), r"TypeError|ReferenceError|Cannot read|Unable to assign|Binding loop")

    def test_retenu_clavier(self):
        self.ouvrir()
        self.menu("survolerLigne", "Ouvrir")
        self.menu("touche", "bas")
        self.assertTrue(self.etat(lambda e: e["retenu"])["retenu"])
        self.menu("sortir")
        time.sleep(2.2)
        self.assertTrue(self.etat()["ouvert"])

    def test_depart_ferme_sans_clavier(self):
        # Contrôle de test_retenu_clavier : sans navigation au clavier, le départ du pointeur ferme (D108).
        self.ouvrir()
        self.menu("survolerLigne", "Ouvrir")
        self.assertFalse(self.etat()["retenu"])
        self.menu("sortir")
        self.etat(lambda e: not e["ouvert"])


if __name__ == "__main__":
    unittest.main()
