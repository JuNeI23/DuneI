"""Module QML Galerie — logique pure de la galerie de fonds (galerie.js, fichiers.js), puis module Galerie monté dans
une fenêtre d'essai, éprouvés par IPC dans un vrai Quickshell sous la plateforme offscreen (aucune fenêtre à l'écran).

Ignoré sans session Wayland ou sans Quickshell, comme les essais de la presqu'île.
"""

import json
import os
import subprocess
import time
import unittest
from pathlib import Path
from urllib.parse import unquote

from tests.test_coque_theme import DELAI, QS, ROOT, EssaiCoque

ESSAI = ROOT / "coque" / "Galerie" / "essai"


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class GalerieIpc(EssaiCoque):
    """Base des tests qui pilotent la coque d'essai de la galerie par IPC (plateforme offscreen, rien à l'écran)."""

    essai = ESSAI
    teintes = (55,)
    environnement = {"QT_QPA_PLATFORM": "offscreen"}

    def setUp(self):
        super().setUp()
        self.installer(55)
        self.lancer(self.dir)
        self.attendre("Theme : chargé, teinte 55")

    def appeler(self, *commande) -> str:
        """Appelle une fonction IPC de la cible « galerie-essai » et rend sa valeur de retour, sans espaces de fin.

        Entrée : commande — fonction puis arguments (convertis en texte, booléens en true/false).
        Sortie : texte retourné. Erreurs : CalledProcessError si l'appel échoue. Dépendances : qs, lancer.
        """
        args = [str(a).lower() if isinstance(a, bool) else str(a) for a in commande]
        sortie = subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "galerie-essai", *args],
                                check=True, capture_output=True, text=True, timeout=DELAI)
        return sortie.stdout.strip()

    def json(self, *commande):
        """Comme appeler, mais décode le JSON rendu. Sortie : valeur Python. Erreurs : celles de appeler et json."""
        return json.loads(self.appeler(*commande))


class LogiqueTest(GalerieIpc, unittest.TestCase):
    """Les fonctions pures de galerie.js et de fichiers.js."""

    def test_borner(self):
        self.assertEqual(self.json("borner", 5, 3), 2)
        self.assertEqual(self.json("borner", -1, 3), 0)
        self.assertEqual(self.json("borner", 0, 0), -1)

    def test_borner_apres_retrait(self):
        """Une image retirée du dossier pendant l'ouverture : l'index sorti des bornes y revient."""
        self.assertEqual(self.json("borner", 3, 3), 2)

    def test_deplacer_sans_boucle(self):
        self.assertEqual(self.json("deplacer", 0, -1, 4), 0)
        self.assertEqual(self.json("deplacer", 3, 1, 4), 3)
        self.assertEqual(self.json("deplacer", 1, 1, 4), 2)

    def test_initial(self):
        chemins = "\n".join(["/a.jpg", "/b.jpg", "/c.jpg"])
        self.assertEqual(self.json("initial", chemins, "/b.jpg"), 1)
        self.assertEqual(self.json("initial", chemins, "/absent.jpg"), 0)
        self.assertEqual(self.json("initial", "", "/b.jpg"), -1)

    def test_cran_molette(self):
        self.assertEqual(self.json("cran", 0, 120, 120), {"pas": 1, "reste": 0})
        self.assertEqual(self.json("cran", 0, -240, 120)["pas"], -2)

    def test_cran_accumule(self):
        self.assertEqual(self.json("cran", 0, 50, 120), {"pas": 0, "reste": 50})
        self.assertEqual(self.json("cran", 50, 80, 120), {"pas": 1, "reste": 10})

    def test_identique(self):
        self.assertEqual(self.appeler("identique", "/a.jpg", "/a.jpg"), "true")
        self.assertEqual(self.appeler("identique", "/a.jpg", "/b.jpg"), "false")
        self.assertEqual(self.appeler("identique", "", ""), "false")

    def test_filtres(self):
        filtres = self.json("filtres")
        for f in ("jpg", "jpeg", "png", "gif", "bmp", "webp", "tif", "tiff"):
            self.assertIn("*." + f, filtres)
            self.assertIn("*." + f.upper(), filtres)
        self.assertNotIn("*.avif", filtres)

    def test_url_caracteres(self):
        """Espace, « # » et « ? » sont encodés : la vignette s'affiche, le chemin n'est pas tronqué."""
        self.assertEqual(self.appeler("url", "/a b/#c?.jpg"), "file:///a%20b/%23c%3F.jpg")

    def test_developper(self):
        self.assertEqual(self.appeler("developper", "~/x", "/home/n"), "/home/n/x")
        self.assertEqual(self.appeler("developper", "/abs/x", "/home/n"), "/abs/x")

    def test_cle_vignette(self):
        """La chaîne hachée en nom de miniature : version, nom seul, date tronquée à la seconde, octets, dimensions."""
        self.assertEqual(self.appeler("cle", "a #b?.jpg", 1765000000700, 12345, 320, 180),
                         "v1|a #b?.jpg|1765000000|12345|320x180")

    def test_dossier_cache(self):
        """XDG_CACHE_HOME absolu, sinon ~/.cache ; une valeur relative est ignorée, comme le veut la norme XDG."""
        self.assertEqual(self.appeler("dossiercache", "/x/cache", "/home/n"), "/x/cache/dunei/vignettes")
        for xdg in ("", "relatif"):
            self.assertEqual(self.appeler("dossiercache", xdg, "/home/n"), "/home/n/.cache/dunei/vignettes")


