"""Module agencement (L2-102) — exécuté par Lua avec un faux hl ; fichier d'état écrit dans un dossier temporaire,
couvercle imposé par la commande d'état du module couvercle."""

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LUA = shutil.which("lua") or shutil.which("luajit")

PORTABLE = "Lenovo Group Limited 0x403D"
TERRA = "WOR TERRA 6422W WLCD1003237"

# Faux hl : MONITORS est la liste rendue par get_monitors({ all = true }), chaque écran { nom, description, actif } ;
# get_monitors() sans argument ne rend que les actifs, comme Hyprland 0.57. Chaque effet imprime une ligne.
FAKE = r"""
MONITORS = {}
hl = {
    get_monitors = function(o)
        local t = {}
        for _, m in ipairs(MONITORS) do
            if (o and o.all) or m[3] ~= false then
                t[#t + 1] = { name = m[1], description = m[2], enabled = m[3] ~= false }
            end
        end
        return t
    end,
    monitor = function(r)
        if r.disabled then print("monitor", r.output, "eteint")
        else print("monitor", r.output, r.mode, r.position, tostring(r.scale), tostring(r.transform)) end
    end,
    exec_cmd = function(c) print("exec", c) end,
}
require("modules.couvercle").etat = "echo 'b false'"
M = require("modules.agencement")
"""

ENTREE = '''return {{
  version = 1,
  ensembles = {{
    ["{p}|{t}"] = {{
      ["{p}"] = {{ mode = "1920x1200@60", x = 1680, y = 0, echelle = 1.25, rotation = 0, allume = {a} }},
      ["{t}"] = {{ mode = "1680x1050@59.95", x = 0, y = 0, echelle = 1, rotation = 0, allume = {b} }},
    }},
  }},
}}
'''

DEUX = f'MONITORS = {{ {{ "eDP-1", "{PORTABLE}" }}, {{ "HDMI-A-1", "{TERRA}" }} }}\n'


