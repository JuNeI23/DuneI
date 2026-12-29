"""Code - OSS (L3-25) — thèmes générés, extension, déploiement et réécriture par le démon."""

import io
import json
import os
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

import deploy
from dunei_theme.appliquer import code as demon
from dunei_theme.appliquer.etat import Chemins
from dunei_theme.appliquer.sorties import calculer
from dunei_theme.color import apca_lc, compose, to_hex
from dunei_theme.emitters import code, kitty, syntaxe
from dunei_theme.model import load, resolve, theme_data, themes
from dunei_theme.reglage import Reglage
from dunei_theme.teintes import toutes
from tests.test_fichiers import ROOT

DATA = load(ROOT / "tokens.toml")
CODE_JS = Path("/usr/lib/code/out/vs/workbench/workbench.desktop.main.js")  # interface de Code - OSS, sur Arch


class ThemeTest(unittest.TestCase):
    """Contenu des deux thèmes et de l'extension."""

    def test_themes(self):
        """Chaque moment a son thème, au bon type, aux fonds et à l'accent du modèle."""
        t = {m: json.loads(x) for m, x in code.jeu(DATA, "dominante", toutes(DATA)[0]).items()}
        self.assertEqual({m: x["type"] for m, x in t.items()}, {"jour": "light", "nuit": "dark"})
        for m, x in t.items():
            modele = resolve(theme_data(DATA, "dominante", m), toutes(DATA)[0])
            c = x["colors"]
            self.assertEqual(c["editor.background"], to_hex(modele["elevation"]["e0"]))
            self.assertEqual(c["statusBar.background"], to_hex(modele["elevation"]["e1"]))
            self.assertEqual(c["button.background"], to_hex(modele["accent"]))
            self.assertIn(f"foreground {c['terminal.foreground']}\n", kitty.emit(modele))

    def test_coloration_de_kwrite(self):
        """Un mot-clé, une fonction, une chaîne, un nombre et un type ont la couleur que leur donne KWrite."""
        x = json.loads(code.jeu(DATA, "dominante", toutes(DATA)[0])["nuit"])
        k = json.loads(syntaxe.emit(resolve(theme_data(DATA, "dominante", "nuit"), toutes(DATA)[0]), "k"))["text-styles"]
        for style, portees in code.PORTEES.items():
            regle = next(r for r in x["tokenColors"] if r["scope"] == portees)
            self.assertEqual(regle["settings"]["foreground"], k[style]["text-color"], style)

    def test_parentheses_neutres(self):
        """Les paires de parenthèses, que Code colore de lui-même, restent au texte secondaire comme la ponctuation."""
        x = json.loads(code.jeu(DATA, "dominante", toutes(DATA)[0])["nuit"])["colors"]
        second = to_hex(resolve(theme_data(DATA, "dominante", "nuit"), toutes(DATA)[0])["roles"]["text-secondary"])
        self.assertEqual({v for k, v in x.items() if k.startswith("editorBracketHighlight")}, {second})

    def test_famille_sans_jour(self):
        """Une famille sans jour emprunte le jour à la première famille qui l'offre."""
        t = toutes(DATA)[0]
        self.assertNotIn(("thematisee", "jour"), themes(DATA))
        a, b = code.jeu(DATA, "thematisee", t), code.jeu(DATA, "dominante", t)
        self.assertEqual(a["jour"], b["jour"])
        self.assertNotEqual(a["nuit"], b["nuit"])

    def test_contraste(self):
        """La coloration se lit sous le voile de la sélection, et le texte secondaire sur les barres, à toute teinte."""
        for f, m in themes(DATA):
            for teinte in toutes(DATA):
                x = resolve(theme_data(DATA, f, m), teinte)
                voile = compose(x["accent"], code.VOILES[m][0], x["elevation"]["e0"])
                for c in x["categorical"][:5]:
                    self.assertGreaterEqual(abs(apca_lc(c, voile)), 45, (f, m, teinte))
                self.assertGreaterEqual(abs(apca_lc(x["roles"]["text-secondary"], x["elevation"]["e1"])), 50, (f, m, teinte))

    @unittest.skipUnless(CODE_JS.is_file(), "Code - OSS n'est pas installé")
    def test_cles_connues(self):
        """Chaque clé de couleur existe dans Code installé ; celles de Git viennent de son extension intégrée."""
        connues = CODE_JS.read_text(encoding="utf-8", errors="ignore") + (CODE_JS.parents[3] / "extensions/git/package.json").read_text()
        cles = json.loads(code.jeu(DATA, "dominante", toutes(DATA)[0])["nuit"])["colors"]
        self.assertEqual([c for c in cles if f'"{c}"' not in connues], [])

    def test_paquet(self):
        """L'archive contient les deux thèmes, et le manifeste les déclare surveillés."""
        with zipfile.ZipFile(io.BytesIO(code.paquet({"jour": "{}", "nuit": "{}"}))) as z:
            declares = json.loads(z.read("extension/package.json"))["contributes"]["themes"]
            for d in declares:
                self.assertTrue(d["_watch"])
                self.assertEqual(z.read("extension/" + d["path"].removeprefix("./")), b"{}")
        self.assertEqual([d["id"] for d in declares], ["DuneI jour", "DuneI nuit"])


