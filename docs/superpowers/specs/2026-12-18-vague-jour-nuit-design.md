# Transition jour/nuit en vague — conception (L2-86)

Version 0.3 — 18 décembre 2026.

## Intention

Le passage entre le jour et la nuit doit se faire d'un seul geste, sur tout l'écran. Aujourd'hui, la coque fait glisser
ses couleurs par ressort (D268), mais le reste de l'écran suit en désordre : le service de thème recharge Hyprland, GTK3,
le `color-scheme`, les applications GTK4 par la pulsation `reduced-motion`, KDE puis kitty, l'un après l'autre (D267).
Pendant 0,6 à 1,7 s, on voit un écran à moitié jour, à moitié nuit.

Nicolas veut qu'à l'appui sur la bascule, ce passage devienne une belle transition. La forme n'était pas arrêtée : une
veille l'a établie (voir Repérage), et Nicolas a choisi, sur une maquette animée tournant sur deux vraies captures de
son écran, l'onde à crête lumineuse, frange à l'accent, en 1 000 ms.

Le principe : l'écran est figé par une capture posée au-dessus de tout, le thème bascule dessous, à l'abri ; une fois
toutes les applications rechargées, une onde part du glyphe soleil/lune de la barre et efface l'image figée en
s'étendant, une crête lumineuse à son front.

## Objectifs

- À l'appui sur le glyphe jour/nuit de la barre, ou sur les commandes « Thème jour » et « Thème nuit » du lanceur,
  l'écran passe d'un thème à l'autre par une onde circulaire qui part du glyphe, sans qu'aucun rechargement
  d'application ne se voie.
- La vague ne part qu'une fois le rechargement fini (approche A, choisie par Nicolas).
- Mouvement réduit respecté, coût au repos nul ou négligeable, coût pendant la vague relevé (D80).

## Non-objectifs

- Le déclenchement automatique à heure fixe ou au coucher du soleil, écarté par Nicolas (fiche du démon de thème).
- Les changements de famille et de teinte : ils gardent le glissement par ressort de D268, sans vague.
- `dunei-theme jour|nuit|bascule` lancé hors de la coque (terminal, script) : il bascule comme aujourd'hui, sans vague.

## Anti-objectifs

- Une application qui change de couleur après le passage de la vague : c'est exactement le décousu que la feature doit
  cacher.
- Un écran qui paraît bloqué : pendant l'attente du rechargement, l'image figée doit rester identique à l'écran réel au
  moment du clic, et l'attente est plafonnée.
- Une vague qui fait gadget : une seule crête, aucun anneau secondaire, déformation faible.
- Un calque qui reste visible ou qui avale les clics après la vague.

## Contraintes

- Bible, chapitre 6 : vocabulaire fermé de transitions. La vague appartient à `spectacle` (moments sans contenu),
  comme les ondes du halo du pointeur (D375). Aucune durée inventée : 1 000 ms et la courbe viennent de la maquette
  validée et vivent dans `motion.toml`. Aucune animation linéaire. L'animation part de l'endroit de l'action : le
  glyphe.
- Surface constante (D132, D134) : un calque ne se redimensionne jamais en mouvement.
- Un calque Overlay s'imprime dans grim et dans les captures de la coque ; `no_screen_share` noircit tout un calque
  plein écran (D375).
- Couleurs par jetons uniquement : la frange prend `accentStandalone` du thème d'arrivée.
- Shaders Qt 6 : un `.frag` compilé en `.qsb` par `qsb` (`/usr/lib/qt6/bin/qsb`, qt6-shadertools), comme
  `materiau.frag` par `make shaders` (D85) ; `generated/` ne s'édite jamais à la main (D77).
- Écran de `caladan` : eDP-1, 1920 × 1200 à l'échelle 1,25, 60 Hz. Le code reste agnostique du nombre d'écrans.

## Repérage

