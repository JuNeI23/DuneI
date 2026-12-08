# Page « Son » de l'application Paramètres (L2-66) — fiche

Version 1.3 — 2026-12-08

## Intention

Le popover du son (L2-12) règle le volume, le micro et l'appareil par défaut, mais son lien « Réglages du son… » est
affiché inactif depuis sa livraison : aucune page ne l'attend. Le périmètre de la 1.0 promet pourtant le « mixage par
application », et baisser une vidéo de Firefox sans baisser un jeu passe aujourd'hui par `wpctl` dans un terminal.
L2-66 crée la page « Son » de l'application Paramètres (L5-01), que ce lien ouvre. Elle est la référence complète du
son, comme la page Wi-Fi face au popover réseau (D167) : elle reprend la sortie et le micro du popover, et y ajoute deux
nouveautés, le volume de chaque application et le niveau en direct de chaque source, dessiné dans sa jauge.

Nicolas a demandé une v1 sobre et un design très soigné. Il a validé la maquette
`.superpowers/preview/parametres/son-v1.html` (version 3 de la maquette, le 7 décembre 2026), qui fait foi pour l'aspect.

## Objectifs

- Le lien « Réglages du son… » du popover ouvre la page Son ; `qs ipc -c dunei call parametres ouvrir son` aussi.
- La page montre la sortie (volume, sourdine, choix de l'appareil), le micro (volume, sourdine, choix de l'appareil) et
  une ligne par application qui joue du son (volume, sourdine).
- Chaque jauge de volume montre en direct le niveau de ce qu'elle règle, sortie, micro et applications compris.
- Rien ne coûte quand la page n'est pas visible : aucune écoute du graphe audio ne reste ouverte.
- Ouvrir la page ne dégrade jamais la musique d'un casque Bluetooth.
- La page de Paramètres gagne une teinte porteuse qui lui est propre.

## Hors du périmètre

- L'égaliseur et les effets : ils imposeraient un moteur audio permanent (EasyEffects ou une chaîne de filtres).
- Le choix du profil d'une carte, notamment musique ou appel pour le Bose : WirePlumber passe seul en mode casque quand
  une application prend le micro, et Quickshell n'expose pas les profils (le type `PwDevice` n'a aucun type QML).
- La balance gauche-droite, la sortie sur plusieurs appareils à la fois, le test des haut-parleurs.
- Les flux d'enregistrement des applications (une visioconférence qui capte le micro) : la section Applications ne
  règle que ce qu'on entend.
- Les sons de notification, qui gardent leur carte dans la page Notifications (L2-68).

L'égaliseur et les effets, le choix du profil, la balance et la sortie multiple sont inscrits au backlog comme suites de
L2-66, ainsi que Claude l'a proposé et que Nicolas l'a accepté le 7 décembre 2026.

## Anti-objectifs

Ce qui ferait échouer la page même si elle fonctionne :

- une écoute du micro qui reste ouverte page fermée, ou qui bascule le Bose en qualité d'appel à l'ouverture ;
- une ligne d'application qui clignote pour un son bref, ou une liste qui saute sous le pointeur ;
- un vumètre qui tressaute à chaque image ou reste presque vide à la voix (crête linéaire brute) ;
- une couleur bruyante (dégradé vert-jaune-rouge, néon), ou l'accent répandu hors des indicateurs admis.

## Approches considérées

**Technique.**

- **Retenue : le service PipeWire natif de Quickshell 0.3.2** (version installée, compilée sur place). `Pipewire.nodes`
  donne les flux des applications (`isStream`, type `PwNodeType.AudioOutStream`), `PwNodeAudio` leur volume et leur
  sourdine, et `PwNodePeakMonitor` leur niveau, environ 47 fois par seconde. Aucune dépendance nouvelle, des mises à
  jour en direct, et la même échelle de volume que `wpctl` (volume « cubique »).
