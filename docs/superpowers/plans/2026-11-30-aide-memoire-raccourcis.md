# Aide-mémoire des raccourcis (L2-28) — plan de mise en œuvre

> **Pour les agents :** sous-compétence requise : superpowers:subagent-driven-development (recommandée) ou
> superpowers:executing-plans, tâche par tâche. Les étapes se cochent (`- [ ]`).

**But :** `SUPER + /` ouvre, au bord bas de l'écran, une encoche de verre qui montre tous les raccourcis globaux de
DuneI, lus en direct dans `hyprctl binds -j`, rangés par groupe en quatre colonnes, touches en capuchons.

**Architecture :** la table `raccourcis.lua` porte un groupe par entrée ; `clavier.lua` le préfixe à la description
passée à Hyprland. Une fonction JavaScript pure (`raccourcis.js`) transforme le JSON de `hyprctl binds -j` en groupes
de lignes fusionnées ; un singleton la nourrit au démarrage et à chaque `configreloaded`. Un module de coque
`Raccourcis/` dessine l'encoche (Encoche, côté bas nouveau), sur un calque de taille constante créé à la demande.

**Pile :** Lua (configuration Hyprland 0.57), Quickshell ≥ 0.3 (QML, JavaScript), Python 3 (générateur de jetons,
tests unittest).

**Fiche :** `docs/superpowers/specs/2026-11-30-aide-memoire-raccourcis-design.md` (v0.3). L'exécutant lit la fiche et
ce plan ; les maquettes validées sont `.superpowers/preview/raccourcis-v1.html` (capuchons) et
`raccourcis-v2.html` (variante B, bord bas).

## Contraintes globales

- Chaque fonction est commentée : titre et rôle, entrées, sorties, erreurs, dépendances (CLAUDE.md, règle 2).
  Commentaires en phrases complètes.
- `generated/` ne s'édite jamais à la main : `make tokens` le régénère ; les goldens se régénèrent par `make golden`.
- Aucune couleur inventée ni recalculée : uniquement des jetons (`Theme.color.*`, `Theme.material.*`,
  `Theme.elevation.*`, `Theme.glass.presquile`).
- Description affichée = texte après le premier « : » ; jamais `dispatcher` ni `arg`.
- Ordre des modificateurs affichés : Super, Ctrl, Alt, Shift. Bits du `modmask` : SHIFT 1, CAPS 2, CTRL 4, ALT 8,
  MOD2 16, MOD3 32, SUPER 64, MOD5 128.
- Glyphe Super : quatre carrés pleins égaux séparés d'un jour, en `color.textEmphasis` ; pas le `windows-logo` de
  Phosphor.
- La forme bouge, la surface ne bouge pas (D132, D134) : le calque a une taille constante.
- Tout changement visible s'anime (ressorts de la presqu'île) ; en mouvement réduit, seuls les fondus durent.
- Essais graphiques sur les bureaux 1 à 4 seulement ; une fenêtre se vise par son adresse Hyprland.
- En cours de feature, ne lancer que les modules de test touchés ; la suite complète une fois avant la PR.
- Chaque commit se termine par `Co-Authored-By: <modèle qui l'a écrit> <noreply@anthropic.com>`.

## Points de vigilance de la relecture

1. **Description qui contient un second « : »** (« Session : Ouvrir : avancé ») : seule la première occurrence
   sépare le groupe. Essai `test_deux_points` (tâche 4).
2. **JSON vide ou illisible** (Hyprland en plein rechargement, `hyprctl` absent) : la fonction rend `[]` sans lever,
   le panneau garde ses groupes précédents. Essais `test_json_vide`, `test_json_illisible` (tâche 4).
3. **Touche inconnue de la table de noms** (`XF86Calculator`, `code:94`) : affichée brute, jamais omise. Essai
   `test_touche_inconnue` (tâche 4).
4. **Même description, modificateurs différents** (`Impr`, `Shift Impr`, `Ctrl Impr` décrits différemment, mais un
   futur doublon de texte) : jamais fusionnées. Essai `test_pas_de_fusion_entre_modificateurs` (tâche 4).
5. **`SUPER + /` pressé panneau ouvert** : il se referme (bascule), sans rouvrir. Essai `test_bascule_deux_fois`
   (tâche 7).

---

### Tâche 1 : la table et le module clavier portent les groupes

