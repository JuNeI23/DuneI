# Suites du popover Bluetooth et recherche Wi-Fi partagée — fiche de conception

Version 1.2 · 6 décembre 2026 · éléments L2-57 et L2-53 · branche `feat/suites-bluetooth`

## Intention

L2-57 rassemble les défauts relevés par la relecture finale du popover Bluetooth (L2-14), et L2-53 un doublon de code
relevé par celle du popover réseau (L2-11). Nicolas les a choisis le 4 décembre 2026 comme étape suivante. Aucun ne
change l'aspect des popovers : il s'agit de les rendre sûrs (un clic vise le bon appareil, un appairage interrompu ne
laisse aucun processus derrière lui), justes (un micro se dit connecté, un échec a la couleur d'un échec) et moins
coûteux (le popover ne relit plus tous les appareils à chaque signal).

## Objectifs

1. L'exécutable d'appairage ne laisse jamais de descendant vivant après sa fin, qu'il soit interrompu, terminé ou tué
   net, et sans jamais toucher au groupe de processus de son appelant.
2. L'exécutable accepte une adresse en minuscules jusqu'au bout, sondes D-Bus comprises.
3. Un micro Bluetooth (icône BlueZ `audio-input-*`) se dit connecté dès que PipeWire a son entrée, et un clic sur un
   micro connecté le déconnecte.
4. Une ligne ne glisse jamais sous le pointeur : les listes du popover Bluetooth se figent tant que le pointeur les
   survole, comme la page Wi-Fi.
5. Oublier un appareil purge tout ce que la coque suivait pour lui : aucun « Connexion impossible » ne surgit 20 s plus
   tard pour un appareil oublié.
6. Un échec d'appairage ou de connexion s'affiche en `color.error`, comme tous les autres échecs de la coque.
7. Une ligne détruite en pleine animation de son indicateur d'activité ne lève plus d'erreur.
8. L'état Bluetooth suit les appareils par l'`ObjectModel` de Quickshell, sans recréer ses objets de suivi à chaque
   signal et sans recherche linéaire par ligne.
9. La relance du balayage Wi-Fi et sa borne ne sont écrites qu'une fois, dans `Jonction`.

## Hors du périmètre

- **Écouteurs LE Audio seuls.** Ils restent forcés en `bredr`, donc introuvables. Nicolas n'en a pas et n'en prévoit
  pas ; choisir le transport exigerait de lire les services annoncés par l'appareil, et une erreur ferait appairer le
  Bose NC 700, appareil double, en LE : la panne de D107. Ce point part au backlog, dans une ligne neuve « à éprouver
  avec un appareil ».
- **Recherche Bluetooth partagée entre écrans (un compteur de demandes).** Close sans code : un seul popover est ouvert
  à la fois, tous écrans confondus (`exclusif: true`, `Overlays.ouvrir`), et Paramètres n'a pas de page Bluetooth.
  Deux demandes simultanées sont impossibles aujourd'hui. Le journal le consigne ; le point se rouvrira avec une page
  Bluetooth de Paramètres, si elle vient.
- Les appareils à code (L3-09) et une page Bluetooth dans Paramètres.
- L'indicateur de recherche allumé pendant l'appairage : l'exécutable lance sa propre recherche, `discovering` est vrai,
  et le popover le montre. C'est exact et reste tel quel.

## Ce qui serait un échec

- Un appairage du Bose NC 700 qui ne marche plus, ou qui passe en LE.
- Un nettoyage qui tue la coque ou un autre processus de son groupe (un `kill 0` lancé depuis le groupe de la coque).
- Un popover plus lent à l'ouverture, ou une liste qui n'anime plus ses arrivées.
- Un changement visible de la recherche Wi-Fi : D326 et D335 restent vrais à l'identique.

## Contraintes

- Bible de design : sémantiques d'erreur, d'avertissement et de succès (chapitre des couleurs, ligne 150 de la version
  actuelle) ; chapitre 7 et annexe E pour le popover Bluetooth.
- Décisions en vigueur : D107 (popover Bluetooth, transport `bredr` pour l'audio, exécutable d'appairage), D278
  (`setpriv --pdeathsig TERM`, précédent de `Relance.qml`), D326 et D335 (« Actualiser » pendant une recherche), D329
  (recherche Bluetooth au bouton, 10 s).
- Règles du projet : chaque fonction commentée (titre, rôle, entrées, sorties, erreurs, dépendances), code minimal,
  agnostique de la machine. `generated/` ne s'édite jamais.
- Tests : seuls les modules touchés en cours de travail, la suite complète une fois avant la PR. Un test de script tue
  son groupe de processus, sinon des orphelins atteignent les vrais outils.

## Épreuves sur `caladan` (5 décembre 2026)

- `bluetoothctl info 4c:87:5d:a2:58:8a` répond : l'outil accepte les minuscules. Seul le chemin D-Bus que construit le
  script (`/org/bluez/hci0/dev_4C_87_…`) exige des majuscules ; la sonde `audio()` échoue donc toujours sur une adresse
  en minuscules, et l'appairage `bredr` sort en 2.
- Un `bluetoothctl scan on` tué par SIGKILL : `Discovering` repasse à faux aussitôt. BlueZ libère la recherche de son
  client mort, et la documentation de l'API des agents de BlueZ dit de même des agents d'une application qui quitte le
  bus. Le danger d'un `bluetoothctl` survivant est donc qu'il continue sa séquence (recherche, appairage, connexion),
  et non qu'il laisse un état durable dans BlueZ.
- WirePlumber nomme les sources Bluetooth `bluez_input.<adresse, tirets bas>.<…>` et les sorties
  `bluez_output.<adresse, tirets bas>.<…>` (documentation de WirePlumber, règles `monitor.bluez.rules`).
- Quickshell, d'après sa documentation (0.3.1) et le source de la version 0.3.2-1 installée sur `caladan` :
  `running: false` envoie SIGTERM ; un `Process` est tué quand la coque meurt ou recharge sa configuration ; `signal()`
  ne vise que le processus lancé, pas ses descendants. Le signal envoyé au rechargement n'est pas documenté ; le
  source montre un SIGKILL (`Process::~Process`, D340).

## Approches

### Nettoyage de l'exécutable d'appairage

- **A, groupe propre et piège.** Le script vit dans son propre groupe de processus et, sur INT, TERM ou HUP, tue tout
  ce groupe et efface son fichier temporaire. Couvre l'arrêt demandé et le rechargement s'il passe par TERM ; ne
  couvre pas une coque tuée net.
- **B, liaison au parent.** `setpriv --pdeathsig TERM` sur `bluetoothctl` : le noyau le termine dès que le script meurt,
  quel que soit le signal reçu par le script.
- **C, les deux — retenue.** Le piège fait le ménage propre (fichier temporaire, descendants), la liaison est le filet
  pour un script tué net. Deux ou trois lignes de plus que A ou B seuls.

### Suivi des appareils

- **A, suivi léger — retenue.** L'`Instantiator` de `EtatBluetooth` prend pour modèle l'`ObjectModel`
  (`adaptateur.devices`) lui-même : ses objets de suivi ne sont plus recréés à chaque signal. Un index par adresse,
  calculé une fois par changement de la liste, remplace les recherches linéaires du popover. Le tri reste en JS
  (`bluetooth.js`).
- **B, suivi complet.** Le popover tient son propre modèle par `objectInsertedPost` et `objectRemovedPre`. Plus de code,
  et le tri doit tout de même relire les propriétés des appareils : le gain ne paie pas la complexité.

### Recherche Wi-Fi

- **`Jonction` — retenue.** Chaque vue (popover réseau, page Wi-Fi) a déjà sa `Jonction` et l'appelle à chaque
  changement de la liste des réseaux (`actualiser()`), point d'accroche naturel pour finir un balayage. Chaque vue garde
  son indicateur, ce qui suffit.
- **`EtatReseau`.** Un état commun ferait voir au popover la recherche lancée par la fenêtre, et inversement ; le nom
  `balayage` y est déjà pris (« scanner actif ») et le gain n'est pas demandé.

Nicolas a validé C, A et `Jonction` le 5 décembre 2026, ainsi que le report de LE Audio.

## Conception

### 1. Exécutable `config/bin/dunei-bluetooth-appairer`

- **Adresse.** Normalisée en majuscules dès la lecture des arguments (`tr a-f A-F`), avant toute utilisation : sondes
  D-Bus, commandes de `bluetoothctl` et code de sortie. La validation accepte toujours les deux casses.
- **Groupe propre.** Le script s'assure d'être chef de son propre groupe de processus, par lui-même et quel que soit son
  appelant (coque, terminal, test), en gardant son code de sortie visible de l'appelant. Le moyen est laissé au
  constructeur ; `setsid --wait` est la piste naturelle, et un `exec setsid` sans attente est exclu, parce que
  l'appelant perdrait le code de sortie.
- **Piège.** Sur INT, TERM et HUP : tuer tous les autres membres du groupe, effacer le fichier temporaire, sortir avec
  le code conventionnel du signal (128 + numéro). Le piège EXIT actuel reste pour la fin normale. Le sous-shell qui écrit
  le résultat ne doit plus pouvoir recréer le fichier temporaire après le ménage.
- **Liaison.** `bluetoothctl` est lancé sous `setpriv --pdeathsig TERM`, comme la surveillance de `Relance.qml` (D278).
- **Inchangé.** Arguments (`<adresse> <auto|bredr|le>`), séquence (agent `NoInputNoOutput`, confiance, appairage,
  connexion jusqu'au profil audio, trois essais au plus), variables d'environnement d'essai et codes de sortie 0, 1, 2
  et 64.
- **Descendants.** Tous les descendants du script meurent avec lui, quel que soit le signal qu'il reçoit, SIGKILL
  compris : `bluetoothctl`, mais aussi le sous-shell qui lui écrit ses commandes et ses sondes. Un SIGKILL du script
  laisserait sinon cet écrivain vivant jusqu'à sa prochaine écriture dans le tube, soit jusqu'à une cinquantaine de
  secondes. Le script peut être restructuré au-delà des quelques lignes du piège si c'est nécessaire (choix de Claude,
  après la relecture de la fiche).
- **Coque.** Les enfants d'un `Process` restent dans le groupe et la session de `qs`, et rien ne les lie à sa mort :
  une coque tuée net laisserait l'appairage continuer. `EtatBluetooth` lance donc l'exécutable sous
  `setpriv --pdeathsig TERM`, comme `Relance.qml` sa surveillance (D278) ; le TERM reçu à la mort de la coque déclenche
  le piège. Au rechargement, Quickshell tue lui-même le processus suivi ; le signal employé n'est pas documenté, et les
  tests le relèvent.

### 2. Micro Bluetooth

- `bluetooth.js` : `audioPret` reçoit l'icône BlueZ et cherche `bluez_input.<adresse>.` pour une icône
  `audio-input-*`, `bluez_output.<adresse>.` pour tout autre `audio-*`. Un casque reste prêt par sa seule sortie, même
  quand il expose aussi une entrée (profil mains libres).
- `ICONES` gagne `audio-input-microphone`, dessiné par le glyphe Phosphor `microphone`. Le nom
  `audio-input-microphone` existe déjà dans `icones/correspondances.toml` (section `[audio]`) et y donne `laptop`, pour
  le micro intégré du popover son : cette correspondance ne change pas. Le micro Bluetooth passe par un nom à lui, ou par
  le nom existant `microphone-sensitivity-high` ; le constructeur choisit, sans toucher au popover son.
- `EtatBluetooth.pret` et le clic (connecter ou déconnecter) suivent d'eux-mêmes, puisqu'ils passent par `estConnecte`.
- Ce cas n'est éprouvé que sur des appareils simulés : la fiche, le journal et le backlog le disent.

### 3. Suivi des appareils

- `EtatBluetooth` : l'`Instantiator` de suivi des connexions prend `adaptateur.devices` pour modèle. Un index
  `adresse → appareil` est exposé et recalculé une fois par changement de `appareils`.
- `PopoverBluetooth` : `appareil(cle)` lit l'index au lieu d'un `find` ; `tri` ne relit que ce qu'il trie.
- La coque d'essai du popover fournit un faux état compatible : un tableau ne suffit plus si l'`Instantiator` exige un
  modèle ; le constructeur choisit le moyen le plus simple (un `ListModel`, un objet portant `values`, etc.).
- `Barre/Bluetooth.qml` lit l'adaptateur directement et n'est pas touché.
- Mesure avant et après, par IPC, sur une recherche de 10 s : nombre de réévaluations de `tri` et temps cumulé.
  L'objectif est une baisse, sans régression à l'ouverture du popover. Les chiffres vont au journal.

### 4. Listes figées sous le pointeur

- **Gel commun.** Le survol de l'une ou l'autre liste fige les deux, avec leur hauteur et l'en-tête « Mes appareils » :
  un appairage qui aboutit pendant que le pointeur attend sur « Appareils à proximité » ferait sinon grandir « Mes
  appareils » et glisser les voisins sous le pointeur. Le `HoverHandler` couvre donc l'ensemble des deux listes.
- **Toujours.** Le gel vaut à tout survol, pendant une recherche ou non, comme dans la page Wi-Fi : une connexion qui
  aboutit réordonne aussi « Mes appareils ».
- **Exception de la page Wi-Fi.** Comme `retenu` de `PageWifi` (`survol.hovered && promis === ""`), le gel se lève tant
  qu'une ligne est occupée par une demande de Nicolas (appairage, connexion, déconnexion) : l'appareil qu'il vient de
  choisir gagne sa place, et ce glissement est la suite de son propre clic.
- Formule de principe : `gel: panneau.deplie !== "" || (survolDesListes && !panneau.occupe)`.
- Au départ du pointeur, les listes se retrient et glissent au ressort, comme aujourd'hui à la fin d'un gel.
- Contrepartie assumée, identique à la page Wi-Fi : un appareil trouvé pendant que le pointeur est posé sur les listes
  n'apparaît qu'au départ du pointeur.
- Ces trois règles sont des choix de Claude, après la relecture de la fiche ; la recette les montre à Nicolas.
- **Appareil disparu pendant le gel** (relecture finale, D351). BlueZ retire ses appareils temporaires 30 s après une
  recherche : la ligne d'un appareil disparu pendant le gel reste en place, inerte, avec l'instantané de son nom, de son
  icône, de son statut et de son indicateur d'activité, et ne lance rien (clic, Entrée, chevron) ; elle se referme au
  dégel. Les lignes des appareils que Nicolas vient d'oublier, un ou plusieurs dans un même gel, se referment
  aussitôt. L'en-tête « Mes appareils » suit les lignes montrées, et paraît ou s'efface avec elles au ressort,
  l'espacement sous son titre compris. Arbitrage de Claude, montré à la recette.

### 5. Oubli d'un appareil

- `EtatBluetooth.oublier(appareil)` purge son suivi de connexion (`oublierConnexion`) avant `forget()`.
- Le popover efface l'échec affiché de cette adresse (`erreurs`).
- Un appairage en cours peut concerner un appareil qui porte déjà « Oublier » : dès que `pair` réussit, l'appareil
  passe dans « Mes appareils », pendant que l'exécutable le connecte encore, jusqu'à trois attentes de 10 s. La
  prémisse de la version 1.1, selon laquelle seul un appareil non appairé avait un appairage en cours, était fausse
  (relecture finale, D350).
- `EtatBluetooth` tient donc le `Process` de chaque appairage (`appairages`, adresse → `Process`) ; `oublier` l'arrête
  (`running: false`, SIGTERM, code 143 par le piège de l'exécutable) et le rend muet : aucun échec n'est émis pour cet
  appareil, et l'adresse quitte `appairages` à la fin du processus. Sans cet arrêt, la session gardait `scan on` et son
  `connect` pouvait réappairer l'appareil oublié.

### 6. Couleur d'un échec

- Le message d'échec d'une ligne passe de `Theme.color.warning` à `Theme.color.error`, et le commentaire d'en-tête du
  popover et celui de `Composants/Rangee.qml` le suivent. La bible est relue au chapitre 7 et à l'annexe E : si elle
  nomme l'avertissement pour ces échecs, elle est corrigée.

### 7. `Activite` détruite en pleine animation

- `Composants/Activite.qml` : les gestionnaires et liaisons qui lisent `activite` ou `grain` (`onRunningChanged`,
  `repos`) se gardent d'un objet nul pendant la destruction.
- La fausse fonction `pret` de la coque d'essai du popover se garde d'un appareil nul (avertissement « Cannot read
  property 'connected' of null » relevé dans les journaux de Quickshell).

### 8. Bouton de recherche Bluetooth au clavier

- Le bouton « Rechercher les appareils » sort aujourd'hui de l'ordre de tabulation pendant une recherche
  (`arret: !enRecherche`), alors que « Actualiser » du réseau y reste (D326). Il y reste désormais, sans plaque au
  survol pendant la recherche (D335), et une activation pendant la recherche est sans effet. Choix de Claude, par
  cohérence avec D326 et D335.
- **Marque du curseur pendant une recherche.** L'icône du bouton s'efface sous l'indicateur d'activité, dont les grains
  sont à l'accent : le curseur du clavier posé sur le bouton devenait invisible, défaut que le popover réseau a déjà.
  Décision de Nicolas, le 5 décembre 2026 : dans les deux popovers (réseau et Bluetooth), l'indicateur d'activité du
  bouton de recherche a ses grains à l'accent atténué hors du curseur (mode `inactif` d'`Activite`, `activeMuted`), et à
  l'accent plein quand le bouton porte le curseur du clavier. L'accent reste la marque du seul curseur et l'activité se
  voit toujours. Les autres indicateurs d'activité (lignes occupées, « Actualiser » de la page Wi-Fi) ne changent pas.
- **Écartées.** Garder l'icône sous le curseur masquait l'activité qu'on venait de lancer ; le statu quo laissait le
  curseur invisible jusqu'à 10 s.

### 9. Recherche Wi-Fi dans `Jonction` (L2-53)

- `Jonction` porte l'état de balayage, la relance (`nmcli device wifi rescan`, par l'exécuteur de l'état réseau), sa
  fin à la prochaine liste des réseaux (dans `actualiser()`) et sa borne (`Theme.motion.delays.scan`).
- `PopoverReseau` et `PageWifi` perdent leurs copies (`balayage`, `rechercher()`, l'arrêt dans `onReseauxChanged`, le
  minuteur `finBalayage`) et lisent l'état de leur `Jonction`. L'interface reste dans les vues : bouton jamais
  désactivé, sans plaque au survol pendant la recherche, marque du clavier conservée (D326, D335).
- Le nom de la propriété dans `Jonction` est laissé au constructeur, en évitant `balayage`, déjà pris par `EtatReseau`
  dans un autre sens. Les vues peuvent garder une propriété `balayage` en alias si cela épargne les tests existants.
- La coque d'essai de `Jonction` reçoit un faux exécuteur.

## Tests

- `tests/test_bluetooth_appairer.py` : adresse en minuscules jusqu'au profil audio ; INT puis TERM pendant la recherche
  et pendant l'attente de connexion, sans descendant survivant ni fichier temporaire ; script tué par SIGKILL, faux
  `bluetoothctl` terminé par le noyau ; aucun signal envoyé au groupe de l'appelant ; code de sortie conservé pour
  l'appelant. Le faux `busctl` refuse un chemin en minuscules, comme le vrai.
- `tests/test_bluetooth.py` : `audioPret` et `estConnecte` pour un micro (entrée suffit) et pour un casque (entrée
  seule ne suffit pas, l'actuel test `:83` est adapté) ; icône du micro ; oubli pendant une connexion suivie, sans échec
  à l'échéance ; couleur d'échec ; liste figée au survol pendant une recherche, puis retriée au départ du pointeur ;
  bouton de recherche dans l'ordre de tabulation pendant la recherche.
- `tests/test_coque_composants.py` : une `Activite` détruite en pleine animation, sans avertissement au journal.
- `tests/test_reseau.py` : les tests du balayage (`test_recherche_montre_l_activite`, `test_recherche_bornee`,
  `test_actualiser_garde_le_focus`, `test_actualiser_sans_plaque_au_survol_pendant_la_recherche`) passent inchangés
  ou presque ; `JonctionTest` gagne la relance et sa borne.
- Suite complète une fois avant la PR.

## Documentation

- Journal : une décision par arbitrage (nettoyage C, suivi A, `Jonction`, report de LE Audio, clôture du compteur de
  recherche, couleur d'échec, bouton de recherche au clavier), avec les épreuves du 5 décembre. Numéros relus sur
  `origin/main` avant d'écrire.
- Backlog : L2-57 et L2-53 faits ; une ligne neuve pour LE Audio, « à éprouver avec un appareil ».
- Bible : chapitre 7 et annexe E si la couleur d'échec y figure.
- Carnet : ce qu'il dit de `dunei-bluetooth-appairer`, si l'exécutable y est décrit.
- Notes de direction : un paragraphe, et la prochaine étape.

## Recette à l'écran

Nicolas vérifie, de jour et de nuit :

1. Pendant une recherche Bluetooth, la liste « Appareils à proximité » ne bouge pas sous le pointeur, puis se range au
   départ du pointeur.
2. Un échec s'affiche en rouge d'erreur (un appairage d'un appareil éteint suffit à le provoquer).
3. Le bouton de recherche reste atteignable au Tab pendant la recherche.
4. La recherche Wi-Fi du popover et de la page Wi-Fi se comporte comme avant.
5. Au choix de Nicolas : oublier puis réappairer le Bose NC 700 par le popover, pour éprouver l'exécutable modifié sur le
   vrai matériel. En cas d'échec, la procédure de D107 (effacer la liste du casque, appairer en `bredr`) s'applique.

## Laissé au constructeur

- Le moyen exact du groupe propre (`setsid --wait` ou autre), dans les limites de la section 1.
- La forme du faux état de la coque d'essai du popover.
- Le nom de l'état de balayage dans `Jonction`.
- La méthode de mesure par IPC du coût de `tri`.

## Historique des versions

| Version | Date | Changement |
|---|---|---|
| 1.0 | 2026-12-05 | Première rédaction, après les épreuves sur `caladan` et le choix des approches par Nicolas |
| 1.1 | 2026-12-05 | Relecture de la fiche : gel commun aux deux listes, exécutable lié à la coque, glyphe du micro ; marque du curseur pendant une recherche, décidée par Nicolas |
| 1.2 | 2026-12-06 | Relecture finale : section 5 corrigée, l'oubli d'un appareil arrête son appairage en cours (D350) ; section 4, ligne inerte d'un appareil disparu pendant le gel et en-tête « Mes appareils » qui suit les lignes montrées (D351), plusieurs oublis dans un même gel (relecture ciblée) ; épreuves de Quickshell rattachées à sa documentation 0.3.1 et au source de la version 0.3.2-1 installée |
