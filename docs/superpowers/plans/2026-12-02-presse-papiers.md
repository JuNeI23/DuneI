# Historique du presse-papiers (L2-31) — plan de mise en œuvre

> **Pour les agents :** sous-compétence requise : superpowers:subagent-driven-development (recommandée) ou
> superpowers:executing-plans, tâche par tâche. Les étapes se cochent (`- [ ]`).

**But :** garder en mémoire les cinq dernières copies, images comprises, et les montrer dans une encoche du bord
gauche ouverte par `SUPER + SHIFT + V`, d'où l'on remet une copie comme copie courante.

**Architecture :** cliphist tient l'historique dans une base posée dans `$XDG_RUNTIME_DIR`. Un seul script,
`dunei-presse-papiers`, porte toutes ses options et offre quatre sous-commandes (`veille`, `liste`, `remettre`,
`oublier`). Une unité systemd lance `veille` ; la coque n'appelle que `liste`, `remettre` et `oublier`. Changer
d'outil revient donc à réécrire ce seul script. La coque gagne un module `coque/PressePapiers/`, bâti sur le patron
de `coque/Raccourcis/` (L2-28), et l'`Encoche` de la presqu'île apprend le côté « gauche ».

**Pile :** cliphist 0.7.0, wl-clipboard 2.3.0, Python 3 (bibliothèque standard), Quickshell (QML), systemd
utilisateur, Hyprland en Lua.

**Fiche :** `docs/superpowers/specs/2026-12-02-presse-papiers-design.md` (version 0.2).

## Contraintes globales

- Rien n'est écrit sur le disque : base `$XDG_RUNTIME_DIR/dunei/presse-papiers.db`, vignettes dans
  `$XDG_RUNTIME_DIR/dunei/presse-papiers/<id>.<ext>`.
- Options de cliphist, écrites une seule fois, en tête de `dunei-presse-papiers` : `-max-items 5`,
  `-max-dedupe-search 5`, `-max-store-size` à la valeur mesurée (proposition 32 Mo).
- Les veilleurs ne passent jamais `--primary`.
- Remettre : `cliphist decode <id> | wl-copy --type <mime>`, sans collage simulé.
- Oublier l'entrée de tête vide aussi le presse-papiers (`wl-copy --clear`).
- Namespace du calque : `dunei-presse-papiers` ; cible IPC : `pressepapiers` ; raccourci : `SUPER + SHIFT + V`.
- Le curseur n'est jamais une plaque d'accent : l'entrée courante grandit et prend sa couleur, son numéro à
  l'accent ; les autres sont grisées. Chaque changement visible s'anime ; le mode mouvement réduit est respecté.
- Couleurs, rayons et durées viennent des jetons (`tokens.toml`, `motion.toml`), jamais écrits en dur.
- Chaque fonction porte son commentaire : titre et rôle, entrées, sorties, erreurs, dépendances (CLAUDE.md).
- Tests ciblés pendant la feature (`python -m unittest tests.test_<module>`), `make test` complet une fois avant la
  PR. Un faux binaire de test est tué avec son groupe de processus (mémoire « faux binaires orphelins »).
- Essais visibles sur les bureaux 1 à 4 seulement ; IPC d'essai avec `qs ipc -c dunei`.

## Points de vigilance de la relecture

1. **Historique vide** (premier démarrage, ou après « Oublier » de la dernière entrée) : la surface s'ouvre et dit
   « Aucune copie pour l'instant », sans erreur au journal. Test : tâche 1 (`test_liste_vide`), tâche 6
   (`test_vide`).
2. **Texte sans contenu visible** (que des espaces ou des retours à la ligne) ou ligne très longue (10 000
   caractères collés) : une rangée d'une ligne, jamais une rangée vide ni une surface élargie. Test : tâche 5
   (`test_libelle_blanc`, `test_libelle_long`).
3. **Vignette absente ou image indécodable** (fichier purgé par un redémarrage de la session, format inconnu) :
   la rangée garde sa place et son libellé, sans vignette. Test : tâche 1 (`test_decodage_echoue`), tâche 6
   (`test_vignette_absente`).
4. **Ouvertures répétées très vite** (`SUPER + SHIFT + V` tenu, ou deux appuis rapprochés) : une seule lecture à la
   fois, l'état final suit le dernier appui. Test : tâche 6 (`test_bascule_rapide`).
