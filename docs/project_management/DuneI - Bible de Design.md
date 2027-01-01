# Bible de design — DuneI

Oct 10, 2026 · @JuneI

Document normatif. Version 0.111. Historique en fin de document.

## Comment lire ce document

**Ce document dit ce qui doit être fait, pas ce qui a été envisagé.** L'historique des arbitrages vit dans le journal de décisions ; ici, il n'y a que des règles.

**Aucune valeur ne se recopie depuis ce document.** Toutes les valeurs chiffrées viennent de `tokens.toml` et de `motion.toml`, et sont générées vers chaque cible. Les chiffres qui apparaissent ici sont là pour être compris, pas pour être saisis à la main. **Une valeur en dur dans le code est un défaut**, au même titre qu'un bogue.

**Quand une règle et une habitude s'opposent, la règle gagne.** Quand deux règles s'opposent, l'ordre des principes du chapitre 1 tranche.

## 1. Fondations

### La vision

Un système d'atelier — dense, silencieux, immédiat — qui se met au service de l'outil qu'on y installe et ne réclame l'attention que lorsqu'il a quelque chose à dire.

### Les six principes

Ils sont ordonnés. En cas de conflit, le plus haut l'emporte.

1. **La beauté est une exigence fonctionnelle.** Un système qu'on trouve beau, on en prend soin. Elle se juge sur la matière, la typographie et la précision — jamais sur l'ornement ajouté.
2. **Le spectacle a ses lieux.** Ample dans les moments sans contenu, silencieux pendant le travail.
3. **La couleur porte une information.** Elle signale un état, une sélection, un danger, une identité machine. Elle n'embellit pas.
4. **La densité est un service rendu.** Dense au travail, généreux dans la respiration.
5. **Le mouvement a une physique.** Ressorts et continuité, jamais de linéaire.
6. **Le clavier est un chemin complet**, et la fluidité prime sur l'effet — tout effet a un repli.

### Règle transversale sur la couleur

> Une couleur ne s'emploie que si elle encode une distinction que l'utilisateur doit percevoir.

## 2. Moteur de thème

### Le contrat

> **Un thème est une famille et un moment, colorés par la teinte de l'accent, son intensité et la teinte des gris (D455). Rien d'autre.**
>
> **Chaque rôle a un plancher de contraste, tenu dans chaque thème et à toutes les teintes** : un thème peut être plus contrasté que la nuit thématisée pour un rôle, jamais moins (D83).

La **famille** règle l'infusion des gris : *thématisée*, ils portent la teinte de l'accent, ou la leur quand le fond d'écran en a reçu une ; *dominante*, ils sont strictement neutres et seul l'accent garde la teinte. Le **moment** est *nuit* ou *jour* : il règle l'échelle de luminosité. Trois thèmes sont précalculés : thématisée nuit, dominante nuit et dominante jour. Le jour thématisé est retiré jusqu'au lot 4 (D102) : une demande qui le nomme garde le jour et applique la dominante. Un couple retiré se déclare dans `theme.exclus` de `tokens.toml` ; l'utilisateur en choisit un (commande `dunei-theme`), la teinte de l'accent, son intensité et la teinte des gris restant ses trois seules valeurs réglables.

Sont **invariants par construction** : l'espacement, les rayons, la typographie, les durées et courbes, la densité, les couleurs sémantiques de la famille et de la teinte (elles ne dépendent que du moment). L'échelle de luminosité est fixe **à l'intérieur d'un moment** : le choix de la famille ne la fait jamais bouger, et ne peut donc jamais faire tomber un contraste. Aucun de ces invariants ne prend le fond d'écran en paramètre.

### L'échelle de luminosité

Douze échelons fixes en OKLCH, **deux échelles, une par moment**. Dans un moment, la luminosité ne bouge jamais ; seuls la teinte et le chroma varient.

C'est ce qui garantit le contraste par construction : si le texte est à l'échelon 10 sur un fond à l'échelon 2, le rapport est identique quelle que soit la teinte. Trente teintes, aucun audit d'accessibilité à refaire. D'un moment à l'autre, un contraste strictement égal est impossible (les surfaces de jour sont bien plus étalées en Lc que celles de nuit) : d'où les planchers par rôle, mesurés sur la nuit thématisée et contrôlés dans les quatre thèmes.

L'échelle de **nuit** (ci-dessous) est celle de la famille thématisée ; la dominante de nuit descend ses échelons 0 à 4 de 0,03.

| Échelon | L | Rôle |
| --- | --- | --- |
| 0 | 0,14 | `surface-base` — bureau |
| 1 | 0,18 | `surface-window` |
| 2 | 0,22 | `surface-panel` |
| 3 | 0,26 | `surface-raised` |
| 4 | 0,31 | `border-subtle` |
| 5 | 0,37 | `border-default` |
| 6 | 0,44 | `border-strong` |
| 7 | 0,53 | `text-disabled` |
| 8 | 0,63 | `text-tertiary` |
| 9 | 0,73 | `text-secondary` |
| 10 | 0,935 | `text-primary` |
| 11 | 0,97 | `text-emphasis` |

