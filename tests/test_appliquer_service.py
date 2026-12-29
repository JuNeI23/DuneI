"""Service dunei-theme-appliquer : regroupement, tour complet et rebouclage (L2-26, tâche 6).

Le service tourne en sous-processus, dans son propre groupe (tué en fin de test), avec un PATH réduit à de faux
hyprctl, gsettings et gdbus qui consignent leurs appels dans $FAKE_LOG, et HOME dans un dossier temporaire.
DUNEI_THEME_SANS_KITTY=1 vide la liste des kitty : aucun vrai terminal n'est signalé.
"""

import fcntl
import hashlib
import json
import os
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

from dunei_theme.emitters.code import DOSSIER

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "config" / "bin" / "dunei-theme-appliquer"
# hyprctl attend $FAKE_HYPR_SLEEP secondes après avoir consigné son appel ; gsettings répond $FAKE_GET à « get ».
FAKES = {
    "hyprctl": 'echo "hyprctl $*" >> "$FAKE_LOG"\nsleep "${FAKE_HYPR_SLEEP:-0}"\n',
    "gsettings": 'echo "gsettings $*" >> "$FAKE_LOG"\n[ "$1" = get ] && echo "${FAKE_GET:-false}"\nexit 0\n',
    "gdbus": 'echo "gdbus $*" >> "$FAKE_LOG"\n',
}
CIBLES = ("dunei/coque-tokens.json", "hypr/generated/hyprland-tokens.lua", "kitty/dunei-couleurs.conf",
          "gtk-4.0/dunei.css", "kdeglobals")


