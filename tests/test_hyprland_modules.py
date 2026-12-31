"""Modules env, fenetres et regles — exécutés par Lua avec un faux hl, dans un dossier imitant ~/.config/hypr."""

import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LUA = shutil.which("lua") or shutil.which("luajit")

# Faux hl : chaque appel imprime une ligne lisible par les tests.
FAKE = r"""
hl = {
    env = function(k, v) print("env", k, v) end,
    config = function(t)
        if t.input then
            print("input", t.input.kb_options, tostring(t.input.touchpad.natural_scroll),
                  tostring(t.input.touchpad.clickfinger_behavior), tostring(t.input.kb_layout),
                  tostring(t.input.repeat_delay))
            if t.gestures then print("gestures", tostring(t.gestures.workspace_swipe_create_new)) end
        elseif t.misc then
            print("misc", tostring(t.misc.allow_session_lock_restore), tostring(t.misc.session_lock_xray))
        else
            print("config", t.general.layout, tostring(t.dwindle.preserve_split))
        end
    end,
    window_rule = function(r) print("rule", r.name) end,
    layer_rule = function(r) print("layer", r.name, tostring(r.order), tostring(r.above_lock), tostring(r.no_anim)) end,
    -- Le faux hl.on joue aussitôt le rappel sur la fenêtre Paramètres, sur le terminal des mises à jour, puis sur une
    -- fenêtre quelconque.
    on = function(e, f)
        print("on", e)
        f({ class = "org.quickshell", title = "Paramètres" })
        f({ class = "dunei-maj", title = "dunei-maj" })
        f({ class = "kitty", title = "kitty" })
    end,
    dispatch = function(d) print("dispatch", d) end,
    dsp = { window = { set_prop = function(t) return t.prop .. "=" .. t.value .. " " .. t.window.title end } },
}
"""