**Fichiers :**
- Modifier : `config/hypr/donnees/raccourcis.lua` (toute la table)
- Modifier : `config/hypr/modules/clavier.lua:56-150` (`verifier`, `apply`)
- Test : `tests/test_hyprland_clavier.py` (FAKE l.16-42, tests l.163-171)

**Interfaces :**
- Produit : chaque entrée de `M.touches` a `groupe` (chaîne ou `false`) ; `hl.bind` reçoit
  `description = "<groupe> : <description>"` ou la description seule si `groupe == false`.
- Produit : `M.remplacer(touches, nouvelles)` dans `modules/clavier.lua`, utilisé par la tâche 2.

- [ ] **Étape 1 : faire imprimer la description par le faux `hl.bind`.** Dans FAKE, `hl.bind` imprime désormais la
  description complète (et non un booléen). Adapter les assertions existantes qui lisaient le booléen.
- [ ] **Étape 2 : écrire les essais qui échouent.**
  - `test_groupe_obligatoire` : une entrée sans `groupe` fait échouer `verifier` avec un message contenant
    « groupe manquant ».
  - `test_description_prefixee` : l'entrée `SUPER + C` est liée avec la description `"Fenêtre : Fermer"`.
  - `test_groupe_faux_sans_prefixe` : `XF86AudioMute` est liée avec `"Couper ou rétablir le son"`.
  - `test_directions_fusionnables` : les quatre liaisons `SUPER + left/right/up/down` portent la même description
    `"Déplacement : Focus"` ; de même `"Déplacement : Déplacer la fenêtre"`, `"Déplacement : Redimensionner"`,
    `"Bureaux : Aller au bureau"` (codes 10 à 13), `"Bureaux : Envoyer, sans suivre"`,
    `"Bureaux : Bureau occupé voisin"` (deux crans de molette).
  - `test_ordre_des_groupes` : l'ordre de première apparition des groupes dans les appels à `hl.bind` est
    Fenêtre, Déplacement, Bureaux, Applications, Capture, Session.
  - `test_aide_memoire_liee` (remplace `test_reserved_keys_are_not_bound` / `_declared` pour la barre oblique) :
    `SUPER + slash` est liée à une commande `qs ipc -c dunei call raccourcis basculer`, description
    `"Session : Ces raccourcis"`. `Control_L` (L2-36) reste réservée et non liée.
- [ ] **Étape 3 : lancer et constater l'échec.** `python3 -m unittest tests.test_hyprland_clavier` → échecs sur les
  nouveaux essais.
- [ ] **Étape 4 : réécrire la table.** Sections dans l'ordre Fenêtre, Déplacement (boucle des directions, puis les
  deux liaisons de souris), Bureaux (boucle des bureaux, molette, accueil), Applications, Capture, Session, puis les
  touches matérielles (`groupe = false`) et les réservées. Les boucles deviennent des fonctions locales appelées à
  leur place dans la construction de la table. Libellés de la maquette v2 :
  Fenêtre — Fermer ; Tuer l'application figée ; Agrandir ou rendre à sa tuile ; Flottante ou tuilée ; Changer le
  sens de découpe ; Épingler sur tous les bureaux ; Choisir une fenêtre.
  Déplacement — Focus ; Déplacer la fenêtre ; Redimensionner ; Déplacer à la souris ; Redimensionner à la souris.
  Bureaux — Aller au bureau ; Envoyer, sans suivre ; Bureau occupé voisin ; Afficher l'accueil ; Ranger dans
  l'accueil.
  Applications — Terminal ; Fichiers ; Navigateur ; Lanceur.
  Capture — Zone ; Fenêtre ; Écran.
  Session — Verrouiller ; Menu de déconnexion ; Fond d'écran ; Recharger la configuration ; Quitter la session ;
  Ces raccourcis.
  Mettre à jour l'en-tête de la table (le champ `groupe`, la règle des descriptions identiques qui fusionnent).
- [ ] **Étape 5 : `verifier` exige `groupe`** (chaîne non vide ou `false`) ; `apply` compose la description ;
  ajouter `M.remplacer(touches, nouvelles)` : retrouve l'entrée de la table par ses touches, `hl.unbind(touches)`,
  puis la lie sur `nouvelles` avec le même répartiteur et la même description ; erreur claire si l'entrée est
  inconnue.
- [ ] **Étape 6 : lancer les essais.** `python3 -m unittest tests.test_hyprland_clavier` → tout passe.
- [ ] **Étape 7 : relever sur la session.** `make install`, puis
  `hyprctl binds -j | jq -r '.[]|select(.has_description)|.description' | head -40` : les préfixes paraissent, dans
  l'ordre de la table. Noter si l'ordre de `hyprctl` suit bien celui de la table (hypothèse de la fiche).
