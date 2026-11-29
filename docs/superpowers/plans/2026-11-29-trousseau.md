# L2-25 · Trousseau de secrets — plan d'implémentation

> **Pour les agents :** sous-compétence requise : superpowers:subagent-driven-development (recommandée) ou
> superpowers:executing-plans, tâche par tâche. Les étapes se cochent (`- [ ]`).

Version 0.2. Historique en fin de document.

**But :** gnome-keyring fournit le Secret Service ; ses demandes de mot de passe montent dans l'îlot d'autorisation
de la coque par un pont Python ; le mot de passe tapé au verrou ouvre le coffre au passage ; `gh`, `git`, SSH et
Electron se servent du coffre.

**Architecture :** `config/bin/dunei-trousseau-prompter` (Python, PyGObject, `Gcr.SystemPrompter` de gcr-4) possède
`org.gnome.keyring.SystemPrompter` et parle JSON ligne à ligne sur son entrée et sa sortie standard. La coque le lance
comme `Process` enfant (`coque/Autorisation/AgentTrousseau.qml`), traduit chaque demande en un flux de même forme que
l'AuthFlow de polkit (`FluxTrousseau.qml`) et le remet à `Autorisation`, généralisé pour un titre, un bouton et une file
d'attente entre les deux sources. Une ligne `pam_gnome_keyring.so` dans la pile `hyprlock` ouvre le coffre au verrou.

**Technologies :** gnome-keyring 1:51.1 (extra), gcr-4 4.4.1 (`Gcr-4.typelib`), python-gobject 3.58, Quickshell 0.3.2
(`Process`, `StdioCollector`/`SplitParser`), PAM.

**Fiche :** `docs/superpowers/specs/2026-11-29-trousseau-design.md` (v0.2). L'exécutant lit les deux.

## Contraintes globales

- Dépôts `core` et `extra` seuls ; tout paquet entre par `paquets.toml`, avec sa raison.
- Le mot de passe ne passe que par le tube anonyme coque ↔ pont : jamais `qs ipc`, argument, journal, fichier, ni
  propriété lisible par l'IPC ; effacé dès qu'il est remis (pont) ou soumis (coque).
- Aucune annulation ni abandon ne compte pour `faillock`.
- La connexion automatique (D49) et la pile de greetd ne sont pas touchées.
- Textes de l'îlot : « Ouvrir le trousseau », « Créer le trousseau », « Confirmer », « Ouvrir la clé », bouton
  « Ouvrir » ; polkit garde « Autorisation requise » et « Autoriser ». Cadre, verre, secousse et animations inchangés.
- Chaque fonction est commentée (titre, rôle, entrées, sorties, erreurs, dépendances), en phrases complètes.
- `generated/` ne s'édite jamais : `make tokens`.
- En cours de feature, seuls les modules de test touchés ; `make test` complet une fois avant la PR.
- Essais PAM : annoncer le risque `faillock` à Nicolas avant, et passer par le banc imbriqué (mémoire
  « banc imbriqué ») ; pas de VM, pas de fenêtre visible.
- Commits signés `Co-Authored-By` du modèle qui les écrit ; ne valider que ses propres morceaux (`git status` avant).

## Points de vigilance pour la relecture

1. Un second appel `PerformPrompt` après un mot de passe faux (gnome-keyring redemande avec `warning`) : l'îlot
   doit montrer l'échec puis rouvrir le champ, sans fermer la demande. Test : tâche 4, `test_redemande_apres_echec`.
2. Le pont qui meurt pendant une demande ouverte : l'îlot se ferme sans « Autorisé », le flux est annulé, la coque
   relance le pont. Test : tâche 4, `test_pont_mort_en_demande`.
3. Une demande polkit qui arrive pendant une demande du trousseau, et l'inverse : la seconde attend, la première
   n'est ni remplacée ni annulée. Test : tâche 5, `test_file_entre_sources`.
4. Création : deux saisies différentes donnent la secousse et le retour à la première, sans rien envoyer au pont.
   Test : tâche 4, `test_creation_saisies_differentes`.
5. Un texte reçu de gnome-keyring contenant du balisage (`<b>`, `&`) est peint en texte brut. Test : tâche 5,
   `test_texte_brut_trousseau`.

---

### Tâche 1 : le pont `dunei-trousseau-prompter`

