"""Cible Code - OSS — les deux thèmes, jour et nuit, de l'extension locale dunei.dunei-theme (L3-25).

Code relit à chaud le fichier du thème affiché parce que l'extension le déclare avec _watch, clé interne de VS Code.
make install pose l'extension ; le démon de thème réécrit ensuite ses deux fichiers.
"""

from __future__ import annotations

import io
import json
import zipfile

from ..color import to_hex
from ..model import resolve, role_text, theme_data, themes
from .syntaxe import CATEGORIES

IDENTIFIANT, VERSION = "dunei.dunei-theme", "1.0.0"
DOSSIER = f"{IDENTIFIANT}-{VERSION}"  # nom que Code donne au dossier de l'extension posée
NOMS = {"jour": "DuneI jour", "nuit": "DuneI nuit"}  # moment → nom du thème dans les réglages de Code
BASES = {"jour": "vs", "nuit": "vs-dark"}            # moment → thème de Code qui complète les couleurs non fixées
MANIFESTE = {
    "name": "dunei-theme", "displayName": "DuneI", "description": "Couleurs de DuneI, réécrites par son démon de thème",
    "publisher": "dunei", "version": VERSION, "engines": {"vscode": "^1.60.0"}, "categories": ["Themes"],
    "contributes": {"themes": [{"id": n, "label": n, "uiTheme": BASES[m], "path": f"./themes/{m}.json", "_watch": True}
                               for m, n in NOMS.items()]},
}
VOILES = {"jour": (0.2, 0.12), "nuit": (0.4, 0.2)}  # opacités d'accent : sélection, occurrences ; le texte doit rester lisible

# Portées TextMate → style de KWrite, dont CATEGORIES donne la couleur : les deux éditeurs répartissent les couleurs de même.
PORTEES = {
    "Keyword": ["keyword", "storage", "keyword.control", "variable.language", "entity.name.tag", "markup.heading"],
    "Function": ["entity.name.function", "support.function", "meta.function-call.generic", "entity.name.command"],
    "String": ["string", "constant.character", "markup.inline.raw", "markup.fenced_code"],
    "DecVal": ["constant.numeric", "constant.language", "constant.other"],
    "DataType": ["entity.name.type", "entity.name.class", "support.type", "support.class", "entity.other.attribute-name",
                 "entity.other.inherited-class", "support.type.property-name"],
}
JETONS = {  # jeton sémantique du serveur de langage → style de KWrite
    "keyword": "Keyword", "function": "Function", "method": "Function", "string": "String", "number": "DecVal",
    "enumMember": "DecVal", "type": "DataType", "class": "DataType", "interface": "DataType",
    "enum": "DataType", "typeParameter": "DataType", "namespace": "DataType",
}


