# Déverrouillage par empreinte — conception (L2-37)

Version 1.0 — 2026-11-28

## Intention

Nicolas veut poser le doigt plutôt que taper sa phrase **à chaque moment où c'est possible**, le mot de passe restant
toujours un recours. Trois chemins sont concernés : le verrou de la coque (L2-22), l'île d'autorisation polkit de la
coque (L2-24) et `sudo` dans le terminal. La connexion n'en est pas un en pratique : greetd ouvre la session
automatiquement derrière la phrase du disque, que l'empreinte ne remplace jamais (D53). Le verrou de secours `hyprlock`
reçoit aussi l'empreinte, puisqu'il est un des moments où Nicolas peut avoir à s'authentifier.

D46 avait renvoyé l'empreinte à sa propre feature : une décision de sécurité ne se prend pas en passant. La présente
fiche est cette conception ; elle définit le chemin entier, ce que D46 reprochait à une activation partielle. La
conception soignée des écrans système (attente du doigt animée, illustrations) reste au lot 5 ; on ne livre ici que le
minimum lisible.

## Décisions de Nicolas

- Le doigt partout où c'est possible, avec repli sur le mot de passe à chaque fois (2026-11-28).
- Approche A pour le verrou : deux vérifications PAM en parallèle dans la coque (2026-11-28).
- Délai du doigt de 10 s dans l'île et dans `sudo` avant le mot de passe ; une phrase tapée pendant l'attente
  montre « Vérification » jusqu'à son envoi (2026-11-28).
- Le verrou ne montre rien du doigt au repos ; un doigt refusé fait paraître un glyphe d'empreinte sous la date, en
  `color.error`, avec la secousse du champ, puis le glyphe s'efface (option 2, 2026-11-28).

## Ce qui a été relevé sur caladan (2026-11-28)