- Écartée : piloter `wpctl` ou `pactl` par des processus. Il faudrait sonder sans cesse, et rien ne suit en direct.
- Écartée : calculer le niveau à partir de `pw-record` lu par un `Process`. C'est plus cher pour le même résultat.
- Écartée : intégrer pavucontrol. C'est une fenêtre étrangère au style de DuneI.

**Vumètre.** La maquette a montré deux variantes : une rangée de segments sous la jauge du micro, à la façon du
« Niveau d'entrée » de macOS, ou un niveau qui monte dans la jauge elle-même, à la façon de KDE Plasma. Nicolas a choisi
le niveau dans la jauge, pour toutes les jauges de la page, micro compris.

**Niveau des applications.** Montrer le niveau de chaque application coûte une écoute par flux tant que la page est
visible. Claude le proposait hors de la v1 ; Nicolas l'a retenu.

## Décisions de Nicolas

- Trois sections, Sortie, Micro et Applications, sous la carte d'en-tête ; tout le reste hors de la v1.
- Le niveau en direct est dessiné dans la jauge de volume, partout : sortie, micro et chaque application.
- La page prend une teinte nouvelle, à mi-chemin entre celles de Notifications et d'Écran. Règle générale : chaque page
  de Paramètres porte une teinte qui lui est propre.
- La maquette v3 est validée.

## Conception

### Teinte porteuse et palette catégorielle

La palette catégorielle a cinq teintes, décalées de l'accent de `[0, 40, 95, 160, -60]` degrés (`tokens.toml`,
`[categorical]`), et toutes sont prises par une page : Notifications 0, VPN 1, Filaire 2, Wi-Fi 3, Écran 4. La page Son
reçoit une sixième teinte, **décalée de −30°**, à mi-chemin entre Notifications (0°) et Écran (−60°) : on ajoute `-30`
à `hue_offsets`, et `Theme.color.categorical[5]` en résulte. Le générateur la résout à `#ee857e` la nuit (corail) et à
`#a03f3c` le jour (brique) dans la famille dominante, et les cinq teintes existantes ne changent pas. L'écart minimal de
30° (`min_angular_separation`) est tenu, exactement, et les contrôles du générateur (`contrast`, `planchers`, `ordre`,
`check`) ne signalent rien sur les trois thèmes. La palette est lue par indice partout (vignettes, courbes de débit,
planche) : une sixième teinte ne décale rien.

La bible gagne la règle : **chaque page de Paramètres porte une teinte catégorielle qui lui est propre ; une page
nouvelle reçoit une teinte nouvelle, à au moins 30° de toutes les autres.** L'usage « vignettes des pages de Paramètres »
s'ajoute aux usages autorisés de la palette.

### Registre et barre latérale

