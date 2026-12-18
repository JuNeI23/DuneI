# Pastilles de fenêtre révélées par la gouttière — conception (L2-42)

Version 0.2 — 18 décembre 2026.

## Intention

Toute fenêtre doit pouvoir se fermer, passer de tuilée à flottante (et inversement) et s'agrandir à la souris,
par le même geste et sous les mêmes couleurs, quelle que soit l'application. Aujourd'hui, Hyprland ne dessine aucune
barre de titre et celle de Qt est coupée (L1-14) : kitty, Dolphin et les autres fenêtres tuilées n'ont aucun bouton.
Firefox et les applications GTK à décorations côté client n'ont que la croix que leur laisse le réglage GTK
(`appmenu:close`), à droite. Seule Paramètres porte des pastilles (`PastillesFenetre`).

Nicolas veut le résultat de macOS sans en payer le prix sous un gestionnaire en tuiles : les pastilles ne doivent
jamais occuper de place ni cacher de contenu au repos.

## Objectifs

- Un encart de trois pastilles, en haut à gauche de la fenêtre, qui paraît quand le pointeur passe dans la gouttière
  au-dessus du coin haut gauche d'une fenêtre tuilée, et s'efface dès que le pointeur le quitte.
- Le même encart pour une fenêtre flottante, par une zone de révélation propre, juste à l'extérieur de son coin.
- Des rôles identiques partout, y compris dans Paramètres :
  - rouge : fermer ;
  - orange : bascule entre flottante et tuilée (`SUPER + V`) ;
  - vert : bascule de l'agrandissement (`SUPER + M`, voir « Décisions »).
- Un seul comportement pour toutes les applications : Firefox et les applications GTK perdent leurs propres boutons
  et passent par l'encart.

## Non-objectifs

- Aucun titre de fenêtre et aucune barre de titre.
- Pas de déplacement de la fenêtre en tirant l'encart : `SUPER` + glisser reste la manière de déplacer.
- Pas d'encart sur l'accueil, le bureau spécial (choix de Nicolas, 18 décembre 2026) : ses gouttières laissent voir
  les fenêtres de dessous et non le fond, et tout s'y fait au clavier.
- Pas d'encart pour une fenêtre en plein écran vrai (aucune gouttière) : on en sort au clavier.
- Plus d'envoi au bureau spécial à la souris : il reste au clavier, et le rôle de l'orange change.
- Pas de refonte de Dolphin (L4-28), et aucun greffon de Hyprland.

## Anti-objectifs

L'encart ne doit jamais :

- cacher du contenu au repos ;
- prendre le focus clavier ;
- faire tourner quoi que ce soit au repos : pas de sondage de la position du pointeur ni de la géométrie ;
- apparaître depuis l'intérieur d'une fenêtre : viser un élément dans le coin d'une fenêtre ne doit pas le faire
  surgir ;
- traîner à une ancienne position après un mouvement de fenêtre ou de bureau.

## Contraintes

- Hyprland 0.57.2, configuré en Lua ; Quickshell 0.3.2.
- Gouttières : `gaps_in` 4 (8 px entre tuiles), `gaps_out` 8 ; barre système de 28 px, zone exclusive.
- Le clavier suit la souris (`input:follow_mouse = 1`). En traversant la gouttière d'une fenêtre B, Nicolas fait
  passer le clavier sur B, et c'est voulu : les pastilles de B paraissent donc en couleur.
- `general:resize_on_border` est faux : la gouttière n'a aujourd'hui aucun usage, ni au clic ni au glisser.
- Couleurs, cotes et ressorts viennent des jetons (bible, mémoire « couleurs par jetons ») ; tout changement visible
  s'anime.
- La coque ne recalcule ni ne sonde rien au repos.

## Ce que l'essai a établi (18 décembre 2026, sur `caladan`)

Un calque Quickshell au niveau Background, transparent et sans masque, a été posé sous les fenêtres.

