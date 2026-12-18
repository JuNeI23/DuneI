"""Script dunei-capture — exécuté avec de faux grim, hyprctl, wl-copy, notify-send, xdg-open, qs et date dans le PATH ;
aucun vrai outil n'est jamais atteint, et le dossier de captures est toujours un dossier temporaire."""

import os
import re
import signal
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "config" / "bin" / "dunei-capture"

# Faux outils : chaque appel est consigné dans $FAKE_LOG ; notify-send imprime $FAKE_ACTION (l'action choisie) ;
# qs sort avec $FAKE_QS_CODE (0 par défaut) et répond $FAKE_VAGUE (false par défaut) à « vague terminer », après $FAKE_QS_ATTENTE secondes si elle est définie (coque figée) ; date rend $FAKE_DATE si elle est définie, sinon la vraie date.
HYPRCTL = ('[{"name":"DP-1","focused":false},{"name":"HDMI-A-1","focused":true}]')
FAKES = {
    "grim": '#!/bin/sh\necho "grim $*" >> "$FAKE_LOG"\nfor dernier; do :; done\n: > "$dernier"\n',
    "hyprctl": f"#!/bin/sh\necho \"hyprctl $*\" >> \"$FAKE_LOG\"\nif [ -n \"${{FAKE_HYPRCTL:-}}\" ]; then echo \"$FAKE_HYPRCTL\"; else echo '{HYPRCTL}'; fi\n",
    "wl-copy": '#!/bin/sh\necho "wl-copy $*" >> "$FAKE_LOG"\ncat > /dev/null\n',
    "notify-send": '#!/bin/sh\necho "notify-send $*" >> "$FAKE_LOG"\n[ -z "${FAKE_ACTION:-}" ] || echo "$FAKE_ACTION"\n',
    "xdg-open": '#!/bin/sh\necho "xdg-open $*" >> "$FAKE_LOG"\n',
    "qs": '#!/bin/sh\necho "qs $*" >> "$FAKE_LOG"\n[ -z "${FAKE_QS_ATTENTE:-}" ] || exec sleep "$FAKE_QS_ATTENTE"\n'
          'case "$*" in *"vague terminer"*) echo "${FAKE_VAGUE:-false}" ;; esac\n'
          'exit "${FAKE_QS_CODE:-0}"\n',
    "date": '#!/bin/sh\nif [ -n "${FAKE_DATE:-}" ]; then echo "$FAKE_DATE"; else exec /usr/bin/date "$@"; fi\n',
}