Une entrée `son` s'ajoute à `coque/Parametres/Registre.qml`, dans le groupe « Système », entre Notifications et Écran
(ordre : Notifications, Son, Écran ; Notifications reste la page d'ouverture, D328). Libellé « Son », glyphe
`audio-volume-high`, teinte 5, composant `PageSon.qml` du module `Audio`. Son index de recherche déclare au moins le
volume de sortie, les appareils de sortie, le volume et les appareils du micro, et les applications, avec des mots-clés
comme « haut-parleurs », « casque », « sortie », « micro », « entrée », « mixeur », « volume par application ». Une
entrée qui suppose un matériel le déclare par `exige`, comme la page Écran (D298) : pas de réglage de micro proposé
sans entrée.

### Carte d'en-tête

`EnTetePage`, sans contrôle à droite, comme la page Écran. La phrase d'état est celle du sous-titre du popover : « nom
de la sortie · NN % », « Son coupé » en sourdine, et « Aucune sortie » sans sortie. Elle change en fondu croisé, comme
toute phrase d'en-tête.

### Section « Sortie »

Le titre de section est « Sortie » ; en sourdine, il devient « Sortie · son coupé » en `color.error`, en fondu, comme
dans le popover (décision 8 de L2-12). La carte porte de haut en bas :

- **La rangée « Volume »**, sans médaillon, texte au bord de la carte : à droite, une `Jauge` dans sa `ZoneCurseur`,
  exactement comme la luminosité de la page Écran, suivie de la valeur en pourcentage, de la largeur de « 100 % » et en
  chiffres tabulaires. L'icône de la jauge suit les seuils de l'indicateur de la barre (33 et 66 %) et passe à
  `audio-volume-muted` en sourdine ; elle est cliquable et coupe ou rétablit le son (`iconeCliquable`, D144, D296). La
  jauge règle au centième par `EtatAudio.reglerVolume`, sans jamais toucher la sourdine.
- **Une rangée par sortie** (`EtatAudio.sorties`, le même filtre que le popover) : `ReglageLigne` à aide, médaillon au
  glyphe d'`audio.js` (`audio-speakers`, `audio-headphones`…), titre au nom de l'appareil, aide à sa nature
  (« Intégrés », « Bluetooth »…). La sortie en service est un indicateur : son médaillon garde son fond neutre et prend
  le glyphe plein à `color.accentStandalone`, son titre passe en `typo.weightMedium` au `color.textEmphasis` ; les
  autres gardent le glyphe bold au texte secondaire et le titre au texte primaire. Un clic, ou Entrée, en fait la sortie
  par défaut (`EtatAudio.choisirSortie`). Le passage d'une sortie à l'autre se fait en fondu des couleurs du médaillon
  et du titre (ressort des états), jamais d'un coup.

Le filet de séparation suit la bible : sous une rangée à médaillon, il part de `reglages.textColumn` ; sous la rangée
« Volume », qui n'a pas de médaillon, il part du bord du texte. La plaque K2 d'une rangée d'appareil va d'un bord à
l'autre de la carte, au rayon de celle-ci (D169, D170) ; la jauge, contrôle isolé, porte la plaque de sa `ZoneCurseur`.

### Section « Micro »

Même construction, avec « Micro » et « Micro · coupé » pour titres. La jauge porte `microphone-sensitivity-high`, ou
`microphone-sensitivity-muted` en sourdine, règle par `EtatAudio.reglerMicro` et coupe par `basculerMicro`. Les rangées
d'entrée suivent `EtatAudio.entrees` et les glyphes d'`audio.js` (`audio-input-microphone`, `audio-headset`) ; un clic
appelle `choisirEntree`. Un nœud qui ne peut devenir défaut garde sa ligne, comme dans le popover.

**Micro Bluetooth.** L'épreuve du 7 décembre 2026 (ci-dessous) a montré que Quickshell ne mesure pas le niveau d'un
micro Bluetooth. L'écoute du micro virtuel `bluez_input.<adresse>`, entrée par défaut dès que le Bose est connecté,
rend zéro, en A2DP comme en appel. Le nœud interne qui porte le son pendant un appel (`bluez_input.<adresse>.0`, de
classe `Audio/Source/Internal`) n'est pas exposé par `Pipewire.nodes`. L'écoute ne fait pas non plus basculer le casque
en qualité d'appel, car WirePlumber ignore les flux d'écoute. La page n'écoute donc pas un micro Bluetooth : sa jauge
règle le volume sans bande de niveau, et aucun texte ne s'y ajoute. La rangée « Niveau » et le bouton « Écouter » de la
maquette sont retirés.

### Section « Applications »

Une rangée par flux de lecture audio (`PwNodeType.AudioOutStream`) :

- **Médaillon** à image : l'icône en couleur de l'application, à la part `reglages.medallionImage` du médaillon, comme
  dans le lanceur. Elle se cherche par `application.icon-name`, puis par
  `DesktopEntries.heuristicLookup(application.process.binary || application.name)`, puis par `Applications.icone`, dont
  le repli est `application-x-executable`.
- **Titre** : `application.name`. **Aide** : `media.name`, seulement s'il diffère du nom de l'application et n'est pas
  un nom générique (« Playback », « AudioStream », « audio stream »…) ; sinon la rangée est simple.
- **À droite** : la jauge du flux, dans sa `ZoneCurseur`, et sa valeur, comme la rangée « Volume ». L'icône suit les
  mêmes seuils et coupe ou rétablit le flux.
- **En sourdine**, l'icône de l'application est désaturée et estompée, et le titre passe au texte secondaire, en fondu.
  Le degré d'estompage est un jeton à créer ; la maquette l'essaie à 45 % d'opacité.

**Présence d'une rangée.** Un flux en pause garde sa rangée tant que son nœud existe, comme dans pavucontrol et GNOME :
Quickshell 0.3.2 n'expose aucun état de lecture, et Firefox referme de lui-même un flux resté muet. Pour qu'un son bref
ne fasse pas clignoter la carte, un flux ne paraît qu'après une présence continue dont la durée est un jeton, essayée à
500 ms ; un flux plus bref ne paraît jamais. Un flux qui disparaît pendant que le pointeur survole la carte garde sa
rangée en place, inerte et inchangée, jusqu'au départ du pointeur, comme la ligne d'un appareil Bluetooth qui disparaît
pendant le gel (D351) ; un glisser en cours sur sa jauge s'arrête. La rangée se replie ensuite au ressort.

Un flux par rangée, et non une rangée par application : deux onglets de Firefox qui jouent font deux rangées, que leur
aide distingue. Le volume réglé est celui du flux (`PwNodeAudio`), que WirePlumber retient par application et rétablit
au flux suivant : c'est voulu, et c'est le comportement de pavucontrol.

**Flux masqués.** N'apparaissent jamais : les sons de DuneI (`application.name` « DuneI », L2-68) ; les écoutes de niveau
elles-mêmes, dont celles de cette page (`stream.monitor` vrai, ou `media.category` « Monitor » ou « Manager ») ; les
boucles et filtres (`node.link-group` présent, ou `node.virtual` vrai) ; les sons d'événement (`media.role` « event » ou
« Notification »). Ces propriétés ne sont lisibles qu'une fois le nœud lié par un `PwObjectTracker` : on lie d'abord
les flux candidats, on filtre ensuite.

