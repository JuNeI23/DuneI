"""Socle du module QML Composants — états, héritage par remontée et Surface, éprouvés dans un vrai Quickshell.

La coque d'essai coque/Composants/essai n'ouvre aucune fenêtre : elle instancie un arbre fixe (une Surface
fenêtre contenant une Surface panneau contenant une sonde) et répond par le journal aux appels IPC. Ses tests
sont ignorés sans session Wayland ou sans Quickshell, comme tests/test_coque_theme.py dont le harnais est
repris ; ceux du clavier, dont la fenêtre est offscreen, n'exigent que Quickshell. Le contrôle de GitHub, sans
Quickshell, les ignore tous.
"""

import ctypes
import json
import os
import shutil
import struct
import time
import unittest
from pathlib import Path

from tests.test_coque_theme import DELAI, QS, ROOT, EssaiCoque

# Messages d'erreur du moteur JavaScript ou d'une liaison QML qui ne doivent jamais atteindre le journal.
ERREURS = ("TypeError", "ReferenceError", "Unable to assign")

# Thèmes d'icônes du système, et symbolique d'Adwaita : starred n'est pas dans DuneI, donc les tests de l'étoile
# éprouvent l'héritage vers Adwaita (L4-12).
ICONES = Path("/usr/share/icons")
ETOILE = ICONES / "Adwaita" / "symbolic" / "status" / "starred-symbolic.svg"


class Ouvertures:
    """Relève, par inotify, les fichiers ouverts sous un dossier pendant un bloc with.

    Rôle : prouve quel fichier d'icône Qt a réellement lu, ce que Quickshell.iconPath ne dit pas (il rend une
    adresse image://icon/<nom>). Entrée : racine — dossier surveillé, sous-dossiers compris.
    Sortie : fichiers — ensemble des chemins ouverts, rempli à la sortie du bloc.
    Erreurs : OSError si inotify n'est pas disponible. Dépendances : libc (inotify), Linux.
    """

    IN_OPEN, IN_NONBLOCK = 0x20, 0o4000

    def __init__(self, racine: Path):
        self.racine, self.fichiers = racine, set()

    def __enter__(self):
        self.libc = ctypes.CDLL("libc.so.6", use_errno=True)
        self.fd = self.libc.inotify_init1(self.IN_NONBLOCK)
        if self.fd < 0:
            raise OSError(ctypes.get_errno(), "inotify_init1")
        self.dossiers = {self.libc.inotify_add_watch(self.fd, str(d).encode(), self.IN_OPEN): d
                         for d, _, _ in os.walk(self.racine)}
        return self

    def __exit__(self, *_):
        try:
            while lot := os.read(self.fd, 65536):
                i = 0
                while i < len(lot):
                    wd, _, _, n = struct.unpack_from("iIII", lot, i)
                    nom = lot[i + 16:i + 16 + n].rstrip(b"\0").decode()
                    if nom:
                        self.fichiers.add(Path(self.dossiers[wd]) / nom)
                    i += 16 + n
        except BlockingIOError:
            pass
        finally:
            os.close(self.fd)


