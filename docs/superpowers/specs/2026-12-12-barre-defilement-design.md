# Barre de défilement superposée — conception (L2-33)

Version 1.0 — 12 décembre 2026

## Intention

Rien, dans la coque, ne montre aujourd'hui où l'on se trouve quand une surface défile, ni qu'une page a une suite
sous son bord : il n'existe aucune barre de défilement, ni celle de Qt ni une barre maison. Nicolas ne savait pas dire
ce qui lui manquait ; une proposition calquée sur macOS lui a été faite, puis montée en essai jetable dans la page
Son de Paramètres (branche locale `essai/barre-defilement`, jamais poussée). Il l'a validée à l'écran le 12 décembre
2026 : « c'est très bien, on garde ».

Cette feature transforme l'essai en composant du système et le pose sur toutes les surfaces de la coque qui
défilent. La bible fixait déjà l'essentiel (composant « Barre de défilement », couche 1) : superposée, 8 px au repos,
12 px au survol, effacée après 800 ms d'inactivité.

## Objectifs

- Savoir d'un coup d'œil qu'une surface a une suite, et à quelle hauteur on s'y trouve, sans que la barre prenne la
  moindre place dans la mise en page.
- Pouvoir, dans les grandes surfaces, saisir la barre pour aller loin, ou cliquer dans sa piste pour avancer d'une
  page.
- Un seul composant, réglé par jetons, que toute surface future reçoit en quelques lignes.

## Non-objectifs

- Le défilement horizontal : aucune surface de la coque ne défile en largeur aujourd'hui.
- Les applications tierces : elles gardent leur thème GTK ou Qt.
- La molette elle-même, son pas et son élan : ils restent ceux de chaque surface (`[wheel]` de `motion.toml`).
- La répétition du saut de page quand on maintient le clic dans la piste.
- Un arrêt de tabulation : le clavier fait déjà défiler chaque surface vers le curseur.

## Anti-objectifs

- Une barre qui vole un clic : dans une petite surface, la fin d'une rangée doit rester cliquable. C'est la raison
  du mode témoin.
- Une barre qui reste affichée au repos, ou qui saute au lieu de glisser : tout changement visible passe par un
  ressort ou un fondu (bible, chapitre 6).
- Une couleur inventée : la pilule et la piste prennent des rôles existants du thème.
- Une barre qui coûte du processeur au repos : aucune animation ne tourne quand rien ne bouge.

## Contraintes

- Paramètres (`coque/Parametres/ConteneurPage.qml`) et le panneau des notifications
  (`coque/Notifications/Panneau.qml`) font défiler une vue non interactive par leur propre animation de molette
  (`elan`, une `NumberAnimation` sur `contentY`, avec une position visée `cible`). La barre doit passer par ces
  fonctions de l'hôte quand on la tire ou qu'on clique dans sa piste, sans quoi l'animation en cours et la position
  visée se désaccordent du geste.
- Les autres surfaces défilent par le défilement natif de Qt (`Flickable` ou `ListView` interactifs), et le lanceur
  par `positionViewAtIndex` au clavier.
- Une `ListView` peut avoir une origine `originY` non nulle : la position de la pilule se calcule par
  `visibleArea` (ou `contentY - originY`), jamais par `contentY` seul.
- La coque en service lit le dépôt (`~/.config/quickshell/dunei` pointe sur `~/DuneI/coque`) : un jeton neuf
  demande un `make install` dans la foulée, faute de quoi la coque lit des jetons absents.
- Règles du dépôt : chaque fonction commentée (rôle, entrées, sorties, erreurs, dépendances), code minimal,
  `generated/` jamais édité à la main.

## Approches

Deux façons de construire ont été examinées, après lecture de la documentation de Qt 6 (Flickable, ScrollBar) et de
deux coques Quickshell publiques, caelestia et end-4.

- **A. Un composant propre sur `visibleArea`** — c'est l'essai validé. Il lit la position et la proportion visible
  que tout `Flickable` fournit, anime par les ressorts de la coque, et appelle les fonctions de défilement de l'hôte.
  Le glisser et le clic dans la piste sont à écrire (une centaine de lignes en tout).
- **B. La `ScrollBar` de Qt Quick Templates, habillée** — comme la jauge l'est sur `T.Slider`. Le glisser et le clic
  dans la piste sont fournis. Mais la documentation dit que `active` n'est vrai que lorsque la barre est pressée ou
  que le `Flickable` est en mouvement (`moving`) ; or Paramètres et le panneau des notifications défilent par une
  animation de `contentY`, et leur vue ne « bouge » jamais au sens de Qt : la barre resterait invisible à la molette.
  caelestia, qui l'a choisie, réécrit par-dessus l'apparition, la position et la souris ; end-4 ne la montre qu'au
  survol.