def _couleurs(m: dict, moment: str) -> dict[str, str]:
    """Couleurs de l'interface de Code.

    Entrées : m — sortie de model.resolve ; moment — « jour » ou « nuit », pour l'opacité des voiles.
    Sortie : {clé de couleur de Code : #rrggbb ou #rrggbbaa}. Erreurs : KeyError si un rôle, un niveau ou une sémantique manque.
    Dépendances : color.to_hex, model.role_text, VOILES.
    """
    r, e, sem = m["roles"], m["elevation"], m["semantic"]
    texte, second, faible, bord = r["text-primary"], r["text-secondary"], r["text-tertiary"], r["border-subtle"]
    accent, sur, seul = m["accent"], m["on_accent"], m["accent_standalone"]
    groupes = [
        (e["e0"], "editor.background editorGutter.background tab.activeBackground tab.unfocusedActiveBackground "
                  "breadcrumb.background panel.background terminal.background editorGroup.emptyBackground peekViewEditor.background"),
        (e["e1"], "sideBar.background sideBarTitle.background sideBarSectionHeader.background activityBar.background "
                  "titleBar.activeBackground titleBar.inactiveBackground statusBar.background statusBar.noFolderBackground "
                  "statusBar.debuggingBackground statusBarItem.remoteBackground editorGroupHeader.tabsBackground "
                  "editorGroupHeader.noTabsBackground tab.inactiveBackground tab.unfocusedInactiveBackground "
                  "editor.lineHighlightBackground commandCenter.background peekViewResult.background"),
        (e["e2"], "list.hoverBackground tab.hoverBackground tab.unfocusedHoverBackground statusBarItem.hoverBackground "
                  "commandCenter.activeBackground textCodeBlock.background textBlockQuote.background peekViewTitle.background"),
        (e["e3"], "menu.background editorWidget.background editorHoverWidget.background editorSuggestWidget.background "
                  "quickInput.background quickInputTitle.background notifications.background notificationCenterHeader.background "
                  "dropdown.background dropdown.listBackground list.inactiveSelectionBackground"),
        (e["field"], "input.background checkbox.background settings.textInputBackground settings.numberInputBackground"),
        (r["control-raised"], "button.secondaryBackground keybindingLabel.background toolbar.hoverBackground"),
        (bord, "sideBar.border sideBarSectionHeader.border activityBar.border titleBar.border statusBar.border panel.border tab.border "
               "editorGroup.border editorGroupHeader.tabsBorder statusBar.noFolderBorder statusBar.debuggingBorder menu.separatorBackground "
               "notifications.border pickerGroup.border commandCenter.border textBlockQuote.border editorIndentGuide.background1 "
               "tree.indentGuidesStroke widget.border menu.border editorWidget.border editorHoverWidget.border "
               "editorSuggestWidget.border keybindingLabel.border keybindingLabel.bottomBorder"),
        (r["border-default"], "input.border dropdown.border checkbox.border editorBracketMatch.border editorIndentGuide.activeBackground1"),
        (texte, "foreground editor.foreground sideBar.foreground sideBarTitle.foreground sideBarSectionHeader.foreground "
                "activityBar.foreground titleBar.activeForeground statusBar.debuggingForeground statusBarItem.remoteForeground "
                "statusBarItem.hoverForeground tab.activeForeground tab.hoverForeground panelTitle.activeForeground "
                "input.foreground dropdown.foreground checkbox.foreground menu.foreground quickInput.foreground "
                "editorWidget.foreground editorHoverWidget.foreground editorSuggestWidget.foreground notifications.foreground "
                "notificationCenterHeader.foreground list.hoverForeground list.inactiveSelectionForeground "
                "button.secondaryForeground breadcrumb.focusForeground breadcrumb.activeSelectionForeground "
                "editorLineNumber.activeForeground keybindingLabel.foreground commandCenter.activeForeground "
                "textLink.foreground textLink.activeForeground"),
        (second, "descriptionForeground icon.foreground activityBar.inactiveForeground titleBar.inactiveForeground "
                 "statusBar.foreground statusBar.noFolderForeground tab.inactiveForeground tab.unfocusedActiveForeground "
                 "tab.unfocusedInactiveForeground panelTitle.inactiveForeground breadcrumb.foreground commandCenter.foreground "
                 "input.placeholderForeground editor.placeholder.foreground pickerGroup.foreground "
                 "editorBracketHighlight.foreground1 editorBracketHighlight.foreground2 editorBracketHighlight.foreground3 "
                 "editorBracketHighlight.foreground4 editorBracketHighlight.foreground5 editorBracketHighlight.foreground6 "
                 "editorBracketHighlight.unexpectedBracket.foreground"),
        (faible, "editorLineNumber.foreground"),
        (r["text-disabled"], "disabledForeground gitDecoration.ignoredResourceForeground"),
        (accent, "button.background badge.background activityBarBadge.background list.activeSelectionBackground "
                 "quickInputList.focusBackground menu.selectionBackground editorSuggestWidget.selectedBackground "
                 "progressBar.background statusBarItem.prominentBackground"),
        (sur, "button.foreground badge.foreground activityBarBadge.foreground list.activeSelectionForeground "
              "list.activeSelectionIconForeground quickInputList.focusForeground quickInputList.focusIconForeground "
              "menu.selectionForeground editorSuggestWidget.selectedForeground editorSuggestWidget.selectedIconForeground "
              "statusBarItem.prominentForeground list.focusHighlightForeground quickInputList.focusHighlightForeground "
              "editorSuggestWidget.focusHighlightForeground"),
        (seul, "focusBorder editorCursor.foreground terminalCursor.foreground list.highlightForeground "
               "editorSuggestWidget.highlightForeground activityBar.activeBorder panelTitle.activeBorder peekView.border"),
        (sem["error"], "errorForeground editorError.foreground list.errorForeground gitDecoration.deletedResourceForeground "
                       "gitDecoration.conflictingResourceForeground editorGutter.deletedBackground notificationsErrorIcon.foreground "
                       "inputValidation.errorBorder"),
        (sem["warning"], "editorWarning.foreground list.warningForeground gitDecoration.modifiedResourceForeground "
                         "editorGutter.modifiedBackground notificationsWarningIcon.foreground inputValidation.warningBorder"),
        (sem["success"], "gitDecoration.untrackedResourceForeground gitDecoration.addedResourceForeground editorGutter.addedBackground"),
        (sem["info"], "editorInfo.foreground gitDecoration.renamedResourceForeground notificationsInfoIcon.foreground inputValidation.infoBorder"),
    ]
    out = {cle: to_hex(c) for c, cles in groupes for cle in cles.split()}
    fort, leger = (f"{to_hex(accent)}{round(a * 255):02x}" for a in VOILES[moment])
    out |= dict.fromkeys(("editor.selectionBackground", "terminal.selectionBackground", "editor.findMatchBackground", "selection.background"), fort)
    out |= dict.fromkeys(("editor.inactiveSelectionBackground", "editor.selectionHighlightBackground", "editor.wordHighlightBackground",
                          "editor.wordHighlightStrongBackground", "editor.findMatchHighlightBackground", "list.dropBackground"), leger)
    # Accent et terminal : comme kitty, le texte est le rôle du bureau ; aucun filet sous l'onglet actif, son fond le désigne.
    return out | {"terminal.foreground": to_hex(r[role_text(m["raw"], "surface-base")]),
                  "button.hoverBackground": to_hex(accent), "button.secondaryHoverBackground": to_hex(r["border-default"]),
                  "tab.activeBorderTop": "#00000000", "tab.unfocusedActiveBorderTop": "#00000000"}


