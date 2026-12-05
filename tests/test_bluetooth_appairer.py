"""dunei-bluetooth-appairer — appairage avec agent et filtre de transport (L2-14, fiche 0.3, objectif 10), exécuté avec
un faux bluetoothctl dans le PATH : la session lit ses commandes sur l'entrée standard et les consigne ; « info »
rend l'état tenu dans deux fichiers, que « pair » et « connect » remplissent selon FAKE_PAIR et FAKE_CONNECT.
"""

import os
import shutil
import signal
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "config" / "bin" / "dunei-bluetooth-appairer"
BOSE = "4C:87:5D:A2:58:8A"

FAUX = '''#!/bin/sh
if [ "$1" = info ]; then
    [ -f "$FAKE_DIR/paired" ] && echo "	Paired: yes" || echo "	Paired: no"
    [ -f "$FAKE_DIR/connected" ] && echo "	Connected: yes" || echo "	Connected: no"
    exit 0
fi
# Pid de la session et de son père (le script), pour que les tests visent le script sans deviner.
echo "$PPID" > "$FAKE_DIR/pid_script"
echo "$$" > "$FAKE_DIR/pid_btctl"
while IFS= read -r ligne; do
    echo "$ligne" >> "$FAKE_DIR/log"
    case "$ligne" in
        "pair "*) [ "$FAKE_PAIR" = ok ] && touch "$FAKE_DIR/paired" ;;
        "connect "*) [ "$FAKE_CONNECT" = ok ] && touch "$FAKE_DIR/connected"
                     echo x >> "$FAKE_DIR/connects"
                     [ "$(wc -l < "$FAKE_DIR/connects")" -ge "${FAKE_AUDIO_APRES:-1}" ] && [ "$FAKE_AUDIO" = ok ] && [ "$FAKE_CONNECT" = ok ] \
                         && touch "$FAKE_DIR/audio" && touch "$FAKE_DIR/transport" ;;
    esac
done
'''

# Faux busctl : l'arbre d'org.bluez cite l'appareil ; MediaControl1.Connected suit le fichier audio.
FAUX_BUSCTL = '''#!/bin/sh
case "$*" in
    *"tree org.bluez"*) echo /org/bluez/hci0; echo /org/bluez/hci0/dev_4C_87_5D_A2_58_8A
                        [ -f "$FAKE_DIR/transport" ] && echo /org/bluez/hci0/dev_4C_87_5D_A2_58_8A/sep3/fd0 ;;
    *"MediaControl1 Connected"*) [ -n "$FAKE_SANS_AVRCP" ] && exit 1
                                 [ -f "$FAKE_DIR/audio" ] && echo "b true" || echo "b false" ;;
esac
'''


