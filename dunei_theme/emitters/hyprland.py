"""Cible Hyprland 0.56 — modules Lua de géométrie, d'ombre et de règles de fenêtre.

Chaque module RETOURNE des données, sans appeler `hl` lui-même :
    hl.config(require("generated.hyprland-tokens"))
Données pures, sans effet de bord au chargement : la configuration choisit quand
et comment les appliquer, un fragment machine peut les surcharger ensuite, et le
fichier se vérifie avec un interpréteur Lua nu, sans Hyprland.
"""

from __future__ import annotations

from ..color import Oklch, to_srgb255
from ..model import bureaux


def _rgba(col: Oklch, alpha: float) -> str:
    """Couleur translucide au format Hyprland `rgba(rrggbbaa)`.

    Entrées : col — couleur ; alpha — opacité de 0 à 1.
    Sortie : chaîne hexadécimale. Erreurs : aucune. Dépendances : color.to_srgb255.
    """
    return "rgba({:02x}{:02x}{:02x}{:02x})".format(*to_srgb255(col), round(alpha * 255))


def _validate(raw: dict) -> None:
    """Contrôles bloquants des jetons de fenêtre.

    Entrée : raw — TOML brut du modèle.
    Sortie : aucune.
    Erreurs : ValueError si un jeton n'est pas un entier (un booléen est refusé), si la portée de
              l'ombre des fenêtres sort de 1 à 100 (bornes de Hyprland, 0 éteindrait l'ombre), si la portée
              ou le décalage n'est pas un multiple de la base (bible, ch. 3), si render_power sort de 1
              à 4 (bornes de Hyprland), si window.shadow.inactive_opacity n'est pas un nombre ou sort
              de 0 à surface_material.shade_opacity (une ombre inactive plus forte que l'active
              inverserait le repère de la fenêtre active, D374), si border_width ou radii.fullscreen est négatif, ou si
              window.resize_step n'appartient pas à spacing.scale (le pas de redimensionnement reste
              sur l'échelle des espacements).
    Dépendances : aucune.
    """
    s, base = raw["window"]["shadow"], raw["scaling"]["height_multiple"]
    tokens = {f"window.shadow.{k}": s[k] for k in ("range", "offset_y", "render_power")}
    tokens |= {"window.border_width": raw["window"]["border_width"], "radii.fullscreen": raw["radii"]["fullscreen"]}
    tokens["window.resize_step"] = raw["window"]["resize_step"]
    for name, val in tokens.items():
        if type(val) is not int:
            raise ValueError(f"{name} = {val!r} : entier attendu")
    if not 1 <= s["range"] <= 100:
        raise ValueError(f"window.shadow.range = {s['range']} hors des bornes de Hyprland (1 à 100)")
    for key in ("range", "offset_y"):
        if s[key] % base:
            raise ValueError(f"window.shadow.{key} = {s[key]} n'est pas un multiple de {base}")
    inactive, active = s["inactive_opacity"], raw["surface_material"]["shade_opacity"]
    if type(inactive) not in (int, float) or not 0 <= inactive <= active:
        raise ValueError(f"window.shadow.inactive_opacity = {inactive!r} : nombre de 0 à {active} (shade_opacity) attendu")
    if not 1 <= s["render_power"] <= 4:
        raise ValueError(f"window.shadow.render_power = {s['render_power']} hors des bornes de Hyprland (1 à 4)")
    for name in ("window.border_width", "radii.fullscreen"):
        if tokens[name] < 0:
            raise ValueError(f"{name} = {tokens[name]} : entier positif ou nul attendu")
    if tokens["window.resize_step"] not in raw["spacing"]["scale"]:
        raise ValueError(f"window.resize_step = {tokens['window.resize_step']} n'appartient pas à "
                         f"spacing.scale {raw['spacing']['scale']}")


