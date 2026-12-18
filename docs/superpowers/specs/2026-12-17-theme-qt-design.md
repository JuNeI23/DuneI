# Thème de plateforme Qt pour la session (L2-49) — fiche

Version 1.1 · 17 décembre 2026

## Intention

Dolphin, seule application Qt de la machine, et les dialogues de fichiers Qt ne parlent pas la langue de DuneI.
Nicolas les trouve « moches », sans cohérence ni cohésion avec la coque. La chaîne de thème génère pourtant déjà un
`kdeglobals` (couleurs du thème actif, polices, thème d'icônes DuneI), et le démon de thème (L2-26) émet déjà, après
chaque réécriture, le signal `org.kde.KGlobalSettings.notifyChange` (`dunei_theme/appliquer/recharges.py`). Rien ne
s'y accroche : aucun thème de plateforme Qt n'est posé, et depuis KColorScheme 6.19 une application KDE ignore
`kdeglobals` quand la plateforme n'est pas `kde` (bogue KDE 511326). Dolphin retombe donc sur le schéma clair de
Breeze, quel que soit le thème de DuneI.

Nicolas a choisi, le 17 décembre 2026, de rester réaliste : une même langue (couleurs, polices, icônes, forme des
contrôles) dans la disposition actuelle de Dolphin. La revue complète, avec le style Darkly et une disposition calquée
sur Paramètres, est reportée au lot 4 (L4-28).

## Objectifs

- Dolphin et les dialogues de fichiers des applications Qt prennent les couleurs du thème actif, jour comme nuit,
  quelle que soit la teinte.
- Ils suivent une bascule de thème à chaud, sans relance, par le signal que le démon émet déjà.
- Leur police est celle de la coque, à la même taille apparente.
- Le style des contrôles est Breeze, celui que KDE maintient au rythme de Dolphin.
- Le thème d'icônes DuneI est demandé par Qt ; les noms qu'il ne couvre pas retombent sur sa chaîne d'héritage.
- Aucun composant de Plasma n'est installé au-delà du strict nécessaire, et aucun paquet ne vient de l'AUR.

## Hors du périmètre

- La disposition de Dolphin (barre d'outils, panneaux, menu) et le style Darkly : L4-28.
- Les icônes de dossiers et de fichiers, encore celles de Breeze, que le thème DuneI ne couvre pas : L4-12.
- Les applications GTK, le sélecteur de fichiers du portail (Firefox) et le portail KDE lui-même.
- Le verre et le flou dans les fenêtres Qt, les décorations de fenêtre (L2-42).

## Voies examinées

Le repérage du 17 décembre 2026 (context7 n'indexe ni qt6ct ni plasma-integration : sources, dépôts et rices) puis deux
essais sur `caladan`, dans une configuration isolée du bureau 4, ont départagé les voies.

1. **qt6ct et Breeze.** Léger (0,7 Mo, dans `extra`). À l'essai, Dolphin ignore la palette de qt6ct comme `kdeglobals` :
   il n'est passé en sombre qu'en lui imposant un schéma `DuneI.colors` par `dolphinrc`, et il n'a pas suivi le
   remplacement de ce schéma sans relance. Écarté : la bascule jour/nuit exigerait de rouvrir Dolphin.
2. **plasma-integration et Breeze — retenue.** Le thème de plateforme KDE (`QT_QPA_PLATFORMTHEME=kde`) lit `kdeglobals`
   nativement et écoute `notifyChange`. À l'essai, Dolphin a pris le thème sombre sans réglage propre, puis il est passé
   à la teinte 200 à chaud, au seul signal. Il apporte aussi les dialogues de fichiers de KDE aux applications Qt, sans
   portail. Son défaut : dans Arch, il dépend de `xdg-desktop-portal-kde`, qui tire presque tout Plasma (kwin,
   plasma-workspace, kscreenlocker : 70 paquets, 118 Mo). Installé sans ce portail, il ne pèse que 11 Mo avec Breeze.
3. **plasma-integration et Darkly.** Plus proche de la coque (arrondis, transparence réglables), mais Darkly n'existe que
   dans l'AUR : exception à D56, recompilation à chaque montée de Qt ou de Plasma. Reportée à L4-28.
4. **Kvantum, hyprqt6engine, qtengine, style écrit par nous.** Écartés au repérage : pas de rechargement à chaud et
   icônes grisées dans Dolphin (Kvantum), projets jeunes sans dialogues KDE (hyprqt6engine, qtengine, absents des
   dépôts officiels), charge entière d'un style C++ (le nôtre).

## Conception

**Paquets.** `breeze` et `plasma-integration` rejoignent `paquets.toml`, avec leur raison. La dépendance de
plasma-integration envers `xdg-desktop-portal-kde` est satisfaite par un paquet local de DuneI, sans contenu, qui
déclare `provides=('xdg-desktop-portal-kde')` (appel de Claude, voir plus bas). Il est construit par `makepkg` depuis un
`PKGBUILD` versionné dans le dépôt. C'est `make paquets` (`paquets.py`) qui le construit et l'installe, **avant**
d'installer les paquets des dépôts : sur une machine neuve, plasma-integration trouve ainsi sa dépendance satisfaite et
pacman ne tire jamais le portail. `make paquets` le reconnaît comme déclaré sans le chercher dans les dépôts admis. Ainsi un `pacman -Syu` ordinaire, à la main ou par `dunei-maj`, ne tire jamais Plasma quand
plasma-integration monte de version. L'exception (un paquet hors des dépôts, sans code, qui ne fait que déclarer une
dépendance satisfaite) est écrite au journal.

**Session.** Le module d'environnement de Hyprland (`config/hypr/modules/env.lua`) pose `QT_QPA_PLATFORMTHEME=kde` à
côté de `QT_WAYLAND_DISABLE_WINDOWDECORATION`. Seules les applications lancées après la prise en compte de la variable
en profitent ; la recette se fait donc dans une session ouverte après `make install`. La coque n'en veut pas : elle
dessine elle-même ses couleurs, ses polices et ses icônes (`//@ pragma IconTheme`), et le thème de plateforme KDE n'y
ajouterait que du poids et des palettes concurrentes. Aujourd'hui `dunei-coque.service` ne reçoit pas les variables
de `env.lua`, mais rien ne le garantit : l'unité retire explicitement `QT_QPA_PLATFORMTHEME` (`UnsetEnvironment=`),
et un test le vérifie.

**kdeglobals.** L'émetteur `dunei_theme/emitters/kde.py` garde ses sections ; deux corrections :
- la taille des polices `font` et `fixed` est écrite en points, et non plus en pixels : `base_size` (13 px) devient
  9,75 points, soit la même taille apparente que la coque à toute échelle ; la conversion (px × 0,75, Qt comptant
  96 points par pouce logique) est faite dans l'émetteur, jamais écrite en dur ;
- les commentaires d'en-tête, qui annoncent un fichier `color-schemes` et `kde-gtk-config` jamais déployés, disent ce
  que le fichier fait réellement.
`widgetStyle=Breeze` et `[Icons] Theme=DuneI` restent tels quels. Les fichiers dorés sont régénérés.

**Rechargement à chaud.** Aucun code neuf : le démon émet déjà `notifyChange 0 0` quand la cible `kde` change. La
recette vérifie que Dolphin suit une bascule jour/nuit et un changement de teinte sans relance.

**Dialogues.** Le thème de plateforme KDE remplace les dialogues nus de Qt par ceux de KDE dans les applications Qt ;
rien n'est à configurer. Le sélecteur du portail (Firefox) n'est pas touché.

**Tests.**
- Le test du module d'environnement attend désormais les deux variables ; l'unité de la coque retire la variable.
- L'émetteur KDE : taille en points dérivée de `base_size`, absence de toute valeur écrite en dur.
- `paquets.py` : le paquet local est reconnu comme déclaré, n'est pas exigé des dépôts admis, et `make paquets` ne
  signale ni ne retire `plasma-integration`.
- La construction du paquet local : `PKGBUILD` valide, `provides` exact, aucun fichier installé.

**Recette à l'écran.** Dans une session neuve : Dolphin au thème nuit puis jour, bascule à chaud sans relance,
changement de teinte, dialogue « Ouvrir » de KDE, et une capture grim de Dolphin à côté de Paramètres pour juger la
taille apparente du texte (la conversion en points suppose que Qt applique la même échelle que la coque, 1,25).

**Documentation.** Journal (voie retenue, exception du paquet local, taille en points), carnet d'installation (paquets,
variable, paquet local), backlog (L2-49 fait), notes de direction.

## Appels de Claude

Le paquet local a été validé par Nicolas le 17 décembre 2026 ; les autres appels sont à vérifier à la lecture.

- **Le paquet local plutôt que `--assume-installed`.** L'option de pacman ne vaut que pour la commande qui la porte et
  n'a pas d'équivalent dans `pacman.conf` : le premier `pacman -Syu` tapé à la main après une montée de plasma-integration
  installerait le portail et Plasma. Le paquet local tient d'une mise à jour à l'autre. Il est sans code, si bien qu'il
  ne demande ni relecture d'un tiers ni recompilation.
- **La variable dans `env.lua`**, là où DuneI pose déjà ses variables Qt, plutôt que dans l'environnement d'`uwsm`.
- **La taille en points**, calculée depuis le jeton en pixels, et jugée à l'écran à la recette.
- **La coque protégée de la variable** par son unité, plutôt que laissée à l'abri par hasard.
- **L'ordre dans `make paquets`** : paquet local d'abord, dépôts ensuite.

## Laissé à l'exécution

- Le nom du paquet local et l'emplacement de son `PKGBUILD` dans l'arbre (`setup/` ou un dossier `paquets/`).
- La manière dont `paquets.py` le construit et l'installe (`makepkg` puis `pacman -U`), idempotente, sans
  reconstruire un paquet déjà installé à la même version.
- Sur `caladan`, plasma-integration a été installé pour l'essai par `--assume-installed` ; le paquet local y est posé
  pendant l'exécution, par une commande `sudo` que Nicolas lance lui-même.

## Historique des versions

| Version | Date | Changement |
| --- | --- | --- |
| 1.0 | 2026-12-17 | Première version, après le repérage et les deux essais sur `caladan` |
| 1.1 | 2026-12-17 | Relecture du constructeur : paquet local construit par `make paquets` avant les dépôts, coque protégée de la variable, recette de la taille à l'écran |
