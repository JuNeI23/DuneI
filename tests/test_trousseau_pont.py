"""Pont du trousseau — dunei-trousseau-prompter lancé sur un bus de session privé (dbus-run-session), face au client
réel de gcr-4 (Gcr.SystemPrompt.open_for_prompter) joué dans un processus séparé sur le même bus, face à un client
D-Bus brut pour les appels hors séquence, puis de bout en bout face au vrai gnome-keyring-daemon, dans des dossiers
temporaires et un environnement vidé, sans jamais atteindre la session réelle."""

import importlib.machinery
import importlib.util
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "config" / "bin" / "dunei-trousseau-prompter"
NOM = "org.dunei.EssaiPrompter"
DONNEES = ROOT / "tests" / "donnees" / "trousseau"  # propriétés relevées sur le démon et l'agent réels
TYPELIB = Path("/usr/lib/girepository-1.0/Gcr-4.typelib")
DISPONIBLE = shutil.which("dbus-run-session") is not None and TYPELIB.exists()
DEMON_DISPONIBLE = DISPONIBLE and all(shutil.which(o) for o in ("gnome-keyring-daemon", "secret-tool"))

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

# Client D-Bus brut : exporte le rappel, joue des appels hors séquence et écrit le nom de chaque erreur reçue.
BRUT = """
import base64, json, secrets, sys
from gi.repository import Gio, GLib
nom, chemin = sys.argv[1], "/org/dunei/Rappel"
XML = '<node><interface name="org.gnome.keyring.internal.Prompter.Callback"><method name="PromptReady">' \
      '<arg type="s" direction="in"/><arg type="a{sv}" direction="in"/><arg type="s" direction="in"/></method>' \
      '<method name="PromptDone"/></interface></node>'
bus, boucle, recus = Gio.bus_get_sync(Gio.BusType.SESSION, None), GLib.MainLoop(), []
def appel(_b, _c, _p, _i, methode, parametres, invocation):
    recus.append([methode] + (list(parametres)[:1] if methode == "PromptReady" else []))
    invocation.return_value(None)
    boucle.quit()
bus.register_object(chemin, Gio.DBusNodeInfo.new_for_xml(XML).interfaces[0], appel, None, None)
def prompter(methode, *args, signature):
    try:
        bus.call_sync(nom, "/org/gnome/keyring/Prompter", "org.gnome.keyring.internal.Prompter", methode,
                      GLib.Variant(signature, args), None, Gio.DBusCallFlags.NONE, 5000, None)
        return "ok"
    except GLib.Error as erreur:
        return Gio.DBusError.get_remote_error(erreur)
public = base64.b64encode(pow(2, secrets.randbits(256), 2 ** 1536 - 1).to_bytes(192, "big")).decode()
sortie = [prompter("PerformPrompt", chemin, "password", {}, "x", signature="(osa{sv}s)")]
sortie.append(prompter("BeginPrompting", chemin, signature="(o)")); boucle.run()
sortie.append(prompter("BeginPrompting", chemin, signature="(o)"))
sortie.append(prompter("PerformPrompt", chemin, "password", {}, "illisible", signature="(osa{sv}s)"))
sortie.append(prompter("PerformPrompt", chemin, "autre", {}, "[sx-aes-1]\\npublic=" + public, signature="(osa{sv}s)"))
sortie.append(prompter("PerformPrompt", chemin, "password", {}, "[sx-aes-1]\\npublic=" + public,
                       signature="(osa{sv}s)"))
sortie.append(prompter("PerformPrompt", chemin, "password", {}, "[sx-aes-1]\\npublic=" + public,
                       signature="(osa{sv}s)"))
print(json.dumps(sortie), flush=True)
boucle.run()
sortie = prompter("StopPrompting", chemin, signature="(o)")
boucle.run()
print(json.dumps({"stop": sortie, "recus": recus}), flush=True)
"""

