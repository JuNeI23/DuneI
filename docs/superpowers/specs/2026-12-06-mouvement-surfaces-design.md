# L2-58 — Mouvement des surfaces surgissantes : fiche de conception

Version 1.1 · 6 décembre 2026 · branche `feat/mouvement-surfaces`

## 1. Intention

L2-58 prolonge L2-06 aux surfaces qui ne passent pas par le cadre des popovers de la barre. Sa ligne du backlog en
comptait trois : les menus contextuels de la zone d'état, les listes déroulantes et les infobulles. Le repérage du
6 décembre 2026 en réduit le périmètre réel :

- **Les menus de la zone d'état sont déjà animés.** Depuis L2-15, `PopoverZone` est un `Overlay` hébergé par
  `CadrePopovers` : son cadre naît sous l'icône comme celui de tout popover de la barre, et ses sous-menus glissent au
  ressort `navigate` (`MenuZone`). Rien n'y change.
- **La liste déroulante n'a aucun emploi.** `Deroulant` existe dans la bibliothèque, mais n'est posé que sur la
  planche des composants et dans les coques d'essai. Elle héritera de ce qui est fait ici, sans travail propre.
- **Restent les infobulles**, à leurs quatre emplois gardés par D315 : la recherche des popovers Réseau et
  Bluetooth, et les deux boutons de la proposition de teinte de la presqu'île.

Nicolas n'a jamais rien remarqué à l'apparition de ces bulles. Il a confié la fiche, le plan et leur exécution à
Claude le 6 décembre 2026.

## 2. Ce que la mesure a montré

Mesure faite au banc imbriqué le 6 décembre 2026 : un Hyprland 0.57.2 lancé dans une fenêtre muette du bureau 4,
chargé des seuls jetons, ressorts et règles de calque de DuneI (`generated/`), avec une sortie sans tête à l'échelle
1,25 et la fenêtre imbriquée désactivée. Un fond de raies verticales noires et blanches de 2 px rend le flou lisible
au pixel. Le banc du verre (`coque/outils/verre`) ouvre et ferme son infobulle par IPC, et trois boucles `grim` filment
la bulle à environ 50 images par seconde. Pour chaque image, on mesure la netteté du fond sous la bulle (moyenne des
écarts horizontaux de luminance) et sa luminance moyenne.

| État | Netteté | Luminance | Lecture |
|---|---|---|---|
| Bulle fermée, raies nues | 102,0 | 153,0 | Référence nette. |
| Bulle ouverte, au repos | 34,5 | 108,9 | Verre flouté ; la netteté restante est celle du texte. |
| Première image de la fermeture | 57,8 | 119,1 | Raies nettes sous un verre encore sombre. |

- **À l'ouverture, Hyprland ne fond rien.** La bulle passe de l'état fermé à l'état ouvert d'une image à l'autre, et
  il en va de même avec un fondu `fadePopupsIn` ralenti à plus d'une seconde : Hyprland n'anime pas l'apparition d'une
  fenêtre surgissante portée par un calque.
- **À la fermeture, le flou disparaît dès la première image.** Le flou conserve la luminance moyenne : celle de
  l'image (119,1) dit donc seulement que la fenêtre est à environ 77 % de son opacité (153 − 0,77 × 44,1). Si le flou
  tenait, l'image serait un mélange de la bulle floutée et des raies nues, dont la netteté ne pourrait pas dépasser
  0,77 × 34,5 + 0,23 × 102 = 50,1 ; elle vaut 57,8. Les raies sont donc vues nettes à travers le verre, ce que l'image
  agrandie confirme. Le fondu `fadePopupsOut` commence, le verre (60 %) passe sous le seuil `ignore_alpha` du calque
  (0,58), et le flou se coupe d'un coup, comme D111 l'avait relevé pour les popovers. Le fondu continue ensuite sur un
  verre sans flou, pendant environ 200 ms.

Le défaut est donc réel mais discret : un éclat des raies du fond, une fois par fermeture, sous une bulle qui
s'efface. Sur un fond d'écran réel, il se voit peu ; Nicolas ne l'avait jamais remarqué.

## 3. Objectifs

1. Une surface surgissante non hébergée (`Overlay` de la famille `infobulle` ou `contextuel` sans `heberge`) s'ouvre
   et se ferme par la forme de son cadre, jamais par la transparence de son verre (D111).
2. Sa fermeture ne montre jamais le fond net sous un verre plein : Hyprland ne fond plus qu'une image vide.
3. Chaque famille prend la transition que la bible lui donne (annexe E, table des overlays) : `reveal` pour
   l'infobulle et pour le menu contextuel ouvert au point de clic, `overlay` pour la liste déroulante et tout
   contextuel ancré sous un élément.
4. Le mouvement est interruptible : une réouverture pendant la fermeture repart de la forme courante, sans saut.
5. Le mouvement réduit suit D115 : la forme finale d'emblée, et le cadre entier en fondu court.
6. Sobriété (D80) : la fenêtre reste construite à l'ouverture et détruite à la fermeture ; les ressorts ne tournent
   que pendant le mouvement.

## 4. Non-objectifs

