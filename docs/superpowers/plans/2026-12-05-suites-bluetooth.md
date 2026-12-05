# Suites du popover Bluetooth et recherche Wi-Fi partagée — plan d'implémentation

> **Pour les agents :** sous-skill requis : superpowers:subagent-driven-development (recommandé) ou
> superpowers:executing-plans, tâche par tâche. Les étapes se cochent (`- [ ]`).

**Objectif :** solder L2-57 (suites du popover Bluetooth) et L2-53 (recherche Wi-Fi partagée) sans changer l'aspect des
popovers, hors de la couleur d'échec et de la marque du curseur pendant une recherche.

**Architecture :** l'exécutable d'appairage devient chef de son groupe, nettoie au signal et lie `bluetoothctl` à sa
vie ; la coque le lance lié à elle. `bluetooth.js` reconnaît l'entrée d'un micro. `EtatBluetooth` suit l'`ObjectModel`
et purge l'oubli. Le popover Bluetooth fige ses deux listes au survol. `Activite` se garde de la destruction et anime sa
couleur. `Jonction` porte la relance du balayage Wi-Fi pour ses deux vues.

**Technologies :** QML de Quickshell 0.3.1 (`Quickshell.Bluetooth`, `Quickshell.Io.Process`, `ObjectModel`), sh,
`bluetoothctl`, `busctl`, `setpriv` et `setsid` (util-linux), unittest de Python.

**Fiche :** `docs/superpowers/specs/2026-12-05-suites-bluetooth-design.md` (version 1.1). Chaque exécutant lit la fiche
et ce plan.

## Contraintes globales

- Chaque fonction porte un commentaire en phrases complètes : titre, rôle, entrées, sorties, erreurs, dépendances.
  Les en-têtes de fichier suivent les changements (rôle, dépendances).
- Lignes de moins de 120 colonnes, QML, JS, sh et Python.
- `generated/` ne s'édite jamais à la main.
- Chaque commit se termine par la ligne `Co-Authored-By` du modèle qui l'a écrit.
- La coque en service sur `caladan` lit le dépôt (`~/.config/quickshell/dunei` → `~/DuneI/coque`) : chaque commit
  laisse une coque qui se charge sans erreur. Une bibliothèque `.pragma library` modifiée n'est relue qu'au
  redémarrage de `dunei-coque`.
- Tests ciblés en cours de tâche : `python -m unittest tests.<module>.<Classe>.<test> -v` pour un test,
  `make test T="<modules>"` pour un module (`T="bluetooth bluetooth_appairer"`). Suite complète une seule fois, à la
  tâche 7.
- Un test qui lance l'exécutable d'appairage tue son groupe de processus en fin de test, même en échec : sinon des
  orphelins atteignent les vrais outils.
- Tout changement visible s'anime au ressort ; aucun saut brut.
- Aucun essai sur le vrai Bluetooth de `caladan` en dehors de la recette de Nicolas.

## Points de vigilance

1. **Pointeur posé sur le bouton de recherche Bluetooth pendant la recherche.** Les listes ne doivent pas se figer :
   seul le survol des deux `Flickable` fige, jamais celui des en-têtes ni du bouton. Test en tâche 5.
2. **Exécutable lancé d'un terminal**, donc déjà chef de groupe. Il ne se relance pas et garde Ctrl-C et son code de
   sortie. Test en tâche 1.
3. **Appareil oublié dont l'échec est affiché.** Le message disparaît avec la ligne. Test en tâche 5.
4. **Casque en profil mains libres**, avec une entrée et pas encore de sortie. Il n'est pas prêt ; seul un micro l'est
   par son entrée. Test en tâche 2.
5. **Commande d'appairage introuvable derrière `setpriv`.** L'échec arrive toujours : « Appairage impossible », sans
   ligne bloquée. Test en tâche 3.

---

### Tâche 1 : exécutable d'appairage

**Fichiers :**
- Modifier : `config/bin/dunei-bluetooth-appairer`
- Tester : `tests/test_bluetooth_appairer.py`