class CoqueRenduTexteTest(unittest.TestCase):
    """Vérifie, sans Quickshell, que chaque coque qui ouvre des fenêtres rend son texte en niveaux de gris."""

    PRAGMA = "//@ pragma Env QSG_DISTANCEFIELD_ANTIALIASING=gray"

    def test_texte_en_niveaux_de_gris(self):
        # Défaut relevé à l'écran : franges bleues et orange sur les lettres des surfaces de verre. Le texte de Qt
        # Quick (rendu par champs de distance) prend l'anticrénelage sous-pixel d'après l'écran, sans égard au
        # rgba=none de fontconfig, ce qui est faux sur une fenêtre translucide. Chaque coque qui ouvre des fenêtres
        # (hors coques d'essai, sans rendu jugé) pose la pragma qui le force en niveaux de gris, pour elle seule.
        racines = [p for p in (ROOT / "coque").rglob("shell.qml") if "essai" not in p.parts]
        self.assertTrue(racines)
        for racine in racines:
            with self.subTest(coque=str(racine.relative_to(ROOT))):
                self.assertTrue(self.PRAGMA in racine.read_text().splitlines(), "pragma absente")


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class CoqueComposantsTest(EssaiCoque, unittest.TestCase):
    """Lance la coque d'essai du module Composants et lit les valeurs qu'elle journalise."""

    essai = ROOT / "coque" / "Composants" / "essai"
    teintes = (55,)

    def demarrer(self) -> None:
        """Pose les tokens de la teinte 55, lance la coque d'essai et attend qu'elle soit prête.

        Entrées : aucune. Sortie : aucune.
        Erreurs : échec du test si la coque ne se déclare pas prête dans le délai.
        Dépendances : installer, lancer, attendre.
        """
        self.installer(55)
        self.lancer(self.dir)
        self.attendre("essai : prêt true")

    def valeur(self, cle: str, *arguments: str) -> str:
        """Appelle une fonction IPC de lecture et rend la valeur qu'elle journalise.

        Entrées : cle — nom de la fonction IPC, qui journalise « essai : <cle> <valeur> » ; arguments — ceux de
                  la fonction, s'il y en a.
        Sortie : la valeur de la ligne écrite par cet appel.
        Erreurs : échec du test si la ligne n'arrive pas dans le délai ; CalledProcessError si l'appel échoue.
        Dépendances : ipc, attendre, journal.
        """
        prefixe = f"essai : {cle} "
        avant = self.journal().count(prefixe)
        self.ipc(cle, *arguments)
        self.attendre(prefixe, avant + 1)
        return [ligne for ligne in self.journal().splitlines() if prefixe in ligne][-1].split(prefixe, 1)[1]

    def test_un_seul_theme(self):
        # La coque importe "Theme", Surface importe "../Theme" depuis le lien Composants : un seul singleton.
        self.demarrer()
        self.attendre("Theme : mouvement chargé")
        # Les lectures sont asynchrones : un second singleton journaliserait son chargement un peu plus tard.
        time.sleep(0.5)
        self.assertEqual(self.journal().count("Theme : chargé"), 1, self.journal())
        self.assertEqual(self.journal().count("Theme : mouvement chargé"), 1, self.journal())

    def test_cran(self):
        self.demarrer()
        self.assertEqual(self.valeur("cran"), "surfacePanel, surfaceRaised, controlRaised, controlRaised")

    def test_interaction_ordre(self):
        self.demarrer()
        self.assertEqual(self.valeur("interaction"), "disabled, pressed, hover, rest")

    def test_selection(self):
        self.demarrer()
        self.assertEqual(self.valeur("selection"), "none, activeMuted, active, inactive")

    def test_heritage(self):
        self.demarrer()
        self.assertEqual(self.valeur("sonde"), "surfacePanel false")
        self.ipc("inactif", "true")
        self.assertEqual(self.valeur("sonde"), "surfacePanel true")
        self.ipc("inactif", "false")
        self.assertEqual(self.valeur("sonde"), "surfacePanel false")

    def test_heritage_reparentage(self):
        self.demarrer()
        self.assertEqual(self.valeur("sonde"), "surfacePanel false")
        self.ipc("reparenter")
        # Même objet, mêmes liaisons : la remontée suit le nouveau parent, déclaré inactif au rôle surfaceRaised.
        self.assertEqual(self.valeur("sonde"), "surfaceRaised true")
        self.assertEqual(self.valeur("naissances"), "1")

    def test_fond_selon_role(self):
        # La Surface panneau ne déclare que son rôle : elle doit peindre elevation.e2, et non e1 ou e0.
        self.demarrer()
        attendu = self.tokens55()[0]["elevation"]["e2"]["fill"]
        self.assertEqual(self.valeur("fond").lower(), attendu.lower())

    def tokens55(self) -> dict:
        """Tokens de la teinte 55 au thème par défaut et mouvement, tels que la coque d'essai les lit.

        Entrées : aucune. Sortie : (tokens, motion), deux dictionnaires ; tokens est la vue du thème par défaut,
                  comme Theme.tokens sans theme.json.
        Erreurs : OSError ou JSONDecodeError si un fichier généré manque. Dépendances : vue, setUpClass.
        """
        motion = json.loads((Path(self.gen.name) / "motion" / "motion.json").read_text(encoding="utf-8"))
        return self.vue(55), motion

    def test_texte(self):
        # Texte par défaut : échelon 2 (13 px), graisse régulière, police d'interface, texte primaire.
        self.demarrer()
        typo, couleur = self.tokens55()[0]["typo"], self.tokens55()[0]["color"]["textPrimary"]
        attendu = f"{typo['scale'][2]} {typo['weightRegular']} {couleur} {typo['interface']}"
        self.assertEqual(self.valeur("texte").lower(), attendu.lower())
        self.ipc("texteMoyen")
        attendu = f"{typo['scale'][4]} {typo['weightMedium']} {couleur} {typo['interface']}"
        self.assertEqual(self.valeur("texte").lower(), attendu.lower())

    def test_etat(self):
        # Le contrôle d'essai est posé sur la Surface panneau : il prend le rôle un cran au-dessus.
        self.demarrer()
        tokens = self.tokens55()[0]
        repos = tokens["states"]["surfaceRaised"]["none"]["rest"]
        self.assertEqual(self.valeur("etat").lower(),
                         f"surfaceRaised rest none false {repos['fill']} {repos['text']}".lower())
        self.ipc("survol", "true")
        survol = tokens["states"]["surfaceRaised"]["none"]["hover"]
        attendu = f"surfaceRaised hover none false {survol['fill']} {survol['text']}".lower()
        fin = time.monotonic() + 2
        while self.valeur("etat").lower() != attendu and time.monotonic() < fin:
            time.sleep(0.05)
        self.assertEqual(self.valeur("etat").lower(), attendu)

    def test_etat_retour(self):
        # Retour au repos figé sur in (conception, § 7.8) : le survol et le retour au repos emploient tous deux le
        # ressort transitions.state.in, pour le fond comme pour le texte.
        self.demarrer()
        raideur = self.tokens55()[1]["transitions"]["state"]["in"]["stiffness"]
        for survol in ("true", "false"):
            with self.subTest(survol=survol):
                self.ipc("survol", survol)
                self.assertEqual([float(r) for r in self.valeur("ressort").split()], [raideur] * 2)

    @unittest.skipUnless(ETOILE.exists(), "thème Adwaita requis")
    def test_icone(self):
        # Sans variante pleine demandée, l'icône absente de DuneI est lue par héritage dans la symbolique d'Adwaita.
        self.demarrer()
        with Ouvertures(ICONES) as o:
            self.ipc("icone", "starred", "false")
            self.assertEqual(self.valeur("image"), "1 image://icon/starred-symbolic?fallback=starred-symbolic")
        self.assertIn(ETOILE, o.fichiers)

    def test_icone_repli(self):
        # L'adresse produite par Icone vise <nom>-symbolic sans variante pleine, et demande <nom>-fill-symbolic
        # avec <nom>-symbolic pour repli quand la variante pleine est voulue. Ce test ne vérifie que l'adresse.
        # Limite constatée sur l'héritage vers Adwaita (D82) : le chargeur d'icônes de Qt raccourcit le nom par ses tirets
        # (starred-fill-symbolic, puis starred-fill, puis starred) avant que le repli de Quickshell n'entre en
        # jeu ; il ouvre donc la pixmap starred.png d'AdwaitaLegacy tant qu'aucun thème ne fournit la variante
        # pleine. DuneI fournit les deux variantes de ses icônes ; seul un nom absent de DuneI, comme starred, subit
        # encore cette limite, et c'est ce que ce test éprouve.
        self.demarrer()
        self.ipc("icone", "starred", "false")
        self.assertEqual(self.valeur("image").split(" ", 1)[1],
                         "image://icon/starred-symbolic?fallback=starred-symbolic")
        self.ipc("icone", "starred", "true")
        self.assertEqual(self.valeur("image").split(" ", 1)[1],
                         "image://icon/starred-fill-symbolic?fallback=starred-symbolic")

    def test_controles_instancies(self):
        # Posés sur la Surface panneau, les contrôles prennent le rôle un cran au-dessus ; la poignée du curseur
        # et la jauge gardent controlRaised. Tous ne prennent le focus qu'à la tabulation (Qt.TabFocus vaut 1).
        self.demarrer()
        self.assertEqual(self.valeur("controles"), ", ".join(["surfaceRaised 1"] * 5 + ["controlRaised 1"] * 2))
        # Case, interrupteur et radio cochés : l'accent, puis l'accent sans chroma sous le modificateur inactive.
        # L'onglet coché est une valeur choisie qui suit le curseur (L2-73) : hors de lui, il reste neutre
        # (sélection inactive), sous le modificateur inactive compris.
        self.assertEqual(self.valeur("coches"), "active active inactive active")
        self.ipc("inactif", "true")
        self.assertEqual(self.valeur("coches"), "activeMuted activeMuted inactive activeMuted")

    def test_cotes_des_controles(self):
        # Hauteur du bouton, boîte de la case, piste de l'interrupteur, largeur, poignée et piste du curseur, puis
        # partie remplie du curseur, enfin disque et point du radio : toutes lues dans les tokens, à la densité
        # confortable.
        self.demarrer()
        tokens = self.tokens55()[0]
        d = tokens["density"]["comfortable"]
        accent = tokens["states"]["controlRaised"]["active"]["rest"]["fill"]
        attendu = [d["controlHeight"], d["checkSize"], d["switchWidth"], d["switchHeight"], d["switchThumb"],
                   d["sliderWidth"], d["sliderHandle"], d["sliderTrack"], accent, d["checkSize"], d["radioDot"]]
        self.assertEqual(self.valeur("cotes").lower(), " ".join(map(str, attendu)).lower())

    def test_progression_bornee(self):
        # La valeur est bornée à [0, 1] : 1,5 remplit toute la piste, -0,2 ne remplit rien. La piste a la
        # largeur implicite density.sliderWidth et la hauteur density.sliderTrack ; le remplissage prend l'accent.
        self.demarrer()
        tokens = self.tokens55()[0]
        d = tokens["density"]["comfortable"]
        piste, plein, vide, hauteur, implicite, couleur = self.valeur("progression").split()
        self.assertEqual((plein, vide), (piste, "0"))
        self.assertEqual((piste, implicite, hauteur), (str(d["sliderWidth"]),) * 2 + (str(d["sliderTrack"]),))
        self.assertEqual(couleur.lower(), tokens["states"]["surfacePanel"]["active"]["rest"]["fill"].lower())

    def test_separateur(self):
        # L'épaisseur est un liseré (1 / dpr si la règle des pixels physiques s'applique, sinon 1) sur l'axe
        # court ; l'autre dimension est laissée à l'appelant ; la couleur est color.borderSubtle.
        self.demarrer()
        tokens = self.tokens55()[0]
        dpr, hl, hh, vl, vh, couleur = self.valeur("separateur").split()
        # Le rapport de pixels se lit sur la fenêtre (QsWindow), pas sur Screen.devicePixelRatio, qui vaut
        # l'échelle entière de la sortie sous Wayland : hors de toute fenêtre, comme ici, il retombe à 1. La
        # valeur réelle (1,25 sur caladan) ne se vérifie qu'à l'écran, par une capture de la planche.
        self.assertEqual(dpr, "1")
        e = 1 / float(dpr) if tokens["render"]["hairlinePhysical"] else 1
        self.assertAlmostEqual(float(hh), e)
        self.assertAlmostEqual(float(vl), e)
        self.assertEqual((hl, vh), ("0", "0"))
        self.assertEqual(couleur.lower(), tokens["color"]["borderSubtle"].lower())

    def test_champ(self):
        # Posé sur la Surface panneau, le champ est enfoncé : fond elevation.field.fill, plus sombre que le
        # panneau à la nuit (le thème par défaut ; au jour, l'enfoncement se lit autrement), même au focus ; il
        # prend le focus au clic comme à la tabulation (Qt.StrongFocus vaut 11) ;
        # hauteur et rayon viennent des tokens ; il n'a aucun anneau de focus, que remplace le curseur de texte
        # clignotant (§ 7.10) : son fond n'a aucun enfant ; désactivé, le texte prend la couleur de l'état disabled.
        # Le rôle du champ est celui du conteneur (surfacePanel), sans cran.
        self.demarrer()
        tokens = self.tokens55()[0]
        fond, panneau, politique, hauteur, rayon, anneau, texte, largeur = self.valeur("champ").split()
        luminance = lambda c: sum(int(c[i:i + 2], 16) * k for i, k in ((1, .2126), (3, .7152), (5, .0722)))
        self.assertEqual(fond.lower(), tokens["elevation"]["field"]["fill"].lower())
        if self.vue(55)["defaut"]["moment"] == "nuit":
            self.assertLess(luminance(fond), luminance(panneau))
        self.assertEqual(politique, "11")
        self.assertEqual((hauteur, rayon), (str(tokens["density"]["comfortable"]["controlHeight"]),
                                            str(tokens["radius"]["control"])))
        self.assertEqual(largeur, str(tokens["density"]["comfortable"]["fieldWidth"]))
        self.assertEqual(anneau, "0")
        self.assertEqual(texte.lower(), tokens["color"]["textPrimary"].lower())
        # Sans fenêtre, activeFocus ne devient jamais vrai : la largeur du curseur de texte se vérifie à l'écran.
        self.assertEqual(self.valeur("champ").split()[0].lower(), fond.lower())
        self.ipc("champActif", "false")
        attendu = tokens["states"]["surfacePanel"]["none"]["disabled"]["text"].lower()
        for _ in range(40):  # le ressort de couleur rejoint la cible en quelques dizaines de millisecondes
            if (lu := self.valeur("champ").split()[6].lower()) == attendu:
                break
            time.sleep(0.05)
        self.assertEqual(lu, attendu)

    def test_champ_indicatif(self):
        # T.TextField ne dessine aucun texte indicatif : Champ le pose lui-même, dans la police du champ, visible
        # seulement quand le champ est vide.
        self.demarrer()
        self.assertEqual(self.valeur("indicatif"), "false true Indicatif")
        self.ipc("champTexte", "")
        self.assertEqual(self.valeur("indicatif"), "true true Indicatif")
        self.ipc("champTexte", "rempli")
        self.assertEqual(self.valeur("indicatif"), "false true Indicatif")

    def test_icone_taille(self):
        # Une Icone mesure la taille demandée (icons.sizes.default), en dimensions réelles comme en taille
        # préférée dans un Layout, quelle que soit la taille de l'image rendue par le fournisseur d'icônes, que
        # portent ses dimensions implicites (en lecture seule).
        self.demarrer()
        self.ipc("icone", "starred", "false")
        for _ in range(40):  # le chargement de l'image, qui pourrait imposer sa taille, est asynchrone
            if self.valeur("image").startswith("1 "):
                break
            time.sleep(0.05)
        taille = str(self.tokens55()[0]["icons"]["sizes"]["default"])
        lu = self.valeur("tailleIcone").split()
        self.assertEqual(lu[:5], [taille] * 5, lu)

    def test_selection_liste(self):
        # Une Liste vide garde currentIndex à -1 sans erreur. Dans la liste de trois rangées, la sélection suit
        # currentIndex (1) : la rangée 1 est sélectionnée, en « inactive » puisque la liste n'a pas le focus
        # (sans fenêtre, activeFocus ne devient jamais vrai), les deux autres ne le sont pas.
        self.demarrer()
        self.assertEqual(self.valeur("liste"), "-1 none inactive none")
        for erreur in ERREURS:
            with self.subTest(erreur=erreur):
                self.assertNotIn(erreur, self.journal())
        # Sélection fournie par l'appelant : la rangée 0 seule, quel que soit currentIndex.
        self.ipc("selectionLibre")
        self.assertEqual(self.valeur("liste"), "-1 inactive none none")
        # Sous le modificateur inactive, la sélection hors du curseur reste neutre (L2-73) : l'accent sans chroma
        # n'appartient qu'au curseur.
        self.ipc("inactif", "true")
        self.assertEqual(self.valeur("liste"), "-1 inactive none none")

    def test_liste_de_navigation(self):
        # Colonne de navigation : la rangée sélectionnée ne prend jamais l'accent (clé « inactive », même sous le
        # modificateur inactive, sans accent muet), et son libellé passe en graisse moyenne ; les autres rangées
        # gardent la graisse régulière.
        self.demarrer()
        typo = self.tokens55()[0]["typo"]
        self.ipc("navigation")
        self.assertEqual(self.valeur("liste"), "-1 none inactive none")
        self.assertEqual(self.valeur("graisses"), f"false {typo['weightRegular']} true {typo['weightMedium']} "
                                                  f"false {typo['weightRegular']}")
        # Le fond de la rangée choisie se lève d'un cran : celui d'un contrôle au repos (controlRaised), distinct du
        # panneau et du survol aux deux moments, sans réagir au survol ; son texte est celui de ce rôle.
        etats = self.tokens55()[0]["states"]["controlRaised"]["none"]["rest"]
        self.assertEqual(self.valeur("fondNavigation").lower(), f"{etats['fill']} {etats['text']}".lower())
        self.ipc("inactif", "true")
        self.assertEqual(self.valeur("liste"), "-1 none inactive none")
        self.assertEqual(self.valeur("fondNavigation").lower(), f"{etats['fill']} {etats['text']}".lower())

    def test_un_arret(self):
        # La liste est l'unique arrêt de tabulation et navigue au clavier ; ses rangées n'acceptent aucun focus
        # (Qt.NoFocus vaut 0). Sans fenêtre, la tabulation elle-même ne s'exécute pas : seules les propriétés
        # qui la gouvernent sont vérifiées ici ; le parcours réel le sera à l'écran, à la tâche 9.
        self.demarrer()
        self.assertEqual(self.valeur("arrets"), "true true false 0 false 0 false 0")

    def test_rangee(self):
        # La rangée prend le rôle de son conteneur (surfacePanel, sans cran), la hauteur density.rowHeight et la
        # largeur de la liste (200). Sa pastille, au rayon radius.control, est en retrait de space.scale[0] de chaque
        # bord de la liste et garde toute la hauteur, sans contour de focus (L2-73). La plaque de la liste se pose
        # sous la rangée courante sur ce même rectangle arrondi ; sans curseur dans la liste, elle prend le fond
        # neutre controlRaised.
        self.demarrer()
        tokens = self.tokens55()[0]
        h, r, rayon = tokens["density"]["comfortable"]["rowHeight"], tokens["space"]["scale"][0], tokens["radius"]["control"]
        neutre = tokens["states"]["controlRaised"]["none"]["rest"]["fill"]
        attendu = (f"surfacePanel {h} 200 | {r} {200 - 2 * r} {h} {rayon} | {r} 0 {200 - 2 * r} {h} {rayon} {neutre} | 0")
        self.assertEqual(self.valeur("rangee").lower(), attendu.lower())

    def test_rangee_pleine(self):
        # Posée pleine, la rangée demande à son icône la variante pleine ; par défaut, l'icône est de fer.
        self.demarrer()
        self.ipc("rangeeImposer", "false")
        self.assertEqual(self.valeur("rangeeImposees").split()[0], "false")
        self.ipc("rangeeImposer", "true")
        self.assertEqual(self.valeur("rangeeImposees").split()[0], "true")

    def test_rangee_teintes(self):
        # Les teintes imposées (accent pour l'icône, error pour le libellé) deviennent les couleurs visées et le
        # libellé passe en graisse moyenne ; rendues transparentes, les couleurs de l'état reviennent.
        self.demarrer()
        t = self.tokens55()[0]["color"]
        self.ipc("rangeeImposer", "true")
        _, icone, texte, gras, _ = self.valeur("rangeeImposees").lower().split()
        self.assertEqual((icone, texte, gras), (t["accent"].lower(), t["error"].lower(), "true"))
        self.ipc("rangeeImposer", "false")
        _, icone, texte, gras, _ = self.valeur("rangeeImposees").lower().split()
        self.assertNotIn(icone, (t["accent"].lower(), t["error"].lower()))
        self.assertNotIn(texte, (t["accent"].lower(), t["error"].lower()))
        self.assertEqual(gras, "false")

    def test_rangee_teintes_sous_le_curseur(self):
        # Marque P2 (L2-32) : sous le curseur, l'icône prend l'accent autonome, sa teinte imposée comprise, et le
        # libellé garde la sienne (l'erreur reste lisible sur la plaque neutre) ; le curseur parti, la teinte imposée
        # de l'icône revient.
        self.demarrer()
        t = self.tokens55()[0]["color"]
        attendu = [t["accentStandalone"].lower(), t["error"].lower()]
        self.ipc("rangeeImposer", "true")
        self.ipc("rangeeCurseur", "true")
        fin = time.monotonic() + DELAI
        while (lu := self.valeur("rangeeImposees").lower().split()[1:3]) != attendu and time.monotonic() < fin:
            time.sleep(0.05)
        self.assertEqual(lu, attendu)
        self.ipc("rangeeCurseur", "false")
        self.assertEqual(self.valeur("rangeeImposees").lower().split()[1:3], [t["accent"].lower(), t["error"].lower()])

    def test_encres_du_suffixe(self):
        # Le suffixe d'une rangée (« Connexion… », un cadenas, un statut) lit les encres de la rangée : texte secondaire
        # et tertiaire, sous le curseur comme hors de lui, puisque la plaque neutre de la marque P2 les laisse lisibles
        # (L2-32 : le cadenas reste color.textTertiary).
        self.demarrer()
        t = self.tokens55()[0]["color"]
        def lire(attendu: list) -> list:
            fin = time.monotonic() + DELAI
            while (lu := self.valeur("rangeeEncres").lower().split()) != attendu and time.monotonic() < fin:
                time.sleep(0.05)
            return lu
        hors = [t["textSecondary"].lower(), t["textTertiary"].lower()]
        self.assertEqual(lire(hors), hors)
        self.ipc("rangeeCurseur", "true")
        time.sleep(0.2)  # laisse aux ressorts le temps de partir s'ils visaient une autre encre
        self.assertEqual(lire(hors), hors)

    def test_rangee_transparente_au_repos(self):
        # Défaut relevé à l'écran : sur le verre d'un menu, chaque rangée au repos peignait la couleur opaque de sa
        # surface et formait une plaque distincte. Dans une Liste, la rangée ne peint plus jamais son fond, au repos,
        # courante, survolée ou désactivée : la plaque de la liste le peint à sa place (L2-73).
        self.demarrer()
        self.assertEqual(self.valeur("pastillesRangees").split(), ["0"] * 5)

    def test_serrage_du_cadre(self):
        # Défaut relevé à l'écran : près du bord gauche, le menu tombait 12 px à droite de son bouton, la fenêtre
        # (cadre et marge d'ombre) glissée par le compositeur. Le serrage se fait sur le cadre seul : il reste sous
        # son ancre tant qu'il tient dans l'écran (bord gauche du cadre = bord gauche de l'ancre, 12), et se serre
        # au bord droit sans marge sinon (1536 - 200) ; une infobulle centrée est serrée de même (1436). Au point
        # de clic, le cadre part du point (1020) ou, sans place, finit au point (1420 + 1 - 200 = 1221). L'origine
        # d'un calque se déduit de ses ancrages et marges ; celle d'une fenêtre flottante est inconnue (NaN). Avec
        # une marge d'écran de 8 px (le popover réseau), le cadre s'arrête à 8 px de chaque bord (1328 et 8).
        self.demarrer()
        self.assertEqual(self.valeur("serrage").split(),
                         ["0", "1196", "518", "NaN", "12", "1336", "1436", "1020", "1221", "0", "1328", "8"])

    def test_bouton_neutre(self):
        # Hors du curseur, un bouton n'est jamais sélectionné (L2-73), sous le modificateur inactive compris : seul le
        # curseur pose l'accent.
        self.demarrer()
        self.assertEqual(self.valeur("bouton"), "none")
        self.ipc("inactif", "true")
        self.assertEqual(self.valeur("bouton"), "none")

    def test_bouton_danger(self):
        # Un bouton destructeur (danger) écrit son texte en color.error dès le repos, sans sélection, en fondu au
        # ressort des états ; un bouton ordinaire garde le texte de son état.
        self.demarrer()
        erreur = self.tokens55()[0]["color"]["error"].lower()
        self.assertNotEqual(self.valeur("boutonTexte").lower(), erreur)
        self.ipc("boutonDanger", "true")
        fin = time.monotonic() + DELAI  # la teinte rejoint sa cible au ressort des états
        while (lu := self.valeur("boutonTexte").lower()) != erreur and time.monotonic() < fin:
            time.sleep(0.05)
        self.assertEqual(lu, erreur)
        self.assertEqual(self.valeur("bouton"), "none")

    def test_coche_dessinee(self):
        # La coche de la case et le point du radio sont des tracés vectoriels (QtQuick.Shapes), sans aucune icône :
        # visibles seulement cochés, au texte de l'Etat sélectionné (le sur-accent). La ligne donne, pour chacun,
        # la présence du tracé, l'absence d'icône, sa visibilité et sa couleur.
        self.demarrer()
        sur = self.tokens55()[0]["states"]["surfaceRaised"]["active"]["rest"]["text"].lower()
        self.assertEqual(self.valeur("glyphes").lower(), f"true true true {sur} | true true true {sur}")
        self.ipc("decocher")
        self.assertEqual(self.valeur("glyphes").split()[2], "false")
        self.assertEqual(self.valeur("glyphes").split()[7], "false")

    def test_radio_exclusif(self):
        # Trois Radio dans un même parent sont exclusifs (autoExclusive, défaut de Qt) : cocher le troisième
        # décoche le premier. Le radio coché est sélectionné : l'accent, puis l'accent sans chroma sous inactive.
        self.demarrer()
        self.assertEqual(self.valeur("radios"), "true false false active none none")
        self.ipc("radioCocher", "2")
        self.assertEqual(self.valeur("radios"), "false false true none none active")
        self.ipc("inactif", "true")
        self.assertEqual(self.valeur("radios"), "false false true none none activeMuted")

    def test_jauge(self):
        # La jauge est une barre en pilule de density.sliderBar de haut au fond enfoncé (elevation.field.fill) ;
        # sa partie remplie ne descend jamais sous un disque : à la valeur 0, elle a la largeur de la hauteur ; à 1,
        # toute la barre. Elle prend l'accent du thème (sélection active de controlRaised), l'icône le sur-accent de
        # la même sélection, à la taille density.sliderBarIcon, centrée sur le disque minimal. Désactivée, elle
        # prend les couleurs disabled de l'accent ; sous inactive, l'accent sans chroma (activeMuted). Ces couleurs
        # passent par l'Etat de la jauge, toujours sélectionné, donc par ses ressorts : les changements s'attendent.
        self.demarrer()
        tokens = self.tokens55()[0]
        d, st = tokens["density"]["comfortable"], tokens["states"]["controlRaised"]
        h, champ = d["sliderBar"], tokens["elevation"]["field"]["fill"].lower()
        demi = str(h / 2).rstrip("0").rstrip(".")
        lu = self.valeur("jauge").lower().split()
        hauteur, rayon, fond, vide, plein, largeur, remplie, centre, icone, taille = lu
        self.assertEqual((hauteur, rayon, fond, vide, plein, centre), (str(h), demi, champ, str(h), largeur, demi))
        self.assertEqual(taille, str(d["sliderBarIcon"]))
        self.attendre_jauge([st["active"]["rest"]["fill"].lower(), st["active"]["rest"]["text"].lower()])
        self.ipc("jaugeActive", "false")
        self.attendre_jauge([st["active"]["disabled"]["fill"].lower(), st["active"]["disabled"]["text"].lower()])
        self.ipc("jaugeActive", "true")
        self.ipc("inactif", "true")
        self.attendre_jauge([st["activeMuted"]["rest"]["fill"].lower(), st["activeMuted"]["rest"]["text"].lower()])

    def test_jauge_icone_cliquee(self):
        # Un clic sur l'icône émet iconeCliquee une fois sans changer la valeur (0,5).
        self.demarrer()
        self.assertEqual(self.valeur("jaugeIcone"), "0.5 1")

    def test_jauge_clic_hors_icone(self):
        # La zone cliquable est exactement le carré de la hauteur de la barre, à gauche : un appui à son centre
        # atteint la zone, un appui dans la moitié droite de la barre n'y atteint pas (il revient à T.Slider).
        # Sans icône, la zone est désactivée ; avec une icône mais iconeCliquable faux (D144, jauge de luminosité), elle
        # l'est aussi : aucun clic ne l'atteint, donc iconeCliquee n'est jamais émis.
        self.demarrer()
        x, y, w, h, bx, by, bh, dedans, dehors, actif, sans, nonCliquable = self.valeur("jaugeHors").split()
        self.assertEqual((x, y, w, h), (bx, by, bh, bh))
        self.assertEqual((dedans, dehors, actif, sans, nonCliquable), ("true", "false", "true", "false", "false"))

    def test_jauge_coupe_couleurs(self):
        # Coupée, la cible du remplissage est text-disabled et celle de l'icône error ; rétablie, le remplissage
        # reprend le fond de l'Etat et l'icône quitte error.
        self.demarrer()
        t = self.tokens55()[0]["color"]
        self.ipc("jaugeCoupe", "true")
        self.assertEqual(self.valeur("jaugeCibles").lower().split()[:2], [t["textDisabled"].lower(), t["error"].lower()])
        self.ipc("jaugeCoupe", "false")
        remplie, icone, fond = self.valeur("jaugeCibles").lower().split()
        self.assertEqual(remplie, self.tokens55()[0]["states"]["controlRaised"]["active"]["rest"]["fill"].lower())
        self.assertNotEqual(icone, t["error"].lower())

    def test_jauge_survol_sans_retard(self):
        # Recette de L2-97 : au survol, la partie remplie vise d'emblée la couleur de survol de son état, et non le
        # ressort de l'Etat, qui la retardait de quelques centaines de millisecondes (un ressort de couleur ne vise
        # jamais un autre ressort). La cible se lit dans le même appel que le survol, avant toute image.
        self.demarrer()
        etats = self.tokens55()[0]["states"]["controlRaised"]["active"]
        self.assertEqual(self.valeur("jaugeForcer", "hover").lower().split()[0], etats["hover"]["fill"].lower())
        self.assertEqual(self.valeur("jaugeForcer", "").lower().split()[0], etats["rest"]["fill"].lower())

    def test_jauge_piste_survol(self):
        # Recette de L2-97 : le jour, la partie vide de la jauge fonce au survol et à la pression, au pas de la piste
        # d'un interrupteur éteint (états de la sélection none de controlOff) ; la nuit, elle reste au fond du creux.
        self.demarrer()
        for famille, moment in ((None, None), ("dominante", "jour")):
            if famille:
                self.choisir(famille, moment)
            vue = self.vue(55, famille, moment)
            repos = vue["color"]["controlOff"] if moment == "jour" else vue["elevation"]["field"]["fill"]
            lu = self.lire_jusqua_valeur("pistes", lambda lu: lu[:1] == [repos.lower()])
            self.assertEqual(lu[:1], [repos.lower()])
            for interaction in ("hover", "pressed", "disabled", ""):
                attendu = (vue["states"]["controlOff"]["none"][interaction or "rest"]["fill"] if moment == "jour"
                           else vue["elevation"]["field"]["fill"])
                with self.subTest(moment=moment or "nuit", interaction=interaction or "rest"):
                    self.assertEqual(self.valeur("jaugeForcer", interaction).lower().split()[1], attendu.lower())

    def test_jauge_niveau(self):
        # La bande de niveau est facultative : à niveau négatif (défaut), elle est invisible. À 0,5, elle part du bord
        # gauche de la partie remplie, en fait la moitié, à la hauteur de la barre et au rayon demi-hauteur, en
        # material.highlight sous l'opacité son.niveauOpacite. Coupée, elle disparaît ; au-delà de 1, elle est bornée
        # à la largeur de la partie remplie.
        self.demarrer()
        tokens = self.tokens55()[0]
        h = tokens["density"]["comfortable"]["sliderBar"]
        demi = str(h / 2).rstrip("0").rstrip(".")
        clair, opacite = tokens["material"]["highlight"].lower(), str(tokens["son"]["niveauOpacite"])
        self.assertEqual(self.valeur("jaugeBande").split()[0], "false")
        visible, largeur, remplie, hauteur, rayon, couleur, op = self.lire_bande("0.5").lower().split()
        self.assertEqual((visible, hauteur, rayon, couleur, op), ("true", str(h), demi, clair, opacite))
        self.assertAlmostEqual(float(largeur), float(remplie) / 2, places=2)
        self.ipc("jaugeCoupe", "true")
        self.assertEqual(self.valeur("jaugeBande").split()[0], "false")
        self.ipc("jaugeCoupe", "false")
        visible, largeur, remplie = self.lire_bande("1.4").split()[:3]
        self.assertEqual((visible, largeur), ("true", remplie))
        # À la valeur 0, la partie remplie n'est que le disque de l'icône et rien ne sort : la bande est cachée.
        self.ipc("jaugeValeur", "0")
        self.assertEqual(self.lire_bande("0.5").split()[0], "false")
        self.ipc("jaugeValeur", "0.5")
        self.assertEqual(self.lire_bande("0.5").split()[0], "true")

    def lire_bande(self, niveau: str) -> str:
        """Règle le niveau de la jauge d'essai et rend la ligne « jaugeBande » qui en résulte.

        Entrée : niveau — réel, en texte. Sortie : la valeur journalisée par jaugeBande. Erreurs : celles de valeur.
        Dépendances : ipc, valeur.
        """
        self.ipc("jaugeNiveau", niveau)
        return self.valeur("jaugeBande")

    def attendre_jauge(self, attendu: list) -> None:
        """Relit la couleur de la partie remplie et celle de l'icône de la jauge jusqu'à ce qu'elles valent attendu.

        Rôle : ces couleurs viennent de l'Etat de la jauge, dont les ressorts rejoignent la cible en quelques
        dizaines de millisecondes. Entrée : attendu — [#remplie, #icône] en minuscules. Sortie : aucune.
        Erreurs : échec du test si les couleurs ne sont pas atteintes en deux secondes. Dépendances : valeur.
        """
        for _ in range(40):
            if (lu := self.valeur("jauge").lower().split()[6:9:2]) == attendu:
                return
            time.sleep(0.05)
        self.assertEqual(lu, attendu)

    def test_pastilles(self):
        # Trois disques de density.pastille, espacés de space.scale[1], en pastilles.error, warning et success au
        # repos ; les glyphes en pastilles.glyph ne paraissent qu'au survol (forcé ici, comme la planche), où chaque
        # disque prend la variante de survol de sa teinte ; pressé, la variante pressée. Ces variantes, propres aux
        # pastilles, sont précalculées par l'émetteur ; un disque désactivé, et les trois sous inactive, passent au
        # neutre borderDefault, sans glyphe. Aucun disque n'accepte le focus (Qt.NoFocus).
        self.demarrer()
        tokens = self.tokens55()[0]
        c = {k: v.lower() for k, v in tokens["pastilles"].items()}
        c["borderDefault"] = tokens["color"]["borderDefault"].lower()
        cotes = f'{tokens["density"]["comfortable"]["pastille"]} {tokens["space"]["scale"][1]}'
        teintes, sombre = f'{c["error"]} {c["warning"]} {c["success"]}', c["glyph"]
        self.assertEqual(self.valeur("pastilles").lower(), f"{cotes} {teintes} false false false {sombre} 0")
        self.ipc("pastillesForcer", "hover")
        survol = f'{c["errorHover"]} {c["warningHover"]} {c["successHover"]}'
        self.assertEqual(self.valeur("pastilles").lower(), f"{cotes} {survol} true true true {sombre} 0")
        self.ipc("pastillesForcer", "pressed")
        self.assertEqual(self.valeur("pastilles").lower().split()[2:5],
                         [c["errorPressed"], c["warningPressed"], c["successPressed"]])
        self.ipc("pastillesForcer", "hover")
        self.ipc("pastillesReduire", "false")
        neutre = c["borderDefault"]
        self.assertEqual(self.valeur("pastilles").lower().split()[2:8],
                         [c["errorHover"], neutre, c["successHover"], "true", "false", "true"])
        self.ipc("inactif", "true")
        self.assertEqual(self.valeur("pastilles").lower().split()[2:8], [neutre] * 3 + ["false"] * 3)

    DETACHER = "M .24 .3 L .24 .76 L .7 .76 M .44 .56 L .76 .24 M .5 .24 L .76 .24 L .76 .5"
    TUILER = "M .22 .26 L .78 .26 L .78 .74 L .22 .74 Z M .5 .26 L .5 .74"

    def test_pastilles_orange_detacher(self):
        # Le disque orange montre « détacher » par défaut, le glyphe d'une tuile (L2-42) ; le tiret a disparu.
        self.demarrer()
        self.assertEqual(self.valeur("pastillesOrange", "detacher"), self.DETACHER)

    def test_pastilles_orange_tuiler(self):
        # Posé à « tuiler », le disque orange montre le cadre partagé d'une flottante (L2-42).
        self.demarrer()
        self.assertEqual(self.valeur("pastillesOrange", "tuiler"), self.TUILER)

    def test_pastilles_fenetre_commandes(self):
        # Les trois commandes visent l'adresse de la fenêtre, normalisée en 0x…, jamais la fenêtre active (L2-42) ;
        # une action inconnue, dont l'ancien « reduire », ne rend rien.
        self.demarrer()
        f = 'window = "address:0xabc"'
        self.assertEqual(self.valeur("pastillesCommande", "fermer"), f"hl.dsp.window.close({{ {f} }})")
        self.assertEqual(self.valeur("pastillesCommande", "flottant"), f'hl.dsp.window.float({{ {f}, action = "toggle" }})')
        self.assertEqual(self.valeur("pastillesCommande", "agrandir"),
                         f'hl.dsp.window.fullscreen({{ {f}, mode = "maximized", action = "toggle" }})')
        self.assertEqual(self.valeur("pastillesCommande", "reduire"), "")

    def lire_jusqua(self, cle: str, attendu: str) -> str:
        """Relit une valeur journalisée jusqu'à ce qu'elle vaille l'attendu, ou que le délai expire.

        Entrées : cle — fonction IPC de lecture ; attendu — valeur visée, comparée sans casse.
        Sortie : la dernière valeur lue, en minuscules ; le test la compare à l'attendu.
        Erreurs : celles de valeur. Dépendances : valeur.
        """
        for _ in range(100):  # le changement de thème suit le renommage de theme.json de quelques millisecondes
            if (lu := self.valeur(cle).lower()) == attendu.lower():
                break
            time.sleep(0.05)
        return lu

    def test_knob(self):
        # Le disque de l'interrupteur et la poignée du curseur prennent color.knob, et knob.disabled désactivés,
        # dans le thème actif : au jour, le knob blanc du jour.
        self.demarrer()
        for famille, moment in ((None, None), ("dominante", "jour")):
            if famille:
                self.choisir(famille, moment)
            vue = self.vue(55, famille, moment)
            actif, eteint = vue["color"]["knob"], vue["knob"]["disabled"]
            self.ipc("knobsActifs", "true")
            self.assertEqual(self.lire_jusqua("knobs", f"{actif} {actif}"), f"{actif} {actif}".lower())
            self.ipc("knobsActifs", "false")
            self.assertEqual(self.lire_jusqua("knobs", f"{eteint} {eteint}"), f"{eteint} {eteint}".lower())

    def test_controles_blancs(self):
        # À la nuit, aucun contour ni ombre, et la piste éteinte garde le fond de son Etat (surfaceRaised sur le
        # panneau) : la nuit ne change pas. Au jour, le contour d'un pixel cerne le bouton, le disque, la poignée,
        # l'onglet coché hors barre, neutre hors du curseur (L2-73), et le disque éteint de la bascule ; la poignée
        # porte son ombre ; la piste éteinte et le disque éteint prennent controlOff.
        self.demarrer()
        self.ipc("interrupteurCocher", "false")
        self.ipc("basculeCocher", "false")
        for famille, moment in ((None, None), ("dominante", "jour")):
            if famille:
                self.choisir(famille, moment)
            vue = self.vue(55, famille, moment)
            jour = moment == "jour"
            piste = (vue["color"]["controlOff"] if jour else vue["states"]["surfaceRaised"]["none"]["rest"]["fill"])
            n = "1" if jour else "0"
            attendu = f'{n} {n} {n} {n} {n} {str(jour).lower()} {piste} {piste}'
            with self.subTest(moment=moment or "nuit"):
                self.assertEqual(self.lire_jusqua("contours", attendu), attendu.lower())

    def test_pistes(self):
        # La nuit, la barre de la jauge reste au fond du creux, les pistes du curseur et de la progression à E0 ; le
        # jour, toutes prennent la piste éteinte translucide, color.controlOff (L2-97).
        self.demarrer()
        for famille, moment in ((None, None), ("dominante", "jour")):
            if famille:
                self.choisir(famille, moment)
            vue = self.vue(55, famille, moment)
            if moment == "jour":
                attendu = " ".join([vue["color"]["controlOff"]] * 3)
            else:
                e0 = vue["elevation"]["e0"]["fill"]
                attendu = f'{vue["elevation"]["field"]["fill"]} {e0} {e0}'
            with self.subTest(moment=moment or "nuit"):
                self.assertEqual(self.lire_jusqua("pistes", attendu), attendu.lower())

    def test_vignette_neutre_opaque(self):
        # Le fond d'une vignette neutre (boutons gris de la déconnexion, posés sur le voile) reste opaque aux deux
        # moments, material.thumb.neutralGround : la piste translucide du jour s'y perdrait sur le sombre (L2-97).
        self.demarrer()
        for famille, moment in ((None, None), ("dominante", "jour")):
            if famille:
                self.choisir(famille, moment)
            attendu = self.vue(55, famille, moment)["material"]["thumb"]["neutralGround"]
            with self.subTest(moment=moment or "nuit"):
                self.assertEqual(self.lire_jusqua("vignetteNeutre", attendu), attendu.lower())

    def test_fondus(self):
        # Recette 1 de L2-65 (D157) : les pastilles, le bouton de l'interrupteur et le médaillon rejoignent leur nouvel
        # état par un ressort. Dans le tour même du changement, leur rendu n'a pas bougé et le disque vise une autre
        # couleur que celle qu'il peint ; ensuite, chacun atteint sa cible.
        self.demarrer()
        self.assertEqual(self.valeur("fondus"), "true true true true")
        self.assertEqual(self.lire_jusqua("fondusFin", "true true true"), "true true true")

    def test_pastilles_hors_moment(self):
        # Les pastilles ne dépendent pas du moment : au jour, les mêmes teintes et le même glyphe qu'à la nuit.
        self.demarrer()
        nuit = self.valeur("pastilles").lower()
        p = {k: v.lower() for k, v in self.vue(55)["pastilles"].items()}
        self.assertIn(f'{p["error"]} {p["warning"]} {p["success"]}', nuit)
        self.choisir("dominante", "jour")
        self.attendre("Theme : thème dominante/jour appliqué")
        self.assertEqual(self.valeur("pastilles").lower(), nuit)

    def test_materiau_sur_e2_e3(self):
        # Le fond d'une Surface E2 ou E3 est le Materiau (shader du verre, du reflet et des liserés) ; celui d'une
        # Surface E1 reste un aplat.
        self.demarrer()
        self.assertEqual(self.valeur("materiauSurfaces"), "true false")

    def test_verre_opacite(self):
        # Le verre n'est posé que sur une fenêtre de coque : une Surface surfaceRaised munie de verre prend
        # l'opacité glass.e3 (translucide la nuit aussi depuis D103) ; la Surface panneau, sans verre, reste opaque.
        self.demarrer()
        opacite, panneau, _, _ = self.valeur("verre").split()
        self.assertEqual(float(opacite), self.vue(55)["glass"]["e3"])
        self.assertLess(float(opacite), 1.0)
        self.assertEqual(float(panneau), 1)

    def test_cle_verre(self):
        # Une Surface de verre peut lire une autre clé de Theme.glass que son niveau : celle de la presqu'île suit
        # glass.presquile, 0,60 la nuit et 0,82 le jour, quand E3 reste à 0,60 (D137). Une Surface non peinte ne
        # charge aucun fond (D136).
        self.demarrer()
        self.assertEqual(self.valeur("cleVerre").split(), [str(self.vue(55)["glass"]["presquile"]), "true"])
        self.choisir("dominante", "jour")
        self.attendre("Theme : thème dominante/jour appliqué")
        self.assertEqual(float(self.valeur("cleVerre").split()[0]), 0.82)

    def test_reflet_borne(self):
        # Le reflet est réservé au chrome de moins de material.sheenMaxHeight (80 px) : une surface E2 de 32 px le
        # porte la nuit, une de 120 px le perd. E3 n'en porte plus la nuit (D103), quelle que soit sa hauteur.
        self.demarrer()
        self.ipc("materiauHauteur", "32")
        self.assertEqual(self.valeur("verre").split()[2:], ["false", "true"])
        self.ipc("materiauHauteur", "120")
        self.assertEqual(self.valeur("verre").split()[2:], ["false", "false"])

    def test_materiau_suit_le_moment(self):
        # Bascule à chaud vers le jour : le reflet de E2 s'éteint (sheen faux au jour) et l'opacité suit glass du
        # jour, sans redémarrer la coque.
        self.demarrer()
        self.ipc("materiauHauteur", "32")
        self.assertEqual(self.valeur("verre").split()[3], "true")
        famille = "dominante"  # seule famille qui offre encore le jour (D102)
        self.choisir(famille, "jour")
        self.attendre(f"Theme : thème {famille}/jour appliqué")
        opacite, _, _, reflet = self.valeur("verre").split()
        self.assertEqual(reflet, "false")
        self.assertEqual(float(opacite), self.vue(55, famille, "jour")["glass"]["e3"])

    def test_ombre_e3_seulement_la_nuit(self):
        # L'ombre d'élévation suit elevation.<niveau>.shadow : la nuit, e2 n'en a pas et e3 en a une ; le jour, les
        # deux en ont une. La marge de l'ombre visible est la portée plus le décalage de l'ombre des fenêtres.
        self.demarrer()
        famille = "dominante"  # seule famille qui offre encore le jour (D102)
        for moment, attendu in (("nuit", "false true"), ("jour", "true true")):
            self.choisir(famille, moment)
            self.attendre(f"Theme : thème {famille}/{moment} appliqué")
            with self.subTest(moment=moment):
                visibles, marge = self.valeur("ombres").rsplit(" ", 1)
                self.assertEqual(visibles, attendu)
                m = self.vue(55, famille, moment)["material"]
                self.assertEqual(float(marge), m["shadowBlur"] + m["shadowOffsetY"])

    def test_champ_creux(self):
        # Le fond d'un Champ est un Materiau de niveau field, creusé (ombre interne) la nuit comme le jour.
        self.demarrer()
        famille = "dominante"  # seule famille qui offre encore le jour (D102)
        for moment in ("nuit", "jour"):
            self.choisir(famille, moment)
            self.attendre(f"Theme : thème {famille}/{moment} appliqué")
            with self.subTest(moment=moment):
                self.assertEqual(self.valeur("champMateriau"), "true field 1")

    def test_compteur(self):
        # Le stepper : deux demi-boutons de density.stepperWidth qui prennent ensemble la hauteur du contrôle,
        # arrondis aux seuls coins extérieurs (radius.control), au rôle un cran au-dessus du panneau ; la valeur
        # dans un champ enfoncé. Le demi-bouton dont la borne est atteinte est désactivé. Non éditable, le
        # compteur ne vole pas le focus d'un champ (Qt.TabFocus).
        self.demarrer()
        tokens = self.tokens55()[0]
        d, r = tokens["density"]["comfortable"], tokens["radius"]["control"]
        debut = f'{d["controlHeight"]} {d["stepperWidth"]} {d["controlHeight"]} {r} 0 0 {r} '
        champ = tokens["elevation"]["field"]["fill"].lower()
        self.assertEqual(self.valeur("compteur").lower(), f"{debut}{champ} surfaceraised disabled rest 3 1")
        self.ipc("compteurValeur", "0")
        self.assertEqual(self.valeur("compteur").lower(), f"{debut}{champ} surfaceraised rest disabled 0 1")
        # La largeur réservée au texte tient pour toute valeur, mesurée avec le chiffre le plus large.
        self.assertEqual(self.valeur("compteurLargeur"), "true")

    def test_deroulant(self):
        # Le déroulant montre la valeur choisie et un double chevron dessiné ; sa largeur de contenu est celle du
        # plus long des choix, augmentée de l'écart et du chevron, quel que soit le choix. Son menu reste fermé :
        # aucune liste n'est construite.
        self.demarrer()
        self.assertEqual(self.valeur("deroulant"), "Un 0 double surfaceRaised true false true")
        self.ipc("deroulantRang", "2")
        self.assertEqual(self.valeur("deroulant"), "Trois éléments 2 double surfaceRaised true false true")

    def test_champ_secret(self):
        # Masqué par défaut (echoMode Password, 2) avec l'œil view-reveal ; un clic sur l'œil révèle (echoMode
        # Normal, 0, et l'œil barré view-conceal), un second masque. Avec un secret à lire et un texte vide, le clic
        # demande la révélation au parent sans rien basculer. Les deux icônes se résolvent dans le thème DuneI.
        # Le texte n'atteint jamais le journal.
        self.demarrer()
        secret = "s3cret-jamais-journalise"
        self.ipc("secretTexte", secret)
        self.assertEqual(self.valeur("secret"), f"2 false view-reveal 1 {len(secret)}")
        self.ipc("secretOeil")
        self.assertEqual(self.valeur("secret"), f"0 true view-conceal 1 {len(secret)}")
        self.ipc("secretOeil")
        self.assertEqual(self.valeur("secret"), f"2 false view-reveal 1 {len(secret)}")
        self.ipc("secretTexte", "")
        self.ipc("secretALire", "true")
        self.ipc("secretOeil")
        self.attendre("essai : revelationDemandee")
        self.assertEqual(self.valeur("secret"), "2 false view-reveal 1 0")
        self.assertNotIn(secret, self.journal())

    def test_champ_secret_copiable(self):
        # Le bouton de copie n'existe que si copiable : il se place alors à droite de l'œil, que le champ décale d'une
        # icône et d'un écart. Son clic demande la copie au parent ; confirmerCopie montre le retour (la coche remplace
        # l'icône de copie) jusqu'à la fin de motion.delays.copied. Le champ reste masqué et le texte n'atteint pas le
        # journal.
        self.demarrer()
        motion = self.tokens55()[1]["delays"]["copied"]
        self.assertEqual(self.valeur("secretCopie").split()[:2], ["false", "false"])
        self.ipc("secretCopiable", "true")
        lu = self.valeur("secretCopie").split()
        self.assertEqual(lu[:2], ["true", "false"])
        self.assertGreater(int(lu[2]), 0, "le bouton de copie est à droite de l'œil")
        self.ipc("secretCopier")
        self.attendre("essai : copieDemandee true")
        copie = self.lire_jusqua_valeur("secretCopie", lambda l: l[1] == "true" and l[3] == "1")
        self.assertEqual(copie[4], "2", "le champ reste masqué")
        self.lire_jusqua_valeur("secretCopie", lambda l: l[1] == "false" and l[3] == "0", motion / 1000 + 3)
        self.ipc("secretCopiable", "false")
        self.assertEqual(self.valeur("secretCopie").split()[:2], ["false", "false"])

    def test_recherche(self):
        # La recherche est un Champ en pilule (rayon de la moitié de sa hauteur), avec la loupe system-search à
        # gauche ; le bouton d'effacement edit-clear n'est visible que s'il y a du texte. Les deux icônes se
        # résolvent dans le thème DuneI (Image.Ready vaut 1).
        self.demarrer()
        h = self.tokens55()[0]["density"]["comfortable"]["controlHeight"]
        self.assertEqual(self.valeur("recherche"), f"{h} {h / 2:g} system-search 1 false edit-clear 1")
        self.ipc("rechercheTexte", "abc")
        self.assertEqual(self.valeur("recherche"), f"{h} {h / 2:g} system-search 1 true edit-clear 1")
        # Le bouton d'effacement est au texte secondaire ; désactivé, il prend la couleur désactivée du champ, comme
        # la loupe et le texte, au lieu de rester vif.
        c = self.tokens55()[0]["color"]
        self.assertEqual(self.valeur("rechercheCouleurs").lower().split()[:2], [c["textTertiary"].lower(),
                                                                                c["textSecondary"].lower()])
        self.ipc("rechercheActive", "false")
        loupe, effacer, texte = self.valeur("rechercheCouleurs").split()
        self.assertEqual((loupe, effacer), (texte, texte))
        self.assertNotEqual(effacer.lower(), c["textSecondary"].lower())

    def test_activite(self):
        # Les trois grains : points d'un tiers de c = icons.sizes.default, espacés d'un demi-point, sur une hauteur c, à
        # l'accent du rôle de leur conteneur (sélection active, activeMuted sous inactive). Chacun monte, descend puis
        # se repose, un tiers de periods.spinner par étape, décalé d'une étape sur son voisin, en boucle
        # (Animation.Infinite vaut -1). La pose est donnée « échelle/opacité » : au repos spinner.rest_scale et
        # spinner.rest_opacity du mouvement, au sommet 1 et 1 ; à la phase 0, le troisième grain est au sommet. En
        # marche, la pose suit l'horloge commune de la vague (test_activite_vague) : elle ne se compare qu'à l'arrêt. Les
        # animations tournent tant que l'indicateur est visible et en marche, et s'arrêtent sinon, ancêtre masqué
        # compris (D80) ; arrêté, il tient la pose de sa phase, et la phase 0,5 le fige à mi-cycle.
        self.demarrer()
        tokens, motion = self.tokens55()
        st = tokens["states"]["surfacePanel"]
        c, periode = tokens["icons"]["sizes"]["default"], motion["periods"]["spinner"]
        d, e, o = c / 3, motion["spinner"]["rest_scale"], motion["spinner"]["rest_opacity"]
        # À mi-étape, toute courbe symétrique a parcouru la moitié du chemin : le grain est à mi-hauteur.
        bas, haut, milieu = f"{e:g}/{o:g}", "1/1", f"{round((1 + e) / 2, 3):g}/{round((1 + o) / 2, 3):g}"
        fixe = [f"{round(4 * d, 3):g}", f"{c:g}", st["active"]["rest"]["fill"].lower(), f"{round(d, 3):g}"]
        # Courbe d'une étape : spinner.easing, converti par son nom (QEasingCurve : Linear 0, InOutQuad 3,
        # InOutSine 19).
        courbe = {"Linear": "0", "InOutQuad": "3", "InOutSine": "19"}[motion["spinner"]["easing"]]
        fin = [f"{periode / 3:g}", "-1", courbe]
        lire = lambda: self.valeur("activite").lower().split()
        champs = lire()
        self.assertEqual(champs[:6] + champs[9:], ["true", "true,true,true"] + fixe + fin)
        for visible, running in (("false", "true"), ("true", "false"), ("false", "false")):
            with self.subTest(visible=visible, running=running):
                self.ipc("activiteEtat", visible, running)
                self.assertEqual(lire(), ["false", "false,false,false"] + fixe + [bas, bas, haut] + fin)
        self.ipc("activiteEtat", "true", "true")
        self.assertEqual(lire()[:2], ["true", "true,true,true"])
        # Un ancêtre masqué rend l'indicateur invisible : ses animations s'arrêtent, puis repartent quand il reparaît.
        self.ipc("activiteAncetre", "false")
        self.assertEqual(lire()[1], "false,false,false")
        self.ipc("activiteAncetre", "true")
        self.assertEqual(lire()[1], "true,true,true")
        # Arrêté à la phase 0,5, l'indicateur se fige à mi-cycle : les deux premiers grains à mi-hauteur.
        self.ipc("activiteEtat", "true", "false")
        self.ipc("activitePhase", "0.5")
        self.assertEqual(lire()[6:9], [milieu, milieu, bas])
        # Sous le modificateur inactive, les grains prennent l'accent sans chroma.
        self.ipc("inactif", "true")
        self.assertEqual(lire()[4], st["activeMuted"]["rest"]["fill"].lower())
        # La couleur des grains rejoint cet accent par un ressort : on attend sa fin.
        debut = time.monotonic()
        while time.monotonic() - debut < 2 and self.valeur("activiteGrain").lower() != lire()[4]:
            time.sleep(0.05)
        self.assertEqual(self.valeur("activiteGrain").lower(), lire()[4])

    def test_activite_detruite_en_marche(self):
        # Un indicateur masqué puis détruit dans la même passe ne lit pas d'objet nul : ni « Cannot read » ni TypeError
        # dans le journal (les gestionnaires onRunningChanged et la pose tenue s'exécutent pendant la destruction).
        self.demarrer()
        self.ipc("activiteDetruire")
        self.valeur("activiteGrain")
        time.sleep(0.3)
        journal = self.journal()
        self.assertNotIn("Cannot read", journal, journal)
        self.assertNotIn("TypeError", journal, journal)

    def test_activite_couleur_au_ressort(self):
        # La couleur des grains suit l'accent par un ressort : lue dans la même passe que le passage à inactif, elle est
        # encore celle de active (pas de saut), puis rejoint activeMuted en moins de 2 s ; le retour s'anime de même.
        self.demarrer()
        st = self.tokens55()[0]["states"]["surfacePanel"]
        actif, attenue = st["active"]["rest"]["fill"].lower(), st["activeMuted"]["rest"]["fill"].lower()
        for depart, arrivee, vers in ((actif, attenue, "true"), (attenue, actif, "false")):
            with self.subTest(vers=vers):
                self.assertEqual(self.valeur("activiteBascule", vers).lower(), depart)
                debut = time.monotonic()
                while time.monotonic() - debut < 2 and self.valeur("activiteGrain").lower() != arrivee:
                    time.sleep(0.05)
                self.assertEqual(self.valeur("activiteGrain").lower(), arrivee)

    def test_activite_reduit(self):
        # Mouvement réduit : l'échelle des grains est constante (1), seule l'opacité varie (spinner.rest_opacity au repos,
        # 1 au sommet), avec les mêmes cotes, la même période et les animations toujours en marche.
        self.installer(55)
        (self.dir / "mouvement.json").write_text('{"reduit": true}')
        self.lancer(self.dir)
        self.attendre("essai : prêt true")
        motion = self.tokens55()[1]
        o = motion["spinner"]["rest_opacity"]
        lire = lambda: self.valeur("activite").lower().split()
        champs = lire()
        self.assertEqual(champs[:2], ["true", "true,true,true"])
        self.assertEqual([pose.split("/")[0] for pose in champs[6:9]], ["1", "1", "1"])
        # Arrêté à la phase 0,5 : les deux premiers grains à mi-opacité, toujours à pleine taille.
        self.ipc("activiteEtat", "true", "false")
        self.ipc("activitePhase", "0.5")
        milieu = f"1/{round((1 + o) / 2, 3):g}"
        self.assertEqual(lire()[6:9], [milieu, milieu, f"1/{o:g}"])

    def test_ressorts_figes(self):
        # Sobriété (D80) : le champ et le compteur ne peignent pas le fond de leur Etat. Au survol forcé, leurs
        # ressorts restent à l'arrêt, alors que celui du fond du contrôle simulé, qui le peint, démarre
        # (contre-épreuve), comme celui de l'en-tête de la section dépliable, qui peint la plaque du curseur depuis
        # L2-73. Le texte ne change pas au survol : son ressort reste arrêté.
        self.demarrer()
        self.assertEqual(self.valeur("ressortsFiges"), "true/false false/false false/false true/false")

    def test_depliable(self):
        # Repliée, la section cache son contenu et son chevron pointe à droite (rotation -90 du chevron bas) ;
        # dépliée, le contenu paraît et le chevron pointe en bas, en pivotant sur le ressort reveal (relevé toutes les
        # 50 ms : des angles intermédiaires, puis 0). La hauteur montrée du bloc suit le même ressort (D157) : nulle
        # repliée, des valeurs intermédiaires pendant le dépliage, puis celle du bloc entier ; le repli la ramène à 0.
        # L'en-tête, de la hauteur d'une rangée, ne prend le focus qu'à la tabulation (Qt.TabFocus vaut 1).
        self.demarrer()
        tokens = self.tokens55()[0]
        h = tokens["density"]["comfortable"]["rowHeight"]
        lu = self.valeur("depliable").split()
        self.assertEqual(lu[:6], ["false", "-90", "false", "1", str(h), "0"])
        bloc = float(lu[6])
        self.assertGreater(bloc, 0)
        self.ipc("depliableOuvrir", "true")
        angles, hauteurs = [], []
        for _ in range(60):
            lu = self.valeur("depliable").split()
            angles.append(float(lu[1]))
            hauteurs.append(float(lu[5]))
            if angles[-1] == 0:
                break
            time.sleep(0.05)
        self.assertEqual(lu[:5], ["true", "0", "true", "1", str(h)])
        self.assertEqual(float(lu[5]), bloc)
        self.assertTrue(any(-90 < a < 0 for a in angles), angles)
        self.assertTrue(any(0 < x < bloc for x in hauteurs), hauteurs)
        self.ipc("depliableOuvrir", "false")
        for _ in range(60):
            lu = self.valeur("depliable").split()
            if lu[1] == "-90":
                break
            time.sleep(0.05)
        self.assertEqual((lu[2], lu[5]), ("false", "0"))
        self.ipc("depliableOuvrir", "true")
        # L'en-tête laisse à la plaque du curseur, peinte sur son fond, un retrait de space.scale[1] de chaque côté
        # du contenu : le libellé ne touche pas son bord. Le bloc reste aligné sur le libellé.
        marge, ecart = tokens["space"]["scale"][1], tokens["space"]["scale"][0]
        chevron = tokens["icons"]["sizes"]["dense"]
        gauche, droite, bloc = self.valeur("depliableCotes").split()
        self.assertEqual((float(gauche), float(droite), float(bloc)), (marge, marge, marge + chevron + ecart))

    def test_courbe(self):
        # Deux séries de 60 valeurs : un tracé de 60 points chacune, le maximum égal au plus grand échantillon, l'aire
        # peinte à 12 % d'opacité seulement pour la série qui la demande. Une série vide ne trace aucun chemin et le
        # maximum retombe à son plancher, 1.
        self.demarrer()
        self.assertEqual(self.valeur("courbe"), "42 60 60 true false 0.12 1 0")

    def test_tuile(self):
        # Le libellé de la tuile est à l'échelon 0, en texte tertiaire, au-dessus du contenu ; sa largeur de 2
        # colonnes devient un columnSpan de 2 dans la grille (1 par défaut).
        self.demarrer()
        t = self.tokens55()[0]["color"]["textTertiary"]
        lu = self.valeur("tuile").split()
        self.assertEqual((lu[0], lu[1], lu[2], lu[3].lower(), lu[4]), ("0", "2", "1", t.lower(), "Adresse"))
        self.assertEqual(lu[5:], ["true", "true"])

    def test_icones_des_controles(self):
        # Dans le bouton et la rangée (donc les listes, le menu et le déroulant), l'icône prend icons.sizes.dense,
        # en dimensions réelles comme en taille préférée dans la mise en page de la rangée.
        self.demarrer()
        dense = str(self.tokens55()[0]["icons"]["sizes"]["dense"])
        self.assertEqual(self.valeur("iconesControles").split(), [dense] * 5)

    def test_bascule(self):
        # La bascule à glyphe du Centre de contrôle : un disque de density.toggleSize, au rôle un cran au-dessus du
        # panneau ; allumée, l'accent et le glyphe sur-accent de icons.sizes.default ; éteinte, le fond du cran et le
        # glyphe au texte primaire ; sous inactive, l'accent sans chroma. Elle se coche (checkable) et ne prend le
        # focus qu'à la tabulation (Qt.TabFocus vaut 1). Son libellé, d'échelon 1, se tient sous le disque. Les
        # couleurs rejoignent leur cible par les ressorts de l'Etat : elles sont relues jusqu'à la cible.
        self.demarrer()
        tokens = self.tokens55()[0]
        d, st = tokens["density"]["comfortable"], tokens["states"]["surfaceRaised"]
        glyphe, cote = str(tokens["icons"]["sizes"]["default"]), str(d["toggleSize"])

        def lire(attendu: list[str]) -> list[str]:
            """Relit la bascule d'essai jusqu'à ce qu'elle vaille attendu, ou pendant deux secondes au plus.

            Entrée : attendu — valeurs journalisées attendues, en minuscules. Sortie : la dernière lecture.
            Erreurs : aucune. Dépendances : valeur, time.
            """
            for _ in range(40):
                if (lu := self.valeur("bascule").lower().split()) == attendu:
                    break
                time.sleep(0.05)
            return lu

        for coche, selection, couleurs in (("true", "active", st["active"]["rest"]),
                                           ("false", "none", st["none"]["rest"]),
                                           ("true", "activemuted", st["activeMuted"]["rest"])):
            with self.subTest(coche=coche, selection=selection):
                if selection == "activemuted":
                    self.ipc("inactif", "true")
                self.ipc("basculeCocher", coche)
                attendu = ["surfaceraised", "1", "true", coche, selection, cote, str(d["toggleSize"] // 2),
                           couleurs["fill"].lower(), glyphe, couleurs["text"].lower(), "1", "true"]
                self.assertEqual(lire(attendu), attendu)

    def test_bascule_fondu(self):
        # Avec fondu, le nouveau glyphe paraît pendant que l'ancien, peint par le glyphe sortant, s'efface au ressort
        # « state » ; sans fondu, le glyphe change d'un coup et rien ne sort (D182).
        self.demarrer()
        self.assertEqual(self.valeur("basculeSortant").split(), ["0"])
        self.ipc("basculeGlyphe", "bluetooth-active", "true")
        vues, fin = [], time.monotonic() + DELAI
        while (lu := self.valeur("basculeSortant").split())[0] != "0" or not vues:
            self.assertLess(time.monotonic(), fin, f"glyphe sortant à {lu}")
            vues.append(lu)
        self.assertTrue(any(0 < float(v[0]) < 1 and v[1:] == ["network-wireless"] for v in vues), vues)
        self.ipc("basculeGlyphe", "night-light", "false")
        for _ in range(10):
            self.assertEqual(self.valeur("basculeSortant").split()[0], "0")

    def test_image_medaillon(self):
        """Vérifie qu'un médaillon sans image ne crée aucune icône en couleur (L2-74 f), et que celle d'un médaillon à
        image prend la part reglages.medallionImage de son côté."""
        self.demarrer()
        r = self.tokens55()[0]["reglages"]
        self.assertEqual(self.valeur("imageMedaillon"), f"false {round(r['medallion'] * r['medallionImage'])}")

    def test_reglages(self):
        # Carte et rangées de réglage de la fenêtre Réseau : la rangée à aide prend reglages.rowHelp (erreur en
        # plus), la simple reglages.row ; le texte s'aligne sur reglages.textColumn ; la carte ajoute deux gardes de
        # space.scale[0] ; le médaillon prend reglages.medallion et radius.panel ; actif, c'est un indicateur (L2-73) :
        # le fond neutre (controlRaised au repos), qui reste lisible sur la plaque d'accent du curseur, et la variante
        # pleine de l'icône ; inactif, le même fond neutre et l'icône ordinaire ; la rangée hérite du rôle surfaceRaised
        # de la carte.
        self.demarrer()
        tokens = self.tokens55()[0]
        r, garde = tokens["reglages"], tokens["space"]["scale"][0]
        lu = self.valeur("reglages").split()
        erreur = int(lu[1]) - r["rowHelp"]  # la ligne d'erreur s'ajoute sous la rangée à aide
        self.assertGreater(erreur, 0)
        self.assertEqual([lu[0], int(lu[2])], [f"{garde}/{2 * garde}", r["row"]])
        self.assertEqual(lu[3:6], [str(r["textColumn"]), str(r["medallion"]), str(tokens["radius"]["panel"])])
        neutre = tokens["states"]["controlRaised"]["none"]["rest"]["fill"].lower()
        self.assertEqual(lu[6:8], [neutre, neutre])
        self.assertEqual(lu[8:], ["true", "false", "surfaceRaised"])

    def test_valeur_copie(self):
        # Valeur : le clic (ici l'appel de copier) remplit le presse-papiers, fait passer « Copié » devant la valeur
        # en fondu, puis le minuteur de motion.delays.copied remet la valeur ; au repos, rien n'est copié.
        self.demarrer()
        motion = self.tokens55()[1]["delays"]["copied"]
        self.assertEqual(self.valeur("valeur").split()[:4], ["192.168.1.2", "false", "1", "0"])
        self.ipc("valeurCopier")
        copie = self.lire_jusqua_valeur("valeur", lambda l: l[1] == "true" and l[2] == "0" and l[3] == "1")
        self.assertEqual(copie[4], "192.168.1.2")
        fin = self.lire_jusqua_valeur("valeur", lambda l: l[1] == "false" and l[2] == "1" and l[3] == "0", motion / 1000 + 3)
        self.assertEqual(fin[1:4], ["false", "1", "0"])

    def lire_jusqua_valeur(self, cle: str, ok, delai: float = 3.0) -> list[str]:
        """Relit une mesure jusqu'à ce que ok la satisfasse, ou pendant delai secondes au plus.

        Entrées : cle — mesure IPC ; ok — prédicat sur la liste des mots lus ; delai — durée maximale en secondes.
        Sortie : la dernière lecture, en mots. Erreurs : aucune (le test compare ensuite). Dépendances : valeur.
        """
        fin, lu = time.monotonic() + delai, []
        while time.monotonic() < fin:
            lu = self.valeur(cle).split()
            if ok(lu):
                break
            time.sleep(0.1)
        return lu

    def test_exclusivite(self):
        # Le singleton Overlays seul, sur cinq objets factices qui suivent le protocole d'Overlay (ouvert passe à
        # vrai puis Overlays.ouvrir, ouvert passe à faux puis Overlays.fermer) : A et B sont des attentions, C un
        # contextuel, D et E des contextuels exclusifs (les popovers de la barre). Aucune fenêtre n'est ouverte. La
        # ligne journalisée donne l'attention retenue, le popover exclusif retenu, puis l'état ouvert de A à E.
        self.demarrer()
        self.assertEqual(self.valeur("overlays"), "null null false false false false false")
        self.ipc("ouvrirFactice", "A")
        self.ipc("ouvrirFactice", "A")
        self.assertEqual(self.valeur("overlays"), "A null true false false false false")
        self.ipc("ouvrirFactice", "B")
        self.assertEqual(self.valeur("overlays"), "B null false true false false false")
        self.ipc("ouvrirFactice", "C")
        self.assertEqual(self.valeur("overlays"), "B null false true true false false")
        self.ipc("fermerFactice", "B")
        self.assertEqual(self.valeur("overlays"), "null null false false true false false")
        # Popovers exclusifs : ouvrir E ferme D ; un contextuel ordinaire ou une attention ne touchent pas E.
        self.ipc("ouvrirFactice", "D")
        self.assertEqual(self.valeur("overlays"), "null D false false true true false")
        self.ipc("ouvrirFactice", "E")
        self.assertEqual(self.valeur("overlays"), "null E false false true false true")
        self.ipc("fermerFactice", "C")
        self.ipc("ouvrirFactice", "C")
        self.ipc("ouvrirFactice", "A")
        self.assertEqual(self.valeur("overlays"), "A E true false true false true")
        self.ipc("fermerFactice", "E")
        self.assertEqual(self.valeur("overlays"), "A null true false true false false")

    def test_minuterie_depart(self):
        # MinuterieDepart seule, pilotée par l'IPC (actif, retenu, survole) : un popover que la souris a quitté
        # émet son échéance après motion.delays.dismiss (1,5 s) ; un retour du pointeur annule le compte.
        self.demarrer()
        self.ipc("minuterie", "true", "false", "true")
        self.ipc("minuterie", "true", "false", "false")
        time.sleep(0.8)
        self.ipc("minuterie", "true", "false", "true")
        self.ipc("minuterie", "true", "false", "false")
        time.sleep(0.9)
        self.assertEqual(self.valeur("echeances"), "0")
        time.sleep(1.0)
        self.assertEqual(self.valeur("echeances"), "1")

    def test_minuterie_retenue(self):
        # Retenue (saisie en cours), la minuterie ne compte pas ; relâchée, elle reprend tout le délai.
        self.demarrer()
        self.ipc("minuterie", "true", "true", "true")
        self.ipc("minuterie", "true", "true", "false")
        time.sleep(2.0)
        self.assertEqual(self.valeur("echeances"), "0")
        self.ipc("minuterie", "true", "false", "false")
        time.sleep(2.0)
        self.assertEqual(self.valeur("echeances"), "1")

    def test_minuterie_sans_pointeur(self):
        # Ouvert au clavier, sans que le pointeur soit jamais passé sur lui ni sur son ancre : aucun compte.
        self.demarrer()
        self.ipc("minuterie", "true", "false", "false")
        time.sleep(2.0)
        self.assertEqual(self.valeur("echeances"), "0")

    def test_overlay_ferme_sans_erreur(self):
        # Un Overlay de chaque famille, instancié fermé : son chargeur reste inactif et ne porte aucune fenêtre,
        # aucune attention n'est retenue, et rien n'atteint le journal. L'ouverture réelle n'est jamais faite ici,
        # car une couche overlay au clavier exclusif prendrait le clavier de la session : elle sera vérifiée à
        # l'écran, à la tâche 9.
        self.demarrer()
        self.assertEqual(self.valeur("overlaysFermes"), "attention false true contextuel false true null")
        # La fenêtre d'attention, sortie de l'Overlay pour qu'il se charge sous offscreen, compile sans erreur.
        self.assertEqual(self.valeur("fenetreAttention"), "prête")
        for erreur in ERREURS + ("Overlay.qml", "Overlays.qml"):
            with self.subTest(erreur=erreur):
                self.assertNotIn(erreur, self.journal())

    def test_aucune_erreur_avant_tokens(self):
        self.lancer(self.dir)
        self.attendre("Theme : coque-tokens.json introuvable")
        self.assertEqual(self.valeur("sonde"), "surfacePanel false")
        shutil.copy(Path(self.gen.name) / "motion" / "motion.json", self.dir / "motion.json")
        self.remplacer(55)
        self.attendre("essai : prêt true")
        self.assertEqual(self.valeur("sonde"), "surfacePanel false")
        for erreur in ERREURS:
            with self.subTest(erreur=erreur):
                self.assertNotIn(erreur, self.journal())

    def barre(self, nom: str) -> dict:
        """Lit l'état d'une barre de défilement d'essai : géométrie, ressorts, couleurs et gestes notés.

        Entrée : nom — « complete », « temoin », « courte » ou « origine », la vue d'essai dont on lit la barre.
        Sortie : dictionnaire de la commande IPC « barre » : pouceY, pouceH, pouceDroite (bord droit de la pilule dans
        la barre), largeur, souris (zone du pointeur active), epaisseur (cible), visee, apparition (cible), teinte
        (cible de la pilule), piste (couleur), active, utile, pose et va (derniers arguments de poser et d'aller, notés
        par la vue complète, nuls ailleurs), origine (originY de la vue).
        Erreurs : échec du test si la ligne n'arrive pas ; JSONDecodeError si elle est illisible. Dépendances : valeur.
        """
        return json.loads(self.valeur("barre", nom))

    def test_barre_defilement_geometrie(self):
        # Vue de 200 px sur 800 px de contenu : la pilule couvre 200/800 de la course de sa piste (192 px, après un
        # retrait de 2 px depuis le bord puis de 2 px dans la piste), soit 48 px, et descend de 4 à 148 px du haut au
        # bas du contenu. L'élément mesure la largeur de la zone de saisie (20 px), pilule à 4 px de son bord droit.
        self.demarrer()
        for y, attendu in ((0, 4), (300, 76), (600, 148)):
            with self.subTest(contentY=y):
                self.ipc("barreDefiler", "complete", str(y))
                b = self.barre("complete")
                self.assertAlmostEqual(b["pouceY"], attendu)
                self.assertAlmostEqual(b["pouceH"], 48)
                self.assertAlmostEqual(b["largeur"], 20)
                self.assertAlmostEqual(b["pouceDroite"], b["largeur"] - 4)

    def test_barre_defilement_temoin(self):
        # Le témoin des listes des popovers et du lanceur : sur un contenu immense, la pilule garde sa longueur
        # minimale de 24 px ; l'élément mesure 16 px (8 + 4 × 2) et ne prend jamais le pointeur ; forcé comme s'il
        # était visé, il ne s'élargit pas.
        self.demarrer()
        b = self.barre("temoin")
        self.assertAlmostEqual(b["pouceH"], 24)
        self.assertAlmostEqual(b["largeur"], 16)
        self.assertFalse(b["souris"])
        self.ipc("barreForcer", "temoin", "true")
        b = self.barre("temoin")
        self.assertEqual((b["epaisseur"], b["visee"]), (8, False))

    def test_barre_defilement_survol(self):
        # Visée, la barre complète s'élargit à 12 px, paraît et prend textSecondary ; au repos, elle revient à 8 px en
        # textTertiary. Sa piste est la piste éteinte des contrôles si le thème en a une (jour), sinon le fond enfoncé
        # des champs (nuit, thème d'essai par défaut).
        self.demarrer()
        t = self.tokens55()[0]
        self.ipc("barreForcer", "complete", "true")
        b = self.barre("complete")
        self.assertEqual((b["epaisseur"], b["apparition"], b["teinte"]), (12, 1, t["color"]["textSecondary"].lower()))
        piste = (t["states"]["controlOff"]["none"]["rest"]["fill"] if t.get("controls", {}).get("offTrack")
                 else t["elevation"]["field"]["fill"])
        self.assertEqual(b["piste"], piste.lower())
        self.ipc("barreForcer", "complete", "false")
        b = self.barre("complete")
        self.assertEqual((b["epaisseur"], b["teinte"]), (8, t["color"]["textTertiary"].lower()))

    def test_barre_defilement_apparition(self):
        # Au repos la barre est éteinte ; un défilement l'allume et la fait paraître, puis elle s'éteint et s'efface
        # 800 ms après le dernier mouvement.
        self.demarrer()
        fin = time.monotonic() + DELAI
        while self.barre("complete")["active"] and time.monotonic() < fin:
            time.sleep(0.1)
        self.assertFalse(self.barre("complete")["active"])
        self.ipc("barreDefiler", "complete", "300")
        b = self.barre("complete")
        self.assertEqual((b["active"], b["apparition"]), (True, 1))
        time.sleep(1.2)
        b = self.barre("complete")
        self.assertEqual((b["active"], b["apparition"]), (False, 0))

    def test_barre_defilement_inutile(self):
        # Contenu de 150 px dans une vue de 200 px : rien ne défile, donc ni zone de saisie ni barre, et un signal
        # n'allume rien.
        self.demarrer()
        self.ipc("barreSignaler", "courte")
        b = self.barre("courte")
        self.assertEqual((b["utile"], b["souris"], b["active"]), (False, False, False))

    def test_barre_defilement_tirer(self):
        # Pilule saisie à 10 px de son haut (y = 14) puis tirée de 72 px, la moitié de son jeu de 144 px : la vue est
        # posée à la moitié de sa course de 600 px. Lâchée, la pilule ne suit plus le pointeur.
        self.demarrer()
        self.ipc("barrePresser", "14")
        self.ipc("barreTirer", "86")
        self.assertAlmostEqual(self.barre("complete")["pose"], 300)
        self.ipc("barreLacher")
        self.ipc("barreTirer", "150")
        self.assertAlmostEqual(self.barre("complete")["pose"], 300)

    def test_barre_defilement_piste(self):
        # Un clic dans la piste, sous ou au-dessus de la pilule, avance ou recule d'une hauteur de vue (200 px), et
        # le saut se borne au bout de la course au lieu de la dépasser.
        self.demarrer()
        for y, clic, attendu in ((0, 180, 200), (600, 10, 400), (500, 190, 600)):
            with self.subTest(contentY=y, clic=clic):
                self.ipc("barreDefiler", "complete", str(y))
                self.ipc("barrePresser", str(clic))
                self.ipc("barreLacher")
                self.assertAlmostEqual(self.barre("complete")["va"], attendu)

    def test_barre_defilement_contenu_qui_retrecit(self):
        # Le contenu raccourcit sous la barre allumée (une notification retirée) jusqu'à tenir dans la vue : la barre
        # s'efface et rend le pointeur, sans erreur dans le journal.
        self.demarrer()
        self.ipc("barreDefiler", "complete", "300")
        self.assertTrue(self.barre("complete")["active"])
        self.ipc("barreContenu", "complete", "150")
        b = self.barre("complete")
        self.assertEqual((b["utile"], b["apparition"], b["souris"]), (False, 0, False))
        for erreur in ERREURS:
            with self.subTest(erreur=erreur):
                self.assertNotIn(erreur, self.journal())

    def test_barre_defilement_origine(self):
        # Point de vigilance 3 (L2-33) : une ListView dont l'origine n'est pas nulle. La vue de vingt lignes de 40 px
        # descend en bas, puis cinq lignes s'insèrent en tête, au-dessus des lignes visibles, qui ne bougent pas :
        # l'origine passe à −200. La vue est toujours au bas de son contenu, la pilule touche donc le bas de sa piste,
        # son bord bas à deux retraits (4 px) du bas de la vue de 200 px.
        self.demarrer()
        self.ipc("barreDecaler")
        b = self.barre("origine")
        self.assertNotEqual(b["origine"], 0)
        self.assertAlmostEqual(b["pouceY"] + b["pouceH"], 196, delta=0.5)


    def test_molette_contenu_qui_retrecit(self):
        # D373 : le contenu raccourcit de 800 à 300 px pendant que la molette conduit la vue vers 600. La vue ne finit
        # pas au-delà de sa nouvelle fin (100), et la cible y est ramenée.
        self.demarrer()
        self.ipc("moletteRetrecir", "600", "300")
        fin = time.monotonic() + DELAI
        while (m := json.loads(self.valeur("molette")))["anime"] and time.monotonic() < fin:
            time.sleep(0.05)
        self.assertEqual((m["anime"], m["course"], m["y"], m["cible"]), (False, 100, 100, 100))

@unittest.skipUnless(QS, "Quickshell requis")
class CoqueClavierTest(EssaiCoque, unittest.TestCase):
    """Lance la coque d'essai du clavier, fenêtre ouverte sur la plateforme offscreen, et y frappe des touches.

    La fenêtre ne paraît jamais à l'écran et les touches, synthétisées dans la coque, n'atteignent pas le bureau.
    """

    essai = ROOT / "coque" / "Composants" / "essai" / "clavier"
    teintes = (55,)
    environnement = {"QT_QPA_PLATFORM": "offscreen"}

    valeur = CoqueComposantsTest.valeur
    tokens55 = CoqueComposantsTest.tokens55

    def demarrer(self) -> None:
        """Lance la coque d'essai du clavier, vérifie sa plateforme, puis attend qu'elle soit prête.

        Rôle : la coque journalise Qt.platform.pluginName dès son chargement et n'ouvre sa fenêtre que sous
        offscreen ; la plateforme est vérifiée avant d'attendre « prêt », pour qu'un lancement hors offscreen
        échoue en la nommant, au lieu d'expirer sur une fenêtre qui ne viendra jamais.
        Entrées : aucune. Sortie : aucune.
        Erreurs : échec du test si la plateforme n'est pas offscreen, ou si la coque ne journalise pas sa
        plateforme ou ne se déclare pas prête dans le délai.
        Dépendances : installer, lancer, attendre, journal.
        """
        self.installer(55)
        self.lancer(self.dir)
        self.attendre("essai : plateforme ")
        plateforme = self.journal().split("essai : plateforme ", 1)[1].split()[0]
        self.assertEqual(plateforme, "offscreen", f"coque d'essai du clavier hors offscreen : {plateforme}")
        self.attendre("essai : prêt true")

    def test_dpr_transmis(self):
        # Facteur d'échelle fractionnaire : le Materiau du champ reçoit le rapport de pixels de sa fenêtre, pour
        # tracer ses liserés sur un pixel physique.
        self.environnement = {"QT_QPA_PLATFORM": "offscreen", "QT_SCALE_FACTOR": "1.5"}
        self.demarrer()
        self.assertEqual(self.valeur("materiauDpr"), "1.5")

    def test_marge_du_contextuel(self):
        # La fenêtre d'un contextuel est plus grande que son cadre de 2 * marge dans chaque dimension, pour que
        # l'ombre ne soit pas rognée ; la marge est celle de l'ombre e3.
        self.demarrer()
        self.ipc("ouvrirContextuel")
        for _ in range(100):
            if "absent" not in self.valeur("contextuel"):
                break
            time.sleep(0.05)
        lf, hf, lc, hc, marge = map(float, self.valeur("contextuel").split())
        m = self.vue(55)["material"]
        self.assertEqual(marge, m["shadowBlur"] + m["shadowOffsetY"])
        self.assertEqual((lf, hf), (lc + 2 * marge, hc + 2 * marge))

    def test_cadre_a_sa_place_malgre_la_marge(self):
        # La marge de l'ombre agrandit la fenêtre mais ne doit pas déplacer le cadre visible : le contextuel garde son
        # bord haut à un écart (space.scale[0]) sous l'ancre, comme l'infobulle, qui reste en outre centrée sur elle, que l'ancre soit haute (80 px) ou courte (28 px, moins de deux marges).
        # Sous une ancre, la fenêtre ne se retourne pas verticalement (elle glisse), car aucun rectangle d'ancrage
        # ne serait exact dans les deux sens. L'ancrage est lu sur le rectangle d'ancrage de la fenêtre, car la
        # plateforme offscreen ne positionne pas les popups. Une marge nulle est le même cas, la correction étant
        # alors nulle ; l'essai n'a pas de niveau sans ombre à ouvrir.
        self.demarrer()
        self.ipc("ouvrirContextuel")
        ecart = self.vue(55)["space"]["scale"][0]
        for nom, dy_attendu in (("contextuel", ecart), ("bulle", ecart), ("contextuelCourt", ecart), ("bulleCourte", ecart)):
            for _ in range(100):
                if "absent" not in self.valeur("ancrage", nom):
                    break
                time.sleep(0.05)
            with self.subTest(nom=nom):
                _, dx, dy, marge, flip_y = self.valeur("ancrage", nom).split()
                self.assertGreater(float(marge), 0)
                self.assertEqual((float(dx), float(dy)), (0, dy_attendu))
                self.assertEqual(flip_y, "false")

    def test_origine_du_cadre(self):
        # Le cadre d'une surface surgissante naît sur un segment du bord haut qui couvre son ancre (L2-58) : exact quand
        # la coque place le cadre (serré), supposé aligné à gauche ou centré sinon, de largeur nulle au point de clic,
        # et toujours ramené dans les bornes du cadre. Arguments : bulle, serre, gaucheCadre, ancreL, pointX, largeur.
        self.demarrer()
        cas = (
            (("false", "true", "-40", "30", "", "200"), "40 70"),
            (("true", "false", "0", "30", "", "120"), "45 75"),
            (("false", "false", "0", "300", "", "200"), "0 200"),
            (("false", "true", "-10", "0", "25", "200"), "35 35"),
            (("false", "false", "0", "0", "25", "200"), "0 0"),
            (("false", "true", "15", "30", "", "200"), "0 15"),
        )
        for arguments, attendu in cas:
            with self.subTest(arguments=arguments):
                self.assertEqual(self.valeur("origine", *arguments), attendu)

    @staticmethod
    def lire_forme(ligne: str) -> dict | None:
        """Décode une ligne de forme du cadre d'un Overlay d'essai (fonctions IPC forme et basculer).

        Entrées : ligne — « <nom> <gauche> <droite> <hauteur> <largeur> <hauteurCadre> <opacite> <enSortie> <ouvert>
                  <transition> <masque> », ou « <nom> absent » sans fenêtre.
        Sortie : dictionnaire des champs, ou None sans fenêtre.
        Erreurs : ValueError si un champ numérique est mal formé. Dépendances : aucune.
        """
        champs = ligne.split()
        if champs[1] == "absent":
            return None
        g, d, h, l, hc, o = map(float, champs[1:7])
        return {"gauche": g, "droite": d, "hauteur": h, "largeur": l, "hauteurCadre": hc, "opacite": o,
                "enSortie": champs[7] == "true", "ouvert": champs[8] == "true", "transition": champs[9],
                "masque": champs[10]}

    def forme(self, nom: str) -> dict | None:
        """Lit la forme courante du cadre d'un Overlay d'essai.

        Entrées : nom — « contextuel », « bulle » ou « jetable ». Sortie : voir lire_forme.
        Erreurs : échec du test si la ligne n'arrive pas. Dépendances : valeur, lire_forme.
        """
        return self.lire_forme(self.valeur("forme", nom))

    def suivre(self, nom: str, condition, essais: int = 200) -> list:
        """Relit la forme d'un Overlay d'essai jusqu'à ce que condition la vérifie.

        Entrées : nom — voir forme ; condition — fonction de la forme (dictionnaire ou None) vers un booléen ;
                  essais — nombre maximal de lectures, espacées de 20 ms.
        Sortie : la liste des formes lues, la dernière vérifiant la condition.
        Erreurs : échec du test si la condition n'est jamais vérifiée. Dépendances : forme.
        """
        lues = []
        for _ in range(essais):
            lues.append(self.forme(nom))
            if condition(lues[-1]):
                return lues
            time.sleep(0.02)
        self.fail(f"forme de {nom} jamais atteinte : {lues[-3:]}")

    @staticmethod
    def ouverte(f: dict | None) -> bool:
        """Vrai si le cadre est ouvert et au repos sur sa forme pleine. Entrée : f, forme ou None. Sortie : booléen.

        Rôle : la forme pleine suit la taille implicite du cadre, que la fenêtre arrondit au pixel entier ; un écart de
        moins d'un demi-pixel avec la taille réelle est donc admis. Erreurs : aucune. Dépendances : aucune.
        """
        return f is not None and f["ouvert"] and f["hauteurCadre"] > 0 and all(
            abs(lu - voulu) < 0.5 for lu, voulu in zip((f["gauche"], f["droite"], f["hauteur"]),
                                                      (0, f["largeur"], f["hauteurCadre"])))

    def releve(self, nom: str) -> tuple:
        """Lit le relevé d'un Overlay d'essai : forme à la naissance de la fenêtre, changements de forme et hauteur minimale.

        Entrées : nom — voir forme. Sortie : (gauche, droite, hauteur à la naissance, changements de forme depuis la
        naissance, hauteur minimale depuis la dernière bascule).
        Erreurs : échec du test si la ligne n'arrive pas. Dépendances : valeur.
        """
        g, d, h, n, m = self.valeur("releve", nom).split()
        return float(g), float(d), float(h), int(n), float(m)

    def test_cadre_se_deploie(self):
        # Le cadre d'une surface surgissante naît sur l'origine de son ancre, à hauteur nulle, puis rejoint sa forme
        # pleine par plusieurs images, sans jamais estomper son verre (D111, L2-58). Sous une fenêtre flottante (la
        # coque d'essai), le contextuel naît aligné à gauche et la bulle centrée ; le premier prend la transition
        # overlay, la seconde reveal.
        self.demarrer()
        for nom, transition in (("contextuel", "overlay"), ("bulle", "reveal")):
            with self.subTest(nom=nom):
                self.ipc("basculer", nom)
                f = self.suivre(nom, self.ouverte)[-1]
                g, d, h, changements, _ = self.releve(nom)
                l = f["largeur"]
                attendue = (0, min(100, l)) if nom == "contextuel" else (max(0, (l - 100) / 2), min(l, (l + 100) / 2))
                # Le départ lit la largeur implicite du cadre, seule connue à la construction, que la fenêtre arrondit
                # ensuite au pixel entier : un écart de moins d'un demi-pixel est admis.
                for lu, voulu in zip((g, d, h), (*attendue, 0)):
                    self.assertAlmostEqual(lu, voulu, delta=0.5)
                self.assertGreater(changements, 2)
                self.assertEqual((f["transition"], f["opacite"], f["masque"]), (transition, 1, "plein"))

    def test_fermeture_differee(self):
        # ouvert = false agit aussitôt (ouvert faux, masque vide), mais la fenêtre ne disparaît qu'une fois le cadre
        # replié ; enSortie le dit entre les deux, puis repasse à faux.
        self.demarrer()
        self.ipc("basculer", "contextuel")
        self.suivre("contextuel", self.ouverte)
        f = self.lire_forme(self.valeur("basculer", "contextuel"))
        self.assertIsNotNone(f)
        self.assertEqual((f["ouvert"], f["enSortie"], f["masque"], f["opacite"]), (False, True, "vide", 1))
        lues = self.suivre("contextuel", lambda f: f is None)
        self.assertTrue(all(x["opacite"] == 1 and x["masque"] == "vide" for x in lues[:-1]), lues)
        self.assertEqual(self.valeur("sortie", "contextuel"), "false")

    def test_derniere_image_vide(self):
        # La fenêtre n'est détruite qu'après avoir présenté une image où le cadre n'est plus dessiné : sans elle, le
        # fondu de fermeture de Hyprland porterait la dernière image d'un cadre presque replié, ombre comprise.
        self.demarrer()
        seuil = self.tokens55()[1]["popover"]["rest_threshold_px"]
        self.ipc("basculer", "contextuel")
        self.suivre("contextuel", self.ouverte)
        self.ipc("basculer", "contextuel")
        self.suivre("contextuel", lambda f: f is None)
        hauteur, _ = map(float, self.valeur("derniereImage", "contextuel").split())
        self.assertLess(hauteur, seuil)

    def test_reouverture_pendant_sortie(self):
        # Une réouverture pendant la sortie garde la fenêtre et son contenu, et le cadre repart de sa forme courante :
        # il ne repasse jamais par la hauteur nulle.
        self.demarrer()
        self.ipc("basculer", "contextuel")
        self.suivre("contextuel", self.ouverte)
        contenus = self.valeur("contenus", "contextuel")
        self.ipc("rouvrirEnSortie", "contextuel")
        self.suivre("contextuel", lambda f: self.ouverte(f) and self.valeur("rouvert", "contextuel") == "true")
        self.assertEqual(self.valeur("contenus", "contextuel"), contenus)
        self.assertGreater(self.releve("contextuel")[4], 0)

    def test_fermeture_avant_construction(self):
        # Ouvert puis fermé dans le même tour, avant que le chargeur n'ait construit la fenêtre : aucune fenêtre ne
        # subsiste, et enSortie reste faux.
        self.demarrer()
        self.ipc("ouvrirFermer", "contextuel")
        # Le chargeur, désactivé pendant l'incubation, laisse tomber la fenêtre achevée un instant plus tard.
        self.suivre("contextuel", lambda f: f is None, essais=50)
        self.assertEqual(self.valeur("sortie", "contextuel"), "false")
        time.sleep(0.3)
        self.assertIsNone(self.forme("contextuel"))

    def test_sortie_ancre_cachee(self):
        # Ancre cachée pendant la sortie (le contenu d'un popover hôte qui se ferme) : la fenêtre surgissante reste
        # affichée, car elle ne suit que la fenêtre de son ancre ; le cadre se replie donc comme à toute fermeture, au
        # lieu de disparaître d'un coup sous le fondu de Hyprland, puis la sortie s'achève.
        self.demarrer()
        self.ipc("basculer", "contextuel")
        self.suivre("contextuel", self.ouverte)
        self.ipc("fermerEtCacher", "contextuel")
        f = self.forme("contextuel")
        self.assertIsNotNone(f)
        self.assertTrue(f["enSortie"])
        self.suivre("contextuel", lambda f: f is None)
        self.assertEqual(self.valeur("sortie", "contextuel"), "false")

    def test_sortie_fenetre_ancre_cachee(self):
        # Fenêtre de l'ancre cachée pendant la sortie : la fenêtre surgissante n'est plus affichée et ne présentera
        # plus d'image ; elle est lâchée aussitôt, au lieu d'attendre une image qui ne viendrait pas.
        self.demarrer()
        self.ipc("basculer", "contextuel")
        self.suivre("contextuel", self.ouverte)
        self.ipc("fermerEtCacherFenetre", "contextuel")
        self.suivre("contextuel", lambda f: f is None, essais=10)
        self.assertEqual(self.valeur("sortie", "contextuel"), "false")
        self.ipc("montrerFenetre")

    def test_reouverture_pendant_la_naissance(self):
        # Fenêtre achevée après une fermeture, puis overlay rouvert avant qu'elle ne se lâche : elle se déclare vivante
        # à la réouverture, si bien que la fermeture suivante replie son cadre au lieu de la détruire d'un coup.
        self.demarrer()
        self.ipc("courseReouverture", "contextuel")
        self.suivre("contextuel", self.ouverte)
        f = self.lire_forme(self.valeur("basculer", "contextuel"))
        self.assertIsNotNone(f)
        self.assertTrue(f["enSortie"])

    def test_role_herite_dans_un_overlay(self):
        # Le contenu d'un overlay hérite le rôle de fond surfaceRaised de la Surface du cadre (et son modificateur
        # inactive), même vu à travers la découpe de la forme : un Bouton y prend les couleurs de controlRaised.
        self.demarrer()
        for _ in range(100):
            lu = self.valeur("roleOverlay")
            if lu != "absent":
                break
            time.sleep(0.05)
        self.assertEqual(lu, "surfaceRaised false")

    def test_overlay_detruit_en_sortie(self):
        # Un Overlay détruit pendant la sortie de son cadre emporte sa fenêtre sans erreur.
        self.demarrer()
        self.ipc("creerJetable")
        self.suivre("jetable", self.ouverte)
        self.ipc("detruireJetableEnSortie")
        self.suivre("jetable", lambda f: f is None)
        for erreur in ERREURS + ("Overlay.qml",):
            with self.subTest(erreur=erreur):
                self.assertNotIn(erreur, self.journal())

    def test_sortie_reduite(self):
        # Mouvement réduit (D115) : le cadre garde sa forme pleine et c'est son opacité, verre compris, qui s'efface ;
        # la sortie s'achève. Une préférence rendue normale pendant une sortie réduite ne la bloque pas.
        self.installer(55)
        (self.dir / "mouvement.json").write_text('{"reduit": true}')
        self.lancer(self.dir)
        self.attendre("essai : prêt true")
        self.ipc("basculer", "bulle")
        self.suivre("bulle", lambda f: self.ouverte(f) and f["opacite"] == 1)
        f = self.lire_forme(self.valeur("basculer", "bulle"))
        self.assertTrue(f["enSortie"])
        self.assertAlmostEqual(f["hauteur"], f["hauteurCadre"], delta=0.5)
        lues = self.suivre("bulle", lambda f: f is None)
        self.assertTrue(all(abs(x["hauteur"] - x["hauteurCadre"]) < 0.5 for x in lues[:-1]), lues)
        self.assertTrue(any(0 < x["opacite"] < 1 for x in lues[:-1]) or len(lues) == 1, lues)
        self.ipc("basculer", "bulle")
        self.suivre("bulle", lambda f: self.ouverte(f) and f["opacite"] == 1)
        self.ipc("basculer", "bulle")
        (self.dir / "mouvement.json").write_text('{"reduit": false}')
        self.suivre("bulle", lambda f: f is None)
        self.assertEqual(self.valeur("sortie", "bulle"), "false")

    def test_sortie_reduite_finie_malgre_le_reglage(self):
        # Une sortie commencée en mouvement réduit s'achève au fondu même si le réglage devient normal pendant
        # qu'elle court : le cadre garde sa forme pleine et son opacité baisse (L2-59).
        self.installer(55)
        (self.dir / "mouvement.json").write_text('{"reduit": true}')
        self.lancer(self.dir)
        self.attendre("essai : prêt true")
        self.ipc("basculer", "bulle")
        self.suivre("bulle", lambda f: self.ouverte(f) and f["opacite"] == 1)
        self.ipc("basculer", "bulle")
        f = self.lire_forme(self.valeur("regler", "bulle", "false"))
        self.assertLess(f["opacite"], 1)
        self.assertAlmostEqual(f["hauteur"], f["hauteurCadre"], delta=0.5)
        lues = self.suivre("bulle", lambda f: f is None)
        self.assertTrue(all(x["opacite"] < 1 for x in lues[:-1]), lues)
        self.assertTrue(all(abs(x["hauteur"] - x["hauteurCadre"]) < 0.5 for x in lues[:-1]), lues)

    def test_repli_normal_fini_malgre_le_reglage(self):
        # Un repli commencé en mouvement normal s'achève au repli même si le réglage devient réduit pendant qu'il
        # court : le cadre continue de se replier, sans estomper son verre (L2-59).
        self.demarrer()
        self.ipc("basculer", "contextuel")
        self.suivre("contextuel", self.ouverte)
        self.ipc("basculer", "contextuel")
        self.suivre("contextuel", lambda f: f is not None and 0 < f["hauteur"] < f["hauteurCadre"])
        f = self.lire_forme(self.valeur("regler", "contextuel", "true"))
        self.assertLess(f["hauteur"], f["hauteurCadre"])
        lues = self.suivre("contextuel", lambda f: f is None)
        self.assertTrue(all(x["hauteur"] < x["hauteurCadre"] - 0.5 for x in lues[:-1]), lues)
        self.assertTrue(all(x["opacite"] == 1 for x in lues[:-1]), lues)

    def test_garde_hors_offscreen(self):
        # Contre-épreuve de la garde : sous la plateforme minimal, inoffensive (aucun affichage), demarrer échoue
        # en nommant la plateforme, et la coque, Theme pourtant chargé, n'ouvre jamais sa fenêtre.
        self.environnement = {"QT_QPA_PLATFORM": "minimal"}
        with self.assertRaisesRegex(AssertionError, "hors offscreen : minimal"):
            self.demarrer()
        self.attendre("Theme : chargé")
        time.sleep(0.5)
        self.assertNotIn("essai : prêt", self.journal())

    def test_barre_onglets_un_arret(self):
        # Défaut relevé à l'écran : chaque onglet était un arrêt de tabulation, si bien que Maj+Tab depuis l'onglet
        # coché « composants » menait à « tokens », dans la même barre ; la barre gardait le focus et l'onglet
        # coché, l'accent. La barre n'a plus qu'un arrêt, l'onglet coché ; les flèches changent d'onglet en y
        # portant un focus clavier (le curseur s'y pose).
        self.demarrer()
        self.ipc("touche", "tab")
        self.assertEqual(self.valeur("focus"), "avant 1 none inactive true")
        self.ipc("touche", "tab")
        self.assertEqual(self.valeur("focus"), "composants 1 none inactive true")
        self.ipc("touche", "majtab")
        self.assertEqual(self.valeur("focus"), "avant 1 none inactive true")
        self.ipc("touche", "tab")
        self.ipc("touche", "gauche")
        self.assertEqual(self.valeur("focus"), "tokens 0 inactive none true")
        self.ipc("touche", "droite")
        self.assertEqual(self.valeur("focus"), "composants 1 none inactive true")
        self.ipc("touche", "tab")
        self.assertEqual(self.valeur("focus"), "apres 1 none inactive true")

    def test_rangee_hors_liste_pas_un_arret(self):
        # Hors d'une Liste et d'un GroupeClavier, une Rangee n'est jamais un arrêt de tabulation : le focusPolicy de
        # Qt 6.12 recalcule activeFocusOnTab, que seule une affectation en fin de construction maintient à faux.
        self.demarrer()
        self.assertEqual(self.valeur("arretRangee", "D"), "false")
        self.assertEqual(self.valeur("arretRangee", "C"), "false")

    def test_onglets_segmentes(self):
        # Onglets est un contrôle segmenté : une piste au rayon radius.control, au fond enfoncé
        # (elevation.field.fill), de la hauteur d'un contrôle ; ses segments, de largeurs égales à la plus large de
        # leurs largeurs implicites, sont en retrait de density.segmentInset, au rayon radius.control moins ce
        # retrait, donc concentriques ; un segment non coché n'a pas de fond, au repos comme au survol (§ 7.10).
        self.demarrer()
        tokens = self.tokens55()[0]
        d = tokens["density"]["comfortable"]
        retrait, h0 = d["segmentInset"], d["controlHeight"] - 2 * d["segmentInset"]
        fond, rayon, hauteur, marge, l0, l1, lmax, hs, rs, nu = self.valeur("onglets").split()
        self.assertEqual(fond.lower(), tokens["elevation"]["field"]["fill"].lower())
        rc = tokens["radius"]["control"]
        self.assertEqual((rayon, hauteur, marge), (str(rc), str(d["controlHeight"]), str(retrait)))
        self.assertEqual((l0, l1), (lmax, lmax))
        self.assertEqual((hs, rs), (str(h0), str(rc - retrait)))
        # Le fond du segment non coché est sa propre teinte rendue transparente, d'où le ressort part sans noir ; le
        # ressort peut finir d'y glisser après la création, d'où la relecture.
        fin = time.monotonic() + DELAI
        while (nu := self.valeur("onglets").split()[-1])[:3] != "#00" and time.monotonic() < fin:
            time.sleep(0.1)
        self.assertEqual(nu[:3], "#00", nu)
        # Le survol pose le curseur sur le segment survolé : il prend la plaque neutre de la marque P2 (L2-32), le gris
        # de survol de la sélection inactive, et le segment coché garde sa sélection inactive ; aucun segment à l'accent.
        k2 = tokens["states"]["surfacePanel"]["inactive"]["hover"]["fill"].lower()
        self.ipc("survolerOnglet")
        self.assertEqual(self.valeur("focus").split()[2:4], ["inactive", "inactive"])
        fin = time.monotonic() + DELAI
        while (survol := self.valeur("ongletSurvole").lower().split() + [""] * 3)[2] != k2 and time.monotonic() < fin:
            time.sleep(0.1)
        self.assertEqual(survol[0], "hover")
        self.assertEqual(survol[1:3], [k2, k2], survol)

    def test_curseur_sur_la_barre(self):
        # La barre d'onglets n'a plus d'anneau (L2-73) : au focus clavier, le curseur se pose sur le segment coché,
        # qui prend la plaque neutre (marque P2, L2-32) ; les flèches le déplacent avec le choix, et la sortie de la barre rend au segment coché
        # sa sélection neutre. Ni la barre, ni un segment, ni un contrôle allumé ne déclarent encore d'anneau.
        self.demarrer()
        self.assertEqual(self.valeur("anneaux"), "false false false false false false false")
        self.ipc("touche", "tab")
        self.ipc("touche", "tab")
        self.assertEqual(self.valeur("focus"), "composants 1 none inactive true")
        self.ipc("touche", "gauche")
        self.assertEqual(self.valeur("focus"), "tokens 0 inactive none true")
        self.ipc("touche", "majtab")
        self.assertEqual(self.valeur("focus"), "avant 0 inactive none true")

    def test_reglage_ligne_porte_le_curseur(self):
        # Le focus clavier d'un contrôle porté par une ReglageLigne pose le curseur sur toute la rangée, qui prend
        # la plaque neutre (sélection inactive, marque P2), et l'interrupteur allumé garde sa sélection d'allumé ; le
        # survol de la rangée fait de même, et la souris qui la quitte le retire.
        self.demarrer()
        self.assertEqual(self.valeur("reglageCurseur"), "none false active")
        self.ipc("focaliser", "interrupteur")
        self.assertEqual(self.valeur("reglageCurseur"), "inactive true active")
        self.ipc("focaliser", "bulle")
        self.assertEqual(self.valeur("reglageCurseur"), "none false active")
        self.ipc("survol", "R")
        self.assertEqual(self.valeur("reglageCurseur"), "inactive true active")
        self.ipc("survol", "aucun")
        self.assertEqual(self.valeur("reglageCurseur"), "none false active")

    def k2(self, role: str) -> str:
        """Plaque neutre K2 de la marque P2 (L2-32) pour un rôle de fond, en minuscules.

        Rôle : la plaque du curseur est le fond de survol de la sélection inactive du rôle, Theme.stateColors(role,
        "inactive", "hover"), dans le thème par défaut des tokens de la teinte 55.
        Entrée : role — rôle de fond de l'Etat. Sortie : la couleur #rrggbb. Erreurs : KeyError pour un rôle inconnu.
        Dépendances : tokens55.
        """
        return self.tokens55()[0]["states"][role]["inactive"]["hover"]["fill"].lower()

    def marque(self, nom: str, attendu=None) -> list:
        """Lit la marque du curseur d'un élément de la coque d'essai (voir marque dans la coque d'essai).

        Rôle : relit jusqu'à ce que la condition attendu soit remplie, le temps que les ressorts rejoignent leur
        cible, avec une courte pause entre deux lectures. Entrées : nom — élément ("C", "R", "Z", "T", "rr0",
        "menu"…) ; attendu — fonction qui reçoit les champs lus (couleurs en minuscules, rôle tel quel), et rend vrai
        quand l'état visé est atteint, ou None pour une seule lecture.
        Sortie : les derniers champs lus. Erreurs : celles de valeur. Dépendances : valeur, DELAI.
        """
        fin = time.monotonic() + DELAI
        while True:
            lu = [c if i == 1 else c.lower() for i, c in enumerate(self.valeur("marque", nom).split())]
            if attendu is None or attendu(lu) or time.monotonic() >= fin:
                return lu
            time.sleep(0.05)

    def test_p2_plaque_neutre(self):
        # Marque P2 (L2-32) : sous le curseur, le fond d'une Rangee hors liste, de la plaque d'une Liste, d'un Onglet et
        # d'une ZoneCurseur est la plaque neutre K2, le gris de survol de la sélection inactive de son rôle, jamais
        # l'accent. Le rôle attendu de chaque élément est écrit ici, pour qu'un rôle de fond erroné ne passe pas.
        self.demarrer()
        accent = self.tokens55()[0]["color"]["accent"].lower()
        for nom, survol, role in (("C", "C", "surfaceWindow"), ("menu", "1", "surfaceWindow"),
                                  ("T", "T", "surfacePanel"), ("Z", "Z", "surfacePanel")):
            with self.subTest(element=nom):
                self.ipc("survol", survol)
                k2 = self.k2(role)
                lu = self.marque(nom, lambda v: v[0] == "true" and v[2] == k2)
                self.assertEqual(lu[:3], ["true", role, k2], lu)
                self.assertNotEqual(lu[2], accent)

    def test_p2_icone_accent(self):
        # Marque P2 : sous le curseur, seule l'icône de la rangée prend l'accent autonome ; son libellé garde le texte
        # de l'état, celui de la plaque neutre, jamais le sur-accent. Le curseur parti, l'icône rejoint le libellé.
        self.demarrer()
        t = self.tokens55()[0]
        accent = t["color"]["accentStandalone"].lower()
        texte = t["states"]["surfaceWindow"]["inactive"]["hover"]["text"].lower()
        self.ipc("survol", "C")
        lu = self.marque("C", lambda v: v[3] == accent and v[4] == texte)
        self.assertEqual((lu[1], lu[3], lu[4]), ("surfaceWindow", accent, texte), lu)
        self.assertNotEqual(lu[4], t["color"]["onAccent"].lower())
        self.ipc("survol", "aucun")
        lu = self.marque("C", lambda v: v[0] == "false" and v[3] == v[4])
        self.assertEqual((lu[0], lu[3]), ("false", lu[4]), lu)

    def test_p2_interrupteur_allume_inchange(self):
        # Plus d'inversion sur la plaque (D198 retirée par L2-32) : sous le curseur d'une ReglageLigne, l'interrupteur
        # allumé garde la piste à l'accent, comme la case cochée d'une ZoneCurseur.
        self.demarrer()
        accent = self.tokens55()[0]["color"]["accent"].lower()
        self.ipc("focaliser", "interrupteur")
        self.assertEqual(self.valeur("allumes").lower().split()[:2], ["true", accent])
        self.ipc("survol", "Z")
        self.assertEqual(self.valeur("allumes").lower().split()[2:], ["true", accent])

    def test_p2_selection_et_curseur(self):
        # Rangée d'une colonne de navigation à la fois sélectionnée et sous le curseur : la plaque neutre K2 remplace
        # le fond levé de la sélection (controlRaised), et le libellé garde sa graisse moyenne ; hors du curseur, le
        # fond levé revient.
        self.demarrer()
        leve = self.tokens55()[0]["states"]["controlRaised"]["none"]["rest"]["fill"].lower()
        k2 = self.k2("surfaceWindow")
        self.ipc("listeNavigation", "true")
        self.ipc("survol", "1")
        lu = self.marque("menu", lambda v: v[0] == "true" and v[2] == k2)
        self.assertEqual((lu[0], lu[1], lu[2], lu[5]), ("true", "surfaceWindow", k2, "true"), lu)
        self.ipc("survol", "aucun")
        lu = self.marque("menu", lambda v: v[0] == "false")
        self.assertEqual((lu[0], lu[2], lu[5]), ("false", leve, "true"), lu)

    def test_p2_une_seule_marque(self):
        # Une seule marque par vue (D191, D197) : focus clavier sur la rangée 1, pointeur posé sur la rangée 3, seule
        # la 3 porte la plaque K2 ; une touche ↓, dernier mouvement, la donne à la 2 seule.
        self.vers_rangees()
        self.ipc("survol", "rr2")
        marquee = ["true", "surfaceWindow", self.k2("surfaceWindow")]
        def fonds() -> list:
            return [self.marque(n)[:3] == marquee for n in ("rr0", "rr1", "rr2")]
        fin = time.monotonic() + DELAI
        while (lu := fonds()) != [False, False, True] and time.monotonic() < fin:
            time.sleep(0.05)
        self.assertEqual(lu, [False, False, True])
        self.ipc("touche", "bas")
        fin = time.monotonic() + DELAI
        while (lu := fonds()) != [False, True, False] and time.monotonic() < fin:
            time.sleep(0.05)
        self.assertEqual(lu, [False, True, False])

    def test_zone_desactivee_sans_curseur(self):
        # L2-73 : une ZoneCurseur dont le contrôle est désactivé ne prend jamais le curseur, au survol comme au focus.
        self.demarrer()
        self.ipc("caseActive", "false")
        self.ipc("survol", "Z")
        self.assertEqual(self.valeur("allumes").split()[2], "false")
        self.ipc("caseActive", "true")
        self.assertEqual(self.valeur("allumes").split()[2], "true")

    def test_zone_sans_marque_ni_au_survol_ni_a_la_pression(self):
        # Recette de L2-73 : une ZoneCurseur sans marque ne prend le curseur ni au survol, ni au focus, ni à la
        # pression, et ne relaie pas la pression de son contrôle : sa plaque reste transparente.
        self.demarrer()
        self.ipc("zoneMarque", "false")
        self.ipc("survol", "Z")
        self.ipc("appuyer", "Z", "true")
        sous, down, fond = self.valeur("zonePlaque").split()
        self.ipc("appuyer", "Z", "false")
        self.assertEqual((sous, down), ("false", "false"))
        self.assertTrue(fond.startswith("#00"), fond)

    def test_barre_jamais_sans_arret(self):
        # Quand l'onglet coché est désactivé, il ne peut plus prendre le focus : les autres onglets redeviennent des
        # arrêts, pour que la barre ne soit jamais sautée par la tabulation.
        self.demarrer()
        self.ipc("ongletActif", "false")
        self.ipc("touche", "tab")
        self.ipc("touche", "tab")
        self.assertEqual(self.valeur("focus").split()[0], "tokens")

    def test_jauge_clavier(self):
        # La jauge est un arrêt de tabulation après le champ, qui prend un focus clavier (visualFocus) ; les flèches
        # la règlent.
        self.demarrer()
        for _ in range(7):  # avant, composants, apres, groupe vertical, groupe horizontal, champ, jauge
            self.ipc("touche", "tab")
        self.assertEqual(self.valeur("focus").split()[0], "jauge")
        self.assertEqual(self.valeur("jauge"), "0.5 true")
        self.ipc("touche", "droite")
        self.assertEqual(self.valeur("jauge"), "0.6 true")
        self.ipc("touche", "gauche")
        self.ipc("touche", "gauche")
        self.assertEqual(self.valeur("jauge"), "0.4 true")

    def test_compteur_clavier(self):
        # Le compteur est un arrêt de tabulation après la jauge, au focus clavier (visualFocus) ; les flèches haut et
        # bas et la molette changent la valeur entre ses bornes, et le demi-bouton de la borne atteinte se désactive.
        self.demarrer()
        for _ in range(8):  # avant, composants, apres, groupe vertical, groupe horizontal, champ, jauge, compteur
            self.ipc("touche", "tab")
        self.assertEqual(self.valeur("focus").split()[0], "compteur")
        self.assertEqual(self.valeur("compteur"), "1 true true true")
        for _ in range(3):
            self.ipc("touche", "haut")
        self.assertEqual(self.valeur("compteur"), "3 true false true")
        for _ in range(4):
            self.ipc("touche", "bas")
        self.assertEqual(self.valeur("compteur"), "0 true true false")
        self.ipc("molette", "1")
        self.assertEqual(self.valeur("compteur").split()[0], "1")
        self.ipc("molette", "-1")
        self.assertEqual(self.valeur("compteur").split()[0], "0")

    def attendre_valeur(self, cle: str, attendu: str) -> None:
        """Relit une valeur journalisée jusqu'à ce qu'elle vaille attendu, pour un état qui s'établit en différé.

        Rôle : l'ouverture d'un Overlay passe par un LazyLoader asynchrone, et sa fermeture par la levée du focus.
        Entrées : cle — nom de la fonction IPC de lecture ; attendu — valeur attendue.
        Sortie : aucune. Erreurs : échec du test si la valeur n'est pas atteinte au délai DELAI ; l'échéance se mesure
        en temps, non en relectures, pour qu'une machine chargée (suite en parallèle, L2-87) n'épuise pas l'attente.
        Dépendances : valeur, DELAI.
        """
        fin = time.monotonic() + DELAI
        while (lu := self.valeur(cle)) != attendu and time.monotonic() < fin:
            time.sleep(0.05)
        self.assertEqual(lu, attendu)

    def test_deroulant_clavier(self):
        # Fermé, les flèches changent la valeur, bornée au modèle, et émettent activated si elle change. Espace
        # ouvre le menu au clavier : la rangée courante est la valeur, son contour paraît (focusClavier) et seule
        # elle porte la coche ; tant que le menu est ouvert, les flèches ne changent plus la valeur sous lui. Un clic
        # sur une rangée la choisit et ferme. Ouvert à la souris, le menu ne montre pas le contour ; sa sélection
        # suit le pointeur, la coche reste sur la valeur. Sous offscreen, le menu (une fenêtre surgissante) ne
        # devient jamais la fenêtre du clavier, et HyprlandFocusGrab est inerte : le choix se fait au pointeur, la
        # navigation au clavier dans la Liste étant éprouvée par ailleurs.
        self.demarrer()
        for _ in range(9):  # avant, composants, apres, groupe vertical, groupe horizontal, champ, jauge, compteur, deroulant
            self.ipc("touche", "tab")
        self.assertEqual(self.valeur("focus").split()[0], "deroulant")
        self.assertEqual(self.valeur("deroulant"), "0 Un 0 false")
        self.ipc("touche", "bas")
        self.assertEqual(self.valeur("deroulant"), "1 Deux 1 false")
        for _ in range(2):
            self.ipc("touche", "bas")
        self.assertEqual(self.valeur("deroulant"), "2 Trois 2 false")
        self.ipc("touche", "haut")
        self.assertEqual(self.valeur("deroulant"), "1 Deux 3 false")
        self.ipc("touche", "espace")
        self.attendre_valeur("deroulant", "1 Deux 3 true 1 true false true false")
        self.ipc("touche", "bas")
        self.assertEqual(self.valeur("deroulant"), "1 Deux 3 true 1 true false true false")
        self.ipc("pointerRangee", "2", "true")
        self.attendre_valeur("deroulant", "2 Trois 4 false")
        self.ipc("cliquerDeroulant")
        self.attendre_valeur("deroulant", "2 Trois 4 true 2 false false false true")
        self.ipc("pointerRangee", "0", "false")
        self.assertEqual(self.valeur("deroulant"), "2 Trois 4 true 0 false false false true")
        self.ipc("pointerRangee", "0", "true")
        self.attendre_valeur("deroulant", "0 Un 5 false")

    def test_recherche_clavier(self):
        # La recherche est un arrêt de tabulation après le déroulant ; Échap efface son texte, et laisse le focus ;
        # le bouton d'effacement, visible tant qu'il y a du texte, efface au clic.
        self.demarrer()
        for _ in range(10):  # avant, composants, apres, groupe vertical, groupe horizontal, champ, jauge, compteur, deroulant, recherche
            self.ipc("touche", "tab")
        self.assertEqual(self.valeur("focus").split()[0], "recherche")
        self.ipc("rechercheTexte", "abc")
        self.assertEqual(self.valeur("recherche"), "«abc» true")
        self.ipc("touche", "echap")
        self.assertEqual(self.valeur("recherche"), "«» false")
        self.ipc("touche", "echap")
        self.assertEqual(self.valeur("focus").split()[0], "recherche")
        self.ipc("rechercheTexte", "xyz")
        self.ipc("cliquerEffacer")
        self.assertEqual(self.valeur("recherche"), "«» false")

    def test_bouton_entree(self):
        # Entrée active le Bouton qui a le focus une seule fois (Espace aussi) ; le Déroulant, qui gère déjà Entrée
        # lui-même, l'ouvre sans activation supplémentaire.
        self.demarrer()
        self.ipc("focaliser", "bulle")
        self.ipc("touche", "entree")
        self.assertEqual(self.valeur("bulle").split()[-1], "1")
        self.ipc("touche", "espace")
        self.assertEqual(self.valeur("bulle").split()[-1], "2")
        self.ipc("focaliser", "deroulant")
        self.ipc("touche", "entree")
        v = self.valeur("deroulant").split()
        self.assertEqual((v[2], v[3]), ("0", "true"))
        self.assertEqual(self.valeur("bulle").split()[-1], "2")

    def test_depliable_clavier(self):
        # L'en-tête de la section est un arrêt de tabulation après la recherche, qui porte le curseur au clavier ;
        # Espace et Entrée basculent la section, le clic aussi. Le bloc se replie sur le ressort reveal (D157) : il reste
        # visible le temps du repli, d'où la relecture jusqu'à l'état attendu.
        self.demarrer()
        for _ in range(11):  # … deroulant, recherche, en-tête de la section
            self.ipc("touche", "tab")
        self.assertEqual(self.valeur("focus").split()[0], "entete")
        self.assertEqual(self.valeur("depliable"), "false false true")
        # Sous le curseur, le chevron rejoint l'accent autonome par son ressort (D330).
        fin = time.monotonic() + DELAI
        while len(set((lu := self.valeur("chevronDepliable")).lower().split())) != 1 and time.monotonic() < fin:
            time.sleep(0.05)
        self.assertEqual(len(set(lu.lower().split())), 1, f"chevron sans l'accent sous le curseur : {lu}")
        self.ipc("touche", "espace")
        self.assertEqual(self.relire("depliable", "true true true"), "true true true")
        self.ipc("touche", "entree")
        self.assertEqual(self.valeur("depliable").split()[0], "false")
        self.assertEqual(self.relire("depliable", "false false true"), "false false true")
        self.ipc("cliquerDepliable")
        self.assertEqual(self.relire("depliable", "true true true").split()[:2], ["true", "true"])

    def relire(self, cle: str, attendu: str) -> str:
        """Relit une valeur journalisée jusqu'à ce qu'elle vaille l'attendu, pendant DELAI secondes au plus.

        Entrées : cle — fonction IPC de lecture ; attendu — valeur visée. Sortie : la dernière valeur lue, que le test
        compare. Erreurs : celles de valeur. Dépendances : valeur.
        """
        fin = time.monotonic() + DELAI
        while (lu := self.valeur(cle)) != attendu and time.monotonic() < fin:
            time.sleep(0.05)
        return lu

    def test_bascule_clavier(self):
        # La bascule est un arrêt de tabulation après l'en-tête de la section, qui prend un focus clavier (visualFocus)
        # sans anneau ; Espace l'allume puis l'éteint, et allumée elle prend l'accent.
        self.demarrer()
        for _ in range(12):  # … recherche, en-tête de la section, bascule
            self.ipc("touche", "tab")
        self.assertEqual(self.valeur("focus").split()[0], "bascule")
        self.assertEqual(self.valeur("bascule"), "false none true")
        self.ipc("touche", "espace")
        self.assertEqual(self.valeur("bascule"), "true active true")
        self.ipc("touche", "espace")
        self.assertEqual(self.valeur("bascule").split()[0], "false")

    def test_activite_fenetre(self):
        # Dans une vraie fenêtre, les Animators des trois grains de l'indicateur partent et tiennent, puis s'arrêtent
        # avec lui. La course au chargement du mouvement (un Animator parti sur une durée nulle s'arrête dès la
        # première image) ne se reproduit pas sous offscreen : elle a été relevée sous Wayland (tâche 9 septies).
        self.demarrer()
        self.assertEqual(self.valeur("activite"), "false false false")
        self.ipc("activiteMarche", "true")
        time.sleep(0.5)
        self.assertEqual(self.valeur("activite"), "true true true")
        self.ipc("activiteMarche", "false")
        self.assertEqual(self.valeur("activite"), "false false false")

    def cliches_activite(self, nombre: int, pas: int, affichage: int = 0, pause: int = 0) -> list:
        """Photographie l'indicateur d'activité à intervalle régulier et mesure ses trois grains sur chaque cliché.

        Rôle : les Animators ne mettent pas à jour les propriétés des grains pendant leur course ; la vague se lit
        donc sur le rendu, agrandi douze fois par la coque d'essai. Un grain occupe le quart gauche, le quart
        central ou le quart droit du cliché : son opacité est l'alpha le plus fort de sa bande, son échelle la
        hauteur de sa tache rapportée au tiers de la hauteur du cliché, sa couleur celle du centre de sa bande.
        Entrées : nombre de clichés ; pas, intervalle en ms ; affichage et pause, durées en ms de la marche et de
                  l'arrêt alternés (affichage nul : la marche n'est pas touchée).
        Sortie : liste de (instant en ms, [(opacité, échelle, couleur « #rrggbb ») pour chaque grain]).
        Erreurs : échec du test si les clichés n'arrivent pas dans le délai. Dépendances : valeur, Pillow.
        """
        from PIL import Image
        dossier = Path(self.tmp.name)
        instants = self.valeur("activiteCliches", str(dossier), str(nombre), str(pas), str(affichage), str(pause))
        mesures = []
        for rang, instant in enumerate(instants.split(",")):
            image = Image.open(dossier / f"{rang}.png").convert("RGBA")
            largeur, hauteur = image.size
            grains = []
            for centre in (1 / 8, 1 / 2, 7 / 8):
                bande = image.crop((round((centre - 1 / 8) * largeur), 0, round((centre + 1 / 8) * largeur), hauteur))
                alpha = bande.getchannel("A")
                fort = alpha.getextrema()[1]
                tache = alpha.point(lambda a: 255 if fort and a > fort / 2 else 0).getbbox()
                rouge, vert, bleu, _ = bande.getpixel((bande.width // 2, hauteur // 2))
                grains.append((fort / 255, (tache[3] - tache[1]) / (hauteur / 3) if tache else 0,
                               f"#{rouge:02x}{vert:02x}{bleu:02x}"))
            mesures.append((float(instant), grains))
        return mesures

    def test_activite_vague(self):
        # Sur un cycle complet, lu sur le rendu : chaque grain atteint une fois, et une seule, l'opacité 1 et
        # l'échelle 1, à l'accent du rôle (sélection active de surfaceWindow, faute de Surface englobante), et les
        # sommets se suivent de gauche à droite à un tiers de période d'écart.
        self.demarrer()
        tokens, motion = self.tokens55()
        periode, accent = motion["periods"]["spinner"], tokens["states"]["surfaceWindow"]["active"]["rest"]["fill"]
        self.ipc("activiteMarche", "true")
        # Le raccord à l'horloge commune dure au plus un tiers de période : la mesure commence après lui.
        time.sleep(periode / 2000)
        mesures = self.cliches_activite(nombre=periode // 20, pas=25)
        cycle = [m for m in mesures if m[0] - mesures[0][0] < periode]
        self.assertGreater(len(cycle), periode // 40, "clichés trop espacés pour lire un cycle")
        sommets = []
        for rang in range(3):
            opacites = [grains[rang][0] for _, grains in cycle]
            with self.subTest(grain=rang):
                instant, grains = max(cycle, key=lambda m: m[1][rang][0])
                self.assertGreaterEqual(grains[rang][0], 0.97)
                self.assertGreaterEqual(grains[rang][1], 0.95)
                self.assertEqual(grains[rang][2], accent.lower())
                # Une seule montée au-dessus de 0,9 sur le cycle, lu en boucle : un seul sommet.
                hauts = [o > 0.9 for o in opacites]
                self.assertEqual(sum(1 for i, h in enumerate(hauts) if h and not hauts[i - 1]), 1, opacites)
                sommets.append(instant)
        for rang in range(3):
            with self.subTest(ecart=rang):
                ecart = (sommets[(rang + 1) % 3] - sommets[rang]) % periode
                self.assertAlmostEqual(ecart, periode / 3, delta=periode / 12)

    def test_activite_affichages_courts(self):
        # Montré par affichages plus courts que la montée du grain central (0,45 période, puis 0,13 d'arrêt),
        # l'indicateur ne repart pas du début de sa vague : il la reprend où l'horloge commune la place, si bien
        # que les trois grains atteignent leur sommet tour à tour. Repartie de zéro à chaque affichage, la vague
        # n'éclairait jamais le grain central, qui ne monte qu'au deuxième tiers du cycle.
        self.demarrer()
        periode = self.tokens55()[1]["periods"]["spinner"]
        mesures = self.cliches_activite(nombre=3 * periode // 25 + 24, pas=25, affichage=round(0.45 * periode),
                                        pause=round(0.13 * periode))
        for rang in range(3):
            with self.subTest(grain=rang):
                self.assertGreaterEqual(max(grains[rang][0] for _, grains in mesures), 0.9)

    def test_infobulle_delai(self):
        # Le délai de l'infobulle est armé dès que le pointeur entre sur la cible, et échoit après delays.tooltip de
        # survol continu ; le départ du pointeur le désarme et la referme. Un clic la masque jusqu'à ce que le
        # pointeur reparte, sans prendre le clic au bouton. L'infobulle d'essai n'a pas de texte : due, elle
        # n'ouvre aucune fenêtre (troisième champ). L'état suivant un survol est lu dans le même appel que le survol
        # (survolerBulle), pour que la lecture ne coure pas après le délai.
        self.demarrer()
        delai = self.tokens55()[1]["delays"]["tooltip"] / 1000
        self.assertEqual(self.valeur("bulle"), "false false false 0")
        self.assertEqual(self.valeur("survolerBulle"), "true false false 0")
        time.sleep(delai / 2)
        self.assertEqual(self.valeur("bulle"), "true false false 0")
        time.sleep(delai)
        self.assertEqual(self.valeur("bulle"), "false true false 0")
        self.ipc("quitterBulle")
        self.assertEqual(self.valeur("bulle"), "false false false 0")
        self.assertEqual(self.valeur("survolerBulle"), "true false false 0")
        self.ipc("appuyerBulle")
        self.assertEqual(self.valeur("bulle"), "false false false 1")
        time.sleep(1.5 * delai)
        self.assertEqual(self.valeur("bulle"), "false false false 1")
        self.ipc("quitterBulle")
        self.assertEqual(self.valeur("survolerBulle"), "true false false 1")

    def test_infobulle_cible_detruite(self):
        # Les gestionnaires de l'infobulle naissent dans sa cible et meurent avec elle. Cible détruite pendant que la
        # bulle est due : l'infobulle n'a plus de cible, cesse d'être due et ne lève aucune erreur ; une nouvelle
        # cible reçoit ses propres gestionnaires, qui arment de nouveau le délai.
        self.demarrer()
        delai = self.tokens55()[1]["delays"]["tooltip"] / 1000
        self.assertEqual(self.valeur("mobile"), "false false false false false")
        # Le pointeur est d'abord posé ailleurs (sur la recherche), loin du coin où la cible va naître.
        self.ipc("quitterBulle")
        self.ipc("cibleNouvelle")
        self.assertEqual(self.valeur("mobile"), "true true false false false")
        self.ipc("survolerMobile")
        self.assertEqual(self.valeur("mobile"), "true true true false true")
        time.sleep(1.5 * delai)
        self.assertEqual(self.valeur("mobile"), "true true false true true")
        self.ipc("cibleDetruire")
        time.sleep(0.2)
        self.assertEqual(self.valeur("mobile"), "false false false false false")
        # La nouvelle cible naît sous le pointeur, au même endroit : ses gestionnaires la voient survolée.
        self.ipc("cibleNouvelle")
        self.ipc("survolerMobile")
        self.assertEqual(self.valeur("mobile"), "true true true false true")
        for erreur in ERREURS + ("Cannot read property",):
            with self.subTest(erreur=erreur):
                self.assertNotIn(erreur, self.journal())

    def test_infobulle_cible_cachee(self):
        # Une cible cachée ne laisse ni délai armé ni bulle due, et la bulle ne s'arme pas tant que la cible reste
        # cachée, même si le pointeur y est resté ; montrée de nouveau, le survol qui dure l'arme.
        self.demarrer()
        delai = self.tokens55()[1]["delays"]["tooltip"] / 1000
        self.ipc("quitterBulle")
        self.ipc("cibleNouvelle")
        self.ipc("survolerMobile")
        self.assertEqual(self.valeur("mobile"), "true true true false true")
        self.ipc("cibleVisible", "false")
        self.assertEqual(self.valeur("mobile").split()[2:4], ["false", "false"])
        time.sleep(1.5 * delai)
        self.assertEqual(self.valeur("mobile").split()[2:4], ["false", "false"])
        self.ipc("cibleVisible", "true")
        self.ipc("quitterBulle")
        self.ipc("survolerMobile")
        time.sleep(1.5 * delai)
        self.assertEqual(self.valeur("mobile").split()[3], "true")
        # Due, la cible qui se cache referme la bulle.
        self.ipc("cibleVisible", "false")
        self.assertEqual(self.valeur("mobile").split()[2:4], ["false", "false"])
        for erreur in ERREURS + ("Cannot read property",):
            with self.subTest(erreur=erreur):
                self.assertNotIn(erreur, self.journal())

    def test_infobulle_detruite_avant_sa_cible(self):
        # Détruite alors que sa cible survit, l'Infobulle retire les gestionnaires qu'elle avait posés sur la cible :
        # un survol et un clic ultérieurs sur la cible ne lèvent aucune erreur de référence, et le bouton reçoit
        # toujours son clic.
        self.demarrer()
        self.ipc("infobulleJetable")
        self.assertEqual(self.valeur("jetable"), "true true true")
        self.ipc("detruireInfobulle")
        time.sleep(0.2)
        self.assertEqual(self.valeur("jetable"), "false false false")
        self.ipc("survolerBulle")
        self.ipc("appuyerBulle")
        self.ipc("quitterBulle")
        self.assertEqual(self.valeur("bulle").split()[3], "1")
        for erreur in ERREURS + ("Cannot read property",):
            with self.subTest(erreur=erreur):
                self.assertNotIn(erreur, self.journal())

    def test_pastilles_souris(self):
        # Les glyphes paraissent au survol du groupe ; chaque pastille émet son signal au clic ; la pastille de
        # réduction désactivée ne montre plus de glyphe et ne réagit plus. Les pastilles ne prennent pas le focus.
        self.demarrer()
        self.assertEqual(self.valeur("pastilles"), "false false false false 0 0 0")
        self.ipc("pointerPastille", "0", "false")
        self.assertEqual(self.valeur("pastilles"), "true true true true 0 0 0")
        for rang in range(3):
            self.ipc("pointerPastille", str(rang), "true")
        self.assertEqual(self.valeur("pastilles"), "true true true true 1 1 1")
        self.ipc("pastillesReduire", "false")
        self.ipc("pointerPastille", "1", "true")
        self.assertEqual(self.valeur("pastilles"), "true true false true 1 1 1")
        self.assertEqual(self.valeur("focus").split()[0], "aucun")
        # Seul le disque survolé prend la variante de survol de sa teinte, et seul le disque pressé la variante
        # pressée ; les autres restent au repos.
        tokens = self.tokens55()[0]
        c = {k: v.lower() for k, v in tokens["pastilles"].items()}
        c["borderDefault"] = tokens["color"]["borderDefault"].lower()
        self.ipc("pointerPastille", "0", "false")
        self.assertEqual(self.valeur("pastillesCouleurs").lower().split(),
                         [c["errorHover"], c["borderDefault"], c["success"]])
        self.ipc("appuyerPastille", "2", "true")
        self.assertEqual(self.valeur("pastillesCouleurs").lower().split(),
                         [c["error"], c["borderDefault"], c["successPressed"]])
        self.ipc("appuyerPastille", "2", "false")

    def test_curseur_unique(self):
        # Une vue n'a qu'un curseur (L2-73) : le focus clavier le pose sur le bouton A, le survol de B le lui prend,
        # et la souris qui quitte B le rend au focus clavier resté sur A, qui ne reste jamais sans marque.
        self.demarrer()
        self.ipc("focaliser", "bulle")
        self.ipc("touche", "tab")
        self.assertEqual(self.valeur("curseurBoutons"), "inactive none A")
        self.ipc("survol", "B")
        self.assertEqual(self.valeur("curseurBoutons"), "none inactive B")
        self.ipc("survol", "aucun")
        self.assertEqual(self.relire("curseurBoutons", "inactive none A"), "inactive none A")

    def test_touche_reprend_le_curseur(self):
        # Le pointeur posé sur B garde le curseur, mais Espace, qui enfonce A focalisé au clavier, le ramène sur A :
        # la touche est le dernier mouvement, et la plaque montre le bouton qui agit.
        self.demarrer()
        self.ipc("focaliser", "bulle")
        self.ipc("touche", "tab")
        self.ipc("survol", "B")
        self.assertEqual(self.valeur("curseurBoutons"), "none inactive B")
        self.ipc("touche", "espace")
        self.assertEqual(self.valeur("curseurBoutons"), "inactive none A")

    def test_ligne_reprend_le_curseur(self):
        # Le pointeur qui quitte le bouton d'action E pour revenir sur sa rangée C rend la plaque à la rangée, encore
        # survolée, même quand le focus clavier est ailleurs dans la vue (sur A) : le survol, dernier mouvement,
        # l'emporte sur le focus.
        self.demarrer()
        self.ipc("focaliser", "bulle")
        self.ipc("touche", "tab")
        self.ipc("survol", "C")
        self.assertEqual(self.valeur("rangeeSeule", "C").split()[1], "true")
        self.ipc("survol", "E")
        self.assertEqual(self.valeur("rangeeSeule", "C").split()[1], "false")
        self.ipc("survol", "C")
        time.sleep(0.2)  # laisse passer le tour où le focus clavier reprendrait le curseur s'il l'emportait
        self.assertEqual(self.valeur("rangeeSeule", "C").split()[1], "true")
        self.assertEqual(self.valeur("curseurBoutons").split()[2], "aucun")

    def test_valeur_sans_contour(self):
        # La valeur copiable n'a plus de contour de focus orange (L2-73) : atteinte au clavier ou survolée, elle porte
        # la plaque du curseur, la plaque neutre K2 de la marque P2 (L2-32) ; aucun de ses enfants ne peint de contour.
        self.demarrer()
        k2 = self.k2("surfacePanel")
        self.assertEqual(self.marque("V")[1], "surfacePanel")
        self.assertEqual(self.valeur("valeurCurseur").split()[0::2], ["false", "0"])
        # Le curseur s'établit après l'appel (focus, puis arbitre du curseur) : la valeur est relue jusqu'à l'attendu.
        self.ipc("focaliser", "valeur")
        self.attendre_valeur("valeurCurseur", f"true {k2} 0")
        self.ipc("focaliser", "bulle")
        self.assertEqual(self.valeur("valeurCurseur").split()[0], "false")
        self.ipc("survol", "V")
        self.attendre_valeur("valeurCurseur", f"true {k2} 0")

    def test_curseur_oublie_a_la_fermeture(self):
        # Le porteur rendu invisible (une vue qui se ferme) lâche le curseur, sans erreur au journal.
        self.demarrer()
        self.ipc("survol", "B")
        self.assertEqual(self.valeur("curseurBoutons").split()[2], "B")
        self.ipc("curseurVisible", "B", "false")
        self.assertEqual(self.valeur("curseurBoutons").split()[2], "aucun")
        for erreur in ERREURS + ("Cannot read property",):
            with self.subTest(erreur=erreur):
                self.assertNotIn(erreur, self.journal())

    def test_curseur_inactif(self):
        # Sous le modificateur inactive, le curseur garde la plaque neutre de la marque P2 (L2-32) : elle ne porte pas
        # d'accent, qu'il n'y a donc pas à éteindre.
        self.demarrer()
        self.ipc("curseurInactif", "true")
        self.ipc("survol", "A")
        self.assertEqual(self.valeur("curseurBoutons"), "inactive none A")

    def test_selection_hors_curseur_neutre(self):
        # La sélection fournie d'un élément qui suit le curseur reste neutre (inactive), jamais à l'accent, sous le
        # curseur comme hors de lui (marque P2, L2-32) ; le curseur passe de A à B sans qu'aucun ne prenne l'accent.
        self.demarrer()
        self.ipc("curseurSelectionne", "true")
        self.assertEqual(self.valeur("curseurBoutons"), "inactive none aucun")
        self.ipc("survol", "A")
        self.assertEqual(self.valeur("curseurBoutons"), "inactive none A")
        self.ipc("survol", "B")
        self.assertEqual(self.valeur("curseurBoutons"), "inactive inactive B")

    def test_bouton_danger_sous_le_curseur(self):
        # Marque P2 (L2-32) : un bouton destructeur garde son texte color.error, au repos comme sous le curseur, où il
        # prend la plaque neutre K2 comme tout bouton, sans aplat rouge ; pressé, le fond de pression de la sélection
        # inactive. Les couleurs rejoignent leur cible au ressort des états.
        self.demarrer()
        etats = self.tokens55()[0]["states"]["surfacePanel"]["inactive"]
        erreur = self.tokens55()[0]["color"]["error"].lower()
        k2, presse = etats["hover"]["fill"].lower(), etats["pressed"]["fill"].lower()
        self.ipc("boutonDanger", "A", "true")
        self.assertEqual(self.relire_si("A", lambda v: v[1] == erreur)[1], erreur)
        self.ipc("survol", "A")
        self.assertEqual(self.relire_si("A", lambda v: v[:2] == [k2, erreur])[:2], [k2, erreur])
        self.ipc("appuyer", "A", "true")
        self.assertEqual(self.relire_si("A", lambda v: v[0] == presse)[:2], [presse, erreur])
        self.ipc("appuyer", "A", "false")

    def test_bouton_sans_filet_sous_le_curseur(self):
        # Au jour, le bouton non plat est cerné du contour controls.outline hors du curseur ; sous le curseur, son filet
        # rejoint le fond visé et se fond dans la plaque neutre K2, comme celui de l'onglet ; le curseur parti, le
        # contour revient. Les couleurs rejoignent leur cible au ressort des états.
        self.demarrer()
        self.choisir("dominante", "jour")
        self.attendre("Theme : thème dominante/jour appliqué")
        contour = self.vue(55, "dominante", "jour")["controls"]["outline"].lower()
        self.assertEqual(self.relire_si("A", lambda v: v[3] == contour)[3], contour)
        self.ipc("survol", "A")
        v = self.relire_si("A", lambda v: v[3] == v[2] == v[0] != contour)
        self.assertEqual((v[3], v[0]), (v[2], v[2]))
        self.assertNotEqual(v[3], contour)
        self.ipc("survol", "B")
        self.assertEqual(self.relire_si("A", lambda v: v[3] == contour)[3], contour)

    def test_pression_sous_le_curseur(self):
        # Sous le curseur, la marque est la plaque K2 (inactive/hover), mais la pression n'est pas avalée : le bouton
        # pressé vise le fond inactive/pressed, distinct de la plaque, puis y revient relâché (marque P2, L2-32).
        self.demarrer()
        inactif = self.tokens55()[0]["states"]["surfacePanel"]["inactive"]
        repos, presse = inactif["hover"]["fill"].lower(), inactif["pressed"]["fill"].lower()
        self.assertNotEqual(presse, repos)
        self.ipc("survol", "B")
        self.assertEqual(self.valeur("boutonCouleurs", "B").lower().split()[2], repos)
        self.ipc("appuyer", "B", "true")
        self.assertEqual(self.valeur("boutonCouleurs", "B").lower().split()[2], presse)
        self.ipc("appuyer", "B", "false")
        self.assertEqual(self.valeur("boutonCouleurs", "B").lower().split()[2], repos)

    def relire_si(self, nom: str, condition) -> list[str]:
        """Relit les couleurs d'un bouton de la vue jusqu'à ce qu'elles remplissent une condition, pendant DELAI
        secondes au plus, le temps que leurs ressorts rejoignent leur cible.

        Entrées : nom — "A" ou "B" ; condition — fonction qui reçoit les champs lus (couleurs en minuscules, rôle tel quel), et rend vrai quand
                  l'état visé est atteint.
        Sortie : les derniers champs lus, que le test compare. Erreurs : celles de valeur. Dépendances : valeur.
        """
        fin = time.monotonic() + DELAI
        while not condition(lu := self.valeur("boutonCouleurs", nom).lower().split()) and time.monotonic() < fin:
            time.sleep(0.05)
        return lu

    def test_attention_sans_fenetre(self):
        # Si la fenêtre d'attention ne peut se construire (ici, la plateforme offscreen n'a pas de PanelWindow),
        # l'Overlay journalise l'échec et se referme, et le registre Overlays ne retient aucune attention fantôme.
        self.demarrer()
        self.assertEqual(self.valeur("attention"), "false null")
        self.ipc("ouvrirAttention")
        self.attendre("Overlay : fenêtre d'attention non construite.")
        self.attendre_valeur("attention", "false null")

    def test_menu_selection_suit_survol(self):
        # Le survol d'une rangée en fait la rangée courante, donc sélectionnée, dans toute Liste (L2-73) : le menu
        # comme le témoin suivent le pointeur.
        self.demarrer()
        self.assertEqual(self.valeur("menu"), "0 0")
        self.ipc("survoler", "2")
        self.assertEqual(self.valeur("menu"), "2 2")

    def test_pas_de_contour(self):
        # La plaque remplace le contour de focus (L2-73) : aucune rangée ne montre de contour, ni au clavier (liste
        # focalisée, focusClavier vrai) ni sous le pointeur.
        self.demarrer()
        self.ipc("survol", "1")
        self.assertEqual(self.valeur("contours"), "0 0")

    def plaque(self) -> list:
        """Lit la plaque de la liste du menu de la coque d'essai du clavier.

        Rôle : traduit la teinte visée de la plaque en « k2 » (plaque neutre de la marque P2, fond de survol de la
        sélection inactive du rôle surfaceWindow), « neutre » (fond controlRaised au repos) ou la couleur lue, pour des
        comparaisons lisibles.
        Entrées : aucune. Sortie : [courante, teinte, rang de la plaque, porteur, activée], en chaînes.
        Erreurs : échec du test si la coque ne répond pas. Dépendances : valeur, tokens55.
        """
        etats = self.tokens55()[0]["states"]
        noms = {etats["surfaceWindow"]["inactive"]["hover"]["fill"].lower(): "k2",
                etats["controlRaised"]["none"]["rest"]["fill"].lower(): "neutre"}
        lu = self.valeur("plaqueListe").split()
        lu[1] = noms.get(lu[1].lower(), lu[1])
        return lu

    def test_survol_deplace_la_courante(self):
        # Le survol d'une rangée en fait la rangée courante et lui donne le curseur : la plaque neutre K2 s'y pose, et
        # Entrée, la liste focalisée, active cette rangée.
        self.demarrer()
        self.ipc("survol", "2")
        self.assertEqual(self.plaque(), ["2", "k2", "2", "2", "-1"])
        self.ipc("focaliser", "menu")
        self.ipc("touche", "entree")
        self.assertEqual(self.plaque(), ["2", "k2", "2", "2", "2"])

    def test_fleche_apres_survol(self):
        # Après un survol, la flèche part de la rangée survolée et emporte le curseur sur la nouvelle courante.
        self.demarrer()
        self.ipc("survol", "1")
        self.ipc("focaliser", "menu")
        self.ipc("touche", "bas")
        self.assertEqual(self.plaque(), ["2", "k2", "2", "2", "-1"])

    def test_pointeur_quitte_la_liste(self):
        # Le pointeur qui quitte la liste emporte le curseur : la rangée courante reste marquée par la plaque, au fond
        # neutre controlRaised.
        self.demarrer()
        self.ipc("survol", "1")
        self.ipc("survol", "aucun")
        self.assertEqual(self.plaque(), ["1", "neutre", "1", "aucun", "-1"])

    def test_curseur_a_l_ouverture(self):
        # Une liste qui paraît sous le pointeur immobile donne le curseur à la rangée survolée : la plaque neutre K2
        # s'y pose dès l'ouverture.
        self.demarrer()
        self.ipc("curseurVisible", "menu", "false")
        self.ipc("survol", "1")
        self.ipc("curseurVisible", "menu", "true")
        fin = time.monotonic() + DELAI
        while self.plaque() != ["1", "k2", "1", "1", "-1"] and time.monotonic() < fin:
            time.sleep(0.1)
        self.assertEqual(self.plaque(), ["1", "k2", "1", "1", "-1"])

    def test_rangee_seule(self):
        # Hors d'une Liste, la rangée peint son propre fond : la plaque neutre K2 de la marque P2 sous le curseur
        # (L2-32), transparent sinon, même encore survolée quand le clavier a posé le curseur ailleurs dans sa vue.
        self.demarrer()
        k2 = self.k2("surfaceWindow")
        self.ipc("survol", "C")
        self.assertEqual(self.valeur("rangeeSeule", "C").lower(), f"{k2} true")
        self.ipc("focaliser", "bulle")
        self.ipc("touche", "tab")
        self.assertEqual(self.valeur("curseurBoutons").split()[2], "A")
        fond, porte = self.valeur("rangeeSeule", "C").split()
        self.assertEqual((fond[:3], porte), ("#00", "false"))

    def test_rangee_sans_vue(self):
        # Sans arbitre du curseur dans ses ancêtres, la rangée seule suit la règle locale : survolée, elle porte le
        # curseur et prend la plaque neutre K2 ; quittée, elle redevient transparente.
        self.demarrer()
        k2 = self.k2("surfaceWindow")
        self.ipc("survol", "D")
        self.assertEqual(self.valeur("rangeeSeule", "D").lower(), f"{k2} true")
        self.ipc("survol", "aucun")
        fond, porte = self.valeur("rangeeSeule", "D").split()
        self.assertEqual((fond[:3], porte), ("#00", "false"))

    def test_curseur_au_changement_de_vue(self):
        # Un contrôle déjà survolé qui change de vue prend le curseur de sa nouvelle vue sans attendre de geste.
        self.demarrer()
        self.ipc("survol", "B")
        self.ipc("curseurAutreVue")
        self.assertEqual(self.valeur("curseurBoutons"), "none inactive B")

    def test_curseur_oublie_par_l_ancetre(self):
        # Le porteur caché par un ancêtre (sa vue entière qui se ferme) lâche le curseur, sans erreur au journal.
        self.demarrer()
        self.ipc("survol", "B")
        self.assertEqual(self.valeur("curseurBoutons").split()[2], "B")
        self.ipc("curseurVisible", "vue", "false")
        self.assertEqual(self.valeur("curseurBoutons").split()[2], "aucun")
        for erreur in ERREURS + ("Cannot read property",):
            with self.subTest(erreur=erreur):
                self.assertNotIn(erreur, self.journal())

    def test_curseur_du_champ(self):
        # Défaut relevé à l'écran : le curseur de texte restait affiché après la perte du focus. TextInput ne
        # pilote ni la visibilité ni le clignotement d'un cursorDelegate : le délégué suit cursorVisible et
        # clignote à la demi-période de cursorFlashTime, comme le curseur natif.
        self.demarrer()
        for _ in range(6):  # avant, composants, apres, groupe vertical, groupe horizontal, champ
            self.ipc("touche", "tab")
        flash = int(self.valeur("curseur").split()[2])
        vus, fin = set(), time.monotonic() + 2 * flash / 1000
        while time.monotonic() < fin:
            vus.add(" ".join(self.valeur("curseur").split()[:2]))
        self.assertEqual(vus, {"true true", "true false"} if flash >= 2 else {"true true"})
        self.ipc("touche", "majtab")
        fin = time.monotonic() + flash / 1000
        while time.monotonic() < fin:
            self.assertEqual(self.valeur("curseur").split()[:2], ["false", "false"])


    def groupe(self) -> dict:
        """Lit l'état des groupes d'essai : élément focalisé, marque de clavier, membres courants, porteur, activations.

        Entrées : aucune. Sortie : dictionnaire des champs de la commande IPC « groupe » (focus, visuel, courantV,
        nombreV, courantH, nombreH, nombreVide, porteur, activations).
        Erreurs : échec du test si la ligne n'arrive pas. Dépendances : valeur.
        """
        c = self.valeur("groupe").split()
        return {"focus": c[0], "visuel": c[1] == "true", "courantV": c[2], "nombreV": int(c[3]), "courantH": c[4],
                "nombreH": int(c[5]), "nombreVide": int(c[6]), "porteur": c[7], "activations": list(map(int, c[8:]))}

    def vers_groupe(self) -> None:
        """Démarre la coque et tabule jusqu'au premier membre du groupe vertical (avant, composants, apres, groupe)."""
        self.demarrer()
        for _ in range(4):
            self.ipc("touche", "tab")

    def test_groupe_un_seul_arret(self):
        # Le groupe est un seul arrêt : Tab y entre sur le premier membre, le suivant mène au groupe horizontal, et
        # Maj + Tab revient au membre courant du groupe vertical.
        self.vers_groupe()
        self.assertEqual(self.groupe()["focus"], "gv1")
        self.ipc("touche", "tab")
        self.assertEqual(self.groupe()["focus"], "gh1")
        self.ipc("touche", "majtab")
        g = self.groupe()
        self.assertEqual((g["focus"], g["visuel"]), ("gv1", True))

    def test_groupe_fleches(self):
        # Vertical : ↓ avance sans boucle et → ne bouge pas ; horizontal : → avance, ↓ ne bouge pas.
        self.vers_groupe()
        for touche, attendu in (("bas", "gv2"), ("bas", "gv3"), ("bas", "gv3"), ("droite", "gv3"), ("haut", "gv2")):
            with self.subTest(touche=touche):
                self.ipc("touche", touche)
                self.assertEqual(self.groupe()["focus"], attendu)
        self.ipc("touche", "tab")
        for touche, attendu in (("bas", "gh1"), ("droite", "gh2"), ("droite", "gh3"), ("droite", "gh3"), ("gauche", "gh2")):
            with self.subTest(touche=touche):
                self.ipc("touche", touche)
                self.assertEqual(self.groupe()["focus"], attendu)

    def test_groupe_memoire(self):
        # Le groupe se souvient de son dernier membre : Tab puis Maj + Tab y ramènent.
        self.vers_groupe()
        self.ipc("touche", "bas")
        self.ipc("touche", "tab")
        self.ipc("touche", "majtab")
        g = self.groupe()
        self.assertEqual((g["focus"], g["courantV"]), ("gv2", "gv2"))

    def test_groupe_entree_espace(self):
        # Entrée puis Espace activent chacun le membre focalisé.
        self.vers_groupe()
        self.ipc("touche", "entree")
        self.ipc("touche", "espace")
        self.assertEqual(self.groupe()["activations"][0], 2)

    def test_groupe_secondaire(self):
        # → entre dans l'action secondaire d'un membre d'un groupe vertical, ← en revient.
        self.vers_groupe()
        self.ipc("touche", "bas")
        self.ipc("touche", "droite")
        g = self.groupe()
        self.assertEqual((g["focus"], g["visuel"], g["courantV"]), ("gs2", True, "gv2"))
        self.ipc("touche", "gauche")
        self.assertEqual(self.groupe()["focus"], "gv2")

    def test_groupe_retrait_apres_glissement(self):
        # L2-91 : le membre courant qui disparaît passe le focus à son voisin du dessous à l'écran, ou à celui du
        # dessus s'il était le dernier, même quand les membres ont glissé depuis le dernier recensement. Ici V1 glisse
        # sous V3, le courant : retiré, V3 passe le focus à V1, désormais au-dessous de lui, et non au premier (V2).
        self.vers_groupe()
        self.ipc("touche", "bas")
        self.ipc("touche", "bas")
        self.assertEqual(self.groupe()["focus"], "gv3")
        self.ipc("groupeGlisser", "gv1", "200")
        self.ipc("groupeCacher", "gv3", "false")
        g = self.groupe()
        self.assertEqual((g["focus"], g["courantV"], g["nombreV"], g["visuel"]), ("gv1", "gv1", 2, True))
        # Le dernier à l'écran (V1) retiré, le focus remonte à son voisin du dessus, V2.
        self.ipc("groupeCacher", "gv1", "false")
        g = self.groupe()
        self.assertEqual((g["focus"], g["courantV"], g["nombreV"]), ("gv2", "gv2", 1))

    def test_groupe_retrait_du_courant_glisse(self):
        # L2-91 : le membre courant qui glisse lui-même avant d'être caché est jugé à sa place réelle au retrait, et
        # non à celle où il a pris le focus. Ici V1, courant, glisse sous V3 puis disparaît : aucun membre ne suit plus
        # sa place, le focus va donc au dernier, V3, et non à V2, monté à l'ancienne place de V1.
        self.vers_groupe()
        self.assertEqual(self.groupe()["focus"], "gv1")
        self.ipc("groupeGlisser", "gv1", "200")
        self.ipc("groupeCacher", "gv1", "false")
        g = self.groupe()
        self.assertEqual((g["focus"], g["courantV"], g["nombreV"], g["visuel"]), ("gv3", "gv3", 2, True))

    def dynamique(self) -> list[str]:
        """Lit l'état du groupe dynamique : membre focalisé, membre courant et nombre de membres.

        Entrées : aucune. Sortie : liste [focus, courant, nombre], en texte (« aucun » pour un membre absent).
        Erreurs : échec du test si la ligne n'arrive pas. Dépendances : valeur.
        """
        return self.valeur("dynamique").split()

    def test_groupe_delegue_detruit_apres_glissement(self):
        # L2-91 : le délégué courant que son modèle déplace (un tri, sans changement d'enfants, donc sans recensement)
        # puis détruit passe le focus selon la place qu'il occupait à l'écran à son retrait. D1, courant, descend au bas
        # de la liste puis est retiré : le focus va au dernier, D3, et non à D2, monté à l'ancienne place de D1.
        self.demarrer()
        self.ipc("dynamiqueRemplir", "d1,d2,d3")
        self.assertEqual(self.dynamique(), ["aucun", "d1", "3"])
        self.ipc("dynamiqueEntrer")
        self.ipc("dynamiqueDeplacer", "0", "2")
        self.ipc("dynamiqueRetirer", "2")
        self.assertEqual(self.dynamique(), ["d3", "d3", "2"])

    def test_groupe_vide_repart_du_premier(self):
        # Un groupe qui se vide oublie son courant et sa place : rempli de nouveau (radio coupée puis rallumée), il
        # repart du premier membre, et non de celui qui occupe la place du dernier courant.
        self.demarrer()
        self.ipc("dynamiqueRemplir", "d1,d2,d3")
        self.ipc("dynamiqueEntrer")
        self.ipc("touche", "bas")
        self.ipc("touche", "bas")
        self.assertEqual(self.dynamique(), ["d3", "d3", "3"])
        self.ipc("dynamiqueRemplir", "")
        self.assertEqual(self.dynamique(), ["aucun", "aucun", "0"])
        self.ipc("dynamiqueRemplir", "e1,e2,e3")
        self.assertEqual(self.dynamique(), ["e1", "e1", "3"])

    def test_groupe_membre_retire(self):
        # Le membre courant qui disparaît passe le focus à son voisin du dessous, ou à celui du dessus s'il était le
        # dernier ; le membre courant n'est jamais nul tant que le groupe a des membres.
        self.vers_groupe()
        self.ipc("touche", "bas")
        self.ipc("groupeCacher", "gv2", "false")
        g = self.groupe()
        self.assertEqual((g["focus"], g["courantV"], g["nombreV"], g["visuel"]), ("gv3", "gv3", 2, True))
        self.ipc("groupeCacher", "gv3", "false")
        g = self.groupe()
        self.assertEqual((g["focus"], g["courantV"], g["nombreV"]), ("gv1", "gv1", 1))
        self.ipc("groupeCacher", "gv2", "true")
        self.assertEqual(self.groupe()["nombreV"], 2)

    def test_groupe_vide_saute(self):
        # Un groupe dont tous les membres sont cachés n'est pas un arrêt : Tab le traverse.
        self.vers_groupe()
        self.assertEqual(self.groupe()["nombreVide"], 0)
        self.ipc("touche", "tab")
        self.ipc("touche", "tab")
        self.assertEqual(self.groupe()["focus"], "champ")
        self.ipc("groupeCacher", "vide", "true")
        self.assertEqual(self.groupe()["nombreVide"], 3)
        self.ipc("touche", "majtab")
        self.assertEqual(self.groupe()["focus"], "gvide1")

    def test_groupe_sans_marque_a_la_souris(self):
        # Un clic ne montre aucune marque de clavier : le membre n'est porteur du curseur que tant qu'il est survolé.
        # Le clavier a d'abord servi : gv1 porte la marque. Bouton ne prend que le focus de tabulation, si bien que le
        # clic sur gv2 laisse le focus à gv1 (marque comprise) ; gv2 n'a ni focus ni marque de clavier, et le curseur
        # de la vue le suit tant qu'il est survolé. Quand le pointeur s'éloigne, la marque de gv1 reprend seule.
        self.vers_groupe()
        g = self.groupe()
        self.assertEqual((g["focus"], g["visuel"], g["porteur"]), ("gv1", True, "gv1"))
        self.ipc("groupeClic", "gv2")
        g = self.groupe()
        self.assertEqual((g["focus"], g["visuel"], g["courantV"], g["porteur"]), ("gv1", True, "gv1", "gv2"))
        self.assertEqual(g["activations"][1], 1)
        self.ipc("survol", "aucun")
        g = self.groupe()
        self.assertEqual((g["focus"], g["visuel"], g["porteur"]), ("gv1", True, "gv1"))

    def test_groupe_sans_marque_ouverture_souris(self):
        # Sans aucun usage du clavier (popover ouvert à la souris), un clic ne pose aucune marque ni aucun focus.
        self.demarrer()
        self.ipc("groupeClic", "gv2")
        g = self.groupe()
        self.assertEqual((g["focus"], g["visuel"], g["porteur"]), ("aucun", False, "gv2"))
        self.ipc("survol", "aucun")
        g = self.groupe()
        self.assertEqual((g["visuel"], g["porteur"]), (False, "aucun"))

    def rangees(self) -> dict:
        """Lit l'état du groupe de rangées d'essai : élément focalisé, marque, membre courant, porteur, compteurs.

        Entrées : aucune. Sortie : dictionnaire des champs de la commande IPC « rangees » (focus, visuel, courant,
        nombre, porteur, activations des trois rangées, clics d'« Oublier »).
        Erreurs : échec du test si la ligne n'arrive pas. Dépendances : valeur.
        """
        c = self.valeur("rangees").split()
        return {"focus": c[0], "visuel": c[1] == "true", "courant": c[2], "nombre": int(c[3]), "porteur": c[4],
                "activations": list(map(int, c[5:8])), "clics": int(c[8])}

    def vers_rangees(self) -> None:
        """Démarre la coque et rejoint le groupe de rangées, dernier arrêt de la chaîne, par Maj + Tab depuis rien."""
        self.demarrer()
        self.ipc("touche", "majtab")
        self.assertEqual(self.rangees()["focus"], "rr0")

    def test_rangee_membre_du_groupe(self):
        # Hors liste, les rangées forment un groupe : un seul arrêt, ↓ passe à la suivante (rangée écrite comme rangée
        # issue d'un Repeater, dans l'ordre visuel), Entrée émet active() une fois, Espace aussi.
        self.vers_rangees()
        r = self.rangees()
        self.assertEqual((r["visuel"], r["courant"], r["nombre"]), (True, "rr0", 3))
        for touche, attendu in (("bas", "rr1"), ("bas", "rr2"), ("bas", "rr2"), ("haut", "rr1")):
            with self.subTest(touche=touche):
                self.ipc("touche", touche)
                self.assertEqual(self.rangees()["focus"], attendu)
        self.ipc("touche", "entree")
        self.assertEqual(self.rangees()["activations"], [0, 1, 0])
        self.ipc("touche", "espace")
        self.assertEqual(self.rangees()["activations"], [0, 2, 0])
        self.ipc("touche", "entreepave")
        self.assertEqual(self.rangees()["activations"], [0, 3, 0])
        # Un seul arrêt : Tab sort du groupe (vers le début de la chaîne), Maj + Tab y revient sur le membre courant.
        self.ipc("touche", "tab")
        self.assertNotIn(self.rangees()["focus"], ("rr0", "rr1", "rr2", "oublier"))
        self.ipc("touche", "majtab")
        self.assertEqual(self.rangees()["focus"], "rr1")

    def test_rangee_secondaire(self):
        # → sur la rangée qui porte « Oublier » donne le focus au bouton ; Entrée l'active sans activer la rangée ; ←
        # revient à la rangée.
        self.vers_rangees()
        self.ipc("touche", "droite")
        r = self.rangees()
        self.assertEqual((r["focus"], r["visuel"], r["courant"]), ("oublier", True, "rr0"))
        self.ipc("touche", "entree")
        r = self.rangees()
        self.assertEqual((r["clics"], r["activations"][0]), (1, 0))
        self.ipc("touche", "gauche")
        self.assertEqual(self.rangees()["focus"], "rr0")

    def test_groupe_secondaire_fleches(self):
        # Depuis le secondaire, ↑ et ↓ ne sont pas une impasse : le focus revient au membre puis passe au voisin en une
        # seule frappe ; au bout, il revient au membre sans autre mouvement.
        self.vers_rangees()
        self.ipc("touche", "droite")
        self.ipc("touche", "bas")
        r = self.rangees()
        self.assertEqual((r["focus"], r["visuel"], r["courant"]), ("rr1", True, "rr1"))
        self.ipc("touche", "haut")
        self.ipc("touche", "droite")
        self.assertEqual(self.rangees()["focus"], "oublier")
        self.ipc("touche", "haut")
        self.assertEqual(self.rangees()["focus"], "rr0")

    def test_groupe_secondaire_voisin(self):
        # Dans le groupe d'essai V, dont le secondaire est un frère du membre et non son enfant, ↓ et ↑ depuis le
        # secondaire reviennent au membre puis passent au voisin en une seule frappe.
        self.vers_groupe()
        self.ipc("touche", "bas")
        for retour, touche, attendu in (("gv2", "bas", "gv3"), ("gv2", "haut", "gv1")):
            with self.subTest(touche=touche):
                self.ipc("touche", "droite")
                self.assertEqual(self.groupe()["focus"], "gs2")
                self.ipc("touche", touche)
                g = self.groupe()
                self.assertEqual((g["focus"], g["visuel"], g["courantV"]), (attendu, True, attendu))
                self.ipc("touche", "bas" if touche == "haut" else "haut")
                self.assertEqual(self.groupe()["focus"], retour)

    def test_rangee_repeater_retiree(self):
        # Les rangées issues d'un Repeater sont recensées dans l'ordre et leur disparition passe le focus au voisin du
        # dessous, ou à celui du dessus pour la dernière (L2-91) : R2, la dernière, cachée quand R1 reparaît, le
        # passe à R1.
        self.vers_rangees()
        self.ipc("touche", "bas")
        self.ipc("rangeesCacher", "1")
        r = self.rangees()
        self.assertEqual((r["focus"], r["courant"], r["nombre"], r["visuel"]), ("rr2", "rr2", 2, True))
        self.ipc("rangeesCacher", "2")
        r = self.rangees()
        self.assertEqual((r["focus"], r["courant"], r["nombre"]), ("rr1", "rr1", 2))
        self.ipc("rangeesCacher", "-1")
        self.assertEqual(self.rangees()["nombre"], 3)

    def test_rangee_clic_sans_marque(self):
        # Un clic sur une rangée hors liste l'active sans montrer de marque de clavier, même si le clavier a servi :
        # rr0, atteinte au clavier, garde le focus et sa marque ; rr2 cliquée n'a ni focus ni marque de clavier, et
        # ne porte le curseur de la vue que tant qu'elle est survolée.
        self.vers_rangees()
        self.ipc("rangeesClic", "rr2")
        r = self.rangees()
        self.assertEqual(r["activations"], [0, 0, 1])
        self.assertEqual((r["focus"], r["visuel"], r["courant"], r["porteur"]), ("rr0", True, "rr0", "rr2"))
        self.ipc("survol", "aucun")
        r = self.rangees()
        self.assertEqual((r["focus"], r["visuel"], r["porteur"]), ("rr0", True, "rr0"))

    def test_rangee_dans_liste_inchangee(self):
        # Dans une Liste, la rangée reste sans focus propre : Entrée active la rangée courante par la liste, une
        # seule fois, et la liste reste l'unique arrêt (les tests de sélection et de navigation le couvrent aussi).
        self.demarrer()
        self.ipc("focaliser", "menu")
        self.ipc("touche", "bas")
        self.ipc("touche", "entree")
        self.assertEqual(self.valeur("plaqueListe").split()[-1], "1")


if __name__ == "__main__":
    unittest.main()


@unittest.skipUnless(QS, "Quickshell requis")
class DialogueModalTest(EssaiCoque, unittest.TestCase):
    """Lance la coque d'essai du dialogue modal, fenêtre ouverte sur la plateforme offscreen (L2-102).

    La fenêtre d'essai, plus petite que l'écran virtuel, porte un Bouton « avant » focalisé et un DialogueModal ; les
    touches, synthétisées dans la coque, n'atteignent pas le bureau.
    """

    essai = ROOT / "coque" / "Composants" / "essai" / "dialogue"
    teintes = (55,)
    environnement = {"QT_QPA_PLATFORM": "offscreen"}

    valeur = CoqueComposantsTest.valeur
    demarrer = CoqueClavierTest.demarrer

    def ouvrir(self) -> None:
        """Ouvre le dialogue et attend la fin de son apparition.

        Entrées : aucune. Sortie : aucune. Erreurs : échec du test si l'opacité n'atteint pas 1 dans le délai.
        Dépendances : ipc, valeur.
        """
        self.ipc("ouvrir")
        fin = time.monotonic() + DELAI
        while json.loads(self.valeur("etat"))["opacite"] < 1 and time.monotonic() < fin:
            time.sleep(0.05)

    def test_voile_sur_la_fenetre_seulement(self):
        # Bible : un dialogue modal ne voile que sa fenêtre parente, pas l'écran.
        self.demarrer()
        self.ouvrir()
        e = json.loads(self.valeur("etat"))
        self.assertEqual(e["voile"], e["fenetre"])
        self.assertNotEqual(e["voile"], e["ecran"])

    def test_echap_neutre(self):
        self.demarrer()
        self.ouvrir()
        self.ipc("touche", "echap")
        time.sleep(0.2)
        e = json.loads(self.valeur("etat"))
        self.assertEqual((e["neutres"], e["principaux"], e["ouvert"]), (1, 0, False))

    def test_entree_principal(self):
        self.demarrer()
        self.ouvrir()
        self.ipc("touche", "entree")
        time.sleep(0.2)
        e = json.loads(self.valeur("etat"))
        self.assertEqual((e["neutres"], e["principaux"], e["ouvert"]), (0, 1, False))

    def test_focus_rendu(self):
        # À l'ouverture, le focus va au bouton principal ; à la fermeture, il revient au bouton « avant ».
        self.demarrer()
        self.assertEqual(json.loads(self.valeur("etat"))["focus"], "avant")
        self.ouvrir()
        self.assertEqual(json.loads(self.valeur("etat"))["focus"], "principal")
        self.ipc("touche", "echap")
        time.sleep(0.2)
        self.assertEqual(json.loads(self.valeur("etat"))["focus"], "avant")

    def test_anime(self):
        # Apparition au ressort overlay : une opacité intermédiaire est relevée pendant l'ouverture.
        self.demarrer()
        self.ipc("ouvrir")
        vues = []
        fin = time.monotonic() + DELAI
        while (not vues or vues[-1] < 1) and time.monotonic() < fin:
            vues.append(json.loads(self.valeur("etat"))["opacite"])
        self.assertTrue(any(0 < v < 1 for v in vues), vues)
        self.assertEqual(vues[-1], 1)
