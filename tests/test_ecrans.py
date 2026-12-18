"""Agencement des écrans (L2-102) — bibliothèque ecrans.js éprouvée dans un vrai Quickshell sans fenêtre, par l'IPC de
la coque d'essai coque/Ecrans/essai. Ignoré sans session Wayland ou sans Quickshell, comme les autres tests de coque.
"""
import copy
import json
import os
import subprocess
import time
import unittest
from pathlib import Path

from tests.test_coque_theme import DELAI, QS, ROOT, EssaiCoque

ESSAI = ROOT / "coque" / "Ecrans" / "essai"

# Relevé réel de « hyprctl monitors all -j » sur caladan (18 décembre 2026), réduit aux champs lus et aux premiers modes.
DEUX = [
    {"name": "eDP-1", "description": "Lenovo Group Limited 0x403D", "width": 1920, "height": 1200, "refreshRate": 60.001,
     "x": 0, "y": 0, "scale": 1.25, "transform": 0, "disabled": False,
     "availableModes": ["1920x1200@60.00Hz", "1920x1080@60.00Hz", "1680x1050@60.00Hz"]},
    {"name": "HDMI-A-1", "description": "WOR TERRA 6422W WLCD1003237", "width": 1680, "height": 1050,
     "refreshRate": 59.954, "x": 1536, "y": 0, "scale": 1, "transform": 0, "disabled": False,
     "availableModes": ["1680x1050@59.95Hz", "1280x1024@75.03Hz", "1280x1024@60.02Hz", "1280x720@60.00Hz",
                        "1280x720@60.00Hz"]},
]
# Deux moniteurs identiques, sans numéro de série : même description.
JUMEAUX = [dict(DEUX[1], name="DP-1", description="Dell U2414H", x=0),
           dict(DEUX[1], name="DP-2", description="Dell U2414H", x=1680)]
PORTABLE = "Lenovo Group Limited 0x403D"
TERRA = "WOR TERRA 6422W WLCD1003237"


def ecran(l: int, h: int, echelle: float, rotation: int, **autres) -> dict:
    """Écran au format de ecrans.js. Entrées : l, h, pixels du mode ; echelle ; rotation (transform 0 à 3) ; autres,
    champs ajoutés ou remplacés. Sortie : le dictionnaire. Erreurs : aucune. Dépendances : aucune."""
    e = {"nom": "X", "description": "X", "cle": "X", "modes": [{"l": l, "h": h, "f": 60}],
         "mode": {"l": l, "h": h, "f": 60}, "x": 0, "y": 0, "echelle": echelle, "rotation": rotation, "allume": True,
         "interne": False}
    e.update(autres)
    return e


# Le portable (1536 × 960 logiques) en 0,0 et le TERRA (1680 × 1050) à sa droite, comme sur caladan.
PLAN_COTE_A_COTE = [
    ecran(1920, 1200, 1.25, 0, nom="eDP-1", description=PORTABLE, cle=PORTABLE, interne=True),
    ecran(1680, 1050, 1, 0, nom="HDMI-A-1", description=TERRA, cle=TERRA, x=1536),
]
PLAN = PLAN_COTE_A_COTE


def copie(plan: list) -> list:
    """Copie profonde d'un plan. Entrée : plan. Sortie : la copie. Erreurs : aucune. Dépendances : copy."""
    return copy.deepcopy(plan)


def par_nom(ecrans: list) -> dict:
    """Écrans indexés par leur nom de sortie. Entrée : liste d'écrans. Sortie : dictionnaire. Erreurs : aucune."""
    return {e["nom"]: e for e in ecrans}


def rect(e: dict) -> tuple:
    """Rectangle logique d'un écran. Entrée : écran. Sortie : (x, y, largeur, hauteur). Erreurs : aucune."""
    l, h = round(e["mode"]["l"] / e["echelle"]), round(e["mode"]["h"] / e["echelle"])
    if e["rotation"] % 2:
        l, h = h, l
    return e["x"], e["y"], l, h


def recouvre(ecrans: dict) -> bool:
    """Dit si deux écrans allumés se recouvrent. Entrée : écrans par nom. Sortie : booléen. Erreurs : aucune."""
    r = [rect(e) for e in ecrans.values() if e["allume"]]
    return any(a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]
               for i, a in enumerate(r) for b in r[i + 1:])