- [ ] **Étape 8 : valider.** `git add` des trois fichiers ; message « Raccourcis : un groupe par entrée, préfixé à la
  description ; table réordonnée ; SUPER + / lié (L2-28) ».

### Tâche 2 : la touche de l'AZERTY

**Fichiers :**
- Modifier : `config/hypr/machines/arrakis-core.lua`
- Test : `tests/test_hyprland_machine.py`

**Interfaces :**
- Consomme : `require("modules.clavier").remplacer(touches, nouvelles)` (tâche 1).

- [ ] **Étape 1 : éprouver la liaison par symbole sous AZERTY** dans le banc imbriqué (Hyprland sous bwrap, sortie
  sans tête, `kb_layout = "fr"`), jamais sur la session de Nicolas : lier `SUPER + SHIFT + slash` à une commande qui
  écrit un fichier, envoyer `SUPER + SHIFT + :` (`wtype` ou `hyprctl dispatch sendshortcut`), constater si le
  fichier paraît. Consigner le résultat dans le compte rendu de la tâche.
- [ ] **Étape 2 : écrire l'essai.** `test_arrakis_core_aide_memoire` : charger la machine `arrakis-core` avec le
  faux `hl` ; la liaison de l'aide-mémoire est `SUPER + SHIFT + slash` si l'étape 1 a réussi, sinon
  `SUPER + SHIFT + code:60`, avec la description `"Session : Ces raccourcis"` ; `SUPER + slash` n'est plus liée.
  `caladan` garde `SUPER + slash`.
- [ ] **Étape 3 : constater l'échec**, puis ajouter à `arrakis-core.lua` l'appel
  `require("modules.clavier").remplacer("SUPER + slash", <touche retenue>)`, commenté (D159, décision de Nicolas).
- [ ] **Étape 4 : `python3 -m unittest tests.test_hyprland_machine tests.test_hyprland_clavier`** → tout passe.
- [ ] **Étape 5 : valider.**

### Tâche 3 : jetons et règle de calque

**Fichiers :**
- Modifier : `tokens.toml` (nouvelle section `[raccourcis]` près de `[panneau]` l.580 ; `glass.namespaces`
  l.350-353)
- Modifier : `dunei_theme/emitters/quickshell.py:305-316`
- Régénérer : `tests/golden/hue-*` (`make golden`)

**Interfaces :**
- Produit : `Theme.tokens.raccourcis` = `{ margeVerticale: 18, margeHorizontale: 22, ecartColonnes: 32, ligne: 26,
  colonnes: 4, capuchonHauteur: 20, capuchonLargeurMin: 22, capuchonMarge: 6, glyphe: 11 }` (noms en camelCase par
  `_camel_keys`, clés TOML en snake_case : `marge_verticale`…).
- Produit : namespace `dunei-raccourcis` dans `glass.namespaces`, donc une règle de calque dans
  `generated/hyprland-layers.lua`.

- [ ] **Étape 1 : écrire l'essai** dans le module de test des émetteurs existant (celui qui couvre `panneau`) :
  `coque-tokens.json` contient `raccourcis.ligne == 26` et `raccourcis.colonnes == 4` ; `hyprland-layers.lua`
  contient `dunei-raccourcis`.
- [ ] **Étape 2 : constater l'échec, ajouter la section et la clé d'émission**, `make tokens`, `make golden`.
- [ ] **Étape 3 : `make test`** limité aux modules d'émission et de golden touchés → tout passe.
- [ ] **Étape 4 : valider** (`tokens.toml`, l'émetteur, les goldens ; jamais `generated/` à la main).

### Tâche 4 : décodage des liaisons (`raccourcis.js`)

**Fichiers :**
- Créer : `coque/Raccourcis/raccourcis.js`
- Créer : `coque/Raccourcis/essai/logique/shell.qml` et le lien `essai/logique/raccourcis.js -> ../../raccourcis.js`
- Créer : `tests/donnees/hyprctl-binds-caladan.json` (capture réelle après la tâche 1 :
  `hyprctl binds -j > tests/donnees/hyprctl-binds-caladan.json`)
- Test : `tests/test_raccourcis.py` (classe `LogiqueTest`, patron de `tests/test_deconnexion.py:35-63`, décor
  `EssaiCoque`, `skipUnless` Wayland et `qs`)

**Interfaces :**
- Produit : `grouper(texteJson, disposition) -> [{ nom: string, lignes: [{ description: string, modificateurs:
  [string], touches: [string] }] }]`. `modificateurs` dans l'ordre Super, Ctrl, Alt, Shift (noms « Super »,
  « Ctrl », « Alt », « Shift ») ; `touches` est la liste des capuchons après les modificateurs (« C », « ← ↑ → ↓ »,
  « 1–4 », « Molette »…). `disposition` est la chaîne de `input:kb_layout` (« gb », « fr »).
