# Déverrouillage par empreinte — plan d'exécution (L2-37)

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**But :** le doigt déverrouille le verrou de la coque, valide l'île polkit, `sudo` et le secours `hyprlock`, le mot de
passe restant toujours possible.

**Architecture :** trois piles PAM posées par `systeme/` (`dunei-empreinte`, `polkit-1`, `sudo`). Le verrou fait
tourner un second PamContext (`Empreinte.qml`) en parallèle de `Saisie.qml`, piloté par une fonction pure de
`verrou.js`. L'île polkit change sa ligne d'état et garde une phrase tapée pendant l'attente du doigt.

**Pile technique :** Quickshell ≥ 0.3 (`Quickshell.Services.Pam`, `Quickshell.Services.Polkit`), `pam_fprintd`
(fprintd 1.94.5), Python unittest, hyprlock 0.9.

**Fiche :** `docs/superpowers/specs/2026-11-28-empreinte-design.md` (à lire en entier avant toute tâche).

## Contraintes globales

- Aucun message de PAM n'est comparé en texte (ils sont traduits) ; seuls les `PamResult` décident.
- Verrou : `max-tries=1 timeout=-1` ; polkit et `sudo` : `max-tries=2 timeout=10`, `sufficient`, après `pam_faillock preauth`.
- Couleurs par jetons seulement (`color.error`, `texteBureau`) ; mouvement par jetons (`motion.delays.*`, ressorts du thème).
- Libellés exacts : « Doigt ou mot de passe », « Empreinte non reconnue. ».
- Glyphe : Phosphor bold `fingerprint`, 18 px de départ.
- Chaque fonction commentée (titre, rôle, entrées, sorties, erreurs, dépendances), phrases complètes.
- `generated/` ne s'édite jamais : `make motion`, `make phosphor` le régénèrent.
- En cours de tâche, seuls les modules de test touchés ; la suite complète (`make test`) une fois avant la PR.
- Pas d'essai PAM réel sans annoncer le risque `faillock` à Nicolas ; les essais au doigt se font avec lui.

## Points de vigilance

1. Doigt reconnu pendant qu'une vérification du mot de passe est en vol : un seul déverrouillage, aucun échec
   `faillock` inscrit (abandon de `Saisie` avant son `authfail`).
2. Lecteur resté réclamé (`Error` en chaîne) : l'empreinte s'arrête, puis repart à la première touche ou au premier
   mouvement du pointeur ; jamais de boucle serrée.
3. Compte bloqué : `Failed` sans doigt lu ne fait paraître aucun glyphe, relance à 60 s.
4. Phrase tapée dans l'île pendant l'attente du doigt, puis annulation : le texte gardé est effacé, rien n'est soumis.
5. `make install` sur une machine où `system-auth` n'a pas changé : aucun avis `pam-derive` malgré la ligne
   `pam_fprintd` de `polkit-1`.

---

### Tâche 1 : piles PAM et contrôle de dérive

**Fichiers :**
- Créer : `systeme/etc/pam.d/dunei-empreinte`, `systeme/etc/pam.d/sudo`
- Modifier : `systeme/etc/pam.d/polkit-1` (ligne après `pam_faillock.so preauth`), `deploy.py` (`_pile_auth`, l. 602-608)
- Tests : `tests/test_deploy.py` (`ReglesSystemeTest`, `test_derive_pam`)

**Interfaces :** produit les piles `/etc/pam.d/dunei-empreinte` (lue par la tâche 3) et `polkit-1` à l'empreinte
(utilisée par la tâche 5). `_pile_auth(texte: str) -> list[str]` ignore désormais toute ligne contenant `pam_fprintd.so`.

