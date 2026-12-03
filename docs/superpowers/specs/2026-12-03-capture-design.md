# Capture d'écran DuneI (L2-30) — conception

Version 0.5 — 2026-12-03

## Intention

Depuis D79, les trois gestes de capture (`Print` pour une zone, `SHIFT + Print` pour une fenêtre, `CTRL + Print`
pour l'écran) passent par hyprshot, posé à titre provisoire pour réunir vite les références visuelles de la coque.
L'outil fonctionne, mais rien de ce qu'il montre n'appartient à DuneI : la sélection est celle de `slurp`, un
rectangle à angles droits sans animation, et le paquet reste dans `[provisoire]`.

Nicolas veut une expérience **inchangée dans ses gestes et son résultat, simplement habillée aux couleurs de
DuneI**. Les trois touches gardent leur sens, l'image va au même dossier et dans le presse-papiers, et l'annonce
reste une notification. Seul ce qu'on voit pendant le geste devient celui de la coque : verre, jetons, ressorts.

## Objectifs

- `Print` : l'écran se fige, on trace une zone, l'image de cette zone est enregistrée.
- `SHIFT + Print` : l'écran se fige, la fenêtre sous le curseur s'éclaire, un clic enregistre son image.
- `CTRL + Print` : l'écran actif est enregistré aussitôt, sans calque.
- Dans les trois cas : fichier PNG dans `~/Documents/Images/Captures`, image copiée dans le presse-papiers (elle
  rejoint donc l'historique de L2-31), notification dans la cloche de la coque avec la vignette de l'image et deux
  actions, « Ouvrir » et « Dossier ».
- L'image enregistrée est exactement ce que Nicolas voyait au moment du gel, au pixel près, à l'échelle 1,25 de
  `caladan` comme à toute autre échelle.
- Chaque changement visible s'anime ; aucun saut brut (mémoire « Animer chaque état »).
- hyprshot quitte `[provisoire]` et les paquets.

## Non-objectifs

- Annotation ou retouche de l'image (satty, swappy) ; aperçu avant enregistrement ; choix de destination.
- Enregistrement vidéo de l'écran.
- OCR, recherche d'image, sélection circulaire, ciblage des calques de la coque (ce qu'end-4 propose).
- Retardateur.

## Anti-objectifs

- Une image floue ou décalée d'un pixel par rapport à l'écran : la capture serait pire qu'hyprshot.
- Le voile, le liseré ou le libellé des dimensions présents dans l'image enregistrée.
- Un geste plus lent qu'hyprshot : le calque doit apparaître sans attente perceptible après la touche.
- Une capture qui part sans que Nicolas l'ait voulue (clic parasite à l'ouverture, Échap ignoré).

## Approches considérées

- **A. Garder hyprshot et passer nos couleurs à `slurp`.** Une heure de travail, mais le rendu reste celui de
  `slurp` : angles droits, aucune animation, pas de verre, choix de fenêtre non réglable. Écartée : elle n'habille
  pas vraiment le geste.
- **B. Sélection native dans la coque (retenue par Nicolas).** Un calque Quickshell fige l'écran par
  `ScreencopyView`, dessine voile et sélection avec nos jetons et nos ressorts, et enregistre l'image figée
  elle-même. C'est la méthode du shell caelestia (`modules/areapicker/`), en QML pur ; end-4 fait de même pour
  l'affichage mais rogne une capture `grim` avec ImageMagick, ce qui ajoute deux dépendances et un fichier
  plein écran par ouverture.
- **C. Script maison sur `grim` et `slurp` colorés.** Seul gain : se passer d'hyprshot ; le rendu de `slurp` reste.
  Écartée.

## Conception

### Chaîne d'appel

- `roles.lua` : les trois variantes du rôle `capture` appellent un script unique, `dunei-capture <zone|fenetre|ecran>`.
- `dunei-capture` appelle la coque par IPC (`qs -c dunei ipc call capture <variante>`). Si la coque ne répond
  pas, il se replie sur `grim` seul : l'écran actif entier, enregistré au même dossier, copié par `wl-copy`,
  annoncé par `notify-send`. Une capture ne doit jamais être perdue parce que la coque est tombée ; le repli
  sur l'écran entier, sans sélection, est mon choix (`slurp` reste installé pour mes vérifications, mais le
  repli ne s'en sert pas, pour ne pas montrer une sélection hors charte).
- Paquets : `hyprshot` retiré de `[provisoire]` et de la liste ; `grim` et `slurp` restent en base (outils de
  vérification du design, et repli pour `grim`) ; `xdg-utils` rejoint le groupe `session` (D305).

### Module `coque/Capture/`

