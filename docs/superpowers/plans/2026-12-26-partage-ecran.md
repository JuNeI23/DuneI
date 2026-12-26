# Partage d'écran et portails (L3-01 à L3-04) — plan de construction

> **Pour l'exécutant :** SOUS-COMPÉTENCE REQUISE : superpowers:executing-plans, tâche par tâche. Les étapes se cochent.

**But :** choisir dans la coque ce que l'on partage, et voir puis arrêter tout partage depuis la barre.

**Architecture :** le portail lance `dunei-partage`, qui transmet la demande à la coque par une prise Unix et rend sa
réponse. Le module `Partage` de la coque tient la prise, la scène de choix et la liste des partages en cours, lue dans
PipeWire. La zone réutilise le calque de la capture.

**Techniques :** Python 3 (bibliothèque standard), Quickshell 0.3.2 (`SocketServer`, `Socket`, `SplitParser`,
`Pipewire`), `xdg-desktop-portal-hyprland` 1.5.0, unittest.

**Fiche :** `docs/superpowers/specs/2026-12-26-partage-ecran-design.md`

## Contraintes globales

- Aucun partage par défaut : erreur, fermeture, coque tombée ou réponse inconnue valent un refus.
- Repli sur `hyprland-share-picker`, mêmes arguments et même environnement, si la prise manque ou si aucun accusé
  n'arrive en 2 s. Jamais de repli après l'accusé.
- La réponse au portail ne porte jamais le drapeau `r` : `[SELECTION]/<choix>`.
- Prise : `$XDG_RUNTIME_DIR/dunei-partage.sock`. Namespace de la scène : `dunei-attention-partage`.
- Couleurs, cotes et durées par jetons seulement ; tout changement visible s'anime ; aucune plaque ni aucun accent.
- Chaque fonction porte son commentaire complet (rôle, entrées, sorties, erreurs, dépendances).
- En cours de tâche, seuls les modules de test touchés ; la suite complète une fois, avant la PR.
- Aucun essai ne prend le clavier de JuneI ni ne touche aux portails en service : bus D-Bus privé.

## Protocole de la prise (fixé ici, commun aux tâches 1 et 2)

Une ligne JSON du script : `{"fenetres": [{"id", "classe", "titre", "adresse"}], "ecrans": [{"nom", "x", "y", "largeur",
"hauteur"}]}`. `id` est une chaîne décimale ; `adresse` est en hexadécimal minuscule sans `0x`, « » si le portail donne 0.
La coque répond `accuse`, puis une seule ligne : `refus`, `window:<id>`, `screen:<nom>` ou
`region:<nom>@<x>,<y>,<l>,<h>`.

## Points de vigilance

1. Prise restée d'une coque tuée : la coque suivante doit rouvrir la sienne (tâche 2).
2. Fenêtre choisie puis fermée avant l'envoi : refus, pas de partage d'une autre fenêtre (tâche 2).
3. Aucune fenêtre ouverte : la scène s'ouvre sur « Écran » (tâche 3).
4. Print pressé pendant le tracé d'une zone à partager : refus, et aucune capture écrite (tâche 4).
5. Deux partages simultanés : arrêter l'un laisse l'autre et le témoin (tâche 5).

---

### Tâche 1 : le script `dunei-partage`

**Fichiers :** créer `config/bin/dunei-partage`, `tests/test_dunei_partage.py`.

**Produit :** `lire_fenetres(liste: str) -> list[dict]`, `lire_ecrans(liste: str) -> list[dict]`,
`demander(prise: Path, demande: dict, delai: float = 2) -> str | None` (None = repli ; « refus » sinon par défaut),
`main() -> int`.

