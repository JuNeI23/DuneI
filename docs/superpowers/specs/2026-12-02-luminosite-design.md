# Contrôle de la luminosité (L2-29) — conception

Version 1.1 — 2026-12-03

## Intention

Aujourd'hui, les touches de luminosité fonctionnent, sous le verrou compris, mais rien ne s'affiche : Nicolas règle à
l'aveugle et ne sait pas quelle marge il lui reste. La luminosité saute en outre par paliers brusques : la courbe
actuelle (`brightnessctl -e4`, exposant 4) fait couvrir au dernier pas, de 95 à 100 %, près d'un cinquième de la
luminosité matérielle, et chaque pas s'applique d'un coup. Nicolas veut voir le niveau effectif et retrouver la douceur
de Windows : une courbe adoucie et un passage fluide d'un niveau à l'autre.

La feature corrige au passage un défaut cousin du son : au volume maximal, la touche `son +` n'affiche rien dans la
presqu'île, parce que PipeWire ne signale aucun changement quand la valeur ne bouge pas ; il en va de même à 0 % avec
`son −`. Nicolas veut voir que la butée est atteinte.

## Objectifs

- Chaque appui sur une touche de luminosité fait de la presqu'île une jauge de luminosité, sur le modèle de la jauge du
  volume (L2-12) : remplissage au niveau courant, icône de seuil à gauche, pourcentage à droite.
