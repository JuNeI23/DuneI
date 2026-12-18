# Pastilles de fenêtre révélées par la gouttière — plan d'exécution (L2-42)

> **Pour l'exécutant :** exécution directe, une tâche par tour, registre `.superpowers/sdd/pastilles-fenetres/progress.md`,
> demande de `/compact` à Nicolas en fin de tâche. Les étapes se cochent (`- [ ]`).

**But :** toute fenêtre, Firefox et applications GTK comprises, se ferme, bascule entre flottante et tuilée, et s'agrandit
à la souris, par un encart de trois pastilles qui ne paraît que lorsque le pointeur passe dans la gouttière au-dessus de
son coin haut gauche (ou dans la zone en L d'une flottante).

**Architecture :**
- Un module de coque neuf, `coque/Fenetres/`, porte :
  - un singleton d'état, qui écoute les événements de Hyprland et rafraîchit la géométrie sans jamais sonder ;
  - une bibliothèque de calcul pure, `zones.js` ;
  - le calque des zones des flottantes ;
  - le calque de l'encart.
- Le calque du fond (`Fond.qml`) reçoit le survol des gouttières.
- `Pastilles` gagne le glyphe de l'orange selon l'état, et `PastillesFenetre` devient la source des commandes.
- `deploy.py` vide le réglage des boutons de fenêtre de GTK.

**Technologies :** Quickshell 0.3.2 (`Quickshell.Hyprland` : `Hyprland.toplevels`, `refreshToplevels()`, `rawEvent`,
`dispatch` ; `PanelWindow`, `Region`, `WlrLayershell`), Hyprland 0.57.2 en Lua, Python 3 (`deploy.py`, tests unittest).

**Fiche :** `docs/superpowers/specs/2026-12-18-pastilles-fenetres-design.md` (v0.2). L'exécutant lit la fiche et ce plan.
La maquette validée est `.superpowers/preview/l2-42-pastilles-v1.html`.

## Contraintes globales

- **Disques**
  - Trois disques de `density.pastille` (12), espacés de `space.scale[1]` (8), aux couleurs `pastilles.*`.
  - Premier disque à `space.scale[2]` (12) du coin haut gauche de la fenêtre.
- **Plaque**
  - `surfaceRaised` au verre `glass.e3`, rayon `radius.control`, 6 px autour des disques.
- **Apparition**
  - Ressort `overlay` : opacité, et échelle de 0,96 à 1.
  - Mouvement réduit : fondu seul de `reduced_fade_ms`.
- **Glyphe de l'orange**
  - Tuile : « détacher », `M .24 .3 L .24 .76 L .7 .76 M .44 .56 L .76 .24 M .5 .24 L .76 .24 L .76 .5`.
  - Flottante : « tuiler », `M .22 .26 L .78 .26 L .78 .74 L .22 .74 Z M .5 .26 L .5 .74`.
  - Trait d'un dixième du diamètre.
- **Commandes**, toujours sur l'adresse de la fenêtre, jamais sur la fenêtre active (mémoire « fenêtres par adresse ») :
  - `hl.dsp.window.close({ window = W })` ;
  - `hl.dsp.window.float({ window = W, action = "toggle" })` ;
  - `hl.dsp.window.fullscreen({ window = W, mode = "maximized", action = "toggle" })`.
- **Exclusions**
  - Classe `org.quickshell`.
  - Plein écran vrai (`fullscreen` = 2 dans `lastIpcObject`).
  - Bureau spécial (nom commençant par `special:`).
  - Fenêtres hors du bureau affiché de leur écran.
- **Repos**
  - Aucun sondage ni minuterie au repos.
  - La géométrie se rafraîchit par `Hyprland.refreshToplevels()` à l'entrée du pointeur dans une zone et aux
    événements `openwindow`, `closewindow`, `movewindowv2`, `changefloatingmode`, `fullscreen`, `workspacev2`,
    `activespecialv2` et `activewindowv2`.
- **Encart**
  - Jamais de focus clavier : `WlrKeyboardFocus.None` sur tous les calques.
  - Toujours en couleur (`inactif: false`), et le clic agit quelle que soit la fenêtre active.
- **Calques**
  - Toute valeur de dessin vient des jetons ; aucune couleur écrite en dur, même en essai.
  - Le premier dessin d'un calque se fait à taille fixe : on ne redimensionne jamais un calque en mouvement (D132).
- **Commentaires** : chaque fonction est commentée (titre et rôle, entrées, sorties, erreurs, dépendances), en
  phrases complètes.
- **Tests ciblés** pendant les tâches ; la suite complète une fois avant la PR, après un `df /run/user/1000`.

## Points d'attention de la relecture

1. **Pointeur qui passe de la zone à l'encart.** Une bande de 6 px sépare le bord de la zone de la plaque. Le délai de
   grâce `delays.encart` doit garder l'encart affiché pendant ce passage. Test : `test_grace_entre_zone_et_encart`
   (tâche 5).
2. **Géométrie périmée après un redimensionnement au clavier** (`SUPER + CTRL + flèche`), qui n'émet aucun événement.
   L'encart doit se poser sur la géométrie relue à l'entrée dans la zone, et non sur celle du dernier événement.
   Test : `test_geometrie_relue_a_l_entree` (tâche 5).
3. **Fenêtre fermée pendant que son encart est affiché**, par le rouge lui-même ou au clavier : l'encart se cache, et
   aucune commande ne part vers une adresse disparue. Test : `test_fermeture_cache_l_encart` (tâche 5).
4. **Deux écrans.** Les coordonnées de Hyprland sont globales et chaque calque est local à son écran : la zone et
   l'encart doivent tomber sur le bon écran, au bon décalage. Test : `test_zones_second_ecran` (tâche 4).
5. **Flottantes empilées.** La zone d'une flottante dont le coin est couvert par une flottante plus haute est retirée,
   et la plus récente dans l'historique du focus est la plus haute. Test : `test_flottante_couverte_sans_zone`
   (tâche 4).

---

### Tâche 1 : épreuve et réglage des boutons GTK

**Fichiers :**
- Modifier : `deploy.py`, à `GTK_SETTINGS`, `GSETTINGS` et `plan_icones` (lignes 169-170 et 530-573).
- Tester : `tests/test_deploy.py`.

**Interfaces :**
- Produit : `settings.ini` GTK 3 et 4 portant `gtk-decoration-layout=:`, et la clé GSettings
  `org.gnome.desktop.wm.preferences button-layout` posée à `':'`.

- [ ] **Étape 1 : épreuve à la main sur `caladan`, avant tout code.**
  - Annoncer d'abord à Nicolas que les boutons de Firefox vont disparaître le temps de l'essai.
  - Noter la valeur actuelle (`'appmenu:close'`), puis lancer `gsettings set org.gnome.desktop.wm.preferences
    button-layout ':'`.
  - Faire regarder à Nicolas une fenêtre Firefox ouverte et une application GTK 4 (par exemple
    `gtk4-demo`, si elle est présente ; sinon une application libadwaita installée).
  - Résultat attendu : plus aucun bouton de fenêtre.
  - Si Firefox garde sa croix, essayer `browser.tabs.inTitlebar = 0` par `about:config`, noter le résultat et le
    signaler à Nicolas avant de continuer.
  - Laisser la valeur `':'` en place si l'épreuve réussit.
- [ ] **Étape 2 : écrire les tests qui échouent.** Dans `tests/test_deploy.py`, à côté des tests de `plan_icones` :
  - `test_settings_ini_sans_boutons` : le texte écrit contient la ligne `gtk-decoration-layout=:`, sous `[Settings]`.
  - `test_button_layout_regle` : si le faux `gsettings get` de `button-layout` rend `'appmenu:close'`, une action
    `("gsettings", "org.gnome.desktop.wm.preferences", "button-layout", ":")` est planifiée ; s'il rend `':'`, aucune.
- [ ] **Étape 3 : lancer `python -m unittest tests.test_deploy -k boutons -k button_layout`.** Résultat attendu :
  ÉCHEC.
- [ ] **Étape 4 : implémenter.**
  - Ajouter la constante `BOUTONS = ("org.gnome.desktop.wm.preferences", "button-layout", ":")`.
  - Étendre le texte de `settings.ini` d'une ligne.
  - Comparer et planifier la clé comme `GSETTINGS`.
  - Sans gsettings, ne produire aucune note de plus : la note `gsettings-absent` existante suffit.
  - Mettre à jour la docstring et l'en-tête du module (ligne 31).
- [ ] **Étape 5 : relancer les tests ciblés, puis `python -m unittest tests.test_deploy`.** Résultat attendu : tout
  passe.
- [ ] **Étape 6 : valider le commit** « Déploiement : barres GTK sans boutons de fenêtre (L2-42) ».

### Tâche 2 : jetons de l'encart

**Fichiers :**
- Modifier : `tokens.toml`, `motion.toml` (ou la source de `generated/motion.json`).
- Tester : `tests/test_coque_theme.py`, `tests/test_hyprland_entry.py` (recensements).

**Interfaces :**
- Produit, côté jetons :
  - `Theme.encart.bande` (8) : épaisseur d'une zone ;
  - `Theme.encart.haut` (96) : longueur de la bande haute ;
  - `Theme.encart.gauche` (48) : longueur de la bande gauche ;
  - `Theme.encart.marge` (6) : marge de la plaque ;
  - `delays.encart` (250 ms) : grâce avant l'effacement.
- Produit, côté Hyprland : le namespace `dunei-encart`, ajouté à la liste du verre (`tokens.toml`, ligne 357), ce qui
  génère sa règle de flou ; le namespace `dunei-zones`, sans verre.

- [ ] **Étape 1 : écrire les tests qui échouent.**
  - `test_jetons_encart` : `coque-tokens.json` porte `encart` = `{bande: 8, haut: 96, gauche: 48, marge: 6}`, et
    `motion.json` porte `delays.encart` = 250.
  - Étendre le recensement des calques floutés : `dunei-encart` présent dans `hyprland-layers.lua`.
- [ ] **Étape 2 : lancer les deux tests.** Résultat attendu : ÉCHEC.
- [ ] **Étape 3 : ajouter les jetons.**
  - Section `[encart]` commentée comme `[pointeur]`.
  - Délai `encart` dans les délais du mouvement.
  - Namespace dans la liste du verre.
  - Puis `make tokens motion generes`.
- [ ] **Étape 4 : relancer les tests.** Résultat attendu : ils passent.
- [ ] **Étape 5 : valider le commit** « Jetons : encart des pastilles (L2-42) ».

### Tâche 3 : glyphe de l'orange et commandes des pastilles

**Fichiers :**
- Modifier : `coque/Composants/Pastilles.qml`, `coque/Composants/PastillesFenetre.qml`,
  `coque/outils/planche/PageComposants.qml`, `coque/Composants/essai/shell.qml`.
- Tester : `tests/test_coque_composants.py` (`test_pastilles` et voisins).

**Interfaces :**
- `Pastilles`
  - Gagne `property string orange: "detacher"`, qui vaut `"detacher"` ou `"tuiler"` et choisit le tracé du disque
    orange. Le tiret disparaît.
  - Les signaux `fermer()`, `reduire()` et `agrandir()` gardent leur nom ; leur rôle est redocumenté : `reduire()`
    devient la bascule flottante.
- `PastillesFenetre`
  - `adresse` reste réglable.
  - Gagne `readonly property bool flottante`, lu dans `toplevel.lastIpcObject.floating`, et pose
    `orange: flottante ? "tuiler" : "detacher"`.
  - `commande(action: string): string` accepte `"fermer"`, `"flottant"` et `"agrandir"`, et rend les expressions des
    contraintes globales ; `""` pour une action inconnue ou sans adresse.
  - `onReduire` envoie `"flottant"` et `onAgrandir` envoie `"agrandir"`.
  - `onFermer` n'envoie rien : Paramètres garde `fermer()` (D80). L'encart appelle `envoyer("fermer")` lui-même
    (tâche 5).
  - Gagne `function adresseNormale(a: string): string`, qui rend `"0x…"` : la normalisation partagée.

- [ ] **Étape 1 : écrire les tests qui échouent.**
  - `test_pastilles_orange_detacher` : la trace du disque orange égale le tracé « détacher » quand `orange` vaut
    `"detacher"`.
  - `test_pastilles_orange_tuiler` : même chose avec « tuiler ».
  - `test_pastilles_fenetre_commandes` : avec l'adresse `"abc"`, les trois expressions exactes, `address:0xabc`
    compris ; `commande("reduire")` rend `""`.
  - Étendre la coque d'essai des composants d'une `PastillesFenetre` à adresse posée, et l'IPC d'une fonction
    `commande(action)`.
- [ ] **Étape 2 : lancer `python -m unittest tests.test_coque_composants -k pastilles`.** Résultat attendu : ÉCHEC.
- [ ] **Étape 3 : implémenter.**
  - Ajouter les deux tracés au modèle des disques.
  - Mettre à jour l'en-tête des deux composants : rôles et glyphe selon l'état.
  - Sur la planche, montrer les deux états de l'orange.
- [ ] **Étape 4 : relancer les tests ciblés.** Résultat attendu : ils passent.
- [ ] **Étape 5 : vérifier Paramètres à chaud** (la coque lit le dépôt).
  - Contrôler `hyprctl activewindow` avant d'ouvrir quoi que ce soit (mémoire « essais sur écran occupé »).
  - Ouvrir Paramètres par IPC et capturer les pastilles avec grim.
  - Rouge : ferme comme avant. Orange : la fenêtre passe en tuile et revient. Vert : elle s'agrandit et revient.
  - Vérifier que la mise en page de Paramètres tient en tuile.
- [ ] **Étape 6 : valider le commit** « Pastilles : orange en bascule flottante, vert en agrandissement (L2-42) ».

### Tâche 4 : calcul des zones

**Fichiers :**
- Créer : `coque/Fenetres/zones.js` (`.pragma library`), `coque/Fenetres/qmldir`, `coque/Fenetres/essai/shell.qml`
  et les liens `essai/Theme`, `essai/Fenetres`, `essai/Composants`.
- Tester : `tests/test_fenetres.py`, classe `EssaiFenetres(EssaiCoque)`, avec
  `@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, …)` comme `tests/test_notifications.py`.

**Interfaces :**
- Fenêtre décrite : `{adresse, x, y, largeur, hauteur, flottante, pleinEcran, classe, bureau, historique}`, en
  coordonnées globales. `bureau` est le nom du bureau ; `historique` est le `focusHistoryID`, et 0 désigne la plus
  récente.
- Écran décrit : `{nom, x, y, largeur, hauteur, bureau}`, où `bureau` est le nom du bureau affiché.
- Fonctions de `zones.js` :
  - `eligible(fenetre, ecrans): bool` : applique les exclusions des contraintes globales.
  - `zones(fenetre, jetons): [{x, y, largeur, hauteur}]` : deux rectangles globaux.
    - Bande haute : `{x: f.x, y: f.y - bande, largeur: haut, hauteur: bande}`.
    - Bande gauche : `{x: f.x - bande, y: f.y, largeur: bande, hauteur: gauche}`.
  - `zonesFlottantes(fenetres, ecran, jetons): [{adresse, x, y, largeur, hauteur}]`, en coordonnées locales à
    l'écran.
    - Sont retenues les flottantes éligibles dont le bureau est celui de l'écran.
    - Une flottante est écartée si son coin haut gauche tombe dans une flottante d'`historique` plus petit.
  - `cible(fenetres, ecrans, gx, gy, jetons): string` : adresse de la fenêtre éligible dont une zone contient le point
    global, ou `""`. Les flottantes passent avant les tuiles.
  - `encart(fenetre, ecran, jetons): {x, y}` : coin haut gauche de la plaque, local à l'écran, soit
    `f.x - ecran.x + scale[2] - marge` et `f.y - ecran.y + scale[2] - marge`.
  - `glyphe(fenetre): string` : `"tuiler"` pour une flottante, `"detacher"` sinon.
- `essai/shell.qml` expose par IPC `essai` une fonction `calcul(nom: string, json: string): string`, qui appelle la
  fonction nommée sur les arguments décodés et rend le résultat en JSON.

- [ ] **Étape 1 : écrire les tests qui échouent.** Jetons d'essai : `{bande: 8, haut: 96, gauche: 48, marge: 6}`,
  `scale[2]` = 12.
  - `test_eligible_exclusions` : `org.quickshell`, `pleinEcran` 2, bureau `special:accueil` et bureau non affiché
    sont faux ; `pleinEcran` 1 (agrandie) est vrai.
  - `test_zones_tuile` : la fenêtre `(8, 36, 438, 476)` donne `[{8, 28, 96, 8}, {0, 36, 8, 48}]`.
  - `test_zones_second_ecran` : écran 2 à `x = 1536` ; une fenêtre à `(1544, 36)` donne une zone flottante locale
    `x = 8`, et `encart` rend `{x: 14, y: 42}`.
  - `test_flottante_couverte_sans_zone` : deux flottantes, la plus récente couvre le coin de l'autre ; une seule zone.
  - `test_cible_priorite_flottante` : un point dans la zone d'une flottante, qui chevauche une tuile, rend la
    flottante.
  - `test_cible_hors_zone` : un point à 1 px hors de la bande rend `""`.
  - `test_glyphe` : flottante `"tuiler"`, tuile `"detacher"`.
- [ ] **Étape 2 : lancer `python -m unittest tests.test_fenetres`.** Résultat attendu : ÉCHEC.
- [ ] **Étape 3 : implémenter `zones.js`** avec ses commentaires de fonction ; le `qmldir` déclare la bibliothèque.
- [ ] **Étape 4 : relancer les tests.** Résultat attendu : ils passent.
- [ ] **Étape 5 : valider le commit** « Fenêtres : calcul des zones de révélation (L2-42) ».

### Tâche 5 : état, calques et branchement

**Fichiers :**
- Créer :
  - `coque/Fenetres/EtatFenetres.qml` (singleton) ;
  - `coque/Fenetres/CalqueZones.qml`, un par écran, au niveau Top, namespace `dunei-zones` ;
  - `coque/Fenetres/CalqueEncart.qml`, un par écran, au niveau Overlay, namespace `dunei-encart` ;
  - `coque/Fenetres/FenetresEcran.qml`, porteur des deux calques par écran.
- Modifier :
  - `coque/Fond/Fond.qml` : masque d'entrée plein écran et `HoverHandler` qui rapporte la position globale à
    `EtatFenetres.survolFond(gx, gy)` et `EtatFenetres.quitterFond()` ;
  - `coque/shell.qml` : import de `Fenetres`, porteur par écran, réveil du singleton ;
  - les liens `essai/Fenetres` dans chaque dossier `essai/` qui charge `Fond` ou `shell.qml` (mémoire « module de coque
    neuf ») ;
  - la règle de calque `dunei-zones`, sans animation, comme `dunei-fond`, si le générateur des règles l'exige.
- Tester : `tests/test_fenetres.py` ; une coque d'essai étendue d'un substitut de fenêtres et d'écrans, et d'un faux
  `dispatch` qui consigne les expressions au lieu de les envoyer.

**Interfaces :**
- `EtatFenetres`
  - Propriétés :
    - `fenetres` : liste des fenêtres décrites, bâtie depuis `Hyprland.toplevels` ;
    - `ecrans` ;
    - `cible: string`, l'adresse de la fenêtre dont l'encart est affiché, ou `""` ;
    - `substitut` (essais), qui remplace `fenetres` et `ecrans` ;
    - `envois` (essais), la liste des expressions envoyées.
  - Fonctions :
    - `survolFond(gx, gy)` ;
    - `quitterFond()` ;
    - `survolZone(adresse)` ;
    - `quitterZone()` ;
    - `survolEncart(dedans: bool)` ;
    - `agir(action: string)`, qui envoie la commande de `PastillesFenetre` pour `cible`, puis cache l'encart ;
    - `cacher()`.
  - Règles :
    - L'entrée dans une zone appelle `Hyprland.refreshToplevels()` et ne pose `cible` qu'à la mise à jour qui suit.
    - Tout événement de la liste des contraintes globales appelle `cacher()` et rafraîchit la géométrie.
    - La sortie de toutes les surfaces arme un `Timer` de `delays.encart`, annulé par une nouvelle entrée.
    - Une `cible` qui n'est plus dans `fenetres` est remise à `""`.
- `CalqueZones`
  - Masque : l'union des `zonesFlottantes` de son écran. Chaque zone porte un `HoverHandler` qui appelle
    `survolZone` et `quitterZone`.
  - Les zones se retirent pendant un glisser par `SUPER`, que l'événement `movewindowv2` signale.
- `CalqueEncart`
  - Plein écran, transparent ; masque vide sans `cible` sur son écran, sinon le seul rectangle de la plaque.
  - Contient une `Surface` de verre (rôle `surfaceRaised`, `glass.e3`, rayon `radius.control`), posée à
    `encart(...)`, qui porte une `Pastilles` avec `inactif: false` et `orange: glyphe(...)`.
  - Les signaux de `Pastilles` appellent `agir("fermer" | "flottant" | "agrandir")`.
  - L'apparition et la sortie suivent le ressort `overlay` ; en mouvement réduit, un fondu de `reduced_fade_ms`.
  - Taille du calque fixe : seul le masque et la position de la plaque changent.

- [ ] **Étape 1 : écrire les tests qui échouent.**
  - `test_survol_fond_pose_cible` : après `survolFond` dans la bande haute de la tuile A, puis la mise à jour simulée,
    `cible` vaut l'adresse de A.
  - `test_geometrie_relue_a_l_entree` : modifier la géométrie du substitut entre deux entrées ; l'encart suit la
    seconde.
  - `test_grace_entre_zone_et_encart` : `quitterFond` puis `survolEncart(true)` en moins de 250 ms ; `cible` est
    inchangée. Sans entrée, `cible` vaut `""` après 250 ms.
  - `test_evenement_cache` : un événement `workspacev2` injecté remet `cible` à `""`.
  - `test_fermeture_cache_l_encart` : `agir("fermer")` consigne `hl.dsp.window.close({ window = "address:0x…" })`
    et remet `cible` à `""`. Une fenêtre retirée du substitut remet aussi `cible` à `""`, sans envoi.
  - `test_agir_flottant_agrandir` : les deux expressions exactes, sur l'adresse de `cible`.
  - `test_accueil_sans_encart` : un survol dans la bande d'une fenêtre de `special:accueil` laisse `cible` vide.
- [ ] **Étape 2 : lancer `python -m unittest tests.test_fenetres`.** Résultat attendu : les nouveaux tests échouent.
- [ ] **Étape 3 : implémenter.**
  - Pour `rawEvent`, lire la documentation de Quickshell par context7 avant d'écrire.
  - Amorcer `Hyprland.toplevels` dans `Component.onCompleted` (mémoire « module de coque neuf »).
- [ ] **Étape 4 : relancer `python -m unittest tests.test_fenetres tests.test_pointeur tests.test_dunei_fond`.**
  Résultat attendu : tout passe.
- [ ] **Étape 5 : essai réel à chaud sur `caladan`**, sur les bureaux 1 à 4 seulement (mémoire « quatre bureaux »).
  - Redémarrer la coque si un singleton ou une bibliothèque a changé (mémoire « bibliothèque JS périmée »).
  - Vérifier par IPC que `cible` suit le survol.
  - Capturer l'encart avec grim et le comparer à la maquette, à la même échelle, en nuit puis en jour (banc chargé des
    jetons du jour, sans basculer le thème de Nicolas).
