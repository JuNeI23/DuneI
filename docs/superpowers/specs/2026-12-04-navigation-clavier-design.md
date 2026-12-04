# L2-32 — Navigation clavier complète : conception

Version 0.6 · 4 décembre 2026 · Historique en fin de document.

## Intention

Nicolas veut **circuler au clavier** dans tout ce que la coque a déjà ouvert : un popover de la barre, Paramètres,
le presse-papiers, la galerie, le panneau des notifications. Tout ce qui se clique dans ces surfaces doit pouvoir se
faire au clavier, sans réglage d'accessibilité à activer, comme le pose la bible (« Clavier », principe 7). Il ne
cherche pas à piloter la barre elle-même au clavier : macOS ne le fait que derrière un réglage caché (`Ctrl + F2`,
`Ctrl + F8`), et ce n'est pas l'usage visé. En revanche, il veut une porte d'entrée directe vers Paramètres, où vivent
toutes les fonctions du système, pour que tout soit atteignable sans souris.

Aujourd'hui, le moteur du curseur existe (L2-73 : `VueCurseur`, `Etat.suitCurseur`, `ZoneCurseur`) et la plupart des
contrôles acceptent le focus, mais il reste des trous : les rangées posées dans un `Repeater` hors d'une `Liste`
(réseaux, actions et sorties du son) sont en `NoFocus` et donc injoignables (L2-55) ; Paramètres et les popovers s'en
remettent à la chaîne de tabulation implicite de Qt, sans ordre maîtrisé ni boucle ; « Actualiser » perd le focus
pendant une recherche Wi-Fi (L2-77) ; la marque du curseur varie d'une surface à l'autre (plaque d'accent,
agrandissement, relief), et Nicolas ne supporte plus la plaque orange sur les éléments fins
(« l'orange était pénible sur des éléments fins »).

## Objectifs

1. **Un composant `GroupeClavier`** : un arrêt de tabulation unique, dans lequel les flèches circulent, Entrée et Espace
   agissent. Les rangées hors `Liste`, les rangées de boutons et les rangées de vignettes s'y rangent.
2. **Chaque surface découpée en groupes** : Tab passe au groupe suivant, `Maj + Tab` au précédent, la chaîne boucle
   du dernier au premier ; Échap ferme, comme aujourd'hui.
3. **Une seule règle pour marquer le curseur (option B, choisie par Nicolas)**, décidée à un seul endroit :
   - une **rangée** (rangée d'une `Liste` ou d'un `GroupeClavier`, colonne de navigation de Paramètres, ligne d'un menu)
     porte une **fine plaque neutre**, sans accent ;
   - des **choix côte à côte** (boutons du menu de déconnexion, vignettes, médaillons) se marquent par
     **agrandissement en couleur, les autres grisés**, comme déjà au menu de déconnexion (D205), au sélecteur (D211)
     et au presse-papiers (D288) ;
   - **l'accent reste permis, mais jamais en aplat ni répandu** (Nicolas : « tu peux mettre une couleur accent mais
     pas la spammer »). Plus de plaque orange sous un élément fin. L'accent se pose en touche, sur le seul élément
     sous le curseur : son icône et son libellé sur la plaque neutre d'une rangée, sa couleur pour un choix agrandi.
     Il reste aussi aux états allumés (interrupteur, case cochée) et aux éléments qui l'avaient hors curseur (réseau
     joint, par exemple). Sur la maquette (`.superpowers/preview/l2-32-curseur-v2.html`), Nicolas a choisi **P2 pour toute la coque** : plaque neutre, icône seule à l'accent, libellé neutre. Là où l'élément n'a pas d'icône propre (ligne de menu, onglet, résultat du lanceur), la plaque neutre suffit.
