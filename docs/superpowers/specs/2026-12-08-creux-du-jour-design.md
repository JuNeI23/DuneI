# Creux du jour : les pistes des contrôles en remplissage translucide (L2-97) — fiche

Version 1.2 — 2026-12-08

## Intention

À la recette de la page Son (L2-66), Nicolas a relevé que, le jour, le fond d'une jauge posée sur une carte de réglages
se lit blanc sur blanc : la piste vide disparaît et seule la partie remplie se voit (D367). La page Écran avait déjà le
défaut. La cause tient au système et non à la page : la `Jauge` peint sa barre au fond de la primitive `field`, qui
prend le jour l'échelon 3, le blanc pur, comme la carte (`elevation.card`) ; elle n'a pas d'ombre interne pour la
détacher. Nicolas a demandé d'aligner tout le système d'un coup.

macOS ne donne jamais à la piste d'un contrôle une couleur de surface opaque : pistes de curseur, contrôles segmentés,
interrupteurs éteints et boutons ronds du Centre de contrôle prennent ses couleurs « fill », la couleur du texte à
faible opacité, qui fonce ce qu'il y a dessous le jour, quel que soit le support. DuneI suit déjà ce principe pour le
filet posé sur le verre (`material.glassLine`, D103). L2-97 l'étend aux pistes des contrôles, de jour.

## Objectifs

- Le jour, toute piste se lit sur tout support : carte blanche d'une page de réglages, verre d'un popover devant un fond
  d'écran clair ou sombre, fenêtre.
- Toutes les pistes du jour partagent un seul remplissage : `Interrupteur` éteint, `Bascule` éteinte, rail des
  `Onglets`, barre de la `Jauge`, piste du `Curseur` et de la `Progression`. Le fond neutre de la `VignetteVerre`, prévu
  dans la version 1.0, garde son gris opaque (voir les décisions de Claude).
- Sur une carte blanche, le rendu de départ reste celui d'aujourd'hui pour l'interrupteur, la bascule et les onglets :
  seul ce qui était invisible ou différent change.
- Les états gardent leur logique : le survol et la pression foncent la piste, comme aujourd'hui. La barre de la
  `Jauge` les prend aussi le jour, si bien que toute la jauge réagit sous le pointeur (recette).

## Hors du périmètre

- **Les champs de saisie.** `Champ`, `ChampSecret`, `Recherche` et `Compteur` gardent le jour leur fond clair creusé
  par l'ombre interne, comme Nicolas l'a choisi sur maquettes (D87). macOS fait la même distinction : ses champs de
  saisie gardent un fond blanc et un contour.
- **La nuit.** Rien ne change la nuit dans cette feature. Une planche avant/après la montre à Nicolas, qui tranche ;
  s'il retient le remplissage translucide la nuit aussi, il fait l'objet d'une version suivante de cette fiche.
- **Les surfaces** (fenêtres, cartes, verre) et les applications GTK et Qt : le rôle `control-off` n'est émis que pour
  la coque.
- **La case et la radio**, qui restent blanches et cernées le jour, comme sous macOS.

## Anti-objectifs

- Une piste plus claire que le verre qui la porte : c'est l'échec qu'un gris opaque produirait sur un popover clair
  devant un fond d'écran sombre.
