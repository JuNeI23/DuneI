# Navigation à deux écrans (L2-101) — plan d'exécution

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** le bureau demandé vient sur l'écran sous le pointeur, échangé avec l'autre écran s'il y était affiché ; capot fermé, l'écran externe reprend le bureau de l'écran interne.

**Architecture:** l'option native `on_current_monitor` de `hl.dsp.focus` partout où un bureau est demandé (raccourcis et presqu'île) ; le module du couvercle retient le bureau actif de l'écran interne avant de le désactiver et le donne à l'écran restant.

**Tech Stack:** Hyprland 0.57 (configuration Lua, `hl.dsp.focus`, `hl.dispatch`, `hl.get_monitors`), Quickshell (QML, `bureaux.js`), essais Python `unittest` (Lua exécuté avec un faux `hl`).

**Spec:** `docs/superpowers/specs/2026-12-18-navigation-deux-ecrans-design.md`

## Global Constraints

- Une seule expression construit la commande de bureau dans la coque : `commandeBureau(id)` de `bureaux.js`.
- `SUPER + Maj + n` (`envoyer`) et les bureaux spéciaux ne changent pas.
- Chaque fonction touchée garde son commentaire complet (titre, rôle, entrées, sorties, erreurs, dépendances).
- Essais ciblés pendant le travail, suite complète (`make test`) une fois avant la PR.

## Review Focus

- Un seul écran branché : `on_current_monitor` ne doit rien changer au comportement actuel.
- `SUPER` + molette (`e+1`, `e-1`) : le pas relatif reste calculé sur l'écran courant.
- Capot fermé sans écran externe : aucun focus émis, la veille reste à logind.
- Capot fermé quand l'écran interne n'a pas de bureau actif lisible (`active_workspace` nul) : aucun focus émis.
- Réouverture : le rechargement rend ses bureaux à l'écran interne ; relevé sur le banc (tâche 3).

---

### Task 1: Le bureau vient sur l'écran courant

**Files:**
- Modify: `config/hypr/modules/clavier.lua:44` (action `bureau`)
- Modify: `coque/Presquile/bureaux.js:40-45` (`commandeBureau` et son commentaire)
- Test: `tests/test_presquile.py:238` (`FOCUS3`), essai de `clavier.lua` dans `tests/test_raccourcis.py` s'il fige l'action

**Interfaces:**
- Produces: `commandeBureau(id) -> "hl.dsp.focus({ workspace = <id>, on_current_monitor = true })"`

- [ ] **Step 1:** dans `tests/test_presquile.py`, `FOCUS3 = "hl.dsp.focus({ workspace = 3, on_current_monitor = true })"` ; dans l'essai des actions de `clavier.lua` (le chercher dans `tests/test_raccourcis.py`), affirmer que l'action `bureau` produit `hl.dsp.focus` avec `on_current_monitor = true`. Si aucun essai ne fige l'action, en ajouter un avec le faux `hl` du fichier.
- [ ] **Step 2:** `python3 -m unittest tests.test_presquile tests.test_raccourcis` : échec attendu sur ces assertions.
- [ ] **Step 3:** ajouter `on_current_monitor = true` dans les deux fichiers ; le commentaire dit que le bureau vient sur l'écran courant et s'échange avec l'autre écran s'il y est affiché.
- [ ] **Step 4:** relancer les deux modules : OK.
- [ ] **Step 5:** commit « Bureaux : le bureau demandé vient sur l'écran sous le pointeur (L2-101) ».

### Task 2: Capot fermé, l'écran externe reprend le bureau

**Files:**
- Modify: `config/hypr/modules/couvercle.lua` (`M.evaluer`)
- Test: `tests/test_hyprland_couvercle.py`

**Interfaces:**
- Consumes: `hl.get_monitors()` rend des objets `{ name, active_workspace = { id } | nil }` ; `hl.dispatch(hl.dsp.focus({ monitor = <nom> }))` puis `hl.dispatch(hl.dsp.focus({ workspace = <id>, on_current_monitor = true }))`.

- [ ] **Step 1:** étendre le faux `hl` : `MONITORS` accepte `{ name, ws }` en plus d'un nom seul, `get_monitors` rend `active_workspace = ws and { id = ws } or nil`, `dsp.focus` rend sa table, `dispatch` imprime `focus monitor=<m>` ou `focus workspace=<id> courant=<bool>`. Essais : `test_close_with_external_carries_workspace` (eDP-1 au bureau 2, HDMI-A-1 au 4 : après `evaluer(true)`, lignes `monitor eDP-1 true`, `focus monitor=HDMI-A-1`, `focus workspace=2 courant=true`, dans cet ordre) ; `test_close_without_external` et `test_second_close_does_nothing` affirment en plus qu'aucun `focus` n'est émis ; `test_close_without_active_workspace` (bureau interne nul : aucun `focus`).
- [ ] **Step 2:** `python3 -m unittest tests.test_hyprland_couvercle` : échec attendu.
- [ ] **Step 3:** dans `M.evaluer`, sur la branche fermée, lire le bureau actif de l'écran interne et le premier autre écran pendant le parcours, puis, après `hl.monitor({... disabled = true})` et seulement si l'interne était actif et son bureau connu, émettre les deux `hl.dispatch`. Mettre à jour le commentaire de `M.evaluer` (dépendances : `hl.dispatch`, `hl.dsp.focus`).
- [ ] **Step 4:** relancer : OK.
- [ ] **Step 5:** commit « Couvercle : l'écran externe reprend le bureau de l'écran interne (L2-101) ».

### Task 3: Banc, recette et documentation

- [ ] **Step 1:** Hyprland imbriqué (carnet, « banc imbriqué »), deux sorties sans tête A et B, une fenêtre sur le bureau de A ; désactiver A comme le couvercle puis l'émulation du `dispatch`, et noter ce que montre B ; réactiver A par rechargement et noter les bureaux de chaque écran. Si un écran reste dans un état absurde (bureau vide alors que le sien existe), le dire à Nicolas avant toute correction.
- [ ] **Step 2:** `make check` et `make test` : OK.
- [ ] **Step 3:** recette avec Nicolas, TERRA branché : `SUPER + 1` depuis le TERRA (échange), clic et molette sur la presqu'île du TERRA, `SUPER` + molette, capot fermé puis rouvert.
- [ ] **Step 4:** documentation : journal (décision : échange natif, recopie écartée et pourquoi), carnet (section des écrans, ligne 1379 : capot fermé et navigation), backlog (L2-101 fait ; L3-10 avancé au lot 2 sous un nouveau numéro, L3-10 marqué avancé), notes de direction (prochaine étape : agencement des écrans), versions et historiques.
- [ ] **Step 5:** commit, push, PR.
