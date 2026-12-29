"""Volumes amovibles — décisions de dunei-volumes, sur des réponses factices d'udisks2 (L3-07, L3-08).

Aucun vrai disque n'est lu ni touché : les objets imitent la réponse de GetManagedObjects, une fois dépaquetée. Le
service parle à un faux udisks2 et à un faux serveur de notifications, sur un bus privé que l'essai lance et arrête.
"""

import copy
import os
import signal
import subprocess
import tempfile
import unittest
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
from pathlib import Path

from gi.repository import Gio, GLib

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "config" / "bin" / "dunei-volumes"
UD = "org.freedesktop.UDisks2."
RACINE = "/org/freedesktop/UDisks2/"
TAILLE = 16008609792


def charger_script():
    """Charge le script comme module, pour en appeler les fonctions.

    Entrées : aucune. Sortie : le module. Erreurs : FileNotFoundError si le script manque. Dépendances : importlib.
    """
    chargeur = SourceFileLoader("dunei_volumes", str(SCRIPT))
    module = module_from_spec(spec_from_loader("dunei_volumes", chargeur))
    chargeur.exec_module(module)
    return module


def cle(nom="sdb", label="SANDISK", format="exfat", montages=(), lecteur=None, bloc=None, partition=None):
    """Construit les objets udisks2 d'une clé à une partition.

    Entrées : nom du bloc entier ; label, format et montages de sa partition ; lecteur, bloc et partition, propriétés à
    remplacer sur chacun. Sortie : dict {chemin: {interface: {propriété: valeur}}}. Erreurs, dépendances : aucune.
    """
    disque, entier = f"{RACINE}drives/{nom}", f"{RACINE}block_devices/{nom}"
    commun = {"Drive": disque, "HintSystem": False, "HintIgnore": False, "ReadOnly": False, "Size": TAILLE,
              "CryptoBackingDevice": "/", "IdLabel": "", "IdUsage": "", "IdType": ""}
    return {
        disque: {UD + "Drive": {"ConnectionBus": "usb", "Id": f"Cle-{nom}", "Serial": nom, "Vendor": "SanDisk",
                                "Model": "Ultra", "Size": TAILLE, "Removable": True, "MediaRemovable": True,
                                "MediaAvailable": True, "Optical": False, "CanPowerOff": True, "SiblingId": "",
                                "MediaCompatibility": [], **(lecteur or {})}},
        entier: {UD + "Block": {**commun, "DeviceNumber": 2064, **(bloc or {})}, UD + "PartitionTable": {"Type": "dos"}},
        entier + "1": {UD + "Block": {**commun, "DeviceNumber": 2065, "IdUsage": "filesystem", "IdType": format,
                                      "IdLabel": label, **(partition or {})},
                       UD + "Partition": {"Table": entier},
                       UD + "Filesystem": {"MountPoints": [list(m.encode()) + [0] for m in montages]}},
    }


