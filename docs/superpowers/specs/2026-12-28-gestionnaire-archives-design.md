# Gestionnaire d'archives (L3-16)

28 décembre 2026 · forme validée par JuneI.

## Intention
JuneI veut voir le contenu d'une archive avant de l'extraire, et l'extraire facilement. Aucune application n'ouvre aujourd'hui les archives.

## Approches
- **Ark, retenu** : famille coopérative (bible, chapitre 12) ; il ajoute « Extract » et « Compress » au clic droit de Dolphin.
- File Roller : géométrie figée, et son extension vise Nautilus. LXQt Archiver, Xarchiver, Engrampa : hors de la famille dominante, sans gain.

## Forme
- Double-clic sur une archive dans Dolphin : son contenu, en liste sur toute la largeur.
- Double-clic sur un fichier de la liste : son aperçu, sans rien extraire.
- Extraction : clic droit dans Dolphin, « Extract here », ou premier bouton de la barre d'Ark. Une archive à plusieurs éléments reçoit son
  propre dossier.
- Barre : extraire, aperçu, rechercher, informations, menu. Ajouter et supprimer restent dans le menu ; panneau d'informations fermé.
- Formats : ZIP, 7z, RAR et tar compressés.

## Hors périmètre
Sauvegardes, montage d'images ISO.

## Réalisation
1. `paquets.toml` : `ark`, `7zip`, `unrar`.
2. `systeme/etc/xdg/arkrc` : défauts ; ceux de JuneI l'emportent.
3. `systeme/usr/local/share/kxmlgui5/ark/ark_part.rc` : barre.
4. `systeme/etc/xdg/hyprland-mimeapps.list` : types d'archives.
5. `tests/test_archives.py`, essai au banc, documentation (D440), recette à l'écran.