- Un singleton d'état (`EtatCapture`) porte l'IPC `capture` (`zone`, `fenetre`, `annuler`, `etat` ; l'écran entier est traité par le script seul), la
  variante en cours, l'écriture du fichier, la copie et la notification. Il naît au premier appel, comme
  `EtatPressePapiers`, et `shell.qml` l'annule au rechargement avec les autres surfaces.
- Une fenêtre de calque par écran (`Variants` sur `Quickshell.screens`), couche `Overlay`, `ExclusionMode.Ignore`,
  ancrée aux quatre bords, clavier `Exclusive` tant qu'elle est ouverte, `None` pendant le fondu de sortie,
  masque d'entrée vide pendant ce fondu.
- Chaque fenêtre porte un `ScreencopyView` de son écran, `live: false`, `paintCursor: false`. Le calque ne se
  montre qu'une fois `hasContent` vrai : on ne voit jamais de cadre vide.
- **Voile** : l'extérieur de la sélection est assombri au jeton `Theme.render.scrim`, du noir à l'opacité
  `scrim_opacity` (0,55), sans flou (il faut voir ce qu'on capture). Ce jeton, déjà composé par l'émetteur, rend
  mieux le mot « assombri » qu'une surface à cette opacité, claire le jour (D303). L'intérieur reste l'image figée, nette. La découpe suit la sélection et ses angles arrondis.
- **Liseré** : la sélection est bordée d'un liseré à l'accent, dans l'épaisseur des liserés de la bible. En mode
  zone, angles au rayon des contrôles ; en mode fenêtre, au rayon des fenêtres Hyprland, pour épouser la
  fenêtre.
- **Dimensions** : en mode zone, la taille en pixels réels (« 1280 × 720 ») s'affiche près du coin de la
  sélection, en texte de la coque sur le voile, sans plaque (mémoire « Popover sans plaque »).
- **Curseur** : réticule en mode zone, flèche en mode fenêtre.
- Le classement de cette surface dans la table des overlays de la bible est à ajouter : overlay d'attention
  (il prend le clavier et le pointeur), mais à voile sans flou, par exception motivée.

### Comportement

- **Zone.** À l'ouverture, le voile couvre tout l'écran. Appuyer puis glisser trace la sélection, qui suit le
  pointeur sans ressort pendant le glisser ; relâcher enregistre. Une sélection de moins de quelques pixels
  (simple clic) n'enregistre rien et laisse le calque ouvert. La sélection ne franchit pas le bord de l'écran où
  elle a commencé.
- **Fenêtre.** Les fenêtres de chaque écran sont lues à l'ouverture par `hyprctl -j clients` et
  `hyprctl -j monitors`, puis la liste est figée comme l'image. `Hyprland.refreshToplevels()` ne signale pas sa
  fin : `lastIpcObject` aurait rendu le relevé précédent. Les fenêtres cachées (`hidden`) et non affichées
  (`mapped: false`) sont écartées (D304). Les fenêtres du bureau spécial montré sur l'écran (l'accueil de
  `SUPER + S`, d'identifiant négatif) comptent aussi, et passent avant celles du bureau visible qu'elles
  recouvrent. La position du pointeur est relevée en même temps (`hyprctl -j cursorpos`) : un pointeur immobile
  reçoit sa découpe sans attendre un mouvement.
  Ordre de test : bureau spécial montré, puis bureau visible ; dans chacun, plein écran, flottantes, puis les
  autres. La fenêtre sous le pointeur est découpée dans le
  voile ; la découpe glisse au ressort d'une fenêtre à l'autre. Un clic enregistre la fenêtre survolée,
  Entrée aussi. Comme avec hyprshot, on enregistre la **région** de la fenêtre dans l'écran figé, pas son
  contenu propre : ce qui la recouvre, le fond vu à travers son verre et les coins hors de son arrondi entrent
  dans l'image. Si aucune fenêtre n'est sous le pointeur, rien n'est découpé et le clic ne fait rien.
- **Écran.** Pas de calque : `grim -o <écran actif>` écrit le fichier, qui est exact par construction. Mon
  choix : un calque figé n'apporte rien quand il n'y a rien à choisir.
- **Annuler.** Échap ou clic droit ferme le calque sans rien enregistrer. Un second appui sur la même touche de
  capture pendant que le calque est ouvert l'annule aussi.
- **Animations.** Le calque, voile et image figée ensemble, paraît et s'efface au ressort `overlay` (entrée d'une
  surface de couche 3), à l'ouverture comme à la validation ; la découpe de fenêtre glisse au ressort `reflow`,
  et paraît ou s'efface, comme une sélection de zone qui disparaît, au ressort `state`, qui porte aussi le rayon
  d'un mode à l'autre et le libellé des dimensions. Aucun ressort sur la sélection pendant le glisser. Une fenêtre
  en plein écran réel est découpée sans arrondi, comme Hyprland la montre (règle `plein-ecran-nu`).

### Enregistrement de l'image

- L'image vient du `ScreencopyView` figé lui-même, jamais du calque entier : voile, liseré et libellé ne
  peuvent pas y entrer. Les calques de la coque visibles au gel (barre, presqu'île, notification) y entrent,
  comme avec hyprshot ; seul le calque de capture en est absent : posé en permanence, il est entièrement
  transparent au gel, et sa forme ne paraît qu'une fois l'image reçue.
- **Méthode retenue (D300).** Le calque photographie le `ScreencopyView` figé tout entier, à la **taille logique
  de l'écran**, par `grabToImage`. Cette taille est exacte, car Hyprland ramène l'échelle à une valeur qui donne
  une taille logique entière (à vérifier en recette). L'image va dans un fichier temporaire, `<chemin>.plein.png`, que
  `dunei-capture rogner <source> <fichier> <px> <py> <pw> <ph>` rogne en pixels réels avec Pillow, puis retire
  avant de copier et d'annoncer. `python-pillow` est déjà dans la base : aucune dépendance nouvelle. L'image est
  rendue opaque (RGB), comme celle de `grim`.
- **Aucune capture perdue en silence.** Si Pillow échoue, l'écran entier est gardé sous le nom final et une
  notification « Capture échouée » le dit. Si le calque ne peut pas écrire l'image, ou si `dunei-capture` ne
  répond pas, la coque envoie la même notification. Une coque figée qui ne répond pas en deux secondes à `Print`
  déclenche le repli sur l'écran entier (D302).
- **Pourquoi pas le rognage dans le calque.** La première méthode, éprouvée le 3 décembre 2026 à l'échelle 1,25
  sur `caladan`, découpait un `Item` à la taille de la sélection puis appelait
  `grabToImage(rappel, Qt.size(largeur, hauteur))`. Elle donnait une image identique au pixel à `grim` pour une
  origine de (127, 333) et une taille de 251 × 199, mais la relecture a mesuré que Qt arrondit alors la `QSize` :
  toute largeur ou hauteur en pixels réels congrue à 2 modulo 5 sortait un pixel trop large (252 devenait 253).
  Piège voisin : passer la taille physique (`sourceSize`) donne une image agrandie de 25 % (2400 × 1500 au lieu de
  1920 × 1200).
- La sélection est tenue **en pixels réels** : chaque bord est arrondi à un pixel physique entier
  (`× échelle`), puis reconverti en coordonnées logiques pour l'affichage. Ainsi le rognage tombe sur la grille
  de l'écran et l'image n'est pas rééchantillonnée.
- Nom du fichier : `Capture_AAAA-MM-JJ_HH-MM-SS.png`, dans `~/Documents/Images/Captures`, créé au besoin.
  Sans espace, à la demande de Nicolas, et triable ; un second fichier de la même seconde reçoit le suffixe `_2`
  (D301).
- Copie : `wl-copy --type image/png < fichier`.
- Notification : envoyée à la cloche par `notify-send`, titre « Capture enregistrée », corps le nom du fichier,
  image le fichier lui-même, actions « Ouvrir » (`xdg-open` du fichier) et « Dossier » (`xdg-open` du dossier).
  Les applications se choisissent au lot 3 ; `xdg-open` suit le choix fait alors.

### Tests

- Tests unitaires de la conversion logique ↔ pixels réels et de l'arrondi, à 1, 1,25, 1,5 et 2.
- Test du script `dunei-capture` : appel IPC, et repli quand la coque est absente (faux binaires, groupe de
  processus tué en fin de test, mémoire « Faux binaires orphelins »).
- Essai de coque sous `skipUnless` Wayland + qs (mémoire « Module de coque neuf ») : ouverture, annulation,
  enregistrement d'une zone.
- Recette sur `caladan` : une zone et une fenêtre comparées pixel à pixel avec `grim -g` sur la même région
  d'un écran immobile ; captures de l'écran réel pendant le geste, jugées contre la bible.

### Documentation

Backlog (L2-30 fait, hyprshot retiré), carnet (paquets, script, module), bible (ligne de la table des overlays et
des surfaces de la coque), journal (décisions de la mise en œuvre), notes de direction (prochaine étape).

## Laissé au constructeur

- Le seuil exact du « simple clic » en mode zone.
- La position du libellé des dimensions quand la sélection touche un bord.
- L'ordre de priorité entre fenêtres qui se chevauchent hors plein écran et flottantes.

## Historique des versions

| Version | Date | Changement |
|---|---|---|
| 0.1 | 2026-12-03 | Première rédaction, approche B retenue par Nicolas, annonce par la cloche |
| 0.2 | 2026-12-03 | Relecture du constructeur : méthode d'enregistrement éprouvée au pixel sur `caladan` ; région de la fenêtre et calques visibles, comme hyprshot |
| 0.3 | 2026-12-03 | Nom de fichier sans espace (`Capture_AAAA-MM-JJ_HH-MM-SS.png`) ; fiche approuvée par Nicolas |
| 0.4 | 2026-12-03 | Mise en œuvre : image figée entière rognée en pixels réels par Pillow (D300) ; voile au jeton `render.scrim` (D303) ; fenêtres lues par `hyprctl` puis figées (D304) |
| 0.5 | 2026-12-03 | Relecture finale : bureau spécial montré compris, pointeur relevé à l'ouverture, plein écran sans arrondi ; ressorts nommés (`overlay`, `reflow`, `state`) ; calque transparent au gel ; échelle à vérifier en recette ; échecs notifiés, image opaque, repli d'une coque figée |