# Images du dossier d'essai, dans l'ordre attendu du tri par nom : trois JPEG (dont un nom à espace, « # » et « ? »),
# un JPEG corrompu, un PNG ; le fichier texte doit être écarté par les filtres.
IMAGES = ["a #b?.jpg", "b.jpg", "c.jpg", "casse.jpg", "d.png"]
CASSE = "casse.jpg"
TEXTE = "notes.txt"

# Seuils de la recette de la première ouverture (L2-60). Une image dure 16,7 ms à 60 Hz ; la cession (céder l'ancien
# contenu et monter le nouveau module) s'exécute dans l'une d'elles, avec les ressorts et la synchronisation de la scène :
# elle doit en laisser au moins la moitié, d'où 8 ms (mesurée à 1 ou 2 ms à la deuxième ouverture, 16 à 19 ms à la
# première avant correction). Une image ne doit pas dépasser deux périodes (33 ms) : au-delà, au moins une image est
# perdue, ce qui se voit dans un fondu ou un étirement.
SEUIL_CESSION = 8
SEUIL_IMAGE = 33


class GalerieDossier(GalerieIpc):
    """Base des tests sur un dossier d'images temporaire, le fond actuel étant sa deuxième image."""

    def setUp(self):
        EssaiCoque.setUp(self)
        from PIL import Image
        self.images = Path(self.tmp.name) / "images"
        self.images.mkdir()
        for n, nom in enumerate(IMAGES):
            if nom == CASSE:
                (self.images / nom).write_bytes(b"pas une image")
            else:
                Image.new("RGB", (320, 180), (40 * n, 90, 200 - 40 * n)).save(self.images / nom)
        (self.images / TEXTE).write_text("rien", encoding="utf-8")
        self.chemins = [str(self.images / nom) for nom in IMAGES]
        self.installer(55)
        self.preparer()
        # Le fond actuel est la deuxième image : la galerie doit s'ouvrir dessus.
        (self.dir / "bureau.json").write_text(json.dumps({"origine": "fond", "fond": "#676590",
                                                          "image": self.chemins[1]}), encoding="utf-8")
        # Un échec dans setUp saute tearDown : la coque d'essai doit tout de même être arrêtée.
        self.addCleanup(self.arreter)
        self.lancer(self.dir)
        self.attendre("Theme : chargé, teinte 55")
        self.sonder(lambda: self.appeler("actuel") == self.chemins[1], "fond actuel lu")
        self.jetons = {n: self.json("jeton", n) for n in ("largeur", "hauteur", "coupe", "echelle", "voile",
                                                           "delai", "pas", "tenue")}

    def preparer(self) -> None:
        """Dernière occasion de poser un fichier dans le dossier surveillé avant le lancement ; ne fait rien ici.

        Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : aucune.
        """

    def sonder(self, condition, quoi: str):
        """Attend qu'une condition devienne vraie, en la réévaluant toutes les 50 ms.

        Entrées : condition — fonction sans argument rendant une valeur vraie une fois atteinte ; quoi — description
        pour le message d'échec. Sortie : la dernière valeur de la condition.
        Erreurs : échec du test si le délai DELAI expire, avec le journal. Dépendances : time.
        """
        fin = time.monotonic() + DELAI
        while time.monotonic() < fin:
            valeur = condition()
            if valeur:
                return valeur
            time.sleep(0.05)
        self.fail(f"{quoi} : délai dépassé\n{self.journal()}")


