"""Pont du trousseau — dunei-trousseau-prompter lancé sur un bus de session privé (dbus-run-session), face au client
réel de gcr-4 (Gcr.SystemPrompt.open_for_prompter) joué dans un processus séparé sur le même bus."""

import importlib.machinery
import importlib.util
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "config" / "bin" / "dunei-trousseau-prompter"
NOM = "org.dunei.EssaiPrompter"
TYPELIB = Path("/usr/lib/girepository-1.0/Gcr-4.typelib")
DISPONIBLE = shutil.which("dbus-run-session") is not None and TYPELIB.exists()

# Client gcr : ouvre une demande sur le prompter, règle ses propriétés, joue l'action donnée en argument et écrit le
# résultat en une ligne JSON. Il tourne dans son propre processus, car le bus de session est un singleton par processus.
CLIENT = """
import json, sys
import gi
gi.require_version("Gcr", "4")
from gi.repository import Gcr
action = sys.argv[2]
prompt = Gcr.SystemPrompt.open_for_prompter(sys.argv[1], 5, None)
prompt.set_title("T"); prompt.set_message("M"); prompt.set_description("D")
if action == "password":
    print(json.dumps({"password": prompt.password(None)}), flush=True)
elif action == "confirm":
    print(json.dumps({"confirm": int(prompt.confirm(None))}), flush=True)
prompt.close(None)
"""


def charger_pont():
    """Charge le script du pont comme module, pour atteindre sa fonction pure traduire."""
    chargeur = importlib.machinery.SourceFileLoader("dunei_trousseau_prompter", str(SCRIPT))
    spec = importlib.util.spec_from_loader(chargeur.name, chargeur)
    module = importlib.util.module_from_spec(spec)
    chargeur.exec_module(module)
    return module


@unittest.skipUnless(DISPONIBLE, "dbus-run-session ou Gcr-4.typelib absent")
class TrousseauPontTest(unittest.TestCase):
    """Traduction des propriétés, remise du mot de passe, annulation, confirmation, fin de session, secret absent des
    sorties et refus d'un nom déjà pris."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        adresse = Path(self.tmp.name) / "adresse"
        self.stderr = open(Path(self.tmp.name) / "stderr", "w+")
        self.pont = subprocess.Popen(
            ["dbus-run-session", "--", "sh", "-c", 'echo "$DBUS_SESSION_BUS_ADDRESS" > "$1"; exec "$2" --nom "$3"',
             "sh", str(adresse), str(SCRIPT), NOM],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=self.stderr, text=True, start_new_session=True)
        self.lignes = []
        self.assertEqual(self.lire(), {"pret": True})
        self.env = {**os.environ, "DBUS_SESSION_BUS_ADDRESS": adresse.read_text().strip()}
        self.groupes = [self.pont]

    def tearDown(self):
        for proc in self.groupes:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            proc.wait()
            for flux in (proc.stdin, proc.stdout):
                if flux:
                    flux.close()
        self.stderr.close()
        self.tmp.cleanup()

    def lire(self) -> dict:
        """Lit la prochaine ligne JSON du pont, et la garde pour le contrôle du secret."""
        ligne = self.pont.stdout.readline()
        self.lignes.append(ligne)
        self.assertTrue(ligne, "le pont s'est tu")
        return json.loads(ligne)

    def ecrire(self, message: dict) -> None:
        """Envoie une ligne JSON au pont."""
        self.pont.stdin.write(json.dumps(message) + "\n")
        self.pont.stdin.flush()

    def client(self, action: str) -> subprocess.Popen:
        """Lance le client gcr sur le bus privé, pour l'action « password », « confirm » ou « close »."""
        proc = subprocess.Popen([sys.executable, "-c", CLIENT, NOM, action], env=self.env, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, text=True, start_new_session=True)
        self.groupes.append(proc)
        return proc

    def resultat(self, proc: subprocess.Popen) -> dict:
        """Attend la fin du client et rend sa ligne JSON."""
        sortie, erreur = proc.communicate(timeout=10)
        self.assertEqual(proc.returncode, 0, erreur)
        return json.loads(sortie)

    def test_traduire(self):
        traduire = charger_pont().traduire
        self.assertEqual(traduire({"title": "T", "message": "M", "description": "D", "warning": "",
                                   "password-new": True}),
                         {"titre": "T", "message": "M", "description": "D", "avertissement": "", "nouveau": True})
        self.assertEqual(traduire({}), {"titre": "", "message": "", "description": "", "avertissement": "",
                                        "nouveau": False})

    def test_mot_de_passe_remis(self):
        client = self.client("password")
        demande = self.lire()
        self.assertEqual((demande["demande"], demande["message"], demande["titre"]), ("password", "M", "T"))
        self.ecrire({"reponse": "s3cret"})
        self.assertEqual(self.resultat(client), {"password": "s3cret"})

    def test_annulation(self):
        client = self.client("password")
        self.assertEqual(self.lire()["demande"], "password")
        self.ecrire({"annule": True})
        self.assertEqual(self.resultat(client), {"password": None})

    def test_confirmation(self):
        import gi
        gi.require_version("Gcr", "4")
        from gi.repository import Gcr
        client = self.client("confirm")
        self.assertEqual(self.lire()["demande"], "confirm")
        self.ecrire({"confirme": True})
        self.assertEqual(self.resultat(client), {"confirm": int(Gcr.PromptReply.CONTINUE)})

    def test_fin(self):
        client = self.client("close")
        client.communicate(timeout=10)
        self.assertEqual(self.lire(), {"fin": True})

    def test_secret_hors_sortie(self):
        client = self.client("password")
        self.lire()
        self.ecrire({"reponse": "s3cret"})
        self.resultat(client)
        self.assertEqual(self.lire(), {"fin": True})
        self.pont.stdin.close()
        self.pont.stdin = None
        self.lignes.append(self.pont.stdout.read())
        self.pont.wait(timeout=10)
        self.stderr.seek(0)
        self.assertNotIn("s3cret", "".join(self.lignes) + self.stderr.read())

    def test_nom_pris(self):
        second = subprocess.Popen([str(SCRIPT), "--nom", NOM], env=self.env, stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True)
        self.groupes.append(second)
        self.assertEqual(json.loads(second.stdout.readline()), {"perdu": True})
        self.assertEqual(second.wait(timeout=10), 1)


if __name__ == "__main__":
    unittest.main()
