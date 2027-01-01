#!/usr/bin/env python3
"""Générateur du thème d'icônes XDG DuneI.

Lit la table icones/correspondances.toml (une entrée « base+pastille » compose deux glyphes en un SVG), les SVG
Phosphor versionnés et les glyphes hors Phosphor de sa section [externes] (rendus monochromes), puis écrit sous generated/icons/<thème>/
un index.theme et, pour chaque nom freedesktop, les variantes symbolic/<nom>-symbolic.svg (graisse de la table)
et symbolic/<nom>-fill-symbolic.svg (variante pleine). Le nom du thème et son héritage viennent de
tokens.toml [icons]. Aucun accès au réseau.

    python3 generate_icones.py [--out generated]
"""

from __future__ import annotations

import argparse
import re
import shutil
import sys
import tomllib
from pathlib import Path

from dunei_theme.emitters.icones_gtk import DIALOGUES
from phosphor import DEST, TABLE, charger, externes, glyphes, nom_fichier

# Couleur de repli du texte, reprise par la feuille de style que GTK remplace par la couleur du thème.
COULEUR_REPLI = "#bebebe"


# Thème des applications KDE : dossier de nos pictogrammes de lieux, taille maximale où ils servent, puis dossiers colorés de
# Breeze au-delà, lus sur place par un lien. KDE arrondit l'échelle 1,25 à 2 : les 22 px de la colonne en demandent 44 (L3-12).
LIEUX, LIEUX_MAX = "lieux", 47
LIEUX_GTK = "lieux_gtk"  # Groupe de la table réservé aux applications GTK (L3-29).
BREEZE = Path("/usr/share/icons/breeze-dark")
BREEZE_TAILLES = {"places/48": 48, "places/64": 64, "places/96": 96, "devices/64": 64}
# Breeze donne au Bureau une image multicolore : en grand, il reçoit son dossier, à la teinte de DuneI.
GRANDS = {"user-desktop": "places/96/folder-desktop"}
# La corbeille de Breeze est un bac gris, hors teinte : en grand, elle reçoit un dossier marqué d'une corbeille, versionné ici.
CORBEILLES, DOSSIER_CORBEILLE = ("user-trash", "user-trash-full"), Path("icones/breeze/dossier-corbeille.svg")
# Cadre des pictogrammes de lieux : une marge autour du glyphe, pour qu'il ne pèse pas plus que son libellé.
CADRE_LIEUX = "-20 -20 296 296"
# En petit, Breeze dessine les types de fichiers au trait, en couleur, sans fond : ils se perdent sur une sélection en accent
# plein. Ses feuilles de 32 px, qui portent leur propre fond, les remplacent (L4-20) : dossier = tailles nominale, minimale, maximale.
FEUILLES = {"breeze/mimetypes/32": (32, 8, LIEUX_MAX), "breeze/mimetypes/64": (64, LIEUX_MAX + 1, 256)}
# Le dossier plein, à la teinte, disparaîtrait dans cet accent : en petit, il garde son pictogramme, placé devant les feuilles.
PETITS = {"inode-directory": "places/16/folder"}
# Types de fichiers de Breeze, repris par le thème des applications GTK (L3-29).
TYPES = BREEZE / "mimetypes/64"


def index_kde(nom: str, herite: list[str]) -> str:
    """Contenu du fichier index.theme des applications KDE.

    Entrées : nom — nom du thème ; herite — thèmes parents, par ordre de priorité.
    Sortie : index_theme complété des lieux de DuneI en petit et de ceux de Breeze en grand. KDE prend un nom dans le
             premier thème qui le porte, à toute taille : sans les grands de Breeze ici, le dossier Documents deviendrait un
             pictogramme dans la vue. Les types de fichiers sont des feuilles à toute taille, sauf le petit dossier (L4-20).
    Erreurs : aucune. Dépendances : index_theme, LIEUX, LIEUX_MAX, GRANDS, PETITS, BREEZE_TAILLES, FEUILLES.
    """
    tailles = {f"breeze/{d}": f"Size={t}\nMinSize={t}\nMaxSize={t if t != 96 else 256}\n" for d, t in BREEZE_TAILLES.items()}
    dossiers = {LIEUX: f"Size=22\nMinSize=8\nMaxSize={LIEUX_MAX}\n", "grands": f"Size=96\nMinSize={LIEUX_MAX + 1}\nMaxSize=256\n"} | tailles
    dossiers |= {"petits": f"Size=16\nMinSize=8\nMaxSize={LIEUX_MAX}\n"}
    dossiers |= {d: f"Size={t}\nMinSize={mini}\nMaxSize={maxi}\n" for d, (t, mini, maxi) in FEUILLES.items()}
    return (index_theme(nom, herite).replace("Directories=symbolic", "Directories=" + ",".join(["symbolic", *dossiers]))
            + "".join(f"\n[{d}]\n{corps}Type=Scalable\n" for d, corps in dossiers.items()))


