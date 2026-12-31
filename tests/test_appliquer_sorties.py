"""Sorties par cible, fusion de kdeglobals et rechargements ordonnés (L2-26, tâche 5)."""

import tempfile
import subprocess
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from dunei_theme import model
from dunei_theme.color import to_hex
from dunei_theme.emitters import icones_gtk
from dunei_theme.appliquer import recharges
from dunei_theme.appliquer.etat import Chemins
from dunei_theme.appliquer.recharges import recharger
from dunei_theme.appliquer.sorties import calculer, fusionner_ini
from dunei_theme.reglage import Reglage
from dunei_theme.teintes import toutes

TOKENS = Path(__file__).resolve().parent.parent / "tokens.toml"
TOUT = {"hyprland", "gtk3", "gtk4", "kde", "kitty"}
SVG = '<svg><style id="current-color-scheme">.ColorScheme-Accent { color: #3daee9; }</style><path fill="#fff"/></svg>'


class Enregistreur:
    """Exécuteur factice : note chaque commande, répond selon `reponses` (préfixe de commande → sortie)."""

    def __init__(self, reponses=None):
        self.appels, self.reponses = [], reponses or {}

    def __call__(self, cmd, **kw):
        self.appels.append(cmd)
        sortie = next((v for k, v in self.reponses.items() if " ".join(cmd).startswith(k)), "")
        return SimpleNamespace(stdout=sortie, returncode=0)


def lancer(changees, ex, which=lambda o: "/usr/bin/" + o, moment="nuit"):
    """Appelle recharger sans effet réel : outils présents, pause et signaux factices."""
    signaux = []
    with mock.patch.object(recharges.shutil, "which", which), mock.patch.object(recharges.time, "sleep"):
        noms = recharger(changees, moment, "A", executer=ex, journal=lambda m: None,
                         lister_kitty=lambda: [42], signaler=lambda p, s: signaux.append((p, s)))
    return noms, signaux