**Fichiers :**
- Créer : `config/bin/dunei-trousseau-prompter` (Python 3, exécutable, installé par `plan_bin`)
- Test : `tests/test_trousseau_pont.py`

**Interfaces :**
- Produit, sortie standard (une ligne JSON par message) :
  - `{"pret": true}` une fois le nom de bus acquis ; `{"perdu": true}` puis sortie 1 si le nom est perdu ou refusé ;
  - `{"demande": "password"|"confirm", "titre": str, "message": str, "description": str, "avertissement": str,
    "nouveau": bool}` à chaque `prompt_password_async` / `prompt_confirm_async` ;
  - `{"fin": true}` à `close` du prompt (fin de la session de demandes).
- Consomme, entrée standard : `{"reponse": str}` (mot de passe), `{"confirme": true}`, `{"annule": true}`.
- Fonction pure exposée pour les tests : `traduire(proprietes: dict) -> dict`, qui rend le message `demande` à partir
  des propriétés gcr (`title`, `message`, `description`, `warning`, `password-new`), sans le champ `demande`.
- Options : `--nom <nom de bus>` (défaut `org.gnome.keyring.SystemPrompter`), pour les tests.

- [ ] **Étape 1 : tests qui échouent.** `test_trousseau_pont.py` lance le pont sous `dbus-run-session` avec
  `--nom org.dunei.EssaiPrompter`, attend `{"pret": true}`, puis joue le client réel de gcr dans le même bus, par
  PyGObject : `Gcr.SystemPrompt.open_for_prompter("org.dunei.EssaiPrompter", 5, None)`, réglage de
  `title`, `message`, `description`, puis `password(None)` dans un fil. Tests :
  - `test_traduire` : `traduire({"title": "T", "message": "M", "description": "D", "warning": "", "password-new":
    True})` vaut `{"titre": "T", "message": "M", "description": "D", "avertissement": "", "nouveau": True}` ;
    propriétés absentes → chaînes vides et `False`.
  - `test_mot_de_passe_remis` : le pont écrit une ligne `demande` `"password"` avec `message == "M"` ; on écrit
    `{"reponse": "s3cret"}` ; `password()` côté client rend `"s3cret"`.
  - `test_annulation` : `{"annule": true}` → `password()` côté client rend `None`.
  - `test_confirmation` : `confirm()` côté client ; `{"confirme": true}` → `Gcr.PromptReply.CONTINUE`.
  - `test_fin` : `close()` côté client → ligne `{"fin": true}`.
  - `test_secret_hors_sortie` : la sortie standard et la sortie d'erreur complètes du pont ne contiennent jamais
    `"s3cret"`.
  - `test_nom_pris` : un second pont sur le même nom écrit `{"perdu": true}` et sort avec le code 1.
  Les tests sont sautés (`skipUnless`) sans `dbus-run-session` ou sans `Gcr-4.typelib`.
- [ ] **Étape 2 :** `python3 -m pytest tests/test_trousseau_pont.py -q` → échecs (pont absent).
- [ ] **Étape 3 : implémenter le pont.** Un objet qui hérite de `GObject.Object` et implémente `Gcr.Prompt`
  (propriétés de l'interface, `do_prompt_password_async/finish`, `do_prompt_confirm_async/finish`, `do_prompt_close`),
  une `Gcr.SystemPrompter` en mode `SINGLE` dont `new-prompt` rend cet objet, `register()` sur la connexion de session,
  `Gio.bus_own_name_on_connection` pour le nom. L'entrée standard est lue par `GLib.io_add_watch` dans la boucle
  principale ; la tâche en attente est terminée à la réponse ; la variable qui tient le mot de passe est remise à vide
  sitôt `finish` rendu. Aucune impression du mot de passe, même en erreur.
  **Bifurcation (fiche) :** si l'implémentation de `Gcr.Prompt` en PyGObject échoue (méthodes asynchrones de
  l'interface non surchargeables), arrêter, le signaler, puis réécrire le pont en D-Bus brut (`Gio.DBusConnection`,
  interface `org.gnome.keyring.internal.Prompter` du fichier `gcr/org.gnome.keyring.Prompter.xml`, échange
  `[sx-aes-1]` avec `python-cryptography`, ajouté à `paquets.toml`), mêmes tests, même protocole JSON.