def index_gtk(nom: str, herite: list[str]) -> str:
    """Contenu du fichier index.theme des applications GTK.

    Entrées : nom — nom du thème ; herite — thèmes parents, par ordre de priorité.
    Sortie : texte du fichier, avec les lieux pleins (dossier LIEUX) et les types de fichiers de Breeze (« types »).
    Erreurs : aucune. Dépendances : LIEUX.
    """
    return (f"[Icon Theme]\nName={nom}\nComment=Lieux pleins de DuneI et types de fichiers de Breeze\n"
            f"Inherits={','.join(herite)}\nDirectories={LIEUX},types\n"
            f"\n[{LIEUX}]\nSize=16\nMinSize=8\nMaxSize=512\nType=Scalable\n"
            "\n[types]\nSize=64\nMinSize=8\nMaxSize=512\nType=Scalable\n")


def index_theme(nom: str, herite: list[str]) -> str:
    """Contenu du fichier index.theme.

    Entrées : nom — nom du thème ; herite — thèmes parents, par ordre de priorité.
    Sortie : texte du fichier, avec un unique répertoire « symbolic » de type Scalable. FollowsColorScheme
             demande au thème de plateforme KDE de recolorer les icônes, héritées de breeze-dark comprises, selon
             la palette de kdeglobals : sans elle, les icônes blanches de breeze-dark restent blanches en jour (L2-49).
    Erreurs : aucune. Dépendances : aucune.
    """
    return (
        "[Icon Theme]\n"
        f"Name={nom}\n"
        "Comment=Pictogrammes Phosphor du thème DuneI\n"
        f"Inherits={','.join(herite)}\n"
        "FollowsColorScheme=true\n"
        "Directories=symbolic\n"
        "\n"
        "[symbolic]\n"
        "Size=16\nMinSize=8\nMaxSize=512\nType=Scalable\n"
    )


def recolorable(svg: str) -> str:
    """Rend un SVG recolorable par GTK selon la convention ColorScheme-Text.

    Entrée : svg — texte d'un SVG Phosphor.
    Sortie : le SVG dont la racine porte fill="currentColor" et class="ColorScheme-Text", avec en premier enfant
             la feuille <style>.ColorScheme-Text{color:#bebebe}</style> ; tout le reste est conservé.
    Erreurs : ValueError si aucune racine <svg> n'est trouvée. Dépendances : re.
    """
    m = re.search(r"<svg\b([^>]*?)(/?)>", svg)
    if not m:
        raise ValueError("racine <svg> introuvable")
    attrs = re.sub(r'\s(?:fill|class)="[^"]*"', "", m.group(1))
    racine = f'<svg{attrs} fill="currentColor" class="ColorScheme-Text">'
    style = f"<style>.ColorScheme-Text{{color:{COULEUR_REPLI}}}</style>"
    if m.group(2):  # racine auto-fermante : on la rouvre pour loger la feuille.
        return svg[: m.start()] + racine + style + "</svg>" + svg[m.end():]
    return svg[: m.start()] + racine + style + svg[m.end():]


def semantique(svg: str, freedesktop: str) -> str:
    """Pose la couleur sémantique d'une icône de dialogue.

    Entrées : svg — sortie de recolorable ; freedesktop — nom de l'icône.
    Sortie : le SVG dont les tracés portent la classe « error » ou « warning », que GTK remplace par la couleur du thème ;
             inchangé pour tout autre nom, car GTK ne connaît pas d'autre couleur utile dans une icône symbolique (L4-18).
    Erreurs : aucune. Dépendances : DIALOGUES.
    """
    couleur = DIALOGUES.get(freedesktop)
    return svg.replace("<path ", f'<path class="{couleur}" ') if couleur in ("error", "warning") else svg


def monochrome(svg: str) -> str:
    """Rend monochrome un glyphe hors Phosphor (un logo en dégradé), sans toucher à sa forme.

    Entrée : svg — texte d'un SVG dont les formes tirent leur couleur d'une feuille de style, de classes ou de
             définitions (dégradés).
    Sortie : le même SVG sans prologue XML, sans <defs>, sans <style> ni attribut class, id, fill ou stroke sur les
             formes : elles héritent du fill="currentColor" que pose ensuite recolorable.
    Erreurs : ValueError si aucune racine <svg> n'est trouvée. Dépendances : re, contenu.
    """
    m = re.search(r"<svg\b([^>]*)>", svg)
    if not m:
        raise ValueError("racine <svg> introuvable")
    corps = re.sub(r"<defs\b.*?</defs>|<style\b.*?</style>|<style\b[^>]*/>", "", contenu(svg), flags=re.S)
    corps = re.sub(r'\s(?:class|id|fill|stroke|style)="[^"]*"', "", corps)
    racine = re.sub(r'\s(?:id|class|fill)="[^"]*"', "", m.group(1))
    return f"<svg{racine}>{corps.strip()}</svg>"


