# Thème de Code - OSS : plan de réalisation

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Code - OSS aux couleurs de DuneI, à chaud.

**Architecture:** un émetteur pur, une destination de `make install` qui pose l'extension, et le démon qui réécrit ses deux thèmes.

**Tech Stack:** Python, format d'extension de VS Code (`contributes.themes`), unittest.

**Spec:** `docs/superpowers/specs/2026-12-29-theme-code-design.md`

## Global Constraints

- Aucune couleur écrite en dur : tout vient du modèle. Aucun réglage de JuneI remplacé. Aucun essai ne touche le vrai Code.

## Review Focus

1. Code absent : ni action, ni erreur, ni attente du démon (tâches 2 et 3).
2. Famille sans jour (`thematisee`) : le jour vient de la première famille qui l'offre (tâche 1).
3. Teinte changée la nuit, puis passage au jour : les fichiers sont redatés après la bascule (tâche 3).
4. `settings.json` commenté, vide, ou dont une clé est déjà choisie : complété sans rien remplacer (tâche 2).
5. Pose de l'extension en échec : une note, et l'installation continue (tâche 2).

### Task 1: émetteur
- [ ] `tests/test_code.py` : `test_themes`, `test_contraste`, `test_cles_connues`, `test_famille_sans_jour`, `test_paquet`, vus en échec.
- [ ] `dunei_theme/emitters/code.py` : `emit(model, nom) -> str`, `jeu(data, famille, teinte) -> dict[str, str]`, `paquet(themes) -> bytes`.

### Task 2: pose
- [ ] Essais de `plan_code`, de `_cle_code` à trois clés et de l'échec non bloquant, vus en échec.
- [ ] `deploy.py` : destination `code`, avant `theme` ; action `extension-code`, note `code-echec`.

### Task 3: démon
- [ ] Essais de `calculer` avec et sans extension, et de la redatation après bascule, vus en échec.
- [ ] `Chemins.code`, cible `code` de `calculer`, `appliquer/code.py` : `redater(themes, dormir)`.

### Task 4: preuve et documents
- [ ] Code réel sur profil jetable : capture jour et nuit, teinte changée à chaud, bascule.
- [ ] Bible, carnet, backlog, journal, notes de direction ; relecture finale ; recette ; PR.