**Liste vivante.** Elle suit les règles « Liste longue » de la bible : ordre stable (ordre d'arrivée, retenu tant que le
pointeur survole la carte), une rangée qui paraît ou part le fait en fondu et en hauteur au ressort `reveal`, les
voisines glissent au ressort `reflow`. À partir de sept flux, la carte n'en montre que six et se termine par la rangée «
Afficher les N autres… », dépliée sur place et refermée par « Réduire la liste », comme les réseaux de la page Wi-Fi ;
avec six flux ou moins, tous sont montrés, car « Afficher les 1 autres… » prendrait la place de la rangée cachée (voir «
Décisions de Claude » : cette règle s'écarte de la première rédaction, « au-delà de cinq flux »). Sans aucun flux, la
carte porte une rangée simple « Aucune application ne joue de son. », au texte secondaire ; elle cède la place à la
première rangée en fondu croisé.

### Le niveau dans la jauge

Toutes les jauges de la page dessinent leur niveau en direct : une bande claire, posée dans la partie remplie, qui part
du bord gauche. Sa largeur est le niveau mesuré multiplié par la largeur remplie : la bande ne sort jamais de la partie
remplie, et elle montre ce qui sort réellement à ce volume. Une jauge coupée ne montre aucune bande.

- **Source.** Un `PwNodePeakMonitor` par jauge : sur la sortie par défaut, sur l'entrée par défaut (sauf micro
  Bluetooth) et sur chaque flux montré. Pour un flux, la crête fournie est rapportée au volume du flux ; pour
  un appareil, elle ne l'est pas. Le constructeur vérifie sur le matériel, pour la sortie comme pour un flux, que la
  bande respecte la règle ci-dessus, et corrige le calcul selon ce qu'il mesure.
- **Échelle.** La crête passe en décibels, de −60 dB (bande vide) à 0 dB (bande pleine), linéairement ; une crête
  linéaire brute resterait presque vide à la voix.