- [ ] **Étape 4 :** `python3 -m pytest tests/test_trousseau_pont.py -q` → tout passe.
- [ ] **Étape 5 :** commit « Trousseau : pont Python vers l'îlot, protocole JSON sur stdio (L2-25) ».

### Tâche 2 : paquet et épreuve réelle isolée

**Fichiers :**
- Modifier : `paquets.toml` (groupe de session : `"gnome-keyring",   # trousseau de secrets, Secret Service (L2-25)`)
- Créer : `tests/donnees/trousseau/ouvrir.json`, `creer.json`, `cle-ssh.json` (propriétés relevées, sans secret)
- Modifier : `config/bin/dunei-trousseau-prompter` (fonction `titre`), `tests/test_trousseau_pont.py`

**Interfaces :**
- Produit : `titre(proprietes: dict) -> str`, qui rend « Créer le trousseau » si `password-new`, « Ouvrir la clé »
  pour une demande de gcr-ssh-agent (critère tiré du relevé), sinon « Ouvrir le trousseau » ; `traduire` l'utilise
  pour son champ `titre`.

- [ ] **Étape 1 :** `sudo pacman -S --needed gnome-keyring` (Nicolas tape le mot de passe), puis vérifier que
  `org.kde.secretservicecompat` ne réclame pas `org.freedesktop.secrets` (`busctl --user list`).
- [ ] **Étape 2 : relevé isolé.** Dans `dbus-run-session`, avec `XDG_DATA_HOME` et `XDG_RUNTIME_DIR` dans le
  dossier de travail de la session : démarrer `gnome-keyring-daemon --foreground --components=secrets,ssh` (ou
  `gcr-ssh-agent` pour la clé), lancer le pont, puis provoquer une création (`secret-tool store --label=essai a b`),
  une ouverture (`gnome-keyring-daemon --replace`, puis `secret-tool lookup a b`), un mot de passe faux, et la phrase
  d'une clé SSH jetable créée dans le dossier de travail. Le pont trace temporairement les propriétés reçues sur sa
  sortie d'erreur ; on les recopie dans `tests/donnees/trousseau/*.json`, mots de passe exclus, puis la trace est
  retirée. Noter : nom de la collection créée par la voie client (attendu « Default keyring ») et délai entre le
  départ de la session et la première demande possible.
- [ ] **Étape 3 :** test `test_titres_releves` (chaque fichier relevé → titre attendu), qui échoue ; implémenter
  `titre` ; il passe.
- [ ] **Étape 4 :** commit « Trousseau : gnome-keyring déclaré, propriétés relevées, titres de l'îlot (L2-25) ».

### Tâche 3 : PAM au verrou, session, SSH, git, Electron

**Fichiers :**
- Modifier : `systeme/etc/pam.d/hyprlock` (ligne `auth optional pam_gnome_keyring.so` après `pam_faillock.so
  authsucc`, commentaire de tête complété)
- Modifier : `deploy.py` (`_pile_auth` ignore les lignes `pam_gnome_keyring.so` comme celles de `pam_fprintd.so` ;
  plan de configuration utilisateur : `credential.helper libsecret` si aucune aide n'est posée, fichier
  `electron-flags.conf` ; signalement `trousseau-absent` si `~/.local/share/keyrings/login.keyring` manque, dans
  `NOTES`, sans bloquer)
