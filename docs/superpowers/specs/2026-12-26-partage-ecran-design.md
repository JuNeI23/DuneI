# Partage d'écran et portails (L3-01 à L3-04) — fiche de conception

Version 0.2 — 2026-12-26

## Intention

Quand une application demande à partager l'écran, `xdg-desktop-portal-hyprland` ouvre aujourd'hui sa propre fenêtre
de choix, étrangère à la coque, et rien ne dit ensuite qu'un partage est en cours. JuneI choisira désormais ce qu'il
partage dans la coque, sur des vignettes de ses fenêtres, et verra dans la barre tout partage en cours, avec de quoi
l'arrêter. Le navigateur (L3-20) et la visioconférence (L3-21) reposeront sur cette base.

## Buts

- Choisir une fenêtre, un écran ou une zone, au clavier comme à la souris.
- Savoir d'un coup d'œil qu'un partage est en cours, et pouvoir l'arrêter depuis la barre.
- Ne jamais perdre le partage : si la coque ne répond pas, la fenêtre d'origine s'ouvre.
- Consigner l'état des autres portails (fichiers, apparence) et les éprouver là où ils ne l'ont pas été.

## Hors champ

- Le partage d'un bureau entier, que le portail 1.5.0 propose mais qui n'a pas été éprouvé.
- Le nom de l'application qui demande : le portail ne le transmet pas au sélecteur.
- Le choix du client de visioconférence (L3-21), l'import d'un VPN (L2-51), l'accent par le portail d'apparence (D265).
- Un sélecteur de fichiers propre à DuneI.
- « Se souvenir de ce choix » (drapeau `r` du portail), retiré par JuneI : une application pourrait reprendre un partage
  sans redemander, pour un gain limité aux logiciels de capture comme OBS. À rouvrir si l'un d'eux est adopté.

## Anti-buts

- Partager par mégarde : une fermeture, une erreur ou une coque qui tombe valent toujours un refus ou un repli sur la
  fenêtre d'origine, jamais un partage.
- Un témoin qui manque un partage, ou qui s'allume pour une simple capture d'écran.
- Un portail bloqué : il attend la réponse du sélecteur sans délai de garde.

## Faits éprouvés le 2026-12-26

Essais menés sur un bus D-Bus privé, avec un sélecteur factice, contre `xdg-desktop-portal-hyprland` 1.5.0-3 et
Hyprland 0.57.2-5.

- `screencopy:custom_picker_binary`, dans `~/.config/hypr/xdph.conf`, désigne le binaire lancé à chaque demande. Il est
  appelé avec `--allow-token` si `allow_token_by_default` est vrai.
- Il reçoit `XDPH_WINDOW_SHARING_LIST`, suite de `<id>[HC>]<classe>[HT>]<titre>[HE>]<adresse>[HA>]`, où l'adresse est
  celle de Hyprland en décimal, et `XDPH_OUTPUT_SHARING_LIST`, suite de `<longueur>:<nom>:<x>:<y>:<largeur>:<hauteur>;`.
  L'identifiant d'une fenêtre ne vaut que pour l'instance du portail qui l'a donné.
- Il répond une ligne `[SELECTION]<drapeaux>/<choix>` : drapeau `r` pour se souvenir ; choix `screen:<nom>`,
  `window:<id>` ou `region:<nom>@<x>,<y>,<l>,<h>`, en pixels logiques entiers, relatifs à l'écran. Les trois ont été
  acceptés. Une sortie en erreur sans réponse vaut une annulation.
- Le portail attend cette réponse de façon synchrone, sans délai de garde (lu dans sa source).
- Chaque partage crée un nœud PipeWire `node.name` = `xdg-desktop-portal-hyprland`, `media.class` = `Video/Source`,
  `media.name` = `xdph-streaming-…`. Il disparaît à la fermeture de la session.
- `pw-cli destroy <id>` supprime ce nœud sans faire tomber le portail. La réaction de Firefox reste à constater.
- L'événement `screencast` de Hyprland se déclenche aussi pour `grim` : il ne peut pas servir de témoin.

## Approches considérées

- **A. La fenêtre d'origine, réglée et éprouvée.** Rapide, sans code à entretenir ; mais une disposition étrangère à la
  bible, et des fenêtres désignées par leur seul titre.
- **B. Un sélecteur écrit dans la coque (retenue par JuneI).** Vignettes, clavier et aspect de la coque ; en échange,
  un format de réponse à suivre au fil des versions du portail. La fenêtre d'origine reste en secours.

Pour la forme de B, JuneI a retenu les vignettes posées sur le voile, comme `SUPER + Tab`, contre une île descendue de
la presqu'île, dont les vignettes seraient trop petites pour distinguer deux terminaux.

