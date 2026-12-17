# Avis « mises à jour prêtes » — plan d'exécution (L2-38)

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal :** montrer dans la barre, au bon moment, que des mises à jour sont prêtes, et ouvrir `dunei-maj` d'un clic dans
un terminal flottant centré.

**Architecture :** le préchargement réparé tient une base `checkupdates` durable ; un script d'état, lancé après chaque
préchargement et chaque transaction pacman, écrit `/var/lib/dunei/maj.json` ; la coque le surveille par `FileView`,
applique la règle d'apparition et montre le glyphe `package` à pastille avant la cloche.

**Tech Stack :** bash, systemd 262, alpm-hooks, NetworkManager (`nm-online`), Quickshell 0.3.2 (QML), Hyprland 0.57 (Lua),
kitty 0.51, générateurs Python de `dunei_theme`.

**Spec :** `docs/superpowers/specs/2026-12-17-avis-mises-a-jour-design.md`

## Contraintes globales

- Fichier d'état : `/var/lib/dunei/maj.json`, 0644, écrit par renommage ; base durable : `/var/lib/dunei/checkup-db`.
- Le script d'état n'appelle jamais `checkupdates` ; il est appelé par `/usr/bin/bash` (posé en 0644 par `deploy.py`).
- `derniere` = date de la dernière mise à jour complète réussie (`starting full system upgrade` suivie de
  `[ALPM] transaction completed` avant le `-Syu` suivant), ISO 8601 avec fuseau, ou `null`.
- Jetons `[maj]` : `delai_jours = 4` ; `sensibles = ["linux", "linux-lts", "linux-zen", "linux-hardened",
  "linux-firmware*", "amd-ucode", "intel-ucode", "glibc", "systemd"]` ; `terminal = [860, 540]`.
- Visible ⇔ `nombre > 0 && (sensibles.length > 0 || maintenant − derniere ≥ delai_jours)` ; `derniere` nulle = ancienne.
- Glyphe Phosphor `package` (bold), pastille de la cloche sans boule, avant la cloche ; aucun popover.
- Clic : fenêtre de classe `dunei-maj` présente → `hl.dsp.focus` par adresse (saut sur son bureau) ; sinon
  `uwsm app -- kitty -1 --class dunei-maj -e dunei-maj --attendre`.
- Règle de fenêtre : flottante, centrée, 860 × 540, entrée `slide bottom`, sortie commune (comme Paramètres, D172, D173).
- Commentaires d'en-tête complets (rôle, entrées, sorties, erreurs, dépendances) sur chaque fichier et fonction.
- En cours de feature, seuls les modules de test touchés ; la suite complète une fois avant la PR.

## Points de vigilance de la relecture

1. Fichier `maj.json` absent, vide ou illisible (avant tout préchargement) → aucun avis, aucune erreur au journal.
2. Base durable absente (premier démarrage) → liste vide, script en code 0.
3. Un `-Syu` refusé ou échoué → `derniere` inchangée (testé tâche 1).
4. La machine en veille plusieurs jours → la règle se réévalue au réveil (minuterie d'une heure plus réévaluation à la
   lecture du fichier) : testé tâche 5 par une horloge injectée.
5. Nombre ≥ 100 → pastille « 99+ » (testé tâche 6).

---

### Tâche 1 : script d'état `dunei-maj-etat`

**Files :**
- Create : `systeme/usr/local/lib/dunei/dunei-maj-etat`
- Test : `tests/test_dunei_maj_etat.py`

**Interfaces :**
- Produit : `bash dunei-maj-etat` ; préfixe `$DUNEI_SYSROOT` (tests seulement) devant `/var/lib/dunei` et
  `/var/log/pacman.log` ; écrit `{"paquets": [str], "derniere": str|null}` (lignes de `pacman -Qu`, format
  `nom ancienne -> nouvelle`).