- **Rices.** Aucun rice n'anime le thème entier en figeant l'écran ; DuneI est original sur ce point. DankMaterialShell
  (`quickshell/Shaders/frag/wp_*.frag`) et caelestia (`plugin/src/Caelestia/Shaders/*.frag`) animent seulement le fond
  d'écran, par un `ShaderEffect` à deux textures piloté par une progression. L'onde à crête de caelestia
  (`inkwell-drop.frag`) inspire la frange `exp(-|d − front| · k)`.
- **swww / awww.** Transitions `grow`, `wave`, `wipe`… ; leur charme tient à la courbe `cubic-bezier(.54, 0, .34, .99)`,
  départ lent, arrivée amortie, reprise ici.
- **Produits.** Telegram et l'API View Transitions popularisent la révélation circulaire depuis le bouton ; Android et
  macOS ne font qu'un fondu.
- **Quickshell 0.3.** `ScreencopyView` (`live: false`, `captureSource` sur l'écran, `paintCursor: false`) donne une
  image figée ; `hasContent` signale son arrivée ; un `captureFrame()` trop tôt n'écrit qu'un avertissement (noté dans
  `coque/Composants/VignetteFenetre.qml`). `coque/Capture/CalqueCapture.qml` est le modèle exact du calque.
- **Fin du rechargement.** `dunei_theme/appliquer/__main__.py` (`tour`) écrit `applique.json`
  (`$XDG_STATE_HOME/dunei/`) après `recharger`, avec le thème appliqué. Ce fichier est le signal de fin : le service
  n'a pas à changer. Durée relevée au journal sur 30 jours : 0,6 à 0,7 s d'habitude, jusqu'à 1,7 s.

## Approches

La forme et sa technique sont liées : la crête déforme l'image, ce qu'un masque QML (`MultiEffect.maskSource`) ne sait
pas faire. Le shader s'impose ; le choix portait sur le moment du départ.

- **A. Attendre la fin du rechargement** — retenue par Nicolas. La vague part après le signal de fin, plus une marge
  pour le redessin, avec un plafond. Révélation toujours propre ; en échange, la vague démarre environ 0,8 s après le
  clic, parfois jusqu'à 1,8 s, l'écran restant figé mais identique.
- **B. Délai fixe court** (environ 300 ms). Réponse presque immédiate, mais une application en retard peut changer de
  couleur derrière la crête. Écartée.

## Décisions de conception

### Déroulé

1. **Appui.** Le glyphe de la barre (`coque/Barre/JourNuit.qml`) ou une commande du lanceur appelle la vague avec le
   moment visé (`jour`, `nuit` ou `bascule`). Si le moment visé est déjà le moment courant, rien ne se passe.
2. **Gel.** Sur chaque écran, le calque de la vague crée un `ScreencopyView` figé de son écran. Il reste transparent
   jusqu'à `hasContent`, puis montre l'image : elle est identique à l'écran réel, rien ne change à l'œil.
3. **Bascule.** Une fois l'image de tous les écrans reçue, la coque lance `dunei-theme <moment>`. La coque elle-même
   glisse ses couleurs sous l'image (D268), le service recharge les applications.
4. **Attente.** La coque surveille `applique.json` (FileView) jusqu'à ce que son champ `theme` (copie de
   `theme.json` : famille, moment, teinte) porte le moment visé, puis
   attend la marge de redessin. Plafond : si le signal ne vient pas, la vague part quand même au plafond, et l'écart
   est noté au journal de la coque.
5. **Vague.** L'onde part du centre du glyphe jour/nuit et s'étend jusqu'au coin le plus lointain de l'écran, en
   1 000 ms sur la courbe de la maquette. Derrière son front, l'écran réel, déjà basculé ; devant, l'image figée.
6. **Fin.** L'image et le `ScreencopyView` sont retirés ; le calque redevient transparent et traversé par les clics.

### Forme (validée sur la maquette `vague-v1.html`)

- Onde circulaire depuis le glyphe ; rayon final : distance au coin le plus lointain, plus la largeur de la crête.
- Crête gaussienne de 28 px de demi-largeur (`exp(-(w/28)²)`, `w` = distance au front), qui déplace l'image de 14 px
  vers l'origine à son sommet, sur l'image figée comme sur l'écran révélé.
