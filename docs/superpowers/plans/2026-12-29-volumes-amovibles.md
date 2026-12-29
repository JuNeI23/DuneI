# Volumes amovibles : plan de réalisation

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** annoncer une clé USB par une notification qui permet de l'ouvrir, de la retirer sans risque et de la formater.

**Architecture:** un service de session en Python écoute `udisks2` sur le bus système et tient une notification par support sur le bus de
session. Les décisions sont des fonctions pures ; une classe `Volumes` porte les appels D-Bus. La coque n'est pas modifiée.

**Tech Stack:** Python 3, PyGObject (Gio, GLib), udisks2 2.12, exfatprogs, systemd utilisateur, unittest.

**Spec:** `docs/superpowers/specs/2026-12-29-volumes-amovibles-design.md`

## Global Constraints

- Rien n'est monté ni lancé au branchement. Montage par « Ouvrir » seulement, options `noexec,nosuid,nodev`.
- Jamais de démontage forcé ; aucun geste ne demande de mot de passe (`auth.no_user_interaction` à vrai).
- Formatage : table `dos`, une partition `exfat` ; nom de 11 caractères au plus, « CLE USB » à défaut.
- Confirmation annulée après 30 s ; identité du disque relue juste avant d'effacer.
- Annoncés : bus `usb` ou `sdio`, `HintSystem` faux. « Formater » : `MediaRemovable` vrai (ou carte SD) et support inscriptible ; `Removable` vaut aussi pour un disque dur USB.
- Textes : ceux du tableau de la fiche, mot pour mot. Application « DuneI », icône `drive-removable-media-usb`, urgence normale.
- Aucun essai ne touche un vrai disque ni le vrai serveur de notifications.
- Chaque fonction porte rôle, entrées, sorties, erreurs et dépendances, en français.

## Review Focus

1. Clé arrachée pendant l'écriture ou le formatage : l'avertissement paraît, le service continue (tâche 2).
2. Deux clés branchées : chacune garde sa notification, une action n'atteint que la sienne (tâche 2).
3. Coque redémarrée pendant qu'une clé est branchée : la notification est reposée, sans son (tâche 2).
4. Clé protégée en écriture : « Formater » absent (tâche 1).
5. Clé éjectée depuis Dolphin : aucun avertissement de débranchement trop tôt (tâche 2).

---

### Task 1: les décisions

**Files:** Create `config/bin/dunei-volumes` (exécutable), `tests/test_dunei_volumes.py`.

**Interfaces — Produces:**
- `Support` (dataclass gelée) : `disque: str` (chemin du lecteur), `bloc: str` (chemin du bloc entier), `identite: tuple` (Id, Serial, taille,
  DeviceNumber), `nom: str`, `taille: int`, `format: str`, `volumes: tuple[str, ...]` (blocs à système de fichiers), `montages: tuple[str, ...]`,
  `verrous: tuple[str, ...]` (blocs chiffrés ouverts), `chiffre: bool`, `formatable: bool`, `extinction: bool` (CanPowerOff, bus `usb`)
- `lire_supports(objets: dict) -> dict[str, Support]`, à partir de la réponse de `GetManagedObjects`, dépaquetée
- `actions(s: Support) -> list[tuple[str, str]]`, `nom_exfat(nom: str) -> str`, `taille_lisible(octets: int) -> str`,
  `texte(etape: str, s: Support, cause: str = "") -> tuple[str, str]`

- [ ] **Écrire les essais**, sur des dictionnaires `GetManagedObjects` factices :
  - `test_disque_interne_ignore` : bus vide, ou `HintSystem` vrai sur le bloc ou une de ses partitions → `{}`
  - `test_cle_annoncee` : actions `[("default", "Ouvrir"), ("retirer", "Retirer"), ("formater", "Formater")]`
  - `test_disque_externe` : `MediaRemovable` faux, `Removable` vrai → pas de `formater`
  - `test_cle_protegee` : `ReadOnly` vrai → pas de `formater`
  - `test_cle_chiffree_ou_vierge` : `retirer` et `formater` seulement ; le corps dit « chiffrée » ou « illisible »
  - `test_lecteur_sans_support` : `MediaAvailable` faux ou taille nulle → `{}`
  - `test_nom_exfat` : « Photos de vacances » → 11 caractères au plus ; `""` et `"///"` → « CLE USB »
  - `test_taille` : `16008609792` → « 14,9 Go », la même unité que la fiche
