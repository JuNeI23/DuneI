# Localiser le pointeur — fiche (L2-36)

Version 1.1 · 14 décembre 2026. Fiche courte : petite feature, sans dépendance nouvelle.

## Intention

Nicolas veut retrouver d'un geste un pointeur qu'il a perdu de vue. L'idée du halo est la sienne (D35) : Ctrl gauche, tenu seul, fait paraître des ondes autour du pointeur. Sans elle, rien ne casse : on secoue la souris. La touche est réservée depuis L1-16, sans rien de lié.

## Objectifs, non-objectifs

- **Objectif.** Ctrl gauche tenu seul 0,5 s fait partir, autour de la pointe du pointeur, trois ondes à l'accent qui s'élargissent et s'éteignent, sur l'écran où il se trouve, au-dessus de tout, plein écran compris.
- **Condition de Nicolas.** Tous les raccourcis et tous les usages de Ctrl continuent de marcher à l'identique ; un faux déclenchement, un halo qui paraît quand Ctrl est tenu plus d'une demi-seconde avant un clic ou une molette, est accepté tant que tout reste fluide.
- **Non-objectifs.** Le halo ne suit pas le pointeur : le suivre demanderait d'interroger Hyprland une soixantaine de fois par seconde, et Nicolas l'a écarté comme trop lourd. Le curseur lui-même n'est ni agrandi ni changé (le thème de curseurs reste L2-43). Aucune secousse de la souris ne déclenche rien.

## Approches

Le repérage (code de Hyprland 0.57.2, rices, bureaux de référence) a montré que le drapeau `long_press` de Hyprland se déclenche au délai de répétition du clavier, sans délai propre à la liaison, que toute autre touche, un bouton de souris ou la molette l'annulent, et qu'il ne prend pas l'appui de Ctrl, que l'application reçoit toujours.

- **A — retenue par Nicolas.** L'appui long de Hyprland, et `input.repeat_delay` ramené de 600 à 500 ms, la valeur par défaut de GNOME. Rien ne s'ajoute sur le chemin des touches, et Hyprland annule seul l'appui long. Le prix : toute touche tenue commence à se répéter un dixième de seconde plus tôt.
- **B — écartée.** Une minuterie Lua de 0,5 s, sur l'événement `input.keyboard.key` : la répétition du clavier reste intacte, mais une fonction Lua s'exécute dans Hyprland à chaque frappe, et elle ne voit pas les clics, qu'elle n'annulerait donc pas.
- **Tape de Ctrl, à la manière de GNOME — écartée.** Elle évite les faux déclenchements, mais Nicolas a gardé l'appui tenu.

Pour la forme, trois maquettes animées ont été montrées sur les fonds d'écran de Nicolas (ondes, anneau qui se resserre, lueur), chacune à l'accent ou au clair : Nicolas a choisi **les ondes à l'accent** le 14 décembre 2026, contre la recommandation de Claude (l'anneau).

## Éprouvé avant la fiche

Le 14 décembre 2026, sur `caladan`, à chaud (`hyprctl eval`), puis effacé par `hyprctl reload` : `input.repeat_delay` à 500 et une liaison `Control_L` en `{ long_press = true, non_consuming = true }` dont la fonction lit `hl.get_cursor_pos()` (coordonnées logiques globales, en flottants) et écrit une ligne au journal. Nicolas a tenu Ctrl seul, fait Ctrl+C et Ctrl+clic, Ctrl tenu puis la molette, et une touche tenue : tout a marché normalement, et l'appui long s'est déclenché deux fois, la seconde sans doute par un Ctrl tenu avant le clic ou la molette. Un `qs ipc -c dunei` coûte environ 80 ms de lancement.

## Conception

**Déclenchement (Hyprland).**
- `modules/entree.lua` déclare `repeat_delay = 500`, commenté par L2-36 : c'est le seul délai de l'appui long.
- L'entrée réservée de `donnees/raccourcis.lua` devient une vraie liaison : `Control_L`, drapeaux `long_press` et `non_consuming` (ce dernier par précaution : la version 0.57 ne prend déjà plus l'appui, mais l'issue #16804 montre que ce comportement a déjà changé une fois), action `commande` qui appelle `qs ipc -c dunei call pointeur montrer`. Elle reste hors de l'aide-mémoire (`groupe = false`), comme la réservation : décision de Claude, que Nicolas peut renverser.
- La liaison n'a pas le drapeau `locked` : sous le verrou, elle ne fait rien.