**Interfaces :**
- Ne consomme rien.
- Produit la même ligne de commande : `dunei-bluetooth-appairer <adresse> <auto|bredr|le>`, avec les mêmes codes 0, 1,
  2 et 64. S'y ajoutent les codes 130, 143 et 129 après INT, TERM et HUP.

- [ ] **Étape 1 : adapter les faux.**
  - Le faux `bluetoothctl` écrit, au démarrage de sa session (hors `info`), `$$` dans `$FAKE_DIR/pid_btctl` et `$PPID`
    dans `$FAKE_DIR/pid_script`.
  - `lancer()` lance l'exécutable avec `start_new_session=True` et garde son `Popen`.
  - Une méthode `lancer_fond(*args, **env) -> subprocess.Popen` sert aux interruptions.
  - `tearDown` tue le groupe de chaque processus lancé (`os.killpg(..., SIGKILL)`, erreurs ignorées), puis compte les
    processus vivants de la session (`/proc/*/stat`, champ 6) et échoue s'il en reste.

- [ ] **Étape 2 : écrire les tests qui échouent.** Chaque attente est bornée à 5 s.
  - `test_adresse_en_minuscules` : `lancer(BOSE.lower(), "bredr")` donne le code 0, et `commandes()` contient
    `f"pair {BOSE}"` et `f"connect {BOSE}"` (majuscules).
  - `test_interruption_sans_descendant` : pour INT, TERM et HUP, `lancer_fond(BOSE, "bredr", DUNEI_BT_RECHERCHE="30")`.
    Attendre `pid_btctl`, envoyer le signal au seul pid du script, puis vérifier :
    - le code de retour vaut 128 + numéro du signal ;
    - aucun processus vivant ne reste dans la session ;
    - le `TMPDIR` du test, dédié, est vide.
  - `test_sigkill_termine_les_descendants` : même départ. Envoyer SIGKILL au script ; en moins de 3 s, plus aucun
    processus vivant dans sa session, ni `bluetoothctl` ni le sous-shell écrivain.
  - `test_appelant_epargne` : lancer `sh -c '"$0" "$@"; echo "code $?" > "$FAKE_DIR/appelant"' <script> <adresse>
    bredr`, avec `start_new_session=True`. Le script n'est donc pas chef de groupe. Attendre `pid_script`, puis
    vérifier :
    - le groupe du script (`os.getpgid`) diffère de celui de l'appelant ;
    - après un TERM au script, `appelant` contient `code 143` : l'appelant a survécu et reçu le code.
  - `test_chef_de_groupe_ne_se_relance_pas` : lancé avec `start_new_session=True`, le pid du script lu dans
    `pid_script` est celui du `Popen`.

- [ ] **Étape 3 : vérifier l'échec.**
  - Commande : `python -m unittest tests.test_bluetooth_appairer -v`.
  - Attendu : les cinq tests neufs échouent ; les neuf anciens passent.

- [ ] **Étape 4 : écrire le script.**
  - **Adresse.** Normalisée par `tr a-f A-F` juste après la validation, avant toute utilisation.
  - **Groupe.** S'il n'est pas chef de son groupe, le script se relance en place par `exec setsid --wait "$0" "$@"`.
    `setsid` n'a pas à forker un non-chef, donc le pid et le code de sortie sont gardés. Le moyen de lire son groupe
    est au choix (`ps -o pgid=` ou `/proc/$$/stat`), et l'outil va aux dépendances de l'en-tête.
  - **Piège.** `trap` sur INT, TERM et HUP : effacer le fichier temporaire, tuer les autres membres du groupe, puis
    `exit $((128 + n))`. Le piège EXIT reste pour la fin normale.
  - **Liaison.** La session est lancée par `setpriv --pdeathsig TERM bluetoothctl`.
  - **Écrivain.** Le sous-shell écrivain doit mourir avec le script, même tué par SIGKILL. Une voie : il vérifie avant
    chaque écriture et dans `attendre()` que son parent vit encore (`kill -0`), ou il est lancé lui aussi sous
    `setpriv --pdeathsig TERM`. Le choix revient à l'exécutant, pourvu que `test_sigkill_termine_les_descendants`
    passe.
  - **Fichier temporaire.** Il ne doit plus être recréé après le ménage.