Chroma des neutres de la nuit thématisée : 0,014 (0,020 avant L2-40, jugé trop infusé à l'écran), majoré de 40 % sous L 0,45 — la perception du chroma s'affaiblit en basse lumière. Plafond de gamut : 0,16.

**L'échelle de jour.** En clair, l'élévation monte vers le blanc : la fenêtre est grise, les contrôles et les surfaces surélevées sont blancs, et l'ombre porte le relief. Elle a deux variantes (D83, D84) :

| Échelon | Rôle | Jour, dominante | Jour, thématisée |
| --- | --- | --- | --- |
| 0 | `surface-base` | 0,925 | 0,79 |
| 1 | `surface-window` | 0,968 | 0,82 |
| 2 | `surface-panel` | 0,98 | 0,845 |
| 3 | `surface-raised` | 1,000 | 0,88 |
| 4 | `border-subtle` | 0,89 | 0,75 |
| 5 | `border-default` | 0,85 | 0,70 |
| 6 | `border-strong` | 0,76 | 0,60 |
| 7 | `text-disabled` | 0,68 | 0,52 |
| 8 | `text-tertiary` | 0,60 | 0,44 |
| 9 | `text-secondary` | 0,50 | 0,36 |
| 10 | `text-primary` | 0,25 | 0,13 |
| 11 | `text-emphasis` | 0,18 | 0,07 |

Le jour dominant a des gris strictement neutres et un E3 blanc pur.

**Le rabattement dans le gamut sRGB se fait échelon par échelon, en préservant la teinte.** Sans cette précaution, la majoration en basse lumière peut décaler la teinte au rabattement.

### L'accent existe en deux versions

- **Remplissage** — sélection, bouton primaire. Échelon 7, chroma 0,15.
- **Autonome** — texte accentué, liens. Échelon 9. Posé sur fond sombre, il doit être bien plus clair, sinon illisible.

**Les liens, en accent autonome, sont un signal court** (Lc 51–57) : ils ne portent jamais de lecture continue, qui reste en `text-primary`.

**Le texte posé sur l'accent de remplissage est quasi blanc** (L 0,99, chroma minimal). Aucun texte sombre n'atteint le plancher de contraste sur un remplissage à l'échelon 7 : Lc 27 mesuré, contre 78–80 en clair.

**L'accent sort du gamut sRGB pour environ la moitié des teintes** à chroma 0,15 : il est rabattu en réduisant le seul chroma, la teinte ne bouge jamais.

Confondre les deux est l'erreur la plus fréquente.

### Le fond d'écran est une entrée

**Le fond d'écran est une entrée qui influe dynamiquement sur la coloration.** N'importe quelle image est acceptée : le moteur en extrait une teinte et régénère tout le reste.

**État actuel :** l'image s'affiche dans un calque de la coque, choisi par `dunei-fond` (D121), et passe à travers le verre. Elle fixe le texte de la barre, blanc ou noir : celui des deux qui a le meilleur contraste APCA sur la couleur moyenne de la bande qu'elle recouvre (D122, D459), sauf choix contraire de JuneI pour ce fond. Depuis L2-26, le démon de thème applique l'extraction décrite ici : un fond inconnu fait **proposer** sa teinte (D262), et les trois réglages retenus, accent, intensité et gris, restent liés à ce fond (D455), qu'une image renommée ou déplacée garde puisque la clé est l'empreinte de son contenu.

Cinq règles rendent cette extraction robuste, quelle que soit l'image fournie :

- Ne jamais prendre la couleur dominante — c'est presque toujours un gris ou un ciel délavé. Pondérer le chroma par la surface occupée, pénaliser les luminosités extrêmes.
- Ignorer les pixels quasi neutres, sous 0,03 de chroma.
- Image achromatique → repli sur une teinte définie et choix laisse a l'utilisateur. **Jamais de teinte tirée au hasard sur du bruit.**
- Quantifier la teinte par pas de 5°. Sinon deux images presque identiques produisent des thèmes visiblement différents, et le système paraît instable.
- **Ne garder que la teinte.** Luminosité et chroma sont imposés par l'échelle.

Le thème n'est pas mis en cache : le recalculer et l'envoyer aux applications prend environ une demi-seconde (D464).

Tous les paramètres de l'extraction (seuil de quasi-neutre, pas de quantification, pénalité des extrêmes…) vivent dans la section `[extraction]` de `tokens.toml`. L'extracteur sort une teinte et un état : **une image achromatique est signalée, jamais tranchée** — la teinte de repli est proposée et le choix revient à l'utilisateur, via le panneau de thème (`extract_hue.py --json`, code de retour 3).

### Le passage entre le jour et la nuit

**Il se fait d'un seul geste, sur tout l'écran** (D386). L'appui fige chaque écran et le thème bascule dessous ;
pendant le chargement, la crête se forme en anneau autour du glyphe jour/nuit et respire, pour que l'appui ait une
réponse immédiate ; puis l'onde part de cet anneau et efface l'image figée une fois toutes les applications rechargées : aucune ne change de
couleur sous les yeux. La crête soulève l'ancienne image et porte une frange à l'accent du thème d'arrivée ; derrière
le front, l'écran paraît net. Sous mouvement réduit, l'image s'efface par un fondu de 100 ms. Les changements de
famille et de teinte glissent par ressort, sans vague (D268).

### Le panneau de thème

**L'extraction automatique est le comportement par défaut, pas une contrainte.** L'utilisateur doit pouvoir reprendre la main sans jamais ouvrir un fichier de configuration.

Le panneau est la carte « Fond d'écran » de la page « Apparence » (L4-11, D457) : ce qu'on y règle appartient à l'image affichée, et la disposition le dit sans texte. Il expose **exactement les trois variables du contrat** et rien d'autre. Ce n'est pas une simplification de l'interface : c'est tout ce qu'un thème contient. Un sélecteur de couleur libre serait une régression, puisqu'il permettrait de casser les garanties de contraste que l'échelle de luminosité assure par construction.

| Contrôle | Effet |
| --- | --- |
| Choisir… | Change l'image, et rend les trois réglages qu'elle a retenus. |
| Accent | La pastille de l'image rend la teinte extraite ; dix teintes toujours visibles, et la grille des 72, par pas de 5°, sous le chevron. |
| Intensité | Sourde (chroma × 0,45), Douce (× 0,72) ou Vive (× 1). N'agit que sur l'accent. |
| Gris de la nuit | « = » : ils suivent l'accent ; sinon, leur propre teinte. Repliés quand la nuit n'est pas thématisée. |
| Texte de la barre | Auto, Blanc ou Noir. Hors du contrat de thème : ce choix dépend de l'image seule (D459). |

**La valeur choisie est écrite dans la surcharge, jamais dans la source.** `tokens.toml` reste le fichier des invariants ; la surcharge (`theme.json`, et `teintes.json` pour la mémoire de chaque fond) ne contient que ces trois réglages. C'est ce qui permet de mettre à jour le système sans perdre son thème.

**Une pastille montre une couleur des jetons, jamais une couleur calculée par la coque.** Les gris, trop peu colorés pour se distinguer en pastille, sont montrés par l'accent sourd de la nuit.

**wal fait le regroupement de couleurs, nous faisons la normalisation.** On lui prend la teinte, et rien d'autre : sa palette de seize couleurs porte ses propres luminosités, en conflit frontal avec notre contrat de thème. La palette catégorielle régénérée par décalages fixes produit des teintes franches qui n'existent pas forcément dans l'image, et c'est ce qui garde le code lisible même sur une image à dominante unique.

### Palette catégorielle

Utiliser des teintes fournies par les extracteurs de couleurs implémentés (wal).

Usages autorisés : bureaux virtuels, étiquettes, coloration syntaxique, séries de données, types de périphériques, vignettes des pages de Paramètres.

**Une teinte par page de Paramètres (D362).** La palette compte sept teintes, décalées de l'accent par `categorical.hue_offsets` de `tokens.toml` : Notifications, VPN, Filaire, Wi-Fi, Écran, Son (la sixième, à −30°, entre Notifications et Écran) et Apparence (la septième, à −90°, après Écran). Chaque page de Paramètres porte une teinte catégorielle qui lui est propre ; une page nouvelle reçoit une teinte nouvelle, à au moins 30° de toutes les autres (`categorical.min_angular_separation`). **Les pages d'un même groupe ont des teintes voisines sur le cercle** (D399) : Système va de l'orange au mauve, Réseau du jaune au cyan, dans l'ordre de la barre latérale. La palette se lit par indice : ajouter une teinte à la fin ne décale aucune des précédentes.

### Invariants — ce qui ne recolore jamais

- Couleurs sémantiques : erreur, avertissement, succès. Leur luminosité dépend du moment (plus basse au jour, fixée par les planchers), jamais de la famille ni de la teinte. **Elles ne servent jamais de fond à du texte** — texte, bordure, icône seulement : aucun texte n'atteint le plancher sur `warning`, `success` ou `info` (Lc 59 au mieux). Une action destructrice s'écrit en texte et bordure `error` sur une surface neutre. **Hors plafond de chroma** : leur valeur est écrite telle quelle, et seulement rabattue dans le gamut à la conversion, à teinte préservée.
- Bleu d'information — teinte bloquée, et distinction renforcée par la forme, à cause de la collision avec un thème bleu.
- Zones de jugement colorimétrique : pourtour de canevas, aperçu vidéo. **Neutre pur obligatoire** — un gris teinté fausse la perception des couleurs de l'utilisateur. Exception voulue par JuneI (D438) : la visionneuse d'images garde le fond du thème actif, et passe au noir en plein écran.
- Indicateurs critiques : batterie faible, enregistrement, chiffrement, connexion non sécurisée.
- Icônes d'applications et marques tierces.

### Contraste

**Validation en APCA, pas en WCAG 2.** WCAG 2 devient peu fiable dès que la couleur la plus claire est plus sombre qu'un gris moyen — donc inutilisable comme seul juge en mode sombre.

- Cible pour le corps de texte : **Lc 90**.
- Plancher de rejet : **Lc 75**.
- Au-dessus de la cible et du plancher, **chaque rôle a son plancher propre** (D83) : le plus petit Lc que tient la nuit thématisée sur ses fonds de référence, tenu dans chaque thème et aux quatre teintes de référence (0, 55, 200, 265).
- **Le plancher est garanti pour toutes les teintes** (D456, qui révise D263). Les 72 accents, les 72 teintes de gris et les trois intensités peuvent se combiner librement ; `make check` mesure toutes les combinaisons, dans chaque thème, et échoue à la première faute. Quatre planchers ont baissé d'un à deux points pour cela : `text-emphasis` et `knob-off` à 97, `on-accent-muted` à 78, `knob-accent` à 71. L'ordre des rôles est contrôlé : chaque texte plus contrasté que le précédent, tout texte plus contrasté que toute bordure.
- **Dérogation, bornée : l'état inactif au jour** (D83). Le texte sur-accent posé sur l'accent muet de la sélection inactive (luminosité 0,78, validée à l'écran par JuneI) ne tient que Lc 41 au jour, et 40 à certains réglages : un état inactif, volontairement atténué, hors du corps de texte. Elle est bornée par le plancher `on-accent-muted` de ce moment (40), contre 78 la nuit.
- WCAG 2 conservé comme filet réglementaire, jamais comme critère de conception.

## 3. Dimensions

**Base 4 px.** Échelle d'espacement : 4 · 8 · 12 · 16 · 24 · 32 · 48 · 64. Rien en dehors.

### Échelle et pixels

Les tokens s'écrivent **toujours en pixels logiques à 100 %**. Le facteur d'échelle est une propriété de chaque écran, jamais un token.

- Cible de conception : **113 points par pouce logiques** — soit la densité divisée par le facteur. Chaque machine choisit le facteur qui l'en rapproche.
- Facteurs pris en charge : 1 · 1,25 · 1,5 · 2. **Un multiple de 4 tombe sur un pixel entier pour tous les quatre** — c'est la vraie raison de la base à 4 px.
- **Les lignes d'un pixel sont tracées en pixels physiques**, sans mise à l'échelle. C'est le liseré qui porte toute la séparation d'élévation ; flou, il salit le système entier.
- Les **rayons sont exemptés** : une courbe est lissée de toute façon.

### Densité

|  | Confortable | Compact |
| --- | --- | --- |
| Hauteur de contrôle | 28 | 24 |
| Ligne de liste | 24 | 20 |
| Gouttière et marge de tuilage | 8 | 4 |

Un multiplicateur unique bascule l'ensemble. Aucun composant ne connaît la densité.

### Rayons

Fenêtre 12 · panneau 10 · contrôle 6 · minuscule 4 · plein écran 0.

**Règle d'imbrication :** `rayon_interne = max(0, rayon_externe − padding)`.

### Longueur de ligne

Dans toute zone de lecture continue : **78 caractères maximum**. C'est la seule règle qui limite volontairement l'usage de l'espace disponible.

## 4. Typographie

**Trois familles, trois rôles.**

- **Interface** — Source Sans 3 variable. Tout le shell, sans exception.
- **Données littérales** — Source Code Pro, version statique patchée Nerd Font Mono pour terminal et barre d'état. La version variable n'existe pas patchée (D23).
- **Affichage** — Fraunces, variable, réservée à l'affichage monumental : l'horloge du verrou (700 px). Axes `wght` 300, `SOFT` 100, `opsz` 144, interlettrage -24 px, jetons du chapitre `[verrou]` ; la police est livrée dans le dépôt avec sa licence OFL et posée par `make install` (D239). La troisième famille est réservée à ce rôle : aucun autre texte ne la prend, tout le reste reste en Source Sans 3.

**Quand employer le monospace :** pour tout ce que l'utilisateur pourrait copier, comparer caractère par caractère, ou dont l'alignement porte du sens. Chemins, adresses IP et MAC, empreintes, journaux, identifiants de périphériques, hexadécimal, code. **Rien d'autre** — un nom de fichier dans un explorateur n'est pas du monospace.

**Échelle :** 11 · 12 · 13 · 15 · 18 · 22 · 28. Corps à 13. Interligne 1,45 sur le corps, 1,2 sur les titres.

**Graisses : 400 et 550.** Aucun composant ne dépend d'une valeur intermédiaire — le design se conçoit comme s'il n'existait que ces deux-là, la régulière et l'accentuée. La police étant variable, elles s'affinent sur le shell réel sans réinstallation : l'accentuée, d'abord à 500, a été portée à 550 après jugement à l'écran (D23). **Jamais 700** : le 700 alourdit une interface dense. Le monospace, statique, rend 550 en 600.

**Chiffres tabulaires obligatoires** partout où des nombres s'alignent en colonne.

**Noms canoniques dans les tokens.** Les polices s'installent sous d'autres noms que ceux communiqués par les fondeurs ; l'indirection se fait une seule fois, dans `fonts.conf`, généré depuis les familles installées déclarées dans `tokens.toml` (D22). Une feuille de style qui demande un nom introuvable retombe **silencieusement** sur la police système, sans aucun message d'erreur.

**Chaîne de repli** à déclarer, faute de quoi carrés vides à la première ouverture d'un fichier en japonais.

**Le texte de la coque est anticrénelé en niveaux de gris.** L'anticrénelage sous-pixel suppose un fond opaque ; sur une fenêtre translucide, il produit des franges bleues et orange qui donnent au texte un faux relief. Chaque coque Quickshell le force donc en niveaux de gris pour elle seule, par la directive `//@ pragma Env QSG_DISTANCEFIELD_ANTIALIASING=gray` en tête de son `shell.qml` ; les applications n'en sont pas touchées (D85).

## 5. Matière et élévation

En mode sombre, **la profondeur se lit par la luminosité, pas par l'ombre.** Sur un fond à 0,14, une ombre portée est presque invisible. L'ombre change donc de rôle : elle ne dit plus la hauteur, elle sépare ce qui flotte réellement de ce qui est posé.

| Niveau | Emploi | Sheen | Liseré | Ombre |
| --- | --- | --- | --- | --- |
| E0 | Bureau | non | non | non |
| E1 | Fenêtre tuilée, zone de contenu | non | non | **focus seul** (D374) |
| E2 | Barres, panneaux, en-têtes | oui | oui | non |
| E3 | Menus, popovers, dialogues, overlays | oui | oui | oui |

- **`field` s'enfonce** sous son conteneur, à E0 dans un panneau à E2. Ce qui reçoit du contenu se creuse ; ce qui flotte s'élève. Un champ plus clair que son panneau donne une impression de bricolage sans qu'on sache dire pourquoi. **Cette règle vaut pour les fonds sombres.**
- **En mode clair, le champ est clair et creusé par une ombre interne** : il prend l'échelon 3 et s'enfonce par une ombre intérieure (`inset_shadow_opacity`, profondeur `material.insetDepth`), à la manière de macOS. Sur un fond clair, un champ plus sombre que son conteneur paraît sale ; c'est l'ombre, non la luminosité, qui dit le creux. La nuit, le champ garde aussi son ombre interne, en plus de sa luminosité plus basse (D87).
- **Une piste n'est pas un champ, le jour.** La barre d'une jauge, comme le rail d'une barre d'onglets, prend le jour le remplissage translucide des pistes (`control-off`) et non le fond `field` : posée sur une carte blanche, une barre à l'échelon 3 disparaissait. La nuit, elle garde le creux de `field`. Les champs de saisie restent clairs et creusés (D368).
- **En couche 1, une ombre ne dit que le focus** (D374). La tuile active porte l'ombre des fenêtres, les autres tuiles la même ombre en léger. Ailleurs, voir une ombre doit signifier que l'élément flotte réellement.
- **Au jour, l'ombre porte le relief** : la profondeur monte vers le blanc, sheen et liseré n'ont pas de sens sur du blanc et sont nuls, E2 et E3 portent une ombre (D83).
- **Jamais de cinquième niveau.** Si un assemblage en réclame un, c'est la hiérarchie qui est trop profonde, pas l'échelle qui est trop courte.

### Les trois tokens de matière

Ils agissent ensemble ; isolément, aucun ne fait grand-chose.

- **`surface-sheen`** — dégradé vertical de +0,020 L, haut vers bas.
- **`surface-edge-light`** — 1 px blanc à 8 % sur l'arête supérieure. **C'est lui qui fait le plus de travail.** Sans lui, les quatre niveaux se confondent en une bouillie ; avec lui, chaque plan a une arête.
- **`surface-edge-shadow`** — 1 px noir à 12 % sur l'arête inférieure.

**Deux restrictions :**

- Le sheen est réservé au **chrome court, moins de 80 px de hauteur**. Au-delà, le banding devient visible en 8 bits. Les grandes zones de contenu restent plates.
- **Dithering par bruit obligatoire** sur tout dégradé de sheen. 0,020 L sur fond sombre en 8 bits est précisément la zone de banding.

**La matière est tracée par un shader**, jamais par des rectangles empilés ni par les dégradés natifs de QML, qui ne savent pas tramer. Un seul shader, le matériau, peint en une passe le fond, le sheen tramé par bruit IGN, les coins et les deux liserés, calculés sur les pixels physiques : un liseré fait exactement un pixel physique, quel que soit le facteur d'échelle. Le même shader peint le creux du champ. Les ombres portées sont des ombres analytiques (`RectangularShadow`), sans couche hors écran (D85).

**Aucune texture visible.** Ni grain, ni sable, ni pierre : la matière naît de la hiérarchie des couleurs, des liserés, des ombres et du flou. Le bruit du tramage existe, mais il est invisible et ne sert qu'à effacer le banding. Un effet de flou n'est pas du bruit (D86).

### Le verre de la coque

**Les surfaces E3 de la coque (popovers, menus) sont en verre dépoli le jour comme la nuit, à 60 % ; les surfaces E2 le sont le jour seulement** (D85, D103). **La presqu'île a son propre verre** (`glass.presquile`), à 82 % le jour et 60 % la nuit : à 60 %, le jour, elle prenait trop la couleur du fond d'écran (D137). **La colonne d'une fenêtre de réglages** a aussi le sien (`glass.sidebar`) : verre à 90 % le jour, opaque la nuit (D136). Le verre allège la surface et la rattache au bureau ; un popover se lit comme une feuille posée, non comme une plaque.

- **La translucidité appartient à la fenêtre de coque, pas au niveau.** Seul le compositeur floute ce qu'il y a derrière une surface Wayland : seuls les panneaux, les overlays de la coque (les popovers de la barre compris), la colonne des fenêtres de réglages de la coque, dont le fond est transparent (D136), et la fenêtre d'attention peuvent être de verre ; la barre système, elle, est transparente et n'a pas de matière (D89). Un en-tête E2 dessiné à l'intérieur d'une fenêtre opaque reste opaque. Les fenêtres d'applications (E1) restent opaques.
- **Le verre est teinté par le thème** : la couleur de l'échelon domine (0,85 en E2 le jour, 0,60 en E3), le bureau transparaît, flouté. Sans cette teinte, le verre prend la couleur délavée du fond d'écran et jure avec les fenêtres.
- **La nuit, E2 reste opaque** et garde son sheen et ses liserés. **E3 n'a ni sheen ni liseré, à aucun moment** : sur le verre, le liseré clair du haut se lisait comme un éclat parasite (D103). Le jour, ni sheen ni liseré, une ombre en E2 et E3.
- **L'ombre s'arrête au bord de la surface.** Sous un verre, une ombre portée dessinée sous toute la surface transparaît et l'assombrit : elle est évidée sous la forme et ne se voit qu'au dehors (D103).
- **Un filet sur le verre est translucide** : rôle `material.glassLine`, la couleur de `text-primary` à 12 %. Un gris opaque se lit en blanc sur un verre posé devant un fond sombre, ou disparaît sur un fond clair ; le filet translucide fonce ou éclaircit ce qu'il y a dessous, quel que soit le fond (D103). Les textes d'appoint posés sur le verre montent d'un ton (`text-secondary` plutôt que `text-tertiary`), car le verre les pâlit.
- **Rien d'opaque ne se pose sur le verre au repos.** Une rangée de menu au repos — ni survolée, ni pressée, ni sélectionnée, désactivée comprise — est transparente ; sinon chaque rangée forme une plaque distincte sur le fond translucide.
- Le verre dépoli n'est pas le « flou » des overlays d'attention : celui-là floute tout l'écran derrière un voile, celui-ci ne touche que le fond de la surface qui le porte.

## 6. Mouvement

**Vocabulaire fermé de sept transitions.** Aucun composant ne décrit sa propre animation : il déclare laquelle il utilise. **Inventer une durée est une faute, pas une improvisation.**

| Transition | Emploi |
| --- | --- |
| `state` | Changement d'état sur place — survol, focus, pression, sélection |
| `reveal` | Apparition d'éléments dans le flux |
| `overlay` | Entrée d'une surface de couche 3 |
| `window` | Ouverture et fermeture de fenêtre |
| `reflow` | Réagencement du tuilage |
| `spectacle` | Moments sans contenu ; le verrouillage, de la chute du bloc à sa remontée, par un seul dessinateur, sans couture entre les deux (D236) ; les ondes du halo du pointeur (D375) ; la vague jour/nuit (D386) |
| `navigate` | Changement de bureau : la vue glisse d'un bureau à l'autre ; glissement de la bande de la galerie. Ressort posé, environ 0,35 s, sans rebond (D130) |

### Trois règles transversales

- L'animation **part de l'endroit où l'action a eu lieu**.
- Un élément qui persiste **ne disparaît jamais brutalement**.
- **Toute animation est interruptible** et repart de son état courant. Jamais de file d'attente. C'est ce qui sépare un système nerveux d'un système qui traîne.

### Règles de valeur

- **La sortie vaut environ 70 % de l'entrée.** Un élément qui s'en va n'a plus besoin d'être suivi du regard.
- **`window` est la seule transition à dépassement autorisé.** Si tout dépasse, le système paraît mou et enfantin.
- **`reflow` et `navigate` sont symétriques** — rien n'entre, rien ne sort : l'espace se redistribue, ou la vue se déplace.
- Le décalage de `reveal` est plafonné à cinq éléments. Au-delà, le dernier arrive trop tard et le système paraît lent.
- **Aucune animation linéaire, nulle part.**
- **Une seule courbe à durée fixe, et seulement pour `spectacle`** (D386). Tout le reste est ressort. La vague jour/nuit
  suit 1 000 ms sur `cubic-bezier(.54, 0, .34, .99)`, départ lent et arrivée amortie, table `[vague]` de `motion.toml` ;
  `generate_motion.py` refuse une courbe linéaire et toute courbe à durée fixe hors de `spectacle`.

### Fenêtres

- **Le flou suit l'opacité de la fenêtre.** Le thème pose `decoration.blur.ignore_opacity = false` : pendant un fondu, le flou d'arrière-plan paraît et s'efface avec la fenêtre, jamais avant elle ni après elle (D171). Aucune règle ne rend une fenêtre translucide par l'opacité du compositeur : le verre de la coque passe par l'alpha de ses propres surfaces.
- **Le fondu d'entrée est court.** Une fenêtre qui s'ouvre se déplace au ressort `window`, mais son opacité monte au ressort `state`, stabilisé en une centaine de millisecondes : elle est opaque, et son verre flouté, dès les premières images. Sans cela, le fond reste lisible à travers une surface en verre pendant toute l'ouverture, puis se floute d'un coup. Le fondu de sortie garde le ressort `window` (D175).
- **La fenêtre Paramètres entre par le bas de l'écran et sort sur place.** Elle monte depuis le bord bas au ressort `window` ; à la fermeture, elle disparaît là où elle est, en fondu et en léger retrait, comme les autres fenêtres. Une sortie vers le bas se lirait comme une fenêtre réduite dans une barre des tâches (D172, D173).
- **Une fenêtre ouverte depuis un popover attend son repli.** Le popover se replie d'abord, puis la fenêtre entre : deux mouvements lourds ne se jouent jamais en même temps, sans quoi l'un et l'autre saccadent (D174).

### Popovers de la barre

- **Le verre ne s'estompe jamais.** Le calque coupe son flou sous `ignore_alpha` (0,58) et le verre est à 60 % : dès 3 % de transparence en plus, le flou disparaît d'un coup. Un popover ne change donc jamais l'opacité de son verre pendant un mouvement normal : c'est sa forme qui bouge. **La seule exception est le fondu court du mouvement réduit** (ci-dessous).
- **Un passage est une transformation de la même surface.** D'un popover à l'autre, le cadre ne se ferme pas : il se déforme vers la forme du nouveau, ses trois bords (gauche, droit, hauteur) au même ressort, `overlay`. Le contenu reste fixe sur l'écran, le cadre le découvre ; le nouveau contenu paraît quand le cadre a fait 65 % de son trajet, et le disque de l'en-tête ne s'éteint jamais.
- **Une seule fenêtre.** Les popovers exclusifs d'une barre se partagent une fenêtre de calque permanente, par écran, au namespace `dunei-popovers`, à la règle de flou des autres calques ; elle mesure une ligne au repos et laisse tout passer sans popover ouvert (D109, D110).
- **Table `[popover]` de `motion.toml`.** `icon_travel_px` (descente de l'icône, 3 px), `rest_threshold_px` (écart sous lequel un bord se pose, 0,5 px) et `passage_content_at` (part du trajet à franchir avant le nouveau contenu, 0,65). Aucune de ces valeurs ne s'écrit ailleurs (D112).
- **Le popover de la zone d'état est celui d'une icône tierce (D307, D311, D312).** Il s'ouvre sous l'icône, au clic gauche ou droit, et part de l'icône qui le porte : passer d'une application à l'autre est la transformation du cadre, et le cadre suit son icône quand une arrivée ou un départ la décale. L'en-tête montre l'icône de l'application (20 px, intacte, avec son ombre) et son nom en graisse moyenne ; au niveau d'un sous-menu, il devient « ‹ » suivi du libellé parent et ramène en arrière. Les sous-menus s'empilent dans le même cadre, la page glissant au ressort `navigate` (fondu court en mouvement réduit), et le cadre garde sa largeur. Les lignes sont celles de la `Liste`, hautes de 28 px, au curseur d'accent unique ; une ligne désactivée est grisée et ne prend jamais le curseur ; un menu sans action montre une ligne grisée « Aucune action ».

### Presqu'île

- **Un changement de module se fait en trois temps qui se chevauchent** (D124). L'ancien contenu s'efface en fondu (`reveal`) ; dès que son opacité passe sous `presquile.sortie` (0,50), la forme s'étire vers la taille du nouveau module (`window`) pendant que l'ancien finit son fondu, centré et contenu dans la forme, à la même vitesse ; le nouveau contenu apparaît en fondu quand la forme n'a plus que la part `presquile.entree` (0,10) de son trajet à parcourir. Le retour se déroule de la même façon. Un changement demandé en cours de route repart de l'état courant, sans saut.
- **La forme bouge, la surface ne bouge pas.** La fenêtre de la presqu'île couvre toute la largeur de l'écran et a une hauteur constante, celle du plus grand module (`reserve`, mesurée sur la galerie au démarrage) : elle ne change jamais de taille, ni à l'ouverture ni à la fermeture, car chaque changement fait étirer l'ancien tampon par le compositeur (rebond de l'encoche, première ouverture lente). Seule l'encoche, centrée dedans, change de taille ; le reste de la surface est transparent et laisse passer les clics (D125, D132).
- **L'ancien contenu s'efface sur place.** Pendant sa sortie, un module garde sa position verticale ; la forme qui s'étire ou se rétracte le découpe, sans qu'il suive son mouvement (D133).
- **Elle glisse hors du bord haut et y rentre** (D220). L'encoche descend au démarrage, une fois le thème prêt et après `presquile.apparition` (250 ms), et à la sortie d'un vrai plein écran ; elle remonte à l'entrée, au ressort `overlay`, celui du fondu des calques de Hyprland. Une interruption repart de la position courante. En mouvement réduit, un fondu remplace le déplacement. Repliée, elle ne prend aucun clic. La barre garde le fondu de Hyprland.
- **La galerie** (L2-60). La bande glisse au ressort `navigate` ; échelle et voile passent d'une vignette à l'autre au ressort `state`. À la validation, les autres vignettes s'effacent en fondu, la choisie reste seule 200 ms (`galerie.tenue`), puis la presqu'île se rétracte ; la montée du fond (`spectacle`) part dès la validation (D131).
- **Le sélecteur d'émojis** (L2-72, D402, D406). Une bande compacte, à la hauteur de la galerie et de 720 px de large. En haut, le champ de recherche, le nom de l'émoji sous le curseur en `textPrimary` suivi de ses mots-clés en `textSecondary` (à défaut, le nom de la catégorie, ou « Aucun émoji » en `textSecondary`), puis les glyphes des catégories, « Récents » compris : Phosphor en bold, celui de la catégorie sous le curseur en `textPrimary`, les autres en `textTertiary`, sans soulignement ; seul le survol les passe à l'accent. Dessous, une seule rangée qui défile au ressort `navigate`. L'émoji sous le curseur grandit à 1,15 au ressort `state`, sans plaque derrière lui ; l'accent n'est que sur le curseur de texte du champ et sur ce glyphe survolé. Un seul curseur, mené par le clavier, la molette ou un vrai mouvement du pointeur. À la validation, le contenu s'efface en fondu et le module se replie, en largeur et en hauteur, sur « émoji Copié ✓ », qui reste 800 ms avant que la presqu'île se rétracte. Sous mouvement réduit, des fondus remplacent les déplacements, l'agrandi et le repli.


### Mouvement réduit

Suppression des déplacements et changements d'échelle, **conservation d'un fondu court**. Une apparition sans aucune transition est plus désorientante, pour une personne sensible au mouvement, qu'un fondu de 100 ms.

Pour un popover de la barre, le cadre paraît à sa forme finale et s'efface ou apparaît par ce fondu : le flou est alors coupé pendant ces 100 ms, **seule exception à la règle du verre jamais estompé**. L'icône ne descend pas ; la couleur d'état reste animée.

Une surface qui se ferme termine sa sortie dans le mode où elle a commencé, même si la préférence change pendant ce temps (D354). Dans une liste, une ligne qui sort fond d'abord, puis sa place se libère d'un coup ; une ligne qui entre prend sa place d'un coup, puis apparaît en fondu (D355).

Les valeurs vivent dans `motion.toml` ; `generate_motion.py` refuse toute infraction à ces règles.

## 7. Composants

**Sept primitives** : `surface` · `interactive` · `text` · `icon` · `field` · `row` · `overlay`. Tout le reste est un assemblage.

### Les six états

Ils ne sont **pas exclusifs** : une rangée peut être sélectionnée, survolée et avoir le focus. Ils sont donc définis comme des **transformations composables**, appliquées dans un ordre fixe :

> base → sélection → survol → pression → focus → désactivé

| État | Transformation |
| --- | --- |
| **Survol** | Surface +0,04 L. Rien ne bouge, rien ne change de taille. Le survol est un signal, pas un événement. |
| **Pressé** | Surface **sous** sa valeur de repos — c'est ce qui donne l'enfoncement. Aucun déplacement, aucune réduction d'échelle. |
| **Focus** | **La plaque d'accent du curseur, comme au survol** (L2-73, D197) : un focus venu du clavier pose le curseur de la vue sur l'élément, qui reçoit la même plaque qu'à la souris ; un clic ne le montre jamais à part. **Aucun anneau ni contour de focus orange** : l'anneau de 2 px (D81) et le contour intérieur des rangées (D82) sont retirés. **Aucune plaque sur un champ** : le curseur qui clignote dit où est le focus, et sa rangée, s'il en a une, porte la plaque. **Dans un menu**, la rangée courante suit le survol et se lit par sa plaque, comme sur macOS (D88). |
| **Sélectionné actif** | Fond d'accent, texte sur-accent, **icône en variante pleine**. |
| **Sélectionné inactif** | Fond neutre, sans accent. Indispensable en tuilage : sans lui, cinq panneaux affichent cinq accents et plus rien n'indique où l'on tape. |
| **Désactivé** | Chroma fortement réduit, luminosité rapprochée du fond, ombre supprimée. |

### L'accent de sélection suit le curseur

Règle de toute la coque, née du lanceur (D191) : **l'accent de sélection n'appartient qu'à l'élément sous le curseur**, et **une vue montre le curseur d'une seule façon**. Deux éléments de même nature (médaillons et puces, par exemple) se marquent pareil ; un bouton qui ne porte pas le curseur reste neutre, et la ligne retenue quand le curseur est ailleurs (dans un aperçu, dans un autre panneau) se montre en fond neutre, comme le « sélectionné inactif ». Les **indicateurs** ne sont pas des sélections et gardent leur accent : point d'une application dont une fenêtre est ouverte, lettres trouvées par une recherche. Le rouge de confirmation d'une action destructrice reste. Les plaques de sélection n'ont pas d'ombre (D195).

**Application à toute la coque (L2-73, D197 à D199).**

- **Un seul curseur par vue.** Une vue est une fenêtre (barre latérale comprise) ou un popover entier. Elle porte un arbitre, `VueCurseur`, posé sur sa racine (`dnVue`) et retrouvé par remontée : il retient l'unique porteur du curseur, et le dernier mouvement, souris ou clavier, l'emporte. Le survol déplace donc le curseur, et Entrée agit sur l'élément survolé. Au lanceur, seul un mouvement réel de la souris le déplace, jamais une ligne qui change sous un pointeur immobile (D461). Exception : une `Liste` qui retrouve le focus clavier après un survol ne reprend pas le curseur d'elle-même, la marque y reparaît à la touche suivante.
- **Une seule marque : la plaque (devenue neutre, P2, D317).** Les lignes qui suivent décrivent L2-73 ; là où elles parlent d'aplat d'accent ou d'inversion, la règle P2 de la section « Clavier » les remplace. Aplat `color.accent`, texte et icône en `onAccent`, icône en variante pleine, sans ombre (D195) ; dans une liste comme sur un élément isolé, elle paraît et s'efface sur place au ressort `state`, à plat : aucune plaque ne glisse ni ne suit la souris (D461). Boutons principaux et boutons texte sont neutres au repos et ne prennent l'accent que sous le curseur.
- **Les indicateurs ne sont pas des sélections.** Popover ouvert, appareil actif, réseau connecté, bureau courant, contrôle allumé (interrupteur, bascule, case, radio), jauge, progression : ils gardent leur accent, jamais sous la forme de la plaque. Un médaillon d'élément connecté reste neutre, son glyphe seul passe à l'accent autonome.
- **Contrôles isolés.** Un contrôle sans rangée ni plaque naturelle (bascule d'un en-tête, bouton texte seul) est enveloppé d'une `ZoneCurseur`, qui peint la plaque derrière lui au rayon `radius.control` quand il porte le curseur, sans changer la mise en page ; un contrôle désactivé ne prend jamais le curseur. Dans Paramètres, le curseur se pose sur la rangée qui porte le contrôle (`ReglageLigne`).
- **Inversion sur la plaque.** Un contrôle allumé posé sur la plaque s'inverse (piste en `onAccent`, bouton ou glyphe à l'accent), comme les coches blanches des menus de macOS ; les suffixes d'une rangée (chevrons, compteurs, débits) prennent les encres de la plaque ; une jauge coupée s'y évide par son opacité.
- **Destructif en rouge.** Une action destructrice écrit son texte en `color.error` au repos et, sous le curseur, se remplit de `color.error`, jamais de texte rouge sur la plaque orange.
- **Exception des popovers (D199).** Dans les popovers de la barre et le panneau des notifications, les petits contrôles (glyphes, bascules, jauges, « Tout effacer ») ne portent aucune plaque, ni au survol ni à la pression : `marque` faux sur leur `ZoneCurseur` ou leur `Bouton`. Une plaque autour d'un petit glyphe y est lourde et masque le contrôle. Contrepartie acceptée : ces contrôles n'ont pas de marque au focus clavier. Les rangées de ces popovers gardent la plaque. La règle vaut aussi pour les jauges des Paramètres (page Écran, page Son) : leur plaque débordait de la barre ; elles se marquent au clavier par leur partie remplie (D369).
- **Le texte suit sans retard.** La couleur du texte d'une rangée vise directement sa cible (`Etat.texteCible`), la partie remplie d'une jauge aussi (`Etat.fondCible`) ; un ressort de couleur ne vise jamais un autre ressort, qui la retarderait de quelques centaines de millisecondes (D369).

### Le cran des contrôles

Un contrôle est **un cran au-dessus de son conteneur** : visible et rempli au repos, il ne se confond pas avec son fond. Sur une fenêtre, il prend le fond d'un panneau ; sur un panneau, celui d'une surface relevée. Sur une surface déjà à E3 (dialogue, popover), il prend `controlRaised`, un échelon de luminosité au-dessus de E3, avec ses combinaisons d'états. **`controlRaised` n'est pas un cinquième niveau d'élévation** : ni sheen, ni liseré, ni ombre, seulement un fond. Le rôle se lit en remontant les conteneurs, jamais à la main. Une rangée et un champ, eux, prennent le rôle de leur conteneur : la rangée se confond avec sa liste, le champ s'enfonce sous son fond (D82).

Sur `controlRaised`, le texte est `text-emphasis` : `text-primary` y restait à Lc 88, sous la cible de 90 (D82).

### Les rôles `knob`, `control-off` et le contour des contrôles blancs

- **`knob`** : un seul rôle pour le disque de l'interrupteur et la poignée du curseur. En nuit, `text-emphasis` du thème ; au jour, blanc pur, et son état désactivé se rapproche de `border-default`. Son contraste est contrôlé contre l'accent (`knob-accent`) et contre la piste éteinte (`knob-off`) (D83).
- **`control-off`** : la piste éteinte d'un interrupteur, de la bascule éteinte, du rail d'une barre d'onglets, de la barre d'une jauge, de la piste d'un curseur et d'une barre de progression, pour qu'un disque blanc s'y détache. Au jour, c'est la couleur de `text-primary` à faible opacité (0,16 au repos, 0,21 au survol, 0,24 à la pression, le repos pour le désactivé), à la manière des couleurs « fill » de macOS : elle fonce ce qu'il y a dessous quel que soit le support, carte, verre ou fenêtre, et reproduit sur une carte blanche le gris plein d'avant (L 0,89, `#dbdbdb`). Le plancher `knob-off` se mesure sur sa composition sur le blanc pur, le cas le moins favorable. Les sélections allumées du rôle restent opaques. En nuit, défini mais non employé (D368). Le fond neutre d'une vignette de verre garde le gris opaque (`material.thumb.neutralGround`).
- **Au jour, un contrôle blanc est cerné** : un pixel physique à la couleur de `border-default`, et une ombre noire à 20 % sur la poignée du curseur et le segment coché d'une barre d'onglets. Un blanc sans contour se confond avec un fond clair ; en nuit, aucun contour ni ombre. Sous le curseur, souris ou clavier, le filet d'un bouton ou d'un onglet se fond dans la plaque K2 et revient en fondu quand le curseur part (D332) ; le disque d'un interrupteur, la poignée d'un curseur et la bascule gardent le leur, sans quoi leur blanc se perdrait sur la plaque. Le contour et l'ombre sont des tokens du moment (`[controls]`), jamais déduits dans le QML.
- **Les pastilles de fenêtre** ne dépendent pas du moment : mêmes fonds sémantiques de nuit et même glyphe dans tous les thèmes.

### Modificateur de conteneur `inactive`

S'applique en cascade et met à zéro le chroma des accents.

**Le contenu n'est ni terni ni estompé : seule la couleur disparaît.** Vital sur une station de travail, où l'on lit des journaux dans un panneau latéral en tapant ailleurs.

> Justification : *la couleur signale où arrivent les frappes.*

**Il n'est plus le seul repère de la fenêtre active** (D374). Il ne touche que le chrome des applications de DuneI ; pour toutes les fenêtres, Firefox et kitty compris, la fenêtre active porte en plus une ombre marquée et les autres une ombre légère (chapitre 8).

**Aucun contour n'est tracé autour des fenêtres** (D29) : comme sur macOS, la fenêtre active se reconnaît à ce que ses accents gardent leur couleur, et à son ombre.

### Clavier

**Tout est atteignable à la tabulation, boutons compris, par défaut** — sans réglage d'accessibilité à activer. Principe 7.

**Une liste et une barre d'onglets ne comptent que pour un arrêt de tabulation** ; les flèches s'y déplacent. Dans une barre d'onglets, l'arrêt est l'onglet choisi, et les flèches choisissent le voisin ; la plaque du curseur se pose sur le segment survolé ou choisi au clavier (D197).

**Grammaire des raccourcis du système.** `SUPER` agit ou va ; `SUPER + Maj` emporte la fenêtre active
(la même action, la fenêtre suit) ; `SUPER + Ctrl` redimensionne ; `SUPER + Alt` porte les actions rares
ou système, que la touche supplémentaire protège d'un appui accidentel. Un raccourci qui déroge à cette
grammaire est une dérogation, consignée au journal : ainsi le geste tenu du sélecteur de fenêtres (`SUPER` tenu,
`Tab` avance, le relâchement amène), `SUPER + Maj + Tab` n'étant pas lié au compositeur (D201). Une application se lance par son rôle (terminal,
fichiers, navigateur, lanceur), jamais par le nom d'un logiciel.

**Une seule marque du curseur : la règle P2 (L2-32, D317).** Sous le curseur, souris ou clavier, un élément porte une **plaque neutre**, K2, le gris de survol existant (`Theme.stateColors(rôle, "inactive", "hover")`) ; son **icône** passe seule à l'accent autonome et son libellé garde sa couleur neutre. Là où l'élément n'a pas d'icône propre (ligne de menu, onglet, résultat du lanceur), la plaque neutre suffit. L'accent n'est plus jamais un aplat, et l'inversion des contrôles sur la plaque (D198) est retirée (D319). Les icônes d'application en couleur gardent leurs couleurs, le médaillon d'une rangée de réglage garde les siennes, le texte rouge d'un bouton destructeur est invariant, et le chevron d'un dépliant, seul repère de l'en-tête, passe à l'accent autonome sous le curseur (D330). La croix d'écart d'une ligne en attente du panneau des notifications passe à l'accent quand le pointeur la vise elle-même, et reste grise au simple survol de la ligne (D333). Des **choix côte à côte** (puces du lanceur, vignettes de la déconnexion, D205, du sélecteur et du presse-papiers) suivent la règle B : le choix visé s'agrandit et se colore, les autres se grisent.

**`GroupeClavier` (D318).** Un groupe est un arrêt de tabulation unique ; les flèches y circulent selon son orientation, Entrée et Espace agissent, Tab sort et `Maj + Tab` revient, et on y retrouve le dernier membre visité pendant une même ouverture ; un popover rouvert ou une page retrouvée repart du premier membre (D336). Il ne boucle pas à ses bords, comme une `Liste`. Un contrôle secondaire d'une rangée (« Oublier ») s'atteint par → et se quitte par ←. Chaque surface ordonne ses arrêts en lecture d'écran, la tabulation boucle du dernier au premier, Échap ferme, et le défilement vers le curseur glisse au ressort `reflow`. Dans Paramètres, « Actualiser » vient après le groupe des réseaux et reste actif pendant une recherche (D326) ; il n'y prend alors aucune plaque au survol de la souris, mais garde sa marque s'il a le focus clavier (D335). Le bouton de recherche du popover Bluetooth suit la même règle que celui du popover réseau : il reste dans l'ordre de Tab pendant la recherche, sans plaque au survol, et l'activer n'y fait rien (D347). Pendant une recherche, l'indicateur d'activité qui remplace l'icône de ces deux boutons a ses grains à l'accent atténué (`activeMuted`) hors du curseur, et à l'accent plein quand le bouton porte le curseur du clavier : l'accent reste la marque du seul curseur, et l'activité se voit toujours (D348). Quand le membre qui a le focus disparaît, le focus va au membre qui prend sa place à l'écran ou qui la suit, sinon au dernier ; un groupe qui se vide repart de son premier membre (D336). Le panneau des notifications garde son propre modèle de curseur, car une carte porte plusieurs contrôles secondaires (D323). Un toast ne prend jamais le clavier : ses actions s'atteignent au clavier dans le panneau, où passe toute notification gardée (D334). Le groupe relit ses membres une fois par tour de boucle et leur ordre à chaque flèche, jamais à chaque délégué créé ni à chaque image : une surface s'ouvre et se ferme d'un geste (D327).

**Premier focus silencieux (D321).** Un popover ouvert à la souris donne le focus à son premier groupe sans aucune marque ; la première touche parmi Tab, Maj + Tab, les flèches, Entrée et Espace ne fait que la montrer sur ce premier arrêt et n'agit jamais (une flèche ne règle pas le volume, Espace ne coupe pas le son sous un curseur invisible) ; les suivantes agissent normalement. Une jauge ou une bascule qu'enveloppe une zone qui marque (`ZoneCurseur`) laisse à la plaque K2 de la zone le soin de marquer (`marquePropre` faux), sans icône à l'accent.

**Jauges et interrupteurs d'en-tête (D320, D330).** Faute de plaque en popover (D199), une jauge se marque par sa partie remplie, qui passe à l'accent pressé de son état sous le curseur du clavier, l'icône gardant sa couleur sur accent ; une bascule d'en-tête se marque par son glyphe à l'accent autonome, et, allumée, par son disque qui passe à l'accent autonome, le glyphe gardant sa couleur sur accent.

**Exception de la capture (D324).** Le choix d'une fenêtre se fait au clavier (flèches ou Tab, Entrée, Échap) ; la sélection d'une zone au glisser reste à la souris. La barre et la presqu'île ne prennent pas le clavier (D322).

**Raccourci de Paramètres (D325).** `SUPER + Home` ouvre Paramètres, ou va vers sa fenêtre si elle est ouverte ; `Home` seul n'est jamais lié, pour ne pas voler le début de ligne aux applications.

### Formes

Les contrôles reprennent **les formes et les proportions de macOS**, à la demande de JuneI : coche et point de radio dessinés, et non tirés du thème d'icônes ; interrupteur en pilule ; jauge sans disque à la manière du Centre de contrôle ; onglets en contrôle segmenté ; sélection des rangées en pastille arrondie ; pastilles de fenêtre ; stepper du compteur ; bouton principal neutre au repos, rempli d'accent sous le curseur seulement (D197). Seules les formes sont empruntées : les couleurs restent celles des tokens, et le liseré, l'ombre et le mouvement des positions relèvent du chapitre 5 et du chapitre 6. Le détail, élément par élément, est dans la conception de la bibliothèque de composants, § 7.10 (`docs/superpowers/specs/2026-10-23-composants-design.md`).

**Formes des réglages (D104).** Les formes validées à l'écran pour l'ancienne fenêtre Réseau valent pour toutes les pages de l'application Paramètres et sont émises sous `Theme.reglages.*` : ligne simple de 44 px, ligne avec aide de 52 px, ligne de tête de 60 px ; médaillon d'icône de 32 px portant un glyphe de 18 px ; colonne du texte à 56 px, qui fixe aussi le retrait du filet de séparation ; barre d'onglets de 48 px. La barre latérale n'est plus un plateau détaché (D136). La fenêtre garde `radius.window` (12) comme toutes les fenêtres ; les cartes prennent `radius.panel` (10), pour rester sous le coin de la fenêtre (règle d'imbrication) : aucun nouveau rayon.

**Le motif de l'application Paramètres (D165, qui remplace le motif de la fenêtre de réglages de D105).** Tous les réglages vivent dans une seule application, l'application Paramètres, dont chaque domaine est une page inscrite au registre (`coque/Parametres/Registre.qml`). Ordre des priorités : l'expérience d'usage, puis les animations, puis le dessin.

- **Barre latérale.** Une colonne `surfacePanel` pleine hauteur, collée au bord gauche, sans rayon propre : verre à 90 % le jour, opaque la nuit, à côté d'un contenu `surfaceWindow` opaque ; les pastilles de la fenêtre sont à `space.scale[2]` du coin (D136). Elle porte de haut en bas le champ de recherche, puis les pages sous le titre de leur groupe, « Système » (Notifications, Son, Écran) puis « Réseau » (Wi-Fi, Filaire, VPN), en entrées compactes : une vignette et un libellé, sans ligne d'état (l'état se lit dans l'en-tête de la page). La page courante porte une plaque de sélection unique, neutre, jamais à l'accent, qui glisse d'une entrée à l'autre au ressort `reflow` ; son libellé passe en graisse moyenne. Les flèches haut et bas changent de page. Le contour de focus n'orne l'entrée courante qu'une fois une touche frappée : une ouverture à la souris ne montre aucun anneau. L'application s'ouvre sur la dernière page vue, et d'abord sur Notifications, sa page la plus légère : l'ouverture et la fermeture sont immédiates (D328). Ses listes, pages et résultats, défilent à la molette, lissée comme la page, sans se tirer au pointeur ni bouger au survol ; un changement de page et les flèches y ramènent l'entrée courante (D373).
- **Vignette.** Chaque page a sa teinte, tirée de la palette catégorielle et qui n'appartient qu'à elle (D362) et voisine de celles de son groupe (D399), et sa vignette « en verre » : la nuit, verre givré (teinte mêlée à la carte, reflet clair en haut) ; le jour, verre clair. Aucune couleur n'est inventée : tout vient des jetons.
- **Recherche.** Dès que le champ porte un terme, les entrées laissent place aux réglages trouvés (libellé, page d'origine). Seuls les réglages qui existent sont indexés ; un résultat ouvre sa page, y fait défiler jusqu'au réglage et le met en évidence un court instant. Échap vide le champ.
- **Page.** Une carte d'en-tête (grande vignette, nom de la page, phrase d'état, qui passe de l'une à l'autre en fondu croisé, contrôle principal à droite, lueur discrète de la teinte de la page), puis des cartes précédées de titres de section à l'accent. La zone de page défile ; la molette est lissée, le pavé tactile défile au pixel. Une page n'est construite qu'à sa première visite, puis gardée tant que la fenêtre est ouverte ; tout secret saisi ou lu s'efface quand sa page se cache.
- **Relief « Doux ».** Les cartes sont à peine soulevées : liseré clair en haut, ombre courte, sans reflet ni liseré sombre. Pas de puits autour des icônes, pas de tuiles en creux, pas de boutons bombés ; interrupteur et champ de recherche en creux à peine marqué.
- **Carte.** Aplat opaque `surfaceRaised`, `radius.panel`. Les rangées qu'elle porte sont séparées par un filet `borderSubtle` en retrait, qui part de `reglages.textColumn` (sous le texte, jamais sous le médaillon).
- **Rangée.** Hauteur `reglages.row` (simple), `reglages.rowHelp` (avec texte d'aide en `textSecondary`) ou `reglages.rowLead` (rangée de tête). Elle reçoit au besoin un médaillon (`Medaillon`, disque de `reglages.medallion` portant un glyphe de `reglages.medallionGlyph`), un contrôle à droite (interrupteur, compteur, bouton, valeur) et, si elle est cliquable, un chevron ; elle se lit au clavier (tabulation, Entrée) et au survol comme une rangée de liste. Dans une carte, sa plaque de survol va d'un bord à l'autre de la carte, au rayon de celle-ci, et couvre toute la carte quand elle n'a qu'une rangée : une plaque en retrait se détache de la carte, surtout de jour (D169, D170).
- **Liste longue.** Une liste ne montre d'emblée qu'un petit nombre de rangées (cinq réseaux, `reglages.networks_shown` ; au plus six applications sur la page Son), le reste derrière une rangée « Afficher les N autres… », dépliée sur place et refermée par « Réduire la liste ». **Ce repli n'a de sens qu'à partir de deux rangées cachées** : une liste qui dépasse d'une seule rangée les montre toutes, car « Afficher les 1 autres… » prendrait la place de la rangée cachée. La page Son l'applique (repli à partir de sept applications, D365) ; la page Wi-Fi ne l'applique pas encore, défaut inscrit au backlog (L2-96). Une liste vivante ne saute jamais : son ordre est retenu tant qu'une action y est en cours ou que le pointeur la survole, puis chaque rangée glisse à sa nouvelle place (`reflow`) ; une rangée qui paraît ou disparaît le fait en fondu (`reveal`). Ces mouvements sont interruptibles : une rangée relancée en plein trajet repart de sa position courante et atteint toujours sa place et son opacité finales. Une longue liste dépliée naît par passes d'au plus `reveal.stagger.cap` rangées, à l'intervalle `reveal.stagger.ms`, pour ne coûter aucune image longue (D169, D170).
- **Texte sur une ligne.** Une rangée dont le texte peut être long (le titre d'une piste, un nom de fichier) pose `Ligne.uneLigne` : le titre et l'aide sont élidés à droite sur une seule ligne, et la hauteur de la rangée ne change pas. Sans elle, le texte passe à la ligne comme avant, ce que gardent les pages Wi-Fi, Filaire et VPN (D366).
- **Réseau protégé.** Dans une liste de réseaux, seul le cadenas marque un réseau protégé ; un réseau ouvert ne porte ni mot ni avertissement (D170).
- **Valeur copiable.** Texte à chasse fixe, calé à droite, tronqué au milieu s'il dépasse. Un clic ou Entrée la copie et la rangée annonce « Copié » un instant, en fondu. **Un champ multiple (adresses IPv4, IPv6, DNS) met une valeur par ligne**, chacune copiable : rien ne déborde de la carte, la rangée grandit.
- **Sous-page.** Un réglage dense ou une liste secondaire s'ouvre sur une sous-page qui glisse par-dessus la page, avec en tête la rangée de retour « ‹ » suivie du nom de la page. Aucune saisie en cours n'est gardée au retour.
- **Priorité.** Un nombre à régler reste un Compteur de la bible (champ et stepper), jamais une pastille faite pour l'occasion.

**Le motif du popover de réglage rapide (D105).** Le popover de la barre (réseau, et ceux qui suivront) tient en 288 px de large et suit les popovers sobres d'inspiration : carré, sur le verre de E3 (D103). Il porte de haut en bas l'en-tête (bascule à glyphe, nom de l'élément joint, état), la liste (pour le réseau, la règle des cinq de la page Wi-Fi : profils enregistrés à portée d'abord, partage de connexion compris, D167), puis, sous un filet `material.glassLine`, les actions en texte seul, sans bouton plein. L'élément joint ne paraît que dans l'en-tête, jamais dans la liste. Un mot de passe se déplie sous sa ligne, sans plaque. Tant que le popover est ouvert, l'icône de la barre qui l'a ouvert prend l'accent et sa variante pleine. **Un seul popover de la barre est ouvert à la fois**, et il se ferme quand le pointeur l'a quitté, lui et son icône, depuis `motion.delays.dismiss` (1,5 s), sauf pendant une saisie ou une action en cours (D108). Exception à l'élément joint : un appareil Bluetooth connecté reste aussi dans « Mes appareils », d'où on le déconnecte ou l'oublie ; « Oublier » se déplie sous la ligne par un chevron, en texte seul (D107). **Une sonde ne part qu'à la demande** : un popover ne lance ni balayage Wi-Fi ni recherche Bluetooth à son ouverture ; son bouton de recherche la lance, et celle des appareils Bluetooth s'arrête d'elle-même au bout de 10 s ou à la fermeture (D329). **Une ligne ne glisse pas sous le pointeur** : les deux listes du popover Bluetooth se figent ensemble tant qu'il survole leur zone, de « Mes appareils » à « Appareils à proximité », bouton de recherche excepté, sauf pendant une demande en cours, et se rangent au ressort à son départ, comme la page Wi-Fi (D346) ; la ligne d'un appareil qui disparaît pendant ce gel reste en place, inerte et inchangée, jusqu'à ce départ, sauf celles des appareils qu'on vient d'oublier, qui se referment aussitôt, et l'en-tête « Mes appareils » paraît et s'efface avec les lignes qu'il annonce (D351). L'échec d'une ligne (« Appairage impossible », « Connexion impossible ») s'écrit en `color.error`, jamais en `warning` (D345).

**Le capuchon de touche (D277).** L'aide-mémoire des raccourcis montre chaque touche en capuchon : fond `color.controlRaised`, rayon `radius.small`, liseré `material.edgeLight` en haut, libellé en `color.textSecondary` (échelon 1, 12 px, `weightMedium`), 20 px de haut, 22 px de large au minimum, 6 px de marge de part et d'autre. Le jour, comme tout contrôle clair, il prend le contour d'un pixel et l'ombre des contrôles blancs (chapitre 2). La touche Super n'est pas un libellé : elle porte un glyphe dessiné, quatre carrés pleins égaux séparés d'un jour, en `color.textEmphasis` ; le `windows-logo` de Phosphor, ancien drapeau en perspective, n'est pas utilisé. Une combinaison est une suite de capuchons dans l'ordre Super, Ctrl, Alt, Shift, touche ; une touche absente de la table de noms s'affiche brute, jamais omise. Les dimensions sont les jetons `[raccourcis]`.

**Le bouton de session (D205, D209).** Le menu de déconnexion pose cinq boutons carrés directement sur le voile, sans cadre ni plaque : chacun est une vignette en verre (`VignetteVerre`, recette de `material.thumb`) portant un glyphe Phosphor bold, avec son libellé en dessous (échelon 4) puis sa lettre d'accès, discrète. Le bouton sous le curseur, au clavier comme à la souris, est **agrandi de 1,15** autour de son centre et **teinté `color.accent`** dans le verre, sans pousser ses voisins ; les autres sont **gris**, de même taille (verre neutre sans teinte ni halo, glyphe `color.textSecondary`). L'accent est la seule couleur : aucune teinte par bouton, et aucune plaque d'accent, que JuneI a rejetée. **Armé**, un bouton d'action destructrice reste agrandi, passe en `color.error` et prend le libellé « Confirmer » ; déplacer le curseur ou fermer désarme. Le menu apparaît depuis le centre de l'écran (échelle de 0,92 à 1, ressort `window`), sans monter ; les touches répétées sont ignorées. Cote 128, glyphe 56, écart 32 (échelon de `spacing.scale`).

**Le niveau vivant d'une jauge (D361).** `Jauge` porte une propriété `niveau`, de 0 à 1, négative par défaut : sans elle, la jauge ne change pas. Positive, elle dessine une bande dans la partie remplie, du bord gauche, sous l'icône : sa largeur est la partie remplie multipliée par le niveau, si bien qu'elle ne sort jamais de la partie remplie et montre ce qui sort réellement à ce volume. La bande est la couleur `material.highlight` à l'opacité `son.niveau_opacite` (jetons, aucune couleur calculée dans le QML). Elle se cache quand la jauge est coupée et quand sa valeur est nulle, la partie remplie n'étant plus alors que le disque de l'icône. Le niveau lui-même vient d'une crête passée en décibels, de `son.niveau_plancher_db` à zéro, qui monte instantanément et retombe en `son.niveau_retombee` ; la bande suit toujours le son, en mouvement réduit aussi, puisqu'elle porte une information et non une transition. Un voile n'ayant pas de contraste APCA qui ait un sens, elle se juge à l'écran, en jour et en nuit.

**La jauge à icône muette (D296).** `Jauge` porte une propriété `iconeCliquable`, vraie par défaut : l'icône y est alors un bouton qui émet `iconeCliquee()`, pour une jauge qui pilote une sourdine (D144). Fausse, l'icône n'est qu'un symbole : sa zone ne prend aucun clic, qui revient à la jauge et la règle comme ailleurs. Une jauge sans sourdine, comme la luminosité de la page « Écran », la met toujours à faux ; une icône qui ne fait rien ne doit pas avoir l'air d'un bouton.

**Le rebond de butée de la presqu'île (D294).** Quand une touche pousse le volume ou la luminosité au-delà de sa borne (100 %, ou 0 % au plancher), la valeur ne bouge pas : l'encoche le dit en s'élargissant de 8 px (`rebondAmplitude`) au ressort `window`, puis en revenant à sa largeur. L'élargissement est symétrique, des deux côtés de l'encoche centrée, quel que soit le sens de la butée. Il s'ajoute hors du ressort de largeur de la scène (`Scene.largeurAffichee`), pour ne jamais retarder l'entrée du contenu d'un module qui arrive ; il n'est pas rejoué quand le module est remonté. Une touche tenue en butée le garde élargi tant qu'elle est tenue. En mouvement réduit, aucun rebond : la jauge pleine ou vide suffit à dire la butée. La forme exacte se juge à l'écran à la recette de L2-29.

## 8. Fenêtrage et grille

### Trois couches

- **Couche 1 — tuilage.** Disposition dwindle. Aucune bordure, aucune superposition. La tuile active porte l'ombre des fenêtres, qui fonce sa gouttière ; les autres tuiles portent la même ombre en léger, et le passage de l'une à l'autre s'anime (D374). La hiérarchie se lit par les gouttières, par cette ombre et par le chrome de la fenêtre active, qui garde ses accents.
- **Couche 2 — flottant applicatif.** Dialogues, palettes, médias, jeux. Ombre douce, une seule couche, marquée quand la fenêtre est active et légère sinon (D374). Flottent au-dessus sans suspendre le tuilage.
- **Couche 3 — superposition système.** Lanceur, sélecteurs, menus, notifications, verrouillage.

### Deux familles d'overlay

La distinction ne porte pas sur la couche mais sur **ce que l'overlay demande** :

- **Attention** — il suspend le travail et attend une décision. Voile, flou, transition `overlay`. **Un seul à la fois.**
- **Contextuel** — il prolonge une action en cours. **Ni voile ni flou**, ombre seule. Peut coexister.

> Test : *l'utilisateur peut-il continuer à lire ce qu'il y a derrière ?* Si oui, pas de voile.

Un dialogue modal ne voile que **sa fenêtre parente**, pas l'écran.

### Adaptation

**Les seuils portent sur la largeur du conteneur, jamais de l'écran.** Un panneau peut faire 400 px sur un écran 4K. C'est l'inverse de ce que fait le web, et c'est non négociable.

**En régime contraint, on dégrade la richesse d'un élément, on ne le supprime pas.** Une barre latérale qui disparaît oblige à chercher où elle est passée ; réduite à ses icônes, elle reste au même endroit.

## 9. Iconographie

### La contrainte qui commande tout

**On ne choisit pas les noms d'icônes.** Une application ne demande jamais « l'icône dossier de Phosphor » : elle demande `folder`, `document-open`, `edit-copy`, `network-wireless-signal-good` — des noms normalisés par la spécification freedesktop de nommage des icônes.

Le travail n'est donc pas de dessiner, c'est de **faire correspondre** un jeu Phosphor à une nomenclature imposée. Une icône magnifique sous un nom que personne ne demande ne s'affichera jamais. À l'inverse, une icône moyenne sous le bon nom sera vue mille fois par jour.

### Les trois classes

La distinction n'est pas décorative : elle détermine si l'icône suit le thème machine ou non.

#### 1. Symboliques d'action

Contour monochrome, trait 2,25 px (Phosphor bold, retenu par JuneI à l'écran, D101 ; la règle initiale était de 1,5 px), suffixe `-symbolic`. Flèches, commandes d'édition, réglages, états, indicateurs.

- **Recolorées automatiquement** par la boîte à outils → suivent le thème.
- Contour au repos, **variante pleine à l'état actif** — l'état est ainsi signalé par la forme et pas seulement par la couleur.

#### 2. Icônes-objet

Dossiers, disques, périphériques, paquets, types de fichiers génériques. **Ce sont celles de Breeze** : DuneI ne dessine pas les siennes (D464).

- Les **dossiers suivent la teinte** du thème, dans les applications KDE comme GTK (D434, D436) ; les types de fichiers gardent les couleurs de Breeze.
- Restent des **objets avec du volume**, pas des pictogrammes — c'est ce qui permet de distinguer un dossier d'un document au premier coup d'œil dans une liste dense.

**Règle du fond d'accent (D467).** Posée sur une rangée sélectionnée, une icône doit rester lisible. Un type de fichier l'est par **son propre fond** : c'est une feuille à toute taille, jamais un tracé de couleur nu. Un dossier à la teinte disparaîtrait dans l'accent : en petit, il est un pictogramme à la couleur du texte.

#### 3. Marques tierces

Icônes d'applications installées. **Intouchables**, conformément à la liste d'invariants. On ne les redessine pas, on ne les recolore pas, on ne les uniformise pas.

**Dans la barre (D309, D310).** Une icône tierce de la zone d'état s'y montre en 16 px, intacte, avec une ombre légère (noir à 45 %, décalage vertical de 1 px, flou de 1,5 px, jeton `tierce`) qui la détache du fond. Aucune couleur d'état ne l'atteint : l'état se dit par l'opacité, 82 % au repos, pleine au survol, à l'appui et menu ouvert, au ressort `state`. Une demande d'attention se signale par la boule de la cloche, pleine, à l'encre de la barre. La rangée est séparée de la cloche par un filet de 1 × 14 px à 35 % d'opacité ; rangée vide, ni icône ni filet.

### Construction

- Grille 24 × 24, trait 2,25 px (Phosphor bold, retenu par JuneI à l'écran, D101 ; la règle initiale était de 1,5 px), terminaisons et jonctions arrondies.
- Alignement optique, pas mathématique.
- **Le trait ne se met pas à l'échelle en glissant** : à chaque taille de rendu il est calé sur un nombre entier de pixels, sinon flou à 16 px.
- Tailles : 16 px en liste dense · 20 px en panneau et barre d'outils · 24 px en dialogue · 48 px et plus dans les moments de spectacle.

### La chaîne d'héritage

Un thème mince, qui hérite de thèmes matures pour tout ce qu'on ne dessine pas.

```ini
[Icon Theme]
Name=SystemIcons
Inherits=Adwaita,breeze-dark,hicolor
```

`Adwaita` couvre l'essentiel côté GTK, `breeze-dark` complète côté Qt, `hicolor` est le filet de sécurité normalisé. **Couverture totale dès le premier jour**, qualité croissante à chaque icône ajoutée. C'est le même principe que « on ne dessine pas 400 icônes », appliqué au niveau du système.

Le nom du thème dépend du chapitre identité, encore ouvert.

#### État de la première tranche (D101)

Le thème est livré sous le nom provisoire **DuneI** (`generated/icons/DuneI`, héritage lu dans `tokens.toml`). Sa source
unique est la table `icones/correspondances.toml` (groupes `[barre]` et `[reseau]`), qui fait correspondre 50 noms
freedesktop à des icônes Phosphor ; les SVG de Phosphor 2.1.1 (MIT) sont versionnés sous `icones/phosphor/` et se
rafraîchissent par `make phosphor`. Chaque nom existe en `-symbolic` et en `-fill-symbolic`, recolorables par GTK et KDE.
**La graisse retenue est bold, pour toutes les tailles** : JuneI a jugé regular trop fine face aux boutons et aux
reliefs pleins. Le principe « contour au repos, plein à l'état actif » demeure, avec un trait plus épais. **Écart de
calage :** le trait de Phosphor n'est pas calé sur un nombre entier de pixels aux tailles de la barre (les contours
sont aplatis à l'échelle libre), contrairement à la règle de construction ci-dessus ; l'écart a été accepté par JuneI
après validation à l'écran.

**Applications KDE (D434).** Elles lisent un thème voisin, `DuneI-KDE` : les mêmes pictogrammes, et les dossiers de Breeze à l'accent en grand.
La colonne des lieux y est en variante **pleine, à l'accent**, avec une marge autour du glyphe : le contour bold, clair, pesait plus que les
libellés. Aucun dossier ne garde de couleur fixe, Bureau et corbeille compris, et un dossier à miniatures suit la teinte comme les autres.
Les types de fichiers y sont les feuilles de Breeze, même en petit (D467).

**Applications GTK (D436).** Elles suivent la même règle : lieux en variante **pleine**, à l'accent dans la colonne des fenêtres de fichiers,
dossiers et types de fichiers de Breeze, les dossiers à l'accent de remplissage. Leur police est celle de l'interface.

### Premier lot — par fréquence d'apparition

Classé par nombre d'affichages par jour, pas par facilité de dessin. C'est le seul critère qui compte : une icône vue mille fois mérite dix fois plus de soin qu'une icône vue dix fois.

#### Objets

Aucun à dessiner : Breeze les fournit (D464).

#### Symboliques d'action — très haute fréquence

`edit-copy` · `edit-paste` · `edit-cut` · `edit-delete` · `edit-find` · `edit-undo` · `edit-redo` · `document-save` · `document-open` · `document-new` · `go-previous` · `go-next` · `go-up` · `go-home` · `view-refresh` · `list-add` · `list-remove` · `window-close` · `open-menu` · `view-more`

#### Symboliques d'état — barre système

`network-wireless-signal-none` à `-excellent` · `network-wired` · `network-offline` · `battery-level-0` à `-100` · `battery-charging` · `audio-volume-muted`, `-low`, `-medium`, `-high` · `bluetooth-active`, `-disabled` · `display-brightness`

#### Symboliques de dialogue — couleurs sémantiques

`dialog-information` · `dialog-warning` · `dialog-error` · `dialog-question` · `dialog-password`

**Ces cinq-là sont particulières :** elles portent les couleurs sémantiques, qui sont des invariants. Elles ne se recolorent donc **pas** avec le thème, contrairement aux autres symboliques. Un avertissement reste orange sur toutes les machines.

**Précisions (D466).** Erreur en rouge, avertissement en orange, information et question à la couleur `info` ; le **mot de passe est
neutre**, à la couleur du texte, car il ne signale aucun état. En petite taille, GTK ne sait colorer que l'erreur et l'avertissement :
information et question y gardent la couleur du texte. Dolphin garde les icônes de Breeze jusqu'à L4-28.

### Le curseur système

**Un seul curseur, celui de Bibata Modern, sur tout le système** (L2-43, D400). Toutes les formes viennent de Bibata
Modern, sauf l'attente, empruntée à macOS. Le curseur suit le moment : le jour, Bibata Classic (flèche noire liserée de
blanc) ; la nuit, Bibata Ice (flèche blanche liserée de noir). L'attente est composée (variante B) : la roue de macOS,
aux couleurs du moment, est tenue dans l'anneau de Bibata ; l'attente bloquante (`wait`) est la roue seule dans
l'anneau, l'attente en cours (`left_ptr_watch`, `progress`) la flèche réduite de Bibata accompagnée de la petite roue
cerclée. La taille est 24, à toutes les échelles. DuneI fabrique ces deux thèmes depuis les sources, sous le nom stable
`DuneI-Curseurs` (D401), et aucune application ne choisit le sien. Au passage jour/nuit, le curseur change **quand le
front de la vague passe sous le pointeur**, jamais sous l'image figée ; sous mouvement réduit, à mi-fondu (D401). Les
clients XWayland déjà ouverts gardent l'ancien curseur jusqu'à leur relance : limite acceptée. Les curseurs de texte de
la coque relèvent du chapitre 7, pas de ce thème.

### À vérifier au montage

- **Le format symbolique de GTK 4 et ses états.** Il accepte des couleurs nommées et gère des transitions entre états, avec apparition et disparition de tracés. Si cela tient ses promesses, notre bascule contour → plein pourrait être **un seul fichier à deux états** plutôt que deux fichiers permutés — plus propre que le plan initial.

### Ce qui reste ouvert

Le nom du thème, qui dépend de l'identité de la distribution. Et le traitement des dossiers **étiquetés** — si les étiquettes utilisent la palette catégorielle, un dossier étiqueté porterait une teinte différente de celle du thème, ce qui reste à arbitrer.

## 10. Cohérence entre boîtes à outils

### L'arbitrage fondateur

> **On unifie la palette, la typographie et le rythme. On accepte la divergence géométrique.**

Forcer GTK et Qt à coïncider au pixel demande des centaines d'heures de contournements, casse à chaque mise à jour, et échoue quand même.

> **Les applications ne ressembleront pas au shell, elles s'accorderont avec lui.**

Le tuilage aide : chaque application occupe sa propre tuile bordée. Le cadre commun vient du système ; le contenu a droit à sa personnalité.

### Quatre paliers d'adhérence

- **A — contrôle total.** Nos composants. Tous les tokens.
- **B — thématisation fidèle.** Qt et GTK, par couleurs générées.
- **C — teinte seulement.** Applications en bac à sable, via le portail d'apparence — qui ne transmet qu'une **approximation** de la teinte.
- **D — abandon assumé.** Identités verrouillées, Java ancien, jeux. **On ne se bat pas.** Une bible qui prétend contrôler ce qu'elle ne contrôle pas se décrédibilise sur le reste.

### Contrat minimal

Par ordre d'importance : **le fond de fenêtre à E1**, la **police d'interface**, la **couleur d'accent**. Trois valeurs font l'essentiel de la cohérence perçue.

### Le vocabulaire commun

Les jeux de couleurs de Qt et les couleurs nommées de GTK décrivent le même modèle conceptuel. Notre échelle d'élévation s'y projette **à l'identique** :

| Concept | Élévation |
| --- | --- |
| Ce qui reçoit du contenu — vues, listes, éditeurs | **E0** |
| Corps de fenêtre | **E1** |
| Barres et panneaux latéraux | **E2** |
| Ce qui flotte — cartes, popovers, dialogues | **E3** |

Notre modèle n'est donc pas une invention à imposer : c'est le vocabulaire commun des deux boîtes à outils.

**Seule convergence géométrique retenue :** le rayon de fenêtre, parce que c'est le coin qui touche notre gouttière.

## 11. Livraison et gouvernance

### Une source, des générateurs

`tokens.toml` et `motion.toml` sont **les seuls endroits au monde** où une couleur, une dimension ou une durée de ce système est écrite à la main.

Chaque sous-système exprime les choses dans sa propre unité et sa propre syntaxe — millisecondes ici, dixièmes de seconde là, triplets entiers ailleurs. C'est exactement ce genre d'écart qui fait dériver une valeur recopiée à la main de trois pour cent, jusqu'à ce que le système donne une sensation vaguement désaccordée sans qu'on sache dire pourquoi.

### Nommage

- **Un token porte un rôle, jamais une valeur.** `surface-panel`, jamais `gris-800`. C'est ce qui rendra le mode clair possible sans réécriture.
- **Jamais de nom de composant.** Pas de `bouton-fond`, sinon l'ajout d'un composant devient l'ajout d'une famille de tokens.
- **Jamais de mode dans le nom.** Le mode est un contexte, pas une identité.

### Gouvernance

- Les fichiers générés sont versionnés mais **interdits à l'édition**. Une modification manuelle sera écrasée à la génération suivante — et passera inaperçue jusque-là. C'est pourquoi un crochet la refuse au commit, et le contrôle exigé sur `main` à la fusion (D77).
- **Le versionnage suit les renommages, pas les valeurs.** Ajouter un token est mineur, changer une valeur est correctif, renommer ou supprimer est majeur.
- Un token retiré reste déclaré et marqué obsolète pendant une version mineure.

### Vérifications automatiques

Tout ce qui peut être vérifié par un programme doit l'être, plutôt que de reposer sur l'attention de quelqu'un. Le générateur contrôle le plafond de gamut, **le contraste APCA** (corps de texte sur les surfaces E1 à E3 contre plancher et cible, texte sur accent contre plancher), l'écart angulaire des teintes catégorielles, bouclage à 360° compris, **les hauteurs multiples de la base** (`height_multiple`) et les plafonds de durée.

## 12. Curation des applications par défaut

### Le principe

> **La curation bat la thématisation.**

Une session composée majoritairement d'applications d'une même famille est visuellement calme sans qu'on écrive une ligne de style. Une session moitié-moitié ne le sera jamais, quel que soit le travail de thématisation.

C'est le levier le plus puissant contre l'hétérogénéité, et le moins coûteux. Tout le chapitre 10 — schémas de couleurs générés, quatre paliers d'adhérence — ne fait que limiter les dégâts. **Ce chapitre-ci les évite.**

### Ce document ne liste pas d'applications

Comme le carnet d'installation, il énonce des **critères de sélection**. Les applications retenues sont un résultat, pas un point de départ ; elles changeront, les critères non.

### La grille de sélection

Cinq critères, par ordre d'importance. Ils ne se compensent pas : une application excellente qui échoue au critère 1 reste un problème visuel permanent.

#### 1. Suit-elle le schéma de couleurs du système ?

Le critère décisif. Une application qui lit notre schéma généré et l'applique **à chaud** est acquise. Une application qui embarque ses propres couleurs sera une tache pour toujours.

#### 2. Suit-elle la police d'interface du système ?

Second par ordre d'impact. Une police différente se remarque avant une géométrie différente.

#### 3. Suit-elle le thème d'icônes ?

Trois styles d'icône de dossier dans une même session sautent bien plus aux yeux qu'un rayon de bouton.

#### 4. Sa densité est-elle réglable ?

Une application qui impose des hauteurs de contrôle très éloignées des nôtres cassera le rythme, même bien colorée.

#### 5. Son chrome de fenêtre est-il compact ?

Voir la section suivante — en tuilage, chaque pixel de chrome applicatif est doublement coûteux.

### Le renversement : la famille dominante

L'hypothèse spontanée serait de privilégier la famille la plus moderne et la mieux dessinée. **C'est une erreur pour notre cas**, et la raison est simple.

**Une famille refuse explicitement d'être thématisée. L'autre l'a prévu et documenté.**

Les applications qui lisent un schéma de couleurs système le font nativement, à chaud, et prennent aussi la police et le thème d'icônes du même canal. Celles de l'autre famille ont une géométrie figée par choix de leurs auteurs, et n'acceptent qu'une recoloration — tolérée, non garantie, et sujette à évoluer contre nous.

Pour une distribution qui veut du contrôle, **la famille coopérative doit être majoritaire**. Elle est aussi, pour un poste de travail, la plus riche fonctionnellement : gestionnaire de fichiers, terminal, éditeur, visionneuses, archives, capture — la suite est complète et cohérente entre ses membres.

**Décision : la famille coopérative fournit la suite par défaut. L'autre est tolérée en minorité**, traitée selon le palier B du chapitre 10.

Cela ne change rien aux décisions du chapitre 10 : les deux chaînes de génération restent nécessaires. Ça change seulement la proportion — et la proportion est ce qui se voit.

### Décorations de fenêtre

En tuilage, le titre d'une fenêtre est largement redondant : la disposition indique déjà où l'on est, et la fenêtre active se reconnaît à ses accents, que les fenêtres inactives perdent, et à son ombre (D374).

- **Les barres de titre côté serveur sont masquées.** Le compositeur ne dessine pas de titre. L'identité de la fenêtre vient de la tuile.
- **Les en-têtes côté client ne peuvent pas être supprimés** : ils contiennent les commandes de l'application. Ils sont donc traités comme du **contenu applicatif**, pas comme du chrome système — cohérent avec « le cadre est à nous, le contenu est à eux ».
- **À capacités égales, préférer les applications à en-tête compact.** Un en-tête haut dans une tuile gaspille deux fois la même hauteur.

### Les catégories à pourvoir

Gestionnaire de fichiers · terminal · éditeur de texte · visionneuse d'images · lecteur de documents · gestionnaire d'archives · capture d'écran · réglages système · calculatrice · moniteur système.

**Toutes doivent venir de la famille dominante.** C'est l'ensemble que l'utilisateur ouvre vingt fois par jour ; c'est là que l'homogénéité se gagne ou se perd.

**Exception : le terminal est kitty** (L3-11, D432). Il n'a aucune barre d'interface, il suit nos couleurs à chaud et sa
configuration tient dans un fichier texte versionné : la famille dominante n'apporterait ici aucune homogénéité de plus.

**Le gestionnaire de fichiers est Dolphin** (L3-12, D433), de la famille dominante. Barre réduite à précédent, suivant, chemin, recherche
et menu ; volet d'aperçu à la barre d'espace.

**L'éditeur de texte est KWrite** (L3-13, D437), de la famille dominante. Une seule barre, en icônes, menu compris ; le chemin du fichier
dessous, puisque les fenêtres n'ont pas de titre. La coloration syntaxique prend les cinq premières couleurs de la palette catégorielle,
et l'accent n'y sert qu'à la sélection. Le code reste l'affaire de Code - OSS.

**La visionneuse d'images est Gwenview** (L3-14, D438), de la famille dominante. Une barre en icônes : précédente, suivante, informations,
outils, plein écran, menu. La molette zoome, et les métadonnées s'ouvrent d'une touche. Le fond est celui du thème actif.

**Exception : le lecteur de documents est Firefox** (L3-15, D439). JuneI ne fait que lire ses PDF, et le navigateur porte déjà nos
couleurs : une application de la famille dominante n'ajouterait qu'une fenêtre de plus.

**Exception : la calculatrice est le lanceur** (L3-18, D442). Il calcule et convertit à la frappe, dans la coque même ; une fenêtre de plus
n'apporterait rien à l'usage de JuneI.

**Exception : le moniteur système est `htop`** (L3-19, D443), dans le terminal. JuneI ne le consulte que rarement, et kitty porte déjà nos
couleurs.

**Le gestionnaire d'archives est Ark** (L3-16, D440), de la famille dominante. Une barre en icônes : extraire, aperçu, rechercher,
informations, menu. La liste du contenu occupe toute la fenêtre, et l'extraction se fait aussi au clic droit dans Dolphin.

### Les trous inévitables

Trois catégories majeures n'appartiennent à aucune famille, et aucune thématisation ne les rattrapera complètement.

#### Le navigateur — le plus gros trou

C'est l'application la plus utilisée de la plupart des sessions, et elle dessine sa propre interface. La laisser telle quelle, c'est accepter que la fenêtre la plus ouverte du système soit la plus discordante.

**C'est ici que l'effort fait main est le plus rentable de tout le projet.** Un navigateur dont le chrome accepte des couleurs personnalisées permet de générer un thème depuis `tokens.toml`, au même titre que les autres cibles. Une cible de plus dans le générateur, et le trou le plus visible se referme.

**Le navigateur de DuneI est Firefox** (L3-20, D426). Le générateur n'a pas eu besoin d'une cible de plus : Firefox lit le thème GTK de DuneI, et deux feuilles de style ne font que répartir ces couleurs.

- **Règles.** Aucune valeur de couleur n'y est écrite, seulement des noms de couleurs système ; un test le garantit. Le moment et la teinte suivent ainsi en direct.
- **Cadre.** Le bandeau et la barre prennent la couleur d'en-tête du système ; l'onglet actif, le champ d'adresse et les menus prennent la surface relevée, celle des popovers.
- **Pages internes.** Fond de fenêtre, encarts en creux, accent réservé aux contrôles et au focus. Les liens gardent la couleur du texte et leur soulignement : sur le fond de nuit, l'accent n'est pas assez lisible en petit corps.
- **Taille du texte.** Le cadre est à 15 px, un échelon au-dessus de la taille de base : à 13 px, JuneI le juge trop petit (D453).
- **Fenêtre privée.** Elle suit le moment ; sa page d'accueil garde le violet de Firefox, qui la distingue (D428).
- **Les sites ne sont jamais touchés** : le contenu est à eux.

#### L'environnement de développement

Souvent bâti sur des technologies web, avec son propre système de thèmes. Deux voies : générer un thème pour lui — même principe que le navigateur — ou préférer un éditeur de la famille dominante.

**DuneI génère le thème de Code - OSS** (L3-25, D451) : un thème de jour, un thème de nuit, à la teinte courante et suivis à chaud.

- **Fonds.** Éditeur, panneau et terminal en E0 ; barres, onglets et volets en E1 ; menus, suggestions et notifications en E3.
- **Accent.** Ligne active des listes, curseur, focus, bouton principal, et sélection de texte en voile. La barre d'état reste neutre.
- **Coloration syntaxique.** Celle de KWrite : mêmes couleurs catégorielles, même répartition ; opérateurs et parenthèses au texte secondaire.

#### Les jeux et les applications à identité verrouillée

**Palier D. On ne se bat pas.** La gouttière les encadre, et c'est tout. Y sont rangés (L3-25, D450) : Steam et ses jeux, Bitwarden, et
ColbertI, application de JuneI à l'identité propre. LibreOffice n'en est pas : il prend nos couleurs, à sa réouverture seulement.

### Points ouverts

Aucun. Les applications sont choisies au lot 3 ; une application en bac à sable reçoit le clair et le sombre par le portail, sans l'accent (D265, D454).

## 13. Identité

### Ce que ce chapitre contient

Une identité de système d'exploitation, ce n'est pas un logo. C'est **un nom, une voix, et trois endroits où ils apparaissent** — plus la discipline de ne pas les faire apparaître ailleurs.

### 13.1 Le nom — DuneI

#### L'emprunt, et sa limite

DuneI n'est pas une adaptation de Dune. Le système emprunte **des mots, un système de mondes, et une inspiration visuelle** — l'élégance des images de Villeneuve. Rien d'autre.

Cette inspiration n'est pas décorative : elle recouvre nos principes, et ce n'est pas un hasard, parce que les deux répondent aux mêmes intentions.

| Parti pris de Villeneuve | Notre règle |
| --- | --- |
| Une seule dominante chromatique par environnement | Accent unique |
| Le monumental par le vide, pas l'ornement | Registre de spectacle |
| Formes massives à courbes douces | Rayons de 12 px sur les grandes surfaces |
| Silence visuel | Principe 1 |

**Le point de différenciation.** Le registre spatial est devenu le look le plus imité de l'industrie, et il est presque toujours froid, bleu-noir, technologique. Ce qui distingue DuneI, c'est **la chaleur** — le désert plutôt que le vide sidéral. C'est là qu'il faut appuyer.

**Le fond d'écran original suit ces règles** (L4-23, D468) : une seule grande dune abstraite, à la crête arrondie, en gris sable sous une
lumière rasante. Il reste neutre à dessein, car il précède l'ambiance propre de chaque machine (chapitre 13.4). Le haut en est assombri
pour que le texte de la barre se lise sur toute la largeur.

#### Conséquences pratiques

**`dune` est déjà pris en ligne de commande** — c'est le système de construction d'OCaml, largement installé. Le préfixe est donc **`dunei`** partout, sans exception.

**Propriété intellectuelle.** Pour un usage personnel, aucun sujet. En cas de publication, « Dune » est une marque défendue, et surtout : **les affiches et images des films ne peuvent pas être livrées comme fonds d'écran.**

#### Critères

- **Prononçable à voix haute**, en français comme en anglais. Il sera dit avant d'être lu.
- **Court.** Il servira de préfixe de paquet, de nom de thème, de nom de dossier de configuration. Au-delà de deux syllabes, chaque occurrence pèse.
- **Sans collision** avec une distribution, un outil ou une commande existants. À vérifier avant tout, sous peine de conflits de paquets et d'ambiguïtés en ligne de commande.
- **Utilisable en minuscules sans césure** : `nomtheme`, `nom-icons`, `~/.config/nom/`.
- **Sans référence datée.** Le système durera plus longtemps que la mode qui l'aura inspiré.

#### Conséquences techniques du nom

Une fois choisi, il se propage à quatre endroits, et un seul renommage ultérieur les casse tous :

| Emplacement | Forme |
| --- | --- |
| Thème d'icônes | `DuneI` |
| Préfixe de paquets | `dunei-*` |
| Répertoire de configuration | `~/.config/dunei/` |
| Nom de session | `dunei` |

### 13.2 La voix

**C'est la partie la plus lue du système et la moins conçue.** Une bible qui définit la matière des surfaces au centième de luminosité, mais laisse écrire « Erreur : opération échouée (code 0x8004) », a un trou au milieu.

#### Les six règles

**1. Dire ce qui s'est passé, puis ce qu'on peut faire.** Un message qui décrit un problème sans proposer d'issue laisse l'utilisateur bloqué. Un code d'erreur seul n'est pas un message : c'est une pièce à conviction.

Ces erreurs restent accessibles par l'utilisateur qui cherche à comprendre, mais jamais au premier plan dans une application.

**2. Ni excuse, ni blâme.** Pas de « Désolé », qui n'aide personne. Pas de « Vous avez saisi un mot de passe incorrect », qui accuse. Le système constate, il ne juge pas et ne s'excuse pas.

**3. Tournures impersonnelles.** Le français impose de choisir entre tutoyer et vouvoyer. **On évite la question** : les tournures impersonnelles règlent le problème et sont plus courtes. « Impossible d'ouvrir ce fichier » plutôt que « Vous ne pouvez pas ouvrir ce fichier ».

Corollaire : **le système n'est jamais l'agent.** Pas de « Le système a rencontré une erreur ». On dit ce qui s'est passé, pas qui l'a fait.

**4. Le mot courant d'abord, le terme technique ensuite.** Le vocabulaire système n'est pas un gage de sérieux. Si un mot courant existe, il gagne. Le terme technique reste disponible au second niveau, pour qui en a besoin — journal, détails, message d'erreur complet.

**5. Les boutons portent des verbes.** « Enregistrer », « Supprimer », « Remplacer » — jamais « OK » quand un verbe est possible. Un bouton doit être compréhensible **sans lire le texte au-dessus**, parce que c'est ainsi qu'on le lit en réalité.

**6. Aucun humour dans les erreurs.** L'humour se lit une fois. Un message d'erreur se lit le jour où quelque chose ne va pas, et souvent plusieurs fois de suite.

#### Longueurs

| Élément | Plafond |
| --- | --- |
| Titre de dialogue ou de notification | 8 mots |
| Corps du message | 2 phrases |
| Libellé de bouton | 3 mots |

#### Exemples

| À proscrire | À écrire |
| --- | --- |
| Erreur : opération échouée (code 0x8004) | Impossible d'enregistrer le fichier : le disque est plein. Libérer de l'espace, puis réessayer. |
| Vous avez saisi un mot de passe incorrect | Mot de passe incorrect. Deux essais restants. |
| Le système a rencontré une erreur inattendue | La connexion a été interrompue. Reconnexion dans 5 secondes. |
| Voulez-vous vraiment supprimer ? OK / Annuler | Supprimer « rapport.pdf » ? Cette action est définitive. **Supprimer** / Conserver |
| Oups ! Quelque chose s'est mal passé 🙃 | Impossible de contacter le serveur. Vérifier la connexion réseau. |

### 13.3 Où l'identité apparaît

Un seul endroit :

- **La fenêtre « À propos »** — nom, version, mentions.

#### Où elle n'apparaît jamais

Nulle part ailleurs. Ni dans la barre système, ni dans un menu, ni en filigrane sur un fond d'écran, ni dans une notification.

> C'est le principe 1 appliqué à la marque : **le contenu règne, le système s'efface.** Un OS qui rappelle constamment son nom se comporte comme une publicité pour lui-même. Un utilisateur qui voit le nom trois fois par démarrage le retient mieux qu'un utilisateur qui le voit trente fois par heure.

### 13.4 L'identité machine

Distincte de l'identité du système, et **fonctionnelle ET décorative** : reconnaître d'un coup d'œil sur quelle machine on est en train de taper.

#### La convention — une planète par machine

Chaque machine porte **le nom d'une planète et une teinte propre**, extraite de son fond d'écran.

La fiction produit naturellement la diversité chromatique : ces mondes ont des dominantes distinctes par construction, dans les livres comme à l'écran. Et un nom de machine devient mémorisable — `arrakis-core` se retient, `station-04` non.

**Aucune contrainte d'écart entre machines n'est imposée.** Si deux se ressemblent, la teinte se change dans le panneau de thème — c'est un réglage, pas une règle.

#### Les trois zones porteuses

La couleur du thème est **franche** à ces endroits, et seulement à ceux-là :

- la barre système,
- l'écran de connexion
- les colorations de titres ou informations importantes

Partout ailleurs, elle reste infusée — 0,020 de chroma dans les neutres.

## Annexe A — Interdits

Chacun correspond à une erreur observée dans des systèmes existants.

- **Une valeur en dur.** Couleur, durée, dimension : tout vient des tokens.
- **Deux accents dans une même fenêtre.**
- **Un bouton qui rétrécit au clic.** Tic d'interface web ; l'enfoncement se signale par la luminosité.
- **Une ombre en couche 1 autre que celle des fenêtres** (`window.shadow`), marquée sur la fenêtre active et légère sur les autres (D374).
- **Un cinquième niveau d'élévation.**
- **Une animation linéaire.**
- **Un composant qui disparaît en régime contraint.**
- **Une couleur sémantique recolorée par le thème.**
- **Un sheen sans dithering.**
- **Un liseré d'un pixel mis à l'échelle.**

## Annexe C — Points ouverts

| Sujet | Nature |
| --- | --- |
| Graisse d'accentuation : 550, jugée dans Firefox le 2026-10-14 (D23) | À confirmer sur le shell réel |
| Hinting : `hintslight` ou `hintnone` | Calibration sur shell réel ; écart négligeable à l'échelle 1,25 de `caladan` (D27) |
| Seuils de conteneur | Validation à l'usage |
| Délai d'infobulle (celui de la barre de défilement, 800 ms, est validé à l'usage par l'essai de L2-33, D370) | Validation à l'usage |
| Opacité du voile | À revérifier une fois le flou en place |
| Dossiers étiquetés et palette catégorielle | Arbitrage |
| Écrans système détaillés | Chapitre non écrit |
| Parité de la gouttière | Hyprland applique la demi-gouttière de chaque côté : une gouttière impaire serait arrondie sans contrôle |
| `shade_opacity` (0,36) et `surface-edge-shadow` (0,12) | Deux opacités d'ombre distinctes, à rapprocher ou non |

## Annexe D — Fichiers

| Fichier | Destinataire | Rôle |
| --- | --- | --- |
| `note-direction.md` | **Chef de projet** | La direction en deux pages : partis pris, risques, état |
| `bible-design.md` | **Développeurs** | Ce document. Toutes les règles, toutes les annexes |
| `tokens.toml` | Développeurs | Source de vérité — couleur, dimensions, matière |
| `motion.toml` | Développeurs | Source de vérité — mouvement |
| `generate_tokens.py` | Développeurs | Point d'entrée. Génère CSS, JSON, schéma Qt, GTK 3, GTK 4, portail et modules Lua du compositeur (`hyprland-tokens.lua`, `hyprland-rules.lua`, `hyprland-binds.lua`) |
| `dunei_theme/` | Développeurs | La logique : couleurs, modèle, contrôles, une cible par module |
| `Makefile` | Développeurs | `tokens`, `motion`, `energie`, `generes`, `test`, `check`, `golden`, `install` |
| `.githooks/pre-commit` | Développeurs | Refuse un commit dont `generated/` diffère d'une génération fraîche (L1-21) |
| `.github/workflows/controle.yml` | Développeurs | `make check` sur chaque PR ; la règle de `main` l'exige avant toute fusion (L1-21) |
| `generate_motion.py` | Développeurs | Génère le module Lua du compositeur et le JSON de la coque, après contrôle des règles du chapitre 6 |
| `deploy.py` | Développeurs | Installe la configuration dans `~/.config`, destination par destination : Hyprland (liens vers `config/`, copies de `generated/`, bascule depuis la configuration générique) et fontconfig (`conf.d/50-dunei.conf`). Les dossiers `config/hypr/modules`, `config/hypr/machines` et `config/hypr/donnees` sont liés |
| `config/hypr/modules/ecrans.lua` | Développeurs | Règles d'écran communes : écrans inconnus étendus à droite, XWayland. Aucun matériel nommé |
| `config/hypr/modules/env.lua` | Développeurs | Variables transmises aux clients : décorations Qt retirées |
| `config/hypr/modules/fenetres.lua` | Développeurs | Disposition du tuilage : dwindle, découpes figées |
| `config/hypr/modules/regles.lua` | Développeurs | Règles de fenêtre : apparence générée (couche 1, plein écran), puis comportement |
| `config/hypr/modules/entree.lua` | Développeurs | Entrée commune : touche Compose sur AltGr, pavé tactile |
| `config/hypr/modules/clavier.lua` | Développeurs | Contrôle puis lie les raccourcis et les gestes ; seul module qui traduit une action en répartiteur |
| `config/hypr/donnees/` | Développeurs | Données seulement : `raccourcis.lua` (raccourcis, gestes, touches réservées) et `roles.lua` (le logiciel de chaque rôle) |
| `config/hypr/modules/machine.lua` | Développeurs | Lit `/etc/hostname` et charge le fragment de la machine en dernier |
| `config/hypr/machines/` | Développeurs | Un fichier par machine, le seul endroit où le matériel est nommé : sorties, échelle, disposition du clavier |
| `extract_hue.py` | Développeurs | Extraction de teinte : lit wal ou une image ; `--json` et code 3 si achromatique |
| `fonts.conf` | Développeurs | Généré. Indirection des noms de polices, chaîne de repli et rendu |
| `carnet-installation.md` | Intégrateur | Ce qui est à installer, et selon quels critères |
| `bible-os-decisions-et-taches.md` | Archive | Journal des arbitrages et de leur raison |

## Annexe E — Table d'assemblage

Ce document n'introduit aucune règle nouvelle. Il applique celles déjà posées à chaque composant réel du shell. Si un cas semble réclamer une exception, c'est presque toujours qu'il a été mal rattaché à une primitive — vérifier cela avant d'inventer une règle.

### Comment lire

- **Couche** — 1 tuilage · 2 flottant applicatif · 3 superposition système
- **Élévation** — E0 bureau · E1 fenêtre · E2 panneau · E3 flottant
- **Primitives** — l'assemblage. Rien d'autre n'existe.
- **Transition** — un nom du vocabulaire de mouvement. Aucune durée écrite ici : elles vivent dans `motion.toml`.

### Correction : les deux familles d'overlay

La règle initiale disait que toute surface de couche 3 s'accompagne d'un voile assombrissant. C'est faux, et l'écriture de cette table l'a révélé : un menu contextuel qui assombrit tout l'écran serait insupportable à l'usage, alors qu'il appartient bien à la couche 3.

La distinction correcte porte sur **ce que l'overlay demande à l'utilisateur** :

**Overlay d'attention** — il suspend le travail et attend une décision. Lanceur, sélecteur de fenêtres, menu de déconnexion, demande d'autorisation, dialogue modal, verrouillage. → Voile + flou par instantané + `overlay`. Un seul à la fois. **Exception motivée : la capture d'écran** (L2-30) est un overlay d'attention à voile sans flou, car il faut voir nettement ce qu'on capture (D303). **Voile lui-même flouté : le choix de partage d'écran** (L3-02), seul de son espèce, car son titre et ses onglets sont posés à nu et se lisaient mal sur un terminal (D422).

**Overlay contextuel** — il prolonge une action en cours sans l'interrompre. Menu contextuel, popover, liste déroulante, infobulle, notification. → Ombre seule. **Ni voile ni flou.** Peut coexister avec un autre. Les popovers de la barre, eux, s'excluent entre eux (D108). Le flou proscrit ici est celui de l'écran ; le verre dépoli du jour, propre à la surface de l'overlay (§ 5), reste permis.

**Placement d'un overlay contextuel.** Ancré à un élément, il se tient à un écart de `space.scale[0]` sous lui, comme sur macOS ; ouvert au point de clic, il part du point, sans écart. Il ne se retourne pas verticalement : près du bas de l'écran, il glisse. Son cadre visible reste dans l'écran au pixel près ; seule la marge transparente de son ombre peut en sortir (D88).

Le test : *l'utilisateur peut-il continuer à lire ce qu'il y a derrière ?* Si oui, pas de voile.

### Couche 1 — le tuilage

| Composant | Élév. | Primitives | Transition | Règles particulières |
| --- | --- | --- | --- | --- |
| Bureau | E0 | `surface` | `spectacle` | Registre de spectacle. Calque `dunei-fond` de la coque, sous la barre et la presqu'île, sans focus ni clic. Une nouvelle image part du bas et monte sur l'ancienne, qui ne bouge pas ; une demande en vol monte par-dessus celle qui vole, qui finit sa course dessous (D123) ; pose sans animation au démarrage ; fondu seul en mouvement réduit. Sans image, aplat `surface-base` (D121) |
| Fenêtre tuilée | E1 | `surface` | `reflow` | **Aucune bordure.** Gouttière 8px, rayon 12. Fenêtre active : l'ombre des fenêtres (`window.shadow` : portée 16, décalage 4, noir à 36 %), dans la gouttière ; les autres : la même ombre noire à 8 % (`window.shadow.inactive_opacity`), et le modificateur `container_inactive`. Le passage de l'ombre suit la feuille `fadeShadow`, au ressort `state` (D374) |
| Barre système | aucune (transparente) | `text` + `interactive` | `state` | 28px, zone exclusive de 28px. Aucun fond, aucun verre, aucune capsule, de nuit comme de jour (D89). Texte et icônes posés sur le bureau, d'un clair ou d'un foncé choisi d'après le fond réel (`bureau.json`, D90) ; survol un peu plus sombre ou plus clair, sur les seuls éléments cliquables (D100), appui et menu ouvert à `accentStandalone` (D92) ; quand un popover s'ouvre, l'icône descend de 3 px (`popover.icon_travel_px`) et sa couleur et son passage à l'icône pleine suivent `overlay`, le survol seul gardant `state` ; elle ne descend pas en mouvement réduit (D111, D115). Icônes à 16px, logo à 20px, texte à l'échelon 3 (D95). Fonctions coupées : forme barrée (D91). **Cloche des notifications** (L2-67) : creuse sans rien à traiter, pleine dès une entrée ; barrée sous « ne pas déranger », en fondu croisé. Elle porte une **pastille** : une pilule de 13 px à la couleur du texte de la barre, chiffres gras et tabulaires en texte opposé, centrés sur leur dessin, deux chiffres puis « 99+ » ; une **boule** `error` de 8 px à la place du nombre dès qu'une notification critique attend ; rien sous « ne pas déranger ». Pilule et boule paraissent en fondu et en échelle au ressort `state`, le passage de l'une à l'autre et le changement de nombre sont des fondus croisés. Clic gauche : le panneau ; clic droit : « ne pas déranger » (D176 à D180). **Avis des mises à jour** (L2-38), avant la cloche : le glyphe `package`, portant la pastille de la cloche sans sa boule, ne paraît que si un paquet sensible attend ou si la dernière mise à jour complète date de quatre jours au moins ; il paraît et disparaît en fondu, en échelle et en largeur au ressort `state`. Clic : un terminal flottant de 860 × 540, centré, qui monte du bas, ou le retour à celui déjà ouvert (D376) |
| Presqu'île | E3 | `state` | `state` | Encoche continue au centre du haut de l'écran, 28px de haut comme la barre, couche haute : le plein écran la recouvre (D97), et elle glisse hors du bord haut à son entrée (D220) ; une fenêtre agrandie ne la masque pas (D221). Elle montre les quatre bureaux de DuneI (D96) : points identiques en `textDisabled`, pilule d'accent discret (`accentDiscret`, identique de jour et de nuit) sur le bureau courant ; pilule grisée tant que le bureau spécial est ouvert. Survol en `textTertiary` (D92). Surface, forme et modules de contenu sont indépendants (D98). Un module en remplace un autre par fondu de sortie, étirement de la forme et fondu d'entrée, qui se chevauchent (D124, D133, chapitre 6). **Galerie de fonds** (SUPER + W, D126) : bande de vignettes 160 × 90, angles `radius.control`, liseré `border-subtle`, la sélection au centre entre une vignette entière et une vignette coupée à 56 px de chaque côté ; relief de la sélection à l'échelle 1,06, les autres sous un voile `surface-base` à 30 %, sans couleur recalculée ; dossier vide signalé en `text-secondary`. **Sélecteur d'émojis** (SUPER + F12, L2-72, D406) : bande compacte de la hauteur de la galerie, champ, libellé et glyphes de catégories en haut, une rangée d'émojis dessous ; l'émoji sous le curseur agrandi à 1,15 au ressort `state` sans plaque, le glyphe de la catégorie visible en `textPrimary` et les autres en `textTertiary` sans soulignement, repli sur « Copié » en largeur et en hauteur, fondus sous mouvement réduit. **Alerte de batterie** (L2-13, D146) : symbole Phosphor `warning` en bold suivi du message, le tout en `warning` à 20 % (« Batterie faible ») et en `error` à 5 % (« Branchez le chargeur ») ; hauteur de la presqu'île inchangée, 4 s d'affichage (`delays.alerte`), au-dessus du volume et sous la galerie. **Proposition de teinte du fond** (L2-26, D262, D268) : seule dans la presqu'île, sans les bureaux ; pastille d'accent, libellé « Teinte du fond » en `text-secondary`, puis deux boutons points, la coche pour adopter et la croix pour garder ; priorité 1, sous le volume, l'alerte et la galerie, parce qu'elle persiste ; elle reste affichée sous « ne pas déranger », sans son, et se cache en plein écran |
| Barre latérale | E2 | `surface` + `row` | `state` | 240px, redimensionnable 180–400 par pas de 4. Sous 480px de conteneur → icônes seules |
| En-tête de panneau | E2 | `surface` + `text` | — | Sheen autorisé : hauteur sous 80px |
| Rangée de liste | — | `row` | `state` | Transparente au repos. Sous le curseur, survol ou clavier, **plaque neutre K2** en pastille arrondie, à plat, en retrait des bords, qui paraît et s'efface sur place, en fondu, sans jamais glisser d'une ligne à l'autre (D461) ; hors du curseur, rien ne reste marqué, sauf la page ouverte d'une colonne de navigation, en fond neutre. Ni contour ni anneau (D197). La liste est un seul arrêt de tabulation. Options : icône pleine, teintes imposées de l'icône et du libellé (fondu) et libellé en graisse moyenne, pour marquer une rangée active sans coche (popover audio) |
| Champ de saisie | field | `field` | `state` | **S'enfonce** : la nuit, L 0.14 dans un panneau à 0.22, avec ombre interne ; le jour, clair (échelon 3) et creusé par l'ombre interne (D87). **Aucun anneau ni plaque** : le curseur clignotant porte le focus |
| Bouton | E3 rel. | `interactive` + `text` | `state` | Un cran au-dessus du conteneur, `controlRaised` sur E3. Pressé = descend sous le repos. Aucun déplacement, aucune réduction d'échelle. Neutre au repos, bouton principal compris ; sous le curseur, plaque neutre K2, icône à l'accent autonome et filet de jour fondu dans la plaque (P2, D317, D332) ; destructif : texte et icône en `color.error`, sous le curseur comme hors de lui (D319). `marque` faux : jamais de plaque, comme « Tout effacer » (D199) |
| Case, radio | — | `interactive` | `state` | Coché = accent + coche ou point **dessinés**. Jamais la couleur seule |
| Interrupteur | — | `interactive` | `state` | Pilule ; coché = piste d'accent + bouton déplacé. Jamais la couleur seule. Le bouton glisse au ressort `state` pendant que la piste fond, sur le même ressort (D157) |
| Onglets | E2 | `interactive` + `text` | `state` | Contrôle segmenté : actif = accent sur le segment, pas sur la piste. Un seul arrêt de tabulation. Le segment coché est neutre quand le curseur est ailleurs, sous la plaque quand le curseur est sur la barre ; le survol pose la plaque sur le segment survolé, jamais deux segments à l'accent (D197). Le fond d'un segment non coché part de sa teinte rendue transparente, au repos comme au survol : la pression ne fait jamais apparaître un fond opaque avant la couleur pressée (D148) |
| Curseur (slider) | — | `interactive` | `state` | Piste à E0 la nuit, au remplissage translucide des pistes (`control-off`) le jour (D368), poignée à E3. Focus = plaque de sa rangée ou de sa `ZoneCurseur`, jamais d'anneau (D198) |
| Jauge | — | `interactive` + `icon` | `state` | Sous le curseur du clavier, l'icône passe à l'accent, sans plaque (D320). Curseur sans disque, comme le Centre de contrôle : barre enfoncée (`field`) la nuit, au remplissage translucide des pistes le jour, qui fonce au survol et à la pression comme une piste éteinte (D368, D369), partie remplie en accent, icône facultative dedans, cliquable quand la jauge pilote une sourdine, muette sinon (`iconeCliquable: false`, D296) ; état coupé : remplissage `text-disabled`, icône `error`, en fondu ; sur la plaque, la jauge coupée s'évide par son opacité. Focus = plaque de sa rangée ou de sa `ZoneCurseur`, jamais d'anneau (D198) ; en popover et dans les Paramètres, aucune plaque (D199, D369) ; `niveau` : bande de niveau vivant derrière l'icône, dans la partie remplie, cachée quand la jauge est coupée ou à zéro, opacité par jeton (D361) |
| Bascule à glyphe | E3 rel. | `interactive` + `icon` + `text` | `state` | Disque ; allumée = accent plein ; sous le curseur du clavier, le disque allumé passe à l'accent autonome et le glyphe garde sa couleur sur accent, éteinte le glyphe prend l'accent (D320). Un glyphe qui dit un état passe à l'autre en fondu croisé (`fondu`) ; un glyphe qui suit une mesure change d'un coup. Sur la plaque, une bascule allumée s'inverse (D198). Focus = plaque de sa `ZoneCurseur` ; en popover, aucune plaque (D199) |
| Groupe clavier | — | `row` + `interactive` | `reflow` | `GroupeClavier` (D318) : un arrêt de tabulation, flèches selon l'orientation, Entrée et Espace, dernier membre rendu, sans boucle à ses bords ; ses membres sont des rangées, boutons ou vignettes marqués selon P2 ; `Etat` ne porte plus d'inversion sur la plaque (D319) |
| Compteur | field | `field` + `interactive` | `state` | Valeur dans un champ enfoncé, stepper à deux demi-boutons. Flèches et molette |
| Menu déroulant | E3 rel. | `interactive` + `overlay` + `row` | `state` | Apparence d'un bouton, double chevron ; ouvre un overlay contextuel |
| Champ de recherche | field | `field` + `icon` + `interactive` | `state` | Champ en pilule, loupe, effacement ; Échap efface |
| Section dépliable | — | `interactive` + `text` | `state` | Chevron et libellé ; sous le curseur, l'en-tête porte la plaque K2 et le chevron passe à l'accent autonome (D330) ; le chevron pivote sur le ressort `reveal` dans les fenêtres de réglages (L2-65), et le contenu déplie sa hauteur sur ce même ressort, découpé pendant le mouvement : la hauteur montrée est celle du contenu multipliée par la progression du chevron (D157). **Un repli finit d'un seul geste** : le contenu remonte sous la tête au lieu d'être rogné par le bas, pour que son haut et son filet partent les premiers, et le ressort se pose quand il reste moins de `popover.rest_threshold_px` à parcourir ; une rangée qui se replie dans une carte anime sa hauteur implicite (D188). Contenu aligné sur le libellé, ou pleine largeur pour une carte. Les menus restent sans animation jusqu'à L2-58 |
| Courbe | — | `surface` | — | Séries temporelles sans axe ni grille : trait de 1,5 px par série, aire facultative à 12 % d'opacité de la couleur de la série, échelle commune (maximum glissant, plancher 1). Couleurs par rôles du thème (L2-65) |
| Tuile | — | `text` | — | Libellé discret (`textTertiary`, échelon 0) au-dessus d'un contenu, pour une grille de trois colonnes ; occupe une ou deux colonnes (L2-65) |
| Bouton point | E3 | `interactive` + `icon` | `state` | Point de bureau fermé agrandi à glyphe, sans texte : disque de `presquile.bouton` (16 px), en `text-disabled` au repos et `text-tertiary` quand le curseur le vise, comme un point de bureau visé, portant un glyphe Phosphor bold de `presquile.glyphe` (10 px) en `text-primary`. Aucune plaque derrière lui ; les couleurs glissent au ressort `state`. Sert à répondre à une proposition de la presqu'île : coche pour accepter, croix pour refuser (D268) |
| Pastille d'accent | — | `icon` | `state` | Glyphe Phosphor `circle` plein, à la taille dense des icônes, de la couleur d'accent que le thème actif prendrait à la teinte proposée. La couleur arrive calculée par le démon (`proposition.json`) : la coque n'en calcule jamais. Sert à la proposition de teinte du fond (D262, D268) |
| Pastilles de fenêtre | — | `interactive` | `state` | Fermer, détacher ou tuiler, agrandir, en couleurs sémantiques ; neutres sous `inactive`. Sans `Etat` : survol et pression prennent leurs variantes précalculées (`errorHover`, `errorPressed`…), et chaque disque rejoint sa couleur en fondu au ressort `state`, passage de la fenêtre active à inactive compris (D157). Aucun arrêt de tabulation. **Rôles (L2-42, D383)** : le rouge ferme la fenêtre ; l'orange la bascule entre flottante et tuilée, son glyphe disant l'état (« détacher » sur une tuile, un coin de cadre d'où sort une flèche ; « tuiler » sur une flottante, un cadre partagé en deux) ; le vert l'agrandit comme `SUPER + M`, et non en plein écran vrai. Toutes les commandes visent la fenêtre par son adresse (`commandes.js`) ; le rouge de Paramètres garde la fermeture par la fenêtre elle-même (D80) |
| Encart des pastilles | E3 | `surface` + `interactive` | `overlay` | Les pastilles de fenêtre des fenêtres tierces (L2-42, D381, D382). Une plaque de verre `surfaceRaised` au verre `glass.e3`, rayon `radius.control`, à `encart.marge` (6 px) autour des disques, sur un calque Overlay flouté (`dunei-encart`) ; le premier disque à 12 px du coin haut gauche de la fenêtre, comme dans Paramètres. Toujours en couleur, jamais au neutre. Il se révèle quand le pointeur entre dans la gouttière qui borde ce coin : bandes de `encart.bande` (8 px) sur `encart.haut` (96 px) au-dessus et `encart.gauche` (48 px) à gauche, reçues par le calque du fond pour une tuile, par le calque `dunei-zones` (une bande en L hors du coin) pour une flottante ou une fenêtre agrandie. Paraît en opacité et en échelle de 0,96 à 1 au ressort `overlay`, en fondu seul en mouvement réduit ; s'efface `delays.encart` (250 ms) après la sortie de la zone et de la plaque ; se cache sans fondu à tout événement de fenêtre ou de bureau. Ni sur les fenêtres de la coque, ni en plein écran vrai, ni sur l'accueil |
| Barre de progression | — | `surface` | — | Piste à E0 la nuit, au remplissage translucide des pistes le jour (D368). Indéterminée : animation en boucle, exception à l'interdiction de la boucle, partagée avec l'indicateur d'activité |
| Indicateur d'activité | — | `surface` | — | Trois grains en vague continue, période `periods.spinner`. Ne s'anime que visible et en marche ; la couleur de ses grains passe au ressort des états. Sur le bouton de recherche d'un popover, grains à l'accent atténué hors du curseur, à l'accent plein sous le curseur du clavier (D348) |
| Séparateur | — | `surface` | — | `border-subtle`. Jamais deux séparateurs adjacents : c'est un défaut d'espacement |
| Carte de réglages | E1 (fenêtre opaque) | `surface` + `row` | — | Aplat `surfaceRaised`, `radius.panel`, rangées séparées par un filet `border-subtle` qui part de `reglages.textColumn` (D105) |
| Rangée de réglage | — | `row` + `interactive` + `text` | `state` | Hauteur `reglages.row`, `rowHelp` ou `rowLead` ; médaillon facultatif, contrôle à droite, chevron si elle ouvre une sous-page ; au clavier comme une rangée de liste (D105) |
| Valeur copiable | — | `text` | `state` | Chasse fixe, calée à droite, tronquée au milieu ; clic ou Entrée la copie, « Copié » en fondu ; une valeur par ligne pour un champ multiple (D105) ; option `mono` (vraie par défaut), fausse dans les tuiles de la fenêtre Réseau où la valeur prend la police de l'interface (L2-65) |
| Barre de défilement | — | `interactive` | `state` | `BarreDefilement` (L2-33), superposée au bord droit de sa vue, à la façon de macOS (D370) : invisible au repos, elle paraît dès que la vue défile, à la molette, au clavier ou par programme, et quand une surface qui dépasse s'ouvre ou qu'une page de Paramètres change ; elle s'efface en fondu `reveal` après `delays.defilement` (800 ms) sans mouvement, et n'existe que si le contenu dépasse. Pilule de `defilement.fine` (8 px), à `defilement.retrait` (2 px) du bord, longue de la part visible et jamais moins que `defilement.minimum` (24 px) ; `text-tertiary` au repos. Deux modes selon la surface (D372). **Barre complète**, dans Paramètres et le panneau des notifications : le pointeur qui entre dans sa zone, `defilement.zone` (20 px) ramenée à la marge libre de l'hôte, l'élargit à `defilement.large` (12 px) au ressort `state`, fait paraître une piste, celle de la barre d'une jauge (piste éteinte le jour, creux `field` la nuit), et passe la pilule à `text-secondary` ; on la tire, et un clic dans la piste avance ou recule d'une hauteur de vue par l'animation de l'hôte ; la molette passe à la vue. **Témoin**, dans les popovers, le lanceur et la barre latérale de Paramètres : la pilule seule, à 8 px, qui ne prend jamais le pointeur ; c'est le mode par défaut du composant |

### Couche 2 — le flottant applicatif

| Composant | Élév. | Primitives | Transition | Règles particulières |
| --- | --- | --- | --- | --- |
| Fenêtre flottante | E1 | `surface` | `window` | Une ombre, celle de toutes les fenêtres (`window.shadow`) : portée 16, décalage 4, noir à 36 % quand elle est active, à 8 % sinon (D374). Seul dépassement autorisé du système |
| Fenêtre de réglages | E1 | `surface` + `row` + `interactive` | `window` | Barre latérale à onglets sur un plateau détaché, page à cartes, sous-page « ‹ onglet » fermée par Échap ; angle `radius.window`, plateau et cartes `radius.panel` (D104, D105) |
| Dialogue modal | E3 | `overlay` + `surface` + `field` + `interactive` | `overlay` | Attention : voile **sur sa fenêtre parente seulement**, pas sur l'écran. Centré, visuel éventuel au-dessus du titre, deux boutons : neutre et principal. Entrée vaut le principal, sans répétition de touche, Échap le neutre ; un clic sur le voile ne ferme pas (D391) |
| Plan des écrans | E2 | `field` + `surface` + `interactive` | `reveal` | Page Écran des Paramètres : vignettes numérotées à une échelle commune, dans un creux ; la vignette tenue suit le pointeur sans ressort, puis se pose au ressort contre le côté le plus proche ; un écran éteint est rangé à droite, détaché. Cotes au jeton `ecrans.*` (D390) |
| Vignette de thème | E2 | `surface` + `text` + `interactive` | `state` | Page Apparence des Paramètres : le fond d'écran réduit et une fenêtre miniature (colonne de verre, lignes, cartes, touche d'accent) aux couleurs du thème représenté, lues dans ses jetons et jamais recopiées. Choisie : anneau neutre en `text-secondary` et libellé en graisse moyenne ; sous le curseur, souris ou clavier, l'anneau prend l'accent autonome, seule marque. Cotes au jeton `apparence.*` (D399) |
| Numéro d'écran | E3 | `overlay` | `overlay` | Calque `dunei-identifier`, centré sur chaque écran 2,5 s : une carte opaque et le numéro de la vignette ; ni voile, ni flou, ni clavier, les clics le traversent (D390) |
| Palette flottante | E3 | `surface` + `interactive` | `window` | Contextuel : ombre seule, pas de voile |
| Média plein écran | E0 | `surface` | `spectacle` | Tous effets désactivés : rayon 0, aucune ombre. Neutre colorimétrique pur |
| Nuancier | E2 | `surface` + `interactive` | `state`, `reveal` | Carte « Fond d'écran » de la page Apparence (L4-11) : une rangée de pastilles rondes de 22 px (origine, trait, dix teintes, chevron) et, sous le chevron, une grille de 72 cases en trois lignes. Choisie : anneau neutre en `text-secondary` ; sous le curseur, souris ou clavier, l'anneau prend l'accent autonome, seule marque. Une teinte hors des dix donne sa couleur et l'anneau au chevron. La zone de clic d'une pastille prend toute la hauteur de la rangée et touche ses voisines : aucun point mort (D458). Rangée et grille sont chacune un arrêt de tabulation. Cotes au jeton `apparence.*` (D457) |

### Couche 3 — la superposition système

| Composant | Famille | Élév. | Primitives | Transition | Règles particulières |
| --- | --- | --- | --- | --- | --- |
| Lanceur | attention | E3 | `overlay` + `field` + `row` | `overlay` | Voile 0.55 + flou instantané, apparu en fondu par le compositeur (D192). Focus clavier dès l'ouverture. Le cadre monte depuis le bas au ressort `window`, sort en fondu sur place (D193). Un seul curseur, plaques sans ombre (D191, D195). La sélection suit le résultat visé quand la liste change, sauf un calcul arrivé en tête avant tout déplacement (D216). Les fichiers viennent toujours après les autres résultats, cinq au plus ; à droite de leur nom, le dossier qui les contient, tronqué au tiers de la ligne pour laisser la place au nom (D448). Une archive porte « Extraire », `Ctrl + Entrée` ; après un verbe d'extraction, les archives passent en tête et Entrée extrait (D462) |
| Sélecteur de fenêtres | attention | E3 | `overlay` + `interactive` | `overlay` | Geste tenu : `SUPER + Tab` ouvre, chaque Tab avance, `Maj + Tab` recule, le relâchement de SUPER amène la fenêtre après le retrait du calque (D194, D200, D201) ; Échap ou un clic sur le voile annulent ; un tap bref ne montre rien. Clavier exclusif dès l'ouverture, calque invisible jusqu'au délai `delays.selecteur`, puis voile et flou instantané du lanceur en fondu par le compositeur (D192), la scène monte au ressort `window` (D193), sans cadre ni plaque de verre : la rangée et la légende sont posées sur le voile, comme les boutons du menu de déconnexion. Une rangée de vignettes figées des fenêtres des bureaux 1 à 4, de la plus récente à la plus ancienne, à hauteur fixe et largeur bornée (`[selecteur]`), qui défile au ressort `navigate` pour garder la sélection visible ; sous la rangée, médaillon, titre et « bureau n » aux libellés clairs du menu de déconnexion (D205, `texteClair` et `texteClairSurvol`), posés sur le voile. Vignettes : la vignette choisie en neutre pur, l'image seule, les autres grisées par l'opacité seule, sans teinte ni voile posés dessus, nettes par un filtrage par paliers et aux coins arrondis `radius.panel`, claires comme sombres (D212) ; l'écart entre vignettes est de 32 (`selecteur.ecart`). Légende centrée sous la rangée, titre à la taille des libellés du menu de déconnexion (échelon 4, moyen), coupé par « … » à la largeur visible de la rangée, sans jamais déplacer la rangée. Curseur : la vignette choisie grandit à `selecteur.agrandi` (1,15) et s'affiche en pleine image, les autres sont grisées à `selecteur.estompe` (0,5 d'opacité), sans plaque d'accent ni anneau (D211) ; le survol déplace la sélection, le clic valide (D191, D202) |
| Choix de partage d'écran | attention | E3 | `overlay` + `interactive` | `overlay` | Calque `dunei-attention-partage`, ouvert par la demande d'une application (L3-02, D421). Sans cadre ni plaque, à l'aspect du sélecteur de fenêtres : le titre « Partager l'écran » (échelon 5), trois onglets en texte seul (« Fenêtres », « Écran », « Zone », échelon 4, l'onglet montré en texte moyen et clair), puis les vignettes et leur légende. La vignette choisie grandit, les autres s'estompent, sans accent ; la première, la fenêtre la plus récente, est choisie d'avance. Les onglets se croisent en fondu au ressort `state`. **Le voile est flouté** (`glass.voile_flou`), exception propre à ce calque (D422). Flèches, Tab et `Maj + Tab`, Entrée partage, Échap refuse ; un clic sur une vignette partage, un clic sur le voile refuse. **Un clic sur « Zone » ouvre aussitôt le tracé** sur le calque de la capture ; au clavier, Tab montre l'onglet et Entrée trace (D424). Rien ne se valide avant un silence de `delays.gardeFrappe` depuis l'affichage. Le choix ne part qu'au retrait du calque, pour ne pas figurer dans la première image |
| Menu de déconnexion | attention | E3 | `overlay` + `interactive` | `overlay` | Cinq boutons de session sans plaque (voir « Le bouton de session »), ouverts par le logo de la barre ou `SUPER + Échap`, apparus depuis le centre au ressort `window`. Action destructrice en `error` une fois armée, jamais en accent |
| Demande d'autorisation | attention | E3 | `overlay` + `field` + `interactive` | `window` | Île à la forme de la presqu'île, qui s'efface dessous, au-dessus d'un plein écran, voile derrière (D225) : annonce (cadenas, titre), puis 460 px de large, vignette en verre, message et ligne d'état toujours présente, champ et « Autoriser » sur une rangée ; « Fermer » seul si le compte est verrouillé. Échap annule, un clic sur le voile ne ferme pas. Rien ne s'accepte pendant `delays.gardeFrappe`. À l'échec, vignette en `error` et une seule poussée du champ. **Doigt** (D245) : le libellé du champ est « Doigt ou mot de passe » pendant l'attente du doigt (10 s), une phrase tapée pendant l'attente est gardée et soumise dès que le mot de passe est demandé, et un doigt refusé se dit « Empreinte non reconnue. » sur la ligne d'état. Accordée : « Autorisé », puis repli. **Trousseau** (D260) : même île, titres « Ouvrir le trousseau », « Créer le trousseau » (deux saisies, la seconde sous « Confirmer », bouton « Créer ») et « Ouvrir la clé » ; bouton « Ouvrir » ou « Autoriser » selon la demande, message du démon affiché tel quel ; une demande polkit passe devant (D257). Textes reçus en texte brut |
| Verrouillage / connexion | attention | E0 | `overlay` + `text` + `field` | `spectacle` | Registre de spectacle ; la coque verrouille elle-même et dessine seule, de la chute à la remontée, `hyprlock` ne servant que de secours (D236). **Un seul rendu** : le bloc et la surface du verrou portent le même contenu, lié au même état, sans cession ni calque au-dessus du verrou. **Chute** : un bloc opaque à l'image du fond tombe du haut vers le bas, sans flou, au ressort `spectacle` sans rebond, la presqu'île pendue sous son bord et taillée dans son image (D228). **Apparition**, dans la surface du verrou : l'horloge monumentale (heures et minutes sur une ligne, minutes opaques) arrive plus grande que l'écran et recule de 3,4 à 1 en fondant, au ressort `spectacle` (D227) ; puis la date monte ; puis, s'il y en a un, le média monte en fondant. **Ni pastille ni nom** (D238). **Champ caché** tant que rien n'est tapé : la première touche l'ouvre depuis un rond, chaque touche ajoute un point, il se referme à vide, à Échap ou après 8 s sans frappe ; à l'échec ses points passent en `error` pendant la secousse, puis il se vide et se referme après `delays.verrouRefus`, sans message propre ; seuls un message de PAM et « Vérification impossible » s'affichent 3 s sous lui (D240). Seul le point qui arrive grandit. **Doigt** (D244) : rien au repos ; un doigt refusé fait paraître sous la date un glyphe d'empreinte Phosphor bold (`dunei-empreinte`), à la taille `medallionGlyph` et en `color.error`, avec la secousse du champ, puis il s'efface au ressort fondu `delays.verrouRefus`, sans texte. **Horloge en Fraunces** (D239). **Média** : une ligne sous la date, pochette carrée à coins arrondis, titre puis « · artiste », lecture seule, absente quand rien ne joue ; elle fond d'un morceau à l'autre. **Remontée** : le contenu se retire, le bloc, déjà mappé dessous, remonte au même ressort. Mouvement réduit : fondus, la presqu'île ne change pas de matière. **Couleurs par jetons, jamais de valeur écrite** : heures et date en `texteBureau`, minutes en `texteBureauSurvol` (D205), titre du média en `texteBureau` et artiste en `texteBureauSurvol`, champ en `surfaceBase` et `borderSubtle`, points en `texteBureau` et en `error` à l'échec, message en accent ; sans image de fond, le bloc est un aplat `surfaceBase`. **Calque** : le bloc `dunei-verrou` (couche `Overlay`, `order = -100`) reste mappé sous le verrou, c'est lui qui prend le relais au déverrouillage ; aucune notification, aucun popover ni aucune demande d'autorisation ne s'affiche au-dessus du bloc ou du verrou Au démarrage, un fond `surface-base` nu précède la coque, sans horloge (D410). Glyphe du doigt refusé : `verrou.empreinte`, 56 px (D412) |
| Menu contextuel | contextuel | E3 | `surface` + `row` | `reveal` | **Ni voile ni flou** de l'écran ; verre dépoli le jour comme la nuit (D85, D103). Part du point de clic, sans écart : son cadre s'y déploie et s'y replie, sans jamais estomper son verre, et sa fenêtre ne disparaît qu'au repos (D111, D352). Aucun contour de focus sur ses rangées : la rangée survolée se marque sur place (D88, D197, D461) |
| Popover, liste déroulante | contextuel | E3 | `surface` + `row` | `overlay` | Part de son élément déclencheur, à `space.scale[0]` sous lui ; glisse au lieu de se retourner (D88) ; le cadre naît sous le déclencheur, à hauteur nulle, et s'y replie, verre jamais estompé, dans le calque des popovers comme dans la fenêtre surgissante d'une liste déroulante (D111, D352) ; popover de réglage rapide : 288 px, élément joint dans l'en-tête seulement, mot de passe sans plaque, actions en texte seul sous `glassLine`, icône de la barre à l'accent et pleine tant qu'il est ouvert, un indicateur et non une sélection (D105, D197) ; rangées sous la plaque du curseur, glyphes, bascules et jauges sans plaque (D199) ; un seul popover de la barre à la fois, fermé 1,5 s après le départ du pointeur (D108) ; popover de la barre : le cadre naît sous l'icône et y retourne, ses bords partent d'un même ressort `overlay`, le contenu reste fixe et le cadre le découvre, le verre n'est jamais estompé, le disque de l'en-tête reste plein pendant un passage (D110 à D114) |
| Témoin de partage d'écran | contextuel | E3 | `surface` + `row` | `overlay` | Icône `screen-shared` de la barre, présente tant qu'un partage est en cours et absente sinon, en fondu. Son popover, de 288 px, au motif des réglages rapides, donne un bloc par partage : le glyphe, « Partage en cours », ce qui est partagé (« Écran partagé » si la coque ne l'a pas choisi elle-même) et « Arrêter » en texte seul (L3-02, D423) |
| Infobulle | contextuel | E3 | `surface` + `text` | `reveal` | Délai de 500 ms avant apparition (`delays.tooltip`, D82). Ne prend jamais le focus. Son cadre se déploie depuis le bord bas de sa cible et s'y replie, sans jamais estomper son verre ; sa fenêtre ne disparaît qu'au repos, une image vide présentée, pour que Hyprland ne fonde jamais un verre privé de flou (D352) |
| Notification | contextuel | E3 | `surface` + `text` + `icon` | `reveal` | Couleurs sémantiques fixes, hors thème. Décalage limité à 5. Au survol, une croix d'écart prend en fondu la place de l'heure, grise, puis à l'accent sous le pointeur seul, comme dans le panneau ; elle efface la notification pour de bon (D397). Un parcours en plusieurs étapes (clé USB) tient dans une seule notification qui change sur place, là où l'on a cliqué : textes en fondu `state`, actions repliées au ressort, jamais une seconde carte ; « Annuler » prend la place, sous le pointeur, de l'action destructrice qu'on vient de choisir (D446) |
| Voix des notifications | — | — | — | — | Deux voix, sons KDE Ocean (`ocean-sound-theme`) nommés par les jetons `[son]` : **Arrivée**, `dialog-warning`, brève et discrète, pour une notification normale ; **Urgence**, `message-new-instant`, plus longue, pour une critique (inversées à l'écoute, D185). Une notification ne sonne que si le panneau la garderait ; une mise à jour ne sonne que si la version remplacée a au moins une minute, ou si elle devient critique ; dans une rafale, seule la première sonne (2 s depuis le dernier son) ; « ne pas déranger » et le plein écran font taire les normales, jamais les critiques ; l'indice `suppress-sound` est respecté. Lecture par `pw-play`, rôle Notification, au volume du système multiplié par le curseur de la carte « Son » de Paramètres › Notifications (Activé, Volume de 0 à 100 % au pas de 5, aperçu au relâchement) (L2-68, D185 à D187) |
| Presqu'île latérale (panneau des notifications) | contextuel | E3 | `surface` + `row` | `reveal` | Encoche de bord, collée au bord droit sous la barre, 364 px de large, au verre de la presqu'île ; la forme bouge, la surface ne bouge pas (calque `dunei-panneau` de taille fixe, masque sur le corps). Hauteur du contenu, jamais sous 320 px ; au-delà de l'écran, la liste défile à la molette lissée sous l'en-tête et la bascule, fixes. De haut en bas : « Notifications » et « Tout effacer », lien rouge (`color.error`) en texte seul, sans plaque (D199), qui écarte les groupes en cascade (60 ms) ; la bascule à glyphe des notifications, **allumée quand elles sont actives** (cloche), éteinte sous « ne pas déranger » (cloche barrée), en fondu croisé, et **un seul libellé, l'état présent** (« Notifications actives » ou « Ne pas déranger », fondu croisé) ; les groupes par application, critiques en tête, deux lignes puis « N autres » en `textTertiary` ; au pied, sous un filet `material.glassLine`, « Réglages des notifications… » en texte seul, qui ouvre la page Notifications de Paramètres (D183) ; vide, une cloche et « Rien à traiter ». Une entrée se déplie, s'ouvre au clic (l'application d'origine) et s'écarte au survol ; Échap ferme ; liste à un seul arrêt de tabulation (D176 à D180) |
| Aide-mémoire des raccourcis | attention | E3 | `surface` + `text` | `reveal` | Encoche du bord bas, centrée, au verre de la presqu'île (`glass.presquile`), aux angles du bas évasés, sur un calque `dunei-raccourcis` de la couche Overlay et de taille constante (la forme bouge, la surface ne bouge pas, D132, D134), au-dessus d'un plein écran (D272). Ouverte par `SUPER + /` (`SUPER + SHIFT + code:60` sur `arrakis-core`, D273), refermée par la même touche, Échap ou un clic dehors ; elle prend le clavier et remplace la prise de tout autre calque ouvert. La forme sort du bord au ressort `window`, le contenu paraît en fondu quand il ne reste que `presquile.entree` à parcourir, et rentre sous `presquile.sortie` ; en mouvement réduit, seuls les fondus durent. De haut en bas : « Raccourcis » (échelon 3, `weightMedium`) et « Échap pour fermer » (échelon 1, `textTertiary`) sur une même ligne de base, puis quatre colonnes de groupes d'un seul tenant (D275) ; un titre de groupe en capitales, 12 px, `weightMedium`, `textTertiary` ; des lignes de 26 px, description en `textPrimary` à gauche, capuchons à droite. Lue en direct dans `hyprctl binds -j` (D271) |
| Historique du presse-papiers | contextuel | E3 | `surface` + `row` | `reveal` | Encoche du bord gauche, centrée en hauteur, au verre de la presqu'île (`glass.presquile`), aux angles de droite arrondis et aux angles du bord gauche droits, sur un calque `dunei-presse-papiers` de la couche Overlay et de taille constante (la forme bouge, la surface ne bouge pas, D132, D134), de 420 px de large, hauteur de dix rangées réservée. Ouverte par `SUPER + SHIFT + V` (D287), refermée par la même touche, Échap ou un clic dehors ; elle prend le clavier. De haut en bas : « Presse-papiers » et « 10 dernières copies » ; dix rangées numérotées de 1 à 9 puis 0, comme leurs touches (numéro, vignette pour une image, première ligne du texte ou « Capture L × H » / « Image L × H », âge relatif) ; aucun pied d'aide. Le curseur est la rangée courante, qui grandit (52 px contre 44, texte de 15 contre 13, vignette de 80 × 45 contre 64 × 36) et prend sa couleur, numéro à l'accent, les autres grisées, sans plaque ; chaque changement s'anime. Le survol ne déplace le curseur que sur un vrai mouvement du pointeur. Sans copie, une ligne grisée : « Aucune copie pour l'instant » (L2-31, D285, D288, D289) |
| Capture d'écran | attention | E3 | `surface` + `text` | `overlay` | Calque `dunei-capture` de la couche Overlay, posé une fois par écran, transparent, au masque vide hors capture (la surface ne change jamais de taille, D132) ; il prend le clavier dès l'ouverture et le pointeur dès que l'image figée est là. L'écran se fige (`ScreencopyView`) ; l'extérieur de la sélection est assombri au jeton `render.scrim` (noir à 0,55), **sans flou** : exception motivée aux overlays d'attention, car il faut voir ce qu'on capture. La sélection est un liseré d'un pixel réel à l'accent, aux angles du rayon des contrôles en zone et de `decoration:rounding` en fenêtre ; en zone, la taille en pixels réels (« 1280 × 720 », espaces insécables autour de « × ») s'écrit en `bureau.texteClair` sans plaque. Réticule en zone, flèche en fenêtre. Le voile paraît et s'efface au ressort `overlay`, la découpe d'une fenêtre glisse au ressort `reflow` et paraît au ressort `state`, la sélection de zone suit le pointeur sans ressort. `Print`, `SHIFT + Print` ; Échap, clic droit ou un second appui annulent ; `CTRL + Print` enregistre l'écran sans calque (L2-30, D300, D303, D304) |
| Halo du pointeur | contextuel | — | `overlay` | `spectacle` | Calque `dunei-pointeur` de la couche Overlay, posé une fois par écran, transparent, au masque vide, sans clavier, de taille constante et jamais retiré (D132, D134) ; aucune règle de flou, ni voile ni ombre : il ne suspend rien et laisse passer les clics. Ctrl gauche tenu seul 0,5 s fait partir, autour de la pointe du pointeur, trois anneaux de 3 px à l'accent, chacun sur un liseré `material.shade` d'un pixel de chaque côté, qui s'élargissent de 8 à 72 px au ressort `spectacle` en s'éteignant de l'opacité 0,9 à zéro, à 160 ms d'écart (jetons `[pointeur]`) ; environ 0,9 s en tout. Le halo ne suit pas le pointeur ; un nouvel appui le fait repartir de la nouvelle position, et seul l'écran qui contient le pointeur le montre ; il s'éteint d'un coup avant une capture de l'écran entier, pour ne pas s'imprimer dans l'image. Mouvement réduit : un seul anneau fixe de 40 px, au fondu `reduced`, tenu le temps de l'entrée du ressort `spectacle` (L2-36, D375) |

## Historique des versions

| Version | Date | Changement |
| --- | --- | --- |
| 0.76 | 2026-12-17 | Annexe E, barre système : l'avis des mises à jour, avant la cloche, à la pastille de la cloche, et son terminal flottant (L2-38, D376) |
| 0.77 | 2026-12-18 | Annexe E : rôles des pastilles de fenêtre (orange en bascule flottante/tuilée à glyphe d'état, vert en agrandissement) et nouveau composant « Encart des pastilles », révélé par la gouttière (L2-42, D381 à D383) |
| 0.78 | 2026-12-18 | Chapitre 2 : le passage jour/nuit en vague ; chapitre 6 : la vague dans `spectacle`, seule courbe à durée fixe permise (L2-86, D386) |
| 0.79 | 2026-12-19 | Annexe E : Dialogue modal précisé, Plan des écrans et Numéro d'écran ajoutés (L2-102, D390, D391) |
| 0.80 | 2026-12-19 | Notification : croix d'écart au survol des cartes (L2-70, D397) |
| 0.81 | 2026-12-19 | Page Apparence (L2-52) : septième teinte catégorielle, teintes voisines au sein d'un groupe de pages (D399) ; annexe E : Vignette de thème |
| 0.83 | 2026-12-21 | Section Presqu'île et annexe E : le sélecteur d'émojis, bande compacte, agrandi sans plaque, glyphes de catégories sans soulignement, repli sur « Copié » (L2-72, D402, D406) |
| 0.84 | 2026-12-22 | Verrouillage : fond nu au démarrage, glyphe du doigt refusé à 56 px (L2-105, D410, D412) |
| 0.85 | 2026-12-22 | Le prénom de JuneI est remplacé par « JuneI » dans tout le dépôt (D413) |
| 0.86 | 2026-12-27 | Couche 3 : lignes « Choix de partage d'écran » et « Témoin de partage d'écran », exception du voile flouté (L3-02, D421 à D424) |
| 0.87 | 2026-12-27 | Chapitre 12 : le navigateur est Firefox, aux couleurs système de DuneI (L3-20, D426 à D428) |
| 0.88 | 2026-12-27 | Chapitre 12 : kitty, exception écrite à la famille dominante pour le terminal (L3-11, D432) |
| 0.89 | 2026-12-27 | Chapitre 12 : Dolphin ; icônes des applications KDE, colonne pleine à l'accent (L3-12, D433, D434) |
| 0.90 | 2026-12-27 | Icônes et police des applications GTK, accordées à Dolphin (L3-29, D436) |
| 0.92 | 2026-12-28 | Chapitre 12 : Gwenview est la visionneuse d'images ; chapitre 2, la visionneuse sort de la règle du neutre pur (L3-14, D438) |
| 0.99 | 2026-12-29 | Annexe E, lanceur : les fichiers (L2-71, D448) |
| 0.101 | 2026-12-29 | Chapitre 12 : texte du cadre de Firefox à 15 px (D453) |
| 0.102 | 2026-12-29 | Chapitre 12 : les deux points ouverts sont tranchés (D454) |
| 0.103 | 2026-12-29 | Chapitre 2 : contrat à trois variables, planchers tenus à toutes les teintes, panneau de thème réalisé (L4-11, D455 à D458) ; annexe E : Nuancier |
| 0.104 | 2026-12-29 | Chapitre 2 : texte de la barre au meilleur contraste APCA, ou choisi pour chaque fond (L4-29, D459) |
| 0.105 | 2026-12-29 | Chapitre 7 et annexe E : une rangée de liste se marque sur place, en fondu, sans plaque qui glisse ; la souris retient la ligne du lanceur (L4-31, D461) |
| 0.106 | 2026-12-31 | Annexe E, lanceur : extraire une archive (L4-32, D462) |
| 0.107 | 2026-12-31 | Chapitre 2 : pas de cache de thème ; chapitre 9 : icônes-objet de Breeze, aucune à dessiner ; annexe C : recoloration côté Qt réglée (D464) |
| 0.108 | 2026-12-31 | Annexe C : fonds sémantiques des applications GTK gardés tels quels (D465) |
| 0.109 | 2026-12-31 | Chapitre 9 : couleurs des cinq icônes de dialogue, mot de passe neutre, limite de GTK en petite taille (D466) |
| 0.110 | 2027-01-01 | Chapitre 9 : règle du fond d'accent réécrite, l'icône se lit par son propre fond et non en monochrome (D467) |
| 0.111 | 2027-01-01 | Chapitre 13 : le fond d'écran original, neutre et chaud (L4-23, D468) |
| 0.100 | 2026-12-29 | Chapitre 12 : applications de palier D recensées, thème de Code - OSS (L3-25, D450, D451) |
| 0.98 | 2026-12-29 | Annexe E : une notification à étapes change sur place (L3-08, D446) |
| 0.97 | 2026-12-29 | Chapitre 12 : `htop` est le moniteur système, par exception (L3-19, D443) |
| 0.96 | 2026-12-29 | Chapitre 12 : le lanceur est la calculatrice, par exception (L3-18, D442) |
| 0.95 | 2026-12-29 | Chapitre 12 : le lecteur multimédia quitte les catégories à pourvoir (L3-17, D441) |
| 0.94 | 2026-12-28 | Chapitre 12 : Ark est le gestionnaire d'archives (L3-16, D440) |
| 0.93 | 2026-12-28 | Chapitre 12 : Firefox est le lecteur de documents, par exception (L3-15, D439) |
| 0.91 | 2026-12-28 | Chapitre 12 : KWrite est l'éditeur de texte, coloration syntaxique tirée de la palette catégorielle (L3-13, D437) |
| 0.82 | 2026-12-20 | Chapitre 9 : le curseur système, Bibata Modern au jour (Classic) et à la nuit (Ice), attente de macOS dans l'anneau de Bibata, taille 24, changement au passage de la vague (L2-43, D400, D401) |
| 0.75 | 2026-12-14 | Localiser le pointeur (L2-36) : ligne « Halo du pointeur » de la couche 3, overlay contextuel au ressort `spectacle`, calque `dunei-pointeur`, ondes à l'accent sur liseré, anneau unique en mouvement réduit ; chapitre 6, le registre `spectacle` nomme les ondes du halo (D375) |
| 0.74 | 2026-12-13 | Ombre de la fenêtre active (L2-35) : chapitre 5, une ombre en couche 1 ne dit que le focus, table des niveaux comprise ; chapitre 7, le modificateur `inactive` n'est plus le seul repère, l'ancienne phrase contraire retirée ; chapitre 8, couches 1 et 2, ombre marquée de la fenêtre active et légère des autres ; annexe A, l'interdit de l'ombre en couche 1 réécrit ; annexe C, ombre de la gouttière et flou de la couche 1 fermés ; annexe E, lignes « Fenêtre tuilée » et « Fenêtre flottante », jetons `window.shadow` (D374) |
| 0.73 | 2026-12-13 | Motif de l'application Paramètres : la barre latérale défile à la molette, lissée comme la page (D373) |
| 0.72 | 2026-12-13 | Barre de défilement superposée (L2-33) : annexe E, ligne de la couche 1 réécrite, deux modes, couleurs, jetons `defilement.*` et délai `delays.defilement` (D370 à D372) ; annexe C, le délai de la barre est validé à l'usage |
| 0.71 | 2026-12-08 | Creux du jour (L2-97) : chapitre 5, une piste n'est pas un champ le jour ; chapitre 7, `control-off` devient le jour `text-primary` translucide, piste de tous les contrôles, la vignette neutre exceptée (D368), l'exception des popovers (D199) s'étend aux jauges des Paramètres, et la partie remplie d'une jauge vise sa cible (D369) ; annexe E, Curseur, Jauge et Barre de progression |
| 0.70 | 2026-12-08 | Page Son (L2-66) : sixième teinte catégorielle et règle d'une teinte par page de Paramètres, groupe « Système » en Notifications, Son, Écran (D362) ; niveau vivant de la jauge (`Jauge.niveau`, D361) ; règle « Liste longue » accordée : repli à partir de deux rangées cachées, « Réduire la liste » (D365) ; `Ligne.uneLigne` (D366) |
| 0.69 | 2026-12-06 | Suites du mouvement (L2-59) : chapitre 6, mouvement réduit, une sortie finit dans son mode (D354) et une ligne qui sort d'une liste fond avant de rendre sa place (D355) |
| 0.68 | 2026-12-06 | Mouvement des surfaces surgissantes (L2-58) : annexe E, le cadre du menu contextuel, de la liste déroulante et de l'infobulle se déploie depuis son ancre et s'y replie sans estomper son verre, et leur fenêtre ne disparaît qu'au repos (D352) |
| 0.67 | 2026-12-05 | Suites du popover Bluetooth (L2-57) : chapitre 7, listes figées sous le pointeur (D346) et échec de ligne en `color.error` (D345) au motif du popover de réglage, bouton de recherche Bluetooth au Tab (D347) et grains de recherche en sourdine hors du curseur (D348), ligne inerte d'un appareil disparu pendant le gel et en-tête « Mes appareils » qui suit ses lignes (D351) ; annexe E, indicateur d'activité d'un bouton de recherche (D348) ; aucune mention de l'avertissement pour les échecs Bluetooth n'était à corriger |
| 0.66 | 2026-12-04 | Reliquats de L2-32 : filet de jour du bouton et de l'onglet fondu dans la plaque sous le curseur (D332), croix d'écart à l'accent sous le pointeur seul (D333), toasts hors du clavier (D334), « Actualiser » sans plaque au survol pendant la recherche (D335), focus au voisin d'écran après un retrait (D336) |
| 0.65 | 2026-12-04 | Recette de L2-32 (D327 à D330) : `GroupeClavier` relit ses membres une fois par tour de boucle ; Paramètres s'ouvre sur Notifications, groupe « Système » avant « Réseau » ; recherche Bluetooth au bouton seulement ; jauge marquée par sa partie remplie à l'accent pressé, chevron des dépliants à l'accent sous le curseur, médaillon, rouge destructeur et icônes d'application invariants |
| 0.64 | 2026-12-04 | Premier focus silencieux amendé (D321) : la première touche d'un popover ouvert à la souris ne fait que montrer le curseur et n'agit jamais ; Maj + Tab le montre aussi ; la jauge et la bascule se mettent hors de l'arbitre sous une zone qui marque (`marquePropre`) |
| 0.63 | 2026-12-04 | Navigation clavier (L2-32) : section « Clavier » (règle P2 et plaque K2, `GroupeClavier`, premier focus silencieux, marque des jauges et bascules, exception de la capture, `SUPER + Home`) ; chapitre 7 : l'aplat d'accent et l'inversion de L2-73 remplacés par P2 ; annexe E : ligne « Groupe clavier », jauge et bascule à glyphe (D317 à D326) |
| 0.62 | 2026-12-03 | Zone d'état (L2-15) : popover d'une icône tierce, avec pile, en-tête et curseur, au chapitre des popovers de la barre ; rendu d'une icône tierce dans la barre, à la section « Marques tierces » (D307, D309 à D312) |
| 0.61 | 2026-12-03 | Capture d'écran (L2-30) : exception motivée aux overlays d'attention (voile sans flou) et ligne « Capture d'écran » de l'annexe E (D300, D303, D304) |
| 0.60 | 2026-12-02 | Chapitre 7 : la jauge à icône muette (`Jauge.iconeCliquable`, D296) et le rebond de butée de la presqu'île, élargissement symétrique de 8 px au ressort `window` (D294) ; annexe E, ligne « Jauge » (L2-29) |
| 0.59 | 2026-12-02 | Historique du presse-papiers : dix rangées, la dixième notée 0, pied d'aide retiré (L2-31, D289) |
| 0.58 | 2026-12-02 | Annexe E : ligne « Historique du presse-papiers », encoche du bord gauche en couche Overlay qui prend le clavier, rangée courante agrandie sans plaque (L2-31, D285, D288) |
| 0.57 | 2026-12-01 | Chapitre 7 : composant « capuchon de touche » et glyphe Super dessiné ; annexe E : ligne « Aide-mémoire des raccourcis », encoche du bord bas en couche Overlay qui prend le clavier (L2-28, D271 à D277) |
| 0.56 | 2026-11-30 | Chapitre 2 : le plancher de contraste est garanti pour toute teinte permise, 22 teintes sur 72 étant interdites, et le fond d'écran fait proposer sa teinte ; annexe E : composants « Bouton point » et « Pastille d'accent » de la proposition de teinte (L2-26, D262, D263, D268) |
| 0.55 | 2026-11-29 | Demande d'autorisation : usage du trousseau (titres, boutons, priorité de polkit ; L2-25, D260) |
| 0.54 | 2026-11-29 | Verrouillage : glyphe d'empreinte `error` sous la date à un doigt refusé, rien au repos ; demande d'autorisation : libellés du doigt (« Doigt ou mot de passe », « Empreinte non reconnue. ») et phrase tapée gardée (L2-37, D244, D245) |
| 0.53 | 2026-11-28 | Verrouillage : échec en points `error` secoués sans message propre, seul le point qui arrive grandit, horloge en Fraunces (L2-22, D240) |
| 0.52 | 2026-11-28 | Chapitre 4 : le rôle « affichage » prend Fraunces variable (horloge du verrou), troisième famille réservée à ce rôle ; l'ancienne règle « pas de troisième famille » est amendée (L2-22, D239) |
| 0.51 | 2026-11-28 | Couche 3 et transitions : verrouillage en voie B, un seul dessinateur de la chute à la remontée, ni pastille ni nom, champ caché, média sous la date, couleurs par jetons (L2-22, D236 à D238) |
| 0.50 | 2026-11-26 | Couche 3 : ligne « Verrouillage / connexion » (chute, apparition au recul, cession, remontée, calques au-dessus du verrou ; L2-22, D226 à D229, D233) |
| 0.45 | 2026-11-23 | Ligne « Sélecteur de fenêtres » de la couche 3 : plus de cadre ni de plaque de verre, rangée et légende posées sur le voile, vignette choisie agrandie à 1,15 en pleine image et autres grisées à 0,5, écart 32, titre coupé sans déplacer la rangée, vignettes nettes par paliers (L2-80, D211, D212) |
| 0.46 | 2026-11-24 | Ligne « Sélecteur de fenêtres » : vignettes aux coins arrondis quelle que soit la capture, titre de la légende à l'échelon 4 moyen comme les libellés du menu de déconnexion (recette L2-80, D212) |
| 0.47 | 2026-11-24 | Ligne « Lanceur » de la couche 3 : la sélection suit le résultat visé (D216) |
| 0.49 | 2026-11-24 | Couche 3 : ligne « Demande d'autorisation », l'île de l'agent d'authentification (L2-24, D225) |
| 0.48 | 2026-11-24 | Section Presqu'île et annexe E : glissement hors du bord haut au démarrage et au plein écran (D220), fenêtre agrandie distincte du plein écran (D221) |
| 0.44 | 2026-11-23 | Chapitre 7 : composant « bouton de session » (vignette en verre, agrandi et teinté d'accent au curseur, autres gris, armé en `error`, sans plaque) ; ligne « Menu de déconnexion » de la couche 3 (D205, D209) |
| 0.43 | 2026-11-23 | Le sélecteur de bureaux quitte les overlays d'attention et le tableau des surfaces : L2-18 est retiré (D203) |
| 0.4 | 2026-10-10 | Version de référence |
| 0.4.1 | 2026-10-12 | Annexe D : la cible compositeur est un module Lua (Hyprland 0.56) |
| 0.5.1 | 2026-10-12 | Échelon 10 à 0,935 ; sémantiques jamais en fond de texte ; liens = signal court (D12) |
| 0.5 | 2026-10-12 | Échelons 10 et 11 relevés (0,93 / 0,97) ; texte quasi blanc sur l'accent ; sémantiques hors plafond ; rabattement à teinte préservée ; extraction paramétrée et achromatique signalé ; contrôles APCA ; annexes C et D |
| 0.6 | 2026-10-14 | Mouvement : septième transition `navigate`, symétrique comme `reflow` ; `generate_motion.py` produit Lua et JSON (D14 à D20) |
| 0.6.1 | 2026-10-14 | Annexe des fichiers : `deploy.py` et la cible `install` (D21) |
| 0.6.2 | 2026-10-14 | Typographie : graisse d'accentuation 550 ; Source Code Pro patchée Nerd en version statique ; `fonts.conf` généré et déployé ; hinting à l'annexe C (D22, D23) |
| 0.6.3 | 2026-10-14 | Annexe des fichiers : modules `ecrans.lua` et `machine.lua`, dossier `machines/` (D24, D25) ; annexe C, échelle de référence 1,25 (D27) |
| 0.7 | 2026-10-14 | Fenêtrage : plus de bordure, la fenêtre active se signale par le modificateur `inactive` ; dwindle ; ombre des flottantes à une couche ; rayon plein écran 0 ; annexe C, coins fermés et flou au lot 2 ; annexe D, modules `env`, `fenetres`, `regles` ; ch. 12, palier D sans bordure (D28 à D31) |
| 0.8 | 2026-10-15 | Clavier : grammaire des raccourcis du système, applications par rôle ; annexe D, modules `entree` et `clavier`, dossier `donnees/`, fragment `hyprland-binds.lua` (D33 à D37) |
| 0.9 | 2026-10-19 | Gouvernance : édition de `generated/` refusée au commit et à la fusion ; annexe D, crochet, contrôle GitHub et cibles du `Makefile` (D77) |
| 0.10 | 2026-10-22 | Chapitre 7 : l'anneau de focus est précisé, 2 px à l'accent autonome, couleur validée à l'écran (D81) |
| 0.11 | 2026-10-24 | Chapitre 7 : focus des rangées en contour intérieur, champ sans anneau, cran des contrôles et rôle `controlRaised`, un seul arrêt par liste et par barre d'onglets, formes à la manière de macOS ; annexe E : rangée, champ, bouton, case, interrupteur et onglets précisés, radio, jauge, bascule à glyphe, compteur, menu déroulant, champ de recherche, section dépliable, pastilles de fenêtre et indicateur d'activité ajoutés ; écart du délai de l'infobulle signalé (D82) |
| 0.12 | 2026-10-24 | Chapitre 7 : texte de `controlRaised` en `text-emphasis` (Lc ≥ 90) ; annexe E : infobulle à 500 ms, écart refermé, et pastilles de fenêtre sans transition `state`, puisqu'elles n'ont pas d'`Etat` |
| 0.13 | 2026-10-25 | Chapitre 2 : contrat révisé, une famille et un moment, planchers de contraste par rôle, deux échelles (nuit, jour de la dominante et jour thématisé), sémantiques par moment, chroma de la nuit thématisée à 0,014, exception du corps de texte dans le jour thématisé ; chapitre 5 : ombre au jour ; chapitre 7 : rôles `knob` et `control-off`, contour des contrôles blancs du jour, pastilles hors du moment (D83, D84) |
| 0.14 | 2026-10-25 | Chapitre 2 : seconde dérogation, bornée, du contraste (texte sur l'accent muet de l'état inactif au jour, Lc 41, plancher `on-accent-muted`) (D83) |
| 0.15 | 2026-10-25 | Chapitre 4 : texte de la coque en niveaux de gris ; chapitre 5 : matière tracée par un shader, aucune texture visible, verre de la coque (verre dépoli le jour, opaque la nuit, translucidité propre à la fenêtre de coque, rien d'opaque sur le verre au repos), champ clair et creusé par une ombre interne en mode clair ; chapitre 7 : aucun contour de focus dans un menu ; annexe E : placement des overlays contextuels, barre, rangée, champ, menu contextuel et popover précisés (D85 à D88) |
| 0.16 | 2026-10-26 | Annexe E : la barre système est transparente, sans matière ni couleur franche, texte sur bureau, 28 px (D89 à D92, D95) ; chapitre 5 : la translucidité ne cite plus la barre |
| 0.17 | 2026-10-31 | Annexe E : la presqu'île (encoche continue de 28px, matière E3, couche haute, rôle `accent-discret`) et les quatre bureaux (D96 à D98) |
| 0.18 | 2026-10-31 | Annexe E, barre système : survol réservé aux éléments cliquables (D100) |
| 0.19 | 2026-10-31 | Chapitre 9 : première tranche du thème d'icônes DuneI, table de correspondance et sources Phosphor, graisse bold retenue, écart de calage au pixel accepté (D101) |
| 0.20 | 2026-11-01 | Chapitre 5, verre de la coque : E3 en verre à 60 % le jour comme la nuit, sans sheen ni liseré ; ombre évidée sous la surface ; filet translucide `glassLine` et textes d'appoint d'un ton plus soutenus sur le verre (D103) |
| 0.21 | 2026-11-01 | Chapitre 7, formes : formes des fenêtres de réglages, jetons `reglages` (D104) |
| 0.22 | 2026-11-01 | Chapitre 7 : motif de la fenêtre de réglages (barre latérale à onglets, cartes, rangées, valeur copiable, sous-page) et du popover de réglage rapide ; annexe E : carte, rangée, valeur copiable, fenêtre de réglages (D105) |
| 0.23 | 2026-11-02 | Chapitre 2 : le jour thématisé et son exception (D84) portent la mention de son retrait jusqu'au lot 4 (D102, L2-50) |
| 0.24 | 2026-11-02 | Chapitre 2 : jour thématisé retiré (L2-50, D102) ; trois thèmes précalculés, couples retirés déclarés dans `theme.exclus`, repli sur la première famille qui offre le moment ; passage de l'échelle du jour thématisé et exception du corps de texte (D84) supprimés ; « quatre thèmes » devient « chaque thème » |
| 0.25 | 2026-11-03 | Chapitre 7 et annexe E : popovers de la barre exclusifs et fermés au départ du pointeur (D108) ; popover Bluetooth, appareil connecté gardé dans la liste et « Oublier » par chevron (D107) |
| 0.26 | 2026-11-04 | Chapitre 6 : le verre ne s'estompe jamais, fenêtre unique des popovers de la barre, table `[popover]`, un passage est une transformation d'une même surface, fondu du mouvement réduit seule exception ; composants : popover, icône de la barre, ligne de la section dépliable reportée à L2-58 (D110 à D115) ; annexe : colonne Transition du popover corrigée en `overlay`, comme le chapitre 6 et D112 |
| 0.27 | 2026-11-06 | Chapitre 2 : état actuel du fond d'écran, affiché sans extraction de teinte (D121, D122) ; annexe E : le bureau et sa transition d'image, interruptible (L2-27, D123) |
| 0.28 | 2026-11-07 | Chapitre 6 : `navigate` posé, environ 0,35 s, sans rebond (D130) ; section Presqu'île : changement de module en trois temps qui se chevauchent, surface fixe, mouvement de la galerie (D124, D125, D131) ; annexe E : la galerie de fonds dans la presqu'île et son relief (L2-60, D126) |
| 0.29 | 2026-11-07 | Section Presqu'île : surface de hauteur constante égale au plus grand module, ancien contenu qui s'efface sur place (D132, D133) ; annexe E : renvoi à D133 |
| 0.30 | 2026-11-08 | Chapitre 5 : verre propre de la presqu'île, 82 % le jour, 60 % la nuit (D137) ; popovers confirmés à 60 % ; chapitre 7 : colonne des fenêtres de réglages pleine hauteur, sans plateau détaché, verre à 90 % le jour et opaque la nuit (D136) |
| 0.31 | 2026-11-08 | Annexe E : alerte de batterie de la presqu'île, `warning` à 20 %, `error` à 5 % (D146) ; contrôle segmenté dont le segment non coché part de la transparence (D148) |
| 0.33 | 2026-11-09 | Valeur copiable : option `mono`, fausse dans les tuiles de la fenêtre Réseau (L2-65) |
| 0.32 | 2026-11-09 | Section dépliable : chevron animé par le ressort `reveal` dans les fenêtres de réglages ; composants `Courbe` et `Tuile` ajoutés à l'inventaire (L2-65) |
| 0.34 | 2026-11-10 | Annexe E : section dépliable dont le contenu déplie sa hauteur au ressort `reveal`, interrupteur dont le bouton glisse, pastilles de fenêtre en fondu au ressort `state` ; chapitre 7 : couleurs de l'onglet choisi de la barre latérale en fondu (recette 1 de L2-65, D157) |
| 0.35 | 2026-11-16 | Chapitre 7 : le motif de la fenêtre de réglages devient celui de l'application Paramètres (barre latérale à recherche et vignettes en verre, carte d'en-tête, relief « Doux », liste longue qui ne saute pas, sous-pages empilées) ; popover réseau à la règle des cinq (D165 à D167) |
| 0.36 | 2026-11-16 | Recette de l'application Paramètres. Chapitre 6 : section « Fenêtres » (le flou suit l'opacité, fondu d'entrée court au ressort `state`, la fenêtre Paramètres entre par le bas et sort sur place, une fenêtre attend le repli du popover qui l'ouvre) ; chapitre 7 : survol d'un bord à l'autre de la carte, liste longue interruptible et bâtie par passes, réseau protégé marqué du seul cadenas (D169 à D175) |
| 0.37 | 2026-11-17 | Annexe E : cloche de la barre et sa pastille (nombre, boule `error`, rien sous « ne pas déranger ») ; presqu'île latérale du panneau des notifications, à libellé d'état unique (L2-67, D176 à D181) |
| 0.38 | 2026-11-17 | Annexe E : la bascule du panneau des notifications est allumée quand elles sont actives, sous la cloche, et éteinte sous « ne pas déranger », sous la cloche barrée ; une bascule à glyphe dont le glyphe dit un état passe en fondu croisé (D182) ; le panneau prend un pied, « Réglages des notifications… » (D183). Chapitre 7 : la phrase d'état de la carte d'en-tête passe en fondu croisé ; la page Notifications porte son interrupteur dans l'en-tête, au sens du panneau (D184) |
| 0.39 | 2026-11-17 | Annexe E : voix des notifications, deux sons KDE Ocean, quand ils sonnent, carte « Son » de Paramètres (L2-68, D185 à D187) ; section dépliable : un repli finit d'un seul geste, le contenu remonte sous la tête et le ressort se pose sous le seuil de repos (D188) |
| 0.40 | 2026-11-20 | Règle générale « l'accent de sélection suit le curseur » (D191), ligne « Lanceur » de la couche 3 : fondu du compositeur, montée au ressort `window`, plaques sans ombre (L2-16, D190 à D196) |
| 0.41 | 2026-11-21 | Chapitre 7 : la règle « l'accent de sélection suit le curseur » appliquée à toute la coque (un arbitre `VueCurseur` par vue, la plaque d'accent plate comme seule marque à la souris comme au clavier, indicateurs distincts, contrôles isolés par `ZoneCurseur`, inversion sur la plaque, destructif en rouge, popovers sans plaque autour des petits contrôles) ; focus sans anneau ni contour orange ; annexe E : rangée, bouton, onglets, curseur, jauge, bascule à glyphe, menu, popover et panneau des notifications mis à jour (L2-73, D197 à D199) |
| 0.42 | 2026-11-21 | Ligne « Sélecteur de fenêtres » de la couche 3 : geste tenu, calque invisible jusqu'au délai, rangée de vignettes figées qui défile, neutre pur limité à l'image, plaque d'accent sans anneau ; grammaire des raccourcis : dérogation du geste tenu, `SUPER + Maj + Tab` non lié (L2-17, D200 à D202) |
