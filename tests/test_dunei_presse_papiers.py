"""Presse-papiers — dunei-presse-papiers exécuté avec de faux cliphist, wl-copy et wl-paste en tête du PATH.

Ni le vrai presse-papiers ni la vraie base de cliphist ne sont jamais touchés : XDG_RUNTIME_DIR désigne un dossier temporaire.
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
SCRIPT = ROOT / "config" / "bin" / "dunei-presse-papiers"

LISTE = (
    "12\t[[ binary data 756 KiB png 1920x1200 ]]\n"
    "11\tbonjour le monde\n"
)

FAUX_CLIPHIST = r"""#!/bin/sh
# Faux cliphist : journalise les arguments, l'entrée et XDG_RUNTIME_DIR ; la liste vient du fichier liste.txt.
echo "cliphist $@ [XDG=$XDG_RUNTIME_DIR]" >> "$JOURNAL"
while [ "${1#-}" != "$1" ]; do
  case "$1" in -db-path|-max-items|-max-dedupe-search) shift 2 ;; *) shift ;; esac
done
case "$1" in
  list) cat "$FAUX/liste.txt" ;;
  decode) [ -e "$FAUX/decode-echec" ] && exit 1; printf 'OCTETS-%s' "$2" ;;
  store) printf 'stdin: ' >> "$JOURNAL"; cat >> "$JOURNAL"; echo >> "$JOURNAL"; echo "etat=$CLIPBOARD_STATE" >> "$JOURNAL"
         [ -e "$FAUX/apres-store.txt" ] && cp "$FAUX/apres-store.txt" "$FAUX/liste.txt"; exit 0 ;;
  delete) sed 's/^/entree: /' >> "$JOURNAL" ;;