# Pilote de bout en bout, exécuté dans dbus-run-session : le pont, puis gnome-keyring-daemon et secret-tool. Le
# pont répond aux demandes de mot de passe dans l'ordre de RÉPONSES ; le pilote écrit un bilan JSON.
DEMON = """
import json, subprocess, sys, threading, time
from gi.repository import Gio, GLib
pont, reponses, demandes = sys.argv[1], ["essai1", "faux", "essai1"], []
bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
proc = subprocess.Popen([pont], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
assert json.loads(proc.stdout.readline()) == {"pret": True}
def repondre():
    for ligne in proc.stdout:
        message = json.loads(ligne)
        demandes.append(message)
        if message.get("demande") == "password":
            proc.stdin.write(json.dumps({"reponse": reponses.pop(0)}) + "\\n")
        elif message.get("demande"):
            proc.stdin.write(json.dumps({"annule": True}) + "\\n")
        proc.stdin.flush()
threading.Thread(target=repondre, daemon=True).start()
def demon():
    d = subprocess.Popen(["gnome-keyring-daemon", "--foreground", "--components=secrets"],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(100):
        if bus.call_sync("org.freedesktop.DBus", "/org/freedesktop/DBus", "org.freedesktop.DBus", "NameHasOwner",
                         GLib.Variant("(s)", ("org.freedesktop.secrets",)), None, 0, -1, None)[0]:
            return d
        time.sleep(0.1)
    raise SystemExit("démon absent")
d = demon()
store = subprocess.run(["secret-tool", "store", "--label=essai", "a", "b"], input="valeur", text=True, timeout=30)
d.terminate(); d.wait(timeout=10)
d = demon()
lookup = subprocess.run(["secret-tool", "lookup", "a", "b"], capture_output=True, text=True, timeout=30)
d.terminate(); d.wait(timeout=10)
proc.stdin.close(); proc.wait(timeout=10)
print(json.dumps({"store": store.returncode, "lookup": lookup.stdout, "demandes": demandes}), flush=True)
"""