**Choix de Nicolas : A** (12 décembre 2026), sur la recommandation qui lui en a été faite : l'essai validé fonctionne
déjà ainsi, et B obligerait à contourner Qt pour retrouver le même comportement.

## Ce que Nicolas a tranché

1. Le comportement de l'essai, à la façon de macOS (validé à l'écran le 12 décembre 2026) :
   - invisible au repos ;
   - paraît dès que la vue défile (molette, pavé tactile, clavier, programme) ; pilule de 8 px au bord droit ;
   - s'efface en fondu 800 ms après le dernier mouvement ;
   - se montre un instant quand une surface qui dépasse s'ouvre, ou quand Paramètres change de page ;
   - le pointeur qui approche du bord l'élargit à 12 px, fait paraître une piste derrière elle et éclaircit la
     pilule ; on peut la tirer ; un clic dans la piste, au-dessus ou au-dessous de la pilule, recule ou avance d'une
     page, par l'animation de l'hôte.
2. Deux modes (option B du 12 décembre 2026) :
   - **barre complète** dans Paramètres et le panneau des notifications ;
   - **témoin** dans les popovers, les menus et le lanceur : la pilule paraît au défilement et s'efface, mais ne
     s'élargit pas, ne se saisit pas et ne prend aucun événement du pointeur.
3. L'approche A, ci-dessus.

## Conception

### Le composant

`coque/Composants/BarreDefilement.qml`, inscrit au `qmldir` du module `Composants`. L'essai de la branche
`essai/barre-defilement` (commit local) sert de point de départ ; il est réécrit, pas recopié tel quel.

Entrées :

- `vue` : le `Flickable` (ou la `ListView`) suivi ;
- `saisie` : vrai pour la barre complète, faux pour le témoin (valeur par défaut : faux, le mode le plus sûr) ;
- `zone` : largeur de la zone du pointeur en barre complète (par défaut, le jeton de largeur de saisie) ;
- `poser(y)` et `aller(y)` : fonctions de l'hôte, qui placent le défilement d'un coup ou par son animation ; elles
  reçoivent une position déjà bornée. Par défaut, elles posent `contentY` directement.

Sortie : `signaler()`, qui montre la barre comme après un défilement et relance son extinction.

Le composant est posé par l'hôte comme frère de la vue, ancré à son bord droit, en haut et en bas.

### Comportement

- **Utile** : la barre n'existe que si le contenu dépasse la vue (course supérieure à un demi-pixel). Sans course,
  elle est cachée et ne prend aucun événement.
- **Active** : tout changement de `contentY` et tout appel à `signaler()` la rendent active et relancent une
  minuterie de `motion.delays.defilement` (800 ms) ; à son terme, elle n'est plus active.
- **Apparition** : un ressort de fondu de la transition `reveal` mène l'opacité à 1 tant que la barre est utile et
  active, ou visée par le pointeur ; à 0 sinon. En mouvement réduit, le ressort suit le fondu court `reduced`.
- **Position** : la pilule parcourt la hauteur de la piste moins son propre retrait, proportionnellement à
  `visibleArea` ; sa longueur est la proportion visible de la hauteur de piste, jamais moins que la longueur
  minimale.
