# Agencement des écrans — conception (L2-102)

Version 1.0 — 19 décembre 2026.

## Intention

DuneI ira sur une machine à deux écrans fixes, et `caladan` reçoit déjà un écran externe (le TERRA 6422W). Aujourd'hui,
tout écran qu'aucune règle ne nomme se place à droite du précédent (`position = "auto-right"`, `modules/ecrans.lua`), à
sa résolution préférée et à l'échelle automatique. Un écran posé à gauche ou au-dessus fait donc sortir le pointeur par
le mauvais bord, et le seul recours est d'écrire une règle `hl.monitor` à la main dans `machines/<hôte>.lua`, puis de
refaire `make install`.

Nicolas veut régler ses écrans comme sous Windows, dont il juge la fonction réussie : une vue où les écrans sont
dessinés à l'échelle et où on les fait glisser pour que leur disposition logique corresponde à leur disposition
physique, et pour chaque écran la résolution, la fréquence, l'échelle, la rotation et l'allumage. Un réglage risqué
s'applique aussitôt et revient de lui-même s'il n'est pas confirmé. DuneI retient l'agencement **par ensemble
d'écrans** : « portable + TERRA » a le sien, « portable + vidéoprojecteur » un autre, car un portable change de bureau.

## Objectifs

- Une section « Disposition » dans la page Écran des Paramètres : plan à l'échelle, glisser-déposer, aimantation au bord
  le plus proche, bouton « Identifier ».
- Pour l'écran choisi : Allumé, Résolution, Fréquence, Échelle, Rotation.
- Un compte à rebours de 15 s, dans un dialogue, après tout changement autre qu'un déplacement ; sans réponse, l'ancien
  réglage revient, même si la coque plante.
- Un enregistrement persistant par machine, hors du dépôt, par ensemble d'écrans, appliqué au démarrage de Hyprland et
  à chaque branchement ou débranchement.
- Le moteur vit avec `couvercle.lua` sans le contredire.

## Non-objectifs

- La recopie d'écran (écartée par D389).
- Un écran principal : le contrôle suit le pointeur (D389).
- Le bureau rendu à l'écran interne à la réouverture du capot (accepté tel quel en D389).
- La luminosité des écrans externes (DDC/CI) : la section Luminosité de la page reste celle de l'écran intégré.
- Le miroir (`flip`) dans la rotation : seules les quatre rotations de `transform` 0 à 3.
- Les modes personnalisés, la profondeur de couleur, le HDR, la plage variable de rafraîchissement (VRR).

## Anti-objectifs

- Un écran noir dont on ne peut pas sortir : aucun réglage risqué ne s'écrit sur disque avant confirmation, et le retour
  en arrière ne dépend pas de la coque.
- Un écran éteint par la page alors que c'est le dernier allumé.
- Un agencement reconnu par les ports (`HDMI-A-1`) : le même écran change de prise et de port au réveil ou sur un dock.
- Un outil tiers qui réécrit `hyprland.lua` ou se bat avec les règles `hl.monitor`.
- Des écrans qui se recouvrent ou se détachent l'un de l'autre.

## Contraintes

- Hyprland 0.57.2, configuration en Lua : `hyprctl keyword` est refusé (« unknown request »). L'application à chaud passe
  par `hyprctl eval 'hl.monitor({...})'`, qui ajoute une règle en mémoire, perdue au prochain `hyprctl reload`.
- Entre deux règles qui visent le même écran, la dernière déclarée l'emporte ; une règle par `desc:` et une par port
  peuvent se contredire. Toute règle émise par le moteur vise l'écran par sa description. Les fichiers machine visent encore l'écran interne
  par son port (`eDP-1`) : le module étant chargé après eux, sa règle `desc:` doit l'emporter, ce que l'exécutant
  éprouve d'abord sur le banc imbriqué ; s'il en va autrement, le module vise l'écran interne par son port.
- Ordre de chargement de `hyprland.lua` : `ecrans` (règle commune), …, `machine` (fragment de la machine), `couvercle`.
- `couvercle.lua` désactive l'écran interne quand le capot se ferme avec un autre écran actif, et le rétablit par
  `hyprctl reload`. Il écoute `monitor.added` et `monitor.removed`.
- Positions en coordonnées logiques : taille logique = pixels / échelle, largeur et hauteur échangées pour une rotation
  de 90° ou 270°.
