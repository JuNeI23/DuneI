"""Cible Qt — schéma de couleurs, polices, style et icônes KDE (kdeglobals).

Destination : ~/.config/kdeglobals. Le thème de plateforme KDE (plasma-integration,
QT_QPA_PLATFORMTHEME=kde, L2-49) le lit au lancement de chaque application Qt et le
relit à chaud quand le démon de thème émet le signal D-Bus notifyChange.
Les polices sont écrites au format Qt 6, poids sur l'échelle OpenType, tailles en points : 0,75 point par pixel.

La correspondance est une DÉCISION DE DESIGN, pas une conversion mécanique.
Elle projette le modèle d'élévation (niveaux lus dans [elevation]) sur les
jeux de couleurs KDE :
    View   = ce qui reçoit du contenu  → s'enfonce  → E0
    Window = corps de fenêtre                        → E1
    Header = barres et en-têtes                      → E2
    Button = ce qui s'élève                          → E3
"""

from __future__ import annotations

from ..color import to_rgb_csv

# Qt compte 96 points logiques par pouce et 72 points par pouce : un pixel vaut 0,75 point.
POINTS_PAR_PIXEL = 0.75
# Fin d'une police au format Qt 6 (seize champs, celui qu'écrit KDE). Avec dix champs, Qt 6 lit le poids sur
# l'ancienne échelle de Qt 5 (0 à 99) : 400 y devient Black et tout le texte passe en gras (L2-49, essai du 18 décembre).
QT6_FIN = "0,0,0,0,0,0,0,0,0,0,1"


def taille_points(px: float) -> str:
    """Taille de police en points pour kdeglobals.

    Entrée : px — taille en pixels lue dans [type] de tokens.toml.
    Sortie : la taille en points, au format le plus court (13 → "9.75", 16 → "12").
    Erreurs : TypeError si px n'est pas un nombre. Dépendances : aucune.
    """
    return f"{px * POINTS_PAR_PIXEL:g}"


def emit(model: dict) -> str:
    """Schéma de couleurs KDE.

    Entrée : model — sortie de model.resolve.
    Sortie : contenu de kdeglobals : sections [General] (schéma et polices), [Colors:*], [KDE] (style) et [Icons].
    Erreurs : KeyError si un rôle, un niveau d'élévation ou une clé du TOML manque.
    Dépendances : color.to_rgb_csv.
    """
    r, e, raw, sem = model["roles"], model["elevation"], model["raw"], model["semantic"]
    accent, on_accent = model["accent"], model["on_accent"]

    def common(fg_normal, fg_inactive):
        """Jeu de premiers plans commun à tous les jeux de couleurs.

        Entrées : fg_normal, fg_inactive — Oklch du texte normal et inactif.
        Sortie : {clé KDE: Oklch}. Les sémantiques restent INVARIANTES.
        Erreurs : KeyError si un rôle manque. Dépendances : aucune.
        """
        return {
            "ForegroundNormal": fg_normal,
            "ForegroundInactive": fg_inactive,
            "ForegroundActive": accent,
            "ForegroundLink": accent,
            "ForegroundVisited": r["text-disabled"],
            "ForegroundNegative": sem["error"],
            "ForegroundNeutral": sem["warning"],
            "ForegroundPositive": sem["success"],
            "DecorationFocus": accent,
            "DecorationHover": accent,
        }

    text = common(r["text-primary"], r["text-tertiary"])
    sets = {
        "Colors:View": dict(BackgroundNormal=e["e0"], BackgroundAlternate=e["e1"], **text),
        "Colors:Window": dict(BackgroundNormal=e["e1"], BackgroundAlternate=e["e2"], **text),
        "Colors:Header": dict(BackgroundNormal=e["e2"], BackgroundAlternate=e["e3"], **text),
        "Colors:Button": dict(BackgroundNormal=e["e3"], BackgroundAlternate=e["e2"], **text),
        "Colors:Tooltip": dict(BackgroundNormal=e["e3"], BackgroundAlternate=e["e2"], **text),
        "Colors:Selection": dict(BackgroundNormal=accent, BackgroundAlternate=accent, **common(on_accent, on_accent)),
        "Colors:Complementary": dict(BackgroundNormal=e["e2"], BackgroundAlternate=e["e3"], **text),
    }

    t, name = raw["type"], raw["meta"]["name"]

    def police(cle, famille, px):
        """Ligne de police au format Qt 6, poids régulier des jetons.

        Entrées : cle — clé de kdeglobals ; famille — nom de la police ; px — taille en pixels.
        Sortie : « cle=famille,points,-1,5,poids,… ». Erreurs : KeyError si weight_regular manque.
        Dépendances : taille_points, QT6_FIN.
        """
        return f"{cle}={famille},{taille_points(px)},-1,5,{t['weight_regular']},{QT6_FIN}"

    out = [
        "# GÉNÉRÉ depuis tokens.toml — NE PAS MODIFIER À LA MAIN",
        "# Destination : ~/.config/kdeglobals, lu par le thème de plateforme KDE des applications Qt.",
        "# Relu à chaud au signal notifyChange du démon de thème ; tailles de police en points.",
        "",
        "[General]",
        f"ColorScheme={name}",
        f"Name=Theme machine (teinte {model['hue']}°)",
        "shadeSortColumn=true",
        # Terminal ouvert par les applications KDE ; absent, elles cherchent Konsole (L3-12).
        "TerminalApplication=kitty",
        "TerminalService=kitty.desktop",
        police("font", t["interface"], t["base_size"]),
        police("fixed", t["mono"], t["base_size"]),
        # Menus et barres d'outils ont leur propre clé ; absente, KDE y met Noto Sans 10.
        police("menuFont", t["interface"], t["base_size"]),
        police("toolBarFont", t["interface"], t["base_size"]),
        police("smallestReadableFont", t["interface"], t["scale"][0]),
        "",
    ]
    for section, colors in sets.items():
        out.append(f"[{section}]")
        out += [f"{key}={to_rgb_csv(col)}" for key, col in colors.items()]
        out.append("")

    out += [
        "[KDE]",
        "widgetStyle=Breeze",
        "",
        "[Icons]",
        f"Theme={raw['icons']['kde_theme']}",
        "",
    ]
    return "\n".join(out) + "\n"
