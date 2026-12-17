# Avis « mises à jour prêtes » — fiche de conception (L2-38)

Version 1.1 — 17 décembre 2026.

## Intention

Depuis D57, `dunei-precharge` télécharge chaque jour les mises à jour dans le cache de pacman, sans les installer, et
`dunei-maj` les installe en une commande, après lecture des actualités Arch. Rien ne dit à Nicolas que des paquets
l'attendent : il doit penser à lancer `dunei-maj`, si bien que la machine peut prendre du retard, correctifs de sécurité
compris. L'avis montre dans la barre que des mises à jour sont prêtes, au bon moment seulement, et ouvre la mise à jour
d'un clic.

Le repérage a relevé un défaut qui ruinerait l'avis : le préchargement échoue presque chaque jour (deux succès sur une
dizaine depuis le 1er décembre 2026). Son minuteur, rattrapé à la sortie de veille, se déclenche dans la même seconde que
le réveil, avant le retour du Wi-Fi, et `checkupdates` répond « Cannot fetch updates » ; `network-online.target`, atteint
depuis le démarrage, ne protège rien. La réparation fait partie de la feature.

## Ce que Nicolas a décidé

- **Quand l'avis paraît** : dès qu'un paquet sensible attend, ou dès que quatre jours ont passé depuis la dernière mise à
  jour complète et qu'au moins un paquet attend. Hors de ces cas, rien dans la barre, même si des paquets attendent :
  Arch publie presque chaque jour, et un avis permanent contredirait le silence visuel de la barre.
- **Ce que fait un clic** : il ouvre un terminal flottant, de taille réduite, au centre de l'écran, « comme dans une
  démo d'app macOS », qui exécute `dunei-maj`.
- **Son aspect**, choisi sur maquette (`.superpowers/preview/maj/`) : le glyphe Phosphor `package` (graisse bold, D101),
  portant la **pastille** de la cloche (L2-67) avec le nombre de paquets en attente ; posé **avant la cloche**, premier
  élément du groupe de droite ; terminal **moyen, 860 × 540** px logiques.
- **L'architecture** : voie A, un fichier d'état tenu par le système, que la coque surveille sans interroger.

## Approches

- **A — fichier d'état tenu par le système (retenue).** Un script écrit `/var/lib/dunei/maj.json` après chaque
  préchargement et après chaque transaction pacman ; la coque le surveille par `FileView` et applique la règle
  d'apparition. Aucune interrogation périodique ; l'avis s'éteint dès la fin de `dunei-maj`.
- **B — la coque interroge.** Lecture de la base de `checkupdates` et du journal de pacman toutes les quelques minutes,
  comme le font les rices repérés (end-4 dots-hyprland, modules Waybar de HyDE et ML4W). Moins de pièces système, mais une
  interrogation permanente et une dépendance au dossier interne de `checkupdates` dans `/tmp`. Écartée.

## Objectifs

1. Le préchargement réussit après une sortie de veille et survit à un redémarrage.
2. L'état des mises à jour en attente est publié dans un fichier lisible par l'utilisateur, à jour après chaque
   préchargement et chaque transaction pacman.
3. La barre montre l'avis selon la règle décidée, avec la pastille du nombre.
4. Un clic ouvre `dunei-maj` dans un terminal flottant centré de 860 × 540, ou ramène celui déjà ouvert.

## Hors du périmètre, et ce qui ferait échouer la feature

- Aucune installation automatique (D57). Ni AUR ni Flatpak : DuneI n'en a pas. Pas de liste des paquets ni de popover
  (le clic va droit au terminal). Pas de tri des miroirs (L2-39).
- Échec même si tout fonctionne : un avis présent en permanence ; un avis qui reste après une mise à jour faite ; une
  coque qui interroge le système en boucle ; une pastille qui ne suit pas la bible de la cloche.

## Conception

### 1. Préchargement réparé (`systeme/etc/systemd/system/dunei-precharge.service`)

