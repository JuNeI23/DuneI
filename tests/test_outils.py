"""Outils de développement de la coque et calques floutés — noms de calques (namespaces) et banc d'essai du verre.

Rôle : le verre de la coque n'est flouté par Hyprland que pour les calques dont le namespace figure dans
[glass].namespaces de tokens.toml. Ces tests statiques, sans Quickshell et donc aussi valables sur GitHub,
gardent la déclaration et le code d'accord. Dépendances : tomllib, coque/**/*.qml, tokens.toml.
"""

import re
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COQUE = ROOT / "coque"
NAMESPACE = re.compile(r'WlrLayershell\.namespace\s*:\s*"([^"]+)"')
# Calques volontairement hors du verre, chacun avec sa raison : rien à flouter sous eux.
HORS_VERRE: dict[str, str] = {
    "dunei-rideau": "calque opaque d'une configuration Quickshell autonome, qui ne lit pas les jetons : rien à flouter",
    "dunei-capture": "calque transparent posé en permanence, dont le voile est sans flou par exception motivée (il faut voir ce qu'on capture, L2-30, D303)",
    "dunei-identifier": "numéro d'un écran sur une carte opaque, sans voile ni verre (L2-102)",
    "dunei-pointeur": "calque transparent posé en permanence, qui ne dessine que les ondes du halo du pointeur, sans voile ni verre (L2-36, D375)",
    "dunei-vague": "calque transparent posé en permanence, qui ne peint que l'image figée de l'écran pendant la vague jour/nuit : un flou la brouillerait (L2-86, D387)",
    "dunei-zones": "calque transparent qui ne dessine rien : son masque d'entrée ne couvre que les bandes de révélation des pastilles de fenêtre (L2-42, D382)",
}


def declares() -> set[str]:
    """Namespaces déclarés par les jetons. Sortie : ensemble de [glass].namespaces (floutés) et du calque du fond
    d'écran, [bureau].namespace, qui n'est pas flouté ; KeyError si une des deux tables manque."""
    jetons = tomllib.loads((ROOT / "tokens.toml").read_text(encoding="utf-8"))
    return set(jetons["glass"]["namespaces"]) | {jetons["bureau"]["namespace"]}


class SegmentsTest(unittest.TestCase):
    def test_aucun_repeater_dans_onglets(self):
        """Aucune barre Onglets ne pose ses segments par un Repeater : dans la fenêtre Paramètres, construite de façon
        asynchrone, il les range en ordre inverse, et un clic règle une autre valeur que celle affichée (L2-102)."""
        fautifs = []
        for f in COQUE.rglob("*.qml"):
            texte = f.read_text(encoding="utf-8")
            for m in re.finditer(r"^( *)Onglets \{\n(.*?)^\1\}", texte, re.M | re.S):
                if re.search(r"^ *Repeater \{", m[2], re.M):
                    fautifs.append(f.relative_to(ROOT).as_posix())
        self.assertEqual(fautifs, [])


class NamespacesTest(unittest.TestCase):
    def test_namespace_attention(self):
        """La fenêtre d'attention porte le namespace dunei-attention, flouté par les règles de calque."""
        texte = (COQUE / "Composants" / "FenetreAttention.qml").read_text(encoding="utf-8")
        self.assertEqual(NAMESPACE.findall(texte), ["dunei-attention"])

    def test_namespaces_declares(self):
        """Chaque namespace écrit dans coque/**/*.qml figure dans [glass].namespaces ou est [bureau].namespace dans tokens.toml,
        sauf les calques du verrou nommés dans HORS_VERRE, qui ne doivent pas être floutés."""
        trouves = {}
        for f in COQUE.rglob("*.qml"):
            for n in NAMESPACE.findall(f.read_text(encoding="utf-8")):
                trouves.setdefault(n, []).append(f.relative_to(ROOT).as_posix())
        self.assertTrue(trouves, "aucun namespace trouvé : motif périmé ?")
        for n, fichiers in trouves.items():
            with self.subTest(namespace=n):
                self.assertIn(n, declares() | HORS_VERRE.keys(), f"namespace non déclaré dans tokens.toml : {fichiers}")

    def test_hors_verre_jamais_flouté(self):
        """Un calque déclaré hors du verre n'est pas, en même temps, dans [glass].namespaces."""
        self.assertFalse(HORS_VERRE.keys() & declares())

    def test_banc_du_verre_porte_le_namespace_de_la_barre(self):
        """Le banc d'essai du verre emprunte le namespace de la future barre, pour éprouver ses règles de calque."""
        texte = (COQUE / "outils" / "verre" / "shell.qml").read_text(encoding="utf-8")
        self.assertEqual(NAMESPACE.findall(texte), ["dunei-barre"])


if __name__ == "__main__":
    unittest.main()
