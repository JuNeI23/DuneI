# Localiser le pointeur — plan d'exécution (L2-36)

> **Pour l'exécution :** exécution directe par Claude, une tâche par tour, registre `.superpowers/sdd/2026-12-14-localiser-pointeur/progress.md`, `/compact` demandé à Nicolas à la fin de chaque tâche (mémoire « mode d'exécution »). Les étapes se cochent (`- [ ]`).

**But.** Ctrl gauche tenu seul 0,5 s fait partir trois ondes à l'accent autour de la pointe du pointeur, sur l'écran où il se trouve.

**Architecture.** Hyprland détecte l'appui long (`long_press`, au délai `input.repeat_delay` ramené à 500 ms) et appelle l'IPC `pointeur montrer` de la coque. Le singleton `EtatPointeur` lit la position (`hyprctl -j cursorpos`), choisit l'écran et publie une salve ; sur chaque écran, un calque transparent posé une fois (`CalquePointeur`) porte une `FormePointeur` qui dessine les ondes au ressort `spectacle`.

**Outils.** Hyprland 0.57.2 (configuration Lua), Quickshell 0.3.2 (QML), générateur de jetons `dunei_theme`, tests `unittest` (Lua par faux `hl`, QML par coques d'essai sous offscreen).

**Fiche.** `docs/superpowers/specs/2026-12-14-localiser-pointeur-design.md` — l'exécutant la lit avant toute tâche.

## Contraintes globales

- Délai de l'appui long : `repeat_delay = 500` dans `config/hypr/modules/entree.lua`, aucune autre minuterie.
- Liaison : `Control_L`, drapeaux `{ long_press = true, non_consuming = true }`, action `commande`, `qs ipc -c dunei call pointeur montrer`, `groupe = false`, jamais `locked`.
- Jetons `[pointeur]` de `tokens.toml`, lus sous `Theme.pointeur.*` : `rayon_depart = 8`, `rayon_fin = 72`, `epaisseur = 3`, `ondes = 3`, `decalage = 160` (ms), `opacite = 0.9`, `rayon_reduit = 40`.
- Couleurs : anneau `Theme.color.accent`, liseré `Theme.material.shade` (noir à 0,36), un pixel de chaque côté de l'anneau ; aucune autre couleur.
- Mouvement : ressort `spectacle` ; en mouvement réduit, un anneau unique au `rayonReduit`, au fondu `reduced`, tenu `Theme.motion.transitions.spectacle.in.settle_ms` (569 ms).
- Calque : `dunei-pointeur`, couche Overlay, quatre bords, sans zone réservée, masque vide, sans clavier, taille constante, jamais retiré (D132, D134) ; aucune règle de flou.
- Chaque fonction porte l'en-tête de commentaire du projet (rôle, entrées, sorties, erreurs, dépendances) ; textes en français.
- Un module neuf : liens `Theme` (et ce qu'il charge) dans son `essai/`, tests sous `@unittest.skipUnless(os.environ.get("WAYLAND_DISPLAY") and QS, …)`.

## Points de relecture

1. **Deux écrans.** Le pointeur passe d'un écran à l'autre entre deux salves : seul l'écran visé montre des ondes, celles de l'autre s'éteignent aussitôt (test `test_autre_ecran_eteint`, tâche 4).
2. **Position illisible.** `hyprctl` échoue ou rend un JSON invalide, ou le point n'est sur aucun écran : aucune salve, un avertissement au journal, la coque ne bronche pas (tests `test_hyprctl_en_echec`, `test_hors_ecran`, tâche 3).
3. **Relances rapides.** Un nouvel appui pendant les ondes les fait repartir de la nouvelle position, sans empiler deux jeux d'ondes (test `test_relance`, tâche 4).
4. **Préférence changée en vol.** Le mouvement réduit change pendant une salve : la salve finit dans le mode où elle a commencé, comme les surfaces (D354) ; la suivante prend le nouveau mode (test `test_mode_fige_par_salve`, tâche 4).
5. **Rechargement et écran branché.** Après un rechargement de la coque, l'IPC répond et le calque existe sur chaque écran (vérification à chaud, tâche 5).

---

### Tâche 1 : jetons du halo

**Fichiers.**
- Modifier : `tokens.toml` (nouvelle table `[pointeur]` après `[defilement]`, commentée comme elle), `dunei_theme/emitters/quickshell.py` (`"pointeur": _camel_keys(raw["pointeur"])`), `coque/Theme/Theme.qml` (`readonly property var pointeur: tokens?.pointeur`, commenté comme `defilement`).
- Tests : `tests/test_quickshell_emitter.py`.

**Interfaces.** Produit `Theme.pointeur` = `{rayonDepart: 8, rayonFin: 72, epaisseur: 3, ondes: 3, decalage: 160, opacite: 0.9, rayonReduit: 40}`.

- [x] Ajouter `"pointeur"` à la liste des clés attendues (ligne 34) et écrire `test_pointeur` : `self.assertEqual(self.out["pointeur"], {"rayonDepart": 8, "rayonFin": 72, "epaisseur": 3, "ondes": 3, "decalage": 160, "opacite": 0.9, "rayonReduit": 40})`.
- [x] `make test T=quickshell_emitter` : échec attendu (`KeyError: 'pointeur'`).
- [x] Écrire la table, l'émission et la propriété de `Theme`.
- [x] `make test T=quickshell_emitter` puis `make tokens` : vert ; `generated/` régénéré par la chaîne, jamais à la main.
- [x] Commit « Jetons : cotes et décalage des ondes du pointeur (L2-36) ».

### Tâche 2 : appui long de Ctrl gauche dans Hyprland

**Fichiers.**
- Modifier : `config/hypr/modules/entree.lua` (`repeat_delay = 500` dans `input`, commenté : délai de répétition et seul délai de l'appui long, L2-36), `config/hypr/donnees/raccourcis.lua` (l'entrée réservée devient la liaison des contraintes globales, description « Montrer le pointeur, Ctrl gauche tenu une demi-seconde » ; le commentaire « Réservée » disparaît).
- Tests : `tests/test_hyprland_modules.py`, `tests/test_hyprland_clavier.py`.

**Interfaces.** Produit l'appel `qs ipc -c dunei call pointeur montrer`, consommé par la tâche 3.

- [x] `test_hyprland_modules.py` : le faux `hl.config` imprime aussi `tostring(t.input.repeat_delay)` en dernière colonne de la ligne `input` ; `test_entree` attend `"input\tnil\ttrue\ttrue\tnil\t500"`. Ajuster toute autre attente de ligne `input` du fichier (une ligne machine y gagne `\tnil`).
- [x] `test_hyprland_clavier.py` : remplacer `test_control_reservee_non_liee` par `test_localiser_pointeur_lie` — `bound["Control_L"][2] == "dsp.exec_cmd(qs ipc -c dunei call pointeur montrer)"`, `bound["Control_L"][3] == "{long_press=true,non_consuming=true}"` ; dans `test_aide_memoire_liee`, la liste des entrées réservées devient `[]` et la docstring ne parle plus de L2-36.
- [x] `make test T="hyprland_modules hyprland_clavier"` : échecs attendus sur ces trois tests.
- [x] Écrire les deux changements de Lua.
- [x] Mêmes tests : verts ; `make check` vert (collisions de touches).
- [x] Commit « Hyprland : appui long de Ctrl gauche à 0,5 s vers la coque (L2-36) ».

### Tâche 3 : `EtatPointeur`, position et choix de l'écran

**Fichiers.**
- Créer : `coque/Pointeur/qmldir` (`module Pointeur` ; `singleton EtatPointeur 1.0 EtatPointeur.qml`, puis les types des tâches 4 et 5), `coque/Pointeur/EtatPointeur.qml`, `coque/Pointeur/essai/shell.qml` et ses liens `Theme -> ../../Theme`, `Pointeur -> ..`.
- Tests : `tests/test_pointeur.py` (classe `EtatTest(EssaiCoque, unittest.TestCase)`, faux `hyprctl` en tête du PATH, sur le modèle de `tests/test_capture.py`).

**Interfaces.**
- Consomme : l'appel IPC de la tâche 2.
- Produit, dans `EtatPointeur` (`Singleton`) : `property var substitut: null` (`{ecrans: {nom: {x, y, largeur, hauteur}}}`, à la place de `Quickshell.screens` pour les essais) ; `property string ecran` (« » au départ) ; `property real px`, `property real py` (coordonnées logiques locales à `ecran` ; ni `x` ni `y`, pris par les types de QML) ; `property int salve` (0 au départ, +1 par position retenue) ; `function localiser(gx: real, gy: real): void` ; IPC `pointeur` : `montrer(): void` (lance `hyprctl -j cursorpos` par un `Process`, puis `localiser`), `etat(): string` (JSON `{ecran, px, py, salve}`).
- La coque d'essai pose `substitut` à deux écrans : `ESSAI-1` `{x: 0, y: 0, largeur: 1536, hauteur: 960}`, `ESSAI-2` `{x: 1536, y: 0, largeur: 1920, hauteur: 1080}`, et écrit « essai : prêt ».
- Le faux `hyprctl` rend le contenu du fichier nommé par `FAUX_POSITION`, ou sort en code 1 si ce fichier contient `echec`.

- [x] Tests, tous par `pointeur montrer` puis `pointeur etat` :
  - `test_premier_ecran` : `{"x": 1200.0, "y": 300.0}` → `{"ecran": "ESSAI-1", "px": 1200, "py": 300, "salve": 1}` ;
  - `test_second_ecran` : `{"x": 2000.5, "y": 100.25}` → `ecran == "ESSAI-2"`, `px == 464.5`, `py == 100.25` ;
  - `test_hors_ecran` : `{"x": 5000, "y": 5000}` → `salve == 0`, `ecran == ""`, « pointeur » dans un avertissement du journal ;
  - `test_hyprctl_en_echec` : code 1 → `salve == 0` ; JSON invalide (`{x`) → `salve == 0` ; la coque répond encore à `etat` ;
  - `test_salves_successives` : deux `montrer` à la même position → `salve == 2`.
- [x] `make test T=pointeur` : échec attendu (module absent).
- [x] Écrire `EtatPointeur.qml` (un écran contient le point si `x ≤ gx < x + largeur` et `y ≤ gy < y + hauteur` ; hors substitut, `Quickshell.screens` donne `x`, `y`, `width`, `height` et `name`), le `qmldir` et la coque d'essai.
- [x] `make test T=pointeur` : vert.
- [x] Commit « Coque : état du pointeur, position et écran (L2-36) ».

### Tâche 4 : `FormePointeur`, les ondes

**Fichiers.**
- Créer : `coque/Pointeur/FormePointeur.qml` ; l'ajouter au `qmldir`.
- Modifier : `coque/Pointeur/essai/shell.qml` (une `FormePointeur` dans une `FloatingWindow` jamais montrée, liée à `EtatPointeur` pour `ESSAI-1`, comme `FormeCapture` dans la coque d'essai de la capture ; IPC `essai` : `releve(): string`, JSON de `forme.releve()`).
- Tests : `tests/test_pointeur.py` (classe `FormeTest`).

**Interfaces.**
- Consomme : `Theme.pointeur` (tâche 1) ; `EtatPointeur.ecran`, `px`, `py`, `salve` (tâche 3) ; `Ressort` du module `Theme`.
- Produit, dans `FormePointeur` (`Item` plein cadre) : `required property bool cible` (vrai si `EtatPointeur.ecran` est l'écran de ce calque), `required property int salve`, `required property real px`, `required property real py` ; `readonly property bool actif` (vrai tant qu'un anneau est visible) ; `function releve(): var` → `{px, py, actif, anneaux: [{rayon: real, opacite: real}]}`, un élément d'`anneaux` par anneau (trois, ou un en mouvement réduit).
- Comportement : à chaque changement de `salve`, si `cible`, les ondes repartent de `px`, `py`, l'onde *i* partant à `i × decalage` ms, chacune de `rayonDepart` à `rayonFin` au ressort `spectacle`, d'opacité `opacite × (1 − progression)` ; une onde pas encore partie a l'opacité 0 ; si `cible` est faux, tout s'éteint aussitôt. Le mode (réduit ou non) est lu au départ de la salve et tenu jusqu'à sa fin. Chaque anneau : liseré `material.shade` d'épaisseur `epaisseur + 2` sous l'anneau `color.accent` d'épaisseur `epaisseur`. Au repos, aucune animation ne tourne.

- [x] Tests, positions par le faux `hyprctl` de la tâche 3 :
  - `test_ondes_partent` : 100 ms après `montrer`, `anneaux[0]` a `rayon > 8` et `0 < opacite < 0.9` ; `anneaux[2]["opacite"] == 0` ;
  - `test_ondes_s_eteignent` : 1,6 s après, les trois opacités valent 0 (à 0,01 près) et `actif` est faux ;
  - `test_relance` : `montrer` à (1200, 300), 300 ms, `montrer` à (400, 500) → `px == 400`, `py == 500` et le rayon de l'onde 0 est plus petit qu'avant la relance ;
  - `test_autre_ecran_eteint` : une salve sur `ESSAI-1`, puis une sur `ESSAI-2` → la forme d'`ESSAI-1` n'est plus `actif` dans les 50 ms ;
  - `test_mouvement_reduit` : `mouvement.json` à `{"reduit": true}` → `anneaux` n'a qu'un élément, de rayon 40 à chaque relevé, dont l'opacité monte vers 0,9 puis revient à 0 ;
  - `test_mode_fige_par_salve` : une salve normale, puis mouvement réduit 100 ms après → `anneaux` garde trois éléments jusqu'à la fin ; la salve suivante n'en a qu'un.
- [x] `make test T=pointeur` : les six échouent.
- [x] Écrire `FormePointeur.qml` : un `Repeater` sur un nombre constant d'anneaux (le compte ne change pas en vol) ; chaque onde tient son `Ressort` (`transition: "spectacle"`) relancé par `reprendre(0, 0)` après son décalage, par un `Timer` porté par l'`Item`. En réduit, un `Ressort` de nature « fondu » sur l'opacité, tenu puis ramené à 0.
- [x] `make test T=pointeur` : vert.
- [x] Commit « Coque : ondes du pointeur au ressort spectacle (L2-36) ».

### Tâche 5 : calques, branchement dans la coque, essai à chaud

**Fichiers.**
- Créer : `coque/Pointeur/CalquePointeur.qml` (`PanelWindow`, sur le modèle de `CalqueCapture` : couche Overlay, `namespace: "dunei-pointeur"`, ancres aux quatre bords, zone exclusive ignorée, `mask: Region {}`, sans clavier, `color: "transparent"`, une `FormePointeur` liée à `EtatPointeur` avec `cible: EtatPointeur.ecran === modelData.name`, `px`, `py`, `salve` liés à `EtatPointeur`) ; `coque/Pointeur/FenetrePointeur.qml` (`Scope`, `property bool fenetree: true`, `Variants` sur `Quickshell.screens` qui crée `CalquePointeur.qml` par `Qt.createComponent`, comme `FenetreCapture`) ; les ajouter au `qmldir`.
- Modifier : `coque/shell.qml` (`import "Pointeur"`, `FenetrePointeur {}` après `FenetreCapture {}`, `EtatPointeur` réveillé dans `Component.onCompleted` pour publier l'IPC dès le démarrage, et l'en-tête du fichier qui nomme les modules) ; les liens `Pointeur` dans chaque `coque/*/essai` qui charge `shell.qml` ou le module, s'il y en a (`grep -rl` de l'import).
- Tests : `tests/test_pointeur.py` (`test_coque_publie_l_ipc` : la coque d'essai répond à `pointeur etat`).

- [x] Écrire le test, le voir échouer, écrire les deux fichiers et le branchement, le voir passer.
- [x] `make install`, puis redémarrer `dunei-coque` (module neuf et jetons neufs).
- [x] Vérifier à chaud : `hyprctl layers -j` montre `dunei-pointeur` sur chaque écran ; `qs ipc -c dunei call pointeur montrer` puis `pointeur etat` rend la position réelle ; `hyprctl getoption input:repeat_delay` vaut 500 ; `hyprctl binds -j` montre `Control_L` en `longPress`. Une capture `grim` de la zone du pointeur prise environ 150 ms après `montrer` montre les anneaux.
- [x] Vérifier qu'un clic traverse le calque (un clic sur une fenêtre sous le pointeur juste après `montrer` reste reçu) et que l'appel ne fait rien sous le verrou.
- [x] Commit « Coque : calques du halo du pointeur sur chaque écran (L2-36) ».

### Tâche 6 : documents, suite complète, relecture finale, PR

**Fichiers.**
- Modifier : `docs/journal-decisions.md` (D375, numéro vérifié sur `origin/main` ; note d'amendement sous D35 : « une seconde » devient 0,5 s, D375), bible (couche 3 : ligne « Halo du pointeur », famille attention, transition `spectacle`, calque `dunei-pointeur` ; version et historique), carnet (section L2-36 : commande, délai, jetons, calque ; « Touches réservées » mise à jour, l. 1461), backlog (L2-36 fait, version), notes de direction (paragraphe et prochaine étape, version), la fiche (version 1.1 si l'exécution s'en écarte).
- [ ] Écrire les documents.
- [ ] `df -h /run/user/$UID` puis la suite complète `make test` une fois, et `make check` : verts (relancer seule une classe instable connue avant de conclure).
- [ ] Relecture finale du diff entier par un sous-agent sur le modèle le plus capable, découpée si le diff est gros (mémoire « agents vérifiés »), contre la fiche et la bible ; corriger.
- [ ] Commit « Docs : localisation du pointeur (L2-36, D375) », push, PR.
- [ ] Recette à l'écran avec Nicolas (fiche, § Recette), puis capture de l'écran réel contre la maquette ; fusion après validation, procédure du carnet (D32).