class ModuleTest(GalerieDossier, unittest.TestCase):
    """Le module Galerie monté dans la fenêtre d'essai (plateforme offscreen) sur un dossier temporaire."""

    def etat(self) -> dict:
        """Photographie de la galerie d'essai (voir etat dans coque/Galerie/essai/shell.qml)."""
        return self.json("etat")

    def monter(self, dossier: Path | str | None = None) -> dict:
        """Monte une galerie neuve sur un dossier et attend la fin de sa lecture.

        Entrée : dossier, le dossier d'essai par défaut. Sortie : l'état une fois le dossier lu.
        Erreurs : échec du test si le dossier n'est jamais lu. Dépendances : appeler, sonder.
        """
        self.appeler("monter", str(dossier or self.images))
        return self.sonder(lambda: (e := self.etat())["lu"] and e, "dossier lu")

    def touches(self, nom: str, fois: int = 1) -> None:
        """Envoie une touche à la galerie, plusieurs fois. Entrées : nom (voir touche dans l'essai) ; fois."""
        for _ in range(fois):
            self.appeler("touche", nom)

    def delegue(self, etat: dict, i: int) -> dict | None:
        """Le délégué d'index i parmi les délégués créés de l'état, ou None. Dépendances : aucune."""
        return next((d for d in etat["delegues"] if d["i"] == i), None)

    def test_liste_filtree(self):
        e = self.monter()
        self.assertEqual(e["chemins"], self.chemins)
        self.assertEqual(e["nombre"], len(IMAGES))
        j = self.jetons
        marge, ecart = self.json("presquile", "marge"), self.json("presquile", "ecart")
        self.assertEqual(e["largeur"], 2 * marge + 3 * j["largeur"] + 2 * j["coupe"] + 4 * ecart)
        self.assertGreaterEqual((e["hauteur"] - j["hauteur"] * j["echelle"]) / 2, 0)

    def test_ouvre_sur_actuel(self):
        self.assertEqual(self.monter()["index"], 1)

    def relief(self, choisi: int) -> None:
        """Vérifie le relief une fois les ressorts posés : la sélection grandie sans voile, les autres voilées.

        Entrée : choisi, index attendu de la sélection. Sortie : aucune. Erreurs : échec du test sinon.
        Dépendances : sonder, etat, jetons.
        """
        j = self.jetons

        def pose():
            e = self.etat()
            return all(abs(d["echelle"] - (j["echelle"] if d["i"] == choisi else 1)) < 1e-3
                       and abs(d["voile"] - (0 if d["i"] == choisi else j["voile"])) < 1e-3
                       for d in e["delegues"]) and e

        e = self.sonder(pose, f"relief posé sur {choisi}")
        self.assertEqual(e["index"], choisi)
        self.assertIsNotNone(self.delegue(e, choisi))
        self.assertGreaterEqual(len(e["delegues"]), 3)

    def bande_suit_le_ressort(self, e: dict) -> None:
        """Vérifie que chaque emplacement est réellement là où le ressort de la bande le place : marge + i × pas −
        defilement, pas = largeur + écart. Entrée : e, une photographie. Erreurs : échec du test sinon."""
        pas = self.jetons["largeur"] + self.json("presquile", "ecart")
        marge = self.json("presquile", "marge")
        for d in e["delegues"]:
            self.assertAlmostEqual(d["x"], marge + d["i"] * pas - e["defilement"], delta=0.5, msg=(d, e["defilement"]))

    def test_position_reelle(self):
        """Recette : la première flèche faisait sauter la bande. Le dossier se lit de façon asynchrone ; à l'ouverture,
        puis à chaque relevé pendant le premier glissement, la position réelle de la bande est celle du ressort : la
        vue ne reprend jamais la main sur sa position, et la bande ne peut donc pas sauter."""
        e = self.monter()
        self.assertEqual(e["index"], 1)
        self.assertGreaterEqual(len(e["delegues"]), 3)
        self.bande_suit_le_ressort(e)
        time.sleep(0.3)
        self.bande_suit_le_ressort(self.etat())
        self.touches("Droite")
        releves = 0
        while (e := self.etat())["glisse"] or releves == 0:
            self.bande_suit_le_ressort(e)
            releves += 1
        self.bande_suit_le_ressort(e)
        self.assertGreater(releves, 2)

    def test_relief(self):
        self.monter()
        self.relief(1)
        self.touches("Droite")
        self.relief(2)

    def test_fleches_et_bouts(self):
        self.monter()
        self.touches("Droite", 10)
        self.assertEqual(self.etat()["index"], len(IMAGES) - 1)
        self.touches("Gauche", 10)
        self.assertEqual(self.etat()["index"], 0)
        self.assertIsNone(self.etat()["fini"])

    def test_molette_et_pave(self):
        self.monter()
        # Un cran de molette vers le bas (angleDelta.y de −120) : la vignette suivante.
        self.appeler("molette", 0, -120, False)
        self.assertEqual(self.etat()["index"], 2)
        # Pavé tactile : trois demi-tranches font une tranche et demie, donc un seul pas.
        for _ in range(3):
            self.appeler("molette", 0, -self.jetons["pas"] / 2, True)
        self.assertEqual(self.etat()["index"], 3)

    def test_molette_reelle_deux_axes(self):
        """Vrais QWheelEvent remis à la fenêtre : un cran vertical puis un cran horizontal avancent chacun d'un pas."""
        self.monter()
        self.appeler("molettereelle", 0, -120)
        self.sonder(lambda: self.etat()["index"] == 2, "cran vertical")
        self.appeler("molettereelle", -120, 0)
        self.sonder(lambda: self.etat()["index"] == 3, "cran horizontal")

    def test_clics_reels(self):
        """Vrais clics par la fenêtre, sous la zone de molette : une coupée se sélectionne, une entière se valide."""
        self.monter()
        self.appeler("cliquerreel", 3)
        self.sonder(lambda: self.etat()["index"] == 3, "coupée sélectionnée")
        self.assertIsNone(self.etat()["fini"])
        # Le délégué 4 n'est créé qu'une fois la bande glissée, et ne reçoit le clic qu'une fois entré dans la partie
        # visible : on attend la fin du glissement avant de cliquer.
        self.sonder(lambda: not (e := self.etat())["glisse"] and self.delegue(e, 4), "bande posée, délégué 4 créé")
        self.appeler("cliquerreel", 4)
        self.sonder(lambda: self.etat()["fini"] == self.chemins[4], "entière validée")

    def test_entree(self):
        # Entrée choisit aussitôt (signal choisi) ; fini ne part qu'après l'effacement et la tenue.
        self.monter()
        self.touches("Entree")
        e = self.etat()
        self.assertEqual((e["choisi"], e["fini"]), (self.chemins[1], None))
        self.sonder(lambda: self.etat()["fini"] == self.chemins[1], "fin après la tenue")

    def test_validation_tenue(self):
        """Validation mise en valeur : choisi, puis effacement des autres vignettes, puis fini après galerie.tenue ; aucune
        touche, molette ni clic n'agit entre-temps."""
        self.monter()
        self.touches("Entree")
        # Pendant la tenue : flèches, molette, clics sur une coupée et sur une entière, Échap. Rien ne change.
        self.touches("Droite", 2)
        self.touches("Gauche")
        self.appeler("molette", 0, -240, False)
        self.appeler("cliquer", 3)
        self.appeler("cliquer", 2)
        self.touches("Echap")
        e = self.etat()
        self.assertEqual((e["index"], e["choisie"], e["choisi"], e["fini"]), (1, 1, self.chemins[1], None))
        e = self.sonder(lambda: (e := self.etat())["fini"] is not None and e, "fin après la tenue")
        self.assertEqual(e["fini"], self.chemins[1])
        # Ordre : choisi, puis effacement fini (un fondu de plusieurs images, pas un saut), puis fini après la tenue.
        self.assertGreater(e["effaceApres"] - e["choisiApres"], 50, e)
        self.assertGreaterEqual(e["finiApres"] - e["effaceApres"], self.jetons["tenue"] - 5, e)
        self.assertLessEqual(e["finiApres"] - e["effaceApres"], self.jetons["tenue"] + 300, e)
        # La choisie reste seule, nette et en relief ; les autres sont effacées.
        for d in e["delegues"]:
            with self.subTest(vignette=d["i"]):
                self.assertEqual(d["presence"], 1 if d["i"] == 1 else 0)
        self.assertAlmostEqual(self.delegue(e, 1)["voile"], 0, places=3)

    def test_validation_voisine(self):
        """Un clic sur une vignette entière voisine : elle prend le relief, sans que la bande ne glisse, et reste seule."""
        self.monter()
        self.appeler("cliquer", 2)
        j = self.jetons
        e = self.sonder(lambda: (e := self.etat())["fini"] is not None and e, "fin après la tenue")
        self.assertEqual((e["index"], e["choisie"], e["fini"]), (1, 2, self.chemins[2]))
        choisie = self.delegue(e, 2)
        self.assertAlmostEqual(choisie["echelle"], j["echelle"], places=3)
        self.assertAlmostEqual(choisie["voile"], 0, places=3)
        self.assertEqual([d["i"] for d in e["delegues"] if d["presence"] > 0], [2])

    def test_clic_coupee(self):
        self.monter()
        self.appeler("cliquer", 3)
        e = self.etat()
        self.assertEqual(e["index"], 3)
        self.assertIsNone(e["fini"])

    def test_clic_entiere(self):
        self.monter()
        self.appeler("cliquer", 2)
        self.assertEqual(self.etat()["choisi"], self.chemins[2])
        self.sonder(lambda: self.etat()["fini"] == self.chemins[2], "fin après la tenue")

    def test_echap(self):
        # L'abandon referme aussitôt, sans choix, sans effacement ni tenue.
        self.monter()
        self.touches("Echap")
        e = self.etat()
        self.assertEqual((e["fini"], e["choisi"], e["choisie"], e["effacement"]), ("", None, -1, 1))

    def test_delai(self):
        delai = self.jetons["delai"]
        self.monter()
        e = self.sonder(lambda: (e := self.etat())["fini"] is not None and e, "abandon au délai")
        self.assertEqual(e["fini"], "")
        self.assertGreaterEqual(e["finiApres"], delai)
        self.assertLessEqual(e["finiApres"], delai + 300)
        # Une flèche peu avant l'échéance la repousse d'un délai entier.
        self.monter()
        time.sleep((delai - 500) / 1000)
        self.touches("Droite")
        self.assertIsNone(self.etat()["fini"])
        e = self.sonder(lambda: (e := self.etat())["fini"] is not None and e, "abandon au délai repoussé")
        self.assertGreaterEqual(e["finiApres"], 2 * delai - 500)

    def test_vignette_illisible(self):
        self.monter()
        self.touches("Droite", 2)
        casse = IMAGES.index(CASSE)
        e = self.sonder(lambda: (e := self.etat())["index"] == casse
                        and (self.delegue(e, casse) or {}).get("statut") == "erreur" and e, "vignette en erreur")
        self.assertIsNotNone(self.delegue(e, casse))
        self.touches("Droite")
        self.assertEqual(self.etat()["index"], casse + 1)

    def test_dossier_vide(self):
        vide = Path(self.tmp.name) / "vide"
        vide.mkdir()
        for dossier in (vide, Path(self.tmp.name) / "absent"):
            with self.subTest(dossier=dossier.name):
                e = self.monter(dossier)
                self.assertTrue(e["vide"])
                self.assertEqual(e["message"], "Aucune image dans ~/Documents/Images/Wallpapers")
                self.touches("Echap")
                self.assertEqual(self.etat()["fini"], "")

    def fabriquer_miniatures(self) -> Path:
        """Pose une date à fraction de seconde (x,7 s) sur chaque image, puis lance le vrai dunei-vignettes sur le
        dossier d'essai, aux dimensions des jetons multipliées par la densité.
        Entrées : aucune. Sortie : le dossier du cache. Erreurs : échec du test si le script échoue.
        Dépendances : os.utime, subprocess, config/bin/dunei-vignettes."""
        for n, nom in enumerate(IMAGES):
            t = 1_765_000_000_700_000_000 + n * 1_000_000_000
            os.utime(self.images / nom, ns=(t, t))
        cache = Path(self.tmp.name) / "cache"
        r = subprocess.run([str(ROOT / "config" / "bin" / "dunei-vignettes"), str(self.images), str(cache),
                            *self.taille_miniature()], capture_output=True, text=True, timeout=DELAI)
        self.assertEqual(r.returncode, 0, r.stderr)
        return cache

    def taille_miniature(self) -> tuple[str, str]:
        """Dimensions des miniatures, en texte : les jetons multipliés par la densité de galerie.js (2)."""
        return str(2 * self.jetons["largeur"]), str(2 * self.jetons["hauteur"])

    def sources(self, cache: Path) -> dict:
        """Monte la galerie sur un cache et attend la fin du chargement de chaque vignette créée.
        Entrée : cache, le dossier du cache. Sortie : {nom de l'image: (statut, source)} des délégués créés.
        La source est rendue décodée (« file:///chemin »), car Qt l'affiche ainsi, l'espace en clair.
        Erreurs : échec du test si une vignette reste en attente. Dépendances : appeler, monter, sonder."""
        self.appeler("cache", str(cache))
        self.monter()
        e = self.sonder(lambda: (e := self.etat())["delegues"] and all(d["statut"] != "attente" for d in e["delegues"])
                        and e, "vignettes chargées")
        return {IMAGES[d["i"]]: (d["statut"], unquote(d["source"])) for d in e["delegues"]}

    def test_miniatures_lues(self):
        """Chaque vignette lisible vient du cache, celle de « a #b?.jpg » comprise : la clé de la coque et celle du
        script coïncident, date à fraction de seconde comprise. L'image illisible, sans miniature, reste en erreur."""
        from tests.test_dunei_vignettes import charger_script
        cache = self.fabriquer_miniatures()
        cle = charger_script().cle
        vues = self.sources(cache)
        self.assertGreaterEqual(len(vues), 3, vues)
        for nom, (statut, source) in vues.items():
            with self.subTest(image=nom):
                if nom == CASSE:
                    self.assertEqual(statut, "erreur")
                    continue
                info = (self.images / nom).stat()
                attendue = cache / cle(nom, info.st_mtime, info.st_size, *map(int, self.taille_miniature()))
                self.assertTrue(attendue.exists())
                self.assertEqual((statut, source), ("pret", f"file://{attendue}"))

    def test_repli_original(self):
        """Cache vide : chaque vignette lisible se replie sur son image d'origine ; l'image illisible reste en erreur."""
        cache = Path(self.tmp.name) / "cache-vide"
        cache.mkdir()
        for nom, (statut, source) in self.sources(cache).items():
            with self.subTest(image=nom):
                attendu = ("erreur" if nom == CASSE else "pret", f"file://{self.images / nom}")
                self.assertEqual((statut, source), attendu)

    def test_image_remplacee(self):
        """Une image réécrite sous le même nom après le passage du script ne montre jamais l'ancienne miniature."""
        from PIL import Image
        cache = self.fabriquer_miniatures()
        Image.new("RGB", (320, 180), (250, 250, 0)).save(self.images / "b.jpg")
        vues = self.sources(cache)
        self.assertEqual(vues["b.jpg"], ("pret", f"file://{self.images / 'b.jpg'}"))
        self.assertTrue(vues["c.jpg"][1].startswith(f"file://{cache}/"), vues)


