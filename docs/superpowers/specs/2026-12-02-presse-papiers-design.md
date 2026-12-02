# Historique du presse-papiers (L2-31) — conception

Version 0.5 — 2026-12-02

> Révision 0.5 (D289) : après la première recette, l'historique garde dix copies au lieu de cinq, la dixième se choisit par
> la touche 0 et s'affiche « 0 », et le pied d'aide sous les rangées est retiré. Le corps ci-dessous parle encore de cinq
> copies et du pied : la révision prévaut.

## Intention

Aujourd'hui, une copie efface la précédente, et rien ne permet de retrouver ce qu'on a copié une minute plus tôt.
Nicolas veut garder en mémoire ses cinq dernières copies, images comprises, et pouvoir en remettre une comme copie
courante. Il colle ensuite lui-même, avec `Ctrl+V` ou `Ctrl+Maj+V` selon l'application. L'historique a sa propre
surface et son propre raccourci, hors du lanceur, comme le fixe la fiche du lanceur (L2-16).

## Objectifs

- Garder les cinq dernières copies du presse-papiers, texte et images, la plus récente en premier.
- L'historique ne vit qu'en mémoire : il ne s'écrit jamais sur le disque et se vide au redémarrage.
- Les copies marquées sensibles (marqueur `x-kde-passwordManagerHint`, posé par KeePassXC ou Klipper) n'entrent jamais
  dans l'historique. Bitwarden, le gestionnaire de Nicolas, ne pose pas ce marqueur, et Wayland ne dit pas de quelle
  application vient une copie : un mot de passe copié depuis Bitwarden entre dans l'historique. Nicolas l'accepte avec
  un garde-fou (voir « Oublier ») : l'entrée ne vit qu'en mémoire, sort après cinq nouvelles copies, et Suppr l'efface
  aussitôt.
- Une même copie n'apparaît qu'une fois : copier de nouveau un contenu déjà présent le remonte en tête.
- Choisir une entrée la remet comme copie courante (décision de Nicolas), puis la surface se ferme.
- La surface est une encoche collée au bord gauche de l'écran, centrée en hauteur (variante G2 de la maquette v2,
  choisie par Nicolas).

## Non-objectifs

- Coller à la place de Nicolas, par simulation du clavier (écarté par Nicolas : un collage simulé est peu fiable,
  et le terminal colle avec `Ctrl+Maj+V`).
- Conserver l'historique après un redémarrage.
- Chercher dans l'historique, l'épingler, en régler la taille depuis la surface.
- La sélection primaire (le texte surligné à la souris, collé au clic du milieu).
- Garder la copie courante quand l'application qui l'offrait se ferme (rôle de `wl-clip-persist`, écarté : il
  relit et réoffre toutes les copies, y compris celles marquées sensibles).

## Anti-objectifs

- Une copie marquée sensible qui apparaît dans la liste, ou une copie quelconque écrite dans un fichier.
- Une copie, même brève, écrite sur le disque.
- Une surface qui vole le focus à la fenêtre où Nicolas veut coller, une fois fermée.
- Une plaque d'accent orange pour montrer l'entrée sous le curseur (voir la mémoire « curseur sans plaque orange »).

## Ce que Nicolas a validé à l'écran

Maquettes `.superpowers/preview/presse-papiers-v1.html` et `presse-papiers-v2.html`, jetons de la nuit :

- **Emplacement** : encoche du bord gauche, centrée en hauteur (G2), retenue face à la presqu'île (A), au centre
  (B) et au pointeur (C).
- **Contenu** : un titre « Presse-papiers » et, à droite, « 5 dernières copies » ; cinq rangées numérotées de 1 à 5 ;
  pour un texte, sa première ligne tronquée d'une ellipse ; pour une image, une vignette suivie de « Capture » ou
  « Image » et de ses dimensions ; à droite, l'âge de la copie (« à l'instant », « il y a 2 min ») ; un pied sous
  un filet : « Entrée Remettre », « Suppr Oublier », « Échap Fermer ».