class DuneiCaptureTest(unittest.TestCase):
    """Chemin des captures, écran entier, annonce et repli sans coque."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        t = Path(self.tmp.name)
        (t / "bin").mkdir()
        for name, body in FAKES.items():
            (t / "bin" / name).write_text(body, encoding="utf-8")
            (t / "bin" / name).chmod(0o755)
        self.log = t / "log"
        self.dossier = t / "Captures"
        self.env = {**os.environ, "PATH": f"{t / 'bin'}:/usr/bin:/bin", "FAKE_LOG": str(self.log),
                    "DUNEI_CAPTURES": str(self.dossier)}
        self.groupes: list[int] = []

    def tearDown(self):
        for pgid in self.groupes:
            try:
                os.killpg(pgid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        self.tmp.cleanup()

    def run_script(self, *args: str, **env: str) -> subprocess.CompletedProcess:
        """Lance le script dans son propre groupe de processus, tué à la fin du test, y compris l'annonce en arrière-plan."""
        p = subprocess.Popen([str(SCRIPT), *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                             env={**self.env, **env}, start_new_session=True)
        self.groupes.append(p.pid)
        out, err = p.communicate(timeout=10)
        return subprocess.CompletedProcess(p.args, p.returncode, out, err)

    def calls(self) -> list[str]:
        """Appels consignés, dans l'ordre."""
        return self.log.read_text().splitlines() if self.log.exists() else []

    def attendre(self, prefixe: str) -> list[str]:
        """Attend, au plus cinq secondes, qu'un appel commençant par le préfixe soit consigné ; rend le journal."""
        fin = time.monotonic() + 5
        while time.monotonic() < fin:
            if any(c.startswith(prefixe) for c in self.calls()):
                break
            time.sleep(0.02)
        return self.calls()

    def test_chemin_format(self):
        r = self.run_script("chemin")
        self.assertEqual(r.returncode, 0, r.stderr)
        motif = rf"^{re.escape(str(self.dossier))}/Capture_\d{{4}}-\d\d-\d\d_\d\d-\d\d-\d\d\.png$"
        self.assertRegex(r.stdout.strip(), motif)
        self.assertTrue(self.dossier.is_dir())

    def test_chemin_unique(self):
        env = {"FAKE_DATE": "2026-12-03_10-11-12"}
        self.dossier.mkdir()
        (self.dossier / "Capture_2026-12-03_10-11-12.png").touch()
        r = self.run_script("chemin", **env)
        self.assertEqual(r.stdout.strip(), str(self.dossier / "Capture_2026-12-03_10-11-12_2.png"))

    def test_ecran(self):
        """L'écran actif est capturé, copié et annoncé, après la fin de la vague jour/nuit (L2-86) et l'extinction du
        halo du pointeur de la coque (L2-36)."""
        r = self.run_script("ecran")
        self.assertEqual(r.returncode, 0, r.stderr)
        appels = self.attendre("notify-send")
        grim = [c for c in appels if c.startswith("grim")]
        self.assertEqual(len(grim), 1)
        m = re.fullmatch(r"grim -o HDMI-A-1 (\S+\.png)", grim[0])
        self.assertIsNotNone(m, grim)
        chemin = m.group(1)
        ordre = [c.split()[0] for c in appels if not c.startswith("hyprctl")]
        self.assertEqual(ordre, ["qs", "qs", "grim", "wl-copy", "notify-send"])
        self.assertEqual(appels[:2], ["qs -c dunei ipc call vague terminer", "qs -c dunei ipc call pointeur eteindre"])
        self.assertIn("wl-copy --type image/png", appels)
        notif = next(c for c in appels if c.startswith("notify-send"))
        for attendu in ("Capture enregistrée", f"-i {chemin}", "-A ouvrir=Ouvrir", "-A dossier=Dossier", "--wait"):
            self.assertIn(attendu, notif)

    def test_annoncer_ouvrir(self):
        f = self.dossier / "a.png"
        self.dossier.mkdir()
        f.touch()
        self.run_script("annoncer", str(f), FAKE_ACTION="ouvrir")
        self.assertIn(f"xdg-open {f}", self.calls())

    def test_annoncer_dossier(self):
        f = self.dossier / "a.png"
        self.dossier.mkdir()
        f.touch()
        self.run_script("annoncer", str(f), FAKE_ACTION="dossier")
        self.assertIn(f"xdg-open {self.dossier}", self.calls())

    def test_annoncer_sans_action(self):
        f = self.dossier / "a.png"
        self.dossier.mkdir()
        f.touch()
        r = self.run_script("annoncer", str(f))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse([c for c in self.calls() if c.startswith("xdg-open")])

    def test_zone_par_la_coque(self):
        r = self.run_script("zone")
        self.assertEqual(r.returncode, 0, r.stderr)
        appels = self.calls()
        self.assertLess(appels.index("qs -c dunei ipc call vague terminer"), appels.index("qs -c dunei ipc call capture zone"))
        self.assertFalse([c for c in self.calls() if c.startswith("grim")])

    def test_vague_en_cours_attend_une_image(self):
        """Une vague en cours, terminée avant la capture, laisse 50 ms à la coque pour présenter une image sans elle ;
        sans vague, rien n'attend."""
        def duree(**env) -> float:
            """Plus courte de trois exécutions de « zone », en secondes, pour écarter le bruit de la machine."""
            mesures = []
            for _ in range(3):
                debut = time.monotonic()
                self.run_script("zone", **env)
                mesures.append(time.monotonic() - debut)
            return min(mesures)
        self.assertGreater(duree(FAKE_VAGUE="true") - duree(), 0.04)

    def test_ecran_sans_coque(self):
        """Sans coque pour éteindre le halo du pointeur, l'écran est capturé quand même."""
        r = self.run_script("ecran", FAKE_QS_CODE="1")
        self.assertEqual(r.returncode, 0, r.stderr)
        appels = self.attendre("notify-send")
        ordre = [c.split()[0] for c in appels if not c.startswith("hyprctl")]
        self.assertEqual(ordre, ["qs", "qs", "grim", "wl-copy", "notify-send"])

    def test_repli_sans_coque(self):
        r = self.run_script("fenetre", FAKE_QS_CODE="1")
        self.assertEqual(r.returncode, 0, r.stderr)
        appels = self.attendre("notify-send")
        self.assertNotIn("qs -c dunei ipc call pointeur eteindre", appels)
        self.assertTrue([c for c in appels if c.startswith("grim -o")])
        ordre = [c.split()[0] for c in appels if not c.startswith(("hyprctl", "qs"))]
        self.assertEqual(ordre, ["grim", "wl-copy", "notify-send"])

    def test_repli_coque_figee(self):
        """Une coque qui ne répond pas en deux secondes déclenche le repli sur l'écran entier."""
        debut = time.monotonic()
        r = self.run_script("zone", FAKE_QS_ATTENTE="30")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertLess(time.monotonic() - debut, 8)
        self.assertTrue([c for c in self.attendre("notify-send") if c.startswith("grim -o")])

    def test_ecran_sans_focus(self):
        r = self.run_script("ecran", FAKE_HYPRCTL="[]")
        self.assertEqual(r.returncode, 0, r.stderr)
        appels = self.attendre("notify-send")
        grim = [c for c in appels if c.startswith("grim")]
        self.assertEqual(len(grim), 1)
        self.assertRegex(grim[0], r"^grim \S+\.png$")
        ordre = [c.split()[0] for c in appels if not c.startswith("hyprctl")]
        self.assertEqual(ordre, ["qs", "qs", "grim", "wl-copy", "notify-send"])

    def image(self, largeur: int, hauteur: int) -> Path:
        """Écrit une image PNG RGBA, comme celle de la coque, dont chaque pixel encode sa position :
        (x % 256, y % 256, (x // 256) * 16 + y // 256, 255).

        Entrées : largeur, hauteur. Sortie : le chemin du fichier, dans le dossier des captures. Erreurs : aucune.
        Dépendances : Pillow.
        """
        from PIL import Image
        self.dossier.mkdir(exist_ok=True)
        f = self.dossier / "plein.png"
        image = Image.new("RGBA", (largeur, hauteur))
        image.putdata([(x % 256, y % 256, (x // 256) * 16 + y // 256, 255) for y in range(hauteur)
                       for x in range(largeur)])
        image.save(f)
        return f

    def test_rogner(self):
        """Le rectangle en pixels réels est écrit sous le nom final, au pixel près ; l'image entière est retirée, puis
        le fichier final est annoncé."""
        from PIL import Image
        plein = self.image(400, 300)
        f = self.dossier / "Capture.png"
        r = self.run_script("rogner", str(plein), str(f), "125", "60", "250", "190")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(plein.exists())
        with Image.open(f) as rogne:
            self.assertEqual((rogne.size, rogne.mode), ((250, 190), "RGB"))
            for x, y in ((0, 0), (249, 189), (17, 103)):
                self.assertEqual(rogne.getpixel((x, y)), ((125 + x) % 256, (60 + y) % 256, ((125 + x) // 256) * 16))
        appels = self.attendre("notify-send")
        self.assertEqual([c.split()[0] for c in appels], ["wl-copy", "notify-send"])
        self.assertIn(f"-i {f}", appels[1])

    def test_rogner_largeur_252(self):
        """Une largeur de 252 pixels réels (201,6 points à l'échelle 1,25), que l'arrondi de Qt portait à 253."""
        from PIL import Image
        plein, f = self.image(1920, 40), self.dossier / "Capture.png"
        self.assertEqual(self.run_script("rogner", str(plein), str(f), "1667", "1", "252", "37").returncode, 0)
        with Image.open(f) as rogne:
            self.assertEqual(rogne.size, (252, 37))
            self.assertEqual(rogne.getpixel((251, 36)), (1918 % 256, 37, (1918 // 256) * 16))

    def test_rogner_echec(self):
        """Image entière illisible : erreur sur la sortie d'erreur ; l'image est gardée sous le nom final, la
        notification « Capture échouée » le dit, sans copie ni annonce ordinaire."""
        self.dossier.mkdir()
        plein, f = self.dossier / "Capture.png.plein.png", self.dossier / "Capture.png"
        plein.write_text("pas une image")
        r = self.run_script("rogner", str(plein), str(f), "0", "0", "10", "10")
        self.assertEqual(r.returncode, 1)
        self.assertTrue(r.stderr.strip())
        self.assertEqual(f.read_text(), "pas une image")
        self.assertFalse(plein.exists())
        [notif] = self.calls()
        self.assertTrue(notif.startswith("notify-send -u critical Capture échouée Capture.png"), notif)

    def test_rogner_usage(self):
        """Un rognage sans ses arguments complets est refusé avec le code 2, sans annonce."""
        r = self.run_script("rogner", "/nulle/part.png", "/nulle/fin.png", "1", "2")
        self.assertEqual(r.returncode, 2)
        self.assertEqual(self.calls(), [])

    def test_variante_inconnue(self):
        r = self.run_script("bidule")
        self.assertEqual(r.returncode, 2)
        self.assertTrue(r.stderr.strip())


if __name__ == "__main__":
    unittest.main()