def attenant(ecrans: dict) -> bool:
    """Dit si deux écrans allumés se touchent sur un bord, d'au moins un pixel. Entrée : écrans par nom (deux).
    Sortie : booléen. Erreurs : aucune."""
    a, b = [rect(e) for e in ecrans.values() if e["allume"]]
    cote = lambda p, q: (p[0] + p[2] == q[0] or q[0] + q[2] == p[0]) and min(p[1] + p[3], q[1] + q[3]) > max(p[1], q[1])
    dessus = lambda p, q: (p[1] + p[3] == q[1] or q[1] + q[3] == p[1]) and min(p[0] + p[2], q[0] + q[2]) > max(p[0], q[0])
    return cote(a, b) or dessus(a, b)


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class EcransJsTest(EssaiCoque, unittest.TestCase):
    """Appelle chaque fonction de ecrans.js par l'IPC de la coque d'essai des écrans."""

    essai = ESSAI
    teintes = (55,)

    def setUp(self):
        super().setUp()
        self.lancer(self.dir)
        self.attendre("ecrans : prêt")

    def appeler(self, fonction: str, *args):
        """Appelle une fonction de ecrans.js et rend sa valeur décodée du JSON.

        Entrées : fonction — nom exporté par ecrans.js ; args — ses arguments, transmis en JSON dans {"args": [...]}.
        Sortie : la valeur décodée, ou la chaîne « erreur : <message> » si la fonction lève.
        Erreurs : CalledProcessError si l'appel IPC échoue. Dépendances : qs, lancer.
        """
        sortie = subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "essai", "appeler", fonction,
                                 json.dumps({"args": list(args)})], check=True, capture_output=True, text=True,
                                timeout=DELAI).stdout.strip()
        return sortie if sortie.startswith("erreur") else json.loads(sortie)

    def test_sorties_et_cle(self):
        ecrans = self.appeler("sorties", json.dumps(DEUX))
        self.assertEqual([e["nom"] for e in ecrans], ["eDP-1", "HDMI-A-1"])
        self.assertTrue(ecrans[0]["interne"])
        self.assertFalse(ecrans[1]["interne"])
        self.assertEqual(ecrans[0]["mode"], {"l": 1920, "h": 1200, "f": 60})
        self.assertEqual(ecrans[1]["mode"], {"l": 1680, "h": 1050, "f": 59.95})
        self.assertEqual(len(ecrans[1]["modes"]), 4)  # le doublon 1280x720@60 est retiré
        self.assertEqual(self.appeler("cleEnsemble", ecrans), f"{PORTABLE}|{TERRA}")

    def test_cle_descriptions_jumelles(self):
        ecrans = self.appeler("sorties", json.dumps(JUMEAUX))
        self.assertEqual([e["cle"] for e in ecrans], ["Dell U2414H (DP-1)", "Dell U2414H (DP-2)"])

    def test_taille_logique(self):
        self.assertEqual(self.appeler("tailleLogique", ecran(1920, 1200, 1.25, 0)), {"l": 1536, "h": 960})
        self.assertEqual(self.appeler("tailleLogique", ecran(1920, 1200, 1.25, 1)), {"l": 960, "h": 1536})

    def test_echelles_permises(self):
        self.assertEqual(self.appeler("echellesPermises", 1920, 1200), [1, 1.25, 1.5, 2])
        self.assertEqual(self.appeler("echellesPermises", 1366, 768), [1, 2])
        self.assertEqual(self.appeler("echelleProche", 1.25, [1, 2]), 1)
        self.assertEqual(self.appeler("echelleProche", 1.75, [1, 1.25, 1.5, 2]), 1.5)

    def test_aimanter_a_gauche(self):
        # TERRA lâché à gauche du portable, un peu plus haut : aligné en haut, puis l'ensemble ramené en 0,0.
        r = par_nom(self.appeler("aimanter", PLAN, "HDMI-A-1", -1700, -10))
        self.assertEqual((r["HDMI-A-1"]["x"], r["HDMI-A-1"]["y"], r["eDP-1"]["x"], r["eDP-1"]["y"]), (0, 0, 1680, 0))

    def test_aimanter_garde_le_decalage(self):
        r = par_nom(self.appeler("aimanter", PLAN, "HDMI-A-1", 1536, 400))
        self.assertEqual((r["HDMI-A-1"]["x"], r["HDMI-A-1"]["y"]), (1536, 400))

    def test_aimanter_sans_recouvrir_ni_detacher(self):
        r = par_nom(self.appeler("aimanter", PLAN, "HDMI-A-1", 300, 200))  # lâché par-dessus le portable
        self.assertFalse(recouvre(r))
        self.assertTrue(attenant(r))
        r = par_nom(self.appeler("aimanter", PLAN, "HDMI-A-1", 1536, 955))  # presque détaché par le bas
        self.assertTrue(attenant(r))
        self.assertEqual(r["HDMI-A-1"]["y"], 960 - 64)  # chevauchement d'au moins MARGE sur le côté commun

    def test_aimanter_n_altere_pas_l_entree(self):
        plan = copie(PLAN)
        self.appeler("aimanter", plan, "HDMI-A-1", -1700, 0)
        self.assertEqual(plan, PLAN)

    def test_recoller_apres_changement_de_taille(self):
        plan = copie(PLAN_COTE_A_COTE)
        plan[0]["echelle"] = 1  # le portable grandit de 1536 à 1920 de large
        r = par_nom(self.appeler("recoller", plan))
        self.assertEqual((r["eDP-1"]["x"], r["HDMI-A-1"]["x"]), (0, 1920))
        self.assertFalse(recouvre(r))

    def test_rallume_a_droite(self):
        plan = copie(PLAN_COTE_A_COTE)
        plan[0]["x"] = 9999  # rallumé : sa position d'avant ne vaut plus
        r = par_nom(self.appeler("recoller", plan))
        self.assertEqual((r["HDMI-A-1"]["x"], r["eDP-1"]["x"], r["eDP-1"]["y"]), (0, 1680, 0))

    def test_eteint_ne_compte_pas(self):
        plan = copie(PLAN_COTE_A_COTE)
        plan[0]["allume"] = False
        r = par_nom(self.appeler("recoller", plan))
        self.assertEqual((r["HDMI-A-1"]["x"], r["HDMI-A-1"]["y"]), (0, 0))

    def test_agencement(self):
        a = self.appeler("agencement", PLAN_COTE_A_COTE, False, {})
        self.assertEqual(a[TERRA], {"mode": "1680x1050@60", "x": 1536, "y": 0, "echelle": 1, "rotation": 0,
                                    "allume": True})
        ecrans = self.appeler("sorties", json.dumps(DEUX))
        self.assertEqual(self.appeler("agencement", ecrans, False, {})[TERRA]["mode"], "1680x1050@59.95")

    def test_capot_ferme_garde_allume(self):
        plan = copie(PLAN_COTE_A_COTE)
        plan[0]["allume"] = False
        self.assertTrue(self.appeler("agencement", plan, True, {})[PORTABLE]["allume"])
        confirme = {PORTABLE: {"mode": "1920x1200@60", "x": 1680, "y": 0, "echelle": 1.25, "rotation": 0,
                               "allume": True}}
        self.assertEqual(self.appeler("agencement", plan, True, confirme)[PORTABLE], confirme[PORTABLE])
        self.assertFalse(self.appeler("agencement", plan, False, confirme)[PORTABLE]["allume"])

    def test_lua_aller_retour(self):
        fichier = {"version": 1, "ensembles": {f"{PORTABLE}|{TERRA}": {
            PORTABLE: {"mode": "1920x1200@60", "x": 0, "y": 0, "echelle": 1.25, "rotation": 0, "allume": True},
            'Écran "guillemets" \\': {"mode": "1680x1050@59.95", "x": -1680, "y": 0, "echelle": 1, "rotation": 3,
                                      "allume": False}}}}
        texte = self.appeler("versLua", fichier)
        self.assertTrue(texte.startswith("return {"), texte)
        self.assertEqual(self.appeler("depuisLua", texte), fichier)
        self.assertEqual(self.appeler("depuisLua", "return { ensembles = {} }"), {"ensembles": {}})

    def test_lua_refuse_le_reste(self):
        for texte in ('return os.execute("x")', "return { version = ", "return { version = 1 } x",
                      "return { f = print }", "return { [1 + 1] = 2 }", ""):
            self.assertIsNone(self.appeler("depuisLua", texte), texte)

    def test_lua_lu_par_lua(self):
        # Le fichier écrit par versLua est lu tel quel par Lua, comme le fera modules/agencement.lua.
        fichier = {"version": 1, "ensembles": {"A|B": {"A": {"mode": "1920x1200@60", "x": 0, "y": 0, "echelle": 1.25,
                                                             "rotation": 0, "allume": True}}}}
        chemin = self.dir / "ecrans.lua"
        chemin.write_text(self.appeler("versLua", fichier), encoding="utf-8")
        sortie = subprocess.run(["lua", "-e", f'local t = loadfile("{chemin}", "t", {{}})() '
                                 'local e = t.ensembles["A|B"].A print(t.version, e.mode, e.echelle, e.allume)'],
                                capture_output=True, text=True, check=True).stdout.split()
        self.assertEqual(sortie, ["1", "1920x1200@60", "1.25", "true"])

    def test_fusion_garde_les_autres(self):
        f = self.appeler("fusionner", {"version": 1, "ensembles": {"X": {}}}, "A|B", {"A": {}})
        self.assertEqual(sorted(f["ensembles"]), ["A|B", "X"])
        self.assertEqual(self.appeler("fusionner", None, "A", {}), {"version": 1, "ensembles": {"A": {}}})