class PoseTest(unittest.TestCase):
    """Destination code de make install, sur un faux exécutable « code »."""

    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.home = Path(d.name)
        self.ext = self.home / ".vscode-oss/extensions"
        for p in (mock.patch.dict(os.environ, {"HOME": d.name}),
                  mock.patch("deploy.shutil.which", lambda exe: "/faux/" + exe if self.present else None)):
            p.start()
            self.addCleanup(p.stop)
        self.present = True
        self.addCleanup(deploy.atelier.NOTES_APPLIQUEES.clear)

    def poser(self, manifeste=None):
        """Imite la pose par Code. Entrée : manifeste — celui de l'émetteur par défaut. Sortie : aucune."""
        (self.ext / code.DOSSIER).mkdir(parents=True, exist_ok=True)
        (self.ext / code.DOSSIER / "package.json").write_text(json.dumps({**(manifeste or code.MANIFESTE), "__metadata": {}}))
        (self.ext / "extensions.json").write_text(json.dumps([{"identifier": {"id": code.IDENTIFIANT}, "relativeLocation": code.DOSSIER}]))

    def plan(self):
        """Plan de la destination. Entrée : aucune. Sortie : (actions, erreurs). Dépendances : deploy.plan_code."""
        return deploy.plan_code(ROOT, self.home)

    def test_absent(self):
        """Sans Code, rien n'est prévu et rien n'échoue."""
        self.present = False
        self.assertEqual(self.plan(), ([], []))

    def test_a_poser_puis_rien(self):
        """L'extension manquante est posée ; une fois à jour, plus aucune action."""
        actions, err = self.plan()
        self.assertEqual(([a[0] for a in actions], err), (["extension-code"], []))
        self.poser()
        self.assertEqual(self.plan(), ([], []))

    def test_retiree_ou_changee(self):
        """Une extension retirée du registre de Code, ou au manifeste périmé, est posée de nouveau."""
        self.poser()
        (self.ext / "extensions.json").write_text("[]")
        self.assertEqual(len(self.plan()[0]), 1)
        self.poser({**code.MANIFESTE, "contributes": {}})
        self.assertEqual(len(self.plan()[0]), 1)
        (self.ext / "extensions.json").write_text("illisible")
        self.assertEqual(len(self.plan()[0]), 1)

    def test_commande(self):
        """L'archive est donnée à Code, sous un nom en .vsix qu'il exige."""
        vus = []
        with mock.patch("deploy.subprocess.run", lambda cmd, **k: vus.append((cmd, zipfile.is_zipfile(cmd[2]))) or mock.Mock(returncode=0)):
            deploy.apply(self.plan()[0])
        (cmd, archive), = vus
        self.assertEqual((cmd[:2], cmd[2][-5:], cmd[3], archive), (["code", "--install-extension"], ".vsix", "--force", True))
        self.assertEqual(deploy.atelier.NOTES_APPLIQUEES, [])

    def test_echec_non_bloquant(self):
        """Un refus, une absence ou un blocage de Code deviennent une note, jamais une exception."""
        for effet in ({"return_value": mock.Mock(returncode=1)}, {"side_effect": OSError}, {"side_effect": deploy.subprocess.TimeoutExpired("code", 1)}):
            with self.subTest(effet=effet), mock.patch("deploy.subprocess.run", **effet):
                deploy.atelier.NOTES_APPLIQUEES.clear()
                deploy.apply(self.plan()[0])
                self.assertEqual(deploy.atelier.NOTES_APPLIQUEES, [("code-echec",)])
        self.assertIn("make install", deploy.describe(("code-echec",)))


class DemonTest(unittest.TestCase):
    """Réécriture des thèmes par le démon."""

    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.ch = Chemins.depuis_env({"HOME": d.name})
        self.themes = Path(d.name) / ".vscode-oss/extensions" / code.DOSSIER / "themes"

    def sorties(self):
        """Sorties de la cible code. Entrée : aucune. Sortie : liste. Dépendances : calculer."""
        return [s for s in calculer(DATA, "dominante", "nuit", Reglage(toutes(DATA)[0]), self.ch, "A") if s.cible == "code"]

    def test_sans_extension(self):
        """Sans extension posée, le démon n'écrit rien pour Code."""
        self.assertEqual(self.sorties(), [])

    def test_deux_themes(self):
        """Les deux moments sont écrits, pas seulement l'actif : la bascule suivante doit trouver la bonne teinte."""
        self.themes.mkdir(parents=True)
        self.assertEqual({s.chemin: s.texte for s in self.sorties()},
                         {self.themes / f"{m}.json": t for m, t in code.jeu(DATA, "dominante", toutes(DATA)[0]).items()})

    def test_redater(self):
        """Les fichiers sont redatés sans être changés, une fois par pause ; sans extension, aucune attente."""
        pauses = []
        demon.redater(self.themes, pauses.append)
        self.assertEqual(pauses, [])
        self.themes.mkdir(parents=True)
        f = self.themes / "jour.json"
        f.write_text("x")
        os.utime(f, (1, 1))
        demon.redater(self.themes, pauses.append)
        self.assertEqual((pauses, f.read_text()), (list(demon.PAUSES), "x"))
        self.assertGreater(f.stat().st_mtime, 1)


if __name__ == "__main__":
    unittest.main()
