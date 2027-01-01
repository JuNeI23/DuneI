"""Sources Phosphor versionnées et table de correspondance (jamais de réseau)."""

import configparser
import shutil
import tempfile
import tomllib
import unittest
from pathlib import Path

from generate_icones import composer, generer, index_theme, monochrome, recolorable, semantique
from phosphor import charger, externes, glyphes, nom_fichier

ROOT = Path(__file__).resolve().parent.parent
TABLE = ROOT / "icones" / "correspondances.toml"
SVG = ROOT / "icones" / "phosphor"
EXTERNES = ROOT / "icones" / "externes"

ATTENDUS = (
    [f"battery-level-{n}" for n in range(0, 101, 10)]
    + [f"battery-level-{n}-charging" for n in range(0, 100, 10)]
    + ["battery-level-100-charged"]
    + [f"network-wireless-signal-{s}" for s in ("none", "weak", "ok", "good", "excellent")]
    + ["network-wireless-disabled", "network-wireless-offline", "bluetooth-active", "bluetooth-disabled",
       "preferences-system-notifications", "notifications-disabled", "weather-clear", "weather-clear-night",
       "display-brightness-low", "display-brightness-high",
       "emblem-system", "system-search", "edit-clear", "network-vpn", "video-display", "preferences-desktop-theme"]
    + ["network-wireless-no-route", "network-wireless-acquiring", "network-wireless-hotspot",
       "network-wireless-encrypted", "network-wired", "network-wired-acquiring", "network-wired-disconnected",
       "network-wired-offline", "network-wired-no-route", "view-refresh", "network-vpn-disabled",
       "view-reveal", "view-conceal", "edit-copy", "list-add", "list-remove", "user-trash", "go-next", "dialog-warning", "web-browser"]
    + ["audio-headphones", "audio-speakers", "input-mouse", "input-keyboard", "input-gaming", "phone", "computer"]
    + ["audio-volume-muted", "audio-volume-low", "audio-volume-medium", "audio-volume-high",
       "microphone-sensitivity-muted", "microphone-sensitivity-high", "audio-headset", "audio-input-microphone"]
    + ["battery-caution"]
    + ["system-lock-screen", "system-suspend", "system-reboot", "system-shutdown"]
    + ["screen-shared", "software-update-available"]
    + ["dunei-empreinte"]
    + ["media-record", "object-select", "window-close"]
    + ["dunei-emojis-recents", "dunei-emojis-visages", "dunei-emojis-personnes", "dunei-emojis-nature",
       "dunei-emojis-nourriture", "dunei-emojis-voyages", "dunei-emojis-activites", "dunei-emojis-objets",
       "dunei-emojis-symboles", "dunei-emojis-drapeaux"]
    + ["user-home", "user-desktop", "user-trash-full", "folder-documents", "folder-download", "folder-downloads",
       "folder-music", "folder-pictures", "folder", "folder-videos", "folder-network", "folder-open-recent", "document-open-recent",
       "go-jump-today", "view-calendar-day", "drive-harddisk", "drive-harddisk-root", "drive-removable-media",
       "drive-removable-media-usb"]
    + ["edit-cut", "edit-paste", "edit-delete", "edit-find", "edit-undo", "edit-redo", "document-new", "document-open",
       "document-save", "go-previous", "go-up", "go-home", "open-menu", "view-more"]
    + ["dialog-information", "dialog-question", "dialog-error", "dialog-password"]
)


