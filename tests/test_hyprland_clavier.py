"""Module clavier — tables de données contrôlées puis liées, exécutées par Lua avec un faux hl."""

import shutil
import subprocess
import tempfile
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LUA = shutil.which("lua") or shutil.which("luajit")
STEP = tomllib.loads((ROOT / "tokens.toml").read_text(encoding="utf-8"))["window"]["resize_step"]

# Faux hl : hl.dsp enregistre le chemin et les arguments de chaque répartiteur ; bind et gesture
# impriment une ligne lisible. La description complète d'un raccourci est imprimée en dernière colonne.
FAKE = r"""
local function ser(v)
    if type(v) ~= "table" then return tostring(v) end
    local ks, out = {}, {}
    for k in pairs(v) do ks[#ks + 1] = k end
    table.sort(ks)
    for _, k in ipairs(ks) do out[#out + 1] = k .. "=" .. ser(v[k]) end
    return "{" .. table.concat(out, ",") .. "}"
end
local function dsp(path)
    return setmetatable({}, {
        __index = function(_, k) return dsp(path .. "." .. k) end,
        __call = function(_, a) return path .. "(" .. (a == nil and "" or ser(a)) .. ")" end,
    })
end
hl = {
    dsp = dsp("dsp"),
    bind = function(k, d, o)
        local f = {}
        for x, v in pairs(o) do if x ~= "description" then f[x] = v end end
        print("bind", k, d, ser(f), o.description)
    end,
    gesture = function(g) print("gesture", ser(g)) end,
    unbind = function(k) print("unbind", k) end,
    config = function(t) print("config", ser(t)) end,
}
"""

# Rôles d'essai : les logiciels réels sont provisoires, les tests n'en dépendent pas.
ROLES = ('{ terminal = "T", fichiers = "F", navigateur = "N", lanceur = "L", '
         'capture = { zone = "CZ", fenetre = "CF", ecran = "CE" } }')

DIRS = {"left": (-1, 0), "right": (1, 0), "up": (0, -1), "down": (0, 1)}
HW = {
    "XF86AudioMute": ("wpctl set-mute @DEFAULT_AUDIO_SINK@ toggle", "{locked=true,submap_universal=true}"),
    "XF86AudioLowerVolume": ("dunei-volume bas", "{locked=true,repeating=true,submap_universal=true}"),
    "XF86AudioRaiseVolume": ("dunei-volume haut", "{locked=true,repeating=true,submap_universal=true}"),
    "XF86AudioMicMute": ("wpctl set-mute @DEFAULT_AUDIO_SOURCE@ toggle", "{locked=true,submap_universal=true}"),
    "XF86MonBrightnessDown": ("qs -c dunei ipc call luminosite baisser || brightnessctl -e2.2 -n2 set 5%-", "{locked=true,repeating=true,submap_universal=true}"),
    "XF86MonBrightnessUp": ("qs -c dunei ipc call luminosite monter || brightnessctl -e2.2 -n2 set 5%+", "{locked=true,repeating=true,submap_universal=true}"),
    "XF86PowerOff": ('"${XDG_CONFIG_HOME:-$HOME/.config}/hypr/scripts/dunei-bouton-marche"', "{locked=true,submap_universal=true}"),
}