- Passage de l'une à l'autre adouci sur ±18 px autour du front.
- Frange : la couleur d'accent autonome (`accentStandalone` des composants) du thème d'arrivée, lue dans les jetons de
  ce thème (`coque-tokens.json`, `themes[famille][moment]`) et non dans la valeur de `Theme` qui glisse par ressort
  (D268) ; ajoutée en intensité `0,40 × crête`. Le nom exact du jeton est vérifié par l'exécutant.
- 1 000 ms, `cubic-bezier(.54, 0, .34, .99)`.
- Les dimensions sont en pixels logiques de la maquette (1920 × 1200 capturés en pixels réels) ; l'exécutant les
  convertit selon l'échelle de l'écran pour garder le rendu jugé.

### Jetons

- `motion.toml`, table propre à la vague, rattachée à `spectacle` : durée 1 000 ms, courbe de Bézier, marge de
  redessin, plafond d'attente 2 000 ms. `motion.toml` ne porte aujourd'hui que des ressorts et `generate_motion.py`
  ne contrôle aucune courbe : la courbe est un ajout, avec une règle neuve qui refuse une courbe linéaire (décision
  de Nicolas, ci-dessous).
- Géométrie de l'onde (demi-largeur de crête, déplacement, adoucissement, intensité de frange) : dans les jetons, pas en
  dur dans le shader ; le shader les reçoit en uniformes.

### Courbe à durée fixe, nouvelle règle de la bible (décision de Nicolas)

Tout le mouvement de DuneI est fait de ressorts. Nicolas a choisi d'ajouter une règle plutôt que d'approcher la vague
par un ressort, qui démarrerait vite et changerait le mouvement jugé sur la maquette : **`spectacle` peut porter une
courbe à durée fixe** (durée et Bézier), réservée aux moments sans contenu. `generate_motion.py` gagne un contrôle qui
refuse une courbe linéaire et toute courbe hors de `spectacle` ; le chapitre 6 de la bible l'énonce.

### Coque

- Nouveau module `coque/Vague/` : un singleton d'état (phase, moment visé, origine), une fenêtre de calque par écran
  (`Variants`), un composant d'effet qui porte le `ShaderEffect`. Calqué sur `CalqueCapture` : `PanelWindow` aux quatre
  bords, couche Overlay, aucune zone réservée, taille constante, posée en permanence et transparente au repos.
- Shader `coque/Vague/vague.frag`, compilé en `generated/vague.frag.qsb` : la cible `make shaders` est généralisée à
  tous les `.frag` de la coque, avec leur empreinte, et le déploiement copie tous les `.qsb`.
- IPC `vague` : `jour`, `nuit`, `bascule`. Le glyphe de la barre appelle l'état directement ; le lanceur passe par
  l'IPC (`commandes.json` : `ipc` au lieu de `commande` pour `theme-jour` et `theme-nuit`).
- Origine : le centre du glyphe jour/nuit de la barre de chaque écran. Le lanceur part du glyphe de l'écran actif.

## Décisions de Claude, à vérifier par Nicolas

- **Glyphe toujours cliquable.** Pendant la vague, la région de saisie du calque laisse passer la zone du glyphe
  jour/nuit de la barre, pour que le geste d'interruption reste possible à la souris.
- **Clavier pendant le gel.** Le calque prend le clavier en exclusivité, comme `CalqueCapture` : aucune frappe ne va
  à une application cachée. Les touches sont ignorées, sauf Échap, qui termine la vague d'un coup. Le lanceur se
  ferme avant d'appeler la vague.
- **Marge de redessin.** `recharger` envoie des signaux sans attendre le redessin : la marge (150 ms proposés) est
  mesurée avant la recette (délai entre `applique.json` et le dernier redessin de kitty, d'une application GTK4 et
  de Dolphin), et le jeton fixé d'après la mesure.
- **Plusieurs écrans.** Chaque écran part de son propre glyphe, toutes les vagues ensemble ; l'état garde une origine
  par écran.
- **Second tour du service.** Un tour qui écrit une teinte s'arrête sans écrire `applique.json` ; le signal vient
  alors du tour suivant. Le plafond le couvre ; la mesure de durée en tient compte.