def emit(model: dict, moment: str) -> str:
    """Thème de Code pour un modèle.

    Entrées : model — sortie de model.resolve ; moment — « jour » ou « nuit ».
    Sortie : le JSON du thème, au format color-theme de VS Code.
    Erreurs : KeyError si un rôle, un niveau ou une sémantique manque ; IndexError si la palette catégorielle a moins de cinq
              couleurs. Dépendances : _couleurs, color.to_hex, syntaxe.CATEGORIES, PORTEES, JETONS.
    """
    r = model["roles"]
    style = {s: to_hex(model["categorical"][CATEGORIES[s]]) for s in PORTEES}
    regles = [{"scope": p, "settings": {"foreground": style[s]}} for s, p in PORTEES.items()]
    regles += [
        {"scope": ["keyword", "storage", "markup.heading", "markup.bold"], "settings": {"fontStyle": "bold"}},
        {"scope": ["keyword.operator", "punctuation"], "settings": {"foreground": to_hex(r["text-secondary"]), "fontStyle": ""}},
        {"scope": ["comment", "punctuation.definition.comment"], "settings": {"foreground": to_hex(r["text-secondary"]), "fontStyle": "italic"}},
        {"scope": ["markup.italic"], "settings": {"fontStyle": "italic"}},
    ]
    return json.dumps({"_comments": "GÉNÉRÉ depuis tokens.toml — NE PAS MODIFIER À LA MAIN", "name": NOMS[moment],
                       "type": "light" if moment == "jour" else "dark", "colors": _couleurs(model, moment), "tokenColors": regles,
                       "semanticHighlighting": True, "semanticTokenColors": {j: style[s] for j, s in JETONS.items()}},
                      ensure_ascii=False, indent=1) + "\n"


def jeu(data: dict, famille: str, *reglage) -> dict[str, str]:
    """Les deux thèmes d'une famille à un réglage.

    Entrées : data — TOML brut ; famille — famille active ; reglage — teinte, puis
              intensité et gris facultatifs, dans l'ordre de model.resolve (un Reglage déplié convient).
    Sortie : {moment : JSON du thème}. Un moment que la famille n'offre pas vient de la première famille qui l'offre.
    Erreurs : celles de resolve et d'emit ; StopIteration si aucune famille n'offre un moment.
    Dépendances : model.themes, model.theme_data, model.resolve, emit.
    """
    permis = themes(data)
    choix = {m: famille if (famille, m) in permis else next(f for f, n in permis if n == m) for m in NOMS}
    return {m: emit(resolve(theme_data(data, f, m), *reglage), m) for m, f in choix.items()}


def paquet(textes: dict[str, str]) -> bytes:
    """Extension au format vsix, que pose « code --install-extension ».

    Entrée : textes — {moment : JSON du thème}, sortie de jeu. Sortie : octets de l'archive.
    Erreurs : aucune. Dépendances : zipfile, MANIFESTE.
    """
    types = ('<?xml version="1.0" encoding="utf-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
             '<Default Extension=".json" ContentType="application/json"/><Default Extension=".vsixmanifest" ContentType="text/xml"/></Types>')
    vsix = ('<?xml version="1.0" encoding="utf-8"?><PackageManifest Version="2.0.0" xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011">'
            f'<Metadata><Identity Language="en-US" Id="{MANIFESTE["name"]}" Version="{VERSION}" Publisher="{MANIFESTE["publisher"]}"/>'
            '<DisplayName>DuneI</DisplayName><Description>DuneI</Description></Metadata>'
            '<Installation><InstallationTarget Id="Microsoft.VisualStudio.Code"/></Installation><Dependencies/>'
            '<Assets><Asset Type="Microsoft.VisualStudio.Code.Manifest" Path="extension/package.json" Addressable="true"/></Assets></PackageManifest>')
    sortie = io.BytesIO()
    with zipfile.ZipFile(sortie, "w") as z:
        z.writestr("[Content_Types].xml", types)
        z.writestr("extension.vsixmanifest", vsix)
        z.writestr("extension/package.json", json.dumps(MANIFESTE, ensure_ascii=False, indent=1))
        for moment, texte in textes.items():
            z.writestr(f"extension/themes/{moment}.json", texte)
    return sortie.getvalue()
