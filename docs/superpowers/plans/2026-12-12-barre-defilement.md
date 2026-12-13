# Barre de défilement superposée — plan de construction (L2-33)

Version 1.0 — 12 décembre 2026

> **Pour les agents :** sous-compétence requise : superpowers:subagent-driven-development (retenue) ou
> superpowers:executing-plans, tâche par tâche. Les étapes se cochent (`- [ ]`).

**But :** un composant `BarreDefilement`, réglé par jetons, posé en barre complète dans Paramètres et le panneau des
notifications, et en témoin dans le lanceur, la barre latérale de Paramètres et les popovers Wi-Fi et Bluetooth.

**Architecture :** le composant lit `contentY`, `originY`, `contentHeight` et `height` de la vue suivie, anime par
`Ressort` et `ColorSpring`, et rend la main à l'hôte par deux fonctions, `poser(y)` et `aller(y)`. La logique du
pointeur passe par trois fonctions testables (`presser`, `tirer`, `lacher`) que la `MouseArea` appelle.

**Technologies :** QML (Qt 6, Quickshell), générateurs Python `dunei_theme` et `dunei_motion`, essais `unittest`
sur coques d'essai.

**Fiche :** `docs/superpowers/specs/2026-12-12-barre-defilement-design.md` (à lire avec ce plan). L'essai jetable
est sur la branche locale `essai/barre-defilement` : il sert de point de départ, pas de modèle à recopier.

## Contraintes générales

- Chaque fonction est commentée : titre et rôle, entrées, sorties, erreurs, dépendances, en phrases complètes.
- Code minimal ; aucune couleur inventée : seuls des rôles du thème (`color.textTertiary`, `color.textSecondary`,
  `stateColors("controlOff", "none", "rest").fill`, `elevation.field.fill`).
- `generated/` ne s'édite jamais à la main : `make tokens motion` le régénère, et le résultat est validé avec le reste.
- Un jeton neuf se valide par `make install` dans la foulée : la coque en service lit le dépôt (`~/.config/quickshell/dunei`
  pointe sur `~/DuneI/coque`), mais ses jetons viennent de la copie installée.
- Un QML de la coque s'édite en place (outil Edit), jamais par `sed -i`, qui fait perdre à Quickshell sa surveillance.
- En cours de tâche, seuls les modules de test touchés tournent ; la suite complète une fois avant la PR, après un
  `df -h /run/user/$UID`.
- `git status` avant chaque commit : n'ajouter que ses fichiers. Chaque commit finit par la ligne `Co-Authored-By`
  du modèle qui l'a écrit.
- Les essais restent sur les bureaux 1 à 4 et ne changent ni le thème ni le moment de Nicolas.

## Points de vigilance

1. Le contenu qui rétrécit pendant que la barre est affichée (une notification retirée, une liste Wi-Fi qui se vide) :
   la barre doit s'éteindre et lâcher le pointeur dès que le contenu tient dans la vue. Essai : tâche 2,
   `test_barre_defilement_contenu_qui_retrecit`.
2. Tirer la pilule pendant que la molette lissée anime encore la page : le geste doit arrêter l'animation, sans
   retour en arrière. Essai : tâche 3, `test_barre_tirer_arrete_elan`.
3. Une `ListView` d'origine non nulle (lanceur) : en bas de la liste, la pilule doit toucher le bas de sa piste.
   Essai : tâche 5, `test_temoin_lanceur_en_bas`.
4. Un clic dans la piste au bout de la course : le saut se borne, sans dépasser. Essai : tâche 2,
   `test_barre_defilement_piste`.
5. Une page de Paramètres qui tient dans la fenêtre après une page qui dépassait : aucune barre, aucune zone de
   saisie. Essai : tâche 3, `test_barre_page_courte`.

---

### Tâche 1 : jetons et délai

**Fichiers :**
- Modifier : `tokens.toml` (nouvelle section `[defilement]`, en fin de fichier ou près de `[reglages]`)
- Modifier : `dunei_theme/emitters/quickshell.py` (clé `"defilement"` en fin du dictionnaire `out`, après `"verrou"`)
- Modifier : `motion.toml` (`[delays] defilement = 800`) et `dunei_motion/checks.py` (`DELAY_KEYS`)
- Modifier : `coque/Theme/Theme.qml` (`readonly property var defilement: tokens?.defilement`, commenté)
- Tests : `tests/test_quickshell_emitter.py`, `tests/test_motion_checks.py`
- Régénérés : `generated/` par `make tokens motion`

