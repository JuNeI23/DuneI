# Transition jour/nuit en vague — plan d'exécution (L2-86)

> **Pour les agents :** sous-compétence requise : superpowers:executing-plans (exécution directe, voir la mémoire
> « Mode d'exécution »). Les étapes se cochent (`- [ ]`).

**But :** à l'appui sur la bascule jour/nuit, figer l'écran, basculer le thème dessous, attendre la fin des
rechargements, puis révéler le nouveau thème par une onde à crête lumineuse partie du glyphe de la barre.

**Architecture :** un module de coque `coque/Vague/` : une bibliothèque de calcul pure (`vague.js`), un singleton
d'état (`EtatVague.qml`) qui mène les phases et parle au service de thème, une fenêtre de calque Overlay par écran
(`FenetreVague.qml`, `CalqueVague.qml`) qui porte le `ScreencopyView` figé et le `ShaderEffect` de `vague.frag`. Les
valeurs vivent dans une table `[vague]` de `motion.toml`. Le service de thème ne change pas : `applique.json` sert de
signal de fin.

**Techniques :** Quickshell 0.3 (`PanelWindow`, `ScreencopyView`, `IpcHandler`, `FileView`, `Process`), Qt 6
`ShaderEffect` (`.qsb` par `/usr/lib/qt6/bin/qsb`), Python 3 (`generate_motion.py`, `dunei_motion/`), unittest.

**Fiche :** `docs/superpowers/specs/2026-12-18-vague-jour-nuit-design.md` (version 0.2). Lire les deux.

## Contraintes globales

- Onde : 1 000 ms, `cubic-bezier(.54, 0, .34, .99)` ; crête `exp(-(w/28)²)` ; déplacement 14 px vers l'origine au
  sommet ; passage adouci sur ±18 px ; frange `0,40 × crête` à `accentStandalone` du thème d'arrivée. Pixels de la
  maquette = pixels réels de l'écran (1920 × 1200 capturés) : multiplier les valeurs logiques par l'échelle de l'écran
  n'est pas voulu ; les uniformes reçoivent des pixels réels, `valeur × devicePixelRatio / 1,25` n'est pas à faire non
  plus. Les valeurs du jeton sont en pixels réels, le shader travaille en pixels réels (`sourceSize` de la capture).
- Marge de redessin 150 ms (provisoire, fixée par la mesure de la tâche 7), plafond d'attente 2 000 ms.
- Mouvement réduit : fondu de `rules.reduced_fade_ms` (100 ms) de l'image figée, sans onde.
- Couleurs : uniquement les jetons (`Theme.brut.themes[famille][moment].color.accentStandalone`).
- Calque : namespace `dunei-vague`, couche Overlay, taille constante, posé en permanence, `no_anim`.
- Aucune animation linéaire ; une courbe à durée fixe n'est permise que dans `[vague]`, rattachée à `spectacle`.
- `generated/` ne s'édite jamais à la main (D77) : `make motion`, `make shaders`.
- Commentaires d'en-tête de chaque fonction et composant : titre et rôle, entrées, sorties, erreurs, dépendances, en
  phrases complètes.
- Essais visibles sur les bureaux 1 à 4 seulement ; tests ciblés en cours de feature, suite complète une fois avant la PR.

## Points de vigilance

1. **Thème déjà au moment visé** (« Thème nuit » du lanceur en pleine nuit) : rien ne se fige, rien ne bascule
   (tâche 3, `cibleDe`).
2. **Signal absent** (teinte interdite, service arrêté, second tour qui écrit une teinte) : la vague part au plafond,
   l'écart est noté (tâche 4, `test_plafond`).
3. **Appuis répétés** : ignorés pendant le gel et l'attente ; pendant l'onde, interruption par un nouveau gel
   (tâche 4, `test_appui_pendant_attente_ignore`, `test_interruption`).
4. **Écran en plein écran vrai** : pas de calque sur cet écran, la bascule se fait quand même (tâche 5,
   `test_plein_ecran_ecarte`).
5. **Capture d'écran pendant la vague** : `dunei-capture` termine la vague avant de geler (tâche 6).

---

### Tâche 1 : jetons de la vague et règle de courbe

**Fichiers :**
- Modifier : `motion.toml` (nouvelle table `[vague]` après `[transitions.navigate]`)
- Modifier : `dunei_motion/checks.py` (`SECTIONS`, schéma `VAGUE_KEYS`, boucle de `errors`, contrôle de courbe)
- Modifier : `dunei_motion/model.py` (`resolve`), `dunei_motion/emitters/json_.py` (`out`)
- Test : `tests/test_motion_checks.py`, `tests/test_motion_generate.py`

**Interfaces :**
- Produit : `Theme.motion.vague` = `{"transition": "spectacle", "duree_ms": 1000, "courbe": [0.54, 0, 0.34, 0.99],
  "marge_ms": 150, "plafond_ms": 2000, "crete_px": 28, "deplacement_px": 14, "adoucissement_px": 18,
  "frange": 0.40}`.

- [ ] **Étape 1 : tests en échec** dans `test_motion_checks.py` :
  - `test_vague_complete` : `errors(raw())` est vide et `raw()["vague"]["duree_ms"] == 1000`.
  - `test_vague_cle_manquante` : `r = raw(); del r["vague"]["plafond_ms"]; self.check(r, "vague", "plafond_ms")`.
  - `test_vague_courbe_lineaire` : `r["vague"]["courbe"] = [0.25, 0.25, 0.75, 0.75]` → `self.check(r, "vague", "linéaire")`.
  - `test_vague_courbe_hors_bornes` : `[1.2, 0, 0.3, 1]` → `self.check(r, "vague", "courbe")` (x1, x2 dans [0, 1]).
  - `test_vague_hors_spectacle` : `r["vague"]["transition"] = "state"` → `self.check(r, "vague", "spectacle")`.
  - Dans `test_motion_generate.py` : `motion.json` émis contient `vague` identique à la table.
- [ ] **Étape 2 :** `python -m pytest tests/test_motion_checks.py tests/test_motion_generate.py -q` → échecs attendus.
- [ ] **Étape 3 : implémenter.** Table `[vague]` commentée (origine des valeurs : maquette `vague-v1.html` validée le
  18 décembre 2026). Courbe linéaire = `x1 == y1 and x2 == y2`. Message d'erreur en français, comme les autres.
- [ ] **Étape 4 :** mêmes tests → succès ; `make motion` régénère `generated/motion.json` et `motion.lua`.
- [ ] **Étape 5 : valider** `motion.toml dunei_motion/ generated/motion.* tests/` — « Mouvement : jetons de la vague
  et courbe réservée à spectacle (L2-86) ».

### Tâche 2 : shader de l'onde et chaîne `make shaders`

**Fichiers :**
- Créer : `coque/Vague/vague.frag`
- Modifier : `Makefile:41-44` (boucle sur les `.frag` connus : `coque/Theme/materiau.frag coque/Vague/vague.frag`,
  chacun avec son `.qsb` et son `.sha256` dans `generated/`), `deploy.py:127-129` (entrée
  `("vague.frag.qsb", None, "shaders")`)
- Créer par la chaîne : `generated/vague.frag.qsb`, `generated/vague.frag.sha256`
- Test : `tests/test_shader.py`, test de `deploy.py` existant qui énumère `COQUE`

**Interfaces :**
- Produit : uniformes du shader (bloc `qt_` standard plus) `float progres` (0 à 1, déjà adoucie), `vec2 origine`
  (pixels réels), `vec2 taille` (pixels réels), `float rayonFinal`, `float crete`, `float deplacement`,
  `float adoucissement`, `float frange`, `vec4 accent` ; un seul échantillonneur, `sampler2D fige` (l'image figée).
  Le calque est au-dessus de l'écran réel : l'écran révélé n'est pas une texture et ne peut pas être déformé. Derrière
  le front, l'alpha tombe à zéro et l'écran réel paraît, net ; la crête déforme l'image figée seule, et la frange
  s'ajoute des deux côtés du front (alpha porté par la frange). Ce rendu, différent de la maquette v1, est celui de
  la maquette v2 validée par Nicolas.
- [ ] **Étape 1 : tests en échec** : `test_empreinte_a_jour` étendu à `vague.frag` ; `test_reflexion_vague`
  (`qsb --dump`) liste les uniformes ci-dessus et l'échantillonneur `fige` ; le test de déploiement attend
  `vague.frag.qsb`.
- [ ] **Étape 2 :** `python -m pytest tests/test_shader.py -q` → échec.
- [ ] **Étape 3 : écrire `vague.frag`** (GLSL 440, comme `materiau.frag`), sur le modèle de la forme « rendu réel »
  de `.superpowers/preview/vague-v2.html` : `w = distance(p, origine) − progres × rayonFinal` ;
  `c = exp(−(w/crete)²)` ; `q = p − normalize(p − origine) × c × deplacement` ;
  `a = smoothstep(−adoucissement, adoucissement, w)` ; sortie prémultipliée :
  `rgb = fige(q).rgb × a + accent.rgb × c × frange`, `alpha = max(a, c × frange)`.
- [ ] **Étape 4 :** `make shaders` puis tests → succès.
- [ ] **Étape 5 : valider** — « Vague : shader de l'onde et compilation de plusieurs shaders (L2-86) ».

### Tâche 3 : bibliothèque de calcul `vague.js`

**Fichiers :**
- Créer : `coque/Vague/vague.js` (`.pragma library`)
- Créer : `coque/Vague/essai/logique/shell.qml`, lien `coque/Vague/essai/logique/vague.js → ../../vague.js`
- Test : `tests/test_vague.py`, classe `LogiqueTest(EssaiCoque, unittest.TestCase)`

**Interfaces :**
- Produit :
  - `cibleDe(momentCourant: string, demande: string) -> string` : `"jour"`, `"nuit"` ou `""` (rien à faire) ;
    `demande` vaut `jour`, `nuit` ou `bascule` ; toute autre valeur donne `""`.
  - `rayonFinal(ox, oy, largeur, hauteur, crete) -> number` : distance au coin le plus lointain plus `2 × crete`.
  - `adoucir(x, courbe) -> number` : la Bézier cubique `courbe = [x1, y1, x2, y2]` évaluée en `x` ∈ [0, 1] (inversion
    de x par dichotomie, 30 pas, comme la maquette) ; `adoucir(0) = 0`, `adoucir(1) = 1`.
  - `signalAtteint(texteApplique: string, moment: string) -> bool` : vrai si le JSON se lit et que `theme.moment ==
    moment` ; faux sur un JSON illisible.
- [ ] **Étape 1 : tests en échec** (IPC `essai` qui appelle chaque fonction et rend du JSON) :
  `test_cible` (`("nuit","bascule")→"jour"`, `("nuit","nuit")→""`, `("jour","x")→""`),
  `test_rayon` (`(1778, 17, 1920, 1200, 28)` → `hypot(1778, 1183) + 56` à 0,01 près),
  `test_adoucir` (bornes 0 et 1 ; `adoucir(0.5, [0.54,0,0.34,0.99])` égal à la valeur Python de référence calculée
  dans le test à 1e-4 ; monotone sur 20 points),
  `test_signal` (`{"theme":{"moment":"nuit"}}` vrai pour `nuit`, faux pour `jour`, faux pour `"{"`).
- [ ] **Étape 2 :** `python -m pytest tests/test_vague.py -q -k Logique` → échec.
- [ ] **Étape 3 :** implémenter les quatre fonctions.
- [ ] **Étape 4 :** tests → succès.
- [ ] **Étape 5 : valider** — « Vague : calculs de la cible, du rayon, de la courbe et du signal (L2-86) ».

### Tâche 4 : état de la vague `EtatVague.qml`

**Fichiers :**
- Créer : `coque/Vague/EtatVague.qml` (`pragma Singleton`), `coque/Vague/qmldir`
- Créer : `coque/Vague/essai/etat/shell.qml` (liens `Vague`, `Theme`), faux `dunei-theme` dans
  `tests/outils/faux-dunei-theme` qui écrit `theme.json` et, après un délai lu dans l'environnement, `applique.json`
- Test : `tests/test_vague.py`, classe `EtatTest`

**Interfaces :**
- Consomme : `vague.js` (tâche 3), `Theme.moment`, `Theme.motion.vague`, `Theme.mouvementReduit`.
- Produit :
  - `phase: string` : `"repos"`, `"gel"`, `"attente"`, `"onde"`.
  - `progres: real` (0 à 1, déjà adouci), `reduit: bool` (figé au départ, comme `MouvementFige`), `cible: string`.
  - `origines: var` (nom d'écran → `{x, y}` en pixels de l'écran) ; `poserOrigine(ecran: string, x: real, y: real)`.
  - `demander(demande: string)` ; `imagePrete(ecran: string)` (appelée par chaque calque à `hasContent`) ;
    `terminer()` (fin immédiate) ; `ecransAttendus: var` (noms des écrans qui gèlent, posé par `FenetreVague`).
  - `property var commande: ["dunei-theme"]` (remplaçable par l'essai).
  - IPC `vague` : `jour(): void`, `nuit(): void`, `bascule(): void`, `terminer(): void`, `etat(): string` (JSON
    `{phase, cible, progres}`).
- Phases : `demander` → `cibleDe` vide : rien ; sinon `gel` (si `ecransAttendus` est vide, passer directement à la
  bascule) → toutes les images prêtes : `Process` `commande + [cible]`, phase `attente`, minuterie `plafond_ms` →
  `FileView` de `$DUNEI_ETAT_DIR` ou `$XDG_STATE_HOME/dunei` (`~/.local/state/dunei` par défaut) `/applique.json`,
  `signalAtteint` → minuterie `marge_ms` → `onde` : `progres` de 0 à 1 en `duree_ms` par `NumberAnimation` sur une
  progression linéaire `x`, `progres = adoucir(x)` ; mouvement réduit : `progres` saute à 1 et les calques font le
  fondu de `reduced_fade_ms` → `repos`. Plafond atteint : `console.warn` puis `onde`.
- [ ] **Étape 1 : tests en échec** (faux `dunei-theme`, groupe de processus tué à la fin : mémoire « Faux binaires
  orphelins ») :
  - `test_meme_moment` : en nuit, `nuit()` → `etat().phase == "repos"`, faux binaire jamais appelé.
  - `test_deroule` : `bascule()` avec `ecransAttendus = []` → `attente`, puis `onde` après le signal à 300 ms, puis
    `repos` ; le journal du faux binaire montre `jour`.
  - `test_plafond` : faux binaire sans `applique.json` → `onde` atteinte entre 2,0 et 2,4 s ; avertissement au journal.
  - `test_appui_pendant_attente_ignore` : deux `bascule()` à 50 ms → un seul appel du faux binaire.
  - `test_interruption` : `bascule()` pendant `onde` → phase `gel` puis cible inverse.
  - `test_reduit` : `mouvement.json` réduit → `progres` saute à 1, `reduit` vrai.
  - `test_terminer` : `terminer()` en `onde` → `repos` aussitôt.
- [ ] **Étape 2 :** `python -m pytest tests/test_vague.py -q -k Etat` → échec.
- [ ] **Étape 3 :** implémenter `EtatVague.qml`.
- [ ] **Étape 4 :** tests → succès.
- [ ] **Étape 5 : valider** — « Vague : état, phases, attente du signal et IPC (L2-86) ».

### Tâche 5 : calque par écran et règle de Hyprland

**Fichiers :**
- Créer : `coque/Vague/FenetreVague.qml` (modèle : `coque/Capture/FenetreCapture.qml`), `coque/Vague/CalqueVague.qml`
  (modèle : `coque/Capture/CalqueCapture.qml:30-119`)
- Modifier : `coque/shell.qml` (`import "Vague"` et `FenetreVague {}` près de `FenetreCapture {}`, l.147)
- Modifier : `config/hypr/modules/regles.lua` (règle `dunei-vague` : `no_anim = true`, sans flou, comme
  `dunei-verrou` l.29), `tests/test_hyprland_entry.py:77-79` (`MODULES` : `layer:dunei-vague`)
- Créer : `coque/Vague/essai/fenetre/shell.qml` (liens `Vague`, `Theme`, `Composants`, `Fenetres`)
- Test : `tests/test_vague.py`, classe `FenetreTest` (`skipUnless` Wayland et `qs`)

**Interfaces :**
- Consomme : `EtatVague` (tâche 4), `vague.frag.qsb` (tâche 2) par `Theme.fichier("vague.frag.qsb")`, état des
  fenêtres de L2-42 (`coque/Fenetres/EtatFenetres.qml`, `pleinEcran === 2` sur le bureau affiché de l'écran).
- Comportement de `CalqueVague` :
  - `PanelWindow` aux quatre bords, `exclusionMode: ExclusionMode.Ignore`, `color: "transparent"`, Overlay,
    namespace `dunei-vague`.
  - `gele` vrai de `gel` à la fin de `onde` ; deux `Loader` de `ScreencopyView` (`live: false`,
    `paintCursor: false`) qui alternent, pour qu'une interruption gèle l'écran courant, onde comprise, sans retirer
    l'image affichée avant l'arrivée de la nouvelle ; rien n'est montré avant `hasContent`, puis
    `EtatVague.imagePrete(nom)`.
  - Saisie : `mask` couvre tout l'écran pendant `gel`, `attente` et `onde`, moins le rectangle du glyphe jour/nuit
    (origine ± demi-taille de `ElementBarre`) ; vide au repos. Clavier : `Exclusive` pendant ces phases, `None` sinon ;
    Échap appelle `EtatVague.terminer()`, les autres touches sont absorbées.
  - `ShaderEffect` : uniformes de la tâche 2 ; `accent` = `Theme.brut.themes[Theme.famille][EtatVague.cible].color
    .accentStandalone` ; en mouvement réduit, pas de shader, opacité de l'image de 1 à 0 en `reduced_fade_ms`.
  - Écran en plein écran vrai : le calque ne gèle pas et ne figure pas dans `EtatVague.ecransAttendus`.
- [ ] **Étape 1 : tests en échec** (essai sur l'écran réel, bureau 1 à 4, faux `dunei-theme`) :
  - `test_gel_avant_bascule` : à l'appel du faux binaire, `imagePrete` a été reçu pour chaque écran.
  - `test_masque` : pendant `attente`, la région de saisie couvre l'écran sauf le glyphe ; au `repos`, vide (lecture
    par l'IPC d'essai).
  - `test_plein_ecran_ecarte` : `ecransAttendus` sans l'écran quand l'état des fenêtres simule un plein écran vrai.
  - `test_hyprland_entry` : `MODULES` à jour.
- [ ] **Étape 2 :** tests → échec.
- [ ] **Étape 3 :** implémenter.
- [ ] **Étape 4 :** tests → succès ; `make check`.
- [ ] **Étape 5 : valider** — « Vague : calque figé par écran, onde et règle de Hyprland (L2-86) ».

### Tâche 6 : branchements (barre, lanceur, capture)

**Fichiers :**
- Modifier : `coque/Barre/JourNuit.qml` (retirer le `Process` ; `onClicked: EtatVague.demander("bascule")` ; poser
  son origine par `EtatVague.poserOrigine(screen.name, c.x, c.y)` où `c = cadreIcone.mapToItem(null, w/2, h/2)`, à
  la construction et à chaque changement de géométrie), liens `essai/` de `Vague` partout où `Barre` est chargé
  (mémoire « Module de coque neuf »)
- Modifier : `coque/Lanceur/commandes.json` (`theme-jour` : `"ipc": ["vague", "jour"], "commande": null` ; idem nuit)
- Modifier : `config/bin/dunei-capture` (avant `coque`, `timeout 1 qs -c dunei ipc call vague terminer` sans échec
  bloquant, comme `eteindre_halo` l.86)
- Test : tests du lanceur qui lisent `commandes.json`, `tests/test_capture.py` (script), tests de la barre existants

**Interfaces :** consomme l'IPC `vague` et `EtatVague` (tâche 4).

- [ ] **Étape 1 : tests en échec** : `commandes.json` porte `["vague","jour"]` et `["vague","nuit"]` sans
  `commande` ; `dunei-capture` appelle `vague terminer` avant `capture` (faux `qs`) ; la barre construit sans erreur
  avec `EtatVague`.
- [ ] **Étape 2 :** tests → échec.
- [ ] **Étape 3 :** implémenter.
- [ ] **Étape 4 :** tests → succès.
- [ ] **Étape 5 : valider** — « Vague : la barre, le lanceur et la capture passent par la vague (L2-86) ».

### Tâche 7 : mesures, recette et documentation

**Fichiers :** `motion.toml` (marge mesurée), bible (chapitre 6 : `spectacle` et la courbe à durée fixe ; chapitre
2 : le passage jour/nuit), `docs/journal-decisions.md` (numéros relus sur `origin/main`), backlog L2-86, carnet,
notes de direction, fiche (version 0.3 si l'exécution l'a modifiée).

- [ ] **Étape 1 : marge.** `make install`, redémarrer la coque ; dix bascules ; relever l'écart entre l'écriture
  d'`applique.json` et le dernier redessin de kitty, d'une application GTK4 et de Dolphin (`grim` en rafale, ou
  `wayland-debug`). Fixer `marge_ms` au maximum relevé plus une image, `make motion`.
- [ ] **Étape 2 : coût.** Processeur et carte graphique de `qs` au repos (calque posé) et pendant l'onde (`pidstat`,
  `intel_gpu_top` ou `radeontop` selon la machine) ; si le repos coûte, passer à la création à la demande.
- [ ] **Étape 3 : capture de l'écran réel** pendant l'onde, comparée à la maquette (mémoire « Maquette contre
  écran »).
- [ ] **Étape 4 : suite complète** (`df` sur `/run/user` avant), `make check`, `make golden`.
- [ ] **Étape 5 : documentation**, puis recette à l'écran par Nicolas.
- [ ] **Étape 6 : PR**, fusion après validation (`gh pr merge <n> --merge`), procédure après fusion du carnet.