4. **`SUPER + Home` ouvre Paramètres**, choisi par Nicolas. La touche « Home » de son clavier envoie le `Home`
   ordinaire (relevé par `wev` le 4 décembre 2026) : seule, elle aurait été volée à toutes les applications (début de
   ligne dans un éditeur, un terminal, un navigateur) ; avec `SUPER`, elle suit la grammaire de la bible (`SUPER` agit
   ou va). Le raccourci pourra changer plus tard.
5. **L2-55 et L2-77 sont soldés** par la feature.

## Non-objectifs

- **La barre et la presqu'île ne prennent pas le clavier.** Elles restent des surfaces d'état, comme sur macOS.
  L2-89 (a), « ouvrir une icône tierce au clavier », est donc abandonné.
- Aucun raccourci n'ouvre les popovers Réseau, Bluetooth, Son ou Énergie ; leurs réglages sont atteignables au
  clavier par Paramètres.
- Le lanceur garde sa navigation dans l'espace (D196) et le sélecteur de fenêtres son geste tenu (D200) : seule leur
  marque du curseur suit la règle B.
- Le verrou garde tout son clavier pour la saisie du mot de passe.
- Le clavier à l'intérieur des applications tierces (Firefox, Dolphin…) n'est pas concerné.

## Anti-objectifs

La feature échoue, même si elle fonctionne techniquement, si :

- deux marques de curseur paraissent en même temps dans une vue, ou si un autre élément ressemble au curseur (D191,
  mémoire « curseur clavier lisible ») ;
- une marque apparaît à l'ouverture d'une surface à la souris, sans que Nicolas ait touché le clavier ;
- une longue liste devient illisible parce que toutes ses lignes sont grisées (c'est la raison du rejet de l'option A) ;
- un changement de curseur saute au lieu de glisser (mémoire « animer chaque état ») ;
- `SUPER + Home` ou un autre réglage casse `Home` dans une application.

## Contraintes

