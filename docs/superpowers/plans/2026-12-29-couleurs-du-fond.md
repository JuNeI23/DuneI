# Couleurs du fond d'écran : plan de réalisation

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** régler l'accent, l'intensité et les gris de chaque fond d'écran depuis la page « Apparence ».

**Architecture:** un réglage à trois valeurs (`Reglage`) remplace la teinte seule, du modèle jusqu'à `theme.json`. Le service le range par fond et écrit
le nuancier que la coque affiche ; la coque ne calcule aucune couleur.

**Tech Stack:** Python 3 (unittest), bash et jq, QML (Quickshell).

**Spec:** `docs/superpowers/specs/2026-12-29-couleurs-du-fond-design.md`

## Global Constraints

- Intensités : sourde 0,45, douce 0,72, vive 1,0 ; elles n'agissent que sur l'accent. Défauts : `vive`, gris qui suivent l'accent.
- Teintes : multiples de 5, de 0 à 355. Les dix de la rangée : 20, 50, 80, 120, 155, 195, 235, 270, 305, 345.
- Au réglage par défaut, aucune couleur produite ne change : `generated/` ne bouge que par les clés ajoutées.
- Aucune couleur en dur ni calculée en QML. Aucun essai n'écrit dans les vrais réglages de JuneI.
- Chaque fonction est commentée (rôle, entrées, sorties, erreurs, dépendances).

## Review Focus

1. Fond nouveau alors que le réglage en vigueur est particulier : « Adopter » remet vive et gris assortis, « Garder » conserve les trois (tâche 3).
2. Anciennes entrées de `teintes.json`, à la teinte seule : lues sans perte (tâche 3).
3. `theme.json` écrit à la main avec une intensité inconnue ou un gris de 37° : rien n'est appliqué, le journal le dit (tâche 3).
4. Clics rapides sur plusieurs pastilles : le dernier l'emporte et la pastille ne revient pas en arrière (tâche 5).
5. Image supprimée ou illisible : pas de pastille du fond, le reste de la rangée fonctionne (tâches 3 et 5).

### Task 1: modèle, planchers et toutes les teintes

**Files:** Create `dunei_theme/reglage.py`, `tests/test_reglage.py` ; Modify `dunei_theme/model.py`, `teintes.py`, `emitters/quickshell.py`, `syntaxe.py`, `code.py`, `tokens.toml`, `Makefile` ; Test `tests/test_teintes.py`.

**Produces:**
- `Reglage(teinte: int, intensite: str = "vive", gris: int | None = None)`, NamedTuple ; `depuis(brut: dict, data: dict) -> Reglage` (ValueError si une valeur est inconnue) ; `Reglage.dict() -> dict`, sans les valeurs par défaut.
- `model.resolve(data, teinte=None, intensite="vive", gris=None)` ; le modèle gagne `hue_gris`.
- `teintes.toutes(data) -> list[int]` ; `teintes.fautes(data) -> list[str]`, une ligne par combinaison fautive ; `valides`, `recaler` et leur cache supprimés.

- [ ] Essais vus en échec : `test_defaut_inchange` (les couleurs de `resolve(d, 55)` et de `resolve(d, 55, "vive", 55)` sont égales), `test_gris_separes` (`resolve(d, 20, gris=250)` : rôles de 250, accent de 20), `test_intensite_accent_seul` (`sourde` ne change ni rôles ni `categorical`), `test_depuis_refuse` (37°, « forte », booléen), `test_toutes_72`, `test_aucune_faute` (`fautes(data) == []`), `test_faute_signalee` (plancher `knob-accent` relevé à 73 : liste non vide).
- [ ] `[intensites]` remplace `chroma_scale` dans `tokens.toml` ; planchers abaissés au plus haut entier que tiennent toutes les combinaisons.
- [ ] `fautes` mesure chaque paire de couleurs une seule fois ; `make check` l'appelle à la place de la liste des interdites. Durée visée : quelques secondes.
- [ ] Toute couleur calculée depuis `model["hue"]` hors de `resolve` est rattachée à l'accent ou aux gris.
- [ ] `make test T="reglage teintes golden quickshell_emitter editeur code emetteurs_l226"` au vert ; commit.

### Task 2: commande `dunei-theme`

**Files:** Modify `config/bin/dunei-theme` ; Test `tests/test_dunei_theme.py`.

**Produces:** `dunei-theme intensite <nom>`, `gris <degrés|accent>`, `configuration <teinte> <intensité> <gris|accent>` ; `coque-tokens.json` porte `intensites`, la liste des noms.

