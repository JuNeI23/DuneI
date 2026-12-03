"""Bibliothèque luminosite.js — courbe perceptive, grille de pas et états du clavier (L2-29), éprouvés dans un vrai
Quickshell sans fenêtre. Ignoré sans session Wayland ou sans Quickshell, comme les autres tests de coque.
"""
import json
import os
import subprocess
import time
import unittest

from tests.test_coque_theme import DELAI, QS, ROOT, EssaiCoque

ESSAI = ROOT / "coque" / "Luminosite" / "essai"


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class LuminositeJsTest(EssaiCoque, unittest.TestCase):
    """Appelle chaque fonction de luminosite.js par l'IPC de la coque d'essai de la luminosité."""

    essai = ESSAI
    teintes = (55,)

    def setUp(self):
        super().setUp()
        self.lancer(self.dir)
        self.attendre("luminosite : prêt")

    def appeler(self, fonction: str, *args):
        """Appelle une fonction de luminosite.js et rend sa valeur décodée du JSON.

        Entrées : fonction — nom exporté par luminosite.js ; args — ses arguments, transmis en JSON dans
        {"args": [...]}. Sortie : la valeur décodée, ou la chaîne « erreur : <message> » si la fonction lève.
        Erreurs : CalledProcessError si l'appel IPC échoue. Dépendances : qs, lancer. La cible IPC est « essai »,
        car la cible « luminosite » appartient au singleton de production.
        """
        sortie = subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "essai", "appeler", fonction,
                                 json.dumps({"args": list(args)})], check=True, capture_output=True, text=True,
                                timeout=DELAI).stdout.strip()
        return sortie if sortie.startswith("erreur") else json.loads(sortie)

    def test_courbe(self):
        for p, brut in ((0, 2), (5, 92), (50, 14264), (55, 17592), (100, 65535)):
            self.assertEqual(self.appeler("versBrut", p, 65535, 2), brut)
        self.assertEqual(round(self.appeler("versPercu", 7146, 65535, 2), 2), 36.52)
        self.assertEqual(self.appeler("versPercu", 1, 65535, 2), 0)
        self.assertEqual(self.appeler("versPercu", 70000, 65535, 2), 100)

    def test_pas(self):
        pas = lambda p, s: self.appeler("pasSuivant", p, s)
        self.assertEqual(pas(36.52, 1), {"p": 40, "butee": ""})
        self.assertEqual(pas(36.52, -1), {"p": 35, "butee": ""})
        self.assertEqual(pas(40, 1), {"p": 45, "butee": ""})
        self.assertEqual(pas(100, 1), {"p": 100, "butee": "haut"})
        self.assertEqual(pas(0, -1), {"p": 0, "butee": "bas"})
        self.assertEqual(pas(97, 1), {"p": 100, "butee": ""})
        self.assertEqual(pas(2, -1), {"p": 0, "butee": ""})
        pas10 = lambda p, s: self.appeler("pasSuivant", p, s, 10)
        self.assertEqual(pas10(40, 1), {"p": 50, "butee": ""})
        self.assertEqual(pas10(95, 1), {"p": 100, "butee": ""})
        self.assertEqual(pas10(5, -1), {"p": 0, "butee": ""})
        self.assertEqual(pas10(36.52, 1), {"p": 40, "butee": ""})
        self.assertEqual(self.appeler("taillePas", 40), 10)
        self.assertEqual(self.appeler("taillePas", 300), 5)

    def test_etats_clavier(self):
        for maxi, etats in ((0, []), (1, [0, 1]), (2, [0, 1, 2]), (3, [0, 1, 2, 3]), (255, [0, 128, 255])):
            self.assertEqual(self.appeler("etatsClavier", maxi), etats)


# Faux busctl de l'essai : reçoit la classe, le nom et la valeur que la coque ajoute au préfixe de l'écrivain ; pose un
# verrou (un mkdir atomique) et note tout chevauchement, attend 20 ms comme un appel lent, écrit la valeur dans le
# fichier du périphérique et la journalise.
FAUX_BUSCTL = """#!/bin/sh
d=$(dirname "$0")
mkdir "$d/verrou" 2>/dev/null || echo chevauchement >> "$d/busctl.log"
sleep 0.02
[ "$1" = backlight ] && f="$d/backlight/$2/brightness" || f="$d/leds/$2/brightness"
echo "$3" > "$f"
echo "$1 $2 $3" >> "$d/busctl.log"
rmdir "$d/verrou" 2>/dev/null
"""

# Variante du faux busctl qui refuse son premier appel (code 1, message d'erreur), comme un refus de logind, puis se
# comporte comme FAUX_BUSCTL.
BUSCTL_REFUS = FAUX_BUSCTL.replace("d=$(dirname \"$0\")\n", 'd=$(dirname "$0")\n'
    '[ -e "$d/refuse" ] || { touch "$d/refuse"; echo "Access denied" >&2; exit 1; }\n')