- Hyprland refuse une échelle qui ne divise pas proprement la résolution (alerte « Invalid scale ») et en prend une
  voisine.
- Quickshell 0.3.1 : `HyprlandMonitor` n'expose ni les modes, ni la rotation, ni les écrans désactivés ; on les lit par
  `hyprctl monitors all -j` (`availableModes`, `transform`, `disabled`, `description`).
- Calques de la coque par écran : le composant d'un `Variants` se garde par une propriété (D388).
- Règles du projet : code agnostique de la machine, fonctions commentées, modulaire, `generated/` jamais édité.

## Repérage (18 décembre 2026)

- **hyprmoncfg** (Go) : profils par ensemble d'écrans et démon qui les applique, retour en arrière sans confirmation.
  Il réécrit `hyprland.lua` et recharge Hyprland de son côté.
- **HyprMon** (interface en terminal) : écrit du Lua, mais son application à chaud passe par `keyword`, cassée en Lua.
- **Monique** (GTK 4) écrit `monitors.lua` ; **nwg-displays** ne parle pas Lua.
- **kanshi, shikane** : bons profils par ensemble, par le protocole de gestion des sorties ; ils se battent avec les
  règles `hl.monitor`, et chaque rechargement efface leur réglage.
- **Coques Quickshell** : MiOS (`usr/share/mios/displays/Displays.qml`) a le meilleur patron de compte à rebours, tenu
  par un chien de garde hors de l'interface ; omarchy (`shell/plugins/panels/monitor/Model.js`) calcule les échelles
  valides ; `devmobasa/omarchy-monitor-layout` fait glisser les écrans.

## Approches

- **A. Moteur maison (retenue par Nicolas).** Un fichier d'état hors du dépôt, un module Lua qui choisit l'agencement
  de l'ensemble branché et l'émet par `hl.monitor`, la page QML qui applique à chaud par `hyprctl eval`, et un retour
  en arrière tenu hors de la coque. Rien à installer ; vit avec `couvercle.lua` ; tout est à écrire et à éprouver.
- **B. hyprmoncfg comme moteur**, piloté par l'interface QML. Le moteur existe, mais il réécrit la configuration,
  recharge de son côté, entre en conflit avec `couvercle.lua` et ajoute une dépendance jeune.
- **C. kanshi ou shikane.** Excellents profils, mais en lutte avec `hl.monitor` : double changement de mode, réglage
  effacé à chaque rechargement, y compris celui du couvercle. Il faudrait abandonner nos règles d'écran.

A est retenue : les autres n'apportent que la gestion des profils, qui tient en peu de lignes, au prix de la
cohabitation avec `couvercle.lua` et la configuration en Lua.

## Décisions de conception

### Allure (maquette `.superpowers/preview/parametres/ecran-v1.html`, validée le 18 décembre 2026)

Nicolas la trouve « très Windows », ce qu'il veut sur cette fonction.

- **Page Écran.** De haut en bas : la carte d'en-tête (phrase d'état : « Écran intégré · 1920 × 1200 » avec un seul
  écran, « 2 écrans · Écran intégré et TERRA 6422W » avec plusieurs), la section **Disposition** (seulement avec deux
  écrans ou plus), la section de l'écran choisi, titrée de son nom (« Affichage » avec un seul écran), puis les sections
  Luminosité et Clavier actuelles, inchangées.
- **Plan.** Une zone enfoncée (`field`) de 250 px de haut ; chaque écran y est une vignette à l'échelle, à l'aplat du
  médaillon, portant son numéro en haut à gauche, son nom et sa résolution. L'écran choisi porte un anneau neutre de
  2 px (`textSecondary`) ; la vignette sous le curseur prend un liseré d'accent autonome, et seulement elle. La vignette
  tenue suit le pointeur et s'élève ; lâchée, elle s'aimante, puis le plan se recadre, au ressort `reveal`. Un écran
  éteint est dessiné à 40 % d'opacité et ne compte pas dans l'agencement. Sous le plan : « Faites glisser les écrans pour
  qu'ils correspondent à votre bureau. » et le bouton **Identifier**.
