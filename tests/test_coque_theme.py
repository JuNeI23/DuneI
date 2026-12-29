"""Singleton QML Theme — chargement, surveillance et repli, éprouvés dans un vrai Quickshell sans fenêtre.

Ignoré sans session Wayland ou sans Quickshell (contrôle de GitHub) : la coque d'essai doit tourner pour de
bon, car c'est le comportement de FileView face au disque qui est vérifié.
"""

import json
import os
import shutil
import signal
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ESSAI = ROOT / "coque" / "Theme" / "essai"
QS = shutil.which("qs")
DELAI = 10.0


def generer(sortie: Path, teinte: int | None = None) -> None:
    """Génère les fichiers de la coque dans un dossier de brouillon.

    Entrées : sortie — dossier de destination ; teinte — teinte simulée des tokens, ou None pour ne générer
              que le mouvement.
    Sortie : aucune ; écrit coque-tokens.json (avec la teinte) ou motion.json dans sortie.
    Erreurs : CalledProcessError si un générateur échoue.
    Dépendances : generate_tokens.py, generate_motion.py.
    """
    cmd = ["generate_motion.py", "--out", str(sortie)] if teinte is None else \
        ["generate_tokens.py", "--out", str(sortie), "--hue", str(teinte)]
    subprocess.run(["python3", *cmd], cwd=ROOT, check=True, capture_output=True)


