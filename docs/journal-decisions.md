# DuneI — Journal des décisions

Historique des arbitrages, de leur raison, et des dérogations accordées. Il ne sert pas à travailler, mais à comprendre pourquoi une règle existe le jour où quelqu'un voudra la changer. **Une dérogation non écrite est un défaut.**

Chaque entrée : date · décision · raison · documents touchés.

## Décisions du cadrage — 2026-10-10 au 2026-10-12

Reprises du document de périmètre et de backlog. Aucune ne se rouvre pendant la 1.0.

| # | Décision | Raison |
| --- | --- | --- |
| C1 | La 1.0 est une machine de référence, pas une flotte | La flotte n'exige aucune réécriture : le moteur de thème est déjà paramétré par teinte |
| C2 | La machine principale peut casser ; les trous durables, non | Contrainte de séquencement, pas de périmètre |
| C3 | Le jeu sort de la 1.0 ; un jeu est une fenêtre lambda de couche 2 | Supprime un lot entier sans rien coûter au reste |
| C4 | Le budget de rendu et les paliers matériels sont supprimés | Ajoutait du travail pour rien ; on ne se restreint pas sur l'apparence |
| C5 | Le chantier fonctions système est dissous entre socle et coque | Il confondait le service, offert, et le contrôle, qui est notre travail |
| C6 | Stratégie de coque maison sur socle existant | Seule stratégie qui rend la bible opposable ligne par ligne |
| C7 | L'emprunt de code est autorisé, l'emprunt de design est interdit | Un design tiers entre en conflit silencieux avec la bible |
| C8 | On prend la suite applicative de la famille dominante, pas son bureau | Le bureau introduirait une identité étrangère |
| C9 | L'écran de réglages est écrit par nous, panneau par panneau | L'application de réglages du bureau est trop étrangère |
| C10 | L'impression est la seule exception à un outil tiers visible | Très mauvais investissement pour un écran vu deux fois par mois |
| C11 | Pas de phase de mise en beauté | La coque naît thématisée, écrite au-dessus des tokens |
| C12 | Le regard peut refuser, il ne peut pas ajouter de règle | Sans quoi les règles se multiplient et le système devient invérifiable |
| C13 | Distribution de base : Arch Linux. Compositeur : Hyprland | Tranchés au lot 1 (L1-01, L1-11) |

## 2026-10-12 — Démarrage du lot 1

### D1 · Hyprland se configure en Lua

Hyprland 0.56 utilise `hyprland.lua` (API `hl.*`). La syntaxe hyprlang du carnet était périmée : c'était un défaut de documentation. Les générateurs produiront des modules Lua. Bonus : les ressorts natifs (`type = "spring"`) servent le principe 5.
*Touché : carnet 0.2, bible 0.4.1 (annexe D), backlog 1.1 (L1-24).*

### D2 · On part de la configuration générique, remplacée feature par feature

Aucun choix logiciel du carnet n'est figé. La machine garde la configuration générique de Hyprland, `sddm` et `kitty` ; chaque feature remplace un morceau, après validation. Les paquets du carnet (`foot`, `greetd`, échelle 1,25) deviennent des propositions.
*Raison : garder la machine utilisable à chaque étape (règle C2) et ne rien décider à l'aveugle.*
*Touché : carnet 0.2, note de direction 1.1.*

### D3 · Structure du dépôt et déploiement

L'arborescence du carnet vit à la racine du dépôt `DuneI`, à côté de `docs/`. Déploiement : **liens symboliques** pour `config/` (écrit à la main), **copies** par `make install` pour `generated/`.
*Touché : carnet 0.2.*

### D4 · Polices depuis les dépôts officiels Arch

`adobe-source-sans-fonts` et `ttf-sourcecodepro-nerd`. Aucune police versionnée dans le dépôt.
*Touché : carnet 0.2.*

### D5 · Abstraction maximale du matériel

Tout ce qui dépend du matériel (sortie, échelle, périphériques nommés) vit dans `config/hypr/machines/<nom-d-hôte>.lua`. La configuration commune ne connaît aucun matériel.
*Touché : carnet 0.2.*

### D6 · Git : une branche par feature, une PR, fusion par le propriétaire

Claude crée la branche, commit et ouvre la PR ; JuneI fusionne.

### D7 · Versionnage des documents : git + table d'historique, pas de dossier d'archive

Un dossier d'archive dupliquerait ce que git conserve déjà, et deviendrait une deuxième source à maintenir. À la place : chaque document porte un numéro de version et une table « Historique des versions » en fin de fichier, et l'état complet de toute version passée se retrouve par `git log -p -- <fichier>`. Une étape majeure (fin de lot) reçoit une **étiquette git** (`lot1`, `lot2`…).

### D8 · Audit de la chaîne de thème reçue

Fichiers reçus : `tokens.toml` (v0.3.0), `generate_tokens.py`, `extract_hue.py`. **Manquent : `motion.toml`, `generate_motion.py`.** Le générateur tourne et produit ses six cibles, mais s'écarte de la bible sur les points suivants. Correction : L1-22 ; aucune ne se tranche sans validation.

**Écarts avec une règle de la bible**

| # | Constat | Règle touchée |
| --- | --- | --- |
| A1 | Le rabattement de gamut écrête chaque canal RGB séparément, ce qui **décale la teinte**. 72 couleurs sur 720 (accent, catégorielles, sémantiques, sur les 72 teintes possibles) sont hors gamut et dérivent | Ch. 2 : rabattement en préservant la teinte |
| A2 | **APCA du corps de texte : Lc 75** (`text-primary` sur `surface-panel`), soit au plancher de rejet et loin de la cible Lc 90. `text-secondary` : Lc 53 | Ch. 2 : cible Lc 90 |
| A3 | **`on-accent` sur `accent` : Lc 27** — texte sombre sur accent à L 0,53, illisible | Ch. 7 : sélectionné actif |
| A4 | Aucun contrôle APCA dans `check()`, alors que la recette étage 1 l'exige | Ch. 11, étage 1 |
| A5 | Valeurs en dur dans le générateur : ombres `rgba(0,0,0,0.36)`, chroma de `on-accent` (0,020), `+ 0.35` de l'opacité désactivée, décalages catégoriels et teinte de repli recopiés dans `extract_hue.py` | Annexe A : aucune valeur en dur |
| A6 | Luminosité de l'accent calculée comme `categorical.lightness_step − 2` : couplage accidentel. Il faut des tokens explicites (remplissage échelon 7, autonome échelon 9) | Ch. 2 : deux versions de l'accent |
| A7 | Les sémantiques passent par le plafond 0,16 : `error` (c = 0,19) est écrêté silencieusement | Ch. 2 : invariants sémantiques |
| A8 | Contrôle de parité des hauteurs en « pair », alors que la règle est « multiple de 4 » (`height_multiple = 4`) | Ch. 3 |
| A9 | Le CSS contient des noms de composants (`.sidebar`, `.inspector`, `.pane`) | Ch. 11 : jamais de nom de composant |
| A10 | Les indices d'élévation sont écrits en dur dans les émetteurs KDE/GTK au lieu de lire `[elevation]` | Ch. 11 : une source |
| A11 | Nom `DuneOS` / préfixe `duneos` / thème d'icônes `DuneOS` | Ch. 13 : `DuneI` / `dunei` |
| A12 | `[fleet.arrakis-core]` avec `tier` : paliers supprimés (C4), machine réelle `caladan`, et la teinte machine doit vivre dans la surcharge, pas dans la source | Ch. 2 : surcharge ; ch. 13.4 |
| A13 | Repli achromatique : teinte imposée, alors que la bible laisse le choix à l'utilisateur | Ch. 2, règle 3 |

**Défauts techniques**

| # | Constat |
| --- | --- |
| T1 | Couleurs passées en chaîne `oklch(...)` puis re-parsées par expression régulière — fragile |
| T2 | Section `[General]` émise deux fois dans `kdeglobals` |
| T3 | Contrôle d'écart angulaire sans le bouclage 360° |
| T4 | `extract_hue.py` : quantification pouvant rendre 360 au lieu de 0 ; dépend de `python-pillow` et `python-numpy` non installés |
| T5 | Sortie dans `build/` au lieu de `generated/` ; pas d'avertissement « généré » sur `tokens.json` |
| T6 | Aucune cible Hyprland, aucune cible fontconfig |

**Points de design à trancher** (ce ne sont pas des défauts de code)

- `chroma_scale` borné à 0,8–1,2, alors que la bible annonce « du presque neutre au franc ».
- `states.focus.ring_offset = 2` contre « décalage −1 » sur les rangées (annexe E) — le commentaire le prévoit, à générer explicitement.
- A2 et A3 se corrigent en changeant des échelons de l'échelle de luminosité ou les rôles — c'est une décision de design.

## 2026-10-12 — Chaîne de thème

### D9 · Contraste : T1 + A1

Mesures APCA : en mode sombre, le contraste du texte dépend presque uniquement de la clarté du texte ; assombrir le fond ne rapporte qu'un ou deux points.
- **T1** — haut de l'échelle relevé : échelon 10 de 0,85 à **0,93**, échelon 11 de 0,95 à **0,97**. Corps de texte Lc ≈ 90 sur toutes les teintes (contre 75).
- **A1** — texte quasi blanc (L 0,99) sur l'accent de remplissage, qui reste à l'échelon 7 comme le prescrit la bible. Lc 78–80 (contre 27).

Écartés : T2 (l'emphase ne se distinguait plus que par la graisse), A2 (accent assombri, plus terne). Aucune variante à texte sombre sur l'accent n'atteint le plancher : Lc 63 au mieux.
*Touché : tokens.toml (L1-22), bible ch. 2 (table de l'échelle).*

### D10 · Générateur découpé en paquet modulaire

`generate_tokens.py` devient un point d'entrée ; la logique vit dans `dunei_theme/` — `color`, `model`, `checks`, et `emitters/` à raison d'une cible par module. Raison : règle de modularité, et permettre à plusieurs agents de travailler en parallèle sans conflit. Le découpage est vérifié par instantanés : les 6 cibles × 4 teintes sont identiques à l'octet près à la version reçue.

Tests en `unittest` (bibliothèque standard) : aucune dépendance ajoutée.

### D11 · Chaîne de thème remise en conformité (L1-22, L1-24)

Travail mené en quatre branches parallèles, puis fusionné et vérifié (28 tests). État des écarts de D8 :

| # | Statut | Comment |
| --- | --- | --- |
| A1 | Corrigé | `color.fit_gamut` : dichotomie sur le seul chroma, L et H fixes. 5 couleurs des instantanés changent, toutes hors gamut ; l'accent bronze passe de 49° à 55° |
| A2, A3 | Corrigés | D9 appliquée : échelons 10/11 à 0,93/0,97 ; texte sur accent L 0,99, C 0,004 (chroma maximal dans le gamut à cette luminosité, toutes teintes) |
| A4 | Corrigé | `color.apca_lc` (0.0.98G-4g) ; `checks.contrast` alerte sous le plancher et sous la cible |
| A5 | Corrigé | Ombres, opacité désactivée, texte sur accent, paramètres d'extraction : tout est token |
| A6 | Corrigé | Section `[accent]` : `fill_step = 7`, `standalone_step = 9` |
| A7 | Corrigé | Sémantiques hors plafond ; rabattues à la conversion |
| A8 | Corrigé | Hauteurs contrôlées en multiple de `height_multiple` |
| A9 | Corrigé | Le CSS émet `--breakpoint-*`, plus aucun nom de composant |
| A10 | Corrigé | Émetteurs KDE et GTK lisent `[elevation]` et les rôles |
| A11 | Corrigé | `DuneI` / `dunei` partout |
| A12 | Corrigé, **dérogation** | `[fleet]` et les paliers supprimés ; la teinte machine relèvera de la surcharge (L4-08). Voir ci-dessous |
| A13 | Corrigé | Image achromatique signalée (code de retour 3, `--json`), teinte de repli proposée, choix laissé à l'utilisateur |
| T1 | Corrigé | Les couleurs circulent en `Oklch`, plus de re-parsing de chaînes |
| T2 | Corrigé | Une seule section `[General]` dans `kdeglobals` |
| T3 | Corrigé | Écart angulaire avec bouclage 360° |
| T4 | Corrigé | Quantification dans [0, 360) |
| T5 | Corrigé | Sortie dans `generated/` ; `tokens.json` porte la clé `_generated` |
| T6 | Corrigé pour Hyprland | `hyprland-tokens.lua` ; fontconfig reste à faire (L1-19) |

**Choix faits pendant la correction**

- **Module Hyprland = table retournée**, appliquée par `hl.config(require(...))` : données pures, surcharge possible par la machine, testable sans Hyprland.
- **Bordure inactive = `border-subtle`** (échelon 4), le même que la sélection inactive. `border-default` aurait concurrencé l'accent sur le bureau à L 0,14.
- **Épaisseur de bordure = `states.focus.ring_width`**, sans nouveau token : la bordure active est l'anneau de focus de la fenêtre.
- **Ombres libadwaita** : `shade_opacity = 0.36` et `overlay_outline_opacity = 0.50`, distincts de `edge_shadow_opacity` (0,12, liseré d'un pixel) pour ne rien changer au rendu sans validation. Rapprochement éventuel inscrit à l'annexe C.
- **`[extraction]`** dans `tokens.toml` : les dix paramètres de l'extracteur.
- **`tokens.toml` passe en 0.4.0.**

**Dérogation — suppression de `[fleet]` sans période d'obsolescence.** La gouvernance (bible ch. 11) veut qu'un token retiré reste déclaré et marqué obsolète pendant une version mineure. `[fleet]` n'avait aucun consommateur : aucun générateur ne la lisait. La garder n'aurait protégé personne. *Périmètre : cette section seule. **Validée le 2026-10-12 (D12).***

**Reste ouvert** : corps de texte sur `surface-raised` à Lc 89,6–89,9, soit 0,1 à 0,4 sous la cible (voir annexe C de la bible).

### D12 · Arbitrages validés après la revue du thème final

Validés par JuneI après revue de l'aperçu ; révisables à mesure que les fonctionnalités s'implémentent.

1. **Échelon 10 à 0,935** (au lieu de 0,93) : corps de texte Lc ≥ 90 sur E1, E2 et E3, vérifié sur les 72 teintes — plus aucun avertissement APCA.
2. **Les couleurs sémantiques ne servent jamais de fond à du texte.** Texte, bordure, icône seulement. Une action destructrice = texte et bordure `error` sur surface neutre. Raison : aucun texte n'atteint le plancher sur `warning`, `success`, `info` (Lc 59 au mieux), et `error` plafonne à Lc 75 en texte clair. Les fonds pleins de libadwaita (bouton destructif, bandeaux) seront traités avec la cible GTK 4 (L4-03).
3. **Les liens sont un signal court** : accent autonome accepté à Lc 51–57, sans seuil propre. La lecture continue reste en `text-primary`.
4. **Dérogation `[fleet]` validée** (voir D11).

*Touché : tokens.toml, bible 0.5.1 (ch. 2, annexe C), backlog 1.3 (L4-03).*

## 2026-10-13 — Mouvement (L1-23)

### D13 · Ressorts : vocabulaire Hyprland, `speed` sans effet

1. **Les clés suivent Hyprland installé**, pas le wiki : `dampening` dans `hl.curve`, `spring =` dans `hl.animation` (le wiki récent écrit `damping` et `curve =`). Raison : Hyprland est la référence qui s'exécute ; `motion.toml` et son générateur adoptent les mêmes noms. Décidé par JuneI.
2. **`speed` n'agit pas sur un ressort.** Lu dans les sources des versions installées (hyprutils 0.14.2, Hyprland 0.56.2) : la boucle d'animation n'appelle que `getCurveStep()`, et pour un ressort le pas est le temps réel écoulé ; `speed` ne sert qu'aux courbes de Bézier (`getPercent()`). `hl.animation` l'exige pourtant (> 0, ≤ 100) : le générateur écrira `speed = 1` devant chaque ressort. À revérifier à chaque mise à jour de Hyprland.
3. **Banc de mouvement conservé** (`proto/motion/`) comme outil de réglage, au-delà du prototype jetable : pas atomiques, saisie exacte, reprise de `export.toml`.

*Touché : proto/motion/, journal.*

### D14 · Une septième transition, `navigate`

Le changement de bureau n'entrait dans aucune des six transitions : ce n'est ni un réagencement, ni une
surface qui entre. `navigate` déplace la vue d'un bureau à l'autre, en translation pure. Comme `reflow`,
elle est symétrique, et sans dépassement. Réglée au ressenti dans le banc : m 0,30, k 600, c 30 (ζ 1,12,
186 ms). Elle reste plus courte que le seuil d'environ 300 ms au-delà duquel un changement de vue se lit
comme une coupure ; le ressenti de JuneI prime.

### D15 · Cibles du mouvement : Lua et JSON, CSS reporté

`generate_motion.py` produit `generated/motion.lua` pour Hyprland et `generated/motion.json` pour la future
coque Quickshell. Aucun consommateur CSS n'a encore besoin des ressorts : la cible CSS sera ajoutée le jour
où il en existera un, par un module de plus dans `dunei_motion/emitters/`.

### D16 · Correspondance entre Hyprland et les transitions DuneI

Chacun des 27 éléments d'animation de Hyprland 0.56.2 (les 26 éléments terminaux et `global`) est associé
explicitement à une transition dans `[hyprland]`, pour qu'aucun ne retombe sur la courbe par défaut de
Hyprland. Fenêtres sur `window` en `popin 90%`, déplacements sur `reflow`, bureaux sur `navigate` en
`slide`, bureau spécial et couches sur `overlay`, menus surgissants sur `reveal`, bordures et états sur
`state`, extinction et nouvel écran sur `spectacle` ; les rotations de dégradés sont désactivées. Les
amplitudes `popin 90%` et `popin 96%` sont des valeurs de départ, à ajuster au branchement.

### D17 · Paquet `dunei_motion`, séparé de `dunei_theme`

Le mouvement n'a aucune donnée commune avec la couleur. Il a son propre paquet, construit sur le même
modèle (modèle, contrôles, une cible par module, registre `TARGETS`) et partageant le même `Makefile`.

### D18 · Règles de la bible bloquantes ; mouvement réduit par `apply(reduced)`

Toute infraction aux règles du chapitre 6 empêche la génération : les valeurs sont peu nombreuses, réglées
au banc, et un avertissement finit toujours par être ignoré. Les listes de transitions autorisées à dépasser
ou à échelonner sont des données de `[rules]`, pas du code. Le mouvement réduit est choisi par
`require("modules.motion").apply(true)`, appelable depuis un fragment chargé après le point d'entrée,
plutôt que par une variable globale qui aurait dû être définie avant le fragment machine.

### D19 · Mouvement réduit : les styles immobiles sont conservés

Sans style, Hyprland applique `popin` aux fenêtres et `slide` aux bureaux : un style vide n'est donc pas
toujours immobile. En mouvement réduit, un élément garde son style normal s'il ne déplace rien (`fade` du
bureau spécial, par exemple) ; un élément de fenêtre ou de bureau sans style doit recevoir un remplacement
dans `[hyprland_reduced]`, sinon la génération est refusée. Raison : la bible interdit tout déplacement en
mouvement réduit, et le bureau spécial aurait glissé. Arbitré pendant l'implémentation, le 2026-10-14.

### D20 · Bornes de Hyprland et mouvement réduit vérifié sur la sortie

1. **Masse ramenée à 1.** `hl.curve` de Hyprland 0.56.2 refuse une masse, une raideur ou un amortissement
   inférieur ou égal à 0,5 ; `state` (m 0,50) et `navigate` (m 0,30) auraient été rejetées, entraînant neuf
   animations, dont `global`. Multiplier m, k et c par un même facteur ne change pas le mouvement : le
   générateur émet donc m 1, k ÷ m et c ÷ m (`navigate` devient m 1, k 2000, c 100), et `motion.toml` garde
   les valeurs du banc. Toute courbe émise sous la borne est refusée à la génération.
2. **Immobilité contrôlée sur la sortie.** Le contrôle du mouvement réduit porte sur chaque animation
   réduite telle qu'elle sera émise, et non plus sur la seule source. `windowsMove`, `zoomFactor` et
   `monitorAdded`, qui déplacent ou agrandissent quel que soit leur style, doivent y être désactivés ;
   `monitorAdded` l'est désormais, car il zoomait tout l'écran de 2× à 1× à l'arrivée d'un écran.
3. **Clés et types contrôlés.** Une clé inconnue (`phse`, `stlye`) ou une valeur du mauvais type (`"1100"`)
   produit un message au lieu d'être ignorée ou de provoquer une trace Python ; un fichier mal encodé est
   signalé comme illisible.

Raison : constats de la relecture finale de la branche, vérifiés dans la source de Hyprland v0.56.2
(`LuaBindingsConfigRules.cpp`, `Monitor.cpp`). Arbitré pendant l'implémentation, le 2026-10-14.

*Touché : motion.toml, dunei_motion/, generate_motion.py, generated/motion.*, config/hypr/modules/motion.lua, Makefile, tests/, bible ch. 6, backlog, carnet, notes de direction, proto/motion/README.md, spec et plan du mouvement.*

## 2026-10-14 — Branchement Hyprland (L1-24)

### D21 · Le point d'entrée DuneI charge la configuration générique en premier

`~/.config/hypr/hyprland.lua` devient un lien vers `config/hypr/hyprland.lua`, qui charge d'abord
`generique.lua`, l'ancienne configuration générique de la machine, puis les jetons, puis le mouvement.
Ce qui est chargé en dernier l'emporte : DuneI remplace ce qu'il couvre, et le reste continue de
fonctionner. `generique.lua` reste hors du dépôt, conformément à la règle « rien de la machine bricolée
n'entre par copie » ; chaque feature en retire le morceau qu'elle remplace, jusqu'à sa disparition.

La bascule est faite une seule fois par `make install`, de façon atomique : Hyprland recharge seul
quand un fichier qu'il surveille est réécrit ou supprimé, et ne doit jamais trouver `hyprland.lua`
absent. Il surveille les fichiers eux-mêmes et non leurs noms : la bascule, qui conserve le fichier
générique sous un autre nom, ne déclenche pas de rechargement, d'où un `hyprctl reload` unique après la
première installation. Le retour arrière est un seul renommage, pour la même raison. Le script refuse
toute situation qu'il n'a pas créée lui-même avant de modifier quoi que ce soit, ainsi qu'un arbre de
travail secondaire et un `hyprland.conf` orphelin (relecture finale, vérifiée dans `ConfigWatcher.cpp`).

Raison : garder la machine utilisable entre deux features tout en versionnant le point d'entrée dès
maintenant. Décidé par JuneI (options A et A du brainstorming du 2026-10-14).

Validation à l'écran (2026-10-14) : bordures, coins, gouttières, ouverture et fermeture des fenêtres,
glissement des bureaux, fondu du bureau spécial et lanceur validés par JuneI, sans retouche de
`motion.toml`. Un délai perçu à l'ouverture des fenêtres a été examiné : il persiste avec les
animations `windowsIn` et `fadeIn` coupées, et vient donc du temps que met l'application à produire sa
première image, non de DuneI. Pour mémoire, Hyprland intègre les ressorts de façon analytique et ignore
`speed` pour eux ; `dunei-window-in` atteint 90 % en 183 ms à 60 Hz, contre 200 ms pour l'ancien
ressort générique.

*Touché : config/hypr/hyprland.lua, deploy.py, Makefile, tests/, carnet, backlog, notes de direction, bible (annexe).*

## 2026-10-14 — Polices (L1-19, L1-20)

### D22 · `fonts.conf` est généré depuis les jetons

`tokens.toml` porte, à côté des noms canoniques, les familles réellement installées (`[type.installed]`)
et le rendu (`[type.rendering]`). La cible `fonts.conf` de `dunei_theme` en tire l'indirection, la
chaîne de repli et le rendu ; `make install` la copie vers
`$XDG_CONFIG_HOME/fontconfig/conf.d/50-dunei.conf`, lu avant les préférences d'Arch, ce qui laisse
`fontconfig/fonts.conf` libre pour des réglages personnels. Une valeur de rendu hors des constantes de
fontconfig arrête la génération sans rien écrire. `deploy.py` gère désormais une liste de destinations,
toutes inspectées avant la moindre modification.

Raison : avant cette décision, `Source Code Pro` était servi par Noto Sans Mono, `Source Sans 3` par sa
version statique, et `Noto Sans CJK` n'existait pas, sans aucun message. Une seule source empêche les
noms de dériver, et un test interroge le vrai `fc-match`. Décidé par JuneI (brainstorming du
2026-10-14).

### D23 · Choix des familles, du rendu et de la graisse d'accentuation

- **Monospace** : `SauceCodePro Nerd Font Mono`, qui garde une cellule par pictogramme.
- **Familles génériques** : `sans-serif` et `monospace` mènent aux familles DuneI ; `serif` n'est pas
  touché, pour qu'un document qui demande du serif le garde.
- **CJK** : `Noto Sans CJK JP` par défaut ; un texte balisé avec sa langue garde sa variante.
- **Rendu** : niveaux de gris, `hintslight`, sous-pixel désactivé. Le passage à `hintnone` reste un point
  de l'annexe C ; à l'échelle 1,5, l'écart est négligeable.
- **Graisse d'accentuation : 550.** Jugée à l'écran, 500 était trop discret. La bible prévoyait 500 ou
  600 ; 550 est l'affinage que permet la police variable. Le monospace, statique, rend 550 en 600 —
  sans conséquence, la bible n'accentuant pas le monospace.
- **Écart avec la bible** : « Source Code Pro variable, patchée Nerd Font » n'existe pas, Nerd Fonts
  patche la version statique. Sans conséquence pour les mêmes raisons. La bible est corrigée.

Raison : options recommandées et retenues par JuneI pendant le brainstorming et la validation à
l'écran du 2026-10-14.

Validation à l'écran (2026-10-14) : page d'aperçu dans Firefox (échelle, chiffres tabulaires,
monospace et pictogrammes Nerd, japonais, emoji, symboles) validée par JuneI, avec la graisse
d'accentuation portée de 500 à 550. Piège rencontré : `firefox --headless` ignore les graisses des
polices variables et affiche tout en Regular, ce qui a d'abord fait conclure à tort que Firefox ne les
gérait pas ; une fenêtre réelle les rend correctement. Une graisse ne se juge que dans une fenêtre
réelle.

*Touché : tokens.toml, dunei_theme/emitters/fontconfig.py, generate_tokens.py, deploy.py, Makefile, generated/fonts.conf, generated/tokens.css, tests/, carnet, bible (ch. 4, annexes C et fichiers), backlog, notes de direction.*

## 2026-10-14 — Écran et échelle (L1-17)

### D24 · Le fragment machine est lu par le Lua, depuis `/etc/hostname`

`config/hypr/modules/machine.lua` lit le nom d'hôte au démarrage de Hyprland et charge
`machines/<nom>.lua` en dernier, pour qu'il l'emporte sur tout ce qui précède. Le nom n'est accepté que
s'il ne contient que des lettres, des chiffres et des tirets. Une machine sans fichier applique les
seules règles communes ; une erreur dans un fichier machine existant remonte dans Hyprland au lieu
d'être ignorée, faute de quoi une faute de frappe rendrait silencieusement la machine générique.
`make install` lie `config/hypr/machines` sous `~/.config/hypr/machines`.

L'alternative écartée : `deploy.py` résout le nom d'hôte à l'installation et lie le fichier sous un nom
fixe. Raison : le choix reste dans la configuration, où il se lit, et rien n'est à réinstaller si le nom
d'hôte change. L'API `hl` n'expose pas le nom d'hôte, mais la bibliothèque standard de Lua est chargée.
Décidé par JuneI (approche A du brainstorming du 2026-10-14).

### D25 · Écrans inconnus étendus à droite ; XWayland mis à l'échelle par le compositeur

La règle commune, dans `modules/ecrans.lua`, est `output = ""`, mode préféré, position `auto-right`,
échelle `auto` : un écran de passage étend le bureau à droite, à sa résolution native. La duplication
est renvoyée à l'interface d'agencement (L3-10). Le couvercle fermé avec un écran externe est renvoyé à
la veille (L1-09). Un écran fixe se déclare dans le fichier machine par sa description, jamais par son
port. XWayland garde `force_zero_scaling = false`, déclaré explicitement : les applications X11
restent à la bonne taille, au prix d'un léger flou.

Raison : réponses de JuneI (usage C : écran interne, écran fixe éventuel, écrans de passage ; écran
inconnu : extension ; couvercle : reporté). Le retrait du bloc `MONITORS` de `generique.lua` applique
D21.

### D26 · Variables Qt d'échelle retirées du carnet

`QT_ENABLE_HIGHDPI_SCALING=0` et `QT_AUTO_SCREEN_SCALE_FACTOR=0` ne sont pas définies. La documentation
de Qt 6 (doc.qt.io/qt-6/highdpi.html) réserve la première aux tests et la dit sans effet sous Wayland ;
la seconde n'existe plus en Qt 6. Qt 6.12 implémente `wp_fractional_scale_v1` et suit seul l'échelle du
compositeur. Raison : le carnet les prescrivait sur une hypothèse que la documentation actuelle
contredit ; une variable sans effet est une fausse piste le jour d'un diagnostic.

### D27 · Échelle de `caladan` : 1,25 — dérogation à la cible de densité

L'écran interne passe de l'échelle `auto` (1,5, surface de 1280 × 800) à 1,25, soit 1536 × 960.

Le parcours : 1,25, proposé par le carnet, puis 4/3 (1440 × 900), troisième candidate ajoutée pendant la
conception, ont été essayés à l'écran. JuneI a jugé 4/3 « parfait ». La relecture de la branche a
relevé que 4/3 n'est pas un facteur de la bible (chapitre 3 : 1 · 1,25 · 1,5 · 2) et brise la raison
même de la base de 4 px : 4 y tombe sur 5,33 pixels physiques et 8 sur 10,67, d'où des gouttières et
des bordures possiblement irrégulières. JuneI a alors retenu 1,25 plutôt que d'amender la bible.

**Dérogation.** La bible fixe une cible de 113 points par pouce logiques, « chaque machine choisit le
facteur qui l'en rapproche ». À 162 points par pouce, 1,25 donne 129,6 et 1,5 en donne 108, plus
proche. JuneI préfère la surface de 1,25 à la taille de texte de 1,5 : la règle des pixels entiers
est respectée, la cible de densité ne l'est pas, et c'est son choix.

Point laissé à L1-13 : la bordure de 2 (`states.focus.ring_width`), qui n'est pas un multiple de 4,
tombe sur 2,5 pixels physiques à 1,25.

Vérification sur la session (2026-10-14) : le fragment est chargé par Hyprland (échelle effective
1,25, aucune erreur de configuration) ; un changement d'échelle s'applique à chaud. Une sortie
virtuelle `DUNEI-TEST` s'est placée à droite de `eDP-1` (x = 1536), avec l'échelle automatique 2 ; le
bureau 3 qu'on y avait envoyé est revenu sur `eDP-1` à sa suppression. La relecture a aussi conduit à
ramener le nom d'hôte en minuscules, pour qu'un `/etc/hostname` à « Caladan » trouve `caladan.lua`.

*Touché : config/hypr/hyprland.lua, config/hypr/modules/ecrans.lua, config/hypr/modules/machine.lua, config/hypr/machines/caladan.lua, deploy.py, tests/, ~/.config/hypr/generique.lua (hors dépôt), carnet, backlog, bible (annexe des fichiers), notes de direction, CLAUDE.md.*

## 2026-10-14 — Fenêtrage (L1-12 à L1-15)

### D28 · Disposition dwindle ; placement au pointeur

Le tuilage reste en dwindle : chaque nouvelle fenêtre coupe la fenêtre active en deux. scrolling, la
disposition en colonnes sur un ruban, a été recommandée pour l'écran de 1536 × 960 logiques et
essayée en direct sur la session ; JuneI l'a rejetée à l'usage. master et monocle ont été écartés
sans essai. Une nouvelle fenêtre s'ouvre du côté du pointeur (`force_split` par défaut) : le côté fixe,
proposé pour le travail au clavier, a été jugé moins intuitif par JuneI. `preserve_split` est repris
du générique : sans lui, une découpe change de sens quand on redimensionne.

Raison : le choix de JuneI, fait à l'usage et non sur le papier. Le paramétrage vit dans
`config/hypr/modules/fenetres.lua`.

*Touché : config/hypr/modules/fenetres.lua, config/hypr/hyprland.lua, bible (ch. 8), carnet.*

### D29 · Plus de bordure de fenêtre

Les fenêtres n'ont plus aucune bordure, ni active ni inactive : `border_size = 0`, issu du nouveau
jeton `window.border_width`. JuneI trouve le contour laid ; macOS n'en trace pas. La bible est
modifiée, ce n'est pas une dérogation.

Ce que la bordure portait : elle était l'indicateur de la fenêtre active (bible, ch. 8 et 12). Le
repère revient au modificateur `inactive` (L2-03), à la manière de macOS et de Windows : le chrome des
fenêtres inactives perd sa couleur, le contenu n'est ni terni ni estompé. Au lot 1, aucune indication
de la fenêtre active n'existe, et c'est assumé. Une lueur intérieure (`decoration.glow`) a été essayée
en trois variantes sur la fenêtre active seule (accent à 40 % sur 8 px, accent à 25 % sur 16 px, blanc à
8 % sur 12 px) ; JuneI l'a rejetée.

`states.focus.ring_width` reste un jeton des composants (anneau de focus) ; il ne sert plus à la
bordure de fenêtre. Les couleurs de bordure sortent de la cible Hyprland.

Constat qui clôt le point laissé par D27 : à l'échelle 1,25, la bordure de 2 px logiques était rendue
sur 3 pixels physiques pleins, sans pixel intermédiaire, sur les bords verticaux et horizontaux
(profil de pixels d'une capture grim) ; la gouttière de 8 px logiques mesurait 10 pixels physiques.

*Touché : tokens.toml, dunei_theme/emitters/hyprland.py, bible (ch. 7, 8, 12, annexe E), carnet, backlog.*

### D30 · Ombre des fenêtres flottantes : une couche

La bible demandait une ombre à deux couches sur les fenêtres flottantes. Hyprland ne dessine qu'une
ombre par fenêtre ; aucun greffon existant n'en dessine deux, et un greffon maison, compilé contre les
en-têtes exacts de Hyprland, serait à recompiler à chaque mise à jour et à adapter à chaque changement
d'API interne. La bible passe à une seule ombre.

Valeurs choisies à l'écran : trois candidates (portée 12, 24 et 40), la troisième jugée trop lourde,
puis deux moyennes conformes à la base de 4 ; retenue : **portée 16, décalage vertical 4, puissance de
dégradé 2**, noir à 36 % (`shadow_color` et `shade_opacity`, jetons existants). Elles vivent dans
`[window.floating_shadow]`. Les jetons sont contrôlés comme entiers ; la portée doit être comprise
entre 1 et 100 et la puissance entre 1 et 4 (bornes de Hyprland), la portée et le décalage être des
multiples de 4 ; un écart refuse la génération. Le contrôle vit dans l'émetteur Hyprland, seul chemin
qui bloque `generate_tokens.py`, `checks.py` ne produisant que des avertissements.

Une règle de fenêtre peut retirer une ombre, pas en ajouter : l'ombre est activée globalement, et la
règle générée `couche-1-sans-ombre`, dérivée de `elevation.e1.shadow = false`, la retire aux tuiles.

Constat : une ombre noire est invisible sur un fond noir ; les candidates ont été jugées sur le fond
d'écran.

Vérification sur la session (2026-10-14) : `getoption` donne la portée 16, la puissance 2, le décalage
[0, 4] et la couleur `5c000000` ; une tuile porte `no_shadow`, une flottante non ; une flottante
basculée en tuile perd son ombre et la retrouve en revenant.

*Touché : tokens.toml, dunei_theme/emitters/, generated/hyprland-rules.lua, config/hypr/modules/regles.lua, deploy.py, bible (ch. 8, annexe E).*

### D31 · Coins, flou et plein écran

**Coins.** Arc de cercle, `rounding_power` 2, valeur par défaut de Hyprland, non écrite. Le point de
l'annexe C est fermé par JuneI.

**Flou.** Renvoyé au lot 2, avec l'opacité du voile : Hyprland ne floute que derrière une surface
transparente, et toutes les fenêtres DuneI sont opaques. La taille du flou du générique (3) disparaît
au profit du défaut (8), sans effet visible.

**Plein écran.** Aucun coin, aucune ombre (bible : « tous effets désactivés »). Le rayon passe par le
jeton `radii.fullscreen = 0`, à la demande de JuneI, pour qu'aucun rayon ne soit écrit dans
`modules/`. La règle générée `plein-ecran-nu` vient après `couche-1-sans-ombre` : entre deux règles qui
correspondent, la dernière l'emporte, et le plein écran doit primer sur toute règle plus générale qui
poserait un jour une valeur contraire. Aujourd'hui, les deux règles retirent l'ombre et l'ordre ne
tranche rien. Vérifié : `no_shadow` vrai, `rounding` 0.

**Décorations (L1-14).** Hyprland ne dessine aucune barre de titre ; `config/hypr/modules/env.lua` pose
`QT_WAYLAND_DISABLE_WINDOWDECORATION=1`, vérifiée dans l'environnement des clients et sur Dolphin. Les
autres variables du carnet (`XDG_*`, `MOZ_ENABLE_WAYLAND`, `QT_QPA_PLATFORM`) sont déjà présentes dans
la session, lancée par `uwsm`, ou inutiles en Qt 6 : elles relèvent de L1-10.

**Générique.** `generique.lua` perd `general`, `decoration`, les trois dispositions et les règles de
fenêtre ; les règles `suppress-maximize-events` et `fix-xwayland-drags` sont reprises dans
`regles.lua` sous les noms `sans-agrandissement` et `glisser-xwayland`, celle de `hyprland-run` n'est
pas reprise. Les valeurs non réécrites par DuneI étaient toutes égales aux défauts de Hyprland.

Validation à l'écran (2026-10-14) : tuiles sans bordure ni ombre, flottante ombrée, Dolphin sans barre
de titre, dialogue de Firefox flottant ; « tout est au top » (JuneI).

**Suite du 2026-10-15 — fenêtre agrandie.** Le point laissé ouvert est tranché pendant la feature
raccourcis. Une fenêtre agrandie (`SUPER + M`) est, pour Hyprland, un plein écran à l'état interne 1,
qui garde les marges : la règle, qui visait `fullscreen = true`, lui retirait ses coins et son ombre.
Constaté par capture : coin carré au milieu des gouttières. JuneI a choisi que la fenêtre agrandie
garde ses coins, comme une grande tuile : la règle vise désormais `fullscreen_state_internal = 2`, le
seul vrai plein écran. Vérifié : agrandie, `rounding` 12 ; plein écran, 0. L'état 3 n'est pas
accessible par le répartiteur `fullscreen_state` (essai) ; aucune règle ne le vise.

*Touché : tokens.toml, config/hypr/modules/env.lua, config/hypr/modules/regles.lua, ~/.config/hypr/generique.lua (hors dépôt), bible (ch. 3, annexe C), carnet, backlog.*

*Touché le 2026-10-15 : dunei_theme/emitters/hyprland.py, generated/hyprland-rules.lua.*

## 2026-10-14 — Méthode

### D32 · Claude fusionne les PR

Jusqu'ici, JuneI fusionnait chaque PR sur GitHub. Désormais, Claude la fusionne lui-même
(`gh pr merge --merge --delete-branch`) dès que deux conditions sont réunies : la relecture finale de la
branche est propre (constats critiques et importants corrigés) et JuneI a validé la feature à l'écran.
Il applique ensuite la procédure après fusion du carnet.

La commande est `gh pr merge <n> --merge`, sans `--delete-branch`. Essayée sur la PR 14, cette option
a basculé l'arbre local sur l'ancien `main` avant de le tirer : c'est le passage que la procédure du
carnet évite, parce qu'un module lié disparaît quelques secondes sous Hyprland. `configerrors` est
resté vide et un `hyprctl reload` a suffi. Les branches sont supprimées ensuite, à la main. Trois options ont été présentées : statu quo,
fusion sur ordre explicite, fusion autonome ; JuneI a choisi la fusion autonome.

Raison : supprimer un aller-retour sans valeur ajoutée, la validation à l'écran restant le point de
contrôle de JuneI. Ce qui ne change pas : une branche et une PR par feature, aucune fusion sans
validation à l'écran.

*Touché : CLAUDE.md, carnet (procédure après fusion).*

## 2026-10-15 — Raccourcis (L1-16)

### D33 · Grammaire des modificateurs ; table construite touche par touche

`SUPER` agit ou va ; `SUPER + Maj` emporte la fenêtre active ; `SUPER + Ctrl` redimensionne ;
`SUPER + Alt` porte les actions rares ou système. La grammaire est inscrite à la bible (ch. 7).

Ni le tableau du carnet, jamais utilisé, ni la configuration générique, aux touches cassées, n'ont servi
de base : JuneI a choisi chaque touche, famille par famille. Ses choix s'écartent du carnet : fermer
reste `SUPER + C` (tuer : `SUPER + Alt + C`), `SUPER + F` ouvre le navigateur, `SUPER + J` change le
sens de découpe, ce qui écarte le focus à la Vim : focus et déplacement passent par les flèches. Ni
plein écran ni pseudo-tuile au clavier : il ne s'en sert pas, et une application peut toujours demander
le plein écran. Une collision est apparue pendant la conception : agrandir et quitter sur `SUPER + M` ;
agrandir garde la lettre, quitter prend le garde-fou (`SUPER + Alt + M`). Envoyer au bureau ne suit pas
la fenêtre : on range et on continue. Un seul bureau spécial, nommé `accueil` par JuneI : sans barre,
rien ne signale une fenêtre cachée, et un seul évite de perdre ce qu'on y range.

Raison : un raccourci se devine au lieu de s'apprendre, et `Alt` protège les actions rares d'un accident.

### D34 · Raccourcis en données, applications par rôle

Les raccourcis et les gestes sont une table de données (`config/hypr/donnees/raccourcis.lua`), sans
appel à `hl`, que `modules/clavier.lua` contrôle puis lie. Le contrôle est bloquant et précède toute
liaison : combinaison vide, description manquante, action, rôle ou direction inconnus, combinaison déjà
prise, écritures différentes et réservations comprises. Une table fausse ne lie rien. Les applications
se lancent par rôle (`donnees/roles.lua` : terminal, fichiers, navigateur, lanceur), préfixées une seule
fois par `uwsm app --`, que la documentation d'uwsm recommande ; tous les logiciels sont provisoires
jusqu'au lot 3. Le pas de redimensionnement est un jeton, `window.resize_step = 48`, membre de
`spacing.scale`, émis dans `generated/hyprland-binds.lua`.

Trois approches ont été comparées : table Lua appliquée par un module (retenue), source TOML et
générateur (une chaîne de plus, pour des données qui n'ont rien à calculer), appels `hl.bind` directs
(rien de contrôlable). La future cheatsheet lira `hyprctl binds -j`, qui rend les descriptions.

La documentation consultée annonçait un répartiteur `hl.dsp.reload_config()` ; il n'existe pas dans
Hyprland 0.56.2. À la première activation, la configuration s'est arrêtée sur cette ligne et la session
est restée quelques secondes sans fichier machine. Le rechargement passe par `hyprctl reload`.

Raison : un seul endroit où une touche est déclarée, et un seul endroit où un logiciel est nommé.

Relecture finale (2026-10-15). Deux défauts corrigés. Sur une machine neuve, la configuration d'origine
de Hyprland, gardée comme `generique.lua`, lie elle aussi `SUPER + M` (sortie de session), `SUPER + Q`
ou `XF86AudioMute`, et deux liaisons sur une même touche se déclenchent toutes deux (vérifié sur la
session) : `clavier.lua` appelle désormais `hl.unbind` sur chaque touche de la table, réservées
comprises, avant de lier. Les gestes et les touches que DuneI ne déclare pas restent ceux du générique
jusqu'à son nettoyage. Second défaut : un paramètre requis manquant ou un geste faux passaient le
contrôle et la table était liée à moitié ; les paramètres requis et les gestes sont contrôlés, et tous
les répartiteurs sont construits avant la première liaison.

### D35 · Touches réservées pour le lot 2

`SUPER + L` (verrouillage, L2-22), `SUPER + /` (cheatsheet, L2-28), `Print` (capture d'écran, L2-30)
et Ctrl gauche tenu une seconde (localiser le pointeur, L2-36) sont déclarées dans la table sans être
liées : le contrôle de collision empêche toute autre entrée de les prendre. Le halo autour du pointeur
est une idée de JuneI ; Hyprland ne sait pas le dessiner, il demande un composant de la coque. Un
appui long sur SUPER a été écarté : SUPER commence tous les raccourcis, chaque hésitation le
déclencherait. Pas de raccourci pour la veille (inutilisée), ni pour éteindre ou redémarrer (menu de
déconnexion du lot 2 ; d'ici là, le terminal). La cheatsheet provisoire en wofi a été proposée et
renvoyée au lot 2 par JuneI.

> **Amendement du 14 décembre 2026 (L2-36, D375).** Ctrl gauche est désormais lié : tenu seul 0,5 s, et non plus une
> seconde, il fait partir des ondes à l'accent autour du pointeur. Le délai est celui de la répétition du clavier,
> ramené de 600 à 500 ms.

### D36 · Compose sur AltGr ; disposition dans le fichier machine

`kb_options = "compose:ralt"` : JuneI garde son clavier QWERTY et écrit le français correct. AltGr
relâchée, puis `'` et `e`, donne é ; la table Compose de la locale contient déjà toutes les séquences,
majuscules, œ et guillemets compris, et aucune n'est définie par DuneI. Vérifié par JuneI dans kitty
et Firefox, Verrouillage majuscules compris. La disposition (`gb`) dépend du clavier physique : elle va
dans `machines/caladan.lua`. `hl.config` fusionne la table `input` : les réglages communs et ceux de la
machine coexistent.

### D37 · Sortie par `uwsm stop` ; touches multimédia retirées ; diode du micro renvoyée à L1-08

La session se ferme par `uwsm stop` : la documentation proscrit le répartiteur `exit`, qui retire le
compositeur sous ses clients. Les touches Lecture, Suivant et Précédent sont retirées : le T14s ne les a
pas, et `playerctl` n'est pas installé.

La diode de sourdine du micro ne suit pas `wpctl`. Relevé du 2026-10-15 : `platform::micmute` suit le
contrôle 7 de la carte 1 (codec Realtek ALC257, micro analogique), seul contrôle listé dans
`/sys/class/sound/ctl-led/mic/` ; la source par défaut est le micro numérique `acp6x` (carte 2), relié à
aucune diode, et `wpctl` coupe en logiciel. La diode est restée allumée, micro analogique coupé ou non.
Remède retenu pour L1-08, découpage choisi par JuneI : après `wpctl`, aligner les contrôles listés dans
`ctl-led` sur l'état obtenu, avec `amixer` (`alsa-utils`), sans droits root. Une règle udev donnant le
droit d'écrire la diode a été écartée : elle demande un fichier système et des droits root à
l'installation.

Critère 8 de la spec, constaté le 2026-10-15 : `SUPER + Alt + M`, essayé par JuneI, ferme la session
proprement. Le journal montre `uwsm stop` à 17:36:08, Hyprland arrêté en deux secondes, aucun signal
`SIGKILL` ni délai dépassé, puis une reconnexion par SDDM à 17:36:18.

*Touché : tokens.toml, dunei_theme/emitters/, generated/hyprland-binds.lua, config/hypr/donnees/, config/hypr/modules/clavier.lua, config/hypr/modules/entree.lua, config/hypr/hyprland.lua, config/hypr/machines/caladan.lua, deploy.py, tests/, ~/.config/hypr/generique.lua (hors dépôt), bible (ch. 7, annexe D), carnet, backlog, notes de direction.*

## 2026-10-15 — Audio (L1-08)

### D38 · Diode du micro : la cause était l'absence d'`alsa-utils`

La diode de sourdine suit désormais toute sourdine du micro, sans code DuneI : F4 garde
`wpctl set-mute @DEFAULT_AUDIO_SOURCE@ toggle`. `alsa-utils` est installé, et sa persistance
(`alsa-restore.service`, tiré par `sound.target`) reste active.

Cause : pour un micro numérique ACP sur un codec HDA, le profil UCM d'`alsa-ucm-conf` (`HDA/HDA.conf`)
crée au démarrage l'interrupteur virtuel `Mic ACP LED Capture Switch`, y rattache la diode et l'en
détache du `Capture Switch` analogique ; `HDA/HiFi-acp.conf` le déclare interrupteur de sourdine du
micro numérique, que WirePlumber bascule alors à chaque sourdine. Cette initialisation est exécutée par
`alsactl restore`, que la règle udev d'`alsa-utils` (`90-alsa-restore.rules`) lance sur la carte HDA
quand le micro numérique ACP apparaît ; le paquet était absent jusqu'ici : la diode restait attachée au
`Capture Switch`, que WirePlumber ne touche pas, et le relevé de D37 décrivait cet état incomplet.
Constaté au premier redémarrage après l'installation : `alsa-restore` à 19:24:08, PipeWire à 19:24:18,
puis la diode suit `wpctl` seul, dans les deux sens.

Chemin suivi. Le remède retenu à D37 a d'abord été écrit, après repérage des options (règle 2bis,
D39) : un script `sourdine-micro` qui recopiait l'état de la source sur les contrôles listés sous
`/sys/class/sound/ctl-led/mic/` avec `amixer`, à chaque appui de F4 et au démarrage de Hyprland. Il a
été validé à l'écran et relu. Le redémarrage a révélé la vraie cause : le script ne faisait plus
qu'écrire, juste après WirePlumber, le même interrupteur. Trois options présentées : retirer le pont,
le garder en filet de sécurité pour d'autres machines, garder la seule action `script` ; JuneI a
choisi de le retirer. Le code revient à l'état de `main`, au commentaire de F4 près. Leçon : un relevé
fait avant l'installation d'un paquet système ne vaut plus après son premier redémarrage.

Conséquences : la limite d'une sourdine posée hors de F4, qui devait revenir à L2-12, disparaît. Le
niveau du micro numérique, réglé à 100 % et qui sature par moments, est noté pour L2-12.

Vérification : diode instantanée ; micro rétabli, quatre secondes enregistrées à 23 % de niveau moyen,
crête à 100 % ; micro coupé, silence total ; haut-parleurs gauche et droit justes ; diode du son juste.

*Touché : config/hypr/donnees/raccourcis.lua (commentaire), carnet, backlog, notes de direction.*

### D39 · Repérer les technos avant de choisir

JuneI ajoute la règle 2bis à la méthode de développement d'une feature : aucune techno n'est imposée
directement ; chaque choix passe par un repérage des options, jugées sur trois critères, le confort,
l'intégration et la performance, avec une recommandation. Appliquée dès L1-08 (D38).

Raison : garder la main sur chaque choix technique, comme sur chaque choix visible.

*Touché : CLAUDE.md.*

## 2026-10-15 — Réseau (L1-07)

### D40 · Réseau : NetworkManager et `wpa_supplicant` conservés, base réglementaire installée

Relevé du 2026-10-15 sur `caladan` : NetworkManager 1.58 avec `wpa_supplicant`, carte Qualcomm
QCNFA765 (`ath11k`), connexion automatique aux trois réseaux enregistrés. Seul écart : le noyau
journalisait `failed to load regulatory.db`. Repérage fait avec JuneI, qui a retenu les trois
recommandations :

- **Pays de la carte** : `wireless-regdb` seul, sans pays écrit dans `/etc/conf.d/wireless-regdom`. Le
  noyau prend le pays annoncé par le point d'accès, ce qui reste juste en voyage ; un pays fixé lierait
  la configuration à un lieu. Écart du diagnostic : la carte est *self-managed*, son micrologiciel
  fixait déjà FR. Le paquet est sans effet ici (puissance d'émission inchangée, 17 dBm) et sert les
  cartes qui suivent le noyau.
- **Moteur Wi-Fi** : `wpa_supplicant` conservé ; `iwd` est déclaré expérimental par NetworkManager et
  demanderait de convertir les réseaux enregistrés.
- **`nm-applet`** : laissé tel quel ; son sort se décide à L2-11.

Vérifié après redémarrage : base chargée, connexion 12 s après le démarrage du noyau, reconnexion en
8,6 s après `nmcli radio wifi off/on`. La touche mode avion (F8) et le rétroéclairage du clavier
(Fn + Espace) fonctionnent sans raccourci : le premier passe par le noyau, le second par le micrologiciel,
et `systemd-backlight` garde le niveau du clavier. L'extinction du rétroéclairage à l'inactivité rejoint
L1-09.

Raison : le service réseau est offert et fonctionne ; on n'ajoute que ce qui manque, et on l'écrit pour
toute machine, pas pour celle-ci.

*Touché : carnet, backlog (L1-07, L1-09, L2-11), notes de direction.*

## 2026-10-15 — Énergie et veille (L1-09)

### D41 · Verrouilleur provisoire, appelé par un point unique

`hyprlock` 0.9.6 verrouille dès le lot 1, au lieu d'attendre L2-22. Tout passe par `loginctl lock-session` ;
`energie.toml` ne nomme le verrouilleur qu'une fois (`verrouilleur = "pidof hyprlock || hyprlock --no-fade-in"`),
et c'est le seul point que L2-22 remplacera. `SUPER + L` est lié dès maintenant à cette commande.
`misc.allow_session_lock_restore` est vrai : un verrouilleur planté se relance depuis un autre terminal,
avec authentification.

Repérage fait avec JuneI : `swaylock` et `waylock` laissent l'attente du verrouillage et l'empreinte à
régler soi-même ; `gtklock` n'a plus de version depuis 2024 ; `hyprlock` est net à l'échelle 1,25 et son
signal de verrouillage est reconnu par `hypridle`. `hyprlock.conf` reste minimal (curseur masqué, saisie
vide ignorée, fond uni, champ de saisie, empreinte désactivée). **L'esthétique du verrouillage n'est pas
close** : JuneI accepte d'y investir de la ressource machine, à reprendre à L2-22.

Constaté le 2026-10-15 : `SUPER + L` affiche `hyprlock` et le mot de passe déverrouille.

Raison : une machine qui dort sans verrouiller est un défaut de sécurité, et l'attendre jusqu'au lot 2
aurait interdit toute veille automatique. Un point de remplacement unique évite qu'un provisoire se
disperse dans la configuration.

*Touché : energie.toml, config/hypr/hyprlock.conf, config/hypr/modules/verrouillage.lua, config/hypr/donnees/raccourcis.lua, backlog (L2-22).*

### D42 · `hypridle` comme service d'inactivité, `energie.toml` comme source

`hypridle` 0.1.8 (dépôt officiel) porte l'échelle : paliers conditionnés par `condition_cmd`, trois
familles de blocages (D-Bus, logind, verrouillage), attente du verrouillage avant la veille
(`inhibit_sleep = 3`). `stasis` (AUR seul, format propre, sondages coûteux) et `swayidle` (aucun blocage
D-Bus ni logind, bascule à écrire) sont écartés après repérage.

Les délais vivent dans `energie.toml`, à la racine, sur le modèle de `motion.toml` ; `generate_energie.py`
(paquet `dunei_energie/`) les vérifie, puis écrit `generated/hypridle.conf` (`make energie`, branché sur
`check` et `install`). Chaque règle fautive est refusée avec le nom du palier en cause : délais entiers
et positifs, ordre strict, un palier exige ceux qui le précèdent, niveau d'atténuation entre 1 et 100.
Deux scripts accompagnent le fichier : `dunei-sur-batterie` (code de sortie d'après `OnBattery` d'UPower ;
UPower injoignable vaut « batterie ») et `dunei-attenuer` (enregistre puis rétablit les luminosités de
l'écran et du clavier, sans jamais sauvegarder une valeur atténuée).

Constaté : `hypridle.service` actif, « found 7 rules » au journal. Écart relevé à la recette :
`hypridle` développe lui-même `$HOME` dans ses commandes (hyprlang), sans conséquence.

Raison : un seul format de source pour le mouvement et l'énergie, vérifié avant d'atteindre la machine ;
un fichier écrit à la main laisserait passer un ordre de paliers faux.

*Touché : energie.toml, generate_energie.py, dunei_energie/, generated/hypridle.conf, config/hypr/scripts/, Makefile, tests/, README, carnet.*

### D43 · Échelle d'inactivité et délais, décharge en veille mesurée

Quatre paliers, deux jeux de délais, en secondes depuis le début de l'inactivité :

| Palier | Batterie | Secteur |
| --- | --- | --- |
| Atténuation (écran à 10 %, clavier éteint) | 150 | 300 |
| Verrouillage | 300 | 600 |
| Écran éteint | 330 | 630 |
| Veille | 900 | jamais |

Une vidéo plein écran suspend l'échelle : Firefox demande le blocage par D-Bus et `hypridle` compte le
verrou, qu'il relâche à chaque pause. Brancher ou débrancher le secteur pendant l'inactivité est suivi :
les paliers refusés par leur condition sont retentés toutes les 5 s.

Recette, jouée le 2026-10-15 et le 2026-10-16 avec une source temporaire aux délais courts (10, 20, 25 et
40 s sur batterie ; 15, 30 et 35 s sur secteur), jamais commitée. Sur secteur, le 2026-10-15 à 22:23 :
atténuation, restauration sans mot de passe au premier geste, verrouillage, écran éteint, rallumage.
Sur batterie, le 2026-10-16 à 08:14 : atténuation, verrouillage, écran éteint, `systemctl suspend`, veille
`s2idle`, réveil à 08:16:55 avec l'écran rallumé et la luminosité rétablie. Bascule secteur vers batterie
et reprise de l'échelle après une pause vidéo : constatées par JuneI ; la reprise après pause n'apparaît
pas au journal, la vidéo étant encore en lecture à sa dernière ligne.

**Micrologiciel.** Seule la veille `s2idle` existe sur `caladan` (`mem_sleep = [s2idle]`, « ACPI: PM:
(supports S0 S4 S5) ») : le « sommeil profond » du carnet n'existe pas sur cette machine, et la phrase
est corrigée.

**Décharge.** Nuit du 15 au 16 octobre, capot fermé, sur batterie, 9 h 38 min (22:33 à 08:11) : de
51,36 à 49,29 Wh sur 51,43 Wh de capacité, soit 2,07 Wh ou 4,0 %, **0,42 % par heure**. Sommeil matériel :
34 480 s sur 34 680 s, soit 99,4 %. Quatre réveils brefs capot fermé (IRQ 9, ACPI SCI, contrôleur
embarqué), chacun suivi d'une remise en veille par logind environ 27 s plus tard : leur coût est compris
dans la mesure. Le noyau journalise au réveil `ACPI BIOS Error (bug): Could not resolve symbol
[\_SB.PCI0.GPP5]`, défaut du micrologiciel sans effet constaté. Le seuil de quelques pour cent par heure
du carnet est très largement respecté : rien à reprendre.

**Journal de `hypridle`.** Constaté à la relecture finale : sur secteur, les quatre paliers de batterie
retentent leur condition toutes les 5 s sans fin, soit environ 2 900 lignes de journal et autant de
lancements de `busctl` par heure d'inactivité. Choix de JuneI : `hypridle --quiet`, par une surcharge
d'unité déployée par `make install` ; on perd les lignes d'information, pas les erreurs. Les lancements de
`busctl` restent, prix de la bascule en 5 s (critère 2). Pour déboguer : arrêter le service et lancer
`hypridle -v` à la main.

Raison : verrouiller tôt et dormir tôt sur batterie, ne jamais dormir sur secteur ; l'écran qui s'atténue
avant de se verrouiller prévient avant d'agir. La mesure referme la crainte du carnet (veille moderne qui
vide la batterie).

*Touché : energie.toml, generated/hypridle.conf, config/systemd/user/hypridle.service.d/10-dunei.conf, deploy.py, carnet (Veille), backlog (L1-09).*

### D44 · Couvercle et bouton marche : logind décide de la veille, Hyprland de l'affichage

Fichier `systeme/etc/systemd/logind.conf.d/10-dunei.conf` : `HandlePowerKey=suspend`,
`HandleLidSwitch=suspend`, `HandleLidSwitchExternalPower=suspend`, `HandleLidSwitchDocked=ignore` ; les
trois réglages du couvercle égalent les défauts, écrits pour être lus. Le bouton marche mettait la machine
hors tension à l'appui court ; il met désormais en veille, l'appui long restant l'arrêt forcé du
micrologiciel. Batterie à 5 % : rien au lot 1 (notification avec L2-13) ; à 2 %, UPower éteint, inchangé.

`config/hypr/modules/couvercle.lua`, chargé après le fragment machine : couvercle fermé et autre écran
actif, l'écran interne est désactivé ; sinon, s'il l'avait été, la configuration est rechargée pour que le
fragment machine réapplique sa règle. L'état du couvercle est lu auprès de logind (`LidClosed`).

Repérage : laisser Hyprland seul décider du couvercle, par un blocage de logind, supprimerait la veille
hors session ; liée à Hyprland, la touche marche doublerait l'action de logind. Retenu : logind décide,
Hyprland n'affiche.

Constaté : le 2026-10-15 à 22:26:17 et à 22:32:59 (nuit), couvercle fermé, puis le 2026-10-15 à 22:26:48 et le
2026-10-16 à 08:09:20, bouton marche : chaque réveil revient sur `hyprlock`, sans image du bureau, le
sommeil matériel atteint à chaque fois. Propriétés logind relues : `HandlePowerKey=suspend`,
`HandleLidSwitch=suspend`, `HandleLidSwitchDocked=ignore`.

**Recette avec écran externe en attente** (décision de JuneI, aucun écran disponible) : couvercle fermé
avec écran externe (écran interne désactivé, pas de veille, retour à la réouverture, débranchement capot
fermé), veille avec écran externe branché, comportement de `hl.on` et des liaisons au rechargement de
Hyprland avec le couvercle. Le module est couvert par des tests sur un `hl` simulé, non par la machine.

**Piège de développement.** Une sonde `hyprctl dispatch 'hl.dsp.dpms({ action = "zzz" })'` a éteint
l'écran de JuneI : Hyprland 0.56.2 fait basculer l'écran sur toute valeur inconnue (`parseToggleStr`).

*Complété par D99 (garde du bouton marche au réveil), puis par D106 (double appui pendant la session).*
Règle : ne jamais sonder la session réelle avec un répartiteur ; lire le code source.

Raison : une seule autorité par fonction, et la veille doit survivre à l'absence de session.

*Touché : systeme/etc/systemd/logind.conf.d/10-dunei.conf, config/hypr/modules/couvercle.lua, config/hypr/hyprland.lua, config/hypr/machines/caladan.lua, tests/, carnet, backlog.*

### D45 · Fichiers système déployés par `make install`, `sudo` seulement si nécessaire

Le dossier `systeme/` reproduit l'arborescence de la racine du système ; ses fichiers portent la marque
DuneI. La destination `systeme` de `deploy.py` compare chacun à son vis-à-vis : identique, aucune action ;
absent ou différent mais marqué, copie par `sudo install -m 644` ; présent sans marque, refus avec le nom
du fichier. Un fichier de `logind.conf.d` recharge logind (`systemctl reload`), sans le redémarrer.
`sudo` n'est appelé que si une copie est prévue. La destination `services` active `hypridle.service` et
le redémarre quand `hypridle.conf` change, faute de rechargement à chaud.

Ordre d'exécution, tranché par Claude pendant l'exécution : `hypr`, `fontconfig`, `services`, `systeme`,
pour que le redémarrage de `hypridle` précède tout `sudo` : un échec de `sudo` ne laisse jamais l'ancienne
échelle active. Même ruling : les signatures de commit des sous-agents sont laissées à leur modèle.

Constaté : `make install` a posé `/etc/systemd/logind.conf.d/10-dunei.conf` avec `sudo` et rechargé
logind ; les passages suivants n'ont plus demandé `sudo` (critère 9 vérifié).

Raison : option B retenue par JuneI, contre une cible séparée ou une étape manuelle du carnet : la
procédure reste « une commande » et la machine se reproduit sans étape cachée.

*Touché : deploy.py, systeme/, Makefile, tests/test_deploy.py, carnet.*

### D46 · Empreinte renvoyée à sa feature

*Close par D241 le 29 novembre 2026 : L2-37 est faite, le doigt déverrouille la coque, `sudo`, `polkit` et le secours `hyprlock`.*

Hors de L1-09 : `hyprlock.conf` désactive l'empreinte. Le lecteur Goodix est reconnu par `fprintd`, sans
doigt enregistré. Nouvelle ligne de backlog, **L2-37**, au lot 2 : le déverrouillage par empreinte
touche `hyprlock` (L2-22), l'agent d'authentification (L2-24), `sudo` et la connexion, qui s'écrivent
au lot 2 ; la conception de l'interface (indication d'attente du doigt, échec de lecture, authentification
administrateur) reste au chapitre des écrans système du lot 5, comme le consigne le carnet. Écarté :
activer l'empreinte pour `hyprlock` seul maintenant (un chemin biométrique à demi défini) ; ne jamais
l'activer.

Raison : une décision de sécurité ne se prend pas en passant ; elle mérite sa propre conception.

*Touché : backlog (L2-37), carnet.*

### D47 · Chaque modèle signe sa production

Les commits de L1-09 écrits par des sous-agents portent le nom de leur modèle (Haiku ou Sonnet) dans la
ligne `Co-Authored-By`, et non celui de la session principale. JuneI confirme que c'est attendu : chaque
modèle signe ce qu'il a écrit, sans réécriture d'historique.

Raison : l'attribution reste exacte, et elle dit quel modèle a produit quel changement.

*Touché : CLAUDE.md.*

### D48 · shellcheck dans `make test`

Les scripts shell de DuneI (`config/hypr/scripts/`, deux depuis L1-09) sont analysés par `shellcheck`, au
niveau le plus strict (`--severity=style`), par `tests/test_shellcheck.py`, lancé avec `make test`. Le test
est sauté, avec le paquet à installer, sur une machine qui n'a pas l'outil, comme les tests Lua sans
interpréteur. Les deux scripts actuels passent sans remarque.

Trois options présentées : le paquet officiel avec ses bibliothèques Haskell (55 paquets, environ 207 Mio),
`shellcheck-bin` depuis l'AUR (un exécutable autonome, mises à jour à la main, faute d'assistant AUR), ou
aucun outil. JuneI a installé le paquet officiel.

Raison : les tests vérifient ce que font les scripts, pas les pièges du shell qu'ils ne déclenchent pas
(guillemets, variables vides, syntaxe hors POSIX) ; l'outil les relit en une seconde à chaque modification.
Le paquet officiel est signé et suit `pacman -Syu`.

*Touché : tests/test_shellcheck.py, carnet.*


## 2026-10-16 — Session et démarrage (L1-10)

### D49 · greetd et tuigreet : connexion automatique une fois par démarrage

`greetd` 0.10.3 ouvre la session de JuneI sans écran de connexion (`initial_session`), une seule fois par
démarrage : le manuel (`greetd(5)`) garantit qu'elle ne joue qu'au premier lancement de greetd depuis le
démarrage, même si greetd redémarre (fichier témoin `/run/greetd.run`). Après toute sortie de session,
`tuigreet` affiche l'écran de connexion, mot de passe tapé. Les deux sont provisoires : l'écran de connexion
thématisé est L5-12. Cette décision tranche la « proposition greetd » de D2 (ligne 36 du journal).

Repérage fait avec JuneI (D39) : SDDM limite `Relogin=false` à la première fois par lancement du démon,
qui a `Restart=always`, et impose Qt 6 et `xorg-server` ; ly déclare `pam_systemd.so class=greeter` dans son
fichier PAM d'autologin, ce qui risque de mal classer la session pour uwsm ; getty, emptty et lemurs
reconnectent après une sortie ou n'ont pas d'autologin. greetd garde l'écran de connexion interchangeable :
ReGreet, ou un écran en QML avec Quickshell (module `Quickshell.Services.Greetd`).

Le paquet livre `/etc/greetd/config.toml`, fichier de sauvegarde de pacman sans la marque DuneI : le
mécanisme de D45 refuserait à raison de l'écraser. DuneI pose donc `/etc/greetd/dunei.toml` et une surcharge
`greetd.service.d/10-dunei.conf` qui remplace `ExecStart` par `greetd --config /etc/greetd/dunei.toml` :
aucun conflit avec le paquet, aucun `.pacnew`. Les fichiers de `systeme/` reçoivent le champ
`{utilisateur}`, rempli par `deploy.py` avec l'utilisateur qui lance `make install` avant comparaison et
copie ; `make install` en root est refusé, le champ désignerait root.

L'écran de connexion est borné. Le menu des sessions (F3) ne propose que `dunei.desktop`, qui lance
Hyprland par uwsm : `--sessions` pointe sur `/etc/greetd/sessions`, `--xsessions` sur un dossier
volontairement inexistant (aucune session X11), et `--no-config` écarte tout `/etc/tuigreet/config.toml`
de la machine. L'entrée Hyprland sans uwsm, qui démarrerait une session sans `hypridle`, ne peut plus être
prise. **Limite acceptée :** la commande libre (F2) reste ouverte, tuigreet 0.11.1 ne permet pas de la
fermer ; c'est une saisie délibérée, close à L5-12. La commande uwsm est écrite trois fois (session
automatique, `--cmd`, `dunei.desktop`) ; `tests/test_greetd.py` vérifie qu'elles sont identiques.

La bascule se fait par `sudo systemctl enable --force greetd.service`, en une commande, sans `--now` : elle
remplace l'alias `display-manager.service` sans désactiver l'ancien gestionnaire d'abord, car un `disable`
suivi d'un `enable` laisserait une fenêtre sans gestionnaire si le second échouait. Elle prend effet au
démarrage suivant, après la copie des fichiers système, et `make install` refuse de déployer sans `greetd`
ni `tuigreet`. SDDM est désinstallé après la recette, par `sudo pacman -Rns sddm`.

Raison : un seul candidat dont le contrat « une fois par démarrage » est garanti par la documentation, et
une procédure entièrement dans le dépôt, sans étape cachée.

*Touché : systeme/etc/greetd/, deploy.py, carnet, backlog (L5-12), spec 0.4.*

### D50 · Liste blanche du démarrage de session

Seuls les services nommés dans `session.toml` démarrent avec la session : `hypridle.service` et
`nm-applet.service`. `print-applet` est exclu, la machine n'imprime pas. Ce qui démarre est décidé par
DuneI, non par les paquets qui déposent un fichier dans `/etc/xdg/autostart`.

Mécanisme : uwsm joue l'autostart XDG par `wayland-session-xdg-autostart@.target`. `make install` masque ce
modèle (lien vers `/dev/null` sous `~/.config/systemd/user/`) ; relevé le 2026-10-16, le masque du modèle
masque toutes ses instances. Masquer `xdg-desktop-autostart.target` aurait fait échouer la cible d'uwsm ;
des fichiers `Hidden=true` n'auraient fait qu'une liste noire ; un lancement depuis Hyprland n'aurait eu ni
ordre ni relance. Chaque service de la liste est une unité systemd utilisateur, fournie par un paquet ou
écrite dans `config/systemd/user/` ; `nm-applet.service` est la première écrite, sur le modèle d'uwsm, avec
`ConditionEnvironment=WAYLAND_DISPLAY` comme l'unité de `hypridle`. `make install` refuse un service sans
unité, active ce qui ne l'est pas et démarre ce qui est arrêté. Toute unité accrochée à
`graphical-session.target` hors de la liste est signalée par un message, jamais désactivée.

**Prix :** une case « lancer au démarrage » d'application reste sans effet ; ajouter un programme à la
session, c'est une ligne dans `session.toml` et son unité.

Raison : contrôle total de ce qui démarre, avec ordre et relance de systemd.

*Touché : session.toml, config/systemd/user/nm-applet.service, deploy.py, carnet, backlog (L2-11, L2-24, L2-27).*

### D51 · Verrou initial, en échec fermé

La session de la connexion automatique est verrouillée dès son ouverture. `loginctl lock-session` lancé au
démarrage est perdu (le compositeur est prêt avant que `hypridle` écoute) ; le verrou part donc de Hyprland
lui-même, au signal `hyprland.start`, et **seulement au premier lancement depuis le démarrage** : le module
`demarrage.lua` compare l'identifiant de démarrage du noyau à celui noté sous
`$XDG_STATE_HOME/dunei/verrou-initial` (un fichier dans `/tmp` est écarté : un autre compte pourrait y
poser un lien symbolique). Une session ouverte ensuite par tuigreet, mot de passe tapé, n'est pas
reverrouillée. Un identifiant illisible ou un état impossible à écrire font verrouiller.

L'échec est fermé. Le verrouilleur est lancé avant l'entrée dans le mode de raccourcis, tout sous `pcall`,
et le module est enregistré juste après la configuration générique, `energie.lua` n'étant lu qu'au signal :
rien ne peut empêcher le mode d'entrer ni le verrouilleur de partir. Le mode `verrou-initial` est enregistré
par une liaison sans effet sur `F24` (Hyprland refuse un mode vide ; un `catchall` est écarté, il risquerait
d'intercepter la saisie dans le verrouilleur). Les touches `locked` du clavier sont universelles, couvercle
compris : son, micro et luminosité répondent sous le verrou. Le script `dunei-verrou-initial` tente le
verrouilleur trois fois, journalise chaque échec (`logger -t dunei-verrou-initial`), puis ferme la session par
`uwsm stop` : greetd affiche l'écran de connexion. Le fond du compositeur prend le jeton `surface-base`, le
logo de Hyprland est désactivé, et le verrouilleur d'`energie.toml` reçoit `--immediate-render`.

**Limites connues.** `demarrage.lua` lui-même cassé (syntaxe) : aucun verrou possible, recours
`Ctrl + Alt + F2`. Si la configuration casse avant `clavier`, les raccourcis de secours de Hyprland
peuvent être absents (le mode est enregistré avant). `hl.exec_cmd` du gestionnaire est hors `pcall` : une
erreur ouvrirait la session sans mode bloquant, cas théorique (l'argument est toujours une chaîne).

Raison : une connexion automatique sans verrou serait une porte ouverte, et un verrou qui échoue en
laissant la session ouverte serait pire que pas de verrou ; mieux vaut fermer la session.

*Touché : config/hypr/modules/demarrage.lua, config/hypr/modules/clavier.lua, config/hypr/modules/couvercle.lua, config/hypr/hyprland.lua, config/hypr/scripts/dunei-verrou-initial, energie.toml, generate_energie.py, émetteur Hyprland des jetons, carnet.*

## 2026-10-16 — Terminal (L1-18)

### D52 · kitty reste le terminal du lot 1, en instance unique ; `less` et `man-db` installés

Le carnet proposait foot. Le repérage a comparé kitty, foot, Konsole et Ghostty sur quatre critères posés
par JuneI : rapide, intelligent, joli, intégré à l'écosystème. **kitty est conservé.** foot est le plus
léger, mais moins riche (intégration du shell partielle, pas de protocole d'images, aucun suivi du clair et
du sombre du système) et il faudrait l'apprendre pour un outil provisoire. Konsole, seul candidat de la
famille coopérative (bible, ch. 12), trancherait dès maintenant ce que la grille de L3-11 doit juger.
Ghostty repose sur libadwaita, la famille qui refuse d'être thématisée. kitty, lui, n'a aucune barre
d'interface : toute sa fenêtre est du contenu, colorable par un fichier inclus, rechargé à chaud. Il reste
**candidat à L3-11**, face à Konsole.

`config/kitty/kitty.conf` est versionné et lié par `make install`, qui exige kitty (destination `applis`,
une ligne par application). Il épingle deux choix qui sont aujourd'hui des valeurs par défaut :
`font_family monospace`, résolu par `fonts.conf` vers Source Code Pro Nerd Font Mono (vérifié par
`kitty --debug-font-fallback`), et `shell_integration enabled`. Aucune couleur : la palette générée arrive
au lot 4, par un fichier inclus. La vérification des mises à jour est déjà désactivée dans le paquet Arch.

Le rôle terminal devient `kitty -1` : tant qu'une fenêtre kitty est ouverte, chaque nouvelle fenêtre
s'ouvre dans ce processus, sans démarrer de programme (~550 ms mesurés par fenêtre sans instance unique,
~110 Mo par processus). Le processus se termine avec sa dernière fenêtre : rouvrir un terminal ensuite
repaie le démarrage ; une instance de fond (`--start-as=hidden`) l'éviterait, elle n'est pas retenue à ce
stade. Contrepartie acceptée : un plantage de kitty ferme toutes ses fenêtres.

La vérification a révélé qu'aucun pager n'était installé : `git log` échouait, `man` n'existait pas, et
`Ctrl + Shift + G` (sortie de la dernière commande) en dépend. `less` et `man-db` sont installés ;
`man-pages` (pages du noyau et de la bibliothèque C) est laissé de côté.

**Limites connues.** kitty signale au lancement l'absence du portail `Settings`
(`org.freedesktop.portal.Settings`) : sans effet aujourd'hui, c'est par lui que le suivi du clair et du
sombre passera (L3-04).

Raison : changer deux fois de terminal en deux lots coûterait un réapprentissage sans gain ; le choix
définitif revient à la grille, et la configuration versionnée fait de kitty un choix contrôlé, plus un reste
de la configuration d'origine.

*Touché : config/kitty/kitty.conf, config/hypr/donnees/roles.lua, deploy.py, tests/test_deploy.py, Makefile,
carnet, backlog, notes de direction.*

## 2026-10-16 — Installation rejouable (L1-02 à L1-06)

### D53 · La procédure décrit une cible ; l'écart de `caladan` est le chiffrement

La procédure d'installation décrit la machine voulue, pas celle qui existe. Ce qui se corrige sans
réinstaller a été corrigé sur `caladan` dans cette feature (dépôt tiers, paquets, mises à jour). L'écart
restant est le chiffrement : la racine de `caladan` est en `ext4` **en clair**. Il devient la feature
suivante (L1-25).

La cible du chiffrement (L1-03) : LUKS2 sur la partition racine, déverrouillé par la puce TPM2 **et un
PIN**, avec une clé de secours conservée hors de la machine. La puce n'est liée à **aucun état
d'amorçage** : une mise à jour du micrologiciel ne demande jamais la clé de secours. Menace couverte : le
vol du portable ou du SSD, machine éteinte, ce qui est l'usage de JuneI. Non couvert : une machine
modifiée en l'absence de son propriétaire pour capturer le PIN. Secure Boot à ses propres clés reste un
ajout possible sans réinstaller ; le mot de passe superviseur du BIOS est écarté, son oubli coûte une carte
mère.

Le chiffrement ne défait pas D49 à D51 : le PIN déverrouille le disque, puis greetd ouvre la session, qui se
verrouille aussitôt. Le PIN et le mot de passe du verrou sont gardés tous deux, sous réserve de
confirmation dans la feature de chiffrement ; la limite connue de D51 n'est plus accessible sans le PIN. Deux
conséquences : l'initramfs doit charger la disposition `uk` avant l'invite du PIN, et cette invite, écran
texte brut, est à habiller au lot 5 (L5-13). L'actualité Arch du 22 septembre 2026, « Mkinitcpio >=42
requires manual intervention for TPM2-based unlocking of LUKS devices », est à lire avant d'écrire la
feature.

Raison : réinstaller `caladan` pour une seule ligne de l'écart aurait mis la machine de développement en jeu
avant que la procédure soit prouvée ; la machine virtuelle de recette répète d'abord le chiffrement.

*Touché : spec 2026-10-16-installation-rejouable, carnet, backlog (L1-03, L1-25, L5-13).*

### D54 · `ext4` sans instantanés, `zram` seul

Le système de fichiers reste `ext4`, sans `/home` séparé et sans instantanés. Le retour arrière après une
mauvaise mise à jour passe par le cache de `pacman`, qui garde trois versions de chaque paquet (D57), et
par le noyau de secours `linux-lts`. Le swap est un `zram` compressé (`zstd`), sans swap sur disque ni
hibernation.

Raison : JuneI éteint toujours sa machine ; un système d'instantanés ajouterait un outil et une politique
de rétention pour un retour arrière que le cache et le second noyau couvrent déjà.

*Touché : setup/archinstall.json, carnet.*

### D55 · Amorçage ratifié

L'existant de `caladan` devient la cible (L1-04) : systemd-boot, images unifiées (UKI) produites par
`mkinitcpio`, noyaux `linux` et `linux-lts`, microcode choisi par la détection du processeur (D58).
`setup/archinstall.json` porte `Systemd-boot` avec `uki: true` et les deux noyaux. Le passage de
l'initramfs à `systemd` (`sd-encrypt`) relève de la feature de chiffrement. La machine virtuelle de recette
démarre OVMF sans Secure Boot, ce qui suffit tant que la puce n'est liée à aucun état d'amorçage (D53).

Raison : l'amorçage fonctionne, il est minimal et documenté par Arch ; rien ne justifiait d'en changer.

*Touché : setup/archinstall.json, setup/vm.sh, paquets.toml.*

### D56 · Dépôts officiels seuls ; Claude Code par son installateur

Seuls `core` et `extra` sont admis (L1-05). `chaotic-aur` est retiré de `caladan`, avec `chaotic-keyring`
et `chaotic-mirrorlist`. L'AUR n'est admis que par exception écrite au journal, compilée avec `makepkg`,
sans assistant tant qu'aucune exception n'existe. La liste des dépôts admis n'est écrite qu'à un endroit,
`depots` dans `paquets.toml` : `paquets.py` n'en garde aucune copie, et le test `test_depot_reel` fige
`["core", "extra"]`, pour qu'un ajout passe par une modification versionnée et visible. `make paquets`
refuse de s'exécuter si un autre dépôt est configuré, en nommant la section de `/etc/pacman.conf` à retirer.

Claude Code passe par l'installateur officiel d'Anthropic (`claude.ai/install.sh`), hors de `pacman`, et se
met à jour seul. Son binaire se vérifie contre le manifeste de la version, signé par la clé de publication
d'Anthropic (carnet, « Installation »).

Raison : un dépôt tiers donne à un inconnu le droit de remplacer n'importe quel paquet du système à chaque
mise à jour ; plus aucun paquet installé n'en provenait.

*Touché : paquets.toml, paquets.py, tests/test_paquets.py, carnet.*

### D57 · Mises à jour : `dunei-maj`, préchargement quotidien, cache borné

Une commande met à jour, `dunei-maj` (`config/bin/`, lié dans `~/.local/bin` par `make install`) : elle
affiche les actualités Arch non lues, lance `sudo pacman -Syu`, liste les `.pacnew` et `.pacsave` par
`pacdiff -o` sans rien fusionner, puis signale un noyau remplacé. Aucune installation sans surveillance :
Arch annonce parfois une intervention manuelle, et `informant` bloque toute transaction d'installation ou de
mise à jour tant qu'une actualité n'est pas lue. La lecture se fait par **`sudo informant read`** :
`informant` enregistre les lectures dans `/var/lib/informant.dat`, qui appartient à root, et une lecture
sans `sudo` laisserait sa règle bloquer. Le rappel de `make paquets` après un échec de `pacman` le dit aussi.

Le préchargement (`dunei-precharge.service` et `.timer`) tourne chaque jour, rattrapé au démarrage suivant,
avec un délai aléatoire d'une heure au plus : `checkupdates -d` synchronise une base temporaire puis
télécharge dans le cache réel, sans toucher à la base du système, donc sans mise à jour partielle possible.
Il s'abstient si NetworkManager déclare la connexion mesurée (`Metered` vaut 1 ou 3). `checkupdates` exige
`fakeroot` sans condition, même lancé en root, alors que `pacman-contrib` ne le déclare qu'en dépendance
facultative : `fakeroot` entre dans `socle` et `make install` l'exige (constaté à la recette sur `caladan`).
La règle `pacman` `dunei-cache.hook` borne le cache après chaque transaction : trois versions par paquet
installé, aucune d'un paquet retiré. `make install` avertit, sans bloquer, quand `~/.local/bin` n'est pas
dans le `PATH`, cas d'une machine neuve.

Recette du 2026-10-16 sur `caladan` : 202,69 Mio préchargés sur un Wi-Fi ordinaire, abstention sur le
partage de connexion du téléphone et sur une connexion forcée mesurée, `pacman -Syu` en 16 s depuis le
cache préchargé, cache passé de 2,5 Go à 2,3 Go.

Raison : une mise à jour en une commande, rapide parce que préparée, et qui ne s'exécute jamais sans que
JuneI ait lu ce qu'Arch annonce.

*Touché : config/bin/dunei-maj, systeme/etc/pacman.d/hooks/dunei-cache.hook,
systeme/etc/systemd/system/dunei-precharge.service, systeme/etc/systemd/system/dunei-precharge.timer,
deploy.py, paquets.toml, paquets.py, carnet, backlog (L2-38).*

### D58 · Pilotes et microcode choisis par la détection du matériel (prolonge D5)

Aucun pilote n'est attaché à un nom de machine (L1-06). Le fabricant du processeur (`vendor_id` de
`/proc/cpuinfo`) choisit le microcode ; celui de chaque carte graphique
(`/sys/class/drm/card*/device/vendor`) choisit ses pilotes : AMD reçoit `vulkan-radeon`, Intel
`vulkan-intel` et `intel-media-driver`, NVIDIA un avertissement, aucun pilote n'étant décidé, et une carte
inconnue, comme celle d'une machine virtuelle, n'ajoute rien. `mesa` va dans `session`, Hyprland en a besoin
sur tout matériel. Les pilotes X (`xf86-video-*`) ne sont plus installés nulle part. La section
`machines.<nom-d-hôte>` de `paquets.toml`, facultative, ne garde que ce qui ne se détecte pas (pour
`caladan` : `sof-firmware`, `alsa-utils`, `fprintd`).

D5 plaçait tout ce qui dépend du matériel dans le fichier de la machine ; D58 précise la règle : on détecte
ce qui se détecte, et le fichier de la machine ne garde que le reste.

Recette sur `caladan` : les pilotes Intel, `nouveau` et X sont retirés ; la session est inchangée, le son
sort dans Firefox sans `gst-plugin-pipewire` ni `pipewire-alsa`, et une fenêtre XWayland s'ouvre, floue à
l'échelle 1,25 comme D25 l'accepte. Les listes Intel ne sont prouvées sur aucun matériel réel ; la
détection l'est par les tests unitaires.

Raison : une nouvelle machine reçoit les bons pilotes sans qu'on écrive une ligne, et une liste par machine
aurait fini par porter des pilotes que personne n'avait décidés, comme sur `caladan`.

*Touché : paquets.toml, paquets.py, tests/test_paquets.py, carnet.*

### D59 · Forme de la procédure : `archinstall`, puis `paquets.toml` et `make paquets`

L'installation tient en deux phases (L1-02). Phase 1, depuis l'ISO : `archinstall` avec une configuration
versionnée, `setup/archinstall.json`, qui ne contient ni disque, ni chiffrement, ni nom d'hôte, ni
utilisateur, ni secret : ils se saisissent au menu. Le fichier n'a pas de champ `version`, qu'`archinstall`
4.5 écrit lui-même. Ses miroirs sont ceux de France, d'Allemagne et de Suisse, à la demande de JuneI. La
recette en machine virtuelle a montré que le menu propose le disque et le chiffrement sans `disk_config` :
le repli prévu n'a pas servi. Phase 2, depuis le dépôt : `make paquets`, Claude Code, puis `make install`.
Les scripts `setup/0x-*.sh` et les listes `packages/*.txt` qu'annonçait le carnet sont abandonnés au profit
d'une source unique, `paquets.toml` : groupes `socle`, `session` et `outils`, table `provisoire` (chaque
paquet nomme l'élément du backlog qui le remplacera), listes `materiel.*` et sections `machines.*`.

`make paquets` vérifie tout avant d'agir : une seule erreur arrête tout, sans rien modifier. Il installe le
manquant et marque l'explicite sans question, puis propose, réponse « non » par défaut, de marquer
l'excédent requis comme dépendance et de retirer l'excédent libre et les orphelins. Trois durcissements de
sûreté, ajoutés à l'exécution :

- tout avertissement de la détection (nom d'hôte absent ou refusé, fabricant inconnu, aucune carte, carte
  NVIDIA, machine sans section) supprime la question de retrait (`pacman -Rns`), avec un message qui le dit ;
  le marquage comme dépendance, non destructif, reste proposé ;
- la lecture de `paquets.toml` refuse toute clé inconnue, au premier niveau comme sous `materiel`, et une
  table `groupes` absente ou vide : une faute de frappe (`[groupe]`) faisait proposer le retrait du noyau ;
- un code 1 de `pacman` ne vaut « rien trouvé » que si ses deux sorties sont vides ; Ctrl-C rend le code
  130, et un `pacman` ou un `pacman-conf` introuvable donne un message lisible et le code 1.

Recette sur `caladan` : 5 paquets installés, `mesa` marqué explicite, 7 passés en dépendance, 18 retirés,
dont `rust`, installé jadis pour compiler `rtk`, dont le binaire est statique ; 89 paquets explicites avant,
70 après, et un second `--dry-run` au plan vide.

Raison : une source unique se relit en un diff, et une procédure qui refuse plutôt que de deviner ne peut
pas retirer par erreur ce qu'une détection incomplète n'a pas vu.

*Touché : setup/archinstall.json, setup/vm.sh, paquets.toml, paquets.py, Makefile, tests/test_paquets.py,
tests/test_archinstall.py, carnet.*

### D60 · `ufw` dans le socle, règles par défaut relevées

`ufw`, actif sur `caladan` sans qu'aucune décision l'ait installé, entre dans `socle`. Relevé à la recette
(`ufw status verbose`) : actif, journalisation basse, entrant refusé, sortant permis, routage désactivé,
aucune règle. Sa configuration sera versionnée le jour où une règle s'ajoute.

Raison : un portable qui change de réseau doit refuser l'entrant par défaut ; les règles d'origine font
exactement cela, rien n'est à écrire aujourd'hui.

*Touché : paquets.toml.*

### D61 · `caladan` réinstallé plutôt que chiffré sur place

Le chiffrement de `caladan` (L1-25) passe par une réinstallation complète selon la procédure, et non plus
par un chiffrement de la racine sur place (révise D53). Rien sur `caladan` n'est irremplaçable : les
fichiers de JuneI vivent sur une autre machine, ses mots de passe dans Bitwarden, et les documents de
`~/Documents` et `~/Downloads` sont copiés par lui sur Google Drive avant l'effacement. La raison de D53,
ne pas risquer la machine de développement avant que la procédure soit prouvée, est tombée avec la recette
en machine virtuelle (D59).

Le relevé de ce qui vit hors du dépôt, fait avant de décider, a trouvé deux manques : l'atelier de
développement par IA, absent de la procédure, devient L1-26 et passe avant ; des services installés mais
jamais activés par la procédure (`ufw`, `power-profiles-daemon`, `bluetooth`, `cups`, `fstrim.timer`), et
le `PATH`, sont ajoutés à L1-25.

Raison : réinstaller fait de `caladan` la recette grandeur nature de la procédure, chiffrement compris ; le
chemin sur place n'aurait produit qu'une procédure à usage unique.

*Touché : backlog (L1-25, L1-26), spec 2026-10-17-outillage-ia.*

### D62 · L'atelier tient en deux dépôts, relié par des liens

L'atelier de développement par IA (L1-26) est reproduit à l'identique, sans amélioration : JuneI n'a pas
encore de vision sur ce qui serait à améliorer, et L3-26 recueille les irritants. Le dépôt public DuneI
porte la façon de le poser (`atelier.toml`, `atelier.py`, destinations `rtk` et `atelier` de
`make install`). Un dépôt **privé**, `JuNeI23/dunei-atelier`, cloné dans `~/dunei-atelier`, porte les
réglages et les instructions de Claude Code, les réglages de rtk, la mémoire de Claude et l'identité git.
Secrets, historique et sessions ne quittent jamais la machine.

Les fichiers sont reliés par liens symboliques. Le risque principal, Claude Code remplaçant le lien en
réécrivant `settings.json`, a été mesuré sur `caladan` : `/config` écrit **à travers** le lien. Claude Code
réordonne en revanche les clés de `settings.json` à son premier lancement et à l'installation d'un plugin :
la différence apparaît dans le clone et se valide une fois. La mémoire est désignée par
`autoMemoryDirectory` dans `.claude/settings.json` **du projet** DuneI, pour ne pas mêler les mémoires
d'autres projets ; ce réglage cesserait d'agir si `blockReadsOutsideWorkingDirectories` était activé un
jour. `~/.gitconfig` n'est pas lié mais inclut le fichier de l'atelier : `gh auth login` y écrit ses
propres lignes avant `make install`.

`make install` ne perd jamais un fichier : un fichier différent est mis de côté sous `<nom>.avant-dunei`
(installation neuve) ou repris dans le clone (lien remplacé), une modification non validée du clone est
elle-même mise de côté, et un souci de l'atelier (`gh` non connecté, clone en échec, dossier
`~/dunei-atelier` qui n'est pas un dépôt git, plugin en échec) devient une note : l'atelier ne bloque
jamais la pose du bureau.

Raison : ce qui est poussé sur un dépôt public y reste dans l'historique, et la mémoire grandira ; le
forfait gratuit de GitHub couvre les dépôts privés.

*Touché : atelier.toml, atelier.py, deploy.py, Makefile, .claude/settings.json, .gitignore, tests, carnet.*

### D63 · rtk épinglé par DuneI

rtk n'est dans aucun dépôt officiel et D56 exclut l'AUR. Ses publications ne sont ni signées ni attestées ;
seule existe une liste `checksums.txt` hébergée avec les archives. DuneI épingle donc la version (1.0.1,
édition par défaut, celle en usage), la somme de l'archive et celle du binaire dans `atelier.toml`.
L'archive est téléchargée et vérifiée **pendant l'inspection** : une somme fausse refuse tout
`make install`, sans rien poser. Le binaire est vérifié de nouveau avant sa pose atomique. rtk ne se met pas
à jour seul : Claude monte la version par un commit. `rtk init` n'est jamais lancé. Écartés : le script
officiel (version variable, vérification contre une liste de même origine) et `cargo` (chaîne Rust lourde).

Raison : un tiers qui compromettrait la publication devrait aussi modifier le dépôt DuneI.

*Touché : atelier.toml, atelier.py.*

### D64 · Claude envoie les changements de l'atelier ; plugins depuis `enabledPlugins`

Toute modification d'un fichier de l'atelier, mémoire comprise, est validée et envoyée aussitôt sur `main`
de `dunei-atelier` par Claude, sans branche ni PR, avec sa ligne `Co-Authored-By`. La règle est écrite dans
le `CLAUDE.md` global de l'atelier, seul ajout fait à l'atelier par L1-26. `make install` et `dunei-maj`
signalent ce qui serait resté sur la machine ; ils n'envoient jamais rien.

Les plugins se lisent dans `enabledPlugins` du `settings.json` de l'atelier, sans version épinglée. La
recette en machine virtuelle a montré que le marché `claude-plugins-official` n'est enregistré qu'au premier
lancement interactif de Claude Code : il est déclaré dans `extraKnownMarketplaces`, et `make install` le
déclare (`claude plugin marketplace add`) avant d'installer ses plugins. Les appels réseau de l'application
ont un délai de 300 s ; un plugin en échec n'empêche pas les suivants.

Raison : « tu gères cela » (JuneI) ; une seule source pour la liste des plugins.

*Touché : dunei-atelier (claude/CLAUDE.md, claude/settings.json), atelier.py, config/bin/dunei-maj.*

### D65 · La machine de recette se pilote par QMP

`setup/vm.sh` ouvre un canal de contrôle QMP (`~/.cache/dunei-vm/qmp.sock`) : Claude y tape au clavier
(`send-key`) et lit l'écran par une capture de la fenêtre QEMU (grim), sans rien installer dans la machine
virtuelle. Avec l'affichage accéléré (`virtio-vga-gl`), la capture native de QMP (`screendump`) échoue dès
que l'invité passe en mode graphique (« no surface ») ; elle reste utile en console, donc pour l'invite du
PIN de L1-25. Les raccourcis à `SUPER` vont à l'Hyprland de `caladan` tant que la fenêtre n'a pas capturé
le clavier (Ctrl + Alt + G).

Raison : une recette fidèle ne modifie pas la machine qu'elle teste ; SSH aurait demandé `sshd` dans
l'invité et n'existe pas avant le déverrouillage du disque.

*Touché : setup/vm.sh, carnet.*

## 2026-10-18 — Chiffrement de `caladan` (L1-25)

### D66 · Services système par liste blanche, pare-feu allumé par `make install`

Les unités système que DuneI active sont nommées dans `services.toml`, sur le modèle de `session.toml` pour
la session (D50) : `ufw.service`, `power-profiles-daemon.service`, `bluetooth.service`, `cups.socket` et
`fstrim.timer`. La destination `socle` de `make install` active et démarre, par `sudo`, chaque unité qui ne
l'est pas, et lance `ufw --force enable` tant que `/etc/ufw/ufw.conf` ne porte pas `ENABLED=yes`. Une unité
inconnue de systemd refuse tout `make install`, en demandant de déclarer son paquet. Retirer une ligne ne
désactive rien. L'impression démarre à la demande (`cups.socket`) plutôt qu'en service permanent ; un
service dont le paquet est provisoire (`bluez`, `cups`) est activé tant que le paquet l'est.

Recette en machine virtuelle, installation neuve : `ufw` actif (entrant refusé, sortant permis), les cinq
unités activées, `bluetooth` inactif faute de contrôleur.

Raison : le relevé du 2026-10-17 a trouvé ces services installés par la procédure mais jamais activés ;
`caladan` ne les avait que parce qu'ils y avaient été activés à la main. Une liste se relit en un diff, et
le pare-feu d'un portable doit être allumé dès l'installation.

*Touché : services.toml, deploy.py, tests/test_deploy.py, carnet.*

### D67 · Le `PATH` posé par `/etc/profile.d`

`make install` pose `/etc/profile.d/dunei-bin.sh` (destination `systeme`), qui ajoute
`${XDG_BIN_HOME:-$HOME/.local/bin}` en fin de `PATH`, une seule fois. `/etc/profile` le lit à toute
connexion en console, et uwsm le reprend pour la session graphique. Il prend effet à la connexion
suivante ; `make install` le dit au lieu de demander d'éditer le shell. Écartés au regard de l'exigence
(kitty **et** console) : un fichier du shell de l'utilisateur, propre à un shell et hors du dépôt, et
`environment.d`, que la connexion en console ne lit pas.

Recette en machine virtuelle : le dossier figure une fois dans le `PATH` de kitty, ouvert depuis la session,
et dans celui d'une console.

Raison : `dunei-maj` doit se lancer sur une machine neuve sans geste écrit nulle part ; un seul fichier
système couvre la console et la session.

*Touché : systeme/etc/profile.d/dunei-bin.sh, deploy.py, tests/test_deploy.py, tests/test_shellcheck.py, carnet.*

### D68 · `make chiffrement` : une étape par passage, l'état lu sur le disque

Le passage de la phrase d'`archinstall` à la puce TPM2 avec phrase et à une clé de secours est une commande
du dépôt, `make chiffrement` (`chiffrement.py`), et non une suite de commandes du carnet. Elle ne garde
aucune mémoire hors du disque : elle lit les métadonnées LUKS, la ligne de commande du noyau, le fragment
de `mkinitcpio` et l'identifiant du démarrage en cours, en déduit l'étape, fait celle-là seule, puis
s'arrête. Trois passages, séparés par deux redémarrages : amorçage systemd ; clé de secours puis puce ;
retrait de la phrase d'origine. Le premier redémarrage prouve l'amorçage systemd et la disposition `uk`
avant toute nouvelle inscription : si l'image ne démarrait pas, aucune clé ne servirait. Le second prouve
l'ouverture par la puce.

Seule mémoire, la marque `/var/lib/dunei/chiffrement-puce` reçoit l'identifiant du démarrage **avant**
l'inscription de la puce. Une puce sans marque ne peut alors venir que d'une marque effacée : l'état est
déclaré incohérent, jamais pris pour redémarré, car retirer la phrase sans preuve du second redémarrage
romprait la règle. Ce cas se résout à la main, selon le carnet. `python3 chiffrement.py --etat` affiche les
voies et l'étape sans rien modifier. La commande refuse de tourner en root et hors d'un terminal
interactif, sortie comprise : la clé de secours ne passe jamais dans un fichier ou un tube. Ses
dépendances sont déclarées dans `socle` : `tpm2-tss`, que le jeton TPM2 de `cryptsetup` exige, et
`python`, jusque-là installé par `archinstall` seul.

Raison : une commande versionnée se teste et se rejoue ; une étape par passage, déduite du disque, se
relance sans danger après un Ctrl-C, une coupure ou un redémarrage, sans état à réparer.

*Touché : chiffrement.py, Makefile, paquets.toml, tests/test_chiffrement.py, tests/donnees/, carnet.*

### D69 · Aucune voie retirée avant que la suivante soit prouvée

La clé de secours s'affiche une fois, sans être écrite nulle part ; JuneI la range dans Bitwarden, puis la
**retape** : elle doit ouvrir le volume (`cryptsetup open --test-passphrase`) avant que la puce soit
inscrite. Avant de retirer la phrase d'origine, la commande éprouve la puce **mécaniquement**
(`cryptsetup open --test-passphrase --token-only --token-id <jeton>`, qui demande la phrase), et refuse si
elle échoue. Une réponse « oui » à la question sur l'invite vue au démarrage ne suffit pas : la phrase de la
puce et celle d'`archinstall` sont la même chaîne, et seule l'épreuve du jeton distingue l'ouverture par la
puce d'un repli sur la phrase. Les invites relevées en machine virtuelle, citées par la commande : « Please
enter LUKS2 token PIN » pour la puce, « Please enter passphrase for disk root » pour la phrase d'origine.
La commande ne retire jamais la dernière voie d'accès.

Juste avant ce retrait, la clé de secours est **retapée une seconde fois**, lue dans Bitwarden : au passage
2, elle était encore à l'écran, et seule une saisie faite après un redémarrage prouve la copie de Bitwarden
(relecture finale). Au passage 2 aussi, l'écran est effacé avant la saisie, une fois la clé rangée. Tout
échec refuse le retrait. Seul le refus de la clé par `cryptsetup` (code 2) est pris pour une clé fausse et
fait proposer son retrait ; un Ctrl-C ou une autre erreur ne fait rien. Une clé de secours se remplace dans
le même ordre : la nouvelle inscrite et retapée, puis l'ancienne retirée, jamais l'inverse.

Raison : la feature échoue si le disque peut se retrouver sans voie d'accès que JuneI sache utiliser ;
chaque retrait suit donc une preuve que la machine elle-même a vérifiée.

*Touché : chiffrement.py, tests/test_chiffrement.py, carnet (dont « Remplacer la clé de secours »), spec
§ 5.3.*

### D70 · Réglages d'amorçage possédés par la seule commande ; image d'origine gardée au menu

Le fragment `/etc/mkinitcpio.conf.d/10-dunei-chiffrement.conf` (étapes `systemd`, `sd-vconsole`,
`sd-encrypt`), versionné dans `chiffrement/`, et la ligne `/etc/kernel/cmdline` (`rd.luks.name`,
`rd.luks.options`) sont posés par `make chiffrement` seul ; `make install` n'y touche pas. Sinon, une mise
à jour du noyau entre `make install` et la commande produirait une image dont les étapes ne correspondent
pas à la ligne. Avant de les poser, la commande garde la ligne d'origine (`cmdline.avant-dunei`) et l'image
unifiée d'origine (`arch-linux-avant-dunei.efi`), que systemd-boot propose au menu sans en faire l'entrée
par défaut. Un échec ou un Ctrl-C pendant `mkinitcpio` rétablit l'état d'avant. Les deux copies sont
retirées avec la phrase d'origine, la seule qu'ouvre l'image d'origine. Aucun module de la puce n'est à
ajouter : `tpm_tis` et `tpm_crb` sont intégrés aux noyaux `linux` et `linux-lts` d'Arch.

Raison : un seul propriétaire par fichier évite deux sources de vérité sur l'amorçage ; l'image d'origine
garde un démarrage connu tant que la phrase d'origine existe.

*Touché : chiffrement.py, chiffrement/10-dunei-chiffrement.conf, carnet.*

### D71 · *Discards* permis sur la racine chiffrée

Le volume est ouvert avec `discard` (`rd.luks.options=<UUID>=tpm2-device=auto,discard`). C'est ce qui donne
un effet à `fstrim.timer` (D66) et garde au SSD ses performances et sa durée de vie. Le prix : un SSD lu
hors de la machine révèle quels blocs sont occupés, donc la taille approximative des données et le type de
système de fichiers, sans rien révéler de leur contenu.

Raison : la menace couverte est le vol, machine éteinte (D53) ; la répartition des blocs libres n'en dit
rien d'utile, alors qu'un SSD sans *discards* se dégrade.

*Touché : chiffrement.py, carnet.*

### D72 · `make phrase` : la clé de secours éprouvée d'abord, systemd remplace la puce

Quand JuneI change son mot de passe de session, `make phrase` réaligne la phrase de la puce, une fois le
chiffrement terminé. La répétition en machine virtuelle a montré que `systemd-cryptenroll` 262 retire de
lui-même l'inscription TPM2 précédente dès qu'il en inscrit une nouvelle, quel que soit le moyen
d'ouverture, ce que son manuel ne dit pas : l'ancienne phrase cesse d'ouvrir le disque avant que la
nouvelle soit éprouvée, et la garder n'est pas possible. D'où l'ordre : la clé de secours est retapée et
doit ouvrir le volume, sinon rien n'est fait ; puis la nouvelle puce est inscrite (ouverture par l'ancienne
phrase, ou par la clé de secours) ; l'état est relu, et l'ancien emplacement n'est retiré que s'il existe
encore (systemd plus ancien) ; la nouvelle puce est enfin éprouvée par son jeton. Après l'inscription, un
échec ne retire rien et dit la vérité : la clé de secours ouvre toujours le disque, `make phrase` se
relance. La première version, qui retirait la nouvelle inscription sur échec, pouvait laisser la clé de
secours seule ; elle est corrigée avant toute machine réelle.

La branche par la clé de secours sert aussi à réinscrire une puce remise à zéro : le carnet passe par
`make phrase` plutôt que par une commande écrite à la main. Les phrases fausses comptent contre la puce,
qui se bloque après quelques échecs et refuse alors la bonne phrase (relevé en machine virtuelle) : la
commande le dit avant chaque invite de la puce, et son message d'échec demande d'attendre plutôt que de
relancer en boucle ; le carnet donne le déblocage.

Raison : la clé de secours éprouvée devient la garantie qu'offrait l'ancienne inscription ; un changement
de phrase raté oblige au pire à ouvrir le disque par elle.

*Touché : chiffrement.py, tests/test_chiffrement.py, carnet (« Secours », « Verrouillage de la puce »).*

### D73 · Phase 1 : `loadkeys uk` avant `archinstall`, racine cochée au chiffrement

Deux pièges d'`archinstall` 4.5, trouvés à la répétition en machine virtuelle. **Le clavier** :
`archinstall --config` ne règle que la disposition du système installé ; la console de l'ISO reste
américaine pendant le menu. La phrase de chiffrement et le mot de passe y sont saisis en interprétation
américaine, puis refusés au premier démarrage, où l'initramfs et la console sont en `uk`. Le carnet fait
donc taper `loadkeys uk` avant `archinstall`, et vérifier `"` et `@` à l'invite. **Le chiffrement** : le
sous-menu « Partitions » de Disk encryption n'a aucune partition cochée par défaut ; sans la racine cochée,
`archinstall` revient en silence à « No Encryption ». Le carnet nomme le chemin du menu et l'aperçu
attendu, « Partitions: 1 selected ».

Raison : ni l'un ni l'autre ne se voit avant le premier démarrage ; le premier rendrait `caladan`
inaccessible, le second l'installerait en clair.

*Touché : carnet.*

### D74 · Phrase du disque et mot de passe de session : une seule phrase, gardées toutes deux

Confirmation de la réserve de D53 : le disque demande la phrase au démarrage, puis la session s'ouvre
verrouillée (D51), et JuneI retape la **même** phrase sur le verrou. Le « PIN » de la puce est une phrase
de passe, tout caractère admis, renforcée par Argon2id avant la puce ; c'est le mot de passe de session. La
phrase donnée à `archinstall` est déjà la phrase définitive, pour n'en manier qu'une pendant toute
l'installation. La commande ne vérifie pas que la phrase du disque égale le mot de passe de session
(aucune dépendance à PAM) : JuneI en répond, et `make phrase` suit chaque `passwd`. L'empreinte (L2-37)
pourra remplacer la frappe sur le verrou, jamais l'ouverture du disque.

Raison : l'idéal, l'empreinte seule et une fois, n'est pas possible pour le disque ; un seul secret à
retenir vaut mieux que deux, et le verrou garde la session si la machine est volée allumée.

*Touché : spec 2026-10-17-chiffrement-caladan, carnet.*

## 2026-10-19 — Miroirs (L2-39)

### D75 · Miroirs : un miroir retiré lève la réserve sur leur tri, L2-39 au lot 2

Après la réinstallation de `caladan`, `pacman -Syu` affiche deux erreurs 404 : le premier
miroir de la liste écrite par `archinstall`, `elda.asgardius.company`, ne sert plus `/archlinux/` et ne
figure plus dans la liste officielle d'archlinux.org. pacman passe au miroir suivant, la mise à jour se
fait ; le défaut est le bruit et une requête perdue à chaque synchronisation. La liste, rangée par pays puis
par ordre alphabétique, n'est ni triée par vitesse ni purgée. Correction immédiate : la ligne mise en
commentaire dans `/etc/pacman.d/mirrorlist`, par JuneI. La spec 2026-10-16-installation-rejouable
écartait `reflector` « tant qu'aucun miroir ne pose problème » : la condition est remplie. Le tri et la
vérification des miroirs entrent au backlog (L2-39), l'outil restant à choisir après repérage.

Raison : la liste d'`archinstall` est un instantané qui vieillit ; une procédure rejouable ne doit pas
dépendre de la chance sur le premier miroir.

*Touché : backlog, carnet.*

## 2026-10-19 — Recette de `caladan` (L1-25)

### D76 · `caladan` recetté ; noyau et `make phrase` non forcés sur la machine

JuneI a réinstallé `caladan` selon le carnet, sans Claude, puis mené `make chiffrement` en trois passages.
Relevé : racine LUKS2 ouverte par la puce et la phrase, clé de secours rangée dans Bitwarden et retapée deux
fois, phrase d'`archinstall` retirée, image de secours supprimée, aucune unité en échec, services de
`services.toml` actifs, paquets alignés sur `paquets.toml` à l'excédent d'`archinstall` près. La puce, une
Nuvoton, se bloque après 31 phrases fausses, en oublie une toutes les 10 minutes, et son déblocage manuel
est protégé par le micrologiciel (`lockoutAuthSet`) : seule l'attente la débloque. Au second redémarrage,
une première phrase a été refusée par la puce, la seconde acceptée.

La mise à jour du noyau et `make phrase` ne sont pas éprouvés sur `caladan` : aucun noyau n'était à mettre
à jour, aucune phrase à changer, et réinstaller les noyaux d'une machine qui vient de l'être pour cocher la
ligne a été écarté par JuneI. Les deux sont prouvés en machine virtuelle ; ils se vérifient à leur
première occasion réelle. L1-25 et L1-03 sont clos, validés par JuneI en l'état.

Raison : une recette relève ce que la machine fait réellement ; une opération factice coûte un redémarrage
et du risque pour une preuve déjà acquise.

*Touché : carnet, backlog, direction, spec 2026-10-17-chiffrement-caladan.*

## 2026-10-19 — Contrôle de la génération (L1-21)

### D77 · `generated/` verrouillé en deux étages ; contournement réservé à JuneI

Le point sur L1-21 a montré que la génération était déjà dans la chaîne (`make install` régénère avant de
déployer), mais que le contrôle promis par le carnet n'était imposé nulle part : `make check` ne tournait
que si l'on y pensait, et ne voyait pas un fichier généré jamais ajouté à git. Le risque nommé par JuneI :
Claude ou un sous-agent qui retouche `generated/` ou oublie de régénérer, sans que rien ne l'arrête avant
l'écran.

Retenu, option D sur quatre : un crochet `pre-commit` versionné (`.githooks/`, activé par `make install`
via `core.hooksPath`), qui régénère et compare en 0,3 s sans lancer les tests ; et un contrôle GitHub,
`make check` complet dans un conteneur `archlinux`, exigé sur `main` par un *ruleset* versionné
(`setup/github/regle-main.json`), qui refuse aussi tout push direct. `make check` refuse désormais un
fichier non suivi de `generated/`, mais pas un fichier correct déjà indexé.

Le rôle administrateur peut passer outre par `gh pr merge --admin`, en PR seulement : ce contournement est
**réservé à JuneI**. Comme Claude travaille avec le même compte GitHub, la règle est écrite dans
`CLAUDE.md` et rendue mécanique par deux refus des réglages de Claude Code (`gh pr merge` portant
`--admin`, toute commande `gh api` qui contient `merge`), ajoutés à la demande de JuneI après que la
relecture de la spécification a trouvé la fusion par l'API. Ces refus arrêtent le réflexe, pas un détour
délibéré. Le crochet, lui, reste contournable par Claude (`--no-verify`), sur décision de JuneI : le
second étage est le verrou.

Écartés : l'outil `pre-commit` (un gestionnaire complet pour un seul contrôle), des crochets locaux seuls
(un `--no-verify` suffit à passer), le contrôle GitHub seul (l'erreur ne se voit qu'après le push), aucun
contournement (proposé en recommandation, non retenu par JuneI).

Recette du 2026-10-19 : refus du crochet sur `caladan`, contrôle vert en 46 s, fusion d'une PR jetable
fausse refusée, push direct sur `main` refusé, refus de Claude Code constatés. Le contrôle installait
d'abord `luajit`, sans `math.type` : il installe `lua` 5.5, celui de Hyprland. La relecture finale a fait
juger le crochet sur l'index exporté plutôt que sur l'arbre de travail, qui acceptait un commit dont la
source indexée n'était pas régénérée.

Raison : une valeur recopiée ou oubliée est un défaut au même titre qu'un bogue (bible, ch. 11) ; le
verrou doit tenir sans reposer sur l'attention de quelqu'un, et le premier étage évite l'aller-retour.

*Touché : Makefile, .githooks/pre-commit, deploy.py, .github/workflows/controle.yml,
setup/github/regle-main.json, tests/, CLAUDE.md, dunei-atelier (claude/settings.json), README, carnet,
backlog, direction, spec et plan 2026-10-19-controle-generation.*

### D78 · Lot 1 fermé avec deux réserves ; relevés de veille d'avant la réinstallation gardés

2026-10-19. La recette de sortie du lot 1 compte dix-sept lignes, et non seize comme l'annonçait le
carnet : la ligne du lecteur d'empreinte s'était ajoutée sans que le décompte suive. Quinze passent sur
`caladan` réinstallé. Deux ne passent qu'en partie, faute de matériel, et JuneI accorde la
**dérogation** de poser l'étiquette `lot1` sans attendre :

- **Veille avec écran externe** : les trois veilles passent ; aucun écran externe n'est disponible. La
  réserve rejoint celle de L1-09 et sera levée dès qu'un écran le sera.
- **Changement de sortie audio** : le son sort, mais la machine n'a qu'une sortie, ses haut-parleurs, et
  aucun casque filaire n'est disponible. La bascule sera éprouvée par un casque Bluetooth, avec la
  vérification du service (L3-05).

Les relevés de veille, de décharge et de capot datent du 15 et du 16 octobre (L1-09), avant la
réinstallation chiffrée du 19. Refaire les trois veilles, le capot et une nuit de décharge a été proposé
en recommandation ; JuneI a choisi de garder les relevés. La recette les reprend en le disant.

La ligne « la fenêtre active se distingue des autres » est jugée selon D29 : au lot 1, aucun repère de la
fenêtre active n'existe, par décision ; ce n'est pas une réserve.

Raison : les deux manques tiennent au matériel absent, pas à la procédure ; aucune ligne ne demande de
corriger le dépôt, et le lot 2 n'en dépend pas. Bloquer le lot sur l'achat d'un écran ou d'écouteurs
n'apporterait rien au socle.

*Touché : carnet (recette de sortie), backlog (L1-09, L3-05), direction.*

### D79 · Capture d'écran provisoire par hyprshot, rôle à variantes

2026-10-22. JuneI a besoin de capturer l'écran tout de suite, pour réunir les références visuelles de
la coque, sans attendre la capture DuneI du lot 2 (L2-30). `Print` capture une zone, `SHIFT + Print` une
fenêtre choisie au clic, `CTRL + Print` l'écran actif ; l'image est enregistrée dans `~/Images/Captures`,
copiée dans le presse-papiers et annoncée par une notification de `dunst`.

Repérage : hyprshot, du dépôt `extra`, est un script de quelques kilooctets écrit pour Hyprland au-dessus
de `grim` et `slurp`, déjà installés, et il apporte `wl-clipboard`. Un script maison sur les mêmes outils
aurait été du code écrit pour être jeté ; satty ajoute l'annotation, dont la collecte n'a pas besoin.
hyprshot entre dans `[provisoire]`, rattaché à L2-30.

Une touche lance un rôle, jamais un logiciel (L1-16) ; or la capture en demande trois commandes. Un rôle
peut donc être une table de variantes, que l'entrée du raccourci nomme par `variante`. Le contrôle de
`clavier.lua` refuse une variante manquante, inconnue, ou demandée à un rôle qui n'en a pas. Remplacer
l'outil reste l'affaire de `roles.lua` seul.

Complément du 29 novembre 2026. À la demande de JuneI, les trois variantes du rôle `capture`
enregistrent désormais dans `~/Documents/Images/Captures`. Hyprshot crée le dossier à la première capture.

*Touché : carnet (raccourcis), backlog (L2-30), direction.*

### D80 · La coque est écrite en QML sur Quickshell ; sobriété exigée, sans budget chiffré

2026-10-22. La technologie de la coque du lot 2 est **Quickshell** (QML sur Qt 6, version 0.3.2 du dépôt
`extra`). Toute la coque — barre, lanceur, overlays, écrans système, réglages, bibliothèque de composants —
s'écrit au-dessus.

Repérage : Quickshell, AGS et Astal, Ignis, Fabric, eww, les voies Rust natives (gtk4-rs et relm4, iced et
iced_exwlshell, libcosmic, Slint), pleamar et hyprtoolkit ont été comparés sur le rendu et le mouvement,
l'intégration à Hyprland, la consommation des tokens, la performance et la pérennité. Quickshell est le seul
à couvrir d'origine les éléments difficiles du lot : agent polkit (L2-24), vignettes de fenêtres (L2-17),
verrouillage par `ext-session-lock` et PAM (L2-22), shaders pour le dithering (L2-05) et les formes qui
s'étirent. Il recharge à chaud, ce qui sert la validation à l'écran. AGS et Astal restent l'alternative
crédible, mais GTK 4 a déprécié les shaders personnalisés et ni le polkit ni la capture de fenêtres n'y sont
fournis. eww et Fabric sont à l'abandon ou trop jeunes, Slint n'a pas de layer-shell, hyprtoolkit vise les
petits outils.

**Rust** a été examiné à la demande de JuneI. Dans une coque, le langage n'est pas le goulot : le coût
est le rendu et le flou, faits par la carte graphique et par Hyprland, et Quickshell rend déjà en C++
natif. La voie Rust obligeait à réécrire tous les services, n'offrait que des popups immatures et perdait
le rechargement à chaud. Elle reste ouverte pour un service précis qui s'avérerait lourd, derrière un
socket ou D-Bus, comme DankMaterialShell le fait avec un démon Go.

**Preuve par maquette** (`proto/ilot`, jetable). Sur `caladan` : les ressorts de `motion.toml` rendus par
le ressort du banc L1-23, interruption comprise ; un îlot qui s'étire entre quatre états à 60 images par
seconde, sans image en retard, même repris en vol toutes les 250 ms ; un corps dessiné en un shader
(champ de distance, sheen tramé IGN, arête de lumière) compilé par `qsb` ; le flou appliqué par le seul
protocole `ext-background-effect`, sans règle de couche. Relevés : 0,1 % de processeur au repos, 15 % d'un
cœur et 30 % de charge GPU en morphing continu, 157 Mio de PSS, dont 111 pour le socle Qt et Mesa qu'une
barre vide charge déjà ; démarrage en 240 ms. JuneI a validé le rendu à l'écran.

**Ressources.** La mémoire est le point faible de Qt : Noctalia, grande coque Quickshell, l'a quitté pour
un rendu C++ maison après une fuite par écran branché. JuneI ne fixe **pas de budget chiffré**, dans la
ligne de « aucun budget de rendu » ; il exige en revanche une **optimisation de l'usage des ressources**,
inscrite à la définition de terminé : toute surface qui n'est pas visible en permanence se charge à la
demande et se libère à la fermeture, et chaque élément écrit est relevé (processeur au repos, mémoire)
avant sa fusion, pour qu'une dérive se voie à la feature qui la cause. La réserve sur plusieurs écrans
sera éprouvée avec l'écran externe (D78).

Écart corrigé au passage : la bible compte sept transitions (`navigate` comprise) ; le backlog en comptait
six.

*Touché : backlog (L2-01, L2-06, définition de terminé), direction, `paquets.toml`, `proto/ilot`.*

### D81 · Les tokens de la coque : JSON surveillé, états précalculés, bascule d'un bloc

2026-10-22. L2-34 branche les tokens sur Quickshell. Le générateur écrit `coque-tokens.json` (couleurs en
sRGB, matière, tailles, états composés, anneau de focus), `make install` le dépose avec `motion.json` sous
`~/.config/dunei/`, et le module QML `coque/Theme` le surveille. Le détail des choix :

- **Combinaisons d'états générées.** Le générateur calcule, pour chaque rôle de surface, chaque sélection et
  chaque interaction, le fond et le texte résultants ; le QML ne convertit aucune couleur (`color.py` reste
  l'unique conversion). Entre deux couleurs générées, le QML n'interpole qu'en sRGB, ce qui a été mesuré :
  ΔE OKLab au plus 0,013 au milieu d'une transition, sur les teintes 0, 55, 200 et 265, sous le seuil de
  perception d'environ 0,02 ; les couleurs au repos sont exactes.
- **JSON surveillé, non du QML généré.** Un fichier QML qui change recharge toute la coque ; un JSON qui change
  ne fait que remplacer les valeurs. C'est ce qui permet la bascule de teinte à chaud, sans recréer de fenêtre.
- **Emplacement `~/.config/dunei/`**, remplaçable par la variable `DUNEI_TOKENS_DIR` (la planche s'en sert
  pour son brouillon, sans toucher à `generated/`).
- **Anneau de focus sur l'accent autonome** (`accent_standalone`), 2 px ; JuneI a validé la couleur à l'écran
  (bible, chapitre 7). `ring_offset_row` (−1) est ajouté à `tokens.toml` pour le décalage de l'anneau des
  rangées, qui n'avait pas de valeur propre.
- **Liserés physiques.** Le générateur exporte `render.hairlinePhysical` (règle `hairlines_in_physical_pixels`) ;
  `Theme.hairline(dpr)` n'en tire que la conversion d'unité (1 / facteur d'échelle). La règle reste dans les
  tokens, pas dans le QML.
- **`ready` posé après les données.** Défaut d'ordre découvert à la tâche 5 : `ready` pouvait devenir vrai avant
  que les raccourcis (`Theme.color`, `Theme.space`…) soient réévalués, d'où des centaines d'erreurs chez un
  consommateur synchrone. `ready` est désormais affecté impérativement après `tokens`, dans `onParsed`.
- **`ColorSpring`** : un changement de thème est appliqué d'un bloc, sans animation, pour que tout bascule dans
  la même image (règle de JuneI) ; un changement d'état s'anime par le ressort `transitions.state`, repris en
  vol depuis la couleur affichée.
- **Hors périmètre** : `proto/ilot` reste une maquette jetable, et `proto/motion` le banc de réglage du
  mouvement conservé comme outil (D13) ; ni l'un ni l'autre ne passe sur le module `coque/Theme`.
  `physics.js` est déplacé dans `coque/Theme/` et tous deux le retrouvent par un lien symbolique.
- **Import.** Quickshell 0.3.2 sert la coque par un système de fichiers virtuel limité à sa racine : un import
  relatif qui en sort n'est pas résolu. Repli : un lien symbolique relatif sous la racine de chaque coque
  (`essai/Theme -> ..`, `planche/Theme -> ../../Theme`) et `import "Theme"`.

*Touché : carnet (« Les tokens de la coque »), backlog (L2-34), direction, bible (chapitre 7), conception de
L2-34, `tokens.toml`, `coque/`.*

## 2026-10-24 — Bibliothèque de composants (L2-01)

### D82 · La bibliothèque de composants : gabarits sans style, états hérités, formes à la macOS

2026-10-24. L2-01, avec L2-02 et L2-03, livre le module QML `coque/Composants`, voisin de `coque/Theme` : les
sept primitives de la bible, les six états composables, le modificateur `inactive`, les contrôles de couche 1
qui en sont des assemblages et les compléments que JuneI a demandés au fil de cinq validations à l'écran. La
conception (`docs/superpowers/specs/2026-10-23-composants-design.md`, v0.10) porte le détail ; voici les choix
et leur raison.

- **Base `QtQuick.Templates`.** Les contrôles reposent sur les gabarits sans style de Qt (`T.AbstractButton`,
  `T.CheckBox`, `T.RadioButton`, `T.Switch`, `T.TabButton`, `T.TabBar`, `T.Slider`, `T.SpinBox`,
  `T.ItemDelegate`, `T.TextField`). Ils fournissent survol, pression, coche, touches Espace et Entrée, rôles
  d'accessibilité, et surtout `visualFocus`, vrai seulement pour un focus venu du clavier : c'est, en Qt 6.12,
  le seul moyen de réserver l'anneau de focus au clavier, la raison du focus n'étant pas lisible depuis QML.
  Mesures du repérage (300 instances rendues hors écran, mémoire résidente maximale) : éléments nus 60,3 Mo,
  Templates 63,0 Mo (2,4 Mo à l'import, une instance ne pesant pas plus qu'un élément nu), Controls Basic
  68,6 Mo. Les éléments nus obligeaient à tout réécrire, sans `visualFocus` ; Controls Basic est un style
  qu'il aurait fallu écraser.
- **Import côte à côte.** Quickshell ne résout pas un module situé au-dessus de la racine de la coque lancée
  (D81). Chaque coque qui consomme la bibliothèque porte donc deux liens symboliques relatifs sous sa racine,
  `Theme` et `Composants` (`coque/outils/planche/Composants -> ../../Composants`), et importe `"Theme"` et
  `"Composants"` ; les fichiers de `Composants` importent `"../Theme"`, qui désigne le même dossier. Il n'existe
  ainsi qu'**un seul singleton** `Theme` : deux auraient lu deux fois les tokens et pu diverger au changement de
  teinte. `test_un_seul_theme` le vérifie dans un vrai Quickshell (un seul « Theme : chargé » au journal).
- **Rôle `controlRaised` et cran des contrôles.** Un contrôle est un cran au-dessus de son conteneur, comme le
  veut l'annexe E (« E3 rel. ») : un bouton sur une fenêtre prend `surfacePanel`, sur un panneau
  `surfaceRaised`. Sur un conteneur déjà à `surfaceRaised` (dialogue, popover), il n'existe pas de rôle
  au-dessus : le générateur calcule `controlRaised`, à l'échelon 4 de luminosité (`control-raised = 4` dans
  `tokens.toml`), avec ses seize combinaisons d'états. Ce n'est pas un cinquième niveau d'élévation : ni sheen,
  ni liseré, ni ombre, seulement un fond. Il partage l'échelon de `border-subtle`, ce qui est sans conséquence,
  un contrôle n'ayant pas de bordure par défaut. Le contrôle APCA du générateur, étendu à ce rôle, mesurait
  `text-primary` sur `control-raised` à Lc 88,1, sous la cible de 90 du texte courant. JuneI a choisi
  d'éclaircir le texte plutôt que de bouger l'échelon : la table `[role_text]` de `tokens.toml` donne
  `text-emphasis` au texte des états sans accent de ce rôle, et `dunei_theme/checks.py` contrôle chaque fond
  avec le texte qu'elle lui donne. Sur les quatre teintes des instantanés, il atteint au moins Lc 95,7 au repos,
  92,9 au survol et 97,3 à la pression ; l'avertissement a disparu. Une rangée et un champ, eux, prennent le
  rôle de leur conteneur : une rangée non sélectionnée se confond avec sa liste, un champ s'enfonce sous son
  fond.
- **Élévation déduite du rôle.** Une `Surface` déclare son rôle de fond (`role`, publié en `dnRole`) ; son
  élévation par défaut en découle (fenêtre e1, panneau e2, relevé e3, par `Etats.niveau`). Deux propriétés
  indépendantes pouvaient diverger : une surface déclarée panneau aurait peint le fond d'un autre niveau, et
  ses contrôles auraient pris un cran faux. Une surface au rôle détaché de son fond surcharge `elevation`.
- **Héritage par remontée.** Le rôle de fond et le modificateur `inactive` se lisent en remontant les parents
  jusqu'au premier qui les déclare ; le moteur QML enregistre la dépendance sur chaque `parent`, si bien que la
  valeur reste réactive, reparentage compris. Une propriété attachée qui se propage aurait exigé un greffon
  C++, un singleton ne descend qu'à la fenêtre et non au panneau.
- **Rapport de pixels lu sur la fenêtre.** Le séparateur et le curseur de texte lisent
  `QsWindow.window?.devicePixelRatio`, et non `Screen.devicePixelRatio` : sous Wayland, avec une échelle
  fractionnaire (1,25 sur `caladan`), le rapport de l'écran n'est pas celui de la surface où l'élément est
  rendu, et un liseré d'un pixel physique en sortait flou ou doublé. Le repli vaut 1 hors de toute fenêtre.
- **Focus des rangées en contour intérieur.** Une rangée ne porte jamais l'anneau extérieur des contrôles
  (annexe E). Son focus est un contour de `focus.color`, d'épaisseur `focus.width`, sur toute la largeur, tracé
  vers l'intérieur selon `focus.rowOffset` (−1) et qui suit l'arrondi de la pastille de sélection. Le fond ne
  change pas, ce qui permet au focus de se cumuler avec la sélection et le survol, comme la bible l'exige. Une
  `ListView` n'ayant pas de `visualFocus`, la liste retient la dernière façon dont on l'a atteinte : une touche
  montre le contour, un clic le masque.
- **Un seul arrêt de tabulation par liste et par barre d'onglets.** Une liste prend le focus à la tabulation et
  ses flèches déplacent `currentIndex`. La barre d'onglets fait de même : seul l'onglet coché est un arrêt, les
  flèches gauche et droite cochent le voisin. Avec un arrêt par onglet, Maj+Tab depuis l'onglet coché menait à
  son voisin, dans la même barre, qui gardait donc le focus et son accent : JuneI l'a lu à l'écran comme une
  couleur qui ne revenait pas. C'est le motif usuel des onglets (GTK, WAI-ARIA) et du contrôle segmenté de
  macOS. L'anneau de focus entoure toute la barre, ce qui supprime son chevauchement avec le segment voisin.
- **Logique des sélections.** Trois sélections, en plus de `none` : `active` (fond d'accent, la sélection d'une
  liste ou d'une barre qui a le focus, en elle ou dans un descendant), `inactive` (fond neutre teinté, la même
  sélection sans le focus, indispensable en tuilage) et `activeMuted` (l'accent sans chroma, qui remplace tout
  accent restant sous le modificateur `inactive` ; l'anneau prend alors `focus.colorMuted`). Dans une liste, la
  sélection suit `currentIndex`, comme dans une barre latérale de macOS ; dans un menu, elle suit aussi le
  survol (`selectionSuitSurvol`), comme dans un menu de macOS.
- **`overlay` complète, `FenetreAttention` extraite.** La primitive porte tout son comportement dès L2-01, hors
  flou et transitions : trois familles, les deux de l'annexe E (attention et contextuel) et l'infobulle, à part,
  qui ne prend jamais le clavier et que seule son ouvreuse ferme, au départ du pointeur ou au clic, jamais par
  Échap ni par un clic extérieur ; la fermeture par Échap et par clic extérieur des deux autres, la prise du
  clavier (`Exclusive` pour une attention, `HyprlandFocusGrab` pour un contextuel), l'exclusivité de l'attention
  par le singleton `Overlays`, l'ancrage du contextuel. Une attention s'ouvre sur l'écran du moniteur
  qu'Hyprland dit focalisé, repli sur le premier écran, pour rester agnostique de la machine. Les fenêtres se
  chargent à la demande (`LazyLoader`). La fenêtre d'attention vit dans son propre fichier,
  `FenetreAttention.qml`, créé à l'ouverture : une `PanelWindow` déclarée dans `Overlay` empêchait tout le
  composant de se charger sous la plateforme `offscreen` des tests, et donc d'éprouver la primitive fermée.
- **`ColorImage` et la limite du suffixe `-fill-symbolic`.** `Icone` recolore les symboliques par `ColorImage`
  de `QtQuick.Controls.impl`, qui teint la petite image sans passe graphique supplémentaire ; ce module privé
  est enfermé dans le seul fichier `Icone.qml`, avec un repli connu (un `ShaderEffect` compilé par `qsb`) si
  une mise à jour de Qt le retire. La variante pleine demande `<base>-fill-symbolic`, suffixe **provisoire**
  jusqu'à L4-12. Limite constatée sous Adwaita, qui n'a pas de variante `-fill` : le chargeur d'icônes de Qt
  raccourcit le nom par tirets (`starred-fill-symbolic`, puis `starred-fill`, puis `starred`) et trouve une
  image dans le thème hérité AdwaitaLegacy avant que le repli de Quickshell n'intervienne. `Icone` reste telle
  quelle, le test vérifie l'adresse demandée, et les contrôles cochés n'emploient pas d'icône pleine : la coche
  et le point du radio sont dessinés, la position du bouton de l'interrupteur porte l'indice non coloré.
- **Formes à la macOS, au fil des validations.** À la première validation, JuneI a jugé les contrôles trop
  basiques et demandé de s'inspirer largement de macOS ; la passe reprend les formes et les proportions seules,
  le liseré et l'ombre restant à L2-04, l'animation des positions à L2-06 (conception, § 7.10).
  - *Première validation* : rangées en pastille arrondie, en retrait des bords ; bouton `principal`, rempli
    d'accent comme le bouton par défaut de macOS ; case, interrupteur et curseur aux proportions de macOS ;
    onglets en contrôle segmenté. Deux défauts relevés à la même validation sont corrigés : la barre d'onglets à
    un seul arrêt (ci-dessus), et le curseur de texte, qui suit désormais le focus et clignote, ce que Qt 6.12 ne
    fait pas pour un délégué de curseur.
  - *Deuxième* : la coche d'Adwaita ne convenait pas, elle est **dessinée** par un tracé vectoriel
    (`QtQuick.Shapes`), comme le point du nouveau contrôle **radio** ; **jauge** sans disque, sur le modèle du
    Centre de contrôle ; **champ sans anneau** de focus, le curseur clignotant suffisant à dire où est le focus.
    Les couleurs brun-orange desservant les contrôles, JuneI demande des thèmes statiques clair et sombre, en
    feature distincte menée juste après (L2-40).
  - *Troisième* : jauge à l'accent du thème, onglets en rectangles arrondis au lieu de la pilule, anneau de focus
    autour de toute la barre ; ajouts des **pastilles** de fenêtre, du **compteur** (stepper de macOS), du **menu
    déroulant**, de l'**infobulle**, du **champ de recherche**, de l'**indicateur d'activité** et de la
    **section dépliable**. Le déroulant est bâti sur `Bouton`, un `overlay` contextuel et une `Liste`, non sur
    `T.ComboBox`, dont la liste reste prisonnière de sa fenêtre. L'infobulle crée ses gestionnaires de survol
    par cible, pour survivre à la destruction de l'une ou de l'autre ; un `HoverHandler` posé dans un
    `QtObject` faisait planter Quickshell 0.3.2.
  - *Quatrième* : pastilles plus contrastées entre repos, survol et pression ; icônes des boutons et des
    rangées ramenées à 16 px ; en-tête de la section dépliable en retrait de l'anneau ; **bascule à glyphe** du
    Centre de contrôle ajoutée.
  - *Cinquième* : l'indicateur d'activité, d'abord roue, puis anneau qui respire, puis trois formes en
    concours (arc, grains, sable), devient **trois grains** fluides, animés sur le fil de rendu (`ScaleAnimator`,
    `OpacityAnimator`) et non par pas discrets ; bascules agrandies à 40 px.

  Le rôle et l'emplacement des pastilles sous un gestionnaire en tuiles se décident avec la décoration des
  fenêtres : le composant n'expose que des signaux (`fermer`, `reduire`, `agrandir`).
- **Cotes ajoutées aux tokens et au mouvement.** Toute valeur manquante passe par `tokens.toml` ou
  `motion.toml` et par l'émetteur, jamais par le QML (D77, D81) :
  - sous `[density.comfortable]` et `[density.compact]` : `check_size` (16 / 14, côté de la case),
    `radio_dot` (6, point du radio), `switch_width`, `switch_height`, `switch_thumb` (38 × 22 et bouton de 18,
    à 2 px du bord, proportions de macOS ; 32 × 18 et 14 en compact), `slider_track` (4), `slider_handle`
    (20 / 18, poignée assez pleine pour se lire), `slider_width` (160 / 140), `slider_bar` et
    `slider_bar_icon` (22 et 14 / 18 et 12, barre et icône de la jauge), `pastille` (12, diamètre des pastilles
    de macOS), `stepper_width` (16 / 14), `segment_inset` (2, retrait du segment coché, dont le rayon suit la
    règle d'imbrication), `field_width` (200 / 180, largeur fixe du champ : aucun état ne redimensionne) et
    `toggle_size` (40 / 36, disque de la bascule à glyphe). Les valeurs de libadwaita ont servi de départ,
    ramenées à une hauteur de contrôle de 28, puis rapprochées de macOS à l'écran ;
  - `control-raised = 4` sous les rôles, pour la raison donnée plus haut ;
  - `[pastilles]` : `hover_lightness_delta` (+0,06) et `pressed_lightness_delta` (−0,075), écarts de
    luminosité propres aux pastilles, plus francs que ceux d'un fond de contrôle, pour que repos, survol et
    pression se distinguent sur un disque de 12 px ;
  - dans `motion.toml`, `[delays]` `tooltip` (500 ms de survol continu avant une infobulle, la valeur de
    l'annexe E de la bible et de L2-21 : JuneI l'a préférée aux 700 ms de macOS d'abord retenues), `[periods]`
    `spinner` (1 200 ms, un cycle de la vague des trois grains de l'indicateur d'activité) et `[spinner]`, la
    pose de repos d'un grain (`rest_scale` 0,6, `rest_opacity` 0,35) et la courbe de chaque étape (`easing`,
    InOutSine, écrite par son nom). Ce ne sont pas des ressorts, donc ni des `transitions` ni des `rules` ;
    `dunei_motion/checks.py` les exige, typés : délais et périodes strictement positifs, pose entre 0 et 1
    exclus, courbe parmi celles que l'indicateur sait reproduire pour sa pose arrêtée (Linear, InOutSine,
    InOutQuad). La règle qui sépare le QML du mouvement : les proportions de tracé des glyphes (Coche c/8,
    Chevron c/10, Pastilles 1/10…) restent dans les composants, car ce sont des données de dessin ; les valeurs
    de mouvement vont dans `motion.toml`.
- **Garde des couleurs dérivées.** Une première version des pastilles éclaircissait la teinte pressée en QML
  (`Qt.tint`). `tests/test_coque_qml.py` refuse désormais toute couleur construite ou dérivée dans le QML
  (`Qt.rgba`, `Qt.hsla`, `Qt.hsva`, `Qt.tint`, `Qt.darker`, `Qt.lighter`), et non plus les seuls littéraux ;
  `ColorSpring` en est seul exempté, parce qu'il interpole entre deux couleurs lues dans `Theme` sans créer de
  teinte.
- **Variantes des pastilles précalculées.** L'émetteur de la coque calcule en OKLCH `errorHover`,
  `errorPressed`, `warningHover`, `warningPressed`, `successHover` et `successPressed`. L'écart de pression est
  borné par le glyphe sombre, qui doit garder un contraste de 3:1 sur `error` pressé à toutes les teintes : il
  atteint 3,07 à 3,09:1 à −0,075, et passe sous 3:1 dès −0,08 aux teintes 200 et 265 ; un test de l'émetteur le
  vérifie. `warning` pressé sort un peu du gamut sRGB et s'écrête ; c'est assumé, l'écart restant net à l'œil.
- **Retour au repos sur `in`.** La bible dit que la sortie vaut environ 70 % de l'entrée, sans dire si la fin
  d'un survol ou le relâchement d'une pression est une sortie (point ouvert de L2-34). La planche a porté un
  interrupteur entre les ressorts `in` et `out` de `transitions.state` ; JuneI a choisi **`in`** à l'œil, le
  23 octobre. `ColorSpring` n'a plus qu'un ressort, `params`, et le réglage provisoire `Reglage` est retiré avec
  son interrupteur.
- **Constat mémoire et processeur.** Le chargement à la demande plafonne le pic, il ne fait pas redescendre la
  mémoire résidente : avec 2 000 éléments, 49 Mo au départ, 80 Mo chargés, 80 Mo encore après destruction et
  ramasse-miettes, 80 Mo au rechargement ; les objets sont détruits et leur mémoire réutilisée, mais
  l'allocateur ne la rend pas au système. Le réglage `glibc.malloc.trim_threshold` reste une piste à mesurer,
  hors périmètre. Relevés sur `caladan` : planche au repos à 0,0 % de processeur ; page Composants 0,0 %, PSS
  240 Mio le 23 octobre, 291 Mio le 24 avec tous les ajouts ; indicateur d'activité, dans une fenêtre de la
  taille d'un popover (320 × 200, 60 Hz), 0,0 à 0,1 % arrêté et environ 4 % d'un cœur en marche, quelle que soit
  la forme : le coût est celui des images produites, non du dessin. D'où la règle tenue par l'indicateur : il ne
  s'anime que visible et en marche, ancêtre masqué compris (D80), et la planche le laisse arrêté par défaut.
  Dans le même esprit, un `Etat` fige les couleurs que son composant ne peint pas (`peintFond`, `peintTexte` :
  le fond du champ et du compteur, le fond et le texte de l'en-tête de la section dépliable), si bien que leur
  ressort ne démarre jamais au survol.
- **Coques d'essai offscreen gardées.** `coque/Composants/essai` instancie la bibliothèque sans aucune fenêtre
  et répond aux appels IPC par le journal ; `coque/Composants/essai/clavier` ouvre une vraie fenêtre sous la
  plateforme `offscreen` et y synthétise touches et mouvements du pointeur par le `TestEvent` de QtTest, pour
  éprouver focus, tabulation, clignotement et survol. Celle-ci journalise sa plateforme dès son chargement et ne
  construit sa fenêtre que sous `offscreen` : lancée ailleurs, elle n'ouvre rien, et le test échoue en nommant
  la plateforme, pour qu'aucune touche synthétique n'atteigne jamais le bureau de JuneI. Les deux restent
  comme outils de non-régression de la coque.

*Touché : carnet (« La bibliothèque de composants »), backlog (L2-01, L2-02, L2-03, L2-19, ajout de L2-40 à
L2-43), direction, bible (chapitre 7, annexe E), conception et plan de L2-01, `tokens.toml`, `motion.toml`,
`dunei_theme/`, `dunei_motion/`, `coque/`, `tests/`.*

## 2026-10-25 — Thèmes statiques (L2-40)

### D83 · Le contrat du thème révisé : une famille et un moment, des planchers de contraste par rôle

2026-10-25. L2-40 livre quatre thèmes précalculés dans `coque-tokens.json` et choisis à chaud par la commande
`dunei-theme`. La conception (`docs/superpowers/specs/2026-10-24-themes-statiques-design.md`, v0.3) porte le
détail ; voici le contrat révisé, les choix et leur raison. Il remplace le contrat du chapitre 2 de la bible
(« une teinte et un facteur de chroma, la luminosité ne bouge jamais »).

- **Le contrat.** Un thème est une **famille** (thématisée, dont les gris sont infusés de la teinte, ou
  dominante, dont les gris sont neutres) et un **moment** (nuit ou jour), colorés par une teinte et un facteur de
  chroma. La luminosité de chaque rôle reste fixe, mais à l'intérieur d'un moment et d'une famille donnés :
  la teinte et le chroma demeurent les deux seules valeurs réglables par l'utilisateur. Raison : un contraste
  strictement égal d'un moment à l'autre est impossible, les surfaces de jour étant bien plus étalées en Lc que
  celles de nuit ; le contrat parle donc de planchers.
- **Les planchers, par rôle.** Chaque rôle a un plancher de contraste, tenu dans les quatre thèmes et aux quatre
  teintes de référence (0, 55, 200, 265) : un thème peut être plus contrasté que la nuit thématisée pour un rôle,
  jamais moins. Le plancher est mesuré sur la nuit thématisée (`mesure_planchers.py` redonne la table inscrite
  dans `[meta.planchers]`), et un thème peut porter les siens (`[moments.jour.meta.planchers]`, ou la surcharge
  croisée) quand son échelle l'impose : c'est le cas de `knob-off`, 98 en nuit et 15 en jour, et du jour
  thématisé (D84). L'ordre des rôles est contrôlé au jour comme en nuit : chaque rôle de texte plus contrasté que
  le précédent, et tout texte plus contrasté que toute bordure.
- **La composition.** `model.theme_data` fusionne, dans cet ordre, la base (la nuit thématisée), le moment
  (`[moments.<m>]`), la famille (`[familles.<f>]`) puis la surcharge croisée `[familles.<f>.moments.<m>]`,
  ajoutée en cours de route pour que le jour thématisé ait sa propre échelle sans toucher la dominante de jour.
  `resolve()` reste la seule résolution des couleurs. Ajouter un moment ou une famille ne demande qu'un bloc TOML.
- **Le rôle `knob`.** Un seul rôle pour le disque de l'interrupteur et la poignée du curseur. En nuit, il prend
  `text-emphasis` : le disque de nuit change donc légèrement (`#f5e6dd` devient `#fff2ea` ; désactivé `#777574`
  devient `#848280`), la poignée ne change pas. Arbitrage du contrôleur, soumis à JuneI à l'écran et accepté :
  un rôle unique valait mieux que deux rôles qui divergent. En jour, il est blanc pur (`knob.lightness`, qui
  l'emporte sur `knob.role`) et son état désactivé se rapproche de `border-default`, faute de quoi un bouton
  blanc éteint vers un contrôle blanc ne changerait pas.
- **Le rôle `control-off`.** Gris plein de la piste éteinte, de la bascule éteinte et du rail d'onglets. Il
  répond au point de vigilance de la conception : un blanc pur sur un gris à L 0,925 ne donne que Lc 14, et
  l'interrupteur éteint au jour était quasi invisible. Au jour, échelon 4 (L 0,89, tranché à l'écran) ; en nuit,
  défini (`surface-raised`) mais inutilisé, la coque gardant le fond de l'`Etat`. Le contraste du `knob` contre
  la piste éteinte devient un contrôle (`knob-off`), en plus de `knob` contre l'accent (`knob-accent`).
- **Les contours et l'ombre du jour (`[controls]`).** Tout contrôle blanc sans contour disparaît sur un fond
  clair. Au jour, un contour d'un pixel physique, à la couleur de `border-default` (celle de la case et du
  radio), cerne les boutons, déroulants, onglets, la poignée du curseur et le disque de l'interrupteur et de la
  bascule ; une ombre noire discrète (opacité 0,20, flou 4, décalage 1) porte la poignée du curseur et le segment
  coché d'une barre d'onglets. En nuit, `outline` est vide et l'opacité nulle : rien ne change. Les clés
  (`outline`, `off_track`, `shadow_*`) sont des tokens par moment, jamais déduites dans le QML.
- **Les pastilles de fenêtre** ne dépendent pas du moment, comme sur macOS : leurs fonds restent les couleurs
  sémantiques de nuit et leur glyphe le `surface-base` de nuit, identiques dans les quatre thèmes.
- **Le fichier du choix.** `~/.config/dunei/theme.json` (`{ "famille": …, "moment": … }`) appartient à la
  machine, pas à la chaîne : `make install` ne l'écrit ni ne l'écrase, il n'entre pas dans le dépôt. Absent
  (alors en silence), vide ou portant un nom inconnu (alors signalé une fois au journal de Quickshell), il vaut
  le défaut (`thematisee`, `nuit`). `dunei-theme` l'écrit par fichier temporaire et renommage. La bascule s'applique d'un bloc, sans
  animation : `ColorSpring` reconnaît un changement de thème à l'identité de l'objet des tokens.
- **Valeurs tranchées à l'écran par JuneI.** Chaque valeur de jour de la conception était un point de départ ;
  six passes l'ont corrigé.
  - *Nuit thématisée, chroma neutre 0,020 puis 0,014* : les surfaces étaient trop thématisées, la dominante
    brun-orange desservant les contrôles. JuneI a levé pour cela la contrainte « la nuit au bit près » de la
    conception : les cibles des applications (GTK, KDE, terminal, Hyprland, CSS) suivent la nuit thématisée,
    puisqu'elles en dérivent, et restent cohérentes avec la coque. Coût si faux : revenir à 0,020 et régénérer.
  - *Nuit dominante, surfaces et contrôle descendus de 0,03* (échelons 0 à 4, textes inchangés) : la dominante de
    nuit était trop claire à côté de la thématisée.
  - *Jour, piste éteinte à 0,89 (échelon 4)*, seule valeur où le disque blanc se détache sans que la piste
    écrase l'accent allumé.
  - *Jour, accent muet du modificateur `inactive` à 0,78* : à 0,53 (la luminosité de l'accent), il assombrissait
    tout le panneau ; l'accent muet est resté dans la gamme claire (0,70 d'abord, puis 0,78).
    **Seconde dérogation à la bible, bornée, valant pour les deux thèmes de jour** : le sur-accent blanc y tient
    Lc 41 (Lc 55 à 0,70, 79 la nuit), un état inactif volontairement atténué. La valeur reste celle de JuneI ;
    la mesure `on-accent-muted` la borne par un plancher de 79 (base, nuit) et de 41
    (`[moments.jour.meta.planchers]`), de sorte qu'un réglage qui la ferait descendre rend `make check` rouge.
  - *Jour, contrôles blancs cernés*, d'après la remarque de JuneI : « le tout blanc fonctionne sur des items où
    il y a un contour ». Le radio, la case et le champ, déjà cernés, étaient « très joli » ; les boutons,
    l'interrupteur éteint, l'onglet coché et la poignée ne l'étaient pas.
  - *Jour, fenêtre à 0,968 et panneau à 0,98* (départ 0,955 et 0,975) : sur 0,955 aucun texte ne dépasse Lc 97,
    le plancher de `text-emphasis` (98) est inatteignable ; la fenêtre est la surface la plus sombre et borne le
    Lc. Elle est passée de 0,965 à 0,968 quand sa chroma a monté.
  - *Jour thématisé sur base colorée* : voir D84.
- **Écarts à la conception, consignés.** Le rôle `knob` de nuit a changé (voir plus haut) ; le `knob` n'est plus
  contrôlé contre la piste éteinte par le seul plancher du Lc 15, mais par `knob-off`, propre à chaque moment ;
  la sélection inactive du jour est à l'échelon 2 (0,98) pour garder le corps de texte à Lc 90 (l'échelon 4 de
  la nuit n'en donnait que 73) ; la pression du jour est à −0,05 (départ −0,06) et le survol à −0,03.
- **Restes ouverts**, versés au backlog (L2-44) : le `Compteur` et la piste de la `Jauge` restent sans contour
  au jour ; la sélection inactive d'une liste reste presque invisible au jour ; le texte des contrôles du jour
  thématisé descend à Lc 65 au survol et à la pression, sans plancher ; le disque et la poignée désactivés ne
  s'animent plus (ils sont hors `ColorSpring`) ; la planche ne montre plus les couleurs des pastilles ; aucun
  test ne couvre la suppression de `theme.json` pendant l'exécution.
- **Relevés.** Bascule d'un thème à l'autre : environ 5 ticks de processeur (0,05 s), soit un instant ; la coque
  revient à 0 tick au repos avant comme après (D80). 645 tests, `make check` vert.

*Touché : conception des thèmes statiques (v0.3) et son plan (v0.2), bible (chapitres 2, 5 et 7), backlog
(L2-40 fait, L2-44), carnet (« Les thèmes statiques »), direction, `tokens.toml`, `dunei_theme/`, `coque/`,
`config/bin/dunei-theme`, planche, `tests/`.*

### D84 · Le jour thématisé déroge à la règle du corps de texte : Lc 69 à 76, sur une base colorée

2026-10-25. **Dérogation accordée par JuneI, à l'écran, propre à un seul thème** : la famille thématisée au
moment du jour. La bible (chapitre 2, « Contraste ») fixe la cible du corps de texte à Lc 90 et le plancher de
rejet à Lc 75. Dans ce thème, le corps de texte (`text-primary`, `text-emphasis`) tient Lc 69 à 76 selon la
teinte et le fond. Les trois autres thèmes gardent la règle (au seul écart près de l'état inactif, voir D83) ; un test
(`test_seuils_de_la_bible_hors_jour_thematise`) interdit à tout autre thème d'abaisser sa cible, son plancher ou
un plancher de rôle hors des dérogations listées.

- **Raison.** Sur un fond presque blanc, la chroma ne se voit pas : le jour thématisé était indiscernable de la
  dominante, malgré une chroma relevée de 0,006 à 0,015. JuneI a demandé que le jour thématisé « tire tout
  l'avantage d'avoir des couleurs ». La seule façon de le faire sans trahir la famille est une base colorée : la
  fenêtre passe de 0,968 à 0,82 (`#ffaf78` à la teinte 55), le bureau à 0,79, le panneau à 0,845 et E3 à 0,88, et
  chaque gris est teinté (facteurs de chroma de 7,5 à 1,5 sur 0,020, avant rabattement dans la gamme). Plus le
  fond est sombre, moins le texte peut s'en détacher : à cette luminosité, atteindre Lc 90 ramène au blanc.
- **Ce qu'elle coûte.** Le corps de texte y est moins contrasté que partout ailleurs dans DuneI, et que la règle
  de la bible ; les sémantiques ont dû descendre de 0,05 à 0,07 sous celles du jour pour tenir leurs planchers
  sur ces fonds plus sombres. Le texte des contrôles blancs, au survol et à la pression, descend jusqu'à
  Lc 65 sans plancher propre (reste ouvert, L2-44). Les contrôles blancs du jour de la dominante, eux, ne sont pas
  concernés : E3 et `control-raised` y restent blancs purs.
- **Comment c'est borné.** Ce thème porte ses propres seuils, égaux aux **minima mesurés** aux teintes 0, 55, 200
  et 265, arrondis à l'entier inférieur : `contrast_target_body = 69`, `contrast_floor = 69` (sans lui, `check()`
  refusait `text-primary` sous le plancher absolu de 75) et une table de planchers par rôle dans
  `[familles.thematisee.moments.jour.meta.planchers]`. La dérogation est donc contrôlée, non libre : un
  changement qui ferait baisser un rôle sous sa mesure rend `make check` rouge.
- **Coût si faux.** Remonter la fenêtre vers 0,86 rétablit des textes plus contrastés au prix d'une base moins
  colorée ; ce sont les seules clés `steps` et `neutral_profile` de la surcharge croisée, puis `make tokens` et
  `make golden`.

*Touché : bible (chapitre 2, « Contraste »), conception des thèmes statiques (§ 5.2), `tokens.toml`
(`[familles.thematisee.moments.jour]`), `tests/`.*

### D85 · La matière de la coque : verre dépoli le jour, opaque la nuit, tracée par un shader

2026-10-25. **Les surfaces E2 et E3 de la coque sont en verre dépoli le jour, opaques la nuit.** Le jour, la
barre, les panneaux et les overlays de la coque laissent deviner le bureau, flouté, sous la teinte de leur échelon
(opacité 0,85 en E2, 0,88 en E3), avec une ombre en E2 et E3 et ni sheen ni liseré (D83). La nuit, l'opacité du
verre vaut 1,0 : les surfaces sont opaques et gardent sheen, liserés et, en E3, ombre portée, comme le veut la bible.
Les fenêtres d'applications (E1) restent opaques dans tous les cas. La translucidité est une propriété de la
fenêtre de coque, pas du niveau : seul le compositeur floute ce qui se trouve derrière une surface Wayland, et un
en-tête E2 dessiné dans une fenêtre opaque n'a rien à flouter.

- **Raison.** En séance de conception, JuneI avait retenu le verre sur E2 et E3 (option C), contre le tout opaque
  (A) et le flou sur E3 seulement (B). À la recette, après avoir comparé à l'écran les deux rendus dans chaque
  moment, il a tranché : « sur des fonds sombres, les surfaces opaques sont plus belles ; sur des fonds clairs, je
  préfère le verre ». Le verre est teinté par le thème parce que, sans teinte, il prenait la couleur délavée du fond
  d'écran et jurait avec la fenêtre abricot du jour thématisé.
- **Le flou par les règles de calque de Hyprland.** Chaque fenêtre de coque qui est un calque porte un namespace
  explicite (`dunei-barre`, `dunei-attention`) ; une règle générée par namespace (`generated/hyprland-layers.lua`,
  appliquée par une boucle dans `config/hypr/modules/regles.lua`) y active `blur`, `blur_popups` et
  `ignore_alpha`, plus `xray` sur la barre seule. Le flou suit l'alpha au pixel près, donc les coins arrondis sont
  exacts sans code dans la coque, pour le coût du flou kawase de Hyprland. Écartés : un flou calculé dans
  Quickshell (capture d'écran continue, retard d'une image) ; `BackgroundEffect` (`ext-background-effect-v1`), gardé
  en repli. Les popups (menus, popovers, infobulles) sont floutés par `blur_popups` sous un calque de la coque ;
  `decoration:blur:popups` reste éteint, car il toucherait les popups des applications. Les règles restent actives
  la nuit : une surface opaque ne laisse rien voir du flou, et Hyprland n'a qu'une configuration pour tous les
  moments.
- **`ignore_alpha` à 0,6.** Le seuil doit dépasser l'alpha de tout ce que la coque dessine de translucide hors du
  verre, qui ne doit pas être flouté — l'ombre et le voile `material.shade` (0,36), le voile `render.scrim` (0,55) —
  et rester sous l'opacité minimale du verre sur tous les moments (0,85, celle du jour). La valeur de départ, 0,5,
  était sous `render.scrim`. Le générateur vérifie l'encadrement sur la base et sur chaque moment et échoue sinon.
- **Un shader unique pour la matière.** `Materiau.qml` et `coque/Theme/materiau.frag` peignent en une passe le
  fond, le sheen tramé par bruit IGN, les coins et les deux liserés, et, en mode creux, l'ombre interne du champ.
  Les dégradés natifs de QML ne savent pas tramer (banding garanti à 0,020 L sur fond sombre) et un rectangle d'un
  pixel physique posé à une position non entière bave sur deux pixels ; calculés sur `gl_FragCoord`, bruit et
  liserés tombent sur les pixels physiques. Le `.qsb` est compilé par `make shaders` (dans `make generes`) et
  versionné dans `generated/`, si bien que l'installation ne dépend pas de `qt6-shadertools`.
- **Le `.qsb` jugé par l'empreinte de sa source, non par ses octets.** Le SPIR-V et les traductions qu'il contient
  changent avec la version de `qt6-shadertools` ; le contrôle sur `main` installe celle du jour, caladan la sienne.
  Une comparaison d'octets aurait rendu le contrôle exigé rouge pour toute PR à la première mise à jour de Qt sur
  Arch, sans que D77 permette de passer outre. `make shaders` enregistre donc l'empreinte SHA-256 de
  `materiau.frag` à côté du `.qsb` (`generated/materiau.frag.sha256`) et ne recompile que si la source n'y répond
  plus ; le crochet suit la même règle. `tests/test_shader.py` compare l'empreinte à la source, puis exige qu'une
  compilation fraîche réussisse avec la même réflexion (`qsb --dump` : entrées, sorties, uniformes) que le `.qsb`
  versionné. Coût : un `.qsb` retouché à la main, empreinte intacte et réflexion identique, passerait ; `generated/`
  ne s'édite jamais à la main (D77).
- **L'opacité du verre portée par `opacity`.** Le shader la reçoit en `qt_Opacity` et l'applique à toute la
  matière, liserés et reflet compris, au lieu de l'alpha de la couleur de fond : le test des composants interdit de
  composer une couleur en QML. Coût : un matériau de verre ne porte pas d'enfants, qui hériteraient de l'opacité.
- **Les ombres par `RectangularShadow`.** `OmbreElevation.qml` dessine une ombre analytique, sans couche hors écran,
  aux valeurs de l'ombre des fenêtres flottantes ; la fenêtre d'un overlay déborde de son cadre de la marge d'ombre,
  et un `mask` empêche cette marge de capter les clics. Écartés : `MultiEffect` (une couche hors écran par élément)
  et l'ombre de Hyprland, qui ne vise pas les calques.
- **Le texte de la coque en niveaux de gris.** Sur le verre, le texte montrait des franges bleues et orange
  (« texte en relief ») : le texte de Qt Quick, rendu par champs de distance, choisit l'anticrénelage sous-pixel
  d'après l'écran sans lire le `rgba=none` de fontconfig, et `QT_SUBPIXEL_AA_TYPE=none` n'y change rien (mesuré).
  Chaque coque porte en tête de son `shell.qml` la directive `//@ pragma Env QSG_DISTANCEFIELD_ANTIALIASING=gray`,
  qui ne touche que son processus ; un test l'exige de toute coque future, dont la barre de L2-08.
- **Rien d'opaque sur le verre au repos.** Une rangée au repos, désactivée comprise, est transparente
  (`Etat.fondReposTransparent`) : elle peignait la couleur opaque de son conteneur et formait une plaque sur le
  verre. Ce fond transparent prend la teinte du fond plein, alpha nul (`Qt.alpha(plein, 0)`), pour que le ressort
  de couleur ne passe pas par le noir du « transparent » en allumant la rangée. C'est une couleur dérivée dans le
  QML, que le test des composants interdit ; `Composants/Etat.qml` en est exempté, comme `ColorSpring.qml`, parce
  qu'il ne crée aucune teinte visible. La garde nomme désormais `Qt.alpha`, qui lui échappait.
- **Le banc d'essai du verre** (`coque/outils/verre/`, `verre.sh`) reste après L2-08, comme outil de
  développement, pour régler le verre sans toucher à la vraie barre.
- **Coût si faux.** Rendre le verre à la nuit ou l'ôter au jour : les clés `e2_opacity` et `e3_opacity` de `[glass]`
  et de `[moments.jour.glass]`, puis `make tokens` et `make golden`, sans toucher au code.

*Touché : conception de l'élévation (v1.2) et son plan, bible (chapitres 4 et 5, annexe E), backlog (L2-04, L2-05),
carnet (« L'élévation »), direction, `tokens.toml` (`[glass]`, `[moments.jour.glass]`, `[surface_material]`),
`dunei_theme/`, `Makefile`, `config/hypr/modules/regles.lua`, `coque/`, `tests/`.*

### D86 · L2-41 n'est pas retenu : aucune texture visible

2026-10-25. **Ni grain, ni sable, ni pierre sur les surfaces.** L2-41 proposait une texture de surface pour donner
de la matière ; il est fermé comme non retenu. Le tramage de L2-05 reste, parce qu'il est invisible et ne sert qu'à
effacer le banding du sheen.

- **Raison.** JuneI attend « un système pro et joli, les jeux de couleur sont bien organisés, pas de bruit ». La
  matière naît de la hiérarchie des couleurs, des liserés, des ombres et du flou, jamais d'une texture. Le verre
  dépoli ne contredit pas ce refus : « un effet de flou n'est pas du bruit ».
- **Coût si faux.** Une texture se rouvrirait comme un élément du lot 3 ; le shader du matériau, qui porte déjà un
  bruit indexé sur les pixels, en serait le support naturel.

*Touché : conception de l'élévation (§ 2), bible (chapitre 5), backlog (L2-41).*

### D87 · En mode clair, le champ est clair et creusé par une ombre interne

2026-10-25. **La règle « un champ est plus sombre que son conteneur » vaut pour les fonds sombres.** En mode clair,
le champ de saisie prend l'échelon 3, clair, et s'enfonce par une ombre interne (`inset_shadow = true` dans
`[moments.jour.elevation.field]`), à la manière de macOS. La nuit, il reste à E0 et porte aussi l'ombre interne,
que JuneI a jugée réussie (« top »). L'ombre interne reprend la teinte des ombres ; sa force
(`inset_shadow_opacity`, 0,22) et sa profondeur (`inset_shadow_depth`, 4 px logiques, `material.insetDepth`) sont des
jetons de `[surface_material]` : la profondeur a son jeton propre, car un jeton d'espacement ne doit pas porter une
ombre.

- **Raison.** JuneI a choisi sur maquettes la variante claire et creusée, contre un champ plus sombre que son
  panneau : sur un fond clair, l'assombrissement paraît sale, et c'est l'ombre qui dit le creux. Le jeton de jour
  `field.step = 3` existait déjà : ce choix ne revient pas sur les commits de L2-40.
- **Coût si faux.** `inset_shadow` à faux dans `[moments.jour.elevation.field]` et un `step` plus bas, puis
  `make tokens` et `make golden`.

*Touché : bible (chapitre 5, annexe E), conception de l'élévation (§ 2 et 4), `tokens.toml`, `coque/Composants/Champ.qml`.*

### D88 · Placement des overlays contextuels, et menus sans contour de focus

2026-10-25. **Un overlay ancré à un élément se tient à `space.scale[0]` sous lui ; il glisse au lieu de se
retourner ; la coque le serre elle-même dans l'écran.** Un menu contextuel ouvert au point de clic n'a pas d'écart.
Dans un menu, la rangée courante ne montre jamais de contour de focus.

- **L'écart.** À la recette, menu et popover touchaient leur bouton, l'infobulle seule s'en écartait. JuneI a
  demandé le même écart pour tous, comme sur macOS.
- **Glissement plutôt que retournement vertical.** La fenêtre d'un overlay déborde de son cadre de la marge
  d'ombre ; pour que le cadre visible, et non la fenêtre, tombe à sa place, le rectangle d'ancrage compense cette
  marge. `PopupAnchor` n'ayant pas de décalage propre, ce placement exact n'est pas compatible avec le retournement
  (`Flip`) d'xdg_positioner : un popup ancré à un élément glisse (`Slide`) seulement. Coût : près du bas de
  l'écran, un menu glisse et peut recouvrir son ancre au lieu de s'ouvrir au-dessus.
- **Serrage horizontal par la coque.** Près d'un bord, le compositeur repoussait la fenêtre entière dès que sa seule
  marge transparente débordait, ce qui décalait le menu de son bouton (défaut constaté à la recette). La coque
  calcule donc la position du cadre sur l'écran depuis celle de l'ancre (`coque/Composants/ancrage.js`) et le serre
  entre les bords au pixel près ; la marge peut sortir de l'écran. Limite : une ancre dans une fenêtre flottante,
  dont la position est inconnue, garde l'ajustement du compositeur.
- **Menus sans contour de focus.** À l'ouverture d'un menu à la souris, le focus donné à la liste allumait le
  contour de la rangée courante, pris pour une navigation au clavier. Dans une liste `selectionSuitSurvol`, la
  surbrillance de sélection dit déjà où l'on est, comme sur macOS : le contour n'y est jamais montré, au clavier non
  plus. Les autres listes gardent leur contour de focus clavier (D82).
- **Coût si faux.** L'écart est la propriété `ecart` d'`Overlay.qml` ; le contour, la condition
  `contourMontre` de `Rangee.qml`.

*Touché : bible (chapitre 7, annexe E), conception de l'élévation (§ 2 et 5.3), `coque/Composants/` (`Overlay.qml`,
`ancrage.js`, `Rangee.qml`, `Etat.qml`), `tests/`.*

### D89 · La barre système est transparente : ni fond, ni verre, ni couleur franche

2026-10-26. **La barre n'a aucun fond, de nuit comme de jour, dans les deux familles de thèmes. Elle ne porte plus la
couleur franche du thème machine.** Elle remplace la ligne de la bible qui la voulait opaque la nuit, en verre le jour.

- **Raison.** La référence de JuneI est la barre des menus de macOS Tahoe : « on reprend la barre macOS :
  transparente ». Sur les maquettes `barre-v1.html` et `barre-v2.html`, le fond coloré et le verre alourdissaient
  la rangée ; le texte posé sur le bureau est plus léger et suit la direction « macOS » voulue pour la coque.
- **Conséquence pour la matière.** La barre ne pose donc pas d'`OmbreElevation` : l'ombre E2 de la barre sous le
  verre du jour, jamais vue (L2-45), devient sans objet.
- **Le flou du namespace `dunei-barre` est conservé.** Sur un bureau uni il ne laisse aucun artefact derrière les
  glyphes, et la règle servira aux popovers (`blur_popups`) de L2-11 et suivants. Le retirer obligerait à le
  rétablir au premier popover.
- **Coût si faux.** Revenir à un fond ne touche que `Barre.qml` (l'ajout d'une `Materiau`) et la ligne de la bible.

*Touché : bible (annexe E, ligne « Barre système »), conception de la barre système (§ 2 et 7), `coque/Barre/Barre.qml`,
backlog (L2-45).*

### D90 · Le texte de la barre suit le fond réel du bureau, lu dans `bureau.json`

2026-10-26. **La couleur du texte et des icônes au repos dépend de la luminance du fond du bureau, non du moment du
thème ; la coque la lit dans `~/.config/dunei/bureau.json`, qu'elle surveille.** Aucun échantillonnage de l'écran,
aucune minuterie.

- **Raison.** Comme sur macOS, le texte doit rester lisible quel que soit le fond. JuneI a posé la condition d'un
  recalcul sur événement (« via des hooks ou autres »), sans coût continu.
- **Un fichier d'état réinscriptible, hors de `generated/`.** `generated/` ne s'édite jamais (D77) et `make install`
  le recopie : le fond du bureau y serait écrasé. `bureau.json` porte `{ "origine", "fond" }`. `deploy.py` l'écrit
  avec l'origine `theme`, depuis la valeur générée pour Hyprland (`tokens.bureau.fond`, `#0f0703`), et le réécrit tant
  que l'origine reste `theme`, pour qu'il ne diverge jamais de Hyprland. Avec l'origine `fond`, que posera l'outil de
  fond d'écran de L2-27, il le laisse intact. *Choix de Claude, sur la relecture du constructeur.*
- **Deux jeux prédéfinis**, dans la table `[bureau]` de `tokens.toml` : texte clair (`l` 0,97) sur fond sombre, texte
  foncé (`l` 0,20) sur fond clair ; survol à 0,80 et 0,40. Le seuil de luminance relative (WCAG) est de 0,18. Les
  valeurs se règlent à l'écran.
- **Un fichier corrompu ne plante rien.** `make install` refuse avec un message, sans écraser le fichier ; la coque
  retombe sur `tokens.bureau.fond`.
- **Aujourd'hui** le fond est partout `surface-base` : le jeu clair s'applique en permanence. Le jeu foncé et l'origine
  `fond` ne seront éprouvés qu'avec L2-27, qui calculera une seule fois la luminance moyenne de l'image en
  l'appliquant.
- **Coût si faux.** Les seuils et les jeux sont des jetons ; la lecture est confinée à `Theme.qml`
  (`bureau`, `texteBureau`, `texteBureauSurvol`, `luminance()`).

*Touché : `tokens.toml`, `deploy.py`, `coque/Theme/Theme.qml`, `generated/coque-tokens.json`, carnet du lot 1,
conception de la barre système (§ 4).*

### D91 · Fonctions coupées : deux régimes

2026-10-26. **Notifications, batterie, jour/nuit, Wi-Fi, Bluetooth et paramètres sont toujours affichés ; le VPN
n'apparaît que connecté. Un état coupé prend une forme barrée, jamais grisée. Ce qui manque physiquement à la machine
ne s'affiche pas.**

- **Raison.** Un indicateur qui disparaît quand on coupe la fonction ferait croire qu'elle n'existe pas, et la rangée
  se déplacerait sous le doigt ; la forme barrée dit l'état sans bouger. Le VPN, lui, ne sert que connecté, et
  s'activera depuis le popover réseau (L2-11). Une machine sans batterie, sans carte Wi-Fi ou sans adaptateur
  Bluetooth n'a rien à montrer : l'élément est `visible: false` et la rangée se referme sans trou.
- **Un VPN hors NetworkManager reste invisible** (wg-quick, tailscale) : limite acceptée. Le module `Networking` de
  Quickshell ne connaissant pas les VPN, la coque tient `nmcli monitor` ouvert dans un `Process` et relit les
  connexions actives à chaque ligne émise.
- **Un processus de veille qui meurt ne fige rien.** `nmcli monitor` et `dbus-monitor` (pour « ne pas déranger » de
  dunst) sont tenus par le composant `Relance`, qui les relance à leur sortie (NetworkManager ou dunst redémarrés).
- **Pas de serveur de notifications dans la coque** : dunst tient `org.freedesktop.Notifications`, une seconde
  instance lui disputerait le nom. La cloche n'affiche aucun compteur, dunst ne distinguant pas les notifications
  non lues ; un compte honnête attend L2-19.
- **Coût si faux.** Le régime est une propriété `visible` par indicateur, dans `coque/Barre/`.

*Touché : `coque/Barre/` (indicateurs, `Relance.qml`, `icones.js`), conception de la barre système (§ 2 et 5),
`tests/test_barre.py`.*

### D92 · Survol et appui sans capsule : un décalage de luminosité, puis l'accent autonome

2026-10-26. **Aucun élément de la barre n'a de capsule. Au survol, un élément cliquable devient un peu plus sombre
(jeu clair) ou plus clair (jeu foncé) ; appuyé, puis tant que son menu est ouvert, il prend `accentStandalone`.**
Seul le bouton jour/nuit est cliquable (il appelle `dunei-theme bascule`).

- **Raison.** JuneI a écarté la capsule, « pas très joli », sur les maquettes. Le survol sans changement de teinte
  garde le texte du bureau neutre ; l'appui à l'orange d'accent (`#ee8b3e` la nuit) dit sans ambiguïté qu'un élément
  est actif. Les transitions suivent le ressort d'état existant (`transitions.state.in`) par `ColorSpring`.
- **Seuls les cliquables réagissent.** Les autres indicateurs ne changent ni au survol ni à l'appui, pour ne pas
  promettre un clic qui n'existe pas. Le masque de clic de la barre ne couvre donc que le bouton jour/nuit ; ailleurs,
  et au centre en particulier, les clics traversent.
- **Aucune couleur écrite dans le QML** hors `Theme/ColorSpring.qml` et `Composants/Etat.qml`, ce que
  `tests/test_coque_qml.py` vérifie.
- **Validé à l'écran** le 2026-10-26 : foncé au survol, orange d'accent à l'appui.
- **Coût si faux.** Le pas de survol est un jeton (`texte_clair_survol`, `texte_fonce_survol`) ; la teinte d'appui,
  une ligne d'`ElementBarre.qml`.

*Touché : `coque/Barre/ElementBarre.qml`, `tokens.toml`, bible (annexe E), conception de la barre système (§ 4).*

### D93 · La presqu'île est une surface séparée ; L2-10 la rejoint

2026-10-26. **La forme centrale qui s'étire à la manière de l'îlot dynamique sera une seconde surface, distincte de la
barre. L'indicateur de bureaux virtuels (L2-10) quitte la barre et s'y affichera, au changement de bureau. Le namespace
`dunei-presquile` est réservé dès maintenant.**

- **Raison.** Plus haute que la barre, elle passe par-dessus le haut des fenêtres sans les pousser : ni zone exclusive
  (`exclusionMode: ExclusionMode.Ignore`, sinon le compositeur la placerait sous la barre), ni masque autre que sa
  forme visible. Une barre unique porterait l'un ou l'autre régime, pas les deux. Sa couche (haute ou overlay)
  lui appartient.
- **Ce qui est livré.** Le namespace dans `tokens.toml`, donc sa règle de flou dans `generated/hyprland-layers.lua`, et
  le point d'accueil du `Variants` de `shell.qml` ; aucun code de presqu'île.
- **Backlog.** L2-10 est rattaché à une nouvelle ligne, L2-46 (la presqu'île).
- **Coût si faux.** Réunir les deux surfaces reviendrait à retirer le namespace et à étendre le masque de `Barre.qml`.

*Touché : `tokens.toml`, `generated/hyprland-layers.lua`, backlog (L2-10, L2-46), conception de la barre système
(§ 7).*

### D94 · La coque de session démarre par `dunei-coque.service`

2026-10-26. **Une unité utilisateur `dunei-coque.service`, rattachée à la session graphique, lance
`qs -n -c dunei`. Elle est déclarée dans `session.toml`, sur le modèle de `nm-applet.service`, et `deploy.py` lie
`~/.config/quickshell/dunei` au dossier `coque/` du dépôt.**

- **Raison.** D50 interdit l'`exec-once` de Hyprland : le démarrage passe par la liste blanche de `session.toml` et
  des unités. L'unité porte `PartOf` et `After=graphical-session.target`, `ConditionEnvironment=WAYLAND_DISPLAY`
  (comme celle de hypridle), `Restart=on-failure` et la tranche `app-graphical.slice`. Une seule coque porte la
  barre et, plus tard, la presqu'île.
- **Le banc du verre ne tourne pas avec la coque.** Il partage le namespace `dunei-barre` : `verre.sh` refuse de
  démarrer si la coque de session tourne, et reste lancé à la main seulement.
- **Ressources mesurées** (`coque/outils/mesure.sh`, définition de terminé de D80). Avant : aucune coque ne tournait.
  Après, au repos sur 30 s : `qs` à 0,0 % de processeur, PSS 158,8 Mio (RSS 303,8 Mio) ; processus de veille
  `nmcli monitor` 2,9 Mio et `dbus-monitor` 0,3 Mio. Le repère de D80 était de 111 Mio pour une barre vide.
- **Relevés à l'exécution.** Le `percentage` de UPower est sur 0–1 (la barre normalise les deux échelles, pour ne
  jamais afficher « 1 % » ni « 7800 % ») ; la liste `networks` du Wi-Fi est peuplée sans scan.
- **Coût si faux.** Retirer la ligne de `session.toml` et l'unité (D40).

*Touché : `config/systemd/user/dunei-coque.service`, `session.toml`, `deploy.py`, `coque/outils/verre/verre.sh`, carnet
du lot 1 (session), conception de la barre système (§ 7 et 8).*

### D95 · Réglages de la recette : 28 px, icônes à 16 px, texte à l'échelon 3 ; et la leçon de `font.features`

2026-10-26. **La barre passe de 32 à 28 px (hauteur et zone exclusive). Les icônes nommées sont à 16 px
(`icons.sizes.dense`), le logo Arch à 20 px (`sizes.default`), le texte à l'échelon 3 (15 px).**

- **Raison.** À la recette, JuneI a voulu rapprocher les fenêtres du haut de l'écran. Le dessin du logo Arch laisse
  du vide : à 20 px il rend environ 16 px d'encre, comme les autres glyphes. Le texte de 15 px s'accorde à ces icônes.
  La bible et la spec fixaient 32 px : ils sont corrigés.
- **Défaut trouvé et corrigé : une sous-propriété de `font` supplantait la liaison.** Poser `font.features` sur une
  instance de `Texte` remplaçait la liaison `font: Theme.police(…)` du composant, et le texte retombait sur la police
  de l'application (12 px). La correction est `Theme.police(echelon, moyen, tabulaire)` et l'entrée `tabulaire` de
  `Texte` ; `Icone` gagne l'entrée `image` pour le logo. **Règle : ne jamais poser une sous-propriété de `font` sur
  une instance dont le composant lie `font` en entier** ; passer par une entrée du composant.
- **Recette à l'écran validée par JuneI le 2026-10-26** : survol et appui du bouton jour/nuit, bascule du thème,
  Wi-Fi et Bluetooth coupés puis rétablis (forme barrée), secteur débranché, « ne pas déranger » de dunst. Rendu jugé
  « parfait ». **Le VPN n'est pas éprouvé** : aucun VPN n'est configuré sur caladan. Non couvert, à éprouver quand
  un VPN existera (recette sans artifice).
- **Coût si faux.** La hauteur et les tailles sont des jetons ou des constantes de `Barre.qml`.

*Touché : `coque/Barre/`, `coque/Composants/Icone.qml` et `Texte.qml`, `coque/Theme/Theme.qml`, bible (annexe E),
conception de la barre système (v1.2).*

### D96 · Quatre bureaux, pas un de plus

2026-10-31. **DuneI compte quatre bureaux en tout. La source unique est `[bureaux_virtuels] nombre = 4` dans
`tokens.toml`, émise dans `generated/hyprland-binds.lua` (`bureaux`) et dans `coque-tokens.json`
(`bureauxVirtuels`). Seuls `Super+1` à `Super+4` et `Super+Shift+1` à `Super+Shift+4` existent ;
`gestures.workspace_swipe_create_new = false` dans `modules/entree.lua` ; la molette `e+1` / `e-1` ne crée jamais de
bureau.**

- **Raison.** JuneI change de bureau très souvent et veut une presqu'île petite et fixe : quatre points, toujours
  les mêmes. Un cinquième bureau, créé par un geste ou par la molette, la ferait grandir sans qu'il l'ait demandé.
- **Ce qui est livré.** Le jeton, les deux fichiers générés, le réglage du geste, et la bascule bornée de la molette
  (de 1 à 4, sans rebouclage). Recette du 2026-10-31 : `Super+5` est inerte, le balayage ne crée aucun bureau.
- **Coût si faux.** Changer le nombre dans `tokens.toml` puis `make generes && make golden` ; la presqu'île suit.

*Touché : `tokens.toml`, `generated/hyprland-binds.lua`, `generated/coque-tokens.json`, `modules/entree.lua`, carnet
du lot 1 (raccourcis des bureaux), bible (§ coque).*

### D97 · Contenu et forme de la presqu'île

2026-10-31. **La presqu'île montre toujours la vue des bureaux : quatre points identiques, vides ou occupés, et une
pilule sur le bureau courant, d'un accent discret. Sa taille est fixe, sa forme est une encoche continue, sa couche
est la couche haute, sa matière est E3.**

- **Contenu.** Le rôle `accent-discret` est nouveau (L 0,68, chroma de 0,6 × l'accent, identique de jour et de
  nuit : le modèle n'a pas de règle de jour pour lui). Les points sont en `textDisabled`, la pilule en
  `accentDiscret`. Le bureau spécial n'est pas compté ; tant qu'il est ouvert, la pilule reste en place et passe à
  la couleur inactive, le survol l'éclaircit, un clic sur elle ferme le spécial, un clic sur un autre point le ferme
  puis rejoint ce bureau.
- **Forme.** Encoche continue (variante D de `.superpowers/preview/presquile/forme.html`), tracée par un chemin
  paramétrique. Hauteur ramenée de 34 à 28 px à la recette, comme la barre ; largeur conservée (corps de 95 px,
  121 avec les évasements).
- **Couche et matière.** Couche haute : le plein écran la recouvre, ce qui tranche la question ouverte de D93.
  Matière E3, l'ombre suit la courbe. Le masque d'entrée est le corps rectangulaire (accepté).
- **Souris.** Zones de clic couvrant chaque point et la moitié de l'espace qui le sépare de ses voisins (marge latérale aux extrémités) ; molette bornée ; survol en `textTertiary` selon D92,
  lisible sur la surface E3 quel que soit le fond d'écran.
- **Plusieurs écrans.** Chaque presqu'île suit le bureau actif et l'état du spécial de son propre écran ; les clics
  passent par les bureaux globaux de Hyprland (sur deux écrans, rejoindre le bureau n peut déplacer vers l'écran qui
  le porte). Accepté : caladan n'a qu'un écran.
- **Recette du 2026-10-31, validée à l'écran par JuneI** : forme, couleurs lisibles de jour, mouvement de la
  pilule y compris en rafale, courbes, raccourcis, bureau spécial, clic, molette, survol, plein écran (la presqu'île
  disparaît avec la barre), spécial déjà ouvert au démarrage de la coque. Seul réglage demandé : la hauteur.
- **Ressources, au repos sur 30 s.** `qs` à 0,0 % de processeur, PSS 178,3 Mio (RSS 349,8 Mio) ; repère de D94 et
  D95 : PSS 158,8 Mio (RSS 303,8 Mio). La presqu'île ajoute environ 19,5 Mio de PSS.
- **Coût si faux.** Le contenu est un module (D98) ; la hauteur et les dimensions sont des jetons de `tokens.toml` [presquile] ; la forme et la couche sont des
  constantes de `coque/Presquile/`.

*Touché : `coque/Presquile/`, `tokens.toml`, `generated/coque-tokens.json`, bible (§ coque), conception de la
presqu'île (v1.2), backlog (L2-10, L2-46).*

### D98 · Trois parties indépendantes : surface, forme, modules de contenu

2026-10-31. **La presqu'île se compose de trois parties qui s'ignorent : la surface `Presquile` (fenêtre de calque,
qui ne connaît rien du contenu), la forme `Encoche` (paramétrique, étirable) et des modules de contenu. Un module est
un `Item` qui reçoit `ecran` et déclare `implicitWidth` et `implicitHeight` ; `Presquile.module` est un `Component`,
`Bureaux` par défaut.**

- **Raison.** La presqu'île accueillera d'autres contenus (réseau, musique, minuteur…) : chacun doit pouvoir s'y
  brancher sans toucher la surface ni la forme.
- **Taille.** Elle suit un ressort numérique, `Ressort` (nouveau, `coque/Theme/Ressort.qml`), qui lit les transitions
  de `motion.toml` et se pose sans animation au premier montage.
- **Logique pure.** `coque/Presquile/bureaux.js` est éprouvée par un essai de coque via IPC, qui ne touche jamais au
  vrai bureau.
- **Reporté.** Les transitions d'apparition et de disparition, et la règle qui choisit entre plusieurs modules,
  attendent le premier module qui en a besoin.
- **Coût si faux.** Le contrat tient en deux propriétés de taille et une entrée ; le resserrer ou l'élargir ne
  touche que `Presquile.qml`.

*Touché : `coque/Presquile/`, `coque/Theme/Ressort.qml`, conception de la presqu'île (§ 4),
backlog (L2-46).*

### D99 · Garde du bouton marche au réveil

2026-10-31. **Chaque mise en veille démarre `dunei-garde-reveil.service`, qui bloque le bouton marche auprès de logind
pendant environ 10 s après la reprise.** L'unité (`Type=exec`, `Before=sleep.target`) lance
`systemd-inhibit --what=handle-power-key --mode=block --who=DuneI --why="Appui fantôme au réveil" sleep 13` ;
`sleep.target.d/10-dunei.conf` la tire par `Wants=`. D44 reste entière : l'appui court met toujours en veille, hors
de la garde.

- **Raison.** Au réveil par le bouton marche (T14s Gen 3 AMD, `s2idle`), logind reçoit parfois un second « Power key
  pressed short » 1 à 7 s après la reprise, sans geste de JuneI ; `HandlePowerKey=suspend` rendort alors la
  machine, parfois pendant la saisie du mot de passe dans `hyprlock`, en boucle. `HoldoffTimeoutSec=` de logind ne
  couvre que le couvercle (`man logind.conf`, systemd 262), alors que le verrou bas niveau `handle-power-key` est
  toujours respecté.
- **Constaté.** Le 2026-10-31, de 08:13:21 à 08:14:08, huit appuis rapportés, chacun quelques secondes après une
  reprise ; à 08:35:13 une reprise, à 08:35:14 un appui ; à 08:35:18 la saisie du mot de passe coupée, à 08:35:23 un
  appui ; essai contrôlé à 10:42:53 (reprise après un appui unique), puis appui fantôme à 10:42:58 et nouvelle veille.
  Le fantôme n'est pas systématique : aucun à 10:44 (couvercle) ni à 10:56.
- **Durée.** L'horloge monotone de `sleep` s'arrête pendant la veille : avec 10 s, la garde démarrée à 10:55:56 a été
  relâchée à 10:56:31, 7 s seulement après la reprise de 10:56:24. D'où 13 s, soit environ 10 s après la reprise.
- **Vérifié.** À 11:06:11, verrou tenu ; un appui réel est journalisé par logind (« Power key pressed short ») sans
  mise en veille.
- **Écarté.** Le bouton marche qui verrouille au lieu de mettre en veille : il renonce à la veille par le bouton pour
  un défaut rare. Laisser Hyprland décider de l'appui : contredit D44 et ne vaut pas hors session.
- **Coût accepté.** Un appui volontaire dans les quelque 10 s qui suivent un réveil reste sans effet ; fermer le
  couvercle reste possible.
- **Recette restante.** Constater, au prochain fantôme, un « Power key pressed short » sans « Suspending... » pendant
  la garde, après avoir réinstallé la version à 13 s par `make install` dans un vrai terminal.

*Touché : `systeme/etc/systemd/system/dunei-garde-reveil.service`, `systeme/etc/systemd/system/sleep.target.d/10-dunei.conf`,
`tests/test_garde_reveil.py`, carnet (§ Énergie — L1-09), backlog (L1-09), notes de direction.*

*Complétée par D106 : pendant la session, le bouton passe par Hyprland au double appui ; la garde ne couvre plus que l'écran de connexion.*

### D100 · Masque de la barre calculé rangée par rangée

2026-10-31. **Le masque de saisie de la barre se calcule à coordonnées cumulées, rangée par rangée, au lieu de nommer
l'interrupteur jour/nuit.** `coque/Barre/Barre.qml` portait `mask: Region { item: jourNuit }` ; il porte désormais une
`Region` à `x: rangee.x + droite.x + jourNuit.x`, `y: rangee.y + droite.y + jourNuit.y`, de la largeur et de la
hauteur de l'interrupteur (ids `rangee` et `droite` ajoutés). Dans le même correctif, `ElementBarre.qml` ne prend la
couleur de survol que si `element.cliquable && element.hovered`.

- **Raison.** Dans Quickshell 0.3.2 (`src/core/region.cpp`, inchangé sur la branche principale amont), une `Region` qui
  nomme un item ne se recalcule que sur `xChanged`, `yChanged`, `widthChanged` et `heightChanged` de cet item, alors
  que son calcul le place par `mapToScene` : le déplacement d'un ancêtre ne la recalcule pas. L'interrupteur est dans
  la rangée droite, alignée à droite et suivie du Wi-Fi, du VPN, du Bluetooth et des paramètres. Quand l'icône du
  Wi-Fi apparaît après le calcul du masque (au lancement de la coque, ou au réveil, NetworkManager rendant la carte
  `wlp1s0`), la rangée glisse d'une case vers la gauche et le masque reste une case trop à droite, sur le Wi-Fi. Il ne
  se recale qu'au prochain changement de géométrie propre de l'interrupteur, par exemple quand le texte de la
  batterie voisine change : d'où la barre qui « recommence à fonctionner » au bout d'un moment.
- **Constaté.** JuneI rapporte une barre inerte au survol et au clic gauche, surtout après un réveil, où seul le
  Wi-Fi semble « détecté ». Au réveil de 10:56:24, NetworkManager fait passer `wlp1s0` de « unmanaged » à
  « unavailable ». À 11:22, la position réelle du curseur (`hyprctl cursorpos`) enregistrée pendant une capture
  `grim` de la zone droite (eDP-1, 1920 × 1200, échelle 1,25) : lune en x logique 1439 à 1452, Wi-Fi 1462 à 1477 ; le
  seul changement d'apparence survient quand le curseur est sur le Wi-Fi (x 1456 à 1487), jamais sur la lune. Aucun
  autre calque ne couvre la barre (`hyprctl layers`).
- **Second défaut.** Le Wi-Fi s'éclairait au survol alors qu'il n'est pas cliquable, contre la règle écrite dans
  `ElementBarre.qml` : un `T.AbstractButton` désactivé reçoit tout de même le survol. La couleur de survol est donc
  conditionnée à `cliquable`.
- **Vérification.** Un balayage par `hyprctl dispatch movecursor` ne déclenche aucun survol : la méthode ne vaut pas
  pour tester un survol. Validé à l'écran par JuneI après un redémarrage de la coque, situation qui reproduisait le
  défaut : la lune s'allume au survol.
- **Écarté.** Garder `item:` et forcer le recalcul sur `xChanged` de la rangée, en émettant un signal de la `Region`
  depuis le QML : dépend d'un détail interne de Quickshell.
- **À surveiller.** `Presquile.qml` (`Region { item: encoche.corps }`) et `Composants/Overlay.qml`
  (`Region { item: cadrePopup }`) emploient la même forme ; leurs ancêtres ne bougent pas aujourd'hui. Si l'un d'eux
  vient à bouger, le masque doit passer aux coordonnées cumulées.
- **Recette restante.** Constater, après un vrai réveil, que la lune s'allume au survol et bascule le thème au clic.

*Touché : `coque/Barre/Barre.qml`, `coque/Barre/ElementBarre.qml`, `tests/test_barre.py`, carnet (§ La barre système —
L2-08, L2-09), backlog (L2-08), bible (catalogue, barre système), notes de direction.*

### D101 · Thème d'icônes DuneI : première tranche Phosphor, avancée avant L2-11

2026-10-31. **Une première tranche de L4-12 est livrée avant L2-11 : un thème XDG « DuneI » de 50 noms freedesktop,
tiré de Phosphor 2.1.1 en graisse bold.** `generated/icons/DuneI` est produit par `make icones`
(`generate_icones.py`) à partir de la table `icones/correspondances.toml` (groupes `[barre]` et `[reseau]`) et des
SVG Phosphor versionnés sous `icones/phosphor/` (dossiers `bold` et `fill`, avec leur `LICENSE`). Chaque nom est fourni
sous `<nom>-symbolic.svg` et `<nom>-fill-symbolic.svg`, soit 100 fichiers. Le nom du thème et son héritage
(`Adwaita,breeze-dark,hicolor`) sont lus dans `tokens.toml` (`[icons]`), jamais écrits en dur ailleurs.

- **Raison.** JuneI voulait que le popover réseau (L2-11) soit dessiné avec ses vraies icônes, et non avec celles
  d'Adwaita à remplacer ensuite. La partie de L4-12 qui sert la coque passe donc avant L2-11 ; le reste de L4-12
  (objets bicolores, grand lot par fréquence d'apparition, Qt) demeure au backlog.
- **Sources.** `@phosphor-icons/core` 2.1.1, licence MIT, archive npm épinglée par sha256. Les SVG sont versionnés
  dans le dépôt : `make install` ne touche jamais au réseau. Seul `make phosphor`, lancé à la main, télécharge et
  rafraîchit `icones/phosphor/`. Les SVG sont recolorables par GTK et KDE (convention `ColorScheme-Text` et
  `currentColor`). `recolorable` pose `fill="currentColor"` et la classe `ColorScheme-Text` sur la racine `<svg>`, et
  non sur chaque forme : éprouvé pour GTK et pour la coque, non éprouvé pour KDE et Qt (L2-49).
- **Correspondances partagées.** La batterie tient sur cinq paliers Phosphor, le Wi-Fi sur quatre (les niveaux
  `none` et `weak` se confondent) ; `wifi-x` sert l'état hors ligne et l'état sans route ; `device-mobile` figure le
  partage de connexion, `shield-check` le VPN, `network` le filaire, `arrow-clockwise` la relance de la recherche.
- **Branchement.** `deploy.py` gagne la destination `icones` : lien `$XDG_DATA_HOME/icons/DuneI` vers
  `generated/icons/DuneI`, `settings.ini` de GTK 3 et de GTK 4 marqués et jamais écrasés s'ils sont étrangers, et
  `gsettings` `org.gnome.desktop.interface icon-theme DuneI`. Les cinq coques portent `//@ pragma IconTheme DuneI`. La
  chaîne `make generes`, `make install` et le crochet pre-commit régénèrent le thème. Les tests vérifient que chaque
  nom demandé par `icones.js` et par les QML de production a sa ligne dans la table : un nom oublié fait échouer
  `make test` au lieu de retomber en silence sur Adwaita.
- **Graisse.** JuneI a jugé la graisse regular « creuse et fine » face aux boutons et aux reliefs pleins de la
  coque. Une comparaison regular, bold et fill a été faite à l'écran ; il a retenu **bold pour toutes les tailles**
  : la graisse est écrite à un seul endroit qui commande, `[source].graisse` de `icones/correspondances.toml`
  (lue par `phosphor.py` et `generate_icones.py`). `tokens.toml` (`[icons].variants = ["bold", "fill"]`) n'en est que le
  reflet pour la coque, et le test `test_variants_suivent_la_graisse` les tient d'accord. Le trait de `[icons]` passe
  à 2,25 px, soit la valeur du bold de Phosphor sur la grille de 24. Le principe de la bible, contour au repos et plein à l'état actif,
  est conservé avec un trait plus épais. Le trait de Phosphor n'est pas calé sur un nombre entier de pixels aux
  tailles de la barre (les contours sont aplatis à l'échelle libre, `snap_stroke_to_pixel` ne s'y applique pas) :
  écart accepté par JuneI après validation à l'écran.
- **Écarté.** MacTahoe, thème façon macOS (GPL-3.0), envisagé puis écarté par JuneI : Phosphor suffit et suit la
  bible. SF Symbols est exclu par sa licence.
- **Hors périmètre : Qt.** JuneI veut à terme la voie large, un thème de plateforme Qt pour toute la session
  (`QT_QPA_PLATFORMTHEME`, qui touche aussi polices, couleurs et dialogues ; Dolphin est la seule application Qt).
  Elle est reportée à la ligne L2-49 du backlog ; aucun paquet n'est ajouté.
- **Vérifié.** Recette du 2026-10-31 : barre validée à l'écran par JuneI, sélecteur de fichiers GTK de Firefox
  validé (« c'est nickel »). Retour arrière éprouvé : `gsettings` remis sur Adwaita, puis `make install` remet DuneI.
  Au repos sur 30 s, la coque consomme 0,1 % de processeur et 186,4 Mio de PSS (RSS 224,1 Mio), contre 178,3 Mio au
  dernier relevé (D100).
- **Incident de développement.** Avant correctif, un test de bout en bout a posé le vrai lien
  `~/.local/share/icons/DuneI`. Les tests de déploiement isolent désormais `XDG_DATA_HOME`.
- **Coût si faux.** Une table incomplète ou une graisse mal choisie se corrige en changeant `[source].graisse` dans la
  table (et `[icons].variants` de `tokens.toml`, que le test tient d'accord), puis `make phosphor` et `make icones` ; aucun QML n'est à retoucher, car la coque ne connaît que des noms
  freedesktop. Le seul vrai engagement est la dépendance à Phosphor, MIT, versionné dans le dépôt.

*Touché : `icones/`, `generate_icones.py`, `phosphor.py`, `deploy.py`, `tokens.toml`, `Makefile`, `coque/` (directives
`IconTheme`), `tests/`, carnet (§ Le thème d'icônes — L4-12), backlog (L4-12, L2-49), bible (chapitre 9), notes de
direction.*

### D102 · Le jour thématisé est retiré jusqu'au lot 4

2026-11-01. **La coque ne garde que trois thèmes : dominante jour, dominante nuit et thématisée nuit.** Le jour
thématisé (D84), surface colorée par la teinte du fond, est retiré jusqu'au lot 4 ; il y reviendra avec le panneau
de thème et l'extraction de teinte, s'il trouve alors une palette juste.

- **Raison.** Les essais de la refonte visuelle du réseau (L2-11) ont montré que le jour thématisé ne tient pas :
  `surfaceRaised` et `controlRaised` y valent tous deux la couleur de E3, si bien qu'une carte posée sur un
  popover disparaît, et aucune sélection neutre n'y est visible. JuneI a jugé ces rendus « immondes » et préfère ne
  pas arbitrer une palette qu'il ne maîtrise pas encore : « Theme dominante jour fera l'affaire ».
- **Conséquences.** Les composants n'ont plus à être éprouvés que sur trois thèmes. La dérogation au corps de texte
  accordée en D84 pour le jour thématisé tombe avec lui. Le retrait lui-même (jetons, `dunei-theme`, planche,
  tests) est porté par L2-50.

- **Mise en œuvre (L2-50, 2026-11-02).** Le retrait se déclare dans `tokens.toml` par `theme.exclus =
  ["thematisee/jour"]`, liste que `model.themes` filtre et que `model.theme_data` refuse (« thème retiré ») ; les
  surcharges du jour thématisé sont supprimées et restent dans l'historique git. Une demande qui nomme un couple
  retiré garde son moment et prend la première famille qui l'offre, dans `dunei-theme` comme dans `Theme.qml`, plutôt
  que de retomber sur le défaut : le moment est ce que l'on demande d'abord, et la règle reste juste si d'autres
  familles arrivent. `bascule` depuis la thématisée nuit mène donc à la dominante jour.

*Touché : journal, backlog (L2-50), `tokens.toml`, `dunei_theme/model.py`, `dunei-theme`, `Theme.qml`, bible, tests.*

### D103 · Le verre de E3 à 60 %, jour et nuit, et ce qui s'y pose

2026-11-01. **Les surfaces E3 de la coque (popovers, menus, presqu'île) sont en verre à 60 % d'opacité, le jour comme
la nuit, sans sheen ni liseré.** La nuit n'est plus opaque pour E3 (dérogation à D85, qui reste vraie pour E2).

- **Raison.** La refonte du popover réseau (L2-11) part des deux popovers du dossier d'inspiration `anhphong` :
  « info sobre, ne prend pas bcp de place et est carré », un peu transparents. JuneI a demandé le verre aux deux
  moments, puis l'a fait descendre de 85 à 70, puis à 60 %. Le liseré clair du haut de E3, la nuit, se lisait sur le
  verre comme un éclat (« l'effet bizarre sur le haut ») : E3 perd liseré et sheen la nuit, comme le jour.
- **Seuil du flou.** `glass.ignore_alpha` passe de 0,6 à 0,58 : il doit rester au-dessus du voile (0,55) et de
  l'ombre, qui ne sont jamais floutés, et sous l'opacité minimale du verre.
- **Filet sur le verre.** Le filet `borderSubtle` se lisait comme un trait blanc le jour, et `borderStrong` encore :
  sur un verre posé devant un fond sombre, la surface devient plus foncée que tout gris opaque. Nouveau jeton
  `material.glassLine` (`surface_material.glass_line_opacity = 0.12`), la couleur de `text-primary` en translucide :
  il fonce ou éclaircit ce qui est dessous, quel que soit le fond. Les textes d'appoint sur le verre montent d'un ton
  (`text-secondary` au lieu de `text-tertiary`), sur la remarque de JuneI : « si c'est très pâle, tu prends un
  ton au-dessus dans les tokens ».
- **Ombre évidée.** Sous un verre translucide, l'ombre portée dessinée sous toute la surface transparaît et
  l'assombrit ; l'ombre tirée de la silhouette floutée formait de plus une bande uniforme coupée net sous le popover.
  L'ombre retenue est celle d'`OmbreElevation` (RectangularShadow), évidée sous la forme. L'essai et les popovers de la
  coque le font (`Overlay` pose une `OmbreElevation` évidée, refonte de L2-11) ; la presqu'île (`Encoche`) dessine
  encore sa propre ombre floutée, non évidée : elle reste à reprendre.
- **Lien à la barre.** Accepté pour la refonte : tant qu'un popover est ouvert, l'icône de la barre qui l'a ouvert
  prend l'accent et sa variante pleine (bible, chapitre 9 : contour au repos, plein à l'état actif), en fondu.

*Touché : `tokens.toml`, `dunei_theme/emitters/quickshell.py`, `generated/`, `tests/` (golden, verre, reflet,
règles de calque, filet), coque d'essai des composants, bible (chapitre 5, annexe E, v0.20).*

### D104 · Les formes de la fenêtre Réseau deviennent des jetons

2026-11-01. **Les formes de la fenêtre Réseau (direction D4), validées à l'écran le 2026-11-01, deviennent la section
`[reglages]` de `tokens.toml`, émise sous `Theme.reglages.*`.** Elles valent pour toutes les fenêtres de réglages.

- **Raison.** Les hauteurs de ligne, le médaillon et le plateau de la barre latérale se retrouveront dans chaque fenêtre
  de réglages : les écrire une fois en jetons évite des cotes dispersées dans les composants.
- **Valeurs.** `row = 44` (ligne simple), `row_help = 52` (ligne avec texte d'aide), `row_lead = 60` (ligne de tête,
  réseau joint), `medallion = 32` (diamètre du médaillon d'icône), `medallion_glyph = 18` (glyphe du médaillon),
  `text_column = 56` (colonne du texte et retrait du filet), `sidebar_inset = 8` (retrait du plateau détaché),
  `tab_height = 48` (barre d'onglets).
- **Rayons.** Décision de JuneI : la fenêtre garde `radius.window` (12) comme toutes les fenêtres. Le plateau de la
  barre latérale et les cartes prennent le `radius.panel` (10) existant, pour rester sous le coin de la fenêtre (règle
  d'imbrication). Aucun jeton de rayon nouveau.
- **Complément : cotes de la fenêtre Réseau (relecture finale de L2-11).** Cinq jetons s'ajoutent à `[reglages]` pour ne
  laisser aucune cote en dur dans la coque : `field_width = 290` (largeur d'un champ ou d'un sélecteur d'une fiche de
  réglage), `window_width = 840` et `window_height = 640` (taille par défaut de la fenêtre Réseau, D105),
  `window_min_width = 720` et `window_min_height = 480` (taille minimale). La règle Hyprland `fenetre-reseau` renvoie à
  ces jetons dans son commentaire.

*Touché : `tokens.toml`, `dunei_theme/emitters/quickshell.py`, `coque/Theme/Theme.qml`, `generated/`, `tests/`
(émetteur, golden), bible (chapitre 7, formes, v0.21).*

### D105 · La fenêtre Réseau en onglets (direction D4)

2026-11-01. **La fenêtre Réseau est refaite sur la direction D4 des essais, validée à l'écran le 2026-11-01 : une barre
latérale à trois onglets (Wi-Fi, Filaire, VPN), des cartes de réglages et une sous-page par profil enregistré.** Le
popover (direction D5, L2-11) en est le raccourci : « Réglages réseau… » l'ouvre, comme `qs ipc call reseau ouvrir`.

- **Trois onglets.** Wi-Fi, Filaire et VPN, parce que ce sont les trois familles de connexion de NetworkManager que
  JuneI manipule ; la liste unique de profils d'avant mélangeait des réglages qui n'ont rien en commun.
- **Sous-page pour les profils enregistrés (JuneI).** Un clic sur un réseau enregistré qui n'est pas le réseau joint
  ouvre une sous-page « ‹ Wi-Fi » (mot de passe, connexion automatique, priorité, facturation, IPv4 fixe, Se connecter,
  Oublier), fermée par Échap. Le réseau joint garde en carte ses réglages fréquents et une rangée « Détails… » vers sa
  sous-page. Raison : la page reste lisible, et la saisie d'un réglage dense ne se mêle pas à la liste.
- **VPN minimal, VPN complet reporté en L2-51 (JuneI).** L'onglet liste les connexions `vpn` et `wireguard` connues de
  NetworkManager, chacune avec son interrupteur, et montre sous la rangée le refus de nmcli. L'import d'un fichier, les
  identifiants et la sous-page d'un VPN sont laissés en chantier exprès : l'import attend le portail de sélection de
  fichiers, et JuneI n'a pas encore d'accès VPN pour tester. Le repérage est consigné dans le plan et au backlog.
- **Angle de la fenêtre gardé à 12, cartes à `radius.panel` (JuneI).** Toutes les fenêtres gardent `radius.window` ;
  le plateau latéral et les cartes prennent `radius.panel` (10), sous le coin de la fenêtre (règle d'imbrication). Aucun
  jeton de rayon ni règle Hyprland nouveaux (D104).
- **Priorité par le Compteur de la bible.** La pilule « − n + » de l'essai est écartée : la bible fait du Compteur le
  composant d'un nombre à régler, et elle est la règle des composants.
- **Briques partagées.** `Jonction` (choisir, rejoindre, échec) devient un contrôleur non visuel commun au popover et à
  la page Wi-Fi, et `BlocSecret` (la ligne de mot de passe dépliée) un composant commun : deux copies de cette logique
  divergeaient déjà. `FicheProfil` sert en mode résumé pour la carte du réseau joint, sans recopier sa logique de
  lecture et d'écriture de nmcli.
- **Balayage demandé pour toute la vie de la fenêtre.** Le panneau demande le balayage Wi-Fi dès l'ouverture et le rend
  à sa destruction, quel que soit l'onglet. Mesure : écrire `scannerEnabled` bloque le fil graphique pendant environ 0,5
  s ; le lier à la page Wi-Fi visible gelait donc l'interface à chaque bascule vers ou depuis Wi-Fi. Le coût d'un
  balayage pendant que JuneI est sur Filaire ou VPN est négligeable ; l'écriture se fait une fois, après la première
  image.
- **Pages gardées en vie, secrets effacés au masquage.** Les trois pages sont construites à l'ouverture et seulement
  montrées ou cachées (changement d'onglet ramené de 300 à 600 ms à moins de 10 ms). Une page vivante garde ses saisies
  : tout secret (mot de passe saisi, secret révélé) est donc effacé quand la page se cache, pour qu'aucun ne survive à
  un changement d'onglet.
- **Contour de focus après une touche seulement.** Tant qu'aucune touche n'a été frappée dans la fenêtre, l'arrivée du
  focus sur la liste des onglets cache le contour : Qt 6.12 n'expose pas la raison du focus, et JuneI ne veut pas
  d'anneau à l'ouverture à la souris. Contrepartie : une fenêtre ouverte au clavier depuis le popover ne montre le
  contour qu'à la première touche.
- **Adresses multiples, une par ligne.** Chaque adresse d'un champ multiple (IPv6, DNS) a sa ligne, copiable ; rien ne
  déborde de la carte, au prix d'une rangée plus haute.
- **Reporté.** Les couleurs et le jour thématisé sont renvoyés au lot 4 (D102, L2-50), qui suit la fusion de L2-11 dans
  sa propre branche. L'idée de JuneI d'un popover dédié au thème et à la luminosité est inscrite au backlog (L2-52).

*Touché : `coque/Reseau/` (panneau, pages, fiches, Jonction, BlocSecret, popover, Groupe, Ligne, Section),
`coque/Composants/` (Carte, Medaillon, ReglageLigne, Valeur), `tests/test_reseau.py`, `tests/test_reglages.py`, bible
(chapitre 7, annexe E, v0.22), carnet (L2-11), backlog (L2-11, L2-52).*

## 2026-11-02 — Bouton marche au double appui (L1-09)

### D106 · Pendant la session, le bouton marche met en veille au double appui

2026-11-02. **Pendant la session graphique, la veille par le bouton marche demande deux appuis à moins d'une seconde
d'intervalle ; un appui isolé reste sans effet.** `dunei-bouton-marche.service`, service de session listé dans
`session.toml`, tient le verrou `handle-power-key` de logind pour toute la durée de la session ; Hyprland lie
`XF86PowerOff` (drapeau `locked`, donc aussi sous `hyprlock`) au script `dunei-bouton-marche`, qui arme le bouton au
premier appui et lance `systemctl suspend` au second. Hors session (écran de connexion), ou si le service tombe,
logind reprend la main et D44 s'applique telle quelle. Le verrouillage reste à SUPER + L.

- **Raison.** D99 supposait l'appui fantôme collé au réveil. Le 2026-11-02, la garde a bien absorbé un appui à
  18:40:30, une seconde après la reprise de 18:40:29, mais logind en a reçu un autre à 18:42:10, 1 min 41 s après la
  reprise, pendant que JuneI naviguait sans toucher au bouton, et a mis la machine en veille. L'historique en montre
  d'autres loin du réveil : 42 s le 2026-10-31 à 16:16:38, plus de 6 min le 2026-11-01 à 09:38:06. Aucune durée de
  garde ne couvre ce cas.
- **Origine.** Le compteur `/sys/firmware/acpi/interrupts/ff_pwr_btn` est à 0 depuis le démarrage : tous les appuis,
  vrais comme fantômes, viennent du bouton piloté par le contrôleur embarqué (`PNP0C0C`, `event0`), et non du bouton
  ACPI fixe (`LNXPWRBN`). Les deux ne se distinguent donc ni par le périphérique, ni par la durée : ce bouton rapporte
  l'appui et le relâchement d'un seul coup, ce qui exclut un appui long. Aucun défaut connu ni correctif noyau n'a été
  trouvé pour ce symptôme sur le T14s Gen 3 AMD.
- **Fenêtre d'une seconde.** Les fantômes relevés sont isolés ou espacés d'au moins 2 s (2026-10-31 à 08:13:36 et
  08:13:39, 2026-11-02 à 14:35:26 et 14:35:28) ; un double appui volontaire tient en quelques dixièmes. Le script lit
  `/proc/uptime`, horloge qui ne recule jamais et compte la veille : un premier appui avant une veille ne s'apparie
  jamais avec un appui après le réveil.
- **Verrou de session plutôt que `HandlePowerKey=ignore`.** C'est la méthode que la documentation de Hyprland
  recommande (« Binding to keys handled by systemd-logind ») : logind garde la main hors session, et un service tombé
  rend le bouton à logind au lieu de le laisser muet. La politique polkit `inhibit-handle-power-key` l'accorde à la
  session active sans mot de passe.
- **Écarté.** Allonger la garde de D99 : les fantômes arrivent jusqu'à plusieurs minutes après le réveil. Bouton =
  verrouillage seul : JuneI verrouille déjà par SUPER + L, et perdrait la veille au bouton. Appui long : impossible,
  voir plus haut.
- **D99 conservée.** La garde ne sert plus pendant la session, puisque logind n'y agit plus sur le bouton ; elle couvre
  encore l'écran de connexion, où l'appui court reste `suspend`.
- **Coût accepté.** Aucun retour visuel au premier appui ; la veille par le bouton n'existe pas sous une session
  graphique dont le service serait arrêté à la main.

*Touché : `config/hypr/scripts/dunei-bouton-marche`, `config/systemd/user/dunei-bouton-marche.service`,
`session.toml`, `config/hypr/donnees/raccourcis.lua`, `tests/test_energie_scripts.py`,
`tests/test_hyprland_clavier.py`, `tests/test_deploy.py`, carnet (§ Énergie — L1-09), backlog (L1-09), notes de
direction.*

## 2026-11-03 — Popover Bluetooth (L2-14)

### D107 · Le popover Bluetooth, copie adaptée du popover réseau

2026-11-03. **Le popover Bluetooth (`coque/Bluetooth/PopoverBluetooth.qml`) est une copie adaptée du popover réseau,
sans squelette partagé dans `Composants/`.** Il porte la bascule de la radio, « Mes appareils » (connecter,
déconnecter, oublier) et « Appareils à proximité » (recherche, appairage), avec les transitions et le gel du tri du
popover réseau.

- **Raison.** Le besoin est né d'une urgence : un casque à connecter, appairé le 2026-11-02 par `bluetoothctl`. JuneI
  juge le popover réseau « très bien fait » et veut le même. Claude a proposé d'extraire l'en-tête, la section de
  recherche, la liste animée et le pied dans des composants partagés, pour les popovers à venir (audio, énergie,
  thème) ; JuneI l'a refusé : « 500 lignes, c'est pas grand-chose ». La liste animée devient un composant interne
  au fichier, employé deux fois.
- **Appairage dans le popover.** La recherche et l'appairage, prévus en L3-09, entrent dans ce popover pour les
  appareils sans code (casques, enceintes, souris) : `pair()`, puis confiance (`trusted`, pour la reconnexion
  automatique) et connexion. La suite de l'appairage vit dans le singleton `EtatBluetooth`, pour survivre à la
  fermeture du popover. Un appareil à code demande un agent d'appairage BlueZ, que Quickshell ne fournit pas : il
  reste en L3-09.
- **Écart au motif du popover de réglage (D105).** Un appareil connecté reste dans « Mes appareils », en plus de
  l'en-tête qui le nomme : sa ligne est le seul endroit d'où on le déconnecte ou l'oublie.
- **Oublier.** Un chevron à droite de la ligne d'un appareil appairé déplie « Oublier cet appareil », en texte seul ;
  le clic sur la ligne garde son rôle, ce qui évite d'oublier un appareil par erreur. Le chevron est hors de la
  rangée, pour que son clic ne déclenche pas celui de la ligne.
- **Appareils anonymes.** Un voisin dont le nom n'est que l'adresse n'a pas de ligne : le relevé du 2026-11-02 en
  comptait environ soixante-dix autour de la machine.

- **Recette du 2026-11-03 : l'appairage par Quickshell échoue.** `pair()` de Quickshell n'enregistre aucun agent :
  BlueZ refuse l'authentification (« Authentication Rejected », quatorze fois au journal de la coque). Le Bose, appareil
  double (classique et LE), revu par ses annonces LE après « Oublier », a de plus été appairé en LE : le PC se croyait
  lié, le casque n'avait aucune clé pour l'audio, et la connexion échouait (« br-connection-key-missing ») ; sa liste
  d'appareils ne citait pas le PC. Il a fallu effacer cette liste (appui long du bouton Power/Bluetooth), puis
  appairer avec un agent et le filtre de recherche `transport bredr`, seule séquence qui a réussi. `PreferredBearer`, la
  voie de BlueZ pour choisir le transport, est expérimentale et désactivée. L'appairage passe donc par
  `dunei-bluetooth-appairer <adresse> <transport>` (`config/bin/`), qui tient l'agent `NoInputNoOutput` le temps de
  l'appairage, recherche avec le transport voulu (`bredr` pour un appareil audio, `auto` sinon), appaire, marque de
  confiance et connecte. JuneI a choisi cette voie, plutôt qu'un agent permanent (`bt-agent` de `bluez-tools`, qui
  accepterait toute demande voisine) ou qu'un agent propre (prévu avec L3-09). La recherche du popover se suspend
  pendant l'appairage, car BlueZ fusionne les filtres de ses clients.
- **Recette : connecté sans son.** Après l'appairage par l'exécutable, le popover disait le Bose connecté, mais le
  son restait sur les haut-parleurs : l'appairage ouvre déjà une liaison radio, « Connected » était vrai avant l'audio,
  et le `connect` envoyé aussitôt n'avait rien monté (AVRCP déconnecté, aucune sortie PipeWire). L'exécutable attend
  désormais, en bredr, le profil audio (`MediaControl1.Connected`, lu par `busctl`) et relance `connect` trois fois au
  plus. Le popover ne dit « Connecté » d'un appareil audio que si PipeWire a sa sortie (`bluez_output.<adresse>`, nom de
  nœud lu sans liaison) ; un clic sur un casque relié sans audio le connecte au lieu de le déconnecter.
- **Relecture des correctifs.** La confiance est posée avant l'appairage (sinon l'agent pourrait lire la ligne
  `trust` comme sa réponse à une autorisation de service) ; l'audio se reconnaît aussi à un flux monté (objet de
  transport sous l'appareil), pour un appareil sans commande des médias ; chaque sonde est bornée (`timeout 3`,
  `busctl --timeout=2`), et chaque essai de connexion à 10 s ; une commande d'appairage introuvable finit en échec au
  lieu de bloquer la ligne ; une connexion audio demandée reste suivie jusqu'à la sortie PipeWire, au plus 20 s, puis
  « Connexion impossible ».
- **Recette : affichage.** Le préfixe « LE- » des noms LE est masqué ; « Appareils à proximité » a une hauteur fixe de
  cinq lignes, car la fenêtre grandissait par à-coups à chaque appareil trouvé.

*Touché : `config/bin/dunei-bluetooth-appairer`, `tests/test_bluetooth_appairer.py`, `coque/Bluetooth/` (`PopoverBluetooth.qml`, `EtatBluetooth.qml`, `bluetooth.js`, coques d'essai),
`coque/Barre/Bluetooth.qml`, `coque/Barre/Barre.qml` (masque de saisie, accroche), `icones/correspondances.toml`
(sept types d'appareils), `tests/test_bluetooth.py`, `tests/test_barre.py`, `tests/test_icones.py`, bible
(chapitre 7, annexe E), backlog (L2-14, L3-05, L3-09).*

### D108 · Un seul popover de la barre à la fois, fermé quand la souris s'éloigne

2026-11-03. **Ouvrir un popover de la barre ferme celui qui l'était ; un popover de la barre se ferme quand le pointeur
l'a quitté, lui et son icône, depuis 1,5 seconde (`motion.delays.dismiss`).** Les deux comportements sont demandés par
JuneI et vivent dans le code partagé, en option : `Overlay.exclusif` (registre `Overlays`, emplacement `popover`, à
côté de l'attention) et `Overlay.fermeAuDepart`, que suspend `Overlay.retenu`. Les popovers réseau et Bluetooth les
activent.

- **Raison.** Sans exclusion, un clic sur une seconde icône laissait deux popovers côte à côte. La fermeture au départ
  de la souris « manquait », selon JuneI.
- **Exclusion en option.** Elle n'est pas une règle de la famille « contextuel » : une liste déroulante ouverte dans
  un popover est aussi un contextuel, et fermerait son propre popover.
- **Quand le compte part.** Le compte à rebours ne démarre qu'une fois le pointeur vu sur le popover ou sur son icône :
  un popover ouvert au clavier ne se ferme pas tout seul. Il s'annule dès que le pointeur revient. Il est suspendu
  tant qu'une saisie ou une action est en cours : mot de passe Wi-Fi déplié ou connexion suivie dans le popover
  réseau, « Oublier » déplié ou ligne occupée (appairage, connexion) dans le popover Bluetooth, pour en montrer
  l'issue (relecture finale). Un appairage lancé continue s'il est fermé autrement.
- **Mise en œuvre.** La logique vit dans `MinuterieDepart`, éprouvée seule par la coque d'essai des composants, car le
  pointeur ne se simule pas en offscreen. L'icône compte comme survolée par sa propriété `hovered` (`ElementBarre` est
  un `AbstractButton`) : un `HoverHandler` posé sur l'ancre depuis l'`Overlay`, un `QtObject`, faisait planter
  Quickshell au lancement.
- **Non couvert.** La suspension pendant une liste déroulante ouverte dans un popover n'est pas écrite : aucun popover
  de la barre n'en porte. Un futur popover qui en aurait une liera `retenu` à son ouverture.

*Touché : `coque/Composants/Overlay.qml`, `Overlays.qml`, `MinuterieDepart.qml`, coque d'essai des composants,
`coque/Reseau/PopoverReseau.qml`, `motion.toml`, `dunei_motion/checks.py`, `generated/motion.json`, tests (composants,
mouvement, golden, réseau), bible (chapitre 7, annexe E).*


### D109 · La fenêtre hôte des popovers se réduit à une ligne au repos

2026-11-04. **Au repos, la fenêtre hôte des popovers mesure 1 px de haut ; elle reprend la hauteur de l'écran dès qu'un
popover s'ouvre, et la perd quand le cadre s'est refermé.** Elle reste une seule surface permanente, ce qui garde la
réactivité validée à l'écran (L2-06, L2-56).

- **Raison.** Hyprland recalcule le flou d'un calque quand ce qui se trouve dessous change, même si ce calque est
  entièrement transparent. Sous une source animée à 30 images/s en fenêtre, la fenêtre à la taille de l'écran occupe le
  GPU à 18 et 21 %, contre 6 et 12 % sans elle, soit environ 10 points de plus, bien au-delà du seuil de 2 points fixé par
  la conception. Le processeur de Hyprland ne montre pas d'écart net.
- **Mesure de la réduction.** Sous la même source, fenêtre réduite : 8 et 10 % de GPU, contre 7 % sans fenêtre, un écart
  qui reste dans le bruit de cette mesure.
- **Réactivité.** Le redimensionnement est acquis 2 à 6 ms après l'ouverture ; la première image à pleine hauteur arrive
  8 à 23 ms après. Le plafond d'une image de retard n'est donc dépassé que ponctuellement, de quelques millisecondes, et
  l'icône n'en dépend pas. La règle « la réactivité prime » ne joue pas ici : les durées d'image ne se dégradent pas.
- **Limite de la mesure.** GPU relevé une fois par seconde pendant 60 s, sur `caladan`, avec une source synthétique
  (`testsrc2` dans `ffplay`). Deux séries antérieures sont écartées : l'une tournait pendant une vidéo en plein écran,
  l'autre sans que la fenêtre de test se soit lancée.

*Touché : journal ; la mise en œuvre vient avec `coque/Barre/HotePopovers.qml` (L2-06).*


### D110 · Une seule fenêtre hôte pour les popovers de la barre, et un cadre qui se charge aussi hors écran

2026-11-04. **Les popovers de la barre (Wi-Fi, Bluetooth, et ceux qui suivront) ne créent plus chacun une `PopupWindow` :
un composant `HotePopovers`, un par écran, tient une seule fenêtre `PanelWindow` permanente qui porte le cadre de verre
de tous les popovers exclusifs (D108).** Un `Overlay` y devient hébergé par `heberge: true`, garde son rôle logique
(`ouvert`, `ferme()`, exclusion, retenue, survol) et ne crée plus de fenêtre ; un `Overlay` non hébergé garde exactement
son comportement d'avant (`Deroulant`, `Infobulle`, coques d'essai). La partie visuelle et logique vit dans
`CadrePopovers.qml`, que la fenêtre n'enveloppe que d'un calque : `PanelWindow` ne se charge pas sous la plateforme
offscreen des coques d'essai, et la logique de forme et de passage reste dans `forme.js`, JavaScript pur, testé seul.

- **Raison.** Une fenêtre de popup naît et meurt à chaque ouverture : le cadre ne pouvait ni partir de l'icône ni se
  transformer d'un popover à l'autre, puisque l'un se détruisait pendant que l'autre se créait. Une surface permanente
  est la seule à pouvoir être animée de bout en bout, et elle supprime le coût de création de fenêtre à chaque clic.
- **Mesure du spike (essai jetable, `caladan`).** Avec une fenêtre créée à chaque ouverture, les premières images
  après le clic duraient de 70 à 117 ms ; avec la fenêtre unique, elles durent de 9 à 38 ms.
- **Prise du clavier.** `HyprlandFocusGrab` associe la fenêtre hôte et la barre : un clic à l'extérieur ferme, un clic
  sur une autre icône passe à son popover sans fermeture parasite ; l'hôte ne prend le clavier que popover ouvert.
- **Calque.** Il reçoit le namespace `dunei-popovers`, ajouté à `[glass].namespaces` de `tokens.toml`, avec le flou et
  `ignore_alpha` des autres calques, sans `xray`.
- **Écart à la fiche.** La fiche plaçait tout dans `HotePopovers.qml` ; le découpage en `CadrePopovers` a été fait
  pour que la logique se charge sous la plateforme offscreen, sans quoi elle n'aurait pas été testable.

*Touché : `coque/Barre/HotePopovers.qml`, `CadrePopovers.qml`, `forme.js`, `Barre.qml`, `coque/Composants/Overlay.qml`,
`tokens.toml`, tests de la barre (L2-06, L2-56).*


### D111 · Le verre n'est jamais estompé ; le cadre se déploie depuis l'icône, bords d'un même ressort

2026-11-04. **Le verre d'un popover ne change jamais d'opacité pendant un mouvement normal : c'est la forme du cadre qui
bouge, jamais sa transparence.** Le cadre naît sous son icône (la largeur de l'icône, à hauteur nulle) et y retourne ;
ses trois bords (gauche, droit, hauteur) sont trois ressorts qui prennent le même réglage, `in` tant qu'un popover est
montré, `out` à la fermeture.

- **Raison du verre.** Le calque coupe son flou sous `ignore_alpha` (0,58) et le verre des surfaces E3 est à 60 %
  (D103) : dès 3 % de transparence en plus, le flou disparaît d'un coup, puis revient d'un coup. Un fondu du verre se
  voit donc comme un clignotement. Les fondus se portent sur le contenu, jamais sur le verre.
- **Raison du sens unique.** Avec un sens par ressort, un bord qui recule prenait le ressort de sortie, plus vif, et le
  cadre s'ouvrait de travers (défaut constaté dans l'essai). Les trois bords partent et arrivent ensemble.
- **Exception.** Le mouvement réduit accepte le fondu du cadre entier (D115) : la bible l'impose, et le flou est alors
  coupé pendant ces 100 ms seulement.
- **Autres règles de forme.** Le rayon des coins est plafonné à la moitié du plus petit côté ; sous 0,5 px de hauteur,
  le cadre n'est pas dessiné ; le contenu reste à sa place sur l'écran, le cadre le découvre sans le déplacer.

*Touché : `coque/Barre/CadrePopovers.qml`, `forme.js`, bible (chapitre 6, composants).*


### D112 · Le ressort `overlay` passe à 1, 600, 50 ; la table `[popover]`

2026-11-04. **`[transitions.overlay]` de `motion.toml` passe à `mass = 1.00`, `stiffness = 600`, `dampening = 50`, le
réglage que JuneI a validé dans l'essai sous le nom `reveal`.** Une nouvelle table `[popover]` porte
`icon_travel_px = 3`, `rest_threshold_px = 0.5` et `passage_content_at = 0.65` ; `dunei_motion/checks.py` les exige et
les borne, et le golden suit.

- **Raison.** Un popover est une surface de couche 3 : il relève d'`overlay`, non de `reveal`, qui sert à l'apparition
  d'éléments dans le flux. Le premier réglage d'`overlay` paraissait lent, surtout en fin de mouvement ; le réglage
  plus rapide est « parfait » selon JuneI.
- **Calques de Hyprland.** Le changement vaut aussi pour les éléments que Hyprland anime au ressort `overlay`
  (`layersIn`, `layersOut`, `fadeLayersIn`, `fadeLayersOut`, `specialWorkspace*`). Il est validé à l'écran, calques de
  Hyprland compris (lanceur, menus), le 2026-11-04. Aucun rattachement à une autre transition n'a donc été nécessaire ;
  le vocabulaire reste de sept transitions.
- **Le seuil de repos.** `rest_threshold_px` est l'écart sous lequel un bord se pose, ce qui supprime la fin de
  mouvement qui rampe ; il vit dans la table parce que ce n'est pas un réglage de ressort.
- **Aucune valeur dans le QML.** L'icône, le cadre et le passage lisent `Theme.motion.popover`.

*Touché : `motion.toml`, `dunei_motion/checks.py`, `generated/motion.json` et cibles (par `make motion`), tests
(mouvement, golden), bible (chapitre 6).*


### D113 · Contenu construit une fois au démarrage, remis à neuf par `reinitialiser()`

2026-11-04. **Le contenu de chaque popover est construit de façon asynchrone au démarrage de la coque, une fois pour
toutes, et reste fixe sur l'écran. Chaque contenu offre sur sa racine `fonduContenu`, `fonduDisque` et
`reinitialiser()` ; la fermeture le remet dans l'état d'un popover neuf quand il ne se voit plus.**

- **Raison.** Un contenu créé à l'ouverture retarde la première image : c'est ce qui causait les images de 70 à 117 ms
  (D110). Un contenu invisible ne consomme rien et aucun balayage ni recherche ne tourne popover fermé. Ce que faisait
  la destruction (rien de déplié, aucun champ rempli, défilement en haut) reste vrai par `reinitialiser()`, y compris
  `ChampSecret.revele` remis à faux.
- **Une connexion n'est jamais annulée en silence.** `reinitialiser()` ne coupe pas une connexion en cours.
- **Échec après la fermeture.** Un échec de connexion qui survient après la fermeture reste affiché à la réouverture
  (ligne dépliée, erreur) : l'échec est une information utile. Arbitrage du plan, soumis à la recette et non contesté ; s'il
  gêne, le popover sera remis plus « neuf » qu'avant.
- **Un contenu fermé ne reçoit aucun clic**, même pendant son fondu : un bouclier les arrête, car désactiver le contenu
  (`enabled`) changerait la couleur de sa bascule sous les yeux.
- **Ouverture avant la fin de la construction.** Elle attend le contenu.

*Touché : `coque/Barre/CadrePopovers.qml`, `coque/Reseau/PopoverReseau.qml`, `coque/Bluetooth/PopoverBluetooth.qml`.*


### D114 · Règles du passage d'un popover à l'autre

2026-11-04. **Cliquer sur une autre icône, popover ouvert, ne referme pas le cadre : il va directement à la forme du
nouveau popover, au ressort `in`.**

- L'icône quittée remonte et la choisie descend en même temps, au mouvement normal.
- L'ancien contenu s'efface tout de suite ; le nouveau attend que le cadre ait fait 65 % de son trajet
  (`motion.popover.passage_content_at`), puis apparaît. Sans trajet réel, il apparaît aussitôt.
- **Le disque de la bascule d'en-tête n'est jamais éteint.** L'ancien reste plein jusqu'à ce que le nouveau, posé
  au-dessus, l'ait entièrement recouvert : le glyphe passe en fondu enchaîné. Raison de JuneI : « C'est bien mieux
  pour aider l'œil ». Une bascule de couleur différente (radio coupée) passe en fondu de la même façon.
- **Aller-retour A, B, A.** Le disque est tenu pendant l'aller-retour et pendant une fermeture en plein passage ; une
  troisième icône en plein passage repart de la forme courante, sans file d'attente.
- Validé par JuneI avec de vrais gestes sur la version propre en mouvement normal : ouverture, passage, clic à
  l'extérieur, Échap, départ de la souris, mot de passe.

*Touché : `coque/Barre/CadrePopovers.qml`, `forme.js` (`contenuPermis`, `opaciteDisque`).*


### D115 · Mouvement réduit : une préférence, `Ressort.nature`, fondu du cadre

2026-11-04. **Le mouvement réduit tient dans une préférence unique, `mouvement.json` (`{"reduit": bool}`), désactivée par
défaut, lue à chaud par la coque (`Theme.mouvementReduit`) et par Hyprland (`modules.motion.apply(reduced)`, D18).** La
commande `dunei-mouvement` la change, sur le modèle de `dunei-theme` ; l'interface viendra avec les paramètres.

- **`Ressort.nature`.** Un ressort déclare ce qu'il anime : `deplacement` (par défaut) se pose sur sa cible en mouvement
  réduit ; `fondu` suit le ressort `reduced` de `motion.json`, tiré de `rules.reduced_fade_ms` (100 ms). Les couleurs
  d'état restent animées, car la bible conserve un fondu court. Sont concernés `Ressort`, `Bureaux`, la presqu'île, les
  lignes animées des popovers, l'icône de la barre et `Activite`.
- **Popover en réduit.** Le cadre paraît à sa forme finale et s'efface ou apparaît par un fondu de 100 ms, flou coupé
  pendant ce temps : c'est la seule exception à D111. L'icône ne descend pas. Au passage, le cadre se pose à la
  nouvelle forme, les contenus se croisent en fondu court et le disque garde sa règle (D114).
- **Raison de la préférence unique.** Deux sources (coque et Hyprland) se contrediraient ; une seule, lue par les deux,
  ne le peut pas.
- **Statut.** Le code est écrit et testé ; la recette à l'écran est validée par JuneI le 2026-11-04.

*Touché : `coque/Theme/Ressort.qml`, `Theme.qml`, `config/bin/dunei-mouvement`, `coque/Barre/*`, `coque/Presquile/Bureaux.qml`,
`coque/Composants/Activite.qml`, carnet.*


### D116 · Fluidité : mesures finales, `scannerEnabled` écarté, budget non tenu à la lettre

2026-11-04. **Le mouvement des popovers a été mesuré par la coque sur `caladan` : sur 37 mouvements et 906 images (10
cycles), la première image suit le clic de 34 ms au plus, et 5 images dépassent 33 ms (34, 34, 34, 39 et 87 ms).** Le
blocage de la fermeture du popover Wi-Fi a disparu. Le budget de la conception (aucune image au-delà de 33 ms) n'est
donc pas tenu à la lettre ; l'écart, soumis à JuneI à la recette, est accepté.

- **`scannerEnabled` écarté.** L'écriture de `scannerEnabled` était soupçonnée du blocage de 62 à 82 ms. Mesurée sur
  cette machine, elle prend de 2 à 15 ms, contre une demi-seconde dans l'ancienne note d'`EtatReseau.qml`. La mesure
  contredit la note : les commentaires d'`EtatReseau.qml` et de `PanneauReseau.qml` sont corrigés et disent que la
  mesure vient de `caladan` seulement. La garde « n'écrire que si la valeur diffère » est conservée.
- **Cause du blocage trouvé.** Une boucle de liaison sur `reste`, dans `CadrePopovers`, en fin de passage ; corrigée
  (commit « suppression de la boucle de liaison en fin de passage »).
- **Les cinq images au-delà de 33 ms.** Cause non identifiée, rare (5 sur 906) ; elles ne bloquent pas la fusion,
  conformément à la conception (cause hors de portée mesurée et consignée), à condition que JuneI n'y voie pas de
  gêne. Si une saccade occasionnelle se voit, elle est à reprendre ; l'image de 87 ms est la seule vraiment longue.
- **Limite de la mesure.** Série relevée sur une seule machine, écran calme, après deux séries invalides écartées.

*Touché : `coque/Reseau/EtatReseau.qml` et `PanneauReseau.qml` (commentaires seulement), journal.*


### D117 · Pas de lien entre les animations et le profil d'énergie dans ce lot

2026-11-04. **Les animations ne dépendent pas du profil d'énergie (décision de JuneI).** Couper les animations
décoratives longues en `power-saver` reste une idée, gardée pour L2-13 (indicateur d'énergie et son popover).

- **Raison.** Les mouvements d'un popover sont courts et ne coûtent rien au repos (D109, D113) ; un second réglage
  croisé avec le mouvement réduit (D115) compliquerait la règle de la préférence unique pour un gain non mesuré.

*Touché : journal.*

### D118 · Le cadre du popover réseau attend le retour de la liste Wi-Fi, 30 ms

2026-11-04. **À l'ouverture du popover réseau, le cadre attend `motion.delays.liste` (30 ms) avant de se déployer, et les
réseaux revenus pendant cette attente paraissent d'emblée.** L'icône réagit aussitôt : seule la forme attend. Le contrat
est générique : un contenu hébergé peut exposer `pretAMontrer`, que `CadrePopovers` lit ; sans cette propriété, il est
prêt tout de suite. Défaut signalé par JuneI à la recette de L2-06.

- **Raison.** Du Bluetooth (319 px) au Wi-Fi (381 px), le cadre raccourcissait puis s'allongeait. Comme le contenu reste
  construit (D113) et que la liste se vide à l'arrêt du balayage, le panneau Wi-Fi fermé ne mesurait que 189 px ; ses
  lignes revenaient ensuite en s'ouvrant, et sa hauteur montait en environ 300 ms.
- **Pourquoi une attente fixe.** Sur `caladan`, les réseaux reviennent un par un, en 12 ms environ après l'ouverture, et
  le réseau joint ne quitte jamais la liste : attendre le premier réseau revenait à ne pas attendre. Une attente fixe
  évite aussi de distinguer le cas d'une liste vide. Un réseau arrivé plus tard entre en s'ouvrant, et le cadre le suit.
- **Écartés.** Garder le balayage actif popover fermé consommerait de la batterie et de la radio. Mémoriser l'ancienne
  hauteur montrerait un cadre vide pendant le retour des lignes.
- **Mesure.** Trois passages du Bluetooth au Wi-Fi : la hauteur visée passe directement de 319 à 413 px, sans étape
  intermédiaire, et la forme part 38 à 58 ms après l'ouverture. Le budget de 50 ms (fiche, objectif 8) est donc dépassé
  ponctuellement, pour ce seul popover ; cet écart, soumis à la recette, est accepté.
- **Autre défaut corrigé.** `Qt.callLater(panneau.retirer, cle)` fusionnait les appels d'une même fonction : de plusieurs
  lignes sorties ensemble, une seule quittait le modèle, les autres restaient cachées puis revenaient en s'animant. Le
  popover Bluetooth avait le même défaut. Chaque appel passe maintenant par une fonction propre.

*Touché : `motion.toml`, `dunei_motion/checks.py`, `generated/motion.json`, golden, `coque/Barre/CadrePopovers.qml`,
`coque/Reseau/PopoverReseau.qml`, `coque/Bluetooth/PopoverBluetooth.qml`, coques d'essai, tests, fiche de conception.*

### D119 · Codex entre dans l'atelier par le paquet `extra` et des instructions globales

2026-11-04. **Codex s'installe par le paquet `openai-codex` du dépôt `extra`, déclaré dans `paquets.toml`, et reçoit ses
règles par `~/.codex/AGENTS.md`, relié depuis `codex/AGENTS.md` de `dunei-atelier`.** Il sert à d'autres sujets que DuneI.

- **Raison.** Un agent qui lance `pacman -S` crée un paquet que `make paquets` signale ou propose de retirer. Codex charge
  ses instructions globales dans tous les dossiers, même ceux auxquels il n'a pas accordé sa confiance : c'est le seul
  endroit qui le couvre partout.
- **Règle d'installation.** Une dépendance va d'abord dans le projet. Si elle doit aller sur le système, Codex s'arrête et
  propose une ligne pour `paquets.toml`, avec sa raison ; JuneI décide. `~/DuneI` et `~/dunei-atelier` sont en lecture
  seule pour lui, sauf demande explicite.
- **Écartés.** Le script officiel échappe à `paquets.toml` sans rien apporter : le paquet (0.166.0) est plus récent que la
  dernière version indexée par la documentation (0.165.0). Relier `config.toml` mêlerait à l'atelier les dossiers de
  confiance que Codex y écrit lui-même ; `auth.json` reste de toute façon hors de l'atelier.
- **rtk.** Le crochet `rtk hook codex` est posé par `codex/hooks.json`, relié comme les instructions, et la consigne de
  lecture des sorties entre directement dans `codex/AGENTS.md`. `rtk init --codex` n'est pas lancé : il écrirait à travers
  le lien une référence en chemin absolu, propre à la machine. Codex exige en plus que JuneI approuve le crochet une fois ;
  cette approbation reste locale à la machine et se refait après une réinstallation.

*Touché : `paquets.toml`, `atelier.toml`, `tests/test_atelier.py`, `dunei-atelier` (`codex/AGENTS.md`, `codex/hooks.json`, README), backlog,
carnet, notes de direction.*

## 2026-11-05 — Veille déclenchée par deux appuis fantômes

### D120 · La fenêtre du double appui du bouton marche passe de 1 s à 0,4 s

2026-11-05. **Le second appui ne met en veille que s'il suit le premier de 0,4 s au plus.** Le reste de D106 ne change
pas. Défaut signalé par JuneI : veille non voulue à 14:08:13, 36 s après une reprise.

- **Raison.** Le journal montre cinq appuis en 19 s après cette reprise, dont les deux derniers à 0,501 s d'écart. Le même
  motif a produit les veilles non voulues du 2026-11-03 à 20:50:07 (0,751 s) et du 2026-11-04 à 21:10:25 (0,752 s). D106
  avait conclu à une fenêtre d'une seconde sur des fantômes relevés à 2 s d'écart au moins : ils peuvent en réalité se
  suivre de plus près.
- **Mesure.** Depuis le 2026-10-19, sur 43 écarts de moins de 30 s, 19 tombent à 12 ms près sur un multiple d'environ
  0,25 s, contre 4 attendus par hasard. Ce rythme désigne une scrutation du contrôleur embarqué, hypothèse que rien ne
  confirme directement. Sous 1 s, les écarts se répartissent en deux familles : 0,230, 0,279, 0,328, 0,329 et 0,330 s,
  hors du pas, attribués aux doubles appuis volontaires ; 0,501, 0,751, 0,751 et 0,752 s, sur le pas, attribués aux
  fantômes.
- **Veille de 13:51:49.** Elle n'est pas en cause : c'est le palier de 900 s sur batterie, cohérent avec le verrouillage
  à 300 s de 13:41:49.
- **Limite.** Deux fantômes à un seul pas (0,25 s) tromperaient encore le script, sans qu'aucun critère de temps les
  sépare d'un geste volontaire. Ce cas n'a jamais été observé sur les 19 écarts du pas, dont le plus petit vaut deux pas.
- **Écartés.** SUPER + bouton marche, immunisé contre les fantômes, mais qui prend deux mains : gardé en réserve si le
  défaut revient. Une garde après le réveil : D106 a relevé des fantômes à plus de 6 min. Exiger un silence avant le
  premier appui : un double appui volontaire a suivi un autre appui de 2 s le 2026-11-03 à 13:55.
- **Recette.** JuneI a validé à l'écran le 2026-11-05 : l'appui de 0,281 s met en veille, et une paire à 0,480 s reste
  sans effet. Si des doubles appuis volontaires échouent à l'usage, la fenêtre se relève sans dépasser 0,5 s.
- **BIOS.** `caladan` est en 1.25 (2022), EC 1.22. Une recherche n'a trouvé aucun correctif documenté de ce symptôme, sur
  des journaux de versions lus en partie seulement ; la mise à jour devient L1-27.

*Touché : `config/hypr/scripts/dunei-bouton-marche`, `tests/test_energie_scripts.py`, carnet (§ Énergie — L1-09), backlog
(L1-09, L1-27), notes de direction.*

## 2026-11-06 — Fond d'écran (L2-27)

### D121 · Le fond d'écran est un calque de la coque, sans démon

2026-11-06. **L'image du bureau est affichée par un module `Fond` de la coque Quickshell, dans une `PanelWindow` par écran
au niveau `Background`, et choisie par la commande `dunei-fond`.** Le démon que L2-27 prévoyait de déclarer dans
`session.toml` n'existe pas. C'est le choix de JuneI, à qui awww a été présenté.

- **Raison.** L'harmonie entre DuneI et le fond d'écran compte pour JuneI, et le geste de changement doit être animé
  avec le vocabulaire de la bible. Le calque emploie le `Ressort` de la coque, publie le fond réellement affiché et ne
  demande aucun paquet ni aucune ligne dans la session.
- **Conséquence acceptée.** Si la coque tombe, l'aplat `surface-base` du compositeur reparaît jusqu'à sa relance.
- **Transition.** La nouvelle image part du bas de l'écran et monte jusqu'à couvrir l'ancienne, qui ne bouge pas. Le
  ressort est `spectacle`, réglage `out`, retenu par JuneI à l'écran parmi trois durées ; aucun jeton de mouvement n'est
  créé. L'interruption pendant une montée relève de D123. Au démarrage de la coque, l'image se pose d'un coup, grâce à la règle de calque `no_anim` générée pour `dunei-fond`, et à
  `Theme.bureauLu`, sans lequel la lecture asynchrone de `bureau.json` déclencherait une montée.
- **Mouvement réduit.** Deux ressorts séparés : `montee` pour le déplacement, et `apparition`, qui déclare
  `nature: "fondu"`, pour l'opacité. Un fondu ne pilote jamais une position.
- **Netteté.** L'échelle de décodage se lit sur la fenêtre, `QsWindow.devicePixelRatio`, et non sur l'écran, conformément
  à D82 : sur `caladan`, la fenêtre annonce 1,25 et `ShellScreen.devicePixelRatio` annonce 2, ce qui décoderait l'image
  bien trop grande.
- **Chemins.** L'URL de l'image encode chaque composant du chemin par `encodeURIComponent` : `encodeURI` laisserait `#`
  et `?`, valides dans un nom de fichier, couper l'URL.
- **Mesures sur `caladan`.** Mémoire PSS de la coque : 267 Mo sur l'aplat juste après une relance, 309 Mo avec une image
  (+42 Mo), à comparer à 381 Mo pour une coque en service depuis longtemps avant la relance, dont l'origine n'a pas été
  recherchée. Processeur au repos, une fois l'image posée : 1 puis 2 tics sur 10 s, contre 6 tics sur 10 s sur l'aplat ;
  le calque n'ajoute donc aucun coût mesurable au repos.
- **Recette.** JuneI a validé à l'écran le 2026-11-06 : montée, bascule du texte de la barre, pose sans animation après
  une relance de la coque, verre vivant sur l'image, réveil de veille et reprise après réouverture de session. Claude a
  essayé le mouvement réduit : sur six captures rapprochées, l'image ne se déplace pas, mais aucune ne montre un état
  intermédiaire du fondu, qui reste prouvé par `test_mouvement_reduit` avec des ressorts ralentis. L'écran externe n'a pas
  été éprouvé, faute d'écran branché.
- **Écarté.** awww, présenté à JuneI, qui a préféré le calque ; aucun autre démon n'a été retenu à l'essai.

*Touché : `coque/Fond/`, `coque/shell.qml`, `coque/Theme/`, `config/bin/dunei-fond`, `tokens.toml`, émetteurs Quickshell et
Hyprland, `deploy.py`, tests, fiche et plan du 2026-11-06, bible (chapitre 2, annexe E), backlog (L2-27, L2-60 à L2-62),
carnet, notes de direction.*

### D122 · Le fond publié se calcule sur la bande de la barre, et se publie à l'arrivée (écart à D90)

2026-11-06. **`fond` est la couleur moyenne de la bande de 28 px logiques que la barre recouvre, après le recadrage de
l'image à l'écran actif, et non la moyenne de toute l'image comme le prévoyait D90.** Une image sombre à ciel clair aurait
sinon donné un texte clair sur un fond clair. Le seuil et les deux jeux de texte de `Theme.bureauClair` ne changent pas.

- **Moment.** Le calque publie le fond réellement affiché, `Theme.fondPublie`, à la fin de la montée : le texte reste
  ainsi lisible sur l'ancienne image pendant le vol. Une coque d'essai sans module `Fond` continue de lire le fichier.
- **Hors session.** Si `hyprctl monitors -j` échoue, la commande prend le haut de l'image sans recadrage, dans la même
  proportion. `bureau.json` ne porte qu'un `fond` pour tous les écrans, et rien n'est recalculé au branchement d'un écran.
- **Contrat.** `bureau.json` reste la seule source de vérité et gagne la clé `image` avec l'origine `fond`. Cette clé est
  lue par `data.image` et reste absente de `keys` : les clés de `keys` sont obligatoires, et un fichier sans image
  resterait sinon rejeté alors qu'il est valide.
- **Écart relevé, non corrigé.** La bande vaut la hauteur réelle de la barre, 28 px (D89), portée par le jeton
  `bureau.bande`. Le jeton `systemBarHeight` vaut toujours 32 : L2-62.

*Touché : `config/bin/dunei-fond`, `coque/Theme/Theme.qml`, `coque/Fond/Affichage.qml`, `tokens.toml`, fiche du
2026-11-06, bible (annexe E), backlog (L2-62).*

### D123 · La montée est interruptible, et `dunei-fond` n'accepte que ce que la coque affiche

2026-11-07, après la relecture finale. JuneI a tranché les deux points qu'elle soulevait.

**La montée s'interrompt.** La fiche v0.2 laissait une demande attendre la fin du vol, ce que contredit la bible,
chapitre 6 : « Toute animation est interruptible […] Jamais de file d'attente. » Une exception écrite lui a été proposée, et
JuneI a préféré se conformer à la bible.

- **Comportement.** L'image demandée pendant une montée décode dans une couche cachée, puis monte du bas de l'écran
  par-dessus celle qui vole, qui finit sa course dessous. Rien ne disparaît ni ne coupe, y compris pour revenir à l'image
  en place. Chaque couche porte ses propres ressorts ; à son atterrissage, celles qu'elle recouvre se vident, et son
  image et son fond sont publiés. `--aucun` vide tout d'un coup. Une demande illisible laisse la montée aller à son
  terme.
- **Limites.** Deux images au plus volent à la fois : une troisième, prête, attend que la plus ancienne ait atterri. Seule
  la dernière demande compte : elle remplace celle qui décodait, sans file d'attente.
- **Premier essai, écarté à l'écran.** Remplacer à la même hauteur l'image qui monte : le décodage de la suivante prend
  plusieurs centaines de millisecondes, si bien que le remplacement tombait en fin de course, et un retour à l'image en
  place faisait disparaître la montée d'un coup. JuneI l'a vu le 2026-11-07 et a choisi la montée par-dessus, qu'il a
  validée à l'écran le même jour.

**Les formats sont déclarés.** Pillow lit des formats que Qt n'affiche pas : `dunei-fond x.webp` annonçait un succès, la
coque gardait l'ancienne image, et celle-ci était perdue à la relance. `qt6-imageformats` entre dans `paquets.toml`, ce qui
ajoute le WebP et le TIFF, et `dunei-fond` limite Pillow à JPEG, PNG, GIF, BMP, WebP et TIFF ; le reste donne le code 2.
AVIF reste refusé : ce paquet ne le fournit pas.

*Touché : `coque/Fond/Affichage.qml`, `config/bin/dunei-fond`, `paquets.toml`, tests, fiche v0.4, bible (annexe E), carnet,
backlog.*

### D124 · La presqu'île change de module en trois temps qui se chevauchent

2026-11-07, avec la galerie de fonds (L2-60), première part réalisée de L2-48. **Quand un module en remplace un autre
dans la presqu'île, l'ancien contenu s'efface en fondu, la forme s'étire vers la taille du nouveau, puis le nouveau
apparaît en fondu.** La séquence vit dans `coque/Presquile/Scene.qml` et vaut pour tout module à venir (musique,
minuteur…) : la presqu'île ne sait toujours rien de son contenu (D98).

- **Sortie.** L'ancien contenu s'efface par un ressort `reveal` de nature `fondu`. Dès que son opacité passe sous le
  jeton `presquile.sortie` (0,50), il est cédé à un conteneur de départ, découpé à la forme, où il finit son fondu
  pendant que la forme s'étire déjà : il reste centré et ne déborde pas de l'encoche qui change de taille.
- **Raison du chevauchement.** La première version attendait que l'ancien contenu ait entièrement disparu avant
  d'étirer la forme. À la recette, JuneI a trouvé l'ouverture trop lente : il fallait attendre la disparition des points
  des bureaux. Le seuil est un jeton pour rester réglable à l'écran.
- **Reprise de vitesse.** À la cession, le ressort de départ reprend l'opacité **et la vitesse** de l'ancien, par la
  nouvelle fonction `Ressort.reprendre(x, v)` : poser seulement la valeur faisait repartir la vitesse de zéro, et le fondu
  marquait un palier à mi-opacité.
- **Étirement.** Les ressorts de largeur et de hauteur, `window` de nature `deplacement`, prennent la taille du nouveau
  module, que celui-ci peut connaître en retard (la galerie lit son dossier de façon asynchrone) : les écarts de
  référence suivent la cible.
- **Entrée.** Le nouveau contenu apparaît en fondu quand les ressorts de taille n'ont plus à parcourir que la part
  `presquile.entree` (0,10) de leur écart : la forme est presque posée, le contenu ne naît pas dans une forme qui bouge
  encore beaucoup.
- **Interruption.** Un changement demandé en cours de séquence repart de l'état courant, sans saut (règle de la bible,
  chapitre 6, appliquée comme en D123). Un seul ancien contenu part à la fois : tant que le conteneur de départ est
  occupé, une nouvelle sortie attend sous le seuil qu'il se libère, si bien qu'aucun contenu ne reste orphelin.
- **Premier montage et mouvement réduit.** Au démarrage, le module se pose sans animation. En mouvement réduit, la taille
  se pose et seuls les deux fondus restent.

*Touché : `coque/Presquile/Scene.qml`, `coque/Presquile/Presquile.qml`, `coque/Theme/Ressort.qml`, `tokens.toml`
(`presquile.entree`, `presquile.sortie`), essai et tests de la presqu'île, fiche et plan du 2026-11-07, bible (chapitre 6,
annexe E).*

### D125 · La surface de la presqu'île couvre toute la largeur, et sa hauteur ne change pas pendant un mouvement

*Remplacée en partie par D132 : la largeur pleine reste, mais la hauteur ne monte plus « à la plus grande taille visée » au départ d'un mouvement ; elle est constante, égale à la hauteur du plus grand module.*

2026-11-07, à la première recette de la galerie. **La fenêtre de calque de la presqu'île est ancrée en haut, à gauche et à
droite : elle couvre toute la largeur de l'écran, et l'encoche se centre dedans. Sa hauteur monte d'un coup à la plus
grande taille visée, reste fixe pendant le mouvement, et ne redescend qu'à l'arrêt du ressort.**

- **Raison.** La surface suivait la taille animée de l'encoche. À l'ouverture, elle s'élargissait d'un coup et l'encoche
  se recentrait une image avant que Hyprland ne recentre la surface : JuneI voyait la forme décalée à gauche, puis
  grandir. À la rétractation, elle changeait de taille à chaque image, et chaque image attendait l'aller-retour de
  configuration avec le compositeur : la rétractation était saccadée.
- **Clics et flou.** Le masque de saisie suit toujours le seul corps de l'encoche : le reste de la surface est
  transparent et laisse passer les clics vers la barre et les fenêtres. JuneI l'a vérifié à l'écran.
- **Dépassement.** Le léger dépassement du ressort `window` (moins d'un pixel) n'agrandit pas la surface : il déborde
  dans la marge réservée à l'ombre.

*Touché : `coque/Presquile/Presquile.qml`, `coque/Presquile/Scene.qml`, tests de la presqu'île.*

### D126 · La galerie de fonds est un module de presqu'île, ouvert par IPC

2026-11-07 (L2-60). **SUPER + W ouvre, dans la presqu'île de l'écran actif, le module `coque/Galerie/Galerie.qml`, qui
montre `~/Documents/Images/Wallpapers` en bande de vignettes ; Entrée ou un clic appliquent l'image par `dunei-fond`.**
Le module suit le contrat de D98 ; `coque/Galerie/Ouvreuse.qml`, unique dans `shell.qml`, choisit la presqu'île, gère
l'exclusivité avec les popovers de la barre (D108) et applique le choix. Les décisions de JuneI prises sur maquettes
sont dans la fiche du 2026-11-07.

- **Raccourci par IPC plutôt que `GlobalShortcut`.** L'ouvreuse porte un `IpcHandler` de cible `galerie`, avec
  `basculer()` ; la ligne `SUPER + W` de `config/hypr/donnees/raccourcis.lua` lance
  `qs ipc -c dunei call galerie basculer` (environ 33 ms par appel). `GlobalShortcut` a été écarté : le protocole fait
  planter le second client qui enregistre le même raccourci, ce qui arriverait avec les coques d'essai, et le wiki de
  Hyprland le dit lié à XDPH.
- **`-c dunei`, écart à la fiche.** La fiche prévoyait `qs ipc call galerie basculer`. Sans `-c dunei`, `qs` cherche la
  configuration `default` et échoue, puisque la coque tourne sous `qs -n -c dunei` (`dunei-coque.service`).
- **Relief de la sélection.** La vignette sélectionnée grandit à 1,06 ; les autres portent un voile `surface-base`
  d'opacité 0,30, et aucune couleur n'est recalculée. Échelle et voile suivent un ressort `state`.
- **Vignettes.** Une `Image` asynchrone sans cache, décodée à la taille affichée multipliée par l'échelle de la fenêtre
  (D82, D121), recadrée au centre, rotation EXIF appliquée. Aucun cache de miniatures sur disque : les mesures de la
  fiche (« Les vignettes ») en décident avec JuneI.
- **Mesures, 2026-11-07, sur une coque d'essai (plateforme offscreen).** Sur le dossier réel (4 images, 9 Mo), les trois
  vignettes centrales sont décodées environ 275 à 290 ms après la commande, au début du fondu d'entrée. Sur trente
  images lourdes générées (JPEG 6000 × 4000 et PNG 3840 × 2160, 467 Mo), elles le sont 830 à 910 ms après la commande,
  bien après la fin de l'étirement : les vignettes paraissent d'abord à l'échelon de la presqu'île. La mémoire PSS de
  la coque d'essai passe de 59 Mo à environ 100 Mo pendant la galerie et ne redescend pas après la fermeture, mais reste
  stable d'une ouverture à l'autre (cinq ouvertures), et aucune galerie ne survit à sa fermeture. Processeur au repos
  après fermeture : 0,2 à 0,3 %. Ces deux constats sont soumis à JuneI avant tout cache de miniatures.

*Touché : `coque/Galerie/`, `coque/shell.qml`, `coque/Presquile/Presquile.qml` (fenêtre exposée au grab),
`config/hypr/donnees/raccourcis.lua`, `tokens.toml` (`[galerie]`), émetteur Quickshell, tests, fiche et plan du
2026-11-07, bible, backlog, carnet, notes de direction.*

### D127 · La bande de la galerie n'est placée que par son ressort

2026-11-07, à la recette de la galerie. **La bande n'est pas une `ListView` : un `Repeater` crée un emplacement léger par
image, placé en `x = index × pas − position du ressort`, dans un `Item` découpé à la largeur visible. Chaque emplacement
ne charge sa vignette, par un `Loader`, qu'à moins d'un pas de la partie visible.**

- **Raison.** La fiche prévoyait une `ListView` centrée par `StrictlyEnforceRange`. Ce mode et le ressort `navigate` se
  seraient disputé `contentX` : il a été abandonné dès la construction au profit d'un `contentX` lié au seul ressort.
  À la recette, la bande sautait vers la droite à la première flèche : au remplissage asynchrone du modèle, la
  `ListView` remettait d'elle-même son `contentX` à l'origine sans que la liaison ne soit réévaluée. Sans vue, rien ne
  peut reprendre la main sur la position, et un essai vérifie que la position réelle suit le ressort à chaque image.
- **Création paresseuse gardée.** Une image lointaine ne coûte qu'un petit `Item` ; le clic est sans effet tant que sa
  vignette n'est pas chargée.
- **`MouseArea` plutôt que les gestionnaires de pointeur.** Clics, molette et mouvement de souris passent par des
  `MouseArea` : `TapHandler` et `WheelHandler` ne recevaient pas les vrais événements envoyés par les essais, si bien
  que le comportement réel n'aurait pas pu être éprouvé automatiquement.

*Touché : `coque/Galerie/Galerie.qml`, essai et tests de la galerie, fiche du 2026-11-07.*

### D128 · La galerie prend le clavier par un `HyprlandFocusGrab`, sans focus exclusif

2026-11-07. **Pendant l'ouverture, un `HyprlandFocusGrab` porte sur la fenêtre de la presqu'île, qui garde
`WlrKeyboardFocus.None` ; sa levée, par un clic en dehors, referme la galerie.** C'est le motif d'`Overlay`.

- **Raison.** La fiche demandait d'éprouver que les flèches arrivent dès l'ouverture, sans clic préalable, avant de
  décider s'il fallait passer la presqu'île en focus exclusif le temps de l'ouverture. JuneI l'a constaté à l'écran le
  2026-11-07 : les flèches répondent aussitôt. Le focus exclusif n'est donc pas employé.
- **Délai et focus.** Quand la presqu'île entre en phase d'entrée, le module prend le focus et le délai d'abandon de
  deux secondes repart de zéro : tout le délai court une fois la bande visible, et non pendant l'étirement.

*Touché : `coque/Galerie/Ouvreuse.qml`, `coque/Presquile/Presquile.qml`, fiche du 2026-11-07.*

### D129 · Le plein écran se lit sur l'espace de travail, l'écran actif par son nom

2026-11-07. **SUPER + W ne fait rien quand `Hyprland.focusedMonitor.activeWorkspace.hasFullscreen` est vrai, et l'écran
actif est l'écran de Quickshell dont le nom vaut `Hyprland.focusedMonitor.name`.**

- **Plein écran.** `HyprlandWorkspace.hasFullscreen` existe dans Quickshell 0.3.2, notifié par l'événement `fullscreen`
  de Hyprland, et concorde avec `hyprctl -j workspaces`. Sans lui, la presqu'île, sur la couche `Top`, serait cachée par
  la fenêtre tout en prenant le clavier. Le cas vrai n'a pas été éprouvé sur la machine, faute de pouvoir passer une
  fenêtre de JuneI en plein écran pendant les essais ; l'essai automatique le simule.
- **Écran actif par son nom.** La fiche prévoyait `Hyprland.monitorFor(écran) === Hyprland.focusedMonitor`. Éprouvée dans
  une coque de sonde, cette liaison reste nulle après le remplissage de `focusedMonitor` : elle ne se réévalue pas. La
  comparaison par nom, déjà employée par `Overlay`, se réévalue bien.
- **Écran débranché.** Si la presqu'île de la galerie disparaît pendant l'ouverture, l'ouvreuse revient à l'état fermé.

*Touché : `coque/Galerie/Ouvreuse.qml`, essai et tests de la galerie, fiche du 2026-11-07.*

### D130 · `navigate` devient un ressort posé, d'environ 0,35 s, sans rebond

2026-11-07, décision de JuneI à la recette de la galerie. **`[transitions.navigate]` passe à masse 1, raideur 400,
amortissement 41 : ζ ≈ 1,02, aucun dépassement, établissement à ±1 % en 353 ms au lieu de 186 ms.**

- **Raison.** JuneI trouvait le glissement de la bande trop rapide et brut, et la bascule des bureaux aussi. Il a
  demandé un mouvement « posé, 0,35 s, sans rebond », pour les deux. Parmi les réglages voisins simulés (360/38, 380/40,
  420/42), 400/41 est le plus proche de 0,35 s avec une marge d'amortissement. JuneI l'a validé à l'écran : « top, on
  le garde ».
- **Portée.** Le même ressort sert au glissement de la galerie et aux éléments `workspacesIn` et `workspacesOut` de
  Hyprland, dont la courbe est identique puisque la masse vaut 1. Il reste symétrique (bible, chapitre 6).

*Touché : `motion.toml`, fichiers générés du mouvement, tests et instantanés du mouvement, bible (chapitre 6).*

### D131 · Valider met le choix en valeur avant de refermer

2026-11-07, décision de JuneI à la recette de la galerie. **À la validation, les vignettes non choisies s'effacent en
fondu, la choisie reste seule `galerie.tenue` millisecondes (200), puis la presqu'île se rétracte. La montée du fond
part dès la validation.**

- **Raison.** La première version refermait aussitôt : JuneI trouvait la validation sans mise en valeur. Il a choisi
  « les autres s'effacent », la choisie restant environ 0,2 s pendant la montée, puis la rétractation.
- **Déroulé.** La galerie émet `choisi(chemin)` dès la validation, sur lequel l'ouvreuse appelle `dunei-fond`, puis
  `fini(chemin)` après l'effacement (`reveal` sortant, environ 200 ms) et la tenue, sur lequel elle referme : environ
  0,4 s entre le clic et le début de la rétractation. Pendant ce temps, touches, molette et clics sont sans effet. Un
  clic sur une vignette entière voisine lui donne le relief sur place, sans faire glisser la bande, pour ne pas ajouter
  de mouvement pendant la tenue. Un abandon referme aussitôt, sans effacement ni tenue.
- **Mouvement réduit.** Le relief se pose, l'effacement reste un fondu.

*Touché : `coque/Galerie/Galerie.qml`, `coque/Galerie/Ouvreuse.qml`, `tokens.toml` (`galerie.tenue`), émetteur
Quickshell, essai et tests de la galerie, fiche du 2026-11-07.*

### D132 · La surface de la presqu'île a une hauteur constante, la hauteur du plus grand module (remplace D125 pour la hauteur)

2026-11-07, à la quatrième recette de la galerie. **La fenêtre de calque de la presqu'île ne change plus jamais de
taille : sa hauteur est un plancher, l'entrée `reserve` de la scène, égal à la hauteur du plus grand module connu
(aujourd'hui la galerie : 118 px, soit 138 px logiques avec la marge d'ombre). Elle ne monte plus au départ d'un
mouvement et ne redescend plus à son arrêt.** La largeur pleine de D125 est conservée.

- **Raison.** D125 faisait monter la surface au départ d'un mouvement et la rabaissait à l'arrêt du ressort de
  hauteur. JuneI a relevé deux défauts, qui ont une seule cause : le changement de taille de la surface de calque.
  Quickshell envoie `set_size` au polissage d'une image, avant que Qt n'ait un tampon de la nouvelle taille, et
  Hyprland 0.57 étire le tampon courant dans la boîte de la couche. À la fermeture, le tampon de 138 px est écrasé dans
  48 px pendant une image, la boîte repasse à 138 px pendant deux images, puis à 48 : l'encoche s'écrase et se redresse,
  environ 0,5 s après la fermeture (rebond relevé par `hyprctl -j layers` et `WAYLAND_DEBUG`). À la première ouverture,
  le même agrandissement alloue pour la première fois de nouveaux tampons et coûtait 48 ms, dont 42 ms sans image. Les
  hypothèses d'un dépassement du ressort et d'un mouvement qui repartirait ont été mesurées et écartées.
- **Mesure de la réserve.** Le préchauffage de l'ouvreuse (D133) relève la hauteur de la galerie sans dossier, dès que
  `Theme` est prêt, puis à chaque rechargement des jetons, et la publie dans `hauteurModule` ; `shell.qml` la passe à
  chaque presqu'île (`reserve`). Aucune valeur de design n'est ajoutée : la hauteur vient de la galerie elle-même.
  Un module futur plus haut devra élever la réserve ou fournir sa mesure (le plus grand l'emporte).
- **Demande d'image.** Quickshell n'envoie une nouvelle taille qu'au polissage d'une image, et une surface au repos
  n'en rend aucune : la presqu'île demande une image à sa fenêtre à chaque changement de hauteur, pour que la
  première taille, ou une réserve rechargée, parte aussitôt.
- **Coût.** Hors de l'encoche, la surface est transparente et ne floute rien de visible (`ignore_alpha`) ; le masque de
  saisie reste le corps de l'encoche, les clics traversent. Le flou porte sur une boîte de 1920 × 172 px physiques au
  lieu de 1920 × 60, soit environ 9 % de l'écran de plus, payé seulement quand la région est endommagée : jugé négligeable,
  non mesuré côté processeur graphique.
- **Résultat mesuré.** Deux `set_size(0, 138)` en tout, à la création ; aucun pendant les ouvertures et fermetures ;
  la couche mesure 1536 × 138 sur tous les relevés ; plus aucune image ni échange de plus de 20 ms à la fermeture
  (contre 33 et 51 ms) ; première et deuxième ouvertures identiques à la milliseconde près. JuneI l'a validé à l'écran :
  première ouverture fluide, plus de rebond.

*Touché : `coque/Presquile/Scene.qml` (`reserve`, `tenir`), `coque/Presquile/Presquile.qml`, `coque/Galerie/Ouvreuse.qml`
(`hauteurModule`), `coque/shell.qml`, essai de la galerie, `tests/test_galerie.py` (`test_surface_constante`),
`tests/test_presquile.py` (`test_reserve_de_la_coque`), fiche du 2026-11-07.*

### D133 · La galerie est préchauffée au démarrage, l'ancien contenu garde sa hauteur pendant sa sortie

2026-11-07, à la recette de la première ouverture. **Au démarrage de la coque, l'ouvreuse crée une galerie sans dossier
hors de toute fenêtre et la détruit aussitôt. Au début de sa sortie, l'ancien contenu d'une presqu'île perd sa liaison de
centrage vertical et garde sa position jusqu'à sa destruction. À la fermeture, la galerie sortante s'efface donc sur
place, la forme qui se rétracte la découpant par le bas.**

- **Raison du préchauffage.** La première instance du composant `Galerie` paie la préparation de ses types dans l'image
  même de la cession : 16 à 19 ms contre 1 à 2 ms ensuite, une image entière perdue au moment où l'étirement démarre.
  Le décodage des vignettes, asynchrone, et la compilation du fichier, faite au chargement, ne sont pas en cause. Le
  coût passe au démarrage (17 à 18 ms, une fois, sans animation en cours) ; rien ne reste vivant. Préchauffer aussi une
  `Vignette` n'a rien apporté de mesurable ; `Component.incubateObject` n'a pas été retenu, la création synchrone au
  démarrage ne gênant rien. Le préchauffage ne couvre que la préparation des types : une coque rechargée à chaud le
  refait, voulu.
- **Raison de la hauteur figée.** L'ancien contenu restait lié au centre vertical de la scène : pendant que la forme
  s'étirait, il descendait de la moitié de l'étirement (45 px) alors qu'il s'effaçait encore, et paraissait remonter
  par rapport au bord bas de la forme. JuneI voyait les points des bureaux « bouger verticalement ». Figée, sa position
  reste à 0,00 px d'écart à chaque image, aux deux ouvertures. Sans risque : un contenu en sortie ne revient jamais, le
  module suivant est toujours une instance neuve.
- **Changement visible à la fermeture.** La galerie sortante ne remonte plus avec la forme ; elle reste en place et la
  forme la découpe par le bas pendant son fondu. JuneI l'a validé à l'écran.
- **Précision sur D124.** Le chevauchement des trois temps est inchangé ; seul le placement vertical de l'ancien contenu
  change.

*Touché : `coque/Galerie/Ouvreuse.qml` (`prechauffer`), `coque/Presquile/Scene.qml` (`changer`), essai de la galerie,
`tests/test_galerie.py` (`test_premiere_ouverture`), fiche du 2026-11-07.*

### D134 · La coque de DuneI n'accepte les pages géantes transparentes que sur demande (`MemoryTHP=madvise`)

2026-11-07, après la galerie. **L'unité `dunei-coque.service` porte `MemoryTHP=madvise` : le noyau ne donne des pages
géantes de 2 Mo à la coque que si elle les demande explicitement (`MADV_HUGEPAGE`), ce que ni Quickshell ni jemalloc ne
font. Le reste du système garde le réglage du noyau.**

- **Constat.** JuneI a remarqué que la coque ne rendait pas la mémoire après la galerie. Sur une coque d'essai, la
  mémoire PSS passait de 66 à 103 Mo et ne redescendait pas ; sur la coque réelle, la PSS atteignait environ 1 Go.
- **Cause établie par la mesure.** Ni objets QML survivants, ni cache de pixmaps, ni allocateur seul : `qs` est lié à
  jemalloc 5.4, qui rend bien au noyau les pages libérées (son bilan interne retombe de 42 à 11 Mio), mais `caladan`
  règle les pages géantes transparentes sur `always`. Le PNG 3840 × 2160 décodé en entier (le greffon PNG de Qt ne décode
  pas à taille réduite) occupe 32 Mio ; la région reste couverte de pages de 2 Mo, ou `khugepaged` la regonfle (avec
  `max_ptes_none` à 511, une seule page de 4 Kio présente sur 512 suffit). Le même mécanisme gonfle le reste de la coque :
  la moitié de la PSS d'une coque d'essai au repos était faite de pages géantes.
- **Pistes écartées.** Purge immédiate de jemalloc et fil de fond : sans effet (+32 Mo retenus). `thp:never` de jemalloc :
  partiel (+19 Mo). `gc()`, le cache de `Image` (déjà `cache: false`) et les variables de la glibc (`qs` n'utilise pas
  son tas) : sans objet.
- **Mesures.** Sur la coque d'essai avec un PNG 4K : retenu +32 Mo par défaut, +2 Mo en madvise ; au repos, 66 Mo
  contre 34 Mo. Sur le dossier réel, +37 contre +7 Mo ; sur trente images lourdes, +33 contre +6 Mo. **Sur la coque réelle
  de JuneI, après redémarrage : 971 Mo de PSS dont 811 Mo en pages géantes, contre 160 Mo et aucune page géante.**
- **`madvise` plutôt que `disable`.** Même gain mesuré (vérifié avec `systemd-run` : 62 Mio de pages géantes sur 64 en
  `inherit`, aucune en `madvise` et en `disable`), et un composant qui demanderait explicitement des pages géantes les
  obtiendrait encore. Il faut systemd 260 ou plus ; `caladan` a la 262.
- **Test.** `tests/test_barre.py` exige la ligne dans l'unité. Le gain lui-même n'a pas de test automatique : il dépend
  du réglage du noyau et n'est pas stable d'une machine à l'autre ; la mesure ci-dessus le prouve.
- **À appliquer.** `make install` (l'unité vient de `config/`), puis `systemctl --user restart dunei-coque.service`.

*Touché : `config/systemd/user/dunei-coque.service`, `tests/test_barre.py`, carnet.*

### D135 · Le gros dossier d'images est accepté tel quel ; le cache de vignettes et les pages géantes du système vont au backlog

2026-11-07, décision de JuneI à la fin de la recette de la galerie. **Sur un gros dossier d'images lourdes (trente
images, 467 Mo), les vignettes centrales arrivent environ 0,6 s après la fin de l'étirement : JuneI l'accepte. Le
cache de miniatures sur disque, qui rendrait l'ouverture instantanée et la mémoire basse, devient L2-63. Passer tout le
système en pages géantes `madvise` devient L2-64, à trancher.**

- **Raison.** Le correctif de D134 a ramené la mémoire à un niveau sans commune mesure avec le coût de crête du décodage
  (+6 Mo retenus sur le dossier lourd) ; le dossier réel de JuneI, de quatre images, affiche ses vignettes au début du
  fondu d'entrée. Le cache de miniatures reste utile, car le décodage pleine taille d'un PNG 4K a une crête de 32 Mio et le
  retard sur un gros dossier disparaîtrait, mais il n'est plus pressé. Il lève ce que D126 laissait à trancher
  « d'après les mesures ».
- **Pages géantes du système.** Régler `/sys/kernel/mm/transparent_hugepage/enabled` sur `madvise`, ou
  `transparent_hugepage=madvise` sur la ligne du noyau, profiterait sans doute aux autres processus à jemalloc ou à tas
  épars. C'est un choix de machine, hors de la galerie et plus large que l'unité de la coque : JuneI le tranchera.

*Touché : backlog (L2-63, L2-64), fiche du 2026-11-07.*

### D136 · La colonne d'une fenêtre de réglages est une bande de verre pleine hauteur, sans plateau détaché (écart à D104)

2026-11-08, décision de JuneI à la recette du verre du jour (L2-61). **La barre latérale d'une fenêtre de réglages
n'est plus un plateau détaché, retiré de 8 px et arrondi : c'est une colonne `surfacePanel` qui occupe toute la hauteur,
collée au bord gauche de la fenêtre, sans rayon propre. Son opacité est portée par un jeton à part,
`glass.sidebar_opacity` : 0,90 le jour, la colonne étant alors du verre flouté par le compositeur ; 1,0 la nuit, la
colonne restant opaque. La zone de contenu, à droite, garde `surfaceWindow` opaque. La forme vaut jour et nuit.**

- **Raison.** Le jour, la colonne et le contenu, tous deux très clairs, se confondaient : le faible contraste ne séparait
  pas la navigation de la page. Les essais du 2026-11-06 avaient retenu la combinaison colonne de verre à 90 % et contenu
  opaque ; JuneI l'a validée à l'écran le 2026-11-08, devant son fond d'écran et devant un terminal noir. Il a voulu
  que la nuit prenne la même forme, pour uniformiser : seule l'opacité change d'un moment à l'autre.
- **Mise en œuvre.** La fenêtre de coque est transparente ; son fond est dessiné par deux surfaces, la colonne en verre
  et le contenu opaque. `Surface` reçoit `cleVerre`, la clé du jeton de verre à lire (par défaut son élévation), et
  `peinte`, qui lui permet de transmettre son rôle sans peindre de fond. Les pastilles de la fenêtre passent à
  `space.scale[2]` du coin, puisqu'il n'y a plus de plateau à éviter. `reglages.sidebarInset` reste, pour le retrait des
  rangées survolées.
- **Écart à D104.** D104 posait un plateau détaché, retiré de `reglages.sidebarInset` et arrondi en `radius.panel`. Cette
  forme est retirée ; les autres cotes de D104 (lignes, médaillons, colonne du texte, barre d'onglets) restent.
- **Le jeton n'est pas un niveau.** `sidebar_opacity` ne décrit pas une couche flottante : il n'entre pas dans le
  plafond que `glass.ignore_alpha` doit respecter pour Hyprland.

*Touché : `tokens.toml`, émetteur Quickshell, `Materiau.qml`, `Surface.qml`, `FenetreReseau.qml`, `PanneauReseau.qml`,
bible (chapitres 5 et 7), backlog (L2-61).*

### D137 · Le verre de la presqu'île a son propre jeton, séparé de E3 : 0,82 le jour, 0,60 la nuit

2026-11-08, décision de JuneI à la recette du verre du jour (L2-61). **La presqu'île ne lit plus l'opacité de E3 : elle
lit `glass.presquile_opacity`, à 0,82 le jour et 0,60 la nuit. Les popovers et les menus restent sur E3, à 0,60 jour et
nuit : leur verre est validé tel quel, ce qui tranche la question que D103 laissait ouverte.**

- **Raison.** Le jour, à 60 %, la presqu'île prenait trop la couleur du fond d'écran et ses points se lisaient mal. Les
  essais du 2026-11-06 avaient retenu 82 % ; JuneI l'a validé à l'écran le 2026-11-08. La nuit, 0,60 convenait déjà.
- **Contrôle Hyprland.** `presquile_opacity` est une couche de verre : il entre dans le plafond que
  `glass.ignore_alpha` (0,58) doit rester sous, au même titre que E2 et E3.

*Touché : `tokens.toml`, émetteurs Quickshell et Hyprland, `Encoche.qml`, bible (chapitre 5), backlog (L2-61).*

### D138 · L'état audio se lit dans le module PipeWire de Quickshell, jamais par `wpctl` ni par sondage

2026-11-08, décision d'architecture de L2-12, éprouvée au repérage de la tâche 1. **Le singleton `EtatAudio` lit et pilote
PipeWire par `Quickshell.Services.Pipewire` : sortie et entrée par défaut, volume, sourdine, listes de nœuds. `wpctl` ne
sert plus qu'aux touches F1 à F4 du compositeur (`raccourcis.lua`), que le module voit passer, les touches ne prévenant pas la
coque. Aucun sondage de `wpctl` ni de `pw-dump`.**

- **Raison.** Le module notifie un `wpctl set-volume` en environ 18 ms, par `volumesChanged` et `mutedChanged` : un
  sondage n'apporterait que du retard et de la charge. La lecture passe aussi par un `PwObjectTracker` sur la sortie et
  l'entrée par défaut, sans lequel volume et sourdine valent 0.
- **`preferredDefaultAudioSink` est éprouvé.** Écrit, il change `defaultAudioSink` en 3 ms, à l'aller comme au retour,
  sans passer par `null` ; aucun repli par `wpctl set-default` n'est donc nécessaire pour la sortie. Pour l'entrée, le
  micro de la prise (nœud 53, prise vide) figure dans PipeWire mais ne devient défaut ni par `preferredDefaultAudioSource`
  ni par `wpctl` : voir D144 pour la liste.
- **Défaut nul.** Les deux défauts peuvent valoir `null` un instant pendant un changement. Une mémoire du dernier volume
  et de la dernière sourdine, tenue par un `Binding { when: ready; restoreMode: RestoreNone }`, évite que la barre, le
  popover et la presqu'île ne clignotent à zéro pendant ce trou.
- **Bornes.** Le volume est ramené à 0–100 et arrondi à l'entier ; une valeur non numérique vaut 0 (PipeWire rend des
  flottants comme 0,7499847, et `wpctl` peut dépasser 1 par une autre voie).

*Touché : `coque/Audio/EtatAudio.qml`, `audio.js`, spec du 2026-11-08, plan du 2026-11-08.*

### D139 · La presqu'île devient une jauge : forme, ressort, jointures et glissements

2026-11-08, décision de JuneI aux maquettes (variante D) puis à la recette 1 de L2-12. **À chaque changement de volume,
la presqu'île s'élargit à 240 px et se remplit d'accent de gauche à droite : l'icône du seuil à gauche, le pourcentage à
droite, le tout posé sur le remplissage. La surface ne change pas de taille (D132) ; seule la forme dessinée s'étire.**

- **Fluidité.** Le remplissage suit la valeur par un ressort « reflow » de nature « deplacement », relancé à chaque
  changement, jamais par paliers de 5 ; les ressorts sont suramortis, donc le remplissage ne dépasse jamais le corps.
  Il suit `scene.width` image par image et découpe la silhouette réelle, par `encoche.js`, tracé partagé avec l'encoche
  pour n'en dupliquer aucune courbe.
- **Jointures (recette 1).** Le remplissage couvre aussi les évasements de l'encoche, sans en déborder : le gauche est
  teint dès 1 %, le droit seulement à 100 % ou à la pleine largeur, par un fondu d'opacité de nature « state ». Le premier
  essai teignait le droit progressivement sur sa dernière largeur ; JuneI l'a jugé moins net que l'apparition d'un seul
  coup à 100 %.
- **Pourcentage en `text-secondary`.** La maquette approuvée l'écrit ainsi ; l'encre sur accent (`onAccent`) devenait
  illisible de jour dès que le chiffre tombait hors du remplissage, sur le verre à 82 % (D137).
- **Glissement vertical (recette 1).** Entre « Coupé » et « Son actif », et entre « Micro coupé » et « Micro actif », le
  module déjà affiché fait monter l'ancien contenu et arriver le nouveau par le bas, rogné au corps, au ressort
  « navigate » (D130). Il remplace le fondu croisé de la version 0.5 de la spec, qui laissait deux textes superposés un
  instant. Un changement de famille (jauge ordinaire vers message centré) se cale sans glisser. En mouvement réduit,
  tout se pose sans glisser ni fondre.
- **Hauteur.** Le module mesure `presquile.hauteur` (28 px), comme `Bureaux.qml`. Sa largeur peut atteindre 320 px pour
  un nom d'appareil, au-delà duquel le nom est tronqué.

*Touché : `Volume.qml`, `Encoche.qml`, `Scene.qml`, `encoche.js`, spec (version 0.6).*

### D140 · Le son ne se rétablit que par F1 ou par l'icône de la jauge ; le message « Son actif » devient un genre à part

2026-11-08, décision de JuneI au cadrage puis à la recette 1 de L2-12. **Seuls F1 et un clic sur l'icône de la jauge du
popover rétablissent une sortie coupée. F2 et F3 changent le niveau d'une sortie coupée sans la rétablir, et glisser dans
la jauge du popover non plus. La coupure et le rétablissement sont annoncés par le genre « son » de `annonce`, avec
« Coupé » centré sur gris, puis « Son actif » centré sur accent.**

- **Raison.** `wpctl set-volume` laisse lui-même une sortie coupée en sourdine : DuneI n'a pas de code à écrire pour les
  touches, et n'ajoute aucune voie de rétablissement discrète (anti-objectif). Un son que l'on croit coupé ne doit pas se
  rallumer en glissant une jauge.
- **Genre « son ».** Il ne figurait pas dans l'interface prévue au plan (tâche 2), qui annonçait le micro, les sorties et
  les entrées. Un changement de niveau pendant un état rétabli rend la jauge ordinaire ; pendant un état coupé, il garde
  « Coupé » centré, le remplissage suivant le niveau en gris.
- **Rétablissement de WirePlumber.** Quand WirePlumber rétablit lui-même le volume ou la sourdine d'une nouvelle sortie,
  c'est la garde de liaison de D141 qui l'écarte ; « Son actif » ne répond donc qu'à un geste de JuneI.
- **Textes.** `annonce.texte` porte les libellés de ces genres à titre descriptif ; `Volume.qml` écrit ses propres
  littéraux, à unifier un jour (mineur noté à la revue finale).

*Touché : `audio.js`, `EtatAudio.qml`, `Volume.qml`, spec (décision 4).*

### D141 · Toute source de changement ouvre la presqu'île, avec une garde de liaison et le silence du popover

2026-11-08, décision de JuneI au cadrage de L2-12. **La presqu'île s'ouvre pour tout changement de volume ou de
sourdine de la sortie par défaut, et de sourdine de l'entrée par défaut, quelle qu'en soit la source : touches, boutons du
Bose NC 700, application. Le déclenchement se lit dans `volumesChanged` et `mutedChanged`, sans exception pour les
touches.**

- **Garde de liaison.** Pendant une seconde après un démarrage de la coque, une liaison du tracker, un changement de
  sortie ou d'entrée par défaut, une reconnexion ou un réveil, les signaux sont ignorés ; ils viennent de PipeWire ou de
  WirePlumber, pas d'un geste. La seconde est un choix de conception, à ajuster à l'essai. La revue finale a relevé que la
  garde de réveil repose sur un passage de `ready` à vrai : si WirePlumber réémet un volume au réveil sans délier le
  nœud, une annonce pourrait partir. Cet essai de veille reste à faire (recette de l'audio).
- **Popover ouvert, presqu'île muette.** Le popover montre déjà le niveau. Le blocage couvre aussi les annonces de
  sortie et de micro. `EtatAudio` ne tient plus un drapeau que chaque barre écraserait : il compte les indicateurs dont le
  popover est ouvert (`tenirPopover`, ensemble `proprietaires`), et une barre détruite popover ouvert y retire le sien.
  C'est la correction du défaut de multi-écran relevé à la tâche 8.
- **Résolution d'une contradiction de la spec.** L'anti-objectif « presqu'île qui s'ouvre au changement de sortie »
  contredisait la décision 13 (le changement de sortie l'ouvre). La décision 13 l'emporte ; l'anti-objectif ne vise plus
  que le démarrage, le réveil et le rétablissement du volume par WirePlumber.
- **Annonceur.** Il file les demandes vers la presqu'île de l'écran actif ; le transfert vers un nouvel écran actif se fait
  à l'annonce suivante, sans gestionnaire sur `ecranActif`. Comportement accepté.

*Touché : `EtatAudio.qml`, `Annonceur.qml`, `Barre/Audio.qml`, `PopoverAudio.qml`, spec (décisions 11 et 12).*

### D142 · Les changements de sortie et de micro s'annoncent par comparaison au dernier nœud non nul, avec une fusion de 150 ms

2026-11-08, décision de JuneI au cadrage de L2-12, calée sur les mesures de la tâche 1 (Bose allumé puis éteint).
**Quand la sortie par défaut change d'elle-même, la presqu'île annonce le nouvel appareil (icône pleine, nom, fond
accent, remplissage glissant jusqu'à la pleine largeur). Il en va de même du micro. Sortie et entrée qui basculent vers le
même appareil ne font qu'une annonce, celle de la sortie.**

- **Comparer au dernier nœud non nul.** La séquence mesurée à l'extinction du Bose est : sortie et entrée à `null` au même
  instant, l'entrée revenant (même micro) 6 ms avant que la sortie passe aux haut-parleurs, puis `volumesChanged` dans la
  même milliseconde. Comparer au précédent nœud brut annoncerait un micro parasite. On compare donc, par identifiant, au
  dernier nœud non nul connu : un retour au même nœud après un `null` n'annonce rien. Le premier défaut connu au démarrage
  ne compte pas comme un changement.
- **Fusion symétrique.** L'entrée arrivant avant la sortie, son annonce est retenue 150 ms (`attenteEntree`) et annulée si
  une annonce de sortie survient dans l'intervalle ou vient de passer dans la seconde précédente. Coût : 150 ms de
  retard pour un changement de micro seul (casque filaire branché). Le rallumage du Bose n'avait pas été mesuré ; le
  supposé symétrique a été validé à l'écran par JuneI.
- **Résultat à l'extinction.** Exactement une annonce « Haut-parleurs », sans annonce de micro ni volume rétabli.
- **Bascule à la connexion du Bose.** Elle reste à WirePlumber, qui rejoue le défaut configuré mémorisé ; DuneI n'écrit rien
  à la connexion. JuneI l'a validée à la recette 1.

*Touché : `EtatAudio.qml`, `audio.js` (`fusionner`, `annonce`), spec (décisions 13 et 14).*

### D143 · Un arbitre tranche les demandes de modules de la presqu'île : galerie, puis volume, puis bureaux

2026-11-08, décision d'architecture de L2-12. **`Presquile.qml` n'a qu'une propriété `module` ; un arbitre par presqu'île
reçoit les demandes avec une priorité (galerie 2, volume 1, bureaux 0), ignore une demande identique à la courante, et
rend le suivant à la libération. La galerie ouverte n'est jamais remplacée par le volume ; à sa fermeture, elle rend les
bureaux, jamais un volume périmé.**

- **Extrait en `Arbitre.qml`.** L'arbitre est un `QtObject` à part, et `Presquile` relaie `demander` et `liberer`. Le corps
  de `Presquile.qml` ne pouvait pas l'accueillir : un `PanelWindow` ne se charge pas hors d'un écran, et les tests de
  l'arbitre passent par un IPC sans fenêtre. Coût : un fichier de plus.
- **L'Ouvreuse** (galerie) perd sa propriété `_avant`, qui retenait le module d'avant pour le rendre et pouvait servir un
  module périmé.
- **Contrat de scène.** `Scene.contenuVisible` indique au module qu'il est visible, et chaque module reçoit la scène par
  `property Item scene`.

*Touché : `Arbitre.qml`, `Presquile.qml`, `Scene.qml`, `Galerie/Ouvreuse.qml`, plan du 2026-11-08.*

### D144 · La jauge a une icône cliquable, la rangée active n'a pas de coche, les listes ne sont pas filtrées, le popover a un `disque`

2026-11-08, décisions de JuneI au cadrage de L2-12 et rulings d'exécution. **Composants (bible, chapitre 7) : `Jauge`
gagne un signal `iconeCliquee()` et un état `coupe` (remplissage gris, icône rouge, en fondu) ; `Rangee` marque l'appareil
actif sans coche, par l'icône en graisse pleine et en accent autonome, le nom en gras et en `text-emphasis`.**

- **Jauge.** Un clic sur l'icône émet `iconeCliquee()` et ne déplace pas la valeur ; ailleurs, clic et glisser restent ceux
  de `T.Slider`. Le pas de la jauge du popover est le centième. La zone cliquable est active dès qu'une icône existe, même
  pour une jauge qui ne pilote aucune sourdine (planche de luminosité) : une propriété `iconeCliquable` l'évitera lorsque la
  luminosité viendra.
- **Rangée.** Les couleurs d'icône et de libellé passent désormais par `ColorSpring` pour toutes les rangées (réseau,
  déroulant, planche) : le survol fond au lieu de basculer. Effet de bord accepté, à confirmer d'un coup d'œil dans le
  popover réseau.
- **Listes sans filtre de disponibilité.** Les sorties (`audio && isSink && !isStream`) et les entrées sont listées telles
  quelles. Le micro de la prise vide reste visible mais inopérant, aucune propriété connue ne permettant de le
  distinguer. Coût : une ligne morte au popover.
- **Contrat `disque`.** `CadrePopovers` accepte un popover sans bascule ronde (`disque: false`). Le popover Son n'a pas de
  rond dans l'en-tête ; sans ce contrat, l'hôte retenait le disque du popover Réseau ou Bluetooth qu'il remplaçait, et
  celui-ci mettait trop longtemps à disparaître (recette 1).
- **Icône de la barre.** Seuils 33 et 66 conservés (`speaker-none`, `speaker-low`, `speaker-high`). JuneI a essayé puis
  abandonné une icône à trois ondes et des quartiles : une troisième onde ne tient pas dans la boîte de 256 de Phosphor
  sans altérer `speaker-high`. Avant la première liaison, la barre montre quelques millisecondes `audio-volume-muted`
  (mémoire à 0) ; acceptable.
- **Hors périmètre.** « Réglages du son… », affiché mais inactif, attend la fenêtre Son (L2-65).

*Touché : `Jauge.qml`, `Rangee.qml`, `PopoverAudio.qml`, `CadrePopovers.qml`, `Barre/Audio.qml`, `icones.js`,
`icones/correspondances.toml`, bible (chapitre 7), spec, backlog (L2-12, L2-65).*

### D145 · Le popover d'énergie donne le temps restant et le choix du profil ; aucune bascule automatique, aucun lien avec les animations

2026-11-08, décisions de JuneI au cadrage de L2-13. **Un clic sur la batterie de la barre ouvre un popover hébergé qui
donne le pourcentage, suivi sur la même ligne du temps restant (« 7 h 40 restantes », « Plein dans 1 h 10 »), puis le
choix du profil d'énergie (Économie, Équilibré, Performance) dans un contrôle segmenté. Le profil ne change que par ce
choix : ni le branchement, ni un seuil de batterie ne le basculent. L'économie ne touche que le système : DuneI ne coupe
aucune animation en `power-saver`, ce qui referme l'idée gardée pour L2-13 par D117.**

- **Moment fondateur.** JuneI, en cours, sans chargeur : il veut d'un geste passer en économie et savoir combien de
  temps il tiendra. Les deux réponses sont donc dans le même popover, sans menu.
- **Disposition.** Maquette A retenue à l'écran (pourcentage en grand, segments en texte seul), puis, à la recette,
  l'estimation placée à la suite du pourcentage, alignée sur sa ligne de base, au lieu de dessous.
- **Technique.** Le service UPower de Quickshell (`UPower`, `PowerProfiles`) lit et écrit tout, sans `powerprofilesctl`
  ni sondage ; `powerprofilesctl` lancé en commande et D-Bus en direct ont été écartés (sondage, code à maintenir).
- **Estimation inconnue.** Une estimation nulle, négative ou de moins d'une minute s'affiche « Estimation en cours… »,
  jamais « 0 min ».
- **Pleine charge.** UPower reste en « charging » à 100 %, quelques secondes avant le plein : chargée, en charge à
  100 % ou à moins d'une minute du plein, le popover dit « Pleine charge » (recette de JuneI).
- **Estimation en rouge.** Sur batterie seulement, à 20 % ou moins (seuil faible d'`energie.toml`), l'estimation
  s'écrit en `error` ; en charge, elle garde `text-secondary` (décision de JuneI).

*Touché : `coque/Energie/` (`EtatEnergie`, `SuiviEnergie`, `PopoverEnergie`, `energie.js`), `Barre/Batterie.qml`,
`Barre/Barre.qml`, spec et plan du 2026-11-08, backlog (L2-13).*

### D146 · L'alerte de batterie passe par la presqu'île, à 20 % puis à 5 %, retenue derrière la galerie et le plein écran

2026-11-08, décisions de JuneI au cadrage de L2-13. **Sur batterie, la presqu'île s'ouvre une fois à 20 % sur le
symbole d'attention et « Batterie faible » en `warning`, puis une fois à 5 % sur le symbole et « Branchez le chargeur »
en `error`. Rien ne se répète entre les deux ; le branchement efface l'alerte et réarme les deux paliers. Une alerte qui
tombe en plein écran ou derrière la galerie de l'écran actif attend, puis s'affiche pour son délai entier (4 s, jeton
`delays.alerte`), compté depuis la montée effective du module.**

- **Seuils.** Ils vivent dans `energie.toml` (section `[alerte]`, version 0.2.0), à côté de l'échelle de veille, et
  rejoignent la coque par `generated/energie.json`. Les seuils d'UPower (`PercentageLow`, `PercentageCritical`) ne sont
  pas lus ; l'action d'urgence à 2 % reste l'affaire du système.
- **Démarrage.** Une batterie déjà sous un seuil au démarrage de la coque avertit une fois ; rien n'est évalué tant que
  l'appareil n'est pas prêt, pour ne jamais lancer une fausse alerte critique.
- **Priorités de l'arbitre (D143 révisée).** Galerie 3, alerte 2, volume 1, bureaux 0 : le volume ne recouvre jamais
  l'alerte. Une galerie ouverte par-dessus une alerte en suspend le délai, et l'alerte revient en entier à sa fermeture.
- **Une seule alerte en attente.** Le palier critique remplace le faible ; un branchement pendant l'attente l'annule.

*Touché : `Presquile/Alerte.qml`, `Presquile/AnnonceurAlerte.qml`, `Galerie/Ouvreuse.qml`, `shell.qml`, `energie.toml`,
`dunei_energie/` (cible `coque`), `deploy.py`, `motion.toml`, `icones/correspondances.toml`, spec, bible.*

### D147 · L'état d'énergie lit la batterie du portable dans `UPower.devices`, en fraction, et ses seuils sous `Theme.dir`

2026-11-08, constats de l'exécution de L2-13 sur `caladan`. **`SuiviEnergie` prend pour appareil la première batterie de
portable de `UPower.devices`, et `UPower.displayDevice` tant que la liste est vide. Le pourcentage de Quickshell 0.3.2 est
une fraction de 0 à 1. Le dossier de `energie.json` est celui des jetons, `Theme.dir`.**

- **Appareil.** En charge, `displayDevice.timeToFull` vaut une valeur négative (−13 555 relevé), alors que la batterie
  elle-même donne le bon temps (1 026 s, comme `upower`). Lire la batterie rend « Plein dans 17 min » au lieu
  d'« Estimation en cours… ».
- **Fraction.** Le pourcentage relevé valait 0,61 à 61 % ; lu comme un pourcentage, il donnait une alerte critique à
  chaque démarrage. Il peut aussi porter une valeur avant `ready`, d'où la garde.
- **Dossier.** La session ne pose pas `DUNEI_TOKENS_DIR` : lu seul, il donnait le chemin « /energie.json » et des seuils
  par défaut. `Theme.dir` retombe sur `$XDG_CONFIG_HOME/dunei`, puis `~/.config/dunei`.
- **Présence du démon de profils.** Le singleton `PowerProfiles` de Quickshell existe toujours, démon ou non, et
  n'expose aucun drapeau de présence. `SuiviEnergie` lance donc une fois, au démarrage, `busctl --system status
  net.hadess.PowerProfiles` : sans démon, la section des profils disparaît. Un démon lancé après la coque n'est vu
  qu'au redémarrage de celle-ci ; c'est accepté, plutôt qu'un sondage.
- **Une seule source.** La batterie de la barre lit désormais `EtatEnergie`, comme le popover.

*Touché : `coque/Energie/SuiviEnergie.qml`, `coque/Energie/essai/`, `coque/Barre/Batterie.qml`, `tests/test_energie.py`.*

### D148 · Les segments d'un contrôle segmenté sont déclarés, et leur fond part de la transparence

2026-11-08, constats de la recette de L2-13. **Dans un contenu de popover hébergé, les segments d'`Onglets` sont déclarés
un à un, jamais créés par un `Repeater`. Un segment non coché d'une barre a un fond qui part de sa propre teinte rendue
transparente au repos comme au survol (`fondReposTransparent`, nouveau `fondSurvolTransparent` d'`Etat`).**

- **Segments invisibles.** `CadrePopovers` construit chaque contenu par un `Loader` asynchrone. Sous cette construction,
  les `Onglet` créés par un `Repeater` existaient, visibles et placés, mais n'étaient jamais peints, et leur ordre était
  inversé : la piste restait vide, noire la nuit et blanche le jour. Reproduit hors écran, puis corrigé. Sans profil
  Performance, un segment masqué laissait un vide (T.TabBar compte les enfants masqués) : le popover déclare deux
  contrôles, à deux et à trois segments, et n'en montre qu'un.
- **Scintillement au clic.** Un segment non coché ne peint rien au repos, mais son ressort de couleur reposait sur le
  fond opaque du rôle : à la pression, il peignait ce fond d'un coup, descendait vers la couleur pressée, puis remontait
  vers la sélection (noir, gris, noir, gris, mesuré par une rafale de captures). Le correctif vaut pour tous les
  contrôles segmentés, ceux de la fenêtre Réseau compris.

*Touché : `Composants/Onglet.qml`, `Composants/Etat.qml`, `Energie/PopoverEnergie.qml`, tests des composants et de
l'énergie.*

### D149 · La page Wi-Fi s'ouvre sur la liste : recherche, réseau joint déplié, autres réseaux, réseaux connus repliés

2026-11-09, décision de JuneI après les maquettes `colonne-v3` à `colonne-v6` de L2-65. **La page Wi-Fi se lit de haut en
bas dans cet ordre : la recherche, le réseau joint déplié (courbe de débit vivante et tuiles), les autres réseaux à
portée, puis les réseaux connus en fin de page, repliés.**

- **Pourquoi une liste d'abord.** JuneI gère ses connexions depuis le popover du réseau ; il ouvre la fenêtre pour
  regarder en détail, et la première chose qu'il cherche est un réseau précis ou une adresse. La page précédente
  commençait par une grande carte résumée, puis une colonne de droite chargée et mal ordonnée : « ça ne donne pas envie ».
- **Pourquoi les connus en fin de page.** Ils servent peu : on les consulte pour oublier un réseau ou régler sa priorité,
  rarement pour s'y rendre. Repliés, ils n'encombrent pas la lecture des réseaux à portée.
- **Pourquoi le réseau joint est déplié.** C'est la connexion en cours, donc l'objet de la visite : adresses, débits
  et qualité du signal y sont lisibles sans aucun clic.

*Touché : `coque/Reseau/PageWifi.qml`, `coque/Reseau/DepliantReseau.qml`, `coque/Reseau/ConnusWifi.qml`, fiche et plan de
L2-65.*

### D150 · Les réglages courants vivent dans le dépliant ; la priorité est un compteur ; la sous-page se réduit à « Réglages avancés… »

2026-11-09, décision de JuneI. **Les réglages qu'on change vraiment (connexion automatique, priorité, données limitées)
se trouvent dans le dépliant du réseau, sur la grille des tuiles. La priorité individuelle d'un profil est un compteur.
Les libellés sont « Connexion automatique » et « Données limitées ». La sous-page du profil se réduit à « Réglages
avancés… ».**

- **Grille alignée sur les tuiles.** Les réglages et les tuiles partagent les mêmes trois colonnes : l'œil lit une seule
  grille au lieu de deux mises en page qui se côtoient.
- **Priorité en compteur, refus des trois crans.** JuneI a refusé de ramener la priorité à trois crans (basse,
  normale, haute) : NetworkManager accepte un entier, et trois crans en cacheraient l'échelle réelle. Il a aussi refusé
  une priorité donnée par l'ordre des profils, qui rend le réglage indirect et fragile. Le compteur du composant
  existant écrit l'entier sans détour.
- **Libellés.** « Connexion automatique » et « Données limitées » disent ce que fait le réglage en mots de tous les
  jours, sans le vocabulaire de NetworkManager.
- **Sous-page réduite.** Les réglages courants ayant quitté la sous-page, il ne lui reste que ce que l'on ne règle
  presque jamais : adresses fixes, DNS, valeurs multiples. Le dépliant y renvoie par « Réglages avancés… ».

*Touché : `coque/Reseau/DepliantReseau.qml`, `coque/Reseau/FicheProfil.qml`, `coque/Reseau/ReglagesReseau.qml`, tests de
la fenêtre Réseau.*

### D151 · La fenêtre Réseau se ferme en « cachant puis détruisant » ; le gel résiduel est accepté, D80 est maintenu

2026-11-09, mesures de la tâche 10 de L2-65 et accord de JuneI. **La fermeture cache la fenêtre aussitôt, puis la
détruit : la fermeture visible dure 76 à 85 ms, au lieu de 650 à 830 ms auparavant. La destruction gèle encore le fil de
la coque de 73 à 135 ms (quatre mesures sur dix dépassent 100 ms), et l'ouverture jusqu'à 222 ms. JuneI accepte cet
état. Le repli « fenêtre gardée cachée » est écarté, et D80 est maintenu.**

- **Mesures finales.** Fermeture visible 76 à 85 ms ; destruction 60 à 119 ms ; ouverture 187 à 215 ms ; gel du fil de la
  coque pendant la destruction 73 à 135 ms.
- **Pourquoi D80 tient.** D80 retient Quickshell avec sobriété et sans budget de mémoire permanent. Garder la fenêtre
  cachée supprimerait le gel, mais en laissant en mémoire une fenêtre que JuneI n'ouvre qu'à l'occasion : l'économie
  de quelques dizaines de millisecondes ne vaut pas ce coût permanent.
- **Allègement tenté, puis abandonné.** JuneI avait d'abord demandé de « chercher à alléger ». Une mesure
  de l'ouverture (environ 230 ms avant comme après l'allègement de l'arborescence) n'a montré aucun gain ; devant les
  chiffres finaux, il a conclu : « la c'est très ok la vitesse, on peut valider ». L'agent d'allègement a été arrêté et
  la sonde temporaire retirée.

*Touché : `coque/Reseau/FenetreReseau.qml`, mesure d'essai ajoutée en IPC d'essai, fiche de L2-65.*

### D152 · L'animation de la fenêtre et la double disparition n'appellent aucune correction de Hyprland ; SUPER + glisser est validé

2026-11-09, diagnostic de la tâche 10 de L2-65. **Aucune règle ni aucun correctif de Hyprland n'est nécessaire pour
l'animation d'ouverture (popin) ni pour la double disparition de la fenêtre. SUPER + glisser, validé par JuneI à la
souris, ne demande rien non plus.**

- **Double disparition.** La fenêtre semblait disparaître deux fois parce que la coque la détruisait pendant qu'elle
  s'affichait encore. La fermeture « cacher puis détruire » (D151) a supprimé la cause ; aucun réglage du compositeur
  n'y est mêlé.
- **Animation popin.** Mesurée sur la machine, elle se déroule normalement une fois la destruction écartée du chemin
  visible.
- **SUPER + glisser.** Le geste ne s'injecte pas par script ; une première hypothèse (un clic à deux doigts du pavé
  tactile, lu comme un clic droit et donc un redimensionnement) a été écartée quand le geste a échoué aussi à la souris.
  JuneI l'a ensuite refait et validé : « c'est bon aussi le glissement, j'étais pas concentré ». Les échecs
  venaient d'un manque d'attention, pas du compositeur. La sonde `sonde-glisser.sh` prévue devient inutile.

*Touché : aucun fichier de configuration ; diagnostic consigné dans la fiche de L2-65.*

### D153 · La fenêtre Son est détachée de L2-65 et devient L2-66

2026-11-09, décision de JuneI. **L2-65 ne livre plus que la fenêtre Réseau allégée. La fenêtre Son, qui devait naître de
sa copie, devient l'élément L2-66 du backlog, sur le même lot et avec la même priorité.**

- **Pourquoi la séparer.** Le chantier Réseau s'est révélé assez gros à lui seul : repérage, maquettes, composants
  nouveaux (`Courbe`, `Tuile`, dépliants), mesures et diagnostic du compositeur. Y joindre la fenêtre Son retardait la
  recette du Réseau, alors que celui-ci se juge indépendamment.
- **Pourquoi elle y gagne.** La fenêtre Son sera construite sur le gabarit éprouvé de la fenêtre Réseau, avec ses
  composants prêts, après un repérage qui lui sera propre (volume par application, profils de la carte, effets,
  égaliseur). Le lien « Réglages du son… » du popover du son (L2-12) l'ouvrira.

*Touché : backlog (L2-65 réduit, L2-66 ajouté), fiche et plan de L2-65.*

### D154 · Arbitrages de construction de L2-65, à valider à la recette

2026-11-09, choix de Claude pendant la construction, relevés au registre de la feature. Aucun n'a été soumis à JuneI
avant le code ; **chacun change un comportement visible et se juge à l'écran à la recette. S'il déplaît, le retour est
d'une propriété ou de quelques lignes.**

- **« Détails… » du popover déplie le réseau dans la page.** Pour un profil Wi-Fi (y compris un réseau caché ajouté), le
  lien ouvre la page Wi-Fi, déplie le réseau (le joint, ou le connu dont la section s'ouvre) et y fait défiler, au lieu
  d'ouvrir la sous-page avancée, qui n'a plus les réglages courants (D150). Le filaire garde la sous-page. Si JuneI
  préfère les réglages avancés, le retour est simple.
- **En-tête « Réseaux connus » au style de la section dépliable de la bible.** Texte primaire, ouverture sans animation
  de hauteur, plutôt que le petit titre d'accent animé de la maquette `colonne-v6` : la bible prime pour un composant
  qu'elle décrit déjà. Si le titre d'accent est préféré, il devient une option de style de `Depliable`.
- **Adresses des tuiles dans la police de l'interface.** La fiche demande l'échelon 3, graisse moyenne et chiffres
  tabulaires ; elle prime sur le brief de la tâche (police à chasse fixe). `Valeur` reçoit pour cela l'option `mono`,
  fausse dans les tuiles ; la copie au clic est gardée. Si JuneI préférait la chasse fixe, le retour tient en une ligne.
- **Profils filaires inactifs dépliables comme les réseaux connus.** La revue finale a relevé que ces profils n'avaient
  aucun réglage courant ; ils se déplient désormais avec connexion automatique, priorité, « Réglages avancés… » et
  « Oublier ce réseau », et « Rejoindre » n'apparaît que si le câble est branché.
- **Libellés « Câble branché » et « Câble débranché »** pour l'état d'un profil filaire, à la place de ceux d'un réseau
  sans fil.

*Touché : `coque/Reseau/PageWifi.qml`, `coque/Reseau/PanneauReseau.qml`, `coque/Reseau/GroupeProfils.qml`,
`coque/Reseau/DepliantReseau.qml`, `coque/Composants/Valeur.qml`.*

## 2026-11-10 — Recette 1 de la fenêtre Réseau (L2-65)

### D155 · Les réglages avancés se déplient dans le dépliant ; la sous-page de profil disparaît

2026-11-10, retour de JuneI à la recette (« le clic sur Réglages avancés est très désagréable […] mets-le en dépliant
qui augmente seulement la surface du menu actuel, et anime ça »), arbitré par le coordinateur.

- **« Réglages avancés » est une section dépliable du dépliant d'un réseau**, posée sous la grille des réglages et
  avant le pied d'actions : c'est là qu'on la cherche après avoir parcouru les réglages courants, et le pied reste la
  dernière ligne du dépliant, comme partout ailleurs. Déplier n'agrandit que ce dépliant ; la hauteur suit le ressort
  `reveal`, celui du dépliant lui-même. La section est pleine largeur (sans retrait sous le libellé), pour garder la
  grille des tuiles. Son contenu (`AvancesReseau`) n'est chargé que déplié ou en mouvement.
- **Contenu repris de l'ancienne sous-page** (`FicheProfil`, supprimée) : configuration IPv4 automatique ou fixe et ses
  champs, détail de la connexion active et « Tout copier », plus les tuiles qui ont quitté la page (D156). Il partage le
  `ProfilReseau` du dépliant : rien n'est relu à l'ouverture de la section. Les rangées y sont des `Ligne` sans retrait
  (nouvelle entrée `cote`), alignées sur la grille.
- **Plus aucune sous-page de profil.** Aucun chemin n'y menait plus : `PanneauReseau.ouvrirProfil`, `sousPage = uuid`,
  la fiche et leurs essais sont retirés ; la sous-page « Nouveau réseau » reste. Un profil filaire demandé (« Détails… »
  du popover, profil créé) se déplie dans la section « Profils » de l'onglet Filaire au lieu d'ouvrir sa sous-page.
- **« Se déconnecter » passe au pied du dépliant du profil actif**, à la place de « Rejoindre » : il n'existait que dans
  la carte de tête de la sous-page, et sa disparition aurait retiré à la fenêtre toute déconnexion. Coût si le choix
  déplaît : une condition dans `ReglagesReseau`.

*Touché : `coque/Reseau/AvancesReseau.qml` (nouveau), `coque/Reseau/FicheProfil.qml` (supprimé),
`coque/Reseau/ReglagesReseau.qml`, `coque/Reseau/DepliantReseau.qml`, `coque/Reseau/PanneauReseau.qml`,
`coque/Reseau/PageWifi.qml`, `coque/Reseau/PageFilaire.qml`, `coque/Reseau/GroupeProfils.qml`, `coque/Reseau/Ligne.qml`,
coques d'essai et `tests/test_reseau.py`, fiche de L2-65.*

### D156 · La page Wi-Fi s'allège : réseau joint replié, tuiles réduites, aides retirées

2026-11-10, retours de JuneI à la recette, arbitrés par le coordinateur.

- **Le réseau joint s'ouvre replié.** « Détails… » du popover continue de le déplier.
- **Son nom est mis en valeur** dans la tête de son dépliant détaillé (et dans celle de la connexion filaire active) :
  échelon 3 au lieu de 2, en graisse moyenne, dans l'échelle de la bible, sans taille nouvelle (`Ligne.titre`).
- **Tuiles de la page : Adresse IP, Routeur, Connecté depuis**, pour le Wi-Fi comme pour le filaire (où « Connecté
  depuis » ne paraît que si la sonde la connaît). Le signal et ses barres, la bande (Wi-Fi) et le débit du lien
  (filaire) passent dans les réglages avancés. **DNS et adresse matérielle n'y forment pas de tuile** : le détail de la
  connexion, juste dessous, les donne déjà en entier et copiables ; une tuile de plus les aurait dits deux fois dans la
  même section. Coût si JuneI veut la tuile : une ligne dans `TuilesConnexion`. Une rangée de tuiles incomplète est
  complétée de cellules vides, pour que deux tuiles gardent la grille de trois colonnes.
- **Mot de passe d'un réseau ouvert** : la valeur « Aucun (réseau ouvert) », à l'échelon 3 en graisse moyenne et au
  texte primaire, comme « Sécurité », remplace la phrase en texte secondaire. Le champ d'un réseau protégé garde sa
  hauteur (`controlHeight`, celle de l'interrupteur et du compteur) et ses deux colonnes ; la valeur de la sécurité se
  centre désormais sur sa hauteur, comme « Oui » sur son interrupteur.
- **Aides retirées** sous « Données limitées » et « Priorité ».
- **L'interrupteur de la radio s'aligne sur le bord droit du champ de recherche** (et des cartes) : `TitrePage` ne le
  retire plus de `space.scale[2]`.

*Touché : `coque/Reseau/PageWifi.qml`, `coque/Reseau/TuilesConnexion.qml`, `coque/Reseau/ReglagesReseau.qml`,
`coque/Reseau/DepliantReseau.qml`, `coque/Reseau/Ligne.qml`, `coque/Reseau/TitrePage.qml`, tests, fiche de L2-65.*

### D157 · Section dépliable, interrupteur, pastilles et médaillon passent par un ressort

2026-11-10, retours de JuneI à la recette (« dépliage des réseaux connus pas agréable », « les toggle switch sont
toujours pas animés », pastilles qui changent de couleur d'un coup, icône d'onglet trop brute), arbitrés par le
coordinateur. Aucune durée n'est écrite en dur : tout passe par les transitions de `motion.json`.

- **Section dépliable** (`Depliable`) : le bloc s'ouvre et se ferme en dépliant sa hauteur sur le ressort `reveal`, le
  même que le chevron ; la hauteur montrée est celle du contenu multipliée par la progression du chevron, si bien qu'un
  contenu qui grandit pendant ou après le dépliage (un réseau connu qu'on déplie) est suivi sans second ressort. Le bloc
  est découpé pendant le mouvement. Toutes les sections en profitent ; « Réseaux connus » porte désormais sa carte dans
  la section (entrée `retrait` fausse). Le dépliant d'un réseau suit le même principe, ce qui retire son second ressort
  de hauteur.
- **Interrupteur** : le bouton glisse au ressort `state`, celui de l'`Etat` qui fond déjà la couleur de la piste ; c'est
  la transition des changements d'état sur place, que suivent case, radio et bascule.
- **Pastilles de fenêtre** : chaque disque rejoint sa couleur par un `ColorSpring` au ressort `state` (fenêtre active ou
  inactive, survol, pression). La bible disait « sans `Etat` ni transition » : elle est corrigée.
- **Médaillon** : fond et glyphe fondent au ressort `state` ; l'onglet choisi de la colonne de la fenêtre Réseau change
  de couleur sans à-coup. Le libellé suivait déjà son `Etat` ; le reste du changement d'onglet reste instantané.
- Le mouvement réduit pose hauteur, chevron et bouton d'un coup, comme tout ressort de déplacement.

*Touché : `coque/Composants/Depliable.qml`, `Interrupteur.qml`, `Pastilles.qml`, `Medaillon.qml`,
`coque/Reseau/ConnusWifi.qml`, `coque/Reseau/DepliantReseau.qml`, coque d'essai des composants et
`tests/test_coque_composants.py`, bible (v0.34).*

### D158 · Deuxième machine, arrakis-core : DuneI seul, sans configuration générique

2026-11-10, demande de JuneI : installer DuneI au plus vite sur un second portable déjà sous Arch et Hyprland 0.57,
porteur d'une configuration primitive. Le relevé sur la machine (nom d'hôte, version de Hyprland, dépôts, carte
graphique, écran) fixe trois arbitrages.

- **Pas de bascule.** La configuration primitive lançait ses propres scripts et portait `scripts/`, `hyprlock.conf` et
  `hypridle.conf`, homonymes de fichiers posés par DuneI : `make install` les refuserait, et l'empilement ferait
  tourner ses programmes de démarrage à côté de la coque. Elle est sauvegardée (`~/hypr.sauvegarde`) puis retirée de
  `~/.config/hypr` ; `make install` lie alors directement le point d'entrée, comme sur une machine installée en DuneI.
  Le retour arrière consiste à remettre la sauvegarde en place.
- **`multilib` désactivé.** Aucun paquet n'en était installé ; ses deux lignes sont commentées dans
  `/etc/pacman.conf`, pour que `make paquets` accepte la machine (D56).
- **Échelle 1,25.** La dalle de 15,6 pouces en 1920 × 1080 donne environ 141 points par pouce, contre 162 sur
  caladan. L'échelle 1, d'abord retenue pour garder des pixels entiers, a été refusée par JuneI à l'écran ; 1,25,
  celle de caladan (D27), est validée, pour une surface logique de 1536 × 864. Clavier en disposition française.

Matériel AMD sur les deux plans (processeur et graphique), donc dans le cas déjà prouvé par `paquets.toml`.

*Touché : `config/hypr/machines/arrakis-core.lua`, carnet d'installation (v1.41).*

### D159 · Les touches de bureau sont liées par leur code physique

2026-11-10, relevé de JuneI sur `arrakis-core`, clavier en disposition française : `SUPER` suivi d'un chiffre ne
change pas de bureau. En AZERTY, la rangée du haut produit `&`, `é`, `"`… sans Maj, et une liaison écrite sur le
symbole `1` ne se déclenche donc jamais.

- Les liaisons « aller au bureau » et « envoyer au bureau » désignent la touche par son code physique, `code:10` pour
  la touche 1 jusqu'à `code:19` pour la touche 0 : la même touche, quelle que soit la disposition. L'API Lua de
  Hyprland l'accepte, ce qu'un essai sur caladan a vérifié (`hyprctl binds -j` rend `keycode` 10).
- Rien ne change sur caladan, en disposition britannique : les codes désignent les mêmes touches qu'avant.

*Touché : `config/hypr/donnees/raccourcis.lua`, `tests/test_hyprland_clavier.py`.*

### D160 · La touche Compose quitte la configuration commune pour le fichier machine

2026-11-10, relevé de JuneI sur `arrakis-core`, clavier en disposition française : les symboles placés derrière AltGr
(`@`, `#`, `{`, `[`…) sont inaccessibles. `modules/entree.lua` imposait à toute machine `compose:ralt` (D36), qui fait
d'AltGr droite la touche Compose et lui retire donc son rôle de troisième niveau. Sur le QWERTY britannique de
caladan, c'était voulu ; sur un AZERTY, cela prive le clavier de la moitié de ses symboles.

- La touche Compose dépend de la disposition, comme elle : `kb_options` sort de la configuration commune et vit dans
  le fichier machine, conformément à D24. `arrakis-core.lua` n'en déclare aucune, l'AZERTY portant déjà les accents.
- Sur caladan aussi, `compose:ralt` privait la disposition britannique de son troisième niveau : `AltGr + 4` ne donnait
  plus `€`. La touche Compose passe sur Ctrl droit (`compose:rctrl`), redondante avec Ctrl gauche ; AltGr rend `€` et
  les autres symboles de `gb`. D36 est corrigé sur ce point.

*Touché : `config/hypr/modules/entree.lua`, `config/hypr/machines/caladan.lua`, `config/hypr/machines/arrakis-core.lua`,
`tests/test_hyprland_modules.py`.*

### D161 · XWayland laisse les applications X11 en pixels réels

`modules/ecrans.lua` passe `xwayland.force_zero_scaling` à `true`, ce qui remplace le dernier point de D25. Les
applications X11 ne sont plus agrandies par le compositeur : elles voient les pixels réels de l'écran, sont nettes,
et règlent leur taille elles-mêmes. Steam la reçoit par `STEAM_FORCE_DESKTOPUI_SCALING`, déclarée dans chaque fichier
machine à la valeur de son échelle (1,25 sur caladan et sur arrakis-core) ; un jeu se règle à la résolution native
dans ses propres options.

Raison : sur arrakis-core, à l'échelle 1,25, Steam et RimWorld étaient flous, et RimWorld, jeu Unity, recevait en
plein écran des clics décalés par rapport à son dessin : les boutons s'enfonçaient sans rien déclencher, jusqu'à
« Quitter ». L'échelle 1 corrigeait tout, ce qui désignait la mise à l'échelle de XWayland ; l'échelle 1,25 avec
`force_zero_scaling = true` et le jeu relancé est validée à l'écran par JuneI (2026-11-10). Le réglage est commun aux
deux machines, dont les écrans ont presque la même densité (141 et 162 points par pouce).

*Touché : `config/hypr/modules/ecrans.lua`, `config/hypr/machines/arrakis-core.lua`, `config/hypr/machines/caladan.lua`,
carnet (version 1.42).*

### D162 · La coque remplace dunst comme serveur de notifications

La coque Quickshell devient le serveur `org.freedesktop.Notifications` et dunst est retiré : `paquets.toml` ne le
porte plus et il est désinstallé de caladan. Le module `coque/Notifications/` se compose de `Pile` (file sans perte,
plafond de cinq cartes, minuteries), `Entree` (verrou `Retainable` tenu jusqu'à la fin de la sortie), `Carte` (verre
e3, maquette validée), `Empilement` (placement et mouvement par `Ressort`), `FenetreNotifications` (calque Top,
`exclusiveZone` à 0, espace de noms `dunei-notifications`, taille constante, masque de saisie) et `Centre`
(`NotificationServer`). Les valeurs vivent dans la section `[notifications]` de `tokens.toml` : `largeur` 340, `marge`
8, `ecart` 8, `plafond` 5, `duree` 5000, `icone` 36, `interieur` 12, `lignes` 3, `reprise` 1000.

Décisions de JuneI (fiche `docs/superpowers/specs/2026-11-13-notifications-design.md`, « Décisions de JuneI » 1 à
10) : un clic ferme la carte, avec une sortie animée ; aucune fusion, rien n'est perdu ; les popovers passent
au-dessus ; les actions sont des libellés en texte, à droite, au survol, « Ouvrir » étant l'action `default` et
n'apparaissant que si l'application la fournit ; une notification urgente a le titre en rouge ; en plein écran, les
cartes attendent ; le remplacement est générique, par étiquette de pile (une liste unique d'indices,
`x-dunst-stack-tag`, `x-canonical-private-synchronous`, puis la clé application plus étiquette) ; le son viendra plus
tard.

Arbitrages de Claude :
- la pile s'affiche sur l'écran actif ;
- une durée de 0 signifie « jusqu'au clic » ;
- un remplacement ne rejoue pas l'entrée, mais la minuterie et l'heure sont remises à neuf ;
- `keepOnReload: true`, contre la fiche v0.2 : chaque `make install` ou modification de `coque/` recharge la coque, et
  sans ce réglage les cartes et la file disparaissaient ;
- les images distantes ne sont jamais téléchargées et les balises `<img>` sont retirées du corps ;
- la cloche de la barre est simplifiée (fixe) en attendant la feature suivante.

Retours de la recette à l'écran (2026-11-13) : l'icône est centrée sur la hauteur du texte ; le titre passe à 15 px,
le 13 px de la maquette ne se distinguant pas du corps dans la coque ; le corps a un interligne de 1,45 en hauteur
fixe ; une carte sortante fige sa position (en rafale, des cartes partaient vers le haut) ; la file attend une
seconde (`reprise`) après la fin d'un plein écran. JuneI a validé la forme, le clic, le popover au-dessus, les
thèmes, une rafale de vingt entièrement vue, le survol qui suspend et le plein écran.

*Touché : `coque/Notifications/`, `coque/Barre/` (cloche), `tokens.toml`, `paquets.toml`, la fiche et le plan du
2026-11-13, backlog (version 1.53), notes de direction (version 1.49), carnet (version 1.44).*

### D163 · Les fenêtres de réglages attendent ; la fenêtre Réseau sera refaite de zéro

JuneI reporte à plus tard L2-66 (la fenêtre Son) et toute feature qui ouvre une fenêtre du genre de la fenêtre
Réseau. Il juge la fenêtre Réseau livrée par L2-65 « pas du tout » satisfaisante : elle sera refaite de zéro, mais pas
maintenant. L2-65 passe donc de « Fait » à « À refaire de zéro », et ce que D149 à D157 y ont établi reste consigné
comme état de départ de cette refonte.

Raison : la fenêtre Réseau « ne va pas du tout » (JuneI) ; une fenêtre Son bâtie sur le même modèle hériterait de
ses défauts. JuneI a choisi de passer aux notifications (L2-19) ; leur suite, la cloche avec pastille, l'historique et
« ne pas déranger » (L2-67), devient la prochaine étape.

*Touché : backlog (version 1.53), notes de direction (version 1.49).*

### D164 · Un serveur de langage pour le Python de DuneI, à l'essai

Claude Code reçoit le plugin officiel `pyright-lsp` (activé dans `enabledPlugins` de l'atelier) et la machine le
paquet `pyright` (outils de `paquets.toml`). Claude trouve ainsi la définition, les références et le type d'un
symbole Python par une requête, au lieu de chercher par grep puis de lire plusieurs fichiers.

Raison : JuneI cherchait à réduire la consommation de jetons. Aucun chiffre officiel n'existe ; la seule mesure
indépendante (CircleCI, juin 2026) donne une économie modeste et variable selon la tâche, et les diagnostics
injectés après chaque édition ont un coût propre. Le Python (98 fichiers, environ 23 000 lignes) est le terrain où
le gain est le plus probable et où le serveur est le plus fiable. Le gain se jugera avec `/usage` sur une feature
Python ; s'il est nul ou négatif, le plugin et le paquet sont retirés.

Écartés pour l'instant : qmlls pour le QML, faute de plugin officiel, et parce que Quickshell documente qu'il ne
résout pas ses types (`PanelWindow` notamment), ce qui produirait des diagnostics faux (on pourrait le brancher par un
plugin local, diagnostics coupés, si l'essai Python convainc) ; Lua, shell et TOML, trop peu de code pour que la
navigation par symbole paie.

*Touché : `paquets.toml`, `claude/settings.json` de l'atelier, backlog (version 1.56), carnet (version 1.47).*

## 2026-11-16 — Application Paramètres (L5-01, L2-65)

### D165 · Une application Paramètres unique remplace la fenêtre Réseau

La fenêtre Réseau, que D163 condamnait à être refaite de zéro, laisse la place à une application Paramètres inspirée
des Réglages d'iOS et de macOS : une barre latérale (recherche, pages groupées, vignettes en verre), une zone de page
à défilement lissé, des sous-pages empilées avec retour. Elle accueillera toutes les pages de réglages à venir ; trois
sont livrées, Wi-Fi, Filaire et VPN. Ajouter une page revient à l'inscrire au registre (`coque/Parametres/Registre.qml`)
et à écrire son fichier, qui suit le contrat de page (`conteneur`, `atteindre`, `implicitHeight`).

Les priorités sont celles de JuneI, dans l'ordre : l'expérience d'usage, puis les animations, puis le dessin. Ses
griefs contre l'ancienne fenêtre fixaient le cahier des charges : ouverture lente et saccadée, défilement rigide,
partage de connexion introuvable, réseau qui saute en tête sans transition après la connexion, trois points
défectueux, popover de la barre sans le partage et mal animé, trop de réseaux listés.

Approche retenue après repérage (documentation de Quickshell et rices GitHub) : la fenêtre vit dans le processus de
la coque et n'est construite qu'au clic (`LazyLoader.activeAsync`), plutôt qu'une arborescence gardée vivante ou un
processus à part. Mesure à l'écran : `openwindow` en 57 à 59 ms en médiane, 94 à 100 ms à froid. La molette est lissée
(pas de 110 px, 260 ms) ; le pavé tactile défile au pixel.

Dessin : la maquette v4, au relief « Doux », validée par JuneI après une première version jugée trop en relief
(cartes à peine soulevées, lueur d'en-tête à mi-force, vignettes en verre givré la nuit et en verre clair le jour).

*Touché : `coque/Parametres/`, `coque/Composants/` (Carte, Medaillon, Materiau), `tokens.toml`, `motion.toml`, la fiche
et le plan du 2026-11-14.*

### D166 · Page Wi-Fi : cinq réseaux, jonction sans saut, partage de connexion reconnu

La page Wi-Fi montre le réseau joint, puis « Mes réseaux » (les profils enregistrés à portée, tous montrés), puis
« Autres réseaux », cinq rangées au plus en tout (`reglages.networks_shown`), le reste derrière « Afficher les N
autres réseaux », déplié sur place. Les profils hors de portée et le réseau masqué vivent dans deux sous-pages.

La jonction ne fait plus sauter la liste : la rangée cliquée passe en « Connexion… » à sa place, l'ordre est retenu
tant que dure la tentative, qu'un mot de passe est déplié ou que le pointeur survole la liste, puis le réseau rejoint
glisse en tête et l'ancien redescend. Une seule tentative est suivie à la fois ; en choisir une autre cesse de suivre
la première.

Le partage de connexion du téléphone se reconnaît à ce qu'il a été vu facturé à l'usage une fois joint : son nom est
retenu dans l'état persistant de la coque (`MemoireFactures`), et il prend alors son glyphe et sa place parmi « Mes
réseaux ». Rien n'est écrit dans NetworkManager. Raison : hors connexion, `connection.metered` vaut `unknown` pour ce
profil, et lire chaque profil à l'ouverture coûtait une commande par réseau enregistré.

*Touché : `coque/Reseau/` (PageWifi, RangeeReseau, Jonction, MemoireFactures, SousPageProfils, SousPageMasque),
`coque/Theme/RessortVue.qml`, `nmcli.js` (`repartir`).*

### D167 · Le popover réseau suit la page ; les trois points suivent une horloge commune

Le popover de la barre tire désormais sa liste de la même répartition que la page (`nmcli.repartir`) : les profils
enregistrés à portée d'abord, partage de connexion compris et reconnaissable à son glyphe, puis les réseaux sans
profil les plus forts, cinq lignes. Il ne se fiait auparavant qu'au balayage et à son drapeau « connu », sans lire les
profils : rien n'y distinguait le partage, noyé dans une liste de huit lignes défilantes. L'ordre y est retenu comme
dans la page pendant une connexion, et « Réglages réseau… » ouvre l'application Paramètres à la page Wi-Fi.

Les trois points (`Activite`) repartaient de zéro à chaque affichage ; montrés par affichages courts, le grain central
n'atteignait jamais sa pleine opacité (0,63 mesuré contre 1,00 pour ses voisins). La vague suit désormais l'heure
modulo sa période, partout où le composant sert.

*Touché : `coque/Reseau/PopoverReseau.qml`, `coque/Composants/Activite.qml`.*

### D168 · Retrait de l'ancienne fenêtre Réseau

`FenetreReseau`, `PanneauReseau`, `ConnusWifi`, `TitrePage`, `Section`, la règle Hyprland `fenetre-reseau`, l'IPC
« reseau ouvrir » et les propriétés `EtatReseau.fenetre` et `profilDemande` sont retirés. L'IPC est désormais
`qs ipc -c dunei call parametres ouvrir <wifi|filaire|vpn>`. Les essais d'intégration de l'ancienne fenêtre (sonde,
dépliants, réglages, mot de passe, réseau masqué) sont portés sur l'application (`ReseauParametresTest`) ; ceux dont
le sujet a disparu ne sont pas repris : onglets et leur clavier (la barre latérale a ses propres essais), profil
demandé à l'ouverture, mesure de la durée de destruction.

Arbitrages de Claude, à revoir à l'écran si l'un d'eux déplaît :
- un clic sur un autre réseau pendant une connexion cesse de suivre la première tentative sans la couper dans
  NetworkManager (Quickshell refuse `disconnect()` sur un réseau non joint) : elle peut aboutir en silence ;
- tout échec de connexion déplie le mot de passe de la rangée, pas seulement un mot de passe refusé ;
- replié, le réseau joint garde la sonde des débits éveillée tant que la page Wi-Fi est à l'écran, pour la mini-courbe
  de sa tête ;
- l'ajout d'un réseau masqué referme sa sous-page sans déplier le profil créé, qui rejoint les réseaux enregistrés ;
- page Filaire : la rangée d'appareil disparaît, l'en-tête porte l'interface et l'état du câble ; page VPN : la
  section s'appelle « Mes VPN », comme sur la maquette ;
- les pages factices qui ont servi à bâtir la coquille deviennent des accessoires de sa coque d'essai.

*Touché : `coque/Reseau/`, `coque/shell.qml`, `config/hypr/modules/regles.lua`, `tests/test_reseau.py`,
`tests/test_parametres.py`, backlog (version 1.54), notes de direction (version 1.50), bible (version 0.35), carnet (version 1.45).*

### D169 · Recette de l'application Paramètres : transitions interruptibles, ouverture sans fondu, survol bord à bord

16 novembre 2026 · Quatre corrections issues de la première recette à l'écran de l'application Paramètres.

- **Rangées empilées en tête de liste.** À la jonction réelle, puis à chaque balayage, des rangées restaient
  superposées en haut de la page Wi-Fi, ou à demi effacées, pendant plusieurs secondes. Cause : `RessortVue` était une
  `SpringAnimation`, qui ne survit pas à une transition de vue interrompue ; quand un changement du modèle relance la
  transition d'un délégué encore en mouvement, l'animation s'arrête sans atteindre sa cible. Sur le banc, un seul
  changement à la fois ne montrait rien ; la jonction réelle en enchaîne plusieurs (réseau quitté, balayage, profil
  actif). `RessortVue` devient une `NumberAnimation` de la durée de stabilisation du ressort (`settle_ms`), en sortie
  cubique, et chaque déplacement mène aussi l'opacité à son terme. La réponse exacte du ressort en spline de Bézier a
  été écartée : au-delà de seize segments, elle corrompt le tas de Qt 6. Essai : `test_transitions_interrompues`.
- **Ouverture en deux temps.** Le fondu d'ouverture de Hyprland montrait d'abord le flou d'arrière-plan seul, puis
  le fond de la fenêtre. La règle `fenetre-parametres` prend `no_anim` : la fenêtre paraît entière, et la coque anime
  elle-même l'entrée du contenu.
- **Survol.** La plaque de survol d'une rangée restait en retrait de la carte (`reglages.sidebarInset`), ce qui se
  voit de jour. `Ligne` reçoit `bordABord` : dans les cartes de l'application, la plaque va d'un bord à l'autre, au
  rayon de la carte.
- **Mini-courbe.** Le réseau joint déplié montre déjà ses débits et leur graphe : la mini-courbe de sa tête s'efface
  en fondu tant qu'il est déplié.

*Touché : `coque/Theme/RessortVue.qml`, `coque/Reseau/PageWifi.qml`, `coque/Reseau/Ligne.qml`,
`coque/Reseau/RangeeReseau.qml`, `coque/Reseau/DepliantReseau.qml`, `config/hypr/modules/regles.lua`,
`tests/test_reseau.py`.*

### D170 · Recette de l'application Paramètres, deuxième tour : réseau ouvert sans marque, fluidité mesurée

16 novembre 2026 · Suite de D169, après le deuxième passage de JuneI à l'écran.

- **Réseau ouvert.** Le mot « Ouvert » disparaît de la rangée d'un réseau sans mot de passe : seul le cadenas marque
  un réseau protégé, comme sur iOS et macOS. Un cadenas ouvert se distinguait mal du cadenas fermé à cette taille, et
  un avertissement dramatisait un Wi-Fi d'hôtel. Choix de JuneI, sur trois propositions.
- **Fluidité.** Le banc de la page Wi-Fi reçoit une sonde (`DUNEI_IMAGES=1`, images de plus de 25 ms journalisées),
  une longue liste (`peupler`) et un balayage agité (`agiter`). Sur quarante-sept réseaux, « Afficher les N autres
  réseaux » coûtait une image de 70 ms. Deux causes : chaque rangée bâtissait son indicateur d'activité, même au
  repos, et toutes les rangées naissaient dans la même image. L'indicateur n'est plus bâti que pour la rangée en
  connexion, et `ordonner` construit au plus `reveal.stagger.cap` rangées par passe, à l'intervalle
  `reveal.stagger.ms`. Les plaques des sections ne sont plus détruites et rebâties à chaque changement de hauteur.
  Après correction, plus aucune image longue sur « Afficher », ni pendant un balayage.
- **Première image entière.** Les plaques des cartes de la page Wi-Fi sont posées dans la passe qui bâtit les
  rangées, et non au tour suivant : la fenêtre paraît d'emblée avec ses cartes. Une animation d'ouverture a été
  écartée : le fondu du compositeur comme un fondu de la coque montrent le flou d'arrière-plan avant le fond, tant
  que le flou de Hyprland ignore l'opacité de la fenêtre (`decoration.blur.ignore_opacity`, réglage global).
- **Survol des cartes.** `Carte.garde` devient réglable et vaut zéro là où les rangées portent une plaque d'un bord à
  l'autre (carte de fin de la page Wi-Fi, profils, carte « Ethernet ») : la plaque couvre toute la carte.

*Touché : `coque/Reseau/PageWifi.qml`, `coque/Reseau/RangeeReseau.qml`, `coque/Reseau/GroupeProfils.qml`,
`coque/Reseau/PageFilaire.qml`, `coque/Composants/Carte.qml`, `coque/Reseau/essai/wifi/`.*

### D171 · Le flou suit l'opacité des fenêtres ; la fenêtre Paramètres retrouve son animation d'ouverture

16 novembre 2026 · JuneI tient à l'animation d'ouverture : l'apparition instantanée de D169 (`no_anim`) est
abandonnée, et l'écart noté en D170 est levé.

Le défaut d'origine (le flou d'arrière-plan visible seul, puis le fond de la fenêtre) venait du réglage par défaut
`decoration.blur.ignore_opacity = true` de Hyprland : pendant le fondu d'ouverture, le flou était peint à pleine
force alors que la fenêtre était encore presque transparente. Le thème pose désormais `ignore_opacity = false` : le
flou paraît avec la fenêtre, qui s'ouvre entière, en fondu et en légère expansion (`windowsIn`, `fadeIn`), comme
toutes les autres. Vérifié en rafale de captures. Aucune règle ne rend une fenêtre translucide par l'opacité du
compositeur, donc le verre de la coque (D136), qui passe par l'alpha de ses propres surfaces, ne change pas.

*Touché : `dunei_theme/emitters/hyprland.py`, `generated/hyprland-tokens.lua`, `tests/golden/`,
`config/hypr/modules/regles.lua`.*

### D172 · La fenêtre Paramètres entre par le bas de l'écran

16 novembre 2026 · À la demande de JuneI, la fenêtre Paramètres n'entre plus par l'expansion commune aux fenêtres
(`popin`) mais par une translation depuis le bas de l'écran : la règle `fenetre-parametres` porte
`animation = "slide bottom"`. Le mouvement garde le ressort d'ouverture des fenêtres et le fondu de D171 ; rien ne
change pour les autres fenêtres. Vérifié en rafale de captures.

*Touché : `config/hypr/modules/regles.lua`.*

### D173 · La fenêtre Paramètres sort sur place

16 novembre 2026 · La règle `animation = "slide bottom"` de D172 valait aussi pour la fermeture : la fenêtre
repartait vers le bas, ce que JuneI lit comme une fenêtre réduite dans une barre des tâches. Une règle de fenêtre de
Hyprland ne distingue pas l'entrée de la sortie ; le module des règles écoute donc `window.open` et, une fois la
fenêtre Paramètres ouverte, lui rend le style de sortie commun aux fenêtres (`windowsOut` du mouvement généré, par
`hl.dsp.window.set_prop`). Elle entre par le bas, puis disparaît au centre, en fondu et en léger retrait. Vérifié en
rafale de captures.

*Touché : `config/hypr/modules/regles.lua`, `tests/test_hyprland_modules.py`, `tests/test_hyprland_entry.py`.*

### D174 · La fenêtre Paramètres attend le repli du popover

16 novembre 2026 · Ouverte par l'IPC, la fenêtre paraissait d'un trait ; ouverte par « Réglages réseau… » du popover
de la barre, son entrée saccadait, et le repli du popover aussi (constat de JuneI). Les deux se disputaient le fil
de l'interface de la coque : la construction de la fenêtre, lourde, tombait pendant l'animation de repli. Le registre
`Overlays` compte désormais les cadres de popovers encore déployés ou en repli (`deployes`, tenu par
`CadrePopovers`), et `FenetreParametres` ne construit la fenêtre qu'une fois ce compte retombé à zéro. Le popover se
replie d'abord, sans à-coup, puis la fenêtre entre. Une fenêtre déjà ouverte n'est pas touchée par un popover qui
s'ouvre ensuite. Essai : `test_attend_le_repli_du_popover`.

*Touché : `coque/Composants/Overlays.qml`, `coque/Barre/CadrePopovers.qml`, `coque/Parametres/FenetreParametres.qml`,
`coque/Parametres/essai/fenetre/shell.qml`, `tests/test_parametres.py`.*

### D175 · Le fondu d'entrée des fenêtres est court

16 novembre 2026 · Depuis D171, le flou d'une fenêtre suit son opacité. Pendant le fondu d'entrée, mené par le
ressort d'ouverture des fenêtres, le fond restait donc lisible à travers la colonne en verre de la fenêtre
Paramètres, puis se floutait : JuneI voyait la partie gauche « s'actualiser » à chaque ouverture. Le fondu d'entrée
(`fadeIn`) prend le ressort des changements d'état (`state`), stabilisé en une centaine de millisecondes : la fenêtre
est opaque, et son verre flouté, dès les premières images, tandis que son déplacement garde le ressort des fenêtres.
Le réglage vaut pour toutes les fenêtres ; le fondu de sortie ne change pas. Vérifié en rafale de captures, validé à
l'écran par JuneI.

*Touché : `motion.toml`, `generated/motion.lua`, `tests/golden/motion/motion.lua`.*

### D176 · Les notifications à traiter restent vivantes

17 novembre 2026 · L2-67. Quand la carte d'une notification s'efface sans avoir été cliquée, la coque ne la ferme plus
(`expire()`) : la notification reste suivie par le serveur et passe dans l'attente que montre le panneau de la cloche.
Cliquer une entrée déclenche son action `default`, ses autres actions restent utilisables, et une notification que
son application retire elle-même quitte le panneau seule. L'autre voie, une copie morte du texte, aurait fait un
journal sans « Ouvrir » fiable et aurait laissé un mail lu ailleurs affiché comme à lire, ce que JuneI ne voulait
pas (« Si pas effacées, pas traitées »). Contrepartie : un programme qui attend la fermeture de sa notification attend
qu'elle soit traitée, et rien ne survit à la fin de la session. Épreuve sur bus privé avant la fiche : une action
invoquée vingt secondes après la carte est reçue par `notify-send --wait`. Essais : `PileTest`, `AttenteTest`,
`CentreTest` (`test_action_depuis_l_attente`).

*Touché : `coque/Notifications/Pile.qml`, `Attente.qml`, `Attendue.qml`, `Centre.qml`.*

### D177 · Tout est gardé, sauf exclusions

17 novembre 2026 · L2-67. Le panneau ne liste que ce qui doit être lu, sans liste à cocher à l'avance : une
notification est gardée sauf si elle porte l'indice `transient`, si son urgence est basse, ou si son application a été
retirée par « Ne plus garder » (réversible dans la page Notifications de Paramètres). L'application est identifiée par
`desktopEntry`, à défaut par `appName` ; une application anonyme ne peut pas être retirée, ce qui ferait taire toutes
les anonymes. Les notifications de connexion de la coque portent l'indice `transient` (`notify-send -e`) : elles
tombent sous la règle générale au lieu d'une exception par nom. Les règles tiennent en fonctions pures
(`garde.js`). Essais : `GardeTest`, `CentreTest.test_notification_de_la_coque`.

*Touché : `coque/Notifications/garde.js`, `EtatNotifications.qml`, `coque/Reseau/NotificationsReseau.qml`.*

### D178 · « Ne pas déranger » retient les cartes, pas les urgences

17 novembre 2026 · L2-67. Sous « ne pas déranger », aucune carte ne s'affiche : les notifications gardées entrent
directement dans le panneau et le nombre de la cloche monte ; les autres sont fermées aussitôt. Une notification
critique s'affiche tout de même en carte (une batterie à 5 % ne se retient pas). À la désactivation, rien ne repasse
en carte. L'état est unique (`EtatNotifications`), persistant (`notifications.json` du dossier d'état de la coque) et
exposé par l'IPC (`notifications basculerNePasDeranger`) ; la bascule du panneau, le clic droit sur la cloche et la
page de Paramètres le lisent et l'écrivent tous. Essais : `EtatNotificationsTest`, `PileTest.test_ne_pas_deranger`.

*Touché : `coque/Notifications/EtatNotifications.qml`, `Pile.qml`, `coque/Barre/Notifications.qml`.*

### D179 · Le panneau survit au rechargement de la coque

17 novembre 2026 · L2-67. À chaque `make install`, Quickshell recharge la coque et le serveur réémet les notifications
encore suivies. Celles qui attendaient dans le panneau y retournent sans repasser en carte : leurs identifiants sont
tenus dans un `PersistentProperties` (`MemoireAttente`), que Quickshell transmet à la génération suivante. Deux
relevés sur bus privé fixent la manière : seuls les objets de la filiation de la racine sont rechargés (une mémoire
tenue par une propriété, comme l'attente de la pile, renaît vide), et une valeur JavaScript libre ne passe pas d'un
moteur à l'autre (« JSValue can't be reassigned to another engine ») : la mémoire est un enfant direct de la racine,
déclaré avant le Centre, et sa liste est typée (`list<int>`). Essai : `CentreTest.test_rechargement_garde_l_attente`.

*Touché : `coque/Notifications/MemoireAttente.qml`, `coque/shell.qml`.*

### D180 · Le panneau est une presqu'île latérale de bord

17 novembre 2026 · L2-67. Le panneau des notifications prend la forme de la presqu'île, couchée contre le bord droit
sous la barre : même verre (`glass.presquile`), mêmes évasements et même rayon, mêmes ressorts et seuils d'ouverture
(D124). Il n'est pas visible au repos et garde une hauteur minimale de 320 px, même vide (choix de JuneI sur la
maquette `cloche/panneau-v1`). Le tracé latéral est celui de l'encoche du haut, transposé point par point
(`encoche.js`, `tracerLateral`) : aucune courbe recopiée. La fenêtre de calque garde une taille constante, seule la
forme bouge (D132, D134). Comme `PanelWindow` ne se compile pas sous la plateforme offscreen des essais, la fenêtre vit
dans son propre fichier (`CalquePanneau`), créé à la demande par la logique (`FenetrePanneau`), et la forme animée
(`FormePanneau`) s'éprouve seule. Essais : `EncocheTest`, `FenetrePanneauTest`, `FenetrePanneauStatiqueTest`.

*Touché : `coque/Presquile/encoche.js`, `Encoche.qml`, `coque/Notifications/FenetrePanneau.qml`, `CalquePanneau.qml`,
`FormePanneau.qml`, `Panneau.qml`, `tokens.toml` (`[cloche]`, `[panneau]`, calque `dunei-panneau`).*


### D181 · Recette de la cloche : un libellé d'état, rien sur la cloche sous « ne pas déranger »

17 novembre 2026 · L2-67, recette à l'écran. JuneI juge confus le libellé de la bascule du panneau : un titre
« Ne pas déranger » en gras au-dessus de « Désactivé » ou de « Activé : les cartes sont retenues » se lit comme l'état
présent alors que les notifications sont actives. La bascule ne porte plus qu'un libellé, l'état présent :
« Notifications actives » ou « Ne pas déranger », passant de l'un à l'autre en fondu croisé ; la page de Paramètres dit
« Activé » ou « Désactivé ». Sous « ne pas déranger », la cloche barrée ne porte ni nombre ni boule : l'utilisateur a
choisi de ne pas être sollicité, la cloche ne le relance pas ; les entrées restent au panneau. Les chiffres de la
pastille penchaient en bas à droite : ils étaient centrés sur leur boîte de ligne, qui compte les descendantes et les
approches ; ils sont désormais centrés sur leur dessin, mesuré par `TextMetrics`. Une seconde recette les a encore trouvés trop bas : la position était arrondie au pixel logique, ce qui, à l'échelle 1,25 de l'écran, les décalait d'environ 0,75 px physique ; sans cet arrondi, le « 1 » relevé au pixel sur la barre est centré à un demi-pixel physique près. L'ouverture
d'une application au clic sur son entrée n'a pas pu être éprouvée sur un vrai courriel ; la PR est validée et on y
reviendra au besoin. Essais : `PanneauTest.test_bascule`, `PageNotificationsTest`, `RelanceTest.test_cloche_etats`,
`RelanceTest.test_chiffres_centres`.

*Touché : `coque/Notifications/Panneau.qml`, `PageNotifications.qml`, `coque/Barre/Notifications.qml`,
`PastilleCloche.qml`, bible (annexe E, 0.37).*

### D182 · La bascule du panneau dit les notifications, pas « ne pas déranger »

17 novembre 2026 · L2-67, retour après fusion. JuneI trouve la bascule à glyphe du panneau peu intuitive : allumée,
elle signifiait « ne pas déranger », sous une lune, alors qu'une bascule allumée se lit comme un service qui marche
(« activé doit impliquer notifications activées, sinon ne pas déranger »). Elle dit désormais les notifications :
allumée quand elles sont actives, sous la cloche ; éteinte sous « ne pas déranger », sous la cloche barrée, le glyphe
passant de l'une à l'autre en fondu croisé au ressort `state`. Le libellé d'état unique de D181 ne change pas. Le
glyphe de l'état n'a plus qu'une source, `EtatNotifications.icone`, que lisent la cloche de la barre et la bascule ;
la correspondance quitte `coque/Barre/icones.js`. La Bascule gagne l'option `fondu`, sur le modèle de l'élément de
barre : un glyphe qui dit un état passe en fondu croisé. Celui du Bluetooth la prend aussi, celui du Wi-Fi non,
puisqu'il suit la force du signal. Essais : `PanneauTest.test_bascule`, `EtatNotificationsTest.test_icone`,
`CoqueComposantsTest.test_bascule_fondu`.

*Touché : `coque/Notifications/Panneau.qml`, `EtatNotifications.qml`, `coque/Composants/Bascule.qml`,
`coque/Barre/Notifications.qml`, `icones.js`, `coque/Bluetooth/PopoverBluetooth.qml`, bible (annexe E, 0.38),
backlog (version 1.57), notes de direction (version 1.52).*

### D183 · Le panneau mène aux réglages des notifications

17 novembre 2026 · L2-67, retour après fusion. JuneI relève que la page Notifications de Paramètres n'est pas
accessible depuis le panneau. Le panneau prend un pied, comme le popover de réglage rapide (D105) : sous un filet
translucide (`material.glassLine`), l'action en texte seul « Réglages des notifications… », qui ouvre la page
Notifications et demande la fermeture du panneau. La fenêtre Paramètres attend le repli du panneau, contextuel du
registre Overlays, comme elle attend celui d'un popover (D174). La liste défile désormais entre l'en-tête et la
bascule, en haut, et le pied, en bas ; la rangée suit « Tout effacer » dans l'ordre de tabulation. Essais :
`PanneauTest.test_reglages`, `FenetrePanneauTest.test_reglages_ferme`.

*Touché : `coque/Notifications/Panneau.qml`, `FormePanneau.qml`, coques d'essai du panneau et de sa fenêtre, bible
(annexe E, 0.38), backlog (version 1.57), notes de direction (version 1.52).*

### D184 · La page Notifications suit le sens du panneau

17 novembre 2026 · L2-67, retour après fusion. Une fois la bascule du panneau retournée (D182), l'interrupteur
« Ne pas déranger » de la page Notifications de Paramètres restait allumé quand le mode était actif : un même état
aurait été allumé à un endroit et éteint à l'autre. JuneI veut le même sens partout. L'interrupteur quitte sa carte
pour la carte d'en-tête, comme celui du Wi-Fi : allumé, les notifications sont actives, et la phrase d'état dit
« Actives » ; éteint, elle dit « Ne pas déranger ». La carte « Ne pas déranger » et son texte d'aide disparaissent ;
la recherche « Ne pas déranger » mène à l'en-tête. La phrase d'état de la carte d'en-tête passe désormais de l'une à
l'autre en fondu croisé au ressort `state`, pour toutes les pages. En l'éprouvant, l'essai a montré qu'un nom tenu
par liaison pouvait se mettre à jour avant le gestionnaire de changement, qui lançait alors un fondu entre deux
textes identiques à la création : la carte d'en-tête et la Bascule tiennent ce nom à la main, initialisé à la fin de
la construction, et ne fondent jamais deux textes identiques. Essais : `PageNotificationsTest`
(`test_interrupteur_dans_les_deux_sens`, `test_phrase_en_fondu`, `test_atteindre`).

*Touché : `coque/Notifications/PageNotifications.qml`, `coque/Parametres/EnTetePage.qml`,
`coque/Composants/Bascule.qml`, coque d'essai de la page, bible (chapitre 7 et annexe E, 0.38), backlog (version
1.57), notes de direction (version 1.52).*

### D185 · La voix des notifications est celle de KDE Ocean ; la voix propre de DuneI attend le lot 5

17 novembre 2026 · L2-68. JuneI voulait une voix inspirée de Dune et de l'introduction de *The Odyssey* : une
corde ancienne, grave, sablonneuse. Quatre tours de synthèse ont été écoutés : des cordes pincées en Karplus-Strong
(« trop guitare »), puis une lyre en boyau, à la frisure de chevalet et au grain de sable, en trois registres (« trop
aigu », « beaucoup trop grave », puis « on n'y est pas »). Le timbre et la brièveté plaisaient ; la synthèse n'a pas
convaincu. JuneI s'est arrêté sur KDE Ocean, du paquet `ocean-sound-theme` (CC-BY-SA-4.0, non copié dans le dépôt).
À la première écoute réelle dans la coque, il a inversé les deux voix : `dialog-warning`, bref et discret, devient
l'Arrivée ; `message-new-instant`, plus long et plus intéressant, l'Urgence, parce qu'il donne envie d'aller voir.
La maquette, les générateurs et les pistes (cielago, sietch, dunes chantantes, une tonalité par machine…) sont gardés
dans l'atelier, `maquettes/son-notifications/`, pour L5-31.

*Touché : `tokens.toml` (table `[son]`), `paquets.toml`, fiche de conception (1.0), bible (annexe E, 0.39), backlog
(L2-68, L5-31, version 1.58), carnet (1.48), notes de direction (1.53).*

### D186 · `pw-play`, sans enregistrer de volume pour le rôle Notification

17 novembre 2026 · L2-68. Le repérage a comparé `pw-play`, `SoundEffect` de Qt Multimedia et libcanberra.
`SoundEffect` ajoutait 52 Mo à la mémoire résidente de la coque ; libcanberra n'est plus entretenu. `pw-play`
(paquet `pipewire-audio`) coûte environ 84 ms de lancement, un processus par son, et ne bloque rien. Il joue au rôle
Notification, sur la sortie par défaut, à son volume et sous sa sourdine ; le curseur de la carte « Son » s'y
multiplie par `--volume`. L'épreuve a montré que WirePlumber 0.5.19 (`node/state-stream.lua`) enregistre ce volume
sous la clé commune `Output/Audio:media.role:Notification`, et l'impose ensuite à toutes les notifications sonores du
système : la propriété `state.restore-props = false` l'en empêche. L'attaque des sons, après la mise en veille de la
sortie, est entière sur les haut-parleurs comme au casque Bluetooth. Un lecteur absent ne bloque rien et n'est
journalisé qu'une fois par session.

*Touché : `coque/Notifications/son.js` (commande), `Voix.qml`, `Centre.qml`, carnet (1.48).*

### D187 · La capacité « sound » n'est pas annoncée, mais `suppress-sound` est respecté

17 novembre 2026 · L2-68. Annoncer « sound » dirait aux applications que le serveur joue leurs sons
(`sound-file`, `sound-name`) ; DuneI n'en joue aucun, pour garder une seule voix cohérente. La capacité reste donc
absente de `GetCapabilities`. L'indice `suppress-sound`, lui, fait taire la voix de DuneI : une application qui joue
son propre son le demande ainsi. Essais : `SonTest.test_suppress_sound`, `CentreTest.test_suppress_sound`,
`CentreTest.test_pas_de_capacite_son`.

*Touché : `coque/Notifications/son.js`, `Centre.qml` (en-tête).*

### D188 · Un repli finit d'un seul geste

17 novembre 2026 · L2-68, recette de la carte « Son ». JuneI a refusé trois fois le repli de la rangée Volume :
sans animation, puis en deux temps, puis « la ligne se replie, puis la barre grise de séparation disparaît ». Il a
vu le même défaut au repli du réseau actuel de la page Wi-Fi. Trois causes : dans une carte, la mise en page
(`ColumnLayout`) lit la hauteur implicite, pas la hauteur, et la carte sautait à la fin ; le ressort `reveal`, presque
critique, traînait 200 à 300 ms sur ses derniers pixels ; le contenu, rogné par le bas, gardait son filet du haut
jusqu'à la fin. Désormais, une rangée qui se replie dans une carte anime sa hauteur implicite ; le contenu est calé
en bas et remonte sous ce qui le précède ; le ressort se pose quand il reste moins de `popover.rest_threshold_px`
(0,5 px) à parcourir. Le dépliant de réseau (`DepliantReseau`) suit la même règle. Essais :
`PageNotificationsTest.test_couper_replie`, `ReseauParametresTest.test_repli_sans_traine`.

*Touché : `coque/Notifications/PageNotifications.qml`, `coque/Reseau/DepliantReseau.qml`, coques d'essai de la page
et de Paramètres, bible (section dépliable, 0.39).*

### D189 · « Ouvrir » sans action de l'application : amener ou lancer, sur une identification sûre

17 novembre 2026 · L2-69. Quand une application n'envoie pas d'action `default`, la coque propose son propre
« Ouvrir ». JuneI a retenu trois choses. D'abord l'ordre : L2-69 avant le lanceur (L2-16), parce que le module qui
trouve, amène et lance une application lui sert ensuite tel quel. Ensuite, si l'application est déjà ouverte, sa
fenêtre la plus récemment utilisée reçoit le focus au lieu d'une seconde instance. Enfin, l'identification est
prudente (approche A) : id de l'entrée de bureau, `StartupWMClass`, puis nom affiché égal à `appName`, sans casse.
Ouvrir la mauvaise application serait pire que ne rien ouvrir : une table de substitutions à la manière d'end-4
(approche B) attendra qu'une application précise résiste. L'activation par le protocole Wayland (approche C) est
écartée, Hyprland pouvant l'ignorer et la coque passant partout par `Hyprland.dispatch`. Le focus passe par
`hl.dsp.focus` sur l'adresse de la fenêtre, éprouvé sur caladan (bascule de bureau comprise). Le lancement passe par
`uwsm app`, comme les raccourcis, pour que l'application ne vive pas sous la coque. Les entrées masquées et celles de
terminal ne sont jamais retenues. Quickshell ne lit les entrées de bureau et les fenêtres qu'au premier accès, en
asynchrone : le module les amorce dès sa création, et la carte relit son « Ouvrir » par une liaison réactive.

La relecture a montré que le relevé d'usage de Hyprland (`focusHistoryID`) n'est relu par Quickshell qu'au
rafraîchissement : la coque tient donc elle-même la liste des fenêtres activées, la plus récente en tête, et ne
retombe sur le relevé de Hyprland que pour une fenêtre qu'elle n'a pas vue passer. En recette, JuneI a perdu une
notification d'un clic malencontreux : D162 voulait qu'un clic ferme la carte. Désormais, un clic sur la carte ouvre
l'application (son action `default` ou l'« Ouvrir » de DuneI) ; sans rien à ouvrir, la carte finit comme à
l'échéance, et une notification gardée passe au panneau au lieu d'être perdue. Fermer une carte sans l'ouvrir passe
par l'échéance, en attendant une petite croix au survol (L2-70).

*Touché : `coque/Applications/`, `coque/Notifications/EtatNotifications.qml`, `CorpsNotification.qml`,
`Attente.qml`, `Pile.qml`, tests `test_applications`, `CarteTest` et `PileTest`, carnet (1.49), fiche
`docs/superpowers/specs/2026-11-17-ouvrir-dunei-design.md`.*


### D190 · Le lanceur d'applications de la coque remplace wofi

19 novembre 2026 · L2-16. `SUPER + R` ouvre désormais le lanceur de la coque (overlay d'attention, voile, clavier
exclusif), appelé par `qs ipc -c dunei call lanceur basculer` depuis le rôle `lanceur` de `roles.lua`. JuneI voulait
plus qu'une liste : un lieu mis en scène d'où l'on lance une application, retrouve une fenêtre, exécute une commande
DuneI ou fait un calcul et une conversion, sans quitter le clavier. Les maquettes v1, jugées « un peu trop sobres », ont
cédé la place à la v3 : l'accueil de la mise en scène S (« Fréquentes », « Suggestions ») et la scission de la mise en
scène A (liste à gauche, aperçu à droite). Entrée fait toujours la même chose, l'action principale de la ligne
choisie ; les fenêtres ouvertes d'une application sont ses actions, jamais des lignes concurrentes. Les calculs et
conversions passent par `qalc` (paquet `libqalculate`) : la saisie n'est envoyée que si elle commence par un chiffre,
« ( », « - », « + », « . », « , » ou un symbole monétaire, afin que « python3 » ou « 7zip » ne partent jamais chez
`qalc` ; en contrepartie « sqrt(2) » n'est pas calculé et « 10km » doit s'écrire « 10 km ». L'ordre des rôles de
l'accueil est celui de la fiche (navigateur, terminal, fichiers), lu par nom de rôle ; quand un résultat atteint une
pertinence de préfixe, les résultats de simple sous-séquence sont écartés. wofi est désinstallé
(`sudo pacman -Rns wofi`) et ne figure plus dans `paquets.toml`. Le lanceur réutilise le module
`coque/Applications` de D189.

*Touché : `coque/Lanceur/`, `config/hypr/donnees/roles.lua`, `paquets.toml`, tests `test_lanceur`, carnet (1.50), bible
(0.40), fiche `docs/superpowers/specs/2026-11-19-lanceur-design.md` (1.2).*

### D191 · L'accent de sélection n'appartient qu'à l'élément sous le curseur

20 novembre 2026 · L2-16, recettes 2 et 3. JuneI a relevé deux façons de montrer le curseur dans une même vue, et un
accent posé sur des éléments qui n'étaient pas sélectionnés. La règle, qui vaut pour toute la coque et non pour le seul
lanceur : l'accent de sélection n'appartient qu'à l'élément sous le curseur, et une vue montre le curseur d'une seule
façon. Dans le lanceur, les médaillons et les puces sont marqués de la même manière ; les boutons de l'aperçu sont
neutres et ne portent aucun curseur quand la sélection est dans la liste ; la ligne retenue, quand le curseur passe
dans l'aperçu, reste visible en fond neutre (le « sélectionné inactif » de la bible). Les indicateurs ne sont pas des
sélections et gardent leur accent : le point d'une application dont une fenêtre est ouverte, les lettres trouvées par
la recherche (JuneI a confirmé ces oranges à la recette 3). Le rouge de confirmation reste, c'est une action
destructrice (bible). Les autres modules de la coque n'ont pas été revus contre cette règle : c'est une ligne de
backlog (L2-73).

*Touché : `coque/Lanceur/`, bible (0.40, « Les six états »).*

### D192 · Le calque d'attention apparaît en fondu, porté par le compositeur

20 novembre 2026 · L2-16, recette 2. Le flou du fond s'allumait d'un bloc dès que l'opacité du calque franchissait le
seuil `ignore_alpha` : JuneI voyait un flou brut avant que le cadre ne paraisse. La cause : le style d'apparition
`popin` de Hyprland, qui étendait le flou avec le calque. Le calque `dunei-attention` reçoit donc le style `fade`
(`glass.fondu`), et le compositeur porte seul le fondu d'entrée et de sortie, flou compris. La règle touche aussi
`FenetreAttention` (la galerie de fonds), qui perd son `popin` : le coût est accepté, la cohérence des overlays
d'attention valant mieux.

*Touché : règles de calque Hyprland générées, `coque/Lanceur/FenetreLanceur.qml`, carnet (1.50).*

### D193 · Le cadre monte depuis le bas de l'écran, au ressort `window`, et sort en fondu sur place

20 novembre 2026 · L2-16, recette 2. Avec `page_rise` (6 px), la montée était invisible, et un défaut d'ordre
d'initialisation l'annulait même tout à fait : `FenetreLanceur` posait la cible de ses ressorts avant que le `Ressort`
enfant ne fût prêt, qui l'ignorait puis se posait d'un coup sur sa cible. Le cadre entre désormais par une translation
depuis le bas de l'écran, au ressort `window`, comme le panneau de Paramètres (`slide bottom`, D172). La sortie est un
fondu sur place, sans mouvement : un cadre qui repart vers le bas se lirait comme un second geste. Les ressorts sont
posés après leur complétion.

*Touché : `coque/Lanceur/FenetreLanceur.qml`, bible (« Mouvement »).*

### D194 · Les actions du lanceur partent après le retrait du calque

20 novembre 2026 · L2-16, recette 1. Lancer, amener ou exécuter ferme le lanceur ; si l'action partait avant le retrait
du calque, la surface qui s'ouvre aurait pris le focus, puis le calque, toujours à clavier exclusif, le lui aurait
repris. L'action n'est donc lancée qu'à l'évènement `closelayer` de Hyprland, une fois le calque retiré : la fenêtre
ouverte garde le clavier. Le lanceur expose `clavierExclusif` (vrai par défaut) pour que la coque d'essai puisse le
désactiver et piloter la saisie par IPC sans prendre le clavier de la machine.

*Touché : `coque/Lanceur/`, tests `test_lanceur`.*

### D195 · Les plaques de sélection du lanceur n'ont pas d'ombre

20 novembre 2026 · L2-16, recette 2. JuneI a vu l'ombre des plaques tomber vers le bas seulement. Le choix était
entre aucune ombre et une ombre tout autour ; la sobriété a tranché : aucune. Le relief se limite au reflet et au
liseré de la matière « Doux ». Le coût est un relief un peu moins marqué.

*Touché : `coque/Lanceur/`.*

### D196 · Navigation spatiale de l'aperçu et « Nouvelle fenêtre » pour toute application

20 novembre 2026 · L2-16, recette 1. Dans la scission, les flèches suivent l'ordre visuel : → depuis la liste entre dans
l'aperçu, ← au bord de l'aperçu ramène la sélection à la liste, au ressort, et ↑ ↓ passent d'une rangée à l'autre ; Tab,
Maj+Tab et Échap restent des chemins de retour. Les vignettes de fenêtres sont lues par rangée logique. JuneI a aussi
demandé de pouvoir ouvrir une seconde fenêtre de n'importe quelle application : l'aperçu porte un bouton « Nouvelle
fenêtre », qui lance l'action `new-window` de l'entrée de bureau si elle la déclare, sinon relance l'application, et
Ctrl+Entrée le déclenche depuis la liste. Coût : un bouton de plus, et un rappel « Ctrl ↵ » affiché tant que le curseur
n'est pas sur ce bouton ; sous le curseur, Entrée suffit et seul ↵ s'affiche (relecture finale). Restent à polir (sans
décision) : l'espace réservé au rappel ↵ sur les boutons neutres, et l'instabilité rare de deux essais de clavier, non
reproduite en six passages.

*Touché : `coque/Lanceur/`, tests `test_lanceur`.*

## 2026-11-21 — Le curseur dans toute la coque (L2-73)

### D197 · Un arbitre du curseur par vue, une seule marque : la plaque d'accent plate

21 novembre 2026 · L2-73, recette avec JuneI. D191 posait la règle ; L2-73 l'applique à toute la coque et la loge
dans les composants partagés, pour que les modules suivants, le sélecteur de fenêtres (L2-17) en tête, la respectent
d'office. JuneI a retenu l'option A : la marque du curseur est, partout, la plaque d'accent du lanceur (aplat
`color.accent`, texte et icône en `onAccent`, icône en variante pleine), plate et sans ombre (D195), que le curseur
vienne de la souris ou du clavier. Le survol et le focus clavier ne se montrent donc plus de deux façons : l'anneau
de focus (`AnneauFocus`) et les contours intérieurs des rangées disparaissent, le fond neutre du survol aussi. Une vue
(une fenêtre, barre latérale comprise, ou un popover entier) porte un arbitre, `VueCurseur`, déclaré sur sa racine
(`dnVue`) et retrouvé par remontée ; il retient l'unique porteur du curseur, et le dernier mouvement, souris ou
clavier, l'emporte : une vue ne montre jamais deux plaques. Dans une liste, la plaque glisse d'une ligne à l'autre au
ressort `reflow` (le composant `Plaque` quitte le lanceur pour `coque/Composants`) ; sur un élément isolé, elle paraît
et s'efface au ressort des états. Hors du curseur, la ligne retenue d'une liste et la page courante de la barre
latérale de Paramètres restent en fond neutre (le « sélectionné inactif »), sans ombre. Les états ne sont pas des
sélections : un popover ouvert (icône de la barre à l'accent), un appareil audio actif, un réseau ou un VPN connecté
(médaillon neutre, glyphe à l'accent autonome), le bureau courant, un contrôle allumé (interrupteur, bascule, case,
radio), une jauge ou une progression sont des indicateurs, qui gardent leur accent sans jamais prendre la forme de la
plaque. Sans arbitre, un `Etat` retombe sur la règle locale (survol ou focus clavier). Deux exceptions demeurent : le
lanceur, où le survol ne déplace pas le curseur parce que la vue se pilote au clavier, et `Liste`, qui ne reprend pas
le curseur au simple retour du focus clavier après un survol, comme le documente la barre latérale de Paramètres
(« le curseur reste où il est ») ; la plaque y reparaît à la touche suivante. Le cadre de mise en évidence d'un réglage
atteint par la recherche, qui empruntait le contour de focus, devient un voile `color.accentDiscret`, pour ne pas
ressembler au curseur (D198).

*Touché : `coque/Composants/` (`VueCurseur`, `Etat`, `etats.js`, `Plaque`, `Liste`, `Rangee`, `ReglageLigne`,
`Depliable`, `Onglet`, `Onglets`, `Medaillon`, retrait d'`AnneauFocus`), `coque/Lanceur/`, `coque/Parametres/`,
`coque/Reseau/`, `coque/Notifications/`, `coque/Audio/`, `coque/Bluetooth/`, `coque/Energie/`, planche, tests
`test_coque_composants`, `test_parametres`, `test_reseau`, `test_notifications`, bible (0.41), fiche
`docs/superpowers/specs/2026-11-20-curseur-coque-design.md`.*

### D198 · Contrôles isolés sous la plaque, inversion sur la plaque, destructif en rouge, jeton `evidence`

21 novembre 2026 · L2-73. Sans anneau de focus, un contrôle qui n'a ni rangée ni plaque naturelle (la bascule Wi-Fi
d'un en-tête, un interrupteur isolé, un bouton texte comme « Actualiser ») ne montrerait plus son focus clavier par
rien. Le composant `ZoneCurseur` l'enveloppe : survolée ou focalisée au clavier, tant que le contrôle est actif, elle
prend le curseur de sa vue et peint derrière lui l'aplat de la plaque, au rayon `radius.control`, en débordant de
`space.scale[0]` sans changer la mise en page ; un contrôle désactivé ne prend jamais le curseur. Dans Paramètres, le
curseur au clavier se pose sur la rangée qui porte le contrôle (`ReglageLigne`), même pour un curseur de valeur, une
jauge, un compteur ou un déroulant ; un champ de saisie n'a pas de plaque, son caret le marque. Les boutons principaux
et les boutons texte, orange au repos jusque-là (« Rejoindre », « Ajouter », « Actualiser », « Remettre », actions des
notifications), deviennent neutres au repos et ne prennent l'accent que sous le curseur. Un contrôle allumé posé sur
une plaque s'inverse (piste en `onAccent`, bouton ou glyphe à l'accent), comme les coches blanches des menus de macOS
sur la surbrillance ; sinon l'orange se perdrait sur l'orange. Les suffixes des rangées (chevrons, compteurs, débits)
prennent les encres de la plaque, et une jauge coupée s'évide sur la plaque par son opacité, sans couleur dérivée. Une
action destructrice (« Oublier », « Effacer ») écrit son texte en `color.error` au repos ; sous le curseur, elle se
remplit de `color.error` comme la puce de confirmation du lanceur, parce que du texte rouge sur une plaque orange
serait illisible. Enfin, le voile de mise en évidence de Paramètres monte jusqu'à l'opacité d'un jeton nouveau,
`[reglages] evidence = 0.32` : c'est une opacité et non une couleur, posée sur `color.accentDiscret`, et son rôle est
distinct de celui du voile de la galerie de fonds, qu'on n'a donc pas réemployé. S'il déplaisait, le retour au voile
de la galerie tiendrait en une ligne.

*Touché : `coque/Composants/` (`ZoneCurseur`, `Bouton` : `danger`, `plat`, `teinte`, `Interrupteur`, `Bascule`,
`Case`, `Radio`, `Jauge`, `Curseur`, `Compteur`, `Deroulant`, `Valeur`), `coque/Reseau/`, `coque/Notifications/`,
`coque/Parametres/ConteneurPage.qml`, `tokens.toml` (`[reglages] evidence`), golden `coque-tokens.json`, tests
`test_coque_composants`, `test_quickshell_emitter`, `test_reseau`, `test_notifications`, bible (0.41).*

### D199 · Popovers et panneau des notifications sans plaque autour des petits contrôles ; texte des rangées sans retard

21 novembre 2026 · L2-73, recette avec JuneI. À l'écran, la plaque d'accent posée autour d'un petit glyphe, d'une
bascule ou d'une jauge dans un popover s'est révélée lourde et masquait le contrôle qu'elle devait désigner. Dans les
popovers Audio, Bluetooth et Réseau, et dans le panneau des notifications, ces contrôles ne portent donc aucune plaque,
ni au survol ni à la pression : leur `ZoneCurseur` prend `marque: false`, n'est plus qu'une enveloppe neutre, ne prend
pas le curseur de la vue et ne relaie plus la pression du contrôle, qui garde son propre survol. Les rangées de ces
popovers gardent la plaque. Compromis accepté par JuneI : ces contrôles n'ont plus de marque visible au focus
clavier (tabulation) ; les popovers se pilotent d'abord à la souris, et la navigation au clavier n'y a pas été ajoutée
(fiche, non-objectifs). Pour la même raison, `Bouton` reçoit `marque: false` : « Tout effacer », en haut du panneau
des notifications, redevient un lien rouge en texte seul, sans plaque, car la plaque pleine collait au bord de
l'écran. Enfin, le texte d'une rangée doit suivre le survol sans retard : `Etat.texteCible` donne la couleur visée
directement, et le ressort de couleur du texte vise cette cible, jamais un autre ressort de couleur ; deux ressorts
enchaînés faisaient traîner le libellé derrière la plaque.

*Touché : `coque/Audio/PopoverAudio.qml`, `coque/Bluetooth/PopoverBluetooth.qml`, `coque/Reseau/PopoverReseau.qml`,
`coque/Notifications/Panneau.qml`, `coque/Composants/ZoneCurseur.qml`, `Bouton.qml`, `Etat.qml`, tests
`test_coque_composants`, `test_notifications`, bible (0.41).*

## 2026-11-21 — Sélecteur de fenêtres (L2-17)

### D200 · Le relâchement de SUPER vu par la coque, chaque Tab porté par un raccourci global

21 novembre 2026 · L2-17, essai sur caladan puis mesure du constructeur. Le geste tenu exige de voir le relâchement
de SUPER. Deux voies ont été éprouvées par une coque jetable sur le vrai `SUPER + Tab` (fiche, section « Détection du
relâchement de SUPER ») : une sous-carte (submap) de Hyprland avec une liaison `release` sur `Super_L`, et un calque de
la coque à clavier exclusif. La sous-carte n'a jamais vu le relâchement, la documentation de Hyprland précisant qu'une
liaison `release` sur une touche de modification ne se déclenche que hors combinaison ; de plus, `SUPER + SHIFT + Tab`
y déclenchait la liaison de `SUPER + Tab`. Le calque, lui, a reçu le relâchement de `Key_Meta` à chaque geste, y
compris sur un tap de 46 ms. La voie de la coque est donc retenue : le calque prend le clavier exclusif dès le premier
Tab, avant même d'être visible.

Les Tab suivants, SUPER tenu, restent interceptés par la liaison de Hyprland : chacun doit donc atteindre la coque sans
délai perceptible. Deux transports ont été mesurés, dix fois chacun, depuis le dispatch de Hyprland (`hyprctl eval`)
jusqu'à l'appel de `Selecteur.avancer` : le raccourci global de Quickshell (`GlobalShortcut`, lié par
`hl.dsp.global("dunei:selecteur")`), médiane 6 ms (de 5 à 7 ms) ; `qs ipc` lancé par le compositeur (`exec_cmd`),
médiane 33 ms (de 32 à 35 ms) ; `qs ipc` lancé depuis un shell, médiane 24 ms (de 23 à 25 ms). Le trajet du clavier au
compositeur, commun aux deux voies, n'a pas été mesuré, faute de clavier virtuel sur la machine. Le raccourci global
est retenu : il ne lance aucun processus par touche et il est le plus rapide. L'action `suivante` et
`hl.dsp.window.cycle_next` disparaissent au profit d'une action `global`, qui exige un paramètre `raccourci`.

Le `GlobalShortcut` est déclaré dans `coque/shell.qml`, et non dans le singleton `Selecteur` : deux clients Quickshell
qui inscrivent la même paire `appid:nom` font planter le second, et une coque d'essai qui charge le singleton ferait
tomber la coque de la session. La coque d'essai n'en déclare donc aucun et se pilote par IPC.

*Touché : `config/hypr/donnees/raccourcis.lua`, `config/hypr/modules/clavier.lua`, `coque/shell.qml`,
`coque/Selecteur/`, tests `test_hyprland_clavier`, `test_selecteur`, carnet (1.52), fiche
`docs/superpowers/specs/2026-11-21-selecteur-fenetres-design.md`.*

### D201 · Dérogation du geste tenu ; `SUPER + SHIFT + Tab` non lié ; neutre pur limité à l'image

21 novembre 2026 · L2-17, tranché par JuneI. La grammaire des raccourcis de la bible veut que `SUPER` agisse ou
aille d'un seul appui. Le sélecteur y déroge : `SUPER + Tab` ouvre un geste tenu, où SUPER reste enfoncé, chaque Tab
avance d'une vignette et le relâchement de SUPER amène la fenêtre choisie. La dérogation est accordée parce que c'est
le geste que la main connaît de macOS et qu'il fait de l'aller-retour entre deux fenêtres le geste le plus court de la
session ; un tap bref ramène à la fenêtre précédente sans rien afficher. Pour ne pas entamer la grammaire
« `SUPER + Maj` emporte la fenêtre active », `SUPER + SHIFT + Tab` n'est pas lié au compositeur : sélecteur fermé, il ne
fait rien ; sélecteur ouvert, il n'agit que pendant le geste, où il arrive au calque en `Key_Backtab` et recule d'un
cran. Enfin, la règle « vignettes en neutre pur » de la bible vise l'image seule : la capture de chaque fenêtre
s'affiche telle quelle, sans teinte ni voile posés dessus, et les vignettes non choisies ne portent pas le voile de la
galerie de fonds. Le cadre en verre et la fenêtre schématique d'attente gardent les surfaces du thème déjà validées ;
aucune couleur nouvelle n'est introduite.

*Touché : `config/hypr/donnees/raccourcis.lua`, `coque/Selecteur/`, bible (0.42), fiche
`docs/superpowers/specs/2026-11-21-selecteur-fenetres-design.md`.*

### D202 · Une seule marque du curseur sans arbitre, survol gardé, lanceur retenu, calque invisible pendant le délai

21 novembre 2026 · L2-17, construction et relecture, recette validée par JuneI. Cinq choix de construction
précisent la fiche.

- **Une seule marque du curseur, sans `VueCurseur`.** La plaque d'accent plate suit `Selecteur.index` ; le survol de la
  souris, après un vrai mouvement du pointeur, écrit cet index, et un Tab le fait avancer : le dernier mouvement
  l'emporte, comme le veut D197. La vignette ne grandit à `galerie.echelle` et ne se soulève que si elle est choisie :
  le sélecteur pose `VignetteFenetre.survolActif: false`, car un soulèvement au survol indépendant de la plaque faisait
  voir deux curseurs (relecture de la tâche 4). L'arbitre `VueCurseur` que prévoyait la fiche, devenu sans objet
  puisque rien ne lisait son porteur, n'est pas utilisé.
- **Garde de survol.** Un pointeur immobile sous le cadre au moment où il apparaît ne vole pas la sélection posée au
  clavier : seul un mouvement réel du pointeur déplace la plaque. Un survol sans mouvement est ignoré, ce qui est le
  prix accepté.
- **Le lanceur retient son action différée.** Ouvrir le sélecteur ferme le lanceur (famille `attention` d'`Overlays`) ;
  le lanceur ne réalise son action différée que si aucun overlay d'attention n'est ouvert (`!Overlays.attention`), pour
  qu'elle ne parte pas sous le sélecteur.
- **Vignette partagée.** La vignette du lanceur est devenue `coque/Composants/VignetteFenetre.qml`, partagée par les
  deux modules ; elle gagne les propriétés `anneau` et `survolActif`. Le sélecteur pose `anneau: false` ; le lanceur
  garde son anneau d'aperçu, conformément à sa ligne de la bible.
- **Calque invisible pendant le délai.** Pendant les 150 ms de `delays.selecteur`, le calque est posé avec
  `HyprlandWindow.opacity` à 0 et un masque d'entrée vide ; une capture `grim` prise pendant le délai est identique à
  l'écran de base, sans voile ni flou. Le repli par un namespace distinct, que la fiche prévoyait à défaut, n'a pas été
  nécessaire.

Les jetons validés en recette sont `delays.selecteur = 150` dans `motion.toml`, et la table `[selecteur]` de
`tokens.toml` : hauteur des vignettes 140, largeur minimale 100, largeur maximale 320, écart 16. Recette à l'écran le
21 novembre sur caladan, bureaux 1 à 4 : tap bref, geste tenu, `SHIFT + Tab`, Échap, clic sur le voile, souris et
aspect ; verdict de JuneI : « tout est bon », sans correction.

*Touché : `coque/Selecteur/` (`Selecteur.qml`, `FenetreSelecteur.qml`, `CadreSelecteur.qml`, `selecteur.js`, essais),
`coque/Composants/VignetteFenetre.qml` (ex-`coque/Lanceur/Vignette.qml`), `coque/Lanceur/Lanceur.qml`,
`coque/Lanceur/Apercu.qml`, `coque/Theme/Theme.qml`, `motion.toml`, `tokens.toml`, émetteur Quickshell, golden
`coque-tokens.json` et `motion.json`, tests `test_selecteur`, `test_quickshell_emitter`, `test_motion_checks`,
`test_motion_generate`, bible (0.42), plan `docs/superpowers/plans/2026-11-21-selecteur-fenetres.md`.*

### D203 · Pas de sélecteur de bureaux

23 novembre 2026 · L2-18, retiré avant toute conception. JuneI ne veut pas de sélecteur de bureaux : `SUPER + 1…4`
reste la seule façon de changer de bureau, et les quatre bureaux restent sans teinte. La palette catégorielle garde
ses autres usages (étiquettes, coloration syntaxique, séries de données, types de périphériques). Le menu de
déconnexion (L2-23) devient la prochaine étape et reprend seul le moule du sélecteur de fenêtres.

*Documents touchés : backlog (1.65), bible (0.43), carnet (1.53), notes de direction (1.58).*

### D204 · Un socle `Scene` pour les overlays d'attention sans cadre

23 novembre 2026 · L2-23, fiche 1.1 puis construction. La primitive `Overlay` détruit sa fenêtre à la fermeture, sans
fondu de sortie : un menu bâti dessus aurait enfreint la règle « animer chaque état ». Le lanceur et le sélecteur de
fenêtres, eux, savent sortir en fondu, chacun avec son propre code. Le socle est donc tiré de leur moule en deux
composants de `coque/Composants/` : `Scene.qml`, le contrôleur (ouverture, registre `Overlays`, fenêtre chargée à la
demande, sortie en fondu, action différée jusqu'au retrait du calque), et `FenetreScene.qml`, la fenêtre (voile, flou
par instantané, cadre, fondu de sortie). Le menu de déconnexion en est le premier client ; le sélecteur et le lanceur
s'y rebrancheront à la reprise du sélecteur, plutôt que de recopier le moule une troisième fois. Une option
`Overlay` sans cadre a été écartée : elle aurait laissé le défaut du fondu de sortie.

*Touché : `coque/Composants/Scene.qml`, `coque/Composants/FenetreScene.qml`, tests `test_scene`, fiche
`docs/superpowers/specs/2026-11-23-menu-deconnexion-design.md`.*

### D205 · Menu sans plaque : bouton agrandi et teinté accent, autres gris, double appui, lettres

23 novembre 2026 · L2-23, maquette refaite deux fois et validée par JuneI. La fiche prévoyait la plaque d'accent plate
du curseur sous le bouton choisi, comme le sélecteur de fenêtres. JuneI l'a rejetée à l'écran : « le fond orange »
l'insupporte. Le menu n'a donc **aucune plaque** : le bouton sous le curseur, survolé ou choisi au clavier, est agrandi
de 1,15 autour de son centre et teinté `color.accent` dans le verre (recette de `material.thumb`), sans pousser ses
voisins ; les autres boutons sont gris, de même taille, en verre neutre (fond `color.controlOff` le jour, glyphe
`color.textSecondary`, libellé `bureau.texteClairSurvol`). L'accent est la seule couleur du menu : il n'y a plus de
teinte par bouton, et le champ correspondant disparaît de `actions.json` et de sa validation. L'arbitre `VueCurseur`
devient inutile puisqu'une seule marque existe. Les boutons sont des vignettes en verre, partagées avec la page
Paramètres sous le nom `VignetteVerre` (l'ancien nom aurait masqué la `Vignette` de la Galerie ; `Lueur` passe dans
`Composants/` avec elle). Une lettre d'accès par action (L, S, D, R, E) la déclenche.

Le double appui protège les trois actions destructrices (`confirmer: true`) : le premier appui **arme** le bouton, qui
reste agrandi, passe de `color.accent` à `color.error` et prend le libellé « Confirmer » ; le second exécute. Déplacer le
curseur ou fermer désarme. Verrouiller et Veille partent au premier appui. Les touches répétées sont filtrées : maintenir
E enfoncé n'arme ni n'exécute jamais deux fois, donc n'éteint jamais la machine. La relecture de la tâche 3 avait
relevé ce défaut critique d'auto-répétition.

*Touché : `coque/Deconnexion/` (`Deconnexion.qml`, `CadreDeconnexion.qml`, `deconnexion.js`, `actions.json`, essais),
`coque/Composants/VignetteVerre.qml`, `coque/Composants/Lueur.qml`, `coque/Parametres/`, `tokens.toml`, tests
`test_deconnexion`, bible (0.44), fiche du menu (1.2).*

### D206 · `SUPER + Échap` et le logo de la barre

23 novembre 2026 · L2-23. Deux entrées ouvrent le menu : un clic sur le logo Arch de la barre (`Barre/Logo.qml`, devenu
cliquable), qui bascule, et `SUPER + Échap`, ligne de `config/hypr/donnees/raccourcis.lua` qui appelle l'IPC de la
coque (`qs ipc -c dunei call deconnexion basculer`). La touche était libre, et la grammaire « `SUPER` agit ou va » est
respectée : un seul appui. Échap, un clic sur le voile ou l'ouverture d'un autre overlay d'attention ferment le menu.

*Touché : `coque/Barre/Logo.qml`, `config/hypr/donnees/raccourcis.lua`, `coque/shell.qml`, carnet (1.54).*

### D207 · `SUPER + ALT + M` gardé comme issue de secours

23 novembre 2026 · L2-23, à la demande de JuneI. `SUPER + ALT + M` (« Quitter la session », `uwsm stop` en un appui)
reste tel quel. Le menu est un composant de la coque : si Quickshell est tombé ou bloqué, il n'existe plus. Une issue
qui ne dépend pas de la coque est donc conservée, protégée d'un appui accidentel par la touche `ALT` (grammaire des
actions système de la bible).

*Touché : aucun fichier de code ; commentaire de `config/hypr/donnees/raccourcis.lua`, carnet (1.54).*

### D208 · Le lanceur ouvre le menu armé et perd sa confirmation

23 novembre 2026 · L2-23. Les commandes « Redémarrer » et « Éteindre » du lanceur n'exécutent plus `systemctl` derrière
un double Entrée : elles ouvrent le menu par l'IPC `deconnexion ouvrir(action)`, avec le bouton déjà sous le curseur et
armé. Le chemin de JuneI reste `SUPER + R`, « etei », Entrée, Entrée, mais la confirmation montrée est celle du menu.
Le mécanisme de confirmation du lanceur, sans client, disparaît : la puce perd sa variante `danger`, et le lanceur
résout ses commandes par `Sources.ligne(id)`, qui rend la ligne de commande d'une commande DuneI. Le calque qui apparaît
sous un pointeur immobile ne déplace pas le curseur, sans quoi l'ouverture armée aurait été désarmée à l'insu de
JuneI.

*Touché : `coque/Lanceur/` (`commandes.json`, `Puce.qml`, `Sources`), `coque/Deconnexion/`, tests `test_lanceur`,
fiche du lanceur (1.3).*

### D209 · Apparition depuis le centre et interface agrandie

23 novembre 2026 · L2-23, demandes de JuneI à la recette de la maquette. Le menu n'est pas une liste posée en bas de
l'écran comme le lanceur : il apparaît **depuis le centre**, de l'échelle 0,92 à 1 au ressort `window`, en fondu, et ne
monte plus. `Scene` gagne l'option `montee`, vraie par défaut (lanceur, sélecteur), que le menu pose à `false`.
L'interface est agrandie : cote 128, glyphe 56, libellés à l'échelon 4. JuneI avait demandé un écart de 36 ; la bible
borne l'espacement aux échelons de `spacing.scale`, dont 36 est absent, et l'écart est ramené à 32, au prix de quatre
pixels que l'œil ne distingue pas. Si JuneI tient au 36, il faudra l'ajouter à l'échelle plutôt que le poser en dur.

*Touché : `coque/Composants/Scene.qml`, `coque/Composants/FenetreScene.qml`, `tokens.toml` (`[deconnexion]`), tests
`test_scene`, `test_deconnexion`.*

### D210 · « Quitter Hyprland » remplace « Déconnexion »

23 novembre 2026 · L2-23, à la recette. L'action `deconnexion` du menu devient `quitter`, libellé « Quitter Hyprland »,
lettre Q. JuneI n'aura jamais plusieurs sessions utilisateur : l'action ne ramène pas à un écran de connexion où
choisir un autre compte, elle quitte réellement Hyprland par `uwsm stop`, et le libellé le dit. Le lanceur la trouve par
« quitter » ou « hyprland » (la commande garde les mots-clés session et logout). Son glyphe est le logo de Hyprland,
qui n'est pas dans Phosphor : la table des icônes gagne une section `[externes]`, que `make phosphor` ne touche pas et
que `phosphor.py` refuse de voir recouper un groupe Phosphor. Le logo est rendu monochrome (dégradé et couleurs propres
retirés) pour être recoloré comme un glyphe Phosphor ; c'est une marque déposée, utilisée selon la politique de
Hyprland. `sign-out` sort de la table et `system-log-out` du thème généré. La même recette a complété le masque de
saisie de la barre (logo et engrenage des Réglages), et noté qu'une icône neuve exige le redémarrage de la coque.

*Touché : `coque/Deconnexion/actions.json`, `coque/Lanceur/commandes.json`, `icones/correspondances.toml`,
`phosphor.py`, `generate_icones.py`, `coque/Barre/Barre.qml`, tests, carnet (1.55), fiche du menu (1.3).*

## 2026-11-23 — Sélecteur de fenêtres sur Scene (L2-80)

### D211 · Marquage du curseur du sélecteur : agrandi, les autres grisés

23 novembre 2026 · L2-80. La plaque d'accent orange sous la vignette choisie disparaît : JuneI l'avait rejetée sur le
menu de déconnexion (D205, « le fond orange » l'insupporte) et le sélecteur la portait encore. La vignette choisie
grandit à 1,15 (`selecteur.agrandi`) autour de son centre, sans pousser ses voisines, et s'affiche en pleine image ; les
autres sont grisées par une opacité de 0,5 (`selecteur.estompe`), animée au ressort `state`. C'est la logique du menu de
déconnexion, choisie par JuneI parmi trois options. Écartées : l'agrandissement accompagné d'un liseré d'accent, qui
ramène l'orange ; l'agrandissement seul, le moins lisible quand les Tab s'enchaînent. Ce choix assouplit D201 : le
« neutre pur, l'image seule » vaut désormais pour la vignette choisie, les autres recevant une opacité réduite, sans
teinte ni couleur ajoutée. La légende (titre et « bureau n ») prend les libellés clairs du menu de déconnexion (D205), posée sur le voile, et non plus `text-primary` et `text-secondary`. Conséquence à juger à l'écran : l'estompe par opacité laisse voir le fond à travers les
vignettes grisées.

*Touché : `coque/Selecteur/CadreSelecteur.qml`, `coque/Composants/VignetteFenetre.qml`, `tokens.toml` (`[selecteur]`),
bible (0.45), fiche du sélecteur (1.1).*

### D212 · Vignettes nettes : capture native et paliers, figée à l'arrivée

23 novembre 2026 · L2-80. Quickshell 0.3.2 n'offre ni mipmap ni réduction de qualité sur `ScreencopyView` : Qt réduit
d'un seul coup une capture de 2560 px à 200 px environ, d'où le crénelage, que l'agrandissement de la vignette choisie
aurait aggravé. La capture garde donc sa taille native, hors écran, et une `ShaderEffectSource` à `mipmap: true` l'affiche
à la taille de la vignette avec un filtrage par paliers ; elle est figée (`live: false`) dès que la capture est arrivée,
la vignette étant gelée pendant l'ouverture. Le composant étant partagé, le lanceur gagne la même netteté. Coût : une
recopie et le calcul des paliers une fois par ouverture, et environ 16 Mo de mémoire graphique par fenêtre pendant
l'ouverture, libérés à la fermeture. Le temps d'ouverture mesuré sur dix vignettes ne change pas : environ 145 ms avant
comme après, c'est-à-dire le délai d'affichage de 150 ms, les captures arrivant avant lui. Écartées : une réduction en
plusieurs passes successives, qui demande plus de code pour un résultat un peu moins fin et sans gain de vitesse ; des
vignettes plus grandes, qui atténuent le crénelage sans le supprimer. Le coût en mémoire avec beaucoup de fenêtres reste
à mesurer (L2-79).

Complément du 24 novembre, après la recette. `clip` ne rognant qu'au rectangle, les captures claires (Dolphin,
LibreOffice) montraient des coins pointus, que les captures sombres cachaient sur le voile : un `MultiEffect` masque
désormais l'image aux coins `radius.panel` de la vignette, avec un bord adouci (seuil 0,5, étalement 1). La fenêtre
schématique de repli, avec son bord `glassLine` et son fond, restait sous l'image, à 1 px de marge : quand la vignette
grandissait, ce liseré clair apparaissait par moments à gauche ou en haut d'une capture sombre. Elle est ôtée dès que
l'image est pleinement apparue, et l'image couvre la vignette entière. L'image étant figée, le masque ne coûte qu'un
dessin par vignette ; l'agrandissement et l'estompe restent de simples transformations.

*Touché : `coque/Composants/VignetteFenetre.qml`, tests `test_selecteur`, `test_lanceur`.*

### D213 · Un namespace de calque par client de Scene

23 novembre 2026 · L2-80, règle L2-79 d) et L2-74 g). Tous les calques d'attention partageaient `dunei-attention` : le
`closelayer` du lanceur en fondu pouvait donc faire partir une action différée d'un autre client environ 200 ms trop tôt.
Chaque client de `Scene` reçoit désormais son propre namespace, `dunei-attention-<client>` (`-selecteur`,
`-deconnexion`), et `Scene` n'écoute que le `closelayer` du sien : le défaut disparaît sans heuristique sur l'ordre des
événements. Les règles de calque de Hyprland (flou, fondu seul) étant générées depuis `tokens.toml` par correspondance
exacte, les deux namespaces sont ajoutés à `namespaces` et `fondu` de la section `[glass]` ; `make install` est
nécessaire pour qu'elles prennent effet. Le lanceur garde `dunei-attention` jusqu'à son rebranchement sur `Scene`
(L2-81), qui réglera son propre défaut, le namespace partagé avec `FenetreAttention`.

*Touché : `coque/Composants/Scene.qml`, `coque/Selecteur/Selecteur.qml`, `coque/Deconnexion/`, `tokens.toml`
(`[glass]`), `generated/hyprland-layers.lua`, tests `test_scene`, `test_selecteur`, `test_deconnexion`, carnet (1.56).*

### D214 · Le délai d'affichage du geste tenu appartient à Scene

23 novembre 2026 · L2-80. `Scene` gagne l'option `delai` (0 par défaut), en millisecondes : pendant ce délai, la fenêtre
est construite avec le clavier exclusif mais reste invisible ; le sélecteur y pose `delays.selecteur`. La propriété
`montre` dit que la scène est ouverte et le délai écoulé. Le fondu d'entrée et la montée suivent l'affichage, non la
création de la fenêtre : le fondu « fade » du compositeur se joue à la création, pendant l'invisibilité, et ne se
verrait pas ; `FenetreScene` anime donc l'opacité au ressort `overlay` vers l'affichage et lance la montée quand
l'affichage commence. Sans délai (menu de déconnexion), la surface naît opaque et rien ne change. Une fermeture avant le
délai ne montre rien et n'a pas de fondu. Une réouverture pendant le fondu de sortie reprend la fenêtre et la garde
visible sans rejouer le délai, de sorte qu'un second `SUPER + Tab` rapide ne fait pas clignoter le sélecteur. Écarté :
laisser le délai à chaque client, qui aurait gardé deux copies du même mécanisme, ce que la reprise sur `Scene` voulait
éviter. L2-79 a) reste ouvert : `Scene` abandonne l'action en attente à la réouverture (D204, « changer d'avis »).

*Touché : `coque/Composants/Scene.qml`, `coque/Composants/FenetreScene.qml`, `coque/Selecteur/Selecteur.qml`, tests
`test_scene`, `test_selecteur`.*

### D215 · Le lanceur sur Scene, placé par une fonction du client

24 novembre 2026 · L2-81, règle L2-74 b), d) et g). Le lanceur était le dernier client d'attention à porter sa propre
copie du mécanisme de `Scene` : chargeur de fenêtre, fondu de sortie, action différée au retrait du calque, garde d'une
seconde, abandon de l'action quand une autre attention s'ouvre. Il instancie désormais une `Scene` de namespace
`dunei-attention-lanceur` et ne garde que ce qui lui est propre (saisie, sélection, sources, calcul, cotes, IPC) ;
`FenetreLanceur.qml` est supprimée. Pour que rien ne change à l'écran, `Scene` gagne `positionner`, une fonction
`(hauteurFenetre, hauteurCadre) → y` fournie par le client, que `FenetreScene` applique au haut du cadre ; sans elle, le
cadre reste centré. Celle du lanceur le tient au tiers haut, bord haut fixe, comme avant : le centre de la scission au
tiers de l'écran, jamais plus haut que `cotes.retrait`. Écartés : une énumération de positions (« centre », « tiers »),
que chaque nouveau client aurait allongée ; centrer le lanceur, dont le bord haut aurait sauté à chaque passage de
l'accueil à la scission ; garder `FenetreLanceur` en ne passant que le contrôleur sur `Scene`, qui aurait laissé deux
fenêtres presque identiques. La copie dans le presse-papiers part toujours aussitôt, avant la fermeture, car Wayland
n'écrit le presse-papiers que depuis une fenêtre qui a le focus. Au passage : le cadre ne traite plus aucune touche
lanceur fermé, pendant le fondu de sortie (b) ; les sources ne suivent les fenêtres de la session que lanceur présent,
grâce à `Sources.actif` (d) ; l'action différée ne part plus qu'au retrait du calque du lanceur, et non à celui de la
galerie, qui garde seule `dunei-attention` (g). `make install` est nécessaire pour la nouvelle règle de calque.

*Touché : `coque/Composants/Scene.qml`, `coque/Composants/FenetreScene.qml`, `coque/Lanceur/` (`Lanceur.qml`,
`CadreLanceur.qml`, `Sources.qml`, `FenetreLanceur.qml` supprimée, coques d'essai), `tokens.toml` (`[glass]`),
`generated/hyprland-layers.lua`, tests `test_scene`, `test_lanceur`, `test_hyprland*`, carnet (1.57).*

### D216 · Au lanceur, la sélection suit le résultat

24 novembre 2026 · L2-74 a. La sélection retenait une position : quand une fenêtre changeait de titre ou se fermait, ou
quand le calcul répondait, la liste glissait dessous et Entrée pouvait lancer le voisin de ce que l'on visait. Elle
retient désormais la clé du résultat (`suivre`, dans `lanceur.js`), et, dans l'aperçu, l'adresse de la fenêtre dont la
vignette est choisie. JuneI a choisi, entre trois règles, la première : elle suit toujours le résultat, sauf un calcul
arrivé en tête, qui prend la sélection tant que rien n'a bougé depuis la dernière frappe. Écartées : la suivre sans
exception, qui obligeait à remonter d'un cran pour prendre un calcul arrivé après ; rester en tête tant que l'on n'a
pas bougé, qui laissait un nouveau venu prendre Entrée de vitesse. Une frappe remet la sélection en tête ; un résultat
disparu laisse la place à son voisin ; l'aperçu d'un résultat disparu ramène à la liste, pour qu'Entrée n'exécute jamais
l'action d'un résultat qui n'a pas été visé.

*Touché : `coque/Lanceur/Lanceur.qml`, `coque/Lanceur/lanceur.js`, tests `test_lanceur`, bible, carnet.*

### D217 · Les fenêtres quittent le relevé d'usage, les grandeurs du lanceur passent en jetons

24 novembre 2026 · L2-74 c, e, f et h. Le relevé `lanceur.json` notait aussi les fenêtres, par leur adresse, qui ne vaut
que le temps de leur vie et que Hyprland peut réattribuer : il aurait grossi sans fin de clés mortes, et une fenêtre
neuve aurait pu hériter d'un poids. Elles n'y entrent plus, celles qui y seraient sont écartées à la lecture, et les
fenêtres d'une application se rangent par titre. Écarté : un élagage des clés de faible poids, qui aurait gardé un
relevé sans valeur entre deux sessions. Les grandeurs écrites en dur gardent leur valeur et changent de place : en
jetons quand elles sont partagées (`reglages.medallion_image`, table `[vignette]`, `delays.garde` du mouvement pour la
garde de `Scene`), dans `cotes` du lanceur quand elles lui sont propres. Le médaillon ne crée son icône en couleur, par
un `Loader`, que si une image est posée : la plupart de ceux de la coque n'ont qu'un glyphe. Enfin une ligne « warning »
ou « error » de qalc est sautée au lieu de passer pour la réponse ; ce défaut n'a pas pu être reproduit avec qalc 5.13.1
en mode `-t`, où aucune expression bancale ne l'a déclenché. Les essais ont montré un défaut plus gênant, les réponses
inventées, noté L2-82. `make install` est nécessaire pour les nouveaux jetons.

*Touché : `coque/Lanceur/`, `coque/Composants/` (`Medaillon.qml`, `VignetteFenetre.qml`, `Scene.qml`),
`coque/Theme/Theme.qml`, `tokens.toml`, `motion.toml`, émetteurs et contrôles, `generated/`, références, tests, carnet.*

### D218 · Le lanceur ne calcule que ce qu'il comprend, d'après un vocabulaire à lui

24 novembre 2026 · L2-82. qalc lit un mot inconnu comme une suite d'unités et de variables et répond toujours :
« 5 asdfg » valait 432 qg·s², mais aussi « 3 pieds en m » 2,56 s, « 5 jours en h » 1,39 × 10⁻³⁰ B·h·u, et une
conversion impossible (« 5 m en s ») rendait la valeur de départ. JuneI a choisi de comprendre les unités françaises
plutôt que de se taire devant elles, et une table propre à DuneI (`coque/Lanceur/unites.js`) qui fait autorité : un mot
absent fait taire le calcul, et les deux côtés d'une conversion ou d'une somme doivent avoir la même grandeur, unités
composées comprises. Conséquences assumées : une unité rare reste muette jusqu'à ce qu'on ajoute sa ligne ; « livre »
est la masse anglaise ; « degré » est un angle, sauf face à Fahrenheit ou Kelvin, si bien que « 68 degrés en celsius »,
ambigu, reste muet ; une saisie inachevée (« 5 + »), une équation (« 2x + 3 »), une adresse ou une date ne montrent
plus de réponse ; « % » devant un nombre n'est plus un modulo (« mod » le reste, entre nombres), et « million », « kwh »,
« 2 sin 30 » sans parenthèse et « 4 atan(1) en ° » ne sont pas compris. La saisie est réécrite avec des parenthèses là où
qalc grouperait selon les espaces (« 120 km / 90 km/h », « 10 h - 2 h 30 min ») : la relecture a montré que les deux
lectures divergeaient. Écarté : le vocabulaire de
`qalc --list-*`, qui laisse passer des noms obscurs et ne dit pas les grandeurs ; le réglage
`limit implicit multiplication`, qui casse « kWh » et dont le mode `-t` tait les erreurs. qalc est lancé avec
`-defaults` : il enregistrait en quittant ses options dans `~/.config/qalculate/qalc.cfg`, partagé avec le terminal, où
un réglage changeait les réponses du lanceur ; il n'y lit ni n'y écrit plus rien. Chaque unité de la table est éprouvée
par un vrai qalc, à sa valeur, préfixes compris et dans les deux sens, car certains noms trompent (« 1 kn » y vaut
1000n, « hbar » la constante de Planck). Les essais ont montré qu'un montant en euros se
répond en dollars quand la langue du système est américaine : réglé par D219.

*Touché : `coque/Lanceur/` (`unites.js`, `calcul.js`, `Calcul.qml`), tests `test_lanceur`, carnet, fiche
`docs/superpowers/specs/2026-11-24-calcul-vocabulaire-design.md` (1.1).*

### D219 · Un montant garde sa monnaie

24 novembre 2026 · L2-83. qalc convertit de lui-même tout montant dans la monnaie de la langue du système : sous
`LANG=en_US.UTF-8`, « 3 * 5 € » répondait « $16,41 » et « 20 € + 10 % » « $24,07 ». JuneI veut des euros : le lanceur
lui passe `currency conversion off`, si bien qu'un montant reste dans la monnaie saisie et qu'une conversion ne se fait
que si on la demande (« 20 € en $ »). Écarté : changer la langue du système, qui touche bien plus que le lanceur.

*Touché : `coque/Lanceur/Calcul.qml`, tests `test_lanceur`.*

### D220 · La presqu'île glisse hors du bord haut et y rentre

24 novembre 2026 · fin de L2-48. JuneI a choisi que la presqu'île bouge seule, sans la barre, et par glissement :
l'encoche descend du bord haut au démarrage et à la sortie d'un plein écran, et y remonte à l'entrée. Écartées : la
rétractation en îlot, trop longue au départ et qui remonterait le module à chaque fois, et la couche overlay, qui
reviendrait sur D97 et laisserait une surface au-dessus des jeux et des vidéos.

- **Ressort `overlay`**, celui du fondu que Hyprland applique aux calques hauts, pour que les deux gestes
  restent ensemble. Éprouvé sur l'écran : ce fondu laisse le départ nettement visible environ 70 ms. Aucune règle
  `no_anim`, qui le couperait. En mouvement réduit, un second ressort, de nature « fondu »,
  porte l'opacité, sans déplacement.
- **Démarrage.** L'apparition attend `presquile.apparition` (250 ms) après le thème prêt : Hyprland ouvre le calque avec
  un léger zoom, qui détacherait l'encoche du bord.
- **Masque de saisie en coordonnées.** `Region` ne suit que l'élément qu'on lui donne, pas ses parents : lié au corps de
  l'encoche, il serait resté hors de l'écran et la presqu'île n'aurait plus reçu de clic. Replié, il est vide.
- **Pixel physique.** L'ordonnée s'y cale ; entre deux pixels, le bas de la forme se peignait à moitié (capture).

*Touché : `coque/Presquile/` (`Glissement.qml`, `Presquile.qml`), `tokens.toml`, tests `test_presquile`, bible, carnet,
fiche `docs/superpowers/specs/2026-11-24-presquile-apparition-design.md` (1.1).*

### D221 · Le plein écran est celui du protocole Wayland, lu en un seul endroit

24 novembre 2026 · L2-48, précise D129. `hasFullscreen` de Hyprland vaut vrai aussi pour une fenêtre agrandie, qui ne
masque pourtant rien : cinq lecteurs s'y trompaient (galerie, volume, alerte de batterie, notifications et leur panneau).
Le protocole des fenêtres Wayland n'annonce `fullscreen` que pour le vrai plein écran, éprouvé sur l'écran ;
`PleinEcran`, singleton de `Composants`, le lit écran par écran, le bureau spécial ouvert faisant foi à la place de
l'espace actif, comme dans Hyprland. Le suivi du bureau spécial y est repris du module des bureaux. Une galerie ouverte
quand un plein écran commence se ferme, comme le panneau des notifications : elle garderait sinon le clavier sans être
visible.

*Touché : `coque/Composants/` (`PleinEcran.qml`, `pleinecran.js`), `coque/Presquile/`, `coque/Galerie/Ouvreuse.qml`,
`coque/Notifications/` (`Centre.qml`, `FenetrePanneau.qml`), tests `test_presquile` et `test_galerie`.*

### D222 · L'agent d'authentification vit dans la coque

24 novembre 2026 · L2-24, précise D50. Aucun agent polkit ne tournait : toute demande de droits hors d'un terminal échouait.
L'agent de Quickshell (`Quickshell.Services.Polkit`) est chargé dans la coque. Claude recommandait un second processus, un
plantage connu (#1016) pouvant emporter la coque ; JuneI a préféré la voie la plus courte, systemd relançant la coque en
une seconde (essai réel 4a). Il n'entre donc pas dans `session.toml` : il démarre avec `dunei-coque`. Il ne se charge que si
`autorisation.active` vaut vrai et si `/etc/pam.d/polkit-1` porte la marque de DuneI ; seule la coque de session appelle
`demarrer()`, jamais une coque d'essai.

Limites connues de Quickshell 0.3.2 : une seconde demande remplace la première, laissée à son demandeur, car l'annuler ferme
aussi la seconde (essai réel 2a) ; ni la ligne de commande complète ni le processus appelant ne sont fournis ; le mot de
passe n'est pas effacé de la mémoire. La fin d'un flux est signalée avant `isSuccessful` : est accordée une demande
terminée et non annulée.

*Touché : `coque/Autorisation/`, `coque/shell.qml`, `coque/Composants/` (`Scene`, `FenetreScene`, `Overlays`), fiche
`docs/superpowers/specs/2026-11-24-agent-authentification-design.md` (1.2).*

### D223 · Une demande polkit annulée ne compte plus comme un échec

24 novembre 2026 · L2-24. polkit 128 rompt la conversation PAM à l'annulation, et `pam_faillock` la comptait comme un
mauvais mot de passe (polkit #713, correctif #719 non publié) : une sonde a ainsi verrouillé le compte de JuneI.
`systeme/etc/pam.d/polkit-1`, propre à polkit, reprend la pile `auth` de `system-auth` en toutes lettres et arrête
`pam_unix` sur `authtok_err` et `conv_err`, avant `authfail`. Prouvé sur caladan : demandes annulées, demandeurs et coque
tués, aucun échec ; un mauvais mot de passe compte toujours. `preauth` reste `required` : en `requisite`, l'échec immédiat
ferait boucler Quickshell. Si `system-auth` change, `make install` le signale sans bloquer.

*Touché : `systeme/etc/pam.d/polkit-1`, `deploy.py`, `tests/test_deploy.py`.*

### D224 · Cinq mots de passe faux avant le verrou, au lieu de trois

24 novembre 2026 · L2-24, demande de JuneI. `deny = 5` dans `systeme/etc/security/faillock.conf` ; l'intervalle (quinze
minutes) et le verrou (dix minutes) gardent leurs défauts. La règle vaut pour `sudo`, la connexion, hyprlock et polkit, qui
partagent le même compteur. Le paquet livre ce fichier tout en commentaires : `make install` reprend désormais un fichier
étranger qui ne règle rien, et refuse toujours les autres. Le verrou au cinquième échec n'a pas été éprouvé en vrai.

*Touché : `systeme/etc/security/faillock.conf`, `deploy.py`.*

### D225 · La demande d'autorisation sort de la presqu'île

24 novembre 2026 · L2-24. La première carte, centrée, n'a pas plu ; après trois maquettes, JuneI a choisi une île
(v3, G1) sans bouton « Annuler », Échap suffisant. La fenêtre de l'agent la dessine elle-même, à la forme de la presqu'île,
qui s'efface dessous : la vraie ne prend pas le clavier, perd sa prise à un clic à côté et passe sous un plein écran. L'île
annonce pendant la garde de frappe (400 ms sans touche avant que le champ n'accepte la saisie), s'ouvre, puis se replie sur
« Autorisé ». Clavier exclusif, voile derrière, un clic sur le voile ne ferme pas : choix de Claude, non contestés.

*Touché : `coque/Autorisation/`, `coque/Presquile/Presquile.qml`, `coque/Composants/`, `motion.toml`, `tokens.toml`, bible
(annexe E), maquettes `.superpowers/preview/autorisation-v1` à `v3`.*

## 2026-11-26 — Verrouillage (L2-22)

### D226 · `hyprlock` reste le verrouilleur, et le bloc tombe nu

*Remplacée par D236 le 27 novembre 2026 : à l'écran, JuneI a vu les deux coutures de la voie A (deux horloges superposées pendant la cession, puis le passage du rendu de `hyprlock` à celui de la coque). La coque verrouille elle-même, `hyprlock` ne reste qu'un secours.*

26 novembre 2026 · L2-22, précise D41 et D51. Voie A, décidée par JuneI : `hyprlock` est gardé, parce qu'il est éprouvé,
qu'il a sa pile PAM et qu'il tient aussi lieu d'écran de connexion (D51) ; un verrouilleur écrit dans la coque
(`WlSessionLock`) laisserait l'écran de secours d'Hyprland au premier plantage de la coque, et il faudrait refaire ce que
`hyprlock` fait déjà sûrement. La coque lui donne le spectacle : un bloc opaque à l'image du fond d'écran tombe du haut
vers le bas, sans flou, et cache la session entièrement. Le relais est nu, aussi voulu par JuneI : le bloc tombe sans
contenu, `hyprlock` le relaie nu, et le contenu apparaît ensuite au-dessus du verrou. Un relais complet aurait été plus
simple à accorder, mais il n'offrait pas d'apparition ; un verrou lancé avant la chute aurait fait tomber le bloc sur du
noir, Hyprland cachant la session aussitôt. Le relais a été mesuré au banc : dix entrées et dix sorties, environ 3 900
images, écart nul entre le bloc et le fond de `hyprlock`, ni noir ni image de la session.

*Touché : `config/hypr/scripts/dunei-verrou`, `coque/Verrou/`, `energie.toml`, `config/hypr/modules/verrouillage.lua`.*

### D227 · L'apparition recule au ressort `spectacle`

26 novembre 2026 · L2-22. L'horloge arrive plus grande que l'écran (échelle 3,4) et recule jusqu'à sa place (échelle 1)
en fondant ; la date, la pastille, le nom et le champ suivent aux délais des jetons. Le recul est joué par le vrai ressort
`spectacle` (environ 0,57 s) et non par la courbe CSS de la maquette v2 : le jeton de mouvement fait foi, la maquette
l'approximait. Si la recette le juge trop vif, la retouche est un jeton. L'écart d'anticrénelage de l'horloge est accepté :
le seuil de 0,2 fixé pour la différence entre l'horloge de la coque et celle de `hyprlock` n'est pas tenu (0,21 et 0,53
mesurés), l'écart vient de l'anticrénelage seul et aucune translation ne l'améliore. À juger à l'écran par JuneI, à la
recette : au pire, un léger scintillement des chiffres à la cession.

*Touché : `coque/Verrou/Contenu.qml`, `tokens.toml` (section du verrou).*

### D228 · La presqu'île est taillée dans l'image du bloc

26 novembre 2026 · L2-22, variante 2 choisie par JuneI : la presqu'île reste pendue au bord bas du bloc « comme si
c'était un prolongement », dessinée par le bloc lui-même, à la forme de la vraie, qui s'efface dessous comme l'île
d'autorisation (D225). Verre au repos, elle fond vers l'image au départ du bloc, puis revient au verre une fois le bloc
remonté, avant que la vraie reprenne : à la condition posée par JuneI, elle retrouve sa couleur d'origine, l'animation
finie. Sous mouvement réduit, elle ne change pas de matière. Le flou du calque `dunei-verrou` ne sert qu'à ce verre au
repos : il a été mesuré (cadence côté client pendant cinq chutes et cinq remontées, deux configurations d'écran) sans
coût mesurable, et le namespace est donc déclaré dans `glass.namespaces`.

*Touché : `coque/Verrou/`, `tokens.toml` (`glass.namespaces`).*

### D229 · Calques du verrou : ordre négatif, `above_lock = 1`, entrée vide

26 novembre 2026 · L2-22, relevés du banc imbriqué du 25 et du 26 novembre. Le bloc est un calque `dunei-verrou` en couche
`Overlay`, opaque, `order = -100` : l'ordre le plus bas est dessiné au-dessus de tout autre calque, ce que la fiche
avait inversé avant le relevé. Le calque d'apparition, `dunei-verrou-apparition`, porte `above_lock = 1`, jamais 2, qui
le rendrait interactif ; son masque d'entrée est vide, il ne prend aucun clavier (le clavier va à `hyprlock`) et il n'est
mappé que le temps de l'apparition, avec `order = -101` pour passer au-dessus du bloc. La section sans nom de
`hyprlock`, qui s'applique à tous les écrans, est en `zindex = -2` : cachée sous le fond opaque des écrans connus, elle
n'est visible que sur un écran branché pendant le verrou, où elle montre un aplat opaque. Les calques d'apparition et de
production sont nommés dans `HORS_VERRE` du test d'outils, chacun avec sa raison, et un test garde qu'ils ne figurent
jamais aussi au verre ; une déclaration dans `tokens.toml` aurait été possible, le test suffit et reste plus près de ce
qu'il garde.

*Touché : `config/hypr/modules/verrouillage.lua`, `tests/test_outils.py`, `coque/Verrou/`.*

### D230 · La vérité du verrou est `hyprctl -j locked`

26 novembre 2026 · L2-22. Le lanceur et la coque lisent l'état du compositeur, `hyprctl -j locked`, et rien d'autre : ni le
nom d'un processus, ni un code de sortie, ni une durée ne tiennent lieu de verrou. Toute commande extérieure est bornée
dans le temps. La coque ne suit cet état que lorsque le bloc est posé **sans lanceur** (relevé chaque seconde) : un
lanceur vivant décide seul de la remontée, sinon la coque remonterait en plein verrou. Le suivi est fermé en cas de doute :
la recherche du lanceur ne compte « aucun lanceur » que sur le seul code 1 de `pgrep` (dépendance nouvelle, procps-ng), et
un compositeur muet plus de 5 secondes rend le code 1, un Hyprland muet étant mort et la session avec lui. Un compositeur
muet en permanence relance sans fin à intervalle espacé, sans notification : il ne montre plus rien de la session de toute
façon, et le seul coût est un journal bavard.

*Touché : `config/hypr/scripts/dunei-verrou`, `coque/Verrou/`, `docs/project_management/` (carnet).*

### D231 · Un verrou qui échoue en cours de session laisse la session ouverte

26 novembre 2026 · L2-22, décision de JuneI. Après trois lancements sans verrou tenu (deux essais, puis le repli
`hyprlock.conf`), à l'ouverture de session le lanceur ferme la session par `uwsm stop`, comme avant (D51). En cours de
session, la session reste ouverte, le bloc remonte et une notification critique « Verrouillage impossible » s'affiche : un
travail non enregistré vaut plus qu'une fermeture imprévue, et le cas est rare (aucun échec de `hyprlock` au journal depuis
le 19 octobre, sur 46 démarrages). Avant une veille, la machine dort alors déverrouillée. **Risque résiduel accepté** : si la
coque est tuée pendant la chute ou l'attente, avant que `hyprlock` tienne le verrou, la session reste visible au plus
0,3 s, le temps que la coque soit relancée, car aucun autre processus ne couvre l'écran à cet instant et lancer
`hyprlock` plus tôt tuerait la chute. Au banc, la coque tuée pendant la chute ou l'attente a laissé quelques images de session
(de 1 à 13, avant puis après correctif, sur 0,2 s environ) ; tuée pendant l'apparition, la cession ou la remontée, elle n'en a
laissé aucune.

*Touché : `config/hypr/scripts/dunei-verrou`, `config/hypr/scripts/dunei-verrou-initial`.*

### D232 · Ce que `hyprlock` affiche : cinq images, une date sans locale, la pastille à 139

*Tombée avec D236 le 27 novembre 2026 : la production des images et de la configuration de `hyprlock` (`Production.qml`, la pastille, le nom, le fond relayé) disparaît avec la voie A.*

26 novembre 2026 · L2-22. La coque produit pour chaque écran cinq images : le fond, la pastille et le champ, et les
versions vides de ces deux dernières. Le fond n'est jamais échangé, donc il n'a pas de version vide ; la fiche et le plan
parlaient de six images. La date est composée par une commande qui n'emploie ni `%A` ni `%B` : `fr_FR` n'est pas installée
sur `caladan`, et la date serait sortie en anglais ; les noms des jours et des mois viennent de tables écrites dans la
configuration produite, ce qui reste vrai sur toute machine Arch. La pastille est à 139 px du bas (`pastille_bas = 139`),
valeur mesurée sur la maquette v2 validée (138,955) ; la première valeur, 160, plaçait la pastille environ 21 px trop haut.
La maquette fait foi pour la géométrie. Là où la fiche est muette, la maquette l'est aussi pour la date (couleur des heures),
le nom (graisse 550) et l'initiale, et pour l'interlettrage de l'horloge (-8 px).

*Touché : `tokens.toml`, `coque/Verrou/` (`Production.qml`, `verrou.js`).*

### D233 · Les rôles de couleur de la pastille, du champ et de l'emphase suivent la maquette

*Tombée avec D236 le 27 novembre 2026 : la production des images et de la configuration de `hyprlock` (`Production.qml`, la pastille, le nom, le fond relayé) disparaît avec la voie A.*

26 novembre 2026 · L2-22, bible. La pastille est en `controlRaised` ; le champ de mot de passe, en `surfaceBase` avec un
contour `borderSubtle` ; l'emphase (heures, nom) en `textEmphasis`. Un premier jet les posait en couleurs de bureau
opposées au fond, qui ne sont pas celles de la maquette. Aucune couleur n'est inventée ni recalculée : tout vient des
jetons, et `test_coque_qml.py` le contrôle. Les heures sont en `texteClair` et les minutes en `texteClairSurvol`, ou leurs
équivalents foncés selon le fond publié, comme pour le menu de déconnexion (D205) ; tout le contenu relayé est opaque,
parce que des minutes translucides brillent pendant que les deux horloges se superposent (écart de 1,97 ramené à 0,09 en
opaque).

*Touché : `coque/Verrou/Contenu.qml`.*

### D234 · La production du verrou est branchée dans `shell.qml`

*Tombée avec D236 le 27 novembre 2026 : la production des images et de la configuration de `hyprlock` (`Production.qml`, la pastille, le nom, le fond relayé) disparaît avec la voie A.*

26 novembre 2026 · L2-22. `Production`, qui écrit les images et la configuration de `hyprlock` dans
`~/.local/state/dunei/verrou/`, est instanciée par `shell.qml` (avec `Verrou.demarrer()`) à la tâche qui rend la coque
réelle, et non à celle qui l'écrit : le contenu et sa production se testent d'abord à part. Elle repart à chaque
changement de fond, de thème, de préférence de mouvement ou d'écran, écrit en fichier provisoire puis renomme, et la bascule
de `energie.toml` sur `dunei-verrou` vient en dernier, une fois le tout éprouvé au banc. Le repli
`~/.config/hypr/hyprlock.conf` garde ses couleurs figées, qui dériveront du thème : il ne sert qu'à un verrou qui n'a pas
pu se produire avec la configuration produite.

*Touché : `coque/shell.qml`, `coque/Verrou/Production.qml`, `energie.toml`, `config/hypr/hyprlock.conf`.*

### D235 · Relecture finale du verrou : chemin du lanceur, bornes et coût mémoire assumé

26 novembre 2026 · L2-22, relecture finale. **Chemin du lanceur.** `energie.toml` nommait `dunei-verrou` nu, alors que
le script vit dans `config/hypr/scripts/`, lié sous `~/.config/hypr/scripts/` : `deploy.py` ne lie dans `~/.local/bin`
que `config/bin/`. `hypridle` (`lock_cmd`) et `dunei-verrou-initial` (`sh -c "$1"`) rendaient 127 : aucun verrou, une
veille déverrouillée, et `uwsm stop` à chaque ouverture de session. Le défaut venait du plan, qui nommait la commande
sans dire où le script était déployé, et aucun test ne résolvait la commande générée. La commande porte désormais le
chemin complet, `"${XDG_CONFIG_HOME:-$HOME/.config}/hypr/scripts/dunei-verrou"`, développé par `sh -c`, comme
`dunei-attenuer` dans `hypridle.conf` : `energie.toml` reste le seul endroit qui nomme le verrouilleur, et peut nommer
n'importe quelle commande, ce qu'un préfixe ajouté par les émetteurs aurait interdit. Le motif de recherche de la coque
reconnaît le lanceur ainsi lancé (`/bin/sh <chemin>/dunei-verrou`). Un test résout la commande générée sous `sh -c`,
avec un HOME temporaire où le dépôt est lié comme le fait `deploy.py`.

**Bornes.** Les délais `verrou*` de `motion.toml` sont des entiers (lus par l'arithmétique du shell, qui s'arrêtait sur
`1000.5` avant tout verrou ; le lanceur retombe aussi sur sa valeur par défaut), et `verrouAttente` ne dépasse pas
1500 ms (`VERROU_ATTENTE_MAX` de `dunei_motion/checks.py`), pour une session verrouillée au plus 1,5 s après
l'appel, échéance comprise. Un appel qui trouve active l'unité d'un verrou qui finit (remontée du bloc, coque muette
jusqu'à 2 s), la session franchement rendue, ne l'attend que jusqu'à l'échéance de la pose, puis pose
un verrou sec hors unité, à côté d'elle, comme après un échec de `systemd-run` : l'ordre plus récent rend périmée la
remontée de l'ancien lanceur. Une production des fichiers de `hyprlock` abandonnée par sa garde est rejouée à la fin du
verrou.

**Coût mémoire assumé.** Chaque `Bloc` garde l'image du bureau décodée à la taille physique de son écran, soit 16 à 33 Mo
par écran selon la définition, pendant toute la session : la décoder à la chute montrait l'aplat aux premières images.
Le confort de la chute l'emporte sur cette mémoire, sans budget fixé pour la coque (D80).

*Touché : `energie.toml`, `generated/hypridle.conf`, `generated/energie.lua`, `config/hypr/scripts/dunei-verrou`,
`dunei_motion/checks.py`, `motion.toml`, `coque/Verrou/`, carnet.*

### D236 · La coque verrouille elle-même : la voie B remplace D226

27 novembre 2026 · L2-22, remplace D226 et fait tomber D232 à D234. Décidée par JuneI à l'écran, après avoir vu la
voie A : tant que deux programmes dessinent le même écran, la couture entre l'horloge de la coque (Qt) et celle de
`hyprlock` (Pango), puis entre leurs deux rendus au déverrouillage, s'atténue sans disparaître. La coque devient donc le
verrouilleur (`WlSessionLock` et `PamContext` de Quickshell) et dessine seule, de la chute à la remontée ; `hyprlock`
n'est plus qu'un secours (coque absente ou muette, échéance de 1,5 s, ouverture de session). Le risque qui avait fait
choisir la voie A, un plantage de la coque laissant l'écran mort de Hyprland, est couvert par la reprise du verrou
(`misc:allow_session_lock_restore`, déjà vrai) derrière un calque opaque.

Preuves, relevées au banc imbriqué (Hyprland sous `bwrap`, sorties sans tête, pile PAM factice, `faillock` jamais
touché) : verrou pris par la coque 9 à 29 ms après la demande ; relais du bloc vers la surface du verrou, dans un même
processus, sans image de session dès 33 ms de recouvrement (8 sur 8 à 0 ms montrent la session, 2 sur 8 à 16 ms, aucune
à 33 ms et plus) ; vingt cycles complets (chute, verrou, « bon », déverrouillage, remontée) sur deux écrans d'échelles
différentes, zéro image de session, écart entre le bloc et la surface au plus 1,5 sur 255 ; image du bureau prête avant
la première image de la surface (marge de 12 à 27 ms) grâce au cache partagé ; coque tuée verrou tenu : zéro image de
session sur vingt reprises. Le détail est dans la fiche (2.4, « Ce qui a été relevé »).

Coût : refaire le dialogue PAM dans la coque (le choix de D238 en limite la dépense), garder `hyprlock` en secours avec
son relais et ses gardes (D237), et une **limite connue** : si la coque plante pendant la chute, avant qu'aucun verrou
soit tenu, la session se voit 8 à 13 images jusqu'à la première image de `hyprlock` ; un rideau, plus lent à démarrer,
n'y changerait rien. La contrainte « aucune image de session » vaut donc pour une coque qui plante verrou tenu. JuneI en
est informé.

*Touché : `coque/Verrou/`, `config/hypr/scripts/dunei-verrou`, `coque/Rideau/`, `config/hypr/hyprlock.conf`, fiche du
verrouillage 2.4, bible, direction, backlog, carnet.*

### D237 · Reprise derrière le bloc et le rideau, `SIGUSR1` interdit, `Restart=always`

28 novembre 2026 · L2-22, précise D236. **Reprise derrière un calque opaque.** Quand la coque tombe verrou tenu,
Hyprland montre son écran mort, puis la session 1 à 4 images (20 à 70 ms) à chaque reprise du verrou. Un calque opaque
mappé avant la demande masque cette fuite (0 image sur 20 reprises) : la coque relancée repose son bloc avant de
demander le verrou ; si elle ne revient pas dans les 3 s, le lanceur pose un petit **rideau** (`coque/Rideau/`, un calque
`Overlay` `surface-base` par écran) avant de lancer `hyprlock`, et le retire à son `onLockLocked`. L'option
`lockdead_screen_delay = 0` supprimerait aussi la fuite mais griserait chaque verrouillage : écartée.
`dunei-coque.service` passe à `Restart=always`, pour qu'une coque qui quitte proprement sous le verrou revienne aussi.

**`SIGUSR1` interdit.** Mesuré : un `SIGUSR1` à `hyprlock` déverrouille toute la session, verrou de la coque compris,
sans que la coque en soit avertie. Le relais vers la coque se fait par `SIGTERM`, et jamais une fois la coque seule au
verrou par un autre signal.

**Verrou supplanté.** Si `hyprlock` prend le verrou après la coque, Hyprland le lui donne sans avertir la coque ; le
terminer laisse l'écran mort et le mot de passe impossible à taper. Le lanceur ne termine donc `hyprlock` qu'après avoir
lu son `onLockLocked`, et si la coque a demandé son verrou après cette lecture (`depuis`, publié par la coque dans son
`etat`, heure de la demande et non de l'octroi) et a été vue sans verrou depuis. Sinon il relance la coque, une fois par
verrou, qui reprend le verrou par-dessus `hyprlock` ; la coque ne rend jamais elle-même un verrou supplanté. Rejoué au
banc : verrou supplanté reconnu et coque relancée 18 ms après le réveil, aucune image d'écran mort.

**Exception de 2,5 s.** Sans la ligne `onLockLocked` passé 2,5 s, `hyprlock` est tenu pour n'avoir jamais eu le verrou et
terminé : au banc la ligne vient en 0,13 à 0,4 s, alors que sans cette exception le lanceur se figeait quatre fois sur
six. Coût : un `hyprlock` octroyé dont la ligne arriverait après 2,5 s serait relayé, avec un écran mort possible.
**Coût accepté** de l'horodatage à la demande : dans une course rare, un écran mort de 0,7 à 0,8 s, sans image de
session, quand l'octroi a suivi la ligne ; prudence avant élégance. Toute coque qui répond sous un autre ordre que le
courant reçoit `poserSec`, sans attendre de l'avoir vue absente (sinon le lanceur lançait `hyprlock` par-dessus une
coque qui tenait déjà le verrou).

**Prise sous `hyprlock` (relecture finale, 28 novembre).** Seule la ligne `onLockLocked` prouve la prise par
`hyprlock`, jamais `locked` : une reprise part sur une session déjà tenue, où `locked` vaut vrai avant toute demande,
et le lanceur croyait alors `hyprlock` au verrou dès le premier tour ; un `hyprlock` qui ne le prenait jamais n'était ni
tué ni relancé (écran mort pour de bon), et le rideau tombait à l'échéance sans la ligne. Désormais, sans la ligne
2,5 s après le lancement, `hyprlock` est tué si le compositeur répond, et relancé derrière le même rideau, retiré à la
ligne du suivant ; un compositeur muet ne le fait jamais tuer (il pouvait viser le seul verrouilleur vivant) ; ces
lancements comptent parmi les trois de l'échec. Un `locked` sans réponse fait aussi poser le rideau avant une relance :
un doute ne vaut jamais « rendu ». Enfin `systemctl` et `systemd-run`, qui passent par D-Bus (25 s par défaut), et
`logger` (socket bloquante quand journald sature) sont bornés : un silence de `systemctl` vaut « unité active »,
`systemd-run` qui n'a pas démarré le lanceur placé en 0,3 s est abandonné pour un verrou hors unité, et le journal
s'écrit après l'action de sûreté.

**Rechargement à chaud.** Une coque rechargée pendant le verrou rend le verrou de sa génération précédente (la session
apparaît 59 ms après la modification). `Quickshell.watchFiles` est donc coupé tant que la coque tient le verrou ; remis
à vrai à la fin, il ne recharge pas ce qui a changé entre-temps : un `make install` pendant un verrou ne s'applique qu'au
changement de fichier suivant. Un rechargement forcé à chaque déverrouillage aurait coûté plus.

*Touché : `config/hypr/scripts/dunei-verrou`, `coque/Verrou/`, `coque/Rideau/`, `config/systemd/`, `config/hypr/modules/verrouillage.lua`.*

### D238 · Champ caché, pile PAM de `hyprlock`, garde de 10 s et média sous la date

28 novembre 2026 · L2-22, précise D236. **Champ caché.** JuneI : « je suis chaud de ne pas montrer la barre du mdp tant
que je n'ai rien écrit et la bulle "junei" ne sert fondamentalement pas à grand-chose ». La pastille et le nom
disparaissent (L2-85 tombe avec elles) ; le champ n'existe qu'à la première touche, depuis un rond, et se referme après
8 s sans frappe, à Échap ou au retrait du dernier point. **Pile PAM partagée.** Le `PamContext` lit
`/etc/pam.d/hyprlock` : même politique et même `faillock` que le secours, rien de plus à installer ni à tenir à jour
(choix de Claude, à corriger au besoin). **Garde de 10 s.** Une vérification PAM qui ne rend rien en 10 s est tenue pour
un échec (« Vérification impossible ») et le champ reste utilisable : l'interface n'attend jamais sans fin une réponse de
PAM. **Deux messages** : « Mot de passe incorrect » à un refus ; un message d'erreur de PAM (compte bloqué par `faillock`)
s'affiche tel quel ; il reste 3 s, une nouvelle frappe l'efface. **Média.** JuneI : « juste savoir ce qu'il se passe et
quand rien ne joue il n'y a rien », « sous la date ». Une ligne : pochette, titre, « · artiste », du premier lecteur MPRIS
qui joue ; rien en pause ; lecture seule, aucun contrôle. Le mot de passe n'est gardé que le temps de la vérification.
Non éprouvé avant la recette : PAM sur le vrai compte et MPRIS (aucun bus au banc).

*Touché : `coque/Verrou/`, `tokens.toml`, `motion.toml`, fiche du verrouillage 2.4.*

### D239 · L'horloge du verrou passe à Fraunces, police variable livrée dans le dépôt

28 novembre 2026 · L2-22, amende la règle « pas de troisième famille » de la bible (§ 4). **Raison.** JuneI juge Source
Sans 3 trop banale à 700 px. Huit polices ont été comparées sur la maquette v5 (`verrou-v5.html`) : Fraunces, Cormorant
Garamond, Instrument Serif, Mona Sans, Bricolage Grotesque, Syne, Unbounded et Outfit ; Fraunces est choisie. **Réglages
validés sur maquette** : axes `wght` 300, `SOFT` 100, `opsz` 144, interlettrage -24 px (remplace -8), même corps (700 px),
même ligne (500). Ils sont des jetons de `[verrou]` ; le rôle `affichage` de `[type]` nomme la famille et fontconfig en
fait l'indirection comme pour l'interface et le monospace. **Livraison.** Le paquet AUR `otf-fraunces` (2020) n'est pas
variable : le fichier variable de `google/fonts` (`ofl/fraunces`) est livré dans `polices/` avec sa licence OFL, et
`make install` le copie dans `$XDG_DATA_HOME/fonts/dunei/` puis rafraîchit le cache fontconfig. **Portée.** La famille
d'affichage ne sert qu'à l'horloge ; la date, le média et le champ restent en Source Sans 3. En QML, la police variable se
règle par `font.variableAxes` (Qt 6.7 et suivants), contrôlé sur Quickshell 0.3.2 : les axes modifient bien la largeur du
texte.

*Touché : `polices/`, `deploy.py`, `tokens.toml`, `dunei_theme/emitters/fontconfig.py`, `coque/Verrou/Contenu.qml`, bible 0.52.*

### D240 · Un mauvais mot de passe se dit par des points rouges, sans message

28 novembre 2026 · L2-22, remplace les « deux messages » de D238. JuneI, à la recette : « l'affiche de "mot de passe
incorrect" est pas dingue, mets simplement les symboles du mdp en rouge et secoue le mdp ». À un refus, le texte est vidé
de la mémoire comme avant, mais le champ reste ouvert avec autant de points que de caractères tapés, en `color.error`,
pendant la secousse ; il se referme après `delays.verrouRefus` (900 ms), ou dès la touche suivante, qui repart d'un point.
« Mot de passe incorrect » disparaît. Restent sous le champ, 3 s, un message d'erreur de PAM (compte bloqué par
`faillock`), seul moyen de savoir pourquoi le déverrouillage échoue, et « Vérification impossible ». Même recette :
« à chaque touche tapée les symboles se rétrécissent » venait du `Repeater` lié à un nombre, qui recréait tous les points ;
un modèle qui ne gagne ou ne perd que la différence fait grandir le seul point qui arrive.

*Touché : `coque/Verrou/verrou.js`, `Saisie.qml`, `Contenu.qml`, `motion.toml` (`verrouRefus`), bible 0.53, fiche 2.6.*

## 2026-11-28 au 2026-11-29 — Empreinte (L2-37)

### D241 · Le doigt déverrouille partout, en parallèle du mot de passe, sans jamais le remplacer (clôt D46)

28 novembre 2026 · L2-37, clôt D46. **Le doigt est un chemin de plus, jamais le seul.** Dans la coque, un second
`PamContext` écoute le doigt sur sa propre pile (`dunei-empreinte`) pendant que le champ attend le mot de passe : les deux
chemins courent en parallèle et le premier qui réussit déverrouille (approche A de la fiche). Il n'y a ni mode « doigt »
ni mode « mot de passe » à choisir, rien ne se bascule : JuneI pose le doigt ou tape, comme il l'entend. Le même principe
vaut pour l'îlot d'autorisation (D245), pour `sudo` (D243) et pour le secours `hyprlock` (D248). **Le doigt ne déverrouille
jamais le disque** : `fprintd` vit en espace utilisateur, bien après l'initramfs, et la phrase de passe reste demandée à
chaque démarrage (carnet, « Lecteur d'empreinte »).

- **Raison.** D46 renvoyait l'empreinte à sa propre conception parce qu'une décision de sécurité ne se prend pas en passant.
  La voie native de Quickshell est le `PamContext` ; deux vérifications en parallèle ont été éprouvées au banc, et d'autres
  coques du même genre (DankMaterialShell, caelestia, end-4) font de même. **Écartée : l'approche B**, un dialogue D-Bus
  direct avec `fprintd`, comme `hyprlock`. Elle gère mieux la veille, mais demande un programme auxiliaire (Quickshell n'a
  pas de client D-Bus en QML) et saute les contrôles de compte (`faillock`) ; elle ne serait reprise que si A butait sur la
  veille à l'essai. **Écarté aussi : `pam-fprint-grosshack`** (AUR, non maintenu depuis 2022, retours mitigés), qui ferait
  le parallèle pour `sudo` : la pile séquentielle de D243 est la seule voie tenable pour `polkit` et `sudo`.
- **Coût.** Deux conversations PAM vivent en même temps sur le verrou, donc deux piles à tenir d'accord avec `system-auth`
  (D247) ; et la reprise après une veille n'est pas câblée explicitement : une touche ou un mouvement du pointeur
  relancent l'écoute (D246). Si l'usage montrait un trou, il suffirait d'écouter `PrepareForSleep` de `logind`.

*Touché : `coque/Verrou/Empreinte.qml`, `Verrou.qml`, `verrou.js` (`suiteEmpreinte`), `Saisie.qml` (`abandonner`),
`systeme/etc/pam.d/dunei-empreinte`, fiche et plan de l'empreinte.*

### D242 · La pile du verrou exige le doigt (`requisite`) et ne remet `faillock` à zéro que sur un succès

28 novembre 2026 · L2-37. **Pile `dunei-empreinte`, du doigt seul** : `auth requisite pam_faillock.so preauth`, puis
`auth requisite pam_fprintd.so max-tries=1 timeout=-1`, puis `auth required pam_faillock.so authsucc`, puis
`account required pam_permit.so`. Trois choix tiennent dans ces lignes.

- **`requisite` sur `pam_fprintd`.** Un doigt refusé met fin à la pile : `authsucc`, qui remet le compteur de `faillock` à
  zéro, n'est jamais atteint. Avec `sufficient` ou `required`, un doigt faux aurait suivi le chemin de la réussite et
  effacé les fautes de frappe du mot de passe : l'empreinte aurait servi à blanchir le compteur. Un doigt refusé ne compte
  donc pas comme un échec (il n'y a pas de `authfail`), et il ne remet rien à zéro non plus. *Décision de la relecture
  finale, dans l'intérêt de la sécurité.*
- **`preauth` en `requisite`.** Un compte bloqué s'arrête à `preauth` sans attendre un doigt inutile : le verrou n'ouvre pas
  la lecture et la coque fait son nouvel essai après 60 s (D246).
- **`authsucc` après le doigt.** Une lecture réussie remet le compteur à zéro, comme le fait un mot de passe juste : les
  fautes de frappe d'une heure plus tôt ne s'accumulent pas indéfiniment contre le compte.
- **`max-tries=1` et `timeout=-1`.** Une seule lecture par conversation, sans délai propre : c'est la coque qui relance (D246),
  ce qui lui laisse la maîtrise du glyphe et de la cadence.

*Coût si faux : une ligne de pile à rétablir, rien d'autre. Écarté : un compte de `faillock` sur chaque doigt refusé, qui
aurait bloqué le compte en cinq doigts mal posés.*

*Touché : `systeme/etc/pam.d/dunei-empreinte`, `deploy.py`.*

### D243 · Le doigt est `sufficient` à 10 s dans `polkit-1` et `sudo`, avant le mot de passe

28 novembre 2026 · L2-37. Dans `polkit-1` et `sudo`, la ligne `auth sufficient pam_fprintd.so max-tries=2 timeout=10` est
placée après `preauth` ; viennent ensuite, écrites en toutes lettres, les lignes `auth` de `system-auth` (D248 dit pourquoi
elles ne sont plus incluses). **Raison.** Ici le doigt est un raccourci, pas une condition : réussi, il suffit ; refusé,
expiré ou absent, la pile continue sur le mot de passe sans autre geste. `sufficient` convient donc, alors que le verrou,
qui n'a que le doigt dans sa pile, exige `requisite` (D242). **Dix secondes** : choix de JuneI, le même délai dans l'îlot
et dans `sudo`. Plus court, il aurait demandé de se hâter ; plus long, il aurait fait attendre celui qui tape déjà son mot
de passe.

*Coût : un `sudo` lancé hors de portée du lecteur (à distance, terminal sans doigt posé) attend jusqu'à 10 s avant l'invite
du mot de passe ; il suffit de taper, l'invite arrive d'elle-même (D245 fait de même dans l'îlot). `faillock` reste
`preauth` avant le doigt : un compte bloqué ne lit aucun doigt.*

*Touché : `systeme/etc/pam.d/polkit-1`, `systeme/etc/pam.d/sudo`, `deploy.py`, carnet.*

### D244 · Le doigt refusé se dit par un glyphe d'empreinte sous la date, rien au repos

28 novembre 2026 · L2-37. JuneI a retenu l'**option 2** de la fiche pour dire que le lecteur a refusé. **Au repos, rien** : l'écran
verrouillé reste le décor sobre de D238, sans icône de plus. **Sur un refus**, un glyphe d'empreinte Phosphor bold
(`fingerprint`, icône `dunei-empreinte` de la section `[verrou]` de `icones/correspondances.toml`, bold par D101) paraît sous
la date, à la taille `medallionGlyph` (18) et en `color.error`, avec la secousse du champ, puis s'efface au ressort fondu
`verrouRefus` (900 ms, le même délai que les points rouges de D240). Le glyphe ne porte aucun texte : « Empreinte non
reconnue » tiendrait mal sous une horloge monumentale et dirait en mots ce que la secousse et la couleur disent déjà.

- **Raison.** Un indice permanent aurait promis une écoute que le verrou ne garantit pas (compte bloqué, lecteur absent) ;
  un verrou muet quand le doigt est refusé aurait laissé JuneI sans réponse. Le refus est le seul moment où l'information
  est utile. Le blocage du compte ne fait pas paraître le glyphe : aucun doigt n'a été lu, et le message de PAM sous le
  champ le dit déjà.
- **Coût.** Rien n'indique, au repos, que le doigt est lu : il faut le savoir. Si l'usage le réclamait, un indice discret
  s'ajouterait sans toucher au refus.

*Touché : `coque/Verrou/Contenu.qml`, `icones/correspondances.toml`, `icones/phosphor/`, `motion.toml` (`verrouRefus`), bible 0.54.*

### D245 · L'îlot d'autorisation dit « Doigt ou mot de passe », garde la phrase tapée et efface le supplément anglais

28 novembre 2026 · L2-37, précise D225. Avec `sufficient` (D243), l'agent polkit reçoit d'abord l'invite du doigt, puis,
si elle échoue ou expire, celle du mot de passe. Trois règles font que l'îlot ne gêne jamais celui qui tape.

- **Libellé.** Pendant l'attente du doigt, le champ dit « Doigt ou mot de passe » ; à un refus, la ligne d'état dit
  « Empreinte non reconnue. ». Le libellé d'état est celui de l'état présent, sans sous-titre (le principe de D181).
- **Phrase gardée.** Ce qui est tapé pendant l'attente du doigt n'est pas perdu : l'îlot montre « Vérification », le garde et
  le soumet dès que PAM demande le mot de passe. Sans cela, quelqu'un qui tape sans attendre verrait sa phrase refusée ou effacée au moment où
  l'invite change.
- **Supplément effacé.** `fprintd` laisse un supplément en anglais dans l'invite ; il est
  effacé dès que le mot de passe est demandé, pour ne pas laisser une consigne périmée à côté du champ.
  **Attente du doigt : 10 s**, comme dans `sudo` (D243).

*Coût : l'îlot garde un petit état de plus (la phrase en attente), testé dans `tests/test_autorisation.py`. Un compte bloqué
peut afficher un instant « Empreinte non reconnue. » avant que `faillock` soit lu, car `preauth` n'est pas silencieux dans
cette pile : le garder silencieux aurait écarté la pile de `system-auth`, que le contrôle de dérive compare (D247).*

*Touché : `coque/Autorisation/Autorisation.qml`, `autorisation.js`, `tests/test_autorisation.py`, bible 0.54.*

### D246 · Relance du doigt, arrêt après trois erreurs rapprochées, nouvel essai d'un compte bloqué

28 novembre 2026 · L2-37. La coque, seule maîtresse de la cadence (D242), suit ces règles, toutes dans `verrou.js`
(`suiteEmpreinte`) et testées sans lecteur. **Doigt refusé** : relance après `empreinteRelance` (1 s) ; une relance
immédiate aurait fait pulser le glyphe tant qu'un doigt reste posé sur le lecteur. **Trois erreurs consécutives à moins de
2 s d'écart** (lecteur absent, occupé ou muet) : l'écoute s'arrête ; elle reprend à la prochaine touche ou au prochain
mouvement du pointeur et s'efface au verrouillage suivant. Un écart de 2 s ou plus remet la chaîne à zéro : une erreur
isolée n'arrête rien. **Compte bloqué** (`preauth` refuse, aucun doigt lu) : pas de glyphe, nouvel essai après `empreinteBlocage` (60 s), sans
boucle. Les deux délais sont des jetons de `motion.toml` (1000 et 60000).

- **Raison.** Une chaîne d'erreurs rapprochées veut dire pas de doigt enregistré, pas de lecteur ou lecteur en panne : le
  mot de passe reste, et réessayer sans fin ne servirait à rien. Mais un arrêt jusqu'au prochain verrou laisserait le doigt
  mort si le lecteur n'était que réclamé un instant par un autre processus (cas observé au banc) ; une touche ou un
  mouvement du pointeur relancent donc l'écoute une fois. Une relance à 1 s plutôt qu'à 0 évite de faire pulser le glyphe.
  *Choix de Claude, à corriger au besoin.*
- **Règle corrigée en cours de route.** La première écriture de la fenêtre comparait les erreurs à la première de la chaîne
  et non à la précédente ; la relecture de la tâche 3 l'a relevé contre la fiche, et la règle est devenue « écart avec
  l'erreur précédente inférieur à 2 s ». `onError` n'est pas câblé : toute erreur est suivie d'un `completed(Error)`, accepté.
- **Coût.** La reprise après veille n'est pas câblée en propre : la première touche ou le premier mouvement relancent
  l'écoute (voir D241 pour le correctif possible).

*Touché : `coque/Verrou/verrou.js`, `Empreinte.qml`, `Verrou.qml`, `Saisie.qml` (`abandonner`), `motion.toml`
(`empreinteRelance`, `empreinteBlocage`), `tests/test_verrou.py`.*

### D247 · `make install` reprend un fichier de paquet resté intact ; la dérive des piles se contrôle

28 novembre 2026 · L2-37, précise D45 et D223. `/etc/pam.d/sudo` et `/etc/pam.d/hyprlock` sont des fichiers de paquet sans
marque `SYSTEM_MARK` : `plan_systeme` refusait de les écraser. Il apprend à les reprendre quand ils sont **encore intacts** :
`_paquet_intact` (`pacman -Qqo` pour trouver le paquet, puis `pacman -Qii`) ne rend vrai que si le fichier est marqué
`[unmodified]`. Un fichier modifié à la main reste refusé, comme avant. **Contrôle de dérive.** `pam-derive` compare désormais
les trois piles écrites en toutes lettres (`PAM_REGLES` : `polkit-1`, `sudo`, `hyprlock`) à `system-auth` ; `_pile_auth` ignore
les lignes `pam_fprintd`, qui sont la différence voulue.

- **Raison.** Écrire une pile PAM complète au lieu d'inclure `system-auth` (D248) fait que la pile suit mal les évolutions
  du paquet `pambase` ; le contrôle de dérive est ce qui empêche une pile périmée de passer inaperçue. La reprise des
  fichiers intacts évite une étape manuelle, contraire à « une commande » (D45).
- **Coût.** Les mises à jour d'Arch de `sudo` et de `hyprlock` livreront désormais leur fichier en `.pacnew`, que `pacman`
  ne remplace plus : à examiner à chaque fois (carnet), en gardant nos lignes. Un oubli ne casse rien tant que les piles du
  paquet restent compatibles, et `pam-derive` le dit si `system-auth` change.

*Touché : `deploy.py` (`_paquet_intact`, `plan_systeme`, `_pile_auth`, `PAM_REGLES`), `tests/test_deploy.py`, carnet.*

### D248 · Secours `hyprlock` au doigt et piles qui ne comptent plus un abandon comme un échec

28-29 novembre 2026 · L2-37, trouvé pendant la recette. **Secours.** `hyprlock.conf` active l'empreinte
(`fingerprint enabled = true`), `ready_message` « Doigt ou mot de passe », `present_message` « Lecture… », et une étiquette
`$FPRINTPROMPT` à 0,-130. `hyprlock` lit le doigt par `fprintd` en D-Bus, hors de PAM : sa pile ne porte donc aucune ligne
`pam_fprintd`. Il n'existe pas d'option pour le texte d'échec, qui resterait en anglais (`$FPRINTFAIL`) : il n'est pas affiché,
l'écran se contente de redemander. **La découverte.** Quand le doigt ouvre `hyprlock`, celui-ci abandonne la demande de mot
de passe qu'il avait ouverte en parallèle ; `pam_unix` rend alors `authtok_err` (code 20), que la pile du paquet comptait
comme un échec pour `faillock` (`deny = 5`, D224). Cinq ouvertures au doigt en quinze minutes auraient donc bloqué le compte
dix minutes. Un Ctrl+C à l'invite de `sudo` comptait de même. **Relevé** sur un banc PAM isolé (`pam_start_confdir` par
`ctypes`, `faillock` dans un dossier temporaire) : un abandon rend 20 (`authtok_err`), un mauvais mot de passe 7 (`auth_err`).

**Règle.** Les piles `hyprlock` et `sudo` écrivent `system-auth` en toutes lettres avec `authtok_err=die conv_err=die` sur
`pam_unix` : un abandon met fin à la pile avant `authfail`, un mauvais mot de passe compte toujours. `polkit-1` avait déjà
cet écart depuis D223 et le reprend. `hyprlock` trace encore « pam_authenticate failed » dans son débogage : c'est
l'abandon, sans effet sur le compteur.

- **Raison.** Le doigt n'a de sens que si l'ouvrir ne ronge pas la tolérance du mot de passe. `faillock` doit compter ce
  qui est une tentative, pas ce qui est un renoncement.
- **Coût.** Trois piles copiées au lieu d'une inclusion, et le risque de dérive que D247 contrôle. Écarté : relever
  `deny`, qui aurait affaibli la protection contre un vrai essai de mots de passe.
- **Vérifié à l'écran** le 29 novembre : `faillock --user` vide après chaque essai (verrou, îlot, `sudo`, secours).

*Touché : `systeme/etc/pam.d/hyprlock`, `sudo`, `polkit-1`, `config/hypr/hyprlock.conf`, `deploy.py`, `tests/test_deploy.py`.*

### D249 · Limites assumées de l'empreinte

29 novembre 2026 · L2-37. Recette validée à l'écran par JuneI ; les limites suivantes sont connues, dites et acceptées.

- **Le disque** n'est jamais déverrouillé par le doigt (D241).
- **Reprise après veille** : non câblée explicitement ; une touche ou le pointeur relancent l'écoute (D246).
- **Le lecteur au démarrage de session** : `hyprlock` (verrou initial) et la coque peuvent tous deux le réclamer ; c'est
  ce que la relance par touche ou par pointeur (D246) rattrape.
- **Compte bloqué** : l'îlot peut afficher brièvement « Empreinte non reconnue. » (D245).
- **Texte d'échec de `hyprlock`** : non affiché, faute d'option pour le traduire (D248).

*Touché : notes de direction, carnet.*

## 2026-11-29 — Environnement de développement (L3-23)

### D250 · Code - OSS depuis les dépôts Arch

Le paquet `code` rejoint le groupe `outils`. Code - OSS couvre l’édition et la navigation
TypeScript, et Arch le fournit dans `extra`. VSCodium passe par l’AUR sur Arch et sort du
périmètre des dépôts autorisés par DuneI. L’atelier IA reste régi par L1-26 et chaque projet
fixe ses versions de runtime et ses réglages d’éditeur.

Recette sur Caladan avec un projet Next.js : ouverture du projet dans Code - OSS, `npm ci` avec Node 22
et npm 12.0.2, génération de Prisma et réponse HTTP 307 de Next.js sur la racine. Le service
TypeScript du projet résout l’import de la page d’accueil vers `src/utils/routes.ts`.
La navigation dans l’interface a été confirmée à l'écran par JuneI le 27 décembre 2026.

*Touché : manifeste des paquets, backlog, notes de direction, carnet.*

## 2026-11-29 — Trousseau de secrets (L2-25)

### D251 · Le trousseau est `gnome-keyring`, et ses invites passent par un pont vers l'îlot (approche A)

29 novembre 2026 · L2-25. Repérage : `gnome-keyring` 1:51.1 sert l'API freedesktop Secret Service
(`org.freedesktop.secrets`), que `libsecret`, `gh`, `git`, Electron et Chromium savent tous employer ; son démon est lié à
`gcr-base-3` 3.41.2. Les paquets ajoutés au groupe `session` de `paquets.toml` sont `gnome-keyring`, `python-cryptography` et
`python-gobject`. **Approche A retenue :** le démon demande ses mots de passe à un service D-Bus, `org.gnome.keyring.SystemPrompter` ;
un pont (`config/bin/dunei-trousseau-prompter`) prend ce nom et transmet chaque invite à l'îlot d'autorisation de la coque, qui
réutilise le code de l'îlot polkit (L2-24). La fenêtre GTK de `gcr-prompter` n'apparaît donc jamais tant que la coque tourne.

- **Raison.** Un coffre qui s'ouvre dans une fenêtre étrangère à la coque romprait la règle de D225 (une seule demande
  d'autorisation, un seul visage).
- **Coût.** Un pont à maintenir, et un format d'échange chiffré à tenir exact (D254).

*Touché : `paquets.toml`, `config/bin/dunei-trousseau-prompter`, `coque/Autorisation/AgentTrousseau.qml`,
`coque/Autorisation/FluxTrousseau.qml`, fiche et plan de L2-25.*

### D252 · Le pont parle à la coque en lignes JSON sur stdio

29 novembre 2026 · L2-25. L'agent polkit (D225) s'appuie sur la bibliothèque d'agent de Quickshell. Il n'en existe pas pour les
invites du trousseau : le pont est lancé par `AgentTrousseau.qml` comme processus fils, et ils s'échangent une ligne JSON par
message sur l'entrée et la sortie standard. La coque le lance, et le relance une fois s'il tombe.

- **Raison.** Un tube sur stdio est la voie la plus courte et la plus testable : un faux pont d'essai suffit pour éprouver la
  coque, et la mort de la coque se lit comme une fin de flux (EOF) que le pont sait traiter (D258). C'est un écart assumé à la
  règle suivie pour polkit, qui passe par une bibliothèque d'agent.
- **À la mort de la coque**, le pont répond « non » à l'invite en cours, la clôt et s'arrête. Vérifié sur la machine : un seul pont,
  enfant de `qs`, aucun orphelin.

*Touché : `config/bin/dunei-trousseau-prompter`, `coque/Autorisation/AgentTrousseau.qml`, `tests/test_trousseau_pont.py`,
`tests/test_trousseau.py`.*

### D253 · Le pont sert `org.gnome.keyring.internal.Prompter` en D-Bus brut, sans `Gcr.Prompt`

29 novembre 2026 · L2-25. La première idée était un objet PyGObject implémentant `Gcr.Prompt`. Relevé : PyGObject 3.58.1 passe un
`user_data` nul aux méthodes virtuelles asynchrones de `Gcr.Prompt`, et le processus s'arrête sur une erreur de segmentation. Le
pont sert donc l'interface `org.gnome.keyring.internal.Prompter` directement sur le bus, sans passer par `Gcr`.

- **Raison.** Un contournement par `ctypes` a été refusé pour un pont de sécurité, qui garde des mots de passe. Le D-Bus brut est plus long à écrire mais ne dépend d'aucun défaut de liaison.
- **Réversibilité.** Si PyGObject corrige le défaut, `Gcr.Prompt` redevient possible sans toucher à la coque, le protocole sur
  stdio (D252) ne changeant pas.

*Touché : `config/bin/dunei-trousseau-prompter`, `tests/test_trousseau_pont.py`.*

### D254 · L'échange `[sx-aes-1]` : `password-strength` toujours envoyé, secret partagé sans complément

29 novembre 2026 · L2-25. Le démon chiffre les mots de passe qu'il échange avec l'invite : Diffie-Hellman MODP 1536, HKDF-SHA256
vers 16 octets, AES-128-CBC. Deux découvertes, toutes deux faites contre le vrai démon.

- **`password-strength`.** Le pont doit envoyer cette propriété avec le mot de passe de création ; sans elle, le démon lit un mot
  de passe vide et demande « Store passwords unencrypted? », ce qui proposerait de stocker en clair.
- **Secret partagé sans complément.** Le secret Diffie-Hellman est écrit sans complément ni zéro de tête, pour tous les clients.
  L'endurance (1 200 échanges sur 1 200 contre le démon, `DUNEI_ESSAI_LONG=1`) a montré que la forme complétée échouait une fois
  sur 256.
- **Raison.** Le défaut d'une fois sur 256 est exactement celui qu'aucun essai à la main ne voit, et qui aurait refusé un mot de
  passe juste de temps en temps. Il est fixé par un test de bout en bout, optionnel parce que long.

*Touché : `config/bin/dunei-trousseau-prompter`, `tests/test_trousseau_pont.py`.*

### D255 · « login » se crée par la voie PAM du verrou, démon déjà lancé

29 novembre 2026 · L2-25. La connexion est automatique (D49) : aucun mot de passe tapé ne peut ouvrir un coffre à l'ouverture de
session. La première occasion est le verrou. `systeme/etc/pam.d/hyprlock` gagne `auth optional pam_gnome_keyring.so`, en dernière
ligne `auth`, après `authsucc`. En phase `auth`, `pam_gnome_keyring` ouvre ou crée le trousseau « login » seulement si le démon
tourne déjà ; sinon il garde le mot de passe pour l'ouverture de session, qui n'arrive jamais au verrou. Création de « login » :
verrouiller une fois, puis déverrouiller au mot de passe (étape du carnet) ; `make check` signale l'absence de
`~/.local/share/keyrings/login.keyring` par la note `trousseau-absent`.

- **Raison.** C'est le seul moment où le mot de passe de JuneI est tapé sans que le disque soit chiffré. La ligne est `optional` :
  sans démon, l'authentification réussit quand même.
- **Épreuve** sur un banc PAM (`pam_exec` à la place de `pam_unix`, `faillock` temporaire) : sans démon, `auth` rend 0 ; avec démon,
  « login » est créé ; un faux mot de passe compte un seul échec ; un trousseau verrouillé est rouvert. Sur la machine,
  `login.keyring` est créé et `faillock` est inchangé.

*Touché : `systeme/etc/pam.d/hyprlock`, `deploy.py` (pile `auth`, note `trousseau-absent`), `tests/test_deploy.py`, carnet.*

### D256 · Le démon du trousseau est démarré à l'installation, par son unité `.socket`

29 novembre 2026 · L2-25, trouvé pendant la recette. D255 suppose le démon lancé au moment du verrou. `gnome-keyring-daemon.socket`
est ajoutée à `session.toml` et démarrée dès `make install` : `deploy.py` accepte désormais les unités `.socket`.

- **Raison.** Une activation par socket garantit que le démon existe avant que `pam_gnome_keyring` le cherche, sans exiger de
  redémarrer la session.
- **Coût.** Le démon tourne à l'ouverture de session, qu'un client demande ou non un secret.

*Touché : `session.toml`, `deploy.py`, `tests/test_deploy.py`.*

### D257 · Une demande polkit passe devant une demande du trousseau

29 novembre 2026 · L2-25. Quand une demande polkit arrive pendant une demande du trousseau, l'îlot sert d'abord polkit ; la
demande du trousseau revient en tête de file sans être annulée. C'est un écart au point de vigilance 3 du plan (« la seconde
attend »).

- **Raison.** Sinon `pam_fprintd` accorderait en silence une action invisible : une action polkit invisible à l'écran
  pourrait être accordée par un doigt posé pour autre chose.
- **Accepté à la recette** du 29 novembre.

*Touché : `coque/Autorisation/`, `tests/test_autorisation.py`, fiche.*

### D258 · Limites assumées du trousseau

29 novembre 2026 · L2-25. Connues, dites à JuneI et acceptées.

- **Une fin d'invite reçue juste après une réponse compte comme réussite** (« Autorisé »), même si le client abandonne : le
  protocole de `gcr` ne distingue pas les deux cas.
- **Course au démarrage.** Si un client demande un secret avant que la coque ait lancé le pont, `gcr-prompter` peut répondre à sa
  place, par une fenêtre GTK sans coque.
- **Mot de passe de session changé.** Le trousseau « login » garde l'ancien : `gnome-keyring` ne suit un changement que par
  `pam_sm_chauthtok`, absent de nos piles.
- **Le doublon d'entrée** possible entre `libsecret` et `gh` est inoffensif.

*Touché : notes de direction, carnet.*

### D259 · Agent SSH, drapeaux Electron, aide `git` et migration de `gh`

29 novembre 2026 · L2-25. Les clients du trousseau sont câblés ainsi.

- **Agent SSH.** `gcr-ssh-agent.socket` est ajoutée à `session.toml` ; `SSH_AUTH_SOCK` est posé par
  `config/uwsm/env.d/dunei-ssh-agent` et vaut après la prochaine connexion.
- **Electron.** `config/electron-flags.conf` porte `--password-store=gnome-libsecret`.
- **`git`.** La destination `trousseau` de `deploy.py` pose `credential.helper libsecret` seulement si la clé est absente : une
  valeur de l'utilisateur est respectée, et une aide illisible se dit par la note `aide-git-illisible`.
- **`gh`.** Migration à la main : `gh auth logout && gh auth login` ; le jeton passe dans le trousseau (« (keyring) ») et
  `hosts.yml` n'a plus de `oauth_token`.
- **Raison.** Les quatre sont des réglages d'utilisateur, jamais des secrets : le dépôt n'en porte aucun. Respecter la valeur
  existante de `git` évite d'écraser un choix de JuneI.

*Touché : `session.toml`, `config/uwsm/env.d/dunei-ssh-agent`, `config/electron-flags.conf`, `deploy.py`, `tests/test_deploy.py`.*

### D260 · Recette du trousseau : bouton « Créer », message du démon gardé en anglais

29 novembre 2026 · L2-25. Recette validée à l'écran par JuneI le 29 novembre : ouverture, échec (« Mot de passe incorrect. »),
création avec écart et « Autorisé » capturés sur l'îlot réel ; la clé SSH est couverte par les tests, seul le titre diffère.
Deux choix à la recette.

- **Bouton « Créer » pendant la création**, au lieu d'« Ouvrir » : le geste est une création, deux saisies (la seconde sous
  « Confirmer », un écart donnant « Les deux saisies diffèrent. »). « Ouvrir » reste pour l'ouverture, « Autoriser » pour une
  confirmation. Titres : « Ouvrir le trousseau », « Créer le trousseau », « Ouvrir la clé ».
- **Message du démon gardé tel quel.** Faute de locale française, il arrive en anglais (« Authentication required ») ; gardé à la recette.
- **Jeton** `[trousseau]` actif dans l'îlot.

*Touché : `coque/Autorisation/FluxTrousseau.qml`, `tests/test_trousseau.py`, fiche.*

### D261 · Le thème se propage par un démon à la demande : une unité `.path`, un service `oneshot`

30 novembre 2026 · L2-26. Choix B de JuneI parmi trois formes de démon (chef d'orchestre, démon à la demande, démon permanent sur D-Bus).

- **Forme.** `dunei-theme.path` surveille `theme.json` et `bureau.json` et lance `dunei-theme-appliquer.service` (`Type=oneshot`),
  qui régénère les sorties, recharge les applications, mémorise l'état appliqué puis s'éteint. Aucun processus de DuneI ne vit
  au repos (D80).
- **Un seul chemin.** Quel que soit l'auteur du changement (`dunei-theme`, `dunei-fond`, plus tard le panneau de thème), le
  même service travaille ; la forme A, où chaque commande recharge elle-même, laisserait en retard toute autre écriture.
- **Regroupement.** Un verrou `flock` et 100 ms de calme (500 ms au plus) fusionnent une rafale de clics ; l'unité `.path` ne
  voit pas une écriture faite pendant que son service tourne, donc le service relit l'empreinte des entrées à la fin et
  recommence si elle a changé. Le verrou est le fichier `theme.verrou`, distinct du dossier `verrou/` qui sert à l'écran de
  verrouillage.
- **Démarrage.** `make install` lance le service une fois, par `systemctl --user start` et non par un lancement direct :
  l'environnement est celui du gestionnaire, la sortie va au journal, et un échec du démon ne bloque pas l'installation.
- **Raison.** Zéro coût au repos, un seul chemin d'écriture, et la limite de déclenchement de systemd (2 s, 200) devient
  inatteignable par un usage humain grâce au regroupement.

*Touché : `config/systemd/user/dunei-theme.path`, `dunei-theme-appliquer.service`, `dunei_theme/appliquer/`, `deploy.py`, `Makefile`, fiche L2-26.*

### D262 · La teinte appartient au fond d'écran, et le fond inconnu se propose

30 novembre 2026 · L2-26. Choix C de JuneI parmi trois politiques (imposée, proposée à chaque fois, liée au fond).

- **Liée au fond.** Chaque fond d'écran garde la teinte que JuneI a acceptée pour lui. Le service range la teinte appliquée
  sous l'entrée du fond courant de `teintes.json`, qu'elle vienne d'une proposition adoptée, gardée ou d'un choix à la main ;
  revenir sur un fond rend sa dernière teinte. Le fond du thème a sa propre entrée, de clé `theme` (55 au départ).
- **Clé.** L'empreinte SHA-256 du contenu de l'image, non son chemin : un fond renommé ou déplacé reste reconnu, pour un coût de
  lecture négligeable (1 ms pour 222 Ko, mesuré).
- **Image inconnue.** Au premier passage, la teinte extraite par `dunei_theme.hue` est recalée sur une teinte permise (D263) et
  écrite dans `proposition.json`, la teinte en vigueur ne changeant pas. La coque présente la proposition (D268) ; « Adopter »
  appelle `dunei-theme teinte <proposée>`, « Garder » `dunei-theme teinte <en vigueur>`, et dans les deux cas le fond ne redemande plus.
  Ignorer la proposition la laisse en place jusqu'au prochain changement de fond.
- **Accent de la pastille.** `proposition.json` porte l'accent du thème actif à la teinte proposée, calculé par le service : la
  coque ne calcule jamais de couleur.
- **Raison.** Imposer une teinte sans la montrer prive JuneI du contrôle (principe du projet) ; la proposer à chaque fois
  l'importune. Une teinte rappelée sans question après la première acceptation concilie les deux.

*Touché : `dunei_theme/appliquer/fond.py`, `etat.py`, `config/bin/dunei-theme`, `coque/Presquile/`, fiche L2-26.*

### D263 · Une teinte qui fait tomber un plancher de contraste est interdite, et la bible est corrigée

**Révisée par D456 : toutes les teintes sont permises.**

30 novembre 2026 · L2-26. Décision de JuneI, à la relecture de la fiche.

- **Constat.** Le plancher de contraste de chaque rôle (D83) ne tient pas à toutes les teintes : 22 teintes sur 72 en font tomber
  au moins un (10, 75, 80, 135 à 185, 215, 280 à 305, 350), alors que la construction se contentait d'avertir.
- **Décision.** Une telle teinte est interdite, jamais appliquée. `dunei_theme.teintes` calcule la liste des teintes permises ;
  `dunei-theme teinte` refuse une teinte interdite (code 2) ; le service refuse celle qu'un `theme.json` écrit à la main y
  amènerait (rien n'est écrit, l'erreur va au journal) ; la teinte extraite d'un fond se recale sur la teinte permise la plus proche, la plus basse à égalité.
- **Contrôle.** `make check` publie la liste des interdites et échoue si la teinte par défaut ou la teinte de repli en fait
  partie. Les teintes permises sont aussi inscrites dans `coque-tokens.json` (clé `teintes`), d'où la coque les lit sans les recalculer.
- **Bible.** Le chapitre 2 est corrigé : le plancher est garanti pour toute teinte permise, non pour toutes les teintes.
- **Raison.** Appliquer une teinte qui rend un texte illisible contredit la règle qui fait le thème ; rendre les 72 teintes
  valides en retouchant les jetons reste possible plus tard, comme travail de design à part.

*Touché : `dunei_theme/teintes.py`, `config/bin/dunei-theme`, `Makefile`, bible chapitre 2, fiche L2-26.*

### D264 · Les jetons appliqués appartiennent au démon, `make install` ne les recopie plus

30 novembre 2026 · L2-26.

- **Propriété.** `coque-tokens.json` et `hyprland-tokens.lua` sont désormais des sorties du démon, écrites à la teinte choisie.
  `make install` cesse de les copier depuis `generated/`, qui reste la référence à la teinte par défaut (tests, planche), et
  lance le service : une installation ne rétablit plus la teinte 55 par-dessus la teinte de JuneI. Au tout premier passage,
  où le fichier manque, les jetons sont semés.
- **Générateur à l'exécution.** `make install` copie le paquet `dunei_theme` et `tokens.toml` dans `$XDG_DATA_HOME/dunei/theme/` :
  le service ne dépend pas de l'emplacement du dépôt (règle 5).
- **Schéma.** Le générateur écrit une clé `_schema` ; `Theme.qml` valide le document entier et refuse un autre numéro ou un
  groupe manquant, en gardant les valeurs précédentes. Cela clôt le reliquat laissé à L2-26 par la section L2-01 du carnet.
- **Marque et dérive.** Les contrôles de `deploy.py` traitent ces deux fichiers comme sorties du démon.

*Touché : `deploy.py`, `Makefile`, `dunei_theme/emitters/quickshell.py`, `coque/Theme/Theme.qml`, fiche L2-26.*

### D265 · Le portail d'apparence est servi par `xdg-desktop-portal-gtk` ; `tokens.css` et `appearance-portal.conf` disparaissent

30 novembre 2026 · L2-26. Choix A de JuneI ; constat : aucun fournisseur de `org.freedesktop.portal.Settings` sur la machine
(`ReadOne` répondait « No such interface »).

- **Choix.** `xdg-desktop-portal-gtk` sert `color-scheme` depuis `gsettings org.gnome.desktop.interface`, qui est écrit à chaque
  bascule de moment. Code, Electron, kitty et libadwaita le suivent à chaud. Le portail ne sert pas `accent-color` ;
  un fournisseur DuneI en Python (`org.freedesktop.impl.portal.Settings`) le servirait, mais un processus resterait vivant : il
  pourra remplacer ce choix plus tard sans toucher au reste.
- **Réglage.** `hyprland-portals.conf` reprend le contenu du fichier du paquet et ajoute `org.freedesktop.impl.portal.Settings=gtk` ;
  `make install` redémarre `xdg-desktop-portal` quand ce fichier change, car il n'est lu qu'au démarrage.
- **Retraits.** `appearance-portal.conf`, devenu inutile, et `tokens.css`, que rien n'employait hors des tests du crochet, quittent
  les sorties. kitty gagne `kitty-couleurs.conf` (fond, texte, sélection et curseur, tirés des rôles existants ; les 16 couleurs
  ANSI restent au lot 4), inclus par `kitty.conf` ; Code reçoit `window.autoDetectColorScheme`, inséré textuellement
  (format JSONC, jamais réécrit). Aucun fichier de l'utilisateur n'est écrasé : import ajouté, clés fusionnées.
- **Écartés d'emblée.** matugen et wallust (leurs couleurs en conflit avec la bible), darkman (limité à sway et niri).

*Touché : `paquets.toml`, `config/xdg-desktop-portal/hyprland-portals.conf`, `dunei_theme/emitters/`, `config/kitty/kitty.conf`, `deploy.py`.*

### D266 · GTK3 bâti sur adw-gtk3, deux thèmes DuneI-A et DuneI-B alternés

30 novembre 2026 · L2-26. Deux constats : GTK ne relit un thème que si son nom change ; et l'Adwaita de GTK3 ignore les couleurs
nommées de libadwaita qu'émet `emit_gtk3`.

- **Base.** Le CSS de DuneI se pose sur `adw-gtk3` (clair) ou `adw-gtk3-dark` selon le moment ; le paquet `adw-gtk-theme` entre dans `paquets.toml`.
- **Alternance.** Les couleurs sont écrites dans `~/.local/share/themes/DuneI-{A,B}/gtk-3.0/gtk.css`, et `gtk-theme` bascule d'un
  emplacement à l'autre à chaque changement, ce qui force le rechargement. LibreOffice ne suit qu'à la réouverture.
- **GTK4 et libadwaita.** `~/.config/gtk-4.0/dunei.css`, importé par une ligne ajoutée à `gtk.css` sans le réécrire (aucune application
  de ce genre n'est installée : la cible est prête).

*Touché : `dunei_theme/emitters/gtk.py`, `dunei_theme/appliquer/sorties.py`, `paquets.toml`, fiche L2-26 (0.3).*

### D267 · Ordre des rechargements fixé, et `reduced-motion` est une énumération

30 novembre 2026 · L2-26. L'ordre est tiré des défauts constatés chez noctalia et DMS, où une application restait « en retard d'un cran ».

- **Ordre.** Hyprland (un seul `hyprctl reload config-only`, seulement si un de ses fichiers a changé), thème GTK3, `color-scheme`
  (seulement si la valeur change), pulsation `reduced-motion` pour GTK4, signal KDE `notifyChange`, `SIGUSR1` à kitty. Une
  sortie identique à celle en place n'est ni écrite ni rechargée ; un outil absent est sauté et noté au journal, jamais fatal.
- **Pulsation.** `org.gnome.desktop.a11y.interface reduced-motion` n'est pas un booléen mais l'énumération `no-preference` / `reduce` :
  le service passe à `reduce`, attend 100 ms et restaure la valeur d'origine, même en cas d'erreur. Trouvé au `make install` réel,
  corrigé aussitôt.
- **Raison.** Les applications GTK4 ne relisent leurs imports qu'au changement d'un réglage ; la pulsation les y oblige sans éclair.

*Touché : `dunei_theme/appliquer/recharges.py`, tests du service.*

### D268 · Révision de D83 : la bascule de thème s'anime, et la proposition de teinte a sa forme

30 novembre 2026 · L2-26. Deux arbitrages ; la forme de la proposition est arrêtée à la recette à l'écran du 30 novembre.

- **D83 révisé.** D83 posait que la bascule du thème s'applique d'un bloc, sans animation. Elle s'anime désormais, conformément à la
  règle « tout changement visible s'anime » : `ColorSpring` ne reconnaît plus un changement de thème pour sauter, la bascule de
  famille, de moment ou de teinte fait glisser les couleurs par le ressort déjà employé pour les états. Les ressorts d'état se
  posent en 115 à 164 ms ; la coque revient à zéro au repos. Le disque et la poignée désactivés, reliquat de L2-44, restent en saut.
- **Une transition en vague est envisagée à part** (backlog L2-86) : elle ne remplace pas cette règle, elle la prolonge pour le
  passage jour/nuit.
- **Forme de la proposition.** Elle est seule dans la presqu'île, sans les bureaux (la maquette validée la posait à leur droite,
  variante B) : une pastille de l'accent proposé, le libellé « Teinte du fond », deux boutons sans texte, « Adopter » par une
  coche et « Garder » par une croix. Les boutons sont des points de bureau fermés agrandis (`presquile.bouton` 16,
  `presquile.glyphe` 10), glyphes Phosphor bold. Priorité 1 dans l'arbitre, sous le volume, l'alerte et la galerie, qui reculent
  d'un cran : la proposition persiste et ne doit pas masquer un module passager. Sous « ne pas déranger », elle reste affichée,
  sans son ni retour d'elle-même (D181) ; en plein écran, elle se cache et revient à la sortie.
- **Raison.** Les points de bureau agrandis reprennent une forme que la presqu'île connaît déjà, et une proposition sans les
  bureaux se lit d'un coup d'œil.

*Touché : `coque/Theme/ColorSpring.qml`, `coque/Presquile/`, bible chapitre 2 et annexe E, fiche L2-26 (0.4).*

### D269 · Les teintes permises sont gardées sur disque

**Révisée par D456 : la liste et son cache n'existent plus.**

30 novembre 2026 · L2-26. Relevé de latence, `perf-report.md`.

- **Constat.** Un tour du service durait 3,5 à 4 s : la liste des teintes permises, ≈ 0,75 s à calculer, l'était jusqu'à trois fois
  par tour (le cache à une place était remplacé par une copie profonde) et à chaque lancement, le service étant un `oneshot`.
- **Décision.** `teintes.valides(data, memoire)` lit `$XDG_STATE_HOME/dunei/teintes-permises.json` si sa clé correspond. La clé est le SHA-256
  du TOML (JSON trié) et des sources `dunei_theme/*.py` : toute retouche de `tokens.toml` ou des règles de contraste l'invalide.
  `quickshell.emit` reçoit la liste du service ; sans elle, son comportement est inchangé pour `make generes`.
- **Effet mesuré.** Changement de teinte : 3,54 s → 0,55 s ; bascule jour/nuit : 3,70 s → 0,45 s ; rien à faire : 1,91 s → 0,40 s ;
  premier lancement après installation : 0,78 s de plus, une seule fois.
- **Écartés après mesure.** Un cache du hachage de l'image (1 ms) ; sauter `quickshell.emit` à teinte inchangée (23 ms) ; revoir
  l'ordre des écritures (`coque-tokens.json` est déjà écrit le premier).

*Touché : `dunei_theme/teintes.py`, `dunei_theme/appliquer/`, `dunei_theme/emitters/quickshell.py`.*

### D270 · `dunei-theme reproposer` revient sur un refus

30 novembre 2026 · L2-26. Constat : après « Garder », la proposition ne revenait jamais pour ce fond, sans moyen de la rappeler.

- **Commande.** `dunei-theme reproposer` lance `dunei-theme-appliquer --reproposer`. Le service, seul écrivain de `teintes.json` et
  de `proposition.json`, prend son verrou, oublie l'entrée du fond actuel et remet à `None` le fond mémorisé de `applique.json`,
  puis fait un tour normal : le fond redevient inconnu et la règle 2 de la décision écrit la proposition, sans toucher à la
  teinte en vigueur ni au thème.
- **Cas limites.** Si la teinte extraite égale la teinte en vigueur, la proposition est écrite quand même (la décision ne compare
  pas une teinte extraite) : « Garder » la referme. Sans image propre (fond du thème, image illisible), le service sort en 1 avec
  un message et ne modifie rien.
- **Raison.** Le service reste l'unique écrivain de l'état de teinte ; la commande n'en touche aucun fichier elle-même.

*Touché : `dunei_theme/appliquer/__main__.py`, `config/bin/dunei-theme`, `config/bin/dunei-theme-appliquer`, fiche L2-26 (0.6).*

## 2026-12-01 — Aide-mémoire des raccourcis (L2-28)

### D271 · Un groupe obligatoire par raccourci, lecture en direct, fusion par descriptions identiques (révision de D35)

1er décembre 2026 · L2-28. Constat : `SUPER + /` était une touche réservée (D35), sans rien derrière, et la table `raccourcis.lua`
ne disait à quel groupe appartenait aucune liaison.

- **Décision.** Chaque entrée de la table porte un champ `groupe`, obligatoire : une chaîne, ou `false` pour une liaison volontairement
  absente de l'aide-mémoire (touches matérielles, gravées sur le clavier). `clavier.lua` le préfixe à la description passée à
  Hyprland (« Fenêtre : Fermer »), et `M.verifier` refuse une entrée sans `groupe`. La coque lit `hyprctl binds -j` au démarrage et à
  chaque `configreloaded`, puis fusionne en une ligne les liaisons de même groupe, de même description et de mêmes modificateurs
  (quatre flèches, bureaux 1 à 4, deux crans de molette). Une description n'est jamais fusionnée avec une autre.
- **Révision de D35.** La réserve de `SUPER + /` est levée : l'entrée devient la liaison « Session : Ces raccourcis »
  (`qs ipc -c dunei call raccourcis basculer`). Les autres touches réservées de D35 le restent.
- **Raison.** Hyprland garde déjà la liste des liaisons et la rend à jour après chaque rechargement : une seconde liste, tenue à la
  main, finirait par diverger de la table. Un groupe obligatoire fait qu'un oubli échoue au contrôle au lieu de cacher une liaison en
  silence.

*Touché : `config/hypr/donnees/raccourcis.lua`, `config/hypr/modules/clavier.lua`, `coque/Raccourcis/`, fiche L2-28 (0.3).*

### D272 · L'aide-mémoire est une encoche du bord bas, en couche Overlay, qui prend le clavier et ferme les autres calques

1er décembre 2026 · L2-28.

- **Décision.** `Encoche` apprend le côté bas ; l'aide-mémoire est une encoche centrée, collée au bord bas, au verre de la
  presqu'île (`glass.presquile`, E3), aux angles évasés, sur un calque `dunei-raccourcis` de la couche Overlay. Il s'ouvre sur l'écran
  qui a le focus, prend le clavier en mode exclusif et se ferme par Échap, par un clic dehors (`HyprlandFocusGrab`) ou par un second
  `SUPER + /` (bascule). Il passe au-dessus d'une fenêtre en plein écran, contrairement à la presqu'île qui s'efface (D97), parce
  qu'il est demandé par l'utilisateur.
- **Autres calques ouverts.** La prise du clavier de l'aide-mémoire remplace celle du panneau des notifications, de la galerie ou du
  menu de déconnexion, qui se lèvent et se ferment comme sous un clic dehors. Aucun arbitre partagé entre modules n'est ajouté.
- **Raison.** La forme et le verre sont ceux du panneau des notifications, validés à l'écran : l'aide-mémoire en est la transposition au
  bord bas, sans composant nouveau de forme.

*Touché : `coque/Presquile/Encoche.qml`, `coque/Presquile/encoche.js`, `coque/Raccourcis/`, `coque/shell.qml`.*

### D273 · Sur `arrakis-core`, l'aide-mémoire est lié à `SUPER + SHIFT + code:60`

1er décembre 2026 · L2-28. Constat : sous la disposition `fr`, « / » se tape `Maj + :`, et la touche suit le symbole « / » de chaque
clavier (choix de JuneI).

- **Décision.** `machines/arrakis-core.lua` remplace la liaison par `SUPER + SHIFT + code:60` (`remplacer("SUPER + slash", …)`).
  `caladan`, en disposition `gb`, garde `SUPER + slash`.
- **Raison.** Hyprland résout le symbole d'un raccourci par un état XKB sans modificateurs (`xkb_state_key_get_one_sym` sur
  `m_xkbSymState`, qui ne reçoit que le groupe, v0.57.2, `src/keybinds/Manager.cpp` et `src/devices/IKeyboard.cpp`) : Maj + « : »
  donne `colon`, jamais `slash`, et `SUPER + SHIFT + slash` ne se déclencherait pas. Un raccourci `code:` compare le code physique, quelle
  que soit la disposition (D159). Lu dans les sources de Hyprland et dans la keymap (`xkbcli compile-keymap --layout fr` : `<AB09> = 60`) ;
  le banc imbriqué n'a pas pu être monté sans siège (aucun dorsal), donc **non éprouvé sur le matériel : recette de JuneI sur
  `arrakis-core`**.
- **Conséquence.** Le panneau affiche cette liaison « Super + Shift + : » : la table de noms de `raccourcis.js` porte une entrée
  `60 → « : »` propre à la disposition `fr` (essai `test_azerty`).

*Touché : `config/hypr/machines/arrakis-core.lua`, `tests/test_hyprland_machine.py`.*

### D274 · La prise du clavier n'est activée qu'une fois la fenêtre active

1er décembre 2026 · L2-28. Constat : à l'écran, l'aide-mémoire se refermait dans la milliseconde qui suivait son ouverture.

- **Cause.** Hyprland 0.57.2, au commit d'un calque déjà mappé qui devient exclusif au clavier, appelle `g_pSeatManager->setGrab(nullptr)`
  (`src/desktop/view/LayerSurface.cpp`) : toute prise en cours est levée, la nôtre comprise (`cleared`). Côté coque, le mode clavier est
  un état de surface double-tamponné, qui n'atteint le compositeur qu'au commit suivant, alors que la demande de prise part dès que
  `active` passe à vrai. Activée dans le même tour que l'ouverture, la prise arrivait avant ce commit et était levée aussitôt.
- **Décision.** `HyprlandFocusGrab.active` vaut `EtatRaccourcis.ouvert && Window.active` : la fenêtre ne devient active qu'à la
  réception du clavier (`wl_keyboard.enter`), que Hyprland envoie en traitant le commit exclusif, donc après sa levée des prises. Le
  clavier reste en `Exclusive`.
- **Essais écartés.** Activer sur le premier `frameSwapped` après l'ouverture : 5 réussites sur 10, le rendu en fil séparé pouvant
  signaler une image avant le commit exclusif.
- **Mesures (bureau 4).** Sans le correctif : 0 ouverture tenue sur 4. Avec : 6 sur 6 en mouvement normal, 8 sur 8 en mouvement réduit.
- **Raison.** Un événement du compositeur ordonne la prise sans dépendre d'aucune animation ni d'aucun délai.

*Touché : `coque/Raccourcis/CalqueRaccourcis.qml`.*

### D275 · Les colonnes gardent chaque groupe d'un seul tenant (écart à la maquette B)

1er décembre 2026 · L2-28.

- **Décision.** `colonnes(groupes, n)` répartit les groupes en `n` colonnes contiguës, dans l'ordre de la table, en cherchant la
  répartition qui rend la colonne la plus haute la plus basse possible ; un groupe n'est jamais coupé ni éloigné de son voisin d'ordre.
  À l'écran : [Fenêtre] [Déplacement] [Bureaux, Applications] [Capture, Session].
- **Écart.** La maquette B posait [Fenêtre, Capture] [Déplacement, Applications] [Bureaux] [Session], répartition que l'ordre contigu
  ne produit pas. La colonne la plus haute compte 9 lignes au lieu de 10 (362 px au lieu de 386) ; l'écart au-dessus d'un titre qui en
  suit un autre est de 12 px (échelle d'espacement) au lieu de 10.
- **Raison.** La lecture suit l'ordre de la table, qui reste l'unique source de l'ordre des groupes ; une répartition contiguë et
  optimale est déterministe et ne demande aucune liste d'ordre dans les jetons.

*Touché : `coque/Raccourcis/raccourcis.js`, `coque/Raccourcis/ContenuRaccourcis.qml`.*

### D276 · Le contenu reste construit, à opacité nulle, quand l'aide-mémoire est fermé

1er décembre 2026 · L2-28 ; écart conscient à `FormePanneau`, qui démonte le sien.

- **Décision.** Le contenu est construit en permanence et ne devient visible que par son opacité. La hauteur du calque (hauteur du
  contenu plus marge d'ombre) est donc connue avant la première ouverture, et la surface ne change de taille qu'une fois, au démarrage
  (78 px avec le seul en-tête, puis 382 px après la première lecture), hors de tout mouvement. Elle est constante ensuite : 1536 × 382
  fermée comme ouverte, masque de saisie vide quand elle est fermée.
- **Raison.** La forme bouge, la surface ne bouge pas (D132, D134) : redimensionner un calque en mouvement est ce que ces décisions
  interdisent. Limite connue : une relecture de la configuration qui change le nombre de lignes pendant que l'aide-mémoire est ouvert
  redimensionne la surface ; le cas est rare et hors mouvement.

*Touché : `coque/Raccourcis/CalqueRaccourcis.qml`, `coque/Raccourcis/FormeRaccourcis.qml`.*

### D277 · Le capuchon de touche et le glyphe Super dessiné

1er décembre 2026 · L2-28.

- **Décision.** Les touches s'affichent en capuchons (`Capuchon.qml` : fond `color.controlRaised`, rayon `radius.small`, liseré
  `material.edgeLight` en haut, texte `textSecondary` 12 px `weightMedium`, 20 px de haut, 22 px de large au minimum, marge de 6 px) ; le
  jour, les contrôles clairs prennent le contour d'un pixel et l'ombre de la bible. La touche Super porte un glyphe dessiné, quatre
  carrés pleins égaux séparés d'un jour, en `color.textEmphasis` (`GlypheSuper.qml`, 11 px, jeton `raccourcis.glyphe`).
- **Raison.** Le `windows-logo` de Phosphor est l'ancien drapeau en perspective, alors que JuneI a le logo moderne gravé sur ses
  claviers. Les dimensions de la maquette deviennent la table `[raccourcis]` de `tokens.toml`, émise dans `coque-tokens.json`.

*Touché : `coque/Raccourcis/Capuchon.qml`, `coque/Raccourcis/GlypheSuper.qml`, `tokens.toml`.*

### D278 · La surveillance résidente meurt avec sa coque

1er décembre 2026 · L2-08 (correctif).

- **Décision.** `Relance.qml` lance son processus de surveillance (`nmcli monitor`) par `setpriv --pdeathsig TERM` : le noyau
  lui envoie SIGTERM dès que la coque qui l'a lancé meurt, quelle que soit la manière, SIGKILL compris. Un test de
  `RelanceTest` tue la coque d'essai et vérifie que la surveillance ne lui survit pas.
- **Raison.** Les coques d'essai des tests sont arrêtées par SIGKILL ; leur `nmcli monitor` était rattaché à `systemd --user` et
  continuait de tourner. En quatre jours, 1 610 orphelins s'étaient accumulés, par paquets de 28 à 183 selon les passages de la
  suite. À chaque événement de NetworkManager (balayage Wi-Fi, contrôle de connectivité), tous se réveillaient ensemble : la charge
  montait à 338, la vidéo saccadait et la frappe se figeait toutes les cinq à dix minutes. Corriger chaque harnais de test qui tue
  `qs` aurait laissé le défaut ouvert à un vrai plantage de la coque ; le signal de mort du parent le ferme à la source, avec un
  outil d'util-linux présent sur toute Arch.

*Touché : `coque/Barre/Relance.qml`, `tests/test_barre.py`.*

## 2026-12-02 — Suite de tests en parallèle (L2-87)

### D279 · La suite de tests tourne en parallèle, une classe par processus

2 décembre 2026 · L2-87.

- **Décision.** `make test` lance `tests/parallele.py` au lieu de `unittest discover`. Le lanceur recense les tests, les groupe
  par classe et fait tourner chaque classe dans son propre processus, sur autant de processus que de cœurs (`-j` pour en changer).
  Les durées du dernier passage, gardées dans `tests/.durees.json` hors de git, ordonnent les unités de la plus longue à la plus
  courte ; une classe plus longue que la durée visée (le total réparti sur les processus, trente secondes au moins) est fractionnée
  en paquets de tests. Chaque unité a son groupe de processus, tué à sa fin, pour qu'aucune coque d'essai ni aucun faux binaire ne
  lui survive. La sortie d'une unité va dans un fichier temporaire et non dans un tube, pour qu'un descendant qui la garde
  ouverte ne retienne pas la suite ; un Ctrl-C tue les unités en cours, qui ne le reçoivent pas du terminal ; le fichier de
  durées est remplacé d'un coup, et ignoré s'il est illisible. `make test T="reseau verrou"` restreint la suite aux modules
  nommés, et sert aux tests ciblés en cours de feature.
- **Raison.** La suite durait 29 min 30, sur un seul cœur des douze de `caladan`, et l'essentiel de ce temps est de l'attente :
  démarrage des coques d'essai, ressorts, échéances des scripts. Le chronométrage par module l'a montré, et un premier passage
  parallèle naïf a donné à chaque module la même durée qu'en série : les modules ne se disputent pas le processeur. Par module, la
  suite tombait à 4 min 06, bornée par `test_dunei_verrou` ; par classe, avec cette classe fractionnée, à 2 min 30 environ.
  Le lanceur est écrit en Python standard : pytest et pytest-xdist auraient apporté deux paquets à la machine et au contrôle
  GitHub pour le même découpage. L'isolement de `XDG_RUNTIME_DIR` par unité, envisagé, a été écarté : les coques d'essai sur la
  vraie session y trouvent le socket Wayland et celui de Hyprland, et aucun passage n'a montré d'interférence entre unités.

*Touché : `tests/parallele.py`, `Makefile`, `.gitignore`.*

### D280 · Une unité en échec est relancée seule, et nommée instable si elle passe

2 décembre 2026 · L2-87.

- **Décision.** Après la phase parallèle, chaque unité en échec est relancée une fois, seule. Si elle passe, le bilan la nomme
  dans une ligne « instables », test par test, sans faire échouer la suite ; si elle échoue encore, la suite échoue, avec la sortie
  des deux passages.
- **Raison.** Plusieurs scénarios jouent contre des échéances réelles de quelques centaines de millisecondes (les scripts du
  verrou, le glissement du micro de la presqu'île) ; sous la charge de douze coques d'essai, leur ordre se décale parfois. Élargir
  chaque échéance à l'aveugle affaiblirait ces tests ; ignorer les échecs cacherait un vrai défaut intermittent, comme l'ont été
  les orphelins de D278. La relance seule tranche entre les deux et garde la trace : un test qui revient souvent dans la ligne
  « instables » se mesure et se corrige à part.

*Touché : `tests/parallele.py`.*

### D281 · Trois tests rendus sûrs sous charge

2 décembre 2026 · L2-87.

- **Décision.** La fenêtre de la coque d'essai du clavier prend une hauteur plancher de 1 000 px. `attendre_valeur`, dans
  `test_coque_composants`, attend jusqu'à une échéance mesurée en temps (`DELAI`) et non plus quarante relectures. `CarteTest.test_actions`,
  dans `test_notifications`, compare la hauteur de la carte au pixel près, et non plus au texte exact.
- **Raison.** `test_valeur_sans_contour` échouait déjà en série, une fois sur six environ, et une fois sur deux en parallèle. Un
  relevé de la géométrie au moment de l'échec a montré une fenêtre de 569 px pour une colonne de 581 : la fenêtre offscreen ne suit
  pas toujours la croissance de son contenu, et le centre de la valeur, à 572 px, tombait hors de la fenêtre, si bien que le pointeur
  simulé ne survolait rien. Deux hypothèses avaient été écartées par la mesure auparavant : une fenêtre pas encore active, puis un
  mouvement de pointeur perdu pendant une animation. Avec le plancher, douze passages sur douze réussissent. La carte de
  notification, elle, se pose à 78,0015 px sous charge : le ressort se déclare au repos à quelques millièmes de pixel de sa cible.

*Touché : `coque/Composants/essai/clavier/shell.qml`, `tests/test_coque_composants.py`, `tests/test_notifications.py`.*


## 2026-12-02 — Historique du presse-papiers (L2-31)

### D282 · cliphist tenu en mémoire, porté par un seul script ; cinq entrées, doublons remontés en tête

2 décembre 2026 · L2-31. Constat : une copie effaçait la précédente, et rien ne permettait de retrouver ce qu'on avait copié une
minute plus tôt, images comprises.

- **Décision.** L'historique est tenu par `cliphist` (dépôt `extra`, 1:0.7.0-2), piloté par un unique script,
  `config/bin/dunei-presse-papiers`, dont les sous-commandes sont `liste`, `remettre`, `oublier`, `stocke [texte|image]` et `veille`.
  La base vit dans `$XDG_RUNTIME_DIR/dunei/presse-papiers.db`, un tmpfs : rien n'est écrit sur le disque et l'historique se vide au
  redémarrage. Il garde cinq entrées (`-max-items 5`) ; une copie déjà présente est remontée en tête (`-max-dedupe-search 5`, cliphist
  lui donne alors un nouvel identifiant). La veille est l'unité `dunei-presse-papiers.service`, activée par `session.toml` ; les
  paquets `cliphist` et `wl-clipboard` entrent dans le groupe `session` de `paquets.toml`.
- **Rejets.** `wl-clip-persist`, qui relit et réoffre toutes les copies, y compris celles que leur application marque sensibles ;
  Quickshell seul, dont `clipboardText` ne voit que le texte et n'offre aucune veille.
- **Raison.** Changer d'outil, c'est réécrire ce seul script : la coque ne connaît que ses sous-commandes (règle de modularité). La
  mémoire seule tient la promesse faite à JuneI qu'aucune copie, même brève, ne touche le disque.

*Touché : `config/bin/dunei-presse-papiers`, `config/systemd/user/dunei-presse-papiers.service`, `paquets.toml`, `session.toml`, fiche L2-31 (0.3).*

### D283 · Deux veilleurs typés, et le texte écarte toute copie qui offre aussi une image

2 décembre 2026 · L2-31. Constat : la fiche laissait au constructeur le choix entre un veilleur et deux. À l'essai réel de « Copier
l'image » dans Firefox, l'image entrait deux fois dans l'historique : un fragment de HTML (`<meta><img>`) et le PNG.

- **Décision.** Deux veilleurs `wl-paste` (`--type text` et `--type image`), jamais `--primary`. Le veilleur texte, par `stocke texte`,
  écarte toute copie qui offre aussi un type `image/*` : seule l'image reste. Un veilleur unique sans `--type` aurait rangé le HTML
  à la place de l'image.
- **Coût accepté.** Une copie qui offre à la fois un texte riche et une image (des cellules de tableur, par exemple) ne garde que
  l'image.
- **Raison.** C'est la seule combinaison essayée qui produit une entrée unique et juste pour la copie d'image de Firefox, qui est le
  cas courant de JuneI.

*Touché : `config/bin/dunei-presse-papiers`, fiche L2-31 (0.3).*

### D284 · cliphist 0.7.0 réel : plafond de 5 Mo mesuré, type MIME déduit, heures tenues par le script

2 décembre 2026 · L2-31. Constat : la fiche se fondait sur la documentation de la branche de développement de cliphist. La 0.7.0
installée n'a ni `list -fields` ni `-max-store-size`.

- **Décision.** Le plafond de taille est celui de cliphist, environ 5 Mo par copie, fixe et non réglable. Il a été mesuré sur
  `caladan` : une capture `grim` de l'écran entier, 1920 × 1200, pèse 756 Kio, très en dessous. Le type MIME se déduit de l'aperçu
  de la liste. L'heure de chaque copie, que cliphist ne donne pas, est notée par le script lui-même : `stocke` lance
  `cliphist store`, puis date la nouvelle tête, sous verrou `flock`, dans `presse-papiers.horodatages.json`, à côté de la base, donc
  en mémoire elle aussi.
- **Raison.** La fiche promettait une borne relevée à 32 Mo et un champ d'horodatage ; l'outil réel ne les offre pas, et l'écart
  mesuré montre que la borne par défaut suffit à une capture d'écran entière.

*Touché : `config/bin/dunei-presse-papiers`, fiche L2-31 (0.3).*

### D285 · Une encoche du bord gauche ; remettre sans coller ; Oublier vide la copie courante

2 décembre 2026 · L2-31.

- **Décision.** La surface est une encoche du bord gauche, centrée en hauteur (maquette v2, variante G2, choisie par JuneI). Pour la
  tracer, l'`Encoche` de la presqu'île apprend le côté « gauche » (`tracerGauche`, miroir de `tracerLateral`). Calque
  `dunei-presse-papiers`, verre des autres surfaces, cible IPC `pressepapiers`, table `[pressepapiers]` de `tokens.toml`.
  « Remettre » refait de la copie choisie la copie courante (`cliphist decode | wl-copy --type <mime>`) sans simuler de collage :
  JuneI colle avec `Ctrl+V`. « Oublier » (Suppr) retire l'entrée ; sur l'entrée de tête, il vide aussi le presse-papiers
  (`wl-copy --clear`). La surface reste ouverte et le curseur suit `curseurApresOubli`.
- **Rejet.** Le collage simulé : peu fiable d'une application à l'autre, et le terminal colle avec `Ctrl+Maj+V`.
- **Raison.** Remettre la copie sans coller laisse à JuneI le choix du moment et de l'application ; vider la copie courante à
  l'oubli empêche que l'entrée « oubliée » reste collable.

*Touché : `coque/PressePapiers/`, `coque/Presquile/Encoche.qml`, `coque/Presquile/encoche.js`, `tokens.toml`.*

### D286 · Bitwarden ne marque pas ses copies : garde-fou de mémoire seule, de sortie après cinq copies et de Suppr

2 décembre 2026 · L2-31. Constat : `wl-clipboard` 2.3 sait lire le marqueur `x-kde-passwordManagerHint`, que KeePassXC ou Klipper
posent pour dire qu'une copie est sensible. Bitwarden, le gestionnaire de JuneI, ne le pose pas, et Wayland ne dit pas de quelle
application vient une copie.

- **Décision.** Un mot de passe copié depuis Bitwarden entre dans l'historique. JuneI accepte ce risque avec un garde-fou : la
  mémoire seule (D282), la sortie après cinq nouvelles copies, et Suppr, qui oublie l'entrée et vide la copie courante (D285).
- **Raison.** Aucun moyen fiable de reconnaître la source d'une copie n'existe ; un filtre devinerait. Le garde-fou rend l'oubli
  immédiat quand il importe.

*Touché : `config/bin/dunei-presse-papiers`, fiche L2-31 (0.3).*

### D287 · `SUPER + SHIFT + V` ouvre l'historique

2 décembre 2026 · L2-31.

- **Décision.** Le raccourci est `SUPER + SHIFT + V`, dans le groupe « Applications » de `raccourcis.lua`, avec la description
  « Presse-papiers » ; il appelle `qs ipc -c dunei call pressepapiers basculer`, et l'aide-mémoire (L2-28) l'affiche.
- **Raison.** `SUPER + V` bascule déjà la fenêtre entre flottante et tuilée.

*Touché : `config/hypr/donnees/raccourcis.lua`.*

### D288 · Un curseur qui grandit sans plaque, un survol sur vrai mouvement, un contenu montré après la lecture

2 décembre 2026 · L2-31.

- **Décision.** La rangée courante grandit (52 px contre 44, texte de 15 contre 13, vignette de 80 × 45 contre 64 × 36) et prend sa
  couleur, son numéro à l'accent ; les autres sont grisées ; aucune plaque. Le survol ne déplace le curseur que sur un vrai mouvement
  du pointeur : sans cela, les rangées qui glissent sous un pointeur immobile volaient le curseur à l'ouverture. Une image à la taille
  d'un écran se nomme « Capture L × H », avec les tailles physiques lues dans `Hyprland.monitors` (à l'échelle 1,25, la taille
  logique de Quickshell ne correspondait pas). La surface n'affiche son contenu qu'après la lecture déclenchée par l'ouverture, pour
  ne jamais montrer d'entrées périmées ; une seule lecture à la fois ; la hauteur de cinq rangées est réservée (surface constante,
  D132, D134).
- **Raison.** Chacun de ces points est le correctif d'un défaut vu à l'écran ou à l'essai réel ; la règle du curseur sans plaque
  vient des décisions de la coque.

*Touché : `coque/PressePapiers/`, `tokens.toml`.*

### D289 · Dix copies au lieu de cinq ; plus de pied d'aide

2 décembre 2026 · L2-31, à la recette. JuneI a éprouvé l'historique à l'écran et trouvé le fonctionnement juste.

- **Décision.** L'historique garde dix copies (`ENTREES = 10`, et la recherche des doublons porte aussi sur dix). Les touches 1 à 9
  choisissent les neuf premières, la touche 0 la dixième ; la dixième rangée s'affiche « 0 », comme sa touche, ce qui garde la
  colonne des numéros d'un seul chiffre de large. Le pied « Entrée Remettre », « Suppr Oublier », « Échap Fermer » et son filet sont
  retirés : la surface ne montre plus que l'en-tête et les rangées, dont la hauteur de dix est réservée (surface constante).
- **Raison.** Cinq copies se sont révélées trop courtes à l'usage, et les touches s'apprennent vite : le pied encombrait sans aider.
- **Conséquence.** Le garde-fou de Bitwarden (D286) s'allonge : un mot de passe non oublié par Suppr reste désormais jusqu'à dix
  nouvelles copies. La mémoire seule et Suppr restent inchangés. La surface mesure environ 620 px de haut sur un écran de 960.

*Touché : `config/bin/dunei-presse-papiers`, `coque/PressePapiers/`, fiche L2-31 (0.5).*

### D290 · La coque porte la luminosité : touches par IPC, repli `brightnessctl`, écriture par logind

2 décembre 2026 · L2-29. Constat : les touches de luminosité agissaient, sous le verrou compris, mais rien ne s'affichait, et
chaque pas s'appliquait d'un coup. JuneI a retenu l'approche A de la fiche : la coque devient maîtresse de la luminosité.

- **Décision.** `XF86MonBrightnessUp` et `XF86MonBrightnessDown` appellent la coque, `qs -c dunei ipc call luminosite monter`
  (ou `baisser`), avec un repli `brightnessctl -e2.2 -n2 set 5%+` (ou `5%-`) si la coque est absente : même courbe, sans fondu ni
  affichage. Drapeaux inchangés, `locked` et `repeating`. Le singleton `EtatLuminosite` (`coque/Luminosite/`) repère l'écran et le
  clavier rétroéclairés dans sysfs, tient la luminosité perçue et écrit par la méthode `SetBrightness` de la session logind, appelée
  par `busctl`. Un seul processus d'écriture tourne à la fois ; les valeurs demandées pendant qu'il travaille ne sont pas mises en
  file : seule la dernière part ensuite, l'écran avant le clavier. Un échec d'écriture s'écrit une fois par série d'échecs au
  journal de Quickshell, et non une fois par image du fondu.
- **Mesures sur `caladan`.** Une écriture par `busctl` prend environ 6 ms ; l'appel IPC d'une touche à la coque, environ 68 ms.
- **Raison.** Seule la coque peut à la fois afficher le niveau et animer le passage d'une valeur à l'autre. logind écrit sans droit
  particulier sur le périphérique, comme `brightnessctl`. Le repli garde les touches vivantes quand la coque est arrêtée ou en
  redémarrage, ce qui compte sous le verrou.

*Touché : `config/hypr/donnees/raccourcis.lua`, `coque/Luminosite/EtatLuminosite.qml`, `coque/Luminosite/qmldir`, fiche L2-29 (1.0).*

### D291 · Courbe perceptive d'exposant 2,2, plancher affiché « 0 % », grille de 5

2 décembre 2026 · L2-29. Constat : la courbe du lot 1 (`brightnessctl -e4`, exposant 4) faisait couvrir au dernier pas, de 95 à
100 %, près d'un cinquième de la luminosité matérielle ; les pas du haut sautaient, ceux du bas ne se voyaient pas.

- **Décision.** La luminosité perçue suit une courbe d'exposant 2,2, celle de `brightnessctl -e2.2`, entre un plancher matériel de 2
  (la plus faible valeur brute qui laisse l'écran lisible) et le maximum du périphérique. Le plancher s'affiche « 0 % » : l'écran ne
  s'éteint jamais par les touches. Les touches avancent sur une grille de 5 points perçus ; une valeur hors grille, posée par la
  page Écran ou par un autre outil, s'arrondit au cran suivant dans le sens de l'appui (37 monte à 40 et baisse à 35). La logique
  pure vit dans `coque/Luminosite/luminosite.js` (`versBrut`, `versPercu`, `pasSuivant`, `etatsClavier`), testée sans Quickshell.
- **Rejet.** L'exposant 4 du lot 1, pour la raison du constat.
- **Raison.** L'exposant 2,2 est la correction gamma usuelle : des pas égaux en pourcentage y paraissent à peu près égaux à l'œil,
  ce qui rapproche le réglage de celui de Windows que JuneI prenait pour modèle.

*Touché : `coque/Luminosite/luminosite.js`, `config/hypr/donnees/raccourcis.lua` (repli), `tests/test_luminosite.py`.*

### D292 · Un fondu au ressort `reflow` ; sysfs relu à chaque appui ; mouvement réduit posé

2 décembre 2026 · L2-29.

- **Décision.** Le passage d'un niveau à l'autre glisse au ressort `reflow`, critique et sans dépassement : environ 200 ms à l'œil,
  269 ms jusqu'à 1 % près d'après `generated/motion.json`, autant en montée qu'en descente. Chaque appui part de la valeur en cours
  du ressort, si bien que des appuis rapides ou une touche tenue cumulent leurs pas sans à-coup. À chaque appui, la coque relit la
  valeur brute dans sysfs : une valeur changée par un autre outil (`dunei-attenuer`, `brightnessctl`) est adoptée sans fondu, sans
  écriture et sans annonce, puis le pas part de là. Le repérage des périphériques ne relit pas la valeur pendant qu'un fondu court,
  pour ne pas le couper. En mouvement réduit, la nouvelle valeur est posée d'un coup.
- **Rejet.** Le ressort `state` (164 ms en montée, 115 ms en descente) : plus vif, mais asymétrique, la baisse aurait été plus rapide
  que la hausse.
- **Raison.** `reflow` est le seul ressort symétrique sans dépassement de `motion.toml` ; un dépassement ferait clignoter l'écran
  au-delà de la valeur visée. Relire à chaque appui laisse `dunei-attenuer` tel quel (fiche, approche A).

*Touché : `coque/Luminosite/EtatLuminosite.qml`, `tests/test_luminosite.py`.*

### D293 · La presqu'île annonce la luminosité avec la jauge du volume ; deux icônes, seuil à 50

2 décembre 2026 · L2-29.

- **Décision.** Un genre d'annonce « luminosite » rejoint ceux du son. L'Annonceur de la presqu'île écoute `EtatLuminosite` comme
  `EtatAudio` et retient la dernière annonce reçue ; le module `Volume.qml` est généralisé : le remplissage vaut le pourcentage perçu,
  l'icône de seuil est à gauche, le pourcentage à droite. Deux icônes seulement : `display-brightness-low` sous 50 %,
  `display-brightness-high` à partir de 50 %, tirées de Phosphor bold (`sun-dim` et `sun`, table `[barre]` de
  `icones/correspondances.toml`). La sourdine n'existe pas pour la luminosité : la jauge n'est jamais coupée.
- **Écart à la fiche.** La fiche parlait de trois niveaux (basse, moyenne, haute) et laissait le choix des icônes au constructeur ;
  deux soleils de Phosphor bold suffisent à dire « sombre » ou « clair », le pourcentage portant la précision. À juger à l'écran.
- **Raison.** Une seule jauge pour le son et la luminosité garde la presqu'île cohérente et évite un module de plus ; le
  remplacement d'un module par l'autre suit déjà les trois temps de D124.

*Touché : `coque/Presquile/Annonceur.qml`, `coque/Presquile/Volume.qml`, `coque/Barre/icones.js`, `icones/correspondances.toml`,
`icones/phosphor/`.*

### D294 · Le rebond de butée : l'encoche s'élargit de 8 px puis revient, symétrique

2 décembre 2026 · L2-29. Constat : la fiche promettait de faire sentir la butée, quand une touche pousse au-delà de 0 ou de 100 %,
et laissait la forme du rebond au jugement de l'écran.

- **Décision.** Une annonce marquée `butee` élargit l'encoche de 8 px (`rebondAmplitude`), au ressort `window`, puis la ramène à sa
  largeur ; la cible revient à zéro dès le sommet atteint, en gardant la vitesse acquise. Le rebond s'ajoute hors du ressort de
  largeur de la scène (`Scene.largeurAffichee`), pour ne pas retarder l'entrée du contenu d'un module qui arrive. Il est symétrique,
  des deux côtés de l'encoche centrée. Il n'est jamais rejoué quand le module est remonté (retour d'un autre module), et il est
  absent en mouvement réduit. Une touche tenue en butée renvoie une annonce à chaque répétition : l'élargissement reste maintenu
  tant que la touche est tenue.
- **Écart à la fiche.** La fiche disait « vers le bord poussé » : l'encoche est centrée et s'élargit des deux côtés, quel que soit
  le sens de la butée. La forme reste à juger à l'écran à la recette.
- **Raison.** Un signal de butée bref, porté par la forme et non par un texte, suit le principe du retour visuel sans bruit ;
  séparer le rebond du ressort de largeur évite qu'il retienne l'entrée du contenu.

*Touché : `coque/Presquile/Volume.qml`, `coque/Presquile/Scene.qml`, `coque/Presquile/Presquile.qml`, `tests/test_presquile.py`.*

### D295 · La butée du volume se décide sur la valeur lue avant, par `dunei-volume`

2 décembre 2026 · L2-29. Constat : quand le volume est déjà à 100 % ou à 0 %, `wpctl` ne change rien et PipeWire n'émet aucun
événement : la coque ne peut pas savoir qu'une touche a été pressée.

- **Décision.** Les touches de volume appellent `dunei-volume haut|bas` (`config/bin/`, lié dans `~/.local/bin` par `make install`).
  Le script lit le volume, applique toujours `wpctl set-volume -l 1` de 5 %, puis, si la valeur lue avant était déjà au bout de sa
  course (1,00 ou plus en montant, 0,00 en descendant), appelle `qs -c dunei ipc call audio buter haut|bas` ; un échec de cet appel
  est ignoré. Il ne relit pas le volume après le réglage. `EtatAudio` émet alors une annonce « volume » marquée `butee`, qui
  déclenche le rebond de D294. La sourdine n'est pas une butée : volume coupé à 40 %, la touche baisse le volume comme avant. Seule
  l'annonce « volume » porte le champ `butee` ; il est absent des autres genres du son, ce qui garde intacts les tests d'égalité
  exacte des annonces, et la presqu'île le lit par vérité.
- **Rejet.** Relire après `wpctl` et comparer : PipeWire peut appliquer le réglage en retard, et une relecture trop tôt pouvait
  voir l'ancienne valeur, donc une fausse butée.
- **Coût accepté.** Si `wpctl` bornait un jour autrement que par `-l 1`, une butée réelle sous 1,00 ne rebondirait pas.
- **Raison.** La valeur d'avant est la seule information sûre au moment de l'appui ; le son reste réglé par `wpctl`, sans dépendre
  de la coque.

*Touché : `config/bin/dunei-volume`, `config/hypr/donnees/raccourcis.lua`, `coque/Audio/EtatAudio.qml`, `coque/Audio/audio.js`,
`tests/test_dunei_volume.py`, fiche L2-29 (1.0).*

### D296 · Une page « Écran » dans les Paramètres ; pas de popover, la luminosité rejoindra celui du thème

2 décembre 2026 · L2-29.

- **Décision.** Le registre des Paramètres gagne la page « Écran », groupe « Système », glyphe `video-display` (Phosphor `monitor`),
  teinte 4. Elle porte la carte « Luminosité », une `Jauge` de la luminosité perçue au pas de 1, et la carte « Clavier », le
  rétroéclairage en `Onglets`, un onglet par état selon le maximum du périphérique : deux états si le maximum vaut 1, trois s'il
  vaut 2, et ainsi de suite jusqu'à 3 ; au-delà, éteint, moitié et maximum. Chaque carte est masquée sans son périphérique. La
  jauge règle l'écran sans annonce dans la presqu'île. La page relance le repérage à son ouverture, pour montrer le niveau du
  clavier changé par le micrologiciel (`Fn + Espace`).
- **`Jauge.iconeCliquable`.** Une propriété nouvelle, vraie par défaut ; fausse, l'icône n'est qu'un symbole et le clic revient à
  la jauge. Elle solde la promesse de D144.
- **Pas de popover.** Décision de JuneI : la luminosité rejoindra le popover du thème (L2-52), sans popover propre.
- **Coût accepté.** La recherche des Paramètres propose « Luminosité » et « Rétroéclairage du clavier » même sur une machine qui n'a
  pas ces périphériques, car `EtatParametres.presents` n'est alimenté par aucun service (L2-88). Une carte masquée parce que le
  matériel apparaît ou disparaît à chaud change sans animation.
- **Raison.** Le réglage fin et le clavier ont leur place dans les Paramètres ; les touches restent le geste courant.

*Touché : `coque/Parametres/Registre.qml`, `coque/Luminosite/PageEcran.qml`, `coque/Composants/Jauge.qml`, `icones/correspondances.toml`,
`tests/test_parametres.py`, `tests/test_coque_composants.py`.*

### D297 · Une touche de luminosité tenue, ou tapée en rafale, avance de 10 points au lieu de 5

3 décembre 2026 · L2-29, recette.

- **Constat.** À la recette, JuneI met 4 s à aller d'un bout à l'autre de l'échelle, touche tenue. La coque n'est pas en cause :
  vingt appels rapprochés atteignent l'écran moins de 0,6 s après le dernier. Les touches de luminosité de `caladan` passent par le
  bus vidéo ACPI (`video-bus`), qui envoie chaque appui déjà relâché : la répétition de Hyprland ne s'y applique pas, et c'est le
  micrologiciel qui renvoie un appui toutes les 240 ms environ tant que la touche est tenue (sonde du 3 décembre 2026). Vingt pas de
  5 points à ce rythme font près de 5 s. Un premier seuil de 90 ms, calé sur la répétition du clavier, ne se déclenchait jamais.
- **Décision.** `EtatLuminosite` retient l'instant de chaque appui ; un appui qui suit le précédent de moins de 300 ms (`RAFALE`,
  `luminosite.js`) avance de 10 points (`PAS_RAFALE`) au lieu de 5, qu'il vienne d'une touche tenue ou d'une rafale tapée (JuneI
  juge bonne la vitesse d'une rafale de 3 à 5 appuis par seconde). Le premier appui, et tout appui isolé, gardent le pas fin de 5.
  La grille reste celle des multiples de 5 : une valeur hors grille s'y arrondit d'abord, quelle que soit la taille du pas. Touche
  tenue, le trajet complet passe d'environ 4,8 s à environ 2,4 s.
- **Écartés.** Raccourcir le délai de répétition de Hyprland, qui vaut aussi pour la frappe ; raccourcir le fondu d'un pas isolé,
  que JuneI juge bon tel quel.
- **Raison.** Le pas fin sert au réglage précis, la touche tenue au trajet long ; seule la cadence des appuis distingue les deux.

*Touché : `coque/Luminosite/luminosite.js`, `coque/Luminosite/EtatLuminosite.qml`, `tests/test_luminosite.py`.*

### D298 · Les services déclarent aux Paramètres les conditions que la recherche réclame

3 décembre 2026 · L2-88.

- **Constat.** `EtatParametres.presents`, la liste des conditions que lit la recherche des Paramètres, n'était tenue que par la
  page Wi-Fi, pour « joint ». Or une page n'existe qu'une fois montrée : avant toute visite de la page Wi-Fi, la recherche ne
  trouvait ni le réseau joint, ni son adresse, ni son routeur. La page « Écran » (L2-29) ne déclarait rien : la recherche
  proposait la luminosité et le rétroéclairage du clavier même sur une machine qui n'en a pas.
- **Décision.** `EtatParametres` tient un objet `conditions` et offre `declarer(condition, vrai)` ; `presents` en dérive, en
  lecture seule. Les services, toujours vivants, déclarent leurs conditions : `EtatLuminosite` déclare « ecran » et « clavier »
  au repérage, `EtatReseau` déclare « joint » tant qu'un réseau Wi-Fi est joint. Les entrées « Luminosité » et « Rétroéclairage
  du clavier » du registre réclament « ecran » et « clavier » par `exige`. La page Wi-Fi ne déclare plus rien. Les cartes de la
  page « Écran », titre compris, sont portées par un composant `Apparition` des Paramètres, qui déplie leur hauteur et leur
  opacité au ressort `reveal` quand le matériel paraît ou disparaît, et se pose sans animation à l'ouverture de la page.
- **Écartés.** Faire lire aux Paramètres l'état de chaque service, qui lierait le module à tous les autres ; laisser les pages
  déclarer, qui ne vaut que pour une page déjà construite.
- **Raison.** Les Paramètres restent ignorants des services : un service neuf déclare ses propres conditions, sans toucher à la
  coquille. La recherche ne propose que ce que la page peut montrer.

*Touché : `coque/Parametres/EtatParametres.qml`, `coque/Parametres/Apparition.qml`, `coque/Parametres/Registre.qml`,
`coque/Luminosite/EtatLuminosite.qml`, `coque/Luminosite/PageEcran.qml`, `coque/Reseau/EtatReseau.qml`,
`coque/Reseau/PageWifi.qml`, coques d'essai, `tests/test_parametres.py`, `tests/test_reseau.py`.*

### D299 · La saisie IPv4 survit aux relectures du profil ; une adresse refusée reste à corriger

3 décembre 2026 · L2-54.

- **Constat.** `AvancesReseau.restaurer()` remettait l'adresse, la passerelle, les DNS et l'onglet Automatique ou Fixe sur les
  réglages lus à chaque relecture du profil. Or une relecture suit toute écriture, même celle d'un interrupteur des réglages
  courants : l'adresse validée par Tab relisait le profil et effaçait les premiers caractères tapés dans la passerelle ; Fixe,
  choisi mais pas encore écrit faute d'adresse, retombait sur Automatique ; un refus de nmcli effaçait l'adresse fautive.
- **Décision.** Chaque champ retient la valeur que `restaurer` y a posée (`poses`). Une relecture ne recale un champ que si son
  texte est encore cette valeur, ou s'il dit déjà le réglage lu, à la mise en forme près (écriture réussie) ; sinon la saisie
  reste. `choixFixe` garde Fixe tant que le profil lu est automatique, jusqu'au clic sur Automatique ou à l'écriture réussie
  de la méthode manuelle. JuneI a choisi qu'une adresse refusée reste dans son champ, l'erreur dessous, Fixe toujours choisi.
- **Écartés.** Revenir sur la valeur lue après un refus, comme avant : la faute de frappe était à retaper en entier ; protéger
  seulement le champ qui a le focus, ce qui laisserait perdre une saisie abandonnée par un clic ailleurs.
- **Raison.** Une relecture rend l'état du profil, elle ne juge pas une saisie en cours. Le profil enregistré ne change
  qu'à la validation réussie, comme avant.

*Touché : `coque/Reseau/AvancesReseau.qml`, `coque/Reseau/essai/parametres/shell.qml`, `tests/test_reseau.py`.*

### D300 · L'image d'une capture est l'écran figé entier, rogné ensuite en pixels réels par Pillow

3 décembre 2026 · L2-30.

- **Constat.** La première méthode, éprouvée le 3 décembre sur `caladan` à l'échelle 1,25, découpait l'image dans le calque
  même : un `Item` découpé de la taille de la sélection, puis `grabToImage` à la taille logique de la sélection. La relecture a
  mesuré que `grabToImage(rappel, Qt.size(l, h))` arrondit la `QSize` : toute largeur ou hauteur en pixels réels congrue à 2
  modulo 5 sortait un pixel trop large à l'échelle 1,25 (252 devenait 253). La capture n'était donc plus exacte au pixel, ce
  que la fiche interdit.
- **Décision.** Le calque photographie le `ScreencopyView` figé tout entier, à la taille logique de l'écran. Hyprland
  ramène l'échelle à une valeur qui donne une taille logique entière (à vérifier en recette) : cette taille est alors exacte,
  et le rendu à l'échelle de Qt tombe pile sur la taille physique. L'image part dans un fichier temporaire, `<chemin>.plein.png`, puis
  `dunei-capture rogner <source> <fichier> <px> <py> <pw> <ph>` rogne le rectangle en pixels réels avec Pillow, écrit le
  fichier final, rendu opaque (RGB) comme une image de `grim`, retire le temporaire, copie l'image et annonce. Une capture n'est
  jamais perdue en silence (relecture finale) : si Pillow échoue, l'erreur part sur la sortie d'erreur, l'écran entier est gardé
  sous le nom final, et une notification « Capture échouée » le dit ; si le calque ne peut pas écrire l'image, ou si
  `dunei-capture` ne démarre pas, la coque envoie la même notification.
- **Écartés.** Rogner avec ImageMagick, comme end-4 : deux dépendances de plus, alors que `python-pillow` est déjà dans la base
  (chaîne de thème) ; corriger l'arrondi en demandant une taille voisine, qui dépendrait d'un comportement de Qt non garanti ;
  demander une capture à `grim -g` après coup, qui ne montrerait plus l'image figée mais l'écran du moment.
- **Raison.** La grille de l'écran est celle des pixels réels ; seul un rognage fait sur l'image déjà rendue, en entiers, ne
  peut pas l'arrondir. Le fichier plein écran reste éphémère : il ne survit à la commande que si le rognage échoue, et devient
  alors la capture.

*Touché : `config/bin/dunei-capture`, `coque/Capture/CalqueCapture.qml`, `coque/Capture/EtatCapture.qml`, `coque/Capture/capture.js`,
`tests/test_dunei_capture.py`, `tests/test_capture.py`.*

### D301 · Le nom d'une capture ne contient aucun espace, et deux captures d'une même seconde ne s'écrasent pas

3 décembre 2026 · L2-30.

- **Constat.** hyprshot nommait ses fichiers avec une date et des espaces, qui obligent à protéger chaque chemin dans une
  commande ou une notification.
- **Décision.** Le nom est `Capture_AAAA-MM-JJ_HH-MM-SS.png`, dans `~/Documents/Images/Captures`, que `dunei-capture chemin`
  crée au besoin. Si le nom est déjà pris dans la même seconde, le fichier reçoit le suffixe `_2`, puis `_3`, au lieu d'écraser
  le premier. Le dossier se change par `DUNEI_CAPTURES`, pour les essais.
- **Raison.** Un nom sans espace se trie par ordre alphabétique comme par date, et se manipule sans guillemets. JuneI l'a
  demandé à la relecture de la fiche. Ne rien écraser vaut mieux que de perdre une capture pour une seconde partagée.

*Touché : `config/bin/dunei-capture`, `tests/test_dunei_capture.py`.*

### D302 · Sans coque, `Print` et `SHIFT + Print` se replient sur l'écran entier

3 décembre 2026 · L2-30.

- **Constat.** Zone et fenêtre demandent à la coque d'ouvrir son calque par IPC. Si la coque est tombée ou en cours de
  redémarrage, l'appel échoue, et une capture réclamée par JuneI se perdrait sans bruit.
- **Décision.** Quand l'appel IPC échoue, ou qu'une coque figée ne répond pas en deux secondes (`timeout 2`), `dunei-capture` capture l'écran actif entier avec `grim`, au même dossier, avec la
  même copie et la même annonce. Le repli n'appelle pas `slurp`, pour ne montrer aucune sélection hors charte. `CTRL + Print`
  fonctionne de la même façon dans tous les cas, sans calque. Sans écran actif lisible, `grim` capture sans `-o`.
- **Raison.** Une capture ne doit jamais être perdue parce que la coque est tombée. L'écran entier est le seul résultat sûr
  quand personne ne peut dire quelle zone était voulue.

*Touché : `config/bin/dunei-capture`, `tests/test_dunei_capture.py`.*

### D303 · Le voile de la capture prend le jeton `Theme.render.scrim`

3 décembre 2026 · L2-30.

- **Constat.** La fiche voulait le voile en « surface à l'opacité `scrim_opacity` ». Or l'émetteur compose déjà le jeton
  `render.scrim`, du noir à 0,55, qui est cette opacité : c'est la couleur du voile des autres overlays d'attention. Elle
  annonçait aussi le voile « au ressort d'état » ; le calque d'une surface de couche 3 suit en fait le ressort `overlay`.
- **Décision.** Le voile, et la plaque estompée sur la découpe d'une fenêtre qui paraît, utilisent `Theme.render.scrim`. Aucune
  couleur n'est recalculée dans le module. Le voile ne floute pas : il faut voir ce qu'on capture. C'est l'exception motivée de
  la bible, qui range le calque parmi les overlays d'attention sans le flou. Le libellé des dimensions s'écrit en
  `bureau.texteClair`, le texte des fonds sombres, puisque le voile assombrit l'écran quel que soit le thème. Le calque, voile
  et image figée ensemble, paraît et s'efface au ressort `overlay` ; la découpe glisse au ressort `reflow` et paraît ou
  s'efface au ressort `state`.
- **Écartés.** « Surface à `scrim_opacity` » : au jour, cette surface est claire, et ne donnerait pas un écran « assombri » ;
  `textPrimary` pour le libellé, illisible sur le voile le jour.
- **Raison.** Le noir à 0,55 convient mieux au mot « assombri », et réutiliser le jeton évite une couleur inventée (mémoire
  « Couleurs par jetons »).

*Touché : `coque/Capture/FormeCapture.qml`, `tests/test_outils.py` (le calque `dunei-capture` hors du verre), `docs/project_management/DuneI - Bible de Design.md`.*

### D304 · Les fenêtres du mode fenêtre se lisent par `hyprctl` à l'ouverture, puis restent figées

3 décembre 2026 · L2-30.

- **Constat.** La fiche prévoyait `Hyprland.refreshToplevels()` puis la lecture de `lastIpcObject`. Cette actualisation est
  asynchrone et ne signale pas sa fin : lu aussitôt, `lastIpcObject` rendrait le relevé précédent, peut-être vieux de plusieurs
  minutes.
- **Décision.** `EtatCapture.ouvrir()` lance `hyprctl -j clients` et `hyprctl -j monitors`. Dès que les deux réponses sont
  arrivées, quelques millisecondes après le gel, la liste des fenêtres de chaque écran est calculée et ne change plus jusqu'à la
  fermeture, comme l'image. Les clients cachés (`hidden`) et non affichés (`mapped: false`) sont écartés. Les fenêtres du
  bureau spécial montré sur l'écran (l'accueil de `SUPER + S`, `specialWorkspace.id` négatif) sont gardées et passent avant
  celles du bureau visible, qu'elles recouvrent : sans elles, le mode fenêtre choisissait la fenêtre cachée derrière
  (relecture finale). La position du pointeur est relevée avec eux (`hyprctl -j cursorpos`) et rejouée à l'arrivée du relevé,
  pour que la fenêtre sous un pointeur immobile soit découpée sans mouvement. Une fenêtre en plein écran réel (`fullscreen`
  2) est découpée sans arrondi, comme la règle `plein-ecran-nu` la montre. Avant l'arrivée, aucune fenêtre n'est survolée.
- **Raison.** La liste doit correspondre à l'image figée ; seule une lecture dont on connaît l'arrivée le garantit. Ce relevé
  éprouve aussi, dans les essais, le chemin de production : le faux `hyprctl` des tests y répond comme le vrai.

*Touché : `coque/Capture/EtatCapture.qml`, `coque/Capture/capture.js`, `tests/test_capture.py`.*

### D305 · hyprshot quitte les paquets provisoires ; la capture déclare ses dépendances

3 décembre 2026 · L2-30.

- **Décision.** `hyprshot` sort de `[provisoire]` de `paquets.toml`, et les trois variantes du rôle `capture` de `roles.lua`
  appellent `dunei-capture zone`, `fenetre` et `ecran`. La variable `dossier_captures` disparaît du fichier : le dossier est
  celui du script. Aucun paquet n'est ajouté pour le rognage : `python-pillow` est déjà dans la base, et sa raison cite
  désormais la capture. `wl-clipboard` et `libnotify` y étaient ; `xdg-utils` (`xdg-open`, actions de la notification) rejoint le
  groupe `session`. `grim` reste dans `outils`, avec sa raison complétée : il sert à l'écran entier.
- **Raison.** Le rôle `capture` n'a plus rien de provisoire : la capture est celle de DuneI, et chaque paquet qu'elle réclame
  est déclaré avec la raison de sa présence. Cela solde D79.

*Touché : `config/hypr/donnees/roles.lua`, `paquets.toml`, `tests/test_paquets.py`.*

### D306 · La coque tient le veilleur StatusNotifierItem par `Quickshell.Services.SystemTray`

3 décembre 2026 · L2-15.

- **Constat.** Personne ne tenait `org.kde.StatusNotifierWatcher` sur le bus de session : Steam et Bitwarden n'avaient nulle part où
  inscrire leur icône. L'épreuve du 3 décembre, faite avec une coque de sonde, a montré que `Quickshell.Services.SystemTray`
  (Quickshell 0.3.2) prend ce rôle dès que la coque lit `SystemTray.items`, et que Steam comme Bitwarden se réinscrivent seuls
  quand le veilleur disparaît puis revient.
- **Décision.** Le module `coque/ZoneEtat/` porte `EtatZone`, le modèle des icônes à afficher, tiré de `SystemTray.items`. Seule la
  coque principale le lit : `Barre.sourceZone` vaut `null` par défaut (rangée vide) et `coque/shell.qml` lui passe
  `EtatZone.elements`, de sorte qu'aucun essai de barre ne touche à `SystemTray`. Le nom d'une icône est `title`, sinon
  `tooltipTitle`, sinon `id` ; les éléments passifs restent affichés ; un élément sans menu s'active au clic.
- **Raison.** Aucun paquet ni démon de plus, et le même processus que le reste de la coque. Garder la lecture dans la seule coque
  principale évite que deux coques, la réelle et une coque d'essai, se disputent le nom du veilleur. Le protocole XEmbed et
  `xembedsniproxy` restent écartés : aucune application de JuneI n'en dépend, et ce mandataire fait planter Quickshell
  (bogue #1129).

*Touché : `coque/ZoneEtat/EtatZone.qml`, `coque/ZoneEtat/zone.js`, `coque/Barre/Barre.qml`, `coque/shell.qml`.*

### D307 · Le menu d'une icône tierce est rendu par la coque, dans un popover DuneI, et ses sous-menus s'empilent

3 décembre 2026 · L2-15.

- **Décision.** Le menu DBusMenu de l'application est lu par `QsMenuOpener` et dessiné par les composants de la bible (`Liste`,
  `Rangee`, `Separateur`, `Case`, `Radio`) dans un popover du cadre unique des popovers. Un sous-menu remplace le menu dans le
  même cadre : la page glisse au ressort `navigate`, l'en-tête devient « ‹ » suivi du libellé parent, Échap remonte d'un niveau.
  Deux `QsMenuOpener` au plus, la racine et le sommet. Un menu vide ou n'ayant que des séparateurs montre « Aucune action ».
- **Écartés.** Le menu natif de Qt (`QsMenuAnchor`) : il serait le seul élément de la coque hors de la bible tant que le thème de
  plateforme (L2-49) n'est pas réglé. La cascade, une fenêtre de calque par niveau : placement aux bords et fermeture en chaîne à
  entretenir. Le dépliage sur place : la hauteur du popover varierait pendant le mouvement, contre la règle de surface constante
  (D132, D134).
- **Raison.** Tout le reste de la coque est dessiné par DuneI, et JuneI veut tout contrôler. La pile garde une seule surface de
  largeur constante, que le cadre redimensionne par transformation et non par redimensionnement du calque. `QsMenuOpener` charge
  l'arbre entier d'un coup : un sous-menu s'ouvre sans nouvel aller-retour vers l'application. Une relecture complète
  (`updateLayout()`) suit chaque clic sur une case ou un bouton radio, car une mise à jour partielle remet `buttonType` à `None`
  (bogue #1438).

*Touché : `coque/ZoneEtat/MenuZone.qml`, `coque/ZoneEtat/PopoverZone.qml`, `tests/test_zone_etat.py`.*

### D308 · Un clic gauche ou droit sur une icône tierce ouvre toujours le menu

3 décembre 2026 · L2-15.

- **Constat.** À l'épreuve, Steam refuse `Activate` (« No such method ») et Quickshell avale l'erreur sans rien dire à QML : la
  règle « clic gauche = activer » produirait précisément un clic qui ne fait rien. Bitwarden, lui, répond à `Activate`.
- **Décision.** Les deux boutons ouvrent le menu, sans exception. Pour Bitwarden, « Show / Hide » est la première ligne du menu.
  La molette est transmise par `scroll(delta, false)` ; le reste d'un delta inférieur à un cran, fréquent au pavé tactile, est
  accumulé, et `scroll` n'est appelé qu'avec un entier non nul. Seul un élément sans menu s'active.
- **Écartés.** « Activer, avec une table d'exceptions » : une table à entretenir, et une nouvelle application qui refuse
  l'activation ne ferait rien tant qu'on ne l'y ajoute pas. « Activation au clic du milieu » : un geste que personne ne découvre.
- **Raison.** Un comportement prévisible et sans table, comme les icônes de la barre de menus de macOS. Le signe de la molette
  reste à confirmer à l'écran.

*Touché : `coque/ZoneEtat/IconeTierce.qml`, `coque/ZoneEtat/zone.js`.*

### D309 · Une icône tierce n'est jamais recolorée : opacité de 82 % au repos, ombre légère par le jeton `tierce`

3 décembre 2026 · L2-15.

- **Décision.** L'image de l'application est rendue en 16 px, intacte (aucune `colorization`, source égale à l'image de
  l'élément). La couleur d'état, qui porte le survol des glyphes, ne pouvant la toucher, l'état se dit par l'opacité : 82 % au
  repos, pleine au survol, à l'appui et menu ouvert, au ressort `state`. Menu ouvert, l'icône descend de `icon_travel_px`
  comme les glyphes. Une ombre légère la détache du fond d'écran ; ses valeurs sont le jeton `[tierce]` de `tokens.toml`
  (noir à 45 %, décalage vertical de 1 px, flou de 1,5 px), le même aux deux moments, généré dans `coque-tokens.json`. Le bloc
  d'image et son ombre vivent dans un seul composant, `ImageTierce`, que la barre (`IconeTierce`) et l'en-tête du menu
  (`MenuZone`) partagent.
- **Raison.** La bible déclare les marques tierces intouchables. L'ombre noire, indépendante du thème, rend lisible une icône
  claire (celle de Steam) sur un fond clair. Un jeton évite toute couleur écrite en dur (mémoire « Couleurs par jetons ») et
  `test_coque_qml` l'exige ; un composant partagé évite le recopiage du bloc, relevé à la relecture de la tâche 5.
- **Écartés.** Une icône recolorée à l'encre de la barre : elle perdrait la marque de l'application. Un voile ou un fond derrière
  l'icône : une plaque autour d'une image, contraire à la sobriété des popovers.

*Touché : `coque/ZoneEtat/ImageTierce.qml`, `coque/ZoneEtat/IconeTierce.qml`, `tokens.toml`, `dunei_theme/emitters/quickshell.py`,
`generated/coque-tokens.json`.*

### D310 · Un filet sépare la rangée des icônes tierces de la cloche ; l'attention est la boule de la cloche

3 décembre 2026 · L2-15.

- **Décision.** La rangée des icônes tierces ouvre la partie droite de la barre, avant la cloche. Un filet vertical de 1 × 14 px,
  à l'encre de la barre (`Theme.texteBureau`) à 35 % d'opacité, la sépare de la cloche, à 4 px de chaque voisin en plus du pas des
  indicateurs. Rangée vide : ni icône ni filet ; il paraît et disparaît en fondu avec la première et la dernière icône. Une
  icône qui arrive grandit de zéro à sa largeur en fondu, au ressort `state` ; une icône qui part fait l'inverse, ce qui oblige à
  garder l'icône dans le modèle le temps du fondu. Le filet est hors de la région de saisie, qui couvre les icônes seules. Une
  demande d'attention (`NeedsAttention`) se signale par la boule de la pastille de la cloche (`Theme.cloche.boule`, 8 px, en
  (10, −2) depuis le coin de l'image), à l'encre de la barre, avec le fondu et l'échelle de `PastilleCloche`. La boule est pleine :
  elle ne suit pas l'opacité de 82 % de l'icône.
- **Raison.** Les deux variantes, le filet et la pastille, ont été choisies par JuneI sur la maquette. Réutiliser la boule de la
  cloche donne une seule façon de dire « quelque chose attend » dans la barre ; l'icône d'attention elle-même ne sert pas de
  signal, car son adresse `image://qspixmap/…` ne change pas d'un état à l'autre. Le masque de saisie limité aux icônes laisse
  passer les clics qui tombent sur le filet.

*Touché : `coque/Barre/RangeeZone.qml`, `coque/Barre/Barre.qml`, `coque/ZoneEtat/IconeTierce.qml`, `tests/test_barre.py`.*

### D311 · Le curseur des lignes du menu est la plaque d'accent de la `Liste`, sur des lignes de 28 px

3 décembre 2026 · L2-15.

- **Décision.** Les lignes du menu sont les composants `Liste` et `Rangee` de la bible, hautes de 28 px (la fiche et la maquette
  validée l'emportent sur les 32 px du plan). Le curseur est la plaque d'accent de la `Liste`, qui glisse d'une ligne à l'autre,
  et l'élément sous le curseur est le seul à en porter la marque (règle D191). Une ligne désactivée est grisée et ne prend jamais
  le curseur, au clavier comme à la souris, même quand aucune ligne n'est active. L'en-tête du menu montre l'icône de
  l'application (20 px, avec l'ombre de D309) et son nom en graisse moyenne ; au niveau d'un sous-menu, il devient « ‹ » et le
  libellé parent, et ramène en arrière au clic.
- **Raison.** Variante C1 de la maquette, choisie par JuneI. Elle respecte la règle « un seul curseur par vue » et le
  gabarit du popover sobre (compact, actions en texte).

*Touché : `coque/ZoneEtat/MenuZone.qml`.*

### D312 · Un `PopoverZone` par icône, porté par le délégué de la rangée ; le cadre des popovers suit une ancre qui se déplace

3 décembre 2026 · L2-15.

- **Constat.** `CadrePopovers` ne retenait l'ancre que lorsque l'`Overlay` courant changeait : un popover unique qui changerait
  d'ancre serait resté sous l'ancienne icône. Et une icône qui arrive ou part décale ses voisines : le cadre d'un menu ouvert
  restait en place pendant que son icône glissait.
- **Décision.** Chaque icône tierce possède son `PopoverZone` (un `Overlay` hébergé, `famille: "contextuel"`, exclusif),
  instancié par le délégué de la rangée plutôt que par un `Instantiator` : le popover naît et meurt avec son icône, et se ferme
  d'abord si l'icône part ouverte. La liste `popovers` de `HotePopovers` devient dynamique, et `CadrePopovers` passe à un
  `ListModel` synchronisé. Tant qu'un popover est affiché, le cadre et son contenu suivent l'ancre qui bouge, au ressort
  `overlay`, sans jamais redimensionner le calque (règle de surface constante, D132). Ce suivi vaut aussi pour les popovers fixes.
  L'ancre n'est relue qu'à la fin du tour (`Qt.callLater`) : dans la barre, l'ancre d'un popover fixe est sœur de la rangée
  dans la `RowLayout` de droite, imbriquée dans celle de la barre, et pendant une arrivée ou un départ les deux mises en page
  se recalculent l'une après l'autre ; l'ancre passe alors par des abscisses transitoires, à quelques pixels de sa place, que
  le cadre ne doit jamais suivre (relecture finale, `test_depart_popover_ouvert`).
- **Raison.** Un `Overlay` par icône s'appuie sur la transformation du cadre déjà décrite par la bible (« un passage est une
  transformation de la même surface ») au lieu de la modifier. Le délégué porte le popover sans pont supplémentaire. Le suivi
  de l'ancre réalise la règle « animer chaque état » : un saut brut du cadre est un défaut.
- **Écartés.** Un popover unique réancré : il demanderait de réécrire la transformation du cadre. Un `Instantiator` sur le modèle
  d'`EtatZone`, prévu par la fiche v0.3 : accepté à la relecture de la tâche 6 d'être remplacé par le délégué.

*Touché : `coque/ZoneEtat/PopoverZone.qml`, `coque/Barre/RangeeZone.qml`, `coque/Barre/CadrePopovers.qml`, `tests/test_barre.py`.*

### D313 · Les essais de la zone d'état tournent sur un bus de session privé, face à un élément SNI factice

3 décembre 2026 · L2-15.

- **Décision.** `tests/sni_factice.py` publie, sous `Gio`, un élément SNI factice (icône nommée, titre vide et nom en infobulle,
  menu à deux niveaux, séparateur, ligne désactivée, case à cocher, demande d'attention, activation refusée). Les essais le
  lancent, avec la coque d'essai, sur un bus de session privé : un `dbus-daemon --session --fork` par classe de tests
  (`BusPrive.setUpClass`), tué à sa fin ; le veilleur n'est tenu que sur ce bus. Les tests tuent le groupe
  de processus du factice (mémoire « Faux binaires orphelins »), et `BusPrive.tearDown` ferme ses flux.
- **Raison.** Un essai ne doit jamais prendre le nom du veilleur de la coque réelle ni voir les vraies applications. Ce banc
  éprouve le chemin de production, jusqu'au menu lu par `QsMenuOpener`.

*Touché : `tests/sni_factice.py`, `tests/test_zone_etat.py`.*

### D314 · Steam, Bitwarden et le dépôt `multilib` sont installés pour l'épreuve et la recette

3 décembre 2026 · L2-15.

- **Décision.** Le dépôt `multilib` est activé dans `/etc/pacman.conf` de `caladan`, et on y installe `steam`, `bitwarden`,
  `lib32-vulkan-radeon` et `lib32-mesa`. L'option « Enable tray icon » de Bitwarden (App settings, all accounts) reste
  désactivée par défaut, et JuneI l'active pour la recette. Une application lancée automatiquement à l'ouverture de session doit
  l'être après la coque : libappindicator, sans veilleur au lancement, bascule sur XEmbed, invisible sous Wayland. Aucune
  application n'est lancée automatiquement aujourd'hui.
- **Raison.** Steam et Bitwarden sont les deux applications de JuneI qui vivent dans la zone d'état ; l'épreuve et la recette
  se font sur elles, non sur des factices seuls. Leur installation reste une opération de machine, consignée au carnet, et
  `paquets.toml` n'est pas touché.

*Touché : `docs/project_management/DuneI — Carnet d'installation, lot 1.md`.*

### D315 · Pas d'infobulles au-delà de leurs emplois actuels

3 décembre 2026 · L2-21, retiré avant toute conception. Le composant `Infobulle` existait déjà (délai
`delays.tooltip` de 500 ms, fermeture au clic et au départ du pointeur) et ne servait qu'à quatre endroits : la
recherche des popovers Réseau et Bluetooth, et les deux boutons de la proposition de teinte de la presqu'île. La
feature consistait à le déployer sur la barre, les icônes tierces et les boutons à glyphe des Paramètres. Interrogé
sur le moment où il s'était trouvé devant un élément sans savoir ce qu'il fait, JuneI a répondu « jamais » : il a
conçu chaque élément de DuneI, une bulle ne lui apprendrait rien et ajouterait du bruit, contre le silence visuel de
la bible. Même les icônes tierces, seules à ne pas être dessinées pour DuneI, n'en reçoivent pas : le point (c) de
L2-89 tombe avec L2-21. Le composant et ses quatre emplois restent ; la ligne de l'annexe E de la bible décrit
toujours le composant, et non une obligation de le poser.

*Documents touchés : backlog (2.00), notes de direction (1.93).*

### D316 · La molette transmise aux icônes tierces garde le sens du système

4 décembre 2026 · L2-89 (b), vérifié à l'écran sur l'icône de Steam, en écoutant les appels `Scroll` sur le bus de
session. À la souris, un cran vers le haut envoie `Scroll(1, "vertical")`, comme Plasma. Au pavé tactile, un glissé
à deux doigts vers le haut envoie `Scroll(-1, "vertical")`, parce que le défilement naturel est actif
(`config/hypr/modules/entree.lua`) : les doigts poussent le contenu, comme partout ailleurs dans le système. Ce sens
est gardé, et `IconeTierce.defiler` ne change pas.

- **Raison.** Un geste doit aller dans le même sens sur une icône que dans une page ; inverser le pavé ici seul
  ferait de la zone d'état une exception au réglage que JuneI a choisi pour toute la session.
- **Reste ouvert.** Un glissé court au pavé produit une vingtaine de crans. Aucune application de JuneI n'en fait
  usage aujourd'hui (Steam et Bitwarden ignorent la molette sur leur icône) ; l'amplitude est notée en L2-89 (e),
  à traiter quand une application s'en servira.

*Documents touchés : backlog (2.01).*

### D317 · Un seul repère du curseur : la plaque neutre K2, l'accent en touche sur l'icône (P2)

4 décembre 2026 · L2-32, maquette v2 validée par JuneI le jour même. Jusqu'ici, la marque du curseur variait d'une
surface à l'autre (plaque d'accent, agrandissement, relief), et JuneI ne supportait plus l'aplat orange sur les
éléments fins : « l'orange était pénible sur des éléments fins », mais « tu peux mettre une couleur accent, pas la
spammer ». Parmi les variantes de la maquette, il a retenu **P2 pour toute la coque** : sous le curseur, une plaque
neutre, l'icône seule à l'accent autonome, le libellé dans sa couleur neutre. La plaque est **K2**, le gris de survol
existant, `Theme.stateColors(rôle, "inactive", "hover")`, contre `color.controlOff` (fondu dans le popover la nuit) et
`color.borderDefault` (rôle de filet). Là où l'élément n'a pas d'icône propre (ligne de menu, onglet, résultat du
lanceur), la plaque neutre suffit. Des choix côte à côte (puces du lanceur, vignettes de Déconnexion, D205) suivent
une règle distincte, la règle B : le choix visé s'agrandit en couleur, les autres se grisent.

- **Raison.** Le survol et le clavier ne font qu'un seul curseur (D197) : la plaque neutre vaut donc pour les deux, et
  la souris perd elle aussi l'aplat orange. L'accent n'est plus répandu, il désigne l'unique élément sous le curseur.
- **Écart de lecture.** De jour, K2 est proche de la sélection neutre de la colonne de Paramètres
  (`Etat.selectionNeutre`) ; la plaque du curseur doit s'en distinguer, ce que la recette vérifie.
- **Icônes d'application en couleur.** Une icône d'application du lanceur garde ses propres couleurs : l'accent ne
  se pose que sur les glyphes symboliques.

*Documents touchés : bible (0.63), spécification (0.6).*

### D318 · `GroupeClavier` : un arrêt de tabulation, les flèches à l'intérieur ; renommé pour ne pas masquer `Reseau/Groupe`

4 décembre 2026 · L2-32, L2-55. Pour que les rangées hors `Liste` (réseaux, actions et sorties du son) deviennent
atteignables, la feature pose un composant partagé, `coque/Composants/GroupeClavier.qml` : un `FocusScope` qui ne
compte que pour un seul arrêt de tabulation, dont les flèches circulent entre les membres selon son orientation, que
l'on quitte par Tab ou `Maj + Tab`, et qui rend le dernier membre visité quand on y revient. Il ne boucle pas à ses
bords, comme une `Liste`, et remplit le même contrat qu'elle envers l'arbitre du curseur. Un membre est une `Rangee`
(devenue focalisable au clavier hors `Liste`) ; un contrôle secondaire d'une rangée, comme « Oublier », s'atteint par
→ depuis elle et se quitte par ←. L'ordre de tabulation de chaque surface est posé explicitement, en lecture
d'écran, et boucle du dernier arrêt au premier. Le défilement vers le curseur glisse au ressort `reflow` (liaison
`Binding` en `restoreMode: RestoreNone`) au lieu de sauter.

- **Le renommage.** Le plan nommait le composant `Groupe`. Or `Reseau/Groupe` désigne déjà une section visuelle de la
  fenêtre Réseau (six usages) et le nouveau composant, ajouté à `Composants/`, la masquait. Il a été nommé
  `GroupeClavier` à la tâche 3, nom explicite qui n'oblige pas à toucher les pages existantes ; le coût d'un
  renommage de plus, s'il était faux, restait faible.
- **Reste noté.** Le recensement des membres est quadratique et les suivis ne sont pas libérés ; sans effet sur les
  listes actuelles, à revoir si un groupe devient long (L2-90).

*Documents touchés : bible (0.63), spécification (0.6), plan (1.2).*

### D319 · L'inversion sur la plaque (D198) est retirée

4 décembre 2026 · L2-32. La règle de L2-73 faisait s'inverser un contrôle allumé posé sur la plaque d'accent (piste en
`onAccent`, bouton ou glyphe à l'accent), comme les coches blanches des menus de macOS. Avec P2 (D317), la plaque est
neutre et le libellé garde sa couleur de texte : il n'y a plus de plaque colorée sur laquelle inverser. `Etat.inverseSurPlaque`
et ses emplois sont retirés ; les suffixes d'une rangée (chevrons, compteurs, débits) gardent leurs encres neutres, et
une jauge coupée ne s'évide plus sous le curseur.

- **Raison.** Une inversion n'a de sens que sur un aplat de couleur ; la conserver sur une plaque grise aurait rendu
  les contrôles allumés moins lisibles sans rien marquer de plus.

*Documents touchés : bible (0.63).*

### D320 · Jauges et interrupteurs d'en-tête : le glyphe à l'accent sous le curseur, sans plaque ; disque de la bascule allumée à l'accent autonome

4 décembre 2026 · L2-32, tâche 6, arbitrage du contrôleur confirmé conforme à P2. D199 interdit toute plaque autour des
petits contrôles dans un popover : jauges, bascules d'en-tête, « Tout effacer ». Ces contrôles n'avaient donc aucune
marque au clavier. La marque est l'icône ou le glyphe qui passe à l'accent autonome sous le curseur, sans plaque, ce qui
respecte D199 et P2 à la fois. Une **bascule allumée** porte déjà un disque d'accent : sous le curseur du clavier, le
disque passe de `accent` à `accentStandalone` par son ressort, et le glyphe garde `onAccent` (`texteCible`) ; éteinte, le
glyphe prend `accentStandalone`. Une seule touche d'accent, lisible, jamais un glyphe d'accent sur un disque d'accent.

> **Amendement du 4 décembre 2026 (recette, D330).** La jauge ne se marque plus par son icône : sous le curseur du
> clavier, sa partie remplie passe à l'accent pressé de son état, et l'icône garde sa couleur sur accent. Les bascules
> d'en-tête gardent la règle ci-dessus.

- **Contrepartie.** Le survol d'une bascule ou d'une jauge prend désormais l'arbitre du curseur, comme celui d'une
  rangée : changement voulu, à noter à la recette.
- **Coût si faux.** Une retouche à la recette, sur captures du jour et de la nuit.

*Documents touchés : bible (0.63).*

### D321 · Le premier focus d'un popover ouvert à la souris est silencieux

4 décembre 2026 · L2-32, tâche 6. À l'ouverture d'un popover, le premier groupe reçoit le focus pour que le premier
Tab n'ait rien à chercher, mais aucune marque ne paraît tant que le clavier n'a pas servi : `CadrePopovers` prend le
focus avec la raison `Qt.OtherFocusReason`, que Qt ne compte pas comme du clavier (pas de `visualFocus`), et c'est le premier Tab qui rend la marque visible
(`visualFocus`). Entrée ou Espace agissent sur cet arrêt silencieux sans le montrer d'abord.

> **Amendement du 4 décembre 2026 (relecture finale).** Un arrêt silencieux n'agit jamais : la première touche parmi
> Tab, Maj + Tab, les flèches, Entrée (ou celle du pavé) et Espace ne fait que montrer le curseur, et, sauf Tab, qui avance
> ensuite d'elle-même au même arrêt, elle est avalée ; les suivantes agissent normalement. Avant, ←/→ réglaient le
> volume et Espace coupait le son ou basculait la radio Bluetooth sans que rien ne se voie. Mécanisme : au passage
> `ShortcutOverride`, `CadrePopovers` confie le focus à une garde qui reçoit la touche à la place de l'arrêt, puis le
> rend avec la raison Tab (marque allumée). Maj + Tab, jusque-là différé, révèle donc aussi la marque. Exception
> (correctif de la même relecture) : dans une `Liste`, comme le menu d'une icône tierce, la première flèche n'est pas
> avalée ; elle montre le curseur en le déplaçant, ce qui ne change aucun état. Entrée et Espace y restent avalés.

- **Raison.** Une surface ouverte à la souris doit rester nue ; la feature échouerait si une marque paraissait sans que
  JuneI ait touché le clavier (anti-objectif de la fiche).
- **Reste ouvert.** Aucun : `Maj + Tab` révèle la marque depuis l'amendement ci-dessus.

*Documents touchés : bible (0.64), spécification (0.6).*

### D322 · La barre et la presqu'île restent hors du clavier ; L2-89 (a) est abandonné et `auClavier` retiré

4 décembre 2026 · L2-32. JuneI ne cherche pas à piloter la barre au clavier : macOS ne le fait que derrière un
réglage caché (`Ctrl + F2`, `Ctrl + F8`), et la barre comme la presqu'île sont des surfaces d'état. Le point (a) de
L2-89, « ouvrir une icône tierce au clavier », est donc abandonné, et la propriété `auClavier` de `PopoverZone` et de
`MenuZone`, qu'aucun raccourci ne câblait, est retirée. Aucun raccourci n'ouvre non plus les popovers
Réseau, Bluetooth, Son ou Énergie : leurs réglages s'atteignent au clavier par Paramètres (D325).

- **Raison.** Garder une propriété sans appelant aurait laissé croire que la barre prend le clavier.

*Documents touchés : backlog (2.02), spécification (0.6).*

### D323 · Le panneau des notifications garde son propre modèle `courante` / `touche`

4 décembre 2026 · L2-32, tâche 7, déviation du plan acceptée par le contrôleur. Le plan rangeait le panneau dans des
`GroupeClavier`. Mais une carte de notification porte plusieurs contrôles secondaires (une action, plusieurs boutons,
« N autres »), et un `GroupeClavier` n'a qu'un seul `dnSecondaire` par membre : il ne sait pas modéliser plusieurs
extras. Le panneau conserve donc son modèle `courante` / `touche`, étendu aux cartes, aux actions et au libellé
« N autres », avec la même marque P2 ; la condition posée était qu'un Tab depuis un extra sorte du panneau comme
depuis un membre, ce qui a été corrigé.

- **Raison.** Forcer le composant partagé sur un cas qu'il ne modélise pas aurait coûté plus de code que le modèle
  existant. Les actions d'un toast, éphémère, n'ont pas d'arrêt Tab, noté en L2-90.

*Documents touchés : bible (0.63), plan (1.2).*

### D324 · Capture d'écran : le choix de fenêtre se fait au clavier, la sélection de zone au glisser reste à la souris

4 décembre 2026 · L2-32, tâche 7. JuneI veut toutes les fonctions au clavier : le choix d'une fenêtre à capturer
reçoit un chemin clavier (les flèches ou Tab parcourent les fenêtres, marque P2, Entrée capture, Échap annule). La
sélection d'une zone, elle, est un geste de pointage continu (tracer un rectangle) ; la rendre au clavier demanderait de
déplacer et de redimensionner un cadre pas à pas, sans que JuneI en ait exprimé l'usage. **Exception** à la règle « tout se
fait au clavier » de la bible : la sélection de zone au glisser reste à la souris.

- **Coût si faux.** Un retrait du chemin clavier de la fenêtre, ou l'ajout d'un cadre déplaçable plus tard.

*Documents touchés : bible (0.63).*

### D325 · `SUPER + Home` ouvre Paramètres ou va vers sa fenêtre

4 décembre 2026 · L2-32, tâche 8. `Home` seul n'est jamais lié : relevé par `wev` le 4 décembre 2026, la touche
« Home » du clavier de JuneI envoie le `Home` ordinaire, que toutes les applications emploient (début de ligne dans
un éditeur, un terminal, un navigateur). Avec `SUPER`, elle suit la grammaire de la bible (`SUPER` agit ou va).
`SUPER + Home` appelle `qs ipc -c dunei call parametres montrer` : Paramètres s'ouvre sur la dernière page vue, ou,
s'il est déjà ouvert, la coque va vers sa fenêtre, même sur un autre bureau, par la focalisation par adresse
Hyprland (`Hyprland.dispatch('hl.dsp.focus({ window = "address:0x…" })')`), comme macOS va vers l'espace des
Réglages au lieu de l'arracher à son bureau. Le raccourci pourra changer plus tard.

- **Raison.** Une adresse désigne la fenêtre sans ambiguïté, contrairement à la fenêtre active (mémoire « fenêtres par
  adresse »). La normalisation d'adresse est copiée de `PastillesFenetre` ; une action commune est notée en L2-90.
- **Reste.** La focalisation d'une fenêtre ouverte sur un autre bureau est à valider à l'écran.

*Documents touchés : bible (0.63), backlog (2.02), spécification (0.6).*

### D326 · « Actualiser » sort du délégué de section et reste actif pendant une recherche (L2-77)

4 décembre 2026 · L2-32, L2-77, tâche 7. Dans la page Wi-Fi de Paramètres, « Actualiser » perdait le focus pendant une
recherche parce qu'il vivait dans le délégué de la section, que la mise à jour du modèle recrée, et parce qu'il se
désactivait pendant le balayage ; sa disparition retirait le focus que rien ne rendait. Il est désormais posé sur la
liste, hors du délégué, et reste actif pendant la recherche : son indicateur d'activité le remplace sans le retirer. Dans
l'ordre de Tab, il vient après le groupe des réseaux. Une glissade accompagne son apparition.

- **Raison.** Le focus d'un élément qui n'est jamais détruit n'a rien à retrouver ; c'est la cause de L2-77, soldé.
- **Plaque de survol.** Pendant la recherche, la plaque de survol d'« Actualiser » est notée en L2-90.

*Documents touchés : bible (0.63), backlog (2.02).*

### D327 · `GroupeClavier` relit ses membres une fois par tour de boucle, et leur ordre à la flèche seulement

4 décembre 2026 · L2-32, recette. JuneI a trouvé l'ouverture et la fermeture de Paramètres par `SUPER + Home` lentes
de plusieurs secondes, et les pages et popovers Wi-Fi et Bluetooth saccadés. Mesure : ouvrir Paramètres sur la page
Wi-Fi bloquait le fil principal de la coque 11,9 s, et la fermer 1 s, contre 70 ms pour la page Notifications (sonde :
l'action IPC, puis des appels répétés à un accesseur bon marché, `deconnexion etat`, dont la plus longue attente mesure
le blocage). Cause : `GroupeClavier` reliait `recenser`, qui parcourt tout son sous-arbre et trie les membres, au
changement d'enfants de chaque élément et à la position de chaque membre ; chaque délégué créé ou détruit, chaque image
d'une ligne qui glisse relançait donc le parcours entier. Les demandes passent désormais par `demander`, que
`Qt.callLater` fond en un seul recensement par tour de boucle ; la position n'est plus suivie, l'ordre visuel étant relu
à chaque flèche (`deplacer`, D318). Le popover Bluetooth ne relance plus le recensement à chaque image de ses lignes.
Après correction : 0,3 s à l'ouverture sur Wi-Fi, moins de 0,1 s à la fermeture et à l'ouverture sur Notifications.

- **Raison.** Une surface doit s'ouvrir et se fermer d'un geste ; un coût en O(n) par signal de délégué devient
  quadratique à la construction d'une liste, et les essais offscreen ne le voient pas.
- **Contrepartie.** Un membre retiré n'est remplacé qu'au tour de boucle suivant, sans effet visible.
- **Reste ouvert.** Le recensement d'un très long groupe reste en O(n log n) par tour (L2-90 a).

*Documents touchés : bible (0.65), backlog (2.04), notes de direction (1.95).*

### D328 · Paramètres s'ouvre sur Notifications ; le groupe « Système » passe avant « Réseau »

4 décembre 2026 · L2-32, recette, à la demande de JuneI. La page par défaut de Paramètres était Wi-Fi, la plus lourde à
construire ; elle devient Notifications, et la barre latérale range le groupe « Système » (Notifications, Écran) avant
« Réseau » (Wi-Fi, Filaire, VPN). Rouvrir Paramètres rend toujours la dernière page vue de la session.

- **Raison.** L'ouverture et la fermeture doivent être immédiates ; Wi-Fi n'est plus la page qui les paie.

*Documents touchés : bible (0.65), backlog (2.04).*

### D329 · La recherche Bluetooth ne part qu'au bouton, comme celle du Wi-Fi

4 décembre 2026 · L2-32, recette, à la demande de JuneI. Le popover Bluetooth lançait la recherche des appareils
voisins (`discovering`) dès son ouverture et jusqu'à sa fermeture. Elle ne part plus qu'au bouton « Rechercher les
appareils », popover ouvert et radio allumée, et s'arrête d'elle-même au bout de 10 s (`dureeRecherche`) ou à la
fermeture. La durée de 10 s est un choix de Claude, à confirmer par JuneI.

- **Raison.** Une sonde ne coûte qu'à la demande, comme le balayage Wi-Fi ; l'ouverture du popover reste légère.
- **Contrepartie.** « Appareils à proximité » ne montre, avant une recherche, que les appareils déjà connus de BlueZ.

*Documents touchés : bible (0.65).*

### D330 · Recette de la marque P2 : jauge à l'accent pressé, chevron des dépliants à l'accent, trois choix confirmés

4 décembre 2026 · L2-32, recette de JuneI. De jour, la jauge du son marquée au clavier se lisait par son icône ; JuneI
préfère que **la partie remplie de la jauge passe à l'accent pressé** de son état (`stateColors(rôle, sélection,
"pressed")`), comme le glyphe des notifications sous le pointeur ; l'icône garde sa couleur sur accent (amende D320).
**Le chevron d'un dépliant passe à l'accent autonome sous le curseur**, par un seul ressort. Trois choix sont
confirmés : le texte rouge d'un bouton destructeur est invariant sous la plaque ; le médaillon d'une rangée de réglage
garde ses couleurs ; les icônes d'application en couleur gardent les leurs.

- **Raison.** Une seule touche d'accent par élément, à l'endroit où elle se lit le mieux.

*Documents touchés : bible (0.65), backlog (2.04).*

### D331 · Pas de menu contextuel au bureau

4 décembre 2026 · L2-20, retiré avant toute conception. Un clic droit sur le bureau ne fait rien : le calque
`dunei-fond` (module `Fond`) a un masque vide et laisse passer tous les clics. Sous tuilage, le fond ne se voit
d'ailleurs que sur un bureau vide, dans les interstices de 4 à 8 px entre les fenêtres ou autour d'une fenêtre
flottante. La proposition soumise à JuneI faisait du menu un index des gestes courants pour la souris : terminal,
fichiers, navigateur, capture, galerie de fonds, Paramètres et aide des raccourcis, chacun avec son raccourci affiché à
droite, sans icônes ni sous-menu. Interrogé sur un clic droit fait par réflexe sur le bureau, JuneI n'y a vu aucun
intérêt : toutes ces actions passent déjà par le clavier, et il n'attend rien de ce geste. Le calque du fond garde son
masque vide et ne prend aucun clic. La primitive `Overlay` garde sa famille contextuelle et son ouverture au point de
clic (D88), qui servent aux listes déroulantes et aux popovers de la coque ; la ligne « Menu contextuel » de la bible
décrit toujours la surface, et non une obligation de la poser sur le bureau.

*Documents touchés : backlog (2.05), notes de direction (1.96).*

### D332 · Sous le curseur, le filet de jour du bouton se fond dans la plaque, comme celui de l'onglet

4 décembre 2026 · L2-91 (b), suite de L2-32. De jour, un contrôle blanc est cerné d'un filet `border-default`. Sous le
curseur, l'`Onglet` fondait ce filet dans la plaque K2, tandis que le `Bouton` le gardait : deux règles pour une même
marque. JuneI a retenu la première : sous le curseur, souris ou clavier, le filet du `Bouton` se fond lui aussi dans la
plaque, et revient en fondu quand le curseur part. La plaque neutre reste ainsi la seule marque, comme le veut P2 (D317).

- **Raison.** Garder le filet partout aurait cerné le segment coché d'une barre d'onglets (popover Énergie) sans cerner
  ses voisins, dont le filet est d'épaisseur nulle : un cerne inégal dans une même barre, contraire à la maquette P2.
- **Hors règle.** Le disque d'un `Interrupteur` et la poignée d'un `Curseur` gardent leur filet en permanence : leur
  blanc se perdrait sur la plaque. La `Bascule` lit son contour sur un état sans curseur ; il ne dépend jamais de lui.
  Un `Bouton` posé dans une rangée qui porte le curseur n'est pas lui-même sous le curseur et garde son filet.

*Documents touchés : bible (0.66), backlog (2.06).*

### D333 · La croix d'écart passe à l'accent quand le pointeur la vise seule

4 décembre 2026 · L2-91 (a). Dans le panneau des notifications, la croix d'écart d'une ligne en attente n'apparaît qu'au
survol de la ligne, en gris secondaire. Elle passe désormais à l'accent autonome, en fondu, quand le pointeur est sur la
croix elle-même ; survoler la ligne la montre toujours en gris. Le bouton d'icône des popovers Réseau et Bluetooth, déjà
conforme à P2, lit son accent dans son état au lieu de le coder en dur, sans changement à l'écran.

- **Raison.** L'accent se pose sur le seul élément sous le curseur, jamais répandu : quand le pointeur est sur la croix,
  c'est elle, et non la ligne, qu'un clic actionnera. Une croix à l'accent sur toute ligne survolée aurait mis de
  l'orange partout où passe la souris.

*Documents touchés : bible (0.66), backlog (2.06).*

### D334 · Les actions d'un toast restent hors du clavier

4 décembre 2026 · L2-90 (d), clos. Un toast de notification ne prend jamais le clavier (`WlrKeyboardFocus.None`) :
lui donner un arrêt de Tab exigerait de prendre le clavier à l'application active à chaque notification. Une
notification gardée (non éphémère, d'urgence non basse) passe dans le panneau à l'expiration de son toast, et ses actions
y deviennent des contrôles secondaires que le clavier atteint par → (D323). JuneI a écarté le raccourci d'ouverture du
panneau qui lui était proposé (`SUPER + N`, libre) : le panneau s'ouvre toujours à la cloche.

- **Raison.** Une surface d'état qui vole le clavier contredit D322 (la barre et la presqu'île restent hors du clavier),
  et le panneau couvre déjà les notifications qui durent.

*Documents touchés : bible (0.66), backlog (2.06).*

### D335 · « Actualiser » ne montre pas de plaque au survol pendant la recherche

4 décembre 2026 · L2-90 (e). Depuis D326, « Actualiser » reste actif pendant une recherche Wi-Fi, pour garder le focus,
mais un clic n'y fait rien et le pointeur reste une flèche : sa plaque de survol promettait une action absente. Pendant la
recherche, il ne prend plus de plaque au survol de la souris ; s'il a le focus clavier, il garde sa marque, pour que le
clavier sache où il est. `ZoneCurseur` reçoit pour cela une entrée `survolable`, et ne fait tourner son ressort d'icône
que si l'appelant le demande (`peintIcone`), « Actualiser » étant le seul à lire cette couleur.

- **Raison.** Retirer toute marque (`marque: false`) aurait aussi caché le curseur clavier, que D326 voulait justement
  préserver pendant la recherche.

*Documents touchés : bible (0.66), backlog (2.06).*

### D336 · Après le retrait du membre courant, le focus va à son voisin d'écran

4 décembre 2026 · L2-90 (g). Quand le membre qui a le focus disparaît d'un `GroupeClavier` (caché, désactivé ou
détruit : réseau retiré de la liste, appareil oublié), le focus va au premier membre, dans l'ordre de l'écran relu au
retrait (y puis x, à un pixel près), placé à la place de l'ancien ou après elle : celui qui prend sa place ou qui la suit ;
s'il n'y en a pas, au dernier. Si l'ancien membre est encore dans le groupe, sa place est lue au moment du retrait ; s'il
est détruit, c'est la dernière place suivie : tant qu'un membre est courant, le groupe suit ses changements de position et
ceux de ses ancêtres jusqu'au groupe, si bien qu'une ligne qui glisse au tri avant de disparaître est retrouvée là où elle
était. Un groupe qui se vide oublie son membre et sa place, et repart du premier quand il se remplit. Auparavant, le
focus allait au successeur dans l'ordre précédent, parfois périmé par un tri, et au premier membre si le délégué était
détruit. La déliaison ne tolère plus que l'erreur de type que lève un élément détruit ; les autres erreurs remontent.

- **Réouverture.** Un popover fermé ou une page quittée cache son contenu, et ses groupes se vident : rouvert, chacun
  repart de son premier membre, et non du membre qui occupe l'ancienne place, peut-être un autre élément après un tri.
  JuneI l'a retenu le 5 décembre 2026 : chaque ouverture est une nouvelle visite. Pendant une même ouverture, sortir
  d'un groupe au Tab puis y revenir ramène toujours au dernier membre visité (D318).
- **Limites.** Pour un délégué détruit, un déplacement par transformation (translation, échelle) n'est pas suivi, ni un
  changement de parent après qu'il est devenu courant. Dans une liste, une rangée qui sort garde le focus pendant son
  fondu de sortie, et ne le cède qu'à sa destruction.

- **Raison.** Le regard est là où se trouvait l'élément retiré : le voisin qui y monte est ce qu'on attend, et non un
  membre lointain choisi sur un ordre que le tri a périmé.

*Documents touchés : bible (0.66), backlog (2.06).*

### D337 · Le premier focus d'un popover est donné une fois par ouverture

4 décembre 2026 · L2-90 (b). `CadrePopovers` donnait le premier focus silencieux (D321) depuis deux déclencheurs. Rouvert
pendant le fondu de sortie, puis traversé par un passage, un contenu le recevait deux fois, et le second appel effaçait
une marque déjà révélée par une touche. Dans l'autre sens, un contenu rouvert avant que le cadre refermé soit redessiné
ne le recevait jamais, et la première touche agissait au lieu de montrer le curseur : l'essai
`test_premiere_touche_ne_fait_que_montrer` échouait déjà sur `main`, par course. Le focus est désormais donné quand le
contenu devient visible, une fois par ouverture ; un nouvel appel ne fait rien tant que le focus reste dans le contenu,
et le lui rend sans marque s'il l'a quitté.

- **Raison.** D321 promet une première touche qui montre sans agir ; elle doit tenir quelle que soit la vitesse des
  gestes.

*Documents touchés : backlog (2.06).*

### D338 · Un seul jeton pour la hauteur de la barre

4 décembre 2026 · L2-62. `layout.system_bar_height` valait 32 sans que rien ne le lise, la barre codait 28 en dur, et
`dunei-fond` lisait un second jeton, `bureau.bande`, à 28. Il n'en reste qu'un, `layout.system_bar_height`, aligné sur la
hauteur réelle de 28 px : `Barre.qml` en tire sa hauteur et sa zone réservée, `dunei-fond` la bande du fond qu'il mesure
pour choisir la couleur du texte. La barre n'est montrée qu'une fois le jeton lu, une fenêtre de calque de hauteur nulle
ancrée en haut seulement étant une erreur de protocole.

- **Raison.** Une source de vérité, des générateurs (parti pris 3) : deux jetons pour une même hauteur divergeaient déjà.
- **Installation.** La coque en service lit le dépôt par un lien : un QML qui lit un jeton neuf doit être suivi d'un
  `make install`, faute de quoi la barre a pris 32 px, la valeur encore installée.

*Documents touchés : backlog (2.06), notes de direction (1.97).*

## 2026-12-05 — Suites du popover Bluetooth et recherche Wi-Fi partagée (L2-57, L2-53)

### D339 · L'exécutable d'appairage vit dans son propre groupe de processus et n'y laisse aucun survivant

5 décembre 2026 · L2-57, approche C de la fiche, validée par JuneI. La relecture finale de L2-14 avait relevé trois
défauts de `dunei-bluetooth-appairer` : une adresse en minuscules faisait échouer l'appairage, un INT ou un TERM
l'arrêtait sans ménage, et `bluetoothctl` pouvait survivre au script.

- **Épreuves sur `caladan`, le 5 décembre 2026.** `bluetoothctl info 4c:87:5d:a2:58:8a` répond : l'outil accepte les
  minuscules, et seul le chemin D-Bus que construit le script (`/org/bluez/hci0/dev_4C_87_…`) exige des majuscules ; la
  sonde de l'audio échouait donc toujours sur une adresse en minuscules, et l'appairage `bredr` sortait en 2. Un
  `bluetoothctl scan on` tué par SIGKILL laisse `Discovering` repasser à faux aussitôt : BlueZ libère la recherche d'un
  client mort, et sa documentation dit de même des agents d'une application qui quitte le bus. Le danger d'un
  `bluetoothctl` survivant est donc qu'il poursuive sa séquence (recherche, appairage, connexion), et non qu'il laisse
  un état durable dans BlueZ. Enfin, d'après la documentation de Quickshell (0.3.1) et le source de la version
  0.3.2-1 installée sur `caladan`, `running: false` envoie SIGTERM, un `Process` est tué quand la coque meurt ou
  recharge sa configuration, `signal()` ne vise que le processus lancé et jamais ses descendants, et le signal envoyé
  au rechargement n'est pas documenté.
- **Adresse.** Elle est normalisée en majuscules dès la lecture des arguments, avant les sondes D-Bus, les commandes de
  `bluetoothctl` et le résultat ; la validation accepte toujours les deux casses.
- **Groupe propre.** S'il n'est pas chef de son groupe de processus (lu par `ps -o pgid=`), le script se relance en
  place par `exec setsid --wait` : `setsid` n'a pas à forker un processus qui n'est pas chef de groupe, si bien que le
  pid et le code de sortie restent ceux que voit l'appelant. La relance n'a lieu qu'une fois, marquée dans
  l'environnement (`DUNEI_BT_RELANCE`, retiré aussitôt) : si `ps` ne rendait rien, chaque tour relancerait le script,
  devenu chef, et `setsid` forkerait sans fin. Lancé directement d'un terminal, donc déjà chef de groupe, le script ne
  se relance pas et garde Ctrl-C et son code de sortie. Son ménage ne touche jamais le groupe de son appelant.
- **Piège.** Sur INT, TERM et HUP, il tue son groupe, attend ses enfants, efface son fichier temporaire et sort en 128
  plus le numéro du signal (130, 143, 129) ; le piège EXIT reste pour la fin normale. Bash n'exécute pas un piège
  pendant une commande de premier plan : `bluetoothctl` tourne donc en arrière-plan, sous `setpriv --pdeathsig TERM`,
  et le script l'attend par `wait`.
- **Veilleur.** Un veilleur du même groupe, lancé sous `setpriv --pdeathsig USR1`, reçoit USR1 à la mort du script,
  quel qu'en soit le signal, SIGKILL compris ; il efface alors le fichier temporaire, puis tue tout le groupe, lui
  compris : `bluetoothctl` et le sous-shell qui lui écrit ses commandes. La sonde en cours lui échappe (voir les
  limites). Il n'agit que si le fichier temporaire existe encore : la fin normale l'ayant effacé, il épargne les frères
  d'un tube dont le script est chef. Il attend sur un `sleep` qu'il arrête lui-même une fois réveillé.
- **Défauts trouvés en relecture, puis corrigés.** Un frère de tube tué à la fin normale ; à chaque fin normale, le
  `sleep` du veilleur laissé orphelin jusqu'à la déconnexion, ce que les tests ne voyaient pas, car leur ménage tuait
  le groupe avant de compter ; le fichier temporaire laissé après un SIGKILL ; une relance sans fin si `ps` était muet.
- **Raison.** Le piège seul (approche A) laissait l'appairage continuer derrière une coque tuée net ; la liaison seule
  (approche B) achève `bluetoothctl`, mais ne fait ni le ménage du fichier temporaire ni celui de l'écrivain, qui
  survivrait jusqu'à sa prochaine écriture dans le tube, soit jusqu'à près d'une minute ; cette durée est la somme des
  bornes du script (1 s, 6 s de recherche, 20 s d'appairage, trois attentes de connexion de 10 s), et non une mesure.
  Les deux ensemble couvrent tous les signaux pour quelques lignes de plus, et le veilleur ferme le dernier cas, le
  script lui-même tué net. Il a été préféré à une sonde `kill -0` dans l'écrivain, qui laissait ses `sleep` en cours.
- **Limites.** Lancé d'un terminal dans un tube, le script est chef du groupe du tube et ne se relance pas : un TERM ou
  un HUP adressé à lui seul atteint aussi les autres commandes du tube. Ctrl-C et le raccrochage visent de toute façon
  tout le groupe, et dans la coque le groupe est toujours le sien. Lancé d'un terminal sans être chef de groupe
  (`sh -c '…'`), le script passe par `setsid` dans une session neuve et quitte le terminal : Ctrl-C ne l'atteint plus.
  Ces deux limites sont écrites dans l'en-tête du script. Les `kill` prennent la forme `kill -s SIG --`, admise par
  dash, mais dash n'est pas installé sur `caladan` : seul bash l'a éprouvée. La sonde en cours (`timeout 3 bluetoothctl
  info`) échappe au ménage, car GNU `timeout` se place dans son propre groupe ; elle s'éteint d'elle-même en 3 s.
- **Tests.** Chaque fin de l'exécutable vérifie qu'aucun processus de ses sessions ne survit, avant le ménage du test ;
  INT, TERM et HUP sont éprouvés pendant la recherche et pendant l'attente de connexion ; le fichier temporaire est
  absent après un SIGKILL ; un `ps` muet ne fait relancer qu'une fois. Ces épreuves de la relecture finale ont été vues
  rouges avant leur correctif, sauf celle de l'attente de connexion, déjà tenue, qui rougit sur une variante cassée.
- **Dépendances neuves.** `setsid` et `setpriv` (util-linux), `ps` (procps-ng), tous tirés par le groupe `base` d'Arch.

*Touché : `config/bin/dunei-bluetooth-appairer`,
`tests/test_bluetooth_appairer.py` ; backlog (2.08), notes de direction (1.99).*

### D340 · La coque lance l'appairage lié à sa propre mort

5 décembre 2026 · L2-57, choix de Claude après la relecture de la fiche. Les enfants d'un `Process` restent dans le
groupe et la session de `qs`, et rien ne les lie à sa mort : une coque tuée net laissait l'appairage continuer.
`EtatBluetooth` préfixe donc la commande d'appairage de `setpriv --pdeathsig TERM` (propriété `lien`), comme
`Relance.qml` sa surveillance (D278) : à la mort de la coque, le noyau envoie TERM à l'exécutable, dont le piège fait le
ménage (D339). Le signal de mort du parent se conserve à travers l'`exec setsid` par lequel l'exécutable quitte le
groupe de la coque, car aucun des deux programmes n'est privilégié. Au rechargement, Quickshell tue lui-même le
processus suivi, d'un signal que sa documentation ne dit pas ; son source (`Process::~Process`, version 0.3.2-1
installée sur `caladan`) montre qu'un `Process` détruit en marche reçoit `kill()`, donc SIGKILL, et c'est alors le
veilleur qui fait le ménage. Un TERM, un
INT ou un HUP déclencherait le piège : le ménage a lieu dans tous les cas.

- **Raison.** Un appairage qui se poursuit sans coque n'a plus personne pour en montrer l'issue ; D278 a montré ce que
  coûtent des enfants que rien ne lie à leur coque (1 610 `nmcli monitor` orphelins).
- **Épreuve.** Le test de la coque relève le préfixe par un faux `setpriv` placé en tête du `PATH`. L'effet du signal
  de mort du parent est éprouvé de bout en bout, avec les faux `bluetoothctl` et `busctl`, par la relecture finale
  puis par le test `test_pere_tue_net_emporte_le_script` : un père qui n'est pas chef de son groupe lance l'exécutable
  sous `setpriv --pdeathsig TERM`, comme la coque ; tué par SIGKILL, il emporte en moins de 3 s le script, relancé
  dans sa propre session, et tout ce qu'elle contient. Un témoin sans `setpriv` laisse six processus survivants. Aucun
  essai ne tue la coque elle-même.

*Touché : `coque/Bluetooth/EtatBluetooth.qml`, `coque/Bluetooth/essai/shell.qml`, `tests/test_bluetooth.py`,
`tests/test_bluetooth_appairer.py`.*

### D341 · L'état Bluetooth suit les appareils par l'`ObjectModel`, pour la justesse et non pour la vitesse

5 décembre 2026 · L2-57, approche A de la fiche, validée par JuneI. L'`Instantiator` de `EtatBluetooth`, qui surveille
l'état de chaque appareil pour l'issue d'une connexion demandée, prenait pour modèle le tableau `appareils`, reconstruit
à chaque changement de la liste, et recréait alors toutes ses connexions de suivi. Il prend désormais
l'`ObjectModel` de l'adaptateur (`adaptateur.devices`), dont le seul rôle est `modelData` : un appareil ajouté ou retiré
n'ajoute ou ne retire que sa connexion de suivi, et les autres gardent la leur. Un index `adresse → appareil`
(`parAdresse`, calculé par `indexer` de `bluetooth.js` une fois par changement de la liste) remplace la recherche
linéaire par laquelle le popover retrouvait l'appareil de chaque ligne. Le tri reste en JS.

- **Mesure.** Dans la coque d'essai du popover, par IPC (`mesurer()`) : 80 appareils, dont 70 anonymes, et 100
  renommages, en trois passes. Au départ, 101 réévaluations de `tri`, pour 342, 337 et 338 ms ; à l'arrivée, 101
  réévaluations, pour 243, 356 et 348 ms. Le gain est nul : le nombre de réévaluations ne bouge pas, les durées restent
  dans le bruit de la mesure, et c'est `tri`, qui relit les propriétés de chaque appareil, qui domine le coût ; la
  recherche par l'index n'y pèse rien. La coque d'essai tient un faux état : l'`Instantiator` de l'état réel n'entre
  pas dans la mesure.
- **Raison.** L'objectif de la fiche, une baisse mesurée, n'est pas atteint, et le journal le dit tel quel. Le
  changement se justifie par la justesse : les insertions et les retraits d'appareils sont suivis un à un, au lieu
  d'une liste de suivis défaite et refaite à chaque changement. Le suivi complet (approche B), un modèle propre au
  popover tenu par `objectInsertedPost` et `objectRemovedPre`, aurait coûté plus de code pour un tri qui doit de toute
  façon relire les propriétés des appareils.
- **Reste.** Si le coût du popover redevient un sujet, c'est `tri` qu'il faudra alléger.

*Touché : `coque/Bluetooth/EtatBluetooth.qml`, `coque/Bluetooth/bluetooth.js`, `coque/Bluetooth/PopoverBluetooth.qml`,
`coque/Bluetooth/essai/shell.qml`, `coque/Bluetooth/essai/popover/shell.qml`, `tests/test_bluetooth.py`.*

### D342 · La relance du balayage Wi-Fi est écrite une fois, dans `Jonction`

5 décembre 2026 · L2-53, validé par JuneI. Le popover réseau et la page Wi-Fi de Paramètres portaient chacun la
relance du balayage (`nmcli device wifi rescan`), son état, sa fin au retour de la liste des réseaux et sa borne
(`motion.delays.scan`). Ces quatre morceaux passent dans `Jonction`, que chaque vue possède déjà : `rechercher()`
relance le balayage et passe `rechercheEnCours` à vrai ; `actualiser()`, appelée à chaque nouvelle liste, y met fin par
`finirRecherche()` ; un minuteur, `bornee`, l'éteint à la borne si la liste ne change pas. Les vues perdent leurs copies
(`rechercher()`, le minuteur `finBalayage`, l'arrêt dans `onReseauxChanged`) et gardent `balayage` en alias de l'état
de leur `Jonction`, ce qui épargne leurs tests. L'interface reste dans les vues : bouton jamais désactivé, sans plaque
au survol pendant la recherche, marque du clavier conservée. D326 et D335 restent vrais à l'identique.

- **Raison.** `actualiser()` est le point d'accroche naturel pour finir un balayage, et chaque vue garde son propre
  indicateur, ce qui suffit. Un état commun dans `EtatReseau` aurait fait voir au popover la recherche lancée par la
  fenêtre, et inversement, sans que personne le demande ; le nom `balayage` y est d'ailleurs déjà pris, au sens de
  « scanner actif ».
- **Inchangé.** Sans mouvement chargé, la borne est nulle et ne s'arme pas : seul le retour de la liste met alors fin à
  la recherche, comme avant.

*Touché : `coque/Reseau/Jonction.qml`, `coque/Reseau/PopoverReseau.qml`, `coque/Reseau/PageWifi.qml`,
`coque/Reseau/essai/jonction/shell.qml`, `tests/test_reseau.py` ; backlog (2.08).*

### D343 · Les écouteurs LE Audio seuls attendent un appareil pour être éprouvés

5 décembre 2026 · L2-57, report validé par JuneI. L'exécutable d'appairage force le transport `bredr` pour tout
appareil audio (D107) : des écouteurs qui ne parlent que LE Audio restent donc introuvables par le popover. Le point est
reporté en L3-27, « à éprouver avec un appareil ».

- **Raison.** JuneI n'en a pas et n'en prévoit pas. Choisir le transport exigerait de lire les services annoncés par
  l'appareil, et une erreur ferait appairer en LE le Bose NC 700, appareil double : la panne de D107, qui avait obligé
  à effacer la liste d'appareils du casque. Sans appareil pour l'éprouver, le risque l'emporte sur le gain.

*Touché : backlog (2.08).*

### D344 · Pas de compteur pour une recherche Bluetooth partagée entre écrans

5 décembre 2026 · L2-57, clos sans code. La relecture finale de L2-14 proposait un compteur de demandes, pour que la
fermeture d'une vue n'arrête pas la recherche qu'une autre a demandée. Le cas n'existe pas : un seul popover est ouvert
à la fois, tous écrans confondus (`exclusif: true`, `Overlays.ouvrir`, D108), et Paramètres n'a pas de page Bluetooth.

- **Raison.** Deux demandes simultanées sont aujourd'hui impossibles, et un compteur serait du code sans cas. Le point
  se rouvrira avec une page Bluetooth dans Paramètres, si elle vient.

*Touché : backlog (2.08).*

### D345 · L'échec d'une ligne Bluetooth s'écrit en rouge d'erreur et s'efface à l'oubli de l'appareil

5 décembre 2026 · L2-57. Le message d'échec d'une ligne du popover Bluetooth (« Appairage impossible », « Connexion
impossible ») s'écrivait en `color.warning`, l'orange d'avertissement ; il passe en `color.error`, comme les autres
échecs de la coque (verrou, demande d'autorisation). Les commentaires d'en-tête du popover et de `Composants/Rangee.qml`
le suivent. La bible, relue au chapitre 7 et à l'annexe E, ne nommait pas l'avertissement pour ces échecs : rien n'y
était à corriger, et le motif du popover de réglage dit désormais la couleur d'un échec de ligne. Oublier un appareil
efface aussi l'échec affiché pour son adresse, et `EtatBluetooth.oublier` purge son suivi de connexion avant
`forget()` : aucun « Connexion impossible » ne surgit plus, 20 s plus tard, pour un appareil oublié. L'appairage
encore en cours d'un appareil oublié est arrêté de même (D350).

- **Raison.** Les sémantiques de la bible distinguent l'erreur de l'avertissement ; un appairage refusé ou une
  connexion qui n'aboutit pas est un échec, et non une mise en garde.

*Touché : `coque/Bluetooth/PopoverBluetooth.qml`, `coque/Bluetooth/EtatBluetooth.qml`, `coque/Composants/Rangee.qml`,
`tests/test_bluetooth.py` ; bible (0.67).*

### D346 · Les listes du popover Bluetooth se figent ensemble sous le pointeur

5 décembre 2026 · L2-57, choix de Claude après la relecture de la fiche, montré à la recette. Une ligne ne glisse plus
sous le pointeur : tant qu'il survole la zone des listes, « Mes appareils » et « Appareils à proximité » se figent
toutes deux, avec leur hauteur, comme la page Wi-Fi ; à son départ, elles se retrient et glissent au ressort. Le gel
vaut à tout survol, pendant une recherche ou non, car une connexion qui aboutit réordonne aussi « Mes appareils ». Il se
lève tant qu'une ligne est occupée (appairage, connexion, déconnexion) : l'appareil qu'on vient de choisir gagne sa
place, et ce glissement est la suite du clic. Formule : `gel: deplie !== "" || (survolListes && !occupe)`.

- **Zone.** Un seul `HoverHandler` couvre la colonne ; la zone de gel va du haut de « Mes appareils » au bas de
  « Appareils à proximité », en-tête intermédiaire compris, bouton de recherche excepté, et l'en-tête du popover comme
  celui de « Mes appareils » restent hors de la zone. La fiche voulait un survol couvrant les deux listes, le plan un
  `HoverHandler` par liste : passer d'une liste à l'autre traversait alors l'en-tête « Appareils à proximité » et
  dégelait un instant. Claude a retenu la zone continue en cours d'exécution. Le bouton est excepté pour qu'un
  pointeur posé dessus pendant une recherche laisse paraître les appareils trouvés.
- **Raison.** Un appairage qui aboutit pendant que le pointeur attend sur « Appareils à proximité » ferait grandir
  « Mes appareils » et glisser les voisins sous le pointeur : un clic viserait un autre appareil que celui qu'on voit.
- **Contrepartie.** Comme dans la page Wi-Fi, un appareil trouvé pendant que le pointeur est sur les listes n'apparaît
  qu'à son départ.
- **Reste.** `occupe` compte aussi une reconnexion automatique, qui lève donc le gel, alors que la fiche ne visait que
  les demandes de JuneI. La ligne d'un appareil qui disparaît pendant le gel, d'abord laissée en réserve pour la
  recette, est réglée par D351.

*Touché : `coque/Bluetooth/PopoverBluetooth.qml`, `coque/Bluetooth/essai/popover/shell.qml`,
`tests/test_bluetooth.py` ; bible (0.67).*

### D347 · Le bouton de recherche Bluetooth reste au Tab pendant la recherche

5 décembre 2026 · L2-57, choix de Claude, par cohérence avec D326 et D335. Le bouton « Rechercher les appareils »
sortait de l'ordre de tabulation pendant une recherche (`arret: !enRecherche`), alors que le bouton de recherche du
popover réseau et « Actualiser » de Paramètres y restent. Il y reste désormais : Tab s'y arrête pendant la recherche,
une activation y est sans effet, et il ne prend aucune plaque au survol, `BoutonIcone` n'en peignant pas.

- **Raison.** Le clavier garde sa place : le bouton qu'il vient d'activer reste le même arrêt pendant la recherche et
  après, comme « Actualiser » depuis D326, et une même règle vaut pour les deux popovers.

*Touché : `coque/Bluetooth/PopoverBluetooth.qml`, `tests/test_bluetooth.py` ; bible (0.67).*

### D348 · Pendant une recherche, les grains du bouton sont en sourdine hors du curseur

5 décembre 2026 · L2-57, décision de JuneI. Pendant une recherche, l'icône du bouton de recherche s'efface sous
l'indicateur d'activité, dont les grains étaient à l'accent : le curseur du clavier posé sur le bouton devenait
invisible, dans le popover Bluetooth comme dans le popover réseau. Dans les deux, les grains de cet indicateur sont
désormais à l'accent atténué (`activeMuted`, le mode `inactive` d'`Activite`) hors du curseur, et à l'accent plein quand
le bouton porte le curseur du clavier. Le passage de l'un à l'autre se fait au ressort des états, par un `ColorSpring`
qui porte la couleur des grains. Le drapeau `dnInactive` est posé sur un élément porteur de l'indicateur, et non sur le
bouton, qui ne doit pas en hériter. Les autres indicateurs d'activité, ceux des lignes occupées et celui
d'« Actualiser » dans Paramètres, ne changent pas.

- **Raison.** L'accent reste la marque du seul curseur (P2, D317), et l'activité se voit toujours.
- **Écartées.** Garder l'icône sous le curseur masquait l'activité qu'on venait de lancer ; le statu quo laissait le
  curseur invisible jusqu'à 10 s.

*Touché : `coque/Composants/Activite.qml`, `coque/Composants/essai/shell.qml`, `coque/Bluetooth/PopoverBluetooth.qml`,
`coque/Reseau/PopoverReseau.qml`, `coque/Reseau/essai/popover/shell.qml`, `tests/test_coque_composants.py`,
`tests/test_bluetooth.py`, `tests/test_reseau.py` ; bible (0.67).*

### D349 · Un micro Bluetooth est connecté par son entrée, sous le glyphe `microphone`

5 décembre 2026 · L2-57. Le popover ne disait « Connecté » d'un appareil audio que si PipeWire avait sa sortie
(`bluez_output.<adresse>`, D107) : un micro, qui n'a qu'une entrée, ne l'était jamais, et un clic sur un micro connecté
le connectait au lieu de le déconnecter. `audioPret` reçoit désormais l'icône BlueZ : une icône `audio-input-*` cherche
l'entrée, `bluez_input.<adresse>.`, et tout autre appareil audio sa sortie, `bluez_output.<adresse>.`, où les « : » de
l'adresse deviennent des « _ » (noms de WirePlumber, d'après la documentation de ses règles `monitor.bluez.rules`). Un
casque en profil mains libres, qui expose une entrée et pas encore de sortie, n'est donc pas prêt : seul un micro l'est
par son entrée. `EtatBluetooth.pret` et le clic suivent d'eux-mêmes. L'icône BlueZ `audio-input-microphone` prend le nom
`microphone-sensitivity-high`, que `icones/correspondances.toml` dessine déjà par le glyphe Phosphor `microphone` ; la
correspondance `audio-input-microphone` → `laptop`, qui sert au micro intégré du popover du son, ne change pas.

- **Raison.** Le nom existant évite une correspondance neuve et laisse le popover du son intact.
- **Épreuve.** Faute de micro Bluetooth, ce cas n'est éprouvé que sur des appareils simulés.

*Touché : `coque/Bluetooth/bluetooth.js`, `coque/Bluetooth/EtatBluetooth.qml`, `tests/test_bluetooth.py`.*

### D350 · Oublier un appareil pendant son appairage arrête l'exécutable, sans message

6 décembre 2026 · L2-57, correctif de la relecture finale. Dès que `pair` réussit, l'appareil passe dans « Mes
appareils », avec « Oublier », alors que l'exécutable tourne encore, jusqu'à trois attentes de 10 s de `connect`.
`oublier()` ne purgeait que la connexion suivie : l'exécutable continuait, sa session gardait `scan on` et son `connect`
pouvait réappairer l'appareil, ce qui défaisait l'oubli ; sorti en 2, il levait « Connexion impossible » pour un
appareil oublié, ce que l'objectif 5 de la fiche interdit. La prémisse de la fiche (section 5 : un appairage en cours
ne concerne qu'un appareil sans « Oublier ») était fausse ; la fiche passe en 1.2.

- **Correctif.** `appairages` tient désormais, pour chaque adresse, le `Process` de l'exécutable. `oublier()` rend ce
  processus muet et l'arrête (`running: false`, donc SIGTERM, que le piège de l'exécutable traduit en code 143), puis
  purge la connexion suivie et appelle `forget()` comme avant. L'adresse quitte `appairages` à la fin du processus,
  comme avant : la recherche reste suspendue jusqu'à ce que la session `bluetoothctl` soit close. `finAppairage` ne
  lève aucun échec pour un appairage muet, et ignore un second appel pour une adresse déjà sortie.
- **Raison.** L'oubli est un geste de JuneI : rien ne doit rester de l'appareil, ni processus ni message.
- **Épreuve.** Un scénario de la coque d'essai lance une commande qui attend 5 s puis sort en 2, et en 143 sur TERM,
  et oublie l'appareil pendant l'attente : l'appairage n'est plus suivi en moins de 3 s, et aucun échec n'est émis.
  Avant le correctif, l'appairage restait suivi, et « Connexion impossible » arrivait à la sortie de la commande.

*Touché : `coque/Bluetooth/EtatBluetooth.qml`, `coque/Bluetooth/essai/shell.qml`,
`tests/test_bluetooth.py` ; fiche de conception (1.2), backlog (2.08), notes de direction (1.99).*

### D351 · Pendant le gel, la ligne d'un appareil disparu reste en place, inerte

6 décembre 2026 · L2-57, arbitrage de Claude à la relecture finale, validé par JuneI à la recette du 6 décembre 2026.
BlueZ retire ses appareils temporaires 30 s après la fin d'une recherche (`TemporaryTimeout`). Si le pointeur reposait
alors sur les listes figées (D346), la ligne de l'appareil disparu se refermait et ses voisines remontaient sous lui :
un clic pouvait lancer l'appairage du voisin, contre l'objectif 4 de la fiche. Pendant le gel, cette ligne reste
désormais à sa place, avec l'instantané de son nom, de son icône, de son statut et de son indicateur d'activité, sans
aucun changement d'aspect ; aucune action ne part d'elle (clic, Entrée, chevron), et elle se referme au ressort au
dégel, avec les autres changements en attente.

- **Exception.** Les lignes des appareils que JuneI vient d'oublier, un ou plusieurs dans un même gel, se referment
  aussitôt : c'est la suite de son propre geste. Ces adresses sont tenues ensemble (adresse → vrai) et effacées au
  dégel, pour qu'un appareil réappairé plus tard retrouve sa ligne.
- **En-tête.** « Mes appareils » suit les lignes montrées de sa liste, et non plus son ordre figé : il ne reste pas
  au-dessus d'une liste vide après l'oubli du dernier appareil. Il paraît et s'efface avec elles, au ressort `reveal`,
  en hauteur et en fondu, l'espacement qu'il porte sous son titre compris, là où il apparaissait et disparaissait d'un
  coup ; il se pose d'emblée au premier tri.
- **Repli.** Le chevron d'une ligne inerte ne la déplie pas, mais la replie encore, pour que cesse le gel que tient
  son « Oublier » déplié, s'il l'était avant que l'appareil ne disparaisse.
- **Raison.** Le gel promet que rien ne bouge sous le pointeur ; une ligne qui part en serait l'exception la plus
  dangereuse, puisqu'elle met un autre appareil sous le clic. L'instantané garde aussi son contenu à une ligne qui se
  referme, qui montrait jusque-là un nom vide pendant sa sortie.
- **Contrepartie.** Pendant le gel, une ligne peut montrer un appareil qui n'existe plus ; un clic n'y fait rien. Si
  JuneI préfère la voir partir, la retouche tient à une propriété de la ligne (`montre`).
- **Correctif de la relecture ciblée.** La première version ne retenait qu'une adresse oubliée : deux oublis dans un
  même gel faisaient revenir la ligne du premier en fantôme inerte, et l'en-tête restait pour elle. L'ensemble
  d'adresses le corrige, et un test de régression l'éprouve, vu rouge puis vert. Dans la même reprise, l'indicateur
  d'activité d'une ligne lit l'instantané, comme son statut, et l'espacement sous l'en-tête suit sa part de hauteur au
  lieu de sauter à la fin du fondu.

*Touché : `coque/Bluetooth/PopoverBluetooth.qml`, `coque/Bluetooth/essai/popover/shell.qml`,
`tests/test_bluetooth.py` ; bible (0.67), backlog (2.08), notes de direction (1.99).*

## 2026-12-06 — Mouvement des surfaces surgissantes (L2-58)

### D352 · Le cadre d'une surface surgissante se déploie depuis son ancre, et sa fenêtre ne meurt qu'au repos

6 décembre 2026 · L2-58, approche A de la fiche, choisie par Claude sur délégation de JuneI, qui a confié la fiche, le
plan et leur exécution. **Un `Overlay` non hébergé, contextuel ou infobulle, ne s'ouvre et ne se ferme plus par sa
fenêtre entière : sa `PopupWindow` garde sa taille, et trois ressorts (gauche, droite, hauteur) animent le rectangle où
le `Cadre` dessine sa Surface et son ombre, du segment de l'ancre, à hauteur nulle, jusqu'à la forme pleine, et retour.
La fenêtre n'est détruite qu'une fois le cadre replié et une image vide présentée.**

- **Mesure qui l'a décidé.** Au banc imbriqué (un Hyprland 0.57.2 lancé dans une fenêtre muette du bureau 4, chargé des
  seuls jetons, ressorts et règles de calque de DuneI, sortie sans tête à l'échelle 1,25, fond de raies de 2 px), le
  banc du verre a ouvert et fermé son infobulle sous l'œil de trois boucles `grim`. Hyprland n'anime pas l'apparition
  d'une fenêtre surgissante portée par un calque : la bulle paraît d'un coup, même avec un `fadePopupsIn` ralenti à plus
  d'une seconde. Il fond en revanche sa fermeture, et le flou se coupe dès la première image : le verre (60 %) passe
  sous le seuil `ignore_alpha` (0,58), comme D111 l'avait relevé pour les popovers. La première image de la fermeture a
  une luminance de 119,1, soit une fenêtre à 77 % de son opacité, et une netteté de 57,8, au-delà de ce qu'un mélange
  de la bulle floutée et des raies nues permettrait (50,1) : les raies sont vues nettes à travers le verre. JuneI ne
  l'avait jamais remarqué ; le défaut se voit peu sur un vrai fond d'écran.
- **Raison du choix.** C'est la règle des popovers (D111) : la forme bouge, jamais la transparence du verre. Elle vaut
  sans réglage de Hyprland, dont toute retouche (couper `fadePopupsOut`, abaisser `ignore_alpha`) aurait touché toutes
  les applications ou flouté la marge d'ombre des fenêtres de la coque. Héberger les bulles dans le calque de leur hôte
  aurait posé du verre sur du verre, et ne valait ni pour la presqu'île ni pour la liste déroulante.
- **Transitions.** `reveal` pour l'infobulle et pour un menu ouvert au point de clic, `overlay` pour un contextuel sous
  une ancre, comme la liste déroulante (bible, annexe E) ; les trois ressorts prennent le même sens, `in` tant que
  l'overlay est ouvert, `out` pendant la sortie. En mouvement réduit, le cadre garde sa forme pleine et son opacité,
  verre compris, suit le fondu court de D115.
- **Origine.** Le segment du bord haut qui couvre l'ancre (`Forme.origine`) est exact quand la coque place elle-même
  le cadre, sous un calque ; sous une fenêtre flottante, où le compositeur peut glisser la fenêtre près d'un bord sans
  le dire, l'ancre est supposée alignée à gauche (contextuel) ou centrée (infobulle). À un point de clic, le segment est
  nul.
- **Cycle de vie.** `ouvert = false` agit aussitôt (registre, `ferme()`, prise du clavier levée, masque vide) ; la
  fenêtre, déclarée `vivant` à sa construction, garde le chargeur actif pendant la sortie (`enSortie`), puis le lâche.
  Une réouverture pendant la sortie garde la même fenêtre et repart de la forme courante. Une ancre seulement cachée
  (le contenu d'un popover hôte qui se ferme) n'ôte pas la fenêtre surgissante, qui ne suit que la fenêtre de son
  ancre : le cadre s'y replie comme à toute fermeture. Si c'est la fenêtre de l'ancre qui se cache, la fenêtre
  surgissante n'est plus affichée (`backingWindowVisible`) et elle est lâchée aussitôt.
- **Défauts trouvés en chemin.** Le chargeur était commandé par une liaison : une fenêtre dont l'incubation avait
  commencé s'achevait même si `activeAsync` repassait à faux dans le même tour (Quickshell 0.3.2), et restait affichée,
  l'overlay fermé. Il est désormais commandé par écriture (`lacher`), et une fenêtre achevée trop tard se lâche au tour
  suivant. La découpe du contenu était d'abord invisible sous le seuil, ce qui rendait le contenu inactif à la naissance
  du cadre ; elle ne fait plus que rogner. Enfin, la fenêtre était détruite avant d'avoir présenté son image vide, et
  Hyprland fondait pendant 250 ms la trace d'un cadre presque replié ; elle attend désormais deux images échangées.
- **Relecture finale.** Elle a fait corriger trois défauts, chacun par un essai vu rouge puis vert. Le contenu, qui
  n'est plus l'enfant de la Surface mais d'une découpe, n'héritait plus du rôle de fond `surfaceRaised` : les boutons
  et les champs d'une attention auraient pris d'autres couleurs ; la découpe relaie désormais `dnRole` et
  `dnInactive`. La fin immédiate de la sortie se fondait sur une ancre cachée, ce qui détruisait d'un coup, sous le
  fondu sans flou de Hyprland, la bulle d'un popover fermé au clavier, et laissait en attente d'une image une fenêtre
  qui n'était plus affichée. Enfin, `vivant` était un booléen : une fenêtre rouverte avant de se lâcher, ou une ancienne
  fenêtre détruite en différé, pouvaient le laisser faux, si bien que la fermeture suivante se faisait sans repli ;
  l'overlay tient désormais la fenêtre vivante elle-même (`vive`), qui s'y réinscrit à chaque réouverture.
- **Ce que le banc ne prouve pas.** Le banc imbriqué ne filme pas la cadence : un calque animé en continu n'y change
  d'image qu'environ toutes les 72 ms, avec des trous jusqu'à 350 ms. La fluidité a été relevée côté Qt (une image
  échangée toutes les 17 ms pendant tout le mouvement) ; elle se juge à la recette. Au banc, chaque image de la croissance
  et du repli montre un verre flouté, et plus aucune trace ne suit la fermeture.

*Touché : `coque/Composants/Overlay.qml`, `coque/Composants/forme.js`, `coque/Composants/Deroulant.qml`,
`coque/Composants/essai/clavier/shell.qml`, `tests/test_coque_composants.py`, `tests/test_reseau.py` ; bible (0.68),
backlog (2.09), notes de direction (2.00), carnet (1.86).*

### D353 · `forme.js` rejoint la bibliothèque des composants

6 décembre 2026 · L2-58. **`forme.js` passe de `coque/Barre/` à `coque/Composants/`.** Ses fonctions pures servaient
au seul cadre des popovers ; la fenêtre surgissante de l'`Overlay` en a désormais besoin (le rayon plafonné et la
nouvelle fonction `origine`), et la bibliothèque ne doit pas dépendre de la barre. Le fichier dépendait déjà de
`Composants/ancrage.js`. `CadrePopovers` et la coque d'essai de la barre l'importent depuis son nouvel emplacement,
sans autre changement.

*Touché : `coque/Composants/forme.js`, `coque/Barre/CadrePopovers.qml`, `coque/Barre/essai/shell.qml`,
`coque/Composants/essai/clavier/shell.qml`.*

### D354 · Une surface qui se ferme finit sa sortie dans le mode de mouvement où elle a commencé

6 décembre 2026 · L2-59, fiche validée par JuneI le jour même. **Si la préférence de mouvement réduit change pendant
la fermeture d'un popover de la barre, d'une infobulle, d'une liste déroulante ou d'un menu ouvert au point de clic, la
fermeture se termine dans le mode où elle a commencé.** Un objet sans rendu du module `Theme`, `MouvementFige`, porte la
règle : tant que la surface est ouverte, il suit la préférence ; à la fermeture, il en retient la valeur jusqu'à la
réouverture suivante. `CadrePopovers` et la fenêtre surgissante d'`Overlay` le lisent pour l'opacité du cadre, la forme
tenue pendant le fondu et la fin de la sortie.

- **Défaut corrigé.** Le passage de réduit à normal pendant le fondu de sortie remettait d'un coup l'opacité du cadre
  à 1, puis le repliait au ressort ; le passage inverse, de normal à réduit pendant le repli, rendait au cadre sa forme
  ouverte un instant, la condition qui le tient ouvert pendant le fondu lisant la préférence en direct.
- **Ce qui ne change pas.** Un ressort de déplacement se pose toujours aussitôt sur sa cible quand la préférence devient
  réduite (bible, ch. 6) : un repli normal interrompu par le passage au mouvement réduit s'achève donc d'un coup, sans
  remontée ni changement d'opacité.
- **Raison du composant.** La règle valait pour deux cadres ; un composant la tient en un seul endroit, plutôt qu'une
  logique de retenue dupliquée dans les deux fichiers.

*Touché : `coque/Theme/MouvementFige.qml`, `coque/Theme/qmldir`, `coque/Barre/CadrePopovers.qml`,
`coque/Composants/Overlay.qml`, coques d'essai de l'hôte des popovers et du clavier.*

### D355 · En mouvement réduit, une ligne qui sort d'une liste fond avant de rendre sa place

6 décembre 2026 · L2-59. **Dans les popovers Réseau et Bluetooth, une ligne qui sort garde sa hauteur pendant son fondu,
puis rend sa place d'un coup ; l'en-tête « Mes appareils » suit la même règle.** Jusqu'ici, la place était rendue dès le
début de la sortie : la ligne, rognée à une hauteur nulle, disparaissait net et son fondu ne se voyait pas. L'entrée ne
change pas : la place se prend d'un coup, puis la ligne apparaît en fondu. La règle vit dans une fonction de `Ressort`,
`place()`, que les trois liaisons appellent ; c'est une fonction et non une propriété, pour ne rien calculer sur les
autres ressorts de la coque.

*Touché : `coque/Theme/Ressort.qml`, `coque/Reseau/PopoverReseau.qml`, `coque/Bluetooth/PopoverBluetooth.qml`.*

### D356 · Le disque retenu survit à une réouverture pendant la fermeture

6 décembre 2026 · L2-59. **Quand un popover est rouvert pendant la fermeture du cadre, le disque de bascule encore
retenu reste retenu tant qu'il se voit, et remonte avec le cadre ; il n'est plus remplacé d'un coup par le fondu de son
contenu.** Le cas demande trois gestes rapides : passer d'un popover à un autre, fermer avant que le nouveau contenu
soit plein, puis rouvrir pendant la fermeture. Un disque déjà effacé (fondu du cadre à zéro) n'est pas repris, et un
contenu sans bascule ronde ne retient rien, comme lors d'un passage ordinaire. Rouvrir le popover dont le disque est
retenu le garde plein jusqu'à ce que son propre contenu le soit, comme pendant un passage.

*Touché : `coque/Barre/CadrePopovers.qml`, coque d'essai de l'hôte des popovers.*

### D357 · Fichiers de préférence en 0644, et lecture du mouvement par Hyprland tolérante aux autres clés

6 décembre 2026 · L2-59, avec l'accord de JuneI pour étendre la correction à `dunei-theme`. **`dunei-mouvement` et
`dunei-theme` écrivent leur fichier en 0644, comme tout fichier de configuration du dossier, et non plus en 0600, hérité
de `mktemp`.** Le service `dunei-theme-appliquer`, qui réécrit `theme.json` dès qu'il apprend une teinte de fond, le
remettait en 0600 par `tempfile.mkstemp` : son écriture atomique pose désormais 0644 sur tous les fichiers qu'il écrit
(sorties GTK, teintes, proposition), relevé par la relecture finale et corrigé dans la même branche. Un fichier écrit
avant ce changement garde 0600 jusqu'à sa prochaine écriture. **`modules.motion` lit désormais la clé `reduit` même si
d'autres clés l'entourent, et refuse toujours un fichier qui n'est pas un objet complet.** Hyprland n'offre pas
d'analyseur JSON à sa configuration Lua, et un analyseur écrit à la main serait disproportionné pour une clé : le motif
exige un objet entier, puis cherche la clé précédée d'une accolade ou d'une virgule. Limite connue : une clé `reduit`
imbriquée dans un sous-objet, ou répétée, serait lue par le motif alors que la coque la lirait autrement ; aucun de ces
cas ne sort de `dunei-mouvement`, seul à écrire ce fichier.

*Touché : `config/bin/dunei-mouvement`, `config/bin/dunei-theme`, `config/hypr/modules/motion.lua`,
`dunei_theme/appliquer/etat.py`.*

### D358 · Deux remarques de la relecture de L2-06 closes sans code

6 décembre 2026 · L2-59, avec l'accord de JuneI. **La largeur et la position du cadre des popovers restent figées à
l'affichage, et l'image isolée de 87 ms relevée en novembre n'est pas recherchée.**

- **Largeur figée.** `CadrePopovers` ne lit la largeur du contenu qu'à l'ouverture. Aucun effet aujourd'hui : tous les
  contenus de popover ont une largeur fixe (70 pas d'espacement), son et énergie compris. Un futur contenu à largeur
  variable devra relire sa largeur et la place de son contenu, en quelques lignes.
- **Image de 87 ms.** Elle n'a jamais été reproduite, et le dépôt n'a aucun outil de mesure de cadence. Elle ne vaudra
  une recherche que si une saccade se revoit à l'écran.

### D359 · Les miniatures de la galerie sont fabriquées hors de la coque, sous un nom qui porte leur invalidation

6 décembre 2026 · L2-63, approche choisie par JuneI. **La galerie de fonds lit désormais des miniatures WebP
précalculées dans `${XDG_CACHE_HOME:-~/.cache}/dunei/vignettes`, et ne décode plus l'image pleine taille que pour une
image pas encore traitée.** Un script, `dunei-vignettes`, fabrique chaque miniature une fois, hors du processus de la
coque et à la priorité 19 : redressée selon l'EXIF, recadrée au centre en 16:9, au double des dimensions des jetons
(320 × 180 pour des vignettes de 160 × 90, ce qui couvre un rapport de pixels jusqu'à 2), en WebP qualité 90, qui garde
la transparence. Son nom est le md5 de `v1|<nom>|<date en secondes>|<octets>|<largeur>x<hauteur>` : une image modifiée,
remplacée ou renommée change de nom de miniature, si bien qu'une miniature périmée ne s'affiche pas ; seule une image
remplacée par une autre de même taille au cours de la même seconde, cas que la clé ne distingue pas, garderait
l'ancienne miniature jusqu'à sa prochaine modification. La coque
calcule ce même nom par `Qt.md5`, à partir des rôles que son modèle de dossier lui donne déjà, sans lire le disque. Une
miniature absente ou illisible fait se replier la vignette sur l'image d'origine, comme avant. L'ouvreuse lance le
script au démarrage de la coque, à chaque rechargement des jetons et à chaque ouverture de la galerie, une exécution à
la fois ; il complète ce qui manque et efface les miniatures orphelines, sauf si le dossier est absent, illisible ou
vide, pour qu'un disque démonté, qui laisse son point de montage vide, ne vide pas le cache. Une image dont le nom n'est
pas de l'UTF-8, que la galerie ne montre pas, est sautée. Pillow, déjà installé par le groupe `socle` pour la chaîne de
thème et la capture d'écran, devient aussi une dépendance d'usage de la galerie.

- **Raison.** Le décodage pleine taille d'un PNG 4K avait une crête de 32 Mio dans la coque, et, sur un gros dossier, les
  vignettes arrivaient environ 0,6 s après l'étirement (D135). Une miniature pèse 5 à 9 Kio : les six fonds de JuneI
  tiennent en 40 Kio, et une ouverture ne lit plus que les miniatures visibles, aucune image du dossier (relevé par
  `inotify` sur la coque en service). La galerie ne change pas à l'œil : l'écart moyen avec une capture d'avant le
  changement reste sous un niveau sur 255.
- **Approches écartées.** Le cache freedesktop partagé (`~/.cache/thumbnails`, choix d'end-4) nomme la miniature d'après
  l'URI seule et range la date dans les métadonnées du PNG, que QML ne lit pas : une image modifiée garderait une
  miniature périmée, et ces miniatures ne sont pas recadrées. Un cache tenu dans la coque (capture de l'image décodée,
  comme DankMaterialShell, ou module C++, comme caelestia) y aurait laissé le décodage pleine taille, ou demandé un
  module à compiler.
- **Choix de Claude.** WebP plutôt que PNG ou JPEG, pour la transparence et le poids, `qt6-imageformats` étant déjà une
  dépendance (D123) ; la densité de 2 est une constante de `galerie.js`, et non un jeton, parce qu'elle est une limite
  technique et non une valeur de design ; le lancement par la coque plutôt que par une unité systemd `.path`, pour que
  le dossier n'ait qu'une source, les jetons. Limite acceptée : une image ajoutée pendant que la coque tourne s'affiche en
  pleine taille à la première ouverture qui suit, et sa miniature est prête dès la suivante.

*Touché : `config/bin/dunei-vignettes`, `coque/Galerie/` (`galerie.js`, `Galerie.qml`, `Vignette.qml`, `Ouvreuse.qml`,
coque d'essai), `tests/test_dunei_vignettes.py`, `tests/test_galerie.py`, fiche et plan du 2026-12-06, backlog (version
2.13), notes de direction (version 2.04), carnet (version 1.88).*

### D360 · La page Son porte trois sections, Sortie, Micro et Applications, et une rangée par flux de lecture

8 décembre 2026 · L2-66, décision de JuneI sur le contenu. **La page « Son » de l'application Paramètres montre, sous
sa carte d'en-tête, trois sections : « Sortie », « Micro » et « Applications ».** Tout le reste est hors de la première
version et inscrit au backlog comme suites de L2-66 (L2-92 à L2-95) : l'égaliseur et les effets, le profil d'une carte,
la balance gauche-droite et la sortie sur plusieurs appareils. La section « Applications » compte **une rangée par flux
de lecture, et non par application** : deux onglets de Firefox qui jouent font deux rangées, que leur aide distingue.
Un flux en pause garde sa rangée tant que son nœud existe, parce que Quickshell 0.3.2 n'expose aucun état de lecture et
que Firefox referme de lui-même un flux resté muet. Les flux d'enregistrement et les sons de notification de DuneI
n'y paraissent pas : la section ne règle que ce qu'on entend, et les sons de DuneI gardent leur carte dans la page
Notifications (L2-68).

- **Raison.** Le périmètre de la 1.0 promet le mixage par application, et baisser une vidéo sans baisser un jeu passait
  par `wpctl` dans un terminal. Un flux par rangée est aussi le comportement de pavucontrol : le volume réglé est celui
  du flux, que WirePlumber retient par application et rétablit au flux suivant.
- **Épreuve.** Le 7 décembre 2026, sur `caladan`, un son de notification de DuneI (flux « DuneI », présent une seconde)
  n'a fait paraître aucune rangée.
- **Approches écartées.** Piloter `wpctl` ou `pactl` par des processus (il faudrait sonder sans cesse, et rien ne suit
  en direct), calculer le niveau à partir de `pw-record` lu par un `Process` (plus cher pour le même résultat) et
  intégrer pavucontrol (une fenêtre étrangère au style de DuneI). Le service PipeWire natif de Quickshell 0.3.2 donne les
  flux (`PwNodeType.AudioOutStream`), leur volume (`PwNodeAudio`) et leur niveau (`PwNodePeakMonitor`) sans dépendance
  nouvelle.

*Touché : `coque/Audio/` (`PageSon.qml`, `EtatFlux.qml`, `RangeeFlux.qml`, `audio.js`, coque d'essai),
`coque/Parametres/Registre.qml`, `tests/test_audio.py`, `tests/test_parametres.py`, fiche et plan du 2026-12-07.*

### D361 · Chaque jauge de volume de la page Son montre le niveau en direct de ce qu'elle règle

8 décembre 2026 · L2-66, décision de JuneI : le niveau vivant se dessine dans la jauge elle-même, à la façon de KDE
Plasma, pour toutes les jauges de la page, micro et applications compris, plutôt qu'en une rangée de segments à part
comme le « Niveau d'entrée » de macOS. **Un `PwNodePeakMonitor` par jauge fournit la crête ; elle passe en décibels sur
une échelle cubique, de −60 dB (bande vide) à 0 dB (bande pleine), monte instantanément et retombe en 1000 ms, et la
bande, posée dans la partie remplie, a pour largeur la partie remplie multipliée par la position de la crête, à
l'opacité 0,26 de `material.highlight`.** Le plancher, la retombée et l'opacité sont des jetons de `[son]` de
`tokens.toml` (`niveau_plancher_db`, `niveau_retombee`, `niveau_opacite`). `Jauge` gagne une propriété facultative,
`niveau`, négative par défaut : sans elle, les autres jauges de la coque ne changent pas. **La bande se cache quand la
jauge est coupée ou que sa valeur est nulle** : à zéro, la partie remplie n'est plus que le disque de l'icône et rien ne
sort. Elle suit toujours le son en mouvement réduit, parce qu'elle porte une information et non une transition.

- **Épreuve du 7 décembre 2026, sur un puits nul d'essai.** La crête d'un puits est prise avant son volume et après le
  volume des flux ; celle d'un flux, après le volume propre que l'application s'applique et avant les volumes de canaux
  que règle la jauge. Relevés : 0,794 à volume 0,5 donne 0,397 ; un flux joué à `--volume 0.1` donne 0,368. D'où le
  calcul uniforme, sans correction selon le type de nœud : bande = partie remplie × position de la crête, ce qui montre
  ce qui sort réellement à ce volume.
- **Coût.** Chaque écoute ouvre une capture réelle et garde le graphe éveillé : une écoute n'est ouverte que pour ce qui
  est montré, et seulement page visible. Page ouverte, une écoute (le micro ; la sortie coupée n'en ouvre pas) ; dix
  flux, six écoutes (le micro et cinq rangées montrées) ; page fermée, zéro, et aucun flux de capture ne subsiste.
- **Choix de Claude.** La crête passe en décibels parce qu'une crête linéaire brute resterait presque vide à la voix ;
  aucun contrôle de contraste automatique ne juge la bande, un voile n'ayant pas de contraste APCA qui ait un sens : elle
  se juge à l'écran, en jour et en nuit, à la recette.

*Touché : `coque/Composants/Jauge.qml`, `coque/Audio/Niveau.qml`, `coque/Audio/audio.js`, `tokens.toml`,
`tests/test_audio.py`, `tests/test_coque_composants.py`, fiche et plan du 2026-12-07.*

### D362 · Sixième teinte de la palette catégorielle, et une teinte propre à chaque page de Paramètres

8 décembre 2026 · L2-66, décision de JuneI : la page Son prend une teinte nouvelle, à mi-chemin entre celles de
Notifications et d'Écran. **`categorical.hue_offsets` gagne `-30`, soit une sixième teinte décalée de −30° de l'accent,
entre Notifications (0°) et Écran (−60°) ; la règle générale devient que chaque page de Paramètres porte une teinte
catégorielle qui lui est propre, à au moins 30° de toutes les autres.** La page Son est la sixième teinte
(`Theme.color.categorical[5]`), et l'ordre du groupe « Système » devient Notifications, Son, Écran ; Notifications reste
la page d'ouverture (D328). L'écart minimal de 30° (`min_angular_separation`) est tenu exactement, et les contrôles du
générateur ne signalent rien sur les trois thèmes. La palette est lue par indice partout : les cinq teintes existantes ne
changent pas.

- **Raison.** Les cinq teintes étaient toutes prises (Notifications 0, VPN 1, Filaire 2, Wi-Fi 3, Écran 4). Une page
  sans teinte propre ne se reconnaît plus à sa vignette, et la bible n'avait aucune règle pour la suivante.
- **Conséquence.** Une page nouvelle de Paramètres devra recevoir une septième teinte, à au moins 30° de toutes les
  autres : la règle se heurtera bientôt à l'écart minimal, qui laisse place à douze teintes au plus sur le cercle.

*Touché : `tokens.toml`, `generated/` (régénéré par `make tokens`, jamais à la main), `coque/Parametres/Registre.qml`,
bible de design (version 0.70), fiche et plan du 2026-12-07.*

### D363 · Un micro Bluetooth n'a ni bande de niveau ni « Écouter », et les sorties Bluetooth sont écoutées

8 décembre 2026 · L2-66, relevé du 7 décembre 2026 avec le Bose NC 700 connecté. **La jauge d'un micro Bluetooth règle
le volume sans bande de niveau, et aucun texte n'y est ajouté ; le bouton « Écouter » de la maquette est retiré.** La
fonction de `audio.js` qui le reconnaît s'appelle `estMicroBluetooth` et teste un nom de nœud en `bluez_input`. **Les
sorties Bluetooth, elles, sont écoutées et portent leur bande.**

- **Relevé.** Dès sa connexion, WirePlumber fait de son micro virtuel, `bluez_input.<adresse>`, l'entrée par défaut.
  L'écouter par `PwNodePeakMonitor` laisse le casque en A2DP mais rend une crête nulle. Un vrai enregistrement de trois
  secondes le fait passer en `headset-head-unit` (mSBC) en moins d'une seconde, pour une dizaine de secondes après la
  fin, et le nœud interne qui porte le son pendant l'appel (`bluez_input.<adresse>.0`) n'est pas exposé par
  `Pipewire.nodes` : une écoute du micro virtuel rend toujours zéro, avant comme après la bascule. Le niveau d'un micro
  Bluetooth n'est donc pas mesurable, et écouter un micro Bluetooth, s'il l'était, basculerait le casque en qualité
  d'appel.
- **Arbitrage de Claude.** Le plan nommait `estBluetooth` et un nœud en `bluez_`, ce qui excluait aussi la sortie du
  Bose de toute bande. La fiche faisant foi, qui n'exclut que le micro, la fonction est renommée. L'épreuve du Bose resté
  en A2DP page ouverte se fait pendant la recette.

*Touché : `coque/Audio/audio.js`, `coque/Audio/Niveau.qml`, `coque/Audio/PageSon.qml`, `tests/test_audio.py`, fiche
(version 1.3) et plan (version 1.1) du 2026-12-07.*

### D364 · Un geste fait dans la page Son n'est pas annoncé par la presqu'île, les touches de volume le sont toujours

8 décembre 2026 · L2-66, décision de Claude, à vérifier par JuneI. **Quand on glisse une jauge ou qu'on clique une
sourdine dans la page, la presqu'île n'annonce pas le changement ; les touches de volume et de sourdine annoncent
toujours, page ouverte ou non.** La page signale chacun de ses gestes à `EtatAudio` (`poserGardeGeste`), qui se souvient
de sa fin (`memoire.finGeste`) et tait pendant une garde courte les annonces que ce geste provoque, à la manière de la
garde de liaison.

- **Raison.** La page montre déjà la valeur qu'elle règle, comme le popover du son et la page Écran. `EtatAudio` ne
  distingue pas l'auteur d'un changement, PipeWire ne le disant pas : seul un signalement de la page permet de le
  faire.
- **Approche écartée.** Rendre la page muette tant qu'elle est ouverte, comme le popover : cela tairait aussi les
  touches quand Paramètres reste ouvert sur un autre bureau.

*Touché : `coque/Audio/EtatAudio.qml`, `coque/Audio/PageSon.qml`, `tests/test_audio.py`, fiche et plan du 2026-12-07.*

### D365 · Vie des rangées d'application : présence de 500 ms, gel sous le pointeur, repli à partir de sept flux

8 décembre 2026 · L2-66, décisions de Claude, à vérifier par JuneI, dont la dernière s'écarte de la fiche.

- **Présence.** Un flux ne paraît qu'après une présence continue de 500 ms (jeton `son.presence`) : un son bref ne fait
  jamais clignoter la carte. Les flux déjà lisibles pendant le premier délai qui suit l'ouverture sont antidatés et
  paraissent aussitôt, pour ne pas retarder une ouverture express ; leurs lignes portent `initiale` et sont **montrées
  sans animation d'arrivée**, comme la rangée vide qui se retire. Un son bref joué dans la première demi-seconde
  paraît donc.
- **Gel.** Un flux qui disparaît sous le pointeur garde sa rangée en place, inerte et inchangée, jusqu'au départ du
  pointeur, et **seulement page montrée** : une fenêtre qui se cache sous le pointeur ne fige rien. Un glisser en cours
  sur sa jauge s'arrête. La rangée se replie ensuite au ressort.
- **Départ définitif.** Une ligne dont le drapeau `part` est posé le garde même si le gel revient : seule sa
  réapparition parmi les flux visibles l'efface. La page n'a pas à rattraper un repli inversé. Une rangée partie déjà
  cachée sous « Afficher… » est retirée comme les autres.
- **Repli à partir de sept flux.** La carte montre au plus six rangées ; la rangée « Afficher les N autres… » n'existe
  qu'à partir de sept flux. **Avec exactement six flux, ils sont tous montrés** : « Afficher les 1 autres… » aurait pris
  la place de la rangée cachée. Cela s'écarte de « au-delà de cinq flux » de la fiche, et JuneI le validera à la
  recette. La page Wi-Fi a le même défaut (« Afficher les 1 autres réseaux ») : il est inscrit au backlog (L2-96).
- **Rangée vide.** « Aucune application ne joue de son. » ne se replie pas visiblement à l'ouverture quand une lecture
  est déjà en cours : elle est posée sans animation.

*Touché : `coque/Audio/EtatFlux.qml`, `coque/Audio/PageSon.qml`, `coque/Audio/RangeeFlux.qml`, `coque/Audio/audio.js`,
`tokens.toml`, `tests/test_audio.py`, fiche et plan du 2026-12-07.*

### D366 · Les rangées de la page Son sont des `Ligne`, avec un texte sur une seule ligne et un clavier sans entrée perdue

8 décembre 2026 · L2-66, décisions de Claude, à vérifier par JuneI.

- **`Ligne` plutôt que `ReglageLigne`.** Les rangées d'appareils et d'applications emploient `Ligne` (module `Reseau`),
  comme la page Wi-Fi : `ReglageLigne` n'a ni clic, ni appartenance à un groupe clavier, ni filet. Les médaillons, le
  filet de séparation et la plaque du curseur sont ceux de la page Wi-Fi ; le rendu se juge à l'écran contre la maquette.
- **`Ligne.uneLigne`.** Une propriété booléenne, fausse par défaut : vraie, le titre et l'aide sont élidés sur une
  ligne. Sans elle, une aide longue (un `media.name` qui est un chemin de fichier) passait sur deux lignes et changeait la
  hauteur de la rangée. Wi-Fi, Filaire et VPN ne changent pas.
- **`GroupeClavier`.** Il entre au clavier sur le premier membre dans l'ordre de l'écran, relu à cet instant, tant
  qu'aucun membre n'a eu le focus, et non sur le premier membre construit : les délégués d'une liste incubée de façon
  asynchrone arrivent dans un ordre quelconque.
- **Appareils animés.** Une rangée d'appareil qui paraît ou part (la connexion du Bose) le fait par un pli, comme les
  rangées d'application ; sans cela, la hauteur de la carte sautait. Cela applique la règle « animer chaque état ».
- **Recherche.** L'entrée « Volume » n'est proposée que si une sortie existe (`exige: "sortie"`), comme les réglages de
  micro sans entrée (D298).

*Touché : `coque/Reseau/Ligne.qml`, `coque/Composants/GroupeClavier.qml`, `coque/Audio/PageSon.qml`,
`coque/Audio/RangeeFlux.qml`, `coque/Parametres/Registre.qml`, `tests/test_audio.py`, `tests/test_parametres.py`,
`tests/test_coque_composants.py`, fiche (version 1.3), plan (version 1.1), bible de design (version 0.70), backlog
(version 2.15).*

### D367 · Recette de la page Son : validée, et le creux du jour devient une feature à part

8 décembre 2026 · L2-66, recette à l'écran de JuneI.

- **Validé.** JuneI a validé la page Son en nuit : sections, jauges et bandes de niveau, arrivée et départ des
  applications, ouverture pendant une lecture, clavier. Les arbitrages de Claude sont acceptés : le repli « Afficher les
  N autres… » à partir de sept applications (D365), l'ordre des micros tel que PipeWire le donne, la teinte de la page,
  qui tourne avec l'accent comme toute la palette catégorielle (D362).
- **Noms d'appareils.** Les sorties et les micros gardent pour l'instant les noms que donne PipeWire, au lieu des noms
  lisibles de la maquette (« Haut-parleurs », « Micro numérique ») ; la question reste au backlog (L2-96, point d).
- **Creux du jour.** Le jour, le fond de la jauge se lit blanc sur blanc. La cause n'est pas propre à la page : la
  primitive `field`, fond de tout contrôle qui se creuse (`Jauge`, `Onglets`, `Champ`, `Compteur`, `Materiau`), prend le
  jour le même palier de surface que la carte d'une page de réglages, et la page Écran avait déjà le défaut. JuneI
  demande d'aligner tout le système. macOS ne donne jamais au fond d'un contrôle une couleur de surface opaque : il prend
  la couleur du texte à faible opacité (ses couleurs « fill »), qui fonce ce qu'il y a dessous le jour et l'éclaircit la
  nuit, quel que soit le support ; DuneI suit déjà ce principe pour les filets posés sur le verre (D103). La correction
  devient une feature à part, L2-97, menée juste après la fusion de L2-66 et avant L2-33 ; la page Son n'attend pas, elle
  en héritera comme les autres.

*Touché : backlog (version 2.16), notes de direction (version 2.07).*

### D368 · Creux du jour : la piste éteinte devient le jour la couleur du texte à faible opacité

8 décembre 2026 · L2-97, fiche validée par JuneI, recette du jour validée à l'écran.

- **Le défaut.** Le jour, la barre de la `Jauge` prenait le fond `field`, à l'échelon 3, le blanc pur, comme la carte
  d'une page de réglages : posée sur une carte, elle se lisait blanc sur blanc (D367). Le défaut tenait au système, et
  non à la page Son.
- **Le remplissage (approche 1, choisie par JuneI).** Le jour, le rôle `control-off` et les états de sa sélection
  `none` deviennent la couleur de `text-primary` à faible opacité, à la manière des couleurs « fill » de macOS et du
  filet posé sur le verre (D103) : 0,16 au repos et au désactivé, 0,21 au survol, 0,24 à la pression
  (`off_fill_opacity`, `off_fill_hover_opacity`, `off_fill_pressed_opacity` du moment jour). Sur une carte blanche, ces
  opacités reproduisent le gris plein d'avant (`#dbdbdb` au repos, `#d0d0d0` au survol au lieu de `#d1d1d1`) ; sur le
  verre, la piste fonce ce qu'il y a dessous au lieu de s'en détacher en plus clair. Le modèle garde un rôle opaque,
  composé sur le blanc, pour les contrôles de contraste (le plancher `knob-off` s'y mesure, cas le moins favorable),
  et l'émetteur donne à la coque la couleur translucide elle-même. Les sélections allumées restent opaques.
- **Périmètre (option A, choisie par JuneI).** Seules les pistes changent : interrupteur et bascule éteints, rail des
  onglets, barre de la jauge, et, par décision de Claude acceptée à la recette, piste du curseur et de la barre de
  progression, qui auraient sinon gardé un gris plus clair que celui de l'interrupteur voisin. Les champs de saisie
  gardent leur fond clair creusé (D87), la case et la radio leur blanc cerné.
- **Le ressort de couleur mélange en couleurs prémultipliées.** Mélangées chacune de son côté, les composantes d'une
  piste translucide et de l'accent passaient par une couleur plus sombre que les deux bouts : l'interrupteur qu'on
  allume aurait foncé d'environ trente niveaux à mi-course. Le mélange prémultiplié, celui de la composition, rend le
  passage d'avant sur une carte blanche ; il corrige au passage les fondus depuis `transparent`, qui fonçaient vers le
  noir à mi-course.
- **La vignette neutre ne suit pas** (décision de Claude, à la relecture finale). La seule vignette neutre en service,
  le bouton gris du menu de déconnexion, est posée sur le voile sombre, où la piste translucide se perdait : elle garde
  le rôle opaque (`material.thumb.neutralGround`).
- **La nuit est inchangée.** La planche avant/après a montré la variante translucide sous le plancher `knob-off`
  (Lc 93,8 et 95,6 contre 98). Claude a lu la validation de JuneI comme le maintien du creux sombre d'aujourd'hui, et
  JuneI ne l'a pas contesté.

*Touché : `tokens.toml`, `dunei_theme/color.py`, `dunei_theme/model.py`, `dunei_theme/emitters/quickshell.py`,
`generated/coque-tokens.json`, `tests/golden/`, `coque/Theme/ColorSpring.qml`, `coque/Composants/Interrupteur.qml`,
`coque/Composants/Bascule.qml`, `coque/Composants/Onglets.qml`, `coque/Composants/Jauge.qml`,
`coque/Composants/Curseur.qml`, `coque/Composants/Progression.qml`, `coque/Composants/VignetteVerre.qml`,
`tests/test_color.py`, `tests/test_model.py`, `tests/test_quickshell_emitter.py`, `tests/test_coque_theme.py`,
`tests/test_coque_composants.py`, fiche (version 1.2), plan (version 1.0), bible de design (version 0.71), backlog
(version 2.17), notes de direction (version 2.08).*

### D369 · Recette des jauges : sans plaque dans les Paramètres, survol sans retard, barre qui fonce au survol

8 décembre 2026 · L2-97, recette à l'écran de JuneI.

- **Pas de plaque autour des jauges.** La plaque K2 de la `ZoneCurseur` d'une jauge isolée débordait de la barre ;
  JuneI l'a jugée laide. L'exception des popovers (D199) s'étend aux jauges des Paramètres : la page Écran, la rangée
  « Volume » et les rangées d'application de la page Son posent une zone neutre (`marque` faux), et la jauge se marque
  elle-même au focus du clavier par sa partie remplie (`marquePropre`, D320).
- **Le survol sans retard.** JuneI trouvait que la couleur de survol mettait quelques centaines de millisecondes à
  venir. La partie remplie de la jauge visait le ressort de couleur de son `Etat` : deux ressorts en chaîne, le second
  partant de la valeur en vol du premier. Elle vise désormais la cible de l'`Etat` (`Etat.fondCible`, nouvelle
  sortie), comme le texte d'une rangée vise `Etat.texteCible` ; un ressort de couleur ne vise jamais un autre ressort.
- **Toute la jauge réagit au survol (option 1, choisie par JuneI).** Le survol restait peu visible : seule la partie
  remplie changeait, d'un écart d'accent trop faible. Le jour, la barre prend désormais les états `controlOff` de la
  sélection `none` à l'interaction de la jauge, au pas de la piste d'un interrupteur éteint, en fondu ; la nuit, elle
  garde le creux sombre (`elevation.field.fill`), fixe.

*Touché : `coque/Composants/Etat.qml`, `coque/Composants/Jauge.qml`, `coque/Composants/ZoneCurseur.qml`,
`coque/Luminosite/PageEcran.qml`, `coque/Audio/PageSon.qml`, `coque/Audio/RangeeFlux.qml`,
`coque/Audio/JaugeVolume.qml`, essais de la coque, `tests/test_coque_composants.py`, `tests/test_audio.py`,
`tests/test_parametres.py`, fiche (version 1.2), bible de design (version 0.71).*

### D370 · Barre de défilement : le comportement de l'essai, validé à l'écran

12 décembre 2026 · L2-33, essai validé à l'écran par JuneI.

Aucune vue de la coque ne montrait qu'elle défilait : une page de Paramètres plus longue que la fenêtre, une liste de
notifications ou de réseaux ne disaient pas qu'il y avait une suite. JuneI ne savait pas dire ce qu'il voulait ; une
proposition calquée sur macOS lui a été faite et montée en essai jetable dans la page Son (branche locale
`essai/barre-defilement`, jamais poussée), qu'il a validée à l'écran le 12 décembre 2026.

- **Invisible au repos.** La barre paraît dès que la vue défile, quelle qu'en soit la cause (molette, pavé tactile,
  clavier, programme), et s'efface en fondu 800 ms après le dernier mouvement (`motion.delays.defilement`). Elle se
  montre aussi un instant quand une surface qui dépasse s'ouvre, quand Paramètres change de page, et quand un contenu se
  met à dépasser, une liste qui se remplit après l'ouverture par exemple. Sans contenu qui dépasse, elle n'existe pas et
  ne prend aucun événement.
- **Une pilule fine au bord droit.** 8 px au repos, à 2 px du bord, longue de la part visible du contenu, jamais moins
  de 24 px, en `text-tertiary`. Elle se place par `contentY − originY`, si bien qu'elle reste juste dans une `ListView`
  dont l'origine n'est pas nulle.
- **Au survol, une barre qu'on saisit.** Le pointeur qui approche du bord l'élargit à 12 px, fait paraître une piste
  derrière elle et la passe à `text-secondary` ; on peut la tirer, et un clic dans la piste, au-dessus ou au-dessous de
  la pilule, recule ou avance d'une hauteur de vue par l'animation de l'hôte. Ce mode est réservé à certaines surfaces
  (D372).
- **Les cotes de l'essai deviennent les jetons** (`defilement.fine`, `large`, `retrait`, `minimum`, `zone`) et le
  délai de 800 ms est tenu pour validé à l'usage : l'annexe C de la bible ne le compte plus parmi les points ouverts.
- **Arbitrages de Claude, à vérifier par JuneI.** Le saut dans la piste avance d'une hauteur de vue entière, sans
  recouvrement, et ne se répète pas quand on garde le bouton enfoncé. Tirer la pilule arrête l'élan d'une molette en
  cours. La couleur de la piste est celle de la barre d'une jauge, piste éteinte le jour (D368), creux `field` la nuit :
  l'essai n'a été vu qu'à la nuit, le jour se juge à la recette.

*Touché : `tokens.toml`, `motion.toml`, `dunei_theme/emitters/quickshell.py`, `dunei_motion/checks.py`,
`coque/Theme/Theme.qml`, `coque/Composants/BarreDefilement.qml`, `coque/Composants/qmldir`, planche des composants,
fiche et plan du 12 décembre 2026, bible de design (version 0.72).*

### D371 · Barre de défilement : un composant propre plutôt que la `ScrollBar` de Qt

12 décembre 2026 · L2-33, choix de JuneI (approche A).

Deux façons de construire ont été comparées, après lecture de la documentation de Qt 6 (`Flickable`, `ScrollBar`) et de
deux coques Quickshell publiques, caelestia et end-4.

- **Retenue : un composant à nous, `BarreDefilement`,** qui lit la position et la hauteur du contenu que tout
  `Flickable` fournit, anime par les ressorts de la coque et appelle les fonctions de défilement de l'hôte (`poser`
  d'un coup, `aller` par son animation). C'est ainsi que fonctionnait déjà l'essai validé ; le glisser et le clic dans
  la piste sont écrits à la main, en une centaine de lignes.
- **Écartée : la `ScrollBar` de Qt Quick Templates, habillée** comme la jauge l'est sur `T.Slider`. Elle fournit le
  glisser et le clic, mais, d'après sa documentation, son état actif ne suit que la pression et le mouvement propre du
  `Flickable` (`moving`). Or Paramètres et le panneau des notifications défilent par une animation de `contentY` : leur
  vue ne « bouge » jamais au sens de Qt, et la barre resterait invisible à la molette. caelestia, qui l'a choisie,
  réécrit par-dessus l'apparition, la position et la souris ; end-4 ne la montre qu'au survol. Il aurait fallu
  contourner Qt pour retrouver le comportement validé.
- **Conséquence pour les hôtes.** Le panneau des notifications, qui n'avait pas les fonctions de Paramètres, a reçu
  les siennes sur son animation de molette : `defilerVers` anime vers une cible bornée par la barre et pose d'un coup
  en mouvement réduit, comme avant.

*Touché : `coque/Composants/BarreDefilement.qml`, `coque/Parametres/ConteneurPage.qml`,
`coque/Notifications/Panneau.qml`, `coque/Notifications/FormePanneau.qml`, essais de la coque,
`tests/test_coque_composants.py`, `tests/test_parametres.py`, `tests/test_notifications.py`.*

### D372 · Barre de défilement : barre complète ou témoin selon la surface, zone ramenée à la marge libre

12 décembre 2026 · L2-33, choix de JuneI (option B) ; arbitrages de Claude signalés.

- **Deux modes (option B).** La **barre complète**, qu'on saisit, dans Paramètres et le panneau des notifications ; le
  **témoin**, la pilule seule à 8 px, qui paraît au défilement et s'efface mais ne s'élargit pas et ne prend jamais le
  pointeur, dans le lanceur, les popovers Réseau et Bluetooth (ses deux listes) et la barre latérale de Paramètres.
  Une petite surface garde ainsi tout son contenu cliquable jusqu'au bord.
- **La zone du pointeur ne recouvre jamais un contrôle.** Sa largeur par défaut, 20 px, est ramenée par l'hôte à sa
  marge libre : la marge de page de Paramètres vaut 20 px et la zone la couvre exactement ; dans le panneau des
  notifications, la marge intérieure ne vaut que 12 px et la zone s'y réduit. Élargie, la pilule peut déborder de
  quelques pixels sur le contenu, comme sous macOS, sans lui prendre de clic.
- **Le témoin est le mode par défaut du composant** (arbitrage de Claude) : une surface future qui oublierait de
  choisir ne vole aucun clic.
- **L'annonce à l'ouverture suit la vie de chaque surface** (arbitrage de Claude). Les popovers gardent leur contenu
  d'une ouverture à l'autre et allument leur témoin à chaque ouverture ; le panneau des notifications allume sa barre
  quand il s'ouvre ou se rouvre pendant son repli. Le cadre du lanceur et la fenêtre de Paramètres naissent à chaque
  ouverture, et le lanceur repart d'une saisie vide : le premier dépassement, que le composant annonce lui-même, tient
  lieu d'annonce. Paramètres allume aussi la barre à chaque changement de page.
- **Surfaces examinées sans barre.** Le menu d'une icône de la zone d'état et la liste déroulante n'ont pas de vue qui
  défile : leur hauteur suit leurs rangées. La barre latérale de Paramètres reçoit le témoin bien qu'elle ne dépasse
  pas encore avec six pages à la hauteur minimale de la fenêtre, parce que sa liste est bornée par la fenêtre et que le
  registre des pages grandira.
- **Observé, hors du périmètre.** La liste des pages de la barre latérale n'est pas interactive : le jour où elle
  dépassera, la molette ne la fera pas défiler, seul le clavier y descendra, et le témoin montrera une suite qu'on ne
  peut pas atteindre à la souris. Le comportement est antérieur à L2-33 et reste à arbitrer par JuneI.

*Touché : `coque/Lanceur/Liste.qml`, `coque/Lanceur/CadreLanceur.qml`, `coque/Reseau/PopoverReseau.qml`,
`coque/Bluetooth/PopoverBluetooth.qml`, `coque/Parametres/BarreLaterale.qml`, `coque/Parametres/ConteneurPage.qml`,
`coque/Notifications/Panneau.qml`, essais de la coque, `tests/test_lanceur.py`, `tests/test_reseau.py`,
`tests/test_bluetooth.py`, `tests/test_parametres.py`, `tests/test_coque_composants.py`.*

## 2026-12-13 — Molette de la barre latérale de Paramètres (reliquat de L2-33)

### D373 · Barre latérale de Paramètres : défilement à la molette, par un composant `Molette` commun

13 décembre 2026 · reliquat de L2-33 (constat de D372), choix de JuneI ; mise en œuvre de Claude.

- **La décision.** JuneI a choisi de solder tout de suite le constat laissé par D372, plutôt que d'attendre que la
  liste des pages dépasse la barre latérale. La liste des pages et celle des résultats de recherche défilent désormais
  à la molette, lissée comme la page, et au pixel au pavé tactile. Elles ne se tirent toujours pas au pointeur
  (`interactive: false`), pour qu'un clic un peu glissé reste un clic. Le témoin (D372) ne montre donc plus une suite
  qu'on ne pourrait atteindre qu'au clavier.
- **Un composant commun.** La molette lissée était écrite deux fois, dans `ConteneurPage` et dans `Panneau`, et la
  seconde copie ignorait la courbe `wheel.easing` de `motion.toml`. Elle devient le composant `Molette`
  (`coque/Composants/Molette.qml`) : un `WheelHandler` déclaré dans la vue qu'il fait défiler, qui tient la cible
  cumulée des crans, l'animation et les bornes, origine d'une `ListView` comprise. La page, le panneau et les deux
  listes de la barre latérale s'en servent. `ConteneurPage` perd `cible`, `anime`, `maximum`, `borner`, `poser`,
  `aller` et `cran`, et `Panneau` perd `poserDefilement` et `defilerVers` : tous se lisent désormais sur leur
  `molette`. La page et le panneau ne changent pas à l'œil, la courbe de `motion.toml` étant celle que le panneau
  écrivait en dur (`OutCubic`).
- **Raison.** Une troisième copie aurait multiplié les écarts ; le défilement à la molette se règle désormais à un
  seul endroit, et toute vue future qui défile sans glisser le reçoit en une ligne.
- **Épreuve.** `test_molette_barre_laterale` allonge le registre de vingt pages factices, fait défiler la liste d'un
  cran, puis jusqu'à ses deux bornes ; sans la `Molette` de la liste, il échoue. Les essais de molette de la page et
  du panneau passent inchangés.
- **Relecture finale.** Elle a fait corriger deux défauts, chacun d'abord reproduit par un essai qui échouait.
  Après un défilement à la molette, une flèche ouvrait la page suivante sans ramener son entrée dans la vue : les deux
  listes ne suivent plus d'elles-mêmes leur entrée courante (`highlightFollowsCurrentItem: false`, comme le lanceur),
  et un changement de page ou une flèche la ramènent par l'animation de la molette, grâce à une fonction `contenir` de
  `Molette`, que reprend le suivi du focus de `ConteneurPage`. La barre latérale s'ouvre sur l'entrée de la page
  courante, et une nouvelle recherche montre ses résultats depuis le haut. Second défaut : quand le contenu raccourcissait
  pendant l'animation, une liste de résultats qui rétrécit à la frappe par exemple, la vue finissait au-delà de sa fin.
  `Molette` ramène désormais une animation en cours à la nouvelle fin et y pose une vue au repos, ce que le panneau des
  notifications faisait seul (son garde-fou passe dans le composant, et la page de Paramètres en profite). La relecture
  signalait aussi un saut de la liste au survol d'une entrée coupée par le bord, puis au départ du pointeur : l'essai
  `test_molette_barre_laterale_sans_saut` montre que ni l'un ni l'autre ne se produit, et le garde.

*Touché : `coque/Composants/Molette.qml` (nouveau), `coque/Composants/qmldir`, `coque/Parametres/ConteneurPage.qml`,
`coque/Parametres/BarreLaterale.qml`, `coque/Notifications/Panneau.qml`, `motion.toml` (commentaire), essais de la
coque (composants, Paramètres, Réseau, panneau des notifications), `tests/test_parametres.py`,
`tests/test_coque_composants.py`, bible, backlog, notes de direction.*

### D374 · Fenêtre active : une ombre marquée, une ombre légère pour toutes les autres

13 décembre 2026 · L2-35, choix de JuneI ; mise en œuvre de Claude.

- **Le besoin.** Sous tuilage, rien ne montrait quelle tuile reçoit le clavier. La bordure a été retirée au lot 1
  (D29), une lueur intérieure essayée puis rejetée par JuneI, et le modificateur `inactive` (D82) ne joue que sur le
  chrome des applications de DuneI : Firefox, kitty et les autres ne disaient rien.
- **La décision.** JuneI a retenu la variante B, à la manière de la fenêtre de premier plan sur macOS : la fenêtre
  active, tuile ou flottante, porte l'ombre des fenêtres flottantes de D30, inchangée (portée 16, décalage vertical 4,
  puissance 2, noir à 36 %, `shade_opacity`) ; toutes les autres portent la même ombre, noire à 8 %. Les valeurs ont
  été appliquées à chaud sur la session, sur deux kitty du bureau 4, et validées à l'écran par JuneI. Le passage de
  l'ombre d'une fenêtre à l'autre suit la feuille d'animation `fadeShadow`, déjà déclarée au ressort `state` (et à
  `dunei-reduced` en mouvement réduit) : rien n'est ajouté au mouvement.
- **Approches écartées.** A : une seule ombre à l'écran, celle de la fenêtre active (`color_inactive` transparent) ;
  une flottante inactive posée sur une tuile perdait son relief et paraissait à plat. C : une règle de fenêtre qui
  retire l'ombre aux seules tuiles inactives (`float = false, focus = false`) ; une règle bascule sans transition, et
  l'ombre de l'ancienne fenêtre active aurait disparu d'un coup.
- **Le mécanisme.** Hyprland 0.57 n'a qu'une géométrie d'ombre pour toutes les fenêtres et deux couleurs :
  `decoration.shadow.color` pour la fenêtre active, `color_inactive` pour les autres. L'émetteur Hyprland écrit
  désormais `color_inactive`, le noir `shadow_color` à l'opacité du nouveau jeton `inactive_opacity = 0.08`.
  `elevation.e1.shadow` passe à vrai : l'émetteur n'écrit plus la règle `couche-1-sans-ombre`, qui retirait l'ombre à
  toutes les tuiles (D30) ; la règle `plein-ecran-nu` demeure, et le plein écran reste sans ombre ni coin. Côté coque,
  `e1.shadow` vrai n'ombre aucune surface : les surfaces E1 de la coque sont des aplats, l'ombre n'y est dessinée
  qu'aux élévations E2 et E3. Seule la planche de contrôle (`coque/outils/planche`), outil de développement qui montre
  les jetons tels qu'ils sont, ombre désormais sa carte E1.
- **Le renommage.** La section `[window.floating_shadow]` devient `[window.shadow]`, puisque l'ombre vaut pour toutes
  les fenêtres ; la coque lit `Theme.window.shadow`, la planche de la coque (`coque/outils/planche`) comprise. Les
  entrées antérieures du journal gardent l'ancien nom.
- **La borne.** `inactive_opacity` doit être un nombre compris entre 0 et `shade_opacity` : une ombre inactive plus
  forte que l'active inverserait le repère. Un écart refuse la génération, comme les autres contrôles de l'ombre.
- **Le flou des tuiles translucides, clos sans code.** L'autre volet de L2-35 : aucune tuile n'est translucide
  aujourd'hui (kitty est opaque) ; le flou global de Hyprland (`decoration.blur`, `ignore_opacity` faux)
  s'appliquerait déjà d'office à une tuile qui le deviendrait, et le flou des surfaces de la coque est fait par les
  règles de calque générées. Rendre des applications translucides serait une feature à part.
- **Ce que le banc a établi** (Hyprland 0.57.2 imbriqué, sortie sans tête à l'échelle 1,25). La fenêtre active est
  dessinée après ses voisines : son ombre remplit la gouttière de 8 px logiques et déborde d'environ 8 px sur la tuile
  voisine. Au changement de fenêtre, la couleur passe de l'une à l'autre en 130 ms environ, images intermédiaires
  relevées. Seul saut : le débord de l'ancienne fenêtre active sur la nouvelle disparaît d'un coup, parce que la
  nouvelle passe devant ; sur un contenu blanc, l'écart est de 13 niveaux sur 255, sur 8 px. Il est accepté.
- **Limite connue.** Une ombre noire ne se voit pas sur du noir (constat de D30). La nuit, sur des applications
  sombres, le débord sur la voisine ne se voit plus : le repère tient à la gouttière, plus foncée autour de la tuile
  active. Sur le fond uni bleu de JuneI (`#4090e0`), elle passe de (59, 133, 206) autour d'une tuile inactive à
  (45, 101, 157) autour de la tuile active ; sur un fond d'écran sombre, le repère s'efface presque.
- **Épreuve.** `test_hyprland` vérifie `color_inactive` dans la sortie générée, pour les valeurs du dépôt et pour un
  jeu d'autres valeurs ; `test_shadow_rejects_inactive_above_active` refuse 0,5 et -0,1, une valeur écrite `true` ou
  en chaîne est refusée, et les deux bornes, 0 et `shade_opacity`, sont admises ; les essais des règles
  vérifient que `couche-1-sans-ombre` n'est plus écrite et que `plein-ecran-nu` l'est toujours. Les fichiers de
  référence (`tests/golden/`) sont régénérés.
- **Vérification sur la session** (13 décembre 2026, après `make install` et `hyprctl reload`). `getoption` donne
  `5c000000` pour `decoration:shadow:color` et `14000000` pour `color_inactive` ; une tuile rend `no_shadow` faux et
  garde son rayon de 12 ; une fenêtre en plein écran rend `no_shadow` vrai et un rayon de 0. JuneI a validé la
  recette à l'écran le même jour : deux tuiles, le passage animé de l'ombre, une flottante inactive qui garde une
  ombre légère, le plein écran nu. Il a validé avec elle les trois décisions de Claude de la fiche : le renommage de
  la section, la borne de `inactive_opacity` à `shade_opacity`, la clôture sans code du flou des tuiles translucides.

*Touché : `tokens.toml`, `dunei_theme/emitters/hyprland.py`, `dunei_theme/emitters/quickshell.py`,
`coque/outils/planche/shell.qml`, `coque/outils/planche/README.md`, `coque/Composants/OmbreElevation.qml` et
`coque/Presquile/Encoche.qml` (commentaires), `generated/hyprland-tokens.lua`,
`generated/hyprland-rules.lua`, `generated/coque-tokens.json`, `tests/test_hyprland.py`,
`tests/test_quickshell_emitter.py`, `tests/test_hyprland_modules.py`, `tests/test_hyprland_entry.py`,
`tests/test_coque_composants.py` (commentaire), `tests/golden/`,
fiche et plan (`docs/superpowers/`), bible, backlog, carnet, notes de direction.*

## 2026-12-14 — Localiser le pointeur (L2-36)

### D375 · Localiser le pointeur : Ctrl gauche tenu 0,5 s, ondes à l'accent, halo figé

14 décembre 2026 · L2-36, choix de JuneI ; mise en œuvre de Claude. Amende D35 (« une seconde »).

- **Le besoin.** Retrouver d'un geste un pointeur perdu de vue. L'idée du halo est celle de JuneI (D35), et la touche
  était réservée depuis L1-16 sans rien de lié. Sans elle, rien ne casse : on secoue la souris.
- **Le déclenchement (approche A, retenue par JuneI).** Le repérage du code de Hyprland 0.57.2 a montré que le drapeau
  `long_press` se déclenche au délai de répétition du clavier, sans délai propre à la liaison, que toute autre touche, un
  bouton de souris ou la molette l'annulent, et qu'il ne prend pas l'appui de Ctrl, que l'application reçoit toujours.
  La liaison de `Control_L` porte donc `long_press` et `non_consuming` (ce dernier par précaution : l'issue #16804 montre
  que la prise de la touche a déjà changé une fois), et `input.repeat_delay` passe de 600 à 500 ms, la valeur par défaut
  de GNOME, qui fixe le délai à 0,5 s. Le prix : toute touche tenue commence à se répéter un dixième de seconde plus tôt.
  JuneI accepte le faux déclenchement, un halo qui paraît quand Ctrl est tenu plus d'une demi-seconde avant un clic ou
  une molette, tant que tous les raccourcis et tous les usages de Ctrl restent intacts. La liaison appelle
  `qs ipc -c dunei call pointeur montrer`, sans argument, si bien que l'appel sert aussi depuis un terminal. Elle
  reste hors de l'aide-mémoire (`groupe = false`), comme la réservation qu'elle remplace : décision de Claude, que
  JuneI peut renverser. Elle n'a pas le drapeau `locked` : sous le verrou, elle ne fait rien.
- **Approches écartées.** B : une minuterie Lua de 0,5 s sur l'événement `input.keyboard.key`, qui gardait la répétition
  intacte mais exécutait une fonction Lua dans Hyprland à chaque frappe, et qui ne voyait pas les clics, donc ne les
  annulait pas. La tape de Ctrl, à la manière de GNOME, qui évite les faux déclenchements : JuneI a gardé l'appui
  tenu.
  Un halo qui suit le pointeur : il faudrait interroger Hyprland une soixantaine de fois par seconde, et JuneI l'a
  écarté comme trop lourd.
- **La forme.** Trois maquettes animées ont été montrées sur les fonds d'écran de JuneI, ondes, anneau qui se resserre
  et lueur, chacune à l'accent ou au clair : JuneI a choisi les ondes à l'accent, contre la recommandation de Claude,
  qui proposait l'anneau. Trois anneaux de 3 px à l'accent du thème, sur un liseré `material.shade` (noir à 0,36) d'un
  pixel de chaque côté, qui les garde lisibles sur un fond clair ; chacun s'élargit de 8 à 72 px autour de la pointe au
  ressort `spectacle`, son opacité allant de 0,9 à zéro avec sa progression, le deuxième et le troisième partant
  160 ms et 320 ms après le premier. Une onde se pose en 569 ms (`settle_ms` de l'entrée `spectacle`) : le halo reste
  visible environ 0,9 s, et non 1,2 s comme la fiche l'estimait. Ces cotes sont les jetons de la table `[pointeur]` de
  `tokens.toml`, lus par la coque sous `Theme.pointeur.*`. Le décalage appartient à la forme du halo ; ce n'est pas un
  échelonnement d'éléments dans le flux, et `rules.stagger_allowed` ne le concerne pas. Anneau et liseré s'éteignent
  ensemble, par une couche de taille fixe, alors que la maquette fondait chacun à son opacité : les captures de l'écran
  réel ne montrent aucun écart.
- **Le mécanisme.** Un module neuf de la coque, `coque/Pointeur/`. Le singleton `EtatPointeur` tient l'IPC « pointeur »
  (`montrer`, `etat`) : à l'appel, il lit la position par `hyprctl -j cursorpos`, comme la capture d'écran, retient
  l'écran dont le rectangle logique contient le point, sans connaître aucun écran par son nom, et publie une salve.
  Sur chaque écran, un calque `dunei-pointeur` (`CalquePointeur`, créé par `FenetrePointeur`) porte une `FormePointeur`
  qui dessine les ondes : couche Overlay, ancré aux quatre bords, sans zone réservée, masque de saisie vide, sans
  clavier, de taille constante, posé une fois et jamais retiré (D132, D134), si bien que Hyprland ne joue aucune
  animation de calque et que les clics le traversent. Aucune règle de flou ne vise ce nom. Un nouvel appel pendant les
  ondes les fait repartir de la nouvelle position, sans empiler deux jeux d'ondes ; une salve sur un autre écran éteint
  aussitôt celles du premier. Un `hyprctl` en échec, une réponse illisible ou un point hors de tout écran ne publient
  aucune salve et laissent un avertissement au journal. `coque/shell.qml` lit `EtatPointeur` au démarrage, pour que
  l'IPC réponde dès la première seconde de la session.
- **Le mouvement réduit (D115).** Les ondes ne s'élargissent pas : un seul anneau, fixe, au rayon de 40 px
  (`rayon_reduit`), paraît au fondu `reduced`, reste visible le temps de l'entrée du ressort `spectacle` (569 ms), puis
  s'efface au même fondu. Décision de Claude, à juger à la recette. Le mode est lu au départ de chaque salve et tenu
  jusqu'à sa fin, comme une surface tient le sien (D354) ; mais un ressort de déplacement se pose aussitôt sur sa cible
  quand la préférence devient réduite (bible, ch. 6). Chaque onde a donc deux ressorts égaux en mouvement normal : la
  course, qui mène le rayon, et l'éclat, de nature `fondu`, qui mène l'opacité. Une salve normale prise par la
  préférence en vol garde ses trois ondes, qui prennent leur rayon final et finissent leur fondu au ressort réduit. La
  séparation a été imposée par la règle statique du mouvement réduit (`MouvementReduitStatiqueTest`) : un ressort qui
  nourrit une opacité déclare `nature: "fondu"`, et un ressort de fondu ne mène ni taille ni position.
- **La capture d'écran (relecture finale).** Le calque du halo est une couche ordinaire : `grim` comme l'image figée
  de la capture le photographient. Un `CTRL + Print` tapé lentement, Ctrl tenu plus d'une demi-seconde avant Print,
  aurait donc enregistré les ondes dans l'image, sans que rien ne le montre. La règle de calque `no_screen_share` de
  Hyprland, essayée à chaud le 14 décembre 2026, noircit l'écran entier dans la capture, même au repos, puisque le
  calque le couvre : elle est écartée. L'IPC gagne `pointeur eteindre`, qui efface aussitôt les ondes en vol, et
  `dunei-capture ecran` l'appelle avant `grim`, puis laisse 50 ms à la coque pour présenter une image sans elles ;
  sans coque, ou si elle ne répond pas en une demi-seconde, la capture part sans attendre. Le coût, environ 0,1 s, ne
  se voit pas à côté des 0,5 s de `grim`. Sur la session, quatre salves éteintes 0,05 à 0,35 s après leur départ
  n'ont laissé aucun anneau dans la capture, quand les témoins sans extinction les montraient tous. JuneI a choisi
  de limiter la correction à `CTRL + Print` : une zone ou une fenêtre capturée dans la demi-seconde qui suit un halo
  voulu montre les anneaux figés à l'écran pendant la sélection, si bien qu'on peut annuler, et l'appel préalable
  retarderait de 70 ms le gel de toutes les captures de zone et de fenêtre.
- **La famille de l'overlay.** À l'annexe E de la bible, le halo est un overlay contextuel, et non d'attention comme le
  plan l'écrivait : il ne suspend rien, n'attend aucune décision, n'a ni voile ni flou et ne prend ni le clavier ni le
  pointeur. Sa transition est `spectacle`, le registre des moments sans contenu.
- **Épreuve.** `tests/test_hyprland_clavier.py` (`test_localiser_pointeur_lie`) vérifie la liaison, sa commande et ses
  deux drapeaux, `tests/test_hyprland_modules.py` le délai de 500 ms, `tests/test_quickshell_emitter.py` les jetons
  publiés sous `pointeur` ; les fichiers de référence (`tests/golden/`) sont régénérés. `tests/test_pointeur.py` éprouve
  l'état sous coque d'essai offscreen (premier et second écran, point hors écran, `hyprctl` en échec, salves
  successives), la forme (départ et extinction des ondes, relance, autre écran éteint, mouvement réduit, mode figé par
  salve, extinction par l'IPC) et, sans Quickshell, la présence du module dans la coque de session ;
  `tests/test_dunei_capture.py` vérifie que `ecran` éteint le halo avant `grim`, même sans coque, et que le repli
  d'une zone ou d'une fenêtre ne l'appelle pas. `tests/test_outils.py` range
  `dunei-pointeur` parmi les calques volontairement hors du verre, avec sa raison, comme `dunei-capture`.
- **Vérification sur la session** (14 décembre 2026). Le calque `dunei-pointeur` existe sur `eDP-1` (1536 × 960, couche
  Overlay) ; `pointeur etat` rend la position réelle du pointeur ; `getoption` rend 500 pour `input:repeat_delay` ; la
  liaison de `Control_L` porte `longPress`, `non_consuming` et le masque de Ctrl, sans `locked`. Des captures `grim` à
  120, 250 et 450 ms d'une salve sont conformes à la maquette, et la coque revient à 0 % de processeur après elle.
  JuneI a tenu Ctrl gauche lui-même : Hyprland a publié les salves 5 à 10, un guet `grim` a capturé les ondes autour
  de son pointeur, et un clic a traversé le calque. Le verrou n'a pas été éprouvé à chaud, pour ne pas imposer de
  verrouillage à JuneI : la liaison n'y est pas active, et le calque passe sous la surface du verrou.
- **Limite connue.** Sur un fond noir, comme celui d'un terminal, les anneaux restent nets mais plus discrets, et le
  liseré ne se voit plus : un liseré noir ne se voit pas sur du noir, comme l'ombre de D374. À revoir seulement si
  JuneI le demande à l'usage.
- **Recette.** JuneI a validé la recette à l'écran le 14 décembre 2026 : Ctrl gauche tenu seul sur un fond clair et
  sur un fond sombre, en jour et en nuit, au-dessus d'une fenêtre en plein écran, une relance pendant les ondes,
  l'anneau unique du mouvement réduit, la frappe ordinaire et les raccourcis à Ctrl intacts, et un Ctrl tenu avant
  Print dont la capture ne contient pas le halo. Il a validé du même coup l'anneau unique du mouvement réduit, décision
  de Claude ; la liaison hors de l'aide-mémoire reste une décision de Claude qu'il peut renverser. PR #107.

*Touché : `config/hypr/modules/entree.lua`, `config/hypr/donnees/raccourcis.lua`, `config/bin/dunei-capture`,
`tokens.toml`,
`dunei_theme/emitters/quickshell.py`, `generated/coque-tokens.json`, `coque/Theme/Theme.qml`, `coque/Pointeur/`
(nouveau : `EtatPointeur.qml`, `FormePointeur.qml`, `CalquePointeur.qml`, `FenetrePointeur.qml`, `qmldir`, `essai/`),
`coque/shell.qml`, `tests/test_pointeur.py` (nouveau), `tests/test_hyprland_clavier.py`,
`tests/test_hyprland_modules.py`, `tests/test_quickshell_emitter.py`, `tests/test_outils.py`,
`tests/test_dunei_capture.py`, `tests/golden/`,
fiche et plan (`docs/superpowers/`), bible, backlog, carnet, notes de direction.*

## 2026-12-17 — Avis des mises à jour prêtes (L2-38)

### D376 · L'avis des mises à jour : un paquet à pastille avant la cloche, au délai de quatre jours ou sur un paquet sensible

17 décembre 2026 · L2-38, choix de JuneI ; mise en œuvre de Claude.

- **Le besoin.** Depuis D57, `dunei-precharge` télécharge chaque jour les mises à jour dans le cache de pacman et
  `dunei-maj` les installe en une commande ; mais rien ne disait à JuneI que des paquets l'attendaient, si bien que la
  machine pouvait prendre du retard, correctifs de sécurité compris.
- **Quand l'avis paraît (choix de JuneI).** Dès qu'un paquet sensible attend, ou dès que quatre jours ont passé depuis
  la dernière mise à jour complète réussie, s'il y a au moins un paquet en attente. Hors de ces cas, rien dans la barre :
  Arch publie presque chaque jour, et un avis permanent contredirait le silence visuel de la barre. Le délai, d'abord
  proposé à sept jours, est ramené à quatre par JuneI. Les motifs sensibles (noyaux, `linux-firmware*`, microcodes,
  `glibc`, `systemd`) et le délai sont des jetons de la section `[maj]` de `tokens.toml`, lus sous `Theme.maj.*`.
- **L'aspect (choisi sur maquette).** Le glyphe Phosphor `package` en graisse bold (D101), sous le nom freedesktop
  `software-update-available`, posé avant la cloche, premier élément du groupe de droite. Il porte la pastille de la
  cloche (L2-67), même composant, mêmes jetons, deux chiffres puis « 99+ », sans la boule. Il paraît et disparaît en
  fondu, en échelle et en largeur au ressort `state`, si bien que ses voisins glissent. À « 99+ », la pilule, plus large,
  mord sur la gauche de la cloche ; JuneI l'a vue à la recette et l'a gardée.
- **Le clic (choix de JuneI).** Un terminal flottant de 860 × 540, centré, qui monte depuis le bas comme la fenêtre
  Paramètres (D172), « comme dans une démo d'app macOS », lance `dunei-maj --attendre`. L'option nouvelle affiche à la fin,
  réussie ou non, « Entrée pour fermer. » et garde le code de sortie ; sans elle, rien ne change au terminal. Si le
  terminal est déjà ouvert, un second clic le focalise par son adresse Hyprland, ce qui fait sauter JuneI sur son
  bureau. La règle de fenêtre `fenetre-maj` (flottante, centrée, `slide bottom`) vit dans `regles.lua`, sa taille vient
  du jeton `[maj] terminal` par la génération des règles (`fenetre-maj-taille`).
- **L'architecture (voie A, choix de JuneI).** Le système tient un fichier d'état, `/var/lib/dunei/maj.json`, que la
  coque surveille par `FileView`, sans jamais interroger : le script `dunei-maj-etat` l'écrit d'un seul renommage, en
  0644, après chaque préchargement réussi et, par la règle pacman `dunei-maj-etat.hook`, après chaque transaction. Il
  liste les paquets en attente d'après la base durable du préchargement (`pacman -Qu --dbpath`, jamais `checkupdates`,
  dont le `trap` efface `db.lck` sans condition) et date la dernière mise à jour complète menée à terme d'après
  `pacman.log`. La règle d'apparition vit côté coque (`coque/Maj/`), pour se régler sans toucher au système ; une
  minuterie d'une heure réévalue le délai. La voie B, une coque qui interroge le système toutes les quelques minutes
  comme les rices repérés, est écartée.
- **Décisions de Claude, en cours d'exécution.** `Theme.qml` expose `maj`, que la génération publiait sans qu'il le lise ;
  l'essai de la barre reçoit une fonction `fenetreMaj(adresse, classe)`, `qs ipc` ne transmettant pas intact un
  tableau JSON.
- **Épreuve.** `tests/test_dunei_maj_etat.py` (liste, paquets ignorés, base absente, dernière mise à jour réussie ou
  abandonnée, écriture en 0644), `tests/test_systeme_maj.py` (service, règle pacman), `tests/test_dunei_maj.py`
  (`--attendre`), `tests/test_maj.py` (règle d'apparition, motifs sensibles, fichier absent ou illisible),
  `tests/test_barre.py` (`MajBarreTest` : absence, apparition et disparition animées, « 99+ », clic qui lance ou qui
  ramène), `tests/test_hyprland*.py`, `tests/test_icones.py`, `tests/test_quickshell_emitter.py` ; références
  régénérées. Suite complète : 2548 tests, verte.
- **Recette.** Sur `caladan`, le 17 décembre 2026, le préchargement a trouvé 172 paquets, la dernière mise à jour
  complète datait du 10 décembre : l'avis a paru, « 99+ », avant la cloche. JuneI a validé la recette à l'écran le
  même jour, PR #108.
- **Reliquats notés par la relecture, non traités.** Les icônes voisines sautent de quelques pixels quand l'espacement de
  la rangée s'ajoute ou s'efface d'un coup ; l'expression de focus recopie `commandeFocus` d'`applications.js` ; la clé
  `ecrit` de l'exemple de la fiche n'est pas écrite ; un échec de `dunei-maj-etat` en `ExecStartPost` ferait relancer le
  préchargement ; un dossier `/var/lib/dunei` absent au lancement de la coque peut cacher l'avis jusqu'à son
  redémarrage, au premier démarrage seulement.

### D377 · Le préchargement attend le réseau avant de juger la connexion, et garde sa base

17 décembre 2026 · L2-38, constat du repérage et de la relecture finale ; mise en œuvre de Claude. Complète D57.

- **Le constat.** Le préchargement échouait presque chaque jour (deux succès sur une dizaine depuis le 1er décembre
  2026) : son minuteur, rattrapé à la sortie de veille, se déclenchait dans la même seconde que le réveil, avant le
  retour du Wi-Fi, et `checkupdates` répondait « Cannot fetch updates ». Sans réparation, l'avis de D376 n'aurait
  presque jamais rien eu à dire.
- **La réparation.** Le service attend une connexion active deux minutes au plus (`nm-online -q -t 120`), se relance en
  cas d'échec à délais croissants, d'une minute à trente, six fois au plus en deux heures, et garde sa base de
  synchronisation dans `/var/lib/dunei/checkup-db` (`StateDirectory=dunei`) au lieu du tmpfs de `/tmp`, si bien qu'elle
  survit au redémarrage et que `dunei-maj-etat` peut la lire.
- **La relecture finale.** Elle a relevé que l'attente, d'abord écrite en `ExecStartPre`, venait après l'`ExecCondition`
  de la connexion mesurée : au réveil, NetworkManager répondait « inconnu », et un partage de téléphone revenu ensuite
  aurait reçu le préchargement. L'attente devient une première `ExecCondition`, qui sort en 255 sans réseau, de sorte
  que l'unité échoue et que `Restart=` la relance ; le contrôle de connexion mesurée vient après. Elle a relevé aussi
  qu'un `-Syu` abandonné pouvait être validé par l'installation d'un paquet qui le suivait : toute nouvelle commande
  pacman efface désormais le candidat. Chaque correctif a son test, vu rouge puis vert.
- **À relever.** Le préchargement réussi au premier réveil suivant, au journal de `dunei-precharge`.

*Touché : `systeme/etc/systemd/system/dunei-precharge.service`, `systeme/etc/pacman.d/hooks/dunei-maj-etat.hook`
(nouveau), `systeme/usr/local/lib/dunei/dunei-maj-etat` (nouveau), `config/bin/dunei-maj`, `tokens.toml`,
`dunei_theme/emitters/`, `generated/`, `config/hypr/modules/regles.lua`, `icones/`, `coque/Theme/Theme.qml`,
`coque/Maj/` (nouveau : `maj.js`, `EtatMaj.qml`, `qmldir`, `essai/`), `coque/Barre/Maj.qml` (nouveau),
`coque/Barre/Barre.qml`, `coque/Barre/qmldir`, `coque/Barre/essai/`, tests et `tests/golden/`, fiche et plan
(`docs/superpowers/`), bible, backlog, carnet, notes de direction.*

## 2026-12-17 — Tri et vérification des miroirs (L2-39)

### D378 · Les miroirs triés chaque semaine par reflector, au score et sans mesure de débit

17 décembre 2026 · L2-39 ; voie choisie par JuneI, mise en œuvre confiée à Claude. Solde D75.

- **Le choix de JuneI.** Entre un tri unique à l'installation, un tri hebdomadaire automatique et un tri avant chaque
  préchargement, JuneI a retenu le tri hebdomadaire, et confié le reste à Claude, la feature étant purement technique.
- **L'outil.** `reflector`, outil officiel du dépôt extra, lit l'état des miroirs publié par archlinux.org (environ
  0,5 Mo), fournit un service durci et un minuteur hebdomadaire, et échoue sans toucher la liste quand l'état est
  injoignable ou qu'aucun miroir ne reste. `rate-mirrors`, qui mesure le débit réel, coûterait plusieurs dizaines de Mo
  par passage et n'a pas d'unité systemd ; `rankmirrors` ne vérifie pas la synchronisation. Le tri par débit de
  `reflector` est écarté pour la même raison de coût, et parce qu'une mesure ratée classe un miroir à zéro.
- **Les réglages.** Les pays d'`archinstall` (France, Allemagne, Suisse), HTTPS seul, synchronisation complète et
  datant de moins de douze heures, les vingt plus frais rangés au score d'archlinux.org, dix gardés. Le service reprend
  l'attente du réseau, l'abstention sur connexion mesurée et les relances du préchargement (D377). Ses deux conditions
  tournent hors du bac à sable du paquet (`ExecCondition=+`) : l'épreuve dans ce bac à sable demandait sudo hors
  terminal, et une réponse illisible de NetworkManager vaudrait « non mesurée » sans aucun bruit.
- **Le déploiement.** `make install` exige `reflector`, active `reflector.timer` et, tant que la liste ne porte pas
  l'en-tête de `reflector`, lance un premier tri sans l'attendre : un minuteur hebdomadaire activé pour la première fois
  ne part pas avant la semaine suivante. Une règle pacman supprime le `mirrorlist.pacnew` laissé par une mise à jour de
  `pacman-mirrorlist`, que `dunei-maj` listerait sinon à fusionner pour rien.
- **La relecture finale.** Elle a fait garder ce `.pacnew` tant que la liste n'est pas de `reflector`, car il est alors
  la seule liste fraîche, et vérifier la validité du complément du dépôt et non de celui déjà posé. Elle laisse deux
  points connus : une liste absente ne peut pas être créée par le service du paquet (`ReadWritePaths` exige le
  fichier), et une mise à jour de `reflector` qui changerait sa configuration laisserait un `reflector.conf.pacnew`.
- **Le relevé.** Sur `caladan`, le premier tri a remplacé en une seconde les 89 miroirs alphabétiques par dix miroirs,
  allemands en tête, et une synchronisation passe ensuite sans erreur en cinq secondes. JuneI a validé la recette le
  17 décembre 2026 : en-tête de `reflector`, dix miroirs, minuteur prévu le lundi suivant.

*Touché : `systeme/etc/xdg/reflector/reflector.conf`, `systeme/etc/systemd/system/reflector.service.d/10-dunei.conf`,
`systeme/etc/pacman.d/hooks/dunei-miroirs.hook` (nouveaux), `deploy.py`, `paquets.toml`, tests, fiche et plan
(`docs/superpowers/`), backlog, carnet, notes de direction.*

### D379 · Les applications Qt parlent la langue de DuneI par le thème de plateforme KDE et Breeze

18 décembre 2026 · L2-49 ; périmètre posé par JuneI (« même langue », Dolphin gardant sa disposition), voie
choisie avec lui après essai sur `caladan`. La revue complète, avec Darkly et une nouvelle disposition, est L4-28.

- **Le constat.** Dolphin s'ouvrait en Breeze clair malgré le thème sombre : aucune session ne posait de thème de
  plateforme Qt, et depuis KColorScheme 6.19 `kdeglobals` n'est plus lu hors de la plateforme `kde` (bogue KDE 511326).
- **La voie.** `QT_QPA_PLATFORMTHEME=kde`, fourni par `plasma-integration`, avec le style `breeze`. Les applications
  Qt lisent `~/.config/kdeglobals` (couleurs, polices, style, icônes), le relisent à chaud au signal `notifyChange`
  que le démon de thème émettait déjà (L2-26), et ouvrent les dialogues de fichiers de KDE. `qt6ct` a été écarté par
  l'essai : Dolphin ignorait sa palette, et un schéma imposé ne se rechargeait pas à chaud. Kvantum, un style propre et
  les moteurs de thème tiers sont écartés ; Darkly, de l'AUR seulement, attend L4-28.
- **Le paquet local, exception à D56.** `plasma-integration` dépend de `xdg-desktop-portal-kde`, qui tirerait une
  soixantaine de paquets de Plasma. `dunei-sans-portail-kde`, paquet vide construit par `makepkg` depuis
  `paquets/dunei-sans-portail-kde/PKGBUILD`, fournit ce portail sans rien installer. `paquets.toml` passe au
  format 0.2.0 avec une table `[locaux]` ; `make paquets` construit et pose un paquet local par `pacman -U` avant tout
  `pacman -S`, seulement si sa version installée diffère, et s'arrête si `makepkg` échoue. Validé par JuneI le
  17 décembre 2026.
- **La coque à l'écart.** L'unité `dunei-coque.service` retire la variable (`UnsetEnvironment`) : la coque dessine
  elle-même couleurs, polices et icônes, et le thème KDE n'y ajouterait que du poids et des palettes concurrentes.
- **Ce que la recette a corrigé.** `kdeglobals` donnait la taille en pixels là où Qt attend des points : 13 devient
  9,75 (0,75 point par pixel). Sa ligne de police à dix champs faisait lire à Qt 6 le poids 400 sur l'ancienne échelle
  de Qt 5, et tout le texte de Dolphin passait en gras : elle suit désormais le format à seize champs qu'écrit KDE. Le
  thème d'icônes DuneI hérite de `breeze-dark`, dont les icônes blanches restaient blanches en jour : son `index.theme`
  porte `FollowsColorScheme=true`, et le thème KDE les recolore selon la palette, à chaud.
- **La relecture finale.** Elle a relevé que les applications lancées par la coque, en scope par `uwsm app`, héritaient
  de l'absence de la variable : la coque les lance désormais en service (`UWSM_APP_UNIT_TYPE=service`), qui reçoit
  l'environnement de la session. `kdeglobals` écrit aussi `menuFont`, `toolBarFont` et `smallestReadableFont`, que KDE
  mettait sinon en Noto Sans ; sur une machine neuve, `make paquets` pose `fakeroot` avant `makepkg`, et le `PKGBUILD` se
  passe de `strip` et de `debug`. Restent connus : un `pkgver` entre guillemets ou un `epoch` feraient reconstruire le
  paquet local à chaque passage, sans le réinstaller.
- **Le relevé.** Sur `caladan`, le 18 décembre 2026 : Dolphin aux couleurs de DuneI en nuit et en jour, bascule et
  changement de teinte suivis sans relance, icônes comprises, dialogue « Ouvrir » de KDE, texte de la taille de
  Paramètres, coque sans la variable, Dolphin ouvert depuis le lanceur thématisé lui aussi. Le texte de Dolphin paraît un peu plus épais que celui de la coque, par la
  différence de rendu entre les widgets et Qt Quick. JuneI a validé la recette.
- **Laissé.** `make paquets` refuse `caladan` depuis D314, le dépôt `multilib` y étant activé pour Steam : le paquet
  local a été posé à la main cette fois, et le cas devient un élément du backlog. Les pictogrammes de dossiers restent
  ceux de Breeze (L4-12).

*Touché : `dunei_theme/emitters/kde.py`, `generate_icones.py`, `config/hypr/modules/env.lua`,
`config/systemd/user/dunei-coque.service`, `paquets.py`, `paquets.toml`, `paquets/dunei-sans-portail-kde/PKGBUILD`
(nouveau), `generated/`, tests, fiche et plan (`docs/superpowers/`), backlog, carnet, notes de direction.*

### D380 · Une machine admet ses propres dépôts, et `make paquets` les active

18 décembre 2026 · L2-98 ; JuneI a choisi que `make paquets` active lui-même le dépôt et confié le reste à Claude, la
feature étant purement technique.

- **Le constat.** Depuis D314, `multilib` était activé à la main sur `caladan` pour Steam, et `make paquets` refusait la
  machine dès son premier contrôle : seuls `core` et `extra` étaient admis. Plus rien n'alignait les paquets, et la pose du
  paquet local de L2-49 s'était faite à la main. Retirer le seul contrôle aurait rangé `steam`, `bitwarden` et les `lib32-*`
  en excédent retirable.
- **La déclaration.** La section d'une machine porte désormais une clé facultative `depots`, liste de dépôts admis sur cette
  seule machine, qui ne peut répéter un dépôt commun ; `paquets.toml` passe au format 0.3.0. `caladan` y déclare
  `multilib`, `steam`, `bitwarden`, `lib32-mesa` et `lib32-vulkan-radeon`. D314 laissait `paquets.toml` intact parce que
  l'installation n'était alors qu'une épreuve ; Steam et Bitwarden étant restés, ils sont désormais déclarés.
- **L'activation.** Un dépôt déclaré et absent de `/etc/pacman.conf` y est activé avant tout autre geste : la section que
  pacman livre en commentaire est décommentée à sa place, sinon elle est ajoutée en fin de fichier avec la liste de
  miroirs commune. Le fichier est posé par `sudo install`, puis `sudo pacman -Syu` synchronise et met à jour : un
  `pacman -Sy` seul, suivi d'une installation, ferait une mise à jour partielle, que Arch ne prend pas en charge. Un dépôt
  toujours absent après l'activation arrête tout. `--dry-run` annonce le dépôt sans rien écrire. Si ce `-Syu` est
  interrompu, les bases restent plus neuves que le système : tant que `pacman -Qqu` n'est pas vide, les paquets
  manquants s'installent par `pacman -Syu --needed` et non par `-S`. Une base jamais téléchargée est signalée comme
  telle, et non par des noms « introuvables ». Seuls les dépôts propres à la machine s'activent ; leurs noms doivent
  être distincts, faits de lettres, de chiffres, de `-` et de `_`, et différents de `options`, puisqu'ils s'écrivent
  tels quels dans un fichier de root. Sur le `pacman.conf`
  livré par le paquet `pacman`, l'activation produit exactement les deux lignes décommentées à la main par D314.
- **Le contrôle.** Un dépôt configuré hors des dépôts communs et de ceux de la machine reste refusé, avant toute
  activation. `pacman -Sl` ne lit que les dépôts admis et configurés ; les noms d'une section de machine ne sont vérifiés
  que si tous ses dépôts propres le sont, si bien que la section d'une autre machine, ou celle-ci avant l'activation,
  n'est pas vérifiable. Une machine sans nom d'hôte lisible n'admet que les dépôts communs.
- **Écarté.** Laisser l'activation à la main, consignée au carnet : moins de code, mais une machine réinstallée n'aurait pas
  retrouvé Steam par `make paquets`. Retirer un dépôt devenu inutile reste une opération à la main : `make paquets`
  continue de le refuser et de le dire.
- **Le relevé.** Sur `caladan`, `python3 paquets.py --dry-run` passe de nouveau : rien à installer, `wl-clipboard` et
  `xdg-utils` à marquer explicites, et en excédent libre `7zip`, `arduino-ide-bin`, `azahar`, `azahar-debug`, `nano`, `npm`
  et `qt6ct`, plus 17 orphelins. À la recette, le 18 décembre 2026, `make paquets` a passé, marqué `wl-clipboard` et
  `xdg-utils`, et retiré sur l'accord de JuneI ces 24 paquets avec leurs dépendances, 53 en tout (2,4 Go, `gcc`,
  `clang` et `llvm` compris) ; les outils de DuneI restent, `makepkg` venant du paquet `pacman`. Le plan suivant ne
  propose plus que `graphviz` et `ninja`, libérés par ce retrait. JuneI a validé la recette.

*Touché : `paquets.py`, `paquets.toml`, `tests/test_paquets.py`, backlog, carnet, notes de direction.*

### D381 · Les pastilles de fenêtre vivent dans un encart de la coque, et non dans une barre de titre

18 décembre 2026 · L2-42 ; JuneI a choisi la voie de la coque, la place en haut à gauche, la plaque de verre et la
maquette `l2-42-pastilles-v1.html`.

- **Le besoin.** Sous tuilage, aucune fenêtre tierce ne portait de pastilles : fermer, détacher ou agrandir une fenêtre
  ne passait que par le clavier. JuneI voulait les trois pastilles de DuneI sur chaque fenêtre, à la manière de macOS,
  sans qu'elles mangent le contenu dessous.
- **La voie.** L'encart est un calque Overlay de la coque (`dunei-encart`), posé à la demande d'après la géométrie que
  Hyprland donne au moment du survol, et caché à tout événement de fenêtre ou de bureau. Il ne dépend que de l'IPC
  stable de Hyprland, s'anime par les jetons et ne coûte rien au repos. Son prix : il ne suit pas une fenêtre en
  mouvement, d'où la règle de le cacher dès qu'elle bouge.
- **Écarté.** hyprbars réserve toujours une bande au-dessus du contenu ; un greffon maison doit être recompilé et
  corrigé à chaque version de Hyprland (trois versions de hyprbars en trois semaines). Les décorations en Lua
  (`hl.decoration.register`), fusionnées dans la branche principale de Hyprland le 8 décembre 2026, manquent à 0.57.2,
  et leur boîte d'épaisseur fixe, extérieure à la fenêtre, déborderait d'une gouttière de 8 px : elles seront
  réévaluées à la sortie de 0.58, ligne ajoutée au backlog.
- **L'allure.** Le composant `Pastilles`, réutilisé tel quel : trois disques de 12 px espacés de 8 px, le premier à
  12 px du coin haut gauche de la fenêtre, exactement comme dans Paramètres. Ils sont posés sur une plaque de verre,
  `surfaceRaised` au verre `glass.e3`, rayon `radius.control`, 6 px autour des disques, même matériau que les popovers :
  elle les garde lisibles sur n'importe quel contenu. Le calque est flouté par une règle de calque générée, comme les
  autres calques de verre de la coque. L'encart paraît au ressort `overlay`, en opacité avec une échelle de 0,96 à 1,
  en fondu seul en mouvement réduit.
- **Toujours en couleur.** L'encart ne paraît que sur une intention de JuneI, et le clic agit quelle que soit la
  fenêtre active : il ne prend donc jamais le neutre des fenêtres inactives. En pratique, `follow_mouse` fait déjà de
  la fenêtre visée la fenêtre active dès que le pointeur entre dans sa gouttière, ce que JuneI veut.
- **Les jetons.** `[encart]` de `tokens.toml` porte l'épaisseur des zones (8), la longueur de la bande haute (96) et de
  la bande gauche (48), et la marge de la plaque (6) ; `motion.toml` porte la grâce de 250 ms avant l'effacement, qui
  laisse passer le pointeur de la zone à la plaque.

*Touché : `coque/Fenetres/` (nouveau module), `coque/shell.qml`, `tokens.toml`, `motion.toml`, `generated/`, bible
(annexe E), tests `test_fenetres`, `test_quickshell_emitter`, `test_motion_generate`, `test_hyprland_entry`.*

### D382 · L'encart se révèle par la gouttière, et les flottantes ont leur propre bande

18 décembre 2026 · L2-42 ; JuneI a choisi la gouttière, et une zone propre pour les flottantes.

- **Le problème.** Une révélation au survol de la fenêtre elle-même aurait caché le contenu sous l'encart au moment
  même où l'on veut y accéder. La gouttière, elle, n'a pas d'usage : l'essai du 18 décembre 2026 a montré qu'un calque
  Background, sans masque, en reçoit le survol (697 positions relevées) sans jamais prendre le clavier.
- **Les tuiles.** La zone de révélation est la part de gouttière qui borde le coin haut gauche : une bande de 8 px sur
  96 px au-dessus du bord haut, une bande de 8 px sur 48 px à gauche du bord gauche. Le calque du fond, `dunei-fond`,
  perd son masque vide et rapporte le survol en coordonnées d'écran ; il reste sans dépendance au module des fenêtres,
  `shell.qml` reliant ses signaux à l'état.
- **Les flottantes et les fenêtres agrandies.** Elles n'ont pas de gouttière à elles : un calque Top, `dunei-zones`,
  pose une fine bande en L de 8 px à l'extérieur de leur coin haut gauche, par un masque d'entrée qui ne couvre que ces
  bandes. C'est le seul endroit où quelques pixels d'une fenêtre voisine deviennent inaccessibles au pointeur ; la zone
  n'existe donc que pour les fenêtres du bureau affiché, et une zone recouverte par une fenêtre du calque plus récente
  est retirée, pour qu'une fenêtre d'arrière-plan ne pose pas sa zone sur celle de devant. Les fenêtres agrandies y
  sont passées à la recette : Hyprland donne alors le pointeur à la fenêtre agrandie jusque dans les gouttières, et le
  calque du fond ne reçoit plus rien, alors qu'un calque Top le reçoit encore.
- **Les exclusions.** Pas d'encart sur les fenêtres de la coque (classe `org.quickshell`), qui portent leurs propres
  pastilles, ni en plein écran vrai, ni sur l'accueil : aucune zone n'est posée sur un bureau spécial, et l'encart se
  cache à son entrée, à la demande de JuneI.
- **La géométrie.** Aucun événement de Hyprland ne signale un redimensionnement ni un réagencement des tuiles, et
  `lastIpcObject` n'est à jour qu'après `refreshToplevels()`. La coque relit donc les fenêtres et les écrans à chaque
  entrée dans une zone et aux événements de fenêtre et de bureau, sans jamais sonder. La cible est posée tout de suite
  sur la géométrie connue, puis corrigée par la relecture : un essai a montré que `refreshToplevels()` ne signale rien
  quand rien n'a changé, et attendre sa réponse aurait laissé l'encart vide. Le prix : après un redimensionnement au
  clavier, l'encart peut paraître un instant à une place périmée.
- **La disparition.** L'encart s'efface quand le pointeur quitte la zone et la plaque, après la grâce de 250 ms. Il se
  cache aussitôt, sans fondu, au déplacement, à la bascule flottante, au plein écran, à la fermeture, au changement de
  bureau et à l'entrée de l'accueil. L'ouverture d'une fenêtre et le changement de fenêtre active relisent la géométrie
  sans cacher : `follow_mouse` donne le focus à l'entrée dans la gouttière et éteindrait l'encart à son apparition.
  Rien n'est retiré pendant un glisser à `SUPER` : Hyprland n'émet rien et tient le pointeur.
- **La relecture finale.** Elle a fait corriger deux défauts. `refreshMonitors` signale chaque écran même inchangé : chaque relecture recréait les zones des flottantes, Qt renvoyait un survol au délégué neuf sous le pointeur, qui relançait une relecture, en boucle tant que le pointeur restait dans la bande. Une géométrie identique n'est donc plus réaffectée, et seule une entrée nouvelle dans une zone demande une relecture. Ensuite, un délégué de zone détruit sous le pointeur ne rapportait pas la sortie, si bien que la zone périmée l'emportait sur le fond et que l'encart restait sur l'ancienne fenêtre : il la rapporte désormais lui-même. Les points mineurs sont reportés à L2-100.

*Touché : `coque/Fenetres/`, `coque/Fond/Fond.qml`, `coque/shell.qml`, bible (annexe E), tests `test_fenetres`,
`test_fond`.*

### D383 · L'orange bascule entre flottante et tuile, le vert agrandit

18 décembre 2026 · L2-42 ; JuneI a demandé l'orange en bascule fenêtrée/tuilée et le vert au comportement du
clavier.

- **Le rouge** ferme la fenêtre visée. Dans Paramètres, il garde `fermer()` : la fenêtre se détruit elle-même (D80), une
  fermeture par le compositeur n'étant pas équivalente. La commande de fermeture du compositeur ne sert qu'à l'encart,
  pour les fenêtres tierces.
- **L'orange** n'a plus de sens de « réduire » sous tuilage : Hyprland n'annonce pas la capacité de réduction. Il
  bascule la fenêtre entre flottante et tuilée (`hl.dsp.window.float`, `action = "toggle"`). Son glyphe dit l'état : une
  tuile montre « détacher », un coin de cadre d'où sort une flèche ; une flottante montre « tuiler », un cadre partagé
  en deux. Les tracés de la maquette sont la référence.
- **Le vert** agrandit la fenêtre comme `SUPER + M` (`hl.dsp.window.fullscreen`, `mode = "maximized"`), et non en plein
  écran vrai : JuneI a demandé le même comportement qu'au clavier, et le clavier n'a que l'agrandissement. Une
  fenêtre agrandie garde ses marges ; l'encart s'y révèle donc encore, et la ramener à sa tuile se fait à la souris.
- **Une seule source.** Les trois commandes, et la normalisation des adresses, vivent dans
  `coque/Composants/commandes.js`, que `PastillesFenetre` (Paramètres) et l'état de l'encart partagent ; ce qui
  rejoint L2-90. Chaque commande vise la fenêtre par son adresse, jamais la fenêtre active. Les deux bascules relisent
  les fenêtres ensuite, pour que le glyphe suive l'état.

*Touché : `coque/Composants/commandes.js`, `Pastilles.qml`, `PastillesFenetre.qml`, planche des composants, bible
(annexe E), tests `test_coque_composants`.*

### D384 · Firefox et les applications GTK perdent leurs boutons de fenêtre

18 décembre 2026 · L2-42 ; JuneI a choisi « plus de croix ».

- **Le constat.** Firefox et les applications GTK dessinent leur propre barre, avec leurs boutons ; sans capacité de
  réduction annoncée, elles n'en montrent que deux. Repeindre ces boutons en pastilles n'aurait donné que le rouge et
  le vert, et deux comportements selon l'application.
- **La décision.** Leurs boutons sont retirés, et l'encart sert partout : un seul geste, trois pastilles. `deploy.py`
  pose `gtk-decoration-layout=:` dans les `settings.ini` de GTK 3 et 4 qu'il écrit déjà, et règle par `gsettings`
  `org.gnome.desktop.wm.preferences button-layout` à `:`, lu par Firefox et par les applications sous portail.
  L'épreuve sur Firefox et zenity, validée par JuneI, a suffi : le repli prévu par `browser.tabs.inTitlebar` n'a
  pas servi.

*Touché : `deploy.py`, `tests/test_deploy.py`, carnet.*

### D385 · L'encart ne répond qu'à ce qui touche sa fenêtre, et les bandes s'effacent sous ce qui les couvre

18 décembre 2026 · L2-100, suites de la relecture finale de L2-42 (D382) ; JuneI a choisi de découper les bandes
plutôt que de les retirer, et confié le reste à Claude, la feature étant purement technique.

- **Les bandes découpées.** Une flottante plus récente qui couvre une partie de la bande haute ou gauche d'une plus
  ancienne, sans en couvrir le coin, laissait cette bande entière sur le calque Top, au-dessus d'elle : sur quelques
  pixels, le pointeur allait à la bande et non à la fenêtre de devant. `zones.js` retranche désormais de chaque bande
  les rectangles des fenêtres du calque plus récentes du même bureau (`soustraire`, `zonesLibres`). La partie libre
  garde son rôle ; la retirer entière aurait rendu l'encart de la fenêtre de derrière inaccessible pour rien.
- **Les événements filtrés.** Chaque événement de Hyprland cachait l'encart affiché, même le déplacement d'une autre
  fenêtre ou un changement de bureau sur l'autre écran. `zones.js` (`cache`) ne le cache plus que pour la fermeture,
  le déplacement ou la bascule flottante de la fenêtre visée (adresse comparée sans « 0x », que les événements
  omettent), pour un plein écran de la fenêtre active sur son bureau (l'événement ne nomme pas sa fenêtre : la coque
  tient l'adresse active par `activewindowv2`), et pour l'accueil ouvert ou fermé sur son écran. `workspacev2` ne nomme
  pas son écran : la relecture qui le suit rend la fenêtre visée inéligible si son bureau n'est plus affiché, et
  l'encart se cache alors ; il reste en place si le changement a eu lieu sur l'autre écran.
- **Le plein écran vrai.** Éprouvé dans un Hyprland imbriqué : sous un plein écran vrai, une zone posée sur un calque
  Top ne reçoit plus aucun survol, alors qu'elle le reçoit au même endroit sans plein écran. Les bandes des flottantes
  cachées ne volaient donc rien ; elles sont écartées quand même, tout le bureau devenant inéligible, pour que les
  zones ne décrivent jamais des fenêtres invisibles ni ne dépendent de cet ordre de Hyprland.
- **Le repli neutre.** `EtatFenetres.qml` recopiait les valeurs de `tokens.toml` et de `motion.toml` en repli. Tant que
  le thème n'est pas chargé, les jetons valent désormais `null` : aucune zone n'est posée, aucune cible calculée, et
  le délai de grâce vaut zéro.

*Touché : `coque/Fenetres/zones.js`, `EtatFenetres.qml`, `CalqueZones.qml`, `CalqueEncart.qml`, la coque d'essai,
`tests/test_fenetres.py`, backlog, notes de direction.*

### D386 · La bascule jour/nuit se fait par une onde à crête, après la fin des rechargements

18 décembre 2026 · L2-86. Forme choisie par JuneI sur une maquette animée tournant sur deux vraies captures de son
écran (`vague-v1`, puis `vague-v2` au rendu réel) ; moment du départ et règle de courbe tranchés par JuneI.

- **Le principe.** À l'appui sur le glyphe jour/nuit de la barre, ou sur « Thème jour » et « Thème nuit » du lanceur,
  chaque écran est figé par une capture (`ScreencopyView`) dans un calque Overlay ; le thème bascule dessous ; une onde
  partie du glyphe efface ensuite l'image figée et révèle l'écran, applications comprises, déjà passé à l'autre moment.
  Aucun rice relevé ne fait cela : caelestia et DankMaterialShell n'animent que le fond d'écran, Android et macOS ne
  font qu'un fondu.
- **La forme.** Onde circulaire depuis le glyphe, à crête gaussienne qui soulève l'image figée et porte une frange à
  l'accent du thème d'arrivée, en 1 000 ms sur la courbe `cubic-bezier(.54, 0, .34, .99)` de swww, départ lent et
  arrivée amortie. Le cercle simple et le terminateur planétaire ont été écartés au profit de l'onde, la forme la plus
  proche du mot « vague ».
- **Le rendu réel.** Le calque est au-dessus de l'écran : il peut déformer l'image figée, pas l'écran révélé. Derrière
  le front, l'écran paraît net, sous la frange ; seule l'ancienne image se soulève. JuneI a validé ce rendu
  (maquette v2) avant le code.
- **Le départ attend la fin.** L'onde ne part qu'une fois `applique.json` réécrit par le service de thème avec le
  moment visé, plus une marge de redessin de 150 ms, avec un plafond de 2 s. Un délai fixe court aurait laissé une
  application en retard changer de couleur derrière la crête, ce que la vague doit cacher. Le service ne change pas :
  il écrivait déjà `applique.json` après ses rechargements.
- **Le chargement s'anime.** À la recette, JuneI a trouvé que la seconde d'attente, écran immobile, faisait croire
  à un défaut. Sur la maquette `vague-v3`, il a retenu la crête qui respire : dès l'appui, la crête se forme en anneau
  de 34 px autour du glyphe et respire entre 50 % et 100 % de son éclat (période 1,1 s), sans rien révéler ; l'onde
  part ensuite de ce rayon. L'onde qui s'amorce aussitôt, bornée au coin de la barre, a été écartée : elle révélait un
  coin d'écran peut-être pas encore rechargé.
- **Une courbe à durée fixe, réservée à `spectacle`.** Tout le mouvement de DuneI est fait de ressorts ; JuneI a
  préféré ajouter une règle plutôt qu'approcher l'onde par un ressort, qui démarre vite et aurait changé le mouvement
  jugé sur la maquette. La table `[vague]` de `motion.toml` porte la durée et la courbe ; `generate_motion.py` refuse
  une courbe linéaire et toute courbe à durée fixe hors de `spectacle`.

*Touché : `motion.toml`, `dunei_motion/`, `coque/Vague/`, `coque/Barre/JourNuit.qml`, `coque/Lanceur/commandes.json`,
`config/bin/dunei-capture`, `config/hypr/modules/regles.lua`, `Makefile`, `deploy.py`, `.githooks/pre-commit`, bible
chapitres 2 et 6, fiche et plan de L2-86.*

### D387 · Les règles de conduite de la vague, tranchées par Claude

18 décembre 2026 · L2-86. Décisions prises par Claude dans la fiche, à vérifier par JuneI à la recette.

- **Saisie.** De l'appui au repos, le calque prend toute la surface et le clavier en exclusivité : aucun clic ni
  aucune frappe ne tombe, à l'aveugle, sur une application cachée sous l'image figée. Le carré du glyphe jour/nuit
  reste au pointeur ; Échap termine la vague d'un coup.
- **Appuis.** Pendant le gel et l'attente, un nouvel appui est ignoré. Pendant l'onde, il l'interrompt (bible : toute
  animation est interruptible) : l'écran est figé tel qu'il est, onde comprise, puis la bascule inverse repart. Deux
  emplacements d'image alternent, pour que l'image montrée reste en place jusqu'à l'arrivée de la nouvelle.
- **Mouvement réduit.** Pas d'onde : l'image figée s'efface par le fondu réduit de 100 ms, après le même signal.
- **Plein écran.** Un écran dont le bureau affiché porte une fenêtre en plein écran vrai n'a pas de vague, comme
  l'encart des pastilles (L2-100) ; il bascule sans calque.
- **Captures.** `dunei-capture` termine la vague avant toute capture, écran entier, zone ou fenêtre.
- **Calque permanent.** Posé transparent comme celui de la capture, sans animation de Hyprland (règle `dunei-vague`,
  `no_anim`) : la coque reste à 0 % de processeur au repos ; pendant une vague, environ 14 % d'un cœur sur 3 s.
- **Mesures.** Le service écrit `applique.json` environ 800 ms après l'appui ; le terminal a fini de changer de
  couleur bien avant. Firefox, lui, ne se redessine qu'environ 0,9 s après ce signal : il suit le réglage
  `color-scheme` par le portail, sans signal de fin propre (mesure sur caladan, barre d'outils relevée par grim).
  La marge, d'abord de 150 ms, passe donc à 1 100 ms à la recette : JuneI préfère une attente animée plus longue à un
  Firefox qui bascule d'un coup derrière l'onde, le changement de moment étant rare. L'attente d'un écran stable est
  écartée : une vidéo ou une animation ne le laisse jamais stable. L'onde part environ 2 s après l'appui.
- **Plusieurs écrans.** Chaque écran part de son propre glyphe, toutes les vagues ensemble ; l'origine est relevée à
  chaque gel, la rangée de la barre pouvant s'être déplacée.
- **Famille et teinte** restent hors de la vague : elles glissent par ressort (D268).
- **Suites de la relecture finale.** Le gel a son plafond (`gel_ms`, 500 ms) : un écran attendu qui ne fournit pas
  son image ne retient plus la saisie, la bascule part avec les écrans prêts. La liste des écrans attendus est figée
  à l'appui. Seul un `applique.json` réécrit depuis la bascule vaut signal : un fichier resté au moment visé par un
  tour précédent faisait partir l'onde trop tôt. Pendant une interruption, l'image neuve n'est montrée qu'à la
  bascule, sans double crête. `dunei-capture` laisse 50 ms à la coque quand il a terminé une vague en cours.

*Touché : `coque/Vague/`, `config/bin/dunei-capture`, `config/hypr/modules/regles.lua`, `tests/test_vague.py`.*

### D388 · Un composant créé pour un Variants est gardé par une propriété

18 décembre 2026 · recette de L1-09 avec écran externe. À la réouverture du capot, puis au réveil avec l'écran externe
branché, Quickshell a planté dans `Variants::updateVariants`, sur `QQmlEngine::contextForObject` d'un délégué détruit.
La vague, le halo du pointeur et la capture créent leur calque par écran depuis un composant de `Qt.createComponent`,
tenu par une seule variable locale : `Variants` ne le possède pas, et le ramasse-miettes de JavaScript finit par le
détruire. Le prochain écran ajouté, interne rallumé ou externe revenu, fait alors planter la coque, qui redémarre.

- **Décision.** Le composant est aussi gardé par une propriété `composant` du porteur, comme un minuteur l'est déjà
  dans un `Overlay` ; un essai de la coque refuse tout délégué posé depuis une variable sans propriété qui le garde.
- **Preuve.** Dans un Hyprland imbriqué, deux coques minimales, après un passage forcé du ramasse-miettes et l'ajout
  d'une sortie sans tête : celle qui ne garde que la variable plante, celle qui garde la propriété survit et crée ses
  deux instances.
- **Raison.** Le défaut est entré avec le halo (L2-36, 14 décembre 2026) ; aucune recette n'avait branché d'écran
  depuis. La symbolisation de la trace s'est faite avec le paquet de débogage que `make paquets` construit à côté de
  Quickshell.

*Touché : `coque/Pointeur/FenetrePointeur.qml`, `coque/Vague/FenetreVague.qml`, `coque/Capture/FenetreCapture.qml`,
`tests/test_coque_qml.py`.*

### D389 · Le bureau demandé vient sur l'écran sous le pointeur, par l'échange natif de Hyprland

18 décembre 2026 · L2-101. À la recette de L1-09 avec écran externe, `SUPER + 1` tapé sur l'écran externe envoyait
JuneI sur l'écran interne, qui passait au bureau 1. Le contrôle suit le pointeur, sans écran principal : `SUPER + n`,
`SUPER` + molette, le clic et la molette sur les points de la presqu'île passent désormais `on_current_monitor` à
`hl.dsp.focus`. Le bureau vient sur l'écran courant ; s'il est affiché par l'autre écran, les deux échangent leurs
bureaux. `SUPER + Maj + n` ne change pas.

- **Voies écartées.** Des bureaux propres à chaque écran (greffons `split-monitor-workspaces`, `hyprsplit`) : JuneI
  veut une seule rangée partagée. Le même bureau sur deux écrans par la recopie de Hyprland (`mirror`), d'abord
  demandé : éprouvé sur un Hyprland imbriqué, l'écran copié sort de la disposition, le pointeur et le clavier ne
  l'atteignent plus, et l'activer bascule le bureau de la source ; l'échange couvre le besoin.
- **Capot fermé.** L'écran externe affiche aussitôt le bureau que montrait l'écran interne : Hyprland y range les
  bureaux de l'écran interne, mais derrière celui qu'il affiche, et les fenêtres semblaient rester sur l'écran éteint.
  JuneI a d'abord demandé de retirer cette reprise, la transition lui paraissant laide ; le retrait n'avait en fait
  pas été appliqué, la laideur venait du plantage de la coque (D388), et, l'essai refait sans plantage, il la garde. À
  la réouverture, les deux écrans peuvent se retrouver échangés, ce qu'il accepte.
- **Suite.** L'agencement des écrans, L3-10, est avancé au lot 2 (L2-102) : DuneI ira sur une machine à deux écrans.

*Touché : `config/hypr/modules/clavier.lua`, `config/hypr/modules/couvercle.lua`, `coque/Presquile/bureaux.js`,
`tests/test_hyprland_clavier.py`, `tests/test_hyprland_couvercle.py`, `tests/test_presquile.py`, fiche et plan de L2-101.*

### D390 · L'agencement des écrans se règle dans Paramètres et s'enregistre par ensemble d'écrans

19 décembre 2026 · L2-102. Hyprland rangeait tout écran inconnu à droite du précédent, quelle que soit sa place sur le
bureau. La page Écran des Paramètres montre désormais les écrans sur un plan où on les fait glisser, et règle pour
chacun l'allumage, la résolution, la fréquence, l'échelle et la rotation.

- **Moteur propre à DuneI.** JuneI a choisi un module Lua de Hyprland (`modules/agencement.lua`) qui lit un fichier
  d'état écrit par la coque, plutôt qu'un outil tiers : `hyprctl keyword` est refusé sous la configuration en Lua, et une
  seule fonction émet les règles au démarrage comme à chaud.
- **Par ensemble d'écrans.** Les positions sont retenues pour chaque combinaison d'écrans branchés, désignés par leur
  description, et par leur port pour deux écrans identiques. Un ensemble jamais réglé garde les règles du dépôt.
- **Fichier de données.** `~/.local/state/dunei/ecrans.lua` est lu dans un environnement vide, où rien ne s'exécute ; un
  fichier illisible ou une entrée malformée est ignoré, avec une ligne au journal, sans arrêter le chargement.

*Touché : `config/hypr/modules/agencement.lua`, `config/hypr/modules/couvercle.lua`, `config/hypr/hyprland.lua`,
`coque/Ecrans/`, `coque/Luminosite/`, `coque/Parametres/Registre.qml`, `tokens.toml`, tests.*

### D391 · Un réglage d'écran s'essaie quinze secondes, sous un minuteur extérieur à la coque

19 décembre 2026 · L2-102. Un mode que l'écran refuse laisse un écran noir. Déplacer un écran s'applique et s'enregistre
aussitôt ; tout autre réglage ouvre le dialogue « Garder ce réglage ? » et revient de lui-même au bout de 15 s.

- **Minuteur de systemd.** Il est armé avant l'application et recharge Hyprland même si la coque est tombée. Sa précision
  est imposée (`AccuracySec=100ms`) : par défaut, systemd s'accorde jusqu'à une minute, 22 s relevées pour 5 demandées.
- **La coque rétablit aussi.** À zéro, elle recharge elle-même : aucun réglage non confirmé ne survit au dialogue.
- **Capot fermé.** L'écran interne compte à sa place enregistrée, sans quoi les autres écrans seraient posés sur lui à la
  réouverture. L'extinction par le capot ne s'écrit jamais.
- **Dialogue modal.** Premier emploi du composant de la bible : centré, anneau de décompte en haut, voile sur la fenêtre
  seule ; un clic sur le voile ne ferme pas, Entrée confirme, Échap rétablit.
- **Recette** (19 décembre 2026). JuneI a validé à l'écran, TERRA branché. La coque tuée pendant l'essai et le
  redémarrage de Hyprland n'ont pas été joués avec lui : ils sont couverts par les tests et par la mesure du minuteur.

*Touché : `coque/Ecrans/EtatEcrans.qml`, `coque/Composants/DialogueModal.qml`, `coque/Ecrans/AnneauDecompte.qml`.*

### D392 · Une barre Onglets pose ses segments elle-même, jamais par un Repeater

19 décembre 2026 · L2-102. Dans la fenêtre Paramètres, construite de façon asynchrone, un Repeater range les segments à
l'envers : « Éteint » réglait « Haut » au rétroéclairage du clavier, en service depuis L2-29, et aucun segment ne
paraissait coché. `Onglets.poser` et `Onglets.cocher` les créent et les cochent dans l'ordre, et un test refuse tout
Repeater dans une barre Onglets, le défaut n'apparaissant que dans la vraie fenêtre.

*Touché : `coque/Composants/Onglets.qml`, `coque/Luminosite/PageEcran.qml`, `tests/test_outils.py`.*

### D393 · Une retouche à la main du fichier des écrans n'est jamais perdue en silence

19 décembre 2026 · L2-103, suites de la relecture de L2-102.

- **Fichier d'état.** La coque lit moins de Lua que Hyprland : un commentaire lui suffit pour ne plus reconnaître le
  fichier, qu'elle remplaçait alors par un neuf. Elle copie maintenant ce texte en `ecrans.lua.copie` avant d'écrire ; si
  la copie échoue, elle n'écrit pas et Hyprland recharge l'agencement enregistré. Une seule copie est gardée, la dernière.
- **Relecture avant l'écriture.** Les tests ont montré un défaut voisin : une retouche lisible, faite après la dernière
  lecture de la coque, était perdue aussi. Le fichier est donc relu au moment d'écrire.
- **Descriptions emboîtées.** Hyprland compare `desc:` par préfixe : la règle d'un écran dont la description commence celle
  d'un autre valait pour les deux. Cet écran est visé par son port tant que l'autre est branché ; sa clé ne change pas.

*Touché : `coque/Ecrans/EtatEcrans.qml`, `coque/Ecrans/ecrans.js`, `config/hypr/modules/agencement.lua`.*

### D394 · Le calcul du lanceur lit `log` comme le logarithme décimal et comprend davantage de français

19 décembre 2026 · L2-84, décision de Claude, validée par JuneI à la recette.

- **`log`.** qalc y voit le logarithme népérien ; en français et sur une calculatrice, c'est le décimal. `ln` reste le népérien.
- **Vocabulaire.** Chevaux (le cheval métrique, 735,5 W ; « hp » reste l'anglais), « kwh », million et milliard, « carrée », « au
  carré », « au cube », dollars américains, fractions mêlées (« 1 5/8 in »), accents décomposés.
- **Fonctions.** « sqrt 9 » et « sin 30 ° » se passent de parenthèses quand la suite ne laisse aucun doute ; « sin 2 pi » et
  « sqrt 1/4 » restent muets. Une saisie peut commencer par une fonction connue. Un arc se convertit en degrés (« atan(1) en ° »).
- **Longueur.** Au-delà de 300 caractères, rien n'est analysé : un texte collé ralentissait la frappe.

*Touché : `coque/Lanceur/calcul.js`, `coque/Lanceur/unites.js`, `tests/test_lanceur.py`.*

### D395 · Un geste commencé pendant le fondu du précédent le tient pour acquis ; les appareils internes ont un nom court

19 décembre 2026 · L2-79 et L2-96, décisions de Claude, validées par JuneI à la recette.

- **Sélecteur de fenêtres.** La scène abandonne l'action en attente quand elle est rouverte (D204). Pour `SUPER + Tab`, la fenêtre
  choisie au geste précédent était perdue : elle passe maintenant en tête de la liste, comme si elle était déjà active, et Échap
  l'amène. La règle de D204 ne change pas pour les autres scènes.
- **Noms d'appareils.** PipeWire donne le nom de la puce (« Ryzen HD Audio Controller Speaker »). Un appareil interne nommé par son
  rôle devient « Haut-parleurs », « Casque », « Écran HDMI 1 », « Micro numérique » ou « Micro du casque ». Bluetooth et USB gardent
  leur nom.
- **Clé des flux.** PipeWire réemploie les identifiants : la liste des applications suit `object.serial`.
- **Wi-Fi.** Une seule rangée n'est plus jamais cachée derrière « Afficher… », comme à la page Son (D365) ; le popover garde cinq lignes strictes.

*Touché : `coque/Selecteur/`, `coque/Audio/audio.js`, `coque/Audio/EtatFlux.qml`, `coque/Reseau/nmcli.js`, tests.*

### D396 · Le lot 2 se ferme avant d'ouvrir le lot 3, après un tri de ses vingt lignes restantes

19 décembre 2026. Choix de JuneI, sur un tri proposé par Claude.

- **À faire avant l'étiquette `lot2`.** Nettoyage technique, puis L2-70, L2-52, L2-43, L2-72 et la recette de sortie.
- **Sortis du lot.** Vers le lot 3 : L2-51, L2-64, L2-71, L2-93. Après la 1.0 : L2-92, L2-94, L2-95. En veille : L2-99 et L2-90 (a).
- **Sans objet.** L2-75 et L2-76 : la plaque d'accent qu'elles corrigeaient est grise depuis L2-32.
- **Tests instables.** Ils ont été rejoués sous une charge forcée avant d'être corrigés : cinq des sept ne se reproduisaient plus.
  Les deux autres ont été traités à la cause, sans allonger d'attente fixe.

*Touché : backlog, notes de direction, carnet, `tests/`, coques d'essai de la barre, du Bluetooth et du sélecteur.*

### D397 · La croix d'une carte efface la notification pour de bon

19 décembre 2026 · L2-70, choix de JuneI. Depuis D189, un clic sur une carte ouvre l'application ; s'en débarrasser demandait
d'attendre son échéance, que le survol suspend.

- **Le geste.** Au survol, une croix prend en fondu la place de l'heure, en haut à droite. Grise, elle passe à l'accent sous le
  pointeur seul (D333). Sa zone sensible déborde le glyphe de 4 px de chaque côté, au panneau aussi.
- **Effacée, pas rangée.** La notification ne passe pas au panneau, même si l'échéance l'y aurait gardée : c'est le sens de la croix
  du panneau, et une même croix ne doit pas en avoir deux. Pour la garder, il suffit de laisser partir la carte.
- **Un seul composant.** `CroixEcart` sert la carte et la ligne du panneau. Les cartes restent hors du clavier (D334).

*Touché : `coque/Notifications/` (`CroixEcart`, `Carte`, `LigneAttente`, `CorpsNotification`, `Pile`), essais, tests, bible.*

### D398 · La nuit choisie est retenue pendant le jour

19 décembre 2026 · L2-52. Passer de la nuit thématisée au jour faisait oublier la famille : `dunei-theme` écrivait dans
`theme.json` le couple déjà replié sur la dominante (D102), et le retour à la nuit donnait la nuit neutre.

- **Décision.** `theme.json` garde la famille voulue, même quand le moment ne l'offre pas, et chaque lecteur la replie :
  `dunei-theme` à l'affichage, `Theme.qml` (`famille`, à côté de la nouvelle `familleVoulue`), le service de thème et
  `dunei-verrou`. Le bouton de la barre, la page et le terminal rendent donc toujours la nuit choisie. D102 est révisée sur ce
  seul point.
- **`dunei-verrou`.** Sa lecture abrégée retombait sur le thème par défaut, donc sur la nuit, pour un couple retiré. Le cas devenait
  courant : le rideau aurait été sombre en plein jour. Il replie maintenant comme les autres.
- **Écarté.** Une clé de plus dans `theme.json` (deux valeurs à tenir d'accord) et une mémoire dans la coque (le terminal aurait
  continué d'oublier).

*Touché : `config/bin/dunei-theme`, `config/hypr/scripts/dunei-verrou`, `coque/Theme/Theme.qml`, tests.*

### D399 · Une page « Apparence » remplace le popover du thème, et les pages d'un groupe ont des teintes voisines

19 décembre 2026 · L2-52, choix de JuneI sur maquette.

- **Pas de popover.** JuneI n'en veut plus. Le bouton jour/nuit de la barre garde sa bascule en un clic, et la luminosité reste
  dans la page « Écran » ; D296, qui l'annonçait dans ce popover, est révisée.
- **La page.** Groupe « Système », après Écran : le thème, le fond d'écran et le mouvement réduit. Le thème se choisit par deux
  vignettes, Jour et Nuit, et un interrupteur « Nuit thématisée », préféré à trois vignettes. Le choix du moment joue la vague, depuis
  le bouton de la barre. Le choix de la teinte attend le panneau de thème (L4-11).
- **Teintes voisines.** Règle de JuneI, suivie jusqu'ici sans être écrite : les pages d'un même groupe ont des teintes voisines sur
  le cercle. Elle s'ajoute à D362. Apparence reçoit une septième teinte, à −90° de l'accent, à 30° de celle d'Écran : Système se lit
  de l'orange au mauve, Réseau du jaune au cyan. Une icône neutre et l'orange partagé avec Notifications sont écartés.
- **Taille de l'image.** `dunei-fond` l'écrit dans `bureau.json`. Un fond posé avant ce changement n'affiche pas la sienne jusqu'au
  prochain choix.

*Touché : `coque/Apparence/`, `coque/Parametres/Registre.qml`, `config/bin/dunei-fond`, `tokens.toml`, `icones/`, bible, tests.*

## 2026-12-20 — Le thème de curseurs (L2-43)

### D400 · Le curseur est celui de Bibata Modern, attente de macOS comprise dans son anneau, et il suit le moment

20 décembre 2026 · L2-43, choix de JuneI sur maquette, validé à l'écran. Aucun thème de curseurs n'était réglé : le pointeur
était l'Adwaita par défaut, en images matricielles floues à l'échelle 1,25, sans garantie que GTK, Qt, XWayland et Firefox montrent
le même.

- **Repérage.** Bibata Modern (défaut de Linux Mint, retenu par les rices end-4 et ML4W), Apple (`apple_cursor`), Phinger,
  Capitaine, Breeze et Adwaita, comparés sur les maquettes `.superpowers/preview/curseurs-v1.html` puis `curseurs-v2.html`.
- **Dessin.** Bibata Modern pour toutes les formes, sauf l'attente, empruntée à macOS.
- **Le curseur suit le moment.** Le jour, Bibata Classic (flèche noire liserée de blanc) ; la nuit, Bibata Ice (flèche blanche
  liserée de noir).
- **Attente, variante B.** La roue de macOS est tenue dans l'anneau de Bibata, aux couleurs du moment. L'attente bloquante (`wait`)
  est la roue seule dans l'anneau ; l'attente en cours (`left_ptr_watch`, `progress`) est la flèche réduite de Bibata accompagnée de
  la petite roue cerclée. La roue de macOS a déjà la présence de celle de Bibata (écart de 4 %) : elle n'est que ramenée au disque
  intérieur de l'anneau.
- **Taille.** 24, la taille courante.
- **Limite acceptée.** Au changement de moment, les clients XWayland déjà ouverts gardent l'ancien curseur jusqu'à leur relance.
- **Hors périmètre.** Un dessin de curseur propre à DuneI, les curseurs de texte de la coque (L2-73) et le comportement du pointeur.

*Touché : `curseurs/curseurs.toml`, conception et plan du 20 décembre 2026, bible.*

### D401 · DuneI fabrique ses curseurs depuis les sources, sous un nom stable, et les change au passage de la vague

20 décembre 2026 · L2-43, validé à l'écran par JuneI.

- **Fabrication par DuneI.** Aucun paquet de thème tiers. Les sources de Bibata 2.0.7 et d'`apple_cursor` 2.0.1 (GPL-3.0) sont
  épinglées par leur somme sha256 et téléchargées à la main par `make sources-curseurs` (`curseurs.py`) dans `curseurs/sources/`.
  `make curseurs` (`generate_curseurs.py`, compris dans `make generes`, `make install` et le crochet pre-commit) écrit
  `generated/curseurs/` : l'état de travail hyprcursor, les SVG recolorés et l'attente composée, animée en 40 images à 20 ms.
  `make install` compile `~/.local/share/icons/DuneI-Curseurs-Jour` et `-Nuit` (`hyprcursor-util` pour le format vectoriel ;
  `rsvg-convert` puis `xcursorgen` pour XCursor aux tailles 24, 30, 36, 48 et 60), seulement si l'empreinte du thème a changé.
  Paquets ajoutés : `hyprcursor`, `librsvg`, `xorg-xcursorgen`.
- **Nom stable.** Le lien `~/.local/share/icons/DuneI-Curseurs` désigne le thème du moment. Le fragment uwsm
  `config/uwsm/env.d/dunei-curseurs` le nomme dans `XCURSOR_THEME` et `HYPRCURSOR_THEME`, à la taille 24 ; les `settings.ini` de
  GTK aussi. Toute application lancée après une bascule trouve le thème du nouveau moment sans le connaître.
- **GSettings posé par le démon.** Le démon de thème repointe le lien d'un bloc ; hors vague, il lance
  `hyprctl setcursor <nom réel> 24` et pose lui-même `cursor-theme` au nom réel dans GSettings. Hyprland 0.57 ne l'y recopie pas,
  malgré `cursor:sync_gsettings_theme` et contrairement à sa documentation : écart relevé sur `caladan`.
- **Au passage de la vague.** JuneI a jugé « moche » le curseur qui changeait sous l'image figée, avant l'onde. Avec la vague
  (L2-86), `EtatVague` écrit le témoin `~/.local/state/dunei/curseur-vague` (le moment visé) avant de lancer `dunei-theme` ; tant
  que ce témoin a moins de 10 secondes, le démon ne change que le lien. Au départ de l'onde, la coque lit le pointeur et les écrans
  (`hyprctl cursorpos`, `hyprctl monitors`), calcule l'instant où le front passe sous le pointeur (`vague.js`, `delaiCurseur`) et
  lance alors `dunei-theme-appliquer --curseur <moment>`. Échap ou une capture le montrent aussitôt ; une interruption l'annule ;
  sous mouvement réduit, il change à mi-fondu.
- **Écarts relevés en recette.** `hyprcursor-util` s'interrompt (SIGABRT) si son dossier de sortie n'existe pas : il est créé
  d'avance. `grim -c` ne capture pas le pointeur sur `caladan` (curseur matériel) : la recette visuelle repose sur l'œil de JuneI.

*Touché : `curseurs/`, `generate_curseurs.py`, `curseurs.py`, `Makefile`, `deploy.py`, `.githooks/pre-commit`, `paquets.toml`, `config/uwsm/env.d/dunei-curseurs`,
`dunei_theme/appliquer/curseur.py`, `coque/Vague/` (`EtatVague`, `vague.js`), carnet, backlog, bible, tests.*

## 2026-12-21 — Le sélecteur d'émojis (L2-72)

### D402 · Le sélecteur d'émojis est un module de la presqu'île, qui montre d'abord les habituels et ne fait que copier

21 décembre 2026 · L2-72, choix de JuneI sur les maquettes `emojis-v1` et `emojis-v2`.

- **Des récents d'abord, une recherche pour le reste.** JuneI se sert « 90 % du temps des mêmes » émojis : la bande s'ouvre sur
  eux, sans rien taper, et le champ de recherche sert aux autres.
- **Un classement fréquent et récent.** JuneI avait d'abord parlé d'un qLRU ; présenté avec un score qui monte à chaque usage et
  s'érode avec le temps, il a choisi ce dernier. Chaque copie ajoute un point, le poids vaut le nombre d'usages multiplié par
  0,5 puissance l'âge en demi-vies de 14 jours, comme dans le lanceur. La rangée des récents montre les seize premiers poids
  non nuls.
- **La copie seule.** Choisir un émoji le copie dans le presse-papiers par `wl-copy` ; JuneI colle lui-même. L'insertion
  directe par frappe simulée et le collage simulé par Hyprland ont été présentés et écartés. Qu'un émoji prenne une place de
  l'historique du presse-papiers (L2-31) ne le gêne pas.
- **La presqu'île s'étend en bande compacte (variante D).** Écartées : une fenêtre centrée façon lanceur, une encoche du bord
  gauche façon presse-papiers, un popover sous la presqu'île, et une presqu'île qui descend en panneau de 420 px, qui aurait
  relevé en permanence la hauteur de la surface de toutes les presqu'îles (D132).
- **SUPER + `XF86Favorites` et SUPER + `F12`.** La touche F12 de `caladan` porte une étoile et émet seule `XF86Favorites`
  (code 164, relevé par `wev`) ; F12 n'est émise qu'avec Fn. Les deux combinaisons ouvrent le sélecteur.
- **L'agrandissement seul marque le curseur** (1,15, sans plaque) : la plaque neutre se voyait à peine sur le verre du jour.
- **Un délai d'abandon de 10 s**, relancé par toute touche, tout mouvement de souris et tout coup de molette : les 2 s de la
  galerie étaient trop courtes pour parcourir la bande ou chercher un mot.
- **Muet en plein écran**, comme la galerie : la presqu'île y est cachée, et y faire marcher le sélecteur demanderait une autre
  surface.

Raison : un confort, mais qui engage une surface de plus dans la coque ; la presqu'île la porte déjà pour la galerie, avec ses
règles de verre, de mouvement et de focus, et le module se règle sur elle plutôt que d'inventer une fenêtre de plus.

*Touché : `coque/Emojis/`, `tokens.toml` (table `[emojis]`), `config/hypr/donnees/raccourcis.lua`, conception et plan du 21 décembre 2026, bible, carnet, backlog.*

### D403 · Les données viennent d'emojibase-data 18.0.0, épinglées et générées, et la normalisation est celle du lanceur

21 décembre 2026 · L2-72, repérage puis conception.

- **Source.** Le paquet npm `emojibase-data` 18.0.0 (MIT, dérivé d'Unicode et de CLDR) en français. Le plan retient `fr/data.json`
  plutôt que `fr/compact.json` : le fichier compact ne porte pas la version d'émoji de chaque entrée, que le filtre exige, alors
  que `data.json` (796 Ko) porte tout ce que le compact porte, plus `version`. `fr/messages.json` donne les noms des groupes.
- **Filtre à la génération.** Seuls les émojis de version 18.0 ou antérieure sont gardés : c'est la version que dessine la police
  Noto Color Emoji installée, vérifiée par `fc-query` ; un test compare les points de code générés à sa couverture. Sans
  teintes ni composants : 1 923 émojis.
- **Sur le modèle des curseurs (D401).** `emojis/emojis.toml` épingle l'URL et la somme sha256 de chaque source ;
  `make sources-emojis` (`emojis.py`), manuelle, les télécharge dans `emojis/sources/`, versionné ; `make emojis`
  (`generate_emojis.py`), comprise dans `make generes` et `make install` et vérifiée par le crochet de pré-validation, écrit
  sans réseau `generated/emojis.json`, que `make install` copie dans le dossier de configuration de DuneI. L'installation n'a
  jamais besoin du réseau.
- **Normalisation commune.** NFD ne sépare pas « œ » ni « æ » (117 occurrences dans les données) : sans traitement, « coeur »
  ne trouverait pas « cœur ». La forme de recherche passe en minuscules, remplace `œ` et `æ` par `oe` et `ae`, l'espace fine
  insécable U+202F (336 occurrences) et l'espace insécable par une espace, l'apostrophe typographique `’` (141) par `'`, puis
  retire les diacritiques. La saisie reçoit la même règle, et un test jumeau garantit que le générateur Python et le JavaScript
  de la coque restent d'accord.
- **Effet sur le lanceur.** `normaliser` du lanceur est désormais cette fonction partagée (`coque/Composants/usage.js`) : il
  replie aussi les ligatures, et traite les minuscules avant la décomposition. Le surlignage le supporte (une lettre « œ » compte
  pour deux lettres normalisées) et aucun test du lanceur n'a changé.

Écartées : les fichiers d'Unicode et de CLDR pris directement (trois fichiers à joindre pour les mêmes mots-clés ; c'est le repli,
qui ne toucherait que le générateur), le paquet Arch `unicode-emoji` (aucun texte français), les listes anglaises écrites à la
main des rices.

*Touché : `emojis/`, `emojis.py`, `generate_emojis.py`, `Makefile`, `deploy.py`, `.githooks/pre-commit`, `coque/Composants/usage.js`, `coque/Lanceur/lanceur.js`, tests.*

### D404 · La recherche classe les noms avant les mots-clés, l'usage départage

21 décembre 2026 · L2-72, arbitrage de Claude en cours de construction.

La recherche reprenait d'abord les paliers de `score` du lanceur en abaissant seulement d'un cran les mots-clés. La relecture a
montré un défaut : un mot-clé exact valait un nom qui commence par la saisie, et « cœur » mêlait au même rang des émojis très
différents. Chaque texte reçoit un palier : 5 s'il égale exactement la saisie (le palier du nom exact, absent du lanceur), puis les
paliers de `scoreNormalise` (4 début, 3 début de mot, 2 contenu, 1 lettres dans l'ordre). Le rang d'un émoji vaut
`max(2 × palier du nom, 2 × palier du meilleur mot-clé − 3)`, soit l'échelle : nom exact 10, début du nom 8, mot-clé exact 7, début
de mot du nom 6, début de mot-clé 5, nom contenant la saisie 4, début de mot d'un mot-clé 3, lettres dans l'ordre du nom 2,
mot-clé contenant la saisie 1. Un nom passe donc toujours devant un mot-clé de même nature, et un mot-clé exact ne rejoint jamais
un début de nom. À rang égal, le poids d'usage départage, puis l'ordre du catalogue.

Raison : la fiche veut les noms avant les mots-clés. Le palier du nom exact manquait aux paliers du lanceur ; il a été ajouté, au
prix d'un ordre des résultats à revoir à la recette. Une conséquence acceptée : pour « coeur », les vingt-quatre émojis dont le nom
commence par « cœur » passent avant ❤️ « cœur rouge », qui n'arrive qu'onzième parmi eux à l'ordre du catalogue, tant que l'usage
ne l'a pas fait monter. Le critère du plan, ❤️ parmi les dix premiers, relevait du plan et non de la fiche : il est abandonné.

*Touché : `coque/Emojis/emojis.js`, `tests/test_emojis.py`.*

### D405 · L'ouvreuse de module est généralisée, et la galerie en hérite

21 décembre 2026 · L2-72, écart voulu par la règle de modularité.

`Galerie/Ouvreuse.qml` portait seule les responsabilités d'un module au clavier : inscription auprès des presqu'îles, demande à
l'arbitre, exclusivité avec les popovers (D108), prise du clavier par `HyprlandFocusGrab`, plein écran, délai d'abandon. En écrire
une copie pour les émojis aurait doublé la partie la plus fragile de la coque. `coque/Presquile/OuvreuseModule.qml` la porte
désormais, avec pour paramètres `cle`, `module` et `priorite` (4, celle de la galerie) et un signal `ouverture` pour la
préparation propre à chaque module ; elle n'a pas d'IPC, chaque héritière déclare la sienne. La galerie n'en garde que ce qui
la concerne (fonds, aperçu, application du fond), les émojis leur `OuvreuseEmojis`.

- **Un seul changement de module.** Remplacer la galerie par le sélecteur, ou l'inverse, passe par l'exclusivité des surfaces :
  la presqu'île ne change de module qu'une fois, sans repasser par les bureaux. Un test avec un module factice, puis avec le
  vrai, le vérifie.
- **`AnnonceurAlerte` attend les deux.** Une alerte de batterie se tait tant que la galerie ou le sélecteur est ouvert : la
  coque lui passe les deux modules, de façon symétrique.

*Touché : `coque/Presquile/OuvreuseModule.qml`, `coque/Galerie/Ouvreuse.qml`, `coque/Emojis/OuvreuseEmojis.qml`, `coque/shell.qml`, `AnnonceurAlerte`, tests.*

### D406 · La bande est une fenêtre glissante de délégués réemployés, et un seul curseur la mène

21 décembre 2026 · L2-72, écart à la fiche décidé par Claude.

- **Pas de `ListView`.** La fiche prévoyait une vue à délégués recyclés. La bande est un `Repeater` d'un nombre fixe
  d'emplacements (environ vingt : la largeur divisée par le pas, plus deux), dont chacun affiche l'élément qu'il porte et se place
  à `x = élément × pas − ressort`. L'élément `e` est porté par l'emplacement `e mod N` : il garde son délégué pendant le glissement,
  et l'agrandi ne saute pas d'un délégué à l'autre. Le recyclage voulu est conservé, sans `contentX` qu'une vue reprendrait d'elle-même
  (leçon de L2-60).
- **Un seul curseur (D197).** La molette ne fait pas défiler la bande sous un curseur immobile : elle déplace le curseur lui-même,
  que la bande suit, comme aux flèches. Le survol ne déplace le curseur que sur un vrai mouvement du pointeur ; sans cette règle, le
  clignotement du curseur de texte relançait le délai d'abandon, et la bande qui glissait sous un pointeur immobile volait le
  curseur du clavier.
- **La police des émojis est un jeton**, `type.emoji` (« Noto Color Emoji »), hors de `[type.installed]` : c'est déjà le nom
  fontconfig, aucun alias à produire.
- **« Copié » replie le module en largeur et en hauteur.** La presqu'île suit les dimensions implicites du module monté : le
  module se resserre sur « c Copié ✓ » (28 px de haut, comme la maquette), puis, après la tenue de 800 ms, la presqu'île se
  rétracte. La réserve de surface ne change pas.

*Touché : `coque/Emojis/Emojis.qml`, `coque/Emojis/emojis.js`, `coque/Composants/Champ.qml` (couleur du curseur de texte), `coque/Galerie/galerie.js` (cran de molette partagé), `tokens.toml`, tests.*

## 2026-12-21 — Avant la recette de sortie du lot 2 (L2-104, L2-45)

### D407 · L'échéance de hyprlock est lue une seule fois par tour de garde

21 décembre 2026 · L2-104, choix de JuneI de le corriger avant l'étiquette `lot2`.

`test_sans_onlocklocked_relais_a_l_echeance` échouait environ une fois sur quarante. Sous une charge forcée sur tous les
cœurs, l'échec revenait trois fois sur trente, et la trace montrait toujours le même chemin : hyprlock tué par `kill -KILL`
(« verrou non pris »), puis la session rendue à la coque, au lieu du relais attendu par `kill -TERM`. Dans un tour de garde
sous hyprlock, l'échéance de 2,5 s était lue deux fois : par `relayer`, après sa sonde de la coque, qui peut prendre 0,2 s,
puis par la condition du kill, quelques instants plus tard. Quand l'échéance tombait entre ces deux lectures, `relayer` ne
la voyait pas encore et laissait passer une coque qui tient, et le kill la voyait déjà.

- **Une seule lecture par tour.** L'heure est comparée à l'échéance au début du tour, dans `echu`, que le relais et le kill
  lisent tous deux. Une coque qui tient à l'échéance reçoit toujours le relais ; le kill ne frappe que si elle ne tient pas.
- **Le test n'est pas touché.** Il décrivait le bon comportement ; c'est le script qui avait tort.
- **Preuve.** Après la correction : soixante passages sur soixante sous la même charge, et les soixante-huit tests du
  verrou passent.

*Touché : `config/hypr/scripts/dunei-verrou`, backlog (L2-104).*

### D408 · Les reliquats de l'élévation partent en entier au lot 4

21 décembre 2026 · L2-45, choix de JuneI. Claude proposait de juger les points visibles à la recette de sortie du lot 2
et de reporter le reste.

JuneI reporte la ligne entière au lot 4, l'accord visuel, où la bible devient opposable partout : liserés qui ne suivent
pas l'arc des coins, ombre de la presqu'île non évidée sous le verre du jour, dettes de tests, de robustesse et de forme.
Rien n'en est jugé à la recette de sortie du lot 2.

*Touché : backlog (L2-45).*

### D409 · Le bouton marche ne met plus en veille, nulle part

22 décembre 2026 · L2-105, demande de JuneI avant la recette de sortie du lot 2. Remplace D99, D106 et D120, et la part de
D44 qui touche le bouton.

La machine s'endormait encore sans qu'il l'ait voulu. Sur `caladan`, le lecteur d'empreinte est logé dans le bouton marche :
poser le doigt pour déverrouiller peut l'enfoncer. Le journal du 22 décembre le montre deux fois. À 14 h 02, capot tout juste
ouvert, deux appuis en 0,22 s sont lus comme un double appui et rendorment la machine ; à 14 h 55, alors que l'empreinte
échoue en boucle, cinq appuis se suivent et les deux derniers, à 0,25 s, la rendorment encore. Aucune fenêtre de temps ne
sépare ces appuis d'un geste voulu.

- **Ignoré partout.** `HandlePowerKey=ignore` dans logind ; la touche n'est plus liée dans Hyprland.
- **Retirés** : le script et le service `dunei-bouton-marche`, la garde `dunei-garde-reveil.service`, leurs tests.
- **Restent** : la veille par le capot, par l'inactivité sur batterie (900 s) et par le menu ; l'appui qui réveille la machine
  et l'appui long, arrêt forcé, qui appartiennent au micrologiciel.

*Touché : `logind.conf.d/10-dunei.conf`, `raccourcis.lua`, `session.toml`, carnet, backlog (L1-09, L2-105).*

### D410 · À l'ouverture de session, un écran nu tient le verrou jusqu'à la coque

22 décembre 2026 · L2-105, demande de JuneI.

La coque met environ quatre secondes à se charger au démarrage, et hyprlock garde la session en attendant : JuneI voyait
donc l'écran de secours, avec sa propre horloge, puis le vrai. Attendre la coque sans verrou est exclu, la session étant déjà
ouverte derrière.

- **Un fond seul.** Le premier hyprlock de l'ouverture lit `hyprlock-ouverture.conf` : le fond `surface-base`, sans horloge ni
  date. Le mot de passe reste possible, le champ paraissant à la première touche.
- **Le lecteur est laissé à la coque.** hyprlock le réclamait le premier : à quatre des six derniers démarrages, la première
  lecture de la coque était refusée (« Device was already claimed »).
- **Le secours complet reste derrière.** Si la coque n'a pas pris le verrou en 12 s, il remplace l'écran nu derrière le rideau.
- **La coque n'est plus relancée pour rien.** À deux démarrages sur six, le lanceur l'avait crue supplantée et relancée, soit
  trois secondes de plus. Il exigeait de l'avoir vue sans verrou, or elle est muette pendant qu'elle charge. Une horloge
  murale qui n'a pas reculé entre l'appel et `onLockLocked` apporte désormais la même preuve. Limite acceptée : une horloge
  avancée puis reculée dans ces quelques secondes tromperait la comparaison.

*Touché : `dunei-verrou`, `hyprlock-ouverture.conf`, `deploy.py`, carnet, bible (verrouillage), backlog (L2-105).*

### D411 · fprintd est arrêté à chaque réveil

22 décembre 2026 · L2-105, demande de JuneI.

Après une veille, l'empreinte échouait souvent jusqu'au mot de passe. Quand la machine s'endort pendant que la coque attend un
doigt, fprintd annonce « Cannot run while suspended », ne parvient pas à rendre le lecteur, et refuse ensuite chaque lecture ;
le 22 décembre, onze de suite à 14 h 55. Un fprintd neuf, une fois l'ancien arrêté de lui-même, lisait de nouveau.

`dunei-empreinte-reveil.service`, tiré par `sleep.target`, arrête donc fprintd à la sortie de veille. La coque relance sa
lecture une seconde plus tard, et D-Bus démarre un fprintd neuf. Faire abandonner la lecture par la coque avant la veille a été
écarté : l'ordre d'arrivée du signal entre elle et fprintd n'est pas garanti.

*Touché : `systeme/etc/systemd/system/`, carnet, backlog (L2-105).*

### D412 · L'heure est relue chaque seconde, et le glyphe du doigt refusé passe à 56 px

22 décembre 2026 · L2-105, demandes de JuneI.

- **L'heure.** `SystemClock`, à la minute, arme un minuteur jusqu'à la minute suivante, et ce minuteur ne compte pas le temps
  de veille : au réveil, l'heure d'avant restait affichée jusqu'à une minute, dans la barre comme sur le verrou. À la seconde,
  le retard ne dépasse plus une seconde, quelle qu'en soit la cause. Le texte ne change toujours qu'à la minute, et les mots
  de la date ne sont plus recréés à chaque relecture.
- **Le glyphe.** Il empruntait la taille d'un glyphe de médaillon, 18 px, illisible sous une horloge de 700 px. Il a son jeton,
  `verrou.empreinte`, à 56 px.

*Touché : `Horloge.qml`, `Contenu.qml`, `tokens.toml`, bible (verrouillage), backlog (L2-105).*

### D413 · Le projet dit « JuneI », et ses commits portent l'adresse anonyme de GitHub

22 décembre 2026 · demande de JuneI.

Le dépôt est public, et JuneI ne veut pas y lire son prénom. « JuneI » le remplace partout : documents, commentaires, essais,
instructions et mémoire de l'atelier. Seules les données d'émojis gardent un mot-clé homonyme, qui désigne une fête. Les
commits des deux dépôts sont désormais signés de l'adresse `users.noreply.github.com` du compte, par un réglage propre à chaque
dépôt, pour ne pas toucher aux autres projets de la machine ; ce réglage est à reposer après un nouveau clonage.

L'historique git déjà publié et les anciennes descriptions de PR ne sont pas modifiés par cette décision.

*Touché : tout le dépôt, l'atelier, la configuration git locale.*

### D414 · `claude` est joignable avant `make install`, et se connecte après le redémarrage

24 décembre 2026 · recette de sortie du lot 2, accord de JuneI.

Dans la machine virtuelle neuve, la phase 2 du carnet ne passait pas telle qu'écrite : l'installateur de Claude Code pose
`claude` dans `~/.local/bin`, absent du `PATH` jusqu'à la connexion suivante. `make install` ne posait donc aucun plugin, et
l'étape `claude`, placée avant le redémarrage, ne trouvait pas la commande.

- **Une ligne `export PATH` suit l'installateur.** Éprouvée sur place : les plugins se posent et `claude` répond. Chercher
  `claude` hors du `PATH` dans `atelier.py` a été écarté : cela n'aurait pas réparé l'étape suivante.
- **`claude` passe après le redémarrage**, dans un terminal de la session. La connexion demande d'ouvrir une longue adresse :
  Firefox s'en charge en session, alors qu'en console il faudrait la recopier à la main.

*Touché : carnet (phase 2).*

### D415 · Les essais du réseau qui lisent une vraie carte Wi-Fi sont sautés sans elle

24 décembre 2026 · recette de sortie du lot 2.

Dans la machine virtuelle, 28 essais de `ReseauParametresTest` échouaient : la coque lit les cartes et les réseaux visibles
par `Quickshell.Networking`, que le `nmcli` factice ne simule pas. La preuve : avec une carte simulée par le module
`mac80211_hwsim`, il n'en restait que quatre, ceux du bouton « Actualiser », posé sur l'en-tête « Autres réseaux ».

La classe exige donc une carte Wi-Fi, et ces quatre essais au moins un réseau visible ; sinon ils sont sautés, avec leur
motif. De même, l'essai de la barre qui refuse tout avertissement ignore celui de Quickshell sur l'absence de `org.bluez`, sans
contrôleur Bluetooth. Sur `caladan`, les 46 essais tournent toujours. Simuler NetworkManager en entier a été écarté : trop lourd pour ce gain.

*Touché : `tests/test_reseau.py`, `tests/test_barre.py`, carnet (phase 2, contrôle de Quickshell après une montée de Qt).*

### D416 · L'invite de la puce a changé avec systemd 263

24 décembre 2026 · recette de sortie du lot 2.

La puce demandait « Please enter LUKS2 token PIN » ; sous systemd 263, elle demande « Please enter TPM2 PIN », texte que le
carnet présentait comme un refus. `make chiffrement` interrogeait aussi sur l'ancienne invite, et l'on aurait répondu « non »
à tort. Les deux citent désormais les deux textes, et la question ne porte plus que sur « un PIN ».

Le secours a été rejoué en entier dans la machine virtuelle, puce bloquée : la même invite revient sans message, et celle de
la clé de secours n'arrive qu'au cinquième refus. La clé ouvre alors le disque. Le carnet décrit ce chemin.

*Touché : `chiffrement.py`, `tests/test_chiffrement.py`, carnet (chiffrement).*

### D417 · L'écart des horloges du verrou se mesure au centième de seconde

25 décembre 2026 · recette de sortie du lot 2, défaut de D410.

À l'ouverture de la machine virtuelle, la coque a été relancée comme « supplantée » alors que l'horloge n'avait pas bougé :
l'accueil est venu trois secondes plus tard. `dunei-verrou` prouve l'absence de recul en comparant l'heure murale à
`/proc/uptime`, qu'il tronquait à la seconde : l'écart variait seul de 971 ms, pour 100 ms de tolérance. Selon l'instant du
démarrage, la garde voyait donc un recul qui n'existait pas. Les centièmes sont désormais comptés, et l'écart ne varie plus
que de 10 ms. Élargir la tolérance à une seconde a été écarté : un vrai petit recul serait passé.

*Touché : `config/hypr/scripts/dunei-verrou`, `tests/test_dunei_verrou.py`.*

### D418 · Quickshell se recompile depuis son commit, non depuis son archive

25 décembre 2026 · recette de sortie du lot 2.

La recompilation de Quickshell s'est arrêtée sur une somme de contrôle fausse, alors qu'elle passait la veille. L'archive
servie par le site amont a changé : seul le nom du dossier racine diffère, ses 587 fichiers sont identiques à ceux de
l'archive vérifiée le 3 décembre. La procédure prend désormais le code au commit `4f508be`, celui de l'étiquette `v0.3.2`,
dont le contenu a été comparé de la même façon : l'identifiant fige le contenu, quelle que soit la façon de l'emballer.

*Touché : carnet (tokens de la coque, Quickshell après une montée de Qt).*

### D419 · La surface du verrou reprend elle-même le clavier au retour d'une console

25 décembre 2026 · L2-106, recette de sortie du lot 2.

- **Défaut.** Session verrouillée par la coque, un aller-retour vers une console (`Ctrl + Alt + F3`, puis
  `Ctrl + Alt + F1`) laissait le verrou sourd : plus aucune touche, donc plus de mot de passe. `hyprlock` seul n'a pas ce
  défaut. Le secours était de relancer `dunei-coque` depuis la console.
- **Cause.** Elle est dans Qt 6.12.1. En partant, le clavier disparaît du poste et Qt retire le focus à la fenêtre, sans
  oublier quelle surface l'avait. Au retour, Hyprland rend le clavier à la même surface et lui envoie les touches (relevé
  dans la trace Wayland), mais Qt, croyant que rien n'a changé, ne rend pas le focus : la fenêtre reçoit les touches sans
  élément actif pour les prendre.
- **Décision.** L'élément clavier de `Surface.qml` redemande le focus au tour de boucle suivant chaque perte. Une surface
  à laquelle le compositeur n'envoie aucune touche n'en reçoit pas davantage : la sûreté du verrou ne change pas.
- **Écarté.** Relancer la coque au retour de console : le verrou passerait un temps à `hyprlock`, pour un défaut d'une
  ligne. Corriger Qt : le paquet serait à refaire à chaque mise à jour.
- **Preuve.** En machine virtuelle, où le défaut se reproduisait à chaque essai : retour après 62 secondes, puis deux
  allers-retours sous un même verrou ; les touches s'affichent, l'heure est à jour et le mot de passe ouvre la session.
- **Limite.** D'après le code de Qt, toute fenêtre Qt qui tenait le clavier au départ peut être touchée ; hors du verrou,
  donner le clavier à une autre fenêtre puis revenir suffit. Rien n'est ajouté pour ces cas.

*Touché : `coque/Verrou/Surface.qml`, `tests/test_verrou.py`, carnet, backlog, notes de direction.*

### D420 · Lot 2 clos : l'usage quotidien vaut recette sur `caladan`

25 décembre 2026 · recette de sortie du lot 2.

- **Décision.** JuneI valide en entier la moitié de la recette qui se passe sur `caladan`, sans la rejouer ligne à ligne, et
  l'étiquette `lot2` est posée.
- **Raison.** Chaque fonction a déjà été éprouvée à sa livraison, et JuneI utilise la coque au quotidien : refaire la liste
  n'apprendrait rien. L'installation, elle, ne sert pas tous les jours ; elle a été rejouée depuis zéro en machine virtuelle.
- **Périmètre.** Trois points avaient été signalés à JuneI comme sans validation claire : le verrou au retour d'une console
  sur `caladan` (D419), le clic sur la notification d'un vrai courriel (D182), et la veille avec l'écran externe. JuneI les
  valide avec le reste ; aucun relevé n'en a été fait ce jour-là. Les autres réserves du carnet sont reconduites.
- **Pour les lots suivants.** La recette de sortie ne reprend que ce qui n'a pas été validé à sa livraison.

*Touché : carnet, backlog, notes de direction.*

### D421 · Le choix de partage d'écran s'écrit dans la coque

26 décembre 2026 · L3-02, partage d'écran.

- **Décision.** Le portail de Hyprland lance `dunei-partage` (`custom_picker_binary`), qui transmet la demande à la coque
  par une prise Unix ; JuneI choisit une fenêtre, un écran ou une zone sur des vignettes posées sur le voile, comme
  `SUPER + Tab`. Si la coque ne répond pas en deux secondes, la fenêtre d'origine du portail s'ouvre.
- **Raison.** La fenêtre d'origine désigne les fenêtres par leur seul titre et n'a rien de la bible. JuneI a préféré cette
  voie au simple réglage de cette fenêtre, et les vignettes sur le voile à une île, trop petite pour distinguer deux
  terminaux.
- **Un doute vaut un refus.** Coque qui tombe, écran débranché, fenêtre fermée, session verrouillée, demande
  d'autorisation ouverte ou seconde demande : rien n'est partagé. Le portail attend sans délai de garde, donc une réponse
  part toujours. Rien ne se valide avant 400 ms de silence depuis l'affichage (`delays.gardeFrappe`), pour qu'une frappe
  destinée à l'application ne partage rien.
- **Écarté.** « Se souvenir de ce choix », retiré par JuneI : une application reprendrait un partage sans redemander.
- **Périmètre.** Un partage déjà accordé continue sous le verrou. Le partage d'un bureau entier n'est pas proposé.
- **Coût.** Le format de réponse est à suivre au fil des versions du portail ; `coque/outils/partage-banc.sh` l'éprouve.

*Touché : `config/bin/dunei-partage`, `config/hypr/xdph.conf`, `coque/Partage/`, `coque/Capture/`, `deploy.py`, bible, carnet.*

### D422 · Le voile du choix de partage est flouté

26 décembre 2026 · L3-02, validé à l'écran le 27 décembre 2026.

- **Décision.** Pour le calque `dunei-attention-partage` seul, le compositeur floute aussi le fond sous le voile
  (`glass.voile_flou` et `glass.ignore_alpha_voile`).
- **Raison.** Le titre et les onglets y sont posés à nu ; sur un terminal, ils se confondaient avec son texte.
- **Périmètre.** Exception à la règle du voile net (D192) : `SUPER + Tab` et les autres scènes ne changent pas.

*Touché : `tokens.toml`, `dunei_theme/emitters/hyprland.py`, bible.*

### D423 · Le témoin de partage lit PipeWire

26 décembre 2026 · L3-02, témoin de la barre.

- **Décision.** Une icône de la barre paraît pour chaque partage que le portail publie dans PipeWire ; son popover l'arrête
  en supprimant ce nœud (`pw-cli destroy`).
- **Raison.** Le nœud existe quel que soit le sélecteur qui a accordé le partage, repli compris. L'événement `screencast`
  de Hyprland se déclenche aussi pour une simple capture : il allumerait le témoin à tort.
- **Preuve.** JuneI a validé l'arrêt par la barre depuis Firefox le 27 décembre 2026.
- **Limite.** Le portail ne dit pas quelle application partage ; un partage que la coque n'a pas choisi elle-même, ou que
  l'application ouvre plus de cinq secondes après le choix, s'appelle « Écran partagé ».

*Touché : `coque/Barre/`, `coque/Partage/`, bible, carnet.*

### D424 · Une zone se trace dès le clic, et le pointeur se voit

27 décembre 2026 · L3-02, retouches de la recette.

- **Décision.** Un clic sur l'onglet « Zone » ouvre aussitôt le tracé ; au clavier, Tab montre l'onglet et Entrée trace. Le
  pointeur est incrusté dans l'image partagée quand l'application ne précise rien (`cursor_mode = 2`).
- **Raison.** L'onglet demandait un second clic sur une ligne de texte : JuneI traçait directement, ce qui tombait sur le
  voile et refusait le partage sans rien dire. Quant au pointeur, Firefox n'indique aucun mode au portail, dont la valeur
  par défaut le cache.
- **Périmètre.** Une application qui demande un pointeur caché l'obtient toujours.

*Touché : `coque/Partage/CadrePartage.qml`, `config/hypr/xdph.conf`, `tests/`, fiche, bible, carnet.*

### D425 · Fichiers et apparence restent au portail GTK

27 décembre 2026 · L3-01, L3-03 et L3-04.

- **Décision.** `xdg-desktop-portal-gtk` garde le choix de fichiers et l'apparence ; aucun sélecteur de fichiers propre à
  DuneI n'est écrit.
- **Raison.** Le portail de KDE n'est pas prévu pour tourner hors de Plasma, et D379 l'écarte déjà. Le clair et le sombre
  sont servis depuis L2-26.
- **Preuve.** Le 27 décembre 2026, `OpenFile` ouvre la fenêtre du portail GTK et `Close` la referme ; `color-scheme` répond.
- **Limite.** L'accent n'est toujours pas servi aux applications en bac à sable (« Requested setting not found »), limite
  reconduite de D265.

*Touché : carnet, backlog, notes de direction.*

### D426 · Firefox suit DuneI par le thème du système et deux feuilles de couleurs système

27 décembre 2026 · L3-20, voie 1 choisie par JuneI.

- **Décision.** Firefox reste le navigateur. Son cadre prend les couleurs du thème GTK de DuneI (`browser.theme.native-theme`), et
  deux courtes feuilles de style règlent ce que ce thème laisse de côté. Elles n'emploient que des noms de couleurs système,
  jamais une valeur : le moment et la teinte suivent donc en direct, sans relancer Firefox.
- **Raison.** Rien ne reliait Firefox à DuneI : « c'est pas lié, c'est le problème principal » (JuneI).
- **Écartées.** Une extension de thème, qui demande une signature par un compte Mozilla et un programme relais ; elle reste le
  repli. Une feuille de style complète en valeurs générées, qui obligerait à relancer Firefox à chaque changement.
- **Limite.** Une mise à jour de Firefox peut renommer une variable. Le cadre garderait alors les couleurs du thème GTK ; seules les
  retouches seraient perdues.

*Touché : `config/firefox/`, `deploy.py`, bible, carnet.*

### D427 · Une politique de Firefox porte les réglages et les extensions

27 décembre 2026 · L3-20.

- **Décision.** `/etc/firefox/policies/policies.json`, posé par DuneI, active le thème du système et les feuilles de style. Il installe
  uBlock Origin, BetterTTV, Return YouTube Dislike et Fonts Ninja, que JuneI peut désactiver (`normal_installed`).
- **Raison.** « Toutes les extensions sont à installer » (JuneI) : une machine neuve les retrouve sans rien choisir. Une politique
  ne touche pas au profil, qui contient des données privées.
- **Écartées.** Pywalfox et Firefox Color : elles recolorent Firefox et passeraient devant DuneI.
- **Conséquence.** Firefox affiche « Votre navigateur est géré par votre organisation » dans ses paramètres.

*Touché : `systeme/etc/firefox/policies/policies.json`, carnet.*

### D428 · La fenêtre privée suit le moment

27 décembre 2026 · L3-20, constaté à l'essai.

- **Décision.** `browser.theme.dark-private-windows` passe à faux. La page d'accueil privée garde son violet, qui la distingue.
- **Raison.** Firefox force sinon le sombre dans ces fenêtres. Le jour, il n'a pas de thème DuneI sombre à lire et retombe sur le gris
  d'adw-gtk3 (`#36363a`), étranger au système.

*Touché : `systeme/etc/firefox/policies/policies.json`, `config/firefox/userContent.css`, carnet.*

### D429 · La visioconférence passe par Firefox

27 décembre 2026 · L3-21, choix validé par JuneI.

- **Décision.** Firefox est le client de visioconférence de DuneI, avec Google Meet ouvert depuis Google Agenda. Aucune
  application dédiée n'est installée.
- **Raison.** JuneI y tient déjà ses appels professionnels : « Jamais eu de problèmes ». Cet usage vaut recette, comme à la
  clôture du lot 2 (D420).
- **Écartées.** Une application dédiée ou un second navigateur : un paquet de plus à suivre, étranger aux couleurs de DuneI, pour
  un problème qui n'existe pas. Une fenêtre Meet séparée, qui n'apporterait rien de plus que l'onglet.
- **Limite.** Si un interlocuteur impose un autre service, sa version web s'essaie d'abord dans Firefox. La bascule d'un casque
  Bluetooth en mode appel n'a pas été éprouvée ici ; elle reste rattachée à L3-05.

*Touché : carnet, backlog, notes de direction.*

### D430 · La messagerie passe par Firefox

27 décembre 2026 · L3-22, choix validé par JuneI.

- **Décision.** Firefox est le client de messagerie de DuneI. Aucune application dédiée n'est installée.
- **Raison.** JuneI ne voit pas en quoi une application serait plus pratique que Firefox, qui sert déjà à lire ses messages. Cet usage vaut
  recette, comme pour la visioconférence (D429).
- **Écartée.** Une application dédiée : un paquet de plus à suivre, des couleurs à accorder et des comptes à reconnecter sur une
  machine neuve, sans gain à l'usage.
- **Limite.** Un service web ne prévient d'un message que si Firefox tourne et que ce service a le droit d'envoyer des
  notifications. Si des messages venaient à être manqués, la question se rouvrirait.

*Touché : carnet, backlog, notes de direction.*

### D431 · Une PR sans code ne passe plus par la vérification GitHub

27 décembre 2026 · demande de JuneI, amende D77.

- **Décision.** Une PR qui ne touche que des fichiers `.md` ne lance plus `make check` sur GitHub. La tâche `controle` reste exigée
  par la règle de `main` et passe au vert en moins d'une minute environ, le temps de préparer son conteneur.
- **Raison.** « Ça n'a juste aucun sens » (JuneI) : la clôture de L3-22, quatre documents, a attendu plus de dix minutes des tests
  qu'elle ne pouvait pas faire échouer. Aucun test ne lit les documents du dépôt.
- **Garde-fou.** Un seul fichier d'une autre nature, une erreur de git ou un lancement à la main mènent au contrôle complet.
  L'interdiction de `--admin` et de la fusion par `gh api` tient toujours (D77).
- **Écartées.** `paths-ignore` : GitHub laisse alors le contrôle exigé en attente, et la PR reste bloquée. Le contournement
  administrateur : il ôterait le verrou au lieu de l'adapter.

*Touché : `.github/workflows/controle.yml`, `tests/test_controle.py`, `CLAUDE.md`, carnet.*

### D432 · kitty est le terminal définitif

27 décembre 2026 · L3-11, choix de JuneI, clôt la question laissée ouverte par D52.

- **Décision.** kitty reste le terminal de DuneI, sans changement de configuration.
- **Raison.** « kitty est simple et épuré et configurable avec des fichiers texte » (JuneI). Il suit déjà nos couleurs à chaud, et le
  raccourci, l'avis des mises à jour et le démon de thème sont construits autour de lui.
- **Dérogation.** La bible (chapitre 12) veut toute la suite dans la famille coopérative, celle de KDE. kitty n'en fait pas partie :
  l'exception y est écrite. Sans barre d'interface, il n'a aucun chrome à accorder avec les autres applications.
- **Écartée.** Konsole, comparé sur documentation et non essayé : il apporte la recherche, l'enregistrement de la sortie et la
  surveillance d'un onglet dans ses menus, mais aucune preuve n'a été trouvée qu'une fenêtre ouverte y prenne une nouvelle teinte à chaud.
- **Limite.** Les seize couleurs ANSI restent celles de kitty jusqu'au lot 4.

*Touché : `config/kitty/kitty.conf` et `deploy.py` (commentaires seuls), bible, carnet, backlog, notes de direction.*

### D433 · Dolphin est le gestionnaire de fichiers, réglé par des défauts de système

27 décembre 2026 · L3-12, choix de JuneI.

- **Décision.** Dolphin, provisoire jusqu'ici, est retenu. Sa barre se réduit à précédent, suivant, chemin, recherche et menu ;
  `Espace` ouvre le volet d'aperçu, comme `F11`, et `Ctrl+Alt+T` ouvre kitty dans le dossier courant. Il ouvre les dossiers
  de toutes les applications.
- **Raison.** JuneI demandait des raccourcis, un thème cohérent, l'aperçu des documents et de la beauté. Dolphin est de la famille
  coopérative (bible, chapitre 12) et suit déjà nos couleurs à chaud (L2-49).
- **Forme.** Les réglages sont posés dans `/etc/xdg` et `/usr/local/share` : ceux que JuneI change dans Dolphin l'emportent toujours.
- **Reportée.** Un « Coup d'œil » plein écran à la barre d'espace, à la manière de macOS, est inscrit au backlog (L3-28).
- **Limite.** Les fichiers de Microsoft Office n'ont pas d'aperçu.

*Touché : `systeme/`, `paquets.toml`, `dunei_theme/emitters/kde.py`, bible, carnet, backlog, notes de direction.*

### D434 · Un thème d'icônes à part pour les applications KDE

27 décembre 2026 · L3-12, à la demande de JuneI (dossiers pixelisés, puis colonne de gauche).

- **Décision.** Les applications KDE lisent `DuneI-KDE` : les pictogrammes de DuneI par un lien, les dossiers de Breeze en grand, et
  une colonne de lieux en Phosphor **plein, à l'accent**, avec une marge autour du glyphe. Le Bureau et la corbeille, que Breeze
  dessine en couleurs fixes, reçoivent un dossier à la teinte.
- **Raison.** Avec un seul thème, KDE prenait les petites images d'Adwaita et les agrandissait. Inverser l'héritage du thème commun
  aurait changé 263 icônes des applications GTK.
- **Écartées pour la colonne.** Le contour épais de la barre (D101), clair, jugé « pas joli » par JuneI ; le contour à l'accent, le
  contour gris fin et les petits dossiers colorés, comparés dans de vrais Dolphin.
- **Portée.** D101 tient pour la coque et les applications GTK : seule la colonne des lieux de KDE prend la variante pleine au repos.

*Touché : `generate_icones.py`, `icones/correspondances.toml`, `icones/breeze/`, `tokens.toml`, `deploy.py`, bible, carnet.*

### D435 · Les dossiers à miniatures suivent la teinte par un rechargement

27 décembre 2026 · L3-12, défaut relevé par JuneI.

- **Constat.** Dolphin fait dessiner un dossier et ses miniatures en une image par un processus de vignettes, qui garde la palette
  de son démarrage. Après un changement de fond, ces dossiers gardaient l'ancienne teinte, même rechargés.
- **Décision.** En fin de tour, si `kdeglobals` a changé et qu'un Dolphin est ouvert, le démon de thème arrête ces processus et
  recharge chaque fenêtre deux fois. Un seul rechargement perdait souvent une miniature ; avec deux, huit essais sur huit sont justes.
- **Place.** Après l'écriture d'`applique.json`, que la coque attend pour sa vague : le rafraîchissement dure une seconde.
- **Écartée.** Retirer les miniatures des dossiers : essayé, refusé par JuneI.
- **Limite.** Seul l'onglet visible de chaque fenêtre est rechargé ; `F5` rafraîchit les autres.

*Touché : `dunei_theme/appliquer/dolphin.py`, `dunei_theme/appliquer/__main__.py`, carnet.*

### D436 · Les applications GTK reçoivent des dossiers à la teinte, par deux thèmes d'icônes alternés

27 décembre 2026 · L3-29, à la demande de JuneI (fenêtres de fichiers de Firefox).

- **Décision.** Le démon de thème écrit les dossiers de Breeze à l'accent dans `DuneI-GTK-A` ou `-B`, et y pointe `icon-theme` en même
  temps que `gtk-theme`. Ces thèmes héritent de `DuneI-GTK`, fixe, qui porte les lieux pleins et les types de fichiers de Breeze.
  `make install` règle la police GTK sur celle de l'interface.
- **Raison.** GTK ne recolore que les pictogrammes symboliques, alors que KDE recolore aussi les dossiers. L'alternance est nécessaire : une
  fenêtre ouverte ignore des images réécrites, mais suit un changement de nom de thème.
- **Écartée.** Les pictogrammes de DuneI partout : plus simples, mais les dossiers auraient eu la couleur du texte, à la différence de Dolphin.
- **Taille.** À la demande de JuneI, le 28 décembre 2026, ces fenêtres, trop hautes, flottent au centre et sont plafonnées à 60 % de l'écran.
  Un plafond plutôt qu'une taille fixe : les petites fenêtres du portail, comme le choix d'une application, gardent la leur.
- **Portée.** Seconde exception à D101 après D434, pour les lieux des applications GTK. La coque garde le contour. La police gagne aussi
  l'interface de Firefox.
- **Défaut corrigé au passage.** Un essai du démon, du 30 novembre 2026, écrivait dans les vrais réglages de la session à chaque suite complète.

*Touché : `dunei_theme/emitters/icones_gtk.py`, `dunei_theme/emitters/gtk.py`, `dunei_theme/appliquer/`, `generate_icones.py`,
`icones/correspondances.toml`, `tokens.toml`, `deploy.py`, bible, carnet, backlog, notes de direction.*

### D437 · KWrite est l'éditeur de texte, avec un thème de coloration par teinte

28 décembre 2026 · L3-13, choix de JuneI.

- **Décision.** KWrite ouvre les fichiers texte, Markdown, JSON, TOML et YAML, que LibreOffice Writer ou Firefox prenaient ou que rien n'ouvrait.
  Une seule barre, en icônes ; le chemin du fichier dessous. Kate, livrée dans le même paquet, est masquée du lanceur.
- **Raison.** KWrite est de la famille coopérative (bible, chapitre 12) : il prend nos couleurs, nos polices et nos icônes comme Dolphin.
- **Écartées.** Kate, qui double Code - OSS ; GNOME Text Editor, plus léger, mais à la géométrie figée.
- **Coloration.** `make install` pose 150 thèmes, un par thème et par teinte permise. KWrite ne relit jamais un fichier de thème dans une fenêtre
  ouverte : un thème unique réécrit par le démon l'aurait fait retomber sur le gris de Breeze à chaque changement de fond.
- **Limite.** Ces 150 thèmes apparaissent dans le menu des thèmes de KWrite, où il n'y a rien à choisir : la sélection est automatique.

*Touché : `dunei_theme/emitters/syntaxe.py`, `deploy.py`, `systeme/`, `paquets.toml`, bible, carnet, backlog, notes de direction.*

### D438 · Gwenview est la visionneuse d'images, sur le fond du thème

28 décembre 2026 · L3-14, choix de JuneI.

- **Décision.** Gwenview ouvre les images à la place de Firefox, et aussi HEIC, TIFF, JPEG XL et RAW, que rien n'ouvrait. La molette zoome,
  les flèches passent à l'image voisine, `I` ouvre les métadonnées. La barre se réduit à précédente, suivante, informations, outils, plein écran et menu.
- **Fond.** Celui du thème actif, noir en plein écran. JuneI refuse le pourtour gris neutre que la bible imposait à la visionneuse. La règle
  reste pour les canevas et l'aperçu vidéo ; ce dernier se tranchera à L3-17.
- **Raison.** Gwenview est de la famille coopérative (bible, chapitre 12) et couvre les trois usages de JuneI par ses propres réglages.
- **Écartées.** Loupe, à la géométrie figée ; swayimg et imv, sans panneau ni boutons ; Koko, une photothèque.
- **Limites.** Gwenview entraîne `qt6-webengine` (284 Mio), dont il ne se sert que pour partager. Sa version 26.12 intervertit les deux fonds
  du plein écran : le réglage posé dit donc l'inverse de ce qu'il fait.

*Touché : `systeme/`, `paquets.toml`, bible, carnet, backlog, notes de direction.*

### D439 · Firefox est le lecteur de documents

28 décembre 2026 · L3-15, choix de JuneI.

- **Décision.** Les PDF restent dans Firefox, sans application dédiée. `make install` fixe désormais cette association.
- **Raison.** JuneI ne demande qu'à les lire, et Firefox y suffit ; son cadre porte déjà les couleurs de DuneI (L3-20).
- **Association.** Firefox n'ouvrait les PDF que par repli, sans réglage. LibreOffice Draw les revendique aussi : le choix ne tenait à rien.
- **Écartées.** Okular, de la famille coopérative, à reprendre si le besoin dépasse la lecture ; Papers, à la géométrie figée ;
  zathura, presque sans interface.
- **Limite.** EPUB, DjVu et PostScript n'ont pas d'application par défaut.

*Touché : `systeme/etc/xdg/hyprland-mimeapps.list`, `tests/test_navigateur.py`, bible, carnet, backlog, notes de direction.*

### D440 · Ark est le gestionnaire d'archives

28 décembre 2026 · L3-16, choix de JuneI.

- **Décision.** Ark ouvre les archives, que rien n'ouvrait. Un double-clic montre leur contenu, un second l'aperçu d'un fichier, sans rien
  extraire. Dolphin gagne « Extract » et « Compress » au clic droit. La barre se réduit à extraire, aperçu, rechercher, informations et menu.
- **Raison.** JuneI veut voir le contenu et extraire facilement. Ark est de la famille coopérative (bible, chapitre 12) et s'intègre à Dolphin.
- **Écartées.** File Roller, à la géométrie figée et dont l'extension vise Nautilus ; LXQt Archiver, Xarchiver et Engrampa, hors de la
  famille dominante, sans gain.
- **Formats.** `7zip` et `unrar` s'ajoutent pour les 7z et les RAR. `unrar` n'est pas libre, mais il est l'outil de l'éditeur du format.
- **Limites.** Ark ne crée pas de RAR. La fenêtre d'aperçu garde son menu, et un PDF s'y ouvre dans Firefox, faute de lecteur intégré.

*Touché : `systeme/`, `paquets.toml`, `tests/test_archives.py`, bible, carnet, backlog, notes de direction.*

### D441 · Pas de lecteur multimédia dans la 1.0

29 décembre 2026 · L3-17, choix de JuneI.

- **Décision.** L3-17 est retiré du backlog. DuneI n'installe aucun lecteur de vidéo ni de musique.
- **Raison.** JuneI n'a pas de fichiers de ce genre et n'y voit aucun intérêt. Un relevé de ses dossiers courants n'en a trouvé aucun.
- **Conséquence.** MP4, MKV et MP3 restent sans application par défaut ; WebM et FLAC s'ouvrent dans Firefox, par repli.
- **Neutre pur.** La question laissée ouverte par D438 pour l'aperçu vidéo tombe avec le lecteur. La règle de la bible reste écrite, pour les
  canevas et pour toute vidéo que la coque montrerait un jour.

*Touché : bible, backlog, notes de direction.*

### D442 · Le lanceur est la calculatrice

29 décembre 2026 · L3-18, choix de JuneI.

- **Décision.** Aucune application de calcul n'est installée. Le lanceur, ouvert par `SUPER + R`, calcule et convertit par `qalc` (L2-16).
- **Raison.** JuneI juge que le lanceur suffit à ses calculs.
- **Écartée.** KCalc, de la famille coopérative, à reprendre si le besoin d'un historique ou d'une fenêtre permanente se présente.
- **Limite.** Le lanceur ne donne qu'une réponse à la fois.

*Touché : bible, backlog, notes de direction.*

### D443 · htop est le moniteur système

29 décembre 2026 · L3-19, choix de JuneI.

- **Décision.** `htop`, déjà installé avec les outils de JuneI, sert de moniteur système. Aucune application graphique ne s'ajoute.
- **Raison.** JuneI juge que `htop` lui suffit pour trouver ce qui ralentit la machine.
- **Écartées.** Plasma System Monitor, de la famille coopérative, à reprendre si le besoin d'une vue par application se présente ; btop, aux
  couleurs à régler à part ; Mission Center et Resources, à la géométrie figée.
- **Limite.** `htop` montre des processus, sans les regrouper par application.

*Touché : bible, backlog, notes de direction.*

### D444 · L'impression attend une imprimante

29 décembre 2026 · L3-06 et L3-24, choix de JuneI.

- **Décision.** La vérification du service d'impression et la configuration de son outil sont reportées, sans lot fixé. Elles se reprendront
  ensemble le jour où JuneI aura une imprimante.
- **Raison.** JuneI n'a pas d'imprimante : l'impression ne lui sert à rien pour l'instant, et rien ne pourrait être éprouvé.
- **Conséquence.** Rien ne change sur la machine. Les paquets d'impression restent provisoires dans `paquets.toml`, et `cups.socket` reste
  activé : il ne démarre le service qu'à la demande.

*Touché : backlog, notes de direction.*

### D445 · Les clés USB passent par une notification

29 décembre 2026 · L3-07 et L3-08, choix de JuneI.

- **Décision.** Un service de session, `dunei-volumes`, parle à `udisks2` et tient une notification par support : Ouvrir, Retirer, Formater.
  Rien n'est monté au branchement.
- **Raison.** JuneI branche une clé pour la formater ou la retirer sans risque. Il a préféré la notification, plus légère, à l'icône de barre
  avec popover que recommandait Claude ; le panneau garde la notification une fois la carte effacée.
- **Écartées.** L'icône de barre et son popover ; Dolphin avec KDE Partition Manager, qui montre aussi le disque interne ; `udiskie`, qui ne
  formate pas.
- **Sûreté.** « Formater » se fie à `MediaRemovable` et non à `Removable`, qu'`udisks2` peut donner à un disque dur USB. Un support qui porte un
  dossier du système n'est jamais annoncé. L'identité du disque est relue juste avant d'effacer, et une demande sans réponse expire en 30 s.
- **Limites.** Pas de choix du nom ni du format, pas d'image ISO, pas de déverrouillage d'une clé chiffrée. Le formatage est rapide : les
  anciennes données restent récupérables.

*Touché : bible, carnet, backlog, notes de direction.*

### D446 · Une notification à étapes change sur place

29 décembre 2026 · L3-08, après la première recette de JuneI.

- **Constat.** Un clic sur une action fermait la notification, et l'étape suivante revenait en carte sous le panneau : trois notifications pour
  un seul formatage.
- **Décision.** Une notification résidente qui porte l'indice `x-dunei-sur-place` n'est pas écartée par ses actions. Son application la remplace
  là où elle se trouve, ligne du panneau ou carte. Panneau fermé, seule une étape sonore ressort en carte.
- **Double clic.** « Annuler » prend la place de « Formater » sous le pointeur, pour qu'un double clic n'efface rien.
- **Portée.** L'indice est propre à DuneI : les autres applications gardent leur comportement.

*Touché : bible, carnet, fiche de L3-08.*

### D447 · Pas de « Coup d'œil » dans Dolphin

29 décembre 2026 · L3-28, choix de JuneI.

- **Décision.** L3-28 est retiré du backlog. `Espace` garde son rôle : montrer ou masquer le volet d'aperçu de Dolphin (D433).
- **Raison.** JuneI n'y voit pas d'intérêt.
- **Écartées.** Les greffons repérés et non essayés (dolphin-quicklook, Maki, Dzurkel), et un aperçu écrit dans la coque.

*Touché : backlog, notes de direction.*

### D448 · Le lanceur trouve les fichiers

29 décembre 2026 · L2-71, choix de JuneI.

- **Décision.** Dès trois lettres, le lanceur propose cinq fichiers ou dossiers personnels au plus, toujours après ses autres résultats. Entrée
  ouvre ; un second bouton ouvre le dossier.
- **Raison.** L'arborescence de Dolphin suppose de savoir où un fichier est rangé. JuneI a préféré cette voie à un mode à part derrière un
  préfixe.
- **Sans index.** Le dossier personnel est parcouru à chaque ouverture, en 0,3 s et hors de la coque. `plocate` et Baloo demanderaient un
  service et une base à tenir, et montreraient un état ancien.
- **Correspondance.** La saisie doit se trouver telle quelle dans le nom ; la recherche floue des applications remonterait n'importe quoi parmi
  des milliers de noms. Un nom exact passe en tête, puis le plus récent d'abord.
- **Écartés.** Les dossiers de fabrication de paquets, reconnus à leur `PKGBUILD` : `azahar` tenait à lui seul 26 000 noms.
- **Limites.** Ni le contenu des fichiers, ni les clés USB. Une application trouvée par lettres éparses reste devant un fichier au nom exact.

*Touché : bible, carnet, backlog, notes de direction.*

### D449 · Bluetooth par code et LE Audio attendent un appareil

29 décembre 2026 · L3-09 et L3-27, choix de JuneI.

- **Décision.** L'appairage des appareils à code (clavier, téléphone) et les écouteurs qui ne parlent que LE Audio sont reportés, sans lot fixé.
- **Raison.** JuneI n'en connecte pas : rien ne pourrait être éprouvé, et rien ne lui manque.
- **Conséquence.** L'appairage sans code (casques, enceintes, souris) reste celui du popover (D107).

*Touché : backlog.*

### D450 · Steam, Bitwarden et ColbertI gardent leurs couleurs

29 décembre 2026 · L3-25, choix de JuneI.

- **Décision.** Ces trois applications forment le palier D : la gouttière les encadre, et DuneI ne tente rien d'autre.
- **Raison.** Steam dessine sa propre interface, Bitwarden n'offre que ses thèmes intégrés, et ColbertI, application de JuneI, a son identité.
- **Hors palier D.** LibreOffice prend nos couleurs, à sa réouverture seulement : limite acceptée.

*Touché : bible, backlog.*

### D451 · Code - OSS reçoit un thème généré, réécrit à chaud par le démon

29 décembre 2026 · L3-25, choix de JuneI.

- **Décision.** Une extension locale porte deux thèmes, jour et nuit. `make install` la pose ; le démon de thème réécrit leurs couleurs.
- **Raison.** Code est l'application non thématisée que JuneI regarde le plus longtemps. Elle relit à chaud un thème déclaré avec `_watch`.
- **Écartés.** Un thème unique pour les deux moments, qui garderait des couleurs sombres le jour ; `workbench.colorCustomizations`, qui ferait
  réécrire les réglages de JuneI à chaque teinte ; un dossier d'extension déposé à la main, que Code ignore dès qu'il en connaît une autre.
- **Boutons de fenêtre.** Réduire, agrandir et fermer sont masqués, à la demande de JuneI : les pastilles de la coque les remplacent, comme dans
  Firefox et les fenêtres GTK.
- **Bascule.** Code ne relit pas un thème inactif déjà chargé : le démon redate les fichiers après le passage du jour à la nuit. Il attend la fin de
  ce travail avant de s'arrêter, sans quoi un second changement, fait dans la seconde, serait perdu.
- **Limites.** `_watch` n'est pas documenté : s'il disparaît, la teinte ne suivra qu'au redémarrage de Code. Les couleurs ANSI du terminal
  intégré restent celles de Code.

*Touché : `dunei_theme/`, `deploy.py`, bible, carnet, backlog, notes de direction.*

### D452 · La coque redemande le canal musique d'un casque qui se connecte

29 décembre 2026 · L3-05, choix de JuneI.

- **Décision.** À chaque connexion d'un appareil audio, la coque lance `dunei-bluetooth-musique`, qui redemande le canal musique (A2DP) après
  trois secondes, trois fois au plus.
- **Raison.** Le Bose NC 700 a refusé ce canal à sa connexion (« Connection refused », aussi au journal du 13 décembre) et n'a gardé que le
  canal d'appel : une vidéo passait en qualité de téléphone. BlueZ n'insiste pas de lui-même. La cause du refus, côté casque, reste inconnue.
- **Sans détection.** La demande est sans effet quand le canal est déjà ouvert, même pendant un appel (éprouvé sur le casque) : l'exécutable
  n'a donc pas à reconnaître la panne. Il ne demande rien à un appareil déconnecté entre-temps, que la demande reconnecterait.
- **Écarté.** Couper la bascule automatique de WirePlumber en mode appel : elle n'était pas en cause, et le micro du casque y perdrait.
- **Limite.** Après trois refus, la coque ne dit rien : le casque garde un son, en qualité d'appel.

*Touché : `coque/Bluetooth/`, `coque/shell.qml`, `config/bin/`, carnet, backlog, notes de direction.*

### D453 · Le texte du cadre de Firefox passe à 15 px

29 décembre 2026 · L3-20, choix de JuneI.

- **Décision.** Onglets, champ d'adresse et menus de Firefox sont à 15 px, l'échelon qui suit la taille de base de 13 px.
- **Raison.** Firefox suivait déjà la taille de base, par la police du système ; JuneI la juge trop petite dans ce cadre.
- **Écartés.** Agrandir la police du système, qui changerait toutes les applications GTK ; le zoom des sites, qui n'était pas en cause.

*Touché : `config/firefox/userChrome.css`, bible, carnet, backlog.*

### D454 · Lot 3 clos sans recette de sortie

29 décembre 2026 · sortie du lot 3, choix de JuneI.

- **Décision.** JuneI ne veut pas de recette pour le lot 3, sauf s'il manque quelque chose. La revue du backlog n'a trouvé aucune
  fonction manquante : chaque ligne est faite, reportée ou retirée par une décision. L'étiquette `lot3` est posée.
- **Raison.** Comme au lot 2 (D420), chaque fonction a été validée à sa livraison ou sert tous les jours.
- **Réserve.** L'installation depuis zéro n'a pas été rejouée en machine virtuelle avec les ajouts du lot 3. Elle le sera à la
  sortie du lot 4, qui en ajoutera d'autres.
- **L3-26.** L'amélioration de l'atelier se poursuit au fil des irritants ; elle n'a pas de fin et ne retient pas le lot.
- **Points ouverts tranchés.** Les applications sont choisies. Celles en bac à sable, dont aucune n'est installée, reçoivent le
  clair et le sombre par le portail, sans l'accent (D265, D425).

*Touché : carnet, backlog, bible, notes de direction.*

### D455 · Un thème a trois variables, et chaque fond d'écran retient les siennes

29 décembre 2026 · L4-11, choix de JuneI.

- **Décision.** Un thème dépend de la teinte de l'accent, de son intensité (Sourde 0,45, Douce 0,72, Vive 1,0) et de la teinte des gris de la
  nuit thématisée, qui suit l'accent par défaut. Les trois sont retenus ensemble sous l'empreinte de l'image, avec la teinte extraite.
- **Raison.** Certains accents extraits ne plaisent pas à JuneI, qui veut aussi jouer sur le reste de l'ambiance. Il lie chaque réglage à son
  fond : revenir sur une image rend toute sa configuration.
- **Bornes.** L'intensité n'agit que sur l'accent. Les gris du jour et de la nuit neutre restent neutres.
- **Fond nouveau.** « Adopter » prend la teinte proposée, en accent vif et gris assortis ; « Garder » conserve les trois réglages en vigueur.
- **Écartés.** Choisir librement chaque couleur, car rien n'y garantirait plus la lisibilité ; ne changer que l'accent, trop peu pour JuneI.
- **KWrite.** Poser d'avance un thème de coloration par combinaison en demanderait des dizaines de milliers : le démon écrit ceux des réglages
  retenus. Limite acceptée par JuneI : une fenêtre ouverte pendant la création d'un réglage garde un fond gris jusqu'à sa réouverture.

*Touché : `dunei_theme/`, `config/bin/dunei-theme`, `deploy.py`, bible chapitre 2, notes de direction, carnet, backlog.*

### D456 · Toutes les teintes sont permises, au prix d'un à deux points de contraste

29 décembre 2026 · L4-11, choix de JuneI. Révise D263 et D269.

- **Constat.** Les 22 teintes interdites ne manquaient leur plancher que de 0,7 point Lc au plus : ces planchers avaient été mesurés sur quatre
  teintes, puis arrondis.
- **Décision.** Quatre planchers descendent à l'entier que tiennent toutes les combinaisons : `text-emphasis` 97, `knob-off` 97, `knob-accent` 71,
  `on-accent-muted` 78 (40 le jour). `make check` mesure les 72 accents, 72 gris et trois intensités de chaque thème, en une seconde.
- **Conséquence.** La liste des teintes permises et son cache sur disque disparaissent ; la teinte extraite d'une image n'est plus recalée que
  sur le pas de 5°. Aucune couleur du thème en service ne change.

*Touché : `tokens.toml`, `dunei_theme/teintes.py`, `Makefile`, bible chapitre 2.*

### D457 · Les couleurs se règlent dans la carte « Fond d'écran », par des pastilles

29 décembre 2026 · L4-11, maquette v2 validée par JuneI.

- **Décision.** Sous l'aperçu de l'image : une rangée de pastilles pour l'accent, un contrôle segmenté pour l'intensité, une rangée pour les gris.
  Chaque rangée montre une pastille d'origine, dix teintes et un chevron, qui déplie la grille des 72.
- **Raison.** Accent et gris appartiennent au fond d'écran : la disposition doit le dire d'elle-même. Dix pastilles suffisent d'un clic, la
  grille donne la précision sans réglette à parcourir.
- **Écartés.** La réglette de teinte ; l'accent dans sa propre carte ; les gris sous « Nuit thématisée ».
- **Verrou.** Deux réglages changés coup sur coup lançaient deux `dunei-theme` qui pouvaient s'effacer l'un l'autre : la commande prend un verrou.

*Touché : `coque/Apparence/`, `coque/Parametres/Registre.qml`, `config/bin/dunei-theme`, bible chapitre 2 et annexe E, carnet.*

### D458 · La zone de clic d'une petite pastille prend toute la place disponible

29 décembre 2026 · L4-11, première recette de JuneI.

- **Constat.** JuneI peinait à cliquer les pastilles de la page « Apparence » et les deux boutons de la proposition de teinte, dans la presqu'île.
  Mesuré à la souris simulée : 36 % seulement de la rangée répondait, l'écart, le dessus et le dessous des disques étant morts. Les boutons de
  la presqu'île faisaient 16 px dans une encoche de 28 px, et ignoraient le bord de l'écran, où le pointeur vient buter.
- **Décision.** Le dessin ne change pas ; la zone de clic prend toute la hauteur de la rangée ou de l'encoche, et les voisines se touchent.
- **Réponse immédiate.** La proposition part au clic, sans attendre le démon (jusqu'à une seconde et demie) ; une commande en échec la ramène.
- **Démon.** Sa garde de dix tours comptait aussi les choix enchaînés de JuneI, et pouvait perdre le dernier. Elle ne compte plus que ses
  propres écritures de `theme.json`.
- **Écarté après mesure.** Des pastilles recréées à chaque relecture des jetons, ou une page figée pendant le changement de thème (22 ms au pire).

*Touché : `coque/Apparence/`, `coque/Presquile/`, `dunei_theme/appliquer/__main__.py`, bible annexe E.*

### D459 · Le texte de la barre est le plus lisible des deux, ou celui que JuneI choisit pour ce fond

29 décembre 2026 · L4-29, demandé par JuneI à la recette de L4-11. Précise D122.

- **Constat.** Sur un fond gris-vert (`#677a73`), la barre était noire et illisible : Lc 31, contre 71 en blanc. Le seuil de luminance, 0,18, est
  le point d'équilibre de WCAG 2, que la bible écarte ; en APCA, noir et blanc s'égalent vers 0,34. Quatre fonds de JuneI sur quinze étaient mal servis.
- **Décision.** Le seuil passe à 0,34 : l'automatique prend le plus lisible des deux. Une rangée « Texte de la barre » (Auto, Blanc, Noir) permet
  de trancher, et chaque fond retient ce choix, sous l'empreinte de son contenu.
- **Où.** `dunei-fond` écrit le choix avec l'image, dans `bureau.json`, et non le démon de thème : la barre change ainsi à l'arrivée de l'image,
  et un fond nouveau n'hérite pas du choix de l'ancien.
- **Écartée.** Une teinte libre, vite illisible sur une image.
- **Limite.** Une image très contrastée sous la barre n'a pas de couleur parfaite partout. L'écran de verrouillage suit le même choix.

*Touché : `tokens.toml`, `config/bin/dunei-fond`, `coque/Theme/`, `coque/Fond/`, `coque/Apparence/`, bible chapitre 2, carnet, backlog, notes.*

### D460 · Le doigt est écouté dès le réveil et dès le chargement de la coque, sans attendre nos propres délais

29 décembre 2026 · L4-30, demandé par JuneI. Précise D241, D246, D249 et D411.

- **Constat.** Au réveil, le lecteur n'écoutait qu'environ trois secondes après la sortie de veille. Relevé au journal du 29 décembre, à 12 h 39 : veille finie à
  44,39 s, fprintd arrêté à 44,43 s (D411), échec constaté par `pam_fprintd` à 45,63 s, nouvelle lecture à 46,67 s après notre relance d'une
  seconde, puis l'ouverture du lecteur. Au démarrage, la coque était chargée à 3,2 s, mais n'écoutait qu'une fois le verrou pris et le contenu montré,
  à 4,9 s, et le lecteur répondait à 5,8 s. Le lecteur seul demande 0,28 s, 0,74 s quand fprintd doit démarrer.
- **Au réveil.** `hypridle` lance `dunei-reveil` : écran rallumé, attente de l'arrêt de fprintd, puis ordre `reveil` à la coque, qui abandonne la
  lecture morte et en ouvre une neuve aussitôt. Attendre la fin de cet arrêt évite que la lecture neuve soit coupée à son tour.
- **Au démarrage.** `dunei-verrou-initial` éveille fprintd en arrière-plan, et la coque écoute le doigt dès qu'elle est chargée, sans attendre le
  verrou. Un doigt reconnu trop tôt est retenu : le verrou se rend dès qu'il est tenu, et jamais avant. Sur une session ouverte, l'écoute
  est abandonnée et le doigt oublié.
- **Course corrigée.** La coque pouvait prendre et rendre le verrou entre deux sondes du lanceur : la session s'ouvrait, `hyprlock` survivait
  et le clavier restait bloqué. Reproduit sur un Hyprland imbriqué. Le lanceur termine désormais `hyprlock` dès que la session est rendue.
- **Écarté.** Laisser `hyprlock` lire le doigt au démarrage : le bureau paraîtrait sans la coque, et les deux se disputeraient le lecteur (D410).
  Garder fprintd en vie pendant la veille : c'est ce qui le bloquait (D411).
- **Limite.** Le démarrage de fprintd, une demi-seconde, reste à payer au réveil.

*Touché : `coque/Verrou/`, `config/hypr/scripts/` (`dunei-reveil`, `dunei-verrou`, `dunei-verrou-initial`), `dunei_energie/emitters/hypridle.py`,
carnet, backlog, notes.*

### D461 · Une rangée se marque sur place ; la plaque qui glissait disparaît

29 décembre 2026 · L4-31, demandé par JuneI, qui juge laide la plaque en relief qui suivait la souris. Remplace, pour les listes, le
glissement de L2-73 et de D311 ; la couleur de la marque (P2, D317) ne change pas.

- **Décision.** Toutes les listes prennent la marque des popovers : la rangée sous le curseur se teinte sur place, en fondu, à plat. Le composant
  `Plaque`, avec son reflet, son liseré et son étirement, est supprimé. Cela vaut pour le lanceur, la barre latérale des Paramètres, les listes
  déroulantes et les menus de la barre, celui de Bitwarden compris.
- **Pointeur sorti.** Un menu ne garde plus aucune marque, comme les autres popovers. Dans les Paramètres, la page ouverte reste marquée en neutre, même
  pendant qu'on en survole une autre.
- **Lanceur.** La souris y retient désormais la ligne survolée, et l'aperçu la suit. Seul un mouvement réel compte : des lignes qui changent sous une souris
  immobile ne volent pas la sélection au clavier. *Choix de Claude, à corriger au besoin.*

*Touché : `coque/Composants/` (`Liste`, `Rangee`, `Plaque` retirée), `coque/Lanceur/`, `coque/Parametres/BarreLaterale.qml`, bible chapitre 7 et
annexe E, backlog, notes.*

### D462 · Une archive s'extrait depuis le lanceur, sans ouvrir Ark

31 décembre 2026 · L4-32, demandé par JuneI, qui a laissé à Claude le soin d'imaginer le parcours. Complète D440 et D448.

- **Trouver.** Une archive cherchée par son nom s'ouvre toujours par `Entrée` et s'extrait par `Ctrl + Entrée`, le raccourci de la deuxième action
  déjà connu des applications. « extraire » (ou « décompresser », « dézipper », « extract », « unzip ») propose en tête les cinq archives les plus
  récentes, puis filtre dès la première lettre ; `Entrée` y extrait.
- **Extraire.** Le résultat arrive à côté de l'archive : un élément unique garde son nom, plusieurs reçoivent un dossier au nom de l'archive. Rien
  n'est écrasé, un nom pris est suivi de « (2) ». L'extraction se fait dans un dossier caché, renommé à la fin : un échec ne laisse rien.
  L'archive est gardée.
- **Savoir.** Une notification annonce la fin et ouvre le résultat ; au-delà d'une seconde, une autre dit d'abord que l'extraction est en cours.
- **Mot de passe.** Il se demande dans l'îlot d'autorisation, par gcr-4, que le pont du trousseau sert déjà, et se redemande
  tant qu'il est faux. Il n'apparaît dans aucune ligne de commande. La demande reste ouverte jusqu'au verdict de l'archive : à la recette,
  `pinentry-gnome3`, retenu d'abord, la fermait après chaque saisie, et l'îlot annonçait « Autorisé » avant de redemander.
- **Écartées.** `ark --batch` : une archive abîmée ou protégée attend une réponse dans une fenêtre, sans code de sortie qui permette d'annoncer le résultat.
  Extraire par `Entrée` dès la recherche par nom : un lancement par mégarde écrirait sur le disque. Ouvrir le dossier d'office : une fenêtre non demandée.
- **Icône.** Dans la coque, les archives prennent « application-zip », de Breeze : Qt peignait un carré noir derrière le dessin d'Adwaita.
- **Limites.** Le lanceur ne voit que le dossier personnel : une archive sur une clé USB passe par Dolphin. L'avancement n'est pas chiffré. Au-delà d'une
  seconde d'extraction, l'îlot est rendu sans attendre : un mot de passe jugé faux plus tard rouvre une demande.

*Touché : `config/bin/` (`dunei-extraire`, `dunei-trousseau-prompter`), `coque/Lanceur/`, `coque/Applications/applications.js`, `paquets.toml`, bible
annexe E, carnet, backlog, notes.*

### D463 · Les jauges d'Ark s'ouvrent sous la demande de mot de passe

31 décembre 2026 · suite de L3-16, signalée par JuneI à la recette de L4-32. Complète D440.

- **Constat.** Pour une archive protégée, Ark ouvre sa demande de mot de passe, puis sa jauge, au même endroit : la jauge couvrait le champ et prenait
  le clavier. Reproduit dans un Hyprland imbriqué.
- **Décision.** Une règle de fenêtre place la jauge au centre, sous la demande, sans lui donner le clavier. Elle vaut aussi pour « Extract »
  au clic droit de Dolphin, qui ouvre la même jauge sous son propre nom.
- **Écartée.** Épingler la demande de mot de passe : elle resterait affichée sur tous les bureaux.
- **Titres.** Ark en a plusieurs : « Loading archive » à l'ouverture d'une archive aux noms chiffrés, oublié d'abord et trouvé par JuneI,
  « Extracting Files », « Extracting all files »… La règle les reprend en entier, pour ne pas confondre une archive et une jauge. Le critère
  `float` de Hyprland faisait manquer la jauge d'ouverture.
- **Limite.** Ces titres sont ceux d'une session en anglais ; une autre langue demanderait de les ajouter.

*Touché : `config/hypr/modules/regles.lua`, tests, carnet, backlog.*

### D464 · Revue du lot 4 : treize lignes closes, cinq retirées

31 décembre 2026 · validé par JuneI. Le démon de thème et le lot 3 avaient couvert une grande partie du lot 4 sans que le backlog le dise.

- **Closes.** L4-01, L4-02, L4-04 à L4-06, L4-09, L4-10, L4-17, L4-19, L4-21 et L4-24 à L4-26, d'après le code et les décisions citées à chaque
  ligne du backlog. Aucun nouvel essai à l'écran : ces points ont eu leur recette ou servent au quotidien.
- **Cache de thème retiré (L4-07).** Le journal du démon montre un thème calculé et envoyé aux applications en une demi-seconde environ. Un cache
  ajouterait des fichiers à tenir à jour pour un gain minime.
- **Icônes-objet retirées (L4-13 à L4-15, L4-22).** JuneI a validé les dossiers et les types de fichiers de Breeze (D434, D436) ; les redessiner
  remplacerait ce qui convient déjà.
- **Reste.** L4-03, L4-12 (par L4-16 et L4-18), L4-20, L4-23, L4-27 et L4-28, dans l'ordre : L4-03 d'abord, Dolphin en dernier.

*Touché : backlog, bible chapitres 2 et 9 et annexe C, notes de direction.*

### D465 · Les fonds d'erreur des applications GTK gardent leurs couleurs

31 décembre 2026 · L4-03, choix de JuneI sur une planche de trois rendus. Clôt le point laissé ouvert par D12.

- **Constat.** La nuit, un bandeau d'erreur GTK porte un texte sombre sur rouge (Lc 32), et le bouton destructif un texte rouge sur un voile
  rouge (Lc 28), alors que D12 le supposait sur fond plein.
- **Décision.** Rien ne change. C'est une dérogation : ces textes restent sous les planchers de lisibilité de la bible.
- **Écartées.** Un texte clair sur le rouge (Lc 75), codé, éprouvé puis abandonné ; en plus, un rouge éclairci pour le bouton (Lc 45), qui
  aurait ajouté une couleur et éloigné GTK du rouge de la coque.

*Touché : backlog, bible annexe C, notes de direction.*

### D466 · Icônes d'action et de dialogue dans les applications GTK

31 décembre 2026 · L4-16 et L4-18, voie et dessins choisis par JuneI sur une planche avant/après. Clôt L4-12.

- **Décision.** Quatorze actions et quatre dialogues de plus viennent de Phosphor. Les dialogues portent les couleurs sémantiques, en petit
  comme en grand ; le mot de passe reste neutre, car il ne signale aucun état.
- **Limite éprouvée.** GTK 4.24 ne colore une petite icône qu'en erreur, avertissement ou succès : une couleur écrite en dur et la classe
  `accent` sont ignorées. Information et question ne sont donc bleues qu'en grand.
- **Conséquence assumée.** Le trait de Phosphor bold est plus fin que celui d'Adwaita : les actions paraissent plus légères qu'avant, au même
  trait que la coque.
- **Écartée.** Les petites icônes seules, monochromes : contraire à la bible, et les grandes images d'`AdwaitaLegacy` seraient restées.
- **Recette.** Validée à l'écran par JuneI le 31 décembre 2026.
- **Hors périmètre.** Dolphin garde les icônes de Breeze jusqu'à L4-28 : n'en changer que vingt mêlerait deux styles dans ses menus.

*Touché : `icones/`, `generate_icones.py`, `dunei_theme/`, tests, bible chapitre 9, carnet, backlog, notes de direction.*

### D467 · Une icône sélectionnée se lit par son propre fond

1er janvier 2027 · L4-20, voie choisie par JuneI sur une planche comparant trois rendus d'Ark.

- **Constat.** Dolphin et GTK voilent la sélection d'accent, et leurs icônes se lisent. Ark remplit la case du nom : les petits types de
  fichiers de Breeze, tracés de couleur sans fond, s'y perdaient.
- **Décision.** Les applications KDE montrent les feuilles de Breeze à toute taille, sélectionnées ou non. Le dossier garde son pictogramme
  en petit, car sa version pleine, à la teinte, disparaît dans l'accent.
- **Écartée : le monochrome sur-accent**, que prévoyait la bible. De jour, Ark ne passe pas l'icône sélectionnée en clair : elle reste
  sombre sur l'accent. La couleur des types serait aussi perdue hors sélection.
- **Limite.** Pour la même raison, le pictogramme du dossier reste sombre sur l'accent, de jour.
- **Recette.** Validée à l'écran par JuneI le 1er janvier 2027.

*Touché : `generate_icones.py`, `tokens.toml`, `generated/icons/DuneI-KDE`, tests, bible chapitre 9, carnet, backlog, notes de direction.*

### D468 · Le fond de DuneI est une seule dune, neutre et chaude

1er janvier 2027 · L4-23, image choisie par JuneI sur trois séries d'esquisses.

- **Décision.** Une seule grande dune abstraite, à la crête arrondie en S ample, sous une lumière rasante. Elle reste neutre, car chaque
  machine reçoit ensuite son ambiance propre. La même image sert de jour et de nuit.
- **Fabrication.** Blender, sur `kaitain` ; l'image et son script sont dans le dépôt, et Blender n'est pas une dépendance. Un premier
  programme en numpy est écarté : JuneI a jugé sa lumière et ses cadrages d'un niveau amateur.
- **Écartées.** L'arche et la nef, qui évoquent une architecture ; la faille ; une première dune, trop pointue et entourée d'autres.
- **Installation.** L'image rejoint la galerie et ne s'affiche que si aucun fond n'a été choisi. Elle reçoit alors la teinte par défaut du
  système, pour que le premier démarrage ne propose aucun changement.
- **Revient sur L2-27**, qui n'admettait aucune image dans le dépôt : celle-ci est originale, sans droits de tiers.
- **Recette.** Validée à l'écran par JuneI le 1er janvier 2027.

*Touché : `fonds/`, `deploy.py`, tests, bible chapitre 13, carnet, backlog, notes de direction.*