class DecisionsTest(unittest.TestCase):
    """Supports admis, actions proposées, noms, tailles et textes."""

    @classmethod
    def setUpClass(cls):
        cls.v = charger_script()

    def seul(self, objets):
        """Rend l'unique support lu. Entrée : objets. Sortie : Support. Erreurs : échec s'il n'y en a pas un seul."""
        supports = self.v.lire_supports(objets)
        self.assertEqual(len(supports), 1)
        return next(iter(supports.values()))

    def test_disque_interne_ignore(self):
        for objets in (cle(lecteur={"ConnectionBus": ""}), cle(bloc={"HintSystem": True}),
                       cle(partition={"HintSystem": True}), cle(montages=("/",)), cle(montages=("/boot",)),
                       cle(lecteur={"Optical": True})):
            self.assertEqual(self.v.lire_supports(objets), {})

    def test_cle_annoncee(self):
        s = self.seul(cle(montages=("/run/media/junei/SANDISK",)))
        self.assertEqual((s.nom, s.taille, s.format), ("SANDISK", TAILLE, "exFAT"))
        self.assertEqual(s.bloc, RACINE + "block_devices/sdb")
        self.assertEqual(s.volumes, (RACINE + "block_devices/sdb1",))
        self.assertEqual(s.montages, ("/run/media/junei/SANDISK",))
        self.assertTrue(s.extinction)
        self.assertEqual(self.v.actions(s), [("default", "Ouvrir"), ("retirer", "Retirer"), ("formater", "Formater")])
        self.assertEqual(self.v.texte("presente", s), ("SANDISK", "14,9 Go, exFAT"))

    def test_sans_nom_prend_le_modele(self):
        self.assertEqual(self.seul(cle(label="")).nom, "SanDisk Ultra")

    def test_nom_sans_balise(self):
        self.assertEqual(self.seul(cle(label="<b>CLE</b>")).nom, "bCLE/b")

    def test_disque_externe(self):
        s = self.seul(cle(lecteur={"MediaRemovable": False}))
        self.assertEqual([a for a, _ in self.v.actions(s)], ["default", "retirer"])

    def test_cle_protegee(self):
        s = self.seul(cle(bloc={"ReadOnly": True}))
        self.assertEqual([a for a, _ in self.v.actions(s)], ["default", "retirer"])

    def test_cle_chiffree_ou_vierge(self):
        chiffree = cle()
        partition = chiffree[RACINE + "block_devices/sdb1"]
        del partition[UD + "Filesystem"]
        partition[UD + "Block"].update(IdUsage="crypto", IdType="crypto_LUKS")
        partition[UD + "Encrypted"] = {"CleartextDevice": "/"}
        vierge = cle()
        del vierge[RACINE + "block_devices/sdb1"]
        for objets, mot in ((chiffree, "chiffrée"), (vierge, "illisible")):
            s = self.seul(objets)
            self.assertEqual([a for a, _ in self.v.actions(s)], ["retirer", "formater"])
            self.assertEqual(self.v.texte("presente", s)[1], f"14,9 Go, {mot}")

    def test_cle_chiffree_ouverte(self):
        objets = cle()
        chiffre = RACINE + "block_devices/sdb1"
        clair = RACINE + "block_devices/dm_2d1"
        objets[clair] = {UD + "Block": {**objets[chiffre][UD + "Block"], "Drive": "/", "CryptoBackingDevice": chiffre},
                         UD + "Filesystem": {"MountPoints": [list(b"/run/media/junei/X\0")]}}
        del objets[chiffre][UD + "Filesystem"]
        objets[chiffre][UD + "Block"]["IdUsage"] = "crypto"
        objets[chiffre][UD + "Encrypted"] = {"CleartextDevice": clair}
        s = self.seul(objets)
        self.assertEqual((s.volumes, s.verrous, s.montages), ((clair,), (chiffre,), ("/run/media/junei/X",)))
        objets[clair][UD + "Filesystem"]["MountPoints"] = [list(b"/\0")]
        self.assertEqual(self.v.lire_supports(objets), {})

    def test_lecteur_sans_support(self):
        for lecteur in ({"MediaAvailable": False}, {"Size": 0}):
            self.assertEqual(self.v.lire_supports(cle(lecteur=lecteur)), {})

    def test_carte_jamais_eteinte(self):
        s = self.seul(cle(lecteur={"ConnectionBus": "sdio", "MediaRemovable": False, "MediaCompatibility": ["flash_sd"]}))
        self.assertTrue(s.formatable)
        self.assertFalse(s.extinction)
        self.assertFalse(self.seul(cle(lecteur={"MediaCompatibility": ["flash_sd"]})).extinction)
        deux = {**cle("sdb", lecteur={"SiblingId": "A"}), **cle("sdc", lecteur={"SiblingId": "A"})}
        self.assertEqual([s.extinction for s in self.v.lire_supports(deux).values()], [False, False])

    def test_nom_exfat(self):
        self.assertEqual(self.v.nom_exfat("SANDISK"), "SANDISK")
        self.assertEqual(self.v.nom_exfat("Photos de vacances"), "Photos de v")
        for vide in ("", "///", "  "):
            self.assertEqual(self.v.nom_exfat(vide), "CLE USB")
        self.assertLessEqual(len(self.v.nom_exfat("😀" * 11).encode("utf-16-le")), 22)

    def test_taille(self):
        self.assertEqual(self.v.taille_lisible(TAILLE), "14,9 Go")
        self.assertEqual(self.v.taille_lisible(256 * 1024**2), "256 Mo")
        self.assertEqual(self.v.taille_lisible(2 * 1024**4), "2 To")

    def test_textes(self):
        s = self.seul(cle())
        attendus = {
            "ecriture": ("SANDISK", "Écriture en cours, ne la débranche pas"),
            "prete": ("Tu peux retirer SANDISK", "Tout est écrit"),
            "occupee": ("SANDISK est encore utilisée", "Ferme les fichiers ouverts, puis réessaie"),
            "confirmer": ("Tout effacer sur SANDISK ?", "14,9 Go, sans retour possible"),
            "formatage": ("SANDISK", "Formatage en cours, ne la débranche pas"),
            "formatee": ("SANDISK est prête", "Vide, en exFAT"),
            "arrachee": ("SANDISK a été débranchée trop tôt", "Des fichiers ont pu être perdus"),
        }
        for etape, attendu in attendus.items():
            self.assertEqual(self.v.texte(etape, s), attendu)
        self.assertEqual(self.v.texte("echec", s, "panne"), ("Échec sur SANDISK", "panne"))


