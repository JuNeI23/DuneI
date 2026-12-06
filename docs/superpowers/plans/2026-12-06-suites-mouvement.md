# L2-59 — Suites du mouvement : plan d'exécution

> **Pour les agents :** sous-compétence requise : superpowers:subagent-driven-development ou
> superpowers:executing-plans, tâche par tâche. Les étapes se cochent (`- [ ]`).

**But :** supprimer trois sauts visibles du mouvement (disque retenu, préférence changée pendant une fermeture,
lignes qui sortent en mouvement réduit), fiabiliser la lecture de `mouvement.json` par Hyprland, et rendre leur
valeur aux tests laissés en suspens par la relecture de L2-06.

**Architecture :** un objet sans rendu `MouvementFige` (module `Theme`) fige la préférence de mouvement réduit pendant
la sortie d'une surface ; `CadrePopovers` et la fenêtre surgissante d'`Overlay` le lisent. Une fonction
`Ressort.place()` porte la règle de place d'une ligne qui paraît et s'efface au fondu. Le reste est local : une
condition dans `CadrePopovers.montrer()`, un `chmod` dans deux scripts, un motif Lua, des tests.

**Technologies :** QML sur Quickshell 0.3.2, `Ressort` (Theme), Bash et `jq`, Lua de la configuration Hyprland,
essais Python `unittest` sur les coques d'essai (plateforme offscreen).

**Fiche :** `docs/superpowers/specs/2026-12-06-suites-mouvement-design.md` (version 1.0).

## Contraintes globales

- Le verre n'est jamais estompé en mouvement normal (D111) ; en mouvement réduit, tout le cadre s'efface au fondu
  court (D115). Une fenêtre de calque ne change jamais de taille pendant un mouvement (D132).
- Aucune valeur de mouvement écrite en dur : tout vient de `motion.json`.
- Chaque fonction est commentée : titre et rôle, entrées, sorties, erreurs, dépendances, en phrases complètes.
- `generated/` ne s'édite jamais. Les commits portent `Co-Authored-By` du modèle qui les écrit ; `git status` avant
  chaque commit, en n'ajoutant que les fichiers de la tâche (l'arbre peut porter le travail d'une autre session).
- En cours de tâche, seuls les modules de test touchés tournent : `python -m unittest tests.<module>.<Classe>.<test>`
  depuis `~/DuneI`. La suite complète (`make test`) tourne une fois, à la tâche 8.

## Points d'attention de la relecture

1. **Réouverture pendant la fermeture, hors passage.** Un popover seul, fermé puis rouvert pendant sa fermeture, ne
   doit rien retenir : `test_reouverture_pendant_la_fermeture` existant doit rester vert, et la tâche 3 vérifie
   `retenu` faux pour tous les panneaux dans ce cas.
2. **Disque retenu devenu invisible.** Un disque retenu dont le fondu de `presence` est déjà à 0 ne doit pas
   réapparaître à une réouverture : la condition de la tâche 3 exige `presence.value > 0`. Ce cas n'a pas de fenêtre
   de temps fiable en essai (le cadre finit souvent de se replier en même temps) ; la relecture le vérifie sur le
   code.
3. **Préférence changée pendant l'ouverture.** `MouvementFige` suit la préférence en direct tant que la surface est
   ouverte : un passage de normal à réduit avec un popover ouvert garde un cadre plein et opaque (tâche 1, cas
   dédié).