# Composition d'une pastille (voir composer) : échelle de la pastille, position de son coin en haut à gauche,
# épaisseur de trait ajoutée (dans le repère de la pastille), centre et rayon de l'évidement de la base.
# Le cercle de la pastille touche le coin bas droit du cadre de 256 ; l'évidement laisse un liseré d'environ 8.
PASTILLE = {"echelle": 0.45, "decalage": 146.2, "trait": 16, "centre": 203.8, "evidement": 60}


def contenu(svg: str) -> str:
    """Corps d'un SVG Phosphor.

    Entrée : svg — texte d'un SVG à une racine non auto-fermante. Sortie : ce qui est entre <svg …> et </svg>.
    Erreurs : ValueError si la racine est introuvable. Dépendances : re.
    """
    m = re.search(r"<svg\b[^>]*>(.*)</svg>", svg, re.S)
    if not m:
        raise ValueError("racine <svg> introuvable")
    return m.group(1)


def composer(base: str, pastille: str) -> str:
    """Compose une icône à partir de deux glyphes : la base et une pastille en bas à droite.

    Entrées : base, pastille — textes de SVG Phosphor de même graisse (viewBox 256).
    Sortie : un SVG unique : la base évidée d'un disque autour de la pastille (masque), la pastille réduite et
             épaissie d'un trait de même couleur pour rester lisible à 17 px.
    Erreurs : ValueError si une racine <svg> manque. Dépendances : contenu, PASTILLE.
    """
    p = PASTILLE
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" fill="currentColor">'
        '<defs><mask id="evide"><rect width="256" height="256" fill="#fff"/>'
        f'<circle cx="{p["centre"]}" cy="{p["centre"]}" r="{p["evidement"]}" fill="#000"/></mask></defs>'
        f'<g mask="url(#evide)">{contenu(base)}</g>'
        f'<g transform="translate({p["decalage"]} {p["decalage"]}) scale({p["echelle"]})" stroke="currentColor" '
        f'stroke-width="{p["trait"]}" stroke-linejoin="round">{contenu(pastille)}</g></svg>'
    )


def recolorable_kde(svg: str) -> str:
    """Rend recolorable par KDE un SVG déjà passé par recolorable.

    Entrée : svg — sortie de recolorable. Sortie : le même dessin, dont la feuille de style porte l'identifiant que KDE
             remplace, et dont les tracés sont dans un groupe à la classe ColorScheme-Accent, donc à la teinte des dossiers :
             Qt n'applique pas la classe de la racine, et le dessin resterait noir. Le cadre s'élargit à CADRE_LIEUX.
    Erreurs : aucune. Dépendances : recolorable, CADRE_LIEUX.
    """
    entete, corps = svg.split("</style>", 1)
    entete = entete.replace("<style>", '<style type="text/css" id="current-color-scheme">').replace(' fill="currentColor" class="ColorScheme-Text"', "")
    entete = entete.replace("ColorScheme-Text", "ColorScheme-Accent").replace('viewBox="0 0 256 256"', f'viewBox="{CADRE_LIEUX}"')
    return f'{entete}</style><g fill="currentColor" class="ColorScheme-Accent">{corps.rsplit("</svg>", 1)[0]}</g></svg>'


