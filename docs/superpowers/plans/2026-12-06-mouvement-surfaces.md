# L2-58 — Mouvement des surfaces surgissantes : plan d'exécution

> **Pour les agents :** sous-compétence requise : superpowers:subagent-driven-development ou
> superpowers:executing-plans, tâche par tâche. Les étapes se cochent (`- [ ]`).

**But :** le cadre d'un `Overlay` non hébergé (infobulle, contextuel) se déploie depuis son ancre et s'y replie, sans
jamais estomper son verre, et sa fenêtre n'est détruite qu'une fois le cadre refermé.

**Architecture :** la `PopupWindow` de `fenetreContextuel` garde sa taille finale ; trois `Ressort` animent le
rectangle où le composant `Cadre` dessine sa Surface et son ombre, le contenu restant en place derrière une découpe.
Une propriété `enSortie` de l'Overlay garde le chargeur actif pendant le repli. `forme.js` passe dans `Composants` et
reçoit une fonction pure `origine()`.

**Technologies :** QML sur Quickshell 0.3.2 (`PopupWindow`, `Region`, `LazyLoader`), `Ressort` (Theme), essais Python
`unittest` sur la coque d'essai du clavier (plateforme offscreen).

**Fiche :** `docs/superpowers/specs/2026-12-06-mouvement-surfaces-design.md` (version 1.0).

## Contraintes globales

- Le verre n'est jamais estompé en mouvement normal (D111) ; seul le mouvement réduit fond le cadre entier (D115).
- La fenêtre surgissante ne change jamais de taille pendant le mouvement (D132, D134).
- Transitions : `reveal` pour `famille: "infobulle"` et pour un contextuel avec `point` ; `overlay` pour un
  contextuel sans `point`. Sens `in` tant que l'overlay est ouvert, `out` pendant la sortie, le même pour les trois
  ressorts.
- Seuil de repos et de dessin : `Theme.motion.popover.rest_threshold_px` (0,5). Aucune valeur de mouvement dans le QML.
- La famille `attention` et les overlays hébergés ne changent pas de rendu ni de cycle de vie.
- Aucun changement de configuration de Hyprland.
- Chaque fonction est commentée (titre et rôle, entrées, sorties, erreurs, dépendances), en phrases complètes.
- En cours de tâche, seuls les modules de test touchés tournent ; la suite complète tourne une fois avant la PR.
- Commits signés `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`, ou le modèle du sous-agent qui écrit.

## Points de relecture

1. Overlay fermé avant que sa fenêtre ne soit construite (chargeur asynchrone) : `enSortie` ne doit jamais rester
   vrai, aucune fenêtre ne doit survivre. Essai : `test_fermeture_avant_construction` (tâche 2).
2. Ancre cachée pendant la sortie (le popover hôte se ferme) : la sortie s'achève aussitôt, la fenêtre est détruite,
   sans attendre un ressort qui ne tourne plus. Essai : `test_sortie_ancre_cachee` (tâche 2).
3. Overlay détruit pendant sa sortie (une infobulle meurt avec sa cible) : aucune erreur au journal. Essai :
   `test_overlay_detruit_en_sortie` (tâche 2).
4. Réouverture pendant la sortie : même fenêtre, même contenu, ressorts repartis de leur position, prise du clavier
   rétablie. Essai : `test_reouverture_pendant_sortie` (tâche 2).
5. Préférence de mouvement réduit basculée pendant une sortie : la sortie s'achève quand même. Essai :
   `test_sortie_reduite` (tâche 2), qui bascule la préférence en vol.

---

### Tâche 1 : `forme.js` dans `Composants`, et l'origine du cadre

**Fichiers :**
- Déplacer : `coque/Barre/forme.js` → `coque/Composants/forme.js` (`git mv`), import `ancrage.js` local.
- Modifier : `coque/Barre/CadrePopovers.qml` (import `"../Composants/forme.js"`), `coque/Barre/essai/shell.qml`
  (import `"Composants/forme.js"`).