- **Capot fermé** (validé par Nicolas) : la vignette de l'écran interne reste dans le plan, pâlie comme un écran
  éteint, avec « Capot fermé » à la place de sa résolution ; son interrupteur Allumé est inactif, avec l'infobulle
  « Capot fermé ». Le fichier ne retient jamais `allume = false` du fait du couvercle : à la réouverture, l'écran
  revient tel que réglé.
- **Réglages de l'écran choisi**, en rangées de réglage : Allumé (interrupteur, inactif s'il ne reste que cet écran
  allumé, avec l'infobulle « Le dernier écran allumé ne peut pas être éteint ») ; Résolution (menu déroulant, la native
  marquée « native ») ; Fréquence (menu déroulant des fréquences de la résolution choisie) ; Échelle (contrôle segmenté) ;
  Rotation (contrôle segmenté 0°, 90°, 180°, 270°).
- **Dialogue de confirmation** (choisi par Nicolas contre le bandeau) : dialogue modal de la bible, voile sur la fenêtre
  Paramètres seulement, centré. Un anneau d'accent autonome qui se vide en 15 s, « Garder ce réglage ? », la phrase « <ce
  qui a changé>. L'ancien réglage revient dans N s. », boutons **Rétablir** (neutre) et **Garder** (principal). Échap
  rétablit, Entrée garde. Un nouveau changement pendant le compte à rebours le relance à 15 s, et Rétablir ramène à
  l'état d'avant le premier.
- **Identifier.** Un grand numéro, celui de la vignette, s'affiche quelques secondes au centre de chaque écran réel (un
  calque par écran, D388), et les vignettes montrent le même numéro.
- **Recherche.** Le registre indexe Disposition, Résolution, Fréquence, Échelle, Rotation et Identifier.

### Aimantation et règles de position

- Lâchée, la vignette se pose contre le côté d'un autre écran allumé (gauche, droite, haut, bas) le plus proche de la
  position lâchée, sans recouvrir aucun écran ; sur ce côté, elle s'aligne au début, au centre ou à la fin de l'autre si
  elle en est proche, sinon elle garde son décalage, en chevauchant l'autre d'au moins une marge pour rester attenante.
- L'ensemble est ramené pour que son coin haut gauche soit en 0,0. Positions entières, en pixels logiques.
- Après un changement de taille (résolution, échelle, rotation, allumage), les écrans sont recollés pour qu'aucun ne se
  recouvre ni ne se détache ; un écran rallumé se pose à droite de l'ensemble.
- Un simple déplacement s'applique aussitôt et s'enregistre sans compte à rebours.

### Échelles proposées

Les valeurs 100, 125, 150, 175 et 200 %, mais seulement celles que Hyprland accepte pour la résolution choisie (la
largeur et la hauteur divisées par l'échelle tombent sur des entiers, au 1/120 près, à la façon d'omarchy). Une échelle
qui ne vaut plus après un changement de résolution est ramenée à la plus proche des valeurs permises.

### Fichier d'état

`~/.local/state/dunei/ecrans.lua`, propre à la machine, hors du dépôt, écrit seulement par la coque, à la confirmation
(ou aussitôt pour un déplacement), de façon atomique (fichier temporaire puis renommage). Un fichier de données Lua, qui
renvoie une table, lu par le module avec `loadfile` dans un environnement vide (aucune fonction n'y est appelable) :

```lua
return {
  version = 1,
  ensembles = {
    ["Lenovo Group Limited 0x403D|WOR TERRA 6422W WLCD1003237"] = {
      ["Lenovo Group Limited 0x403D"] = { mode = "1920x1200@60", x = 0, y = 0, echelle = 1.25, rotation = 0, allume = true },
      ["WOR TERRA 6422W WLCD1003237"] = { mode = "1680x1050@60", x = 1536, y = 0, echelle = 1, rotation = 0, allume = true },
    },
  },
}
```

- La clé d'un ensemble est la liste triée des descriptions de ses écrans, jointes par `|`. Deux écrans de même
  description (sans numéro de série) se distinguent en ajoutant leur port à la description : seul cas où un port entre
  dans une clé.
- Un ensemble absent du fichier garde les règles actuelles (fichier machine, puis `auto-right`) ; la page montre alors
  l'agencement présent, et le premier changement crée l'entrée.
- Fichier absent, illisible ou de version inconnue : le module l'ignore avec un message dans le journal de Hyprland, et
  les règles actuelles valent.

### Module Lua `modules/agencement.lua`

- Chargé dans `hyprland.lua` après `machine` et avant `couvercle`. Il lit le fichier d'état, calcule la clé de
  l'ensemble branché (écrans désactivés compris : un écran interne éteint par le couvercle reste dans l'ensemble), et
  émet une règle `hl.monitor` par écran de l'agencement trouvé, `output = "desc:<description>"`.