- [ ] **Étape 5 : vérifier.**
  - Commandes : `python -m unittest tests.test_bluetooth_appairer -v`, puis `shellcheck
    config/bin/dunei-bluetooth-appairer`.
  - Attendu : quatorze tests au vert, aucun avertissement de shellcheck.

- [ ] **Étape 6 : commit.** Message : « Appairage Bluetooth : adresse en majuscules, groupe propre et nettoyage au
  signal (L2-57) ».

### Tâche 2 : micro Bluetooth dans `bluetooth.js`

**Fichiers :**
- Modifier : `coque/Bluetooth/bluetooth.js` (`ICONES`, `audioPret`)
- Modifier : `coque/Bluetooth/EtatBluetooth.qml:70-72` (`pret`)
- Modifier : la coque d'essai `coque/Bluetooth/essai/shell.qml`, si son appel d'`audioPret` doit transmettre l'icône
- Tester : `tests/test_bluetooth.py` (`BluetoothJsTest`), `tests/test_icones.py` si elle compte les correspondances

**Interfaces :**
- Produit `audioPret(noms, adresse, icone) -> bool`. Avec une icône `audio-input-*`, la fonction cherche le préfixe
  `bluez_input.<adresse, « : » en « _ »>.` ; avec toute autre icône, `bluez_output.<…>.`.
- `estConnecte` ne change pas.
- `ICONES["audio-input-microphone"] = "microphone-sensitivity-high"`, nom existant qui dessine le glyphe `microphone`.
  La correspondance `[audio] "audio-input-microphone" = "laptop"` ne change pas.

- [ ] **Étape 1 : tests qui échouent** (`test_audio_pret`, `test_icone_appareil`, `test_est_connecte`).
  - `audioPret(["bluez_input.4C_87_5D_A2_58_8A.0"], BOSE, "audio-input-microphone")` donne vrai.
  - Avec l'icône `"audio-headset"`, le même appel donne faux. C'est l'ancien test `:83`, désormais explicite.
  - `audioPret(["bluez_output.4C_87_5D_A2_58_8A.1"], BOSE, "audio-input-microphone")` donne faux.
  - `iconeAppareil("audio-input-microphone")` donne `"microphone-sensitivity-high"`.

- [ ] **Étape 2 : vérifier l'échec.** Commande : `python -m unittest tests.test_bluetooth.BluetoothJsTest -v`.

- [ ] **Étape 3 : implémenter.**
  - `audioPret` reçoit l'icône.
  - `pret(a)` passe `a.icon`.
  - Les commentaires des deux fonctions disent la règle : un micro par son entrée, tout autre appareil audio par sa
    sortie.

- [ ] **Étape 4 : vérifier.** Commande : `make test T="bluetooth icones"`. Attendu : vert.

- [ ] **Étape 5 : commit.** Message : « Bluetooth : un micro est connecté par son entrée PipeWire (L2-57) ».

### Tâche 3 : `EtatBluetooth`, lancement lié, oubli purgé, suivi par l'`ObjectModel`

**Fichiers :**
- Modifier : `coque/Bluetooth/EtatBluetooth.qml`, `coque/Bluetooth/bluetooth.js` (`indexer`)
- Modifier : `coque/Bluetooth/essai/shell.qml`, `coque/Bluetooth/essai/popover/shell.qml` (`mesurer`)
- Tester : `tests/test_bluetooth.py` (`BluetoothJsTest`)

