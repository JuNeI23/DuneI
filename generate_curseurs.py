#!/usr/bin/env python3
"""Thèmes de curseurs de DuneI : état de travail hyprcursor et compilation (L2-43, D400, D401).

Génération (make curseurs) : lit curseurs/curseurs.toml et les sources versionnées sous curseurs/sources/, puis
écrit sous <out>/curseurs/<thème>/ le manifeste hyprcursor, index.theme et, pour chaque forme de Bibata, un dossier
hyprcursors/<forme>/ avec son meta.hl et ses SVG recolorés selon le moment ; l'attente est composée avec la roue
de macOS (variante B). Tout est texte et reproductible.

Compilation (make install, via deploy.py) : compiler() transforme un état de travail en thème installé, au format
hyprcursor (vectoriel) et XCursor (images aux tailles de la table), lu par GTK et XWayland.

    python3 generate_curseurs.py --out generated
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

TABLE = Path("curseurs/curseurs.toml")
SOURCES = Path("curseurs/sources")
ENTETE = "# GÉNÉRÉ depuis curseurs/curseurs.toml — NE PAS MODIFIER À LA MAIN\n"
CODES = ("#00FF00", "#0000FF", "#FF0000")  # couleurs de gabarit de Bibata, remplacées par render.json
EMPREINTE = ".empreinte"                    # fichier du thème installé : empreinte de l'état de travail compilé


def table(repo: Path) -> dict:
    """Lecture de curseurs/curseurs.toml.

    Entrée : repo — racine du dépôt. Sortie : la table. Erreurs : OSError, tomllib.TOMLDecodeError.
    Dépendances : tomllib.
    """
    return tomllib.loads((repo / TABLE).read_text(encoding="utf-8"))


def formes(repo: Path) -> dict[str, dict]:
    """Formes de la table de construction de Bibata, points chauds complétés par la valeur par défaut.

    Entrée : repo — racine du dépôt.
    Sortie : clé de Bibata → {x11_name, png, x_hotspot, y_hotspot, x11_symlinks}.
    Erreurs : OSError, tomllib.TOMLDecodeError, KeyError si la table n'a pas de fallback_settings.
    Dépendances : tomllib.
    """
    brut = tomllib.loads((repo / SOURCES / "bibata/configs/normal/x.build.toml").read_text(encoding="utf-8"))["cursors"]
    defaut = brut.pop("fallback_settings")
    return {k: {"x_hotspot": defaut["x_hotspot"], "y_hotspot": defaut["y_hotspot"], "x11_symlinks": [], **v}
            for k, v in brut.items()}


def recolorer(svg: str, couleurs: list[dict]) -> str:
    """Remplace les couleurs de gabarit par celles d'une variante de render.json, sans tenir compte de la casse.

    Entrées : svg — texte SVG ; couleurs — [{match, replace}]. Sortie : le SVG recoloré.
    Erreurs : aucune. Dépendances : re.
    """
    for c in couleurs:
        svg = re.sub(re.escape(c["match"]), c["replace"], svg, flags=re.I)
    return svg


def retirer_roue(svg: str) -> str:
    """Retire d'un dessin de Bibata les secteurs de sa roue : chemins pleins d'une couleur littérale hors gabarit.

    Entrée : svg — dessin de Bibata (wait ou left_ptr_watch). Sortie : le dessin sans ses secteurs colorés.
    Erreurs : aucune. Dépendances : re, CODES.
    """
    def garder(m: re.Match) -> str:
        """Filtre d'un chemin SVG : entrée, l'élément trouvé ; sortie, lui-même s'il est sans couleur littérale ou
        d'une couleur de gabarit, sinon le vide. Erreurs : aucune. Dépendances : re, CODES."""
        couleur = re.search(r'fill="(#[0-9A-Fa-f]{6})"', m.group(0))
        return m.group(0) if not couleur or couleur.group(1).upper() in CODES else ""
    return re.sub(r"<path\b[^>]*/>", garder, svg)


def composer(base: str, roue: str, cercle, centre, rayon: float, prefixe: str) -> str:
    """Attente composée : la roue de macOS ramenée au cercle voulu, posée par-dessus le dessin de Bibata.

    Entrées : base — dessin de Bibata sans sa roue ; roue — une image de la roue de macOS (repère 256) ;
              cercle — (cx, cy, r) de destination ; centre, rayon — cercle de la roue source ; prefixe — préfixe
              des identifiants de la roue, pour qu'ils ne heurtent pas ceux de la base.
    Sortie : le SVG composé ; la roue est insérée avant les <defs> de la base, ou à défaut avant </svg>.
    Erreurs : aucune. Dépendances : re.
    """
    corps = re.sub(r"^\s*<svg[^>]*>|</svg>\s*$", "", roue.strip())
    corps = re.sub(r'id="([^"]+)"', rf'id="{prefixe}\1"', corps)
    corps = re.sub(r"url\(#([^)]+)\)", rf"url(#{prefixe}\1)", corps)
    cx, cy, r = cercle
    groupe = (f'<g transform="translate({cx} {cy}) scale({r / rayon:.5f}) translate({-centre[0]} {-centre[1]})">'
              f"{corps}</g>\n")
    i = base.find("<defs>")
    i = i if i >= 0 else base.rindex("</svg>")
    return base[:i] + groupe + base[i:]