def generer(repo: Path, sortie: Path) -> list[Path]:
    """Écrit le thème d'icônes sous sortie/<nom du thème>, et ceux des applications KDE (L3-12) et GTK (L3-29) à côté.

    Entrées : repo — racine du dépôt (tokens.toml, table et SVG) ; sortie — dossier parent des thèmes.
    Sortie : chemins des fichiers écrits, index.theme en tête, les SVG dans l'ordre alphabétique des noms, puis les fichiers du thème GTK et l'index.theme du thème KDE.
    Les glyphes hors Phosphor (section [externes]) donnent la même image, monochrome, aux deux variantes.
    Erreurs : TypeError si une entrée compose plus de deux glyphes ; FileNotFoundError dont le message nomme le SVG source manquant ; OSError, ValueError (table,
              tokens.toml) en cas de lecture impossible. Dépendances : phosphor.charger, phosphor.externes,
              phosphor.nom_fichier, monochrome, recolorable, semantique, composer.
    """
    icones = tomllib.loads((repo / "tokens.toml").read_text(encoding="utf-8")).get("icons", {})
    manquantes = [k for k in ("xdg_theme", "xdg_inherits", "kde_theme", "kde_inherits", "gtk_theme") if k not in icones]
    if manquantes:
        raise ValueError(f"tokens.toml : section [icons] absente ou incomplète, clé(s) manquante(s) : {', '.join(manquantes)}")
    nom = icones["xdg_theme"]
    source, noms = charger(repo / TABLE)
    graisse = source["graisse"]
    # Lecture complète avant toute écriture : un SVG manquant ne laisse pas un thème à moitié écrit.
    contenus: dict[str, str] = {}
    for freedesktop, phosphor in sorted(noms.items()):
        for g, suffixe in ((graisse, ""), ("fill", "-fill")):
            textes = []
            for glyphe in glyphes(phosphor):
                chemin = repo / DEST / g / nom_fichier(glyphe, g)
                if not chemin.is_file():
                    raise FileNotFoundError(f"SVG Phosphor manquant : {chemin}")
                textes.append(chemin.read_text(encoding="utf-8"))
            contenus[f"{freedesktop}{suffixe}-symbolic.svg"] = semantique(
                recolorable(composer(*textes) if len(textes) == 2 else textes[0]), freedesktop)
    for freedesktop, relatif in sorted(externes(repo / TABLE).items()):
        chemin = repo / TABLE.parent / relatif
        if not chemin.is_file():
            raise FileNotFoundError(f"SVG externe manquant : {chemin}")
        texte = recolorable(monochrome(chemin.read_text(encoding="utf-8")))
        for suffixe in ("", "-fill"):
            contenus[f"{freedesktop}{suffixe}-symbolic.svg"] = texte
    racine = sortie / nom
    shutil.rmtree(racine, ignore_errors=True)
    (racine / "symbolic").mkdir(parents=True)
    ecrits = [racine / "index.theme"]
    ecrits[0].write_text(index_theme(nom, icones["xdg_inherits"]), encoding="utf-8")
    for fichier, texte in contenus.items():
        ecrits.append(racine / "symbolic" / fichier)
        ecrits[-1].write_text(texte, encoding="utf-8")
    # Thème des applications KDE : son propre héritage, et les pictogrammes du premier par un lien relatif.
    kde = sortie / icones["kde_theme"]
    shutil.rmtree(kde, ignore_errors=True)
    kde.mkdir()
    (kde / "symbolic").symlink_to(Path("..") / nom / "symbolic")
    (kde / "breeze").symlink_to(BREEZE)
    (kde / LIEUX).mkdir()
    for dossier, liens in (("grands", GRANDS), ("petits", PETITS)):
        (kde / dossier).mkdir()
        for image, dessin in liens.items():
            (kde / dossier / f"{image}.svg").symlink_to(Path("..") / "breeze" / f"{dessin}.svg")
    for lieu in CORBEILLES:
        ecrits.append(kde / "grands" / f"{lieu}.svg")
        ecrits[-1].write_text((repo / DOSSIER_CORBEILLE).read_text(encoding="utf-8"), encoding="utf-8")
    gtk = sortie / icones["gtk_theme"]
    shutil.rmtree(gtk, ignore_errors=True)
    (gtk / LIEUX).mkdir(parents=True)
    (gtk / "types").symlink_to(TYPES)
    ecrits.append(gtk / "index.theme")
    ecrits[-1].write_text(index_gtk(gtk.name, [nom, *icones["xdg_inherits"]]), encoding="utf-8")
    table = tomllib.loads((repo / TABLE).read_text(encoding="utf-8"))
    for lieu in sorted({**table.get(LIEUX, {}), **table.get(LIEUX_GTK, {})}):
        ecrits.append(gtk / LIEUX / f"{lieu}-symbolic.svg")
        ecrits[-1].write_text(contenus[f"{lieu}-fill-symbolic.svg"], encoding="utf-8")
    for lieu in sorted(table.get(LIEUX, {})):
        ecrits.append(kde / LIEUX / f"{lieu}.svg")
        ecrits[-1].write_text(recolorable_kde(contenus[f"{lieu}-fill-symbolic.svg"]), encoding="utf-8")
    (kde / "index.theme").write_text(index_kde(kde.name, icones["kde_inherits"]), encoding="utf-8")
    return [*ecrits, kde / "index.theme"]


def main() -> int:
    """Point d'entrée de `make icones`.

    Entrée : argument --out (dossier de sortie, « generated » par défaut ; le thème va sous <out>/icons).
    Sortie : 0 si succès, 1 sinon. Erreurs : message sur la sortie d'erreur. Dépendances : generer.
    """
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default=Path("generated"), type=Path)
    args = ap.parse_args()
    try:
        ecrits = generer(Path(__file__).resolve().parent, args.out / "icons")
    except (OSError, ValueError, KeyError) as e:
        print(f"icones : {e}", file=sys.stderr)
        return 1
    print(f"  écrit {args.out / 'icons'} ({len(ecrits)} fichiers)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