class TestSorties(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = model.load(TOKENS)

    def rendre(self, f, m, tmp, teinte=None):
        home = Path(tmp)
        xdg = Chemins.depuis_env({"HOME": str(home)})
        return calculer(self.data, f, m, Reglage(teinte or toutes(self.data)[0]), xdg, "A"), home

    def test_sorties_trois_themes(self):
        with tempfile.TemporaryDirectory() as tmp:
            for f, m in model.themes(self.data):
                sorties, home = self.rendre(f, m, tmp)
                self.assertEqual({s.cible for s in sorties} - {"icones"}, {"coque", "hyprland", "kitty", "gtk3", "gtk4", "kde"})
                self.assertTrue(all(s.texte.strip() for s in sorties))
        chemins = {s.cible: s.chemin for s in sorties}
        self.assertEqual(chemins["hyprland"], home / ".config/hypr/generated/hyprland-tokens.lua")
        self.assertEqual(chemins["kitty"], home / ".config/kitty/dunei-couleurs.conf")
        self.assertEqual(chemins["gtk4"], home / ".config/gtk-4.0/dunei.css")
        self.assertEqual(chemins["coque"], home / ".config/dunei/coque-tokens.json")

    def test_xdg_data_et_config(self):
        with tempfile.TemporaryDirectory() as tmp:
            xdg = Chemins.depuis_env({"HOME": tmp, "XDG_DATA_HOME": tmp + "/d", "XDG_CONFIG_HOME": tmp + "/c"})
            ch = {(s.cible, s.chemin.name): s.chemin for s in
                  calculer(self.data, "dominante", "jour", Reglage(toutes(self.data)[0]), xdg, "B")}
            self.assertEqual(ch["gtk3", "gtk.css"], Path(tmp) / "d/themes/DuneI-B/gtk-3.0/gtk.css")
            self.assertEqual(ch["kde", "kdeglobals"], Path(tmp) / "c/kdeglobals")
            self.assertEqual(Chemins.depuis_env({"HOME": "/h", "XDG_DATA_HOME": ""}).data_dir, Path("/h/.local/share"))

    def test_teinte_inconnue_valueerror(self):
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(ValueError):
            self.rendre("dominante", "jour", tmp, 37)

    def test_fusion_garde_lignes_utilisateur(self):
        existant = "# mon réglage\n[KDE]\nwidgetStyle=Breeze\n\n[General]\nColorScheme=Autre\nmaCle=1\n# fin\n"
        ajout = "[General]\nColorScheme=DuneI\nName=T\n\n[Colors:View]\nBackgroundNormal=1,2,3\n"
        out = fusionner_ini(existant, ajout)
        self.assertEqual(out, "# mon réglage\n[KDE]\nwidgetStyle=Breeze\n\n[General]\nColorScheme=DuneI\n"
                              "maCle=1\n# fin\nName=T\n\n[Colors:View]\nBackgroundNormal=1,2,3\n")
        self.assertEqual(fusionner_ini(out, ajout), out)


ICONES = TOKENS.parent / "generated/icons"


class TestIconesGtk(unittest.TestCase):
    """Dossiers de Breeze à la teinte pour GTK (L3-29) ; Breeze est simulé, car absent de la vérification GitHub."""

    @classmethod
    def setUpClass(cls):
        cls.data = model.load(TOKENS)

    def test_dossiers_a_l_accent(self):
        """Chaque dossier prend l'accent du modèle, inode-directory reprend « folder », une image absente est omise."""
        m = model.resolve(model.theme_data(self.data, "dominante", "jour"), toutes(self.data)[0])
        with tempfile.TemporaryDirectory() as tmp:
            for n in ("folder", "folder-music"):
                (Path(tmp) / f"{n}.svg").write_text(SVG)
            textes = icones_gtk.emettre(m, "DuneI-GTK-A", ICONES, Path(tmp))
        self.assertEqual(set(textes), {"index.theme", "dossiers/folder.svg", "dossiers/inode-directory.svg", "dossiers/folder-music.svg",
                                       *(f"dialogues/{n}.svg" for n in icones_gtk.DIALOGUES)})
        self.assertEqual(textes["dossiers/inode-directory.svg"], SVG.replace("#3daee9", to_hex(m["accent"])))
        self.assertIn("Inherits=DuneI-GTK,DuneI,Adwaita,", textes["index.theme"])

    def test_dialogues_aux_couleurs_du_moment(self):
        """Chaque dialogue porte sa couleur sémantique, de jour comme de nuit ; le mot de passe, celle du texte."""
        for moment in ("jour", "nuit"):
            m = model.resolve(model.theme_data(self.data, "dominante", moment), toutes(self.data)[0])
            svg = icones_gtk.dialogues(m, ICONES)
            self.assertEqual(set(svg), set(icones_gtk.DIALOGUES))
            for nom, couleur in icones_gtk.DIALOGUES.items():
                with self.subTest(moment=moment, nom=nom):
                    attendu = m["semantic"][couleur] if couleur else m["roles"]["text-primary"]
                    self.assertIn(f".ColorScheme-Text{{color:{to_hex(attendu)}}}", svg[nom])

    def test_sans_breeze(self):
        """Sans Breeze, aucun thème n'est écrit."""
        m = model.resolve(model.theme_data(self.data, "dominante", "jour"), toutes(self.data)[0])
        self.assertEqual(icones_gtk.emettre(m, "X", ICONES, Path("/absent")), {})

    def test_sorties_dans_l_emplacement(self):
        """Les fichiers vont sous data_dir/icons, dans l'emplacement alterné, et les dialogues se lisent au même endroit."""
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(icones_gtk, "emettre", lambda m, nom, icones: {"index.theme": f"{nom} {icones}"}):
            s = calculer(self.data, "dominante", "nuit", Reglage(toutes(self.data)[0]), Chemins.depuis_env({"HOME": tmp}), "B")[-1]
        self.assertEqual((s.cible, s.chemin, s.texte),
                         ("icones", Path(tmp) / ".local/share/icons/DuneI-GTK-B/index.theme", f"DuneI-GTK-B {tmp}/.local/share/icons"))

    def test_icon_theme_bascule(self):
        """icon-theme suit gtk3 comme icones, et n'est pas touché sans thème à désigner ni sans changement concerné."""
        for changees, icones, attendu in (({"gtk3"}, "T-B", 1), ({"icones"}, "T-B", 1), ({"gtk3"}, "", 0), ({"kitty"}, "T-B", 0)):
            ex = Enregistreur({"gsettings get": "'prefer-dark'"})
            with self.subTest(changees=changees, icones=icones), mock.patch.object(recharges.shutil, "which", lambda o: o):
                recharger(changees, "nuit", "B", icones, executer=ex, journal=lambda m: None, lister_kitty=lambda: [])
                self.assertEqual(ex.appels.count(["gsettings", "set", recharges.SCHEMA, "icon-theme", "T-B"]), attendu)


class TestFusionOctets(unittest.TestCase):
    def test_crlf_et_lignes_etrangeres_intacts(self):
        existant = "# note\r\n[Autre]\r\nx = 1\r\n\r\n[General]\r\nColorScheme=Vieux\r\nperso=2"
        out = fusionner_ini(existant, "[General]\nColorScheme=DuneI\nName=T\n")
        self.assertEqual(out, "# note\r\n[Autre]\r\nx = 1\r\n\r\n[General]\r\nColorScheme=DuneI\r\n"
                              "perso=2\r\nName=T\r\n")

    def test_calculer_garde_kdeglobals_utilisateur(self):
        data = model.load(TOKENS)
        with tempfile.TemporaryDirectory() as tmp:
            xdg = Chemins.depuis_env({"HOME": tmp})
            (Path(tmp) / ".config").mkdir()
            (Path(tmp) / ".config/kdeglobals").write_bytes(b"# mien\r\n[Etranger]\r\nk=v\r\n")
            kde = next(s for s in calculer(data, "dominante", "nuit", Reglage(toutes(data)[0]), xdg, "A") if s.cible == "kde")
            self.assertTrue(kde.texte.startswith("# mien\r\n[Etranger]\r\nk=v\r\n"))


class TestRecharges(unittest.TestCase):
    def test_ordre_recharges(self):
        ex = Enregistreur({"gsettings get " + recharges.SCHEMA: "'prefer-light'", "gsettings get org.gnome.desktop.a11y": "'no-preference'"})
        noms, signaux = lancer(TOUT, ex)
        self.assertEqual(noms, ["hyprland", "gtk3", "color-scheme", "pulsation", "kde", "kitty"])
        self.assertEqual(signaux[0][0], 42)
        mouvement = [c[-1] for c in ex.appels if c[:2] == ["gsettings", "set"] and "reduced-motion" in c]
        self.assertEqual(mouvement, ["reduce", "no-preference"])
        self.assertEqual(ex.appels[0], ["hyprctl", "reload", "config-only"])
        self.assertIn(["gsettings", "set", recharges.SCHEMA, "gtk-theme", "DuneI-A"], ex.appels)

    def test_pulsation_restauree_si_echec(self):
        ex = Enregistreur({"gsettings get org.gnome.desktop.a11y": "'no-preference'"})
        base = ex.__call__

        def echoue(cmd, **kw):
            if cmd[:2] == ["gsettings", "set"] and cmd[-1] == "reduce":
                raise OSError("boom")
            return base(cmd, **kw)
        lancer({"gtk4"}, echoue)
        self.assertEqual(ex.appels[-1][-1], "no-preference")

    def test_commande_figee_etape_passee(self):
        """Une commande qui dépasse le délai est notée échouée, et l'étape suivante a lieu."""
        appels, notes = [], []

        def fige(cmd, **kw):
            appels.append(cmd)
            if cmd[0] == "hyprctl":
                self.assertEqual(kw["timeout"], recharges.DELAI_COMMANDE)
                raise subprocess.TimeoutExpired(cmd, kw["timeout"])
            return SimpleNamespace(stdout="", returncode=0)
        with mock.patch.object(recharges.shutil, "which", lambda o: "/usr/bin/" + o):
            noms = recharger({"hyprland", "kde"}, "nuit", "A", executer=fige, journal=notes.append,
                             lister_kitty=lambda: [], signaler=lambda p, s: None)
        self.assertEqual(noms, ["color-scheme", "kde"])
        self.assertTrue(any("hyprland échouée" in n for n in notes))
        self.assertEqual(appels[-1][0], "gdbus")

    def test_rien_si_rien_change(self):
        ex = Enregistreur()
        self.assertEqual(lancer(set(), ex)[0], [])
        self.assertEqual(ex.appels, [])

    def test_outil_absent_saute(self):
        ex = Enregistreur()
        noms, _ = lancer({"hyprland", "kde"}, ex, which=lambda o: None if o in ("hyprctl", "gdbus") else "/x")
        self.assertNotIn("hyprland", noms)
        self.assertNotIn("kde", noms)
        self.assertFalse(any(c[0] in ("hyprctl", "gdbus") for c in ex.appels))

    def test_color_scheme_inchange_pas_d_appel(self):
        ex = Enregistreur({"gsettings get": "'prefer-dark'"})
        noms, _ = lancer({"gtk3"}, ex, moment="nuit")
        self.assertNotIn("color-scheme", noms)
        self.assertFalse(any(c[:2] == ["gsettings", "set"] and "color-scheme" in c for c in ex.appels))


if __name__ == "__main__":
    unittest.main()