def meta(forme: dict, images: list[tuple[str, int]]) -> str:
    """Texte du meta.hl d'une forme.

    Entrées : forme — entrée de formes() ; images — [(fichier SVG, délai en ms, 0 pour une image fixe)].
    Sortie : texte hyprlang (point chaud normalisé, alias, une ligne define_size par image).
    Erreurs : aucune. Dépendances : ENTETE.
    """
    lignes = [ENTETE.rstrip("\n"), "resize_algorithm = bilinear",
              f"hotspot_x = {forme['x_hotspot'] / 256:.6f}", f"hotspot_y = {forme['y_hotspot'] / 256:.6f}"]
    lignes += [f"define_override = {a}" for a in forme["x11_symlinks"]]
    lignes += [f"define_size = 0, {f}" + (f", {d}" if d else "") for f, d in images]
    return "\n".join(lignes) + "\n"


def lire_meta(chemin: Path) -> dict:
    """Relecture d'un meta.hl écrit par meta().

    Entrée : chemin — fichier meta.hl.
    Sortie : {hotspot_x, hotspot_y (flottants), alias (liste), images ([(fichier, délai)])}.
    Erreurs : OSError ; ValueError si une valeur numérique est illisible. Dépendances : aucune.
    """
    out: dict = {"hotspot_x": 0.0, "hotspot_y": 0.0, "alias": [], "images": []}
    for ligne in chemin.read_text(encoding="utf-8").splitlines():
        cle, _, val = (s.strip() for s in ligne.partition("="))
        if cle in ("hotspot_x", "hotspot_y"):
            out[cle] = float(val)
        elif cle == "define_override":
            out["alias"].append(val)
        elif cle == "define_size":
            champs = [s.strip() for s in val.split(",")]
            out["images"].append((champs[1], int(champs[2]) if len(champs) > 2 else 0))
    return out


def generer(repo: Path, out: Path) -> list[str]:
    """Écriture de l'état de travail des deux thèmes.

    Entrées : repo — racine du dépôt ; out — dossier de sortie (generated/).
    Sortie : chemins écrits, relatifs à out, triés. Le dossier out/curseurs/ est vidé puis réécrit.
    Erreurs : OSError, KeyError ou ValueError si la table ou une source manque.
    Dépendances : table, formes, recolorer, retirer_roue, composer, meta.
    """
    t, f = table(repo), formes(repo)
    rendu = json.loads((repo / SOURCES / "bibata/render.json").read_text(encoding="utf-8"))
    svg_bibata, svg_apple = repo / SOURCES / "bibata/svg/modern", repo / SOURCES / "apple/svg"
    att = t["attente"]
    racine = out / "curseurs"
    shutil.rmtree(racine, ignore_errors=True)
    fichiers: dict[Path, str] = {}
    for theme in t["themes"].values():
        d, couleurs = racine / theme["nom"], rendu[theme["rendu"]]["colors"]
        fichiers[d / "manifest.hl"] = (f"{ENTETE}name = {theme['nom']}\ndescription = {theme['description']}\n"
                                       f"version = {t['version']}\ncursors_directory = hyprcursors\n")
        fichiers[d / "index.theme"] = (f"{ENTETE}[Icon Theme]\nName={theme['nom']}\n"
                                       f"Comment={theme['description']}\n")
        for forme in f.values():
            nom, dossier = forme["x11_name"], d / "hyprcursors" / forme["x11_name"]
            source = Path(forme["png"]).stem.replace("-*", "")
            if nom in att["formes"]:
                base = retirer_roue((svg_bibata / source / f"{source}-01.svg").read_text(encoding="utf-8"))
                images = []
                for i in range(1, att["images"] + 1):
                    roue = (svg_apple / att["roue"].format(i)).read_text(encoding="utf-8")
                    svg = composer(base, roue, att["formes"][nom]["cercle"], att["centre_roue"], att["rayon_roue"],
                                   f"r{i:02d}_")
                    fichiers[dossier / f"{nom}-{i:02d}.svg"] = recolorer(svg, couleurs)
                    images.append((f"{nom}-{i:02d}.svg", att["delai"]))
            else:
                fichiers[dossier / f"{nom}.svg"] = recolorer((svg_bibata / f"{source}.svg").read_text(encoding="utf-8"),
                                                             couleurs)
                images = [(f"{nom}.svg", 0)]
            fichiers[dossier / "meta.hl"] = meta(forme, images)
    for chemin, texte in fichiers.items():
        chemin.parent.mkdir(parents=True, exist_ok=True)
        chemin.write_text(texte, encoding="utf-8")
    return sorted(str(p.relative_to(out)) for p in fichiers)


