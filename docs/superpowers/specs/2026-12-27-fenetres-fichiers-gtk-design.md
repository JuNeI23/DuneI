# Fenêtres de fichiers GTK (L3-29) — fiche de conception

Version 0.2 — 2026-12-27, validée par JuneI

## Intention

Les fenêtres « Enregistrer sous » et « Sélectionner un fichier », servies par le portail GTK (D425), détonnent à côté de
Dolphin : police Adwaita Sans, dossiers bleus, pictogrammes blancs mêlés aux dossiers colorés. JuneI veut garder ces petites
fenêtres flottantes et leur donner le style de Dolphin.

## Buts

- La police de l'interface, Source Sans 3, à la taille de Dolphin.
- Tous les dossiers en couleur, à la teinte du fond d'écran, et les types de fichiers de Breeze.
- La colonne des lieux en pictogrammes pleins, à l'accent.
- Une fenêtre déjà ouverte suit un changement de teinte ou de moment.

## Hors champ

- La disposition de la fenêtre, sa langue et son aperçu.
- Le remplacement du portail (D425).
- Le choix manuel de l'accent (L4-11), que ce travail suivra sans modification.

## Voies examinées

| Voie | Ce qu'elle coûte | Sort |
|---|---|---|
| Dossiers de Breeze à la teinte, écrits par le démon de thème | Quelques fichiers de plus à chaque changement de teinte | **Retenue par JuneI le 27 décembre 2026** |
| Pictogrammes de DuneI partout | Dossiers de la couleur du texte, différents de Dolphin | Écartée |

## Ce que l'essai a montré

GTK 3.24.52, `caladan`, 27 décembre 2026, avec des thèmes jetables.

- La police et la couleur de la colonne se règlent sans thème d'icônes ; la liste ignore `-gtk-icon-style`.
- Réécrire les images d'un thème ne rafraîchit pas une fenêtre ouverte ; changer le nom du thème la rafraîchit.
- GTK cherche un dossier ordinaire sous `inode-directory` : sans image à ce nom, Breeze fournit son dossier bleu.

## Conception

1. **Thème fixe `DuneI-GTK`**, écrit par `generate_icones.py` et posé par `make install`. Il contient les lieux en variante
   pleine, sous leurs noms `-symbolic`, et un lien vers les types de fichiers de Breeze. Il hérite de `DuneI`.
2. **Thèmes `DuneI-GTK-A` et `DuneI-GTK-B`**, écrits par le démon de thème sous `~/.local/share/icons`, dans l'emplacement
   qu'il alterne déjà pour GTK 3. Chacun contient les dossiers de Breeze recolorés à l'accent de remplissage, la couleur
   des dossiers de Dolphin, et `inode-directory`. Il hérite de `DuneI-GTK`.
3. **Bascule** : le démon règle `icon-theme` dans GSettings en même temps que `gtk-theme`.
4. **Feuille GTK 3** : la colonne des lieux des fenêtres de fichiers prend l'accent.
5. **Pose** : `make install` règle `font-name` depuis `tokens.toml`, et ne remplace plus un `icon-theme` posé par le démon.
   Les `settings.ini` gardent `DuneI` en secours.

Si Breeze manque, le démon le note au journal et laisse `DuneI` en place : la fenêtre reste utilisable.

## Effets au-delà de ces fenêtres

- La police vaut pour toutes les applications GTK, et pour l'interface de Firefox, qui lit celle du système.
- Les lieux pleins et les dossiers à la teinte valent pour toutes les applications GTK. C'est une seconde exception à D101,
  après celle de D434 ; la coque n'est pas touchée.

## Vérification

- Essais unitaires : contenu des thèmes, alternance, absence de Breeze, pose sans conflit avec le démon.
- Capture d'une vraie fenêtre du portail, de jour et de nuit, puis changement de teinte fenêtre ouverte.
- Recette à l'écran par JuneI, dans Firefox : ouvrir et enregistrer un fichier.