- [x] Écrire les tests, contre une fausse prise tenue par un fil :
  - `lire_fenetres("7[HC>]kitty[HT>]a [x] é[HE>]255[HA>]8[HC>]c[HT>][HE>]0[HA>]")` rend deux fenêtres, d'adresses `ff` et « ».
  - `lire_ecrans("5:eDP-1:0:0:1536:960;")` ; un nom contenant `:` ou `;` est lu par sa longueur en octets ; une liste
    tronquée rend les entrées complètes.
  - Réponse `screen:eDP-1` : sortie exacte `[SELECTION]/screen:eDP-1\n`, code 0.
  - `refus`, réponse inconnue (`screen:` compris), prise fermée après l'accusé : rien sur la sortie, code 1.
  - Prise absente, puis coque muette pendant `delai` : un faux `hyprland-share-picker` du `PATH` est exécuté et reçoit
    `--allow-token` et `XDPH_WINDOW_SHARING_LIST`.
  - Un choix rendu 3 s après l'accusé est accepté : aucun délai de garde après l'accusé.
- [x] Les voir échouer : `python -m unittest tests.test_dunei_partage`.
- [x] Écrire le script ; repli par `os.execvp`. Les voir passer.
- [x] Commit.

### Tâche 2 : la prise et la logique dans la coque

**Fichiers :** créer `coque/Partage/{qmldir,partage.js,EtatPartage.qml}`, `coque/Partage/essai/{logique,fenetre}/shell.qml`
et leurs liens, `tests/test_partage.py` ; modifier `coque/shell.qml` (réveil du singleton, refus au verrouillage).

**Consomme :** le protocole ci-dessus ; `Applications.toplevels()` ; `Overlays.verrou`.

**Produit :**
- `partage.js` : `lireDemande(ligne)` → `{fenetres, ecrans}` ou null ; `ordonner(fenetres, toplevels)` → fenêtres dans
  l'ordre du sélecteur, enrichies de `bureau`, les inconnues en fin de liste ; `reponse(genre, valeur)` → la ligne, zone
  arrondie à l'entier et bornée à zéro, « refus » si la valeur est vide.
- `EtatPartage` : `demande`, `ouvert`, `onglet` (« fenetres », « ecran », « zone »), `index`, `liste`, `choisir(i)`,
  `changerOnglet(pas)`, `valider()`, `refuser()`, `touche(nom)`, `dernier` (libellé du dernier choix accordé) ; propriétés
  d'essai `fenetree`, `clavierExclusif`, `prise`. IPC « partage » : `etat`, `refuser`, `touche`.

- [x] Écrire les tests de logique, puis ceux de la prise, avec le vrai script contre la coque d'essai :
  - Demande, `touche("entree")` : le script rend `[SELECTION]/window:<id>` de la fenêtre choisie.
  - Échap : code 1. Script tué : `ouvert` retombe à faux.
  - Seconde demande pendant la première : refusée, la première reste ouverte.
  - `Overlays.verrou` vrai : refus immédiat ; verrouillage pendant le choix : refus.
  - Fenêtre choisie disparue de `toplevels` avant `valider()` : refus.
  - Coque d'essai tuée par SIGKILL puis relancée sur la même prise : une nouvelle demande aboutit.
  - Ligne illisible : refus, la prise continue de servir.
- [x] Les voir échouer, écrire le module, les voir passer : `python -m unittest tests.test_partage`.
- [x] Commit.

### Tâche 3 : la scène de choix

**Fichiers :** créer `coque/Partage/CadrePartage.qml` ; modifier `EtatPartage.qml` (une `C.Scene`, `montee` faux),
`tokens.toml` (`glass.namespaces` et `glass.fondu`), les références de `tests/golden/`, `tests/test_hyprland*.py`,
`tests/test_partage.py`.

**Consomme :** `C.Scene.executer`, `C.VignetteFenetre` (`anneau` et `survolActif` faux), `Theme.selecteur`,
`selecteur.js` (`largeur`, `decalage`), `ScreencopyView` pour la vignette d'écran.

- [x] Écrire les tests : ouverture sur « Écran » sans fenêtre ; Tab et Maj + Tab bouclent sur les trois onglets ; les
  flèches bornent l'index ; un clic partage ; un clic sur le voile refuse ; la réponse part après le retrait du calque.