- [ ] **Étape 1 : tests qui échouent**, sur le modèle de `tests/test_dunei_maj.py` (faux `pacman` dans le `PATH`,
  sortie `$FAKE_QU`, code `$FAKE_PACMAN`) :
  - `test_liste` : `FAKE_QU="linux 6.18.2-1 -> 6.18.3-1\nglibc 2.41-1 -> 2.41-2\n"` → `paquets` de deux entrées.
  - `test_ignores_retires` : une ligne finissant par `[ignoré]` est absente du JSON.
  - `test_rien` : pacman sort en 1, sortie vide → `paquets == []`, code 0.
  - `test_base_absente` : pas de `var/lib/dunei/checkup-db` → `paquets == []`, pacman non appelé.
  - `test_derniere_reussie` : journal avec un `-Syu` réussi le 2026-12-10T18:24:00+0100 puis un `-Syu` sans
    `transaction completed` le 2026-12-12 → `derniere == "2026-12-10T18:24:00+01:00"`.
  - `test_derniere_absente` : journal absent ou sans `-Syu` réussi → `derniere is None`.
  - `test_ecriture` : mode 0644, aucun fichier temporaire restant dans le dossier, JSON valide.
  - `test_marque` : ligne 2 contient « Posé par DuneI ».
- [ ] **Étape 2 :** `python3 -m unittest tests.test_dunei_maj_etat -v` → FAIL (script absent).
- [ ] **Étape 3 : écrire le script.** `pacman -Qu --dbpath "$RACINE/var/lib/dunei/checkup-db"`, filtre `grep -v '\[.*\]'` ;
  lecture du journal en une passe `awk` (mémoriser la date d'un `starting full system upgrade`, la valider au
  `transaction completed` suivant) ; JSON par `python3 -c` ou `jq` (`jq` absent du socle : préférer python3) ;
  `mkdir -p`, `mktemp` dans le dossier, `chmod 644`, `mv`.
- [ ] **Étape 4 :** les tests passent.
- [ ] **Étape 5 : commit** « Mises à jour : script d'état de l'avis (L2-38) ».

### Tâche 2 : préchargement réparé et règle pacman

**Files :**
- Modify : `systeme/etc/systemd/system/dunei-precharge.service`
- Create : `systeme/etc/pacman.d/hooks/dunei-maj-etat.hook`
- Test : `tests/test_systeme_maj.py`, `tests/test_deploy.py` (le plan système pose `usr/local/lib/dunei/dunei-maj-etat`)

**Interfaces :** consomme le script de la tâche 1 (`/usr/bin/bash /usr/local/lib/dunei/dunei-maj-etat`).