- **Dynamique.** Montée instantanée, retombée en une seconde environ pour toute la course : la bande ne tressaute pas.
  La maquette n'a pas de crête retenue dans la jauge, et la page n'en a pas.
- **Couleur.** La bande est une couleur claire posée sur l'accent, à une opacité d'essai de 26 % dans la maquette. Sa
  couleur et son opacité deviennent des jetons ; aucune couleur n'est calculée dans le QML. Un voile n'a pas de
  contraste APCA qui ait un sens : la bande se juge à l'écran pendant la recette, en jour et en nuit, et aucun contrôle
  automatique ne s'ajoute au générateur.
- **Coût.** Chaque écoute ouvre une capture réelle et garde le graphe éveillé : toutes les écoutes de la page ne vivent
  que tant que la page est visible, c'est-à-dire montrée dans une fenêtre Paramètres ouverte et non masquée par une
  sous-page. Fermer Paramètres, changer de page ou ouvrir une sous-page les arrête toutes.
- **Mouvement réduit.** La bande suit toujours le son : elle porte une information, pas une transition.

### Annonces de la presqu'île

Un geste fait dans la page n'est pas annoncé par la presqu'île : la page montre déjà la valeur qu'elle règle, comme le
popover du son et la page Écran. Les touches de volume et de sourdine, elles, continuent d'annoncer, page ouverte ou
non. `EtatAudio` ne distingue pas l'auteur d'un changement, puisque PipeWire ne le dit pas : la page lui signale chacun
de ses gestes (volume, sourdine, choix d'un appareil), et les annonces que ce geste provoque sont tues
pendant une garde courte, à la manière de la garde de liaison. Rendre la page muette tant qu'elle est ouverte, comme le
popover, tairait aussi les touches quand Paramètres reste ouvert sur un autre bureau : cette voie est écartée.

### Lien du popover

« Réglages du son… » devient actif : il appelle `EtatParametres.ouvrir("son", [])` puis ferme le popover, comme le lien
du popover réseau ; son groupe d'actions rejoint l'ordre de Tab. Les commentaires d'en-tête de `PopoverAudio.qml` qui le
disent inactif sont mis à jour.

### Clavier

La page suit la section « Clavier » de la bible. Chaque jauge est un arrêt de tabulation : les flèches gauche et droite
règlent au centième, Entrée et Espace coupent ou rétablissent. Les appareils d'une section forment un `GroupeClavier`
(flèches haut et bas, Entrée choisit). La section Applications forme un `GroupeClavier` de jauges : haut et bas changent
de rangée, gauche et droite règlent, Entrée et Espace coupent ; la rangée « Afficher les N autres… » en est le dernier
membre. Quand une
application dont la jauge a le focus disparaît, le focus va à sa voisine d'écran (D336).

### Architecture

- `EtatAudio` reste le singleton toujours vivant, voué aux défauts et aux annonces de la presqu'île. La page en lit
  `sortie`, `entree`, `sorties`, `entrees`, `volume`, `muet`, `niveauMicro`, `micMuet`, et en appelle les actions. Il
  ne gagne que deux choses : la garde qui tait les annonces d'un geste de la page (« Annonces de la presqu'île »), et la
  déclaration de la condition de recherche du micro (`EtatParametres.declarer`), qui demande un état toujours vivant,
  comme `EtatLuminosite` pour la page Écran.
- Un état propre aux flux, `coque/Audio/EtatFlux.qml`, est instancié par la page et non en singleton : il liste les flux
  candidats, les lie par un `PwObjectTracker`, les filtre, en tire nom, aide et icône, et tient l'ordre de la liste. Il
  ne vit que tant que la page est construite ; ses écoutes ne vivent que page visible. Deux pièges, relevés à
  l'épreuve : une écoute crée elle-même un flux de capture, qui ne doit jamais rejoindre la liste des candidats, sans
  quoi la liste se reconstruit en boucle ; et la liste ne doit pas recréer toutes ses rangées à chaque changement (un
  `Repeater` lié à un tableau le fait) : un modèle synchronisé ajoute et retire une rangée à la fois, ce qui permet aussi
  d'animer ses arrivées et ses départs.