- [ ] Essais vus en échec : chaque forme écrit sa clé et garde les autres ; `gris accent` et `intensite vive` retirent la clé ; `configuration` n'écrit qu'une fois ; nom ou degré invalide : code 2, fichier inchangé ; `jour` garde les trois réglages.
- [ ] Implémentation, en-tête et usage à jour ; essais au vert ; commit.

### Task 3: service et mémoire par fond

**Files:** Modify `dunei_theme/appliquer/{fond,etat,sorties,__main__}.py`, `coque/Presquile/AnnonceurTeinte.qml` ; Test `tests/test_appliquer_{fond,service,sorties}.py`, le module d'essai de la presqu'île.

**Consumes:** `Reglage`, `depuis`. **Produces:** `decider(cle, image, reglage, reglage_theme, …)` rend `Decision.reglage_a_ecrire: Reglage | None` ; une entrée de `teintes.json` vaut `{teinte, intensite?, gris?, chemin, extraite?}` ; `applique.json` porte `extraite: int | null` ; `calculer(data, famille, moment, reglage, xdg, emplacement)`.

- [ ] Essais vus en échec : aller et retour entre deux fonds, trois réglages rendus ; ancienne entrée lue comme `vive` et gris suivant l'accent ; `extraite` ajoutée au retour d'un fond ancien ; image illisible : `extraite` nulle ; valeurs invalides : rien d'appliqué, erreur au journal ; « Garder » après un réglage particulier.
- [ ] Implémentation ; `teintes-permises.json` supprimé au passage s'il existe ; la proposition est adoptée par `configuration <teinte> vive accent`, gardée par les trois valeurs en vigueur.
- [ ] Essais au vert ; commit.

### Task 4: nuancier et thèmes de KWrite

**Files:** Modify `dunei_theme/emitters/{quickshell,syntaxe}.py`, `appliquer/sorties.py`, `deploy.py`, `coque/Theme/Theme.qml` ; Test `tests/test_quickshell_emitter.py`, `test_editeur.py`, `test_appliquer_sorties.py`, `test_coque_theme.py`.

**Produces:** `coque-tokens.json` : `nuancier.accent[moment][intensite]` et `nuancier.gris`, listes de 72 `#rrggbb` rangées par teinte ; `Theme.nuancier`, `Theme.reglage {teinte, intensite, gris}`, `Theme.teinteExtraite` ; `syntaxe.particuliers(data, reglages) -> dict[str, str]`.

- [ ] Essais vus en échec : longueurs et valeurs du nuancier égales à celles de `resolve` ; `gris` égal à l'accent sourd de la nuit ; un thème KWrite par réglage particulier retenu et par couple, les inutiles retirés ; `make install` ne retire pas ceux du service.
- [ ] Implémentation ; `make golden` ; essais au vert ; commit.

### Task 5: page « Apparence »

**Files:** Create `coque/Apparence/Nuancier.qml` ; Modify `PageApparence.qml`, `EtatApparence.qml`, `coque/Parametres` (index de recherche), `tokens.toml` (cotes) ; Test le module d'essai de la page.

**Consumes:** `Theme.nuancier`, `Theme.reglage`, `Theme.teinteExtraite`, commandes de la tâche 2. **Produces:** `Nuancier { couleurs; valeur; origine; glypheOrigine; signal choisi(var valeur) }`.

- [ ] Essais vus en échec : un clic lance la bonne commande ; clics rapides, le dernier l'emporte ; teinte hors des dix portée par le chevron ; gris repliés avec la nuit thématisée ; sans teinte extraite, pas de pastille d'origine ; flèches, Entrée et tabulation ; ancres de recherche « accent », « intensite », « gris ».
- [ ] Implémentation avec Ligne, Onglets (segmenté), GroupeClavier, Depliable et les ressorts existants ; cotes en jetons d'après la maquette.
- [ ] Captures réelles, nuit thématisée, nuit et jour, comparées à la maquette ; essais au vert ; commit.

### Task 6: preuve, documents et fusion

- [ ] Session réelle : accent, intensité et gris changés, passage à un autre fond et retour, KWrite ouvert, délai mesuré.
- [ ] Notes de direction (parti pris n° 2), bible (chapitre 2, panneau de thème), journal (D263 et D269 révisées), backlog (L4-08, L4-11), carnet.
- [ ] `make check` ; relecture finale de la branche ; recette de JuneI ; PR, fusion, procédure après fusion.