BUS = """<!DOCTYPE busconfig PUBLIC "-//freedesktop//DTD D-Bus Bus Configuration 1.0//EN"
 "http://www.freedesktop.org/standards/dbus/1.0/busconfig.dtd">
<busconfig><type>session</type><listen>unix:dir=%s</listen><auth>EXTERNAL</auth>
<policy context="default"><allow send_destination="*" eavesdrop="true"/><allow eavesdrop="true"/><allow own="*"/></policy>
</busconfig>"""
XML = """<node>
<interface name="org.freedesktop.DBus.ObjectManager"><method name="GetManagedObjects">
  <arg type="a{oa{sa{sv}}}" direction="out"/></method></interface>
<interface name="org.freedesktop.UDisks2.Filesystem">
  <method name="Mount"><arg type="a{sv}" direction="in"/><arg type="s" direction="out"/></method>
  <method name="Unmount"><arg type="a{sv}" direction="in"/></method></interface>
<interface name="org.freedesktop.UDisks2.Encrypted"><method name="Lock"><arg type="a{sv}" direction="in"/></method></interface>
<interface name="org.freedesktop.UDisks2.Drive"><method name="PowerOff"><arg type="a{sv}" direction="in"/></method></interface>
<interface name="org.freedesktop.UDisks2.Block"><method name="Format"><arg type="s" direction="in"/>
  <arg type="a{sv}" direction="in"/></method></interface>
<interface name="org.freedesktop.UDisks2.PartitionTable"><method name="CreatePartitionAndFormat">
  <arg type="t" direction="in"/><arg type="t" direction="in"/><arg type="s" direction="in"/><arg type="s" direction="in"/>
  <arg type="a{sv}" direction="in"/><arg type="s" direction="in"/><arg type="a{sv}" direction="in"/>
  <arg type="o" direction="out"/></method></interface>
<interface name="org.freedesktop.Notifications">
  <method name="Notify"><arg type="s" direction="in"/><arg type="u" direction="in"/><arg type="s" direction="in"/>
    <arg type="s" direction="in"/><arg type="s" direction="in"/><arg type="as" direction="in"/>
    <arg type="a{sv}" direction="in"/><arg type="i" direction="in"/><arg type="u" direction="out"/></method>
  <method name="CloseNotification"><arg type="u" direction="in"/></method></interface>
</node>"""