- [ ] **Les lancer** : `make test T=dunei_volumes`, échec attendu (fonctions absentes)
- [ ] **Écrire les fonctions**, puis relancer : tout passe
- [ ] **Commit** : `Volumes amovibles : décisions du service (L3-07)`

### Task 2: le service

**Files:** Modify `config/bin/dunei-volumes`, `tests/test_dunei_volumes.py`.

**Interfaces — Consumes:** celles de la tâche 1. **Produces:** `Volumes(systeme: Gio.DBusConnection, session: Gio.DBusConnection,
ouvrir: Callable[[str], None], delais: dict)` ; `principal() -> int`. Étapes : `presente`, `ecriture`, `prete`, `occupee`, `confirmer`,
`formatage`, `formatee`, `arrachee`, `echec`.

- [ ] **Écrire les essais**, contre un faux `udisks2` et un faux serveur de notifications exportés par Gio sur un `dbus-daemon` privé
  (`--config-file` minimal, adresse passée au service ; il est tué par groupe de processus à la fin) :
  - `test_branchement_sans_montage` : une notification, aucun appel à `Mount`
  - `test_ouvrir` : `Mount` avec `noexec,nosuid,nodev`, `ouvrir` reçoit le point de montage, notification reposée avec `suppress-sound`
  - `test_retirer` : ordre `Unmount` de chaque volume, puis `PowerOff` ; « Tu peux retirer » seulement après le retour des deux
  - `test_lecteur_de_cartes` : `extinction` faux → pas de `PowerOff`
  - `test_occupee` : `Unmount` rend `DeviceBusy` → étape `occupee`, ni `force` ni `PowerOff`
  - `test_formater` : confirmation, puis `Unmount`, `Format("dos")`, `CreatePartitionAndFormat(…, "exfat", {"label": …})`, dans cet ordre
  - `test_confirmation_sans_effet` : annuler, 30 s écoulées (délai raccourci) ou carte fermée → aucun `Format`
  - `test_identite_changee` : autre clé au même chemin pendant la confirmation → aucun `Format`
  - `test_arrachee`, `test_arrachee_pendant_formatage`, `test_ejectee_ailleurs`, `test_deux_cles`, `test_coque_redemarree`,
    `test_deja_branchee` (au démarrage du service : annoncée sans son) : comportements de la fiche et de Review Focus
- [ ] **Les lancer** : échec attendu
- [ ] **Écrire `Volumes`** : appels asynchrones sans borne de temps (une écriture peut durer), une seule opération à la fois par support ;
  relecture 500 ms après le dernier signal `InterfacesAdded`, `InterfacesRemoved` ou `PropertiesChanged` ; `replaces_id` d'une étape à l'autre ;
  `NameOwnerChanged` du serveur de notifications fait reposer les cartes ; ouverture par le même moyen que `dunei-capture`
- [ ] **Relancer** : tout passe
- [ ] **Commit** : `Volumes amovibles : service, retrait et formatage (L3-07, L3-08)`

### Task 3: l'installation

**Files:** Create `config/systemd/user/dunei-volumes.service` ; Modify `session.toml`, `paquets.toml` (`udisks2`, `exfatprogs` dans `session`),
`tests/test_deploy.py` si la liste des services y est figée.

- [ ] **Écrire l'unité** sur le modèle de `dunei-presse-papiers.service`, `ExecStart=%h/.local/bin/dunei-volumes`
- [ ] **Lancer** `make test T="deploy paquets dunei_volumes"` : tout passe
- [ ] **Poser** : JuneI lance `make paquets` (sudo), puis `make install` ; `systemctl --user is-active dunei-volumes` rend `active`
- [ ] **Formatage réel sur une image factice** : fichier de 256 Mo monté en boucle par `udisksctl loop-setup`, formaté par les mêmes appels que le
  service, relu par `lsblk -f` (exFAT, nom attendu), puis détaché. Aucun autre bloc n'est visé
- [ ] **Commit** : `Volumes amovibles : service de session et paquets (L3-07, L3-08)`

### Task 4: recette, documents et fusion

- [ ] **Recette de JuneI** avec une vraie clé au contenu sans importance : brancher, ouvrir, copier, retirer, formater, arracher
- [ ] **Documenter** : backlog (L3-07, L3-08), journal (D445 : notification plutôt que popover, choix de JuneI), notes de direction avec la
  prochaine étape, carnet (service, paquets, dépannage), bible (notification d'un support amovible) ; versions relues sur `origin/main`
- [ ] **Vérifier** : `make check` une fois, relecture finale de la branche, PR, contrôle vert, `gh pr merge <n> --merge`