- **Barre complète seulement** :
  - une zone du pointeur de la largeur de saisie, au bord droit, sans gestionnaire de molette, pour que la molette
    passe à la vue dessous ; sa largeur est une entrée (`zone`, par défaut le jeton de 20 px), que l'hôte ramène à sa
    marge libre pour que la zone ne recouvre jamais un contrôle : dans Paramètres, la marge de page vaut 20 px
    (`reglages.pageMargin`) et la zone la couvre exactement ; dans le panneau des notifications, la marge intérieure
    ne vaut que 12 px (`notifications.interieur`), et la zone s'y réduit. Élargie, la pilule peut déborder de
    quelques pixels sur le contenu, comme sous macOS, sans lui prendre de clic ;
  - au survol ou pendant la pression : épaisseur de 8 à 12 px par un ressort `state` (de nature déplacement, posé
    d'un coup en mouvement réduit) ; piste en fondu `state` ; couleur de la pilule par un `ColorSpring` ;
  - presser la pilule la saisit, à l'endroit où on l'a prise ; la tirer appelle `poser()` ;
  - presser la piste hors de la pilule appelle `aller()` vers la position courante moins ou plus une hauteur de vue.
- **Témoin** : aucune zone du pointeur, épaisseur fixe de 8 px, pas de piste.

### Signaler à l'ouverture

Chaque hôte appelle `signaler()` quand il s'ouvre, et Paramètres à chaque changement de page (dans `basculer()`, comme
l'essai). Le composant se signale aussi lui-même quand il devient utile (le contenu se met à dépasser), ce qui couvre
une liste qui se remplit après l'ouverture.

### Cotes et délai (jetons)

Valeurs validées par l'essai, à inscrire dans `tokens.toml` et `motion.toml`, puis générées :

| Grandeur | Valeur | Source |
| --- | --- | --- |
| Épaisseur au repos | 8 px | bible |
| Épaisseur au survol | 12 px | bible |
| Retrait du bord et entre piste et pilule | 2 px | essai |
| Longueur minimale de la pilule | 24 px | essai |
| Largeur de la zone de saisie | 20 px | essai (12 + 2 × 2 + 4) |
| Délai d'extinction | 800 ms | bible, `[delays] defilement` |

Les mêmes cotes valent pour les deux densités.

### Couleurs

Rôles existants, sans aucune couleur nouvelle :

- pilule : `color.textTertiary` au repos, `color.textSecondary` sous le pointeur ou pendant la saisie ;
- piste (barre complète, au survol) : celle de la barre d'une jauge, c'est-à-dire la piste éteinte
  (`stateColors("controlOff", "none", "rest").fill`) le jour quand `controls.offTrack` est vrai, et le fond enfoncé
  `elevation.field.fill` la nuit.

L'essai n'a été vu qu'à la nuit : le jour se montre à Nicolas à la recette.

### Surfaces

| Surface | Fichier | Mode | Fonctions de l'hôte |
| --- | --- | --- | --- |
| Pages de Paramètres | `Parametres/ConteneurPage.qml` | complète | `poser`, `aller` du conteneur |
| Panneau des notifications | `Notifications/Panneau.qml` | complète | son animation de molette (`elan`, `cible`) |
| Lanceur | `Lanceur/Liste.qml` | témoin | — |
| Popover réseau | `Reseau/PopoverReseau.qml` (`liste`) | témoin | — |
| Popover Bluetooth, deux listes | `Bluetooth/PopoverBluetooth.qml` (`flickMes`, `flickProches`) | témoin | — |

Le menu déroulant (`Composants/Deroulant.qml`) ne défile jamais : sa hauteur est celle de toutes ses rangées. Le
menu d'une icône de la zone d'état (`ZoneEtat/MenuZone.qml`) et la barre latérale de Paramètres
(`Parametres/BarreLaterale.qml`) ont des listes non interactives bornées en hauteur : s'il se vérifie qu'elles peuvent
dépasser, elles reçoivent le témoin ; sinon, rien.

## Documentation et suite

- Bible : ligne « Barre de défilement » de la couche 1 (les deux modes, les couleurs, les cotes par leurs jetons) ;
  annexe C, le délai de la barre validé à l'usage.
- Journal : le comportement validé par l'essai, l'approche A, les deux modes ; numéros à relever sur `origin/main`
  au moment d'écrire (D370 et suivants à la date de cette fiche).
- Backlog : L2-33 passe à « Fait ».
- Notes de direction : un paragraphe, et la prochaine étape.

## Décisions prises par Claude, à vérifier par Nicolas

- Le mode témoin est la valeur par défaut du composant : une surface future qui oublie de choisir ne vole aucun clic.
- La zone de saisie se réduit à la marge libre de l'hôte (12 px dans le panneau des notifications), point soulevé
  par la relecture de la fiche.
- Le saut de page dans la piste avance d'une hauteur de vue entière, sans recouvrement, et ne se répète pas.
- Les cotes de l'essai (retrait de 2 px, longueur minimale de 24 px, zone de 20 px) deviennent les jetons tels
  quels, puisque Nicolas a validé l'essai qui les portait.
- Le délai de 800 ms est tenu pour validé à l'usage par l'essai : l'annexe C de la bible le note.

## Laissé au constructeur

- Les noms des jetons et la section qui les porte, selon les conventions de `tokens.toml` et de
  `generate_tokens.py`.
- La structure interne du composant, tant que l'API ci-dessus et le comportement sont tenus.
- La manière de brancher `poser` et `aller` sur l'animation du panneau des notifications, qui n'a pas les mêmes
  fonctions que Paramètres.
- La vérification de `MenuZone` et `BarreLaterale` (peuvent-elles dépasser ?).
- Les tests : comme les autres composants, par le banc `coque/Composants/essai` et
  `tests/test_coque_composants.py` (géométrie de la pilule en haut, au milieu et en bas ; cachée quand le contenu
  tient ; paraît au défilement et s'efface après le délai ; le témoin ne prend aucun événement ; tirer la pilule et
  cliquer dans la piste), plus un essai d'intégration dans `tests/test_parametres.py`. Les classes de test portent le
  décorateur `skipUnless` Wayland et `qs` des essais existants.
- La planche des composants (`coque/outils/planche`) reçoit la barre si elle montre chaque composant de la bible.

## Historique des versions

| Version | Date | Changement |
| --- | --- | --- |
| 1.0 | 2026-12-12 | Première version, après l'essai validé et les choix A et B de Nicolas |