- Une ombre ou un second fond qui transparaît sous une piste devenue translucide (leçon de l'ombre évidée, D103).
- Une couleur inventée ou recalculée à la main dans le QML : le remplissage vient des jetons, et le QML lit les rôles et
  les états qu'il lit déjà.
- Un saut brut : une piste qui passe de l'éteint à l'allumé, ou une vignette qui passe du neutre à la teinte, continue
  de le faire en fondu.

## Approches considérées

1. **Le gris des contrôles éteints devient translucide (retenue).** Le jour, le rôle `control-off` et les états de sa
   sélection `none` deviennent la couleur de `text-primary` à faible opacité ; le survol et la pression montent
   l'opacité au lieu de décaler une luminosité. La `Jauge`, le `Curseur` et la `Progression` lisent ce même rôle le
   jour. Une seule règle, un seul jeu de valeurs, tous les contrôles concernés changent ensemble.
2. **Un jeton à part pour la Jauge et les Onglets.** Moins de surface touchée, mais l'interrupteur et la bascule
   gardent leur gris plein : invisible sur une carte blanche, la différence se verrait sur le verre d'un popover, où
   les deux pistes divergeraient. Écartée.
3. **Un gris opaque calculé pour chaque support** à la génération des jetons. Le dessous du verre est le fond d'écran,
   inconnu à la génération : la voie échoue précisément sur les popovers. Écartée.

## Décisions de Nicolas

- 8 décembre 2026 : le remplissage translucide ne vise que les pistes ; les champs de saisie gardent leur fond clair
  creusé (D87 tient). Option « A » contre « tout ce qui se creuse » et « la Jauge au gris plein des Onglets ».
- 8 décembre 2026 : approche 1, le rôle `control-off` du jour devient translucide, états compris.
- Backlog et D367 : le jour d'abord, la nuit jugée sur une planche avant/après.

## Conception

### Le remplissage

Le jour, le rôle `control-off` vaut `text-primary` (`#222222` dans le jour de la dominante) à l'opacité `repos`, et les
états de sa sélection `none` valent la même couleur aux opacités `survol`, `pression` et `desactive`. Les opacités de
départ reproduisent sur le blanc pur le gris d'aujourd'hui, à un niveau près au survol, la composition de Qt se
faisant sur les valeurs sRGB :

| État | Aujourd'hui (opaque) | Opacité de départ | Rendu sur blanc |
|------|----------------------|-------------------|-----------------|
| repos | `#dbdbdb` | 0,16 | `#dbdbdb` |
| survol | `#d1d1d1` | 0,21 | `#d0d0d0` |
| pression | `#cacaca` | 0,24 | `#cacaca` |
| désactivé | `#dbdbdb` | 0,16 | `#dbdbdb` |

Ces opacités sont des jetons du moment jour, dans `tokens.toml`, sous `[moments.jour.controls]` : `off_fill_opacity`,
`off_fill_hover_opacity` et `off_fill_pressed_opacity` ; le désactivé garde l'opacité du repos. Elles se règlent
sur la planche, et Nicolas les valide à l'écran. Les autres sélections de `control-off` (`active`, `inactive`,
`activeMuted`), qui portent l'accent ou ses variantes, restent opaques et inchangées.

### Le contrôle de contraste

Le plancher `knob-off` (15, D83) mesure le disque blanc sur la piste éteinte. Il se mesure désormais sur la
composition du remplissage de repos sur le blanc pur, le cas le moins favorable : la piste y est la plus claire, donc
la plus proche du disque. Sur le verre ou sur une fenêtre, la piste est plus sombre et le contraste plus grand.

### Les composants

Référence : bible, annexe E (lignes Interrupteur, Onglets, Curseur, Jauge, Bascule à glyphe, Barre de progression) et
chapitre 7 (« Les rôles `knob`, `control-off` et le contour des contrôles blancs »).

- **`Interrupteur`, `Bascule`, `Onglets`** : aucun changement de lecture ; ils lisent déjà `color.controlOff` ou
  `states.controlOff` quand `controls.offTrack` est vrai, c'est-à-dire le jour.
- **`VignetteVerre`** : son fond neutre lit le rôle opaque `material.thumb.neutralGround`, et non la piste translucide
  (voir les décisions de Claude).
- **`Jauge`** : le jour, la barre prend les états `controlOff` de la sélection `none` à l'interaction de la jauge
  (repos, survol, pression, désactivé), en fondu, comme la piste d'un interrupteur éteint ; la nuit, elle garde
  `elevation.field.fill`, fixe. La partie remplie vise la couleur d'état de son `Etat` (`fondCible`), et non le ressort
  de l'`Etat` : un ressort de couleur qui en vise un autre arrive en retard.
- **`Curseur`** et **`Progression`** : la piste lit `color.controlOff` quand `controls.offTrack` est vrai,
  `elevation.e0.fill` sinon. Ils sont des pistes au même titre que la jauge : sans ce changement, la piste du curseur
  resterait le jour un gris opaque (`#e6e6e6`) plus clair que celui de l'interrupteur voisin, et plus clair que le
  verre d'un popover devant un fond sombre.
- Aucun composant ne pose d'ombre sous sa piste : l'ombre `controls.shadow` est sous la poignée et le segment coché,
  au-dessus de la piste. Le constructeur le vérifie pour chacun.

### La bible

- Chapitre 7 : `control-off` n'est plus « le gris plein » mais, le jour, la couleur de `text-primary` à faible opacité,
  piste de l'interrupteur, de la bascule, du rail d'onglets, de la jauge, du curseur et de la barre de progression,
  quel que soit le support ; la nuit, défini mais non employé.
- Chapitre 5 : la règle de `field` précise que la barre d'une jauge n'est plus un `field` le jour ; les champs de
  saisie restent clairs et creusés (D87).
- Annexe E : Curseur, « piste à E0 » la nuit, au remplissage des pistes le jour ; Jauge, idem pour sa barre.

### La planche