- [ ] **Étape 6 : valider le commit** « Fenêtres : encart des pastilles révélé par la gouttière (L2-42) ».

### Tâche 6 : documentation et recette

**Fichiers :**
- Modifier :
  - `docs/project_management/DuneI - Bible de Design.md` (annexe E : « Pastilles de fenêtre », nouveau composant
    « Encart des pastilles » ; version et historique) ;
  - `docs/journal-decisions.md` (D381 et suivantes, numéros relus sur `origin/main`) ;
  - le backlog (ligne L2-42, nouvelle ligne « décorations en Lua de Hyprland 0.58 ») ;
  - les notes de direction (paragraphe de L2-42 ; relevé du préchargement de L2-38 : quatre passages réussis depuis
    le correctif, tous après un démarrage à froid, la sortie de veille restant à observer ; prochaine étape).

- [ ] **Étape 1 : écrire la documentation.**
  - Le journal porte les décisions de la fiche, avec leurs raisons :
    - le choix de la coque contre le greffon ;
    - la gouttière ;
    - la zone des flottantes ;
    - le rôle de l'orange ;
    - le vert en agrandissement ;
    - Firefox et GTK sans boutons ;
    - l'accueil sans encart ;
    - l'encart toujours en couleur.
- [ ] **Étape 2 : lancer `df /run/user/1000`, puis la suite complète `make test check`.** Résultat attendu : tout
  passe, ou un échec connu (mémoire « essais intermittents ») relancé seul et vert.
- [ ] **Étape 3 : recette avec Nicolas à l'écran.**
  - Tuile par la bande haute et par la bande gauche.
  - Flottante (le terminal des mises à jour).
  - Les trois actions sur kitty, Firefox et Dolphin.
  - Fenêtre agrandie, puis rendue à sa tuile par le vert.
  - Plein écran et accueil sans encart.
  - Deux flottantes empilées.
  - Nuit et jour ; mouvement réduit.
- [ ] **Étape 4 : valider le commit, pousser, ouvrir la PR.** Après la validation de Nicolas, fusionner par
  `gh pr merge <n> --merge`, puis appliquer la procédure après fusion du carnet (D32).