**Interfaces :**
- Produit : `Theme.defilement.{fine, large, retrait, minimum, zone}` = `{8, 12, 2, 24, 20}` (px logiques, mêmes
  valeurs pour les deux densités) ; `Theme.motion.delays.defilement` = 800.

- [ ] **Étape 1 : écrire les essais qui échouent.** Dans `test_quickshell_emitter.py`, ajouter `"defilement"` en
  dernier dans la liste de `test_cles_premier_niveau`, et `test_defilement` :
  `self.assertEqual(self.out["defilement"], {"fine": 8, "large": 12, "retrait": 2, "minimum": 24, "zone": 20})`.
  Dans `test_motion_checks.py`, ajouter `("delays", "defilement")` au tuple de l'essai des clés obligatoires (ligne 50).
- [ ] **Étape 2 : vérifier l'échec.** `python -m pytest tests/test_quickshell_emitter.py tests/test_motion_checks.py -q`
  → échecs sur `defilement`.
- [ ] **Étape 3 : écrire.** Section `[defilement]` commentée (« barre de défilement superposée (L2-33) ; px
  logiques ») avec `fine = 8`, `large = 12`, `retrait = 2`, `minimum = 24`, `zone = 20`, chacun commenté
  (épaisseur au repos, au survol, retrait du bord et entre piste et pilule, longueur minimale de la pilule, largeur
  de la zone de saisie) ; ligne de l'émetteur ; délai commenté dans `motion.toml` (« Inactivité après laquelle la
  barre de défilement s'efface (L2-33) ») ; clé dans `DELAY_KEYS` ; propriété de `Theme.qml`.
- [ ] **Étape 4 : régénérer et vérifier.** `make tokens motion && python -m pytest tests/test_quickshell_emitter.py tests/test_motion_checks.py tests/test_motion_generate.py -q`
  → tout passe ; `grep -c defilement generated/coque-tokens.json generated/motion.json` → au moins 1 chacun.
- [ ] **Étape 5 : installer.** `make install` → la coque en service lit les nouveaux jetons (vérifier
  `grep -c defilement ~/.config/dunei/coque-tokens.json`).
- [ ] **Étape 6 : valider.** `git add` des fichiers ci-dessus et de `generated/`, commit « Jetons : cotes et délai de la
  barre de défilement (L2-33) ».

### Tâche 2 : le composant