@unittest.skipUnless(LUA, "aucun interpréteur Lua")
class AgencementTest(unittest.TestCase):
    """Agencement de l'ensemble branché émis par hl.monitor, lu dans le fichier d'état."""

    def lines(self, code: str, fichier: str | None = None) -> list[list[str]]:
        """Exécute code après le faux hl et rend les lignes imprimées, découpées sur les tabulations.

        Entrées : code, Lua exécuté après FAKE ; fichier, contenu du fichier d'état (None : absent).
        Sortie : lignes découpées. Erreurs : AssertionError si Lua échoue. Dépendances : lua, FAKE.
        """
        with tempfile.TemporaryDirectory() as tmp:
            hypr = Path(tmp)
            (hypr / "modules").symlink_to(ROOT / "config" / "hypr" / "modules")
            etat = hypr / "ecrans.lua"
            if fichier is not None:
                etat.write_text(fichier, encoding="utf-8")
            self.temoin = hypr / "X"
            script = (f'package.path = "{hypr}/?.lua"\n' + FAKE + f'M.fichier = "{etat}"\nTEMOIN = "{self.temoin}"\n'
                      + code)
            res = subprocess.run([LUA, "-e", script], capture_output=True, text=True, cwd=tmp)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.existe = self.temoin.exists()
            return [l.split("\t") for l in res.stdout.splitlines()]

    def test_ensemble_connu(self):
        out = self.lines(DEUX + "M.apply()\n", ENTREE.format(p=PORTABLE, t=TERRA, a="true", b="true"))
        self.assertEqual(sorted(out), [["monitor", f"desc:{PORTABLE}", "1920x1200@60", "1680x0", "1.25", "0"],
                                       ["monitor", f"desc:{TERRA}", "1680x1050@59.95", "0x0", "1", "0"]])

    def test_ensemble_inconnu(self):
        out = self.lines(f'MONITORS = {{ {{ "eDP-1", "{PORTABLE}" }} }}\nM.apply()\n',
                         ENTREE.format(p=PORTABLE, t=TERRA, a="true", b="true"))
        self.assertEqual(out, [])

    def test_fichier_absent(self):
        self.assertEqual(self.lines(DEUX + "M.apply()\n"), [])

    def test_fichier_illisible(self):
        for texte in ("return {", "return { version = 2, ensembles = {} }", "return 3", "return { version = 1 }"):
            out = self.lines(DEUX + "M.apply()\n", texte)
            self.assertEqual(len(out), 1, texte)
            self.assertEqual(out[0][0], "exec")
            self.assertTrue(out[0][1].startswith("logger -t dunei-agencement "), out)

    def test_fichier_sans_fonctions(self):
        out = self.lines(DEUX + "M.apply()\n",
                         'return { version = 1, ensembles = os.execute("touch " .. TEMOIN) }\n')
        self.assertFalse(self.existe)
        self.assertEqual([l[0] for l in out], ["exec"])

    def test_entree_malformee(self):
        # Une entrée abîmée n'arrête pas le chargement : tout l'agencement est ignoré, une ligne au journal.
        bon = '{ mode = "1680x1050@59.95", x = 0, y = 0, echelle = 1, rotation = 0, allume = true }'
        for mauvais in ("3", "{ allume = true }", "{ x = 0, y = 0 }",
                        '{ mode = "1920x1200@60", x = "a", y = 0, echelle = 1, rotation = 0, allume = true }'):
            fichier = (f'return {{ version = 1, ensembles = {{ ["{PORTABLE}|{TERRA}"] = {{ '
                       f'["{PORTABLE}"] = {mauvais}, ["{TERRA}"] = {bon} }} }} }}')
            with self.subTest(mauvais=mauvais):
                lignes = self.lines(DEUX + "M.apply()", fichier)
                self.assertEqual([l[0] for l in lignes], ["exec"], lignes)
                self.assertIn("logger", lignes[0][1])

    def test_eteint(self):
        out = self.lines(DEUX + "M.apply()\n", ENTREE.format(p=PORTABLE, t=TERRA, a="false", b="true"))
        self.assertIn(["monitor", f"desc:{PORTABLE}", "eteint"], out)

    def test_jamais_tout_eteint(self):
        out = self.lines(DEUX + "M.apply()\n", ENTREE.format(p=PORTABLE, t=TERRA, a="false", b="false"))
        self.assertEqual([l[0] for l in out], ["exec"])

    def test_couvercle_l_emporte(self):
        out = self.lines(DEUX + 'require("modules.couvercle").etat = "echo \'b true\'"\nM.apply()\n',
                         ENTREE.format(p=PORTABLE, t=TERRA, a="true", b="true"))
        self.assertEqual(out, [["monitor", f"desc:{TERRA}", "1680x1050@59.95", "0x0", "1", "0"]])

    def test_ecran_desactive_compte(self):
        # L'écran interne éteint par le couvercle reste dans l'ensemble : la clé ne change pas.
        out = self.lines(f'MONITORS = {{ {{ "eDP-1", "{PORTABLE}", false }}, {{ "HDMI-A-1", "{TERRA}" }} }}\n'
                         'M.apply()\nprint("cle", M.courante)\n')
        self.assertEqual(out, [["cle", f"{PORTABLE}|{TERRA}"]])

    def test_jumeaux_par_port(self):
        jumeaux = 'MONITORS = { { "DP-1", "Dell U2414H" }, { "DP-2", "Dell U2414H" } }\n'
        fichier = ('return { version = 1, ensembles = { ["Dell U2414H (DP-1)|Dell U2414H (DP-2)"] = {'
                   '["Dell U2414H (DP-1)"] = { mode = "1680x1050@60", x = 0, y = 0, echelle = 1, rotation = 0, allume = true },'
                   '["Dell U2414H (DP-2)"] = { mode = "1680x1050@60", x = 1680, y = 0, echelle = 1, rotation = 1, allume = true } } } }')
        out = self.lines(jumeaux + "M.apply()\n", fichier)
        self.assertEqual(sorted(out), [["monitor", "DP-1", "1680x1050@60", "0x0", "1", "0"],
                                       ["monitor", "DP-2", "1680x1050@60", "1680x0", "1", "1"]])

    def test_description_prefixe_par_port(self):
        # « desc:Dell U2414H » vaudrait aussi pour « Dell U2414H ABC » : l'écran au nom court est visé par son port.
        # L'écran au nom long n'a pas d'entrée : il garde la règle du dépôt.
        fichier = ('return { version = 1, ensembles = { ["Dell U2414H|Dell U2414H ABC"] = { ["Dell U2414H"] = '
                   '{ mode = "1680x1050@60", x = 0, y = 0, echelle = 1, rotation = 0, allume = true },%s } } }')
        ecrans = 'MONITORS = { { "DP-1", "Dell U2414H" }, { "DP-2", "Dell U2414H ABC" } }\nM.apply()\n'
        court = ["monitor", "DP-1", "1680x1050@60", "0x0", "1", "0"]
        self.assertEqual(self.lines(ecrans, fichier % ""), [court])
        long = '["Dell U2414H ABC"] = { mode = "1680x1050@60", x = 1680, y = 0, echelle = 1, rotation = 1, allume = true }'
        self.assertEqual(sorted(self.lines(ecrans, fichier % long)),
                         [court, ["monitor", "desc:Dell U2414H ABC", "1680x1050@60", "1680x0", "1", "1"]])

    def test_changement_d_ensemble_recharge(self):
        un = f'MONITORS = {{ {{ "eDP-1", "{PORTABLE}" }} }}\n'
        out = self.lines(DEUX + "M.apply()\n" + un + "M.evaluer()\n",
                         ENTREE.format(p=PORTABLE, t=TERRA, a="true", b="true"))
        self.assertEqual(out[-1], ["exec", "hyprctl reload"])
        out = self.lines(DEUX + "M.apply()\n" + un + "M.evaluer()\n")
        self.assertEqual(out, [])

    def test_eteindre_ne_recharge_pas(self):
        # Éteindre un écran émet monitor.removed (relevé sur le banc) ; listé désactivé, il garde l'ensemble.
        out = self.lines(DEUX + 'M.apply()\n'
                         f'MONITORS = {{ {{ "eDP-1", "{PORTABLE}" }}, {{ "HDMI-A-1", "{TERRA}", false }} }}\nM.evaluer()\n',
                         ENTREE.format(p=PORTABLE, t=TERRA, a="true", b="true"))
        self.assertEqual(len(out), 2)
        self.assertNotIn(["exec", "hyprctl reload"], out)

    def test_differer(self):
        # Pendant monitor.removed, Hyprland liste encore l'écran débranché : l'évaluation attend DELAI ms.
        out = self.lines(DEUX + 'hl.timer = function(f, o) print("timer", o.timeout, o.type) f() end\n'
                         'M.apply()\nM.differer()\n', ENTREE.format(p=PORTABLE, t=TERRA, a="true", b="true"))
        self.assertEqual(out[-1], ["timer", "50", "oneshot"])

    def test_meme_ensemble_ne_refait_rien(self):
        out = self.lines(DEUX + "M.apply()\nM.evaluer()\n", ENTREE.format(p=PORTABLE, t=TERRA, a="true", b="true"))
        self.assertEqual(len(out), 2)

    def test_appliquer_par_la_coque(self):
        # La coque appelle appliquer par hyprctl eval : la règle part, et un changement d'ensemble rechargera.
        out = self.lines(DEUX + "M.apply()\n"
                         f'M.appliquer({{ ["{TERRA}"] = {{ mode = "1680x1050@59.95", x = 0, y = 0, echelle = 1, '
                         'rotation = 2, allume = true } }, false)\n'
                         f'MONITORS = {{ {{ "eDP-1", "{PORTABLE}" }} }}\nM.evaluer()\n')
        self.assertEqual(out, [["monitor", f"desc:{TERRA}", "1680x1050@59.95", "0x0", "1", "2"],
                               ["exec", "hyprctl reload"]])


if __name__ == "__main__":
    unittest.main()
