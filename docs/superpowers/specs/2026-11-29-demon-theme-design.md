# L2-26 · Démon de thème et rechargement à chaud — conception

Version 0.6. Historique en fin de document.

## Intention

Aujourd'hui, seule la coque suit le thème. `dunei-theme` écrit `~/.config/dunei/theme.json` (famille et moment) ; la
coque le surveille et bascule d'un bloc, en environ 0,05 s. Tout le reste est figé à la construction, sur la nuit
thématisée et la teinte 55 de `tokens.toml` : les jetons de Hyprland, `gtk-3.0-gtk.css`, `gtk-4.0-gtk.css`,
`kdeglobals` et `appearance-portal.conf` sont même générés dans `generated/` sans que `make install` les pose. Le
portail d'apparence n'a aucun fournisseur de `org.freedesktop.portal.Settings` sur la machine (constaté :
`ReadOne` répond « No such interface ») ; kitty n'a aucune couleur DuneI. Enfin, choisir un fond dans la galerie
ne change pas la teinte, alors que `dunei_theme.hue` sait l'extraire.

L2-26 fait suivre le thème par tout ce qui peut le suivre, à chaud quand l'application le permet, à sa prochaine
ouverture sinon, et lie la teinte au fond d'écran. Sans lui, le bouton jour/nuit n'est vrai qu'à moitié et le futur
panneau de thème des paramètres n'aurait aucun effet.

## Objectifs

1. Une bascule de famille ou de moment, et un changement de teinte, se propagent à toutes les cibles du tableau
   « Cibles », dans un ordre fixe, sans qu'aucun processus de DuneI ne tourne au repos.
2. La coque anime la bascule : ses couleurs glissent par les ressorts existants au lieu de sauter. Cela révise D83
   (« la bascule s'applique d'un bloc, sans animation »), conformément à la règle « tout changement visible
   s'anime ».
3. Chaque fond d'écran garde la teinte que Nicolas a acceptée pour lui (option C, choisie par Nicolas) : au premier
   passage d'un fond, la coque propose sa teinte dans la presqu'île ; aux passages suivants, la teinte mémorisée
   s'applique sans question.
4. Les sorties générées pour les applications, jamais posées jusqu'ici, sont déployées par `make install` sans
   écraser les fichiers de l'utilisateur.
5. `coque-tokens.json` porte un numéro de version de schéma écrit par le générateur, et `Theme.qml` valide le
   document entier contre lui (reliquat laissé à L2-26 dans le carnet, section L2-01).

## Non-objectifs

- Déclenchement automatique du moment (heures fixes, coucher du soleil) : écarté par Nicolas, « pas pour l'instant ».
- Paire de fonds jour et nuit, voile sombre de nuit sur le fond : écartés par Nicolas (option A, le même fond).
- Le panneau de thème des paramètres, le réglage du facteur de chroma dans une interface, le retour du jour
  thématisé (lot 4, D102), les raccourcis globaux (L2-28).
- Firefox et Chromium (non installés), une extension de couleurs DuneI pour Code - OSS (chantier à part).
- tuigreet, la console et le curseur de la souris : hors session ou sans thème DuneI aujourd'hui.
- Relancer de force une application qui ne sait pas recharger.

## Anti-objectifs

L2-26 échoue, même s'il fonctionne, s'il :
- laisse un processus de DuneI vivant au repos (sobriété, D80) ;
- écrase un fichier que l'utilisateur a écrit (`gtk.css`, `kdeglobals`, `kitty.conf`, réglages de Code) : DuneI
  ajoute un import ou fusionne ses seules clés ;
- laisse une application « en retard d'un cran » (l'ancien mode après une bascule), défaut constaté chez DMS et
  noctalia quand l'ordre des étapes n'est pas tenu ;
- recharge Hyprland plusieurs fois pour une bascule, ou à chaque clic d'une rafale ;
- produit une couleur hors du générateur : toute couleur vient de `dunei_theme`, planchers de contraste compris.

## Contraintes

- Code agnostique de la machine (règle 5) : aucun chemin propre à `caladan`, aucun identifiant d'écran.
- `generated/` ne s'édite jamais (D77) ; la régénération à l'exécution écrit sous le dossier de l'utilisateur, pas
  dans le dépôt.
- `theme.json` reste un fichier de la machine que `make install` ne crée ni n'écrase (D83).
- Les essais visibles se font sur les bureaux 1 à 4 ; la recette se juge à l'écran par Nicolas, captures grim à
  l'appui, maquette comparée à l'écran réel.