- Lecteur Goodix MOC 27c6:6594 (comparaison sur la puce, huit posées par doigt, vingt modèles au plus), `fprintd`
  1.94.5, `libfprint` 1.94.100. Index droit enregistré ; index gauche à enregistrer par Nicolas. L'enregistrement de
  son propre compte passe par polkit (l'île a demandé la phrase).
- Banc jetable (`qs -p` dans le bloc-notes de la session, pile d'empreinte hors de `/etc`) :
  - doigt et mot de passe en parallèle : le doigt gagne, la vérification du mot de passe est abandonnée par `abort()`,
    `faillock` reste vide ;
  - doigt refusé (`max-tries=1`) : `PamResult.MaxTries`, `faillock` reste vide ;
  - quatre abandons suivis d'une relance immédiate : le lecteur est rendu à chaque fois ;
  - premier essai, trois secondes après la fin d'un enregistrement passé par polkit : `fprintd` refuse `Claim`
    (« Device was already claimed ») et PamContext rend `Error`. Une relance différée y répond.
- Piles d'essai posées à la main dans `/etc/pam.d/polkit-1` et `/etc/pam.d/sudo` (`auth sufficient pam_fprintd.so`
  après `pam_faillock preauth`) : `sudo true` et `pkexec true` réussissent au doigt. L'assistant de polkit, malgré son
  bac à sable (`RestrictAddressFamilies=AF_UNIX`, `ProtectSystem=strict`), atteint `fprintd`. Annuler l'île pendant
  l'attente du doigt ne compte pas dans `faillock` (`conv_err=die` de L2-24).
- L'île affiche déjà `supplementaryMessage` sous le champ, en anglais et tel quel ; Nicolas ne l'a pas remarqué. Une
  réponse tapée pendant l'attente du doigt est ignorée, `soumettre` exigeant `isResponseRequired`.
- Les messages de `pam_fprintd` sont traduits selon la langue du processus : on ne les compare jamais en texte.
- `pam_fprintd` : `max-tries` (3 par défaut), `timeout` (30 s par défaut, négatif = sans limite). Délai écoulé, lecteur
  absent, aucun doigt enregistré, session distante : `PAM_AUTHINFO_UNAVAIL`, soit `PamResult.Error` dans Quickshell.
  Il ne touche pas à `faillock` ; une session ssh le saute d'elle-même. Ctrl+C dans `sudo` passe au mot de passe.

## Buts

1. Verrou : le doigt déverrouille à tout moment, sans toucher au champ ; taper reste possible à tout moment.
2. Île polkit : le doigt suffit ; la ligne dit « Doigt ou mot de passe » ; une phrase tapée pendant l'attente du doigt
   est gardée et soumise dès que polkit la demande.
3. `sudo` : le doigt suffit, avec un délai court avant le mot de passe.
4. Secours `hyprlock` : le doigt y déverrouille aussi.
5. Sécurité : un compte bloqué par `faillock` refuse aussi le doigt ; un doigt refusé ne compte pas parmi les cinq
   essais ; aucune vérification hors de PAM.

## Hors périmètre, et échecs à éviter

- Hors périmètre : l'ouverture du disque (D53), l'interface de l'enregistrement des doigts (Paramètres, plus tard),
  l'animation d'attente du doigt (lot 5), la connexion greetd.
- Échecs : une session vue pendant la vérification ; un mot de passe tapé perdu ; un doigt qui « ne fait rien » sans
  retour ; un lecteur laissé réclamé après le déverrouillage ; une relance en rafale qui inonde le journal ; un échec
  `faillock` inscrit par l'abandon de la vérification perdante.

## Approches

- **A. Deux vérifications PAM en parallèle dans la coque (retenue par Nicolas).** Le PamContext du mot de passe reste
  tel quel ; un second, sur une pile qui ne contient que l'empreinte, tourne en même temps. Voie native de Quickshell,
  suivie par DankMaterialShell, caelestia et end-4 ; éprouvée au banc ci-dessus.
- **B. D-Bus direct vers `fprintd`**, comme hyprlock. Gère mieux la veille, mais demande un programme auxiliaire
  (Quickshell n'a pas de client D-Bus en QML) et saute les contrôles de compte. Écartée ; reprise seulement si A bute
  sur la veille à l'essai.
- Pour polkit et `sudo`, la pile est séquentielle : `pam_fprintd` en `sufficient` avant `pam_unix`, seule voie tenable.
  Écarté : `pam-fprint-grosshack` (AUR, non maintenu depuis 2022, retours mitigés) qui ferait le parallèle pour `sudo`.

## Conception

### Piles PAM, posées par `systeme/`

`make install` copie déjà tout `systeme/` sous la racine (D-L2-24). Trois fichiers :

- **`systeme/etc/pam.d/dunei-empreinte`** (nouveau) : pile du doigt du verrou.
  ```
  auth     required  pam_faillock.so  preauth
  auth     required  pam_fprintd.so   max-tries=1 timeout=-1
  account  required  pam_permit.so
  ```
  `preauth` fait respecter un blocage `faillock` sans compter les doigts manqués. `max-tries=1` rend la main à
  chaque refus, pour que la coque l'affiche et relance. `timeout=-1` évite une relance périodique au repos.
- **`systeme/etc/pam.d/polkit-1`** : une ligne après `pam_faillock preauth` :
  `auth sufficient pam_fprintd.so max-tries=2 timeout=10`. Le contrôle de dérive de `deploy.py` (`_pile_auth`,
  comparaison avec `system-auth`) doit ignorer les lignes `pam_fprintd.so`, sans quoi il signalerait une dérive à
  chaque installation.
- **`systeme/etc/pam.d/sudo`** (nouveau, remplace celui d'Arch) : la pile d'Arch précédée de
  `auth required pam_faillock.so preauth` et `auth sufficient pam_fprintd.so max-tries=2 timeout=10`, avec l'en-tête
  « Posé par DuneI » des autres fichiers. Le `preauth` en double avec celui de `system-auth` est sans effet. Une
  pile `sudo` cassée se répare par `pkexec`, dont la pile est distincte ; un test vérifie que le fichier du dépôt
  garde `include system-auth` pour auth, account et session, et que `pam_fprintd` y est en `sufficient`.

### Le verrou : `coque/Verrou/`

- **Composant neuf `Empreinte.qml`**, à côté de `Saisie.qml` : un PamContext sur `dunei-empreinte`
  (`configDirectory` « /etc/pam.d »). Propriétés d'entrée : `actif` (la vérification doit tourner). Signaux de
  sortie : `reconnu()` et `refuse()`. Rien d'autre n'en sort : l'interface ne connaît pas PAM.
  - Démarre quand `actif` devient vrai, s'arrête (`abort()`) quand il devient faux.
  - `Success` → `reconnu()`. `MaxTries` (doigt refusé, observé au banc) → `refuse()` puis relance immédiate.
  - `Failed` : c'est `pam_faillock preauth` qui refuse, le compte étant bloqué ; aucun doigt n'a été lu. Pas de
    glyphe ; relance après `motion.delays.empreinteBlocage` (60 s, jeton neuf), sans boucle. Le blocage se dit déjà
    par le chemin du mot de passe (message de PAM sous le champ). Choix de Claude.
  - `Error` → relance après `motion.delays.empreinteRelance` (1 s, jeton neuf). Trois `Error` consécutives dont
    l'écart à la précédente est sous 2 s (même esprit que `rafale` de L2-24) arrêtent les relances jusqu'au prochain
    verrou : pas de doigt enregistré, pas de lecteur, ou lecteur en panne. Le mot de passe reste. Une touche, un
    mouvement du pointeur ou la reprise après une veille relancent une fois l'empreinte arrêtée, pour qu'un lecteur
    resté réclamé (cas observé au banc) ne laisse pas le doigt mort jusqu'au prochain verrou. Choix de Claude.
  - Aucun message de PAM n'est affiché ni comparé.
- **`Verrou.qml`** active `Empreinte` seulement quand le verrou de session est acquis et la surface posée (le même
  moment où `Saisie` devient `pret`), et la désactive dès que le déverrouillage commence. Un `reconnu()` ne peut donc
  pas arriver avant que la session soit cachée ; s'il arrive pendant la remontée, il est ignoré. `reconnu()` mène exactement au même chemin que le succès du mot de passe ; il interrompt une
  vérification de mot de passe en cours (`Saisie` reçoit un `abandonner()` qui appelle `pam.abort()` et vide le
  texte). Réciproquement, un succès du mot de passe désactive `Empreinte`.
- **Pendant une vérification de mot de passe**, l'empreinte continue : le premier qui réussit l'emporte.
- **Refus du doigt** : sous la date (sous le média s'il y en a un, au-dessus du champ), un glyphe Phosphor bold
  `fingerprint`, ajouté à `icones/correspondances.toml` dans une section `[verrou]` (nouvelle ; les sections sont des
  regroupements de lecture, le constructeur vérifie comment `make phosphor` et la coque les consomment, comme pour
  `[deconnexion]`) et généré par `make phosphor`.
  Taille : celle du glyphe de rangée la plus proche dans les jetons (`reglages.medallionGlyph`, 18 px, à confirmer à
  l'écran contre l'échelle de l'horloge) ; couleur `color.error` (couleurs par jetons, aucune teinte calculée).
  Apparition en fondu (`fondu`), même secousse que les points refusés, maintien `motion.delays.verrouRefus` (900 ms),
  puis disparition en fondu. Un nouveau refus pendant l'affichage relance la secousse et le maintien. Mouvement
  réduit : fondu seul, sans secousse, comme le champ.
- **Plusieurs écrans** : une seule `Empreinte` pour la session ; le glyphe paraît sur chaque écran, comme le champ.
- **Veille** : aucun traitement particulier au premier jet. `fprintd` interrompt lui-même la vérification à la
  suspension ; l'`Error` qui en revient relance après 1 s. Si l'essai montre un lecteur occupé après la reprise
  (cas de hyprlock, PR #514), on ajoutera une pause sur `PrepareForSleep` de logind. Couvercle fermé sans écran
  externe : la machine dort (`HandleLidSwitch=suspend`) ; couvercle fermé docké : le lecteur attend, sans effet
  visible, le mot de passe reste.

### L'île d'autorisation : `coque/Autorisation/`

- **Ligne d'état** (`autorisation.js`, `ligne`) : dans l'état `saisie`, sans échec, si la demande attend le doigt
  (un `supplementaryMessage` non vide, non erreur, alors que `isResponseRequired` est faux), la ligne dit
  « Doigt ou mot de passe ». Le message anglais de PAM n'est plus montré tel quel. Un message d'erreur de PAM
  (`supplementaryIsError`) dans cette phase donne « Empreinte non reconnue. » en `color.error`. Un seul libellé
  d'état, sans sous-titre (D181).
- **Phrase tapée pendant l'attente du doigt** : `soumettre` garde le texte (en mémoire de l'objet, jamais journalisé,
  comme aujourd'hui) si `isResponseRequired` est faux ; le champ montre l'état « Vérification » ; dès que
  `isResponseRequired` devient vrai, le texte gardé part à `flux.submit` et est effacé. Une annulation ou une fin de
  demande efface le texte gardé.
- Le reste de L2-24 est inchangé (identité, garde de frappe, essais restants lus dans `faillock`).

### `sudo`

Rien côté coque. Le terminal affiche « Place your finger on the fingerprint reader » (langue du terminal) ; après
deux refus ou 10 s, le mot de passe est demandé ; Ctrl+C y passe tout de suite.

### Le secours `hyprlock`

`config/hypr/hyprlock.conf` : `auth { fingerprint { enabled = true } }`, avec les messages de hyprlock traduits
en français par ses réglages `ready_message` et `present_message` (« Doigt ou mot de passe », « Lecture… »),
à vérifier dans la documentation de hyprlock 0.9. hyprlock passe par D-Bus, sans PAM ; c'est
accepté pour un secours, sa pile `hyprlock` restant celle du mot de passe.

### Documents

Journal : une décision pour l'ensemble (piles, approche A, option 2 du glyphe, secours hyprlock), qui clôt D46.
Backlog L2-37, carnet (section du verrou et enregistrement des doigts : `fprintd-enroll -f <doigt>`,
`fprintd-list`, `fprintd-delete`), bible (verrou : glyphe de refus ; île : libellé du doigt), notes de direction.

## Choix de Claude, à corriger au besoin

- `max-tries=2` pour polkit et `sudo` ; `timeout=-1` pour le verrou.
- La pile du doigt du verrou dans `/etc/pam.d`, appartenant à root, plutôt que dans le dépôt de la coque.
- Arrêt des relances après trois erreurs rapprochées, plutôt qu'un test `fprintd-list` préalable (dont la sortie est
  traduite et devrait être comparée en texte).
- Libellés « Doigt ou mot de passe » et « Empreinte non reconnue. ».
- Taille du glyphe de refus à 18 px, à juger à l'écran.
- Empreinte activée dans le secours `hyprlock`.

## Non éprouvé, à traiter au plan

- Le comportement après une mise en veille avec le verrou tenu (lecteur rendu ou occupé).
- Le doigt pendant qu'une vérification de mot de passe est en cours (course entre les deux).
- L'empreinte dans `hyprlock` 0.9.x sur ce lecteur.

## Vérification

- Tests unitaires : `_pile_auth` ignore `pam_fprintd` ; `ligne` de l'île dans la phase du doigt ; logique de relance
  et d'arrêt d'`Empreinte` (fonctions pures dans `verrou.js`).
- Banc imbriqué (mémoire « banc imbriqué ») pour le verrou avec un faux PAM : succès du doigt, refus, erreurs en chaîne.
- Sur caladan, avec Nicolas : verrou au doigt, refus visible, mot de passe toujours possible, veille puis doigt ;
  île au doigt, phrase tapée pendant l'attente ; `sudo` ; `faillock` vide après chaque essai.

## Historique des versions

| Version | Date | Changements |
|---|---|---|
| 1.0 | 2026-11-28 | Première version : approche A, option 2 du glyphe, piles éprouvées au banc |