- `nm-online -q -t 120` (première `ExecCondition` depuis la version 1.1, sortie 255 sans réseau ; voir D377) : attend que NetworkManager annonce une connexion active, ce qui absorbe
  la course du réveil. Ni `-s` (rend la main aussitôt après le démarrage) ni `-x` (sort si NetworkManager se réveille
  encore) : voir `man nm-online`.
- `Restart=on-failure`, `RestartSec=1min`, `RestartSteps=4`, `RestartMaxDelaySec=30min`, et dans `[Unit]`
  `StartLimitBurst=6`, `StartLimitIntervalSec=2h` : un miroir ou un DNS encore absent est retenté à délais croissants,
  puis le service échoue proprement. `SuccessExitStatus=2` reste (rien à mettre à jour). L'`ExecCondition` de la
  connexion mesurée reste en tête : une connexion mesurée n'est jamais retentée.
- `Environment=CHECKUPDATES_DB=/var/lib/dunei/checkup-db` et `StateDirectory=dunei` : la base temporaire de
  `checkupdates` quitte le tmpfs de `/tmp` et survit au redémarrage.
- `ExecStartPost=` lance le script d'état (section 2).

### 2. Script d'état `dunei-maj-etat` (`systeme/usr/local/lib/dunei/dunei-maj-etat`)

Rôle : écrire `/var/lib/dunei/maj.json`, en 0644, de façon atomique (écriture dans un fichier voisin puis renommage).

```json
{"paquets": ["linux 6.18.2.arch1-1 -> 6.18.3.arch1-1", "…"], "derniere": "2026-12-10T18:24:00+01:00", "ecrit": "…"}
```

- `paquets` : la sortie de `pacman -Qu --dbpath /var/lib/dunei/checkup-db`, débarrassée des paquets ignorés (lignes
  `[ignoré]`), comme le fait `checkupdates`. Code 1 de pacman = liste vide, pas une erreur. Base absente = liste vide.
- `derniere` : la date de la dernière mise à jour complète **réussie** de `/var/log/pacman.log`, ou `null` : une ligne
  `[PACMAN] starting full system upgrade` suivie d'un `[ALPM] transaction completed` avant le `-Syu` suivant. pacman
  écrit la première ligne dès qu'un `-Syu` démarre, même refusé ou en échec ; la prendre seule laisserait un
  `dunei-maj` abandonné remettre le délai à zéro (choix de Claude, après relecture).
- Le script est posé en 0644 par `deploy.py`, comme tout fichier de `systeme/` : la règle pacman et l'`ExecStartPost`
  l'appellent par son interpréteur (`/usr/bin/bash …`), sans toucher au déploiement (choix de Claude).
- Le script n'appelle **jamais** `checkupdates` : son `trap` efface `db.lck` sans condition et casserait un `-Sy` en
  cours du service.
- Le script ne décide rien : la règle d'apparition et la liste des sensibles vivent côté coque (section 4), pour se
  régler sans toucher au système.

### 3. Règle pacman (`systeme/etc/pacman.d/hooks/dunei-maj-etat.hook`)

Calquée sur `dunei-cache.hook` : `Operation = Install / Upgrade / Remove`, `Type = Package`, `Target = *`,
`When = PostTransaction`, `Exec = /usr/bin/bash /usr/local/lib/dunei/dunei-maj-etat`. Après un `-Syu`, les paquets passés à jour
quittent d'eux-mêmes la liste (leur version locale rattrape la base durable) : l'avis s'éteint.

### 4. Coque : état et règle (`coque/Barre/` ou un module `Maj/`)

- Un singleton `EtatMaj` lit `/var/lib/dunei/maj.json` par `FileView` (`watchChanges`, `onFileChanged: reload()`,
  `onLoadFailed` pour un fichier absent, `printErrors: false`), sur le modèle de `coque/Presquile/AnnonceurTeinte.qml`.
- Il publie `nombre`, `sensibles` (paquets de la liste qui correspondent aux motifs sensibles) et `visible` :
  `nombre > 0 && (sensibles.length > 0 || maintenant − derniere ≥ délai)`. Une `derniere` nulle compte comme ancienne.