4. **Entrée d'une ligne en mouvement réduit.** `Ressort.place()` ne doit pas changer l'entrée : la place se prend d'un
   coup dès que le fondu est visé (tâche 4, assertion sur la première lecture après l'entrée).
5. **Fichier `mouvement.json` tronqué.** Le motif Lua plus tolérant ne doit pas lire « réduit » dans un fichier
   coupé avant son accolade fermante (tâche 5, cas `'{"reduit": true'`).

---

### Tâche 1 : `MouvementFige`, et `CadrePopovers` qui finit sa sortie dans son mode

**Fichiers :**
- Créer : `coque/Theme/MouvementFige.qml` ; inscrire `MouvementFige 1.0 MouvementFige.qml` dans `coque/Theme/qmldir`.
- Modifier : `coque/Barre/CadrePopovers.qml` (propriété `tenu`, opacité du `cadre`, en-tête).
- Modifier : `coque/Barre/essai/hote/shell.qml` (IPC `reduit`).
- Tests : `tests/test_barre.py` (`HoteTest`, `HoteReduitTest`).

**Interfaces :**
- Produit : `MouvementFige { actif: bool }`, sortie `readonly property bool reduit`. Tant que `actif` est vrai,
  `reduit` vaut `Theme.mouvementReduit` ; au passage de `actif` à faux, la valeur du moment est retenue jusqu'au
  prochain `actif` vrai. Avant toute ouverture, la valeur retenue suit `Theme.mouvementReduit` (liaison initiale
  rompue à la première sortie).
- Produit : IPC de la cible `hote`, `reduit(valeur: bool): string` : affecte `Theme.mouvementReduit` puis rend
  `etat()` dans la même passe.

- [ ] **Étape 1 : écrire les tests qui échouent.**
  - `HoteReduitTest.test_fermeture_reduite_finie_malgre_le_reglage` : ouvrir `a`, atteindre `OUVERT_A`, fermer `a` ;
    `e = decoder(ipc("reduit", False))` ; `e["cadreOpacite"] < 1` et `e["cadre"] == OUVERT_A` ; puis, à chaque
    relevé jusqu'à `deploye` faux : `cadreOpacite < 1` dès que `cadre == OUVERT_A`, et l'opacité ne monte jamais ;
    fin : `cadre == FERME_A`, `cadreVisible` faux, `sans_erreur()`.
  - `HoteTest.test_repli_normal_fini_malgre_le_reglage` : ouvrir `a`, atteindre `OUVERT_A`, fermer `a`, attendre
    `0 < cadre["hauteur"] < OUVERT_A["hauteur"]` ; `ipc("reduit", True)` ; à chaque relevé jusqu'à `deploye` faux,
    `cadre["hauteur"]` ne dépasse jamais la hauteur lue juste avant l'appel, et `cadreOpacite == 1` tant que
    `cadreVisible` ; fin : `cadre == FERME_A`.
  - `HoteTest.test_reglage_change_popover_ouvert` (point d'attention 3) : ouvrir `a`, atteindre `OUVERT_A`,
    `ipc("reduit", True)` puis `ipc("reduit", False)` : après chaque appel, `cadre == OUVERT_A` et
    `cadreOpacite == 1`.

- [ ] **Étape 2 : vérifier l'échec.** `python -m unittest tests.test_barre.HoteReduitTest.test_fermeture_reduite_finie_malgre_le_reglage tests.test_barre.HoteTest.test_repli_normal_fini_malgre_le_reglage`
  → les deux premiers échouent (opacité à 1 ; hauteur qui remonte à `OUVERT_A`), le troisième passe déjà.

- [ ] **Étape 3 : écrire `MouvementFige.qml`** (un `QtObject`, en-tête complet), puis dans `CadrePopovers` :
  `MouvementFige { id: mode; actif: racine.affiche !== null }`, et `mode.reduit` à la place de
  `Theme.mouvementReduit` dans `tenu` et dans l'opacité du `cadre`. Mettre à jour l'en-tête de `CadrePopovers`
  (paragraphe du mouvement réduit : une sortie se termine dans le mode où elle a commencé).

- [ ] **Étape 4 : vérifier.** Les trois tests, plus `tests.test_barre.HoteReduitTest` et `tests.test_barre.HoteTest`
  entiers → verts.

- [ ] **Étape 5 : valider.** `git add coque/Theme/MouvementFige.qml coque/Theme/qmldir coque/Barre/CadrePopovers.qml coque/Barre/essai/hote/shell.qml tests/test_barre.py`,
  message « Mouvement : la sortie d'un popover finit dans le mode où elle a commencé (L2-59) ».

### Tâche 2 : la fenêtre surgissante d'`Overlay` finit sa sortie dans son mode

**Fichiers :**
- Modifier : `coque/Composants/Overlay.qml` (fenêtre surgissante : `plein`, `fini`, opacité de `cadrePopup`, commentaire
  du mouvement).
- Modifier : `coque/Composants/essai/clavier/shell.qml` (IPC `regler`).
- Tests : `tests/test_coque_composants.py` (`CoqueClavierTest`).

**Interfaces :**
- Consomme : `MouvementFige` (tâche 1).
- Produit : IPC `regler(nom: string, reduit: bool)` : affecte `Theme.mouvementReduit`, puis journalise
  « essai : regler <ligneForme> » dans la même passe, comme `basculer`.

- [ ] **Étape 1 : écrire les tests qui échouent.**
  - `test_sortie_reduite_finie_malgre_le_reglage` : mouvement réduit au lancement (comme `test_sortie_reduite`) ;
    ouvrir `bulle` jusqu'à opacité 1 ; `basculer` ; `f = lire_forme(valeur("regler", "bulle", "false"))` :
    `f["opacite"] < 1` et `hauteur` égale à `hauteurCadre` (à 0,5 près) ; `suivre` jusqu'à `None` : toutes les
    formes lues ont `opacite < 1` et la hauteur pleine.
  - `test_repli_normal_fini_malgre_le_reglage` : mouvement normal ; ouvrir `contextuel` jusqu'à la forme pleine ;
    `basculer` ; `suivre` jusqu'à `0 < hauteur < hauteurCadre` ; `f = lire_forme(valeur("regler", "contextuel", "true"))` :
    `f["hauteur"] < f["hauteurCadre"]` ; `suivre` jusqu'à `None` : aucune forme lue n'a la hauteur pleine, toutes
    ont `opacite == 1`.

- [ ] **Étape 2 : vérifier l'échec** des deux tests (opacité à 1 ; cadre rendu à sa forme pleine).

- [ ] **Étape 3 : implémenter.** Dans la fenêtre surgissante : `MouvementFige { id: mode; actif: overlay.ouvert }`,
  et `mode.reduit` à la place de `Theme.mouvementReduit` dans `plein`, `fini` et l'opacité de `cadrePopup`. Le
  commentaire « Mouvement (L2-58, D352) » dit qu'une sortie finit dans son mode.

- [ ] **Étape 4 : vérifier.** Les deux tests, plus `test_sortie_reduite` et les tests d'Overlay de
  `CoqueClavierTest` (`-k overlay -k sortie -k bulle`) → verts.

- [ ] **Étape 5 : valider.** Message « Overlay : la sortie d'une surface surgissante finit dans son mode (L2-59) ».

### Tâche 3 : le disque retenu survit à une réouverture pendant la fermeture

**Fichiers :**
- Modifier : `coque/Barre/CadrePopovers.qml` (`montrer()`, commentaire de `vueRetenue`).
- Modifier : `coque/Barre/essai/hote/shell.qml` (`etat()` : champ `retenu` par panneau, `v.retenue`).
- Tests : `tests/test_barre.py` (`HoteTest`).

- [ ] **Étape 1 : écrire les tests qui échouent.**
  - `test_reouverture_pendant_la_fermeture_d_un_passage` : comme `test_fermeture_du_passage_sans_saut` jusqu'à
    `ouvrir("b", False)` ; attendre `0 < panneaux.a.disque < 1` ; `e = ouvrir("b")` : `panneaux.a.retenu` vrai et
    `panneaux.a.disque > 0` ; ensuite, à chaque relevé tant que `panneaux.b.contenu < 1`, `panneaux.a.disque` ne
    baisse jamais de plus de 0,05 d'un relevé au suivant ; fin : `panneaux.a.retenu` faux, `forme_atteinte(OUVERT_B, "b")`.
  - `test_reouverture_pendant_la_fermeture_vers_un_contenu_sans_disque` : `ipc("sansDisque", "c")`, même début,
    `e = ouvrir("c")` : `panneaux.a.retenu` faux.
  - Ajouter au test existant `test_reouverture_pendant_la_fermeture` (point d'attention 1) : après la réouverture,
    `retenu` faux pour tous les panneaux.

- [ ] **Étape 2 : vérifier l'échec** du premier test (`retenu` faux, disque tombé).

- [ ] **Étape 3 : implémenter dans `montrer()`.** Quand `affiche` est nul et `presence.value > 0`, la vue retenue est
  gardée comme précédente ; sinon rien ne change. La règle « un contenu sans disque ne retient rien » s'applique
  comme avant. Mettre à jour le commentaire de `vueRetenue` et le paragraphe du bloc de commentaires de `montrer()`.

- [ ] **Étape 4 : vérifier.** `tests.test_barre.HoteTest` et `tests.test_barre.HoteReduitTest` entiers → verts.

- [ ] **Étape 5 : valider.** Message « Popovers : le disque retenu survit à une réouverture pendant la fermeture
  (L2-59) ».

### Tâche 4 : en mouvement réduit, une ligne qui sort garde sa place pendant son fondu

**Fichiers :**
- Modifier : `coque/Theme/Ressort.qml` (fonction `place()`, en-tête : sorties).
- Modifier : `coque/Reseau/PopoverReseau.qml:523`, `coque/Bluetooth/PopoverBluetooth.qml:294` et `:597` (liaisons
  `place`, et leurs commentaires).
- Modifier : `coque/Reseau/essai/popover/shell.qml` et `coque/Bluetooth/essai/popover/shell.qml` : IPC
  `reduit(valeur: bool)` (`Theme.mouvementReduit = valeur`), champ `hauteur: d.height` dans `lignes` ; pour le
  Bluetooth, IPC `retirerAppareil(adresse: string)`, qui ôte l'appareil de `faux.appareils`.
- Tests : `tests/test_reseau.py` (`PopoverTest`), `tests/test_bluetooth.py` (classe du popover).

**Interfaces :**
- Produit : `Ressort.place(): real`. Hors mouvement réduit, `value`. En mouvement réduit, 1 si `cible > 0` ou
  `value > 0`, sinon 0. Réservée aux ressorts de nature « fondu » dont la cible vaut 0 ou 1.

- [ ] **Étape 1 : écrire les tests qui échouent.**
  - Réseau, `test_ligne_sortante_reduite_garde_sa_place` : `reduit true`, ouvrir, attendre le repos ; noter la
    hauteur `h` de la ligne d'un réseau qui n'est pas le dernier de la liste, et l'ordonnée `y` de la suivante ;
    `retirerReseau` ; à chaque relevé tant que la ligne existe avec `apparition > 0` : sa `hauteur == h` et
    l'ordonnée de la suivante est inchangée ; au moins un relevé avec `0 < apparition < 1` ; fin : la suivante est à
    `y - h`.
  - Réseau, `test_ligne_entrante_reduite_prend_sa_place` (point d'attention 4) : `reduit true`, ouvrir, repos ;
    `montrerReseau("Telephone")` ; dès le premier relevé où la ligne existe, sa `hauteur` est pleine.
  - Bluetooth, `test_ligne_sortante_reduite_garde_sa_place` : même schéma avec `retirerAppareil` sur un appareil
    appairé qui n'est pas le dernier de « Mes appareils ».

- [ ] **Étape 2 : vérifier l'échec** des deux tests de sortie (hauteur nulle dès le retrait).

- [ ] **Étape 3 : implémenter** `place()` dans `Ressort` puis remplacer les trois expressions par
  `apparition.place()` et `voileMes.place()`.

- [ ] **Étape 4 : vérifier.** Les trois tests, plus les tests de défilement, de tri et de glissement des deux
  modules (`-k ligne -k tri -k glisse -k defile`) → verts.

- [ ] **Étape 5 : valider.** Message « Ressort : en mouvement réduit, une ligne qui sort fond avant de rendre sa
  place (L2-59) ».

### Tâche 5 : droits des fichiers de préférence et lecture par Hyprland

**Fichiers :**
- Modifier : `config/bin/dunei-mouvement`, `config/bin/dunei-theme` (`chmod 644 "$tmp"` avant le `mv`, et la ligne
  Dépendances de l'en-tête).
- Modifier : `config/hypr/modules/motion.lua` (`M.preference`, son commentaire).
- Tests : `tests/test_dunei_mouvement.py`, `tests/test_dunei_theme.py`, `tests/test_hyprland_modules.py`.

- [ ] **Étape 1 : écrire les tests qui échouent.**
  - `test_dunei_mouvement.py`, `test_droits_du_fichier` : après `lance("reduit")`, `stat.S_IMODE(choix.stat().st_mode) == 0o644`.
  - `test_dunei_theme.py` : le même pour le fichier du thème.
  - `test_hyprland_modules.py`, ajouts à `test_preference_mouvement` :
    `'{"reduit": true, "autre": 1}'`, `'{"autre": 1, "reduit": true}'`, `'{"autre": "x",\n "reduit": true\n}'` → « true » ;
    `'{"reduit": false, "autre": 1}'` → « false » ; invalides en plus : `'{"reduit": true'`, `'"reduit": true}'`,
    `'{"reduit": truex}'`, `'{"nonreduit": true}'` → « false ».

- [ ] **Étape 2 : vérifier l'échec** (droits 0600 ; clés en plus lues « false »).

- [ ] **Étape 3 : implémenter.** Motif Lua en deux temps : le texte entier doit vérifier `^%s*{.*}%s*$`, puis la clé
  est cherchée par `[{,]%s*"reduit"%s*:%s*(%a+)%s*[,}]`, comparée à `"true"`.

- [ ] **Étape 4 : vérifier.** Les trois modules de test → verts.

- [ ] **Étape 5 : valider.** Message « Préférences : fichiers en 0644, mouvement.json lu malgré d'autres clés
  (L2-59) ».

### Tâche 6 : tests de forme, de vérification et de ressort

**Fichiers :**
- Modifier : `tests/test_motion_checks.py` (`test_popover_bornes`), `tests/test_barre.py` (`FormeTest`),
  `tests/test_reseau.py` et `tests/test_bluetooth.py` (suppression), `tests/test_coque_theme.py`
  (`test_ressort_sens_force`).

- [ ] **Étape 1 : écrire et supprimer.**
  - `test_popover_bornes` : la boucle de `passage_content_at` couvre `(-0.5, 0, 1, 1.2)`.
  - `FormeTest.test_cibles` : `cibles(True, 400, 30, 1200, 300, 1000, 8) == {"gauche": 8, "droite": 1208, "hauteur": 300}`
    (plus large que l'écran : il part de la marge gauche, `ancrage.js`).
  - `FormeTest.test_opacite_disque` : `opaciteDisque(False, True, 0, 0.3) == "1"` et
    `opaciteDisque(True, True, 0, 0.3) == "0.3"`.
  - Supprimer `test_recharge_rend_le_balayage` (`test_reseau.py`) et `test_recharge_rend_la_recherche`
    (`test_bluetooth.py`).
  - `test_ressort_sens_force` : après `installer(55)`, réécrire `self.dir / "motion.json"` avec, pour
    `transitions.reveal`, `in = {mass 1, stiffness 600, dampening 50}` et `out = {mass 1, stiffness 2400,
    dampening 100}` (les autres clés gardées) ; assertions relatives : `abs(monte - baisse) < 0.25 * monte` et
    `libre < 0.75 * baisse`. Le commentaire du test dit pourquoi les valeurs sont fixées.

- [ ] **Étape 2 : vérifier.** Les quatre modules touchés → verts. Contre-épreuve du sens forcé : remplacer un instant
  `sens` par « » dans l'appel `baisse` → le test échoue ; remettre « in ».

- [ ] **Étape 3 : valider.** Message « Tests : cas limites de forme.js et des bornes, sens forcé indépendant de
  motion.toml, doublons retirés (L2-59) ».

### Tâche 7 : défilement de « Autres appareils »

**Fichiers :**
- Modifier : `coque/Bluetooth/PopoverBluetooth.qml` (`objectName: "listeProches"` sur `flickProches`).
- Modifier : `coque/Bluetooth/essai/popover/shell.qml` : IPC `remplirProches()` (six appareils non appairés,
  « Proche 0 » à « Proche 5 », adresses `00:00:00:00:01:00` à `00:00:00:00:01:05`), `defilerProches(y: string)`, et
  champs `defileProches` (`contentY`) et `hauteurVueProches` (`height`) dans `panneau()`.
- Tests : `tests/test_bluetooth.py`.

- [ ] **Étape 1 : écrire les tests.**
  - `test_popover_bluetooth_defile_proches_au_clavier` : même schéma que `test_popover_bluetooth_defile_au_clavier`,
    sur `remplirProches` ; Tab jusqu'à ce que `focus` nomme un « Proche » (au plus six Tab, sinon échec), puis sept
    fois « bas » ; même assertion sur `defileProches` et `hauteurVueProches`, y compris l'absence de retour après
    0,8 s.
  - Dans le test de réinitialisation existant : `defilerProches("40")` jusqu'à `defileProches == 40`, puis
    `reinitialiser` → `defileProches == 0`.

- [ ] **Étape 2 : vérifier.** Les tests passent ; contre-épreuve : retirer un instant `flickProches.contentY = 0` de
  `reinitialiser()` → le second échoue ; remettre la ligne.

- [ ] **Étape 3 : valider.** Message « Bluetooth : défilement de la liste des appareils proches éprouvé (L2-59) ».

### Tâche 8 : documentation, suite complète, PR

- [ ] **Étape 1 : relire les numéros sur `origin/main`** (`git fetch`, dernière Dxx du journal, versions des
  documents) : la suite attendue commence à D354.
- [ ] **Étape 2 : journal.** D354 : une sortie finit dans le mode de mouvement où elle a commencé (`MouvementFige`).
  D355 : en mouvement réduit, une ligne qui sort fond avant de rendre sa place (`Ressort.place()`). D356 : le disque
  retenu survit à une réouverture pendant la fermeture tant qu'il se voit. D357 : fichiers de préférence en 0644,
  lecture Lua tolérante aux autres clés. D358 : clos sans code, la largeur figée à l'affichage (limite connue) et
  l'image de 87 ms (non reproduite, aucun outil de cadence).
- [ ] **Étape 3 : bible, ch. 6 « Mouvement réduit ».** Une phrase : une surface qui se ferme termine sa sortie dans
  le mode où elle a commencé ; une ligne qui sort d'une liste fond, puis sa place se libère d'un coup.
- [ ] **Étape 4 : backlog et notes.** L2-59 « fait », avec ses décisions, et entrée d'historique ; notes de
  direction : un paragraphe d'état, la recette en attente, et la prochaine étape ; fiche passée en 1.1 si elle a
  changé en route. Carnet : `make install` réinstalle `dunei-mouvement` et `dunei-theme` (droits rétablis à la
  prochaine écriture), rien d'autre.
- [ ] **Étape 5 : suite complète.** `make check` et `make test` → verts ; un rouge sans lien avec la branche est
  signalé, pas contourné.
- [ ] **Étape 6 : relecture finale** de toute la branche par un relecteur neuf, corrections, puis push et PR ;
  recette à l'écran par Nicolas (fiche, section 7) avant toute fusion.

## Historique des versions

| Version | Date | Changement |
|---|---|---|
| 1.0 | 2026-12-06 | Plan d'exécution de L2-59. |