- Quickshell garde la surveillance actuelle de `theme.json` et de `coque-tokens.json` ; aucune nouvelle dépendance
  de la coque.

## Approches considérées

**Forme du démon** (choisie par Nicolas : B).
- *A. Une commande chef d'orchestre* : `dunei-theme` et `dunei-fond` régénèrent et rechargent eux-mêmes. Zéro au
  repos, mais toute autre écriture du choix laisse les applications en retard.
- *B. Un démon à la demande* : une unité systemd utilisateur `.path` surveille les fichiers d'état et lance un
  service `oneshot` qui régénère, recharge, puis s'éteint. Zéro au repos, un seul chemin quel que soit l'auteur du
  changement. **Retenue.**
- *C. Un démon permanent sur D-Bus* : plus riche, mais un processus vit en permanence pour un gain imperceptible.

**Mémoire de la teinte par fond** (choisie par Nicolas : C).
- *A. Imposée* à chaque nouveau fond ; *B. proposée* à chaque fois ; *C. liée au fond* : proposée au premier
  passage, rappelée ensuite. **Retenue.**

**Fournisseur du clair/sombre du portail** (choisi par Nicolas : A).
- *A. `xdg-desktop-portal-gtk`*, piloté par `gsettings org.gnome.desktop.interface color-scheme` : paquet officiel,
  activé à la demande, voie suivie par DMS et noctalia ; ne sert pas `accent-color`. **Retenu.**
- *B. Un fournisseur DuneI en Python* (`org.freedesktop.impl.portal.Settings`) : servirait aussi l'accent exact,
  mais un processus resterait vivant pour émettre les changements. Il pourra remplacer A plus tard sans toucher au
  reste.

Écartés d'emblée : matugen et wallust, qui imposeraient leurs propres couleurs en conflit avec la bible ; darkman,
dont le fichier `.portal` se limite à sway et niri.

## Conception

### Les fichiers d'état

- `~/.config/dunei/theme.json` gagne une clé facultative `teinte` (entier de 0 à 355, pas de 5°) :
  `{"famille": …, "moment": …, "teinte": 55}`. Absente, la teinte est celle de `tokens.toml`. `dunei-theme` gagne
  la forme `dunei-theme teinte <degrés>`, validée et quantifiée, écrite par fichier temporaire et renommage comme
  aujourd'hui ; ses autres formes conservent la teinte présente. Une teinte interdite (voir « Teintes valides ») est
  refusée avec le code 2. La coque continue de lire famille et moment seuls.
- `$XDG_STATE_HOME/dunei/teintes.json` (par défaut `~/.local/state/dunei/`) : la mémoire des teintes par fond, une
  entrée par image, clé = empreinte SHA-256 du contenu du fichier (un fond renommé ou déplacé reste reconnu),
  valeur = `{ "teinte": h, "chemin": dernier chemin connu }`. *Choix du concepteur* : l'empreinte du contenu plutôt
  que le chemin et la date, plus robuste pour un coût de lecture négligeable sur une image de quelques Mo. Le fond
  du thème (`origine: theme`) a sa propre entrée, de clé `theme`. **La teinte appartient au fond** (décision de
  Nicolas) : le service est le seul à écrire ce fichier, et y range la teinte appliquée sous l'entrée du fond
  courant, qu'elle vienne d'une proposition adoptée, d'une proposition gardée ou d'un choix à la main
  (`dunei-theme teinte`, plus tard le panneau). Revenir sur un fond rend donc la dernière teinte qu'il a eue.
- `$XDG_STATE_HOME/dunei/proposition.json` : la proposition en cours, `{ "image": …, "empreinte": …, "teinte": h,
  "achromatique": bool, "accent": "#rrggbb" }`, écrite par le service et supprimée à la réponse. La coque la surveille.
  `accent` est l'accent du thème actif à la teinte proposée, calculé par le service pour la pastille de la
  presqu'île : la coque ne calcule jamais de couleur.

### Le démon

`dunei-theme.path` (unité utilisateur, attachée à `graphical-session.target`) porte deux `PathChanged=` :
`theme.json` et `bureau.json`. Il lance `dunei-theme-appliquer.service` (`Type=oneshot`), qui
exécute `dunei-theme-appliquer` (Python). Ses étapes :

1. **Regroupement.** Prendre un verrou `flock` ; attendre 100 ms de calme (500 ms au plus depuis le
   déclenchement) avant de lire l'état, pour fusionner une rafale de clics.