- La famille `attention` (lanceur, sélecteurs, déconnexion, dialogue), qui a son propre mouvement de calque.
- Les popovers hébergés par `CadrePopovers`, dont le menu de la zone d'état.
- Les fenêtres surgissantes des applications (menus de Firefox…) : la configuration de Hyprland ne change pas, et
  leur fondu `fadePopups` reste ce qu'il est. Leur verre n'est pas flouté (`decoration.blur.popups = false`), elles
  n'ont donc pas ce défaut.
- Poser la liste déroulante sur un écran, ou ajouter des infobulles (D315).

**Anti-objectif.** Corriger le défaut en abaissant `ignore_alpha` ou en coupant `fadePopups` dans Hyprland : le
premier flouterait la marge d'ombre des fenêtres de la coque, le second changerait toutes les applications.

## 5. Approches considérées

| Approche | Ce qu'elle fait | Pour | Contre |
|---|---|---|---|
| **A. Le cadre se déploie dans la fenêtre surgissante** (retenue) | La fenêtre prend aussitôt sa taille finale ; à l'intérieur, la Surface et son ombre suivent trois ressorts (gauche, droite, hauteur), du segment de l'ancre à la forme finale, et retour. La fenêtre n'est détruite qu'une fois le cadre refermé. | Même règle que les popovers (D111) ; verre jamais estompé ; la liste déroulante en hérite ; aucun réglage de Hyprland. | La fenêtre survit à `ouvert = false` le temps de la sortie, ce que les appelants et les essais doivent admettre. |
| B. Héberger les infobulles dans le calque de leur hôte | La bulle devient un élément du calque des popovers ou de la presqu'île, comme le menu de la zone d'état. | Mouvement de l'hôte réutilisé. | Verre sur verre : la bulle posée sur un popover ne flouterait que le calque, pas le popover dessous ; ne vaut ni pour la presqu'île ni pour la liste déroulante. |
| C. Agir sur Hyprland | Couper `fadePopupsOut`, ou abaisser `ignore_alpha` des calques. | Aucun code de coque. | Voir l'anti-objectif ; la bulle resterait sans mouvement à l'ouverture. |

## 6. Conception

### 6.1 Géométrie

La fenêtre surgissante (`PopupWindow` de `fenetreContextuel`) garde sa taille et sa position actuelles : celles du
cadre ouvert, plus la marge de l'ombre de chaque côté. Elle ne change jamais de taille pendant le mouvement (surface
constante, D132 et D134). Seul change, à l'intérieur, le rectangle où sont dessinés la Surface et son ombre :

- **ouvert** : le cadre entier, du bord gauche au bord droit, hauteur pleine ;
- **fermé** (origine et retour) : un segment de hauteur nulle posé sur le bord haut du cadre, qui couvre
  horizontalement l'ancre :
  - sous une ancre, le segment de l'ancre, ramené dans les bornes du cadre ;
  - à un point de clic, un segment de largeur nulle au point de clic.

La position de l'ancre dans le repère du cadre est exacte quand la fenêtre de l'ancre est un calque : la coque place
alors elle-même le bord gauche du cadre (`gaucheCadre`, `ancrage.js`), et l'ancre se trouve à `−gaucheCadre`. Sinon,
sous une fenêtre flottante, le compositeur peut glisser la fenêtre près d'un bord sans que la coque le sache : le
segment est alors calculé comme si la fenêtre n'avait pas glissé (aligné à gauche pour un contextuel, centré pour une
infobulle). L'origine peut donc être décalée du glissement près d'un bord de l'écran ; c'est accepté et noté.

La forme pleine suit la taille implicite du cadre, connue dès la construction, que la fenêtre arrondit ensuite au pixel
entier (moins d'un demi-pixel d'écart). Le rayon des coins est plafonné à la moitié du plus petit côté, comme pour les popovers. La règle vit dans
`forme.js`, qui passe de `coque/Barre/` à `coque/Composants/` : elle sert désormais à deux composants, et la
bibliothèque ne doit pas dépendre de la barre. Sous 0,5 px de hauteur (`popover.rest_threshold_px`), le cadre n'est
pas dessiné, ni son ombre.

Le contenu reste à sa place sur l'écran : le cadre le découvre en grandissant, sans le déplacer (D111). Il n'a pas de
fondu propre.

### 6.2 Ressorts et sens

Trois `Ressort` (gauche, droite, hauteur) prennent la transition de la famille :

| Surface | Condition | Transition |
|---|---|---|
| Infobulle | `famille: "infobulle"` | `reveal` |
| Menu contextuel | `famille: "contextuel"` avec `point` | `reveal` |
| Liste déroulante, tout contextuel sous une ancre | `famille: "contextuel"` sans `point` | `overlay` |

Les trois ressorts prennent le même sens : `in` tant que l'overlay est ouvert, `out` pendant la sortie (D111, pour
que le cadre ne s'ouvre pas de travers). Le seuil de repos est `popover.rest_threshold_px`.

### 6.3 Cycle de vie