- Modifier : `session.toml` (`gcr-ssh-agent.socket` dans `services`, si `plan_services` accepte une socket ; sinon
  l'étendre, avec test)
- Créer : `config/electron-flags.conf` (`--password-store=gnome-libsecret`), lié dans `~/.config/`
- Modifier : `config/hypr/modules/env.lua` ou mécanisme d'environnement de session existant (L1-10) :
  `SSH_AUTH_SOCK=$XDG_RUNTIME_DIR/gcr/ssh`, transmis aux unités systemd de la session et aux clients
- Test : `tests/test_deploy.py`, `tests/test_hyprland_modules.py` si `env.lua` change

- [ ] **Étape 1 : tests qui échouent.** `test_pile_auth_ignore_trousseau` (une pile avec la ligne gnome-keyring
  concorde avec `system-auth`) ; `test_aide_git_posee` / `test_aide_git_etrangere_gardee` ; `test_electron_flags_lie` ;
  `test_trousseau_absent_signale` ; `test_socket_ssh_activee`.
- [ ] **Étape 2 :** `python3 -m pytest tests/test_deploy.py -q -k "trousseau or git or electron or ssh or pile"` →
  échecs.
- [ ] **Étape 3 :** implémenter, en suivant les plans existants (`plan_applis`, `plan_services`, `NOTES`).
- [ ] **Étape 4 :** les mêmes tests passent ; `make check` passe.
- [ ] **Étape 5 :** commit « Trousseau : pile du verrou, agent SSH, aide git, drapeaux Electron (L2-25) ».

### Tâche 4 : `AgentTrousseau` et `FluxTrousseau`

**Fichiers :**
- Créer : `coque/Autorisation/AgentTrousseau.qml`, `coque/Autorisation/FluxTrousseau.qml`
- Modifier : `coque/Autorisation/qmldir` si nécessaire, `tokens.toml` (`[trousseau]`, `active = true`), puis `make
  tokens`
- Créer : `coque/Autorisation/essai/trousseau/shell.qml` (coque d'essai, liens vers les modules comme `essai/fenetre`)
  et `tests/donnees/trousseau/faux-pont` (script qui rejoue des lignes JSON et écrit ce qu'il reçoit dans un fichier du
  dossier de test, jamais le mot de passe en clair : il écrit seulement « reponse reçue » et sa longueur)
- Test : `tests/test_trousseau.py`

**Interfaces :**
- `FluxTrousseau` (QtObject), même forme que l'AuthFlow employé par `Autorisation` : `genre: "trousseau"`, `titre`,
  `bouton: "Ouvrir"`, `message`, `actionId: ""`, `supplementaryMessage: ""`, `supplementaryIsError: false`,
  `isResponseRequired`, `isCompleted`, `isCancelled`, `nouveau`, signaux `authenticationFailed()`,
  `authenticationSucceeded()`, fonctions `submit(texte)`, `cancelAuthenticationRequest()`. Pour `nouveau`, la
  première soumission est gardée dans un objet privé, le titre passe à « Confirmer » et `isResponseRequired` se
  rouvre ; à la seconde, égalité → envoi au pont, différence → `authenticationFailed()` et retour au titre « Créer le
  trousseau », rien n'est envoyé.
- `AgentTrousseau` (QtObject) : `commande: list<string>` (défaut `["dunei-trousseau-prompter"]`), `enregistre: bool`
  (vrai après `{"pret": true}`), `flux: FluxTrousseau | null`, mêmes noms que `AgentPolkit` pour qu'`Autorisation`
  le construise et le vérifie de la même façon. Lignes reçues : `demande` → nouveau flux, ou, si un flux est ouvert
  et qu'une réponse est partie, `authenticationFailed()` puis réponse requise à nouveau (mot de passe faux) ; `fin`
  après une réponse → `authenticationSucceeded()`, flux clos ; `fin` sans réponse → flux annulé ; sortie du processus
  → flux annulé, `enregistre` faux.
- `Theme.trousseau.active` (booléen, jeton).

- [ ] **Étape 1 : tests qui échouent** (`tests/test_trousseau.py`, harnais `EssaiCoque`, coque
  `essai/trousseau` lancée avec le faux pont) : `test_pret_enregistre`, `test_ouverture_reponse_succes`,
  `test_redemande_apres_echec`, `test_annulation_envoie_annule`, `test_fin_sans_reponse_annule`,
  `test_pont_mort_en_demande`, `test_creation_deux_saisies`, `test_creation_saisies_differentes`,
  `test_reponse_jamais_en_ipc` (l'état IPC et le journal de la coque ne contiennent pas la réponse).
- [ ] **Étape 2 :** `python3 -m pytest tests/test_trousseau.py -q` → échecs.
- [ ] **Étape 3 :** implémenter ; la réponse part par `Process.write(JSON.stringify({reponse: texte}) + "\n")`,
  `texte` étant aussitôt oublié.
- [ ] **Étape 4 :** les tests passent.
- [ ] **Étape 5 :** commit « Trousseau : agent et flux de la coque, faux pont d'essai (L2-25) ».

### Tâche 5 : `Autorisation` à deux sources

**Fichiers :**
- Modifier : `coque/Autorisation/Autorisation.qml`, `coque/Autorisation/CadreAutorisation.qml`
- Modifier : `coque/Autorisation/essai/fenetre/shell.qml` (faux flux du trousseau à côté du faux AuthFlow)
- Test : `tests/test_autorisation.py`, `tests/test_trousseau.py`

**Interfaces :**
- Consomme : `AgentTrousseau` et `FluxTrousseau` (tâche 4).
- `Autorisation` : propriétés `titre` (défaut « Autorisation requise ») et `bouton` (défaut « Autoriser »), lues du
  flux s'il les porte ; `agentTrousseau`, construit par `demarrer()` quand `Theme.trousseau.active`, avec reprises et
  avis comme l'agent polkit ; `file: list` des flux en attente ; `choisirIdentite` et `lire` ne jouent que pour un flux
  sans `genre`. `surFlux(f)` : si un flux d'une autre source est ouvert, `f` entre dans `file` ; `finir` reprend le
  premier de `file`. Deux flux polkit gardent la règle actuelle (le second remplace le premier).
- `CadreAutorisation` lit `Autorisation.titre` et `Autorisation.bouton` à la place des textes en dur ; l'annonce
  garde « Autorisation requise » pour polkit et prend le titre du flux pour le trousseau.

- [ ] **Étape 1 : tests qui échouent :** `test_titre_et_bouton_du_flux`, `test_polkit_inchange` (titre et bouton par
  défaut), `test_file_entre_sources` (les deux ordres), `test_trousseau_sans_faillock` (aucun relevé `faillock` lancé),
  `test_texte_brut_trousseau`, `test_trousseau_sous_verrou` (retenu puis repris à la remontée du bloc).
- [ ] **Étape 2 :** `python3 -m pytest tests/test_autorisation.py tests/test_trousseau.py -q` → échecs.
- [ ] **Étape 3 :** implémenter.
- [ ] **Étape 4 :** les deux modules passent, ainsi que les tests existants de `test_autorisation.py`.
- [ ] **Étape 5 :** commit « Autorisation : titre, bouton et file d'attente pour le trousseau (L2-25) ».

### Tâche 6 : épreuve sur la machine, banc imbriqué et recette

- [x] **Étape 1 :** `make install` ; redémarrer la coque ; `busctl --user status org.gnome.keyring.SystemPrompter`
  montre `qs` (ou le pont) comme propriétaire.
- [x] **Étape 2 : banc imbriqué** (risque `faillock` annoncé à Nicolas avant) : la pile `hyprlock` avec la ligne
  gnome-keyring, démon lancé, mot de passe juste → collection « login » créée puis ouverte ; mot de passe faux → un
  seul échec compté ; démon absent → l'authentification réussit quand même.
- [x] **Étape 3 : création réelle** : Nicolas verrouille puis déverrouille au mot de passe ; `login.keyring` existe ;
  `make check` ne signale plus `trousseau-absent`.
- [x] **Étape 4 :** `secret-tool store`/`lookup`, `gh auth login` refait par Nicolas (puis `grep -c oauth_token
  ~/.config/gh/hosts.yml` vaut 0), `git` sur un dépôt HTTPS, une clé SSH de Nicolas s'il en crée une.
- [x] **Étape 5 :** captures `grim` de l'îlot (ouverture, échec, création, clé), comparées à l'îlot de polkit, puis
  recette de Nicolas à l'écran.

### Tâche 7 : documentation et PR

- [x] Journal : décisions D251 et suivantes (gnome-keyring et approche A, pont sur stdio et écart à la règle polkit,
  création de « login » par la voie PAM, pile `hyprlock`, file d'attente entre sources, course au démarrage acceptée).
- [x] Carnet : section trousseau (paquet, étape de création, migration de `gh`, agent SSH, limites : mot de passe de
  session changé, fenêtre GTK sans coque) ; backlog L2-25 « fait » ; direction (dernier paragraphe = prochaine étape,
  L2-26) ; bible si l'îlot gagne un usage (titres du trousseau cités comme composant). Numéros de version et tables
  d'historique.
- [ ] `make test` complet, `make check`, relecture finale, PR, fusion après validation à l'écran (D32).

## Historique des versions

| Version | Date | Changement |
| --- | --- | --- |
| 0.2 | 2026-11-29 | Tâches 6 et 7 cochées, hors suite complète, relecture, PR et fusion |
| 0.1 | 2026-11-29 | Première version, d'après la fiche v0.2 |