def _validate_glass(raw: dict) -> None:
    """Contrôles bloquants des jetons du verre.

    Entrée : raw — TOML brut du modèle.
    Sortie : aucune.
    Erreurs : ValueError si glass.ignore_alpha ne dépasse pas l'ombrage d'élévation ni le voile
              (render.scrim_opacity), qui ne doivent jamais être floutés, si elle atteint l'opacité
              minimale du verre sur tous les moments (la config Hyprland est unique), si glass.ignore_alpha_voile,
              seuil des calques de glass.voile_flou, n'est pas entre 0 et l'opacité du voile, ou si glass.xray,
              glass.fondu ou glass.voile_flou nomme un calque absent de glass.namespaces.
    Dépendances : aucune.
    """
    g = raw["glass"]
    plancher = max(raw["surface_material"]["shade_opacity"], raw["render"]["scrim_opacity"])
    plafond = min(min(m.get("glass", {}).get(k, g[k]) for m in (raw.get("moments") or {}).values() for k in
                      ("e2_opacity", "e3_opacity", "presquile_opacity")), g["e2_opacity"], g["e3_opacity"],
                  g["presquile_opacity"])
    if not plancher < g["ignore_alpha"] < plafond:
        raise ValueError(f"glass.ignore_alpha = {g['ignore_alpha']} : doit dépasser {plancher} (ombre, voile) "
                         f"et rester sous {plafond} (verre)")
    if not 0 < g["ignore_alpha_voile"] < raw["render"]["scrim_opacity"]:
        raise ValueError(f"glass.ignore_alpha_voile = {g['ignore_alpha_voile']} : doit rester entre 0 et "
                         f"{raw['render']['scrim_opacity']} (voile)")
    for cle in ("xray", "fondu", "voile_flou"):
        if horsliste := [n for n in g.get(cle, []) if n not in g["namespaces"]]:
            raise ValueError(f"glass.{cle} = {horsliste} : calques absents de glass.namespaces {g['namespaces']}")


def emit(model: dict) -> str:
    """Module Lua des options `general`, `decoration` et `misc` de Hyprland.

    Entrée : model — sortie de model.resolve.
    Sortie : contenu de hyprland-tokens.lua (une table Lua retournée).
    Erreurs : KeyError si le TOML brut manque ; ValueError transmise par _validate.
    Dépendances : _validate, _rgba, color.Oklch.
    """
    raw = model["raw"]
    _validate(raw)
    g = raw["glass"]
    d, s, mat = raw["density"]["comfortable"], raw["window"]["shadow"], raw["surface_material"]
    return "\n".join([
        "-- GÉNÉRÉ depuis tokens.toml — NE PAS MODIFIER À LA MAIN",
        "-- Usage : hl.config(require(\"generated.hyprland-tokens\"))",
        f"-- thème : teinte {model['hue']}°",
        "return {",
        "    general = {",
        # Hyprland applique gaps_in de chaque côté : deux voisines donnent la gouttière entière.
        f"        gaps_in     = {d['tiling_gutter'] // 2},",
        f"        gaps_out    = {d['tiling_margin']},",
        f"        border_size = {raw['window']['border_width']},",
        "    },",
        "    decoration = {",
        f"        rounding = {raw['radii']['window']},",
        # Ombre de toutes les fenêtres : marquée sur la fenêtre active, légère sur les autres (D374) ; le passage de
        # l'une à l'autre suit l'animation fadeShadow. hyprland-rules.lua ne la retire qu'au plein écran.
        "        shadow = {",
        "            enabled      = true,",
        f"            range        = {s['range']},",
        f"            render_power = {s['render_power']},",
        f"            offset       = {{ 0, {s['offset_y']} }},",
        f"            color        = \"{_rgba(Oklch(**mat['shadow_color']), mat['shade_opacity'])}\",",
        f"            color_inactive = \"{_rgba(Oklch(**mat['shadow_color']), s['inactive_opacity'])}\",",
        "        },",
        # Flou du verre de la coque ; les popups des applications ne sont jamais floutés.
        "        blur = {",
        "            enabled           = true,",
        f"            size              = {g['blur_size']},",
        f"            passes            = {g['blur_passes']},",
        "            popups            = false,",
        "            new_optimizations = true,",
        # Le flou suit l'opacité de la fenêtre : pendant le fondu d'ouverture, il paraît avec elle, et non d'un
        # bloc avant son fond (D171). Aucune règle ne rend une fenêtre translucide, donc rien d'autre ne change.
        "            ignore_opacity    = false,",
        "        },",
        "    },",
        "    misc = {",
        # Fond du compositeur, visible sans fond d'écran et avant le verrou initial (L1-10) : rôle bureau.
        f"        background_color = \"{_rgba(model['roles']['surface-base'], 1)}\",",
        "    },",
        "}",
    ]) + "\n"