- Modifier : `coque/Composants/essai/clavier/shell.qml` (import et fonction IPC `origine`).
- Essais : `tests/test_coque_composants.py` (classe `CoqueClavierTest`).

**Interfaces :**
- Produit : `Forme.origine(bulle: bool, serre: bool, gaucheCadre: real, ancreL: real, pointX: real|null,
  largeur: real) -> {gauche: real, droite: real}`, dans le repère du cadre (0 = bord gauche du cadre ouvert).
  Règles (fiche § 6.1) : avec `pointX` non nul, segment de largeur nulle en `pointX − gaucheCadre` si `serre`, en 0
  sinon ; sous une ancre, `[−gaucheCadre, −gaucheCadre + ancreL]` si `serre`, `[(largeur − ancreL) / 2, (largeur +
  ancreL) / 2]` pour une bulle non serrée, `[0, ancreL]` pour un contextuel non serré ; dans tous les cas, chaque
  bord est ramené dans `[0, largeur]`.

- [ ] **Étape 1 : écrire l'essai qui échoue.** `test_origine_du_cadre` appelle l'IPC `origine` (arguments en texte,
  `pointX` vide pour null) et vérifie : contextuel serré, ancre à 40 px du bord gauche du cadre (`gaucheCadre = −40`),
  `ancreL = 30`, `largeur = 200` → `40 70` ; bulle non serrée, `ancreL = 30`, `largeur = 120` → `45 75` ; contextuel
  non serré, `ancreL = 300`, `largeur = 200` → `0 200` ; point serré, `gaucheCadre = −10`, `pointX = 25` → `35 35` ;
  point non serré → `0 0` ; ancre plus à gauche que le cadre (`gaucheCadre = 15`, `ancreL = 30`) → `0 15`.
- [ ] **Étape 2 :** `python -m pytest tests/test_coque_composants.py -k origine_du_cadre` échoue (fonction IPC
  absente).
- [ ] **Étape 3 :** déplacer `forme.js`, corriger les trois imports, écrire `origine()` avec son commentaire, et la
  fonction IPC `origine(bulle, serre, gaucheCadre, ancreL, pointX, largeur)` qui journalise
  « essai : origine <gauche> <droite> ».
- [ ] **Étape 4 :** l'essai passe, ainsi que `python -m pytest tests/test_barre.py -k "cibles or trajet or contenu_permis or
  rayon or passage"` (les fonctions déplacées restent servies par la coque d'essai de la barre).
- [ ] **Étape 5 :** commit « Composants : forme.js rejoint la bibliothèque et calcule l'origine du cadre (L2-58) ».

### Tâche 2 : le cadre se déploie dans la fenêtre surgissante

**Fichiers :**
- Modifier : `coque/Composants/Overlay.qml` (composant `Cadre`, `fenetreContextuel`, `onOuvertChanged`, chargeur,
  en-tête).
