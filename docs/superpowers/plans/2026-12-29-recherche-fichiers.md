# Recherche de fichiers : plan de réalisation

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** retrouver un fichier ou un dossier par un bout de son nom, dans le lanceur.

**Architecture:** `dunei-fichiers` parcourt le dossier personnel à l'ouverture du lanceur et rend deux blocs de texte, du plus récent au plus
ancien : les noms, puis les chemins. `fichiers.js` cherche dans le premier bloc d'une traite, sans découper les noms, et `Sources.qml` en fait des
résultats de genre « fichier ».

**Tech Stack:** sh, find, sort, awk ; QML et JavaScript de Quickshell ; unittest.

**Spec:** `docs/superpowers/specs/2026-12-29-recherche-fichiers-design.md`

## Global Constraints

- Trois lettres au moins, cinq résultats au plus, toujours après les autres genres, dont ils ne changent ni l'ordre ni le tri.
- Rien d'écrit sur le disque, ni dans le relevé d'usage. Aucun paquet ajouté.
- Moins de 8 ms par frappe sur 40 000 noms.

## Review Focus

1. Nom à espaces, accents décomposés, chevrons, apostrophe ou tiret initial : trouvé, affiché tel quel, ouvert (tâches 1 et 2).
2. Nom à saut de ligne : écarté sans décaler les autres (tâche 1).
3. Dossier illisible, ou commande absente : le reste du lanceur marche (tâches 1 et 2).
4. Liste arrivée après la frappe : elle s'ajoute sans déplacer la sélection (tâche 2).
5. Lanceur fermé pendant le parcours : la liste n'est pas gardée en mémoire (tâche 2).

### Task 1: le parcours et la recherche

**Files:** Create `config/bin/dunei-fichiers`, `coque/Lanceur/fichiers.js`, `tests/test_dunei_fichiers.py` ; Test `tests/test_lanceur.py` (LogiqueTest).

**Interfaces — Produces:** `dunei-fichiers [racine]` rend `nom/rang` par ligne, une ligne vide, puis `type/chemin relatif` par ligne (type de `find`) ;
`lire(texte) -> {noms, lignes}` ; `chercher(liste, saisie, n) -> [{chemin, type, pertinence}]` ; `icone(chemin, type) -> string`.

- [ ] Essais du parcours sur un dossier factice : ordre par date, exclusions, `PKGBUILD`, lien non suivi, noms de Review Focus ; échec, code, succès
- [ ] Essais de la recherche : début de nom, puis début de mot, puis milieu ; plusieurs mots ; accents ; chiffre qui ne vise pas le rang ; mesure
- [ ] Commit

### Task 2: le lanceur

**Files:** Modify `coque/Lanceur/{Sources,Lanceur}.qml`, `lanceur.js` ; Test `tests/test_lanceur.py` (LogiqueTest, SourcesTest).

- [ ] Essais : genre rangé en dernier, `filtrer` et relevé d'usage indifférents aux fichiers, actions « Ouvrir » et « Ouvrir le dossier », calcul
  sans fichier, commande absente ; échec, code, succès
- [ ] `make install`, capture de l'écran réel, commit

### Task 3: recette, documents et fusion

- [ ] Recette de JuneI, documents (D448), `make check`, relecture finale, PR, fusion
