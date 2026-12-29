"""Cible KSyntaxHighlighting — thèmes de l'éditeur de texte KWrite (L3-13).

Une fenêtre ouverte relit la palette à chaud, mais jamais les fichiers de thème : elle cherche, parmi ceux chargés à son
démarrage, celui dont le fond et la sélection valent exactement ceux de la palette. DuneI pose donc d'avance un thème par
couple famille × moment et par teinte. Un réglage particulier (intensité ou gris choisis à la main, L4-11) reçoit le sien
du service de thème, quand un fond d'écran le retient : les poser tous d'avance en demanderait des dizaines de milliers. Les noms de clés sont ceux de KSyntaxHighlighting 6.
"""

from __future__ import annotations

import json
from collections.abc import Iterable

from ..color import to_hex
from ..model import accent_muet, resolve, theme_data, themes
from ..reglage import Reglage
from ..teintes import toutes

DOSSIER = ("org.kde.syntax-highlighting", "themes")   # sous $XDG_DATA_HOME
PREFIXE = "dunei-"
PREFIXE_FOND = "dunei-fond-"   # thèmes écrits par le service ; make install n'y touche pas
REVISION = 1

# Style de texte → indice dans la palette catégorielle, dont les décalages gardent 30° entre deux couleurs (bible).
CATEGORIES = {
    "Keyword": 0, "ControlFlow": 0, "Import": 0, "Preprocessor": 0,
    "Function": 1, "BuiltIn": 1, "Extension": 1,
    "String": 2, "VerbatimString": 2, "SpecialString": 2, "Char": 2, "SpecialChar": 2,
    "DecVal": 3, "BaseN": 3, "Float": 3, "Constant": 3,
    "DataType": 4, "Attribute": 4, "Variable": 4, "Others": 4,
}
# Style de texte → rôle de texte du modèle.
ROLES = {"Normal": "text-primary", "Operator": "text-secondary", "Comment": "text-secondary", "Documentation": "text-secondary",
         "CommentVar": "text-secondary", "Annotation": "text-secondary", "RegionMarker": "text-secondary"}
SEMANTIQUES = {"Information": "info", "Warning": "warning", "Alert": "warning", "Error": "error"}
FORMES = {"Keyword": "bold", "ControlFlow": "bold", "Alert": "bold", "Comment": "italic", "Error": "underline"}


def emit(model: dict, nom: str) -> str:
    """Thème de coloration d'un modèle.

    Entrées : model — sortie de model.resolve ; nom — nom affiché dans le menu des thèmes de KWrite.
    Sortie : le JSON du thème. BackgroundColor et TextSelection sont ceux de kdeglobals ([Colors:View] et
             [Colors:Selection]) : KWrite choisit le thème par eux.
    Erreurs : KeyError si un rôle, un niveau ou une sémantique manque ; IndexError si la palette catégorielle a moins de
              cinq couleurs. Dépendances : color.to_hex, model.accent_muet.
    """
    r, e, sem = model["roles"], model["elevation"], model["semantic"]
    couleurs = {s: model["categorical"][i] for s, i in CATEGORIES.items()}
    couleurs |= {s: r[role] for s, role in ROLES.items()} | {s: sem[cle] for s, cle in SEMANTIQUES.items()}
    sur_accent, muet = to_hex(model["on_accent"]), accent_muet(model)
    styles = {s: {"text-color": to_hex(c), "selected-text-color": sur_accent} | ({FORMES[s]: True} if s in FORMES else {})
              for s, c in couleurs.items()}
    editeur = {
        "BackgroundColor": e["e0"], "TextSelection": model["accent"], "CurrentLine": e["e1"],
        "IconBorder": e["e0"], "Separator": e["e0"], "CodeFolding": e["e2"], "BracketMatching": e["e3"],
        "LineNumbers": r["text-disabled"], "CurrentLineNumber": r["text-primary"],
        "IndentationLine": r["border-subtle"], "TabMarker": r["border-default"], "WordWrapMarker": r["border-subtle"],
        "SearchHighlight": muet, "ReplaceHighlight": muet,
        "ModifiedLines": sem["warning"], "SavedLines": sem["success"], "SpellChecking": sem["error"],
        "MarkBookmark": model["accent"], "MarkBreakpointActive": sem["error"], "MarkBreakpointReached": sem["warning"],
        "MarkBreakpointDisabled": r["text-disabled"], "MarkExecution": r["border-strong"],
        "MarkWarning": sem["warning"], "MarkError": sem["error"],
        "TemplateBackground": e["e1"], "TemplatePlaceholder": e["e2"], "TemplateFocusedPlaceholder": e["e3"],
        "TemplateReadOnlyPlaceholder": e["e1"],
    }
    return json.dumps({"_comments": ["GÉNÉRÉ depuis tokens.toml — NE PAS MODIFIER À LA MAIN"],
                       "metadata": {"name": nom, "revision": REVISION, "license": "SPDX-License-Identifier: MIT", "copyright": ["DuneI"]},
                       "text-styles": styles, "editor-colors": {k: to_hex(c) for k, c in editeur.items()}},
                      ensure_ascii=False, indent=1) + "\n"


def jeu(data: dict) -> dict[str, str]:
    """Tous les thèmes de coloration que le fond d'écran peut demander.

    Entrée : data — TOML brut.
    Sortie : {nom de fichier : contenu}, un par couple famille × moment et par teinte.
    Erreurs : celles de resolve et d'emit. Dépendances : model.themes, model.theme_data, teintes.toutes.
    """
    return {f"{PREFIXE}{f}-{m}-{t:03}.theme": emit(resolve(theme_data(data, f, m), t), f"DuneI {f} {m} {t:03}")
            for f, m in themes(data) for t in toutes(data)}


def particuliers(data: dict, reglages: Iterable[Reglage]) -> dict[str, str]:
    """Thèmes de coloration des réglages que jeu ne couvre pas.

    Entrées : data — TOML brut ; reglages — réglages valides, doublons et réglages par défaut admis.
    Sortie : {nom de fichier : contenu}, un par couple famille × moment et par réglage dont l'intensité ou les gris ne
             sont pas ceux par défaut. Erreurs : celles de resolve et d'emit.
    Dépendances : model.themes, model.theme_data, reglage.Reglage.
    """
    out = {}
    for r in {r for r in reglages if r != Reglage(r.teinte)}:
        suite = f"{r.teinte:03}-{r.intensite}-" + ("accent" if r.gris is None else f"{r.gris:03}")
        for f, m in themes(data):
            out[f"{PREFIXE_FOND}{f}-{m}-{suite}.theme"] = emit(resolve(theme_data(data, f, m), *r), f"DuneI {f} {m} {suite}")
    return out
