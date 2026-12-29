"""Volumes amovibles — décisions de dunei-volumes, sur des réponses factices d'udisks2 (L3-07, L3-08).

Aucun vrai disque n'est lu ni touché : les objets imitent la réponse de GetManagedObjects, une fois dépaquetée.
"""

import unittest
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
from pathlib import Path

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
            "prete": ("Tu peux retirer SANDISK", ""),
            "occupee": ("SANDISK est encore utilisée", "Ferme les fichiers ouverts, puis réessaie"),
            "confirmer": ("Tout effacer sur SANDISK ?", "14,9 Go, sans retour possible"),
            "formatage": ("SANDISK", "Formatage en cours, ne la débranche pas"),
            "formatee": ("SANDISK est prête", "Vide, en exFAT"),
            "arrachee": ("SANDISK a été débranchée trop tôt", "Des fichiers ont pu être perdus"),
        }
        for etape, attendu in attendus.items():
            self.assertEqual(self.v.texte(etape, s), attendu)
        self.assertEqual(self.v.texte("echec", s, "panne"), ("Échec sur SANDISK", "panne"))


if __name__ == "__main__":
    unittest.main()
