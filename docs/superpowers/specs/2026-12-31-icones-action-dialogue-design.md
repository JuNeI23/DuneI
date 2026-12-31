# Icônes d'action et de dialogue (L4-16, L4-18) — conception

Statut : validée par JuneI le 31 décembre 2026.

## Intention

Donner aux applications GTK les mêmes pictogrammes que la coque pour les vingt actions les plus fréquentes et les cinq
dialogues de la bible (chapitre 9), et clore ainsi L4-12. Aujourd'hui, quatorze actions et quatre dialogues viennent
d'Adwaita ; les grandes icônes de dialogue sont d'anciennes images d'`AdwaitaLegacy`.

## Voies examinées

- **A, retenue par JuneI.** Petites et grandes icônes de dialogue aux couleurs sémantiques, mot de passe neutre.
- **B, écartée.** Petites icônes seulement, monochromes : contraire à la bible, et les grandes images resteraient
  étrangères à DuneI.

## Conception

1. **Actions.** Un groupe `[actions]` dans `icones/correspondances.toml` :
   `edit-cut` = `scissors`, `edit-paste` = `clipboard`, `edit-delete` = `trash`, `edit-find` = `magnifying-glass`,
   `edit-undo` = `arrow-u-up-left`, `edit-redo` = `arrow-u-up-right`, `document-new` = `file-plus`,
   `document-open` = `folder-open`, `document-save` = `floppy-disk`, `go-previous` = `caret-left`,
   `go-up` = `caret-up`, `go-home` = `house`, `open-menu` = `list`, `view-more` = `dots-three-vertical`.
2. **Dialogues, petite taille.** Un groupe `[dialogues]` : `dialog-information` = `info`, `dialog-question` = `question`,
   `dialog-error` = `x-circle`, `dialog-password` = `key` ; `dialog-warning` = `warning-circle` y est déplacé. Le
   générateur pose sur les tracés la classe `error` ou `warning`, que GTK remplace par `error_color` ou `warning_color`,
   déjà tirées des jetons.
3. **Dialogues, grande taille.** L'émetteur `icones_gtk` écrit les cinq noms sans suffixe, en variante pleine, dans le
   thème `DuneI-GTK-A` ou `-B` que le démon refait à chaque changement de moment : erreur et avertissement à leur
   couleur sémantique, information et question à la couleur `info`, mot de passe à la couleur du texte. Il lit les glyphes
   dans le thème `DuneI` installé, car le démon tourne depuis une copie sans `generated/`.
4. **Bible.** Le chapitre 9 consigne le mot de passe neutre et la limite ci-dessous.

## Limite éprouvée

GTK 4.24 ne connaît que trois couleurs dans une icône symbolique : erreur, avertissement, succès. Une couleur écrite en
dur ou la classe `accent` sont ignorées. L'information et la question en petite taille restent donc à la couleur du texte.

## Hors périmètre

Dolphin et les applications KDE gardent les actions et dialogues de Breeze jusqu'à L4-28. La coque ne change pas : elle
colore elle-même ses icônes.

## Vérification

Tests du générateur (noms, classes) et de l'émetteur (couleurs de jour et de nuit, aucune couleur recopiée), puis recette
à l'écran dans de vraies applications : un dialogue zenity et le sélecteur de fichiers de Firefox, de jour et de nuit.