class EssaiCoque:
    """Harnais d'une coque d'essai : tokens générés, lancement sans fenêtre, IPC et lecture du journal.

    Classe à mêler à unittest.TestCase ; elle n'est pas un test elle-même, pour qu'un autre module de tests
    l'importe sans rejouer ces tests-ci. Attributs de classe : essai — dossier de la coque d'essai lancée ;
    teintes — teintes de référence générées une fois pour la classe ; environnement — variables ajoutées à
    celles du test au lancement de la coque (QT_QPA_PLATFORM=offscreen pour une coque qui ouvre une fenêtre) ; une
    valeur None retire la variable de l'environnement de la coque ; groupe — vrai, la coque est lancée dans son propre
    groupe de processus, tué en entier à l'arrêt, pour qu'aucun processus qu'elle lance (faux binaire) ne lui survive.
    """

    essai = ESSAI
    teintes = (55, 200, 265)
    environnement = {}
    groupe = False

    @classmethod
    def setUpClass(cls):
        cls.gen = tempfile.TemporaryDirectory()
        base = Path(cls.gen.name)
        for teinte in cls.teintes:
            generer(base / str(teinte), teinte)
        generer(base / "motion")

    @classmethod
    def tearDownClass(cls):
        cls.gen.cleanup()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name) / "dunei"
        self.dir.mkdir()
        self.log = Path(self.tmp.name) / "qs.log"
        self.proc = None

    def tearDown(self):
        self.arreter()
        self.tmp.cleanup()

    def arreter(self) -> None:
        """Arrête la coque d'essai si elle tourne et attend sa fin.

        Entrées : aucune. Sortie : aucune ; self.proc reste lisible. Erreurs : TimeoutExpired si elle ne se termine pas.
        Dépendances : lancer ; os.killpg quand la classe lance la coque dans son propre groupe (groupe).
        """
        if self.proc and self.groupe:
            try:
                os.killpg(self.proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        if self.proc and self.proc.poll() is None:
            self.proc.kill()
        if self.proc:
            self.proc.wait(timeout=DELAI)

    def tokens(self, teinte: int) -> Path:
        """Chemin des tokens générés pour une teinte de référence.

        Entrée : teinte — 55, 200 ou 265.
        Sortie : chemin de coque-tokens.json dans le dossier de génération de la classe.
        Erreurs : aucune. Dépendances : setUpClass.
        """
        return Path(self.gen.name) / str(teinte) / "coque-tokens.json"

    def installer(self, teinte: int) -> None:
        """Pose les tokens d'une teinte, le mouvement et le shader du matériau dans le dossier surveillé, avant le lancement.

        Entrée : teinte. Sortie : aucune. Erreurs : OSError si la copie échoue.
        Dépendances : tokens, generated/materiau.frag.qsb (make shaders).
        """
        shutil.copy(self.tokens(teinte), self.dir / "coque-tokens.json")
        shutil.copy(Path(self.gen.name) / "motion" / "motion.json", self.dir / "motion.json")
        shutil.copy(ROOT / "generated" / "materiau.frag.qsb", self.dir / "materiau.frag.qsb")

    def remplacer(self, teinte: int) -> None:
        """Remplace les tokens par renommage, comme la copie atomique de deploy.py.

        Entrée : teinte. Sortie : aucune. Erreurs : OSError si la copie échoue. Dépendances : tokens.
        """
        temp = self.dir / ".coque-tokens.json.tmp"
        shutil.copy(self.tokens(teinte), temp)
        os.replace(temp, self.dir / "coque-tokens.json")

    def vue(self, teinte: int, famille: str | None = None, moment: str | None = None) -> dict:
        """Vue d'un thème des tokens générés, telle que Theme.tokens l'expose.

        Entrées : teinte — 55, 200 ou 265 ; famille, moment — le thème voulu, ou None pour celui du défaut
                  déclaré par les tokens.
        Sortie : dictionnaire des clés partagées du fichier (sans themes) et de la branche themes[famille][moment].
        Erreurs : KeyError si le thème n'existe pas ; OSError ou JSONDecodeError si le fichier manque.
        Dépendances : tokens.
        """
        fichier = json.loads(self.tokens(teinte).read_text(encoding="utf-8"))
        defaut = fichier["defaut"]
        branche = fichier.pop("themes")[famille or defaut["famille"]][moment or defaut["moment"]]
        return {**fichier, **branche}

    def choisir(self, famille: str, moment: str) -> None:
        """Écrit le choix du thème comme la commande dunei-theme : fichier temporaire, puis renommage.

        Entrées : famille, moment — valeurs écrites telles quelles, même inconnues.
        Sortie : aucune ; theme.json remplacé d'un coup dans le dossier surveillé.
        Erreurs : OSError si l'écriture échoue. Dépendances : aucune.
        """
        fd, temp = tempfile.mkstemp(dir=self.dir, prefix=".theme.json.")
        with os.fdopen(fd, "w", encoding="utf-8") as sortie:
            json.dump({"famille": famille, "moment": moment}, sortie)
        os.replace(temp, self.dir / "theme.json")

    def ipc(self, *commande: str) -> None:
        """Appelle une fonction IPC de la coque d'essai.

        Entrée : commande — nom de la fonction suivi de ses arguments.
        Sortie : aucune ; la coque journalise l'effet, voir le shell.qml de la coque d'essai.
        Erreurs : CalledProcessError si l'appel IPC échoue. Dépendances : qs, lancer.
        """
        subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "essai", *commande],
                       check=True, capture_output=True, timeout=DELAI)

    def lancer(self, dossier: Path) -> None:
        """Démarre la coque d'essai, journal redirigé dans un fichier.

        Entrée : dossier — valeur de DUNEI_TOKENS_DIR, et de DUNEI_ETAT_DIR : l'état persistant qu'une coque d'essai
        écrirait (mémoire des réseaux vus facturés) reste dans ce dossier, jamais dans l'état de la session.
        Sortie : aucune ; self.proc tient le processus, tué par tearDown. Une coque déjà lancée est arrêtée d'abord :
        une boucle de sous-tests qui échoue en cours d'itération n'en laisse aucune derrière elle.
        Erreurs : OSError si qs ne démarre pas. Dépendances : arreter, qs, dossier essai et environnement de la classe.
        """
        self.arreter()
        env = {**os.environ, **self.environnement, "DUNEI_TOKENS_DIR": str(dossier), "DUNEI_ETAT_DIR": str(dossier),
               "NO_COLOR": "1"}
        env = {cle: valeur for cle, valeur in env.items() if valeur is not None}
        with self.log.open("w") as sortie:
            self.proc = subprocess.Popen([QS, "-p", str(self.essai)], env=env, stdout=sortie,
                                         stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                                         start_new_session=self.groupe)

    def journal(self) -> str:
        """Contenu actuel du journal de la coque d'essai.

        Entrées : aucune. Sortie : texte du journal. Erreurs : aucune. Dépendances : lancer.
        """
        return self.log.read_text(encoding="utf-8", errors="replace")

    def decoder(self, appeler, essais: int = 3, attente: float = 0.5):
        """Décode la réponse JSON d'un appel IPC de la coque d'essai, sans laisser passer une réponse vide.

        Rôle : quand la fonction QML appelée lève une exception, « qs ipc call » rend une ligne vide avec le code 0
        et l'erreur ne paraît qu'au journal de la coque, parfois après la réponse ; json.loads échouerait alors sur
        « Expecting value » sans dire pourquoi. Une erreur est une ligne du journal, écrite depuis le premier appel,
        qui contient « Error » (TypeError, ReferenceError…). Après une réponse illisible, le journal est guetté au plus
        attente secondes : une erreur qui y paraît fait échouer le test en la citant. Sinon l'appel est rejoué, au
        plus essais fois en tout ; une réponse lisible qui suit une réponse illisible fait encore échouer le test si
        une erreur a paru entre-temps. Sans erreur, l'échec final cite la réponse brute. Limites : une erreur dont la
        ligne ne contient pas « Error », ou qui paraît après la dernière réponse illisible et son attente, n'est pas
        vue ; une erreur étrangère à l'appel, écrite pendant ce guet, le fait échouer aussi.
        Entrées : appeler — fonction sans argument qui fait l'appel IPC et rend sa sortie standard ; essais — nombre
        d'appels permis, 1 pour un appel qui agit sur la coque et ne doit pas être rejoué ; attente — guet borné du
        journal après une réponse illisible, en secondes.
        Sortie : la réponse décodée. Erreurs : échec du test, avec l'erreur, ou la réponse brute et le journal ;
        celles d'appeler. Dépendances : journal.
        """
        debut = len(self.journal())
        erreurs = lambda: "\n".join(l for l in self.journal()[debut:].splitlines() if "Error" in l)
        for essai in range(essais):
            brut = appeler()
            try:
                reponse = json.loads(brut)
            except json.JSONDecodeError:
                fin = time.monotonic() + attente
                while not erreurs() and time.monotonic() < fin:
                    time.sleep(0.02)
                if erreurs():
                    self.fail(f"réponse IPC illisible {brut!r}, erreur de la coque d'essai :\n{erreurs()}")
                continue
            if essai and erreurs():
                self.fail(f"réponse IPC lisible à l'appel {essai + 1} seulement, après une erreur de la coque "
                          f"d'essai :\n{erreurs()}")
            return reponse
        self.fail(f"réponse IPC illisible après {essais} appel(s) : {brut!r}\n{self.journal()[-2000:]}")

    def attendre(self, texte: str, fois: int = 1) -> None:
        """Attend qu'un texte apparaisse un nombre de fois donné dans le journal.

        Entrées : texte cherché ; fois — nombre d'occurrences attendu.
        Sortie : aucune.
        Erreurs : échec du test si le délai expire ou si la coque s'arrête, avec le journal en message.
        Dépendances : journal.
        """
        fin = time.monotonic() + DELAI
        while time.monotonic() < fin:
            if self.journal().count(texte) >= fois:
                return
            self.assertIsNone(self.proc.poll(), f"la coque d'essai s'est arrêtée :\n{self.journal()}")
            time.sleep(0.05)
        self.fail(f"« {texte} » attendu {fois} fois :\n{self.journal()}")