- Produit : `colonnes(groupes, n) -> [[indexDeGroupe]]` : partition contiguë des groupes, dans leur ordre, en au plus
  `n` colonnes, qui minimise la hauteur de la plus haute (hauteur d'un groupe = 1 titre + nombre de lignes).

- [ ] **Étape 1 : écrire les essais qui échouent** (chaque essai appelle `grouper` ou `colonnes` par l'IPC de
  l'essai `logique`) :
  - `test_capture_reelle` : sur `hyprctl-binds-caladan.json`, gb → noms des groupes
    `["Fenêtre", "Déplacement", "Bureaux", "Applications", "Capture", "Session"]` ; la ligne « Focus » a
    `modificateurs == ["Super"]` et `touches == ["← ↑ → ↓"]` ; « Envoyer, sans suivre » a
    `["Super", "Shift"]` et `["1–4"]` ; « Bureau occupé voisin » a `["Molette"]` ; « Menu de déconnexion » a
    `["Échap"]` ; « Ces raccourcis » a `["/"]` ; « Zone » a `modificateurs == []` et `touches == ["Impr"]`.
  - `test_filtre` : une liaison sans description, une liaison de `submap` `verrou-initial` et une description sans
    « : » n'apparaissent pas.
  - `test_deux_points` : `"Session : Ouvrir : avancé"` → groupe « Session », description « Ouvrir : avancé ».
  - `test_json_vide` : `"[]"` → `[]` ; `test_json_illisible` : `"{"` → `[]`, sans exception.
  - `test_touche_inconnue` : `key = "XF86Calculator"` → touche « XF86Calculator » ; `key = ""`, `keycode = 94` →
    « code:94 ».
  - `test_pas_de_fusion_entre_modificateurs` : deux liaisons de même description, `modmask` 64 et 65 → deux lignes.
  - `test_azerty` : `keycode = 60`, `modmask = 65`, disposition « fr » → `["Super", "Shift"]` et `[":"]`.
  - `test_colonnes` : hauteurs `[8, 6, 6, 5, 4, 7]` en 4 colonnes → `[[0], [1], [2, 3], [4, 5]]` (plus haute colonne : 11).
- [ ] **Étape 2 : constater l'échec.** `python3 -m unittest tests.test_raccourcis`.
- [ ] **Étape 3 : écrire `raccourcis.js`.** Données en tête du fichier, extensibles : `MODIFICATEURS` (bit → nom,
  ordre d'affichage), `NOMS` (`Print` → « Impr », `Escape` → « Échap », `slash` → « / », `Tab` → « Tab »,
  `left/up/right/down` → « ← ↑ → ↓ » individuellement, `mouse:272` → « Clic », `mouse:273` → « Clic droit »,
  `mouse_up/mouse_down` → « Molette »), `CODES` (codes 10 à 19 → « 1 » à « 0 » pour toute disposition ; par
  disposition, `fr: { 60: ":" }`). Fusion des lignes de même (groupe, description, `modmask`) : quatre flèches → une
  touche « ← ↑ → ↓ » dans cet ordre ; chiffres consécutifs → « a–b » ; doublons de nom (deux « Molette ») → un seul ;
  sinon les touches côte à côte. Ordre : celui de première apparition dans le JSON.
- [ ] **Étape 4 : `python3 -m unittest tests.test_raccourcis`** → tout passe.
- [ ] **Étape 5 : valider.**

### Tâche 5 : l'encoche apprend le bord bas

**Fichiers :**
- Modifier : `coque/Presquile/encoche.js` (ajouter `tracerBas`, à côté de `tracerLateral` l.46)
- Modifier : `coque/Presquile/Encoche.qml` (`cote` accepte « bas » ; `laterale` remplacé par des tests sur `cote`
  l.43, l.56-57, l.67-68 ; ombre l.109)
- Test : `tests/test_presquile.py` (près de `tracerLateral`, l.1151)

**Interfaces :**
- Produit : `Encoche { cote: "bas" }` — évasement aux deux coins du bas, raccordés au bord bas ; `corps` posé en
  bas de l'item ; l'ombre déborde vers le haut (`Translate { y: -shadowOffsetY }` pour ce côté) pour rester visible.

- [ ] **Étape 1 : écrire l'essai** `test_trace_bas` : `tracerBas` est le miroir vertical de `tracer` (chaque point
  `(x, y)` de `tracer` pour la même largeur et la même hauteur devient `(x, h − y)`), sur les valeurs de
  `TRACE_LATERAL` transposées.
- [ ] **Étape 2 : constater l'échec, écrire `tracerBas` et le côté bas d'`Encoche`.**
- [ ] **Étape 3 : `python3 -m unittest tests.test_presquile`** → tout passe, côtés haut et droit inchangés.
- [ ] **Étape 4 : valider.**

### Tâche 6 : le capuchon

**Fichiers :**
- Créer : `coque/Raccourcis/Capuchon.qml`, `coque/Raccourcis/GlypheSuper.qml`, `coque/Raccourcis/qmldir`
- Test : `tests/test_raccourcis.py` (classe `CapuchonTest`, essai `coque/Raccourcis/essai/capuchon/`)

**Interfaces :**
- Produit : `Capuchon { texte: string }` ; `texte == "Super"` affiche `GlypheSuper` au lieu du texte. Taille
  implicite : hauteur `raccourcis.capuchonHauteur`, largeur au moins `raccourcis.capuchonLargeurMin`.
- Rendu : fond `Theme.color.controlRaised`, rayon `Theme.radius.small`, liseré du haut `Theme.material.edgeLight`,
  texte `Theme.color.textSecondary`, 12 px, `Theme.typo.weightMedium`. Le jour, contour d'un pixel et ombre des
  contrôles clairs (bible, chapitre 2). `GlypheSuper` : quatre `Rectangle` en `Theme.color.textEmphasis`, côté
  `(glyphe − 1) / 2`, jour de 1 px.

- [ ] **Étape 1 : écrire l'essai** `test_largeur_minimale` (« C » → largeur 22) et `test_super_glyphe` (« Super » →
  quatre rectangles, aucun texte visible).