def charger_pont():
    """Charge le script du pont comme module, pour atteindre sa fonction pure traduire.

    sys.dont_write_bytecode empêche l'écriture d'un __pycache__ dans config/bin, que make install et shellcheck
    liraient comme un exécutable de plus.
    """
    sys.dont_write_bytecode = True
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
                         {"titre": "Créer le trousseau", "message": "M", "description": "D", "avertissement": "",
                          "nouveau": True})
        self.assertEqual(traduire({}), {"titre": "Ouvrir le trousseau", "message": "", "description": "",
                                        "avertissement": "", "nouveau": False})

    def test_titres_releves(self):
        titre = charger_pont().titre
        self.assertEqual(titre({"title": "Archive protégée"}), "Ouvrir l'archive")
        attendus = {"creer": "Créer le trousseau", "ouvrir": "Ouvrir le trousseau", "cle-ssh": "Ouvrir la clé"}
        for nom, attendu in attendus.items():
            with self.subTest(nom):
                proprietes = json.loads((DONNEES / f"{nom}.json").read_text(encoding="utf-8"))
                self.assertEqual(titre(proprietes), attendu)

    def test_mot_de_passe_remis(self):
        client = self.client("password")
        demande = self.lire()
        self.assertEqual((demande["demande"], demande["message"], demande["titre"]), ("password", "M", "Ouvrir le trousseau"))
        self.ecrire({"reponse": "s3cret"})
        self.assertEqual(self.resultat(client), {"password": "s3cret"})

    def test_deux_lignes_en_une_ecriture(self):
        """Deux lignes écrites d'un coup sont traitées au même réveil : la seconde ne reste pas dans un tampon."""
        client = self.client("password")
        self.lire()
        self.pont.stdin.write('pas du json\n{"reponse": "s3cret"}\n')
        self.pont.stdin.flush()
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
        self.assertEqual(client.returncode, 0)
        self.assertEqual(self.lire(), {"fin": True})

    def test_entree_fermee_en_demande(self):
        client = self.client("password")
        self.assertEqual(self.lire()["demande"], "password")
        self.pont.stdin.close()
        self.pont.stdin = None
        self.assertEqual(self.resultat(client), {"password": None})
        self.assertEqual(self.pont.wait(timeout=10), 0)

    def test_coque_morte_en_demande(self):
        # Bus tenu par un sleep, pour qu'il survive au premier pont : la relance doit acquérir le nom.
        adresse = Path(self.tmp.name) / "adresse-durable"
        tenue = subprocess.Popen(["dbus-run-session", "--", "sh", "-c",
                                  'echo "$DBUS_SESSION_BUS_ADDRESS" > "$1.tmp"; mv "$1.tmp" "$1"; exec sleep 120',
                                  "sh", str(adresse)], start_new_session=True)
        self.groupes.append(tenue)
        for _ in range(100):
            if adresse.exists():
                break
            time.sleep(0.05)
        self.env["DBUS_SESSION_BUS_ADDRESS"] = adresse.read_text().strip()
        pont = subprocess.Popen([str(SCRIPT), "--nom", NOM], env=self.env, stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True)
        self.groupes.append(pont)
        self.assertEqual(json.loads(pont.stdout.readline()), {"pret": True})
        client = self.client("password")
        self.assertEqual(json.loads(pont.stdout.readline())["demande"], "password")
        pont.stdin.close()
        pont.stdout.close()
        pont.stdin = pont.stdout = None
        self.assertEqual(self.resultat(client), {"password": None})
        self.assertEqual(pont.wait(timeout=10), 0)
        erreur = pont.stderr.read()
        self.assertNotIn("Traceback", erreur)  # arrêt sur tube rompu sans exception
        relance = subprocess.Popen([str(SCRIPT), "--nom", NOM], env=self.env, stdin=subprocess.PIPE,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True)
        self.groupes.append(relance)
        self.assertEqual(json.loads(relance.stdout.readline()), {"pret": True})

    def test_surrogat_vaut_annulation(self):
        client = self.client("password")
        self.lire()
        self.pont.stdin.write('{"reponse": "\\ud800"}\n')
        self.pont.stdin.flush()
        self.assertEqual(self.resultat(client), {"password": None})

    def test_appels_hors_sequence(self):
        brut = subprocess.Popen([sys.executable, "-c", BRUT, NOM], env=self.env, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, text=True, start_new_session=True)
        self.groupes.append(brut)
        echec, invalide = "org.freedesktop.DBus.Error.Failed", "org.freedesktop.DBus.Error.InvalidArgs"
        self.assertEqual(json.loads(brut.stdout.readline()), [echec, "ok", echec, invalide, invalide, "ok", echec])
        self.assertEqual(self.lire()["demande"], "password")
        self.ecrire({"annule": True})
        sortie, erreur = brut.communicate(timeout=10)
        self.assertEqual(json.loads(sortie), {"stop": "ok", "recus": [["PromptReady", ""], ["PromptReady", "no"],
                                                                        ["PromptDone"]]}, erreur)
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


# Endurance, exécutée dans dbus-run-session : un coffre créé, puis N ouvertures, chacune après un verrouillage par
# l'API Secret Service, donc N sessions de demandes et N échanges Diffie-Hellman neufs. Écrit le nombre de succès.
LONG = """
import json, subprocess, sys, threading, time
from gi.repository import Gio, GLib
pont, n = sys.argv[1], int(sys.argv[2])
bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
proc = subprocess.Popen([pont], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
assert json.loads(proc.stdout.readline()) == {"pret": True}
def repondre():
    for ligne in proc.stdout:
        if json.loads(ligne).get("demande"):
            proc.stdin.write(json.dumps({"reponse": "essai1"}) + "\\n")
            proc.stdin.flush()
threading.Thread(target=repondre, daemon=True).start()
d = subprocess.Popen(["gnome-keyring-daemon", "--foreground", "--components=secrets"],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
def service(methode, args, signature):
    return bus.call_sync("org.freedesktop.secrets", "/org/freedesktop/secrets", "org.freedesktop.Secret.Service",
                         methode, GLib.Variant(signature, args), None, 0, -1, None)
for _ in range(100):
    try:
        service("ReadAlias", ("default",), "(s)")
        break
    except GLib.Error:
        time.sleep(0.1)
subprocess.run(["secret-tool", "store", "--label=essai", "a", "b"], input="valeur", text=True, timeout=30, check=True)
coffre = service("ReadAlias", ("default",), "(s)")[0]
reussites = 0
for _ in range(n):
    service("Lock", ([coffre],), "(ao)")
    sortie = subprocess.run(["secret-tool", "lookup", "a", "b"], capture_output=True, text=True, timeout=30)
    reussites += sortie.stdout == "valeur"
d.terminate(); d.wait(timeout=10)
proc.stdin.close(); proc.wait(timeout=10)
print(json.dumps({"reussites": reussites, "n": n}), flush=True)
"""