class ServiceTest(unittest.TestCase):
    """Le service lancé comme par l'unité systemd, sur un HOME jetable."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        t = Path(self.tmp.name)
        for d in ("bin", "sys", "lib", "home"):
            (t / d).mkdir()
        for name, body in FAKES.items():
            (t / "bin" / name).write_text("#!/bin/sh\n" + body)
            (t / "bin" / name).chmod(0o755)
        for name, cible in (("python3", sys.executable), ("sleep", "/usr/bin/sleep")):
            (t / "sys" / name).symlink_to(cible)
        (t / "lib" / "dunei_theme").symlink_to(ROOT / "dunei_theme")
        (t / "lib" / "tokens.toml").symlink_to(ROOT / "tokens.toml")
        self.home = t / "home"
        self.conf = self.home / ".config"
        self.etat = self.home / ".local/state/dunei"
        self.log = t / "log"
        self.env = {"PATH": f"{t / 'bin'}:{t / 'sys'}", "HOME": str(self.home), "FAKE_LOG": str(self.log),
                    "DUNEI_THEME_LIB": str(t / "lib"), "DUNEI_THEME_SANS_KITTY": "1"}
        self.procs: list[subprocess.Popen] = []
        self.ecrire("bureau.json", {"origine": "theme", "fond": "#000000"})

    def tearDown(self):
        for p in self.procs:
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            p.wait()
        self.tmp.cleanup()

    def ecrire(self, nom: str, contenu) -> None:
        """Écrit un fichier de réglages par temporaire et renommage, comme dunei-theme et dunei-fond."""
        p = self.conf / "dunei" / nom
        p.parent.mkdir(parents=True, exist_ok=True)
        (p.parent / f".{nom}.tmp").write_text(contenu if isinstance(contenu, str) else json.dumps(contenu))
        os.replace(p.parent / f".{nom}.tmp", p)

    def lancer(self, *args: str) -> subprocess.Popen:
        """Démarre le service (avec ses arguments) dans son propre groupe de processus."""
        p = subprocess.Popen([str(SCRIPT), *args], env=self.env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                             text=True, start_new_session=True)
        self.procs.append(p)
        return p

    def finir(self, p: subprocess.Popen) -> tuple[int, str]:
        """Attend la fin du service ; rend (code, sortie d'erreur)."""
        _, err = p.communicate(timeout=60)
        return p.returncode, err

    def servir(self, *args: str) -> tuple[int, str]:
        """Lance le service (avec ses arguments) et attend sa fin."""
        return self.finir(self.lancer(*args))

    def appels(self) -> list[str]:
        """Appels consignés par les faux outils, dans l'ordre."""
        return self.log.read_text().splitlines() if self.log.exists() else []

    def applique(self) -> dict:
        """Contenu de applique.json."""
        return json.loads((self.etat / "applique.json").read_text())

    def test_premier_tour_ecrit_tout(self):
        code, err = self.servir()
        self.assertEqual(code, 0, err)
        for c in CIBLES:
            self.assertTrue((self.conf / c).exists(), c)
        self.assertTrue((self.home / ".local/share/themes/DuneI-B/gtk-3.0/gtk.css").exists())
        self.assertTrue((self.home / ".local/share/themes/DuneI-B/index.theme").exists())
        appels = self.appels()
        self.assertEqual(appels[0], "hyprctl reload config-only")
        self.assertIn("gsettings set org.gnome.desktop.interface gtk-theme DuneI-B", appels)
        self.assertIn("gsettings set org.gnome.desktop.interface color-scheme prefer-dark", appels)
        self.assertTrue(any(a.startswith("gdbus emit") for a in appels))
        a = self.applique()
        self.assertEqual((a["fond"], a["emplacement_gtk3"]), ("theme", "B"))
        self.assertEqual(set(a), {"empreinte", "empreinte_theme", "fond", "theme", "emplacement_gtk3", "extraite"})
        self.assertIsNone(a["extraite"])
        self.assertFalse((self.conf / "dunei/theme.json").exists())  # point de relecture 4

    def test_second_tour_identique_rien(self):
        self.servir()
        self.log.unlink()
        dates = {c: (self.conf / c).stat().st_mtime_ns for c in CIBLES}
        code, err = self.servir()
        self.assertEqual(code, 0, err)
        self.assertEqual(self.appels(), [])
        self.assertEqual(dates, {c: (self.conf / c).stat().st_mtime_ns for c in CIBLES})

    def test_rafale_un_seul_reload_hyprland(self):
        self.ecrire("theme.json", {"famille": "dominante", "moment": "nuit"})
        self.servir()
        self.log.unlink()
        # Le test tient le verrou pendant le démarrage du service, qui l'attend : relâché juste après la première
        # écriture, il laisse le service partir au début de la rafale, comme sous l'unité .path.
        with open(self.etat / "theme.verrou") as v:
            fcntl.flock(v, fcntl.LOCK_EX)
            p = self.lancer()
            time.sleep(2)
            self.ecrire("theme.json", {"famille": "dominante", "moment": "nuit", "teinte": 60})
        for teinte in (65, 70):  # trois écritures en 60 ms, trois sorties Hyprland différentes
            time.sleep(0.03)
            self.ecrire("theme.json", {"famille": "dominante", "moment": "nuit", "teinte": teinte})
        code, err = self.finir(p)
        self.assertEqual(code, 0, err)
        self.assertEqual(self.appels().count("hyprctl reload config-only"), 1, self.appels())
        self.assertEqual(self.applique()["theme"]["teinte"], 70)

    def test_changement_pendant_traitement_repris(self):
        self.env["FAKE_HYPR_SLEEP"] = "1"
        self.ecrire("theme.json", {"famille": "dominante", "moment": "nuit"})
        p = self.lancer()
        fin = time.monotonic() + 30
        while "hyprctl reload config-only" not in self.appels() and time.monotonic() < fin:
            time.sleep(0.01)
        self.ecrire("theme.json", {"famille": "dominante", "moment": "jour"})  # pendant le rechargement
        code, err = self.finir(p)
        self.assertEqual(code, 0, err)
        schemas = [a for a in self.appels() if "color-scheme prefer" in a]
        self.assertEqual(schemas[-1], "gsettings set org.gnome.desktop.interface color-scheme prefer-light")
        self.assertEqual(self.appels().count("hyprctl reload config-only"), 2)
        self.assertEqual(self.applique()["theme"]["moment"], "jour")

    def extension_code(self) -> Path:
        """Pose un faux dossier de thèmes de Code - OSS. Entrée : aucune. Sortie : ce dossier. Dépendances : DOSSIER."""
        themes = self.home / ".vscode-oss/extensions" / DOSSIER / "themes"
        themes.mkdir(parents=True)
        return themes

    def test_code_redate_apres_bascule(self):
        """Après une bascule, les thèmes de Code sont redatés plus tard qu'applique.json ; sans bascule, jamais."""
        themes = self.extension_code()
        self.ecrire("theme.json", {"famille": "dominante", "moment": "nuit"})
        self.assertEqual(self.servir()[0], 0)
        dates = [f.stat().st_mtime for f in themes.iterdir()]
        self.assertEqual(len(dates), 2)
        self.assertGreater(min(dates), (self.etat / "applique.json").stat().st_mtime + 0.5)
        self.env["FAKE_GET"] = "prefer-dark"
        self.ecrire("theme.json", {"famille": "dominante", "moment": "nuit", "teinte": 60})
        self.assertEqual(self.servir()[0], 0)
        self.assertLess(max(f.stat().st_mtime for f in themes.iterdir()), (self.etat / "applique.json").stat().st_mtime)

    def test_code_changement_pendant_redatation_repris(self):
        """Une bascule faite pendant l'attente de Code est appliquée par le même service : l'unité .path ne la verrait pas."""
        self.extension_code()
        self.ecrire("theme.json", {"famille": "dominante", "moment": "jour"})
        p = self.lancer()
        fin = time.monotonic() + 30
        while not (self.etat / "applique.json").exists() and time.monotonic() < fin:
            time.sleep(0.01)
        time.sleep(0.15)
        self.assertIsNone(p.poll())
        self.ecrire("theme.json", {"famille": "dominante", "moment": "nuit"})
        code, err = self.finir(p)
        self.assertEqual(code, 0, err)
        self.assertEqual(self.applique()["theme"]["moment"], "nuit")

    def test_fond_inconnu_ecrit_proposition(self):
        from PIL import Image
        image = self.home / "fond.png"
        Image.new("RGB", (64, 64), (40, 90, 200)).save(image)
        self.ecrire("bureau.json", {"origine": "fond", "fond": "#285ac8", "image": str(image)})
        code, err = self.servir()
        self.assertEqual(code, 0, err)
        cle = hashlib.sha256(image.read_bytes()).hexdigest()
        prop = json.loads((self.etat / "proposition.json").read_text())
        self.assertEqual((prop["image"], prop["empreinte"], prop["achromatique"]), (str(image), cle, False))
        self.assertNotIn(prop["teinte"], (55, 255))
        # La pastille de la coque : l'accent du thème actif (le défaut ici) à la teinte proposée, calculé par le
        # service et jamais dans la coque (tâche 9).
        sys.path.insert(0, str(ROOT))
        from dunei_theme import model
        from dunei_theme.color import to_hex
        data = model.load(ROOT / "tokens.toml")
        attendu = to_hex(model.resolve(model.theme_data(data, *model.defaut(data)), prop["teinte"])["accent"])
        self.assertEqual(prop["accent"], attendu)
        self.assertRegex(prop["accent"], r"^#[0-9a-f]{6}$")
        self.assertEqual((self.applique()["fond"], self.applique()["extraite"]), (cle, prop["teinte"]))
        self.assertFalse((self.conf / "dunei/theme.json").exists())
        self.assertTrue((self.conf / CIBLES[0]).exists())

    def fond_image(self) -> tuple[Path, str]:
        """Pose une image bleue comme fond ; rend (chemin, clé du fond)."""
        from PIL import Image
        image = self.home / "fond.png"
        Image.new("RGB", (64, 64), (40, 90, 200)).save(image)
        self.ecrire("bureau.json", {"origine": "fond", "fond": "#285ac8", "image": str(image)})
        return image, hashlib.sha256(image.read_bytes()).hexdigest()

    def test_reproposer_refait_la_proposition_sans_changer_la_teinte(self):
        """Fond refusé (teinte rangée, proposition effacée) : --reproposer oublie l'entrée et réécrit la proposition."""
        _, cle = self.fond_image()
        self.ecrire("theme.json", {"famille": "thematisee", "moment": "nuit", "teinte": 200})
        self.assertEqual(self.servir()[0], 0)
        (self.etat / "proposition.json").unlink()
        (self.etat / "teintes.json").write_text(json.dumps({cle: {"teinte": 200, "chemin": None},
                                                            "autre": {"teinte": 10, "chemin": None}}))
        theme = (self.conf / "dunei/theme.json").read_text()
        code, err = self.servir("--reproposer")
        self.assertEqual(code, 0, err)
        prop = json.loads((self.etat / "proposition.json").read_text())
        self.assertEqual(prop["empreinte"], cle)
        self.assertEqual((self.conf / "dunei/theme.json").read_text(), theme)
        self.assertEqual(self.applique()["fond"], cle)
        self.assertEqual(list(json.loads((self.etat / "teintes.json").read_text())), ["autre"])

    def test_reproposer_sans_fond_sort_en_1(self):
        """Fond « theme » : message français, sortie 1, aucun fichier d'état modifié."""
        self.assertEqual(self.servir()[0], 0)
        avant = {f.name: f.read_text() for f in self.etat.iterdir()}
        code, err = self.servir("--reproposer")
        self.assertEqual(code, 1)
        self.assertIn("rien à proposer", err)
        self.assertEqual({f.name: f.read_text() for f in self.etat.iterdir()}, avant)

    def test_proposition_en_attente_suit_le_theme(self):
        """Une proposition en attente reprend l'accent du thème actif quand le moment bascule ; teinte et empreinte
        restent. Les accents des trois thèmes actuels sont identiques à une même teinte : l'accent de l'ancien thème
        est donc simulé en le réécrivant dans proposition.json avant la bascule."""
        _, cle = self.fond_image()
        self.ecrire("theme.json", {"famille": "thematisee", "moment": "nuit", "teinte": 200})
        self.assertEqual(self.servir()[0], 0)
        chemin = self.etat / "proposition.json"
        avant = json.loads(chemin.read_text())
        chemin.write_text(json.dumps({**avant, "accent": "#123456"}))
        self.ecrire("theme.json", {"famille": "dominante", "moment": "jour", "teinte": 200})
        code, err = self.servir()
        self.assertEqual(code, 0, err)
        apres = json.loads((self.etat / "proposition.json").read_text())
        self.assertEqual(apres, avant)
        self.assertEqual((apres["teinte"], apres["empreinte"]), (avant["teinte"], cle))

    def test_main_sans_argument_ne_sort_pas_en_2(self):
        """main(env), sans args, ne confond pas le défaut () avec un argument inconnu.

        L'appel a lieu dans ce processus : son PATH est remplacé par les faux outils, sans quoi le vrai gsettings recevrait
        les thèmes de l'essai (constaté à L3-29).
        """
        sys.path.insert(0, str(ROOT))
        from dunei_theme.appliquer.__main__ import main
        with mock.patch.dict(os.environ, {"PATH": self.env["PATH"], "FAKE_LOG": self.env["FAKE_LOG"]}):
            self.assertNotEqual(main(self.env), 2)
        self.assertTrue(any(a.startswith("gsettings set") for a in self.appels()))

    def test_argument_inconnu_sort_en_2(self):
        code, err = self.servir("--zut")
        self.assertEqual(code, 2)
        self.assertIn("argument inconnu", err)

    def test_theme_json_invalide_defaut(self):
        for contenu in ("{pas du json", "", "[1, 2]", '{"famille": "inconnue", "moment": "nuit"}'):
            with self.subTest(contenu=contenu):
                self.ecrire("theme.json", contenu)
                code, err = self.servir()
                self.assertEqual(code, 0, err)
                self.assertEqual((self.conf / "dunei/theme.json").read_text(), contenu)
                self.assertTrue((self.conf / CIBLES[1]).exists())
                self.assertEqual(self.applique()["emplacement_gtk3"], "B")
        self.assertIn("color-scheme prefer-dark", " ".join(self.appels()))
        self.assertNotIn("prefer-light", " ".join(self.appels()))
        self.assertIn("inconnue", err)

    def attendu(self, famille: str, moment: str, teinte: int) -> dict:
        """Textes attendus de chaque sortie, par cible, calculés directement par sorties.calculer."""
        from dunei_theme import model
        from dunei_theme.appliquer.etat import Chemins
        from dunei_theme.appliquer.sorties import calculer
        from dunei_theme.reglage import Reglage
        ch = Chemins.depuis_env({"HOME": str(self.home)})
        return {s.cible: s.texte for s in calculer(model.load(ROOT / "tokens.toml"), famille, moment, Reglage(teinte), ch, "A")
                if s.chemin.name != "index.theme"}

    def test_couple_retire_replie_comme_dunei_theme(self):
        self.ecrire("theme.json", {"famille": "thematisee", "moment": "jour"})  # retiré (D102)
        code, err = self.servir()
        self.assertEqual(code, 0, err)
        self.assertEqual((self.conf / CIBLES[1]).read_text(), self.attendu("dominante", "jour", 55)["hyprland"])
        self.assertIn("gsettings set org.gnome.desktop.interface color-scheme prefer-light", self.appels())
        self.assertEqual(json.loads((self.conf / "dunei/theme.json").read_text())["famille"], "thematisee")

    def test_teinte_connue_du_fond_ecrite_puis_appliquee(self):
        from PIL import Image
        image = self.home / "fond.png"
        Image.new("RGB", (64, 64), (40, 90, 200)).save(image)
        cle = hashlib.sha256(image.read_bytes()).hexdigest()
        self.etat.mkdir(parents=True)
        (self.etat / "teintes.json").write_text(json.dumps({cle: {"teinte": 120, "chemin": str(image)}}))
        self.ecrire("bureau.json", {"origine": "fond", "fond": "#285ac8", "image": str(image)})
        code, err = self.servir()
        self.assertEqual(code, 0, err)
        self.assertEqual(json.loads((self.conf / "dunei/theme.json").read_text()),
                         {"famille": "thematisee", "moment": "nuit", "teinte": 120})
        self.assertEqual(self.appels().count("hyprctl reload config-only"), 1, self.appels())
        self.assertEqual((self.conf / CIBLES[0]).read_text(), self.attendu("thematisee", "nuit", 120)["coque"])
        self.assertFalse((self.etat / "proposition.json").exists())
        self.assertEqual(self.applique()["fond"], cle)

    def test_gtk3_alterne(self):
        self.ecrire("theme.json", {"famille": "dominante", "moment": "nuit"})
        self.servir()
        self.assertEqual(self.applique()["emplacement_gtk3"], "B")
        self.ecrire("theme.json", {"famille": "dominante", "moment": "jour"})
        self.servir()
        self.assertEqual(self.applique()["emplacement_gtk3"], "A")
        self.assertEqual(self.appels().count("gsettings set org.gnome.desktop.interface gtk-theme DuneI-A"), 1)
        self.ecrire("theme.json", {"famille": "dominante", "moment": "jour"})  # même contenu : CSS identique
        self.servir()
        self.assertEqual(self.applique()["emplacement_gtk3"], "A")
        self.ecrire("theme.json", {"famille": "dominante", "moment": "nuit"})  # B garde l'ancien CSS, identique
        self.servir()
        self.assertEqual(self.applique()["emplacement_gtk3"], "B")
        self.assertEqual(self.appels().count("gsettings set org.gnome.desktop.interface gtk-theme DuneI-B"), 2)

    def test_teinte_inconnue_main_rien_ecrit(self):
        self.ecrire("theme.json", {"famille": "dominante", "moment": "nuit", "teinte": 37})
        code, err = self.servir()
        self.assertEqual(code, 0, err)
        self.assertIn("37", err)
        self.assertEqual(self.appels(), [])
        self.assertFalse((self.conf / CIBLES[0]).exists())
        self.assertFalse((self.etat / "applique.json").exists())
        self.assertFalse((self.etat / "teintes.json").exists())
        self.assertEqual(json.loads((self.conf / "dunei/theme.json").read_text())["teinte"], 37)

    def test_reglages_invalides_rien_applique(self):
        """Une intensité ou des gris inconnus dans theme.json : rien n'est écrit et le journal nomme la valeur."""
        for r, nom in (({"intensite": "forte"}, "forte"), ({"gris": 37}, "37"), ({"gris": "bleu"}, "bleu"),
                       ({"intensite": ["vive"]}, "vive")):
            with self.subTest(r=r):
                self.ecrire("theme.json", {"famille": "dominante", "moment": "nuit", **r})
                code, err = self.servir()
                self.assertEqual(code, 0, err)
                self.assertIn(nom, err)
                self.assertNotIn("Traceback", err)
                self.assertFalse((self.conf / CIBLES[0]).exists())
                self.assertFalse((self.etat / "applique.json").exists())

    def test_deux_fonds_gardent_leurs_trois_reglages(self):
        """Aller et retour entre deux images : theme.json reprend l'accent, l'intensité et les gris de chacune."""
        from PIL import Image
        reglages = {"a": {"teinte": 90, "intensite": "douce", "gris": 250}, "b": {"teinte": 200}}
        bureaux = {}
        for nom, couleur in (("a", (40, 90, 200)), ("b", (200, 60, 40))):
            Image.new("RGB", (64, 64), couleur).save(self.home / f"{nom}.png")
            bureaux[nom] = {"origine": "fond", "fond": "#000000", "image": str(self.home / f"{nom}.png")}
        base = {"famille": "thematisee", "moment": "nuit"}
        for nom in "ab":  # un fond nouveau, puis la réponse à sa proposition
            self.ecrire("bureau.json", bureaux[nom])
            self.assertEqual(self.servir()[0], 0)
            self.ecrire("theme.json", {**base, **reglages[nom]})
            self.assertEqual(self.servir()[0], 0)
            self.assertFalse((self.etat / "proposition.json").exists())
        for nom in "ab":
            self.ecrire("bureau.json", bureaux[nom])
            code, err = self.servir()
            self.assertEqual(code, 0, err)
            self.assertEqual(json.loads((self.conf / "dunei/theme.json").read_text()), {**base, **reglages[nom]})
            self.assertIsInstance(self.applique()["extraite"], int)

    def test_themes_de_kwrite_des_reglages_particuliers(self):
        """Le service pose les thèmes du réglage en vigueur et de ceux des autres fonds, et retire ceux qui ne servent plus."""
        dossier = self.home / ".local/share/org.kde.syntax-highlighting/themes"
        dossier.mkdir(parents=True)
        for n in ("dunei-fond-perime.theme", "dunei-dominante-nuit-055.theme", "perso.theme"):
            (dossier / n).write_text("{}")
        self.etat.mkdir(parents=True)
        (self.etat / "teintes.json").write_text(json.dumps({"autre": {"teinte": 90, "gris": 250, "chemin": None},
                                                            "faux": {"teinte": 37}, "vieux": {"teinte": 20}}))
        (self.etat / "applique.json").write_text('{"fond": "theme"}')  # même fond : le réglage de theme.json vaut
        self.ecrire("theme.json", {"famille": "thematisee", "moment": "nuit", "teinte": 200, "intensite": "douce"})
        code, err = self.servir()
        self.assertEqual(code, 0, err)
        self.assertEqual({f.name for f in dossier.iterdir()}, {"dunei-dominante-nuit-055.theme", "perso.theme"} | {
            f"dunei-fond-{t}-{r}.theme" for t in ("thematisee-nuit", "dominante-nuit", "dominante-jour")
            for r in ("200-douce-accent", "090-vive-250")})
        self.ecrire("theme.json", {"famille": "thematisee", "moment": "nuit", "teinte": 200})
        self.assertEqual(self.servir()[0], 0)
        self.assertEqual(len(list(dossier.glob("dunei-fond-*"))), 3)

    def test_choix_fait_pendant_l_extraction(self):
        """Le moment changé pendant que le service extrait la teinte d'un fond connu n'est pas effacé par son écriture : le
        tour s'arrête, et le suivant pose le réglage du fond sur le nouveau moment."""
        sys.path.insert(0, str(ROOT))
        from dunei_theme import hue, model
        from dunei_theme.appliquer import __main__ as service
        from dunei_theme.appliquer.etat import Chemins, empreinte_entrees
        _, cle = self.fond_image()
        self.etat.mkdir(parents=True)
        (self.etat / "teintes.json").write_text(json.dumps({cle: {"teinte": 120, "chemin": None}}))
        base = {"famille": "thematisee", "moment": "nuit", "teinte": 20}
        self.ecrire("theme.json", base)
        vraie = hue.from_image

        def lente(*a):
            """Extraction pendant laquelle JuneI passe au jour."""
            self.ecrire("theme.json", {**base, "moment": "jour"})
            return vraie(*a)
        ch = Chemins.depuis_env(self.env)
        with mock.patch.object(hue, "from_image", lente):
            service.tour(ch, model.load(ROOT / "tokens.toml"), empreinte_entrees(ch), self.env)
        self.assertEqual(json.loads((self.conf / "dunei/theme.json").read_text()), {**base, "moment": "jour"})
        self.assertEqual(self.servir()[0], 0)
        self.assertEqual(json.loads((self.conf / "dunei/theme.json").read_text()), {**base, "moment": "jour", "teinte": 120})

    def test_choix_enchaines_au_dela_de_la_garde(self):
        """La garde ne compte que les tours où le service écrit theme.json : quinze choix enchaînés sont tous suivis."""
        sys.path.insert(0, str(ROOT))
        from dunei_theme.appliquer import __main__ as service
        self.ecrire("theme.json", {"famille": "dominante", "moment": "nuit"})
        vus = []

        def tour(ch, data, emp, env):
            """Tour factice pendant lequel un choix de plus arrive, quinze fois."""
            vus.append(json.loads(ch.theme.read_text()).get("teinte"))
            if len(vus) <= 15:
                self.ecrire("theme.json", {"famille": "dominante", "moment": "nuit", "teinte": 5 * len(vus)})
            return False
        with mock.patch.object(service, "tour", tour):
            self.assertEqual(service.main(self.env), 0)
        self.assertEqual(vus[-1], 75)
        vus.clear()
        with mock.patch.object(service, "tour", lambda *a: tour(*a) or True):
            service.main(self.env)
        self.assertEqual(len(vus), service.TOURS_MAX)

    def test_entree_memorisee_invalide_reproposee(self):
        """Une entrée de teintes.json aux valeurs inconnues est notée puis traitée comme un fond nouveau."""
        _, cle = self.fond_image()
        self.etat.mkdir(parents=True)
        (self.etat / "teintes.json").write_text(json.dumps({cle: {"teinte": 200, "intensite": "forte", "chemin": None}}))
        code, err = self.servir()
        self.assertEqual(code, 0, err)
        self.assertIn("forte", err)
        self.assertTrue((self.etat / "proposition.json").exists())

    def test_cache_des_teintes_permises_retire(self):
        """Le cache laissé par les versions antérieures à L4-11 disparaît au premier passage."""
        self.etat.mkdir(parents=True)
        (self.etat / "teintes-permises.json").write_text("{}")
        self.assertEqual(self.servir()[0], 0)
        self.assertFalse((self.etat / "teintes-permises.json").exists())

    def test_dossier_verrou_de_l_ecran_ignore(self):
        (self.etat / "verrou").mkdir(parents=True)  # dossier d'état de l'écran de verrouillage
        code, err = self.servir()
        self.assertEqual(code, 0, err)
        self.assertTrue((self.etat / "verrou").is_dir())
        self.assertTrue((self.etat / "theme.verrou").is_file())
        self.assertTrue((self.conf / CIBLES[0]).exists())

    def test_verrou_impossible_code_1(self):
        (self.etat / "theme.verrou").mkdir(parents=True)
        code, err = self.servir()
        self.assertEqual(code, 1)
        self.assertIn("ouverture du verrou", err)
        self.assertNotIn("Traceback", err)
        self.assertEqual(self.appels(), [])

    def test_tokens_illisible_code_1(self):
        (Path(self.env["DUNEI_THEME_LIB"]) / "tokens.toml").unlink()
        code, err = self.servir()
        self.assertEqual(code, 1)
        self.assertIn("tokens.toml", err)
        self.assertEqual(self.appels(), [])


if __name__ == "__main__":
    unittest.main()