# Faux outils de l'état des écrans : chacun note sa ligne d'arguments dans <dossier>/appels ; hyprctl rend
# <dossier>/monitors.json pour « monitors all -j » ; busctl rend <dossier>/capot (« b false » sans lui).
FAUX = {
    "hyprctl": '#!/bin/sh\nd=$(dirname "$0")\nprintf "hyprctl %s\\n" "$*" >> "$d/appels"\n'
               '[ "$1" = monitors ] && cat "$d/monitors.json"\nexit 0\n',
    "systemd-run": '#!/bin/sh\nd=$(dirname "$0")\nprintf "systemd-run %s\\n" "$*" >> "$d/appels"\n'
                   '[ -e "$d/refus" ] && exit 1\nexit 0\n',
    "systemctl": '#!/bin/sh\nd=$(dirname "$0")\nprintf "systemctl %s\\n" "$*" >> "$d/appels"\nexit 0\n',
    "busctl": '#!/bin/sh\nd=$(dirname "$0")\ncat "$d/capot" 2>/dev/null || echo "b false"\n',
}
MINUTEUR = "systemd-run --user --unit=dunei-ecrans-retour --on-active=15s hyprctl reload"
ARRET = "systemctl --user stop dunei-ecrans-retour.timer"

# Lecteur Lua du fichier d'état : le relit comme le module (loadfile, environnement vide) et l'imprime en JSON.
LECTEUR = r"""
local function j(v)
    if type(v) == "table" then
        local t = {}
        for k, x in pairs(v) do t[#t + 1] = string.format("%q", k) .. ":" .. j(x) end
        return "{" .. table.concat(t, ",") .. "}"
    elseif type(v) == "string" then return string.format("%q", v) end
    return tostring(v)
end
print(j(loadfile(F, "t", {})()))
"""


