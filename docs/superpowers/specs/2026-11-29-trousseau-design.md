# L2-25 · Trousseau de secrets — conception

Version 0.3. Historique en fin de document.

## Intention

DuneI n'a aujourd'hui aucun fournisseur de l'API freedesktop Secret Service (`org.freedesktop.secrets`). Les outils
qui en dépendent se rabattent sur des fichiers en clair (le jeton de `gh` est écrit dans `~/.config/gh/hosts.yml`) ou
refusent de mémoriser (VS Code, applications Electron et Chromium, Nextcloud). Le disque n'est pas chiffré et la
session s'ouvre par connexion automatique (D49) : aucun mot de passe tapé à la connexion ne peut ouvrir un coffre.

L2-25 installe un coffre chiffré, ouvert une fois par démarrage, à la première utilisation, par le mot de passe de
session tapé dans l'îlot d'autorisation de la coque, le même que celui de polkit (L2-24). Les besoins visés sont le
jeton de `gh`, les identifiants de `git`, les futures clés SSH (L3-23 en amènera) et les futures applications
Electron ou Chromium.

## Objectifs

1. `gnome-keyring` fournit le Secret Service, activé par D-Bus, composant `secrets` seul.
2. La demande de mot de passe du trousseau (ouverture, création, phrase de passe d'une clé SSH) s'affiche dans l'îlot
   d'autorisation de la coque, en reprenant son code : forme, verre, secousse rouge à l'échec, Échap qui annule.
3. Taper son mot de passe au verrou (verrou de la coque ou secours `hyprlock`) ouvre le coffre au passage s'il était
   encore fermé.
4. `gcr-ssh-agent` est l'agent SSH de la session ; la phrase de passe d'une clé est gardée dans le coffre.
5. `gh` range son jeton dans le coffre (le jeton en clair disparaît de `hosts.yml`) ; `git` utilise
   `git-credential-libsecret` ; un `electron-flags.conf` porte `--password-store=gnome-libsecret`.

## Hors champ

- Le gestionnaire de mots de passe web : Firefox garde le sien dans son profil.
- Le chiffrement du disque, et toute ouverture du coffre au doigt : l'empreinte ne fournit aucune clé.
- Une interface pour parcourir ou modifier le coffre (seahorse ou équivalent) : ligne à venir si le besoin paraît.
- GPG : `pinentry` reste celui du paquet ; le brancher sur l'îlot (pinentry-gnome3 passe par le même prompter) est
  une extension possible, non faite ici.

## Anti-objectifs

- Une fenêtre GTK ou KDE étrangère à DuneI tant que la coque tourne.
- Un mot de passe qui transite par `qs ipc`, un argument de commande, un journal ou un fichier.
- Une annulation ou un abandon qui compte pour `faillock` (leçon de L2-37).
- Toucher à la connexion automatique (D49).

## Approches considérées

| | Approche | Bilan |
| --- | --- | --- |
| **A, retenue** | gnome-keyring 51.1 (extra) + pont qui possède `org.gnome.keyring.SystemPrompter` et rend la demande à l'îlot | Seule voie qui habille la demande, garde l'agent SSH et l'ouverture au verrou. Prix : un pont de sécurité à écrire et entretenir |
| B | gnome-keyring + fenêtre `gcr-prompter` GTK habillée par un thème | Rien à écrire, mais fenêtre étrangère une fois par démarrage, que la bible ne tient pas |
| C | oo7 0.7 (Rust, freedesktop) + le même pont | Jeune, sans agent SSH, et son module PAM n'agit qu'à `open_session` : pas d'ouverture au verrou. Reste une migration possible, le pont restant valable |
| écartées | kwallet6 / ksecretd, KeePassXC | Leur demande est une fenêtre interne au programme, non remplaçable |

Nicolas a choisi A le 29 novembre 2026, et l'ouverture « à la première utilisation » plutôt qu'un coffre sans mot de
passe ou l'abandon de la connexion automatique. Il a demandé de reprendre tel quel le design et le code de l'îlot
d'autorisation.

Références du repérage : protocole dans `gcr/org.gnome.keyring.Prompter.xml` et `gcr/gcr-system-prompter.c`
(gitlab.gnome.org/GNOME/gcr) ; pont de référence `wochap/nix-config`, `packages/shell-auth/src/prompter.rs` (Rust,
zbus, socket vers une coque Quickshell) ; `tacit-os/tacit`, `modules/ii/keyring/Keyring.qml`.

## Conception

### Le protocole

gnome-keyring, gcr-ssh-agent et pinentry-gnome3 ne dessinent pas leur demande : ils appellent le nom de bus de
session `org.gnome.keyring.SystemPrompter`, chemin `/org/gnome/keyring/Prompter`, interface
`org.gnome.keyring.internal.Prompter` (`BeginPrompting`, `PerformPrompt(callback, type, properties, exchange)`,
`StopPrompting`), et reçoivent la réponse par `org.gnome.keyring.internal.Prompter.Callback` (`PromptReady(reply,
properties, exchange)`, `PromptDone`). `type` vaut `password` ou `confirm`. Le mot de passe voyage chiffré
(`[sx-aes-1]`). Le premier qui possède le nom gagne ; sinon D-Bus active `gcr-prompter` (GTK3), qui reste le secours
quand la coque est absente.

### Le pont, `dunei-trousseau-prompter`

Programme Python (comme le reste du dépôt), construit sur `Gcr.SystemPrompter` de gcr-4 par PyGObject, qui gère
l'enregistrement du nom et l'échange chiffré : le pont n'implémente que l'interface `GcrPrompt` (propriétés reçues,
`prompt_password_async`, `prompt_confirm_async`, `close`). Il est lancé par la coque comme `Process` enfant, donc
il ne vit qu'avec elle et le nom se libère à sa mort.

Bifurcation, tranchée par l'épreuve réelle : si `GcrPrompt` ne s'implémente pas proprement sous PyGObject, le pont
reste en Python mais parle D-Bus directement (`Gio.DBusConnection`) et fait l'échange `[sx-aes-1]` avec
`python-cryptography` (extra) : Diffie-Hellman, HKDF-SHA256 et AES-128-CBC sont alors des appels de bibliothèque, sur le
modèle du pont Rust de wochap. Aucun langage nouveau n'entre au dépôt. Choix du constructeur.

Course au démarrage, acceptée : un client qui réclamerait le coffre avant que la coque ait lancé le pont ferait activer
`gcr-prompter`. La coque démarre avec la session, bien avant les applications de Nicolas ; le cas est jugé rare et
l'épreuve mesure le délai. Choix du constructeur.

Échanges avec la coque, ligne par ligne, en JSON, sur l'entrée et la sortie standard du processus :

- sortie du pont : `{"demande": "password"|"confirm", "titre", "message", "description", "avertissement",
  "nouveau": bool, "choix": libellé ou ""}`, puis `{"fin": true}` à `close` ;
- entrée du pont : `{"reponse": "<mot de passe>"}`, `{"confirme": true}` ou `{"annule": true}`.

Le mot de passe ne passe que par le tube anonyme entre la coque et son enfant : jamais par `qs ipc`, jamais en
argument, jamais journalisé ; le pont l'efface dès qu'il l'a remis à gcr. C'est un écart assumé à la règle de la fiche
polkit (« jamais passé par IPC »), qui visait l'IPC nommé et lisible par d'autres processus ; il entre au journal.

Une case « mémoriser » proposée par l'appelant (`choice-label`, celle de gcr-ssh-agent par exemple) n'est pas montrée
et vaut toujours vrai : une phrase de passe tapée est gardée dans le coffre (libellé sans blabla, D181).

### Le flux du trousseau et l'îlot

`Autorisation` reçoit déjà un flux abstrait par `surFlux(f)` (AuthFlow de polkit ou faux flux d'essai). Un nouveau
composant, `AgentTrousseau.qml`, tient le `Process` du pont et expose pour chaque demande un objet de même forme que
l'AuthFlow employé par `Autorisation` (`message`, `isResponseRequired`, `submit`, `cancelAuthenticationRequest`,
`supplementaryMessage`, `isCompleted`, `isCancelled`, signaux d'échec et de réussite), plus ce que polkit n'a pas : un
titre, et l'indication « nouveau mot de passe ». `Autorisation` est généralisé juste assez pour ces deux ajouts ; les
parties propres à polkit (choix de l'identité, lecture de `faillock`, règle `polkit-1`) ne jouent pas pour un flux du
trousseau. Le cadre et ses animations ne changent pas.

Textes, à valider à l'écran :

- ouverture : titre « Ouvrir le trousseau », message « <application> demande l'accès à tes secrets. » quand
  l'appelant la nomme, sinon le message reçu ; bouton « Ouvrir » ;
- création : la collection doit s'appeler « login » et porter le mot de passe de session, sans quoi l'ouverture au
  verrou échoue en silence. Elle naît donc par la voie PAM : après `make install`, Nicolas verrouille puis déverrouille
  une fois au mot de passe, et `pam_gnome_keyring` crée « login » quand elle manque (étape écrite au carnet, contrôlée
  par `make check` qui signale l'absence de `~/.local/share/keyrings/login.keyring`). L'îlot ne garde l'écran de
  création (`nouveau`) qu'en secours, si un client réclame un coffre avant cette étape : titre « Créer le trousseau »,
  message « Mot de passe de session », bouton « Créer », saisie demandée deux fois de suite dans le même champ, la seconde sous
  « Confirmer », deux saisies différentes donnant la secousse rouge et le retour à la première. L'épreuve réelle
  vérifie le nom de la collection que crée chacune des deux voies (choix du constructeur, pour éviter une vérification
  par PAM qui compterait pour `faillock`) ;
- phrase de passe d'une clé SSH : titre « Ouvrir la clé », message reçu ;
- mot de passe faux : gnome-keyring redemande avec un avertissement ; l'îlot le montre comme un échec (points rouges,
  secousse) puis rouvre le champ, sans compte d'essais restants ;
- `confirm` : titre et message reçus, boutons du cadre existants ;
- Échap ou fermeture : `{"annule": true}`, l'application reçoit un refus.

Deux demandes se succèdent sans se chevaucher : une demande de polkit et une du trousseau ne peuvent être ouvertes
en même temps ; la seconde attend la fin de la première (contrairement à deux demandes polkit, où la seconde
remplace la première). Sous le verrou, la demande attend la remontée du bloc, comme celles de polkit. Si le mot de
passe du verrou a ouvert le coffre entre-temps, la demande retenue s'affiche quand même et le mot de passe retapé
l'accorde : le cas est rare, et ni le pont ni la coque n'ont à suivre l'état des collections (choix du constructeur).

### Ouverture au verrou

La pile `systeme/etc/pam.d/hyprlock`, que lisent le verrou de la coque et `hyprlock`, reçoit `auth optional
pam_gnome_keyring.so` après `pam_faillock.so authsucc` : seul un mot de passe accepté l'atteint, et il ouvre la
collection « login » si le démon tourne. Le doigt n'y passe jamais (pile `dunei-empreinte`). Le contrôle de dérive de
`deploy.py`, qui compare la pile à `system-auth`, apprend cet écart. La pile de connexion (greetd) n'est pas touchée.
À éprouver sur le banc imbriqué : un échec de `pam_gnome_keyring` ne doit ni bloquer ni compter pour `faillock`.

### Session et configuration

- `paquets.toml` : `gnome-keyring` (tire `gcr` 3 pour le secours, `gcr-4` est déjà là).
- Démon : activation D-Bus de `org.freedesktop.secrets`, composants `secrets` seuls ; on vérifie qu'aucun autre
  fournisseur (notamment `org.kde.secretservicecompat` de kwallet, déjà installé) ne réclame le nom.
- `gcr-ssh-agent.socket` activé pour l'utilisateur, `SSH_AUTH_SOCK=$XDG_RUNTIME_DIR/gcr/ssh` dans l'environnement de
  session (mécanisme à choisir parmi ceux de uwsm et de L1-10).
- `git config --global credential.helper libsecret` posé par `make install` s'il n'y a pas déjà d'aide.
- `~/.config/electron-flags.conf` : `--password-store=gnome-libsecret`.
- Migration de `gh` : `gh auth login` refait une fois par Nicolas, puis contrôle que `hosts.yml` ne porte plus de
  jeton ; étape écrite au carnet, jamais automatique.
- Mise en marche : une clé de thème `trousseau.active`, comme `autorisation.active`, pour couper le pont et rendre la
  main à `gcr-prompter`.

## Erreurs et cas limites

- Pont mort ou absent : la coque le relance (reprises comme l'agent polkit), puis notifie ; entre-temps, D-Bus
  active `gcr-prompter` : la demande reste possible, en GTK.
- Coque redémarrée pendant une demande : le pont meurt avec elle, gnome-keyring voit le prompter disparaître et
  rend un refus ; l'application redemandera.
- Coffre ouvert au verrou puis demande : aucune demande, c'est le but.
- Mot de passe de session changé : la collection « login » garde l'ancien ; gnome-keyring ne suit que par `pam_sm_chauthtok`
  dans la pile `passwd`. Limite connue, écrite au carnet.

## Essais

- Tests unitaires du pont : traduction propriétés gcr → JSON, cycle demande, réponse, annulation, effacement du mot
  de passe, sur un faux `GcrPrompt` (sans démon).
- Essais QML de l'îlot avec un faux flux du trousseau (ouverture, création en deux saisies, échec, annulation,
  file d'attente avec polkit), dans le dossier `essai/` du module.
- Épreuve réelle, en premier : installer `gnome-keyring`, lancer le pont hors coque, `secret-tool store` doit lui
  remettre la demande et le mot de passe doit être déchiffré sous PyGObject (point jugé délicat par le repérage).
- Banc imbriqué pour la pile PAM du verrou (annoncer le risque faillock avant tout essai, mémoire « essais
  d'authentification »).
- Recette à l'écran par Nicolas.

## Laissé au constructeur

Découpage des fichiers du pont, emplacement de son unité ou de son script, forme exacte du faux flux, mécanisme
d'environnement pour `SSH_AUTH_SOCK`, nom des décisions au journal.

## Historique des versions

| Version | Date | Changement |
| --- | --- | --- |
| 0.3 | 2026-11-29 | Recette à l'écran validée : bouton « Créer » pendant la création, message du démon gardé en anglais, priorité à polkit ; socket du démon démarré à l'installation ; décisions D250 à D259 |
| 0.2 | 2026-11-29 | Relecture du constructeur : création de « login » par la voie PAM, bifurcation du pont, course au démarrage, demande retenue sous le verrou |
| 0.1 | 2026-11-29 | Première version, après le repérage et le choix de l'approche A |