5. **Seconde ouverture pendant la fermeture**, ou ouverture sur un autre écran : la surface naît sur l'écran qui a
   le focus et ne garde pas d'entrées périmées. Test : tâche 6 (`test_rouvrir_relit`).

---

### Tâche 1 : le script `dunei-presse-papiers`

**Fichiers :**
- Créer : `config/bin/dunei-presse-papiers` (Python 3, exécutable)
- Test : `tests/test_dunei_presse_papiers.py` (patron de `tests/test_dunei_mouvement.py`)

**Interfaces :**
- Produit, pour la coque et l'unité :
  - `dunei-presse-papiers liste` → JSON sur la sortie standard :
    `{"max": 5, "entrees": [{"id": "12", "horodatage": 1796062918, "mime": "image/png", "image": true,
    "largeur": 1920, "hauteur": 1200, "apercu": "…", "vignette": "/run/user/1000/dunei/presse-papiers/12.png"}]}`,
    la plus récente d'abord. Pour un texte : `image` faux, `largeur`, `hauteur` et `vignette` nuls, `apercu` est
    l'aperçu de cliphist. Code 0, même sans base (liste vide).
  - `dunei-presse-papiers remettre <id>` → code 0, ou 1 et un message si l'identifiant est inconnu.
  - `dunei-presse-papiers oublier <id>` → code 0 ; si `<id>` était l'entrée de tête, appelle `wl-copy --clear`.
  - `dunei-presse-papiers veille` → ne rend la main que si un veilleur meurt (code 1).

- [ ] **Étape 1 : écrire les tests qui échouent.** Faux `cliphist`, `wl-copy` et `wl-paste` en tête du PATH,
  qui journalisent leurs arguments, leur entrée et la variable `XDG_RUNTIME_DIR` dans un fichier ; le faux
  `cliphist list` rend une sortie fixe tabulée (`id\ttimestamp\tmime\tpreview`), dont une image
  `[[ binary data 1.2 MiB png 1920x1200 ]]`. Tests :
  - `test_liste` : deux entrées, ordre conservé, `largeur == 1920`, `hauteur == 1200`, `image is True`, champ
    `vignette` qui pointe sous `XDG_RUNTIME_DIR/dunei/presse-papiers/` et fichier créé par `cliphist decode`.
  - `test_liste_vide` : `cliphist list` vide → `{"max": 5, "entrees": []}`, code 0.
  - `test_options` : chaque appel de `cliphist` porte `-db-path <runtime>/dunei/presse-papiers.db`,
    `-max-items 5`, `-max-dedupe-search 5` et `-max-store-size`.
  - `test_purge` : une vignette `99.png` dont l'identifiant n'est plus listé est supprimée par `liste`.
  - `test_decodage_echoue` : `cliphist decode` en échec → l'entrée reste listée avec `vignette` nul, code 0.
  - `test_remettre` : `wl-copy` reçoit `--type image/png` et les octets de `decode`.
  - `test_oublier_tete` : `oublier` sur l'entrée de tête → `cliphist delete` reçoit la ligne de l'entrée, puis
    `wl-copy --clear` est appelé ; sa vignette est supprimée.
  - `test_oublier_autre` : sur une autre entrée → pas de `wl-copy --clear`.
  - `test_veille` : `veille` lance exactement `wl-paste --type text --watch cliphist <options> store` et
    `wl-paste --type image --watch cliphist <options> store`, jamais `--primary` ; quand le faux `wl-paste` texte
    se termine, l'autre est tué et le script sort en code 1.
  - `test_sans_runtime` : sans `XDG_RUNTIME_DIR`, toute sous-commande sort en code 2 avec un message, sans rien
    écrire ailleurs.
  - `test_argument_inconnu` : sous-commande inconnue → code 2.
- [ ] **Étape 2 : lancer les tests et les voir échouer.** `python -m unittest tests.test_dunei_presse_papiers`
  → échec, script absent.