- **Ouverture** : comme aujourd'hui, `ouvert = true` active le chargeur ; la fenêtre est construite, ses ressorts
  se posent d'abord sur la forme fermée, puis visent la forme ouverte.
- **Fermeture logique** : `ouvert = false` agit comme aujourd'hui et aussitôt : `survolCadre` repasse à faux, le
  registre `Overlays` est mis à jour, `ferme()` est émis, la prise du clavier se lève. La fenêtre ne prend plus aucun
  clic (masque vide) : un clic pendant la sortie atteint ce qui est dessous.
- **Sortie** : la fenêtre reste construite, et ses ressorts visent la forme fermée. La fenêtre se déclare `vivant` à
  sa construction, ce qui garde le chargeur actif après `ouvert = false` (`enSortie` le dit) ; quand le cadre a rejoint
  la forme fermée, elle attend deux images échangées, pour que la dernière image présentée soit vide, puis repasse
  `vivant` à faux, et le chargeur la détruit. Le fondu de Hyprland ne montre alors plus rien.
- **Chargeur** : il est commandé par écriture (ouverture, puis `lacher()` à la fermeture ou à la fin de la sortie), et
  non par une liaison : sous Quickshell 0.3.2, une fenêtre dont l'incubation a commencé s'achève même si `activeAsync`
  repasse à faux dans le même tour, et restait affichée. Une fenêtre achevée après la fermeture se lâche au tour
  suivant.
- **Réouverture pendant la sortie** : la même fenêtre et le même contenu sont gardés ; les ressorts repartent vers la
  forme ouverte depuis leur position et leur vitesse courantes. La prise du clavier se rétablit par sa liaison.
- **Destruction de l'Overlay** pendant la sortie (sa cible disparaît) : la fenêtre part avec lui, comme aujourd'hui.
- **Ancre cachée** pendant la sortie : la fenêtre surgissante ne suit que la fenêtre de son ancre ; le cadre se replie
  donc comme à toute fermeture. Si la fenêtre de l'ancre se cache, la fenêtre surgissante n'est plus affichée et elle
  est lâchée aussitôt, sans attendre une image qui ne viendrait pas.

Les sorties publiques changent de sens sur un point : `chargeur.active`, `chargeur.item` et `Deroulant.liste` ne
reviennent à leur état fermé qu'à la fin de la sortie, et non plus à `ouvert = false`. Deux nouvelles sorties
publiques, `vivant` et `enSortie`, le disent aux essais.

### 6.4 Mouvement réduit (D115)

Le cadre paraît à sa forme finale (les ressorts de déplacement se posent aussitôt). Un ressort de fondu `presence`
(transition `reveal`, nature « fondu ») porte l'opacité du cadre entier, verre compris : c'est l'exception que D115
accorde, le flou étant coupé pendant ce fondu court seulement. La sortie dure le temps de ce fondu.

### 6.5 Composant `Cadre`

Le composant en ligne `Cadre` de l'Overlay, commun aux trois familles, reçoit une forme facultative : le rectangle où
sont dessinés la Surface et l'ombre, dans son propre repère. Le contenu est posé, comme aujourd'hui, au centre du
cadre entier, et vu à travers un élément découpé à cette forme. Sans forme, rien ne change : la fenêtre d'attention
garde exactement son rendu.

## 7. Essais

- **Composants** (`tests/test_coque_composants.py`, sous Wayland) : la forme part du segment de l'ancre à hauteur
  nulle et rejoint le cadre ouvert ; `ferme()` est émis aussitôt à la fermeture, mais la fenêtre ne disparaît qu'au
  repos ; une réouverture pendant la sortie garde la même fenêtre et repart sans saut ; le masque est vide pendant la
  sortie ; en mouvement réduit, la forme est finale d'emblée et le cadre suit le fondu. Les essais qui supposaient une
  destruction immédiate attendent la fin de la sortie.
- **Liste déroulante et infobulle** : leurs essais actuels passent, à l'attente de la sortie près.
- **Banc imbriqué** : la fermeture filmée ne montre plus aucune image où le fond est net sous le verre. Sous la
  forme du cadre, qui se replie sans changer d'opacité, la zone mesurée passe du verre flouté aux raies nues sans état
  intermédiaire du verre : aucune image ne dépasse la borne de mélange calculée comme au § 2.
- **Recette à l'écran** par Nicolas : la bulle « Rechercher les réseaux », en jour et en nuit ; les deux boutons de la
  proposition de teinte ; la liste déroulante sur la planche.

## 8. Laissé à l'exécution

- Le nom des propriétés internes et la répartition exacte entre `Overlay` et `Cadre`.
- La manière d'attendre la fin de la sortie dans les essais (condition sur `enSortie`, jamais une pause fixe).

## Historique des versions

| Version | Date | Changement |
|---|---|---|
| 1.1 | 2026-12-06 | Écarts de l'exécution et de la relecture finale : propriété `vivant` (tenue par la fenêtre `vive`), ancre cachée, chargeur commandé par écriture, deux images échangées avant la destruction, forme pleine à la taille implicite, ombre cachée sous le seuil (D352). |
| 1.0 | 2026-12-06 | Première écriture, après la mesure au banc imbriqué. |