- [x] Les voir échouer, écrire le cadre selon la maquette (titre à l'échelon 5, onglets en texte seul :
  `bureau.texteClair` pour l'actif, `texteClairSurvol` pour les autres, fondu au ressort `state` ; le contenu d'un onglet
  à l'autre se croise en fondu), les voir passer.
- [x] `make tokens`, `make golden` ; vérifier que seules les lignes du nouveau namespace changent.
- [x] Capturer la scène réelle sur le bureau 4, en nuit et en jour, et la comparer à la maquette.
- [x] Commit.

### Tâche 4 : la zone

**Fichiers :** modifier `coque/Capture/EtatCapture.qml`, `coque/Capture/CalqueCapture.qml`, `EtatPartage.qml`,
`tests/test_capture.py`, `tests/test_partage.py`.

**Produit :** `EtatCapture.demanderZone(rendre)`, où `rendre` reçoit une seule fois `{ecran, x, y, w, h}` après
l'effacement du calque, ou null si la sélection est abandonnée.

- [x] Écrire les tests : une zone de 400 × 300 à 100, 100 rend `region:eDP-1@100,100,400,300` ; Échap, clic droit et
  Print rendent null une seule fois ; `dunei-capture chemin` n'est jamais appelé ; la capture ordinaire est inchangée.
- [x] Les voir échouer, écrire, les voir passer : `tests.test_capture` et `tests.test_partage`.
- [x] Commit.

### Tâche 5 : le témoin de la barre

**Fichiers :** créer `coque/Partage/PopoverPartage.qml`, `coque/Barre/Partage.qml` ; modifier `coque/Barre/Barre.qml`
(indicateur entre `Maj` et `Notifications`, région de saisie, popover hébergé), `EtatPartage.qml`,
`icones/correspondances.toml` (« screencast »), `tests/test_barre.py`, `tests/test_icones.py`, `tests/test_partage.py`.

**Produit :** `EtatPartage.partages`, liste de `{id, libelle}` tirée des `PwNode` nommés `xdg-desktop-portal-hyprland` et
de type `VideoSource` ; `EtatPartage.arreter(id)`, qui lance `pw-cli destroy <id>`.

- [ ] Écrire les tests, avec une source de nœuds factice : aucun nœud, indicateur absent ; un nœud, présent ; deux
  nœuds, deux lignes, et arrêter l'un garde l'autre ; le libellé d'un choix fait par la coque est repris, sinon « Écran
  partagé » ; le dernier partage terminé ferme le popover.
- [ ] Les voir échouer, écrire (apparition et départ en fondu, au motif de `PopoverEnergie`), les voir passer.
- [ ] `make phosphor`, puis `make generes`. Commit.

### Tâche 6 : le déploiement et le banc

**Fichiers :** créer `config/hypr/xdph.conf`, `coque/outils/partage-banc.sh` ; modifier `deploy.py`, `tests/test_deploy.py`.

- [ ] Écrire les tests du déploiement : `xdph.conf` copié et `xdg-desktop-portal-hyprland.service` redémarré s'il change,
  ni l'un ni l'autre sinon ; un fichier étranger est refusé. `dunei-partage` y figure par son seul nom : le
  portail en service a `~/.local/bin` dans son `PATH` (relevé le 2026-12-26), et le banc le confirme.
- [ ] Les voir échouer, généraliser `PORTAIL` en une liste de triplets (source, cible, service), les voir passer.
- [ ] Banc sur bus privé, avec le vrai script et le vrai portail : écran, fenêtre, zone, refus, coque absente.
- [ ] Commit.

### Tâche 7 : recette et documents

- [ ] `make check`, suite complète une fois, relecture finale de la branche.
- [ ] `make install`, puis recette sur `caladan` avec JuneI, depuis Firefox : fenêtre, écran, zone, refus, arrêt par la
  barre, arrêt par Firefox, repli coque arrêtée. Constater la réaction de Firefox à l'arrêt par la barre.
- [ ] Documents : bible (scène, témoin), carnet, journal (à partir de D421, numéros relus sur `origin/main`), backlog
  (L3-01 à L3-04), notes de direction, dont le dernier paragraphe nomme la prochaine étape.
- [ ] PR, fusion après validation à l'écran, procédure après fusion du carnet.