- Il réévalue l'ensemble sur `monitor.added` et `monitor.removed`, **avant** que `couvercle` ne réévalue : le couvercle
  appelle le moteur, ou les deux s'enchaînent dans un seul gestionnaire, pour que l'ordre ne dépende pas de l'ordre
  d'inscription des écouteurs.
- **Changement d'ensemble.** Les règles émises pour l'ensemble précédent restent en mémoire de Hyprland. Quand
  l'ensemble change et que des règles du moteur ou de la page ont été émises pour le précédent, le moteur demande un
  `hyprctl reload`, qui repart des règles du dépôt et réapplique l'agencement du nouvel ensemble ; sinon il émet
  directement celles du nouvel ensemble. Un ensemble sans agencement retrouve ainsi exactement les règles actuelles.
- **Le couvercle l'emporte** : capot fermé avec un autre écran actif, le moteur n'allume jamais l'écran interne, même si
  l'agencement le dit allumé.
- Un agencement qui éteindrait tous les écrans branchés n'est pas appliqué.

### Application à chaud, compte à rebours et retour en arrière

- **Un essai à la fois.** La page tient deux états : l'agencement confirmé (celui du fichier) et l'agencement en essai.
  Un déplacement hors essai s'applique et s'écrit aussitôt. Un déplacement pendant un essai rejoint l'essai : il ne
  s'écrit pas, relance le compte à rebours à 15 s, et « Rétablir » l'annule avec le reste.
- **Essai interrompu.** Un rechargement venu d'ailleurs (le couvercle recharge à la réouverture du capot) ou un
  changement d'ensemble pendant le compte à rebours rétablit de fait l'agencement confirmé : la page ferme le dialogue,
  arrête le minuteur et relit l'état ; « Garder » ne peut jamais écrire un réglage que les écrans n'affichent plus.
- La coque applique un réglage par `hyprctl eval` des mêmes `hl.monitor` que le module émettrait, pour tous les écrans
  de l'ensemble (un déplacement peut bouger les autres), puis rafraîchit `Hyprland.refreshMonitors()` et relit
  `hyprctl monitors all -j`.