- **Curseur** : l'entrée sous le curseur est plus grande et en couleur, son numéro à l'accent ; les autres sont
  grisées et de même taille.

## Approches considérées

1. **cliphist en mémoire (retenue par Nicolas).** cliphist 0.7.0, dans le dépôt officiel `extra`, stocke les copies
   dans une base posée dans `$XDG_RUNTIME_DIR`, un tmpfs en mémoire. Deux veilleurs `wl-paste --watch`, l'un pour le
   texte et l'autre pour les images, lui passent chaque nouvelle copie. Il borne le nombre d'entrées, supprime les
   doublons, écarte les copies sensibles et connaît le format et les dimensions des images. C'est la méthode du rice
   end-4 (illogical-impulse) sur Quickshell.
2. **Script maison sur `wl-paste --watch`**, avec cinq fichiers tournants dans `$XDG_RUNTIME_DIR`. Aucun paquet de
   plus, mais il réécrit la détection des images, le dédoublonnage et le filtre des copies sensibles que cliphist a
   déjà éprouvés.
3. **Service natif qui parle le protocole de contrôle des données du compositeur**, comme DankMaterialShell. Le plus
   fin, mais un programme compilé à écrire et à maintenir, disproportionné pour cinq copies.

Quickshell ne peut tenir aucune de ces voies seul : `Quickshell.clipboardText` ne porte que du texte, reste vide tant
qu'aucune fenêtre de la coque n'a le focus et ne surveille rien.

## Conception

### Paquets

- `cliphist` entre dans `paquets.toml`, groupe de la coque, avec un commentaire renvoyant à L2-31.
- `wl-clipboard` y entre explicitement : il n'arrive aujourd'hui que comme dépendance de hyprshot, rôle provisoire
  (D79), et la feature exige sa version 2.3 au moins, qui pose `CLIPBOARD_STATE=sensitive`.

### Veille : `dunei-presse-papiers.service`

- Une unité systemd utilisateur, écrite dans `config/systemd/user/`, inscrite dans `session.toml` (liste
  `demarrage.services`), liée à `graphical-session.target` comme les autres services de la session.
- Elle lance un script court, `dunei-presse-papiers-veille`, qui démarre les deux veilleurs et attend l'un comme
  l'autre ; si l'un meurt, le script se termine et systemd relance l'unité (`Restart=on-failure`).
  - `wl-paste --type text --watch cliphist <options> store`
  - `wl-paste --type image --watch cliphist <options> store`
  - Jamais `--primary`.
- Les options de cliphist sont communes au veilleur et à la coque. Elles vivent en un seul endroit, un fichier de
  données lu par les deux (par exemple un fragment de `tokens.toml` généré, ou un petit fichier
  `config/dunei/presse-papiers.conf`), pour qu'aucune valeur ne soit écrite deux fois :
  - `-db-path $XDG_RUNTIME_DIR/dunei/presse-papiers.db`
  - `-max-items 5`
  - `-max-dedupe-search 5` : une copie déjà présente est retirée de sa place et remise en tête, donc aucune entrée
    ne figure deux fois (amélioration de « pas de doublon consécutif », proposée à Nicolas dans cette fiche).
  - `-max-store-size` relevé du défaut de 5 Mo à une valeur qui laisse passer une capture de l'écran entier en PNG
    (à mesurer sur `caladan` : `grim` de l'écran 1920 × 1200 et de l'écran externe le plus grand ; proposition
    32 Mo). Le pire cas en mémoire reste cinq fois cette borne.
