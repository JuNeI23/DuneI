# Capture d'écran DuneI (L2-30) — conception

Version 0.3 — 2026-12-03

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
  vérification du design, et repli pour `grim`).

### Module `coque/Capture/`

- Un singleton d'état (`EtatCapture`) porte l'IPC `capture` (`zone`, `fenetre`, `ecran`, `annuler`), la
  variante en cours, l'écriture du fichier, la copie et la notification. Il naît au premier appel, comme
  `EtatPressePapiers`, et `shell.qml` l'annule au rechargement avec les autres surfaces.
- Une fenêtre de calque par écran (`Variants` sur `Quickshell.screens`), couche `Overlay`, `ExclusionMode.Ignore`,
  ancrée aux quatre bords, clavier `Exclusive` tant qu'elle est ouverte, `None` pendant le fondu de sortie,
  masque d'entrée vide pendant ce fondu.
- Chaque fenêtre porte un `ScreencopyView` de son écran, `live: false`, `paintCursor: false`. Le calque ne se
  montre qu'une fois `hasContent` vrai : on ne voit jamais de cadre vide.
- **Voile** : l'extérieur de la sélection est assombri au jeton `scrim_opacity`, sans flou (il faut voir ce qu'on
  capture). L'intérieur reste l'image figée, nette. La découpe suit la sélection et ses angles arrondis.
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
- **Fenêtre.** Les fenêtres du bureau visible de chaque écran sont lues à l'ouverture
  (`Hyprland.refreshToplevels()`, puis `lastIpcObject.at` et `size`), puis la liste est figée comme l'image.
  Ordre de test : plein écran, flottantes, puis les autres. La fenêtre sous le pointeur est découpée dans le
  voile ; la découpe glisse au ressort d'une fenêtre à l'autre. Un clic enregistre la fenêtre survolée,
  Entrée aussi. Comme avec hyprshot, on enregistre la **région** de la fenêtre dans l'écran figé, pas son
  contenu propre : ce qui la recouvre, le fond vu à travers son verre et les coins hors de son arrondi entrent
  dans l'image. Si aucune fenêtre n'est sous le pointeur, rien n'est découpé et le clic ne fait rien.
- **Écran.** Pas de calque : `grim -o <écran actif>` écrit le fichier, qui est exact par construction. Mon
  choix : un calque figé n'apporte rien quand il n'y a rien à choisir.
- **Annuler.** Échap ou clic droit ferme le calque sans rien enregistrer. Un second appui sur la même touche de
  capture pendant que le calque est ouvert l'annule aussi.
- **Animations.** Le voile monte et descend au ressort d'état ; la découpe de fenêtre glisse au ressort de
  déplacement ; à la validation, le calque s'efface au ressort d'état. Les noms de ressorts sont ceux de
  `tokens.toml` ; le constructeur choisit le plus proche de chaque rôle et le note.

### Enregistrement de l'image

- L'image vient du `ScreencopyView` figé lui-même, jamais du calque entier : voile, liseré et libellé ne
  peuvent pas y entrer. Les calques de la coque visibles au gel (barre, presqu'île, notification) y entrent,
  comme avec hyprshot ; seul le calque de capture en est absent, puisqu'il n'existe pas encore au gel.
- **Méthode éprouvée sur `caladan` le 3 décembre 2026, à l'échelle 1,25** : un `Item` découpé (`clip`) de la
  taille de la sélection, en coordonnées logiques, contient le `ScreencopyView` décalé de l'origine de la
  sélection ; `grabToImage(rappel, Qt.size(largeur, hauteur))` reçoit la **taille logique**, et Qt la multiplie
  lui-même par l'échelle. Comparée à `grim`, l'image est identique au pixel, écart nul, y compris pour une
  origine physique (127, 333) et une taille impaire (251 × 199) qui tombent entre deux pixels logiques. Piège
  relevé : passer la taille physique (`sourceSize`) donne une image agrandie de 25 % (2400 × 1500 au lieu de
  1920 × 1200).
- La sélection est tenue **en pixels réels** : chaque bord est arrondi à un pixel physique entier
  (`× échelle`), puis reconverti en coordonnées logiques pour l'affichage. Ainsi le rognage tombe sur la grille
  de l'écran et l'image n'est pas rééchantillonnée.
- Nom du fichier : `Capture_AAAA-MM-JJ_HH-MM-SS.png`, dans `~/Documents/Images/Captures`, créé au besoin.
  Sans espace, à la demande de Nicolas, et triable.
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