- [ ] **Étape 2 : constater l'échec, écrire les deux composants.**
- [ ] **Étape 3 : `python3 -m unittest tests.test_raccourcis.CapuchonTest`** → tout passe.
- [ ] **Étape 4 : valider.**

### Tâche 7 : le module de l'aide-mémoire

**Fichiers :**
- Créer : `coque/Raccourcis/EtatRaccourcis.qml` (singleton), `FenetreRaccourcis.qml`, `CalqueRaccourcis.qml`,
  `FormeRaccourcis.qml`, `ContenuRaccourcis.qml` ; compléter `qmldir`
- Modifier : `coque/shell.qml` (import l.6-17, réveil du singleton l.87-89, `FenetreRaccourcis` près de
  `FenetrePanneau` l.111)
- Créer : `coque/Raccourcis/essai/fenetre/` (liens `Raccourcis`, `Presquile`, `Theme`, `Composants` selon les
  imports)
- Test : `tests/test_raccourcis.py` (classe `FenetreTest`)

**Interfaces :**
- Consomme : `grouper`, `colonnes` (tâche 4) ; `Encoche { cote: "bas" }` (tâche 5) ; `Capuchon` (tâche 6) ;
  `Theme.tokens.raccourcis` (tâche 3).
- Produit : `EtatRaccourcis` — `groupes` (sortie de `grouper`), `ouvert: bool`, `basculer()`, `fermer()`.
  `IpcHandler { target: "raccourcis" }` expose `basculer()`, `ouvrir()`, `fermer()`, et `etat()` qui rend
  `{ ouvert, groupes }` en JSON pour les essais. Lecture : `Process` + `StdioCollector` sur `hyprctl binds -j`
  et `hyprctl getoption input:kb_layout -j` (patron `coque/Lanceur/Sources.qml:190-203`), au démarrage et à chaque
  `Hyprland.rawEvent` de nom `configreloaded` (patron `coque/Composants/Scene.qml:150-153`). Un JSON illisible garde
  les groupes précédents.
