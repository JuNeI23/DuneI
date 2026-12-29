"""Cible coque-tokens.json — valeurs de design de la coque Quickshell, hors états."""

import json
import re
import unittest
from pathlib import Path

from dunei_theme.color import Oklch, apca_lc, from_srgb255, oklch, to_hex
from dunei_theme.emitters.hyprland import emit as emit_hyprland
from dunei_theme.emitters.quickshell import emit
from dunei_theme.model import load, resolve, theme_data, themes

ROOT = Path(__file__).resolve().parent.parent
GOLDEN_HUES = (0, 55, 200, 265)


class QuickshellEmitterTest(unittest.TestCase):
    """Vérifie le schéma, les couleurs et les tailles du fichier produit pour la coque."""

    def setUp(self):
        self.data = load(ROOT / "tokens.toml")
        self.model = resolve(self.data, 55.0)
        self.text = emit(self.model)
        self.out = json.loads(self.text)
        self.nuit = self.out["themes"]["thematisee"]["nuit"]

    def test_ligne_de_marque(self):
        self.assertIn("GÉNÉRÉ depuis tokens.toml", self.text.splitlines()[1])

    def test_cles_premier_niveau(self):
        self.assertEqual(list(self.out), [
            "_generated", "_schema", "hue", "teintes", "intensites", "space", "density", "radius", "window", "layout", "reglages", "breakpoints", "typo", "icons",
            "familles", "moments", "defaut", "themes", "nuancier", "pastilles", "bureau", "bureauxVirtuels", "presquile",
            "galerie", "emojis", "selecteur", "vignette", "deconnexion", "autorisation", "trousseau", "notifications", "cloche", "tierce", "panneau", "raccourcis", "pressepapiers", "son", "verrou", "defilement", "pointeur", "maj", "encart", "ecrans", "apparence"])
        self.assertEqual(list(self.nuit), ["color", "states", "focus", "disabled", "elevation", "material", "glass", "render",
                                           "knob", "controls"])

    def test_seuil_du_bureau(self):
        """Sur chaque gris, le texte que désigne le seuil est le plus lisible des deux en APCA, à un point près (D459)."""
        b = self.data["bureau"]
        clair, fonce = Oklch(**b["texte_clair"]), Oklch(**b["texte_fonce"])
        for v in range(256):
            fond, x = from_srgb255(v, v, v), v / 255
            luminance = x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4
            lc = abs(apca_lc(clair, fond)), abs(apca_lc(fonce, fond))
            choisi, autre = lc[::-1] if luminance >= b["seuil"] else lc
            self.assertGreaterEqual(choisi, autre - 1, v)

    def test_nuancier(self):
        """72 accents par moment et par intensité, rangés par teinte et égaux à ceux que chaque thème affiche ; les gris
        montrent l'accent sourd de la nuit (L4-11)."""
        d = self.data
        n = self.out["nuancier"]
        self.assertEqual({m: list(i) for m, i in n["accent"].items()}, {m: self.out["intensites"] for m in self.out["moments"]})
        for f, m in themes(d):
            for i, teintes in n["accent"][m].items():
                self.assertEqual(teintes, [to_hex(resolve(theme_data(d, f, m), t, i)["accent"]) for t in self.out["teintes"]], (f, m, i))
        self.assertEqual(n["gris"], n["accent"]["nuit"]["sourde"])

    def test_reglages(self):
        """Vérifie les vingt-quatre formes des fenêtres de réglages (D104, D105, application Paramètres), émises en
        camelCase sous reglages."""
        self.assertEqual(self.out["reglages"], {"row": 44, "rowHelp": 52, "rowLead": 60, "medallion": 32,
                                                "medallionGlyph": 18, "medallionImage": 0.68, "textColumn": 56, "sidebarInset": 8,
                                                "tabHeight": 48, "fieldWidth": 290, "windowWidth": 840,
                                                "windowHeight": 640, "windowMinWidth": 720, "windowMinHeight": 480,
                                                "entryHeight": 32, "thumb": 22, "thumbGlyph": 14, "networksShown": 5,
                                                "sidebarWidth": 244, "pageMargin": 20, "pageRise": 6,
                                                "thumbLarge": 44, "sparklineWidth": 92, "sparklineHeight": 30,
                                                "evidence": 0.32})

    def test_pressepapiers(self):
        """Vérifie les sept mesures de l'historique du presse-papiers (L2-31), émises en camelCase sous pressepapiers :
        largeur, marge, rangées courante et ordinaire, vignettes et corps de l'entrée courante."""
        self.assertEqual(self.out["pressepapiers"], {"largeur": 420, "marge": 12, "rangee": 44, "rangeeCourante": 52,
                                                     "vignette": [64, 36], "vignetteCourante": [80, 45], "corpsCourant": 15})

    def test_reglages_parametres(self):
        """Vérifie les jetons de l'application Paramètres : les quatre cotes de la barre latérale et de la liste des
        réseaux sous reglages, puis, dans chaque thème, sous material, le verre des vignettes propre à son moment (son
        fond est la couleur du rôle nommé par thumb.ground, et son fond neutre, thumb.neutralGround, le rôle opaque
        control-off, #dbdbdb le jour même quand la piste est translucide, L2-97), la lueur d'en-tête, le blanc des reflets, l'ombre courte
        des cartes et le reflet du médaillon ; enfin le niveau d'élévation card, à la couleur de surface-raised."""
        for cle, valeur in (("entryHeight", 32), ("thumb", 22), ("thumbGlyph", 14), ("networksShown", 5)):
            self.assertEqual(self.out["reglages"][cle], valeur, cle)
        forme = {"sheenCenter": 0.5, "sheenReach": 0.55, "haloCenter": 0.3, "haloReach": 0.75}
        attendu = {"nuit": {"tint": 0.24, "sheen": 0.24, "edge": 0.10, "halo": 0.0, "edgeTinted": False, **forme},
                   "jour": {"tint": 0.0, "sheen": 0.14, "edge": 0.38, "halo": 0.42, "edgeTinted": True, **forme}}
        fond = {"nuit": "surfaceRaised", "jour": "surfaceWindow"}
        neutre = {"nuit": lambda c: c["controlOff"], "jour": lambda c: "#dbdbdb"}
        ombre = {"nuit": ("#73000000", 3), "jour": ("#21000000", 4)}
        self.assertEqual({m for _, m in themes(self.data)}, set(attendu))
        for f, m in themes(self.data):
            with self.subTest(famille=f, moment=m):
                matiere = self.out["themes"][f][m]["material"]
                couleurs = self.out["themes"][f][m]["color"]
                self.assertEqual(matiere["thumb"], {**attendu[m], "ground": couleurs[fond[m]],
                                                    "neutralGround": neutre[m](couleurs)})
                self.assertEqual((matiere["headerGlow"], matiere["headerGlowReach"]), (0.13, 0.42))
                self.assertEqual((matiere["highlight"], matiere["medallionSheen"], matiere["medallionSheenReach"]),
                                 ("#ffffff", 0.14, 0.6))
                self.assertEqual((matiere["cardShadow"], matiere["cardShadowBlur"], matiere["cardShadowOffsetY"]),
                                 (*ombre[m], 1))
                self.assertEqual(self.out["themes"][f][m]["elevation"]["card"],
                                 {"fill": couleurs["surfaceRaised"], "sheen": False, "sheenTop": None,
                                  "edgeLight": True, "shadow": True})

    def test_presquile(self):
        """Vérifie les neuf dimensions de la presqu'île, en pixels logiques (dont le bouton à glyphe et son glyphe, L2-26), le seuil d'entrée du changement de
        module (part de l'écart restant, L2-48), son seuil de sortie (opacité de l'ancien contenu, L2-60) et
        l'attente de son apparition (ms, L2-48)."""
        self.assertEqual(self.out["presquile"], {"hauteur": 28, "evasement": 13, "rayon": 10, "point": 7,
                                                 "pilule": 22, "ecart": 8, "marge": 14, "bouton": 16,
                                                 "glyphe": 10, "entree": 0.10,
                                                 "sortie": 0.50, "apparition": 250})

    def test_galerie(self):
        """Vérifie les jetons de la galerie de fonds : vignette, coupe, échelle, voile, délai, tenue de la validation,
        pas du pavé, dossier."""
        self.assertEqual(self.out["galerie"], {"largeur": 160, "hauteur": 90, "coupe": 56, "echelle": 1.06,
                                               "voile": 0.30, "delai": 2000, "tenue": 200, "pas": 60,
                                               "dossier": "~/Documents/Images/Wallpapers"})

    def test_selecteur(self):
        """Vérifie les jetons du sélecteur de fenêtres : hauteur de la vignette, largeurs minimale et maximale, écart."""
        self.assertEqual(self.out["selecteur"], {"hauteur": 140, "largeurMin": 100, "largeurMax": 320, "ecart": 32, "agrandi": 1.15, "estompe": 0.5})

    def test_vignette(self):
        """Vérifie les jetons des vignettes de fenêtre : part du survol, épaisseur et écart de l'anneau du choix."""
        self.assertEqual(self.out["vignette"], {"survol": 0.03, "anneau": 2})

    def test_echelle_apparition(self):
        """Vérifie l'échelle de départ d'un cadre de scène qui grandit depuis son centre (Scene, montee faux)."""
        self.assertEqual(self.out["window"]["echelleApparition"], 0.92)

    def test_deconnexion(self):
        """Vérifie les jetons du menu de déconnexion : côté de la vignette, côté du glyphe, écart, agrandissement,
        opacité de la lettre grisée."""
        self.assertEqual(self.out["deconnexion"], {"cote": 128, "glyphe": 56, "ecart": 32, "agrandi": 1.15,
                                                   "lettreGrisee": 0.7})

    def test_defilement(self):
        """Les cotes de la barre de défilement superposée (L2-33) sont émises sous defilement, en px logiques : épaisseur au
        repos et au survol, retrait, longueur minimale de la pilule, largeur de la zone de saisie."""
        self.assertEqual(self.out["defilement"], {"fine": 8, "large": 12, "retrait": 2, "minimum": 24, "zone": 20})

    def test_pointeur(self):
        """Les cotes des ondes qui localisent le pointeur (L2-36) sont émises sous pointeur : rayons de départ, de fin et
        de l'anneau unique du mouvement réduit en px logiques, épaisseur de l'anneau, nombre d'ondes, décalage entre deux
        ondes en ms, opacité de départ."""
        self.assertEqual(self.out["pointeur"], {"rayonDepart": 8, "rayonFin": 72, "epaisseur": 3, "ondes": 3,
                                                "decalage": 160, "opacite": 0.9, "rayonReduit": 40})

    def test_jetons_encart(self):
        """Les cotes de l'encart des pastilles de fenêtre (L2-42) sont émises sous encart, en px logiques : épaisseur d'une
        zone de révélation, longueurs de ses bandes haute et gauche, marge de la plaque autour des disques."""
        self.assertEqual(self.out["encart"], {"bande": 8, "haut": 96, "gauche": 48, "marge": 6})

    def test_jetons_ecrans(self):
        """Les cotes du plan des écrans (L2-102) sont émises sous ecrans : hauteur de la zone, part qu'y tient l'ensemble,
        échelle maximale, écart entre deux vignettes, opacité d'un écran éteint, épaisseur de l'anneau du choix ;
        puis l'anneau du compte à rebours et le numéro d'« Identifier », sa carte et sa durée."""
        self.assertEqual(self.out["ecrans"], {"hauteur": 250, "part": [0.78, 0.72], "echelleMax": 0.11, "ecart": 3,
                                              "eteint": 0.4, "anneau": 2, "minuteur": 34, "minuteurTrait": 3,
                                              "numero": 96, "numeroCarte": 160, "identifierMs": 2500})

    def test_maj(self):
        """Les jetons de l'avis des mises à jour (L2-38) sont émis sous maj : délai en jours avant l'avis ordinaire,
        motifs des paquets sensibles, taille du terminal flottant en px logiques."""
        self.assertEqual(self.out["maj"], {"delaiJours": 4, "sensibles": [
            "linux", "linux-lts", "linux-zen", "linux-hardened", "linux-firmware*", "amd-ucode", "intel-ucode", "glibc",
            "systemd"], "terminal": [860, 540]})

    def test_verrou(self):
        """Les jetons du verrouillage (L2-22) sont émis en camelCase sous verrou, en px logiques ou en ms (apparition*)."""
        self.assertEqual(self.out["verrou"], {"horloge": 700, "horlogeHaut": 34, "horlogeLigne": 500,
                                              "horlogeGraisse": 300, "horlogeDouceur": 100, "horlogeOptique": 144,
                                              "horlogeInterlettrage": -24, "recul": 3.4, "date": 22, "dateHaut": 556,
                                              "champLargeur": 280, "champHauteur": 36, "champBas": 56, "point": 8,
                                              "pointEcart": 7, "message": 15, "messageBas": 24, "media": 16,
                                              "mediaHaut": 606, "mediaLargeur": 640, "pochette": 30,
                                              "pochetteRayon": 6, "mediaEcart": 10, "apparitionDate": 550,
                                              "apparitionMot": 70, "apparitionMedia": 620, "courseDate": 34,
                                              "courseMedia": 14, "secousse": 12, "empreinte": 56})

    def test_autorisation(self):
        """Vérifie les jetons de l'agent d'authentification : mise en marche, cotes de l'île et poussée d'échec (L2-24)."""
        self.assertEqual(self.out["autorisation"], {"active": True, "largeur": 460, "annonce": 190, "vignette": 56, "glyphe": 26,
                                                    "rangee": 32, "rayon": 18, "secousse": 7})

    def test_trousseau(self):
        """Vérifie le jeton du trousseau des secrets : mise en marche du pont de gnome-keyring (L2-25)."""
        self.assertEqual(self.out["trousseau"], {"active": True})

    def test_notifications(self):
        """Vérifie les jetons de la pile de notifications : largeur, marge, écart, plafond, durée, icône, intérieur,
        lignes de corps."""
        self.assertEqual(self.out["notifications"], {"largeur": 340, "marge": 8, "ecart": 8, "plafond": 5,
                                                     "duree": 5000, "icone": 36, "interieur": 12, "lignes": 3, "reprise": 1000})

    def test_jetons_du_niveau(self):
        """Vérifie les cinq jetons du niveau sonore de la page Son (L2-66) : plancher en dB, retombée, opacité de la
        bande, durée de présence d'une application et opacité d'une application coupée."""
        son = self.out["son"]
        for cle, valeur in (("niveauPlancherDb", -60), ("niveauRetombee", 1000), ("niveauOpacite", 0.26),
                            ("presence", 500), ("appliCoupeeOpacite", 0.45)):
            with self.subTest(cle=cle):
                self.assertEqual(son[cle], valeur)

    def test_cloche_et_panneau(self):
        """Vérifie les jetons de la pastille de la cloche et du panneau des notifications (L2-67)."""
        self.assertEqual(self.out["cloche"], {"hauteur": 13, "corps": 9.5, "interieur": 3, "boule": 8,
                                              "pastilleX": 9, "pastilleY": -5, "bouleX": 10, "bouleY": -2})
        self.assertEqual(self.out["panneau"], {"largeur": 364, "hauteurMin": 320, "lignes": 2, "cascade": 60})

    def test_tierce(self):
        """Vérifie les jetons de l'ombre d'une image tierce (L2-15) : noir à 45 %, 1 px vers le bas, flou de 1,5 px."""
        self.assertEqual(self.out["tierce"], {"ombre": "#73000000", "ombreY": 1, "ombreFlou": 1.5})

    def test_raccourcis(self):
        """Vérifie les jetons de l'aide-mémoire des raccourcis (L2-28), émis en camelCase sous raccourcis."""
        self.assertEqual(self.out["raccourcis"], {
            "margeVerticale": 18, "margeHorizontale": 22, "ecartColonnes": 32, "ligne": 26, "colonnes": 4,
            "capuchonHauteur": 20, "capuchonLargeurMin": 22, "capuchonMarge": 6, "glyphe": 11})

    def test_calque_raccourcis(self):
        """Vérifie que le calque dunei-raccourcis reçoit sa règle de verre dans hyprland-layers.lua (L2-28)."""
        texte = (ROOT / "generated" / "hyprland-layers.lua").read_text(encoding="utf-8")
        self.assertIn("dunei-raccourcis", texte)

    def test_accent_discret(self):
        """Vérifie que l'accent discret émis de chaque thème est celui du modèle, au format `#rrggbb`."""
        for fam, mom in themes(self.data):
            with self.subTest(famille=fam, moment=mom):
                attendu = resolve(theme_data(self.data, fam, mom), 55.0)["accent_discret"]
                self.assertEqual(self.out["themes"][fam][mom]["color"]["accentDiscret"], to_hex(attendu))

    def test_bureaux_virtuels(self):
        self.assertEqual(self.out["bureauxVirtuels"], {"nombre": 4})

    def test_verre(self):
        """E2 est opaque la nuit (1,0) et translucide le jour (0,85) ; E3 est à 0,60 aux deux moments (D103) ; la
        presqu'île suit E3 la nuit et monte à 0,82 le jour (D137) ; la colonne des réglages est opaque la nuit et à
        0,90 le jour (D136)."""
        attendu = {"nuit": {"e2": 1.0, "e3": 0.60, "presquile": 0.60, "sidebar": 1.0},
                   "jour": {"e2": 0.85, "e3": 0.60, "presquile": 0.82, "sidebar": 0.90}}
        for f in self.out["themes"].values():
            for moment, t in f.items():
                self.assertEqual(t["glass"], attendu[moment], moment)

    def test_filet_du_verre(self):
        """glassLine est text-primary à glass_line_opacity : foncé le jour, clair la nuit, translucide (D103)."""
        alpha = f"#{round(self.data['surface_material']['glass_line_opacity'] * 255):02x}"
        for f in self.out["themes"].values():
            for t in f.values():
                self.assertEqual(t["material"]["glassLine"], alpha + t["color"]["textPrimary"][1:])

    def test_ombre_des_fenetres_et_profondeur_du_creux(self):
        """La matière expose la portée et le décalage de l'ombre des fenêtres, et la profondeur du creux (jetons)."""
        for f in self.out["themes"].values():
            for t in f.values():
                self.assertEqual(t["material"]["shadowBlur"], self.data["window"]["shadow"]["range"])
                self.assertEqual(t["material"]["shadowOffsetY"], self.data["window"]["shadow"]["offset_y"])
                self.assertEqual(t["material"]["insetDepth"], self.data["surface_material"]["inset_shadow_depth"])

    def test_creux_du_champ(self):
        """Le creux du champ existe au jour comme à la nuit, avec une ombre intérieure noire à 22 %."""
        for f, m in themes(self.data):
            t = self.out["themes"][f][m]
            self.assertTrue(t["elevation"]["field"]["insetShadow"])
            self.assertEqual(t["material"]["insetShadow"], "#38000000")

    def test_trois_themes(self):
        """Vérifie les deux familles, leurs moments (la thématisée sans jour, retiré par D102) et le défaut."""
        self.assertEqual({f: set(t) for f, t in self.out["themes"].items()},
                         {"thematisee": {"nuit"}, "dominante": {"nuit", "jour"}})
        self.assertEqual(self.out["defaut"], {"famille": "thematisee", "moment": "nuit"})

    @staticmethod
    def luminance(hexa: str) -> float:
        """Luminance relative WCAG d'une couleur `#rrggbb`. Entrée : hexa. Sortie : flottant dans [0, 1]."""
        r, g, b = (int(hexa[i:i + 2], 16) / 255 for i in (1, 3, 5))
        lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in (r, g, b)]
        return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]

    def test_bureau_fond_egal_au_fond_hyprland(self):
        """Le fond du bureau émis égale, en hex, le `background_color` de Hyprland pour la teinte 55."""
        rgba = re.search(r'background_color = "rgba\(([0-9a-f]{6})ff\)"', emit_hyprland(self.model))[1]
        self.assertEqual(self.out["bureau"]["fond"], "#" + rgba)

    def test_bureau_cles(self):
        """Les huit clés existent, les couleurs sont en `#rrggbb`, le seuil est dans ]0, 1[, les survols s'inversent, et
        la hauteur de la barre (qui fixe la bande du fond), le dossier et le namespace du calque valent ce que le fond
        d'écran attend (ce dernier n'est lu que dans tokens.toml, l'émetteur de la coque ne l'expose pas)."""
        b = self.out["bureau"]
        self.assertEqual(list(b), ["fond", "texteClair", "texteClairSurvol", "texteFonce", "texteFonceSurvol", "seuil", "logo",
                                   "dossier"])
        self.assertEqual(self.out["layout"]["systemBarHeight"], 28)
        self.assertEqual(b["dossier"], "Documents/Images/Wallpapers")
        self.assertEqual(self.data["bureau"]["namespace"], "dunei-fond")
        for k in ("fond", "texteClair", "texteClairSurvol", "texteFonce", "texteFonceSurvol"):
            self.assertRegex(b[k], r"^#[0-9a-f]{6}$")
        self.assertTrue(0 < b["seuil"] < 1)
        self.assertLess(self.luminance(b["texteClairSurvol"]), self.luminance(b["texteClair"]))
        self.assertGreater(self.luminance(b["texteFonceSurvol"]), self.luminance(b["texteFonce"]))

    def test_pastilles_hors_moment(self):
        """Vérifie que les pastilles sont au premier niveau, que le glyphe est le fond de base de la nuit
        thématisée et qu'aucune branche de couleur ne porte de variante de survol ou de pression."""
        self.assertEqual(self.out["pastilles"]["glyph"], self.nuit["color"]["surfaceBase"])
        for f in self.out["themes"].values():
            for t in f.values():
                self.assertFalse([k for k in t["color"] if k.endswith(("Hover", "Pressed"))])

    def test_knob(self):
        """Vérifie le knob blanc au jour et, dans chaque thème, son désactivé distinct du repos."""
        self.assertEqual(self.out["themes"]["dominante"]["jour"]["color"]["knob"], "#ffffff")
        for f in self.out["themes"].values():
            for t in f.values():
                self.assertEqual(t["knob"]["rest"], t["color"]["knob"])
            for t in f.values():
                self.assertNotEqual(t["knob"]["disabled"], t["knob"]["rest"])

    def test_controles_blancs(self):
        """Vérifie la branche controls : à la nuit, ni contour, ni piste éteinte propre, ni ombre (la nuit ne change
        pas à l'écran) ; au jour, le contour au rôle de la bordure de la case, la piste éteinte au rôle control-off,
        une ombre translucide ; et les états du rôle controlOff dans chaque thème."""
        for f, m in themes(self.data):
            t = self.out["themes"][f][m]
            with self.subTest(famille=f, moment=m):
                if m == "nuit":
                    self.assertEqual(t["controls"], {"outline": None, "offTrack": False, "shadow": None,
                                                     "shadowBlur": t["controls"]["shadowBlur"],
                                                     "shadowOffsetY": t["controls"]["shadowOffsetY"]})
                else:
                    self.assertEqual(t["controls"]["outline"], t["color"]["borderDefault"])
                    self.assertTrue(t["controls"]["offTrack"])
                    self.assertRegex(t["controls"]["shadow"], r"^#[0-9a-f]{8}$")
                self.assertEqual(t["states"]["controlOff"]["none"]["rest"]["fill"], t["color"]["controlOff"])

    def test_piste_jour_translucide(self):
        """Vérifie que, le jour, la piste éteinte est text-primary translucide (#222222) : 0,16 au repos et désactivée,
        0,21 au survol, 0,24 à la pression, dans color.controlOff comme dans states.controlOff.none ; les sélections
        à l'accent restent opaques (L2-97)."""
        t = self.out["themes"]["dominante"]["jour"]
        self.assertEqual(t["color"]["controlOff"], "#29222222")
        none = t["states"]["controlOff"]["none"]
        self.assertEqual([none[k]["fill"] for k in ("rest", "hover", "pressed", "disabled")],
                         ["#29222222", "#36222222", "#3d222222", "#29222222"])
        self.assertEqual(none["rest"]["text"], t["color"]["textPrimary"])
        for sel in ("active", "inactive", "activeMuted"):
            with self.subTest(selection=sel):
                self.assertRegex(t["states"]["controlOff"][sel]["rest"]["fill"], r"^#[0-9a-f]{6}$")

    def test_piste_nuit_inchangee(self):
        """Vérifie que la nuit, dans chaque famille, la piste éteinte et tous ses états restent opaques (L2-97)."""
        for f, m in themes(self.data):
            if m != "nuit":
                continue
            t = self.out["themes"][f][m]
            with self.subTest(famille=f):
                self.assertRegex(t["color"]["controlOff"], r"^#[0-9a-f]{6}$")
                for etat in t["states"]["controlOff"]["none"].values():
                    self.assertRegex(etat["fill"], r"^#[0-9a-f]{6}$")

    def test_roles_en_srgb(self):
        c, m = self.nuit["color"], self.model
        self.assertEqual(c["surfaceRaised"], to_hex(m["roles"]["surface-raised"]))
        self.assertEqual(c["accent"], to_hex(m["accent"]))
        self.assertEqual(c["onAccent"], to_hex(m["on_accent"]))
        self.assertEqual(c["info"], to_hex(m["semantic"]["info"]))

    def test_materiau_argb(self):
        self.assertEqual(self.nuit["material"]["edgeLight"], "#14ffffff")
        self.assertTrue(self.nuit["render"]["scrim"].startswith("#8c"))

    def test_liseres_physiques(self):
        self.assertEqual(list(self.nuit["render"]), ["scrim", "neverAnimateBlurRadius", "hairlinePhysical"])
        self.assertIs(self.nuit["render"]["hairlinePhysical"], self.data["scaling"]["hairlines_in_physical_pixels"])

    def test_elevation(self):
        e = self.nuit["elevation"]
        self.assertIsNone(e["e1"]["sheenTop"])
        fill = self.model["elevation"]["e2"]
        self.assertEqual(e["e2"]["sheenTop"], to_hex(oklch(fill.l + 0.020, fill.c, fill.h, self.data["theme"]["chroma_ceiling"])))

    def test_tailles_inchangees(self):
        o = self.out
        self.assertEqual(o["space"]["panelPadding"], 12)
        self.assertEqual(o["radius"]["control"], 6)
        self.assertEqual(o["density"]["compact"]["controlHeight"], 24)
        self.assertEqual(o["typo"]["weightMedium"], 550)

    def test_cotes_des_controles(self):
        """Vérifie que les cotes des contrôles (case, radio, interrupteur, curseur, jauge, onglets, pastilles,
        compteur, bascule) passent en camelCase dans density."""
        d = self.out["density"]["comfortable"]
        self.assertEqual({k: d[k] for k in ("checkSize", "switchWidth", "switchHeight", "switchThumb", "sliderTrack",
                                             "sliderHandle", "sliderWidth", "fieldWidth", "radioDot", "sliderBar",
                                             "segmentInset", "sliderBarIcon", "pastille", "stepperWidth",
                                             "toggleSize")},
                         {"checkSize": 16, "switchWidth": 38, "switchHeight": 22, "switchThumb": 18,
                          "sliderTrack": 4, "sliderHandle": 20, "sliderWidth": 160, "fieldWidth": 200,
                          "radioDot": 6, "sliderBar": 22, "segmentInset": 2, "sliderBarIcon": 14, "pastille": 12,
                          "stepperWidth": 16, "toggleSize": 40})
        c = self.out["density"]["compact"]
        self.assertEqual({k: c[k] for k in ("switchWidth", "switchHeight", "switchThumb", "sliderHandle", "sliderWidth",
                                             "radioDot", "sliderBar", "segmentInset", "sliderBarIcon", "pastille",
                                             "stepperWidth", "toggleSize")},
                         {"switchWidth": 32, "switchHeight": 18, "switchThumb": 14, "sliderHandle": 18,
                          "sliderWidth": 140, "radioDot": 6, "sliderBar": 18, "segmentInset": 2, "sliderBarIcon": 12,
                          "pastille": 12, "stepperWidth": 14, "toggleSize": 36})
        self.assertEqual(self.out["density"]["compact"]["fieldWidth"], 180)

    def test_states_complet(self):
        """Vérifie la présence des 64 combinaisons, chacune avec un fond et un texte."""
        for r in ("surfaceWindow", "surfacePanel", "surfaceRaised", "controlRaised"):
            for s in ("none", "active", "inactive", "activeMuted"):
                for i in ("rest", "hover", "pressed", "disabled"):
                    with self.subTest(r=r, s=s, i=i):
                        self.assertEqual(set(self.nuit["states"][r][s][i]), {"fill", "text"})

    def test_control_raised(self):
        """Vérifie que le rôle des contrôles sur E3 est l'échelon 4 de la rampe, un cran au-dessus de surfaceRaised."""
        m = self.model
        self.assertEqual(self.nuit["color"]["controlRaised"], to_hex(m["ramp"][4]))
        self.assertEqual(self.nuit["states"]["controlRaised"]["none"]["rest"]["fill"], to_hex(m["ramp"][4]))
        self.assertGreater(m["roles"]["control-raised"].l, m["roles"]["surface-raised"].l)

    def test_control_raised_texte(self):
        """Vérifie que le texte des contrôles posés sur E3 est text-emphasis et atteint la cible APCA du corps de
        texte (Lc 90) sur controlRaised au repos, au survol et à la pression, sélection inactive comprise, à
        chaque teinte des instantanés. text-primary n'y atteignait que Lc 88,1."""
        cible, hexa = self.data["meta"]["contrast_target_body"], lambda h: from_srgb255(*bytes.fromhex(h[1:]))
        for hue in GOLDEN_HUES:
            m = resolve(self.data, float(hue))
            for f, mo in themes(self.data):
                st = json.loads(emit(m))["themes"][f][mo]["states"]["controlRaised"]
                emph = to_hex(resolve(theme_data(self.data, f, mo), float(hue))["roles"]["text-emphasis"])
                for s in ("none", "inactive"):
                    for i in ("rest", "hover", "pressed"):
                        with self.subTest(hue=hue, theme=(f, mo), s=s, i=i):
                            c = st[s][i]
                            self.assertEqual(c["text"], emph)
                            self.assertGreaterEqual(abs(apca_lc(hexa(c["text"]), hexa(c["fill"]))), cible)
        # Les autres rôles gardent text-primary.
        self.assertEqual(self.nuit["states"]["surfaceRaised"]["none"]["rest"]["text"],
                         to_hex(self.model["roles"]["text-primary"]))

    def test_states_valeurs(self):
        """Vérifie les règles de la bible sur la teinte 55 et le rôle surfacePanel."""
        m, ce = self.model, self.data["theme"]["chroma_ceiling"]
        st, panel, acc = self.nuit["states"]["surfacePanel"], m["roles"]["surface-panel"], m["accent"]
        txt = to_hex(m["roles"]["text-primary"])
        self.assertEqual(st["none"]["rest"]["fill"], to_hex(panel))
        self.assertEqual(st["none"]["hover"]["fill"], to_hex(oklch(panel.l + 0.04, panel.c, panel.h, ce)))
        self.assertEqual(st["active"]["rest"], {"fill": to_hex(acc), "text": to_hex(m["on_accent"])})
        self.assertEqual(st["active"]["pressed"]["fill"], to_hex(oklch(acc.l - 0.03, acc.c, acc.h, ce)))
        self.assertEqual(st["activeMuted"]["rest"]["fill"], to_hex(oklch(acc.l, 0, acc.h, ce)))
        self.assertEqual(st["inactive"]["rest"], {"fill": to_hex(m["ramp"][4]), "text": txt})
        self.assertEqual(st["none"]["disabled"]["fill"], to_hex(oklch(panel.l, panel.c * 0.15, panel.h, ce)))
        self.assertEqual(st["active"]["disabled"]["fill"],
                         to_hex(oklch(acc.l + (panel.l - acc.l) * 0.55, acc.c * 0.15, acc.h, ce)))

    def test_accent_muet_du_jour(self):
        """Vérifie que, au jour, l'accent sans chroma du modificateur inactive prend la luminosité de
        states.container_inactive.fill_lightness, dans la gamme claire, et qu'il reste gris ; à la nuit, il garde
        celle de l'accent (test_states_valeurs)."""
        cible = theme_data(self.data, "dominante", "jour")["states"]["container_inactive"]["fill_lightness"]
        for f in [f for f, m in themes(self.data) if m == "jour"]:
            m = resolve(theme_data(self.data, f, "jour"), 55.0)
            acc, ce = m["accent"], self.data["theme"]["chroma_ceiling"]
            with self.subTest(famille=f):
                self.assertGreater(cible, acc.l)
                self.assertEqual(self.out["themes"][f]["jour"]["states"]["surfacePanel"]["activeMuted"]["rest"]["fill"],
                                 to_hex(oklch(cible, 0, acc.h, ce)))

    def test_semantiques_pastilles(self):
        """Vérifie les variantes de survol et de pression d'error, warning et success, propres aux pastilles de
        fenêtre : la luminosité monte ou descend des écarts de la section pastilles (et non de ceux des états), en
        OKLCH, chroma et teinte inchangés ; les trois teintes d'une même pastille restent distinctes."""
        p = self.data["pastilles"]
        for k in ("error", "warning", "success"):
            s, c = self.model["semantic"][k], self.out["pastilles"]
            with self.subTest(teinte=k):
                for suffixe, dl in (("Hover", p["hover_lightness_delta"]), ("Pressed", p["pressed_lightness_delta"])):
                    self.assertEqual(c[f"{k}{suffixe}"], to_hex(Oklch(round(s.l + dl, 3), s.c, s.h)))
                self.assertEqual(len({c[k], c[f"{k}Hover"], c[f"{k}Pressed"]}), 3)
        self.assertGreater(p["hover_lightness_delta"], self.data["states"]["hover"]["lightness_delta"])
        self.assertLess(p["pressed_lightness_delta"], self.data["states"]["pressed"]["lightness_delta"])

    def test_glyphes_des_pastilles_lisibles(self):
        """Vérifie, à chaque teinte de référence, que le glyphe des pastilles (color.surfaceBase) garde un contraste
        d'au moins 3:1, celui demandé à un élément graphique, sur chaque teinte au repos, survolée et pressée."""

        def luminance(hexa: str) -> float:
            """Luminance relative WCAG d'une couleur #rrggbb. Entrée : hexa. Sortie : réel de 0 à 1.
            Erreurs : ValueError sur une chaîne mal formée. Dépendances : aucune."""
            lin = [(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4)
                   for v in (int(hexa[i:i + 2], 16) / 255 for i in (1, 3, 5))]
            return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]

        for hue in GOLDEN_HUES:
            sortie = json.loads(emit(resolve(self.data, float(hue))))
            c = sortie["pastilles"]
            fond = luminance(sortie["themes"]["thematisee"]["nuit"]["color"]["surfaceBase"])
            for k in ("error", "warning", "success"):
                for suffixe in ("", "Hover", "Pressed"):
                    with self.subTest(teinte=hue, couleur=k + suffixe):
                        self.assertGreaterEqual((luminance(c[k + suffixe]) + 0.05) / (fond + 0.05), 3)

    def test_focus(self):
        """Vérifie l'anneau de focus : couleurs, épaisseur et décalages."""
        a = self.model["accent_standalone"]
        self.assertEqual(self.nuit["focus"], {
            "color": to_hex(a), "colorMuted": to_hex(oklch(a.l, 0, a.h, self.data["theme"]["chroma_ceiling"])),
            "width": 2, "offset": 2, "rowOffset": -1})

    def test_couleurs_valides(self):
        motif = re.compile(r"^#([0-9a-f]{2})?[0-9a-f]{6}$")

        def chaines(v):
            """Parcourt récursivement un JSON et rend ses chaînes."""
            if isinstance(v, str):
                yield v
            elif isinstance(v, dict):
                for x in v.values():
                    yield from chaines(x)
            elif isinstance(v, list):
                for x in v:
                    yield from chaines(x)

        for hue in GOLDEN_HUES:
            texte = emit(resolve(self.data, float(hue)))
            for s in chaines(json.loads(texte)):
                if s.startswith("#"):
                    with self.subTest(hue=hue, valeur=s):
                        self.assertRegex(s, motif)


if __name__ == "__main__":
    unittest.main()