def environnement_vide(tmp: str) -> dict:
    """Environnement d'essai limité à PATH, LANG, HOME et aux quatre dossiers XDG, tous créés dans tmp."""
    dossiers = {v: str(Path(tmp) / v.lower()) for v in
                ("XDG_DATA_HOME", "XDG_RUNTIME_DIR", "XDG_CONFIG_HOME", "XDG_CACHE_HOME")}
    for chemin in dossiers.values():
        os.makedirs(chemin, mode=0o700)
    return {"PATH": os.environ["PATH"], "LANG": "C.UTF-8", "HOME": tmp, **dossiers}


def piloter(script: str, args: list, env: dict, delai: int) -> tuple[subprocess.Popen, str, str]:
    """Lance un pilote dans dbus-run-session, attend sa fin, tue son groupe, et rend (processus, sortie, erreur)."""
    pilote = subprocess.Popen(["dbus-run-session", "--", sys.executable, "-c", script, *args], env=env,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True)
    try:
        sortie, erreur = pilote.communicate(timeout=delai)
    finally:
        try:
            os.killpg(pilote.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    return pilote, sortie, erreur


@unittest.skipUnless(DEMON_DISPONIBLE, "gnome-keyring-daemon ou secret-tool absent")
class TrousseauDemonTest(unittest.TestCase):
    """De bout en bout avec gnome-keyring-daemon (client gcr-3) : création d'un coffre par secret-tool store, puis,
    démon relancé, ouverture par secret-tool lookup après un mot de passe faux. Tout vit dans un dossier temporaire
    (HOME, XDG_*), sous un environnement vidé : ni le vrai coffre ni /run/user ne sont atteints."""

    def test_coffre_cree_puis_ouvert(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = environnement_vide(tmp)
            pilote, sortie, erreur = piloter(DEMON, [str(SCRIPT)], env, 90)
            self.assertEqual(pilote.returncode, 0, erreur)
            bilan = json.loads(sortie.splitlines()[-1])
            genres = [(d.get("demande"), bool(d.get("avertissement"))) for d in bilan["demandes"] if "demande" in d]
            self.assertEqual(bilan["store"], 0)
            self.assertEqual(bilan["lookup"], "valeur")
            self.assertEqual(genres, [("password", False), ("password", False), ("password", True)])
            self.assertTrue(bilan["demandes"][0]["nouveau"])
            self.assertTrue(list((Path(env["XDG_DATA_HOME"]) / "keyrings").glob("*.keyring")))
            for secret in ("essai1", "faux"):
                self.assertNotIn(secret, erreur)


@unittest.skipUnless(DEMON_DISPONIBLE and os.environ.get("DUNEI_ESSAI_LONG") == "1",
                     "endurance sur demande seulement : DUNEI_ESSAI_LONG=1")
class TrousseauEnduranceTest(unittest.TestCase):
    """Quelques centaines d'ouvertures face au vrai démon : chaque session tire une paire Diffie-Hellman neuve, et le
    secret partagé commence par un octet nul une fois sur 256 environ. Toutes doivent rendre la valeur, ce qui
    éprouve la forme sans zéro de tête du secret face au démon."""

    def test_ouvertures_repetees(self):
        n = int(os.environ.get("DUNEI_ESSAI_N", "400"))
        with tempfile.TemporaryDirectory() as tmp:
            pilote, sortie, erreur = piloter(LONG, [str(SCRIPT), str(n)], environnement_vide(tmp), 30 + n)
            self.assertEqual(pilote.returncode, 0, erreur)
            self.assertEqual(json.loads(sortie.splitlines()[-1]), {"reussites": n, "n": n})


if __name__ == "__main__":
    unittest.main()