- Le passage du délai se réévalue par une minuterie d'une heure (aucune lecture du système, un simple calcul).
- Jetons, nouvelle section `[maj]` de `tokens.toml`, lue sous `Theme.maj.*` :
  `delai_jours = 4` ; `sensibles = ["linux", "linux-lts", "linux-zen", "linux-hardened", "linux-firmware*",
  "amd-ucode", "intel-ucode", "glibc", "systemd"]` (motifs de nom, `*` final permis) ; `terminal = [860, 540]`.

### 5. Coque : l'élément de barre

- `ElementBarre` cliquable, icône `package` ajoutée au thème d'icônes par `icones/correspondances.toml` (section
  `[barre]`, nom freedesktop à retenir, par exemple `software-update-available` = `package`), posé avant la cloche dans
  `Barre.qml` et couvert par le masque de saisie.
- Pastille : celle de la cloche (`PastilleCloche` ou sa partie pilule extraite en composant commun), mêmes jetons
  `[cloche]`, même texte (`textePastille` : deux chiffres puis « 99+ »), sans la boule. Apparition et disparition de
  l'élément en fondu et en échelle au ressort `state`, comme la pastille ; changement de nombre en fondu croisé.
- Survol, appui : ceux de la barre (D92, D100). Aucun popover, donc aucune descente d'icône.

### 6. Le terminal flottant

- Clic : si `Hyprland.toplevels` porte une fenêtre de classe `dunei-maj`, la coque la focalise par son adresse
  (`hl.dsp.focus`), ce qui fait sauter Nicolas sur le bureau où elle se trouve, comme il l'a choisi ; sinon elle lance `uwsm app -- kitty -1 --class dunei-maj -e dunei-maj --attendre` par
  `Quickshell.execDetached`.
- `dunei-maj --attendre` (option nouvelle) : à la fin, réussie ou non, affiche « Entrée pour fermer. » et attend une
  ligne ; sans l'option, rien ne change pour un appel au terminal.
- Règle de fenêtre dans `M.behaviour` de `config/hypr/modules/regles.lua` :
  `{ name = "fenetre-maj", match = { class = "^dunei-maj$" }, float = true, size = { 860, 540 }, center = true,
  animation = "slide bottom" }` : le terminal monte depuis le bas comme la fenêtre Paramètres (D172), choix de Nicolas,
  la taille venant du jeton `[maj] terminal` par la génération des règles si celle-ci le permet (sinon, valeur écrite
  dans `regles.lua` avec renvoi au jeton, à arbitrer par le constructeur selon le motif des règles existantes).

## Tests

- Script d'état : base durable factice et faux `pacman.log` → JSON attendu (liste vide, paquets ignorés, base absente,
  journal sans mise à jour complète, écriture atomique en 0644).
- `EtatMaj` : règle d'apparition (sensible seul, délai atteint ou non, `derniere` nulle, liste vide), motifs sensibles.
- Barre : l'avis paraît, disparaît et ne prend place qu'avec un état visible ; masque de saisie.
- Unité : `systemd-analyze verify` ; recette réelle : sortie de veille, préchargement réussi au journal.

## Recette à l'écran

Avis absent (rien à faire), avis au délai, avis par un paquet sensible, pastille « 99+ », jour et nuit ; clic : terminal
centré 860 × 540, second clic qui le ramène, « Entrée pour fermer », avis éteint après la mise à jour ; préchargement
réussi au réveil suivant.

## Laissé au constructeur

Emplacement exact du module QML ; nom freedesktop de l'icône ; extraction ou non d'un composant `Pastille` commun ;
transport de la taille du terminal du jeton vers la règle Hyprland.

## Historique des versions

| Version | Date | Changement |
| --- | --- | --- |
| 1.0 | 2026-12-17 | Première version, après les choix de Nicolas (règle, clic, maquette, voie A), la relecture du constructeur (mise à jour réussie, script par bash), le saut sur le bureau du terminal et sa montée depuis le bas |
| 1.1 | 2026-12-17 | Relecture finale : l'attente du réseau passe en `ExecCondition`, avant le contrôle de connexion mesurée ; toute commande pacman efface le candidat de `derniere` (D377) |