**Interfaces :**
- Consomme `audioPret(noms, adresse, icone)` (tâche 2).
- Produit :
  - `readonly property var lien: ["setpriv", "--pdeathsig", "TERM"]`, préfixé dans `appairer()` :
    `command: lien.concat(commandeAppairage, [adresse, transport])`. `commandeAppairage` garde sa valeur et ses
    surcharges d'essai.
  - `indexer(appareils) -> objet` dans `bluetooth.js`, fonction pure : `adresse → appareil`, appareils nuls écartés ;
    et `readonly property var parAdresse: Bt.indexer(appareils)` dans `EtatBluetooth`.
  - `oublier(appareil)` appelle `oublierConnexion(appareil.address)` avant `forget()`.
  - L'`Instantiator` de suivi prend pour modèle `etat.adaptateur?.devices ?? null` ; son délégué reçoit
    `required property var modelData`, comme aujourd'hui.

- [ ] **Étape 1 : tests qui échouent.**
  - `test_oubli_purge_la_connexion` : `basculer(faux)` sur un appareil non prêt, puis `oublier(faux)` et
    `verifierConnexions(Date.now() + 30000)`. Aucun `echec` n'est émis, et `connexions` est vide.
  - `test_appairage_lie_a_la_coque` : la commande du `Process` créé commence par `setpriv --pdeathsig TERM`.
  - `test_executable_introuvable` reste vert derrière `setpriv` (point de vigilance 5). Le code reçu peut devenir 127
    venu de `setpriv` au lieu du repli : le test vérifie l'échec « Appairage impossible » et la fin de l'appairage, pas
    le chemin.
  - `test_indexer` : `indexer([{address: "A"}, null, {address: "B"}])` a exactement les clés `A` et `B`.

- [ ] **Étape 2 : vérifier l'échec.** Commande : `python -m unittest tests.test_bluetooth.BluetoothJsTest -v`.

- [ ] **Étape 2 bis : mesure de départ**, avant tout changement de cette tâche.
  - Ajouter à `coque/Bluetooth/essai/popover/shell.qml` une IPC `mesurer()`, commentée. Elle charge 80 faux appareils,
    dont 70 anonymes, change cent fois le nom d'un appareil nommé, puis rend
    `{ reevaluations, ms }`, c'est-à-dire le nombre de réévaluations de `panneau.tri` et le temps cumulé.
  - Noter les chiffres dans le rapport de tâche. La tâche 5 refait la mesure à l'arrivée.

- [ ] **Étape 3 : implémenter** les quatre changements des interfaces. `connecte` lit `appareils` comme aujourd'hui.

- [ ] **Étape 4 : vérifier.** Commande : `make test T=bluetooth`. Attendu : vert, et `test_etat_reel_se_charge` sans
  avertissement au journal.

- [ ] **Étape 5 : commit.** Message : « Bluetooth : appairage lié à la coque, oubli purgé, suivi par l'ObjectModel
  (L2-57) ».

### Tâche 4 : `Activite`, garde à la destruction et couleur au ressort

**Fichiers :**
- Modifier : `coque/Composants/Activite.qml` (`repos`, `pose`, `onRunningChanged` de `cycle`, couleur des grains)
- Modifier : la coque d'essai des composants qu'emploie `CoqueComposantsTest`
- Tester : `tests/test_coque_composants.py`

**Interfaces :**
- Produit : la couleur des grains suit `activite.accent` par un `ColorSpring` (le même type que `BoutonIcone`) : passer
  de `active` à `activeMuted`, et retour, s'anime. Aucune propriété publique neuve.

- [ ] **Étape 1 : reproduire.**
  - Écrire `test_activite_detruite_en_marche`. Une IPC neuve, `activiteDetruire()`, crée une `Activite` visible et en
    marche dans un conteneur, la masque (arrêt des animations, donc `onRunningChanged`), puis détruit le conteneur dans
    la même passe.
  - Le test attend deux images, puis vérifie que `self.journal()` ne contient ni `Cannot read` ni `TypeError`.
  - Si l'avertissement ne se reproduit pas, essayer la destruction pendant le raccord (`Binding … delayed`), puis le
    consigner dans le rapport de tâche avant d'écrire la garde.