**Fichiers :**
- Créer : `coque/Composants/BarreDefilement.qml` ; modifier `coque/Composants/qmldir` (entrée avant `Bascule`)
- Modifier : `coque/Composants/essai/shell.qml` (trois vues d'essai et leurs fonctions IPC)
- Modifier : `coque/outils/planche/PageComposants.qml` (une vue qui défile avec sa barre complète, et la liste des
  composants en tête de fichier)
- Tests : `tests/test_coque_composants.py`

**Interfaces :**
- Consomme : `Theme.defilement.*`, `Theme.motion.delays.defilement` (tâche 1) ; `Ressort`, `ColorSpring` (module Theme).
- Produit : `BarreDefilement` avec
  - entrées : `vue: Flickable` ; `saisie: bool` (faux par défaut : témoin) ; `zone: real` (défaut
    `Theme.defilement.zone`) ; `poser: var` et `aller: var`, fonctions `y => …` qui reçoivent une valeur de `contentY`
    déjà bornée (défaut : `vue.contentY = y`) ; `forcee: bool` (faux ; vraie, la barre se comporte comme visée par le
    pointeur, pour la planche et les essais) ;
  - lecture : `course: real` (`max(0, contentHeight − height)`), `utile: bool` (course > 0,5), `visee: bool`
    (`saisie && (forcee || souris.containsMouse || souris.pressed)`), `active: bool` ;
  - alias en lecture : `pouce`, `piste` (Rectangle), `souris` (MouseArea), `apparition`, `epaisseur` (Ressort),
    `teinte` (ColorSpring de la pilule) ;
  - fonctions : `signaler(): void`, `borner(y: real): real` (entre `originY` et `originY + course`),
    `presser(y: real): void`, `tirer(y: real): void`, `lacher(): void`, y dans le repère de la barre.

Géométrie, pour une barre de hauteur H (celle de la vue), r = retrait, e = épaisseur affichée
(`epaisseur.value`, cible `large` si `visee`, sinon `fine`) :
- largeur de l'élément : `zone` en saisie, `fine + 4·r` en témoin ; posé par l'hôte au bord droit de la vue ;
- piste : largeur e + 2r, bord droit à r du bord droit de l'élément, y = r, hauteur H − 2r ; opacité
  `apparition.value × fondu de la piste` (ressort `state` de nature fondu vers 1 si `visee`) ; jamais en témoin ;
- pouce : largeur e, bord droit à 2r du bord droit de l'élément ; longueur
  h = max(minimum, (height / contentHeight) · (H − 4r)) ; y = 2r + f · (H − 4r − h), avec
  f = (contentY − originY) / course borné à [0, 1] ;
- apparition : `Ressort` `reveal` de nature fondu, cible 1 si `utile && (active || visee)`, 0 sinon ;
- teinte : `textSecondary` si `visee`, sinon `textTertiary` ; piste : `stateColors("controlOff", "none", "rest").fill`
  si `Theme.controls.offTrack`, sinon `elevation.field.fill`.

Comportement : tout changement de `contentY` appelle `signaler()` ; `signaler()` rend `active` vrai et relance une
minuterie de `delays.defilement` qui le remet à faux ; sans `utile`, `signaler()` ne fait rien et `active` retombe
à faux ; `onUtileChanged` appelle `signaler()`. `presser(y)` sur la pilule retient la prise (y − pouce.y) ; hors
d'elle, appelle `aller(borner(contentY ∓ height))`, vers le haut au-dessus de la pilule, vers le bas au-dessous.
`tirer(y)`, prise retenue, appelle `poser(borner(originY + (y − prise − 2r) / (H − 4r − h) · course))`. La
`MouseArea` `souris` couvre l'élément, `enabled: saisie && utile`, `hoverEnabled`, `preventStealing`, sans
gestionnaire de molette, et appelle les trois fonctions.

- [ ] **Étape 1 : écrire les essais qui échouent.** Dans la coque d'essai, trois `Flickable` de 100 × 200 : `vueComplete`
  (contentHeight 800, barre en saisie dont `poser` et `aller` notent leur argument dans `dernierPose` et
  `dernierAller`), `vueTemoin` (contentHeight 100000, témoin), `vueCourte` (contentHeight 150, saisie). Fonctions IPC
  qui journalisent les valeurs lues. Essais :
  - `test_barre_defilement_geometrie` : vueComplete à f = 0, 0,5 et 1 (contentY 0, 300, 600) → pouce.y = 4, 76, 148 ;
    pouce.height = 48 ; bord droit du pouce = largeur de l'élément − 4 ; largeur de l'élément = 20 ;
  - `test_barre_defilement_temoin` : vueTemoin → pouce.height = 24 ; largeur de l'élément = 16 ;
    `souris.enabled` faux ; avec `forcee` vraie, `epaisseur.cible` reste 8 et `visee` reste faux ;
  - `test_barre_defilement_survol` : vueComplete, `forcee` vraie → `epaisseur.cible` = 12, `apparition.cible` = 1,
    `teinte.target` = `color.textSecondary` ; faux → 8 et `color.textTertiary` ; `piste.color` =
    `elevation.field.fill` du thème d'essai (nuit) ;
  - `test_barre_defilement_apparition` : après le démarrage, attendre `active` faux ; poser contentY = 300 → `active`
    vrai et `apparition.cible` = 1 ; 1,2 s plus tard → `active` faux et `apparition.cible` = 0 ;
  - `test_barre_defilement_inutile` : vueCourte → `utile` faux, `souris.enabled` faux, et `active` reste faux après
    `signaler()` ;
  - `test_barre_defilement_tirer` : contentY 0, `presser(14)`, `tirer(86)` → `dernierPose` = 300 ; `lacher()` ;
  - `test_barre_defilement_piste` : contentY 0, `presser(180)` → `dernierAller` = 200 ; contentY 600, `presser(10)` →
    400 ; contentY 500, `presser(190)` → 600 (borné) ;
  - `test_barre_defilement_contenu_qui_retrecit` : vueComplete active, puis contentHeight 150 → `utile` faux,
    `apparition.cible` = 0, `souris.enabled` faux.
- [ ] **Étape 2 : vérifier l'échec.** `python -m pytest tests/test_coque_composants.py -q -k barre_defilement` → échec
  (composant absent).
- [ ] **Étape 3 : écrire le composant**, ses commentaires d'en-tête (rôle, entrées, sorties, erreurs, dépendances,
  mouvement réduit porté par les ressorts) et l'entrée du `qmldir` ; ajouter la barre à la planche.