def vers_brut(p: float, maxi: int = 65535, plancher: int = 2) -> int:
    """Courbe perceptive des contraintes, recopiée pour calculer les valeurs attendues sans passer par la coque.

    Entrées : p, pourcentage perçu ; maxi, valeur brute maximale ; plancher, valeur brute minimale.
    Sortie : la valeur brute entière. Erreurs : aucune. Dépendances : aucune.
    """
    return round(plancher + (maxi - plancher) * (p / 100) ** 2.2)


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class EtatLuminositeTest(EssaiCoque, unittest.TestCase):
    """Éprouve le singleton EtatLuminosite sur un faux sysfs (écran ecran0, clavier clavier::kbd_backlight) et un faux
    busctl, tous deux dans le dossier temporaire de la coque d'essai."""

    essai = ESSAI
    teintes = (55,)
    groupe = True

    def preparer(self, brut: int | None = 14264, clavier: bool = True, faux: str = FAUX_BUSCTL) -> None:
        """Pose le faux sysfs et le faux busctl, puis lance la coque d'essai et attend le repérage des périphériques.

        Entrées : brut — valeur initiale de l'écran, None pour une machine sans rétroéclairage ; clavier — faux si la
        machine n'a pas de clavier rétroéclairé ; faux — texte du faux busctl. Sortie : aucune.
        Erreurs : échec du test si la coque ne repère rien. Dépendances : installer, lancer, attendre.
        """
        self.installer(55)
        if brut is not None:
            (self.dir / "backlight" / "ecran0").mkdir(parents=True)
            self.ecrire("backlight/ecran0/max_brightness", 65535)
            self.ecrire("backlight/ecran0/brightness", brut)
        if clavier:
            (self.dir / "leds" / "clavier::kbd_backlight").mkdir(parents=True)
            self.ecrire("leds/clavier::kbd_backlight/max_brightness", 2)
            self.ecrire("leds/clavier::kbd_backlight/brightness", 0)
        busctl = self.dir / "busctl"
        busctl.write_text(faux, encoding="utf-8")
        busctl.chmod(0o755)
        self.lancer(self.dir)
        self.attendre("luminosite : repéré")

    def ecrire(self, chemin: str, valeur: int) -> None:
        """Écrit une valeur dans un fichier du faux sysfs. Entrées : chemin relatif au dossier, valeur.
        Sortie : aucune. Erreurs : OSError. Dépendances : aucune."""
        (self.dir / chemin).write_text(f"{valeur}\n", encoding="utf-8")

    def lire(self, chemin: str) -> int:
        """Lit une valeur entière du faux sysfs. Entrée : chemin relatif. Sortie : l'entier. Erreurs : OSError,
        ValueError. Dépendances : aucune."""
        return int((self.dir / chemin).read_text(encoding="utf-8"))

    def ecritures(self) -> list[str]:
        """Lignes du journal du faux busctl (vide s'il n'a jamais tourné). Entrées : aucune. Sortie : la liste.
        Erreurs : aucune. Dépendances : FAUX_BUSCTL."""
        log = self.dir / "busctl.log"
        return log.read_text(encoding="utf-8").splitlines() if log.exists() else []

    def annonces(self) -> list[dict]:
        """Annonces journalisées par la coque d'essai, décodées. Entrées : aucune. Sortie : la liste.
        Erreurs : JSONDecodeError si une ligne est mal formée. Dépendances : journal, shell.qml de l'essai."""
        return [json.loads(l.split("luminosite : annonce ", 1)[1]) for l in self.journal().splitlines()
                if "luminosite : annonce " in l]

    def appel(self, fonction: str, *args) -> str:
        """Appelle une fonction IPC de la coque d'essai et rend sa sortie. Entrées : fonction, args convertis en texte.
        Sortie : la sortie standard, sans blancs. Erreurs : CalledProcessError. Dépendances : qs, lancer."""
        return subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "essai", fonction, *map(str, args)],
                              check=True, capture_output=True, text=True, timeout=DELAI).stdout.strip()

    def etat(self) -> dict:
        """État du singleton, décodé du JSON que rend la fonction IPC etat. Entrées : aucune. Sortie : dictionnaire.
        Erreurs : CalledProcessError, JSONDecodeError. Dépendances : appel."""
        return json.loads(self.appel("etat"))

    def test_monter_ecrit_la_cible(self):
        self.preparer()
        self.appel("monter")
        time.sleep(0.6)
        self.assertEqual(self.lire("backlight/ecran0/brightness"), 17592)
        self.assertTrue(self.ecritures())
        self.assertEqual([(a["genre"], a["butee"]) for a in self.annonces()], [("luminosite", "")])

    def test_appuis_espaces_cumulent(self):
        self.preparer()
        for _ in range(3):
            self.appel("monter")
            time.sleep(0.15)
        time.sleep(0.8)
        self.assertEqual(self.lire("backlight/ecran0/brightness"), vers_brut(65))
        valeurs = [int(l.split()[2]) for l in self.ecritures() if l.startswith("backlight")]
        self.assertEqual(valeurs, sorted(valeurs))

    def test_touche_tenue_accelere(self):
        # Une touche tenue : les appels partent toutes les 40 ms sans attendre la fin du précédent, comme la répétition
        # de Hyprland. Le premier appui avance de 5, les suivants de 10 ; un appel arrivé en retard compte pour 5.
        self.preparer()
        appels = []
        for _ in range(5):
            appels.append(subprocess.Popen([QS, "ipc", "--pid", str(self.proc.pid), "call", "essai", "monter"],
                                           stdout=subprocess.DEVNULL))
            time.sleep(0.04)
        for a in appels:
            a.wait(timeout=DELAI)
        time.sleep(0.8)
        cible = self.etat()["cible"]
        self.assertGreater(cible, 75)
        self.assertEqual(cible % 5, 0)
        self.assertEqual(self.lire("backlight/ecran0/brightness"), vers_brut(cible))
        valeurs = [int(l.split()[2]) for l in self.ecritures() if l.startswith("backlight")]
        self.assertTrue(valeurs)
        self.assertEqual(valeurs, sorted(valeurs))
        self.assertNotIn("chevauchement", self.ecritures())

    def test_butee_haut(self):
        self.preparer(65535)
        self.appel("monter")
        time.sleep(0.4)
        self.assertEqual([a["butee"] for a in self.annonces()], ["haut"])
        self.assertEqual(self.ecritures(), [])

    def test_relit_avant_appui(self):
        self.preparer()
        self.ecrire("backlight/ecran0/brightness", 7146)
        time.sleep(0.3)
        self.assertEqual(self.annonces(), [])
        self.appel("monter")
        self.assertEqual(self.etat()["cible"], 40)
        time.sleep(0.6)
        self.assertEqual(self.lire("backlight/ecran0/brightness"), vers_brut(40))

    def test_reperage_ne_coupe_pas_le_fondu(self):
        # Revue finale de L2-29 : ouvrir la page Écran relance le repérage ; pendant un fondu, la valeur relue (encore
        # en chemin) ne doit pas remplacer la cible ni poser le ressort.
        self.preparer()
        self.appel("regler", 100)
        time.sleep(0.05)
        self.appel("reperer")
        fin = time.monotonic() + DELAI
        while self.journal().count("luminosite : repéré") < 2 and time.monotonic() < fin:
            time.sleep(0.02)
        self.assertEqual(self.journal().count("luminosite : repéré"), 2)
        self.assertEqual(self.etat()["cible"], 100)
        time.sleep(0.8)
        self.assertEqual(self.lire("backlight/ecran0/brightness"), 65535)

    def test_regler_sans_annonce(self):
        self.preparer()
        self.appel("regler", 30)
        time.sleep(0.6)
        self.assertEqual(self.lire("backlight/ecran0/brightness"), vers_brut(30))
        self.assertEqual(self.annonces(), [])

    def test_clavier(self):
        self.preparer()
        self.assertEqual(self.etat()["etatsClavier"], [0, 1, 2])
        self.appel("reglerClavier", 1)
        time.sleep(0.3)
        self.assertEqual(self.lire("leds/clavier::kbd_backlight/brightness"), 1)
        self.assertEqual(self.etat()["clavier"], 1)

    def test_sans_peripherique(self):
        self.preparer(None, clavier=False)
        etat = self.etat()
        self.assertEqual((etat["present"], etat["clavierPresent"]), (False, False))
        self.appel("monter")
        time.sleep(0.3)
        self.assertEqual((self.annonces(), self.ecritures()), ([], []))
        self.assertNotIn(" ERROR ", self.journal())
        self.assertNotIn(" WARN ", self.journal())

    def test_echec_ecriture_journalise(self):
        self.preparer(faux=BUSCTL_REFUS)
        self.appel("regler", 30)
        time.sleep(0.6)
        self.assertIn("luminosite : écriture refusée, code 1 : Access denied", self.journal())
        self.assertEqual(self.lire("backlight/ecran0/brightness"), vers_brut(30))

    def test_ecrivain_absent(self):
        self.preparer()
        self.appel("changerEcrivain", "/nonexistent")
        self.appel("regler", 30)
        time.sleep(0.3)
        self.appel("regler", 40)
        time.sleep(0.4)
        self.assertEqual(self.journal().count("luminosite : écriture impossible"), 1, self.journal())
        self.assertEqual(self.etat()["cible"], 40)
        self.appel("changerEcrivain", str(self.dir / "busctl"))
        self.appel("regler", 50)
        time.sleep(0.6)
        self.assertEqual(self.lire("backlight/ecran0/brightness"), vers_brut(50))
