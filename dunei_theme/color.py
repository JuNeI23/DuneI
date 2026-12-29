"""Couleurs OKLCH et leur conversion vers sRGB."""

from __future__ import annotations

import math
from functools import lru_cache
from typing import NamedTuple


class Oklch(NamedTuple):
    """Couleur OKLCH — valeur manipulée par toute la chaîne.

    Champs : l (0–1), c (chroma ≥ 0), h (teinte en degrés).
    Les valeurs sont arrondies à la création (L 3 décimales, C 4) : ce sont
    celles écrites dans les fichiers générés, donc celles qu'on convertit.
    """
    l: float
    c: float
    h: float

    def css(self) -> str:
        """Notation CSS — `oklch(L C H)`.

        Sortie : chaîne CSS. Erreurs : aucune. Dépendances : aucune.
        """
        return f"oklch({self.l:.3f} {self.c:.4f} {self.h:g})"


def oklch(l: float, c: float, h: float, ceiling: float) -> Oklch:
    """Construction d'une couleur — plafonne le chroma au plafond de gamut.

    Entrées : l, c, h — composantes ; ceiling — chroma maximal.
    Sortie : Oklch arrondie. Erreurs : aucune. Dépendances : Oklch.
    """
    return Oklch(round(l, 3), round(min(c, ceiling), 4), h)


