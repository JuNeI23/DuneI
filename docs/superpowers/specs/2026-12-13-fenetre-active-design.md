# Ombre de la fenêtre active — conception (L2-35)

Version 1.0 — 13 décembre 2026

## Intention

Sous tuilage, rien ne montre aujourd'hui quelle tuile reçoit le clavier. La bordure a été retirée au lot 1 (D29),
une lueur intérieure a été essayée puis rejetée par Nicolas, et le modificateur `inactive` (L2-03, D82) ne joue que
sur le chrome des applications de DuneI : Firefox, kitty et les autres applications ne disent rien. Nicolas a choisi
le 13 décembre 2026 de montrer la fenêtre active par une ombre portée dans la gouttière, à la manière de la fenêtre
de premier plan sur macOS : une ombre marquée pour la fenêtre active, une ombre légère pour toutes les autres, tuiles
comprises (variante B).

## Objectifs

- Savoir d'un coup d'œil, sous tuilage, quelle tuile reçoit les frappes, quelle que soit l'application.
- Garder aux fenêtres flottantes leur relief (D30), actives ou non.
- Animer le passage de l'ombre d'une fenêtre à l'autre, comme tout changement d'état visible.

## Non-objectifs

- **Le flou des tuiles translucides.** Aucune tuile n'est translucide aujourd'hui (kitty est opaque) ; le flou global
  de Hyprland (`decoration.blur`, `ignore_opacity` faux) s'appliquerait déjà d'office à une tuile qui le deviendrait,
  et le flou des surfaces de la coque est fait par les règles de calque générées. Ce volet de L2-35 est clos sans
  code ; rendre des applications translucides serait une feature à part.
- Le chrome des fenêtres inactives : il reste l'affaire du modificateur `inactive` (D82), inchangé.

## Anti-objectifs

- Une bordure, un contour ou une lueur sur la fenêtre active : rejetés par Nicolas (D29).
- Un repère qui saute sans transition au changement de fenêtre.
- Un greffon de Hyprland ou du code maison : la solution doit rester une configuration générée depuis les jetons.

## Contraintes

- Hyprland 0.57 ne connaît qu'une géométrie d'ombre pour toutes les fenêtres (`range`, `offset`, `render_power`) ;
  seules deux couleurs se distinguent : `decoration.shadow.color` pour la fenêtre active, `color_inactive` pour les
  autres. Changer la portée de l'ombre des tuiles changerait celle des flottantes.
- Une règle de fenêtre peut retirer une ombre, pas en ajouter (D30) ; la règle générée `couche-1-sans-ombre` la
  retire aujourd'hui à toutes les tuiles.
- Le passage entre les deux couleurs suit la feuille d'animation `fadeShadow`, déjà déclarée au ressort `state`
  dans le mouvement généré.
- Une ombre noire ne se voit pas sur un fond noir (constat de D30).

## Approches

- **A. Une seule ombre à l'écran, celle de la fenêtre active**, tuile ou flottante : `color_inactive` transparent.
  Animé, sans règle. Écartée : une flottante inactive, posée sur une tuile, perd son ombre et paraît à plat.
- **B. Ombre marquée pour l'active, légère pour toutes les autres**, tuiles comprises : `color_inactive` à faible
  opacité, la règle `couche-1-sans-ombre` disparaît. Animé, sans règle ; les flottantes gardent leur relief.
  **Retenue par Nicolas le 13 décembre 2026.**
- **C. Retirer l'ombre aux seules tuiles inactives** par une règle qui vise `float = false, focus = false`.
  Écartée : une règle bascule sans transition, l'ombre de l'ancienne fenêtre active disparaîtrait d'un coup.

## Ce que l'essai a établi

**Banc imbriqué** (Hyprland 0.57.2, sortie sans tête à l'échelle 1,25, deux tuiles blanches puis sombres).

- La fenêtre active est dessinée après ses voisines : son ombre remplit la gouttière de 8 px logiques et déborde
  d'environ 8 px sur la tuile voisine.
- Au changement de fenêtre, la couleur de l'ombre passe de l'une à l'autre en 130 ms environ (images
  intermédiaires relevées). Seul saut : le débord de l'ancienne fenêtre active sur la nouvelle disparaît d'un coup,
  parce que la nouvelle passe devant ; sur un contenu blanc, l'écart est de 13 niveaux sur 255, sur 8 px.