Une planche avant/après, capturée sur la coque réelle (Firefox isolé pour une maquette, grim pour la coque), montre
côte à côte, le jour : une carte de la page Son et de la page Écran, le popover du son et le popover Bluetooth sur un
fond d'écran clair puis sombre, et une carte portant un interrupteur, des onglets et un curseur. La nuit : les mêmes
vues, avant (aujourd'hui) et après (remplissage translucide clair, `text-primary` de nuit à faible opacité), pour que
Nicolas tranche.

## Ce qui reste au constructeur

- La forme exacte des jetons d'opacité et leur nom, et la façon dont le modèle et l'émetteur en tirent le rôle et les
  états (un rôle opaque composé sur blanc pour les contrôles, et une couleur ARGB pour la coque, par exemple).
- Le mélange prémultiplié de `ColorSpring` (voir les décisions de Claude), qui sert aux fondus de l'`Etat` comme à
  ceux de la `VignetteVerre` : un passage de l'opaque au translucide reste continu et ne fonce jamais.
- Les essais : émetteur (ARGB du jour, nuit inchangée), contrôles de contraste, golden, et les essais de composants
  qui lisent les couleurs des pistes.

## Décisions de Claude, à vérifier par Nicolas

- **Le Curseur et la Progression suivent.** Ce sont des pistes ; les laisser sur `e0` laisserait deux gris de piste
  différents côte à côte (le curseur est sur la page Notifications).
- **La vignette neutre ne suit pas** (correction de la version 1.0, à la relecture finale). Aucune vignette neutre
  n'est posée sur une carte : la seule en service, le bouton gris du menu de déconnexion, est sur le voile sombre, où
  la piste translucide se perdait (glyphe à Lc 14 sur un fond clair). Elle garde le gris opaque d'aujourd'hui.
- **Les opacités de départ copient le gris d'aujourd'hui sur blanc**, pour que rien ne change sur une carte hors de la
  jauge et du curseur, et que l'écart se juge sur le verre.
- **Le ressort de couleur interpole en couleurs prémultipliées.** `ColorSpring` mélange aujourd'hui rouge, vert, bleu
  et opacité chacun de son côté. Entre une piste translucide et l'accent opaque, ce mélange passe par une couleur plus
  sombre que les deux bouts : à mi-course, l'interrupteur qu'on allume foncerait d'environ 30 niveaux sur le rouge
  avant de rejoindre l'accent, alors qu'il passe aujourd'hui droit du gris à l'orange. Le mélange prémultiplié, celui
  de la composition elle-même, reproduit exactement le passage d'aujourd'hui sur une carte blanche. Il corrige du même
  coup une quarantaine de fondus depuis `transparent` (plaques, liserés), qui foncent aujourd'hui vers le noir à
  mi-course ; leur aspect change donc un peu le jour, et la recette les regarde.

## Recette à l'écran

Le jour : jauges de la page Son et de la page Écran lisibles sur leur carte ; popovers du son, réseau et Bluetooth sur
un fond d'écran clair puis sombre ; interrupteur, bascule et onglets au repos, au survol et à la pression ; passage
d'un interrupteur et d'une vignette de l'éteint à l'allumé, en fondu, sans passage plus sombre ; plaques de survol
d'une liste qui paraissent et s'effacent sans griser. La nuit : planche avant/après, à trancher.

## Recette

Nicolas a validé le jour à l'écran le 8 décembre 2026 (D368). La recette a apporté trois corrections :

- **Pas de plaque autour des jauges des Paramètres.** La plaque K2 de la `ZoneCurseur` d'une jauge isolée (page Écran,
  rangées « Volume » et rangées d'application de la page Son) débordait de la barre. Ces zones sont désormais neutres
  (`marque` faux), comme dans les popovers (D199), et la jauge se marque elle-même au focus du clavier (`marquePropre`).
- **Le survol sans retard.** La partie remplie de la jauge visait le ressort de couleur de son `Etat`, et non sa
  cible : deux ressorts en chaîne retardaient la couleur de quelques centaines de millisecondes. Elle vise désormais
  `Etat.fondCible`.
- **Toute la jauge réagit au survol.** Le jour, la barre fonce au survol et à la pression au pas de la piste d'un
  interrupteur éteint ; seule la partie remplie changeait, d'un écart trop faible pour se voir.

La nuit est inchangée, comme la fiche le prévoyait : Claude a lu la validation de Nicolas comme le maintien du creux
sombre d'aujourd'hui, et Nicolas ne l'a pas contesté. La variante translucide de la planche, sous le plancher
`knob-off` (Lc 93,8 et 95,6 contre 98), n'est pas retenue.

## Historique des versions

| Version | Date | Changement |
|---------|------|------------|
| 1.0 | 2026-12-08 | Première version : périmètre A et approche 1 choisis par Nicolas. |
| 1.1 | 2026-12-08 | Le ressort de couleur interpole en couleurs prémultipliées (décision de Claude, relevée au plan). |
| 1.2 | 2026-12-08 | Recette : jour validé, jauges des Paramètres sans plaque, survol sans retard, barre de la jauge qui fonce au survol, nuit inchangée ; vignette neutre opaque ; survol rendu `#d0d0d0`. |