esac
"""
FAUX_WL_COPY = '#!/bin/sh\necho "wl-copy $@" >> "$JOURNAL"\n[ "$1" = "--clear" ] || { printf "stdin: " >> "$JOURNAL"; cat >> "$JOURNAL"; echo >> "$JOURNAL"; }\n'
# Le veilleur texte se termine vite ; l'autre dort jusqu'à ce que le script le tue.
FAUX_WL_PASTE = '#!/bin/sh\n[ "$1" = --list-types ] && { cat "$FAUX/types.txt"; exit; }\necho "wl-paste $@" >> "$JOURNAL"\nif [ "$2" = text ]; then sleep 0.3; exit 0; fi\necho $$ > "$FAUX/image.pid"\nexec sleep 30\n'


class DuneiPressePapiersTest(unittest.TestCase):
    """Liste, remise, oubli et veille du presse-papiers, avec des binaires factices."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.runtime = base / "run"
        self.runtime.mkdir()
        self.faux = base / "faux"
        self.faux.mkdir()
        self.journal = base / "journal.log"
        self.journal.touch()
        for nom, corps in (("cliphist", FAUX_CLIPHIST), ("wl-copy", FAUX_WL_COPY), ("wl-paste", FAUX_WL_PASTE)):
            (self.faux / nom).write_text(corps)
            (self.faux / nom).chmod(0o755)
        (self.faux / "liste.txt").write_text(LISTE)
        self.vignettes = self.runtime / "dunei" / "presse-papiers"

    def tearDown(self):
        self.tmp.cleanup()

    def env(self, runtime: bool = True) -> dict:
        """Environnement d'essai : faux binaires en tête du PATH, journal commun, XDG_RUNTIME_DIR facultatif.

        Entrée : runtime — faux pour retirer XDG_RUNTIME_DIR. Sortie : le dictionnaire d'environnement.
        Erreurs : aucune. Dépendances : os.environ.
        """
        env = {**os.environ, "PATH": f"{self.faux}:{os.environ['PATH']}", "JOURNAL": str(self.journal),
               "FAUX": str(self.faux)}
        env.pop("XDG_RUNTIME_DIR", None)
        if runtime:
            env["XDG_RUNTIME_DIR"] = str(self.runtime)
        return env

    def lance(self, *args: str, runtime: bool = True, timeout: float = 10, avant_kill=None) -> subprocess.CompletedProcess:
        """Lance le script dans son propre groupe de processus, tué en entier à la fin (aucun orphelin).

        Entrées : args — arguments ; runtime — voir env ; timeout — délai en secondes ;
        avant_kill — fonction appelée une fois le script sorti, avant la mort forcée du groupe.
        Sortie : le processus terminé. Erreurs : TimeoutExpired si le script ne rend pas la main.
        Dépendances : SCRIPT.
        """
        p = subprocess.Popen([str(SCRIPT), *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                             env=self.env(runtime), start_new_session=True)
        try:
            sortie, erreur = p.communicate(timeout=timeout)
            if avant_kill:
                avant_kill()
        finally:
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        return subprocess.CompletedProcess(p.args, p.returncode, sortie, erreur)

    def test_liste(self):
        self.runtime.joinpath("dunei").mkdir()
        (self.runtime / "dunei" / "presse-papiers.horodatages.json").write_text('{"12": 1796062918}')
        res = self.lance("liste")
        self.assertEqual(res.returncode, 0, res.stderr)
        données = json.loads(res.stdout)
        self.assertEqual(données["max"], 10)
        image, texte = données["entrees"]
        self.assertEqual((image["id"], texte["id"]), ("12", "11"))
        self.assertEqual((image["largeur"], image["hauteur"], image["image"]), (1920, 1200, True))
        self.assertEqual(image["horodatage"], 1796062918)
        self.assertEqual(image["mime"], "image/png")
        self.assertEqual(image["vignette"], str(self.vignettes / "12.png"))
        self.assertEqual((self.vignettes / "12.png").read_text(), "OCTETS-12")
        self.assertEqual(texte["apercu"], "bonjour le monde")
        self.assertEqual((texte["mime"], texte["horodatage"]), ("text/plain", None))
        self.assertEqual((texte["image"], texte["largeur"], texte["hauteur"], texte["vignette"]),
                         (False, None, None, None))

    def test_liste_vide(self):
        (self.faux / "liste.txt").write_text("")
        res = self.lance("liste")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(json.loads(res.stdout), {"max": 10, "entrees": []})

    def test_options(self):
        self.lance("liste")
        self.lance("oublier", "12")
        appels = [l for l in self.journal.read_text().splitlines() if l.startswith("cliphist")]
        self.assertTrue(appels)
        for appel in appels:
            self.assertIn(f"-db-path {self.runtime}/dunei/presse-papiers.db", appel)
            self.assertIn("-max-items 10", appel)
            self.assertIn("-max-dedupe-search 10", appel)
            self.assertNotIn("-max-store-size", appel)

    def test_purge(self):
        self.vignettes.mkdir(parents=True)
        (self.vignettes / "99.png").write_text("vieille")
        self.lance("liste")
        self.assertFalse((self.vignettes / "99.png").exists())
        self.assertTrue((self.vignettes / "12.png").exists())

    def test_decodage_echoue(self):
        (self.faux / "decode-echec").touch()
        res = self.lance("liste")
        self.assertEqual(res.returncode, 0, res.stderr)
        entrees = json.loads(res.stdout)["entrees"]
        self.assertEqual(len(entrees), 2)
        self.assertIsNone(entrees[0]["vignette"])
        self.assertFalse((self.vignettes / "12.png").exists())

    def test_extension_svg(self):
        (self.faux / "liste.txt").write_text("3\t[[ binary data 1 KiB svg+xml 10x10 ]]\n")
        res = self.lance("liste")
        self.assertEqual(json.loads(res.stdout)["entrees"][0]["vignette"], str(self.vignettes / "3.svg"))

    def test_purge_partiel(self):
        self.vignettes.mkdir(parents=True)
        (self.vignettes / "12.png.part").write_text("reste")
        self.lance("liste")
        self.assertFalse((self.vignettes / "12.png.part").exists())

    def test_stocke(self):
        (self.faux / "apres-store.txt").write_text("13\tnouveau\n" + LISTE)
        dates = self.runtime / "dunei" / "presse-papiers.horodatages.json"
        dates.parent.mkdir()
        dates.write_text('{"12": 5, "99": 7}')
        env = {**self.env(), "CLIPBOARD_STATE": "data"}
        res = subprocess.run([str(SCRIPT), "stocke"], input="nouveau", capture_output=True, text=True, env=env)
        self.assertEqual(res.returncode, 0, res.stderr)
        journal = self.journal.read_text()
        self.assertIn("stdin: nouveau", journal)
        self.assertIn("etat=data", journal)
        table = json.loads(dates.read_text())
        self.assertEqual(sorted(table), ["12", "13"])
        self.assertEqual(table["12"], 5)
        self.assertLess(abs(table["13"] - time.time()), 30)
        self.assertEqual([p.name for p in dates.parent.iterdir() if p.suffix == ".tmp"], [])

    def test_dates_json_nul(self):
        dates = self.runtime / "dunei" / "presse-papiers.horodatages.json"
        dates.parent.mkdir()
        for texte in ("null", "[1]", '{"12": "x", "11": 4}'):
            dates.write_text(texte)
            res = self.lance("liste")
            self.assertEqual(res.returncode, 0, texte)
            self.assertEqual([e["horodatage"] for e in json.loads(res.stdout)["entrees"]],
                             [None, 4 if "11" in texte else None], texte)

    def test_stocke_refuse(self):
        dates = self.runtime / "dunei" / "presse-papiers.horodatages.json"
        dates.parent.mkdir()
        dates.write_text('{"11": 4}')
        res = subprocess.run([str(SCRIPT), "stocke"], input="x", capture_output=True, text=True, env=self.env())
        self.assertEqual(res.returncode, 0)
        self.assertEqual(json.loads(dates.read_text()), {"11": 4})

    @unittest.skipUnless(shutil.which("cliphist"), "cliphist absent")
    def test_stocke_concurrent(self):
        env = {**os.environ, "XDG_RUNTIME_DIR": str(self.runtime)}
        procs = [subprocess.Popen([str(SCRIPT), "stocke"], stdin=subprocess.PIPE, env=env, text=True,
                                  stderr=subprocess.PIPE) for _ in range(24)]
        for i, p in enumerate(procs):  # toutes les entrées sont closes d'abord : un stocke verrouillé lit son tube
            p.stdin.write(f"copie {i}")
            p.stdin.close()
        for p in procs:
            self.assertEqual(p.wait(timeout=30), 0)
            p.stderr.close()
        res = subprocess.run([str(SCRIPT), "liste"], capture_output=True, text=True, env=env)
        entrees = json.loads(res.stdout)["entrees"]
        self.assertEqual(len(entrees), 10)
        self.assertTrue(all(isinstance(e["horodatage"], int) for e in entrees), entrees)

    def stocke_texte(self, types: str) -> subprocess.CompletedProcess:
        """Lance « stocke texte » avec les types que le faux wl-paste --list-types annonce."""
        (self.faux / "types.txt").write_text(types)
        return subprocess.run([str(SCRIPT), "stocke", "texte"], input="<img>", capture_output=True, text=True,
                              env=self.env())

    def test_stocke_texte_avec_image(self):
        res = self.stocke_texte("text/html\nimage/png\n")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertNotIn("cliphist", self.journal.read_text())

    def test_stocke_texte_seul(self):
        res = self.stocke_texte("text/plain\n")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("stdin: <img>", self.journal.read_text())

    def test_stocke_texte_sans_types(self):
        (self.faux / "types.txt").unlink(missing_ok=True)  # le faux --list-types échoue : cat d'un fichier absent
        res = subprocess.run([str(SCRIPT), "stocke", "texte"], input="repli", capture_output=True, text=True,
                             env=self.env())
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("stdin: repli", self.journal.read_text())

    def test_stocke_texte_image_gros_tube(self):
        (self.faux / "types.txt").write_text("text/html\nimage/png\n")
        res = subprocess.run([str(SCRIPT), "stocke", "texte"], input="x" * 500 * 1024, capture_output=True,
                             text=True, env=self.env(), timeout=20)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertNotIn("cliphist", self.journal.read_text())

    def test_stocke_etat_vide(self):
        for etat in ("clear", "nil"):
            res = subprocess.run([str(SCRIPT), "stocke"], input="", capture_output=True, text=True,
                                 env={**self.env(), "CLIPBOARD_STATE": etat})
            self.assertEqual(res.returncode, 0, etat)
        self.assertEqual(self.journal.read_text(), "")

    def test_stocke_sensible_passe(self):
        subprocess.run([str(SCRIPT), "stocke"], input="x", capture_output=True, text=True,
                       env={**self.env(), "CLIPBOARD_STATE": "sensitive"})
        self.assertIn("etat=sensitive", self.journal.read_text())

    def test_veille_arret_propre(self):
        p = subprocess.Popen([str(SCRIPT), "veille"], env=self.env(), start_new_session=True,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            for _ in range(100):
                if (self.faux / "image.pid").exists():
                    break
                time.sleep(0.05)
            p.send_signal(signal.SIGTERM)
            self.assertEqual(p.wait(timeout=10), 0)
        finally:
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            p.stdout.close()
            p.stderr.close()

    def test_oublier_horodatage(self):
        dates = self.runtime / "dunei" / "presse-papiers.horodatages.json"
        dates.parent.mkdir()
        dates.write_text('{"12": 5, "11": 6}')
        self.lance("oublier", "11")
        self.assertEqual(json.loads(dates.read_text()), {"12": 5})

    def test_remettre(self):
        res = self.lance("remettre", "12")
        self.assertEqual(res.returncode, 0, res.stderr)
        journal = self.journal.read_text()
        self.assertIn("wl-copy --type image/png", journal)
        self.assertIn("stdin: OCTETS-12", journal)

    def test_remettre_inconnu(self):
        res = self.lance("remettre", "77")
        self.assertEqual(res.returncode, 1)
        self.assertTrue(res.stderr.strip())
        self.assertNotIn("wl-copy", self.journal.read_text())

    def test_oublier_tete(self):
        self.lance("liste")
        res = self.lance("oublier", "12")
        self.assertEqual(res.returncode, 0, res.stderr)
        journal = self.journal.read_text()
        self.assertIn("entree: " + LISTE.splitlines()[0], journal)
        self.assertLess(journal.index("entree: 12"), journal.index("wl-copy --clear"))
        self.assertFalse((self.vignettes / "12.png").exists())

    def test_oublier_autre(self):
        res = self.lance("oublier", "11")
        self.assertEqual(res.returncode, 0, res.stderr)
        journal = self.journal.read_text()
        self.assertIn("entree: " + LISTE.splitlines()[1], journal)
        self.assertNotIn("wl-copy", journal)

    def test_veille(self):
        debut = time.monotonic()
        def image_disparu():
            pid = int((self.faux / "image.pid").read_text())
            with self.assertRaises(ProcessLookupError):
                os.kill(pid, 0)

        res = self.lance("veille", avant_kill=image_disparu)
        self.assertEqual(res.returncode, 1)
        self.assertLess(time.monotonic() - debut, 8)
        lignes = [l for l in self.journal.read_text().splitlines() if l.startswith("wl-paste")]
        self.assertEqual(len(lignes), 2)
        for type_ in ("text", "image"):
            ligne = next(l for l in lignes if f"--type {type_}" in l)
            self.assertEqual(ligne, f"wl-paste --type {type_} --watch {SCRIPT} stocke {'texte' if type_ == 'text' else 'image'}")
        self.assertNotIn("--primary", self.journal.read_text())

    def test_sans_runtime(self):
        for args in (("liste",), ("remettre", "1"), ("oublier", "1"), ("veille",)):
            res = self.lance(*args, runtime=False)
            self.assertEqual(res.returncode, 2, args)
            self.assertTrue(res.stderr.strip(), args)
        self.assertEqual(self.journal.read_text(), "")

    def test_argument_inconnu(self):
        for args in (("danser",), (), ("liste", "x"), ("remettre",), ("stocke", "x"), ("stocke", "a", "b")):
            res = self.lance(*args)
            self.assertEqual(res.returncode, 2, args)
            self.assertIn("Usage", res.stderr)


if __name__ == "__main__":
    unittest.main()