- **Clics pendant le gel.** De l'appui à la fin de la vague, le calque prend toute la surface en saisie : un clic ne
  tombe pas, à l'aveugle, sur une application cachée sous l'image figée. Au plus 2 s plus 1 s.
- **Nouvel appui.** Pendant l'attente, un nouvel appui est ignoré : le thème n'est pas encore appliqué. Pendant la
  vague, il l'interrompt (bible : toute animation est interruptible) : nouveau gel de l'écran tel qu'il est, vague
  comprise, bascule inverse, nouvelle vague.
- **Mouvement réduit.** Pas d'onde : l'image figée s'efface par le fondu court du mouvement réduit (100 ms) après le
  signal de fin.
- **Plein écran.** Un écran qui porte une fenêtre en plein écran vrai n'a pas de vague : il bascule sans calque
  (comme l'encart des pastilles, L2-100).
- **Captures.** Une capture d'écran demandée pendant la vague attend sa fin ; `dunei-capture` passe par l'état de la
  vague, qui la termine d'un coup si besoin. L'exécutant choisit le mécanisme le plus simple.
- **Calque permanent** plutôt que créé à la demande, comme `CalqueCapture` : aucune animation de calque de Hyprland à
  l'apparition, aucun délai de création au clic. Son coût au repos est relevé ; s'il n'est pas négligeable, on revient
  à la création à la demande.
- **Famille et teinte** restent hors de la vague.

## Ce qui reste à l'exécutant

- Le nom exact des jetons et de la table de `motion.toml`, et la façon dont la coque lit la courbe de Bézier
  (`Easing.BezierSpline`, ou progression calculée).
- La lecture d'`applique.json` : chemin depuis l'environnement, comparaison du moment, cas où le fichier est réécrit
  sans changement de moment.
- La règle de calque Hyprland propre au namespace de la vague (aucune animation, aucun flou), et la mise à jour de
  `test_hyprland_entry`.
- Les essais : un module d'essai QML (liens `essai/`, `skipUnless` Wayland et qs) pour les phases, le plafond, l'appui
  ignoré, l'interruption ; un essai Python pour la chaîne `make shaders` à plusieurs fichiers.
- La mesure du coût : processeur et carte graphique pendant la vague et au repos (D80).

## Documentation

- Journal : une décision pour la forme et l'approche A, une pour les choix ci-dessus une fois validés.
- Bible, chapitre 6 : la vague dans `spectacle` ; chapitre 2 : le passage jour/nuit.
- Backlog L2-86, carnet, notes de direction (prochaine étape).

## Écarts de l'exécution

- Le shader n'échantillonne que l'image figée : derrière le front, l'écran réel paraît net (rendu de la maquette v2,
  validé par Nicolas avant le code).
- Sous mouvement réduit, l'onde garde sa phase et dure le fondu réduit ; le calque fait le fondu de l'image.
- La frange prend `Theme.color.accentStandalone` : Theme remplace ses jetons d'un bloc, et le thème d'arrivée est
  appliqué quand l'onde part.
- L'origine du glyphe, avec son côté, est relevée à chaque gel.
- La marge passe de 150 à 1 100 ms à la recette : Firefox se redessine environ 0,9 s après le signal de fin (D387).
- Recette : le chargement s'anime par une crête qui respire autour du glyphe (maquette v3, D386) ; plafond du gel,
  liste d'écrans figée à l'appui et signal neuf exigé, après la relecture finale (D387).

## Historique des versions

| Version | Date | Changement |
|---|---|---|
| 0.1 | 2026-12-18 | Première rédaction, après la veille et la maquette v1 (onde à crête, frange à l'accent, 1 000 ms, approche A) |
| 0.2 | 2026-12-18 | Relecture d'exécutant : glyphe cliquable, clavier, marge mesurée, écrans multiples, courbe hors du modèle à ressorts, frange et signal précisés |
| 0.3 | 2026-12-18 | Écarts de l'exécution : rendu réel, mouvement réduit, frange, origine relevée au gel, marge mesurée |