**Position.** La coque lit elle-même la position du pointeur à la réception de l'appel, comme la capture d'écran (`EtatCapture`, `hyprctl -j cursorpos`) : l'appel IPC reste sans argument, utilisable depuis un terminal, et la liaison n'a pas besoin d'une action nouvelle dans `modules/clavier.lua`. Le pointeur ne bouge pratiquement pas pendant ces quelques millisecondes. Le halo paraît sur l'écran qui contient ce point, en coordonnées logiques globales, si bien que le code ne connaît aucun écran par son nom.

**Calque (coque, module neuf `Pointeur`).** Un calque par écran, `dunei-pointeur`, sur le modèle du calque de la capture (bible, couche 3, « Capture d'écran ») : couche Overlay, ancré aux quatre bords, sans zone réservée, masque de saisie vide, sans clavier, de taille constante (D132, D134), posé une fois et jamais retiré, pour que Hyprland ne joue aucune animation de calque. Aucune règle de flou ne vise ce nom.

**Forme.** Trois anneaux, centrés sur la pointe du pointeur, à l'accent du thème (`accent`), avec le liseré noir à l'opacité `shade_opacity` (0,36) qui les garde lisibles sur un fond clair comme sur un fond sombre, comme dans la maquette validée. Chaque anneau s'élargit du rayon de départ au rayon de fin au ressort `spectacle` (« moments sans contenu »), son opacité allant de son maximum à zéro avec sa progression ; le deuxième et le troisième partent avec un décalage. Les cotes et le décalage sont des jetons, dans une table `[pointeur]` de `tokens.toml` : rayon de départ 8 px, rayon de fin 72 px, épaisseur 3 px, trois ondes, décalage 160 ms, opacité maximale 0,9. Ce décalage appartient à la forme du halo et n'est pas un échelonnement d'éléments dans le flux (`rules.stagger_allowed` ne le concerne pas). Le tout reste visible environ 0,9 s : une onde se pose en 569 ms (`settle_ms` de l'entrée `spectacle`) et la dernière part 320 ms après la première ; la version 1.0 estimait 1,2 s.

**Relance.** Un nouvel appel pendant les ondes les fait repartir de la nouvelle position.

**Capture d'écran** (version 1.1, relecture finale). `dunei-capture ecran` éteint le halo par l'IPC `pointeur eteindre` avant `grim`, pour qu'un Ctrl tenu avant Print ne l'imprime pas dans l'image ; la zone et la fenêtre ne changent pas (D375).

**Mouvement réduit (D115).** Les ondes ne s'élargissent pas : un seul anneau, au rayon médian (40 px), paraît et s'efface au fondu `reduced`, tenu entre les deux le temps de l'entrée du ressort `spectacle`. Décision de Claude, à juger à la recette. Le mode est lu au départ de chaque salve et tenu jusqu'à sa fin (D354) ; si la préférence devient réduite pendant une salve normale, les ondes prennent leur rayon final et finissent leur fondu au ressort réduit (bible, ch. 6).

## Laissé à l'exécution

Le découpage des fichiers du module `Pointeur`, la façon de tenir le ressort de chaque onde, le nom exact des jetons et leur passage par le générateur, les tests (vérification de la liaison par `clavier.lua`, calque et IPC sous `skipUnless` Wayland et `qs`), l'inscription du module dans `shell.qml` et dans les essais.

## Recette

À l'écran, avec Nicolas : Ctrl gauche tenu seul, sur un fond clair puis sombre, en jour et en nuit ; au-dessus d'une fenêtre en plein écran ; une relance pendant les ondes ; en mouvement réduit ; la frappe ordinaire avec la répétition à 500 ms. Puis la capture de l'écran réel contre la maquette (`.superpowers/preview/halo/`).

## Documents

Journal : D375 (déclenchement à 0,5 s par `repeat_delay`, ondes à l'accent, halo figé), qui amende D35 (« une seconde »). Bible, couche 3 : une ligne « Halo du pointeur ». Carnet : la section de L2-36. Backlog : L2-36 fait.

## Historique des versions

| Version | Date | Changement |
| --- | --- | --- |
| 1.0 | 2026-12-14 | Fiche écrite après le repérage, l'essai à chaud et le choix des ondes à l'accent |
| 1.1 | 2026-12-14 | Exécution et relecture finale : durée visible corrigée à environ 0,9 s ; mode de mouvement tenu par salve et préférence changée en vol ; halo éteint avant `CTRL + Print` (D375) |