@unittest.skipUnless(LUA, "aucun interpréteur Lua")
class ModulesTest(unittest.TestCase):
    """Chaque module applique exactement ce que la spec demande."""

    def run_module(self, name: str) -> list[str]:
        """Exécute require("modules.<name>").apply() avec le faux hl.

        Entrée : name — nom du module. Sortie : lignes imprimées par le faux hl.
        Erreurs : CalledProcessError si le module échoue.
        """
        with tempfile.TemporaryDirectory() as tmp:
            hypr = Path(tmp)
            (hypr / "generated").mkdir()
            for f in ("hyprland-rules.lua", "hyprland-layers.lua", "motion.lua"):
                shutil.copy(ROOT / "generated" / f, hypr / "generated")
            (hypr / "modules").symlink_to(ROOT / "config" / "hypr" / "modules")
            script = f'package.path = "{hypr}/?.lua"\n' + FAKE + f'require("modules.{name}").apply()\n'
            return subprocess.run([LUA, "-e", script], capture_output=True, text=True, check=True).stdout.splitlines()

    def test_env(self):
        self.assertEqual(self.run_module("env"), ["env\tQT_WAYLAND_DISABLE_WINDOWDECORATION\t1",
                                                     "env\tQT_QPA_PLATFORMTHEME\tkde"])

    def test_fenetres(self):
        self.assertEqual(self.run_module("fenetres"), ["config\tdwindle\ttrue"])

    def test_entree(self):
        # La disposition et la touche Compose dépendent du clavier physique : elles vivent dans le fichier machine.
        self.assertEqual(self.run_module("entree"), ["input\tnil\ttrue\ttrue\tnil\t500",
                                                    "gestures\tfalse"])

    def test_regles_generated_layers_then_behaviour(self):
        self.assertEqual(self.run_module("regles"), ["rule\tfenetre-maj-taille", "rule\tfenetre-fichiers-taille", "rule\tplein-ecran-nu",
                                                     "layer\tdunei-verre-dunei-barre\tnil\tnil\tnil",
                                                     "layer\tdunei-verre-dunei-attention\tnil\tnil\tnil",
                                                     "layer\tdunei-verre-dunei-presquile\tnil\tnil\tnil",
                                                     "layer\tdunei-verre-dunei-popovers\tnil\tnil\tnil",
                                                     "layer\tdunei-verre-dunei-notifications\tnil\tnil\tnil",
                                                     "layer\tdunei-verre-dunei-panneau\tnil\tnil\tnil",
                                                     "layer\tdunei-verre-dunei-attention-selecteur\tnil\tnil\tnil",
                                                     "layer\tdunei-verre-dunei-attention-deconnexion\tnil\tnil\tnil",
                                                     "layer\tdunei-verre-dunei-attention-lanceur\tnil\tnil\tnil",
                                                     "layer\tdunei-verre-dunei-attention-autorisation\tnil\tnil\tnil",
                                                     "layer\tdunei-verre-dunei-verrou\tnil\tnil\tnil",
                                                     "layer\tdunei-verre-dunei-raccourcis\tnil\tnil\tnil",
                                                     "layer\tdunei-verre-dunei-presse-papiers\tnil\tnil\tnil",
                                                     "layer\tdunei-verre-dunei-encart\tnil\tnil\tnil",
                                                     "layer\tdunei-verre-dunei-attention-partage\tnil\tnil\tnil",
                                                     "layer\tdunei-fond\tnil\tnil\ttrue",
                                                     "layer\tdunei-verrou\t-100\tnil\ttrue",
                                                     "layer\tdunei-vague\tnil\tnil\ttrue",
                                                     "rule\tsans-agrandissement", "rule\tglisser-xwayland",
                                                     "rule\tfenetre-parametres", "rule\tfenetre-maj", "rule\tfenetre-fichiers", "rule\tjauge-archives",
                                                     # Paramètres et le terminal des mises à jour, eux seuls, reprennent
                                                     # la sortie commune.
                                                     "on\twindow.open", "dispatch\tanimation=popin 90% Paramètres",
                                                     "dispatch\tanimation=popin 90% dunei-maj"])

    def test_regle_terminal_maj(self):
        """Le terminal des mises à jour (L2-38) flotte, centré, et entre par le bas comme Paramètres (D172)."""
        lua = (ROOT / "config" / "hypr" / "modules" / "regles.lua").read_text(encoding="utf-8")
        self.assertIn('{ name = "fenetre-maj", match = { class = "^dunei-maj$" }, float = true, center = true, '
                      'animation = "slide bottom" }', lua)

    def test_verrouillage(self):
        self.assertEqual(self.run_module("verrouillage"), ["misc\ttrue\tfalse"])

    def preference(self, contenu: str | None) -> str:
        """Exécute modules.motion.preference() avec mouvement.json de contenu donné dans un dossier temporaire.

        Entrée : contenu — texte du fichier, ou None pour un fichier absent. Sortie : « true » ou « false ».
        Erreurs : CalledProcessError si le module échoue. Dépendances : DUNEI_TOKENS_DIR, generated/motion.lua.
        """
        with tempfile.TemporaryDirectory() as tmp:
            hypr = Path(tmp) / "hypr"
            (hypr / "generated").mkdir(parents=True)
            shutil.copy(ROOT / "generated" / "motion.lua", hypr / "generated")
            (hypr / "modules").symlink_to(ROOT / "config" / "hypr" / "modules")
            if contenu is not None:
                (Path(tmp) / "mouvement.json").write_text(contenu, encoding="utf-8")
            script = f'package.path = "{hypr}/?.lua"\nprint(tostring(require("modules.motion").preference()))\n'
            env = {**os.environ, "DUNEI_TOKENS_DIR": tmp}
            return subprocess.run([LUA, "-e", script], capture_output=True, text=True, check=True, env=env).stdout.strip()

    def test_preference_mouvement(self):
        self.assertEqual(self.preference(None), "false")
        self.assertEqual(self.preference('{"reduit": true}'), "true")
        self.assertEqual(self.preference('{\n  "reduit": true\n}\n'), "true")
        self.assertEqual(self.preference('{"reduit": false}'), "false")
        vrais = ('{"reduit": true, "autre": 1}', '{"autre": 1, "reduit": true}', '{"autre": "x",\n "reduit": true\n}')
        for vrai in vrais:
            self.assertEqual(self.preference(vrai), "true", vrai)
        self.assertEqual(self.preference('{"reduit": false, "autre": 1}'), "false")
        invalides = ("", "pas du json", '{"reduit": "true"}', '{"reduit": 1}', "{}",
                     '{"reduit": true', '"reduit": true}', '{"reduit": truex}', '{"nonreduit": true}')
        for invalide in invalides:
            self.assertEqual(self.preference(invalide), "false", invalide)

    def test_entree_applique_la_preference(self):
        entree = (ROOT / "config" / "hypr" / "hyprland.lua").read_text(encoding="utf-8")
        self.assertIn('modules.motion").apply(require("modules.motion").preference())', entree)


class JaugeArchivesTest(unittest.TestCase):
    """Titres relevés sur Ark 26.12 que la règle jauge-archives reconnaît, et ceux qu'elle doit laisser (D463)."""

    def test_titres(self):
        regles = (Path(__file__).resolve().parent.parent / "config/hypr/modules/regles.lua").read_text()
        motif = re.search(r'"jauge-archives".*?title = "(.*?)" }', regles, re.S)[1].replace("\\\\", "\\")
        for titre in ("Loading archive — Ark", "Extracting Files — Ark", "Extracting Files (50%) — Dolphin",
                      "Extracting all files — Ark", "Extracting 3 files — Ark"):
            self.assertRegex(titre, motif)
        for titre in ("Password — Ark", "Extract — Ark", "secret.7z — Ark", "Extracting notes.zip — Ark"):
            self.assertNotRegex(titre, motif)


if __name__ == "__main__":
    unittest.main()