2. **Lire l'état** : famille, moment, teinte, fond courant.
3. **Fond.** Si le fond a changé depuis la dernière application : teinte connue dans `teintes.json` (le fond du
   thème l'est toujours, 55 au départ) → l'écrire dans `theme.json` (ce qui relancera un tour, l'étape 9
   l'absorbe) ; image inconnue → extraire par `dunei_theme.hue.decide`, recaler sur la teinte valide la plus proche
   et écrire `proposition.json`, la teinte en vigueur ne changeant pas encore. Si le fond n'a pas changé et
   qu'aucune proposition n'est en attente, ranger la teinte de `theme.json` sous l'entrée du fond courant ; une
   teinte écrite pendant qu'une proposition attend vaut réponse à cette proposition, qui est alors effacée.
4. **Générer** en mémoire, par `dunei_theme`, les sorties pour l'état lu : `coque-tokens.json` (les trois thèmes à
   la teinte voulue), et pour le thème actif, les cibles des applications. Une teinte interdite qui parviendrait
   jusque-là (`theme.json` écrit à la main) est refusée : rien n'est écrit, l'erreur va au journal.
5. **Comparer** chaque sortie au fichier en place ; ne rien écrire ni recharger pour une sortie identique.
6. **Écrire** les sorties changées, chacune par fichier temporaire et renommage dans son propre dossier.
7. **Recharger, dans cet ordre** (ordre tiré des défauts constatés chez noctalia et DMS) :
   a. Hyprland : un seul `hyprctl reload config-only` si un fichier de Hyprland a changé ;
   b. GTK3 : bascule de `gtk-theme` entre les deux emplacements `DuneI-A` et `DuneI-B` (voir « Cibles ») ;
   c. clair/sombre : `gsettings set org.gnome.desktop.interface color-scheme prefer-dark|prefer-light`,
      seulement si la valeur change ;
   d. GTK4 : aller-retour de `org.gnome.desktop.a11y.interface reduced-motion` (bascule, 100 ms, retour), qui
      fait relire les imports de `gtk.css` sans éclair ;
   e. Qt/KDE : signal D-Bus `/KGlobalSettings org.kde.KGlobalSettings.notifyChange(0, 0)` ;
   f. kitty : `SIGUSR1` à chaque processus kitty de l'utilisateur.
   Une étape dont l'outil manque est sautée et notée au journal, jamais fatale.
8. **Mémoriser** l'état appliqué (empreinte des entrées) dans `$XDG_STATE_HOME/dunei/applique.json`.
9. **Reboucler** : relire l'empreinte des entrées ; si elle a changé pendant le traitement, recommencer à l'étape 2.
   Une unité `.path` ne voit pas une écriture faite pendant que son service tourne (constaté dans `path.c`) :
   sans cette boucle, le dernier clic d'une rafale serait perdu.

La limite de déclenchement de systemd (2 s, 200 par défaut) est laissée par défaut ; le regroupement de l'étape 1
la rend inatteignable par un usage humain.

**Où vit le générateur à l'exécution.** `make install` copie le paquet `dunei_theme` et `tokens.toml` dans
`$XDG_DATA_HOME/dunei/theme/`, où le service les lit : le démon ne dépend pas de l'emplacement du dépôt.
*Choix du concepteur.* `make install` lance ensuite `dunei-theme-appliquer` une fois, de sorte qu'une installation
ne rétablisse jamais la teinte 55 par-dessus la teinte choisie.

### La proposition de teinte

À l'arrivée de `proposition.json`, la presqu'île présente une proposition : un libellé (« Teinte du fond »), une
pastille de l'accent proposé, et deux actions en texte, « Adopter » et « Garder ». Pour un fond sans couleur
dominante, la teinte proposée est la teinte de repli (`fallback_hue`, 255), avec le même libellé ; la teinte
proposée est toujours une teinte valide. « Adopter » appelle `dunei-theme teinte <proposée>`, « Garder »
`dunei-theme teinte <en vigueur>` : dans les deux cas le service range la teinte sous le fond et efface la
proposition, de sorte que le fond ne redemande plus (« Garder » mémorise la teinte présente, même choisie à la
main). Ignorer la proposition la laisse en place jusqu'au prochain changement de fond, qui la remplace.

*Revenir sur un refus.* `dunei-theme reproposer` lance `dunei-theme-appliquer --reproposer` ; le service, seul
écrivain de `teintes.json` et de `proposition.json`, prend son verrou, oublie l'entrée du fond actuel et vide le fond
mémorisé de `applique.json`, puis fait un tour normal : le fond redevient inconnu et `decider` écrit la proposition
sans toucher à la teinte en vigueur ni au thème. Si la teinte extraite égale déjà la teinte en vigueur, la
proposition est écrite quand même (`decider` ne compare pas une teinte extraite) : « Garder » la referme. Sans image
propre (fond du thème, image illisible), le service sort en 1 avec un message et ne modifie rien.

Forme validée par Nicolas sur maquette (`.superpowers/preview/proposition-teinte.html`, variante B, 2026-11-30) :
la proposition se pose à droite des bureaux, qui restent lisibles ; pastille de l'accent proposé, libellé « Teinte du
fond », puis deux boutons ronds à glyphe Phosphor bold, sans texte : une coche pour « Adopter », une croix pour
« Garder » (choix de Nicolas, à la place des actions en texte). Priorité dans l'arbitre : 1, sous le volume (2),
l'alerte (3) et la galerie (4), qui reculent d'un cran, car la proposition persiste et ne doit pas masquer un
module passager. Sous « ne pas déranger », elle reste affichée (elle répond à un geste), sans son ni retour d'elle-même
(D181) ; en plein écran, elle se cache et revient à la sortie.

### Teintes valides

Les planchers de contraste ne tiennent pas à toutes les teintes : essai du relecteur, 22 teintes sur 72 font tomber
au moins un plancher (10, 75, 80, 135 à 185, 280 à 305, 350, entre autres), alors que la construction se contente
d'avertir. Décision de Nicolas : une teinte qui fait tomber un plancher est **interdite**, jamais appliquée. Le
générateur calcule la liste des teintes valides (`dunei_theme`), `dunei-theme` et le service la respectent, et la
teinte extraite d'un fond se recale sur la valeur valide la plus proche (à égalité, la plus basse). `make check`
publie la liste des teintes interdites et échoue si la teinte par défaut ou la teinte de repli en fait partie. La
bible (chapitre 2) est corrigée : le plancher est garanti pour toute teinte *permise*, non pour toutes les teintes.
Rendre les 72 teintes valides en retouchant les jetons reste possible plus tard, comme travail de design à part.

### L'animation de la coque

`ColorSpring` cesse de reconnaître un changement de thème pour sauter : la bascule de famille, de moment ou de
teinte fait glisser toutes les couleurs par le ressort déjà employé pour les états. Le coût est relevé (ticks de
processeur pendant la bascule et au repos, D80) ; la coque revient à zéro au repos. Ce qui n'est pas porté par un
ressort aujourd'hui (disque et poignée désactivés, reliquat de L2-44) reste en saut.

### Cibles

| Cible | Sortie | Rechargement | Effet |
|---|---|---|---|
| Coque | `~/.config/dunei/coque-tokens.json` (les trois thèmes) | surveillance existante | à chaud, animé |
| Hyprland | `hyprland-tokens.lua`, copie existante sous `hypr/` | `hyprctl reload config-only`, une fois | à chaud |
| kitty | `~/.config/kitty/dunei-couleurs.conf`, inclus par `kitty.conf` : fond, texte, sélection et curseur seuls, tirés des rôles existants (décision de Nicolas ; les 16 couleurs ANSI restent au lot 4) | `SIGUSR1` | à chaud |
| GTK3 | `~/.local/share/themes/DuneI-{A,B}/gtk-3.0/gtk.css`, posé sur `adw-gtk3` ou `adw-gtk3-dark` selon le moment (paquet `adw-gtk-theme`) | bascule de `gtk-theme` | à chaud ; LibreOffice à la réouverture |
| GTK4, libadwaita | `~/.config/gtk-4.0/dunei.css`, importé par une ligne `@import` ajoutée à `gtk.css` | `color-scheme` puis pulsation `reduced-motion` | à chaud (non installés aujourd'hui : prêt) |
| Portail | `color-scheme` par `gsettings`, servi par `xdg-desktop-portal-gtk` | signal du portail | Code, Electron, kitty, libadwaita à chaud |
| Qt/KDE | groupes `[Colors:*]` et `[General]` fusionnés dans `~/.config/kdeglobals` | `notifyChange` | apps KDE à chaud, autres à la réouverture |
| Code - OSS | clé `window.autoDetectColorScheme: true` dans `~/.config/Code - OSS/User/settings.json` : fichier créé s'il manque ; sinon, clé insérée textuellement après l'accolade ouvrante si elle est absente (format JSONC, jamais réécrit) | portail | à chaud, thèmes intégrés |

Les deux emplacements GTK3 alternent à chaque changement de couleurs : GTK ne relit un thème que si son nom change.

`appearance-portal.conf`, devenu inutile (le portail est servi par `gsettings`), quitte les cibles, comme
`tokens.css`, que rien n'emploie hors des tests du crochet.

**Propriété des fichiers.** `coque-tokens.json` et `hyprland-tokens.lua` appartiennent désormais au démon :
`make install` cesse de les copier depuis `generated/` (qui reste la référence à la teinte par défaut, pour les
tests et la planche) et lance `dunei-theme-appliquer`, qui les écrit à la teinte choisie. Une installation ne fait
donc plus glisser la coque vers 55. Les contrôles de marque et de dérive de `deploy.py` s'appliquent à ces deux
fichiers comme sorties du démon.

### Paquets et réglages système

- `xdg-desktop-portal-gtk` et `adw-gtk-theme` entrent dans `paquets.toml` ; le second fournit le thème GTK3 sur lequel DuneI pose ses couleurs, car Adwaita de GTK3 ignore les couleurs nommées de libadwaita qu'émet `emit_gtk3`. `~/.config/xdg-desktop-portal/hyprland-portals.conf`, qui
  remplace en entier le fichier du paquet, en reprend le contenu (`default=hyprland;gtk`) et ajoute
  `org.freedesktop.impl.portal.Settings=gtk` ; `make install` redémarre
  `xdg-desktop-portal` quand ce fichier change (il n'est lu qu'au démarrage).
- `dconf` est déjà présent.

### Validation du schéma des jetons

Le générateur écrit une clé `_schema` (entier), à côté de la chaîne `_generated` existante, dans
`coque-tokens.json` ; `Theme.qml` refuse un document d'un autre
numéro, ou dont un groupe attendu manque, et garde alors les valeurs précédentes avec un `console.warn`.

## Tests

- Émetteurs : sorties de chaque cible pour les trois thèmes et plusieurs teintes ; liste des teintes valides ;
  recalage sur la plus proche ; une teinte interdite est refusée.
- `dunei-theme teinte` : validation, quantification, conservation de la teinte par les autres formes.
- Service : ordre des rechargements, étape sautée quand un outil manque, rien rechargé pour une sortie identique,
  regroupement d'une rafale, reprise d'un changement survenu pendant le traitement, mémoire des teintes,
  proposition écrite et effacée ; avec de faux binaires, groupe de processus tué en fin de test.
- Déploiement : import ajouté à `gtk.css` sans écraser, fusion de `kdeglobals`, clé de Code ajoutée si absente,
  `theme.json` jamais créé.
- Coque : schéma refusé, proposition affichée et ses deux actions.
- Recette à l'écran : bascule jour/nuit avec kitty, Code et une application GTK3 ouverts ; changement de fond
  inconnu puis connu ; relevé du coût au repos.

## Laissé au constructeur

- Le découpage du service en modules (`dunei_theme/appliquer/` ou voisin) et la forme exacte des émetteurs neufs.
- La façon de trouver les processus kitty (`/proc/*/comm`, `kitty` et `.kitty-wrapped`).
- Le sort de `tokens.css` selon ses consommateurs réels.

## Historique des versions

| Version | Date | Changement |
|---|---|---|
| 0.6 | 2026-11-30 | `dunei-theme reproposer` : fait réapparaître la proposition du fond actuel après un refus (service `--reproposer`) |
| 0.5 | 2026-11-30 | `proposition.json` porte l'accent proposé (`accent`), calculé par le service pour la pastille de la coque |
| 0.4 | 2026-11-30 | Proposition de teinte : maquette validée, variante B, deux boutons à glyphe, priorité 1, comportement sous « ne pas déranger » |
| 0.3 | 2026-11-30 | GTK3 posé sur adw-gtk3 (paquet `adw-gtk-theme`) : Adwaita de GTK3 ignore les couleurs nommées de libadwaita |
| 0.2 | 2026-11-29 | Relecture du constructeur : teintes interdites et recalage, teinte appartenant au fond, kitty réduit à quatre rôles, propriété des jetons par le démon, détails de Code, du portail et du schéma |
| 0.1 | 2026-11-29 | Première rédaction, après repérage (documentation et rices) et quatre arbitrages de Nicolas |