- [ ] **Étape 1 : tests en échec.** Dans `ReglesSystemeTest` :
  - `test_pile_empreinte` : les lignes non commentées de `dunei-empreinte` valent exactement
    `["auth required pam_faillock.so preauth", "auth required pam_fprintd.so max-tries=1 timeout=-1", "account required pam_permit.so"]`
    (espaces normalisés), ligne 2 porte `deploy.SYSTEM_MARK`.
  - `test_pile_sudo` : `sudo` contient, dans l'ordre, `auth required pam_faillock.so preauth`,
    `auth sufficient pam_fprintd.so max-tries=2 timeout=10`, `auth include system-auth`, puis `account include system-auth`
    et `session include system-auth` ; ligne 2 porte `SYSTEM_MARK`.
  - `test_regles_systeme` : ajouter que `polkit-1` porte `auth sufficient pam_fprintd.so max-tries=2 timeout=10`
    juste après la ligne `pam_faillock.so preauth`.
  - `test_regle_pam_reprend_system_auth` reste inchangé et doit passer (la ligne de l'empreinte est ignorée).
- [ ] **Étape 2 :** `python -m unittest tests.test_deploy -k pile -k regle` → échecs attendus.
- [ ] **Étape 3 :** écrire les trois fichiers (en-tête `#%PAM-1.0` puis `SYSTEM_MARK`, commentaires en phrases
  complètes : raison de `preauth`, de `max-tries`, du délai) ; `sudo` reprend la pile d'Arch
  (`/etc/pam.d/sudo` de la machine, avant l'essai : `auth`, `account`, `session include system-auth`,
  `session optional pam_systemd.so class=none` si elle y figure — vérifier par `pacman -Qkk sudo` ou le paquet).
  `_pile_auth` : filtrer `pam_fprintd.so` ; mettre à jour sa documentation.
- [ ] **Étape 4 :** mêmes tests → succès.
- [ ] **Étape 5 :** commit « Piles PAM de l'empreinte : verrou, polkit et sudo (L2-37) ».

### Tâche 2 : logique pure de l'empreinte (`verrou.js`)

**Fichiers :** modifier `coque/Verrou/verrou.js` ; tests `tests/test_verrou.py` (`LogiqueTest`).

**Interfaces :** produit
`suiteEmpreinte(resultat: string, erreurs: number[], maintenant: number, relance: number, blocage: number) -> { action: string, delai: number, erreurs: number[] }`
- `resultat` : « succes » (Success), « refus » (MaxTries), « bloque » (Failed), « erreur » (Error).
- `action` : « reconnu », « refuse » (afficher, puis relancer à `delai` 0), « relance » (à `delai` ms), « arret ».
- `erreurs` : instants des `Error` de moins de 2 s, rendus à l'appelant pour l'appel suivant (vidés hors « erreur »).
- Les tests passent `relance = 1000`, `blocage = 60000`.

- [ ] **Étape 1 : tests en échec** (`test_suite_empreinte`, par `appeler`) :
  - « succes » → `{action: "reconnu", delai: 0, erreurs: []}` ;
  - « refus » → `{action: "refuse", delai: 0, erreurs: []}` ;
  - « bloque » → `{action: "relance", delai: 60000, erreurs: []}` ;
  - « erreur » avec `[]` à t=10000 → `{action: "relance", delai: 1000, erreurs: [10000]}` ;
  - « erreur » avec `[9000, 9500]` à t=10000 → `{action: "arret", ...}` (trois erreurs en moins de 2 s) ;
  - « erreur » avec `[5000, 6000]` à t=10000 → « relance », `erreurs` ne garde que les instants de moins de 2 s.
- [ ] **Étape 2 :** `python -m unittest tests.test_verrou -k suite_empreinte` → échec.
- [ ] **Étape 3 :** écrire la fonction (commentaire complet).
- [ ] **Étape 4 :** succès. **Étape 5 :** commit.

### Tâche 3 : `Empreinte.qml` et son câblage dans le verrou

**Fichiers :**
- Créer : `coque/Verrou/Empreinte.qml` ; l'ajouter à `coque/Verrou/qmldir`.
- Modifier : `coque/Verrou/Saisie.qml` (fonction `abandonner()`), `coque/Verrou/Verrou.qml` (l. 113 et la
  `Connections` l. 340-350), `motion.toml` `[delays]` (`empreinteRelance = 1000`, `empreinteBlocage = 60000`,
  commentaires L2-37), puis `make motion`.
- Tests : `tests/test_verrou.py` (`SourceTest` et le test du contrôleur).

**Interfaces :**
- Consomme : `Logique.suiteEmpreinte` (tâche 2) ; la pile `dunei-empreinte` (tâche 1).
- Produit : `Empreinte { property bool actif; signal reconnu(); signal refuse(); function reprendre() }` ;
  `Saisie.abandonner()` (abandonne une vérification en vol par `pam.abort()` sans appeler `terminer`, vide le texte) ;
  `Verrou.empreinte` (propriété en lecture, `Empreinte { actif: verrou.tient && verrou.vu }` ou la condition exacte
  qui vaut « verrou acquis, contenu posé, déverrouillage non commencé » : la relever dans `Verrou.qml`).
- `Empreinte` : `config: "dunei-empreinte"`, `configDirectory: "/etc/pam.d"` ; `onCompleted` traduit le
  `PamResult` (Success → « succes », MaxTries → « refus », Failed → « bloque ») ; `onError` → « erreur » ;
  applique `suiteEmpreinte` avec `Theme.motion.delays.empreinteRelance` / `empreinteBlocage` ; une minuterie relance ;
  « arret » attend `reprendre()`. `actif` faux : `abort()` et minuterie arrêtée.
- `Verrou.qml` : `reconnu` mène au même code que `onReussi` (factoriser en une fonction `liberer()`), après
  `saisie.abandonner()`. `saisie.reussi` désactive l'empreinte (par la condition d'`actif`). Une touche transmise à
  `saisie.touche` et un mouvement du pointeur sur le verrou appellent `empreinte.reprendre()` ; la reprise après
  veille est couverte par la première touche.

