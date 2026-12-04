# L2-32 — Navigation clavier complète : plan d'implémentation

Version 1.2 · 4 décembre 2026 · Historique en fin de document.

> **Pour les agents :** sous-compétence requise : superpowers:subagent-driven-development (recommandée) ou
> superpowers:executing-plans, tâche par tâche. Les étapes se cochent (`- [ ]`).

**But :** que tout ce qui se clique dans les surfaces ouvertes de la coque se fasse au clavier, avec une seule marque
du curseur (P2) et `SUPER + Home` pour ouvrir Paramètres.

**Architecture :** un composant `Groupe` (un arrêt de tabulation, flèches à l'intérieur) s'ajoute au moteur du curseur
de L2-73 ; la marque P2 se décide dans `Etat` (plaque neutre K2, icône à l'accent), ce qui retire l'inversion sur
plaque d'accent (D198) de tous les contrôles ; chaque surface est ensuite découpée en groupes.

**Technologies :** Quickshell (QML, Qt 6), QtQuick.Templates, Hyprland 0.56 configuré en Lua, tests Python
`unittest` qui pilotent des coques d'essai (plateforme offscreen pour le clavier).

**Fiche :** `docs/superpowers/specs/2026-12-04-navigation-clavier-design.md` (v0.5), à lire avant toute tâche.

## Contraintes globales

- Couleurs : rôles de `Theme` uniquement (`Theme.stateColors`, `Theme.color.*`), jamais une couleur écrite ou
  recalculée, même en essai.
- Plaque du curseur : `Theme.stateColors(role, "inactive", "hover")` (K2). Icône sous le curseur :
  `Theme.color.accentStandalone`. Libellé sous le curseur : couleur de texte de l'état, jamais `onAccent`.
- Plus aucun aplat d'accent pour le curseur ; l'accent reste aux états allumés et aux éléments qui l'ont hors curseur
  (réseau joint).
- Survol et clavier portent la même marque, une seule par vue (D191, D197).
- Une ouverture à la souris ne montre aucune marque tant que le clavier n'a pas servi (`visualFocus`).
- Chaque changement de marque glisse par les ressorts existants (`ColorSpring`, `Ressort`), jamais de saut.
- Bible, « Clavier » : une liste, une barre d'onglets ou un `Groupe` comptent pour un arrêt ; flèches dans l'ordre
  visuel (↓ jamais à l'horizontale) ; Tab dans l'ordre de lecture, en boucle ; Échap ferme.
- Chaque fonction porte son en-tête (titre et rôle, entrées, sorties, erreurs, dépendances) en phrases complètes.
- Contexte7 pour toute API Qt 6 ou Quickshell employée (FocusScope, KeyNavigation, `nextItemInFocusChain`,
  `Hyprland.dispatch`).
- Tests ciblés pendant une tâche (`python -m unittest tests.<module> -k <motif>`), suite complète (`make test`)
  une fois avant la PR. Un fichier QML s'écrit en place (jamais `sed -i`, qui casse le rechargement).
- Commits signés `Co-Authored-By` du modèle qui les écrit ; `git status` avant chaque commit (arbre partagé).

## Points de vigilance de la relecture

1. **Ouverture à la souris** : un popover ouvert au clic ne doit montrer aucune plaque ; testé en tâche 1
   (`test_groupe_sans_marque_a_la_souris`).
2. **Membre qui disparaît** (réseau qui part pendant une recherche, appareil Bluetooth retiré) : le focus passe au
   voisin, jamais dans le vide ; testé en tâche 1 (`test_groupe_membre_retire`).
3. **Groupe vide** (aucun réseau, aucune sortie audio) : Tab le saute ; testé en tâche 1 (`test_groupe_vide_saute`).
4. **Deux marques à la fois** : pointeur posé sur une rangée pendant que le clavier en tient une autre ; le dernier
   mouvement gagne ; testé en tâche 3 (`test_p2_une_seule_marque`).
5. **`SUPER + Home` ne vole pas `Home`** : la table ne lie jamais `Home` seul ; testé en tâche 8
   (`test_home_seul_jamais_lie`).

---

### Task 1 : composant `Groupe`

**Fichiers :**
- Créer : `coque/Composants/Groupe.qml`
- Modifier : `coque/Composants/essai/clavier/shell.qml` (un groupe vertical de trois `Bouton` et un groupe
  horizontal de trois `Bouton`, entre le `Bouton « apres »` et le `Champ`, plus les commandes d'essai)
- Tester : `tests/test_coque_composants.py`, classe `CoqueClavierTest`

**Interfaces :**
- Produit : `Groupe` (un `FocusScope`), propriétés `orientation: int` (`Qt.Vertical` par défaut ou `Qt.Horizontal`),
  `readonly property Item membreCourant`, `readonly property int nombre` ; fonction `entrer()` qui donne le focus au
  membre courant (au premier s'il n'y en a pas). Un membre est tout descendant visible et activé qui déclare
  `property bool dnMembre: true` ; l'ordre des membres est l'ordre visuel (y puis x). Le groupe seul est
  `activeFocusOnTab` ; ses membres ne le sont pas. Un membre peut déclarer `property Item dnSecondaire` : dans un
  groupe vertical, → y entre, ← en revient.

- [ ] **Étape 1 : écrire les tests qui échouent**, dans `CoqueClavierTest` :
  - `test_groupe_un_seul_arret` : depuis « apres », Tab → premier membre du groupe vertical ; Tab encore → premier
    membre du groupe horizontal ; `Maj + Tab` → revient au membre courant du groupe vertical.
  - `test_groupe_fleches` : dans le groupe vertical, ↓ ↓ ↓ → membres 2, 3, puis reste sur 3 (pas de boucle) ; → ne
    bouge pas ; dans le groupe horizontal, → avance, ↓ ne bouge pas.
  - `test_groupe_memoire` : ↓ dans le groupe vertical (membre 2), Tab puis `Maj + Tab` → retour sur le membre 2.
  - `test_groupe_entree_espace` : Entrée puis Espace sur un membre → son compteur d'activations vaut 2.
  - `test_groupe_secondaire` : → sur un membre qui a un `dnSecondaire` → focus sur le secondaire ; ← → retour au
    membre.
  - `test_groupe_membre_retire` : membre 2 courant, puis l'essai le cache → focus sur le membre 3 (ou 1 s'il n'y a
    plus de suivant), `membreCourant` jamais null tant que le groupe a des membres.
  - `test_groupe_vide_saute` : un troisième groupe dont tous les membres sont cachés ; Tab le traverse sans s'y
    arrêter.
  - `test_groupe_sans_marque_a_la_souris` : clic sur un membre → `visualFocus` faux et l'arbitre (`VueCurseur`)
    porte le membre seulement s'il est survolé.
- [ ] **Étape 2 : lancer et voir échouer** : `python -m unittest tests.test_coque_composants -k groupe` → échecs
  « commande inconnue » ou focus inattendu.
- [ ] **Étape 3 : écrire `Groupe.qml`** selon l'interface ; la recherche des membres suit les enfants visuels, les
  flèches appellent `forceActiveFocus(Qt.TabFocusReason)` sur le voisin pour que `visualFocus` s'allume.
- [ ] **Étape 4 : relancer** la même commande → tout passe, et `-k clavier` reste vert.
- [ ] **Étape 5 : valider** (`git add coque/Composants/Groupe.qml coque/Composants/essai/clavier/shell.qml
  tests/test_coque_composants.py`, message « Composant Groupe : un arrêt de tabulation, flèches à l'intérieur
  (L2-32) »).

### Task 2 : `Rangee` membre d'un `Groupe`

**Fichiers :**
- Modifier : `coque/Composants/Rangee.qml:86-90` (politique de focus), en-tête de la rangée
- Modifier : `coque/Composants/essai/clavier/shell.qml` (un groupe vertical de trois `Rangee` hors `Liste`, dont
  une porte un `Bouton « Oublier »` en `dnSecondaire`)
- Tester : `tests/test_coque_composants.py`

**Interfaces :**
- Consomme : `Groupe`, `dnMembre`, `dnSecondaire` (tâche 1).
- Produit : une `Rangee` hors `Liste` déclare `dnMembre: true`, accepte le focus `Qt.TabFocus` sans être
  `activeFocusOnTab`, et émet `active()` à Entrée comme à Espace. Dans une `Liste`, rien ne change (la liste reste
  l'unique arrêt).

- [ ] **Étape 1 : tests qui échouent** : `test_rangee_membre_du_groupe` (Tab entre dans le groupe de rangées, ↓
  passe à la suivante, Entrée émet `active()` une fois) ; `test_rangee_secondaire` (→ sur la rangée qui porte
  « Oublier » donne le focus au bouton, Entrée l'active sans activer la rangée, ← revient) ;
  `test_rangee_dans_liste_inchangee` (les tests existants `test_selection_liste` et `test_liste_de_navigation`
  passent toujours).
- [ ] **Étape 2 : lancer** `-k rangee` → échec.
- [ ] **Étape 3 : modifier `Rangee.qml`** : `focusPolicy` vaut `Qt.TabFocus` hors liste et `Qt.NoFocus` dans une
  liste (`dansListe`), `activeFocusOnTab: false` dans les deux cas, `dnMembre: !dansListe`, Entrée relayée vers
  `active()`.
- [ ] **Étape 4 : relancer** `-k "rangee or liste or groupe"` → vert.
- [ ] **Étape 5 : valider** (« Rangee hors liste : membre d'un Groupe, contrôle secondaire par → (L2-32) »).

### Task 3 : marque P2 dans `Etat`, inversion retirée

**Fichiers :**
- Modifier : `coque/Composants/Etat.qml:72-125` (sélection sous le curseur, nouvelle sortie `icone`, retrait de
  `curseurAplat`, `inverseSurPlaque`, `surPlaque`, `inverse`)
- Modifier : les composants qui posent `curseurAplat` ou `inverseSurPlaque`, ou déclarent `dnSurPlaque` :
  `Bouton`, `Rangee`, `Onglet`, `ReglageLigne`, `Valeur`, `ZoneCurseur`, `Interrupteur`, `Bascule`, `Jauge`, `Case`,
  `Radio`, `Curseur` (tous sous `coque/Composants/`), et la plaque de `Liste.qml`
- Tester : `tests/test_coque_composants.py`

**Interfaces :**
- Produit : sous le curseur, `Etat.selection` vaut `"inactive"` et l'interaction est lue comme `"hover"`, si bien
  que `Etat.fond` est la plaque K2 ; `Etat.texte` reste la couleur de texte de cet état ; nouvelle sortie
  `readonly property color icone` (ressort) qui vaut `Theme.color.accentStandalone` sous le curseur et `texte`
  sinon. Toute icône portée par un composant qui suit le curseur lit `etat.icone`. La sélection neutre levée
  (`selectionNeutre`, colonne de Paramètres) garde `controlRaised` hors curseur et cède à K2 sous le curseur ; la
  graisse moyenne reste.

- [ ] **Étape 1 : réécrire les tests de marque** :
  - `test_p2_plaque_neutre` : sous le curseur, le fond d'une `Rangee`, de la plaque de `Liste`, d'un `Onglet` et
    d'une `ZoneCurseur` égale `stateColors(role, "inactive", "hover").fill`, jamais `color.accent`.
  - `test_p2_icone_accent` : sous le curseur, `glyphe.color` d'une `Rangee` égale `color.accentStandalone` ; son
    libellé égale `stateColors(role, "inactive", "hover").text`.
  - `test_p2_interrupteur_allume_inchange` : une `ReglageLigne` sous le curseur dont l'`Interrupteur` est allumé →
    la piste de l'interrupteur garde `color.accent` (plus d'inversion).
  - `test_p2_selection_et_curseur` : rangée d'une liste de navigation à la fois sélectionnée et sous le curseur →
    fond K2, libellé en graisse moyenne.
  - `test_p2_une_seule_marque` : focus clavier sur la rangée 1, pointeur sur la rangée 3 → seule la 3 porte K2 ;
    une touche ↓ → seule la 2 la porte.
  - Supprimer ou réécrire les tests qui lisent l'ancienne inversion (`inversion`, `plaqueListe`, `rangeeSeule`,
    `curseurBoutons`, `reglageCurseur`, `valeurCurseur`, `caseActive`) pour qu'ils attendent P2.
- [ ] **Étape 2 : lancer** `-k "p2 or curseur or plaque or inversion"` → échecs sur les couleurs.
- [ ] **Étape 3 : modifier `Etat.qml`**, puis retirer de chaque composant listé `curseurAplat`,
  `inverseSurPlaque`, `dnSurPlaque` et les branches `surPlaque` ; leurs en-têtes disent la règle P2.
- [ ] **Étape 4 : relancer** `python -m unittest tests.test_coque_composants` → vert ; `rtk grep -rn
  "curseurAplat\|inverseSurPlaque\|dnSurPlaque\|onAccent" coque/` ne rend plus que les usages hors curseur
  (boutons primaires, contrôles allumés).
- [ ] **Étape 5 : capture réelle** : redémarrer `dunei-coque.service`, ouvrir Paramètres
  (`qs ipc -c dunei call parametres ouvrir wifi`), parcourir au clavier, capturer la fenêtre par son adresse avec
  `grim`, en jour et en nuit, et comparer à la section 4 de `.superpowers/preview/l2-32-curseur-v2.html` (vue
  « P2 partout »). Point de vigilance : K2 contre la sélection levée, de jour.
- [ ] **Étape 6 : valider** (« Marque P2 : plaque neutre et icône à l'accent, fin de l'inversion sur plaque
  (L2-32) »).

### Task 4 : choix côte à côte harmonisés

**Fichiers :**
- Modifier : `coque/Lanceur/Puce.qml` (et le médaillon du lanceur s'il porte un aplat d'accent)
- Vérifier sans modifier sauf écart : `coque/Deconnexion/`, `coque/Selecteur/`, `coque/PressePapiers/`,
  `coque/Galerie/`
- Tester : `tests/test_lanceur.py`

**Interfaces :** la puce sous le curseur grandit (`selecteur.agrandi` ou l'échelle déjà employée par la puce) et
prend `color.accentStandalone` pour son texte et son icône, sans aplat ; les autres puces passent à
`color.textSecondary`.

- [ ] **Étape 1 : test qui échoue** : `test_puce_curseur_sans_aplat` (fond de la puce sous le curseur transparent
  ou neutre, texte `accentStandalone`, échelle > 1 ; puce voisine en `textSecondary`).
- [ ] **Étape 2 : lancer** `python -m unittest tests.test_lanceur -k puce` → échec.
- [ ] **Étape 3 : modifier `Puce.qml`** ; relever les quatre autres surfaces et ne les toucher que si l'une
  peint encore un aplat d'accent sous le curseur.
- [ ] **Étape 4 : relancer** → vert.
- [ ] **Étape 5 : valider** (« Lanceur : puces agrandies en couleur, sans aplat (L2-32) »).

### Task 5 : popover Réseau au clavier (L2-55, L2-77)

**Fichiers :**
- Modifier : `coque/Reseau/PopoverReseau.qml:450-602` (rangées dans des `Groupe`), le bouton « Actualiser » de la
  page Wi-Fi de Paramètres (`coque/Reseau/` ou `coque/Parametres/`, là où il vit)
- Tester : `tests/test_reseau.py`

**Découpage :** interrupteur d'en-tête (un arrêt) ; groupe des réseaux (le réseau joint en tête, « Oublier » en
`dnSecondaire` s'il existe) ; groupe des actions (« Paramètres Wi-Fi… » et les autres liens du pied). Au premier
focus, le premier groupe non vide.

- [ ] **Étape 1 : tests qui échouent** : `test_popover_reseau_tab` (ordre interrupteur → réseaux → actions →
  boucle) ; `test_popover_reseau_entree_rejoint` (Entrée sur un réseau appelle la même action que le clic) ;
  `test_actualiser_garde_le_focus` (focus sur « Actualiser », recherche lancée puis finie → le focus est toujours
  sur « Actualiser », `visualFocus` vrai).
- [ ] **Étape 2 : lancer** `python -m unittest tests.test_reseau -k "tab or entree or actualiser"` → échec.
- [ ] **Étape 3 : poser les groupes**, et faire que l'indicateur d'activité qui remplace « Actualiser » ne lui
  retire pas le focus (le bouton reste l'élément focalisé, seul son contenu change).
- [ ] **Étape 4 : relancer** → vert.
- [ ] **Étape 5 : valider** (« Popover Réseau au clavier ; Actualiser garde le focus (L2-32, L2-55, L2-77) »).

### Task 6 : popovers Son, Bluetooth, Énergie, zone d'état

**Fichiers :**
- Modifier : `coque/Audio/PopoverAudio.qml:93,251`, le popover Bluetooth (`coque/Bluetooth/`), le popover Énergie
  (`coque/Energie/`), `coque/ZoneEtat/PopoverZone.qml`, `coque/ZoneEtat/MenuZone.qml`, et le premier focus dans
  `coque/Barre/CadrePopovers.qml:187-197`
- Tester : `tests/test_audio.py`, `tests/test_bluetooth.py`, `tests/test_energie.py`, `tests/test_zone_etat.py`

**Découpage :** Son : jauge du volume (arrêt propre, ←/→ la règlent), groupe des sorties, groupe des entrées,
actions. Bluetooth : interrupteur, groupe des appareils (« Oublier » ou « Déconnecter » en `dnSecondaire`),
actions. Énergie : onglets (inchangés), actions. Zone d'état : la `Liste` du menu reste l'arrêt ; `auClavier`
n'est plus nécessaire et se retire avec ses lectures, puisque la barre ne prend pas le clavier (L2-89 a abandonné).
`CadrePopovers` donne le focus au premier arrêt du popover qui s'ouvre, sans marque (souris).

- [ ] **Étape 1 : tests qui échouent** : un `test_<popover>_tab` par popover (ordre et boucle), et
  `test_popover_ouvert_souris_sans_marque` dans `tests/test_barre.py` (popover ouvert, aucun porteur de curseur
  tant qu'aucune touche n'a servi, puis Tab → le premier arrêt porte la plaque).
- [ ] **Étape 2 : lancer** chaque module avec `-k tab` → échec.
- [ ] **Étape 3 : poser les groupes**, retirer `auClavier` de `PopoverZone` et `MenuZone` et de leurs essais.
- [ ] **Étape 4 : relancer** les cinq modules → vert.
- [ ] **Étape 5 : valider** (« Popovers Son, Bluetooth, Énergie et zone d'état au clavier (L2-32) »).

### Task 7 : Paramètres et autres surfaces

**Fichiers :**
- Modifier : les pages de `coque/Parametres/` et les pages qu'elles chargent (`Luminosite/PageEcran.qml`, pages
  réseau), `coque/Notifications/Panneau.qml:137-385` (le `KeyNavigation` en boucle devient un `Groupe`),
  `coque/PressePapiers/`, `coque/Galerie/`, `coque/Capture/`, `coque/Raccourcis/` là où un élément cliquable
  n'a pas d'équivalent clavier
- Tester : `tests/test_parametres.py`, `tests/test_notifications.py`, `tests/test_presse_papiers.py`,
  `tests/test_galerie.py`, `tests/test_capture.py`, `tests/test_raccourcis.py`

**Découpage :** Paramètres : barre latérale (déjà une `Liste`), puis dans la page, chaque section est un groupe ou
un contrôle isolé, dans l'ordre de lecture ; Tab boucle de la dernière section à la barre latérale. Panneau des
notifications : un groupe des cartes, les actions d'une carte en `dnSecondaire`. Presse-papiers, galerie, capture,
aide-mémoire : relever chaque élément cliquable ; s'il n'a pas de touche, il entre dans un groupe ; sinon rien ne
change, et la relève est écrite dans le rapport de la tâche.

- [ ] **Étape 1 : tests qui échouent** : `test_parametres_tab_boucle` (de la barre latérale à la dernière section
  de la page Wi-Fi et retour), `test_panneau_groupe_cartes` (↓ passe d'une carte à l'autre, → atteint son
  action), et un test par élément cliquable trouvé sans touche dans les quatre autres surfaces.
- [ ] **Étape 2 : lancer** ces tests → échec.
- [ ] **Étape 3 : poser les groupes.**
- [ ] **Étape 4 : relancer** les six modules → vert.
- [ ] **Étape 5 : valider** (« Paramètres, notifications et surfaces secondaires au clavier (L2-32) »).

### Task 8 : `SUPER + Home` ouvre Paramètres

**Fichiers :**
- Modifier : `config/hypr/donnees/raccourcis.lua` (groupe Session, après « Fond d'écran »),
  `coque/Parametres/FenetreParametres.qml:116-127` (IPC)
- Tester : `tests/test_hyprland_clavier.py`, `tests/test_parametres.py`

**Interfaces :** nouvelle fonction IPC `parametres.montrer(): void` : ouvre Paramètres sur la dernière page vue s'il
est fermé ; s'il est ouvert, focalise sa fenêtre par Hyprland, ce qui bascule sur son bureau (arbitrage 6 de la
fiche). Entrée de table : `{ touches = "SUPER + Home", action = "commande", commande = "qs ipc -c dunei call
parametres montrer", groupe = "Session", description = "Paramètres" }`.

- [ ] **Étape 1 : tests qui échouent** : `test_parametres_lie` (la table générée contient `SUPER + Home` vers
  `parametres montrer`) ; `test_home_seul_jamais_lie` (aucune entrée n'a `Home` sans modificateur) ;
  `test_montrer_ouvre` dans `test_parametres.py` (fermé → ouvert sur la dernière page).
- [ ] **Étape 2 : lancer** `python -m unittest tests.test_hyprland_clavier -k "parametres or home"` → échec.
- [ ] **Étape 3 : ajouter l'entrée et la fonction** ; la focalisation passe par `Hyprland.dispatch` de
  Quickshell avec l'expression Lua de Hyprland 0.56 (vérifier la syntaxe avec context7 et sur la machine).
- [ ] **Étape 4 : relancer** → vert ; `make generes` régénère `generated/hyprland-binds.lua` ; `make golden`
  met à jour les tables de référence ; l'aide-mémoire (`SUPER + slash`) affiche « Session : Paramètres ».
- [ ] **Étape 5 : valider** (« SUPER + Home ouvre Paramètres ou va vers lui (L2-32) »).

### Task 9 : documentation, suite complète et recette

**Fichiers :**
- Modifier : `docs/project_management/DuneI - Bible de Design.md` (« Clavier » : la règle P2, le `Groupe`, le
  premier focus sans marque ; annexe des composants : `Groupe`, `Etat` sans inversion ; tableau des raccourcis :
  `SUPER + Home`), `docs/journal-decisions.md` (décisions : marque P2 et plaque K2, `Groupe`, `SUPER + Home`,
  barre hors clavier et abandon de L2-89 a, fin de l'inversion D198 ; relire les numéros sur `origin/main` avant
  d'écrire), backlog (L2-32, L2-55, L2-77 faits ; L2-89 a abandonné ; version et historique), notes de direction
  (paragraphe de L2-32, prochaine étape), carnet (procédure après fusion si un service change)
- Tester : `make test`, `make check`

- [ ] **Étape 1 : écrire la documentation**, versions en tête et historique en fin de chaque document.
- [ ] **Étape 2 : suite complète** : `make test && make check` → vert.
- [ ] **Étape 3 : `make install`** depuis `~/DuneI`, redémarrage de `dunei-coque.service`, captures réelles
  (popovers ouverts par Nicolas, Paramètres, lanceur, panneau) comparées à la maquette v2, en jour et en nuit.
- [ ] **Étape 4 : relecture finale de la branche** par un relecteur neuf, corrections.
- [ ] **Étape 5 : pousser, ouvrir la PR**, recette à l'écran par Nicolas, puis fusion par `gh pr merge <n> --merge`
  et procédure après fusion (D32).

## Historique des versions

| Version | Date | Changement |
|---|---|---|
| 1.0 | 2026-12-04 | Premier plan, tiré de la fiche v0.5 |
| 1.1 | 2026-12-04 | Titres des tâches en « Task N », lus par les scripts d'exécution |
| 1.2 | 2026-12-04 | Composant renommé `GroupeClavier` (le nom `Groupe` désignait la section visuelle de `Reseau`) ; arbitrages du contrôleur pendant l'exécution : modèle `courante`/`touche` conservé au panneau des notifications, chemin clavier du choix de fenêtre de la capture, `auClavier` retiré, Actualiser sorti du délégué (D317 à D325) |