- Les décisions pures vont dans `audio.js`, testées par `tests/test_audio.py` : reconnaître un flux de lecture, décider
  du masquage, choisir le titre et l'aide, convertir une crête en position de bande (décibels, bornes), reconnaître un
  micro Bluetooth.
- La page, `coque/Audio/PageSon.qml`, suit le contrat de `ConteneurPage` (`conteneur`, `atteindre`, `implicitHeight`) et
  réemploie `EnTetePage`, `TitreSection`, `Carte`, `ReglageLigne`, `Medaillon`, `ZoneCurseur`, `Jauge`, `Bouton` et
  `GroupeClavier`. La bande du niveau s'ajoute à `Jauge` par une propriété facultative (niveau, de 0 à 1, sans effet
  quand elle est absente), pour que les autres jauges de la coque ne changent pas.
- Une coque d'essai (`coque/Audio/essai/`) éprouve la page sur des flux factices, sans PipeWire, comme le popover.

### Jetons

À créer ou à étendre, tous émis par `make tokens` et jamais écrits dans `generated/` (D77) :

- `categorical.hue_offsets` gagne `-30` ;
- la couleur et l'opacité de la bande de niveau ;
- l'estompage d'une icône d'application coupée ;
- la dynamique du niveau (plancher en décibels, durée de retombée) ;
- le délai de présence avant qu'un flux paraisse.

## Ce qui reste au constructeur

- Les noms exacts des jetons et des fonctions d'`audio.js`.
- Le détail des entrées de recherche et de leurs conditions.
- La liste des noms génériques de `media.name` à ignorer, à compléter par ce qu'il observe.
- Le calcul exact de la bande selon les mesures sur le matériel (voir « Source »).
- La manière d'animer l'arrivée de la première application dans une carte vide.

## Décisions de Claude, à vérifier par Nicolas

- La section s'appelle « Micro », comme dans le popover, et non « Entrée ».
- La sortie et le micro en service se marquent comme dans le popover, par leur médaillon et leur titre, sans coche ni
  bouton radio.
- Une application coupée a son icône désaturée et estompée et son titre pâli.
- Un micro Bluetooth n'a pas de bande de niveau, faute de mesure possible, et aucun texte ne le dit ; « Écouter » est
  retiré.
- Une rangée par flux, et non par application.
- Le niveau reste animé en mouvement réduit.
- Un geste fait dans la page n'est pas annoncé par la presqu'île ; les touches le sont toujours.
- Un flux en pause garde sa rangée ; un flux ne paraît qu'après 500 ms de présence (jeton) ; un flux qui disparaît sous
  le pointeur reste en place, inerte, jusqu'au départ du pointeur.
- La bande de niveau se juge à l'écran, sans contrôle automatique.
- La bande de niveau se cache quand la valeur de la jauge est nulle : la partie remplie n'est plus alors que le disque de
  l'icône, et la crête d'un puits est prise avant son volume.
- La fonction qui reconnaît un micro Bluetooth s'appelle `estMicroBluetooth` et teste un nom de nœud en `bluez_input` : les
  sorties Bluetooth, le Bose compris, sont écoutées et portent leur bande. Le plan disait `estBluetooth` et un nom en
  `bluez_`, ce qui les excluait aussi ; la fiche fait foi. L'épreuve du Bose resté en A2DP page ouverte se fait pendant
  la recette.
- Les rangées d'appareils et d'applications sont des `Ligne` du module Reseau, comme la page Wi-Fi, et non des
  `ReglageLigne`, qui n'a ni clic, ni appartenance à un groupe clavier, ni filet. La conception de la section « Sortie »
  parle de `ReglageLigne` : c'est le dessin des rangées, non le composant. Le rendu se juge à l'écran contre la maquette.
