"""Réglage des couleurs d'un fond d'écran : accent, intensité et teinte des gris (L4-11)."""

from __future__ import annotations

from typing import NamedTuple

INTENSITE = "vive"   # intensité d'un réglage qui n'en nomme pas


class Reglage(NamedTuple):
    """Les trois variables d'un thème, dans l'ordre des arguments de model.resolve.

    Champs : teinte — teinte de l'accent, en degrés ; intensite — nom d'une entrée de [intensites] ; gris — teinte des
    gris, None quand ils suivent l'accent.
    """
    teinte: int
    intensite: str = INTENSITE
    gris: int | None = None

    def dict(self) -> dict:
        """Forme écrite dans theme.json et teintes.json, sans les valeurs par défaut.

        Sortie : {teinte, intensite si elle n'est pas « vive », gris s'ils ne suivent pas l'accent}.
        Erreurs : aucune. Dépendances : aucune.
        """
        return {"teinte": self.teinte} | ({} if self.intensite == INTENSITE else {"intensite": self.intensite}) \
            | ({} if self.gris is None else {"gris": self.gris})


def depuis(brut: dict, data: dict) -> Reglage:
    """Réglage lu dans un objet JSON (theme.json ou une entrée de teintes.json).

    Entrées : brut — objet lu, dont les autres clés sont ignorées ; data — TOML brut.
    Sortie : Reglage ; une clé absente prend son défaut (theme.hue, « vive », gris qui suivent l'accent).
    Erreurs : ValueError si une valeur présente n'est ni une teinte du pas extraction.hue_step, ni une intensité connue.
    Dépendances : aucune.
    """
    r = Reglage(brut.get("teinte", data["theme"]["hue"]), brut.get("intensite", INTENSITE), brut.get("gris"))
    for nom, t in (("teinte", r.teinte), ("gris", r.gris)):
        if not (nom == "gris" and t is None) and (type(t) is not int or not 0 <= t < 360 or t % data["extraction"]["hue_step"]):
            raise ValueError(f"{nom} inconnue : {t}" if nom == "teinte" else f"gris inconnus : {t}")
    if not isinstance(r.intensite, str) or r.intensite not in data["intensites"]:
        raise ValueError(f"intensité inconnue : {r.intensite}")
    return r