- Il a reçu le survol dans les gouttières (697 positions, en coordonnées d'écran) et deux clics.
- Il n'a jamais pris le clavier (`WlrKeyboardFocus.None`).
- Le calque du fond existant, `coque/Fond/Fond.qml`, a aujourd'hui un masque vide. Lui donner un masque d'entrée
  suffit pour détecter la gouttière sans sonder la position du curseur.

## Repérage

Le repérage du 18 décembre 2026 a porté sur la documentation et sur les rices.

**Pour l'encart**

- **hyprbars** réserve toujours une bande au-dessus du contenu.
- Un greffon maison doit être recompilé et corrigé à chaque version de Hyprland : trois versions de hyprbars en
  trois semaines.
- Les décorations en Lua (`hl.decoration.register`) sont fusionnées dans la branche principale de Hyprland le 8 décembre
  2026, mais absentes de 0.57.2. Leur boîte, d'épaisseur fixe et extérieure à la fenêtre, déborderait d'une
  gouttière de 8 px. À réévaluer en 0.58.

**Pour Firefox et GTK**

- Hyprland n'annonce pas la capacité MINIMIZE. Les barres côté client masquent donc leur bouton « réduire », et
  aucune orange n'y serait possible.
- Firefox suit `gtk-decoration-layout`.

**Pour la géométrie des fenêtres**

- `HyprlandToplevel.lastIpcObject` n'est à jour qu'après `Hyprland.refreshToplevels()`.
- Aucun événement ne signale un redimensionnement ni un réagencement des tuiles.
- Un calque de la coque ne suit pas les animations du compositeur.

## Approches

1. **Par la coque (retenue par Nicolas).**
   - Le calque du fond devient sensible au survol, là seulement où il se voit (les gouttières).
   - Pour les flottantes, une zone de révélation propre est posée hors de la fenêtre.
   - L'encart est un calque Overlay, posé à la demande d'après la géométrie lue au moment du survol, et caché à tout
     événement de fenêtre ou de bureau.
   - Ce qu'elle apporte : aucune compilation ; ne dépend que de l'IPC stable ; animé par les jetons ; rien au repos.
   - Ce qu'elle coûte : l'encart ne suit pas une fenêtre en mouvement, d'où la règle de le cacher.
2. **Par un greffon de Hyprland** (hyprbars modifié ou greffon maison).
   - Ce qu'elle apporte : il suivrait parfaitement les animations.
   - Ce qu'elle coûte : une bande réservée (hyprbars), ou une maintenance à chaque version (greffon maison).
   - Écartée.
3. **Par les décorations en Lua de Hyprland 0.58.**
   - Ce qu'elle coûte : pas encore disponible, et la boîte d'épaisseur fixe déborde de la gouttière.
   - Écartée pour l'heure. Une piste notée au backlog à la sortie de 0.58.

Pour Firefox et GTK, deux voies ont été pesées :

- repeindre leurs boutons en pastilles : rouge et vert seulement, et deux comportements ;
- leur retirer leurs boutons et passer par l'encart.

La seconde est retenue : un seul geste, trois pastilles partout.

## Décisions de conception

### Place et allure (maquette `l2-42-pastilles-v1.html`, validée le 18 décembre 2026)

**Les disques**

- Trois disques de `density.pastille` (12 px), espacés de `space.scale[1]` (8 px), aux couleurs `pastilles.*`.
- Le premier disque est à `space.scale[2]` (12 px) du coin haut gauche de la fenêtre, exactement comme dans
  Paramètres.
- Glyphes au survol du groupe, survol et pression aux variantes précalculées, fondu au ressort `state` : le composant
  `Pastilles`, réutilisé tel quel.

**La plaque**

- Une plaque de verre entoure les disques : `surfaceRaised` au verre `glass.e3`, rayon `radius.control`, 6 px autour
  des disques (24 px de haut), même matériau que les popovers.
- Elle garde les disques lisibles sur n'importe quel contenu.

**Le glyphe de l'orange dépend de l'état**

- Une tuile montre « détacher » : un coin de cadre, et une flèche qui en sort vers le haut à droite.
- Une flottante montre « tuiler » : un cadre partagé en deux.
- Les tracés de la maquette, dans le carré unité, au trait d'un dixième du diamètre, sont la référence.

**L'apparition**

- Ressort `overlay` : 286 ms à l'entrée, 201 ms à la sortie.
- Opacité, avec une légère échelle de 0,96 à 1.
- En mouvement réduit, fondu seul (`reduced_fade_ms`).

### Révélation

**Fenêtre tuilée**

- La zone de révélation est la partie de la gouttière qui borde le coin haut gauche de la fenêtre : une bande au-dessus
  de son bord haut et une bande à gauche de son bord gauche. La longueur de chaque bande est laissée à l'exécutant :
  110 px et 60 px dans la maquette, au moins la largeur de l'encart.
- Le calque du fond en reçoit le survol.
- Quand le pointeur entre dans la zone d'une fenêtre, la coque lit sa géométrie une seule fois
  (`refreshToplevels`) et pose l'encart.

**Fenêtre flottante**

- La zone est une fine bande en L de 8 px, à l'extérieur du coin haut gauche, posée par un calque au-dessus des
  fenêtres, même sur une fenêtre voisine.
- C'est le seul endroit où quelques pixels de contenu voisin deviennent inaccessibles au pointeur. Pour le limiter,
  la zone n'existe que pour les flottantes du bureau affiché, et se retire pendant qu'on déplace ou redimensionne la
  fenêtre.

**Disparition**

- L'encart s'efface quand le pointeur quitte l'encart et sa zone.
- Il se cache aussitôt, sans attendre la fin du fondu, à tout événement de fenêtre ou de bureau : déplacement,
  bascule flottante, plein écran, ouverture, fermeture, changement de bureau, entrée du bureau spécial.

**Quelles flottantes ont une zone** (décision de Claude)

- Toutes les flottantes du bureau affiché, épinglées comprises, sauf les exclusions ci-dessous.
- Une zone recouverte par une flottante placée plus haut dans la pile est retirée, pour qu'une flottante d'arrière-plan
  ne pose pas sa zone sur celle de devant.

**Fenêtres exclues**

- Les fenêtres de la coque, qui portent leurs propres pastilles (classe `org.quickshell`).
- Les fenêtres en plein écran vrai.
- Les fenêtres de l'accueil (bureau spécial) : aucune zone n'y est posée, et l'encart se cache à son entrée.

### Actions

- Les trois actions passent par `Hyprland.dispatch`, sur l'adresse de la fenêtre, jamais sur la fenêtre active
  (mémoire « fenêtres par adresse »).
- Les expressions Lua sont celles des raccourcis existants :
  - `hl.dsp.window.close` ;
  - `hl.dsp.window.float({ action = "toggle" })` ;
  - `hl.dsp.window.fullscreen({ mode = "maximized", action = "toggle" })`.
- `PastillesFenetre` devient la seule source des commandes de bascule (orange et vert), dont Paramètres et l'encart
  se servent ; la normalisation d'adresse se partage, ce qui rejoint L2-90. Le rouge de Paramètres garde `fermer()` :
  la fenêtre se détruit elle-même (D80), une fermeture par le compositeur n'étant pas équivalente. `commande("fermer")`
  ne sert qu'à l'encart, pour les fenêtres tierces (décision de Claude).
- L'encart est toujours en couleur, jamais au neutre : il ne paraît que sur une intention, et le clic agit quelle que
  soit la fenêtre active. En pratique, la gouttière fait déjà de la fenêtre visée la fenêtre active
  (`follow_mouse`, `extend_border_grab_area` 15) (décision de Claude).

### Paramètres

- Ses pastilles restent dans la fenêtre, à leur place. Passé en tuile par l'orange, il prend la taille de la tuile :
  sa mise en page doit le supporter, ce que l'exécution vérifie.
- L'orange y prend le rôle de bascule flottante/tuilée, avec le glyphe selon l'état.
- Le vert passe du plein écran vrai à l'agrandissement, comme partout.

### Firefox et GTK

- Le réglage des boutons de fenêtre est vidé, pour que les barres côté client n'en dessinent plus aucun :
  `org.gnome.desktop.wm.preferences button-layout`, et `gtk-decoration-layout` des `settings.ini` de GTK 3 et 4.
- Ce réglage est posé par l'installation, à l'endroit où DuneI pose déjà ses réglages GTK. Il est vérifié sur
  Firefox, sur une application GTK 3 et sur une application libadwaita.
- Si Firefox garde une croix malgré le réglage, on bascule sur `browser.tabs.inTitlebar = 0`, par le profil géré par
  DuneI s'il en existe un. Ce choix est fait à l'exécution et signalé à Nicolas.

## Décisions de Claude, à vérifier par Nicolas

- **Le vert agrandit (`SUPER + M`) au lieu du plein écran vrai.** Nicolas a demandé « le même comportement » qu'au
  clavier, et le clavier n'a que l'agrandissement. Une fenêtre agrandie garde ses marges : l'encart s'y révèle donc
  aussi, et la ramener à sa tuile se fait à la souris.
- Les zones de révélation suivent la gouttière, sans marge de plus.
- La plaque fait 6 px autour des disques.
- Les fenêtres de la coque sont exclues de la révélation.

## Ce qui reste à l'exécutant

- **La structure des composants.** Un module de coque `Fenetres/` (ou un nom voisin) est proposé :
  - un état, qui écoute les événements de Hyprland et tient les zones ;
  - le calque des flottantes ;
  - le calque de l'encart.
- **Le masque d'entrée du fond.** Union des zones de la gouttière, ou fond entier si l'un vaut l'autre. Clics
  traversants non requis, puisque la gouttière n'a pas d'usage.
- **Les zones des flottantes à jour sans sondage.** Il faut s'appuyer sur les événements `movewindowv2`,
  `changefloatingmode`, `openwindow`, `closewindow` et `workspace`, et sur le passage du focus. Un redimensionnement
  ne produit aucun événement : la plupart des parcours vers le coin passent par la fenêtre elle-même et en font la
  fenêtre active, ce qui peut servir de rafraîchissement. Ce point est à éprouver tôt.
- **Les tests.**
  - Commandes : `PastillesFenetre.commande`.
  - Calcul des zones à partir d'une géométrie.
  - Exclusion des fenêtres de la coque et du plein écran.
  - Choix du glyphe selon l'état.
  - Les recensements d'icônes et de règles s'il y en a (mémoire « recensements des tests »).

## Documentation

- **Bible, annexe E.**
  - Composant « Pastilles de fenêtre » : rôles, glyphe selon l'état.
  - Composant neuf « Encart des pastilles ».
  - Chapitre 7, s'il parle des pastilles.
- **Journal.** Décisions à partir de D381, numéros relus sur `origin/main` avant écriture.
- **Backlog et notes de direction.**
  - Ligne L2-42 du backlog.
  - Paragraphe des notes de direction, qui consigne aussi le relevé du préchargement de L2-38 : quatre passages
    réussis depuis le correctif, tous après un démarrage à froid ; la sortie de veille reste à observer.
- **Backlog, nouvelle ligne.** Réévaluer les décorations en Lua à la sortie de Hyprland 0.58.

## Historique des versions

| Version | Date | Changement |
|---|---|---|
| 0.1 | 2026-12-18 | Première rédaction, après l'essai de la gouttière et la maquette v1 validée |
| 0.2 | 2026-12-18 | Relecture d'exécutant : rouge de Paramètres, encart toujours en couleur, zones des flottantes, accueil sans encart |