- Modifier : `coque/Composants/essai/clavier/shell.qml` (Overlay d'essai et fonctions IPC ci-dessous).
- Essais : `tests/test_coque_composants.py` (classe `CoqueClavierTest`).

**Interfaces :**
- Consomme : `Forme.origine`, `Forme.rayon` (tâche 1) ; `Ressort` (`transition`, `cible`, `sens`, `seuil`,
  `nature`, `value`, `moving`).
- Produit :
  - `Cadre.forme: var` — `null` (défaut, rendu actuel inchangé) ou `Qt.rect(x, y, l, h)` dans le repère du cadre ;
    la Surface et l'ombre suivent ce rectangle, le contenu reste centré dans le cadre entier et n'est vu qu'à travers
    une découpe à ce rectangle ; rayon `Forme.rayon(rayon, l, h)` ; rien n'est dessiné sous le seuil de hauteur.
  - `Overlay.enSortie: bool`, en lecture pour les appelants : vrai de `ouvert = false` jusqu'à la destruction de la
    fenêtre ; le chargeur est actif tant que `(ouvert || enSortie) && !heberge`.
  - Sur la fenêtre (`chargeur.item`) : `forme` (le rectangle animé courant, `{gauche, droite, hauteur}`), et le masque
    `Region { item: overlay.ouvert ? <surface du cadre> : null }`, vide pendant la sortie.
  - IPC d'essai : `forme(nom)` → « essai : forme <nom> <gauche> <droite> <hauteur> <largeur cadre> <hauteur cadre>
    <enSortie> <ouvert> <transition> », « absent » sans fenêtre ; `basculer(nom)` ; `rouvrirEnSortie(nom)` (ferme puis rouvre dans
    le même appel) ; `cacherAncre(nom, cache)` ; `contenus(nom)` → nombre d'instanciations du contenu ;
    `overlayJetable()` et `detruireJetable()` ; `naissance(nom)` → la forme relevée à la construction de la fenêtre.

- [ ] **Étape 1 : écrire les essais qui échouent** (attentes sur condition, jamais de pause fixe) :
  - `test_cadre_se_deploie` : pour `contextuel` et `bulle`, `naissance` vaut l'origine attendue à hauteur 0 ; au repos,
    `forme` vaut `0 <l> <h>` du cadre ; au moins une lecture intermédiaire a `0 < hauteur < h` ; la transition
    lue par `forme` est `overlay` pour `contextuel` et `reveal` pour `bulle`.
  - `test_fermeture_differee` : après `basculer`, la première lecture donne `ouvert false`, `enSortie true` et une
    fenêtre présente ; le masque est vide ; puis la fenêtre disparaît et `enSortie` repasse à `false`.
  - `test_reouverture_pendant_sortie` : `rouvrirEnSortie` ne change pas `contenus`, et `forme` rejoint le cadre
    ouvert sans repasser par la hauteur 0.
  - `test_sortie_reduite` (`mouvement.json` réduit) : `naissance` vaut déjà le cadre entier ; la fermeture s'achève ;
    une seconde fermeture, avec la préférence basculée en vol par l'IPC du Theme d'essai, s'achève aussi.
  - `test_fermeture_avant_construction` : ouvrir puis fermer dans le même appel ; aucune fenêtre ne subsiste, et
    `enSortie` est faux.
  - `test_sortie_ancre_cachee` : fermer puis cacher l'ancre ; la fenêtre disparaît sans attendre le repos.
  - `test_overlay_detruit_en_sortie` : un Overlay jetable ouvert, fermé puis détruit en sortie ; aucune ligne de
    `ERREURS` ni « Overlay.qml » au journal.
- [ ] **Étape 2 :** `python -m pytest tests/test_coque_composants.py -k "deploie or differee or pendant_sortie or
  sortie_reduite or avant_construction or ancre_cachee or detruit_en_sortie"` échoue.
- [ ] **Étape 3 : implémenter.** `Cadre` reçoit `forme` ; `fenetreContextuel` porte `deploye` (faux à la
  construction, vrai au tour suivant, pour que les ressorts naissent sur l'origine puis visent le cadre ouvert),
  trois `Ressort` (gauche, droite, hauteur ; transition selon la famille ; sens selon `ouvert`), un `Ressort`
  `presence` (nature « fondu », transition `reveal`) pour l'opacité en mouvement réduit seulement, et une propriété
  `fini` (`!overlay.ouvert` et aucun ressort en mouvement, `presence` compté en mouvement réduit seulement, ou ancre
  invisible) qui remet `overlay.enSortie` à faux. `onOuvertChanged` pose `enSortie` à vrai à la fermeture d'un
  contextuel ou d'une infobulle non hébergés dont la fenêtre existe, et à faux à l'ouverture. Mettre à jour l'en-tête
  de l'Overlay (rôle, entrées, sorties) et la ligne « Liste ouverte à la souris » si elle change.
- [ ] **Étape 4 :** les essais de l'étape 2 passent, ainsi que tout `CoqueClavierTest`.
- [ ] **Étape 5 :** commit « Overlay : le cadre des surfaces surgissantes se déploie depuis l'ancre (L2-58) ».

### Tâche 3 : appelants et essais qui supposaient une destruction immédiate

**Fichiers :**
- Modifier au besoin : `coque/Composants/Deroulant.qml`, `coque/Composants/Infobulle.qml` (en-têtes : `liste` et
  `bulle` reviennent à leur état fermé à la fin de la sortie).
- Essais : `tests/test_coque_composants.py`, `tests/test_reseau.py`, `tests/test_bluetooth.py`,
  `tests/test_presquile.py`, `tests/test_zone_etat.py`.

**Interfaces :**
- Consomme : `Overlay.enSortie` (tâche 2).

- [ ] **Étape 1 :** lancer `python -m pytest tests/test_coque_composants.py tests/test_reseau.py
  tests/test_bluetooth.py tests/test_presquile.py tests/test_zone_etat.py` et relever chaque échec lié à une fenêtre
  d'overlay encore présente après `ouvert = false`.
- [ ] **Étape 2 :** pour chacun, attendre la fin de la sortie (condition sur `enSortie` ou sur l'absence de fenêtre)
  au lieu de la supposer immédiate ; ne changer un comportement de composant que si l'essai révèle un défaut réel.
- [ ] **Étape 3 :** les cinq modules passent.
- [ ] **Étape 4 :** commit « Essais : les surfaces surgissantes se ferment au repos de leur cadre (L2-58) ».

### Tâche 4 : preuve au banc, documents, suite complète et PR

**Fichiers :**
- Modifier : `docs/project_management/DuneI - Bible de Design.md` (annexe E, lignes menu contextuel, liste
  déroulante et infobulle : le cadre se déploie depuis l'ancre, D111, D352 ; historique),
  `docs/journal-decisions.md` (D352 : cadre des surfaces surgissantes et destruction au repos, mesure comprise ;
  D353 : `forme.js` dans `Composants` ; numéros relus sur `origin/main` avant d'écrire),
  `docs/project_management/DuneI — Périmètre et backlog de la 1.0.md` (L2-58 fait, L2-06 renvoie à L2-58 ;
  historique), `docs/project_management/DuneI - Notes de Direction.md` (paragraphe d'avancement, prochaine étape),
  `docs/project_management/DuneI — Carnet d'installation, lot 1.md` (banc du flou des surfaces surgissantes : Hyprland
  imbriqué à configuration minimale, sortie sans tête, fond rayé, film `grim`, mesure de netteté).

- [ ] **Étape 1 : film au banc imbriqué** (procédure de la fiche § 2, banc du verre de la branche) : ouverture et
  fermeture de l'infobulle ; vérifier qu'aucune image ne dépasse la borne de mélange (netteté ≤ c × 34,5 + (1 − c) ×
  102, c tiré de la luminance) et relever le film dans le journal (D352). Fermer le banc par PID.
- [ ] **Étape 2 :** écrire les documents ci-dessus, versions et historiques à jour.
- [ ] **Étape 3 :** `make check` et la suite complète `make test` passent ; relever tout échec sans rapport avec la
  branche.
- [ ] **Étape 4 :** relecture finale de la branche par un sous-agent (fiche, plan, diff), corrections.
- [ ] **Étape 5 :** commit des documents, push, PR « L2-58 : le cadre des surfaces surgissantes se déploie depuis
  l'ancre ».
- [ ] **Étape 6 : recette à l'écran de Nicolas** : bulle « Rechercher les réseaux » et « Rechercher les appareils »,
  en jour et en nuit ; les deux boutons de la proposition de teinte ; la liste déroulante sur la planche. Puis
  fusion par `gh pr merge <n> --merge` et procédure après fusion du carnet (D32).

## Historique des versions

| Version | Date | Changement |
|---|---|---|
| 1.0 | 2026-12-06 | Première écriture. |