- [ ] **Étape 1 : tests qui échouent** dans `test_systeme_maj.py` :
  - `test_attente_reseau` : `ExecStartPre=/usr/bin/nm-online -q -t 120`.
  - `test_relances` : `Restart=on-failure`, `RestartSec=1min`, `RestartSteps=4`, `RestartMaxDelaySec=30min` ;
    `[Unit]` porte `StartLimitBurst=6`, `StartLimitIntervalSec=2h` ; `SuccessExitStatus=2` et l'`ExecCondition`
    mesurée inchangés.
  - `test_base_durable` : `Environment=CHECKUPDATES_DB=/var/lib/dunei/checkup-db`, `StateDirectory=dunei`.
  - `test_etat_apres` : `ExecStartPost=/usr/bin/bash /usr/local/lib/dunei/dunei-maj-etat`.
  - `test_hook_etat` : déclencheurs Install, Upgrade, Remove ; `Type = Package` ; `Target = *` ;
    `When = PostTransaction` ; `Exec = /usr/bin/bash /usr/local/lib/dunei/dunei-maj-etat` ; marque ligne 2.
  - `test_verify` : `systemd-analyze verify` sur le service (sauter si l'outil manque), sans erreur.
  - Dans `test_deploy.py`, un cas qui vérifie que `plan_systeme` copie `usr/local/lib/dunei/dunei-maj-etat`.
- [ ] **Étape 2 :** les tests échouent.
- [ ] **Étape 3 :** modifier l'unité, écrire la règle (calque de `dunei-cache.hook`).
- [ ] **Étape 4 :** `python3 -m unittest tests.test_systeme_maj tests.test_deploy -v` passe.
- [ ] **Étape 5 : commit** « Mises à jour : préchargement attendu au réveil, base durable, état après transaction ».

### Tâche 3 : jetons `[maj]`, règle de fenêtre

**Files :**
- Modify : `tokens.toml` (section `[maj]`, commentée comme `[pointeur]`), `dunei_theme/emitters/quickshell.py`
  (`"maj": _camel_keys(raw["maj"])`), `dunei_theme/emitters/hyprland.py` (`emit_rules`),
  `config/hypr/modules/regles.lua`
- Regenerate : `make tokens generes golden`
- Test : `tests/test_coque_theme.py` ou le test des émetteurs existant, `tests/test_hyprland.py`

**Interfaces :** produit `Theme.maj.delaiJours` (int), `Theme.maj.sensibles` ([string]), `Theme.maj.terminal`
([int, int]) ; règle générée `{ name = "fenetre-maj-taille", match = { class = "^dunei-maj$" }, size = { 860, 540 } }`.

- [ ] **Étape 1 : tests qui échouent** : `coque-tokens.json` porte `maj` avec les trois clés et les valeurs des
  contraintes ; `hyprland-rules.lua` porte la règle de taille avant `plein-ecran-nu` ; `regles.lua` porte
  `fenetre-maj` (`match = { class = "^dunei-maj$" }`, `float = true`, `center = true`, `animation = "slide bottom"`),
  et le gestionnaire `window.open` remet la sortie commune aussi pour la classe `dunei-maj`.
- [ ] **Étape 2 :** échec constaté.
- [ ] **Étape 3 :** jetons, émetteurs, `regles.lua` (comportement seul, la taille vient du généré) ; `make tokens
  generes golden`.
- [ ] **Étape 4 :** tests ciblés passent ; `make check` passe.
- [ ] **Étape 5 : commit** « Mises à jour : jetons de l'avis et règle du terminal flottant ».

### Tâche 4 : `dunei-maj --attendre` et icône `package`

**Files :**
- Modify : `config/bin/dunei-maj`, `icones/correspondances.toml` (`[barre]` : `"software-update-available" = "package"`)
- Regenerate : `make phosphor icones`
- Test : `tests/test_dunei_maj.py`, `tests/test_barre.py::BarreStatiqueTest.test_icones_existent` (couvre le nom)

- [ ] **Étape 1 : tests qui échouent** :
  - `test_attendre_reussite` : `--attendre`, entrée standard « \n » → sortie finit par « Entrée pour fermer. », code 0.
  - `test_attendre_echec` : `--attendre` avec `FAKE_PACMAN=1` → le message d'échec, puis « Entrée pour fermer. »,
    code 1 conservé.
  - `test_sans_attendre` : sortie inchangée, aucune lecture de l'entrée.
  - L'icône `software-update-available-symbolic.svg` et sa variante `-fill` existent dans `generated/icons/DuneI`.
- [ ] **Étape 2 :** échec constaté.
- [ ] **Étape 3 :** une fonction `fin` appelée par un `trap … EXIT` seulement sous `--attendre` (`read -r`), qui garde
  le code de sortie ; en-tête du script mis à jour.
- [ ] **Étape 4 :** tests passent.
- [ ] **Étape 5 : commit** « Mises à jour : dunei-maj --attendre et glyphe de l'avis ».

### Tâche 5 : état de la coque `EtatMaj`

**Files :**
- Create : `coque/Maj/EtatMaj.qml` (singleton), `coque/Maj/maj.js` (logique pure), `coque/Maj/qmldir`
- Liens `essai/` : partout où le module sera chargé, Barre comprise (mémoire « module de coque neuf »)
- Test : `tests/test_maj.py` (logique JS par l'hôte de test existant ; `EtatMaj` par IPC d'une coque d'essai,
  `skipUnless` Wayland + qs)

**Interfaces :**
- `maj.js` : `estSensible(nom: string, motifs: [string]) -> bool` (égalité, ou préfixe si le motif finit par `*`) ;
  `nomPaquet(ligne: string) -> string` ; `visible(paquets: [string], derniere: string|null, maintenant: Date,
  delaiJours: int, motifs: [string]) -> bool`.
- `EtatMaj` : `nombre: int`, `sensibles: [string]`, `visible: bool`, `source: string` (chemin, propriété pour les tests,
  défaut `/var/lib/dunei/maj.json`), `maintenant: date` réévaluée par un `Timer` d'une heure.

- [ ] **Étape 1 : tests qui échouent** : `estSensible("linux-firmware-amd", ["linux-firmware*"]) === true`,
  `estSensible("linux-api-headers", ["linux"]) === false` ; `visible` : sensible seul → vrai ; 3 j 23 h → faux ;
  4 j → vrai ; `derniere` nulle → vrai ; liste vide → faux. `EtatMaj` : fichier absent → `visible` faux, `nombre` 0 ;
  fichier remplacé par renommage → `nombre` suit ; JSON invalide → état vide, sans plantage.
- [ ] **Étape 2 :** échec constaté.
- [ ] **Étape 3 :** `FileView` sur le motif de `coque/Presquile/AnnonceurTeinte.qml` (`watchChanges`,
  `onFileChanged: reload()`, `onLoadFailed`, `printErrors: false`).
- [ ] **Étape 4 :** tests passent.
- [ ] **Étape 5 : commit** « Coque : état des mises à jour prêtes (L2-38) ».

### Tâche 6 : l'avis dans la barre

**Files :**
- Create : `coque/Barre/Maj.qml` (`ElementBarre` cliquable, icône `software-update-available`, pastille)
- Modify : `coque/Barre/Barre.qml` (avant `Notifications`, masque de saisie), `coque/Barre/PastilleCloche.qml` si la
  pilule doit être réutilisée (propriété `critique: false` suffit, d'après la relecture)
- Test : `tests/test_barre.py`

**Interfaces :** consomme `EtatMaj` (tâche 5), `Theme.maj.terminal` n'est pas lu ici (la règle Hyprland porte la taille).

- [ ] **Étape 1 : tests qui échouent** : avec un `maj.json` factice (source injectée), l'élément est visible et premier
  du groupe de droite, pastille « 3 » ; 120 paquets → « 99+ » ; état non visible → élément absent et hors masque ;
  le clic sans fenêtre lance la commande attendue (commande injectable, consignée dans un faux) ; le clic avec une
  fenêtre `dunei-maj` dans les toplevels envoie le focus par adresse (dispatch injectable).
- [ ] **Étape 2 :** échec constaté.
- [ ] **Étape 3 :** élément, pastille, ressorts `state` pour l'apparition comme la pastille de la cloche.
- [ ] **Étape 4 :** tests passent ; capture réelle de la barre (grim) comparée à la maquette
  `.superpowers/preview/maj/`, nuit et jour.
- [ ] **Étape 5 : commit** « Barre : avis des mises à jour prêtes, terminal flottant au clic (L2-38) ».

### Tâche 7 : installation, recette, documentation

- [ ] `make install` (pose service, règle, script, jetons) ; `sudo systemctl daemon-reload` par l'installation ;
  lancer une fois `sudo systemctl start dunei-precharge.service` et vérifier `maj.json`.
- [ ] Suite complète (`df` de `/run/user` d'abord), puis relecture finale du diff par un relecteur.
- [ ] Documentation : backlog (L2-38 fait), journal (D376 et suivantes, numéros vérifiés sur `origin/main`), notes de
  direction (dernier paragraphe : prochaine étape), carnet (section mises à jour), bible (annexe E, barre : l'avis),
  versions et historiques.
- [ ] Recette à l'écran par Nicolas (liste de la fiche) ; préchargement réussi au réveil suivant, relevé au journal.
- [ ] PR, fusion `gh pr merge <n> --merge`, procédure après fusion, étiquette si fin de lot.

## Historique des versions

| Version | Date | Changement |
| --- | --- | --- |
| 1.0 | 2026-12-17 | Première version |