- **Retour en arrière par rechargement.** Le fichier d'état n'est écrit qu'à la confirmation : un `hyprctl reload`
  efface les règles évaluées et réapplique l'agencement enregistré, donc l'ancien réglage. Avant tout réglage risqué,
  la coque arme un minuteur hors d'elle-même, `systemd-run --user --unit=dunei-ecrans-retour --on-active=15s hyprctl
  reload` ; **Garder** écrit le fichier puis arrête le minuteur, **Rétablir** l'arrête et recharge aussitôt. Si la coque
  plante, le minuteur recharge quand même.
- **Déplacement seul** : appliqué par `eval`, écrit aussitôt, sans minuteur.
- L'IPC de la coque (`qs -c dunei ipc call …`) expose l'application, la confirmation et le retour, pour les essais.

## Décisions de Claude, à vérifier par Nicolas

- Le retour en arrière se fait par `hyprctl reload` plutôt qu'en réémettant l'ancien réglage : un seul chemin, sûr même
  si la coque est tombée. Un rechargement réapplique toute la configuration, ce qui reste sans effet visible hors des
  écrans changés.
- Le minuteur est une unité transitoire de systemd (`systemd-run --user`), sans script ni service à installer.
- Le fichier d'état est un fichier de données Lua plutôt que du JSON : Hyprland n'a pas de lecteur JSON, et la coque
  l'écrit sans peine.
- Un changement d'ensemble après des règles émises passe par un rechargement plutôt que par des règles de repli.
- Un essai interrompu par un rechargement ou un branchement se clôt comme un « Rétablir ».
- Échelles limitées à cinq valeurs de 100 à 200 %, filtrées par la résolution.
- Positions ramenées en 0,0 pour l'ensemble, sans écran de référence.

## Ce qui reste à l'exécutant

- Le découpage QML : composant du plan (candidat à la bible, couche 1), dialogue modal dans la fenêtre Paramètres
  (absent de la coque : à créer d'après la bible, « voile sur sa fenêtre parente seulement »), état des écrans (lecture
  de `hyprctl monitors all -j` par `Process`).
- L'écriture atomique du fichier depuis QML, et la sérialisation de la table.
- La forme exacte de la commande `eval` (une seule commande pour tous les écrans, échappement des descriptions).
- Les essais : moteur Lua sur un Hyprland imbriqué avec deux sorties sans tête (banc imbriqué), aimantation et échelles
  en tests unitaires JavaScript, page en coque d'essai ; recensement des règles et modules (`test_hyprland_entry`).
- Les cotes du plan et des vignettes, en jetons ; le recadrage animé du plan.

## Épreuves (18 décembre 2026)

Relevées sur un Hyprland 0.57.2 imbriqué à deux sorties sans tête, et dans ses sources
(`src/config/shared/monitor/MonitorRuleManager.cpp`, `src/output/Monitor.cpp`, étiquette v0.57.2).

- **Préséance des règles.** Hyprland parcourt ses règles d'écran de la dernière à la première et prend la première
  qui correspond, qu'elle vise un port ou une description : la règle `desc:` du module, déclarée après le fichier
  machine, l'emporte sur sa règle `eDP-1`. Une règle nouvelle remplace celle qui porte exactement le même sélecteur et
  passe en fin de liste : la règle du couvercle (`eDP-1`, désactivé) remplace celle du fichier machine et vient après
  celle du module, donc elle l'emporte. Les sorties sans tête n'ont pas de description : ce point n'a pas pu
  s'éprouver sur le banc, la source en fait foi.
- **Sélecteur `desc:` par préfixe.** `desc:X` vaut pour tout écran dont la description commence par `X`. Deux écrans
  de même description ne peuvent donc pas se distinguer par `desc:` : pour eux, le module vise le port, comme
  la clé de l'ensemble. Il le vise aussi pour un écran dont la description commence celle d'un autre écran branché ; la
  clé garde alors la description (D393).
- **Écrans désactivés.** `hl.get_monitors()` ne rend que les écrans actifs ; `hl.get_monitors({ all = true })` rend
  aussi les écrans désactivés, avec le champ `enabled` à faux. Les champs `disabled` et `description` n'existent pas
  sous ces noms pour un écran désactivé sur le banc (`description` est vide pour une sortie sans tête, présente pour
  un vrai écran). Le module lit `hl.get_monitors({ all = true })` et `enabled`.
- **`eval` et `require`.** `hyprctl eval` s'exécute dans l'état Lua de la configuration : `require` y rend la même
  table que celle des modules chargés. La coque peut donc appeler `require("modules.agencement").appliquer(...)`.
- **Rechargement.** `hyprctl reload` efface les règles posées par `eval` (échelle, extinction) et recrée l'état Lua
  entier : variables globales et `package.loaded` repartent à zéro, puis `hyprland.lua` repasse. L'état du module
  (`emis`, clé courante) repart donc vide après chaque rechargement, sans risque de boucle.

## Documentation

Bible (composant du plan, dialogue modal de Paramètres), carnet (agencement, fichier d'état, `modules/agencement.lua`,
dans la section des écrans), backlog L2-102, notes de direction, journal (décision de L2-102).

## Historique des versions

| Version | Date | Changement |
| --- | --- | --- |
| 0.1 | 2026-12-18 | Première version : approche A, maquette v1 validée, confirmation par dialogue, agencement par ensemble d'écrans |
| 0.2 | 2026-12-18 | Relecture d'exécutant : essai et état confirmé, essai interrompu, changement d'ensemble par rechargement, écran interne capot fermé |
| 0.3 | 2026-12-18 | Épreuves du banc et des sources : préséance des règles, `desc:` par préfixe, écrans désactivés, `eval` et `require`, rechargement |
| 1.0 | 2026-12-19 | Livrée, recette validée. Écarts : minuteur précis à 100 ms et retour par la coque à l'échéance, couvercle lu par le module au moment d'appliquer, écran interne compté capot fermé, seconde lecture à 200 ms (D390, D391) |
| 1.1 | 2026-12-19 | Suites de la relecture (L2-103, D393) : port pour une description qui en commence une autre, fichier d'état relu avant l'écriture et copié s'il est illisible |