def empreinte(dossier: Path) -> str:
    """Empreinte sha256 d'un état de travail : noms relatifs et contenus, dans l'ordre.

    Entrée : dossier — état de travail d'un thème. Sortie : somme hexadécimale.
    Erreurs : OSError. Dépendances : hashlib.
    """
    h = hashlib.sha256()
    for p in sorted(q for q in dossier.rglob("*") if q.is_file()):
        h.update(str(p.relative_to(dossier)).encode() + b"\0" + p.read_bytes() + b"\0")
    return h.hexdigest()


def compiler(src: Path, dest: Path, tailles: list[int], executer=subprocess.run) -> None:
    """Compilation d'un état de travail en thème installé, hyprcursor et XCursor, remplacé d'un bloc.

    Entrées : src — état de travail (generated/curseurs/<thème>) ; dest — dossier du thème installé
              (~/.local/share/icons/<thème>) ; tailles — tailles XCursor en pixels ; executer — appel de commande.
    Sortie : aucune. dest contient manifest.hl, hyprcursors/*.hlc, cursors/ (XCursor et liens des alias),
             index.theme et l'empreinte de src ; l'ancien dest est remplacé seulement si tout a réussi, par deux
             renommages (un client qui lit le thème dans l'intervalle de quelques microsecondes prend le curseur par
             défaut) ; si le second échoue, l'ancien thème est remis en place.
    Erreurs : subprocess.CalledProcessError si hyprcursor-util, rsvg-convert ou xcursorgen échoue ; OSError.
    Dépendances : hyprcursor-util (hyprcursor), rsvg-convert (librsvg), xcursorgen (xorg-xcursorgen), lire_meta,
                  empreinte.
    """
    lancer = lambda *cmd: executer(list(map(str, cmd)), check=True, capture_output=True)  # noqa: E731
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent, prefix=f".{dest.name}.") as tmp:
        tmp = Path(tmp)
        (tmp / "hc").mkdir()  # hyprcursor-util s'interrompt (SIGABRT) si le dossier de sortie n'existe pas
        lancer("hyprcursor-util", "--create", src, "--output", tmp / "hc")
        neuf = next((tmp / "hc").iterdir())  # theme_<nom>/
        shutil.copy(src / "index.theme", neuf / "index.theme")
        (neuf / "cursors").mkdir()
        travail, metas = tmp / "png", sorted((src / "hyprcursors").glob("*/meta.hl"))
        travail.mkdir()
        rendus = []
        for m in metas:
            forme, infos = m.parent.name, lire_meta(m)
            for f, _ in infos["images"]:
                for t in tailles:
                    rendus.append((m.parent / f, travail / f"{Path(f).stem}-{t}.png", t))
        with ThreadPoolExecutor(max_workers=os.cpu_count() or 4) as pool:
            list(pool.map(lambda r: lancer("rsvg-convert", "-w", r[2], "-h", r[2], "-o", r[1], r[0]), rendus))
        for m in metas:
            forme, infos = m.parent.name, lire_meta(m)
            conf = travail / f"{forme}.conf"
            conf.write_text("".join(
                f"{t} {round(t * infos['hotspot_x'])} {round(t * infos['hotspot_y'])} "
                f"{travail / f'{Path(f).stem}-{t}.png'}" + (f" {delai}" if delai else "") + "\n"
                for t in tailles for f, delai in infos["images"]))
            lancer("xcursorgen", conf, neuf / "cursors" / forme)
            for alias in infos["alias"]:
                if not (neuf / "cursors" / alias).exists():
                    (neuf / "cursors" / alias).symlink_to(forme)
        (neuf / EMPREINTE).write_text(empreinte(src) + "\n")
        vieux = tmp / "ancien"
        if dest.exists() or dest.is_symlink():
            dest.rename(vieux)
        try:
            neuf.rename(dest)
        except OSError:
            if vieux.exists():
                vieux.rename(dest)  # l'ancien thème revient plutôt que de disparaître avec le dossier temporaire
            raise


def a_jour(src: Path, dest: Path) -> bool:
    """Vrai si le thème installé a été compilé depuis cet état de travail.

    Entrées : src — état de travail ; dest — thème installé. Sortie : booléen.
    Erreurs : aucune (fichier absent ou illisible : faux). Dépendances : empreinte, EMPREINTE.
    """
    try:
        return (dest / EMPREINTE).read_text().strip() == empreinte(src)
    except OSError:
        return False


def main() -> int:
    """Point d'entrée de `make curseurs`.

    Entrée : --out, dossier de sortie (generated). Sortie : 0 si succès, 1 sinon.
    Erreurs : message sur la sortie d'erreur. Dépendances : generer.
    """
    p = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    p.add_argument("--out", type=Path, default=Path("generated"))
    a = p.parse_args()
    try:
        ecrits = generer(Path(__file__).resolve().parent, a.out)
    except (OSError, KeyError, ValueError) as e:
        print(f"generate_curseurs : {e}", file=sys.stderr)
        return 1
    print(f"{len(ecrits)} fichiers écrits sous {a.out / 'curseurs'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
