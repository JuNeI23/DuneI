"""Tests de curseurs.py : extraction limitée et vérifiée des sources des thèmes de curseurs (L2-43)."""

import hashlib
import io
import tarfile
import tempfile
import unittest
from collections.abc import Mapping
from pathlib import Path

from curseurs import extraire, verifier


def archive(membres: Mapping[str, str | tuple[str]]) -> bytes:
    """Archive tar.gz factice : un texte devient un fichier, un tuple (cible,) un lien symbolique relatif."""
    tampon = io.BytesIO()
    with tarfile.open(fileobj=tampon, mode="w:gz") as tar:
        for nom, contenu in membres.items():
            info = tarfile.TarInfo(nom)
            if isinstance(contenu, tuple):
                info.type, info.linkname = tarfile.SYMTYPE, contenu[0]
                tar.addfile(info)
            else:
                donnees = contenu.encode()
                info.size = len(donnees)
                tar.addfile(info, io.BytesIO(donnees))
    return tampon.getvalue()


SOURCE = {"racine": "B-2.0.7", "chemins": ["svg/modern", "render.json", "LICENSE"]}
MEMBRES = {"B-2.0.7/svg/groups/shared/xterm.svg": "<svg>x</svg>",
           "B-2.0.7/svg/modern/xterm.svg": ("../groups/shared/xterm.svg",),
           "B-2.0.7/svg/groups/modern/wait/wait-01.svg": "<svg>w</svg>",
           "B-2.0.7/svg/modern/wait": ("../groups/modern/wait",),
           "B-2.0.7/svg/original/left_ptr.svg": "<svg>o</svg>",
           "B-2.0.7/render.json": "{}", "B-2.0.7/LICENSE": "GPL", "B-2.0.7/README.md": "lisez"}


class ExtraireTest(unittest.TestCase):
    def setUp(self):
        self.dest = Path(tempfile.mkdtemp()) / "bibata"

    def test_garde_les_seuls_chemins_nommes(self):
        ecrits = extraire(archive(MEMBRES), SOURCE, self.dest)
        self.assertEqual(sorted(ecrits), ["LICENSE", "render.json", "svg/modern/wait/wait-01.svg",
                                          "svg/modern/xterm.svg"])
        self.assertFalse((self.dest / "README.md").exists())
        self.assertFalse((self.dest / "svg/original").exists())

    def test_lien_resolu_en_fichier(self):
        extraire(archive(MEMBRES), SOURCE, self.dest)
        f = self.dest / "svg/modern/xterm.svg"
        self.assertFalse(f.is_symlink())
        self.assertEqual(f.read_text(), "<svg>x</svg>")

    def test_ancien_contenu_remplace(self):
        (self.dest / "svg").mkdir(parents=True)
        (self.dest / "svg/perime.svg").write_text("vieux")
        extraire(archive(MEMBRES), SOURCE, self.dest)
        self.assertFalse((self.dest / "svg/perime.svg").exists())

    def test_chemin_absent_refuse(self):
        with self.assertRaisesRegex(ValueError, "LICENSE"):
            extraire(archive({k: v for k, v in MEMBRES.items() if not k.endswith("LICENSE")}), SOURCE, self.dest)

    def test_lien_hors_archive_refuse(self):
        membres = dict(MEMBRES, **{"B-2.0.7/svg/modern/evade.svg": ("../../../../etc/passwd",)})
        with self.assertRaisesRegex(ValueError, "evade"):
            extraire(archive(membres), SOURCE, self.dest)


class VerifierTest(unittest.TestCase):
    def test_somme_juste(self):
        verifier(b"abc", hashlib.sha256(b"abc").hexdigest())

    def test_somme_fausse_refusee_avec_la_reelle(self):
        with self.assertRaisesRegex(ValueError, hashlib.sha256(b"abc").hexdigest()):
            verifier(b"abc", "0" * 64)


if __name__ == "__main__":
    unittest.main()