- cliphist ne stocke rien quand `CLIPBOARD_STATE` vaut `sensitive` (marqueur `x-kde-passwordManagerHint`, posé par
  KeePassXC). La valeur `clear` (posée par `wl-copy --clear`, que « Oublier » appelle sur l'entrée de tête) et la valeur
  `nil` feraient retirer une entrée stockée par cliphist 0.7.0 : `dunei-presse-papiers stocke` les écarte donc
  avant tout appel à cliphist. La fermeture de l'application source ne fait rien perdre à l'historique.
- Un veilleur ou deux : une image copiée depuis Firefox est offerte en texte (HTML) et en image. Deux veilleurs
  typés risquent de l'enregistrer deux fois ; un seul veilleur sans `--type` risque de ne garder que le HTML. Le
  constructeur éprouve les deux sur `caladan` (copie d'image dans Firefox, capture `Print`, copie dans kitty) et
  retient celui qui produit une seule entrée juste (choix de l'assistant).

### Surface : le module `coque/PressePapiers/`

- **Calque** : une `PanelWindow` à part, namespace `dunei-presse-papiers`, couche Overlay, ancrée au bord gauche,
  centrée en hauteur sur l'écran qui a le focus. Matière E3 au verre de la presqu'île (`glass.presquile`), règle de
  flou générée depuis `tokens.toml` comme celles des autres encoches. Rayon `presquile.rayon` sur les deux coins de
  droite, coins de gauche droits contre le bord. Taille de la surface constante une fois ouverte (mémoire
  « surface constante ») : la hauteur des cinq rangées est réservée, même avec moins de cinq copies.
- **Ouverture** : `SUPER + SHIFT + V` (`SUPER + V` bascule déjà flottant ou tuilé), liaison ajoutée à
  `raccourcis.lua` dans le groupe « Applications » ou « Session », avec une description pour l'aide-mémoire ;
  commande `qs ipc -c dunei call pressepapiers basculer`. Un second appui ferme. L'encoche glisse depuis le bord
  gauche selon le vocabulaire de mouvement (`motion.toml`) et respecte le mode mouvement réduit (L2-07).
- **Lecture** : à chaque ouverture, la coque appelle `cliphist list -fields id,timestamp,mime,format,preview`
  (champs exacts à confirmer contre la 0.7.0) et ne garde que les cinq premières lignes. Pour une image, elle
  décode l'entrée vers `$XDG_RUNTIME_DIR/dunei/presse-papiers/<id>.<ext>` si le fichier n'existe pas déjà, puis
  l'affiche dans un `Image` en `asynchronous` avec un `sourceSize` à la taille de la vignette. Les fichiers dont
  l'identifiant n'est plus dans la liste sont supprimés à la même occasion. Aucune lecture n'a lieu tant que la
  surface est fermée.
- **Rangées** : numéro, vignette pour une image, libellé, âge relatif calculé depuis `timestamp`. Un texte de
  plusieurs lignes montre sa première ligne non vide. Une image s'intitule « Capture » quand ses dimensions sont
  celles d'un écran branché, « Image » sinon, suivies de « L × H ». L'entrée sous le curseur grandit et prend sa
  couleur ; les autres restent grisées ; chaque changement s'anime (mémoire « animer chaque état »).
- **Clavier** : la surface prend le clavier tant qu'elle est ouverte. Flèches haut et bas pour le curseur, touches
  1 à 5 pour choisir directement, Entrée pour remettre, Suppr pour oublier, Échap pour fermer.
  Une `HyprlandFocusGrab` ferme la surface au premier clic dehors.
- **Oublier** : Suppr retire l'entrée sous le curseur (`cliphist delete`) et supprime sa vignette. Si c'est l'entrée
  de tête, donc la copie courante, Suppr vide aussi le presse-papiers (`wl-copy --clear`) : c'est le garde-fou
  accepté par Nicolas pour un mot de passe copié depuis Bitwarden. La surface reste ouverte, les rangées suivantes
  remontent en s'animant, et le curseur reste au même rang ou passe au dernier (choix de l'assistant).
- **Souris** : le survol déplace le curseur, le clic remet l'entrée.
- **Remettre** : `cliphist decode <id> | wl-copy --type <mime>`, lancé détaché pour que le processus `wl-copy`, qui
  sert désormais la sélection, survive à la fermeture de la surface. La surface se ferme aussitôt après. Le veilleur
  voit la nouvelle copie et la remonte en tête.
- **Vide** : sans aucune copie, la surface affiche une seule ligne grisée, « Aucune copie pour l'instant ».

### Documentation

- Backlog : L2-31 passé à « fait », avec les décisions.
- Journal : la voie cliphist en mémoire, l'emplacement G2, le rejet du collage simulé et de `wl-clip-persist`,
  `SUPER + SHIFT + V`, la remontée des doublons en tête.
- Carnet : le paquet, l'unité et sa place dans `session.toml`, le raccourci dans la table des raccourcis.
- Notes de direction : état d'avancement et prochaine étape.
- Bible : la nouvelle surface citée parmi les encoches de bord, si la bible les recense.

## Laissé au constructeur

- Le nom et la forme du fichier qui porte les options communes de cliphist.
- La valeur exacte de `-max-store-size`, après mesure.
- Le groupe de l'aide-mémoire où ranger le raccourci.
- Le format d'âge relatif au-delà d'une heure (« il y a 2 h », « hier »).
- Le choix entre un singleton et un objet du module pour la lecture de cliphist.

## Ce que la mise en œuvre a tranché

- **Outil et script (D282).** Un seul script, `config/bin/dunei-presse-papiers` (`liste`, `remettre`, `oublier`,
  `stocke [texte|image]`, `veille`), remplace le script de veille et le fichier d'options communes : les options de
  cliphist ne vivent qu'en son sein.
- **Taille et horodatage (D284).** cliphist 0.7.0 n'a ni `list -fields` ni `-max-store-size` : la fiche se fondait sur la
  branche de développement. Le plafond est fixe, environ 5 Mo par copie ; une capture `grim` de l'écran 1920 × 1200 pèse
  756 Kio. Le type MIME se déduit de l'aperçu, et le script note lui-même l'heure de chaque copie (`stocke`, sous verrou
  `flock`, dans `presse-papiers.horodatages.json`, en mémoire).
- **Un veilleur ou deux (D283).** Deux veilleurs. À l'essai de « Copier l'image » dans Firefox, l'image entrait deux fois
  (un fragment HTML et le PNG) ; le veilleur texte écarte désormais toute copie qui offre aussi un type `image/*`. Coût :
  une copie à la fois riche et image (cellules de tableur) ne garde que l'image.
- **Curseur et survol (D288).** La rangée courante passe de 44 à 52 px, son texte de 13 à 15, sa vignette de 64 × 36 à
  80 × 45. Le survol ne déplace le curseur que sur un vrai mouvement du pointeur.
- **« Capture » (D288).** Les dimensions de l'écran sont les tailles physiques lues dans `Hyprland.monitors`, la taille
  logique de Quickshell ne correspondant pas à l'échelle 1,25.
- **Lecture (D288).** La surface n'affiche son contenu qu'après la lecture déclenchée par l'ouverture, une seule lecture
  à la fois ; la hauteur de cinq rangées est réservée.
- **Raccourci (D287).** Groupe « Applications » de l'aide-mémoire, description « Presse-papiers ».

## Historique des versions

| Version | Date | Changement |
| --- | --- | --- |
| 0.1 | 2026-12-02 | Première version : cliphist en mémoire, encoche du bord gauche (G2), remise sans collage simulé |
| 0.2 | 2026-12-02 | Relecture du constructeur : Bitwarden sans marqueur sensible, garde-fou accepté par Nicolas ; Oublier vide la copie courante ; `clear` jamais posé ; un veilleur ou deux à éprouver |
| 0.3 | 2026-12-02 | Ce que la mise en œuvre a tranché : script unique, cliphist 0.7.0 réel (plafond, MIME, horodatage), deux veilleurs, curseur, « Capture », lecture |
| 0.4 | 2026-12-02 | Relecture finale : `clear` est posé par `wl-copy --clear`, `stocke` écarte `clear` et `nil` |
| 0.5 | 2026-12-02 | Recette : dix copies, touche 0 pour la dixième, pied d'aide retiré (D289) |