def emit_rules(model: dict) -> str:
    """Module Lua des règles de fenêtre d'apparence, dérivées des jetons.

    Entrée : model — sortie de model.resolve.
    Sortie : contenu de hyprland-rules.lua (une liste Lua retournée, appliquée par modules/regles.lua).
             La règle de la couche 1 n'existe que si E1 n'a pas d'ombre. Le plein écran vise l'état
             interne 2 seul : une fenêtre agrandie (état 1) garde ses gouttières et ses coins, comme
             une tuile (D31, suite du 2026-10-15). Le plein écran vient en
             dernier, pour qu'une règle de plein écran l'emporte sur toute règle plus générale qui
             poserait une valeur contraire. Avec les jetons du dépôt, E1 a une ombre (D374) : le
             plein écran est la seule règle émise. Le terminal des mises à jour (classe dunei-maj, L2-38) prend
             la taille du jeton maj.terminal ; son comportement (flottant, centré, entrée) vit dans modules/regles.lua. De même, les fenêtres du portail
             GTK sont plafonnées à fichiers.part_max de l'écran (L3-29).
    Erreurs : KeyError si le TOML brut manque ; ValueError transmise par _validate.
    Dépendances : _validate.
    """
    raw = model["raw"]
    _validate(raw)
    rules = [] if raw["elevation"]["e1"]["shadow"] else [
        '    { name = "couche-1-sans-ombre", match = { float = false }, no_shadow = true },']
    largeur, hauteur = raw["maj"]["terminal"]
    rules.append(f'    {{ name = "fenetre-maj-taille", match = {{ class = "^dunei-maj$" }}, size = {{ {largeur}, {hauteur} }} }},')
    l_max, h_max = raw["fichiers"]["part_max"]
    rules.append('    { name = "fenetre-fichiers-taille", match = { class = "^xdg-desktop-portal-gtk$" }, '
                 f'max_size = {{ "monitor_w*{l_max:g}", "monitor_h*{h_max:g}" }} }},')
    rules.append('    { name = "plein-ecran-nu", match = { fullscreen_state_internal = 2 }, no_shadow = true, '
                 f'rounding = {raw["radii"]["fullscreen"]} }},')
    return "\n".join([
        "-- GÉNÉRÉ depuis tokens.toml — NE PAS MODIFIER À LA MAIN",
        "-- Usage : for _, r in ipairs(require(\"generated.hyprland-rules\")) do hl.window_rule(r) end",
        "return {",
        *rules,
        "}",
    ]) + "\n"


def emit_layer_rules(model: dict) -> str:
    """Module Lua des règles de calque du verre dépoli de la coque.

    Entrée : model — sortie de model.resolve.
    Sortie : contenu de hyprland-layers.lua (une liste Lua retournée, appliquée par modules/regles.lua),
             une règle par calque de glass.namespaces : flou, flou des popups, seuil d'alpha ignoré
             (plus bas pour les calques de glass.voile_flou, dont le voile est flouté)
             et, pour les calques de glass.xray seulement, flou du fond seul ; pour ceux de glass.fondu,
             l'animation « fade » (apparition et disparition en fondu, sans le popin des calques) ; puis la règle du fond d'écran
             ([bureau].namespace), sans flou, qui retire seulement l'animation d'apparition du calque.
    Erreurs : KeyError si le TOML brut ou [bureau].namespace manque ; ValueError transmise par _validate_glass.
    Dépendances : _validate_glass.
    """
    g = model["raw"]["glass"]
    _validate_glass(model["raw"])
    rules = [f'    {{ name = "dunei-verre-{ns}", match = {{ namespace = "^{ns}$" }}, blur = true, '
             f'blur_popups = true, ignore_alpha = {g["ignore_alpha_voile" if ns in g["voile_flou"] else "ignore_alpha"]}, xray = {str(ns in g["xray"]).lower()}'
             f'{", animation = \"fade\"" if ns in g.get("fondu", []) else ""} }},'
             for ns in g["namespaces"]]
    fond = model["raw"]["bureau"]["namespace"]
    rules.append(f'    {{ name = "{fond}", match = {{ namespace = "^{fond}$" }}, no_anim = true }},')
    return "\n".join([
        "-- GÉNÉRÉ depuis tokens.toml — NE PAS MODIFIER À LA MAIN",
        "-- Usage : for _, r in ipairs(require(\"generated.hyprland-layers\")) do hl.layer_rule(r) end",
        "return {",
        *rules,
        "}",
    ]) + "\n"


def emit_binds(model: dict) -> str:
    """Module Lua des valeurs lues par les raccourcis.

    Entrée : model — sortie de model.resolve.
    Sortie : contenu de hyprland-binds.lua (une table Lua retournée, lue par modules/clavier.lua).
    Erreurs : KeyError si le TOML brut manque ; ValueError transmise par _validate ou model.bureaux (nombre de bureaux invalide).
    Dépendances : _validate, model.bureaux.
    """
    raw = model["raw"]
    _validate(raw)
    return "\n".join([
        "-- GÉNÉRÉ depuis tokens.toml — NE PAS MODIFIER À LA MAIN",
        "-- Usage : local pas = require(\"generated.hyprland-binds\").resize_step",
        "return {",
        f"    resize_step = {raw['window']['resize_step']},",
        f"    bureaux = {bureaux(raw)},",
        "}",
    ]) + "\n"