- [ ] **Étape 2 : test de la couleur au ressort.** `test_activite_couleur_au_ressort` : la couleur lue dans la même
  passe que le passage à `inactif` (une IPC qui change puis lit, comme `puisLire` des autres coques d'essai) vaut encore
  `active` : pas de saut. Elle rejoint ensuite `activeMuted` en moins de 2 s. `test_activite` attend la fin du ressort
  avant de comparer `lire()[4]`.

- [ ] **Étape 3 : vérifier l'échec.** Commande : `python -m unittest tests.test_coque_composants.CoqueComposantsTest -k
  activite -v`.

- [ ] **Étape 4 : implémenter.**
  - `repos`, `pose` et le gestionnaire `onRunningChanged` se gardent d'un `activite` ou d'un `grain` nul. Rendre une
    pose neutre `[1, 0]` suffit, puisque l'objet disparaît.
  - Les grains lisent la valeur du `ColorSpring`.

- [ ] **Étape 5 : vérifier.** Commande : `make test T=coque_composants`. Attendu : vert.

- [ ] **Étape 6 : commit.** Message : « Activite : garde à la destruction, couleur des grains au ressort (L2-57) ».

### Tâche 5 : popover Bluetooth

**Fichiers :**
- Modifier : `coque/Bluetooth/PopoverBluetooth.qml`
- Modifier : `coque/Bluetooth/essai/popover/shell.qml`
- Modifier : `coque/Composants/Rangee.qml:41` (commentaire)
- Tester : `tests/test_bluetooth.py` (`PopoverBluetoothTest`)

**Interfaces :**
- Consomme `parAdresse` (tâche 3) et le ressort de couleur d'`Activite` (tâche 4).
- Produit :
  - `BoutonIcone` expose `readonly property bool sousCurseur: etat.sousCurseur`.
  - `panneau.survolListes`, booléen, vaut `survolMes.hovered || survolProches.hovered`. Ce sont deux `HoverHandler`,
    un par `Flickable` et nulle part ailleurs.
  - `gel` des deux `Liste` : `panneau.deplie !== "" || (panneau.survolListes && !panneau.occupe)`.

- [ ] **Étape 1 : préparer la coque d'essai.**
  - Le faux `pret(a)` se garde d'un appareil nul.
  - IPC neuves :
    - `survoler(nom)`, copiée de `coque/Reseau/essai/popover/shell.qml:257`. Un nom vide sort du panneau, et
      `"recherche"` vise le bouton de recherche.
    - `ajouter(nom, adresse)`, qui ajoute un faux appareil nommé et non appairé.
    - `echouer(adresse)`, qui émet `faux.echec(adresse, "Appairage impossible")`.
    - `activiteRecherche()`, qui rend `{ couleur, active, sourdine }` à partir des jetons `states` du rôle.

- [ ] **Étape 2 : tests qui échouent.**
  - `test_listes_figees_au_survol` : survoler la ligne « Souris », `ajouter("Clavier", …)`. Les clés de
    « Appareils à proximité » ne changent pas, et la hauteur des deux listes non plus. `survoler("")` : « Clavier »
    paraît.
  - `test_survol_du_bouton_ne_fige_pas` (point de vigilance 1) : survoler `"recherche"`, ajouter ; l'appareil paraît.
  - `test_gel_leve_par_une_ligne_occupee` : survoler, lancer un appairage (ligne occupée), ajouter ; l'appareil paraît.
  - `test_echec_en_couleur_d_erreur` : `echouer(adresse)` ; la couleur du message est `Theme.color.error`.
  - `test_oublier_efface_l_echec` (point de vigilance 3) : un échec sur un appareil appairé, puis « Oublier » ; il ne
    reste aucune entrée dans `panneau.erreurs` pour cette adresse.
  - `test_recherche_reste_au_tab` : pendant une recherche, Tab s'arrête sur `boutonRecherche`, et Entrée n'y lance
    rien (`etat.recherche` reste vrai, aucune relance au journal).
  - `test_grains_en_sourdine_hors_du_curseur` : pendant une recherche, sans curseur, la couleur rejoint `sourdine` ;
    le curseur du clavier sur le bouton, elle rejoint `active`.
  - Chaque test de la classe finit par vérifier que `self.journal()` ne contient pas `Cannot read`.

- [ ] **Étape 3 : vérifier l'échec.** Commande : `python -m unittest tests.test_bluetooth.PopoverBluetoothTest -v`.

- [ ] **Étape 4 : implémenter.**
  - **Gel.** Les deux `HoverHandler` et la formule de `gel`. L'en-tête « Mes appareils » lit l'ordre figé de
    `listeMes` (`ordre.length > 0`), et non plus `tri`.
  - **Échec.** Message en `Theme.color.error`. L'en-tête du popover (`:23`) et le commentaire de `Rangee.qml:41`
    disent « couleur d'erreur ».
  - **Oubli.** `panneau.oublier(a)` efface aussi `erreurs[a.address]`.
  - **Index.** `appareil(cle)` lit `etat.parAdresse[cle] ?? null`.
  - **Bouton de recherche.** `arret: true`, et l'activation est ignorée pendant la recherche (`relancer()` la garde
    déjà, à vérifier). Pas de plaque au survol pendant la recherche, comme D335.
  - **Grains.** Un `Item` porteur de `property bool dnInactive: !boutonRecherche.sousCurseur` entoure la seule
    `Activite` de recherche, pour que le bouton n'en hérite pas (`Etats.herite` lit les parents).

- [ ] **Étape 5 : vérifier.** Commande : `make test T="bluetooth barre"`. Attendu : vert.

- [ ] **Étape 6 : mesure d'arrivée.** `mesurer()` (tâche 3, étape 2 bis) une fois les tâches 3 et 5 faites. Les deux
  paires de chiffres vont dans le rapport de tâche, pour le journal.

- [ ] **Étape 7 : commit.** Message : « Popover Bluetooth : listes figées au survol, échec en rouge, recherche au
  clavier (L2-57) ».

### Tâche 6 : recherche Wi-Fi dans `Jonction` (L2-53) et grains en sourdine dans le popover réseau

**Fichiers :**
- Modifier :
  - `coque/Reseau/Jonction.qml`
  - `coque/Reseau/PopoverReseau.qml` (`balayage`, `reinitialiser`, `rechercher`, `onReseauxChanged`, `finBalayage`,
    `BoutonIcone`, `Activite` de recherche)
  - `coque/Reseau/PageWifi.qml` (`balayage`, `rechercher`, `onReseauxChanged`, `finBalayage`)
  - la coque d'essai `coque/Reseau/essai/jonction/shell.qml`
- Tester : `tests/test_reseau.py`

**Interfaces :**
- Consomme le ressort de couleur d'`Activite` (tâche 4).
- Produit dans `Jonction` :
  - `property bool rechercheEnCours: false` ;
  - `rechercher(): void`, qui passe `rechercheEnCours` à vrai, réarme la borne si elle est non nulle, puis
    `etat.executer(["device", "wifi", "rescan"])` ;
  - `finirRecherche(): void`, qui repasse à faux et arrête la borne ;
  - `actualiser()`, qui appelle aussi `finirRecherche()` ;
  - un `Timer` de borne (`Theme.motion?.delays?.scan ?? 0`), avec `import "../Theme"`.
- Les vues gardent `balayage` en alias de `jonction.rechercheEnCours`, si les tests existants le lisent, et appellent
  `jonction.rechercher()`.
- `reinitialiser()` du popover appelle `jonction.finirRecherche()`.

- [ ] **Étape 1 : tests qui échouent.**
  - `JonctionTest.test_relance_et_borne` : `rechercher()` donne `rechercheEnCours` vrai et la relance au journal du
    faux exécuteur. Après `delays.scan`, la valeur est fausse. Une nouvelle relance suivie d'`actualiser()` donne
    faux aussitôt.
  - `test_grains_en_sourdine_hors_du_curseur_reseau`, dans le popover réseau : la même assertion qu'à la tâche 5.

- [ ] **Étape 2 : vérifier l'échec.** Commande : `python -m unittest tests.test_reseau.JonctionTest -v`.

- [ ] **Étape 3 : implémenter.**
  - Déplacer l'état et la relance dans `Jonction`, et retirer les copies des deux vues.
  - L'interface reste dans les vues, et D326 et D335 tiennent à l'identique.
  - Dans le popover réseau, `BoutonIcone` expose `sousCurseur`, et un `Item` porteur de `dnInactive` entoure
    l'`Activite` de recherche, comme à la tâche 5.

- [ ] **Étape 4 : vérifier.** Commande : `make test T=reseau`. Attendu : vert, y compris
  `test_recherche_montre_l_activite`, `test_recherche_bornee`, `test_actualiser_garde_le_focus` et
  `test_actualiser_sans_plaque_au_survol_pendant_la_recherche`.

- [ ] **Étape 5 : commit.** Message : « Réseau : la relance du balayage Wi-Fi passe dans Jonction (L2-53) ».

### Tâche 7 : documentation, suite complète, recette

**Fichiers :**
- Modifier :
  - `docs/journal-decisions.md`
  - `docs/project_management/DuneI — Périmètre et backlog de la 1.0.md`
  - `docs/project_management/DuneI - Notes de Direction.md`
  - la bible et le carnet si besoin
- Pas de test neuf.

- [ ] **Étape 1 : relire les numéros.** Commande : `git fetch -q && git show origin/main:docs/journal-decisions.md |
  grep -o '^### D[0-9]*' | tail -1`. Partir du numéro suivant, D339 si `main` n'a pas bougé.

- [ ] **Étape 2 : journal.** Une section « 2026-12-05 — Suites du popover Bluetooth et recherche Wi-Fi partagée
  (L2-57, L2-53) », avec une décision par arbitrage. Chacune donne sa raison et la liste « Touché » de fin :
  - nettoyage C, et épreuves du 5 décembre ;
  - exécutable lié à la coque ;
  - suivi A, avec les chiffres de la mesure ;
  - recherche Wi-Fi dans `Jonction` ;
  - LE Audio reporté ;
  - compteur de recherche clos ;
  - couleur d'échec ;
  - gel commun au survol ;
  - bouton de recherche au Tab ;
  - grains en sourdine hors du curseur, décidé par Nicolas ;
  - glyphe du micro.

- [ ] **Étape 3 : backlog.**
  - L2-57 et L2-53 passent à « Fait ».
  - Une ligne neuve pour les écouteurs LE Audio, « à éprouver avec un appareil » : lot 3, au numéro libre suivant, relu
    sur `origin/main`.
  - Version en tête et table d'historique.

- [ ] **Étape 4 : bible.**
  - Chercher `warning`, « alerte » et « échec » au chapitre 7 et à l'annexe E.
  - Corriger si les échecs Bluetooth y sont en avertissement, et noter les grains en sourdine hors du curseur pour un
    bouton de recherche.
  - Version et historique.

- [ ] **Étape 5 : carnet.** Chercher `dunei-bluetooth-appairer`. S'il est décrit, ajouter le groupe propre, le piège et
  le lien à la coque ; version et historique.

- [ ] **Étape 6 : notes de direction.** Un paragraphe en fin d'« État d'avancement ». La recette y est encore en
  attente, et le dernier paragraphe nomme la prochaine étape.

- [ ] **Étape 7 : suite complète.**
  - Commandes : `make check && make test`.
  - Attendu : vert. Une unité « instable » est relancée seule et nommée dans le rapport.

- [ ] **Étape 8 : avant la recette.**
  - Redémarrer `dunei-coque`, puisque `bluetooth.js` a changé.
  - Vérifier par IPC que le popover Bluetooth s'ouvre.
  - Capturer le popover pendant une recherche, de jour et de nuit, et le comparer à l'écran de `main`.

- [ ] **Étape 9 : commit**, puis push et PR. La recette de Nicolas suit la liste de la fiche.

## Historique des versions

| Version | Date | Changement |
|---|---|---|
| 1.0 | 2026-12-05 | Premier plan, d'après la fiche 1.1 |