- [ ] **Étape 3 : écrire le script.** Constantes en tête (`ENTREES = 5`, `DEDOUBLONNAGE = 5`, `TAILLE_MAX =
  "32MB"`, à ajuster à l'étape 2 de la tâche 2) et une fonction `options() -> list[str]` qui les assemble. `liste`
  lit `cliphist list -fields id,timestamp,mime,preview`, garde les `ENTREES` premières lignes, tire largeur et
  hauteur de l'aperçu d'image par une expression régulière, décode les vignettes manquantes et purge les autres.
  `veille` lance les deux veilleurs dans un même groupe de processus et attend le premier qui sort.
  L'extension de la vignette vient du sous-type MIME (`image/png` → `png`).
- [ ] **Étape 4 : relancer les tests.** Même commande → tous verts.
- [ ] **Étape 5 : valider.** `git add config/bin/dunei-presse-papiers tests/test_dunei_presse_papiers.py` ;
  message « Presse-papiers : le script qui porte cliphist et ses options (L2-31) ».

### Tâche 2 : paquets, unité et session

**Fichiers :**
- Modifier : `paquets.toml`, groupe `session` (l. 41 et suivantes) : `"cliphist"` et `"wl-clipboard"`, commentés
  (« historique du presse-papiers (L2-31) », « wl-copy et wl-paste, 2.3 au moins pour les copies sensibles
  (L2-31) »).
- Créer : `config/systemd/user/dunei-presse-papiers.service` (modèle `dunei-bouton-marche.service` :
  `PartOf` et `After=graphical-session.target`, `ConditionEnvironment=WAYLAND_DISPLAY`, `Type=exec`,
  `ExecStart=%h/.local/bin/dunei-presse-papiers veille`, `Restart=on-failure`, `WantedBy=graphical-session.target`).
- Modifier : `session.toml`, `demarrage.services`, avec un commentaire.
- Test : `tests/test_deploy.py` (`test_session_real_list`, l. 512-515).

**Interfaces :**
- Consomme : `dunei-presse-papiers veille` (tâche 1).

- [ ] **Étape 1 : mettre à jour `test_session_real_list`** avec le nouveau service, le voir échouer, puis modifier
  `session.toml` et le voir passer : `python -m unittest tests.test_deploy`.
- [ ] **Étape 2 : mesurer la borne de taille sur `caladan`.** `grim -o <sortie> - | wc -c` pour chaque écran
  branché ; `TAILLE_MAX` = la plus grande taille arrondie au-dessus à la dizaine de Mo, consignée dans le commentaire
  de la constante. Relancer les tests de la tâche 1.
- [ ] **Étape 3 : installer et éprouver.** `make install`, puis `systemctl --user status dunei-presse-papiers`
  actif. Sur `caladan`, éprouver : une capture `Print`, une copie de texte dans kitty, une image copiée dans
  Firefox (clic droit, « Copier l'image »). Relever avec `dunei-presse-papiers liste` si l'image de Firefox entre
  une fois en image, deux fois (HTML et image) ou en HTML seulement. **Si elle entre deux fois**, passer à un seul
  veilleur sans `--type` et refaire l'essai ; garder la variante qui donne une seule entrée juste, adapter
  `test_veille`, et noter le résultat pour le journal (tâche 8).
- [ ] **Étape 4 : valider.** Message « Presse-papiers : paquets, unité de veille et démarrage de session (L2-31) ».

### Tâche 3 : l'encoche apprend le bord gauche

**Fichiers :**
- Modifier : `coque/Presquile/encoche.js` : `tracerGauche(l, h, e, r)`, à côté de `tracerLateral` (l. 53), image
  miroir du tracé de droite (points `(y, x)` au lieu de `(l − y, x)`).
- Modifier : `coque/Presquile/Encoche.qml` : `cote` accepte « gauche » (l. 17-24) ; `laterale` vaut vrai pour
  « droite » et « gauche » (l. 46) ; la trace choisit `tracerGauche` pour « gauche » (l. 57).
- Test : `tests/test_presquile.py`, près des tests de `tracerLateral` (l. 1151 environ).

**Interfaces :**
- Produit : `Encoche { cote: "gauche" }`, collée par son bord gauche, évasements en haut et en bas, coins arrondis
  à droite.

- [ ] **Étape 1 : tests qui échouent.** `test_tracer_gauche_miroir` : pour plusieurs `(l, h, e, r)`, chaque point
  de `tracerGauche` est le miroir horizontal (`x ↦ l − x`) du point de même rang de `tracerLateral`.
  `test_encoche_gauche` : dans l'essai existant de l'encoche, `cote: "gauche"` donne `laterale` vrai et une
  `implicitHeight` égale à `hauteur + 2 × evasement`, comme à droite.
- [ ] **Étape 2 : les voir échouer,** puis écrire `tracerGauche` et l'aiguillage de `Encoche.qml`.
- [ ] **Étape 3 : les voir passer,** et vérifier que les tests de la droite et du bas restent verts :
  `python -m unittest tests.test_presquile`.
- [ ] **Étape 4 : valider.** Message « Presqu'île : l'encoche se colle aussi au bord gauche (L2-31) ».

### Tâche 4 : jetons et règle de verre

**Fichiers :**
- Modifier : `tokens.toml` : `dunei-presse-papiers` dans `[glass] namespaces` (l. 351-355) ; nouvelle section
  `[pressepapiers]` près de `[raccourcis]` (l. 587) avec les mesures de la maquette v2 : `largeur = 420`,
  `marge = 12`, `rangee = 44`, `rangee_courante = 52`, `vignette = [64, 36]`, `vignette_courante = [80, 45]`,
  `corps_courant` = l'échelon du titre de la maquette (15 px).
- Modifier : `dunei_theme/emitters/quickshell.py` (l. 315) : `"pressepapiers": _camel_keys(raw["pressepapiers"])`.
- Test : les tests des émetteurs qui couvrent `raccourcis` (chercher `raccourcis` dans `tests/test_hyprland.py` et
  `tests/test_coque_theme.py`), en y ajoutant le nouveau namespace et la nouvelle section.

**Interfaces :**
- Produit : `Theme.pressepapiers.largeur`, `.marge`, `.rangee`, `.rangeeCourante`, `.vignette`,
  `.vignetteCourante`, `.corpsCourant` ; règle Hyprland `dunei-verre-dunei-presse-papiers`.

- [ ] **Étape 1 : tests qui échouent** (règle de verre générée, clés exposées à la coque), **les voir échouer.**
- [ ] **Étape 2 : modifier `tokens.toml` et l'émetteur,** `make tokens`, puis tests verts.
- [ ] **Étape 3 : valider.** Message « Jetons : mesures et verre de l'historique du presse-papiers (L2-31) ».

### Tâche 5 : logique pure (`pressepapiers.js`)

**Fichiers :**
- Créer : `coque/PressePapiers/pressepapiers.js`
- Créer : `coque/PressePapiers/essai/logique/shell.qml` et le lien `essai/logique/pressepapiers.js →
  ../../pressepapiers.js` (patron de `coque/Raccourcis/essai/logique/`).
- Test : `tests/test_presse_papiers.py`, classe `LogiqueTest` (patron de `tests/test_raccourcis.py`, décorée
  `skipUnless` Wayland et `QS`).

**Interfaces :**
- Produit :
  - `age(horodatage: int, maintenant: int) -> string` : « à l'instant » sous 60 s, « il y a N min » sous une heure,
    « il y a N h » sous 24 h, « hier » entre 24 et 48 h, « il y a N j » au-delà.
  - `libelle(entree: object, ecrans: list[[int, int]]) -> string` : pour une image, « Capture L × H » si ses
    dimensions sont celles d'un écran de la liste, « Image L × H » sinon (espace insécable autour de « × ») ; pour
    un texte, sa première ligne non vide, espaces de tête et de queue retirés, ou « Texte vide » si aucune.
  - `curseurApresOubli(rang: int, restantes: int) -> int` : le même rang s'il existe encore, sinon le dernier, `-1`
    s'il ne reste rien.

- [ ] **Étape 1 : tests qui échouent.** `test_age` (0, 59, 60, 3599, 3600, 86399, 86400, 172800 secondes) ;
  `test_libelle_capture` (`[[1920, 1200]]` et une image 1920 × 1200 → « Capture 1920 × 1200 ») ;
  `test_libelle_image` (640 × 480 → « Image 640 × 480 ») ; `test_libelle_texte` (« \n  git log\nsuite » →
  « git log ») ; `test_libelle_blanc` (« \n \t\n » → « Texte vide ») ; `test_libelle_long` (10 000 « a » → une
  chaîne d'une seule ligne, l'élision restant au rendu) ; `test_curseur_apres_oubli` ((1, 4) → 1 ; (4, 4) → 3 ;
  (0, 0) → -1).
- [ ] **Étape 2 : les voir échouer,** écrire `pressepapiers.js`, **les voir passer :**
  `python -m unittest tests.test_presse_papiers.LogiqueTest`.
- [ ] **Étape 3 : valider.** Message « Presse-papiers : âge, libellé et curseur, en logique pure (L2-31) ».

### Tâche 6 : le module `coque/PressePapiers/`

**Fichiers :**
- Créer, sur le patron de `coque/Raccourcis/` :
  - `qmldir` ;
  - `EtatPressePapiers.qml` (singleton) : `IpcHandler { target: "pressepapiers" }` avec `basculer()`, `ouvrir()`,
    `fermer()`, `etat(): string` (JSON : `ouvert`, `curseur`, nombre d'entrées) ; propriétés `ouvert`, `entrees`,
    `max`, `curseur` ; un `Process` qui lance `dunei-presse-papiers liste` à chaque ouverture (jamais deux à la fois,
    une demande arrivée pendant une lecture la relance à la fin) ; `remettre(rang)`, `oublier(rang)` par
    `Quickshell.execDetached` puis relecture pour `oublier` ;
  - `FenetrePressePapiers.qml` (`Scope`, création du calque à la demande, écran de `Hyprland.focusedMonitor`) ;
  - `CalquePressePapiers.qml` (`PanelWindow` : `anchors { left: true; top: true; bottom: true }`, `exclusiveZone:
    0`, couche Overlay, namespace `dunei-presse-papiers`, clavier exclusif quand ouvert, masque sur la forme,
    `HyprlandFocusGrab` armée par `prise`, comme `CalqueRaccourcis.qml` l. 25-60) ;
  - `FormePressePapiers.qml` : `Encoche { cote: "gauche" }` centrée en hauteur (`y: (forme.height - height) / 2`),
    glissement horizontal par un `Ressort` de transition `window` et fondu par `reveal`, comme
    `FormeRaccourcis.qml` ; hauteur réservée pour `max` rangées ;
  - `ContenuPressePapiers.qml` (titre « Presse-papiers », « 5 dernières copies » tiré de `max`, rangées, pied
    « Entrée Remettre », « Suppr Oublier », « Échap Fermer » sous un filet) et `RangeePressePapiers.qml` (numéro,
    vignette `Image` en `asynchronous` avec `sourceSize` aux mesures du jeton, libellé élidé, âge) ;
  - `essai/fenetre/shell.qml` et ses liens `Composants`, `Theme`, `Presquile`, `PressePapiers → ../..`.
- Modifier : `coque/shell.qml` : `import "PressePapiers"`, `FenetrePressePapiers {}` près de `FenetreRaccourcis`
  (l. 117), `EtatPressePapiers.fermer()` dans la fermeture globale (l. 92 et 99).
- Test : `tests/test_presse_papiers.py`, classe `FenetreTest` (patron de `FenetreTest` de `tests/test_raccourcis.py` :
  `groupe = True`, `QT_QPA_PLATFORM=offscreen`, faux `hyprctl` et faux `dunei-presse-papiers` en tête du PATH,
  le second rendant un JSON fixe et journalisant ses appels).

**Interfaces :**
- Consomme : `dunei-presse-papiers liste | remettre | oublier` (tâche 1), `Encoche { cote: "gauche" }` (tâche 3),
  `Theme.pressepapiers.*` (tâche 4), `age`, `libelle`, `curseurApresOubli` (tâche 5).
- Produit : `qs ipc -c dunei call pressepapiers basculer`.

- [ ] **Étape 1 : tests qui échouent.**
  - `test_ouvrir_lit` : `ouvrir()` appelle une fois `liste`, `etat()` rend `ouvert` vrai, `curseur` 0, 2 entrées.
  - `test_clavier` : Bas, Bas, Haut → `curseur` 1 ; touche « 2 » → `remettre` appelé avec l'identifiant de la
    deuxième entrée, surface fermée ; Entrée sur le curseur, de même ; Échap → fermée sans appel.
  - `test_oublier` : Suppr sur le rang 1 de 2 → `oublier` appelé, relecture, surface ouverte, `curseur` suit
    `curseurApresOubli`.
  - `test_vide` : JSON sans entrée → texte « Aucune copie pour l'instant » présent, aucune rangée.
  - `test_vignette_absente` : entrée image dont `vignette` est nul → rangée présente, libellé « Capture … » ou
    « Image … », aucune `Image` chargée.
  - `test_bascule_rapide` : cinq `basculer()` d'affilée → au plus une lecture en cours à la fois, état final ouvert.
  - `test_rouvrir_relit` : ouvrir, fermer, changer le JSON du faux script, rouvrir → les nouvelles entrées.
  - `test_hauteur_constante` : la hauteur de la forme est la même avec 1, 2 et 5 entrées.
- [ ] **Étape 2 : les voir échouer,** écrire le module, **les voir passer :**
  `python -m unittest tests.test_presse_papiers`.
- [ ] **Étape 3 : capture réelle.** Recharger la coque (`systemctl --user restart dunei-coque`), ouvrir par IPC
  sur le bureau 1 à 4, capturer avec `grim` et comparer à la maquette v2 (G2) : emplacement, tailles des rangées,
  curseur sans plaque, nuit puis jour (`dunei-theme`). Corriger les écarts avant de valider (mémoire « maquette
  contre écran »).
- [ ] **Étape 4 : valider.** Message « Coque : la surface de l'historique du presse-papiers (L2-31) ».

### Tâche 7 : le raccourci

**Fichiers :**
- Modifier : `config/hypr/donnees/raccourcis.lua`, groupe « Applications » (l. 83 et suivantes) :
  `ajouter({ touches = "SUPER + SHIFT + V", action = "commande", commande = "qs ipc -c dunei call pressepapiers
  basculer", groupe = g, description = "Presse-papiers" })`.
- Test : `tests/test_hyprland_clavier.py` (la liaison existe, sa commande et son groupe).

- [ ] **Étape 1 : test qui échoue, le voir échouer, ajouter la ligne, le voir passer :**
  `python -m unittest tests.test_hyprland_clavier`.
- [ ] **Étape 2 :** `make install`, puis `hyprctl binds -j` montre la liaison et l'aide-mémoire (`SUPER + /`) la
  range dans « Applications ».
- [ ] **Étape 3 : valider.** Message « Raccourcis : SUPER + SHIFT + V ouvre l'historique du presse-papiers
  (L2-31) ».

### Tâche 8 : documentation, suite complète et recette

**Fichiers :**
- Modifier : `docs/journal-decisions.md` (numéros relus sur `origin/main` avant d'écrire, mémoire « numéros en
  parallèle ») : cliphist en mémoire et le script qui le porte ; l'encoche G2 ; le rejet du collage simulé et de
  `wl-clip-persist` ; Bitwarden sans marqueur, garde-fou accepté ; `SUPER + SHIFT + V` ; doublons remontés en tête ;
  un veilleur ou deux, selon l'essai de la tâche 2 ; la borne de taille mesurée.
- Modifier : backlog (L2-31 fait, avec ses décisions), carnet (paquets, unité, `session.toml`, table des
  raccourcis), notes de direction (état d'avancement, dernier paragraphe nommant la prochaine étape), bible (la
  surface parmi les encoches de bord, si la bible les recense) ; chaque document prend un numéro de version et une
  ligne d'historique.
- Modifier : `docs/superpowers/specs/2026-12-02-presse-papiers-design.md` si la mise en œuvre a tranché un point
  laissé au constructeur.

- [ ] **Étape 1 : `make test` complet,** une fois ; un échec « instable » connu (`test_barre…` lié à Qt 6.12.1)
  est signalé, pas corrigé ici.
- [ ] **Étape 2 : documentation,** puis valider : « Docs : historique du presse-papiers (L2-31) ».
- [ ] **Étape 3 : recette à l'écran avec Nicolas** : copier un texte, une capture, une image de Firefox ;
  `SUPER + SHIFT + V` ; flèches, chiffres, Entrée, Suppr sur la tête, Échap, clic dehors ; collage dans kitty et
  Firefox ; mot de passe copié depuis Bitwarden puis oublié ; redémarrage de la session → historique vide.
- [ ] **Étape 4 : PR,** relecture finale, fusion après validation à l'écran (CLAUDE.md, « Repères »).