- `FenetreRaccourcis` crée `CalqueRaccourcis` par `Qt.createComponent` (patron `FenetrePanneau.qml:68-77`), sur
  l'écran qui a le focus. `CalqueRaccourcis` : `PanelWindow` ancrée en bas, gauche et droite, couche `Overlay`,
  namespace `dunei-raccourcis`, `exclusiveZone: 0`, transparente, taille constante (hauteur du contenu le plus
  haut prévu + débord d'ombre) ; masque de saisie vide fermé, sur le corps ouvert ; `keyboardFocus` `Exclusive`
  ouvert, `None` fermé ; `HyprlandFocusGrab` actif ouvert, qui ferme à la levée.
- `FormeRaccourcis` : séquence de `FormePanneau` transposée au bord bas (phases « repos », « forme », « entree »,
  « sortie » ; seuils `presquile.entree` et `presquile.sortie` ; mouvement réduit) ; Échap émet `fermer()`.
- `ContenuRaccourcis` : en-tête « Raccourcis » (15 px, `weightMedium`, `textPrimary`) suivi de « Échap pour fermer »
  (12 px, `textTertiary`) ; colonnes de `colonnes(groupes, raccourcis.colonnes)` ; titre de groupe en capitales,
  12 px, `weightMedium`, `textTertiary`, espacement 0,06 em ; ligne de hauteur `raccourcis.ligne`, description en
  `textPrimary` à gauche, capuchons (modificateurs puis touches) à droite, écart 4.

- [ ] **Étape 1 : écrire les essais** (essai `fenetre`, `QT_QPA_PLATFORM=offscreen`, `hyprctl` remplacé par un faux
  binaire qui rend `tests/donnees/hyprctl-binds-caladan.json` ; tuer le groupe de processus en fin d'essai) :
  - `test_groupes_lus` : `etat()` rend six groupes après le démarrage.
  - `test_bascule_deux_fois` : `basculer()` → `ouvert` vrai ; `basculer()` → faux ; la phase revient à « repos ».
  - `test_relecture` : le faux binaire change de sortie, un événement `configreloaded` simulé → `groupes` suit.
  - `test_json_illisible_garde` : sortie `{` après une lecture valide → les groupes précédents restent.
- [ ] **Étape 2 : constater l'échec, écrire les cinq fichiers et le câblage de `shell.qml`.**
- [ ] **Étape 3 : `python3 -m unittest tests.test_raccourcis`** → tout passe.
- [ ] **Étape 4 : essai à l'écran.** `make install`, redémarrer la coque, ouvrir par `SUPER + /` sur un bureau
  de 1 à 4 ; capturer avec `grim` l'écran réel ; comparer à `raccourcis-v2.html` (variante B), nuit et jour ; vérifier
  la montée, la descente, Échap, le clic dehors, `SUPER + /` qui referme, le passage au-dessus d'une fenêtre en plein
  écran, l'ouverture pendant que le panneau des notifications est ouvert (il se ferme). Corriger les écarts avant de
  rendre.
- [ ] **Étape 5 : valider.**

### Tâche 8 : documentation et recette

**Fichiers :**
- Modifier : `docs/journal-decisions.md` (décisions nouvelles ; révision de D35), `docs/project_management/DuneI -
  Bible de Design.md` (annexe E : l'aide-mémoire ; composant capuchon), `DuneI — Carnet d'installation, lot 1.md`
  (section L2-28 et sa recette ; mettre à jour le paragraphe des touches réservées), `DuneI — Périmètre et backlog
  de la 1.0.md` (L2-28), `DuneI - Notes de Direction.md` (état d'avancement ; dernier paragraphe : la prochaine
  étape). Numéro de version en tête et ligne d'historique dans chacun.

- [ ] **Étape 1 : relire les numéros sur `origin/main`** (`git fetch` ; dernier Dxx du journal et versions des
  documents) avant d'en prendre : une autre session peut avoir pris les mêmes.
- [ ] **Étape 2 : rédiger.** Décisions à consigner : groupe obligatoire préfixé à la description et lecture en
  direct (approche 1) ; fusion par descriptions identiques ; encoche du bord bas en couche Overlay ; touche de
  l'AZERTY (Maj + « : », résultat de l'épreuve de la tâche 2) ; glyphe Super dessiné ; prise du clavier qui ferme
  les autres calques.
- [ ] **Étape 3 : suite complète.** `make check` puis `make test` → tout passe.
- [ ] **Étape 4 : valider**, pousser la branche, ouvrir la PR ; la recette à l'écran de Nicolas précède la fusion.