- [ ] **Étape 4 : vérifier.** Même commande → tout passe ; puis `python -m pytest tests/test_coque_composants.py -q`
  → aucun essai voisin cassé.
- [ ] **Étape 5 : valider.** Commit « Coque : composant BarreDefilement, barre complète et témoin (L2-33) ».

### Tâche 3 : Paramètres, barre complète

**Fichiers :**
- Modifier : `coque/Parametres/ConteneurPage.qml` (barre enfant direct du Flickable `defilement` par
  `parent: defilement`, ancrée à droite, en haut et en bas ; `saisie: true` ; `zone: conteneur.marge` ;
  `poser: y => conteneur.poser(y)` ; `aller: y => conteneur.aller(y)` ; `barre.signaler()` dans `basculer()` quand
  l'emplacement change ; alias `barre` en sortie, documenté dans l'en-tête)
- Modifier : la coque d'essai de Paramètres utilisée par `tests/test_parametres.py` (fonctions IPC de lecture)
- Tests : `tests/test_parametres.py`

**Interfaces :**
- Consomme : `BarreDefilement` (tâche 2) ; `ConteneurPage.poser(y)`, `aller(y)`, `marge`, `elan`.
- Produit : `ConteneurPage.barre`.

- [ ] **Étape 1 : écrire les essais qui échouent** dans la classe qui ouvre le conteneur :
  - `test_barre_conteneur` : `barre.saisie` vrai, `barre.zone` = `reglages.pageMargin` (20), bord droit de la barre
    = bord droit de la vue ; sur une page qui dépasse, `barre.active` vrai juste après le changement de page ;
  - `test_barre_tirer_arrete_elan` : lancer `aller(maximum)`, puis `barre.presser` sur la pilule et `barre.tirer`
    de 40 px → l'animation `elan` est arrêtée et `contentY` égale la position posée ;
  - `test_barre_page_courte` : page qui tient dans la vue → `barre.utile` faux, `barre.souris.enabled` faux.
- [ ] **Étape 2 : vérifier l'échec.** `python -m pytest tests/test_parametres.py -q -k barre` → échec.
- [ ] **Étape 3 : écrire l'intégration**, puis retirer de la vue toute trace de l'essai jetable s'il en reste.
- [ ] **Étape 4 : vérifier.** Même commande → passe ; puis `python -m pytest tests/test_parametres.py -q`.
- [ ] **Étape 5 : valider.** Commit « Coque : barre de défilement dans Paramètres (L2-33) ».

### Tâche 4 : panneau des notifications, barre complète

**Fichiers :**
- Modifier : `coque/Notifications/Panneau.qml` : deux fonctions commentées, `poserDefilement(y: real): void`
  (arrête `elan`, pose `defilement.contentY`) et `defilerVers(y: real): void` (pose en mouvement réduit, sinon
  `defilement.cible = y`, `elan.to = y`, `elan.restart()`), que le `WheelHandler` et `suivreCourante` emploient à la
  place de leur code actuel ; la barre, enfant du panneau (pas du Flickable : la marge libre est hors de lui),
  ancrée au bord droit du panneau, en haut et en bas de `liste` ; `vue: defilement` ; `saisie: true` ;
  `zone: panneau.marge` (`notifications.interieur`, 12) ; `poser` et `aller` sur les deux fonctions ; alias `barre`.