- Le texte d'une rangée d'application tient sur une seule ligne : `Ligne.uneLigne` élide le titre et l'aide à droite, si
  bien qu'un `media.name` très long (un chemin de fichier) ne change pas la hauteur de la rangée. Les autres pages
  gardent leur comportement.
- Les rangées d'appareils qui paraissent ou partent (la connexion du Bose) le font par un pli, comme celles des
  applications ; sans cela, la hauteur de la carte sautait.
- Les flux déjà présents à l'ouverture de la page paraissent aussitôt, et leurs rangées sont montrées sans animation
  d'arrivée, comme la rangée vide qui se retire : l'ouverture ne doit rien déplier ni replier. Seul un flux qui arrive
  ensuite attend ses 500 ms de présence.
- Une rangée dont le flux est parti est retirée définitivement, même si le gel revient ; seule la réapparition du flux
  l'efface. Une rangée partie déjà cachée sous « Afficher… » est retirée comme les autres.
- Le gel sous le pointeur ne vaut que page montrée : une fenêtre qui se cache sous le pointeur ne fige rien.
- Le repli « Afficher les N autres… » ne commence qu'à sept flux, six étant montrés au plus : avec exactement six flux, la
  rangée « Afficher les 1 autres… » aurait pris la place de la sixième. Cela s'écarte de la première rédaction de la
  fiche (« au-delà de cinq flux »), et **Nicolas le valide à la recette**. La page Wi-Fi a le même défaut avec ses
  réseaux ; il est inscrit au backlog.
- `GroupeClavier` entre sur le premier membre dans l'ordre de l'écran, relu à cet instant, tant qu'aucun membre n'a eu le
  focus : des délégués incubés de façon asynchrone arrivent dans un ordre quelconque.
- L'entrée de recherche « Volume » n'existe que si une sortie existe (`exige: "sortie"`), comme les réglages du micro sans
  entrée.

## Épreuve du 7 décembre 2026

Un script Quickshell sans fenêtre, lancé par `qs -p` sur `caladan` pendant la lecture d'une vidéo YouTube dans Firefox,
a écouté pendant 4 s la sortie par défaut (les haut-parleurs), l'entrée par défaut et chaque flux de lecture, sans
toucher à aucun volume. Résultats :

- les trois écoutes rendent un niveau (crêtes maximales de 0,50 pour la sortie, 0,75 pour le micro et 0,50 pour le flux
  de Firefox, à l'échelle cubique) ; à volumes de sortie et de flux tous deux à 100 %, la sortie et le flux rendent la
  même crête, ce qui ne tranche pas encore la question de la règle de la bande, à vérifier à volumes différents ;
- le flux de Firefox porte `application.name` « Firefox » et le titre de l'onglet dans `media.name` ;
- chaque écoute apparaît comme un flux `quickshell` (« Quickshell Peak Detect », `stream.monitor` vrai) ; un premier
  essai qui recalculait les candidats à chaque changement de `Pipewire.nodes` a bouclé, avec une centaine d'erreurs
  « no global … any more » en 3,5 s et des crêtes nulles, ce que l'architecture prévient ;
- une fois le script arrêté, aucun flux de capture ne subsiste ;
- l'entrée par défaut est le micro numérique intégré (nœud `…HiFi__Mic1__source`) : le micro analogique (`Mic2`),
  configuré par défaut, est la prise casque, vide, et WirePlumber se replie sur l'intégré.

Avec le Bose NC 700 connecté (profil `a2dp-sink`, codec AAC), trois essais :

- dès sa connexion, WirePlumber fait de son micro virtuel, `bluez_input.4C:87:5D:A2:58:8A`, l'entrée par défaut ;
- écouter ce micro pendant 4 s par `PwNodePeakMonitor` laisse le casque en A2DP et rend une crête nulle ;
- un vrai enregistrement de 3 s (`pw-record` vers ce micro, rien de conservé) fait passer le casque en
  `headset-head-unit` (mSBC) en moins d'une seconde ; il y reste une dizaine de secondes après la fin, puis revient en
  A2DP. Pendant l'appel, le puits du casque change de nœud, et une écoute lancée sur le micro virtuel, avant comme après
  la bascule, rend toujours une crête nulle. Le nœud interne de l'appel (`bluez_input.4C_87_5D_A2_58_8A.0`) n'apparaît
  pas dans `Pipewire.nodes`.

D'où la conception de la section « Micro » pour un micro Bluetooth.

### Complément du 7 décembre 2026 : la bande, les flux et les écoutes

Ces relevés, faits sur `caladan` pendant la construction, règlent la question laissée ouverte plus haut, la règle de la
bande à volumes différents.

- **Puits nul d'essai.** La crête d'un puits est prise avant son volume et après le volume des flux : à volume 0,5, une
  crête de 0,794 devient 0,397. La bande de la sortie est donc la partie remplie multipliée par la position de la crête.
- **Flux.** La crête d'un flux est prise après le volume propre que l'application s'applique (le volume SPA, réglé par
  l'application elle-même) et avant les volumes de canaux que règle la jauge : un flux joué à `--volume 0.1` rend 0,368.
  Le calcul est donc le même pour un puits et pour un flux, sans correction selon le type de nœud : il montre ce qui sort à
  ce volume.
- **Notification.** Le flux « DuneI » d'un son de notification (présent une seconde, `application.name` « DuneI ») n'a fait
  paraître aucune rangée.
- **Nombre d'écoutes.** Page ouverte, une écoute (le micro ; la sortie coupée n'en ouvre pas) ; dix flux lus ensemble,
  six écoutes (le micro et cinq rangées montrées) ; page fermée, zéro, et aucun flux de capture ne subsiste.