- La nuit, sur des applications sombres, le débord sur la voisine ne se voit plus : le repère tient à la gouttière,
  plus foncée autour de la tuile active. Sur le fond uni bleu de Nicolas (`#4090e0`), elle passe de (59, 133, 206)
  autour d'une tuile inactive à (45, 101, 157) autour de la tuile active ; sur un fond d'écran sombre, le repère
  s'efface presque.

**Essai sur la session** (13 décembre 2026, deux kitty sur le bureau 4, réglages appliqués à chaud). Nicolas a
validé à l'écran : « c'est bien ».

- Fenêtre active : l'ombre actuelle des flottantes, inchangée : portée 16, décalage vertical 4, puissance 2, noir à
  36 % (`shade_opacity`).
- Fenêtres inactives, tuiles et flottantes : la même ombre, noire à 8 %.

## Conception

- **Jetons.** `[window.floating_shadow]` devient `[window.shadow]` : l'ombre n'est plus propre à la couche 2. La
  section gagne `inactive_opacity = 0.08`, opacité du noir `shadow_color` pour les fenêtres inactives ; l'opacité de
  la fenêtre active reste `surface_material.shade_opacity`. `elevation.e1.shadow` passe à `true`, avec un
  commentaire qui dit que l'ombre de la couche 1 est celle de la fenêtre active, légère ailleurs.
- **Émetteur Hyprland.** `generated/hyprland-tokens.lua` écrit `color_inactive` sous `decoration.shadow`. Le
  contrôle de l'ombre (entiers, bornes de Hyprland, multiples de 4) suit le renommage et gagne la borne de
  `inactive_opacity`, comprise entre 0 et `shade_opacity` : une ombre inactive plus forte que l'active inverserait le
  repère. Avec `e1.shadow` vrai, l'émetteur n'écrit déjà plus la règle `couche-1-sans-ombre` ; `plein-ecran-nu`
  demeure et garde le plein écran sans ombre ni coin.
- **Émetteur de la coque.** `shadowBlur` et `shadowOffsetY` lisent la section renommée ; la coque ne change pas à
  l'œil.
- **Mouvement.** Rien à changer : `fadeShadow` est déjà au ressort `state`, et à `dunei-reduced` en mouvement réduit.

## Documentation et suite

- **Bible.** Ch. 7 (modificateur `inactive`) : il n'est plus le seul repère de la fenêtre active. Ch. 8 : la couche 1
  porte l'ombre de la fenêtre active, légère sur les autres ; la couche 2 garde son ombre, plus légère quand elle est
  inactive. Annexe des points ouverts : « Ombre courte dans la gouttière de la fenêtre active » et « Flou des
  overlays et de la couche 1 » sont fermés ; annexe E, jetons renommés.
- **Journal.** D374 : la variante B, ses valeurs, la clôture du flou des tuiles translucides, le saut du débord et
  la limite sur fond sombre.
- **Backlog, carnet, notes de direction.** L2-35 fait ; procédure de vérification au carnet (`getoption` de
  `color_inactive`, plus de règle `couche-1-sans-ombre`, plein écran sans ombre).

## Décisions prises par Claude, à vérifier par Nicolas

- Le renommage de `[window.floating_shadow]` en `[window.shadow]`, puisque l'ombre vaut désormais pour toutes les
  fenêtres.
- La borne de `inactive_opacity` à `shade_opacity`, pour que le repère ne puisse pas s'inverser.
- La clôture sans code du flou des tuiles translucides.

## Laissé au constructeur

- La mise à jour des tests de l'émetteur Hyprland, des modules et de l'entrée, et des fichiers de référence
  (`tests/golden/`).
- La recette : après `make install`, vérifier sur la session l'ombre sur deux tuiles, une flottante inactive et un
  plein écran.

## Historique des versions

| Version | Date | Changement |
|---|---|---|
| 1.0 | 2026-12-13 | Première version, après le banc imbriqué et l'essai validé à l'écran |