- [ ] **Étape 1 : tests en échec.** `SourceTest` : `Empreinte.qml` déclare `config: "dunei-empreinte"`, ne contient
  ni `message ===` ni `message.includes` (aucune comparaison de texte), et `Verrou.qml` appelle `saisie.abandonner()`
  avant la libération. Contrôleur : par l'IPC d'essai existante, un `reconnu` simulé verrou tenu libère comme un
  succès du mot de passe, et un `reconnu` verrou non tenu ne fait rien (ajouter à l'IPC d'essai une fonction qui
  émet `empreinte.reconnu()`).
- [ ] **Étape 2 :** `python -m unittest tests.test_verrou` → échecs.
- [ ] **Étape 3 :** écrire le composant, `abandonner()`, le câblage, les jetons ; `make motion`.
- [ ] **Étape 4 :** tests verts ; `make check`.
- [ ] **Étape 5 :** essai réel avec Nicolas (après `make install`, tâche 7, ou par la coque d'essai si elle suffit) :
  verrouiller, poser le doigt ; verrouiller, taper puis Entrée et poser le doigt pendant la vérification ;
  `faillock --user $USER` vide. Puis veille, reprise, doigt.
- [ ] **Étape 6 :** commit.

### Tâche 4 : glyphe de refus sur le verrou

**Fichiers :** `icones/correspondances.toml` (section `[verrou]`, `"dunei-empreinte" = "fingerprint"`, commentaire
L2-37), `make phosphor` ; `coque/Verrou/Contenu.qml` ; tests `tests/test_icones.py`, `tests/test_verrou.py`.

**Interfaces :** consomme `Verrou.empreinte.refuse` (tâche 3). Produit dans `Contenu.qml` un `Icone` (composant de
`coque/Composants`, celui qu'utilise `CadreDeconnexion` pour son `glyphe`) nommé `glypheEmpreinte`, placé sous la
date (sous le média s'il est visible), au-dessus du champ, centré.

- [ ] **Étape 1 : tests en échec.** `test_icones` : le thème généré contient `dunei-empreinte` en graisse bold.
  `SourceTest` : `Contenu.qml` colore le glyphe par `Theme.color?.error`, le fait paraître et disparaître par le
  ressort `fondu`, et le secoue par la même secousse que les points (réutiliser le mécanisme existant, ne pas le dupliquer).
- [ ] **Étape 2 :** tests → échec.
- [ ] **Étape 3 :** implémenter : à `refuse()`, opacité à 1, secousse, minuterie `verrouRefus` (900 ms) puis fondu à
  0 ; un nouveau refus relance la secousse et la minuterie ; mouvement réduit sans secousse. Taille 18 px
  (`Theme.reglages.medallionGlyph` si c'est bien 18, sinon le jeton existant le plus proche, jamais un nombre en dur).
- [ ] **Étape 4 :** tests verts ; `make golden` si une référence dorée du verrou change, à justifier.
- [ ] **Étape 5 :** capture réelle (grim, fenêtre visée par son adresse) du glyphe au refus, à côté de l'horloge,
  comparée à la fiche ; montrer à Nicolas, ajuster la taille par jeton s'il le demande.
- [ ] **Étape 6 :** commit.

### Tâche 5 : l'île d'autorisation et le doigt

**Fichiers :** `coque/Autorisation/autorisation.js` (`ligne`, l. 64-72) ; `coque/Autorisation/Autorisation.qml`
(`soumettre` l. 249-256, `Connections` l. 340-350, `armer`/fin de demande) ; tests `tests/test_autorisation.py`.

**Interfaces :**
- `ligne(etat, o)` reçoit deux champs de plus : `doigt` (booléen : supplément non vide, non erreur, réponse non
  attendue) et `doigtRefus` (booléen : supplément d'erreur, réponse non attendue). Dans l'état `saisie` sans `echec` :
  `doigtRefus` → `{texte: "Empreinte non reconnue.", erreur: true}` ; `doigt` → `{texte: "Doigt ou mot de passe", erreur: false}` ;
  sinon l'actuel `o.supplement || ""`.
- `Autorisation.qml` : propriété privée `enAttente: string` ; `soumettre(texte)` sans `isResponseRequired` garde le
  texte dans `enAttente`, passe `enVol` à vrai (état « Vérification »), vide le champ ; `onIsResponseRequiredChanged`
  vrai avec `enAttente` non vide → `flux.submit(enAttente)`, `enAttente = ""`. `finir`, l'annulation et un nouveau
  flux vident `enAttente`. `supplementaryIsError` est lu pour `doigtRefus`.

- [ ] **Étape 1 : tests en échec.** `test_ligne_doigt` : les trois cas ci-dessus et la priorité de `echec` (un mot
  de passe faux garde « Mot de passe incorrect. … »). `SourceTest` (ou l'équivalent du module) : `enAttente` n'est
  ni journalisé ni exposé par l'IPC (même règle que le texte saisi, l. 15 d'`Autorisation.qml`).
- [ ] **Étape 2 :** `python -m unittest tests.test_autorisation` → échecs.
- [ ] **Étape 3 :** implémenter. **Étape 4 :** tests verts.
- [ ] **Étape 5 :** essai réel avec Nicolas (piles de la tâche 1 posées) : `pkexec true` au doigt ; `pkexec true`,
  taper la phrase et Entrée pendant l'attente → acceptée au plus tard 10 s après ; annulation pendant l'attente ;
  `faillock` vide.
- [ ] **Étape 6 :** commit.

### Tâche 6 : le secours `hyprlock`

**Fichiers :** `config/hypr/hyprlock.conf` (l. 17 et le bloc `auth`).

- [ ] **Étape 1 :** lire par context7 la documentation de hyprlock (bloc `auth:fingerprint` : `enabled`,
  `ready_message`, `present_message`, et la variable de texte qui les affiche) ; noter la version.
- [ ] **Étape 2 :** `enabled = true`, `ready_message = "Doigt ou mot de passe"`, `present_message = "Lecture…"` ;
  si hyprlock n'affiche ces messages que par une étiquette `$FPRINTPROMPT`, l'ajouter sous le champ, avec les
  couleurs et la police déjà utilisées dans le fichier. Commentaire L2-37 à la place de « feature à part ».
- [ ] **Étape 3 :** `hyprlock --help`/essai à blanc impossible sans verrouiller : vérifier la syntaxe par
  `hyprlock -c config/hypr/hyprlock.conf --immediate` **seulement avec Nicolas**, qui déverrouille au doigt ; sinon
  noter « non éprouvé » au carnet.
- [ ] **Étape 4 :** commit.

### Tâche 7 : installation, documents, recette

**Fichiers :** `docs/journal-decisions.md` (D241 : piles, approche A, option 2, délai 10 s, secours hyprlock ; clôt
D46) ; backlog L2-37 (« fait (D241), recette … ») et historique ; carnet (section du verrou : enregistrement par
`fprintd-enroll -f <doigt>`, `fprintd-list`, `fprintd-delete`, piles posées) ; bible (verrou : glyphe de refus ; île :
libellés du doigt) ; notes de direction (état et prochaine étape) ; versions et historiques en fin de chaque document.

- [ ] **Étape 1 :** `make test` complet → vert.
- [ ] **Étape 2 :** `make install` (pose les piles et remplace celles de l'essai manuel) ; `diff` des trois piles
  posées avec `systeme/` ; aucun avis `pam-derive`.
- [ ] **Étape 3 :** recette avec Nicolas : verrou (doigt, refus visible, mot de passe, veille), île, `sudo`, secours.
- [ ] **Étape 4 :** documents ; commit ; PR ; relecture finale ; fusion après validation à l'écran (CLAUDE.md, D32).

## Historique des versions

| Version | Date | Changements |
|---|---|---|
| 1.0 | 2026-11-28 | Première version |