- Le pourcentage montré est un pourcentage perçu : la valeur matérielle vaut `plancher + (max − plancher) × p^2,2`,
  de sorte que chaque pas de 5 % paraisse de même ampleur à l'œil, en bas comme en haut de l'échelle. Le plancher
  (valeur matérielle 2, l'écran reste allumé) s'affiche « 0 % », comme sous Windows, et la grille reste celle des
  multiples de 5 (choix de Claude).
- La luminosité glisse vers sa cible en 200 ms environ, au lieu de sauter. Une touche tenue ou un nouvel appui reprend le
  glissement depuis la valeur en cours, sans à-coup.
- À une butée (100 % ou plancher), un appui qui pousse au-delà montre quand même la jauge, avec un bref rebond élastique
  contre le bord : on voit qu'on est au bout. La même règle vaut pour le volume (0 % et 100 %).
- La fenêtre Paramètres gagne une page « Écran » : une jauge de luminosité, et le rétroéclairage du clavier en trois
  états (éteint, bas, haut).

## Non-objectifs

- Pas de popover de luminosité dans cette feature : la luminosité rejoindra le popover du thème (L2-52), décision de
  Nicolas.
- Pas de touche ni d'affichage pour le rétroéclairage du clavier hors de la page Écran.
- Pas d'écran externe (DDC/CI), pas de luminosité automatique par capteur, pas de teinte de nuit.
- Les changements que la machine fait seule (atténuation avant la veille par `dunei-attenuer`, rétablissement au réveil)
  n'affichent jamais la jauge.

## Anti-objectifs

- Une luminosité qui ne répond plus aux touches parce que la coque est arrêtée : les touches doivent toujours agir.
- Un écran et une jauge qui s'animent chacun de leur côté, désynchronisés.
- Un écran noir au plancher : la valeur matérielle ne descend jamais sous le plancher actuel (`-n2`, soit 2).

## Contraintes

- L'écriture passe par logind (`org.freedesktop.login1.Session.SetBrightness`), comme aujourd'hui avec `brightnessctl` :
  Nicolas n'est pas dans le groupe `video` et aucun droit supplémentaire n'est ajouté. Mesure sur `caladan` le
  2026-12-02 : 6 ms par appel de `busctl`, lancement du processus compris. logind fusionne les demandes en attente et ne
  répond qu'une fois l'écriture faite.
- Le code reste agnostique de la machine : le périphérique se repère par sa classe (`backlight`, `*::kbd_backlight`),
  jamais par son nom (`amdgpu_bl1` ici). Une machine sans rétroéclairage de clavier masque la rangée sans erreur.
- Les touches restent actives sous le verrou (drapeau `locked` de L1-16).
- Règles de la bible : couleurs par jetons, mouvements par les ressorts nommés, tout changement visible animé.

## Approches

- **A. La coque pilote — retenue par Nicolas.** Les touches appellent la coque par IPC (`qs -c dunei ipc call luminosite
  monter|baisser`). Un service `EtatLuminosite` tient la cible en pourcentage perçu, l'anime et envoie les valeurs
  intermédiaires à logind. La jauge lit la même propriété : écran et indicateur bougent ensemble, et la butée se
  détecte sans effort. Si l'appel IPC échoue (coque arrêtée), le raccourci retombe sur `brightnessctl` sans fondu.
- **B. Un script autonome.** `dunei-luminosite` ferait le fondu par une boucle de `brightnessctl`, puis préviendrait la
  coque pour l'affichage. Il marche sans coque, mais l'écran et la jauge s'animeraient séparément, et une touche tenue
  obligerait à tuer la boucle en cours à chaque répétition, ce qui saccade.
- **Écartées au repérage.** `brillo` (AUR, compilation cassée en décembre 2026, écriture directe dans sysfs qui demande
  le groupe `video` ou setgid) ; `light` (absent des dépôts officiels) ; la PR de fondu de `brightnessctl` (#49, fermée
  sans fusion). Aucune des coques examinées (caelestia, end-4, noctalia, DankMaterialShell) ne fait de vrai fondu
  matériel ; DankMaterialShell applique une courbe `pow(p, e)`, end-4 lance une commande par image en linéaire.
- **Assistant D-Bus permanent.** Non retenu d'emblée : à 6 ms par appel, `busctl` suffit pour 30 à 40 écritures par
  seconde. On n'y passera que si le glissement saccade à l'écran.

## Conception

### Service `EtatLuminosite` (singleton de la coque)

- Lit au démarrage, et à chaque appui avant de calculer la cible, la valeur matérielle courante (`brightness` et
  `max_brightness` du périphérique de classe `backlight`) et la convertit en pourcentage perçu
  (`p = ((v − plancher) / (max − plancher))^(1/2,2)`, borné à [0, 1]). Relire à chaque appui absorbe les changements
  faits par `dunei-attenuer`, sans les annoncer. Une valeur lue hors de la grille (après `dunei-attenuer`) est
  arrondie au multiple de 5 le plus proche dans le sens de l'appui.
- `monter()` et `baisser()` déplacent la cible de 5 points de pourcentage perçu, bornée entre le plancher et 100 %. Si
  la cible ne bouge pas parce qu'elle est déjà en butée, le service émet une annonce de butée au lieu d'un changement.
- La valeur animée glisse vers la cible (environ 200 ms, décélération ; la durée et la courbe passent par un ressort
  nommé si la bible en offre un qui convient, sinon par un nouveau jeton de mouvement). À chaque pas d'animation, la
  valeur matérielle est envoyée à logind, une écriture à la fois : si une écriture est en cours, seule la dernière
  valeur demandée part ensuite.
- Sous mouvement réduit, la luminosité s'applique sans fondu.
- `regler(p)` sert à la jauge de la page Écran : même chemin, sans annonce dans la presqu'île.
- Le rétroéclairage du clavier : lecture et écriture de son niveau (0 à `max_brightness`), par logind aussi. Si
  `max_brightness` vaut 3 ou moins, chaque niveau matériel est un état (deux états pour un maximum de 1, trois pour 2,
  le cas de `caladan`) ; au-delà, trois états : éteint, la moitié arrondie, le maximum (choix de Claude).

### Presqu'île

- Un genre d'annonce « luminosite » rejoint ceux du son. Le module affiché est la jauge du volume, généralisée : le
  remplissage vaut le pourcentage perçu, l'icône de seuil (luminosité basse, moyenne, haute) est à gauche, le
  pourcentage à droite. Le texte vient du service, comme pour le son.
- Le rebond de butée : la jauge déborde brièvement vers le bord poussé puis revient, au ressort. La forme exacte
  (étirement du remplissage, léger élargissement de l'encoche, ou les deux) se juge à l'écran, sur une coque d'essai,
  avant la recette.

### Butée du volume

- Les touches de volume gardent `wpctl` (le son ne dépend pas de la coque), mais passent par un petit script,
  `dunei-volume haut|bas`, qui lit le volume avant d'agir, applique toujours `wpctl`, et, si la valeur lue avant était
  déjà au bout de sa course (1,00 ou plus en montant, 0,00 en descendant), appelle `qs -c dunei ipc call audio buter haut|bas`.
  Le volume n'est pas relu après le réglage, que PipeWire peut appliquer en retard. La décision de butée se prend donc
  là où l'on connaît la valeur d'avant, sans course avec l'annonce de PipeWire (choix de Claude, D295). `EtatAudio` émet alors une annonce
  « volume » marquée butée, qui déclenche le même rebond. La sourdine n'est pas une butée : volume coupé à 40 %,
  `son −` baisse le volume comme aujourd'hui. Un échec de l'appel IPC est ignoré sans message.

### Raccourcis

- `XF86MonBrightnessUp` et `XF86MonBrightnessDown` appellent la coque, avec repli :
  `qs -c dunei ipc call luminosite monter || brightnessctl -e2.2 -n2 set 5%+` (et l'inverse). Le repli garde la même
  courbe, sans fondu ni affichage. Drapeaux inchangés : `locked`, `repeating`.
- `dunei-attenuer` reste tel quel : il écrit par `brightnessctl`, que la coque relit au prochain appui.

### Page « Écran » des Paramètres

- Une entrée « Écran » dans le registre des Paramètres, groupe « Système ».
- Une jauge de luminosité (composant `Jauge`, avec `iconeCliquable: false`, prévu par D144) liée au service.
- Le rétroéclairage du clavier en contrôle segmenté, un état par niveau selon son maximum (éteint, bas, haut sur `caladan`), masqué sans rétroéclairage.
- Les composants viennent de la bible ; la page suit le gabarit des pages existantes (`ConteneurPage`).

## Ce qui reste au constructeur

- Le nom exact des fichiers et propriétés, la découpe entre `EtatLuminosite` et un éventuel module JavaScript pur
  testable (courbe, bornes, butée).
- Le choix du ressort du fondu et de la forme du rebond, à valider à l'écran.
- Les icônes de seuil de luminosité dans le jeu Phosphor bold.
- Les tests : courbe et bornes en module pur ; IPC, butée du son et de la luminosité sur coque d'essai ; la fluidité
  réelle du fondu se juge à l'écran, sur `caladan`.

## Historique des versions

| Version | Date | Changement |
|---|---|---|
| 0.1 | 2026-12-02 | Première version, approche A retenue par Nicolas |
| 0.2 | 2026-12-02 | Relecture de constructeur : plancher affiché « 0 % » sur une grille de 5, script `dunei-volume` pour la butée du son, états du clavier selon son maximum |
| 1.0 | 2026-12-02 | Construite (D290 à D296) : `dunei-volume` décide la butée sur la valeur lue avant, sans relecture ; écarts acceptés à la construction, à juger à la recette : rebond symétrique (l'encoche s'élargit de 8 px des deux côtés) au lieu de « vers le bord poussé », deux icônes de seuil (`sun-dim` sous 50 %, `sun` au-dessus) au lieu de trois, champ `butee` porté par la seule annonce « volume » |
| 1.1 | 2026-12-03 | Recette : une touche tenue ou une rafale (appuis à moins de 300 ms d'écart) avance de 10 points au lieu de 5, pour parcourir l'échelle plus vite (D297) |
