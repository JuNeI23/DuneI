"""Fragment machine — config/hypr/modules/machine.lua exécuté par Lua dans un dossier imitant ~/.config/hypr."""

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests.test_hyprland_clavier import FAKE

# Le faux hl du module clavier ne connaît pas les appels propres au matériel : ils sont ici muets.
MATERIEL = "hl.monitor = function() end\nhl.env = function() end\n"

ROOT = Path(__file__).resolve().parent.parent
LUA = shutil.which("lua") or shutil.which("luajit")


@unittest.skipUnless(LUA, "aucun interpréteur Lua")
class MachineTest(unittest.TestCase):
    """Lecture du nom d'hôte et chargement du fragment machine."""

    def lua(self, code: str, hostname: str | None = None, machines: dict | None = None) -> subprocess.CompletedProcess:
        """Exécute code après require("modules.machine").

        Entrées : code — Lua à exécuter, qui voit M (le module) et HOST (le fichier du nom d'hôte) ;
                  hostname — contenu du fichier HOST, absent si None ; machines — nom → contenu des fragments.
        Sortie : le processus terminé, sans vérification du code de retour.
        """
        with tempfile.TemporaryDirectory() as tmp:
            hypr = Path(tmp)
            (hypr / "modules").symlink_to(ROOT / "config" / "hypr" / "modules")
            (hypr / "machines").mkdir()
            for name, body in (machines or {}).items():
                (hypr / "machines" / f"{name}.lua").write_text(body, encoding="utf-8")
            host = hypr / "hostname"
            if hostname is not None:
                host.write_text(hostname, encoding="utf-8")
            script = (f'package.path = "{hypr}/?.lua;{hypr}/?/init.lua"\n'
                      f'HOST = "{host}"\nM = require("modules.machine")\n' + code)
            return subprocess.run([LUA, "-e", script], capture_output=True, text=True)

    def out(self, code: str, **kw) -> str:
        """Exécute code, exige un succès et rend la sortie standard sans espaces de fin."""
        res = self.lua(code, **kw)
        self.assertEqual(res.returncode, 0, res.stderr)
        return res.stdout.strip()

    def test_default_file(self):
        self.assertEqual(self.out("print(M.file)"), "/etc/hostname")

    def test_hostname(self):
        self.assertEqual(self.out("print(M.hostname(HOST))", hostname="caladan\n"), "caladan")

    def test_hostname_trims(self):
        self.assertEqual(self.out("print(M.hostname(HOST))", hostname="  caladan \n"), "caladan")

    def test_hostname_lowercases(self):
        self.assertEqual(self.out("print(M.hostname(HOST))", hostname="Caladan\n"), "caladan")

    def test_hostname_absent(self):
        self.assertEqual(self.out("print(M.hostname(HOST))"), "nil")

    def test_hostname_empty(self):
        self.assertEqual(self.out("print(M.hostname(HOST))", hostname=""), "nil")

    def test_hostname_rejects_dot(self):
        self.assertEqual(self.out("print(M.hostname(HOST))", hostname="caladan.local\n"), "nil")

    def test_hostname_rejects_path(self):
        self.assertEqual(self.out("print(M.hostname(HOST))", hostname="../x\n"), "nil")

    def test_load_without_fragment(self):
        self.assertEqual(self.out("print(M.load(HOST))", hostname="arrakis\n", machines={"caladan": "error('lu')"}), "nil")

    def test_load_fragment(self):
        self.assertEqual(self.out("print(M.load(HOST), LOADED)", hostname="caladan\n",
                                  machines={"caladan": "LOADED = true"}), "caladan\ttrue")

    def test_load_hyphenated_name(self):
        self.assertEqual(self.out("print(M.load(HOST), LOADED)", hostname="mon-pc\n",
                                  machines={"mon-pc": "LOADED = true"}), "mon-pc\ttrue")

    def test_load_propagates_error(self):
        res = self.lua("M.load(HOST)", hostname="caladan\n", machines={"caladan": "error('panne du fragment')"})
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("panne du fragment", res.stderr)


@unittest.skipUnless(LUA, "aucun interpréteur Lua")
class FragmentReelTest(unittest.TestCase):
    """Fragments réels de config/hypr/machines, appliqués après le module clavier avec le faux hl."""

    def liaisons(self, machine: str) -> dict[str, str]:
        """Liaisons en vigueur après le module clavier puis le fragment de la machine.

        Entrée : machine — nom du fragment dans config/hypr/machines.
        Sortie : combinaison → description, après avoir rejoué dans l'ordre les bind et unbind imprimés.
        Erreurs : AssertionError si Lua échoue. Dépendances : FAKE, generated/hyprland-binds.lua.
        """
        with tempfile.TemporaryDirectory() as tmp:
            hypr = Path(tmp)
            (hypr / "generated").mkdir()
            shutil.copy(ROOT / "generated" / "hyprland-binds.lua", hypr / "generated")
            for d in ("modules", "donnees", "machines"):
                (hypr / d).symlink_to(ROOT / "config" / "hypr" / d)
            script = (f'package.path = "{hypr}/?.lua"\n' + FAKE + MATERIEL +
                      f'require("modules.clavier").apply()\ndofile("{hypr}/machines/{machine}.lua")\n')
            res = subprocess.run([LUA, "-e", script], capture_output=True, text=True)
        self.assertEqual(res.returncode, 0, res.stderr)
        actives = {}
        for ligne in res.stdout.splitlines():
            champs = ligne.split("\t")
            if champs[0] == "bind":
                actives[champs[1]] = champs[-1]
            elif champs[0] == "unbind":
                actives.pop(champs[1], None)
        return actives

    def test_arrakis_core_aide_memoire(self):
        # Hyprland 0.57 lit le symbole d'une touche sans ses modificateurs : sous AZERTY, Shift + « : »
        # donne colon, jamais slash. La liaison vise donc la touche physique (D159).
        liens = self.liaisons("arrakis-core")
        self.assertEqual(liens.get("SUPER + SHIFT + code:60"), "Session : Ces raccourcis")
        self.assertNotIn("SUPER + slash", liens)

    def test_caladan_aide_memoire(self):
        self.assertEqual(self.liaisons("caladan").get("SUPER + slash"), "Session : Ces raccourcis")


if __name__ == "__main__":
    unittest.main()