class AppairerTest(unittest.TestCase):
    """Commandes envoyées à bluetoothctl, dans l'ordre, et codes de sortie."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        t = Path(self.tmp.name)
        (t / "bin").mkdir()
        (t / "tmp").mkdir()
        (t / "bin" / "bluetoothctl").write_text(FAUX, encoding="utf-8")
        (t / "bin" / "bluetoothctl").chmod(0o755)
        (t / "bin" / "busctl").write_text(FAUX_BUSCTL, encoding="utf-8")
        (t / "bin" / "busctl").chmod(0o755)
        self.dir = t
        self.lances: list[subprocess.Popen] = []
        self.env = {**os.environ, "PATH": f"{t / 'bin'}:{os.environ['PATH']}", "FAKE_DIR": str(t),
                    "TMPDIR": str(t / "tmp"),
                    "DUNEI_BT_RECHERCHE": "0", "DUNEI_BT_DELAI": "1", "DUNEI_BT_CONNEXION": "1", "DUNEI_BT_PAS": "0.1",
                    "FAKE_PAIR": "ok", "FAKE_CONNECT": "ok", "FAKE_AUDIO": "ok"}

    def tearDown(self):
        """Tue le groupe de chaque processus lancé, y compris celui du script s'il s'est détaché dans sa propre
        session, puis échoue si un processus de ces sessions survit : des orphelins finiraient par atteindre les vrais
        outils."""
        sessions = self.sessions()
        for pid in sessions:
            try:
                os.killpg(pid, signal.SIGKILL)
            except OSError:
                pass
        survivants = self.survivants(sessions)
        for p in self.lances:
            p.wait()
            for flux in (p.stdout, p.stderr):
                flux and flux.close()
        self.tmp.cleanup()
        self.assertEqual(survivants, [], "processus survivants dans la session")

    def sessions(self) -> set[int]:
        """Sessions des processus lancés par le test : celle de chaque processus lancé, et celle du script, lue dans
        pid_script, quand il s'est détaché par setsid. Sortie : l'ensemble de leurs numéros."""
        sessions = {p.pid for p in self.lances}
        if (self.dir / "pid_script").exists():
            sessions.add(int((self.dir / "pid_script").read_text()))
        return sessions

    def survivants(self, sessions: set[int]) -> list[tuple[int, list[str]]]:
        """Processus encore vivants dans ces sessions, relevés jusqu'à 2 s. Entrée : sessions. Sortie : liste de
        couples (session, noms), vide quand aucun processus ne survit. Dépendances : vivants."""
        return [(s, v) for s in sessions if (v := self.vivants(s, 2))]

    @staticmethod
    def vivants(session: int, borne: float = 0) -> list[str]:
        """Noms des processus non zombies de la session donnée (champ 6 de /proc/<pid>/stat), relevés jusqu'à ce que
        la liste soit vide ou que la borne, en secondes, soit passée."""
        fin = time.monotonic() + borne
        while True:
            trouves = []
            for stat in Path("/proc").glob("[0-9]*/stat"):
                try:
                    nom, reste = stat.read_text().rsplit(") ", 1)
                except OSError:
                    continue
                champs = reste.split()
                if champs[0] != "Z" and int(champs[3]) == session:
                    trouves.append(nom.split(" (", 1)[1])
            if not trouves or time.monotonic() >= fin:
                return trouves
            time.sleep(0.05)

    def attendre_fichier(self, nom: str) -> str:
        """Contenu du fichier du faux répertoire, une fois non vide ; échoue au bout de 5 s."""
        fichier = self.dir / nom
        fin = time.monotonic() + 5
        while time.monotonic() < fin:
            if fichier.exists() and fichier.read_text().strip():
                return fichier.read_text().strip()
            time.sleep(0.02)
        self.fail(f"{nom} n'est pas apparu en 5 s")

    def lancer_fond(self, *args: str, **env: str) -> subprocess.Popen:
        """Lance l'exécutable en arrière-plan, dans une session neuve, avec le faux bluetoothctl."""
        p = subprocess.Popen([str(SCRIPT), *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                             start_new_session=True, env={**self.env, **env})
        self.lances.append(p)
        return p

    def lancer(self, *args: str, **env: str) -> subprocess.CompletedProcess:
        """Lance l'exécutable avec le faux bluetoothctl et attend sa fin ; env complète les variables FAKE_*.
        Erreurs : échec du test si un processus des sessions du script survit à sa fin, quel qu'en soit le code
        (objectif 1 de la fiche : pas même le sleep du veilleur). Le relevé précède le ménage du tearDown, qui tue
        les groupes avant de compter."""
        p = self.lancer_fond(*args, **env)
        sortie, erreur = p.communicate(timeout=30)
        self.assertEqual(self.survivants(self.sessions()), [], "processus survivants après la fin de l'exécutable")
        return subprocess.CompletedProcess(p.args, p.returncode, sortie, erreur)

    def commandes(self) -> list[str]:
        """Lignes reçues par la session bluetoothctl, dans l'ordre."""
        log = self.dir / "log"
        return log.read_text().splitlines() if log.exists() else []

    def test_appairage_audio_en_bluetooth_classique(self):
        r = self.lancer(BOSE, "bredr")
        self.assertEqual(r.returncode, 0, r.stderr)
        # trust précède pair : l'appareil de confiance n'a pas de service à faire autoriser par l'agent, qui sinon
        # prendrait la ligne suivante pour sa réponse (relecture des correctifs, I3).
        self.assertEqual(self.commandes(), ["agent NoInputNoOutput", "default-agent", "menu scan", "transport bredr",
                                            "back", "scan on", f"trust {BOSE}", f"pair {BOSE}", f"connect {BOSE}",
                                            "scan off", "quit"])

    def test_audio_exige_le_profil(self):
        # « Connected » vient dès l'appairage, avant l'audio (recette du 2026-11-03) : en bredr, l'exécutable attend
        # que le profil audio soit monté et relance connect, trois fois au plus.
        r = self.lancer(BOSE, "bredr", FAKE_AUDIO_APRES="2")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.commandes().count(f"connect {BOSE}"), 2)

    def test_audio_jamais_monte(self):
        r = self.lancer(BOSE, "bredr", FAKE_AUDIO="non")
        self.assertEqual(r.returncode, 2)
        self.assertEqual(self.commandes().count(f"connect {BOSE}"), 3)

    def test_audio_sans_avrcp(self):
        # Sans commande des médias (AVRCP), un flux audio monté (objet de transport sous l'appareil) suffit (I2).
        r = self.lancer(BOSE, "bredr", FAKE_SANS_AVRCP="1")
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_sonde_bornee(self):
        # Une sonde qui ne rend pas la main (bluetoothd absent) ne bloque pas l'exécutable (I5).
        bloquant = self.dir / "bin" / "bluetoothctl"
        bloquant.write_text(FAUX.replace('if [ "$1" = info ]; then', 'if [ "$1" = info ]; then\n    sleep 30'), encoding="utf-8")
        r = self.lancer(BOSE, "bredr")
        self.assertEqual(r.returncode, 1)

    def test_transport_auto(self):
        # Hors audio, la connexion suffit : le profil audio n'est pas attendu.
        self.assertEqual(self.lancer(BOSE, "auto", FAKE_AUDIO="non").returncode, 0)
        self.assertIn("transport auto", self.commandes())

    def test_appairage_impossible(self):
        r = self.lancer(BOSE, "bredr", FAKE_PAIR="non")
        self.assertEqual(r.returncode, 1)
        self.assertIn("Appairage impossible", r.stderr)
        self.assertNotIn(f"connect {BOSE}", self.commandes())

    def test_connexion_impossible(self):
        r = self.lancer(BOSE, "bredr", FAKE_CONNECT="non")
        self.assertEqual(r.returncode, 2)
        self.assertIn("Connexion impossible", r.stderr)

    def test_arguments_invalides(self):
        for args in ((), ("pas-une-adresse", "bredr"), (BOSE, "radio")):
            with self.subTest(args=args):
                self.assertEqual(self.lancer(*args).returncode, 64)
        self.assertEqual(self.commandes(), [])

    def test_adresse_en_minuscules(self):
        self.assertEqual(self.lancer(BOSE.lower(), "bredr").returncode, 0)
        self.assertIn(f"pair {BOSE}", self.commandes())
        self.assertIn(f"connect {BOSE}", self.commandes())

    def test_interruption_sans_descendant(self):
        # INT, TERM et HUP : code conventionnel, plus aucun processus dans la session, aucun fichier temporaire.
        for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
            with self.subTest(signal=sig.name):
                (self.dir / "pid_btctl").unlink(missing_ok=True)
                p = self.lancer_fond(BOSE, "bredr", DUNEI_BT_RECHERCHE="30")
                self.attendre_fichier("pid_btctl")
                os.kill(p.pid, sig)
                self.assertEqual(p.wait(timeout=5), 128 + sig)
                self.assertEqual(self.vivants(p.pid, 2), [])
                self.assertEqual(list((self.dir / "tmp").iterdir()), [])

    def test_interruption_pendant_la_connexion(self):
        # Mêmes garanties pendant l'attente de connexion, appairage réussi et connexion qui ne vient pas : code
        # conventionnel, aucun processus dans la session, aucun fichier temporaire (fiche, section 1).
        for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
            with self.subTest(signal=sig.name):
                for nom in ("connects", "paired"):
                    (self.dir / nom).unlink(missing_ok=True)
                p = self.lancer_fond(BOSE, "bredr", FAKE_CONNECT="non", DUNEI_BT_CONNEXION="30")
                self.attendre_fichier("connects")
                os.kill(p.pid, sig)
                self.assertEqual(p.wait(timeout=5), 128 + sig)
                self.assertEqual(self.vivants(p.pid, 2), [])
                self.assertEqual(list((self.dir / "tmp").iterdir()), [])

    def test_sigkill_termine_les_descendants(self):
        # Le veilleur achève le groupe et efface le fichier temporaire, que le piège EXIT n'a pas pu effacer.
        p = self.lancer_fond(BOSE, "bredr", DUNEI_BT_RECHERCHE="30")
        self.attendre_fichier("pid_btctl")
        os.kill(p.pid, signal.SIGKILL)
        p.wait(timeout=5)
        self.assertEqual(self.vivants(p.pid, 3), [])
        self.assertEqual(list((self.dir / "tmp").iterdir()), [])

    def test_pere_tue_net_emporte_le_script(self):
        # D340 de bout en bout : un père qui n'est pas chef de son groupe lance l'exécutable sous « setpriv
        # --pdeathsig TERM », comme la coque ; tué par SIGKILL, il emporte en moins de 3 s le script, relancé dans sa
        # propre session, et tout ce qu'elle contient. La commande qui suit l'appel empêche le sh du père de se
        # remplacer par setpriv.
        externe = subprocess.Popen(
            ["sh", "-c", 'sh -c \'setpriv --pdeathsig TERM "$0" "$@"; echo "code $?" > "$FAKE_DIR/pere"\' "$0" "$@" & '
             'echo $! > "$FAKE_DIR/pid_pere"; wait', str(SCRIPT), BOSE, "bredr"],
            start_new_session=True, env={**self.env, "DUNEI_BT_RECHERCHE": "30"})
        self.lances.append(externe)
        pere = int(self.attendre_fichier("pid_pere"))
        self.attendre_fichier("pid_btctl")
        script = int(self.attendre_fichier("pid_script"))
        self.assertNotEqual(os.getpgid(pere), pere, "le père doit être hors de la tête de son groupe")
        self.assertNotEqual(script, pere)
        os.kill(pere, signal.SIGKILL)
        self.assertEqual(self.vivants(script, 3), [])

    def test_relance_unique_sans_ps(self):
        # Un ps muet ne fait relancer l'exécutable qu'une fois. Le faux ps ne rend rien à ses trois premiers appels,
        # puis passe la main au vrai : sans cette borne, un script qui relance à chaque tour ne finirait pas.
        vrai_ps = shutil.which("ps")
        faux_ps = self.dir / "bin" / "ps"
        faux_ps.write_text(f'#!/bin/sh\necho x >> "$FAKE_DIR/ps"\n'
                           f'[ "$(wc -l < "$FAKE_DIR/ps")" -gt 3 ] && exec {vrai_ps} "$@"\nexit 0\n', encoding="utf-8")
        faux_ps.chmod(0o755)
        r = self.lancer(BOSE, "bredr")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len((self.dir / "ps").read_text().splitlines()), 1, "ps appelé à chaque relance")

    def test_appelant_epargne(self):
        # Lancé hors de tout groupe qui lui soit propre, le script se détache sans tuer son appelant.
        appelant = subprocess.Popen(
            ["sh", "-c", '"$0" "$@"; echo "code $?" > "$FAKE_DIR/appelant"', str(SCRIPT), BOSE, "bredr"],
            start_new_session=True, env={**self.env, "DUNEI_BT_RECHERCHE": "30"})
        self.lances.append(appelant)
        self.attendre_fichier("pid_btctl")
        script = int(self.attendre_fichier("pid_script"))
        self.assertNotEqual(os.getpgid(script), os.getpgid(appelant.pid))
        os.kill(script, signal.SIGTERM)
        appelant.wait(timeout=5)
        self.assertEqual((self.dir / "appelant").read_text().strip(), "code 143")

    def test_chef_de_groupe_ne_se_relance_pas(self):
        p = self.lancer_fond(BOSE, "bredr", DUNEI_BT_RECHERCHE="30")
        self.attendre_fichier("pid_btctl")
        self.assertEqual(int(self.attendre_fichier("pid_script")), p.pid)

    def test_frere_de_tube_survit(self):
        # Chef du groupe d'un tube (shell à contrôle de travaux), le script ne se relance pas et sa fin normale ne
        # tue pas les autres commandes du tube.
        coque = subprocess.Popen(
            ["bash", "-c", 'set -m; "$0" "$@" 2>&1 | { cat > /dev/null; echo fin > "$FAKE_DIR/frere"; }; '
             'echo "${PIPESTATUS[0]}" > "$FAKE_DIR/code"', str(SCRIPT), BOSE, "bredr"],
            start_new_session=True, env={**self.env, "FAKE_PAIR": "non"})
        self.lances.append(coque)
        coque.wait(timeout=10)
        self.assertEqual((self.dir / "code").read_text().strip(), "1")
        self.assertEqual((self.dir / "frere").read_text().strip(), "fin")