- **Bruit du micro interne.** Le micro numérique intégré, au repos, rend un bruit de fond de −11,8 dBFS en moyenne
  quadratique et de −5,1 dBFS de crête : la bande reste vers 0,85 au repos. C'est le gain du micro, non un défaut de la
  page ; il est inscrit au backlog.
- **Texte.** Un `media.name` qui est un chemin de fichier passait sur deux lignes et changeait la hauteur de la rangée :
  corrigé par `Ligne.uneLigne`.

## Épreuves sur le matériel

Sur `caladan`, avant la recette : la page ouverte puis fermée ne laisse aucun flux de capture (`pw-dump` ou `wpctl
status`) ; le Bose reste en A2DP page ouverte ; la bande de la sortie et celle d'un flux de
Firefox suivent le son à volumes différents ; un son de notification de DuneI ne fait paraître aucune rangée ; dix flux
lus en même temps ne font perdre aucune image à la page.

## Recette à l'écran

En jour et en nuit : ouverture par le lien du popover ; volume et sourdine de la sortie, avec le titre de section qui
passe au rouge ; changement de sortie entre les haut-parleurs et le Bose ; micro et son niveau à la voix ; le micro du
Bose, sans bande ; arrivée et départ d'une application (lecture d'une vidéo, puis fermeture de l'onglet) ; sourdine d'une
application ; plus de cinq applications ; la vignette de la nouvelle teinte dans la barre latérale ; parcours au clavier.

## Historique des versions

| Version | Date | Changements |
| --- | --- | --- |
| 1.0 | 2026-12-07 | Première rédaction, après la validation de la maquette v3 par Nicolas. |
| 1.3 | 2026-12-08 | Après la construction : arbitrages de Claude (micro Bluetooth seul, garde des gestes, vie des rangées, `Ligne`, repli à sept flux, bande cachée à volume nul, entrée « Volume »), règle de sept flux, épreuves du 7 décembre sur la bande, les flux, les écoutes et le bruit du micro. |
| 1.2 | 2026-12-07 | Épreuve avec le Bose : aucune mesure possible d'un micro Bluetooth, aucune bascule en appel ; « Écouter » retiré. |
| 1.1 | 2026-12-07 | Relecture du constructeur : annonces de la presqu'île, présence d'une rangée, jugement de la bande ; épreuve de `PwNodePeakMonitor` sur `caladan`. |