class DecoderTest(unittest.TestCase):
    """EssaiCoque.decoder sur un journal et des réponses simulés, sans coque : une erreur tardive n'est jamais masquée.

    Le journal simulé reçoit une ligne d'erreur à un instant donné, ou au moment d'un appel choisi.
    """

    decoder = EssaiCoque.decoder

    def setUp(self):
        self.texte, self.tardive, self.appels = "essai : prêt\n", None, []

    def journal(self) -> str:
        """Journal simulé : le texte écrit, et la ligne tardive une fois son instant passé.

        Entrées : aucune. Sortie : texte du journal. Erreurs : aucune. Dépendances : time.monotonic.
        """
        instant, ligne = self.tardive or (0, "")
        return self.texte + (ligne if time.monotonic() >= instant else "")

    def appeler(self, *reponses: str):
        """Fabrique un appel IPC simulé qui rend tour à tour les réponses données.

        Entrées : reponses — sorties standard successives. Sortie : fonction sans argument qui note son appel dans
        self.appels et rend la réponse suivante. Erreurs : IndexError au-delà des réponses. Dépendances : aucune.
        """
        return lambda: self.appels.append(1) or reponses[len(self.appels) - 1]

    def test_erreur_tardive_avant_rejeu(self):
        # L'erreur paraît au journal 0,2 s après la réponse vide : le guet l'attend au lieu de rejouer l'appel.
        appeler = self.appeler("", '{"a": 1}')
        self.tardive = (time.monotonic() + 0.2, "file:///shell.qml:3: TypeError: x is undefined\n")
        with self.assertRaisesRegex(self.failureException, "TypeError"):
            self.decoder(appeler)
        self.assertEqual(len(self.appels), 1)

    def test_erreur_parue_pendant_le_rejeu(self):
        # L'erreur ne paraît qu'au rejeu, après le guet : la réponse lisible qui suit ne la masque pas.
        def appeler():
            self.appels.append(1)
            if len(self.appels) == 1:
                return ""
            self.texte += "file:///shell.qml:3: ReferenceError: y is not defined\n"
            return '{"a": 1}'
        with self.assertRaisesRegex(self.failureException, "ReferenceError"):
            self.decoder(appeler, attente=0.05)

    def test_reponse_vide_sans_erreur(self):
        # Sans erreur au journal, la réponse vide est rejouée et la réponse lisible rendue, après un guet borné.
        debut = time.monotonic()
        self.assertEqual(self.decoder(self.appeler("", '{"a": 1}')), {"a": 1})
        self.assertLess(time.monotonic() - debut, 1.0)


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class CoqueThemeTest(EssaiCoque, unittest.TestCase):
    """Lance la coque d'essai du Theme sur un dossier de tokens temporaire et lit son journal."""

    def test_chargement(self):
        self.installer(55)
        self.lancer(self.dir)
        self.attendre("Theme : chargé, teinte 55")
        # Theme.ready ne passe à vrai qu'une fois les raccourcis de groupe (Theme.color…) réévalués.
        self.attendre("essai : prêt true, couleurs définies")

    def test_jetons_selecteur(self):
        """Vérifie que les jetons lus par Theme portent la section selecteur entière (L2-79 g, L2-80) : hauteur,
        bornes de largeur ordonnées, écart, agrandissement de la vignette choisie et estompe des autres.

        Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion. Dépendances : tokens.
        """
        s = json.loads(self.tokens(55).read_text(encoding="utf-8"))["selecteur"]
        self.assertTrue({"hauteur", "largeurMin", "largeurMax"} <= s.keys(), s)
        self.assertLess(s["largeurMin"], s["largeurMax"])
        self.assertEqual((s["ecart"], s["agrandi"], s["estompe"]), (32, 1.15, 0.5))

    def test_remplacement_par_renommage(self):
        self.installer(55)
        self.lancer(self.dir)
        self.attendre("Theme : chargé, teinte 55")
        self.remplacer(200)
        self.attendre("Theme : chargé, teinte 200")
        self.remplacer(265)
        self.attendre("Theme : chargé, teinte 265")
        # Changement de thème : le ressort de couleur glisse puis se pose (D83 révisée).
        self.attendre("essai : ressort", 3)
        self.attendre_posture("posé")

    def test_relecture_identique(self):
        self.installer(55)
        self.lancer(self.dir)
        self.attendre("essai : ressort posé")
        # make install recopie les tokens par renommage même inchangés : un nouvel objet, aucune cible changée.
        self.remplacer(55)
        self.attendre("Theme : chargé, teinte 55", 2)
        self.attendre("essai : ressort", 2)
        # Le changement d'état suivant doit encore animer, et non se poser comme un changement de thème.
        self.ipc("etat", "hover")
        self.attendre("essai : état hover, ressort")
        self.assertIn("essai : état hover, ressort en vol", self.journal())

    def test_relecture_en_vol(self):
        self.installer(55)
        self.lancer(self.dir)
        self.attendre("essai : ressort posé")
        self.ipc("lent")
        self.ipc("etat", "hover")
        self.attendre("essai : état hover, ressort en vol")
        self.remplacer(55)
        self.attendre("essai : ressort", 2)
        # Cible inchangée : le ressort en vol continue sa course, il n'est ni posé d'un coup ni relancé.
        self.assertEqual(self.journal().count("essai : ressort posé"), 1, self.journal())

    def test_retour_par_defaut(self):
        # Le retour au repos emploie le ressort params (ici le ressort lent), comme tout changement d'état.
        self.installer(55)
        self.lancer(self.dir)
        self.attendre("essai : ressort posé")
        self.ipc("lent")
        self.ipc("etat", "hover")
        self.ipc("etat", "rest")
        self.ipc("raideur")
        self.attendre("essai : raideur ")
        # Lecture exacte de la dernière ligne : une recherche de sous-chaîne accepterait aussi « raideur 1100 ».
        ligne = [l for l in self.journal().splitlines() if "essai : raideur " in l][-1]
        self.assertEqual(float(ligne.split("essai : raideur ", 1)[1]), 1, self.journal())

    def attendre_posture(self, posture: str) -> None:
        """Interroge le ressort de couleur jusqu'à ce qu'il ait la posture voulue.

        Entrée : posture — « posé » ou « en vol ». Sortie : aucune.
        Erreurs : échec du test si la posture n'est pas atteinte dans le délai. Dépendances : ipc, journal.
        """
        fin = time.monotonic() + DELAI
        while time.monotonic() < fin:
            n = self.journal().count("essai : posture ")
            self.ipc("etatCouleur")
            self.attendre("essai : posture ", n + 1)
            if [l for l in self.journal().splitlines() if "essai : posture " in l][-1].endswith(posture):
                return
            time.sleep(0.05)
        self.fail(f"posture « {posture} » non atteinte :\n{self.journal()}")

    def test_bascule_glisse(self):
        """Une bascule de thème fait glisser la couleur : en vol juste après, puis posée sur la nouvelle cible
        (D83 révisée, L2-26). Entrées : aucune. Sortie : aucune. Erreurs : échec d'assertion."""
        self.installer(55)
        self.lancer(self.dir)
        self.attendre("essai : ressort posé")
        self.ipc("lent")
        self.choisir("dominante", "jour")
        self.attendre("essai : ressort en vol")
        self.attendre_posture("en vol")

    def test_schema_refuse(self):
        """Un coque-tokens.json d'un autre schéma est refusé : valeurs précédentes gardées, avertissement."""
        self.installer(55)
        self.lancer(self.dir)
        self.attendre("Theme : chargé, teinte 55")
        doc = json.loads(self.tokens(200).read_text(encoding="utf-8"))
        doc["_schema"] = 2
        (self.dir / "coque-tokens.json").write_text(json.dumps(doc), encoding="utf-8")
        self.attendre("schéma 2 au lieu de 1")
        time.sleep(0.3)
        self.assertEqual(self.journal().count("chargé, teinte"), 1, self.journal())

    def test_json_non_objet_refuse(self):
        """Un coque-tokens.json valant null ou [] est refusé proprement : avertissement, valeurs gardées."""
        for contenu in ("null", "[]"):
            with self.subTest(contenu=contenu):
                self.installer(55)
                self.lancer(self.dir)
                self.attendre("Theme : chargé, teinte 55")
                (self.dir / "coque-tokens.json").write_text(contenu, encoding="utf-8")
                self.attendre("clés absentes")
                self.assertEqual(self.journal().count("chargé, teinte"), 1, self.journal())
                self.assertNotIn("TypeError", self.journal())

    def test_groupe_manquant_refuse(self):
        """Un document sans l'un des groupes obligatoires est refusé, valeurs précédentes gardées."""
        for cle in ("defaut", "familles", "moments", "themes", "teintes"):
            with self.subTest(cle=cle):
                self.installer(55)
                self.lancer(self.dir)
                self.attendre("Theme : chargé, teinte 55")
                doc = json.loads(self.tokens(200).read_text(encoding="utf-8"))
                del doc[cle]
                (self.dir / "coque-tokens.json").write_text(json.dumps(doc), encoding="utf-8")
                self.attendre("clés absentes : " + cle)
                self.assertEqual(self.journal().count("chargé, teinte"), 1, self.journal())

    def lire_course(self) -> dict:
        """Interroge le Ressort numérique de la coque d'essai et lit sa réponse dans le journal.

        Entrées : aucune. Sortie : dictionnaire {valeur, pic, mobile} de la dernière ligne « essai : course ».
        Erreurs : échec du test si la réponse n'arrive pas. Dépendances : ipc, attendre, journal.
        """
        avant = self.journal().count("essai : course")
        self.ipc("course")
        self.attendre("essai : course", avant + 1)
        champs = [l for l in self.journal().splitlines() if "essai : course" in l][-1].split("essai : course ", 1)[1].split()
        return {"valeur": float(champs[1]), "pic": float(champs[3]), "mobile": champs[5] == "true"}

    def test_melange_premultiplie(self):
        # Le ressort mélange en couleurs prémultipliées (L2-97) : un fondu depuis transparent ne passe plus par le noir,
        # un fondu entre opaques ne change pas, une opacité nulle ne divise pas, et la piste translucide du jour qui
        # rejoint l'accent, composée sur blanc, passe par la moyenne des deux bouts composés, jamais plus sombre.
        def canaux(couleur: str) -> tuple[int, int, int, int]:
            """Canaux (opacité, rouge, vert, bleu) d'une couleur #rrggbb ou #AArrggbb."""
            h = couleur.strip().lstrip("#")
            h = h if len(h) == 8 else "ff" + h
            return tuple(int(h[i:i + 2], 16) for i in range(0, 8, 2))

        def proche(lu, attendu):
            """Vrai si chaque canal est à 1 près."""
            return all(abs(x - y) <= 1 for x, y in zip(lu, attendu))

        self.installer(55)
        self.lancer(self.dir)
        self.attendre("essai : prêt true")
        cas = [("#00000000", "#808080", (0x80, 0x80, 0x80, 0x80)),
               ("#000000", "#ffffff", (0xff, 0x80, 0x80, 0x80)),
               ("#00000000", "#00000000", (0, 0, 0, 0)),
               ("#29222222", "#a35300", None)]
        for a, b, attendu in cas:
            with self.subTest(origine=a, cible=b):
                self.ipc("melange", a, b, "0.5")
                prefixe = f"essai : melange {a} {b} 0.5 = "
                self.attendre(prefixe)
                lu = canaux([l for l in self.journal().splitlines() if prefixe in l][-1].split(prefixe, 1)[1])
                if attendu is not None:
                    self.assertTrue(proche(lu, attendu), f"{lu} au lieu de {attendu}")
                else:
                    sur_blanc = tuple(round((lu[0] * c + (255 - lu[0]) * 255) / 255) for c in lu[1:])
                    self.assertTrue(proche(sur_blanc, (191, 151, 110)), f"{sur_blanc} sur blanc")

    def test_ressort_atteint_sa_cible(self):
        self.installer(55)
        self.lancer(self.dir)
        self.attendre("essai : prêt true")
        self.ipc("cible", "22")
        # Marge large devant les 353 ms de navigate : la machine peut être chargée.
        fin = time.monotonic() + 3
        etat = self.lire_course()
        while etat["mobile"] and time.monotonic() < fin:
            time.sleep(0.05)
            etat = self.lire_course()
        self.assertEqual(etat["valeur"], 22, self.journal())
        self.assertFalse(etat["mobile"], self.journal())
        # navigate n'a aucun dépassement : la valeur ne franchit jamais la cible.
        self.assertLessEqual(etat["pic"], 22, self.journal())

    def test_ressort_sans_saut_en_vol(self):
        self.installer(55)
        self.lancer(self.dir)
        self.attendre("essai : prêt true")
        self.ipc("cible", "22")
        time.sleep(0.05)
        self.ipc("saut", "7")
        self.attendre("essai : saut avant ")
        ligne = [l for l in self.journal().splitlines() if "essai : saut avant " in l][-1]
        avant, apres = ligne.split("essai : saut avant ", 1)[1].split(" après ")
        (x0, v0, m0), (x1, v1, m1) = avant.split(), apres.split()
        # En vol au moment du recible, faute de quoi le test ne prouverait rien.
        self.assertEqual((m0, m1), ("true", "true"), self.journal())
        self.assertGreater(abs(float(v0)), 1, self.journal())
        # Ni saut de position, ni remise à zéro de la vitesse : l'état est repris tel quel.
        self.assertLess(abs(float(x1) - float(x0)), 1, self.journal())
        self.assertEqual(float(v1), float(v0), self.journal())

    def test_ressort_cree_pret_est_pose(self):
        self.installer(55)
        self.lancer(self.dir)
        self.attendre("essai : prêt true")
        self.ipc("neuf", "13")
        self.attendre("essai : neuf ", 2)
        lignes = [l.split("essai : neuf ", 1)[1].split() for l in self.journal().splitlines() if "essai : neuf " in l]
        # À la création, puis après 150 ms : posé sur sa cible, sans animation depuis zéro.
        self.assertEqual(lignes[0], ["13", "false"], self.journal())
        self.assertEqual(lignes[1], ["13", "false"], self.journal())

    def test_ressort_poser(self):
        # Recibler puis poser : la valeur égale la cible aussitôt et rien ne bouge.
        self.installer(55)
        self.lancer(self.dir)
        self.attendre("essai : prêt true")
        self.ipc("pose", "95")
        self.attendre("essai : pose ")
        ligne = [l for l in self.journal().splitlines() if "essai : pose " in l][-1]
        self.assertEqual(ligne.split("essai : pose ", 1)[1].split(), ["95", "false"], self.journal())

    def test_ressort_revient_au_repos(self):
        self.installer(55)
        self.lancer(self.dir)
        self.attendre("essai : prêt true")
        self.ipc("cible", "22")
        time.sleep(0.05)
        self.ipc("cible", "7")
        fin = time.monotonic() + 3
        etat = self.lire_course()
        while etat["mobile"] and time.monotonic() < fin:
            time.sleep(0.05)
            etat = self.lire_course()
        self.assertEqual(etat["valeur"], 7, self.journal())
        self.assertFalse(etat["mobile"], self.journal())

    def lire_trace(self, nom: str) -> list[tuple[int, float, bool]]:
        """Trajectoire journalisée d'un Ressort créé par la commande IPC « ressort ».

        Entrée : nom — étiquette donnée à la commande. Sortie : liste (ms, valeur, mobile) dans l'ordre du journal.
        Erreurs : aucune. Dépendances : journal.
        """
        lignes = [l.split(f"essai : trace {nom} ", 1)[1].split() for l in self.journal().splitlines()
                  if f"essai : trace {nom} " in l]
        return [(int(m), float(v), mobile == "true") for m, v, mobile in lignes]

    def duree_pose(self, nom: str, depart: float, cible: float) -> int:
        """Durée, en ms, au bout de laquelle un Ressort reste à moins de 1 % de sa course de sa cible.

        Entrées : nom, depart, cible — comme la commande « ressort ». Sortie : millisecondes de la première image
        après laquelle l'écart ne dépasse plus 1 % de la course. Erreurs : échec du test si le ressort ne s'arrête pas.
        Dépendances : attendre, lire_trace.
        """
        self.attendre(f"essai : fin {nom} ")
        trace = self.lire_trace(nom)
        hors = [m for m, v, _ in trace if abs(v - cible) >= 0.01 * abs(cible - depart)]
        return (max(hors) if hors else 0)

    def test_ressort_sens_force(self):
        # Une cible qui baisse avec sens « in » avance comme une cible qui monte d'autant ; sans sens, elle suit « out ».
        # Les réglages de « reveal » sont fixés ici, pour que le test ne dépende pas de motion.toml : « out » y est
        # nettement plus raide et amorti que « in », et les durées se comparent en proportion, non en millisecondes.
        self.installer(55)
        chemin = self.dir / "motion.json"
        motion = json.loads(chemin.read_text())
        reveal = motion["transitions"]["reveal"]
        reveal["in"].update(mass=1, stiffness=600, dampening=50)
        reveal["out"].update(mass=1, stiffness=2400, dampening=100)
        chemin.write_text(json.dumps(motion))
        self.lancer(self.dir)
        self.attendre("essai : prêt true")
        self.ipc("ressort", "monte", "0", "10", "", "0", "deplacement", "reveal")
        self.ipc("ressort", "baisse", "10", "0", "in", "0", "deplacement", "reveal")
        self.ipc("ressort", "libre", "10", "0", "", "0", "deplacement", "reveal")
        monte, baisse, libre = (self.duree_pose(n, d, c) for n, d, c in
                                (("monte", 0, 10), ("baisse", 10, 0), ("libre", 10, 0)))
        self.assertLess(abs(monte - baisse), 0.25 * monte, self.journal())
        self.assertLess(libre, 0.75 * baisse, self.journal())

    def test_ressort_seuil(self):
        # Le ressort se pose exactement sur sa cible dès que l'écart passe sous le seuil, et ne rampe pas plus loin.
        self.installer(55)
        self.lancer(self.dir)
        self.attendre("essai : prêt true")
        self.ipc("ressort", "seuil", "0", "10", "", "3", "deplacement", "reveal")
        self.attendre("essai : fin seuil ")
        trace = self.lire_trace("seuil")
        self.assertEqual(trace[-1][1], 10, self.journal())
        self.assertTrue(all(abs(v - 10) >= 3 for _, v, _ in trace[:-1]), self.journal())

    def test_ressort_reduit_deplacement(self):
        # Mouvement réduit : ce qui se déplace se pose sur sa cible aussitôt.
        self.installer(55)
        (self.dir / "mouvement.json").write_text('{"reduit": true}')
        self.lancer(self.dir)
        self.attendre("essai : prêt true")
        self.ipc("ressort", "pose", "0", "10", "", "0", "deplacement", "reveal")
        self.attendre("essai : trace pose ")
        self.assertEqual(self.lire_trace("pose")[0][1:], (10, False), self.journal())

    def test_ressort_reduit_fondu(self):
        # Mouvement réduit : un fondu suit le ressort « reduced » et se pose en environ 100 ms.
        self.installer(55)
        (self.dir / "mouvement.json").write_text('{"reduit": true}')
        self.lancer(self.dir)
        self.attendre("essai : prêt true")
        self.ipc("ressort", "fondu", "0", "1", "", "0", "fondu", "reveal")
        duree = self.duree_pose("fondu", 0, 1)
        self.assertGreater(duree, 0, self.journal())
        self.assertLess(abs(duree - 100), 70, self.journal())

    def test_ressort_reduit_en_vol(self):
        # La préférence devient « réduit » pendant qu'un ressort de déplacement avance : il se pose aussitôt sur sa
        # cible, au lieu de finir son trajet (« spectacle » dure plus de 500 ms, la bascule survient bien avant).
        self.installer(55)
        self.lancer(self.dir)
        self.attendre("essai : prêt true")
        self.ipc("ressort", "vol", "0", "10", "", "0", "deplacement", "spectacle")
        self.ecrire_mouvement('{"reduit": true}')
        self.attendre("essai : fin vol ")
        trace = self.lire_trace("vol")
        self.assertEqual(trace[-1][1:], (10, False), self.journal())
        # Un ressort qui finit son trajet se pose en rampant ; posé d'un coup, son dernier saut est large.
        self.assertGreater(abs(trace[-1][1] - trace[-2][1]), 1, self.journal())

    def test_ressort_reduit_sans_reduced(self):
        # Un motion.json ancien, sans le réglage « reduced » : un fondu réduit ne lève aucune erreur à chaque image
        # et rejoint sa cible avec son réglage ordinaire.
        self.installer(55)
        chemin = self.dir / "motion.json"
        motion = json.loads(chemin.read_text())
        del motion["reduced"]
        chemin.write_text(json.dumps(motion))
        (self.dir / "mouvement.json").write_text('{"reduit": true}')
        self.lancer(self.dir)
        self.attendre("essai : prêt true")
        self.ipc("ressort", "fondu", "0", "1", "", "0", "fondu", "reveal")
        self.duree_pose("fondu", 0, 1)
        self.assertEqual(self.lire_trace("fondu")[-1][1], 1, self.journal())
        for erreur in ("TypeError", "undefined", "Cannot read"):
            self.assertNotIn(erreur, self.journal())

    def ecrire_mouvement(self, texte: str | None) -> None:
        """Remplace mouvement.json par renommage, comme dunei-mouvement, ou le supprime.

        Entrée : texte — contenu écrit tel quel, ou None pour supprimer le fichier.
        Sortie : aucune. Erreurs : OSError si l'écriture échoue. Dépendances : aucune.
        """
        cible = self.dir / "mouvement.json"
        if texte is None:
            cible.unlink()
            return
        temp = self.dir / ".mouvement.json.tmp"
        temp.write_text(texte)
        os.replace(temp, cible)

    def reduit(self) -> str:
        """Interroge Theme.mouvementReduit par la commande IPC « reduit ».

        Entrées : aucune. Sortie : « true » ou « false ». Erreurs : échec du test si la réponse n'arrive pas.
        Dépendances : ipc, attendre, journal.
        """
        avant = self.journal().count("essai : reduit ")
        self.ipc("reduit")
        self.attendre("essai : reduit ", avant + 1)
        return [l for l in self.journal().splitlines() if "essai : reduit " in l][-1].split("essai : reduit ", 1)[1].strip()

    def poser(self, nom: str, texte: str) -> None:
        """Remplace un fichier du dossier surveillé par renommage. Entrées : nom, texte. Sortie : aucune.
        Erreurs : OSError. Dépendances : aucune."""
        temp = self.dir / f".{nom}.tmp"
        temp.write_text(texte)
        os.replace(temp, self.dir / nom)

    def attendre_reglage(self, **attendu) -> None:
        """Attend que Theme expose un réglage. Entrée : attendu, clés de la commande IPC « reglage ». Sortie : aucune.
        Erreurs : échec du test au bout du délai. Dépendances : ipc, attendre, journal."""
        fin = time.monotonic() + DELAI
        while True:
            avant = self.journal().count("essai : reglage ")
            self.ipc("reglage")
            self.attendre("essai : reglage ", avant + 1)
            lu = json.loads(self.journal().rsplit("essai : reglage ", 1)[1].splitlines()[0])
            if lu == {"nuancier": [72, 72], **attendu}:
                return
            if time.monotonic() > fin:
                self.assertEqual(lu, {"nuancier": [72, 72], **attendu})
            time.sleep(0.1)

    def test_reglage_du_fond(self):
        """Accent, intensité, gris et teinte extraite (L4-11) : défauts sans fichier, valeurs suivies à chaud, valeur
        inconnue ramenée à son défaut ; un applique.json antérieur ou supprimé ne donne pas de teinte extraite."""
        self.installer(55)
        self.lancer(self.dir)
        self.attendre("essai : prêt true")
        self.attendre_reglage(teinte=55, intensite="vive", gris=None, extraite=None)
        base = {"famille": "dominante", "moment": "nuit"}
        self.poser("theme.json", json.dumps({**base, "teinte": 0, "intensite": "douce", "gris": 0}))
        self.poser("applique.json", json.dumps({"fond": "k", "extraite": 0}))
        self.attendre_reglage(teinte=0, intensite="douce", gris=0, extraite=0)
        self.poser("theme.json", json.dumps({**base, "teinte": 37, "intensite": "forte", "gris": "bleu"}))
        self.poser("applique.json", json.dumps({"fond": "k"}))
        self.attendre_reglage(teinte=55, intensite="vive", gris=None, extraite=None)
        for erreur in ("TypeError", "ReferenceError", "Cannot read"):
            self.assertNotIn(erreur, self.journal())

    def test_teinte_extraite_au_lancement(self):
        """applique.json présent dès le lancement, qu'il soit lu avant ou après les jetons ; supprimé, plus de teinte."""
        self.installer(55)
        self.poser("applique.json", json.dumps({"fond": "k", "extraite": 235}))
        self.lancer(self.dir)
        self.attendre("essai : prêt true")
        self.attendre_reglage(teinte=55, intensite="vive", gris=None, extraite=235)
        (self.dir / "applique.json").unlink()
        self.attendre_reglage(teinte=55, intensite="vive", gris=None, extraite=None)

    def test_mouvement_json(self):
        # Absent, invalide ou supprimé à chaud : le mouvement réduit est faux ; valide, il suit le fichier.
        self.installer(55)
        self.lancer(self.dir)
        self.attendre("essai : prêt true")
        self.assertEqual(self.reduit(), "false")
        self.ecrire_mouvement('{"reduit": true}')
        fin = time.monotonic() + DELAI
        while self.reduit() != "true" and time.monotonic() < fin:
            time.sleep(0.1)
        self.assertEqual(self.reduit(), "true")
        for texte in ('pas du json', '{"reduit": "oui"}', '{}'):
            self.ecrire_mouvement('{"reduit": true}')
            time.sleep(0.3)
            self.ecrire_mouvement(texte)
            fin = time.monotonic() + DELAI
            while self.reduit() != "false" and time.monotonic() < fin:
                time.sleep(0.1)
            self.assertEqual(self.reduit(), "false", texte)
        self.ecrire_mouvement('{"reduit": true}')
        time.sleep(0.3)
        self.ecrire_mouvement(None)
        fin = time.monotonic() + DELAI
        while self.reduit() != "false" and time.monotonic() < fin:
            time.sleep(0.1)
        self.assertEqual(self.reduit(), "false")

    def test_contenu_corrompu(self):
        self.installer(55)
        self.lancer(self.dir)
        self.attendre("Theme : chargé, teinte 55")
        (self.dir / "coque-tokens.json").write_text('{"_generated"')
        self.attendre("ignoré")
        time.sleep(0.3)
        self.assertIn("valeurs précédentes gardées", self.journal())
        self.assertEqual(self.journal().count("chargé, teinte"), 1)
        # Réécriture en place, comme le générateur : la lecture suivante réussie s'applique.
        (self.dir / "coque-tokens.json").write_text(self.tokens(200).read_text(encoding="utf-8"), encoding="utf-8")
        self.attendre("Theme : chargé, teinte 200")

    def test_bascule_jour(self):
        # Point de vigilance 2 : theme.json, absent au lancement, paraît puis change par renommage, comme
        # l'écrit dunei-theme ; FileView doit voir les deux renommages. Chaque bascule est un nouvel
        # objet de tokens dont les couleurs glissent avec le ressort des états.
        self.installer(55)
        self.lancer(self.dir)
        nuit = self.vue(55)["color"]["surfacePanel"].lower()
        self.attendre(f"essai : thème thematisee/nuit {nuit} teinte 55")
        self.choisir("dominante", "jour")
        jour = self.vue(55, "dominante", "jour")["color"]["surfacePanel"].lower()
        self.assertNotEqual(jour, nuit)
        self.attendre(f"essai : thème dominante/jour {jour} teinte 55")
        self.choisir("thematisee", "nuit")
        self.attendre(f"essai : thème thematisee/nuit {nuit} teinte 55", 2)
        self.attendre("essai : ressort", 3)
        self.attendre_posture("posé")

    def test_choix_absent(self):
        # Point de vigilance 1 : sans theme.json, le défaut des tokens s'applique en silence.
        self.installer(55)
        self.lancer(self.dir)
        self.attendre(f"essai : thème thematisee/nuit {self.vue(55)['color']['surfacePanel'].lower()}")
        time.sleep(0.3)
        self.assertNotIn(" ERROR ", self.journal())
        self.assertNotIn(" WARN ", self.journal())

    def test_choix_supprime(self):
        # theme.json supprimé pendant l'exécution : le thème par défaut revient, sans erreur au journal (D83, L2-44).
        self.installer(55)
        self.choisir("dominante", "jour")
        self.lancer(self.dir)
        self.attendre("essai : thème dominante/jour")
        (self.dir / "theme.json").unlink()
        self.attendre("essai : thème thematisee/nuit")
        self.assertNotIn(" ERROR ", self.journal())

    def test_choix_inconnu(self):
        # Point de vigilance 1 : un nom inconnu donne le défaut et un seul avertissement, jamais d'erreur ; la
        # relecture des tokens (make install) ne le répète pas.
        self.installer(55)
        self.choisir("verre", "nuit")
        self.lancer(self.dir)
        self.attendre("essai : thème thematisee/nuit")
        self.attendre("inconnu")
        self.remplacer(55)
        self.attendre("Theme : chargé, teinte 55", 2)
        time.sleep(0.3)
        self.assertEqual(self.journal().count("inconnu"), 1, self.journal())
        self.assertIn("Theme : thème verre/nuit inconnu ; défaut thematisee/nuit appliqué", self.journal())
        self.assertNotIn(" ERROR ", self.journal())

    def test_theme_retire_replie(self):
        """Un theme.json qui nomme le jour thématisé, retiré (D102), applique la dominante de jour, comme
        dunei-theme, et le dit une seule fois au journal, sans avertissement."""
        self.installer(55)
        self.choisir("thematisee", "jour")
        self.lancer(self.dir)
        self.attendre(f"essai : thème dominante/jour {self.vue(55, 'dominante', 'jour')['color']['surfacePanel'].lower()}")
        self.assertEqual(self.journal().count("Theme : thème thematisee/jour retiré ; dominante/jour appliqué"), 1,
                         self.journal())
        self.assertNotIn("inconnu", self.journal())
        # La famille voulue reste connue pendant le jour (L2-52).
        self.assertIn("essai : famille voulue thematisee", self.journal())

    def test_choix_vide(self):
        # Point de vigilance 1 : un theme.json vide vaut le défaut, signalé une fois, sans erreur.
        self.installer(55)
        self.choisir("dominante", "jour")
        (self.dir / "theme.json").write_text("")
        self.lancer(self.dir)
        self.attendre("essai : thème thematisee/nuit")
        self.attendre("theme.json ignoré")
        time.sleep(0.3)
        self.assertEqual(self.journal().count(" WARN "), 1, self.journal())
        self.assertNotIn(" ERROR ", self.journal())

    def test_teinte_garde_le_jour(self):
        # Point de vigilance 3 : régénérer la teinte pendant un thème de jour garde le jour.
        self.installer(55)
        self.choisir("dominante", "jour")
        self.lancer(self.dir)
        self.attendre("essai : thème dominante/jour")
        self.remplacer(200)
        jour = self.vue(200, "dominante", "jour")["color"]["surfacePanel"].lower()
        self.attendre(f"essai : thème dominante/jour {jour} teinte 200")

    def test_fichier_absent(self):
        self.lancer(self.dir)
        self.attendre("Theme : coque-tokens.json introuvable")
        time.sleep(0.5)
        self.assertIsNone(self.proc.poll())
        self.assertNotIn("chargé, teinte", self.journal())
        self.assertNotIn("essai : prêt", self.journal())

    def test_dossier_inexistant(self):
        self.lancer(self.dir / "absent")
        self.attendre("Theme : coque-tokens.json introuvable")
        self.assertIsNone(self.proc.poll())

    def ecrire_bureau(self, contenu: str) -> None:
        """Écrit bureau.json comme deploy.py : fichier temporaire, puis renommage.

        Entrée : contenu — texte écrit tel quel, même invalide. Sortie : aucune.
        Erreurs : OSError si l'écriture échoue. Dépendances : aucune.
        """
        temp = self.dir / ".bureau.json.tmp"
        temp.write_text(contenu, encoding="utf-8")
        os.replace(temp, self.dir / "bureau.json")

    def jetons_bureau(self) -> dict:
        """Jetons du bureau des tokens générés (teinte 55).

        Entrées : aucune. Sortie : le dictionnaire tokens.bureau. Erreurs : KeyError si absent.
        Dépendances : vue.
        """
        return self.vue(55)["bureau"]

    def test_texte_bureau_sombre(self):
        b = self.jetons_bureau()
        self.installer(55)
        self.ecrire_bureau(json.dumps({"origine": "theme", "fond": "#0f0703"}))
        self.lancer(self.dir)
        self.attendre(f"essai : texte bureau {b['texteClair']} survol {b['texteClairSurvol']}")

    def test_texte_bureau_suit_le_fichier(self):
        b = self.jetons_bureau()
        self.installer(55)
        self.ecrire_bureau(json.dumps({"origine": "theme", "fond": "#0f0703"}))
        self.lancer(self.dir)
        self.attendre(f"essai : texte bureau {b['texteClair']}")
        self.ecrire_bureau(json.dumps({"origine": "fond", "fond": "#f0f0f0"}))
        self.attendre(f"essai : texte bureau {b['texteFonce']} survol {b['texteFonceSurvol']}")

    def test_texte_bureau_impose(self):
        """Le texte choisi à la main l'emporte sur la luminance ; une valeur inconnue vaut l'automatique."""
        b = self.jetons_bureau()
        self.installer(55)
        self.ecrire_bureau(json.dumps({"origine": "fond", "fond": "#f0f0f0", "texte": "blanc"}))
        self.lancer(self.dir)
        self.attendre(f"essai : texte bureau {b['texteClair']} survol {b['texteClairSurvol']}")
        self.ecrire_bureau(json.dumps({"origine": "fond", "fond": "#f0f0f0", "texte": "rose"}))
        self.attendre(f"essai : texte bureau {b['texteFonce']} survol {b['texteFonceSurvol']}")

    def test_image_lue(self):
        self.installer(55)
        self.ecrire_bureau(json.dumps({"origine": "fond", "fond": "#101010", "image": "/tmp/x.jpg"}))
        self.lancer(self.dir)
        self.attendre("essai : prêt true")
        self.ipc("image")
        self.attendre("essai : image '/tmp/x.jpg'")

    def test_image_absente_ou_invalide(self):
        b = self.jetons_bureau()
        self.installer(55)
        for contenu in ({"origine": "fond", "fond": "#f0f0f0"}, {"origine": "fond", "fond": "#f0f0f0", "image": 3}):
            with self.subTest(contenu=contenu):
                self.ecrire_bureau(json.dumps(contenu))
                self.lancer(self.dir)
                self.attendre(f"essai : texte bureau {b['texteFonce']}")
                self.ipc("image")
                self.attendre("essai : image ''")

    def test_fond_publie_prioritaire(self):
        b = self.jetons_bureau()
        self.installer(55)
        self.ecrire_bureau(json.dumps({"origine": "theme", "fond": "#0f0703"}))
        self.lancer(self.dir)
        self.attendre(f"essai : texte bureau {b['texteClair']}")
        self.ipc("publier", "#f0f0f0")
        self.attendre(f"essai : texte bureau {b['texteFonce']}")
        self.ipc("publier", "")
        self.attendre(f"essai : texte bureau {b['texteClair']}", 2)

    def test_sans_module_fond(self):
        b = self.jetons_bureau()
        self.installer(55)
        self.ecrire_bureau(json.dumps({"origine": "theme", "fond": "#0f0703"}))
        self.lancer(self.dir)
        self.attendre(f"essai : texte bureau {b['texteClair']}")
        self.ecrire_bureau(json.dumps({"origine": "fond", "fond": "#f0f0f0"}))
        self.attendre(f"essai : texte bureau {b['texteFonce']} survol {b['texteFonceSurvol']}")

    def test_texte_bureau_sans_fichier(self):
        b = self.jetons_bureau()
        self.installer(55)
        self.lancer(self.dir)
        self.attendre(f"essai : texte bureau {b['texteClair']} survol {b['texteClairSurvol']}")

    def test_texte_bureau_illisible(self):
        b = self.jetons_bureau()
        self.installer(55)
        for contenu in ("pas du json", json.dumps({"origine": "theme", "fond": "rouge"})):
            with self.subTest(contenu=contenu):
                self.ecrire_bureau(contenu)
                self.lancer(self.dir)
                self.attendre(f"essai : texte bureau {b['texteClair']} survol {b['texteClairSurvol']}")
                self.attendre("Theme : bureau.json ignoré")


if __name__ == "__main__":
    unittest.main()