def expected() -> dict[str, tuple[str, str]]:
    """Raccourcis attendus, d'après la section 3.3 de la spec.

    Entrée : aucune. Sortie : {combinaison: (répartiteur imprimé par le faux hl, drapeaux hors description)}.
    Erreurs : aucune. Dépendances : STEP, DIRS, HW.
    """
    e = {
        "SUPER + C": ("dsp.window.close()", "{}"),
        "SUPER + ALT + C": ("dsp.window.kill()", "{}"),
        "SUPER + M": ("dsp.window.fullscreen({action=toggle,mode=maximized})", "{}"),
        "SUPER + V": ("dsp.window.float({action=toggle})", "{}"),
        "SUPER + J": ("dsp.layout(togglesplit)", "{}"),
        "SUPER + ALT + P": ("dsp.window.pin({action=toggle})", "{}"),
        "SUPER + Tab": ("dsp.global(dunei:selecteur)", "{}"),
        "SUPER + S": ("dsp.workspace.toggle_special(accueil)", "{}"),
        "SUPER + SHIFT + S": ("dsp.window.move({follow=false,workspace=special:accueil})", "{}"),
        "SUPER + Q": ("dsp.exec_cmd(uwsm app -- T)", "{}"),
        "SUPER + E": ("dsp.exec_cmd(uwsm app -- F)", "{}"),
        "SUPER + F": ("dsp.exec_cmd(uwsm app -- N)", "{}"),
        "SUPER + R": ("dsp.exec_cmd(uwsm app -- L)", "{}"),
        "Print": ("dsp.exec_cmd(uwsm app -- CZ)", "{}"),
        "SHIFT + Print": ("dsp.exec_cmd(uwsm app -- CF)", "{}"),
        "CTRL + Print": ("dsp.exec_cmd(uwsm app -- CE)", "{}"),
        "SUPER + ALT + M": ("dsp.exec_cmd(uwsm stop)", "{}"),
        "SUPER + ALT + R": ("dsp.exec_cmd(hyprctl reload)", "{}"),
        "SUPER + L": ("dsp.exec_cmd(loginctl lock-session)", "{}"),
        "SUPER + W": ("dsp.exec_cmd(qs ipc -c dunei call galerie basculer)", "{}"),
        "SUPER + XF86Favorites": ("dsp.exec_cmd(qs ipc -c dunei call emojis basculer)", "{}"),
        "SUPER + F12": ("dsp.exec_cmd(qs ipc -c dunei call emojis basculer)", "{}"),
        "SUPER + Home": ("dsp.exec_cmd(qs ipc -c dunei call parametres montrer)", "{}"),
        "SUPER + Escape": ("dsp.exec_cmd(qs ipc -c dunei call deconnexion basculer)", "{}"),
        "SUPER + slash": ("dsp.exec_cmd(qs ipc -c dunei call raccourcis basculer)", "{}"),
        "SUPER + SHIFT + V": ("dsp.exec_cmd(qs ipc -c dunei call pressepapiers basculer)", "{}"),
        "SUPER + mouse:272": ("dsp.window.drag()", "{mouse=true}"),
        "SUPER + mouse:273": ("dsp.window.resize()", "{mouse=true}"),
        "SUPER + mouse_down": ("dsp.focus({on_current_monitor=true,workspace=e+1})", "{}"),
        "SUPER + mouse_up": ("dsp.focus({on_current_monitor=true,workspace=e-1})", "{}"),

        "Control_L": ("dsp.exec_cmd(qs ipc -c dunei call pointeur montrer)", "{long_press=true,non_consuming=true}"),
    }
    for key, (cmd, flags) in HW.items():
        e[key] = (f"dsp.exec_cmd({cmd})", flags)
    for d, (x, y) in DIRS.items():
        e[f"SUPER + {d}"] = (f"dsp.focus({{direction={d}}})", "{}")
        e[f"SUPER + SHIFT + {d}"] = (f"dsp.window.move({{direction={d}}})", "{}")
        e[f"SUPER + CTRL + {d}"] = (f"dsp.window.resize({{relative=true,x={x * STEP},y={y * STEP}}})", "{}")
    for i in range(1, 5):
        e[f"SUPER + code:{9 + i}"] = (f"dsp.focus({{on_current_monitor=true,workspace={i}}})", "{}")
        e[f"SUPER + SHIFT + code:{9 + i}"] = (f"dsp.window.move({{follow=false,workspace={i}}})", "{}")
    return e