## Conception

### Le sélecteur

- Une `Scene` de la famille « attention », de namespace `dunei-attention-partage`, sans cadre ni plaque de verre :
  titre « Partager l'écran », onglets « Fenêtres », « Écran » et « Zone », rangée de vignettes et légende. Les
  onglets sont en texte seul, sans plaque.
- **Fenêtres** : les fenêtres reçues du portail, reliées aux `Toplevel` de la coque par leur adresse, dans l'ordre et
  l'aspect du sélecteur de fenêtres. La légende porte le médaillon, le titre et le bureau.
- **Écran** : une vignette par écran, avec son nom.
- **Zone** : un clic sur l'onglet, ou Entrée une fois l'onglet atteint par Tab, commence le tracé : la scène se
  retire, puis le calque de la capture (L2-30) s'ouvre en mode zone. Le relâchement partage la zone ; Échap refuse. Aucune
  image n'est écrite.
- **Clavier** : flèches pour choisir, Tab et Maj + Tab pour changer d'onglet, Entrée pour partager, Échap pour refuser.
  Un clic sur une vignette partage ; un clic sur le voile refuse. La marque du curseur est celle du sélecteur de
  fenêtres : agrandissement et estompe, sans accent.
- La réponse ne porte jamais le drapeau `r` : chaque partage passe par un choix.
- Le partage n'est répondu qu'au retrait du calque, pour que la première image ne montre pas le sélecteur.

### Le pont entre le portail et la coque

- `config/bin/dunei-partage` est le binaire désigné au portail. Il se connecte à une prise Unix que la coque ouvre dans
  `$XDG_RUNTIME_DIR`, y écrit la demande en une ligne JSON, puis lit deux lignes : l'accusé, puis la réponse.
- Prise absente, ou aucun accusé en deux secondes : il lance `hyprland-share-picker` à sa place, avec le même
  environnement et les mêmes arguments.
- Prise fermée après l'accusé (coque tombée ou relancée) : il sort en erreur, ce qui vaut un refus.
- Script disparu (portail relancé) : la coque voit la prise se fermer et referme le sélecteur.
- Une demande qui arrive alors qu'une autre est ouverte est refusée. Session verrouillée : la demande est refusée.

### Le témoin de la barre

- Un indicateur `Partage`, à l'icône « screencast » de Phosphor bold, absent hors partage, lit les nœuds PipeWire du portail par leur nom, sans processus de plus.
- Un clic ouvre un popover de 288 px au motif des réglages rapides : « Partage en cours », ce qui est partagé quand la
  coque l'a choisi elle-même (sinon « Écran partagé »), et « Arrêter » en texte. Plusieurs partages donnent autant de
  lignes.
- « Arrêter » supprime le nœud PipeWire du partage.

### Les autres portails

- **Fichiers (L3-03)** : `xdg-desktop-portal-gtk` est gardé. Celui de KDE n'est pas prévu pour tourner hors de Plasma, et
  D379 l'écarte déjà.
- **Apparence (L3-04)** : le clair et le sombre sont servis depuis L2-26 ; la limite sur l'accent (D265) est reconduite.

### Le déploiement

- `config/hypr/xdph.conf` est posé par `make install`, qui redémarre `xdg-desktop-portal-hyprland` quand il change. Le
  redémarrage coupe un partage en cours : `make install` ne le fait donc qu'à un changement réel du fichier.

## Tests

- Unitaires : lecture des listes du portail (titres hostiles compris), écriture de la réponse, zone arrondie à l'entier.
- Script contre une fausse prise : réponse, refus, prise absente, coque muette, coque tombée après l'accusé.
- Coque d'essai au patron du sélecteur de fenêtres, clavier exclusif coupé.
- Banc sur bus privé, repris des essais du 2026-12-26, avec le vrai script.
- Recette sur `caladan` : un partage de fenêtre, d'écran et de zone depuis Firefox, l'arrêt par la barre et l'arrêt par
  Firefox, et le repli coque arrêtée.

## Laissé au constructeur

La découpe des fichiers, la forme exacte du message JSON, les cotes des vignettes, et la manière dont le calque de la capture rend une zone sans écrire d'image. L'aspect suit la
maquette validée par JuneI (`.superpowers/preview/partage/partage-v1.html`, sans la case), puis se juge à l'écran.

## Historique des versions

| Version | Date | Changement |
|---|---|---|
| 0.1 | 2026-12-26 | Première rédaction, après les essais sur bus privé et le choix du voile par JuneI |
| 0.2 | 2026-12-26 | Fiche et maquette validées par JuneI ; « Se souvenir de ce choix » retiré, icône du témoin fixée |