class IconesTest(unittest.TestCase):

    def setUp(self):
        self.source, self.noms = charger(TABLE)
        self.graisse = self.source["graisse"]

    def test_table_complete(self):
        self.assertEqual(sorted(self.noms), sorted(ATTENDUS))

    def test_sources_presentes(self):
        for v in {g for n in self.noms.values() for g in glyphes(n)}:
            for g in (self.graisse, "fill"):
                self.assertTrue((SVG / g / nom_fichier(v, g)).is_file(), f"{g}/{v}")

    def test_empreinte_en_bold(self):
        """L2-37 : le glyphe d'empreinte du verrou est le Phosphor fingerprint, servi en graisse bold."""
        self.assertEqual(self.noms["dunei-empreinte"], "fingerprint")
        self.assertEqual(self.graisse, "bold")
        self.assertTrue((SVG / "bold" / nom_fichier("fingerprint", "bold")).is_file())
        self.assertTrue(any((ROOT / "generated" / "icons").rglob("dunei-empreinte-symbolic.svg")))

    def test_variants_suivent_la_graisse(self):
        icones = tomllib.loads((ROOT / "tokens.toml").read_text(encoding="utf-8"))["icons"]
        self.assertEqual(icones["variants"], [self.graisse, "fill"])

    def test_licence_phosphor(self):
        licence = SVG / "LICENSE"
        self.assertTrue(licence.is_file())
        self.assertIn("MIT", licence.read_text(encoding="utf-8"))

    def test_aucun_svg_orphelin(self):
        voulus = {(g, nom_fichier(v, g)) for n in self.noms.values() for v in glyphes(n) for g in (self.graisse, "fill")}
        presents = {(p.parent.name, p.name) for p in SVG.glob("*/*.svg")}
        self.assertEqual(presents - voulus, set())

    def test_doublon_refuse(self):
        with tempfile.TemporaryDirectory() as d:
            t = Path(d) / "t.toml"
            t.write_text('[source]\ngraisse = "regular"\n[a]\n"x" = "bell"\n[b]\n"x" = "sun"\n', encoding="utf-8")
            with self.assertRaises(ValueError):
                charger(t)

    def test_externes(self):
        """Le logo de Hyprland est le seul glyphe hors Phosphor (recette 1 de L2-23), versionné avec sa licence.

        Entrées : aucune. Sortie : aucune. Erreurs : échec si la section [externes] change, si un SVG externe manque
        ou n'est nommé par aucune entrée, ou si la licence ne cite pas la politique des marques de Hyprland.
        Dépendances : phosphor.externes, icones/externes/.
        """
        self.assertEqual(externes(TABLE), {"hyprland": "externes/hyprland.svg"})
        self.assertEqual({p.name for p in EXTERNES.glob("*.svg")}, {"hyprland.svg"})
        self.assertNotIn("hyprland", self.noms)
        licence = (EXTERNES / "LICENSE").read_text(encoding="utf-8")
        for attendu in ("hyprwm/hyprland-website", "https://hypr.land/trademark-usage/", "tous droits réservés"):
            self.assertIn(attendu, licence)

    def test_doublon_externe_refuse(self):
        """Un nom à la fois dans [externes] et dans un groupe Phosphor est refusé.

        Entrées : aucune. Sortie : aucune. Erreurs : échec si charger accepte le doublon. Dépendances : charger.
        """
        with tempfile.TemporaryDirectory() as d:
            t = Path(d) / "t.toml"
            t.write_text('[source]\ngraisse = "bold"\n[a]\n"x" = "bell"\n[externes]\n"x" = "externes/x.svg"\n',
                         encoding="utf-8")
            with self.assertRaises(ValueError):
                charger(t)

    def test_monochrome(self):
        """monochrome retire dégradés, styles et classes, garde la forme et la boîte de vue.

        Entrées : aucune. Sortie : aucune. Erreurs : échec si une couleur propre subsiste ou si la forme change.
        Dépendances : monochrome, recolorable.
        """
        logo = ('<?xml version="1.0"?><svg id="L" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><defs>'
                '<style>.a{fill:url(#g)}</style><linearGradient id="g"><stop stop-color="#00a8f4"/></linearGradient>'
                '</defs><path class="a" fill="#123456" d="M1 1"/></svg>')
        m = monochrome(logo)
        self.assertEqual(m, '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><path d="M1 1"/></svg>')
        r = recolorable(m)
        self.assertEqual(r.count('fill="currentColor"'), 1)
        self.assertNotIn("#00a8f4", r)

    def test_externe_genere(self):
        """Les deux variantes du logo de Hyprland sont la même image, monochrome et recolorable.

        Entrées : aucune. Sortie : aucune. Erreurs : échec si une variante manque, diffère de l'autre ou garde le
        dégradé d'origine. Dépendances : generer, monochrome, recolorable.
        """
        with tempfile.TemporaryDirectory() as d:
            generer(ROOT, Path(d))
            dossier = Path(d) / "DuneI" / "symbolic"
            attendu = recolorable(monochrome((EXTERNES / "hyprland.svg").read_text(encoding="utf-8")))
            for suffixe in ("", "-fill"):
                texte = (dossier / f"hyprland{suffixe}-symbolic.svg").read_text(encoding="utf-8")
                self.assertEqual(texte, attendu)
                self.assertNotIn("url(#", texte)
                self.assertIn('class="ColorScheme-Text"', texte)

    def test_index_theme(self):
        t = index_theme("DuneI", ["Adwaita", "breeze-dark", "hicolor"])
        for attendu in ("Inherits=Adwaita,breeze-dark,hicolor", "Directories=symbolic", "Type=Scalable", "FollowsColorScheme=true"):
            self.assertIn(attendu, t)

    def test_theme_kde(self):
        """Le thème KDE a les pictogrammes de DuneI et Breeze devant Adwaita ; celui de DuneI garde son ordre (L3-12)."""
        with tempfile.TemporaryDirectory() as d:
            generer(ROOT, Path(d))
            self.assertIn("Inherits=breeze-dark,Adwaita,hicolor", (Path(d) / "DuneI-KDE/index.theme").read_text(encoding="utf-8"))
            self.assertIn("Inherits=Adwaita,breeze-dark,hicolor", (Path(d) / "DuneI/index.theme").read_text(encoding="utf-8"))
            self.assertTrue((Path(d) / "DuneI-KDE/symbolic").samefile(Path(d) / "DuneI/symbolic"))
            # Colonne de Dolphin : pictogrammes de DuneI, recolorables par KDE, en petit seulement.
            lieu = (Path(d) / "DuneI-KDE/lieux/folder-documents.svg").read_text(encoding="utf-8")
            self.assertIn('id="current-color-scheme"', lieu)
            self.assertIn('</style><g fill="currentColor" class="ColorScheme-Accent">', lieu)
            self.assertEqual(lieu.count("currentColor"), 1)
            index = configparser.ConfigParser()
            index.read(Path(d) / "DuneI-KDE/index.theme", encoding="utf-8")
            for dossier in index["Icon Theme"]["Directories"].split(","):
                self.assertIn(dossier, index)
            self.assertLess(int(index["lieux"]["MaxSize"]), int(index["breeze/places/48"]["MinSize"]))
            # Types de fichiers : des feuilles à toute taille, sans trou ni recouvrement ; le petit dossier passe devant (L4-20).
            self.assertEqual(int(index["breeze/mimetypes/32"]["MaxSize"]) + 1, int(index["breeze/mimetypes/64"]["MinSize"]))
            ordre = index["Icon Theme"]["Directories"].split(",")
            self.assertLess(ordre.index("petits"), ordre.index("breeze/mimetypes/32"))
            self.assertEqual(str((Path(d) / "DuneI-KDE/petits/inode-directory.svg").readlink()), "../breeze/places/16/folder.svg")
            corbeille = (Path(d) / "DuneI-KDE/grands/user-trash.svg").read_text(encoding="utf-8")
            self.assertIn('class="ColorScheme-Accent"', corbeille)  # À la teinte, comme les autres dossiers.

    def test_theme_gtk(self):
        """Le thème GTK a les lieux pleins sous leur nom symbolique et les types de fichiers de Breeze, puis DuneI (L3-29)."""
        with tempfile.TemporaryDirectory() as d:
            generer(ROOT, Path(d))
            gtk, index = Path(d) / "DuneI-GTK", configparser.ConfigParser()
            index.read(gtk / "index.theme", encoding="utf-8")
            self.assertEqual(index["Icon Theme"]["Inherits"], "DuneI,Adwaita,breeze-dark,hicolor")
            for dossier in index["Icon Theme"]["Directories"].split(","):
                self.assertIn(dossier, index)
            self.assertEqual((gtk / "lieux/folder-music-symbolic.svg").read_bytes(),
                             (Path(d) / "DuneI/symbolic/folder-music-fill-symbolic.svg").read_bytes())
            self.assertTrue((gtk / "lieux/folder-symbolic.svg").is_file())
            self.assertFalse((Path(d) / "DuneI-KDE/lieux/folder.svg").exists())
            self.assertEqual(str((gtk / "types").readlink()), "/usr/share/icons/breeze-dark/mimetypes/64")

    def test_recolorable(self):
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" fill="currentColor">'
               '<path d="M0 0"/></svg>')
        r = recolorable(svg)
        self.assertEqual(r.count('class="ColorScheme-Text"'), 1)
        self.assertIn(".ColorScheme-Text{color:#bebebe}", r)
        self.assertIn('viewBox="0 0 256 256"', r)
        self.assertIn('<path d="M0 0"/>', r)
        self.assertEqual(r.count('fill="currentColor"'), 1)
        sans = recolorable('<svg viewBox="0 0 1 1"><path d="M0 0"/></svg>')
        self.assertIn('fill="currentColor"', sans)

    def test_semantique(self):
        """Erreur et avertissement portent la classe que GTK colore ; aucun autre nom n'en reçoit (L4-18)."""
        svg = '<svg><path d="M0 0"/></svg>'
        self.assertEqual(semantique(svg, "dialog-error"), '<svg><path class="error" d="M0 0"/></svg>')
        self.assertEqual(semantique(svg, "dialog-warning"), '<svg><path class="warning" d="M0 0"/></svg>')
        for nom in ("dialog-information", "dialog-question", "dialog-password", "edit-cut"):
            self.assertEqual(semantique(svg, nom), svg)

    def test_generer_deux_variantes(self):
        with tempfile.TemporaryDirectory() as d:
            generer(ROOT, Path(d))
            for nom, phosphor in self.noms.items():
                self.assertTrue((Path(d) / "DuneI" / "symbolic" / f"{nom}-symbolic.svg").is_file())
                plein = (Path(d) / "DuneI" / "symbolic" / f"{nom}-fill-symbolic.svg").read_text(encoding="utf-8")
                bruts = [(SVG / "fill" / nom_fichier(g, "fill")).read_text(encoding="utf-8") for g in glyphes(phosphor)]
                self.assertEqual(plein, semantique(recolorable(composer(*bruts) if len(bruts) == 2 else bruts[0]), nom))

    def test_source_manquante(self):
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d)
            (repo / "icones").mkdir()
            shutil.copy(ROOT / "tokens.toml", repo / "tokens.toml")
            (repo / TABLE.relative_to(ROOT)).write_text(
                '[source]\ngraisse = "regular"\n[a]\n"x" = "absent"\n', encoding="utf-8")
            with self.assertRaises(FileNotFoundError) as e:
                generer(repo, repo / "out")
            self.assertIn("absent.svg", str(e.exception))

    def test_genere_a_jour(self):
        with tempfile.TemporaryDirectory() as d:
            generer(ROOT, Path(d))
            frais = sorted(p.relative_to(d) for p in Path(d).rglob("*") if p.is_file())
            suivi = sorted(p.relative_to(ROOT / "generated" / "icons") for p in (ROOT / "generated" / "icons").rglob("*") if p.is_file())
            self.assertEqual(frais, suivi)
            for p in frais:
                self.assertEqual((Path(d) / p).read_bytes(), (ROOT / "generated" / "icons" / p).read_bytes(), str(p))

    def test_glyphes(self):
        self.assertEqual(glyphes("bell"), ["bell"])
        self.assertEqual(glyphes("wifi-high+warning-circle"), ["wifi-high", "warning-circle"])

    def test_composer(self):
        base = '<svg viewBox="0 0 256 256" fill="currentColor"><path d="M1 1"/></svg>'
        badge = '<svg viewBox="0 0 256 256" fill="currentColor"><path d="M2 2"/><circle r="3"/></svg>'
        svg = composer(base, badge)
        self.assertEqual(svg.count("<svg"), 1)
        self.assertIn('viewBox="0 0 256 256"', svg)
        # La base est évidée sous la pastille (masque), la pastille est réduite et épaissie.
        self.assertRegex(svg, r'<g mask="url\(#[a-z]+\)"><path d="M1 1"/></g>')
        self.assertRegex(svg, r'<g transform="translate\([\d. ]+\) scale\([\d.]+\)" stroke="currentColor" '
                              r'stroke-width="\d+" stroke-linejoin="round"><path d="M2 2"/><circle r="3"/></g>')
        self.assertIn("<mask", svg)

    def test_icone_composee_generee(self):
        # « Sans internet » est un SVG unique composé de deux glyphes (wifi-high et warning-circle).
        self.assertEqual(glyphes(self.noms["network-wireless-no-route"]), ["wifi-high", "warning-circle"])
        self.assertEqual(glyphes(self.noms["network-wired-no-route"]), ["network", "warning-circle"])
        with tempfile.TemporaryDirectory() as d:
            generer(ROOT, Path(d))
            for nom in ("network-wireless-no-route", "network-wired-no-route"):
                for suffixe in ("", "-fill"):
                    svg = (Path(d) / "DuneI" / "symbolic" / f"{nom}{suffixe}-symbolic.svg").read_text(encoding="utf-8")
                    self.assertEqual(svg.count("<svg"), 1, nom)
                    self.assertIn("<mask", svg)
                    self.assertIn('class="ColorScheme-Text"', svg)


if __name__ == "__main__":
    unittest.main()