@unittest.skipUnless(LUA, "aucun interpréteur Lua")
class ClavierTest(unittest.TestCase):
    """La table réelle est liée comme la spec le demande ; une table fausse est refusée sans rien lier."""

    def run_lua(self, body: str) -> subprocess.CompletedProcess:
        """Exécute du Lua avec le faux hl, dans un dossier imitant ~/.config/hypr.

        Entrée : body — code Lua exécuté après le faux hl. Sortie : processus terminé (stdout, stderr).
        Erreurs : aucune ; le code de retour est laissé au test. Dépendances : FAKE, generated/.
        """
        with tempfile.TemporaryDirectory() as tmp:
            hypr = Path(tmp)
            (hypr / "generated").mkdir()
            shutil.copy(ROOT / "generated" / "hyprland-binds.lua", hypr / "generated")
            for d in ("modules", "donnees"):
                (hypr / d).symlink_to(ROOT / "config" / "hypr" / d)
            script = f'package.path = "{hypr}/?.lua"\n' + FAKE + body
            return subprocess.run([LUA, "-e", script], capture_output=True, text=True)

    def lines(self, body: str) -> list[list[str]]:
        """Lignes imprimées, découpées par tabulation. Erreurs : AssertionError si Lua échoue."""
        res = self.run_lua(body)
        self.assertEqual(res.returncode, 0, res.stderr)
        return [l.split("\t") for l in res.stdout.splitlines()]

    def apply_real(self) -> list[list[str]]:
        """Applique la table réelle avec les rôles d'essai."""
        return self.lines(f'require("modules.clavier").apply(nil, {ROLES})\n')

    def refusal(self, entries: str) -> str:
        """Message d'erreur de M.apply pour une table d'essai ; échoue si la table est acceptée.

        Entrée : entries — corps Lua de la liste touches. Sortie : stderr de Lua.
        """
        res = self.run_lua(f'require("modules.clavier").apply({{ special = "accueil", touches = {{ {entries} }}, '
                           f'gestes = {{}} }}, {ROLES})\n')
        self.assertNotEqual(res.returncode, 0, "la table aurait dû être refusée")
        self.assertNotIn("bind", res.stdout)
        return res.stderr

    def test_real_table_binds_as_specified(self):
        bound = {l[1]: (l[2], l[3]) for l in self.apply_real() if l[0] == "bind"}
        self.assertEqual(bound, expected())

    def test_binds_bureaux(self):
        """Le fragment généré annonce quatre bureaux, nombre que la boucle de raccourcis.lua suit."""
        self.assertEqual(self.lines('print(require("generated.hyprland-binds").bureaux)\n'), [["4"]])

    def test_every_bind_has_description(self):
        for l in self.apply_real():
            if l[0] == "bind":
                with self.subTest(touches=l[1]):
                    self.assertNotEqual(l[4], "")

    def descriptions(self) -> dict[str, str]:
        """Description transmise à hl.bind pour chaque combinaison de la table réelle."""
        return {l[1]: l[4] for l in self.apply_real() if l[0] == "bind"}

    def test_presse_papiers_lie(self):
        """SUPER + SHIFT + V bascule l'historique du presse-papiers, dans le groupe Applications (L2-31)."""
        bound = {l[1]: l for l in self.apply_real() if l[0] == "bind"}
        self.assertEqual(bound["SUPER + SHIFT + V"][2], "dsp.exec_cmd(qs ipc -c dunei call pressepapiers basculer)")
        self.assertEqual(bound["SUPER + SHIFT + V"][4], "Applications : Presse-papiers")

    def test_parametres_lie(self):
        """SUPER + Home ouvre Paramètres ou va vers sa fenêtre, dans le groupe Session (L2-32)."""
        bound = {l[1]: l for l in self.apply_real() if l[0] == "bind"}
        self.assertEqual(bound["SUPER + Home"][2], "dsp.exec_cmd(qs ipc -c dunei call parametres montrer)")
        self.assertEqual(bound["SUPER + Home"][4], "Session : Paramètres")

    def test_home_seul_jamais_lie(self):
        """La touche Home dédiée du clavier reste libre : aucune entrée ne la lie sans modificateur (L2-32)."""
        self.assertNotIn("Home", {l[1] for l in self.apply_real() if l[0] == "bind"})

    def test_localiser_pointeur_lie(self):
        """Ctrl gauche tenu une demi-seconde montre le pointeur, sans retenir Ctrl pour les autres raccourcis (L2-36)."""
        bound = {l[1]: l for l in self.apply_real() if l[0] == "bind"}
        self.assertEqual(bound["Control_L"][2], "dsp.exec_cmd(qs ipc -c dunei call pointeur montrer)")
        self.assertEqual(bound["Control_L"][3], "{long_press=true,non_consuming=true}")

    def test_aide_memoire_liee(self):
        """SUPER + / lance la bascule de l'aide-mémoire ; plus aucune touche n'est réservée."""
        bound = {l[1]: l for l in self.apply_real() if l[0] == "bind"}
        self.assertEqual(bound["SUPER + slash"][2], "dsp.exec_cmd(qs ipc -c dunei call raccourcis basculer)")
        self.assertEqual(bound["SUPER + slash"][4], "Session : Ces raccourcis")
        out = self.lines('for _, e in ipairs(require("donnees.raccourcis").touches) do '
                         'if e.reserve then print(e.touches, e.reserve) end end\n')
        self.assertEqual(out, [])

    def test_groupe_obligatoire(self):
        res = self.run_lua('require("modules.clavier").apply({ special = "accueil", gestes = {}, touches = { '
                           '{ touches = "SUPER + C", action = "fermer", description = "a" } } }, ' + ROLES + ')\n')
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("groupe manquant", res.stderr)
        self.assertNotIn("bind", res.stdout)

    def test_description_prefixee(self):
        self.assertEqual(self.descriptions()["SUPER + C"], "Fenêtre : Fermer")

    def test_groupe_faux_sans_prefixe(self):
        self.assertEqual(self.descriptions()["XF86AudioMute"], "Couper ou rétablir le son")

    def test_directions_fusionnables(self):
        d = self.descriptions()
        cas = {
            "Déplacement : Focus": [f"SUPER + {x}" for x in DIRS],
            "Déplacement : Déplacer la fenêtre": [f"SUPER + SHIFT + {x}" for x in DIRS],
            "Déplacement : Redimensionner": [f"SUPER + CTRL + {x}" for x in DIRS],
            "Bureaux : Aller au bureau": [f"SUPER + code:{9 + i}" for i in range(1, 5)],
            "Bureaux : Envoyer, sans suivre": [f"SUPER + SHIFT + code:{9 + i}" for i in range(1, 5)],
            "Bureaux : Bureau occupé voisin": ["SUPER + mouse_down", "SUPER + mouse_up"],
        }
        for texte, touches in cas.items():
            with self.subTest(texte=texte):
                self.assertEqual([d[t] for t in touches], [texte] * len(touches))

    def test_ordre_des_groupes(self):
        vus = []
        for l in self.apply_real():
            if l[0] == "bind" and " : " in l[4] and l[4].split(" : ")[0] not in vus:
                vus.append(l[4].split(" : ")[0])
        self.assertEqual(vus, ["Fenêtre", "Déplacement", "Bureaux", "Applications", "Capture", "Session"])

    def test_remplacer(self):
        out = self.lines('require("modules.clavier").remplacer("SUPER + C", "SUPER + X", nil, ' + ROLES + ')\n')
        self.assertEqual(out, [["unbind", "SUPER + C"],
                               ["bind", "SUPER + X", "dsp.window.close()", "{}", "Fenêtre : Fermer"]])
        res = self.run_lua('require("modules.clavier").remplacer("SUPER + B", "SUPER + X", nil, ' + ROLES + ')\n')
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("aucune entrée", res.stderr)

    def test_gestures(self):
        gestures = [l[1] for l in self.apply_real() if l[0] == "gesture"]
        self.assertEqual(gestures, ["{action=workspace,direction=horizontal,fingers=3}",
                                    "{action=special,direction=down,fingers=3,workspace_name=accueil}"])

    def test_real_roles_cover_the_table(self):
        self.lines('local c = require("modules.clavier")\n'
                   'c.verifier(require("donnees.raccourcis"), require("donnees.roles"))\n')

    def test_collision_written_differently(self):
        for a, b in (("SUPER + C", "super+c"), ("SUPER + ALT + C", "ALT + SUPER + C"), ("SUPER + CTRL + x", "SUPER + CONTROL + X")):
            with self.subTest(a=a, b=b):
                err = self.refusal(f'{{ touches = "{a}", action = "fermer", groupe = false, description = "a" }}, '
                                   f'{{ touches = "{b}", action = "tuer", groupe = false, description = "b" }}')
                self.assertIn("entrée 2", err)
                self.assertIn("déjà prise par l'entrée 1", err)

    def test_collision_with_reserved(self):
        err = self.refusal('{ touches = "SUPER + L", reserve = "L2-22", groupe = false, description = "a" }, '
                           '{ touches = "SUPER + L", action = "fermer", groupe = false, description = "b" }')
        self.assertIn("déjà prise par l'entrée 1", err)

    def test_long_press_is_distinct(self):
        out = self.lines(f'require("modules.clavier").apply({{ special = "accueil", gestes = {{}}, touches = {{ '
                         '{ touches = "Control_L", action = "fermer", groupe = false, description = "a" }, '
                         '{ touches = "Control_L", action = "tuer", drapeaux = { long_press = true }, groupe = false, description = "b" } '
                         f'}} }}, {ROLES})\n')
        self.assertEqual(len([l for l in out if l[0] == "bind"]), 2)

    def test_selecteur_bound_without_shift_variant(self):
        bound = {l[1] for l in self.apply_real() if l[0] == "bind"}
        self.assertIn("SUPER + Tab", bound)
        self.assertNotIn("SUPER + SHIFT + Tab", bound)

    def test_refusals(self):
        cases = {
            "combinaison vide": '{ touches = "SUPER + ", action = "fermer", groupe = false, description = "a" }',
            "description manquante": '{ touches = "SUPER + C", action = "fermer" }',
            "action inconnue « fermr »": '{ touches = "SUPER + C", action = "fermr", groupe = false, description = "a" }',
            "rôle inconnu « editeur »": '{ touches = "SUPER + C", action = "role", role = "editeur", groupe = false, description = "a" }',
            "direction inconnue « gauche »": '{ touches = "SUPER + C", action = "focus", direction = "gauche", groupe = false, description = "a" }',
            "paramètre « commande » manquant": '{ touches = "SUPER + C", action = "commande", comande = "ls", groupe = false, description = "a" }',
            "paramètre « bureau » manquant": '{ touches = "SUPER + C", action = "envoyer", groupe = false, description = "a" }',
            "paramètre « raccourci » manquant": '{ touches = "SUPER + C", action = "global", groupe = false, description = "a" }',
            "action inconnue « suivante »": '{ touches = "SUPER + C", action = "suivante", groupe = false, description = "a" }',
            "paramètre « role » manquant": '{ touches = "SUPER + C", action = "role", groupe = false, description = "a" }',
            "variante « nil » invalide pour le rôle « capture »":
                '{ touches = "SUPER + C", action = "role", role = "capture", groupe = false, description = "a" }',
            "variante « tout » invalide pour le rôle « capture »":
                '{ touches = "SUPER + C", action = "role", role = "capture", variante = "tout", groupe = false, description = "a" }',
            "variante « zone » invalide pour le rôle « terminal »":
                '{ touches = "SUPER + C", action = "role", role = "terminal", variante = "zone", groupe = false, description = "a" }',
        }
        for message, entry in cases.items():
            with self.subTest(message=message):
                err = self.refusal(entry)
                self.assertIn("raccourcis, entrée 1 (", err)
                self.assertIn(message, err)

    def test_unbinds_every_key_before_binding(self):
        out = self.apply_real()
        unbound = [l[1] for l in out if l[0] == "unbind"]
        first_bind = next(i for i, l in enumerate(out) if l[0] == "bind")
        self.assertEqual(set(unbound), set(expected()) | {"Control_L"})
        self.assertTrue(all(l[0] == "unbind" for l in out[:first_bind]))
        self.assertEqual(len(unbound), first_bind)

    def test_builder_error_names_entry_and_binds_nothing(self):
        res = self.run_lua(f'require("modules.clavier").apply(nil, {ROLES}, {{}})\n')
        self.assertNotEqual(res.returncode, 0)
        self.assertNotIn("bind", res.stdout)
        self.assertIn("raccourcis, entrée", res.stderr)
        self.assertIn("SUPER + CTRL + left", res.stderr)

    def gesture_refusal(self, gestes: str) -> str:
        """Message d'erreur de M.apply pour des gestes d'essai, avec une touche valide.

        Entrée : gestes — corps Lua de la liste gestes. Sortie : stderr de Lua.
        Erreurs : AssertionError si la table est acceptée ou si une touche a été liée.
        Dépendances : run_lua, ROLES.
        """
        res = self.run_lua(f'require("modules.clavier").apply({{ special = "accueil", gestes = {{ {gestes} }}, touches = {{ '
                           f'{{ touches = "SUPER + C", action = "fermer", groupe = false, description = "a" }} }} }}, {ROLES})\n')
        self.assertNotEqual(res.returncode, 0, "les gestes auraient dû être refusés")
        self.assertNotIn("bind", res.stdout)
        return res.stderr

    def test_gesture_refusals(self):
        cases = {
            "action inconnue « specail »": '{ fingers = 3, direction = "down", action = "specail", description = "a" }',
            "description manquante": '{ fingers = 3, direction = "down", action = "special" }',
            "doigts ou direction invalides": '{ fingers = "3", direction = "down", action = "special", description = "a" }',
            "déjà pris par le geste 1": '{ fingers = 3, direction = "down", action = "special", description = "a" }, '
                                        '{ fingers = 3, direction = "down", action = "workspace", description = "b" }',
        }
        for message, gestes in cases.items():
            with self.subTest(message=message):
                err = self.gesture_refusal(gestes)
                self.assertIn("raccourcis, geste", err)
                self.assertIn(message, err)

    def test_invalid_table_binds_nothing(self):
        err = self.refusal('{ touches = "SUPER + C", action = "fermer", groupe = false, description = "a" }, '
                           '{ touches = "SUPER + V", action = "inconnue", groupe = false, description = "b" }')
        self.assertIn("entrée 2", err)


if __name__ == "__main__":
    unittest.main()
