# Ombre de la fenêtre active — plan d'exécution (L2-35)

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal :** montrer la fenêtre qui reçoit le clavier par une ombre marquée, les autres fenêtres, tuiles comprises,
gardant une ombre légère (variante B validée à l'écran le 13 décembre 2026).

**Architecture :** une seule configuration générée depuis les jetons. L'ombre globale de Hyprland gagne une couleur
inactive (`decoration.shadow.color_inactive`) ; la règle `couche-1-sans-ombre` disparaît parce que
`elevation.e1.shadow` devient vrai ; le passage d'une couleur à l'autre suit `fadeShadow`, déjà au ressort `state`.

**Tech Stack :** Python (`dunei_theme`), Lua généré pour Hyprland 0.57, `unittest`.

**Spec :** `docs/superpowers/specs/2026-12-13-fenetre-active-design.md`

## Global Constraints

- Fenêtre active : portée 16, décalage vertical 4, puissance 2, noir `shadow_color` à `shade_opacity` (0,36), inchangés.
- Fenêtres inactives : même ombre, noir à `inactive_opacity = 0.08`, soit `rgba(00000014)`.
- `inactive_opacity` est un nombre (un booléen est refusé), compris entre 0 et `surface_material.shade_opacity` inclus.
- `generated/` ne s'édite jamais à la main : `make tokens`, puis `make golden` pour les références.
- Tests ciblés pendant la feature (`make test T="hyprland quickshell_emitter hyprland_modules hyprland_entry golden"`),
  la suite complète une fois par `make check` avant la PR.
- Le journal, les plans et les fiches des features passées gardent l'ancien nom `floating_shadow` : ce sont des archives.

## Review Focus

- Le plein écran (état interne 2) reste sans ombre ni coin : `plein-ecran-nu` doit survivre à la disparition de
  `couche-1-sans-ombre` et rester la dernière règle d'apparence (test `test_rules_follow_e1_shadow`, déjà présent).
- Une opacité inactive supérieure à l'active inverserait le repère : refusée à la génération (Task 1, Step 1).
- Un `inactive_opacity` écrit `true` ou en chaîne : refusé, comme les entiers de l'ombre (Task 1, Step 1).
- La coque lit la portée et le décalage sous le nouveau nom : `material.shadowBlur` et `shadowOffsetY` inchangés
  (`test_quickshell_emitter`, Task 1).
- Une flottante inactive garde une ombre visible : vérifié à la recette (Task 2).

---

### Task 1 : jetons et émetteurs

**Files :**
- Modify : `tokens.toml` (`[window.floating_shadow]` vers `[window.shadow]`, `[elevation.e1]`)
- Modify : `dunei_theme/emitters/hyprland.py` (`_validate`, `emit`, docstrings)
- Modify : `dunei_theme/emitters/quickshell.py:238-239`
- Test : `tests/test_hyprland.py`, `tests/test_quickshell_emitter.py:213-214`, `tests/test_hyprland_modules.py:73`,
  `tests/test_hyprland_entry.py:76`, `tests/golden/hue-*/hyprland-{tokens,rules}.lua`

**Interfaces :**
- Produces : `raw["window"]["shadow"]` avec `range`, `offset_y`, `render_power`, `inactive_opacity` ; ligne
  `color_inactive = "rgba(rrggbbaa)"` sous `decoration.shadow` de `hyprland-tokens.lua`.

- [ ] **Step 1 : écrire les tests qui échouent** (`tests/test_hyprland.py`)
  - Partout, `raw["window"]["floating_shadow"]` devient `raw["window"]["shadow"]`, y compris dans `bad()` et dans la
    source altérée de `setUp`, qui gagne `inactive_opacity=0.2`.
  - `expected()` gagne `"color_inactive": f'"rgba({r:02x}{g:02x}{b:02x}{round(s["inactive_opacity"] * 255):02x})"'`.
  - `test_shadow_rejects_inactive_above_active` : `inactive_opacity=0.5` (au-dessus de 0,36) et `-0.1` lèvent
    `ValueError` dont le message contient `inactive_opacity`.
  - `test_rejects_non_integers` gagne le cas `("inactive_opacity", True)`.
  - `RulesTest` : la source réelle n'émet plus `couche-1-sans-ombre` ; `test_rules_values` vérifie son absence et la
    ligne exacte de `plein-ecran-nu` ; `test_rules_order` et `test_rules_load_as_list` passent par
    `self.rules(e1_shadow=False)` pour garder la preuve d'ordre, et ce dernier attend
    `["couche-1-sans-ombre", "plein-ecran-nu"]`.
- [ ] **Step 2 : lancer et constater l'échec** — `make test T="hyprland"` : `KeyError: 'shadow'`.
- [ ] **Step 3 : jetons.** Dans `tokens.toml`, renommer la section en `[window.shadow]` (commentaire : toutes les
  fenêtres, une seule géométrie dans Hyprland, la couleur seule distingue l'active, D30 et D374) ; ajouter
  `inactive_opacity = 0.08`. `[elevation.e1]` : `shadow = true`, commentaire « ombre de la fenêtre active, légère
  ailleurs (D374) ».
- [ ] **Step 4 : émetteurs.** `_validate` lit `raw["window"]["shadow"]`, nomme les jetons `window.shadow.*` dans ses
  messages, et refuse `inactive_opacity` s'il n'est pas un `int` ou un `float` hors booléen, ou hors de
  `0 ≤ x ≤ shade_opacity`. `emit` écrit, après `color`, la ligne `color_inactive` avec `_rgba(shadow_color,
  inactive_opacity)` ; le commentaire « Ombre globale de la couche 2… » devient « Ombre de toutes les fenêtres :
  marquée sur l'active, légère ailleurs ; le passage suit fadeShadow ». La docstring d'`emit_rules` reste juste
  (la règle n'existe que si E1 n'a pas d'ombre) ; celle de `_validate` gagne la nouvelle erreur.
  `quickshell.py` lit `raw["window"]["shadow"]`.
- [ ] **Step 5 : régénérer.** `make tokens && make golden` ; `generated/hyprland-tokens.lua` porte
  `color_inactive = "rgba(00000014)"` ; `generated/hyprland-rules.lua` ne porte plus que `plein-ecran-nu`.
- [ ] **Step 6 : tests de modules.** Retirer `"rule\tcouche-1-sans-ombre"` de l'attente de
  `test_regles_generated_layers_then_behaviour` et `rule:couche-1-sans-ombre,` de `MODULES` dans
  `test_hyprland_entry.py` ; renommer la clé dans `test_quickshell_emitter.py:213-214`.
- [ ] **Step 7 : lancer les tests ciblés** — `make test T="hyprland quickshell_emitter hyprland_modules hyprland_entry golden"` : tout passe.
- [ ] **Step 8 : commit** — `Thème : ombre légère des fenêtres inactives, la tuile active ombrée (L2-35)`, avec les
  fichiers de `generated/` et `tests/golden/` régénérés.

### Task 2 : recette sur la session

**Files :** aucun.

- [ ] **Step 1 : installer.** `make install`, puis `hyprctl reload` ; l'essai à chaud du 13 décembre (règle
  `essai-ombre-tuiles`) disparaît avec le rechargement.
- [ ] **Step 2 : relever.** `hyprctl getoption decoration:shadow:color_inactive` donne `14000000` ;
  `decoration:shadow:color` donne `5c000000` ; une tuile rend `no_shadow` faux par `hyprctl getprop` ; une fenêtre en
  plein écran (`SUPER + F` sur un bureau de 1 à 4 libre) rend `no_shadow` vrai et `rounding` 0.
- [ ] **Step 3 : faire valider à Nicolas**, à l'écran : deux tuiles, le passage animé au changement de fenêtre, une
  flottante inactive qui garde une ombre légère, le plein écran nu.

### Task 3 : documentation

**Files :** bible, journal, backlog, carnet, notes de direction (`docs/project_management/`, `docs/journal-decisions.md`).

- [ ] **Step 1 : journal D374** (vérifier d'abord sur `origin/main` que D374 est libre) : variante B et ses valeurs,
  approches écartées, clôture sans code du flou des tuiles translucides, saut du débord, limite sur fond sombre,
  renommage de la section ; *Touché* complet.
- [ ] **Step 2 : bible.** Ch. 7 : le modificateur `inactive` n'est plus le seul repère ; ch. 8 : couches 1 et 2 ;
  annexe des points ouverts : les deux lignes fermées ; annexe E : `window.shadow` et `inactive_opacity` ; version et
  historique.
- [ ] **Step 3 : backlog** (L2-35 fait, D374), **carnet** (le nom de section dans les procédures en vigueur, la
  vérification de la Task 2), **notes de direction** (paragraphe d'avancement, prochaine étape à choisir par
  Nicolas) ; versions et historiques.
- [ ] **Step 4 : `make check`**, puis commit `Docs : ombre de la fenêtre active (L2-35, D374)`, push, PR.