- Modifier : `coque/Notifications/FenetrePanneau.qml` : `panneau.barre.signaler()` à l'ouverture du panneau.
- Tests : `tests/test_notifications.py` (`PanneauTest`, et sa coque d'essai)

**Interfaces :**
- Consomme : `BarreDefilement` (tâche 2).
- Produit : `Panneau.barre`, `Panneau.poserDefilement(y)`, `Panneau.defilerVers(y)`.

- [ ] **Étape 1 : écrire les essais qui échouent** :
  - `test_barre_panneau` : avec assez de notifications pour dépasser, `barre.utile` vrai, `barre.saisie` vrai,
    `barre.zone` = 12, `barre.x + barre.width` = largeur du panneau ;
  - `test_barre_panneau_tirer` : `barre.presser` puis `barre.tirer` → `defilement.contentY` change et `elan` est arrêté ;
  - les essais existants de la molette et de `suivreCourante` restent verts (refonte sans changement de comportement).
- [ ] **Étape 2 : vérifier l'échec.** `python -m pytest tests/test_notifications.py -q -k "barre or molette or courante"`.
- [ ] **Étape 3 : écrire.**
- [ ] **Étape 4 : vérifier.** Même commande, puis `python -m pytest tests/test_notifications.py -q`.
- [ ] **Étape 5 : valider.** Commit « Coque : barre de défilement dans le panneau des notifications (L2-33) ».

### Tâche 5 : les témoins

**Fichiers :**
- Modifier : `coque/Lanceur/CadreLanceur.qml` (témoin sur `liste`, `parent: liste`) ; `coque/Reseau/PopoverReseau.qml`
  (témoin sur `liste`) ; `coque/Bluetooth/PopoverBluetooth.qml` (un témoin sur `flickMes`, un sur `flickProches`) ;
  `coque/Parametres/BarreLaterale.qml` (témoin sur la liste des pages, bornée par
  `Math.min(contentHeight, parent.height - y)`). Chaque témoin est enfant direct de sa vue par `parent: <vue>`,
  ancré à droite, en haut et en bas, `saisie` laissée à faux.
- `signaler()` à l'ouverture de chaque surface : quand le popover ou le lanceur devient visible (pas dans
  `reinitialiser()` si celle-ci court à la fermeture).
- Le menu déroulant et le menu de la zone d'état n'en reçoivent pas : leur hauteur est celle de toutes leurs lignes.
- Tests : `tests/test_lanceur.py`, `tests/test_reseau.py`, `tests/test_bluetooth.py`, `tests/test_parametres.py`

**Interfaces :**
- Consomme : `BarreDefilement` (tâche 2), en mode témoin.

- [ ] **Étape 1 : écrire les essais qui échouent**, un par surface : le témoin existe, `saisie` faux,
  `souris.enabled` faux, `utile` vrai quand la liste dépasse (douze réseaux, six appareils, trente résultats), faux
  sinon ; et `test_temoin_lanceur_en_bas` : rang sur le dernier résultat → bord bas du pouce = hauteur de la vue − 4.
- [ ] **Étape 2 : vérifier l'échec**, module par module, `-k temoin`.
- [ ] **Étape 3 : écrire.**
- [ ] **Étape 4 : vérifier** les quatre modules en entier.
- [ ] **Étape 5 : valider.** Commit « Coque : témoins de défilement des popovers, du lanceur et de la barre latérale
  (L2-33) ».

### Tâche 6 : documentation, suite complète, recette

**Fichiers :** bible, journal, backlog, notes de direction (`docs/project_management/`, `docs/journal-decisions.md`).

- [ ] **Étape 1 : relever les numéros** sur `origin/main` (`git fetch` puis la dernière décision et les versions des
  documents) : une autre session peut les avoir pris.
- [ ] **Étape 2 : écrire.** Bible : ligne « Barre de défilement » de la couche 1 (deux modes, couleurs, jetons
  `defilement.*`, délai `delays.defilement`, zone ramenée à la marge libre de l'hôte) ; annexe C, délai de la barre
  validé à l'usage ; version et historique. Journal : trois décisions (comportement de l'essai validé à l'écran le
  12 décembre 2026 ; approche A plutôt que la `ScrollBar` de Qt, avec la raison ; barre complète ou témoin selon la
  surface, et zone réduite à la marge libre). Backlog : L2-33 « Fait ». Notes de direction : un paragraphe, la
  prochaine étape nommée, version et historique.
- [ ] **Étape 3 : suite complète.** `df -h /run/user/$UID` puis `make check` et `make test` → tout passe.
- [ ] **Étape 4 : capturer** la vraie interface (grim) la nuit et, sur un banc chargé des jetons du jour, le jour,
  sans basculer le thème de Nicolas : page Son défilée, barre visée, panneau des notifications, popover Wi-Fi.
- [ ] **Étape 5 : valider** la documentation (commit « Docs : barre de défilement faite (L2-33, Dxx à Dyy) »),
  pousser la branche, ouvrir la PR ; recette à l'écran avec Nicolas ; fusion par `gh pr merge <n> --merge` après sa
  validation et une relecture finale propre.

## Historique des versions

| Version | Date | Changement |
| --- | --- | --- |
| 1.0 | 2026-12-12 | Première version |