class ValidationReduiteTest(GalerieDossier, unittest.TestCase):
    """Validation en mouvement réduit : le relief de la choisie se pose aussitôt, seul l'effacement reste un fondu."""

    def preparer(self):
        (self.dir / "mouvement.json").write_text('{"reduit": true}')

    def test_validation_reduite(self):
        self.appeler("monter", str(self.images))
        self.sonder(lambda: self.json("etat")["lu"], "dossier lu")
        self.appeler("cliquer", 2)
        e = self.json("etat")
        self.assertEqual(e["choisi"], self.chemins[2])
        self.assertAlmostEqual(next(d for d in e["delegues"] if d["i"] == 2)["echelle"], self.jetons["echelle"], places=3)
        e = self.sonder(lambda: (e := self.json("etat"))["fini"] is not None and e, "fin après la tenue")
        self.assertEqual(e["fini"], self.chemins[2])
        # Le fondu réduit est court, mais reste un fondu de plusieurs images.
        self.assertGreater(e["effaceApres"] - e["choisiApres"], 30, e)
        self.assertGreaterEqual(e["finiApres"] - e["effaceApres"], self.jetons["tenue"] - 5, e)


class OuvreuseTest(GalerieDossier, unittest.TestCase):
    """L'ouvreuse de la coque d'essai, sur deux presqu'îles d'essai (écrans « A » et « B », sans fenêtre), pilotée par
    sa vraie cible IPC « galerie » ; dunei-fond est remplacé par un script qui consigne ses arguments, et l'écran actif
    comme le plein écran sont simulés par des propriétés d'essai."""

    def setUp(self):
        super().setUp()
        self.consigne = Path(self.tmp.name) / "fond.log"
        self.script = self.ecrire_script(0)
        self.regler()

    def ecrire_script(self, code: int) -> Path:
        """Écrit le faux dunei-fond : une ligne par appel, le nombre d'arguments puis chacun, séparés par des tabulations.

        Entrée : code, code de sortie du script. Sortie : chemin du script, exécutable.
        Erreurs : OSError si l'écriture échoue. Dépendances : consigne.
        """
        script = Path(self.tmp.name) / f"fond-{code}.sh"
        script.write_text("#!/bin/sh\n{ printf '%s' \"$#\"; for a in \"$@\"; do printf '\\t%s' \"$a\"; done; "
                          f"printf '\\n'; }} >> '{self.consigne}'\nexit {code}\n", encoding="utf-8")
        script.chmod(0o755)
        return script

    def regler(self, actif: str = "B", plein: bool = False) -> None:
        """Règle l'ouvreuse d'essai. Entrées : actif, nom de l'écran actif ; plein, plein écran simulé.
        Sortie : aucune. Erreurs : celles de appeler. Dépendances : appeler, script, images."""
        self.appeler("regler", actif, plein, str(self.script), str(self.images))

    def basculer(self) -> None:
        """Appelle basculer() par la vraie cible IPC « galerie » de la coque d'essai. Erreurs : CalledProcessError."""
        subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "galerie", "basculer"],
                       check=True, capture_output=True, text=True, timeout=DELAI)

    def ouvreuse(self) -> dict:
        """Photographie de l'ouvreuse (voir etatOuvreuse dans coque/Galerie/essai/shell.qml)."""
        return self.json("etatOuvreuse")

    def module(self, e: dict, nom: str) -> dict:
        """La presqu'île d'essai d'un écran dans une photographie. Sortie : {nom, module, phase}."""
        return next(p for p in e["presquiles"] if p["nom"] == nom)

    def attendre_module(self, nom: str, module: str) -> dict:
        """Attend qu'une presqu'île porte un module au repos (et, pour la galerie, son dossier lu).

        Entrées : nom, l'écran ; module, « galerie » ou « bureaux ». Sortie : la photographie.
        Erreurs : échec du test au délai dépassé. Dépendances : ouvreuse, sonder.
        """
        def pret():
            e = self.ouvreuse()
            p = self.module(e, nom)
            return p["module"] == module and p["phase"] == "repos" and (module != "galerie" or e["lu"]) and e
        return self.sonder(pret, f"{module} au repos sur {nom}")

    def appels(self) -> list[list[str]]:
        """Appels consignés par le faux dunei-fond. Sortie : [[nombre d'arguments, arguments…], …]."""
        if not self.consigne.exists():
            return []
        return [ligne.split("\t") for ligne in self.consigne.read_text(encoding="utf-8").splitlines()]

    def test_basculer(self):
        self.basculer()
        e = self.attendre_module("B", "galerie")
        self.assertTrue(e["ouvert"])
        self.assertEqual(e["cible"], "B")
        self.assertEqual(self.module(e, "A")["module"], "bureaux")
        self.assertEqual(e["popover"], "ouvreuse")
        self.basculer()
        e = self.attendre_module("B", "bureaux")
        self.assertFalse(e["ouvert"])
        self.assertIsNone(e["popover"])
        self.sonder(lambda: self.ouvreuse()["galeries"] == 0, "galerie détruite")

    def test_remplacement_sans_saut(self):
        """Spécification du sélecteur d'émojis (L2-72) : une ouvreuse de module qui s'ouvre sur la presqu'île d'une autre
        la remplace d'un seul changement de module, sans passer par les bureaux, dans un sens comme dans l'autre ; la
        remplacée se retrouve fermée et hors du registre Overlays."""
        self.basculer()
        self.attendre_module("B", "galerie")
        debut = len(self.json("modules"))
        self.appeler("basculerAutre")
        self.attendre_module("B", "autre")
        e = self.ouvreuse()
        self.assertEqual((e["ouvert"], e["autre"], e["popover"]), (False, True, "module"))
        self.assertEqual(self.json("modules")[debut:], [{"nom": "B", "module": "autre"}])
        self.sonder(lambda: self.ouvreuse()["galeries"] == 0, "galerie remplacée détruite")
        debut = len(self.json("modules"))
        self.basculer()
        e = self.attendre_module("B", "galerie")
        self.assertEqual((e["ouvert"], e["autre"], e["popover"]), (True, False, "ouvreuse"))
        self.assertEqual(self.json("modules")[debut:], [{"nom": "B", "module": "galerie"}])

    def test_basculer_deux_fois(self):
        """SUPER + W pressé deux fois pendant l'étirement : retour aux bureaux depuis l'état courant, sans orphelin."""
        self.basculer()
        time.sleep(0.05)
        self.basculer()
        e = self.attendre_module("B", "bureaux")
        self.assertFalse(e["ouvert"])
        self.assertIsNone(e["popover"])
        self.sonder(lambda: self.ouvreuse()["galeries"] == 0, "aucune galerie orpheline")

    def test_plein_ecran_pendant_l_ouverture(self):
        # Un plein écran qui commence recouvre la presqu'île : la galerie se ferme et rend le clavier et la presqu'île.
        self.basculer()
        self.attendre_module("B", "galerie")
        self.regler(plein=True)
        # Lu aussitôt : plus tard, le délai d'abandon aurait refermé la galerie de toute façon.
        e = self.ouvreuse()
        self.assertEqual((e["ouvert"], e["cible"], e["popover"]), (False, None, None))
        self.attendre_module("B", "bureaux")

    def test_plein_ecran(self):
        self.regler(plein=True)
        self.basculer()
        time.sleep(0.5)
        e = self.ouvreuse()
        self.assertFalse(e["ouvert"])
        self.assertIsNone(e["popover"])
        self.assertEqual([(p["module"], p["phase"]) for p in e["presquiles"]], [("bureaux", "repos")] * 2)

    def test_popover_ferme(self):
        self.appeler("popover", True)
        self.assertEqual(self.ouvreuse()["popover"], "autre")
        self.basculer()
        e = self.attendre_module("B", "galerie")
        self.assertEqual(e["popover"], "ouvreuse")
        self.assertFalse(e["popoverOuvert"])
        self.appeler("popover", True)
        e = self.attendre_module("B", "bureaux")
        self.assertFalse(e["ouvert"])
        self.assertEqual(e["popover"], "autre")

    def valider(self, i: int) -> dict:
        """Ouvre la galerie sur B, valide l'image d'index i, et attend le retour aux bureaux.
        Sortie : la photographie finale. Dépendances : basculer, attendre_module, appeler."""
        self.basculer()
        self.attendre_module("B", "galerie")
        self.appeler("validerOuvreuse", i)
        return self.attendre_module("B", "bureaux")

    def test_valider(self):
        e = self.valider(2)
        self.assertFalse(e["ouvert"])
        self.sonder(lambda: self.appels(), "dunei-fond appelé")
        time.sleep(0.3)
        self.assertEqual(self.appels(), [["1", self.chemins[2]]])

    def test_valider_ordre(self):
        """dunei-fond est appelé dès le choix, galerie encore ouverte ; la fermeture suit l'effacement et la tenue."""
        self.basculer()
        self.attendre_module("B", "galerie")
        self.appeler("validerOuvreuse", 2)
        self.sonder(lambda: self.appels(), "dunei-fond appelé")
        e = self.ouvreuse()
        self.assertTrue(e["ouvert"])
        self.assertEqual(e["tFin"], 0)
        e = self.sonder(lambda: (e := self.ouvreuse())["tFin"] > 0 and e, "fermeture")
        self.assertGreater(e["tChoisi"], 0)
        self.assertGreater(e["tEfface"], e["tChoisi"])
        self.assertGreaterEqual(e["tFin"] - e["tEfface"], self.jetons["tenue"] - 5, e)
        self.assertEqual(self.appels(), [["1", self.chemins[2]]])

    def test_valider_nom_special(self):
        """Un nom à espace, « # » et « ? » arrive intact, en un seul argument."""
        self.valider(0)
        self.sonder(lambda: self.appels(), "dunei-fond appelé")
        self.assertEqual(self.appels(), [["1", self.chemins[0]]])
        self.assertTrue(self.chemins[0].endswith("a #b?.jpg"))

    def test_valider_actuel(self):
        self.valider(1)
        time.sleep(0.5)
        self.assertEqual(self.appels(), [])

    def test_echec_journalise(self):
        self.script = self.ecrire_script(2)
        self.regler()
        self.valider(2)
        self.attendre("galerie : fond-2.sh a échoué (2)")
        self.assertEqual(self.appels(), [["1", self.chemins[2]]])

    def test_ecran_retire(self):
        """L'écran de la galerie débranché pendant l'ouverture : l'ouvreuse revient à l'état fermé, et rouvre ailleurs."""
        self.basculer()
        self.attendre_module("B", "galerie")
        self.appeler("retirer", "B")
        e = self.sonder(lambda: (e := self.ouvreuse())["galeries"] == 0 and e, "galerie détruite avec son écran")
        self.assertFalse(e["ouvert"])
        self.assertIsNone(e["cible"])
        self.assertIsNone(e["popover"])
        self.assertEqual([p["nom"] for p in e["presquiles"]], ["A"])
        self.regler(actif="A")
        self.basculer()
        self.assertEqual(self.attendre_module("A", "galerie")["cible"], "A")

    def test_delai_depuis_entree(self):
        """Le délai d'abandon repart quand la galerie apparaît (phase « entree »), et non à sa création."""
        delai = self.jetons["delai"]
        self.basculer()
        e = self.sonder(lambda: (e := self.ouvreuse())["tFin"] > 0 and e, "abandon au délai")
        self.assertGreater(e["tEntree"], 0)
        self.assertGreaterEqual(e["tFin"] - e["tEntree"], delai - 50)
        self.assertEqual(self.appels(), [])

    def relever(self) -> dict:
        """Ouvre la galerie par la vraie cible IPC et rend le relevé image par image de cette ouverture, une fois la
        presqu'île au repos (voir releve dans coque/Galerie/essai/shell.qml).

        Entrées : aucune. Sortie : {actif, cession, images [{t, dt, phase, op, y, h}]}.
        Erreurs : échec du test au délai dépassé. Dépendances : basculer, attendre_module, sonder, json.
        """
        self.basculer()
        self.attendre_module("B", "galerie")
        return self.sonder(lambda: (r := self.json("releve"))["actif"] is False and r, "relevé de l'ouverture")

    def verifier_ouverture(self, r: dict, quelle: str) -> None:
        """Contrôle une ouverture relevée : cession brève, aucune image longue, ancien contenu immobile verticalement.

        Entrées : r, le relevé (voir relever) ; quelle, « première » ou « deuxième », pour les messages.
        Sortie : aucune. Erreurs : échec du test, avec les valeurs mesurées. Dépendances : SEUIL_CESSION, SEUIL_IMAGE.
        """
        images = r["images"]
        self.assertTrue(images, f"{quelle} ouverture : aucune image relevée")
        self.assertGreaterEqual(r["cession"], 0, f"{quelle} ouverture : cession non relevée")
        self.assertLessEqual(r["cession"], SEUIL_CESSION, f"{quelle} ouverture : cession de {r['cession']} ms")
        longues = [(i["phase"], i["dt"]) for i in images[1:] if i["dt"] > SEUIL_IMAGE]
        self.assertEqual(longues, [], f"{quelle} ouverture : images de plus de {SEUIL_IMAGE} ms")
        positions = [i["y"] for i in images if i["y"] is not None]
        self.assertTrue(positions, f"{quelle} ouverture : ancien contenu non relevé")
        self.assertLess(max(positions) - min(positions), 0.01,
                        f"{quelle} ouverture : l'ancien contenu bouge verticalement de {min(positions)} à {max(positions)}")
        self.assertTrue(any(i["phase"] == "forme" and i["y"] is not None for i in images),
                        f"{quelle} ouverture : ancien contenu jamais relevé pendant l'étirement")

    def test_premiere_ouverture(self):
        """Recette de L2-60 : à froid, la première ouverture est aussi fluide que la deuxième. La cession (céder l'ancien
        contenu et monter la galerie, dans une seule image) tient sous SEUIL_CESSION, aucune image ne dépasse
        SEUIL_IMAGE, et l'ancien contenu garde sa position verticale pendant toute sa sortie, étirement compris."""
        premiere = self.relever()
        self.basculer()
        self.attendre_module("B", "bureaux")
        deuxieme = self.relever()
        self.verifier_ouverture(premiere, "première")
        self.verifier_ouverture(deuxieme, "deuxième")

    def test_surface_constante(self):
        """Recette 4 de L2-60 : la surface d'une presqu'île ne change jamais de taille. Hyprland étire l'ancien tampon
        dans la nouvelle taille d'une surface de calque pendant une à trois images : le changement de hauteur à l'arrêt
        des ressorts, après la fermeture, faisait « rebondir » l'encoche, et l'agrandissement de la première ouverture
        coûtait deux images. Dès le démarrage, chaque presqu'île réserve la hauteur du module de la galerie (mesurée
        par l'ouvreuse) ; de la première ouverture à 1,5 s après la deuxième fermeture, aucune hauteur réservée ne
        change, et la presqu'île en mouvement ne dépasse jamais cette réserve."""
        avant = self.json("tailles")
        self.assertGreater(avant["hauteurModule"], self.json("jeton", "hauteur"),
                           "la hauteur du module de la galerie n'est pas mesurée")
        self.assertEqual(avant["actuelles"], {"A": avant["hauteurModule"], "B": avant["hauteurModule"]})
        for _ in range(2):
            self.relever()
            self.basculer()
            self.attendre_module("B", "bureaux")
        time.sleep(1.5)
        apres = self.json("tailles")
        self.assertEqual(apres["tailles"][len(avant["tailles"]):], [],
                         "une hauteur réservée a changé pendant les ouvertures et fermetures")
        self.assertEqual(apres["actuelles"], avant["actuelles"])