def to_linear_srgb(col: Oklch) -> tuple[float, float, float]:
    """OKLCH → sRGB linéaire, sans rabattement (valeurs possiblement hors [0, 1]).

    Entrée : col. Sortie : (r, g, b) linéaires. Erreurs : aucune.
    Dépendances : math. Matrices : Björn Ottosson, « A perceptual color space ».
    """
    h = math.radians(col.h)
    a, b = col.c * math.cos(h), col.c * math.sin(h)
    l3 = (col.l + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m3 = (col.l - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s3 = (col.l - 0.0894841775 * a - 1.2914855480 * b) ** 3
    return (4.0767416621 * l3 - 3.3077115913 * m3 + 0.2309699292 * s3,
            -1.2684380046 * l3 + 2.6097574011 * m3 - 0.3413193965 * s3,
            -0.0041960863 * l3 - 0.7034186147 * m3 + 1.7076147010 * s3)


def in_gamut(col: Oklch, eps: float = 1e-7) -> bool:
    """Appartenance au gamut sRGB.

    Entrées : col ; eps — tolérance numérique sur les bornes [0, 1].
    Sortie : True si les trois canaux linéaires sont dans [−eps, 1 + eps].
    Erreurs : aucune. Dépendances : to_linear_srgb.
    """
    return all(-eps <= v <= 1 + eps for v in to_linear_srgb(col))


def fit_gamut(col: Oklch, steps: int = 30) -> Oklch:
    """Rabattement dans sRGB à teinte préservée — réduit le seul chroma.

    Recherche dichotomique sur C, L et H fixés : la teinte ne dérive pas,
    contrairement à un écrêtage canal par canal (bible ch. 2).
    Entrées : col ; steps — itérations de la dichotomie (précision C / 2^steps).
    Sortie : Oklch dans le gamut, chroma arrondi par défaut à 4 décimales ;
             col inchangée si elle y est déjà.
    Erreurs : aucune. Dépendances : in_gamut.
    """
    if in_gamut(col):
        return col
    lo, hi = 0.0, col.c
    for _ in range(steps):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if in_gamut(col._replace(c=mid)) else (lo, mid)
    return col._replace(c=math.floor(lo * 1e4) / 1e4)


@lru_cache(maxsize=None)  # le contrôle de contraste relit les mêmes couleurs des milliers de fois
def to_srgb255(col: Oklch) -> tuple[int, int, int]:
    """OKLCH → sRGB 8 bits, après rabattement de gamut à teinte préservée.

    Entrée : col. Sortie : (R, G, B) sur 0–255. Erreurs : aucune.
    Dépendances : fit_gamut, to_linear_srgb. L'écrêtage final n'absorbe
    que le bruit numérique (≤ eps de in_gamut).
    """
    out = []
    for c in to_linear_srgb(fit_gamut(col)):
        c = max(0.0, min(1.0, c))
        c = 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055
        out.append(round(c * 255))
    return tuple(out)


def to_hex(col: Oklch) -> str:
    """OKLCH → `#rrggbb`.

    Entrée : col. Sortie : chaîne hexadécimale. Erreurs : aucune.
    Dépendances : to_srgb255.
    """
    return "#%02x%02x%02x" % to_srgb255(col)


def to_rgb_csv(col: Oklch) -> str:
    """OKLCH → `R,G,B` décimal, format des schémas de couleurs KDE.

    Entrée : col. Sortie : chaîne `R,G,B`. Erreurs : aucune.
    Dépendances : to_srgb255.
    """
    return ",".join(str(v) for v in to_srgb255(col))


def apca_lc(text: Oklch, bg: Oklch) -> float:
    """Contraste APCA (version 0.0.98G-4g) — Lc du texte sur le fond.

    Entrées : text — couleur du texte ; bg — couleur du fond.
    Sortie : Lc signé, positif pour texte sombre sur fond clair, négatif en
             mode sombre (≈ 106 noir sur blanc, ≈ −108 blanc sur noir).
    Erreurs : aucune. Dépendances : to_srgb255.
    """
    def lum(col: Oklch) -> float:
        r, g, b = (v / 255 for v in to_srgb255(col))
        y = 0.2126729 * r ** 2.4 + 0.7151522 * g ** 2.4 + 0.0721750 * b ** 2.4
        return y if y > 0.022 else y + (0.022 - y) ** 1.414  # soft clamp des noirs

    yt, yb = lum(text), lum(bg)
    if abs(yb - yt) < 0.0005:
        return 0.0
    if yb > yt:  # polarité normale : texte sombre sur fond clair
        sapc = (yb ** 0.56 - yt ** 0.57) * 1.14
        return 0.0 if sapc < 0.1 else (sapc - 0.027) * 100
    sapc = (yb ** 0.65 - yt ** 0.62) * 1.14
    return 0.0 if sapc > -0.1 else (sapc + 0.027) * 100


def from_srgb255(r: int, g: int, b: int) -> Oklch:
    """sRGB 8 bits → OKLCH, sans arrondi (mesure, pas valeur écrite).

    Entrées : r, g, b — canaux 0–255.
    Sortie : Oklch (h en degrés, dans [0, 360)). Erreurs : aucune.
    Dépendances : math. Matrices : Björn Ottosson, « A perceptual color space ».
    """
    def lin(c):
        c /= 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    R, G, B = lin(r), lin(g), lin(b)
    l = (0.4122214708 * R + 0.5363325363 * G + 0.0514459929 * B) ** (1 / 3)
    m = (0.2119034982 * R + 0.6806995451 * G + 0.1073969566 * B) ** (1 / 3)
    s = (0.0883024619 * R + 0.2817188376 * G + 0.6299787005 * B) ** (1 / 3)
    L = 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s
    a = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s
    bb = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s
    return Oklch(L, math.hypot(a, bb), math.degrees(math.atan2(bb, a)) % 360)


def compose(dessus: Oklch, alpha: float, dessous: Oklch) -> Oklch:
    """Composition — une couleur translucide posée sur une autre, telle que Qt la rend à l'écran.

    L'opacité est ramenée sur 8 bits, comme dans une couleur `#AArrggbb`, puis chaque canal sRGB se mélange et
    s'arrondit : le résultat est le pixel que la coque affiche quand elle pose `dessus` à cette opacité sur `dessous`.
    Entrées : dessus — couleur posée ; alpha — son opacité, 0–1 ; dessous — couleur opaque du support.
    Sortie : Oklch de la couleur composée. Erreurs : aucune.
    Dépendances : to_srgb255, from_srgb255.
    """
    a8 = round(alpha * 255)
    canaux = zip(to_srgb255(dessus), to_srgb255(dessous))
    return from_srgb255(*(round((a8 * h + (255 - a8) * b) / 255) for h, b in canaux))
