# Zone d'état des applications tierces (L2-15) — conception

Version 0.5 — 2026-12-03

## Intention

Certaines applications vivent en arrière-plan et posent une icône dans la « zone d'état » de la barre pour qu'on
les retrouve fenêtre fermée. Sur `caladan`, ce sont Steam et Bitwarden. Aujourd'hui, personne sur le bus de session
ne tient le rôle de veilleur `org.kde.StatusNotifierWatcher` : leurs icônes n'ont nulle part où s'inscrire, et une
application réduite dans la zone d'état n'est plus joignable qu'en la relançant.

Nicolas veut que ces icônes trouvent leur place dans la barre de DuneI, avec leur menu, **rendu par la coque dans un
popover DuneI** et non par le menu natif de Qt, qui serait le seul élément de la coque hors de la bible tant que le
thème de plateforme (L2-49) n'est pas réglé.

## Objectifs

- La coque tient le veilleur StatusNotifierItem : toute application qui publie une icône SNI s'y inscrit.
- Chaque icône tierce paraît dans la barre, à gauche des indicateurs système, dans ses couleurs d'origine.
- Un clic, gauche ou droit, ouvre le menu de l'application dans un popover DuneI ancré sous l'icône. La molette est
  transmise à l'application.
- Le menu montre libellés, icônes, séparateurs, lignes désactivées, cases à cocher et boutons radio ; ses sous-menus
  s'ouvrent en pile dans le même popover.