- Bible, « Clavier » : tout est atteignable à la tabulation, une liste ou une barre d'onglets ne compte que pour un
  arrêt, les flèches s'y déplacent ; les flèches suivent la disposition à l'écran (↓ ne déplace jamais à
  l'horizontale).
- Arbitrages en vigueur : D191 (le curseur n'appartient qu'à un élément), D197 (un arbitre par vue, une seule marque),
  D198 et D199 (`ZoneCurseur` et pas de plaque autour des petits contrôles en popover), D202, D205, D211, D288, D311
  (curseur du menu de la zone d'état = plaque de la `Liste`, que la règle B rend neutre).
- Couleurs : uniquement des jetons existants de `tokens.toml`, jamais une couleur inventée ou recalculée, même en essai.
- Mouvement : le passage du curseur d'un élément à l'autre s'anime par les ressorts existants.
- Les raccourcis passent par `config/hypr/donnees/raccourcis.lua` ; Paramètres s'ouvre déjà par IPC
  (`qs -c dunei ipc call parametres ouvrir ""`, `coque/Parametres/FenetreParametres.qml:116`).
- Commentaires de chaque fonction selon les règles du projet ; tests ciblés en cours de feature, suite complète avant
  la PR.

## Approches considérées

1. **Réparer chaque surface à part** : ordre de tabulation et flèches posés à la main dans chaque popover et chaque
   fenêtre. Rapide pour boucher les trous, mais chaque nouvelle surface refait le travail et les écarts reviennent
   (c'est ainsi que sont nés L2-55 et L2-77). Écartée.
2. **Un composant `GroupeClavier` partagé (retenue par Nicolas)** : un arrêt de tabulation avec ses flèches, et la règle de
   marque centralisée dans le moteur du curseur de L2-73. Elle prolonge l'existant, applique la bible à la lettre et
   sert d'emblée aux surfaces à venir (fenêtre Son L2-66, menu du bureau L2-20).
3. **Navigation dans l'espace partout, comme dans le lanceur** : les flèches circulent en deux dimensions à travers
   toute la surface. Puissante mais lourde à généraliser, et sans gain dans un popover de quelques rangées. Écartée.

## Ce qui est décidé

- Approche 2, `GroupeClavier` partagé.
- Règle de marque B : plaque neutre, accent en touche sur le seul élément sous le curseur, jamais en aplat.
- `SUPER + Home` ouvre Paramètres.
- Barre et presqu'île hors du clavier ; L2-89 (a) abandonné.

## Propositions de conception (à confirmer par la maquette et la recette)

Les points suivants sont mes propositions, non des choix de Nicolas.

- **`GroupeClavier`** (`coque/Composants/GroupeClavier.qml`) : un `FocusScope` qui ne compte que pour un arrêt
  (`activeFocusOnTab` sur lui seul), avec une orientation (`verticale` ou `horizontale`) qui décide des flèches. Il
  garde en mémoire le dernier membre visité et y revient quand on y rentre par Tab ; il ne boucle pas aux bords
  (la flèche au bord ne fait rien, comme une `Liste`). Il remplit le même contrat que la `Liste` envers l'arbitre du
  curseur (un membre au clavier prend le curseur de la vue). Les membres ignorent les éléments invisibles ou
  désactivés.
- **`Rangee` hors `Liste`** devient membre possible d'un `GroupeClavier`, au lieu d'être en `NoFocus`.
- **Ordre de tabulation** : celui de la lecture à l'écran, de haut en bas puis de gauche à droite, posé
  explicitement par surface (et non laissé à l'ordre de création de Qt), avec boucle.
- **Premier focus à l'ouverture** : le premier groupe reçoit le focus, mais aucune marque ne paraît tant que le
  clavier n'a pas servi (`visualFocus` de Qt), pour qu'une ouverture à la souris reste nue.
- **Plaque neutre** : Nicolas a choisi sur maquette **K2, le gris de survol existant** (`stateColors(rôle, inactive,
  hover)`, la clé déjà employée au survol sans accent), contre `color.controlOff` (fondu dans le popover la nuit) et
  `color.borderDefault` (rôle de filet). Point à surveiller à la recette : de jour, K2 est proche de la sélection
  neutre de la colonne de Paramètres. Elle doit se distinguer de la
  sélection neutre déjà employée dans la colonne de navigation de Paramètres (`control-raised` plus graisse moyenne,
  `Etat.selectionNeutre`). Le libellé sous la plaque ne passe plus en `onAccent` (il garde la couleur de texte de l'état ; seule
  l'icône prend l'accent, P2), ce qui rend caduque l'inversion des contrôles allumés sur la plaque (`Etat.inverseSurPlaque`, D198) : elle est à retirer.
- **Surfaces touchées** : popovers Réseau, Bluetooth, Son, Énergie et menus de la zone d'état ; Paramètres (toutes
  les pages) ; panneau des notifications (son `KeyNavigation` actuel passe aux groupes) ; presse-papiers, galerie,
  capture et aide-mémoire, là où ils ont des éléments cliquables au-delà de ce que leurs touches couvrent déjà ;
  lanceur, sélecteur et déconnexion pour la seule marque.
- **`SUPER + Home`** : ouvre Paramètres sur la dernière page vue, ou le ramène au premier plan s'il est déjà ouvert.

## Réponses à la relecture du constructeur

Une relecture faite dans la peau du constructeur a soulevé sept points. Le premier découle de ce que Nicolas a
validé ; les six autres sont **mes arbitrages**, signalés comme tels pour qu'il puisse les contester.

1. **Survol et clavier portent la même marque**. Le moteur de L2-73 ne fait qu'un curseur du survol et du focus
   clavier, le dernier mouvement l'emportant ; la plaque neutre et sa touche d'accent valent donc pour les deux, et
   la souris perd elle aussi la plaque orange.
2. **Petit contrôle isolé** (interrupteur d'en-tête, « Actualiser ») : *mon arbitrage*. `ZoneCurseur` reste le moyen
   de le marquer, avec la même plaque neutre que les rangées au lieu de l'aplat d'accent ; en popover, D199 tient
   toujours. Le moteur n'est pas réécrit : la plaque change de couleur à la source (`Etat`, marque P2 : `Theme.stateColors(role, "inactive", "hover")`), et les
   fichiers qui s'appuient sur `ZoneCurseur` ne bougent pas. L2-77 se solde en gardant le focus sur « Actualiser »
   quand son indicateur d'activité le remplace, puis en le rendant à la fin de la recherche.
3. **Jauge et flèches** : *mon arbitrage*. Une jauge forme son propre arrêt de tabulation, hors de tout `GroupeClavier`, et
   garde ←/→ pour se régler, comme aujourd'hui. Un `GroupeClavier` ne contient que des membres qui s'activent, jamais un
   contrôle qui consomme les flèches.
4. **Rangée qui porte un contrôle** : *mon arbitrage*. La rangée est un seul membre du groupe ; Entrée et Espace font
   ce que fait son clic (rejoindre un réseau, basculer l'interrupteur d'une `ReglageLigne` dont la rangée entière est
   cliquable). Un contrôle secondaire distinct de l'action de la rangée (bouton « Oublier », par exemple) s'atteint
   par → depuis la rangée et se quitte par ←, ce qui suit la règle « → entre dans le panneau voisin ».
5. **Rangée à la fois sélectionnée et sous le curseur** (page courante de la colonne de Paramètres) : *mon
   arbitrage, à confirmer sur la maquette*. La sélection garde sa graisse moyenne ; la plaque du curseur, plus
   marquée que le fond de la sélection, la remplace sous le curseur. La maquette montre les quatre cas (repos,
   sélection, curseur, les deux) avant tout code de marque.
6. **`SUPER + Home` quand Paramètres est ouvert sur un autre bureau** : *mon arbitrage*. On va à lui (bascule de
   bureau et focus de sa fenêtre), comme macOS va vers l'espace des Réglages, au lieu de l'arracher à son bureau.
7. **Ordre des travaux** : *mon arbitrage*. Une seule PR. La maquette de la plaque neutre vient en premier et attend
   la validation de Nicolas ; pendant ce temps, `GroupeClavier`, le focus et l'ordre de tabulation se construisent, puisqu'ils
   ne dépendent pas de la couleur ; la marque vient ensuite.

## Laissé au constructeur

- Le découpage exact en groupes de chaque surface, page par page de Paramètres.
- Le mécanisme interne de l'ordre de tabulation (`KeyNavigation`, chaîne explicite, ou autre), à justifier par la
  documentation Qt 6 la plus récente (context7).
- Les tests : un essai par composant (`GroupeClavier`, `Rangee` membre, ordre et boucle) et un par surface touchée, sur le
  modèle des essais existants de la coque.

## Suites

- Maquette validée le 4 décembre 2026 (v2 : P2, plaque K2).
- Bible, « Clavier » : y écrire la règle B et le composant `GroupeClavier` ; journal : une décision par arbitrage
  (marque B, `SUPER + Home`, abandon de L2-89 a).

## Historique des versions

| Version | Date | Changement |
|---|---|---|
| 0.1 | 2026-12-04 | Première rédaction après le brainstorming avec Nicolas |
| 0.2 | 2026-12-04 | Réponses à la relecture du constructeur |
| 0.3 | 2026-12-04 | L'accent reste permis en touche sur l'élément sous le curseur, jamais en aplat |
| 0.4 | 2026-12-04 | P2 retenue sur maquette pour toute la coque |
| 0.5 | 2026-12-04 | Plaque neutre : K2, le gris de survol existant |
| 0.6 | 2026-12-04 | Le composant `Groupe` devient `GroupeClavier` : le nom `Groupe` désignait déjà la section visuelle de `Reseau` (renommage décidé à la tâche 3) |