@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, "session Wayland et Quickshell requis")
class EtatEcransTest(EssaiCoque, unittest.TestCase):
    """Éprouve le singleton EtatEcrans sur de faux outils : déplacement écrit aussitôt, réglage en essai de 15 s sous un
    minuteur de systemd armé avant l'application, Garder, Rétablir, essai clos par un rechargement."""

    essai = ESSAI
    teintes = (55,)
    groupe = True

    def preparer(self, moniteurs: list = DEUX, capot: bool = False) -> None:
        """Pose les faux outils et le relevé, lance la coque d'essai et attend la première lecture.

        Entrées : moniteurs, le relevé rendu par le faux hyprctl ; capot, vrai pour un couvercle fermé. Sortie : aucune.
        Erreurs : échec si la coque ne lit pas. Dépendances : FAUX, lancer, attendre.
        """
        for nom, texte in FAUX.items():
            (self.dir / nom).write_text(texte, encoding="utf-8")
            (self.dir / nom).chmod(0o755)
        (self.dir / "monitors.json").write_text(json.dumps(moniteurs), encoding="utf-8")
        if capot:
            (self.dir / "capot").write_text("b true\n", encoding="utf-8")
        self.fichier = self.dir / "etat" / "ecrans.lua"
        self.lancer(self.dir)
        self.attendre("ecrans : relu")

    def ipc(self, fonction: str, *args) -> str:
        """Appelle une fonction IPC du singleton (cible « ecrans »). Entrées : fonction ; args, convertis en chaînes.
        Sortie : la sortie standard. Erreurs : CalledProcessError. Dépendances : qs."""
        return subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "ecrans", fonction, *map(str, args)],
                              check=True, capture_output=True, text=True, timeout=DELAI).stdout.strip()

    def etat(self) -> dict:
        """État du singleton, décodé. Entrées : aucune. Sortie : dictionnaire. Dépendances : ipc, decoder."""
        return self.decoder(lambda: self.ipc("etat"))

    def appels(self) -> list[str]:
        """Lignes notées par les faux outils, sans les lectures. Entrées : aucune. Sortie : liste. Erreurs : aucune."""
        chemin = self.dir / "appels"
        lignes = chemin.read_text(encoding="utf-8").splitlines() if chemin.exists() else []
        return [l for l in lignes if not l.startswith("hyprctl monitors")]

    def jusqua(self, condition, message: str = "") -> None:
        """Attend qu'une condition devienne vraie. Entrées : condition, fonction sans argument ; message.
        Sortie : aucune. Erreurs : échec au délai. Dépendances : time."""
        fin = time.monotonic() + DELAI
        while time.monotonic() < fin:
            if condition():
                return
            time.sleep(0.05)
        self.fail(message or "condition jamais remplie")

    def lire_fichier(self):
        """Fichier d'état relu par Lua. Entrées : aucune. Sortie : la table en dictionnaire, None s'il manque.
        Erreurs : CalledProcessError si Lua échoue. Dépendances : lua, LECTEUR."""
        if not self.fichier.exists():
            return None
        sortie = subprocess.run(["lua", "-e", f"F = {json.dumps(str(self.fichier))}", "-e", LECTEUR], capture_output=True, text=True,
                                check=True).stdout
        return json.loads(sortie.replace("\\\n", "\\n"))

    def test_lecture(self):
        self.preparer()
        e = self.etat()
        self.assertEqual(e["cle"], f"{PORTABLE}|{TERRA}")
        self.assertEqual([x["nom"] for x in e["ecrans"]], ["eDP-1", "HDMI-A-1"])
        self.assertFalse(e["essai"])
        self.assertFalse(e["capotFerme"])

    def test_deplacer_ecrit_sans_minuteur(self):
        self.preparer()
        self.ipc("deplacer", "HDMI-A-1", -1700, 0)
        self.jusqua(lambda: self.fichier.exists(), "fichier jamais écrit")
        appels = self.appels()
        self.assertEqual(len(appels), 1, appels)
        self.assertTrue(appels[0].startswith('hyprctl eval require("modules.agencement").appliquer('), appels)
        ens = self.lire_fichier()["ensembles"][f"{PORTABLE}|{TERRA}"]
        self.assertEqual((ens[TERRA]["x"], ens[PORTABLE]["x"]), (0, 1680))
        self.assertEqual(sorted(p.name for p in self.fichier.parent.iterdir()), ["ecrans.lua"])  # aucun temporaire

    def test_minuteur_arme_avant_eval(self):
        self.preparer()
        self.ipc("regler", "HDMI-A-1", "echelle", "1.25")
        self.jusqua(lambda: any(a.startswith("hyprctl eval") for a in self.appels()))
        appels = self.appels()
        self.assertLess(appels.index(MINUTEUR), next(i for i, a in enumerate(appels) if a.startswith("hyprctl eval")))
        self.assertIn("echelle = 1.25", appels[-1])
        self.assertFalse(self.fichier.exists())
        e = self.etat()
        self.assertTrue(e["essai"])
        self.assertEqual(e["restant"], 15)

    def test_minuteur_refuse(self):
        self.preparer()
        (self.dir / "refus").write_text("", encoding="utf-8")
        self.ipc("regler", "HDMI-A-1", "echelle", "1.25")
        self.jusqua(lambda: MINUTEUR in self.appels())
        time.sleep(0.5)
        self.assertFalse(any(a.startswith("hyprctl eval") for a in self.appels()))
        self.assertFalse(self.etat()["essai"])

    def test_garder(self):
        self.preparer()
        self.ipc("regler", "HDMI-A-1", "rotation", "1")
        self.jusqua(lambda: any(a.startswith("hyprctl eval") for a in self.appels()))
        self.ipc("garder")
        self.jusqua(lambda: ARRET in self.appels(), "minuteur jamais arrêté")
        self.assertEqual(self.lire_fichier()["ensembles"][f"{PORTABLE}|{TERRA}"][TERRA]["rotation"], 1)
        self.assertFalse(self.etat()["essai"])

    def test_retablir(self):
        self.preparer()
        self.ipc("regler", "HDMI-A-1", "echelle", "1.25")
        self.jusqua(lambda: any(a.startswith("hyprctl eval") for a in self.appels()))
        self.ipc("retablir")
        self.jusqua(lambda: "hyprctl reload" in self.appels(), "aucun rechargement")
        appels = self.appels()
        self.assertLess(appels.index(ARRET, appels.index(MINUTEUR)), appels.index("hyprctl reload"))
        self.assertFalse(self.fichier.exists())
        self.assertFalse(self.etat()["essai"])

    def test_deplacer_pendant_essai(self):
        self.preparer()
        self.ipc("regler", "HDMI-A-1", "echelle", "1.25")
        self.jusqua(lambda: any(a.startswith("hyprctl eval") for a in self.appels()))
        time.sleep(1.2)
        self.ipc("deplacer", "HDMI-A-1", -1700, 0)
        self.jusqua(lambda: self.appels().count(MINUTEUR) == 2, "minuteur jamais réarmé")
        self.jusqua(lambda: sum(a.startswith("hyprctl eval") for a in self.appels()) == 2)
        self.assertFalse(self.fichier.exists())
        e = self.etat()
        self.assertTrue(e["essai"])
        self.assertEqual(e["restant"], 15)

    def test_rechargement_clot_l_essai(self):
        self.preparer()
        self.ipc("regler", "HDMI-A-1", "echelle", "1.25")
        self.jusqua(lambda: any(a.startswith("hyprctl eval") for a in self.appels()))
        subprocess.run([QS, "ipc", "--pid", str(self.proc.pid), "call", "essai", "simuler", "configreloaded"],
                       check=True, capture_output=True, timeout=DELAI)
        self.jusqua(lambda: not self.etat()["essai"], "essai jamais clos")
        self.ipc("garder")
        time.sleep(0.5)
        self.assertFalse(self.fichier.exists())

    def test_dernier_ecran_allume(self):
        seul = [dict(DEUX[0], disabled=True), DEUX[1]]
        self.preparer(seul)
        self.ipc("regler", "HDMI-A-1", "allume", "false")
        time.sleep(0.5)
        self.assertEqual(self.appels(), [])
        self.assertFalse(self.etat()["essai"])

    def test_capot_ferme_n_ecrit_pas_eteint(self):
        self.preparer([dict(DEUX[0], disabled=True), DEUX[1]], capot=True)
        self.assertTrue(self.etat()["capotFerme"])
        self.ipc("deplacer", "HDMI-A-1", 1536, 0)
        self.jusqua(lambda: self.fichier.exists(), "fichier jamais écrit")
        self.assertTrue(self.lire_fichier()["ensembles"][f"{PORTABLE}|{TERRA}"][PORTABLE]["allume"])
        self.assertIn("true)", self.appels()[0])  # appliquer(…, true) : le module laisse l'écran interne au couvercle

    def test_identifier(self):
        self.preparer()
        self.ipc("identifier")
        self.attendre('ecrans : identification {"eDP-1":1,"HDMI-A-1":2}')


if __name__ == "__main__":
    unittest.main()