- Le menu se pilote au clavier : flèches, Entrée, Échap.
- Une demande d'attention se signale par la boule de la pastille de la cloche, en haut à droite de l'icône, à l'encre
  de la barre (voir « Demande d'attention » plus bas).
- Chaque changement visible s'anime (mémoire « Animer chaque état ») : arrivée et départ d'une icône, ouverture du
  menu, passage d'un niveau de menu à l'autre, pastille d'attention.

## Non-objectifs

- Les infobulles au survol d'une icône tierce : elles viendront avec L2-21.
- Le protocole XEmbed (icônes X11 d'avant SNI) et `xembedsniproxy` : aucune application de Nicolas n'en dépend, et
  ce mandataire fait planter Quickshell (bogue #1129).
- Le lancement automatique de Steam ou de Bitwarden à l'ouverture de session : seule la contrainte d'ordre est
  posée ici (voir « Ordre de démarrage »).
- Le menu natif de Qt (`QsMenuAnchor`, `display()`), écarté par Nicolas.
- Un repli de la rangée derrière un chevron : avec deux ou trois applications, il cacherait plus qu'il n'aiderait.
  On y reviendra si la rangée s'allonge.

## Anti-objectifs

- Une icône tierce redessinée, recolorée ou uniformisée : la bible les déclare intouchables (§ Icônes, « Marques
  tierces »).
- Un menu dont l'apparence trahit Qt ou GTK au milieu de la coque.
- Un clic qui ne fait rien : c'est précisément ce que produirait la règle « clic gauche = activer » sur Steam.
- Une table d'exceptions par application à entretenir.
- Une coque qui plante ou se fige parce qu'une application tierce publie un menu malformé ou lent.

## Épreuve sur la machine (3 décembre 2026)

Une coque de sonde jetable (Quickshell 0.3.2) a tenu le veilleur, face à un élément SNI factice écrit en Python
(`Gio`) puis à Steam 1.0.0.87 et Bitwarden 2026.3.1, installés pour l'occasion (`multilib` activé).

| | Steam | Bitwarden |
|---|---|---|
| Bibliothèque | libayatana-appindicator, chemin `/org/ayatana/NotificationItem/steam` | Electron (Chromium), `Id` = `chrome_status_icon_1` |
| Titre | « Steam » | vide ; le nom n'est que dans l'infobulle, « Bitwarden » |
| Icône | `image://icon/steam_tray_mono?path=~/.local/share/Steam/public`, se charge (24 × 24) | pixmap `image://qspixmap/…`, se charge (16 × 16) |
| `ItemIsMenu` | propriété absente, lue « faux » | faux |
| `Activate` | **refusé** (« No such method ») ; Quickshell avale l'erreur sans rien dire à QML | affiche ou masque la fenêtre |
| Menu | 16 entrées sur un niveau : cinq jeux récents, Store, Library, Community, Friends, Settings, Big Picture, SteamVR, Exit Steam, en quatre groupes | Show / Hide, Lock vault, séparateur, Exit |

Autres constats :

- `QsMenuOpener` charge l'arbre entier (`GetLayout` à profondeur -1) : un sous-menu s'ouvre sans nouvel aller-retour
  vers l'application. Le chargement reste asynchrone : les enfants arrivent après l'ouverture.
- Un `triggered()` sur une case à cocher envoie « clicked » ; l'application publie `LayoutUpdated` et la coque relit
  le menu d'elle-même : l'état de la case suit.
- `NeedsAttention` avec une icône d'attention **nommée** bascule l'icône sans plantage. Le plantage signalé (#1007),
  qui concerne une icône d'attention en **pixmap**, a été éprouvé ensuite : l'élément factice a basculé douze fois
  entre `Active` et `NeedsAttention`, son icône rechargée dans une `Image` à chaque fois, sans plantage. L'adresse de
  l'image (`image://qspixmap/…`) ne change pas d'un état à l'autre : on ne compte pas sur l'icône pour signaler
  l'attention, la pastille s'en charge.
- Quand le veilleur disparaît puis revient (redémarrage de la coque), Steam et Bitwarden se réinscrivent seuls.
- Bitwarden ne publie son icône qu'avec l'option « Enable tray icon » (App settings, all accounts), désactivée par
  défaut.

## Approches considérées

### Rendu du menu

- **A. Popover DuneI (retenue par Nicolas).** La coque lit le menu DBusMenu par `QsMenuOpener` et le dessine avec
  ses propres composants, dans la fenêtre unique des popovers. Cohérent avec tout le reste ; il faut gérer soi-même
  séparateurs, cases, sous-menus et clavier.
- B. Menu natif par `QsMenuAnchor`. Presque gratuit, mais au style du thème Qt de plateforme, non réglé (L2-49).

### Sous-menus

- **A. Pile (retenue par Nicolas).** Le sous-menu remplace le menu dans le même cadre : la page glisse, un en-tête
  « ‹ parent » ramène en arrière, Échap remonte d'un niveau. Une seule surface, de taille constante pendant le
  glissement ; le choix de caelestia, end-4 et DankMaterialShell.
- B. Cascade. Une fenêtre de calque par niveau, placement aux bords, fermeture en chaîne ; noctalia l'a écrite en QML
  puis réécrite en C++.
- C. Dépliage sur place. La hauteur du popover varie pendant le mouvement : contraire à la règle de surface
  constante (D132, D134).

### Clic sur l'icône

- **A. Menu partout (retenue par Nicolas).** Clic gauche ou droit : le menu. Prévisible, sans exception ; comme les
  icônes de la barre de menus de macOS. Pour Bitwarden, « Show / Hide » est la première ligne du menu.
- B. Activer, avec une table d'exceptions (Steam). Fidèle à chaque application, mais la table s'entretient et une
  nouvelle application qui refuse l'activation ne fait rien tant qu'on ne l'y ajoute pas.
- C. Menu au clic gauche et droit, activation au clic du milieu. Geste rarement découvert.

## Conception

### Service

`Quickshell.Services.SystemTray` (Quickshell ≥ 0.3) tient le veilleur dès que la coque lit `SystemTray.items` ;
aucun paquet ni démon de plus. La coque principale est la seule à le lire : les coques d'essai qui chargent la barre
doivent pouvoir s'en passer (voir « Tests »), sans quoi deux coques se disputeraient le nom du veilleur.

### Module `coque/ZoneEtat/`

Un module neuf (mémoire « Module de coque neuf » : liens `essai/` partout où il est chargé, Barre comprise) :

- **`EtatZone`** — modèle des icônes à afficher, tiré de `SystemTray.items`. Il expose, pour chaque élément, la
  référence `SystemTrayItem`, son **nom** (`title`, sinon `tooltipTitle`, sinon `id`), son icône et son attention
  (`status === NeedsAttention`). Les éléments passifs restent affichés (décision de Nicolas : c'est son seul accès à
  Steam fenêtre fermée). Un élément sans menu (`hasMenu` faux) reste affiché : un clic l'active alors
  (`activate()`), seul cas où l'activation sert. Ordre : celui de l'arrivée.
- **`IconeTierce`** — une icône de la rangée : l'image de l'application en `Theme.icons.sizes.dense` (16 px),
  intacte, jamais recolorée. La couleur d'état, qui porte le survol des glyphes, ne peut pas toucher une image
  tierce ; choix de Nicolas à la maquette (variante R2) : **opacité 82 % au repos, pleine au survol, à l'appui et
  menu ouvert**, au ressort `state` ; menu ouvert, l'icône descend de `icon_travel_px` (3 px) au ressort `overlay`,
  comme les glyphes. Une **ombre légère** détache l'image du fond d'écran : décalage vertical 1 px, flou 1,5 px, noir
  à 45 %. **Demande d'attention** : la pastille de la cloche, sous sa forme sans nombre (une application tierce n'en
  donne pas) : la boule de `Theme.cloche.boule` (8 px), posée en (`bouleX`, `bouleY`) = (10, −2) depuis le coin haut
  gauche de l'image, à l'encre de la barre (`Theme.texteBureau`), avec le mouvement de `PastilleCloche` (fondu et
  échelle au ressort `state`). Molette : `scroll(delta, false)`.
- **`PopoverZone`** — un `Overlay` hébergé (`heberge: true`, `famille: "contextuel"`, `exclusif: true`) **par icône
  tierce**, créé avec elle (Instantiator sur le modèle d'`EtatZone`) et ajouté à la liste `popovers` de
  `HotePopovers`, qui devient dynamique. Un seul popover est ouvert à la fois, et le passage du menu de Steam à celui
  de Bitwarden, ou d'un menu tiers au popover du son, est la transformation du cadre décrite par la bible
  (« Un passage est une transformation de la même surface »). *Choix du concepteur* : `CadrePopovers` ne retient
  l'ancre que lorsque l'Overlay courant change ; un popover unique qui changerait d'ancre resterait sous l'ancienne
  icône. Un Overlay par icône s'appuie sur ce comportement au lieu de le modifier. Un Overlay dont l'icône part
  alors qu'il est ouvert se ferme d'abord.
- **Fermeture** : celle des autres popovers de la barre (clic ailleurs, Échap, fermeture différée de D108 au départ
  du pointeur, retenue tant que le clavier navigue dans le menu, comme les autres popovers le font pour leurs
  contrôles).

### Le menu

- **En-tête** : l'icône de l'application (20 px, intacte, avec la même ombre légère que dans la barre : au jour,
  elle détache les icônes claires comme celle de Steam) et son nom en graisse moyenne, selon la règle d'en-tête des
  popovers de la barre.
- **Lignes** : composants de la bible (`Liste`, `Rangee`, `Separateur`, `Case`, `Radio`), au gabarit du popover
  sobre (compact, actions en texte, lignes de 28 px). Curseur : **la plaque d'accent de la `Liste`** (variante C1,
  choisie par Nicolas à la maquette), qui glisse d'une ligne à l'autre. Une
  ligne désactivée est grisée et ne prend pas le curseur. L'icône de ligne (`icon`) s'affiche quand l'application en
  fournit une.
- **Clic sur une ligne** : `entry.triggered()`, puis fermeture du popover. Une case ou un bouton radio ne ferme pas
  le popover : son état suit la relecture du menu, comme dans une liste de réglages. Une ligne à enfants
  (`hasChildren`) pousse le sous-menu.
- **Pile** : deux `QsMenuOpener` au plus, la racine et le sommet (méthode de DankMaterialShell). Pousser un niveau
  glisse la page vers la gauche au ressort `navigate`, l'en-tête devient « ‹ » suivi du libellé parent ; revenir
  glisse vers la droite. Le cadre garde la largeur du popover (288 px, D105) ; sa hauteur suit le niveau affiché par
  la transformation du cadre, jamais par un redimensionnement du calque (D132).
- **Chargement asynchrone** : les enfants arrivent après l'ouverture. Le cadre prend sa hauteur quand les lignes
  sont là ; un menu qui ne contient que des séparateurs, ou rien, montre une ligne grisée « Aucune action ». À chaque
  poussée, appeler `updateLayout()` sur le menu poussé.
- **Bogue #1438** : une mise à jour partielle d'une entrée remet `buttonType` à `None` et `hasChildren` à faux. Le
  rendu ne garde pas l'ancien type en cache, mais une relecture complète (`updateLayout()`) suit chaque clic sur une
  case ou un bouton radio, pour que la case ne disparaisse pas.
- **Clavier** : la liste est l'unique arrêt ; flèches haut et bas, Entrée active la ligne, flèche droite ou Entrée
  pousse un sous-menu, flèche gauche ou Échap remonte d'un niveau ; Échap à la racine ferme le popover.
- **Mouvement réduit** : la page change par un fondu court, sans glissement (bible, « Mouvement réduit »).

### La barre

- La rangée des icônes tierces ouvre la partie droite de la barre : elle se pose **avant la cloche**, premier des
  indicateurs système (ordre actuel : cloche, batterie, jour/nuit, réseau, VPN, Bluetooth, audio, réglages). Un
  **filet vertical** la sépare de la cloche (choix de Nicolas à la maquette) : 1 × 14 px, à l'encre de la barre
  (`Theme.texteBureau`) à 35 % d'opacité, à 4 px de chaque voisin en plus du pas des indicateurs. Rangée vide : ni
  icône ni filet ; le filet paraît et disparaît en fondu avec la première et la dernière icône. Les icônes tierces se trouvent ainsi à gauche de tous les indicateurs système, comme Nicolas l'a validé.
- Une icône qui arrive grandit de zéro à sa largeur et paraît en fondu, au ressort `state` ; une icône qui part fait
  l'inverse. Les indicateurs voisins glissent avec la rangée (mémoire « Repeater lié à un nombre » : modèle
  synchronisé, pour animer une arrivée sans recréer les autres).
- **Masque de saisie** : une `Region` couvre la rangée entière (icônes contiguës), suivant sa position cumulée comme
  les autres (D100), mise à zéro quand la rangée est vide.

### Ordre de démarrage

libappindicator (Steam) bascule sur XEmbed, invisible sous Wayland, s'il ne trouve aucun veilleur au lancement. Toute
application lancée automatiquement à l'ouverture de session doit donc l'être **après** la coque. Le carnet consigne
la règle ; aucune application n'est lancée automatiquement aujourd'hui.

### Tests

- Un élément SNI factice en Python (`Gio`, déjà présent) rejoint `tests/` : icône nommée, titre vide et nom dans
  l'infobulle, menu à deux niveaux, séparateur, ligne désactivée, case à cocher, demande d'attention, activation
  refusée. Les tests tuent son groupe de processus (mémoire « Faux binaires orphelins »).
- Le veilleur se tient sur un bus de session propre à l'essai, un `dbus-daemon --session --fork` lancé pour chaque
  classe de tests (`BusPrive.setUpClass`) et tué à sa fin, pour ne jamais prendre le nom du veilleur de la coque
  réelle ni voir les vraies applications.
- Essais de coque (`skipUnless` Wayland et qs) : arrivée et départ d'une icône, ouverture du menu, contenu des
  lignes, pile, clavier, case qui suit son état, masque de saisie.
- Recette à l'écran sur Steam et Bitwarden, avec captures de la barre et des deux menus comparées à la maquette
  (mémoire « Maquette contre écran »).

### Maquette

Validée par Nicolas le 3 décembre 2026 : `.superpowers/preview/zone-etat/index.html` (variantes R2 et C1, ombre
légère, filet à 35 %, pastille de la cloche). Avant le code, une maquette HTML de la rangée et des deux menus réels (Steam, Bitwarden), au jour et à la nuit, avec
un niveau de sous-menu factice, validée par Nicolas à l'écran (aperçus dans `.superpowers/preview/`, Firefox isolé).

### Documentation

Backlog (L2-15), journal (décisions de cette fiche), carnet (installation de Steam, Bitwarden et `multilib`, option
de Bitwarden, règle d'ordre de démarrage), bible (popover de la zone d'état, rendu d'une icône tierce dans la
barre), notes de direction.

## Écarts acceptés à la construction

Relevés pendant l'exécution du plan et acceptés à la relecture ; la conception ci-dessus reste celle de la fiche, sauf sur ces
points (D309, D311, D312) :

- **Popover porté par le délégué de la rangée.** Le `PopoverZone` de chaque icône est instancié par le délégué de `RangeeZone`,
  non par un `Instantiator` sur le modèle d'`EtatZone` : il naît et meurt avec son icône, sans pont supplémentaire.
- **Hauteur de ligne de 28 px.** Le plan prévoyait 32 px ; la fiche et la maquette validée l'emportent.
- **Jeton `tierce`.** L'ombre de l'image tierce (noir à 45 %, décalage vertical de 1 px, flou de 1,5 px) est le jeton `[tierce]`
  de `tokens.toml`, le même au jour et à la nuit, généré dans `coque-tokens.json` et lu par `Theme.tierce`. Aucune valeur ne s'écrit
  ailleurs.
- **Composant `ImageTierce`.** Le bloc « image intacte et ombre » est un composant partagé par `IconeTierce` (barre) et `MenuZone`
  (en-tête du menu), au lieu d'être recopié.
- **Suivi de l'ancre par `CadrePopovers`.** La fiche disait que le cadre ne retient l'ancre que lorsque l'`Overlay` courant
  change. Une icône qui arrive ou part décale ses voisines : tant qu'un popover est affiché, le cadre et son contenu suivent
  l'ancre qui bouge, au ressort `overlay`, sans redimensionner le calque. `CadrePopovers` passe à un `ListModel` synchronisé.
- **Boule d'attention pleine.** La boule de la pastille ne suit pas l'opacité de 82 % de l'icône. Le départ d'une icône se fait
  en fondu, et le filet quitte la région de saisie.
- **Molette accumulée.** Le reste d'un delta inférieur à un cran est cumulé ; `scroll` n'est appelé qu'avec un entier non nul.

Restent à l'écran, ou différés (backlog L2-89) : l'ouverture d'une icône tierce au clavier (la propriété `auClavier` n'est jamais
câblée), le signe de la molette et les infobulles avec L2-21.

## Laissé au constructeur

- Le découpage entre `ElementBarre` réutilisé et un dérivé `IconeTierce`.
- La règle d'en-tête exacte, reprise des popovers existants.

## Historique des versions

| Version | Date | Changement |
|---|---|---|
| 0.1 | 2026-12-03 | Première version, après épreuve sur Steam et Bitwarden. |
| 0.2 | 2026-12-03 | Relecture de constructeur : un Overlay par icône pour le passage du cadre, rangée avant la cloche, épreuve de l'attention en pixmap, fermeture des popovers. |
| 0.3 | 2026-12-03 | Choix de la maquette : opacité et ombre de l'icône tierce, filet de séparation, pastille de la cloche, plaque d'accent des lignes. |
| 0.4 | 2026-12-03 | Écarts acceptés à la construction : popover porté par le délégué, lignes de 28 px, jeton `tierce`, composant `ImageTierce`, suivi de l'ancre par `CadrePopovers`. |
| 0.5 | 2026-12-03 | Relecture finale : la demande d'attention est la boule de la cloche, non une pastille d'accent ; le bus privé des essais est un `dbus-daemon` par classe, non `dbus-run-session`. |