def variant(nom, valeur):
    """Emballe une propriété factice. Entrées : nom ; valeur. Sortie : GLib.Variant du type qu'emploie udisks2.
    Erreurs : aucune. Dépendances : GLib."""
    if nom == "MountPoints":
        return GLib.Variant("aay", valeur)
    if isinstance(valeur, list):
        return GLib.Variant("as", valeur)
    return GLib.Variant("b" if isinstance(valeur, bool) else "t" if isinstance(valeur, int) else "s", valeur)


class ServiceTest(unittest.TestCase):
    """Le service entier contre les faux services : ordre des appels, notifications, et cas où rien ne doit être effacé."""

    @classmethod
    def setUpClass(cls):
        cls.v = charger_script()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        conf = Path(self.tmp.name) / "bus.conf"
        conf.write_text(BUS % self.tmp.name)
        self.demon = subprocess.Popen(["dbus-daemon", f"--config-file={conf}", "--nofork", "--print-address"],
                                      stdout=subprocess.PIPE, text=True, start_new_session=True)
        self.addCleanup(self.arreter)
        self.adresse = self.demon.stdout.readline().strip()
        self.faux = self.connecter()
        self.objets, self.appels, self.notes, self.fermees, self.ouverts = {}, [], [], [], []
        self.erreurs, self.retenus, self.compteur = {}, {}, 0
        self.noeud = Gio.DBusNodeInfo.new_for_xml(XML)
        self.enregistres = set()
        self.exporter("/org/freedesktop/UDisks2", "org.freedesktop.DBus.ObjectManager")
        self.exporter("/org/freedesktop/Notifications", "org.freedesktop.Notifications")
        self.posseder("org.freedesktop.UDisks2")
        self.posseder("org.freedesktop.Notifications")

    def arreter(self):
        """Tue le bus privé et son groupe. Entrées, sortie, erreurs : aucune. Dépendances : os, signal."""
        os.killpg(self.demon.pid, signal.SIGKILL)
        self.demon.wait()
        self.demon.stdout.close()

    def connecter(self):
        """Ouvre une connexion au bus privé, fermée en fin d'essai. Entrées : aucune. Sortie : la connexion."""
        c = Gio.DBusConnection.new_for_address_sync(
            self.adresse, Gio.DBusConnectionFlags.AUTHENTICATION_CLIENT | Gio.DBusConnectionFlags.MESSAGE_BUS_CONNECTION)
        c.set_exit_on_close(False)
        self.addCleanup(c.close_sync)
        return c

    def nommer(self, methode, *args):
        """Appelle le démon du bus. Entrées : methode, RequestName ou ReleaseName ; args. Sortie : aucune."""
        self.faux.call_sync("org.freedesktop.DBus", "/org/freedesktop/DBus", "org.freedesktop.DBus", methode,
                            GLib.Variant("(su)" if len(args) == 2 else "(s)", args), None, 0, 2000, None)

    def posseder(self, nom):
        """Prend un nom de bus. Entrée : nom. Sortie : aucune."""
        self.nommer("RequestName", nom, 0)

    def exporter(self, chemin, interface):
        """Publie une interface factice, une seule fois. Entrées : chemin, interface. Sortie : aucune."""
        if (chemin, interface) in self.enregistres:
            return
        self.enregistres.add((chemin, interface))
        self.faux.register_object(chemin, self.noeud.lookup_interface(interface), self.repondre, None, None)

    def repondre(self, _bus, _emetteur, chemin, interface, methode, params, invocation):
        """Répond aux appels du service et les consigne. Une méthode de self.retenus attend que l'essai la libère ; une
        méthode de self.erreurs rend cette erreur. Entrées : celles de Gio. Sortie : aucune."""
        args = params.unpack()
        if methode == "GetManagedObjects":
            corps = {c: {i: {n: variant(n, x) for n, x in p.items()} for i, p in o.items()} for c, o in self.objets.items()}
            return invocation.return_value(GLib.Variant("(a{oa{sa{sv}}})", (corps,)))
        if methode == "Notify":
            self.compteur += 1
            self.notes.append({"id": self.compteur, "remplace": args[1], "titre": args[3], "corps": args[4],
                               "actions": args[5][::2], "libelles": args[5][1::2], "indices": args[6]})
            return invocation.return_value(GLib.Variant("(u)", (self.compteur,)))
        if methode == "CloseNotification":
            self.fermees.append(args[0])
            return invocation.return_value(None)
        self.appels.append((methode, chemin.rsplit("/", 1)[1], args))
        if methode in self.retenus:
            self.retenus[methode] = invocation
            return None
        self.conclure(methode, invocation)

    def conclure(self, methode, invocation):
        """Termine un appel udisks2 factice. Entrées : methode, invocation. Sortie : aucune."""
        if methode in self.erreurs:
            return invocation.return_dbus_error("org.freedesktop.UDisks2.Error." + self.erreurs[methode], "refus factice")
        if methode == "Unmount" and (fs := self.objets.get(invocation.get_object_path(), {}).get(UD + "Filesystem")):
            fs["MountPoints"] = fs["MountPoints"][1:]  # un point par appel, comme le vrai
        invocation.return_value({"Mount": GLib.Variant("(s)", ("/run/media/junei/SANDISK",)),
                                 "CreatePartitionAndFormat": GLib.Variant("(o)", ("/nouvelle",))}.get(methode))

    def brancher(self, objets):
        """Publie des objets et le signale. Entrée : objets. Sortie : aucune."""
        self.objets.update(copy.deepcopy(objets))
        for chemin, interfaces in objets.items():
            for i in interfaces:
                if self.noeud.lookup_interface(i):
                    self.exporter(chemin, i)
        self.signaler("InterfacesAdded", GLib.Variant("(oa{sa{sv}})", (next(iter(objets)), {})))

    def debrancher(self, objets):
        """Retire des objets et le signale. Entrée : objets. Sortie : aucune."""
        for chemin in objets:
            self.objets.pop(chemin, None)
            self.signaler("InterfacesRemoved", GLib.Variant("(oas)", (chemin, [])))

    def signaler(self, nom, params, chemin="/org/freedesktop/UDisks2", interface="org.freedesktop.DBus.ObjectManager"):
        """Émet un signal factice. Entrées : nom, params, chemin, interface. Sortie : aucune."""
        self.faux.emit_signal(None, chemin, interface, nom, params)

    def monter(self, chemin, points):
        """Change les points de montage d'un volume et le signale. Entrées : chemin, points. Sortie : aucune."""
        octets = [list(p.encode()) + [0] for p in points]
        self.objets[chemin][UD + "Filesystem"]["MountPoints"] = octets
        self.signaler("PropertiesChanged", GLib.Variant("(sa{sv}as)", (UD + "Filesystem",
                      {"MountPoints": GLib.Variant("aay", octets)}, [])), chemin, "org.freedesktop.DBus.Properties")

    def demarrer(self):
        """Lance le service sur le bus privé, délais raccourcis. Entrées : aucune. Sortie : aucune."""
        self.service = self.v.Volumes(self.connecter(), self.connecter(), self.ouverts.append,
                                      {"releve": 20, "confirmation": 250})
        self.service.demarrer()

    def laisser(self, ms=120):
        """Fait tourner la boucle GLib. Entrée : ms, durée. Sortie : aucune."""
        boucle = GLib.MainLoop()
        GLib.timeout_add(ms, boucle.quit)
        boucle.run()

    def jusqua(self, condition):
        """Attend une condition, 3 s au plus. Entrée : condition. Sortie : aucune. Erreurs : échec passé ce délai."""
        for _ in range(300):
            if condition():
                return
            self.laisser(10)
        self.fail(f"condition jamais remplie ; notes : {self.notes} ; appels : {self.appels}")

    def note(self, corps_ou_titre):
        """Attend que la dernière notification porte ce texte. Entrée : le texte. Sortie : la notification."""
        self.jusqua(lambda: self.notes and corps_ou_titre in (self.notes[-1]["titre"], self.notes[-1]["corps"]))
        return self.notes[-1]

    def choisir(self, action, note=None):
        """Clique sur une action, comme la coque : action émise, puis notification fermée. Entrées : action ; note, la
        dernière par défaut. Sortie : aucune."""
        note = note or self.notes[-1]
        self.assertIn(action, note["actions"])
        self.signaler("ActionInvoked", GLib.Variant("(us)", (note["id"], action)), "/org/freedesktop/Notifications",
                      "org.freedesktop.Notifications")
        self.fermer(note)

    def fermer(self, note):
        """Ferme une notification côté serveur. Entrée : note. Sortie : aucune."""
        self.signaler("NotificationClosed", GLib.Variant("(uu)", (note["id"], 2)), "/org/freedesktop/Notifications",
                      "org.freedesktop.Notifications")

    def prete(self, **options):
        """Service lancé et clé annoncée. Entrées : options de cle. Sortie : ses objets."""
        objets = cle(**options)
        self.demarrer()
        self.laisser()
        self.brancher(objets)
        self.jusqua(lambda: self.notes)
        self.laisser(40)
        return objets

    def noms(self):
        """Méthodes udisks2 appelées, dans l'ordre. Entrées : aucune. Sortie : liste de noms."""
        return [a[0] for a in self.appels]

    def test_branchement_sans_montage(self):
        self.prete()
        self.assertEqual(len(self.notes), 1)
        self.assertEqual(self.notes[0]["corps"], "14,9 Go, exFAT")
        self.assertEqual(self.notes[0]["libelles"], ["Ouvrir", "Retirer", "Formater"])
        self.assertNotIn("suppress-sound", self.notes[0]["indices"])
        self.assertEqual(self.appels, [])

    def test_deja_branchee(self):
        self.objets = cle()
        self.demarrer()
        self.assertTrue(self.note("SANDISK")["indices"]["suppress-sound"])

    def test_ouvrir(self):
        self.prete()
        self.choisir("default")
        self.jusqua(lambda: len(self.notes) == 2)
        self.assertEqual(self.ouverts, ["/run/media/junei/SANDISK"])
        self.assertEqual(self.appels[0][2][0]["options"], "noexec,nosuid,nodev")
        self.assertTrue(self.appels[0][2][0]["auth.no_user_interaction"])
        self.assertTrue(self.notes[1]["indices"]["suppress-sound"])
        self.assertIn("retirer", self.notes[1]["actions"])

    def test_ouvrir_deja_montee(self):
        self.prete(montages=("/run/media/junei/DEJA",))
        self.choisir("default")
        self.jusqua(lambda: self.ouverts)
        self.assertEqual((self.ouverts, self.appels), (["/run/media/junei/DEJA"], []))

    def test_retirer(self):
        objets = self.prete(montages=("/run/media/junei/SANDISK",))
        self.retenus = {"Unmount": None, "PowerOff": None}
        self.choisir("retirer")
        for methode in ("Unmount", "PowerOff"):
            self.jusqua(lambda: self.retenus[methode])
            self.assertEqual(self.note("Écriture en cours, ne la débranche pas")["actions"], [])
            if methode == "Unmount":
                self.assertNotIn("force", self.appels[0][2][0])
                self.monter(RACINE + "block_devices/sdb1", ())
            else:
                self.debrancher(objets)
                self.laisser()
            self.conclure(methode, self.retenus[methode])
        self.note("Tu peux retirer SANDISK")
        self.assertEqual(self.noms(), ["Unmount", "PowerOff"])
        self.laisser()
        self.assertEqual(self.notes[-1]["titre"], "Tu peux retirer SANDISK")
        self.assertNotIn(self.notes[-1]["id"], self.fermees)

    def test_lecteur_de_cartes(self):
        self.prete(montages=("/run/media/junei/SANDISK",), lecteur={"MediaCompatibility": ["flash_sd"]})
        self.choisir("retirer")
        self.note("Tu peux retirer SANDISK")
        self.assertEqual(self.noms(), ["Unmount"])

    def test_occupee(self):
        self.erreurs["Unmount"] = "DeviceBusy"
        self.prete(montages=("/run/media/junei/SANDISK",))
        self.choisir("retirer")
        self.assertIn("retirer", self.note("SANDISK est encore utilisée")["actions"])
        self.assertEqual(self.noms(), ["Unmount"])

    def test_echec_dit(self):
        self.erreurs["Mount"] = "Failed"
        self.prete()
        self.choisir("default")
        self.assertIn("refus factice", self.note("Échec sur SANDISK")["corps"])

    def test_formater(self):
        self.prete(montages=("/run/media/junei/SANDISK",), label="Photos de vacances")
        self.choisir("formater")
        demande = self.note("Tout effacer sur Photos de vacances ?")
        self.assertEqual(demande["libelles"], ["Tout effacer", "Annuler"])
        self.assertTrue(demande["indices"]["resident"] and demande["indices"]["x-dunei-sur-place"])
        self.assertNotIn("default", demande["actions"])
        self.assertEqual(self.appels, [])
        self.choisir("effacer")
        self.note("Vide, en exFAT")
        self.assertEqual(self.noms(), ["Unmount", "Format", "CreatePartitionAndFormat"])
        self.assertEqual(self.appels[1][1:], ("sdb", ("dos", {"auth.no_user_interaction": True})))
        self.assertEqual(self.appels[2][1], "sdb")
        self.assertEqual(self.appels[2][2][2], "0x07")
        self.assertEqual(self.appels[2][2][5], "exfat")
        self.assertEqual(self.appels[2][2][6]["label"], "Photos de v")

    def test_confirmation_sans_effet(self):
        self.prete()
        for geste in ("annuler", "delai", "fermer"):
            self.choisir("formater")
            demande = self.note("Tout effacer sur SANDISK ?")
            self.laisser(30)
            if geste == "annuler":
                self.choisir("annuler")
            elif geste == "fermer":
                self.fermer(demande)
                self.laisser(400)
                self.assertIs(self.notes[-1], demande)
                break
            self.note("14,9 Go, exFAT")
        self.assertEqual(self.appels, [])

    def test_clic_perime(self):
        self.prete()
        self.choisir("formater")
        demande = self.note("Tout effacer sur SANDISK ?")
        self.note("14,9 Go, exFAT")
        self.laisser(30)
        self.choisir("effacer", demande)
        self.laisser()
        self.assertEqual(self.appels, [])

    def test_identite_changee(self):
        self.prete()
        self.choisir("formater")
        self.note("Tout effacer sur SANDISK ?")
        self.objets[RACINE + "drives/sdb"][UD + "Drive"]["Serial"] = "autre"
        self.choisir("effacer")
        self.jusqua(lambda: self.notes[-1]["corps"] != "14,9 Go, sans retour possible")
        self.laisser()
        self.assertEqual(self.appels, [])

    def test_identite_changee_pendant_le_demontage(self):
        self.prete(montages=("/run/media/junei/SANDISK",))
        self.retenus["Unmount"] = None
        self.choisir("formater")
        self.note("Tout effacer sur SANDISK ?")
        self.choisir("effacer")
        self.jusqua(lambda: self.retenus["Unmount"])
        self.objets[RACINE + "drives/sdb"][UD + "Drive"]["Serial"] = "autre"
        self.conclure("Unmount", self.retenus["Unmount"])
        self.note("Échec sur SANDISK")
        self.assertEqual(self.noms(), ["Unmount"])

    def test_carte_arrachee_pendant_le_retrait(self):
        objets = self.prete(montages=("/run/media/junei/SANDISK",), lecteur={"MediaCompatibility": ["flash_sd"]})
        self.retenus["Unmount"] = None
        self.choisir("retirer")
        self.jusqua(lambda: self.retenus["Unmount"])
        self.debrancher(objets)
        self.conclure("Unmount", self.retenus["Unmount"])
        self.note("SANDISK a été débranchée trop tôt")
        self.assertNotIn("Tu peux retirer SANDISK", [n["titre"] for n in self.notes])

    def test_encore_montee_apres_le_retrait(self):
        self.prete(montages=("/run/media/junei/A", "/run/media/junei/B"), lecteur={"MediaCompatibility": ["flash_sd"]})
        self.choisir("retirer")
        self.note("SANDISK est encore utilisée")

    def test_arrachee(self):
        self.debrancher(self.prete(montages=("/run/media/junei/SANDISK",)))
        self.assertEqual(self.note("SANDISK a été débranchée trop tôt")["actions"], [])

    def test_debranchee_sans_montage(self):
        self.debrancher(self.prete())
        self.jusqua(lambda: self.fermees == [1])
        self.assertEqual(len(self.notes), 1)

    def test_arrachee_pendant_formatage(self):
        objets = self.prete()
        self.retenus["Format"] = None
        self.choisir("formater")
        self.note("Tout effacer sur SANDISK ?")
        self.choisir("effacer")
        self.jusqua(lambda: self.retenus["Format"])
        self.debrancher(objets)
        self.laisser()
        self.erreurs["Format"] = "Failed"
        self.conclure("Format", self.retenus["Format"])
        self.note("SANDISK a été débranchée trop tôt")
        self.brancher(objets)
        self.note("14,9 Go, exFAT")

    def test_ejectee_ailleurs(self):
        objets = self.prete(montages=("/run/media/junei/SANDISK",))
        self.monter(RACINE + "block_devices/sdb1", ())
        self.debrancher(objets)
        self.jusqua(lambda: self.fermees)
        self.assertEqual(len(self.notes), 1)

    def test_deux_cles(self):
        self.prete()
        self.brancher(cle("sdc", label="AUTRE"))
        self.note("AUTRE")
        self.laisser(30)
        self.choisir("retirer", self.notes[0])
        self.note("Tu peux retirer SANDISK")
        self.assertEqual([(a[0], a[1]) for a in self.appels], [("PowerOff", "sdb")])
        self.assertEqual(sum(n["titre"] == "AUTRE" for n in self.notes), 1)

    def test_action_de_la_seconde_cle(self):
        self.prete()
        self.brancher(cle("sdc", label="AUTRE"))
        self.note("AUTRE")
        self.laisser(30)
        self.choisir("retirer")
        self.note("Tu peux retirer AUTRE")
        self.assertEqual([(a[0], a[1]) for a in self.appels], [("PowerOff", "sdc")])

    def test_action_non_proposee(self):
        self.prete()
        self.signaler("ActionInvoked", GLib.Variant("(us)", (self.notes[0]["id"], "effacer")),
                      "/org/freedesktop/Notifications", "org.freedesktop.Notifications")
        self.laisser()
        self.assertEqual(self.appels, [])

    def test_coque_redemarree(self):
        self.prete()
        self.nommer("ReleaseName", "org.freedesktop.Notifications")
        self.laisser()
        self.posseder("org.freedesktop.Notifications")
        self.jusqua(lambda: len(self.notes) == 2)
        self.assertEqual((self.notes[1]["titre"], self.notes[1]["indices"]["suppress-sound"]), ("SANDISK", True))

    def test_ecartee_ne_revient_pas(self):
        self.prete()
        self.fermer(self.notes[0])
        self.laisser(40)
        self.monter(RACINE + "block_devices/sdb1", ("/run/media/junei/SANDISK",))
        self.nommer("ReleaseName", "org.freedesktop.Notifications")
        self.posseder("org.freedesktop.Notifications")
        self.laisser()
        self.assertEqual(len(self.notes), 1)


if __name__ == "__main__":
    unittest.main()