class VignettesOuvreuseTest(GalerieDossier, unittest.TestCase):
    """L'ouvreuse fait fabriquer les miniatures (L2-63) : dunei-vignettes est remplacé, par DUNEI_ESSAI_VIGNETTES, par
    un script qui consigne le début de chaque exécution avec ses arguments, dort une seconde, puis consigne sa fin."""

    def preparer(self):
        self.consigne = Path(self.tmp.name) / "vignettes.log"
        script = Path(self.tmp.name) / "vignettes.sh"
        script.write_text("#!/bin/sh\n{ printf 'debut'; for a in \"$@\"; do printf '\\t%s' \"$a\"; done; "
                          f"printf '\\n'; }} >> '{self.consigne}'\nsleep 1\necho fin >> '{self.consigne}'\n",
                          encoding="utf-8")
        script.chmod(0o755)
        self.environnement = {**self.environnement, "DUNEI_ESSAI_VIGNETTES": str(script)}

    def lignes(self) -> list[list[str]]:
        """Lignes consignées par le faux générateur. Sortie : [["debut", arguments…] ou ["fin"], …]."""
        if not self.consigne.exists():
            return []
        return [ligne.split("\t") for ligne in self.consigne.read_text(encoding="utf-8").splitlines()]

    def debuts(self) -> int:
        """Nombre d'exécutions commencées. Dépendances : lignes."""
        return sum(1 for ligne in self.lignes() if ligne[0] == "debut")

    def attendre_fins(self, n: int) -> None:
        """Attend la fin de n exécutions. Erreurs : échec du test au délai dépassé. Dépendances : lignes, sonder."""
        self.sonder(lambda: sum(1 for ligne in self.lignes() if ligne == ["fin"]) >= n, f"{n} exécutions finies")

    def basculer(self) -> None:
        """Appelle basculer() par la vraie cible IPC « galerie ». Erreurs : CalledProcessError."""
        subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "galerie", "basculer"],
                       check=True, capture_output=True, text=True, timeout=DELAI)

    def test_vignettes_au_demarrage(self):
        """Sans aucune ouverture, une exécution part au démarrage, sur le dossier et le cache de la session, aux
        dimensions des jetons multipliées par la densité."""
        self.sonder(lambda: self.debuts() >= 1, "exécution au démarrage")
        home = os.environ["HOME"]
        dossier = self.appeler("developper", self.json("jeton", "dossier"), home)
        cache = self.appeler("dossiercache", os.environ.get("XDG_CACHE_HOME", ""), home)
        self.assertEqual(self.lignes()[0], ["debut", dossier, cache, str(2 * self.jetons["largeur"]),
                                            str(2 * self.jetons["hauteur"])])

    def test_vignettes_a_l_ouverture(self):
        self.attendre_fins(1)
        self.appeler("regler", "B", False, "/bin/true", str(self.images))
        self.basculer()
        self.sonder(lambda: self.debuts() == 2, "exécution à l'ouverture")

    def test_vignettes_une_a_la_fois(self):
        """Ouvrir, fermer et rouvrir pendant une exécution n'en lance pas une seconde."""
        self.attendre_fins(1)
        self.appeler("regler", "B", False, "/bin/true", str(self.images))
        self.basculer()
        self.sonder(lambda: self.debuts() == 2, "exécution à l'ouverture")
        self.basculer()
        self.basculer()
        self.attendre_fins(2)
        time.sleep(0.3)
        self.assertEqual(self.debuts(), 2, self.lignes())
