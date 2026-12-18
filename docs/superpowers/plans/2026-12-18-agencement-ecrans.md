# Agencement des écrans — plan d'exécution (L2-102)

Version 0.1 — 18 décembre 2026.

> **Pour les agents qui exécutent :** sous-compétence requise : superpowers:subagent-driven-development (recommandée)
> ou superpowers:executing-plans, tâche par tâche. Les étapes se cochent (`- [ ]`).

**But :** régler la disposition, le mode, l'échelle, la rotation et l'allumage de chaque écran depuis la page Écran
des Paramètres, avec un compte à rebours de 15 s qui rétablit l'ancien réglage même si la coque plante, et retenir
l'agencement par ensemble d'écrans, appliqué par Hyprland au démarrage et à chaque branchement.

**Architecture :** un fichier d'état Lua hors du dépôt (`~/.local/state/dunei/ecrans.lua`) ; un module Hyprland
`modules/agencement.lua` qui le lit et émet les `hl.monitor` de l'ensemble branché, et que la coque appelle aussi
à chaud par `hyprctl eval` (une seule mise en forme des règles, côté Lua) ; un module de coque `coque/Ecrans`
(bibliothèque pure `ecrans.js`, singleton `EtatEcrans`, plan `PlanEcrans`, calque `FenetreIdentifier`) ; un
composant `DialogueModal` ; la page Écran étendue. Le retour en arrière est un `hyprctl reload` armé par un
minuteur transitoire de systemd.

**Technologies :** Hyprland 0.57.2 (configuration Lua, API `hl`), Lua 5.5, Quickshell 0.3.1 (Quickshell.Io,
Quickshell.Hyprland), QtQuick, systemd (`systemd-run --user`), unittest Python pour les essais.

**Fiche :** `docs/superpowers/specs/2026-12-18-agencement-ecrans-design.md` (v0.2). L'exécutant lit la fiche et
ce plan ; la fiche fait foi pour tout ce qui est visible.

## Contraintes globales

- Toute règle émise vise l'écran par `output = "desc:<description>"` (sauf si la tâche 1 prouve que `desc:` perd
  contre la règle `eDP-1` du fichier machine : l'écran interne est alors visé par son port).
- Clé d'ensemble : descriptions triées, jointes par `|` ; port ajouté (`<description> (<port>)`) seulement quand deux
  écrans partagent une description. Écrans désactivés compris.
- Fichier d'état : `~/.local/state/dunei/ecrans.lua`, `return { version = 1, ensembles = { [cle] = { [desc] = {
  mode = "LxH@F", x, y, echelle, rotation, allume } } } }`, lu par `loadfile(chemin, "t", {})`, écrit de façon
  atomique (temporaire puis renommage) par la coque seule.
- Échelles proposées : 1, 1.25, 1.5, 1.75, 2, filtrées : `l / e` et `h / e` entiers au 1/120 près.
- Rotation : `transform` 0 à 3 seulement ; taille logique = pixels / échelle, largeur et hauteur échangées pour 1 et 3.
- Compte à rebours : 15 s ; minuteur `systemd-run --user --unit=dunei-ecrans-retour --on-active=15s hyprctl reload`.
- Libellés exacts : « Disposition », « Identifier », « Faites glisser les écrans pour qu'ils correspondent à votre
  bureau. », « Allumé », « Résolution », « Fréquence », « Échelle », « Rotation », « native », « Capot fermé »,
  « Le dernier écran allumé ne peut pas être éteint », « Garder ce réglage ? », « L'ancien réglage revient dans N s. »,
  « Rétablir », « Garder », « Affichage », « Écran intégré · 1920 × 1200 », « 2 écrans · Écran intégré et TERRA 6422W ».
- Couleurs, cotes, ressorts : jetons seulement (`Theme`), jamais de valeur inventée ; ressort `reveal` pour le
  recadrage du plan ; chaque changement visible s'anime.
- Chaque fonction est commentée (titre et rôle, entrées, sorties, erreurs, dépendances), en phrases complètes.
- Essais visibles : bureaux 1 à 4 seulement ; fenêtres visées par leur adresse Hyprland ; jamais de `hyprctl keyword`.
- Context7 avant d'écrire tout appel à une API de Quickshell (FileView, Process, Hyprland.rawEvent) ou de Hyprland.
- Module de coque neuf : lien `Ecrans` dans chaque `coque/*/essai` qui le charge, même indirectement (mémoire
  « module-coque-neuf ») ; classes de test `skipUnless(WAYLAND_DISPLAY and QS)`.
- Commits signés `Co-Authored-By` du modèle qui les écrit ; `generated/` jamais édité.

## Points de relecture

1. **Ensemble inconnu** (vidéoprojecteur jamais vu) : aucune entrée, les règles actuelles valent, la page montre la
   disposition présente et le premier changement crée l'entrée sans toucher les autres ensembles du fichier.
   → tâche 2 (`test_fusion_garde_les_autres`), tâche 3 (`test_ensemble_inconnu`).
2. **Fichier corrompu ou écrit à la main** (syntaxe fausse, `os.execute` dedans, version 2) : Hyprland démarre sur les
   règles actuelles, une ligne au journal, aucune fonction appelée. → tâche 3 (`test_fichier_illisible`,
   `test_fichier_sans_fonctions`).
3. **Capot fermé pendant un essai ou pendant l'écriture** : l'écran interne n'est jamais rallumé par le moteur et
   jamais écrit `allume = false` à cause du capot. → tâche 3 (`test_couvercle_l_emporte`), tâche 4
   (`test_capot_ferme_n_ecrit_pas_eteint`).
4. **Coque tuée pendant le compte à rebours** : le minuteur recharge quand même, le fichier n'a pas bougé.
   → tâche 4 (`test_minuteur_arme_avant_eval`), recette tâche 8.
5. **Deux écrans de même description** (deux moniteurs identiques sans numéro de série) : clés distinctes par le port,
   aucune vignette confondue. → tâche 2 (`test_cle_descriptions_jumelles`).

---

### Tâche 1 : épreuves préalables sur le banc imbriqué

Aucune ligne de produit : quatre questions tranchées sur un Hyprland imbriqué (mémoire « banc-imbrique » : deux
sorties `hyprctl output create headless`), réponses écrites dans la fiche (v0.3, section « Épreuves »).

**Fichiers :** Modifier : `docs/superpowers/specs/2026-12-18-agencement-ecrans-design.md`.

- [ ] **Étape 1 : préséance `desc:` contre port.** Sur le banc, une règle `hl.monitor({ output = "HEADLESS-2",
  scale = 1 })` puis une règle `desc:` du même écran à `scale = 2` : relever `scale` dans `hyprctl -i <banc> monitors
  -j`. Attendu : 2. Sinon, noter « interne visé par son port » et l'appliquer aux tâches 3 et 4.
- [ ] **Étape 2 : écrans désactivés dans `hl.get_monitors()`.** Désactiver une sortie, puis
  `hyprctl repl` sur `hl.get_monitors()` et `hl.get_monitors({ all = true })` : relever quelle forme rend l'écran
  désactivé et ses champs (`name`, `description`, `disabled`). La tâche 3 utilise la forme qui le rend.
- [ ] **Étape 3 : `require` dans `eval`.** `hyprctl eval 'require("modules.couvercle")'` puis une fonction qui pose un
  champ et le relit par `repl` : prouver que `eval` partage l'état Lua de la configuration (le même `require` rend la
  même table). Sinon, la tâche 4 émet les `hl.monitor` directement dans la chaîne `eval`.
- [ ] **Étape 4 : `reload` efface l'`eval`.** Une règle par `eval`, puis `hyprctl reload` : la règle a disparu et
  `apply()` des modules a repassé.
- [ ] **Étape 5 : consigner et committer.** Section « Épreuves (18 décembre 2026) » de la fiche, une ligne par
  réponse ; ligne 0.3 de l'historique. `git commit -m "Fiche agencement : épreuves du banc (L2-102)"`.

### Tâche 2 : bibliothèque `ecrans.js`

**Fichiers :**
- Créer : `coque/Ecrans/ecrans.js` (`.pragma library`), `coque/Ecrans/qmldir`, `coque/Ecrans/essai/shell.qml` et le
  lien `coque/Ecrans/essai/ecrans.js -> ../ecrans.js` (cible IPC « essai », fonction `appeler`, copie du patron de
  `coque/Luminosite/essai/shell.qml`).
- Test : `tests/test_ecrans.py`, classe `EcransJsTest(EssaiCoque, unittest.TestCase)`, même `appeler` que
  `tests/test_luminosite.py`.

**Interfaces (produites) :** un *écran* est `{ nom, description, cle, modes: [{ l, h, f }], mode: { l, h, f },
x, y, echelle, rotation, allume, interne }` (`f` en Hz, arrondi au centième ; `interne` par les motifs de
`couvercle.lua` : `^eDP`, `^LVDS`, `^DSI`). Un *agencement* est `{ [cle]: { mode: "LxH@F", x, y, echelle, rotation,
allume } }`.
- `sorties(json: string) -> [écran]` : lit `hyprctl monitors all -j`, trié par x puis y ; `cle` calculée ici.
- `cleEnsemble(ecrans) -> string`.
- `tailleLogique(e) -> { l, h }` (arrondi à l'entier).
- `echellesPermises(l, h) -> [number]` ; `echelleProche(echelle, permises) -> number`.
- `aimanter(ecrans, nom, x, y) -> [écran]` ; `recoller(ecrans) -> [écran]` ; `normaliser(ecrans) -> [écran]`.
  Toutes rendent de nouveaux objets, sans muter l'entrée.
- `agencement(ecrans, capotFerme: bool, confirme) -> agencement` : l'écran interne capot fermé garde la valeur
  `allume` de `confirme` (vrai par défaut).
- `versLua(valeur) -> string` ; `depuisLua(texte) -> valeur | null`.
- `fusionner(fichier, cle, agencement) -> fichier` (fichier absent : `{ version: 1, ensembles: {} }`).

- [ ] **Étape 1 : écrire les tests qui échouent.**

```python
def test_sorties_et_cle(self):
    ecrans = self.appeler("sorties", json.dumps(DEUX))  # DEUX : eDP-1 Lenovo 1920x1200@60 ×1.25 et HDMI-A-1 TERRA
    self.assertEqual([e["nom"] for e in ecrans], ["eDP-1", "HDMI-A-1"])
    self.assertTrue(ecrans[0]["interne"])
    self.assertEqual(self.appeler("cleEnsemble", ecrans),
                     "Lenovo Group Limited 0x403D|WOR TERRA 6422W WLCD1003237")

def test_cle_descriptions_jumelles(self):
    ecrans = self.appeler("sorties", json.dumps(JUMEAUX))  # DP-1 et DP-2, même description « Dell U2414H »
    self.assertEqual([e["cle"] for e in ecrans], ["Dell U2414H (DP-1)", "Dell U2414H (DP-2)"])

def test_taille_logique(self):
    self.assertEqual(self.appeler("tailleLogique", ecran(1920, 1200, 1.25, 0)), {"l": 1536, "h": 960})
    self.assertEqual(self.appeler("tailleLogique", ecran(1920, 1200, 1.25, 1)), {"l": 960, "h": 1536})

def test_echelles_permises(self):
    self.assertEqual(self.appeler("echellesPermises", 1920, 1200), [1, 1.25, 1.5, 2])
    self.assertEqual(self.appeler("echellesPermises", 1366, 768), [1, 2])
    self.assertEqual(self.appeler("echelleProche", 1.25, [1, 2]), 1)

def test_aimanter_a_gauche(self):
    # TERRA (1680x1050, ×1) lâché à gauche du portable (1536x960 logiques en 0,0), un peu plus haut.
    r = par_nom(self.appeler("aimanter", PLAN, "HDMI-A-1", -1700, -40))
    self.assertEqual((r["HDMI-A-1"]["x"], r["HDMI-A-1"]["y"], r["eDP-1"]["x"]), (0, 0, 1680))  # aligné haut, normalisé

def test_aimanter_garde_le_decalage(self):
    r = par_nom(self.appeler("aimanter", PLAN, "HDMI-A-1", 1536, 400))
    self.assertEqual((r["HDMI-A-1"]["x"], r["HDMI-A-1"]["y"]), (1536, 400))

def test_aimanter_sans_recouvrir_ni_detacher(self):
    r = par_nom(self.appeler("aimanter", PLAN, "HDMI-A-1", 300, 200))   # lâché par-dessus
    self.assertFalse(recouvre(r)); self.assertTrue(attenant(r))
    r = par_nom(self.appeler("aimanter", PLAN, "HDMI-A-1", 1536, 955))  # presque détaché par le bas
    self.assertTrue(attenant(r))  # chevauchement d'au moins MARGE sur le côté commun

def test_recoller_apres_changement_de_taille(self):
    plan = copie(PLAN_COTE_A_COTE); plan[0]["echelle"] = 1   # le portable grandit de 1536 à 1920 de large
    r = par_nom(self.appeler("recoller", plan))
    self.assertEqual(r["HDMI-A-1"]["x"], 1920); self.assertFalse(recouvre(r))

def test_rallume_a_droite(self):
    plan = copie(PLAN_COTE_A_COTE); plan[0]["x"] = 9999   # rallumé : sa position d'avant ne vaut plus
    self.assertEqual(par_nom(self.appeler("recoller", plan))["eDP-1"]["x"], 1680)  # posé à droite de l'ensemble

def test_capot_ferme_garde_allume(self):
    plan = copie(PLAN_COTE_A_COTE); plan[0]["allume"] = False
    a = self.appeler("agencement", plan, True, {})
    self.assertTrue(a["Lenovo Group Limited 0x403D"]["allume"])

def test_lua_aller_retour(self):
    fichier = {"version": 1, "ensembles": {"A|B": {"A": {"mode": "1920x1200@60", "x": 0, "y": 0,
               "echelle": 1.25, "rotation": 0, "allume": True}}}}
    self.assertEqual(self.appeler("depuisLua", self.appeler("versLua", fichier)), fichier)
    self.assertIsNone(self.appeler("depuisLua", 'return os.execute("x")'))
    self.assertIsNone(self.appeler("depuisLua", "return { version = "))

def test_fusion_garde_les_autres(self):
    f = self.appeler("fusionner", {"version": 1, "ensembles": {"X": {}}}, "A|B", {"A": {}})
    self.assertEqual(sorted(f["ensembles"]), ["A|B", "X"])
```

Les jeux `DEUX`, `JUMEAUX`, `PLAN`, `PLAN_COTE_A_COTE` et les aides `copie` (copie profonde), `ecran`, `par_nom`, `recouvre`, `attenant` sont
en tête du module de test ; `DEUX` est un vrai relevé de `hyprctl monitors all -j` de caladan, réduit aux champs lus.

- [ ] **Étape 2 : lancer, constater l'échec.** `python -m unittest tests.test_ecrans -v` → échec (coque d'essai
  absente ou fonctions inconnues).
- [ ] **Étape 3 : écrire `ecrans.js`.** Constantes en tête : `ECHELLES = [1, 1.25, 1.5, 1.75, 2]`, `MARGE = 64`
  (chevauchement minimal sur le côté commun, px logiques), `SEUIL = 48` (distance d'alignement au début, au centre ou
  à la fin). Aimantation : pour chaque autre écran allumé et chacun de ses quatre côtés, le candidat est posé contre
  ce côté, sa coordonnée libre alignée si elle est à moins de `SEUIL` d'un alignement, sinon bornée pour garder
  `MARGE` de chevauchement ; on écarte les candidats qui recouvrent un écran ; on retient le plus proche du point
  lâché ; puis `normaliser`. `recoller` reprend les écrans allumés dans l'ordre (x, y) et réaimante chacun qui
  recouvre ou se détache ; un écran sans position valide (rallumé) va à droite de l'ensemble, aligné en haut.
  `depuisLua` reconnaît le seul sous-ensemble écrit par `versLua` : `return`, tables, clés `nom =` ou `["…"] =`,
  chaînes entre guillemets, nombres, `true`, `false` ; tout le reste rend `null`.
- [ ] **Étape 4 : lancer, constater le succès.** `python -m unittest tests.test_ecrans -v` → OK.
- [ ] **Étape 5 : committer.** `git add coque/Ecrans tests/test_ecrans.py && git commit -m "Écrans : bibliothèque
  d'agencement, aimantation, échelles et fichier d'état (L2-102)"`.

### Tâche 3 : module Hyprland `agencement.lua`

**Fichiers :**
- Créer : `config/hypr/modules/agencement.lua`, `tests/test_hyprland_agencement.py` (patron :
  `tests/test_hyprland_couvercle.py`, faux `hl` dont `get_monitors` rend `{ name, description, disabled }`).
- Modifier : `config/hypr/hyprland.lua` (après `machine.load()`, avant le couvercle),
  `config/hypr/modules/couvercle.lua` (`apply(avant)`), `tests/test_hyprland_couvercle.py`,
  `tests/test_hyprland_entry.py` (chaîne attendue).

**Interfaces (produites) :**
- `M.fichier` (chaîne, défaut `os.getenv("XDG_STATE_HOME") or HOME/.local/state` + `/dunei/ecrans.lua`).
- `M.lire() -> table | nil` ; `M.cle(moniteurs) -> string` (même règle que `cleEnsemble`).
- `M.regle(desc, r) -> table` : la table passée à `hl.monitor` (`output = "desc:" .. desc`, `mode`,
  `position = x .. "x" .. y`, `scale`, `transform`, ou `disabled = true`).
- `M.appliquer(agencement, ferme: bool)` : émet une règle par écran, sauf extinction de tous ou écran interne capot
  fermé ; pose `M.emis = true`. C'est aussi ce que la coque appelle par `hyprctl eval`.
- `M.evaluer(ferme)` : calcule la clé ; même clé que `M.cle_courante` → rien ; clé changée et `M.emis` →
  `hl.exec_cmd("hyprctl reload")` ; sinon applique l'entrée du fichier s'il y en a une.
- `M.apply()` : remet `M.emis`, `M.cle_courante` à nil et évalue une fois. Pas d'abonnement propre : le couvercle
  appelle `avant()` dans ses gestionnaires `monitor.added` et `monitor.removed`, avant son propre `evaluer`.
- `couvercle.apply(avant: function | nil)` ; `couvercle.ferme()` déjà exporté, réutilisé par `agencement.evaluer`.

- [ ] **Étape 1 : écrire les tests qui échouent.** Dans `test_hyprland_agencement.py`, fichier d'état écrit dans le
  dossier temporaire, `M.fichier` pointé dessus :
  - `test_ensemble_connu` : deux écrans, entrée présente → deux lignes `monitor desc:… 1920x1200@60 0x0 1.25 0`.
  - `test_ensemble_inconnu` : aucune entrée → aucune ligne `monitor`.
  - `test_fichier_illisible` : fichier `return {` puis `version = 2` → aucune règle, une ligne `log` (faux
    `print` sur stderr ou `hl.log` si la tâche 1 le trouve).
  - `test_fichier_sans_fonctions` : `return { version = 1, ensembles = os.execute("touch X") }` → `X` n'existe pas.
  - `test_jamais_tout_eteint` : agencement où les deux écrans ont `allume = false` → aucune règle.
  - `test_couvercle_l_emporte` : capot fermé, autre écran actif, interne `allume = true` → aucune règle pour lui.
  - `test_changement_d_ensemble_recharge` : évaluer avec deux écrans (entrée présente), puis un seul →
    `exec hyprctl reload` ; même suite sans entrée → pas de rechargement.
  - `test_ecran_desactive_compte` : l'écran interne `disabled = true` reste dans la clé.
  Dans `test_hyprland_couvercle.py` : `test_avant_appele_d_abord` (le gestionnaire `monitor.added` imprime `avant`
  puis les effets du couvercle). Dans `test_hyprland_entry.py` : la chaîne attendue gagne l'appel au module entre la
  machine et le couvercle, selon ce qu'il imprime (aucun fichier d'état dans la sonde : rien).
- [ ] **Étape 2 : lancer, constater l'échec.** `python -m unittest tests.test_hyprland_agencement
  tests.test_hyprland_couvercle tests.test_hyprland_entry -v`.
- [ ] **Étape 3 : écrire le module** et brancher `hyprland.lua` :
  `local agencement = require("modules.agencement"); agencement.apply()` puis
  `require("modules.couvercle").apply(agencement.evaluer)`, avec un commentaire qui dit l'ordre. Lecture par
  `loadfile(M.fichier, "t", {})` sous `pcall` ; contrôle `type(t) == "table" and t.version == 1`.
- [ ] **Étape 4 : lancer, constater le succès** (même commande).
- [ ] **Étape 5 : épreuve sur le banc.** Un fichier d'état de banc, deux sorties sans tête : au démarrage du banc,
  positions et échelle conformes (`hyprctl -i <banc> monitors -j`) ; retrait d'une sortie, puis remise : un
  rechargement, puis l'agencement revient.
- [ ] **Étape 6 : committer.** `git commit -m "Hyprland : module d'agencement par ensemble d'écrans (L2-102)"`.

### Tâche 4 : singleton `EtatEcrans`

**Fichiers :**
- Créer : `coque/Ecrans/EtatEcrans.qml` (singleton, inscrit au `qmldir`).
- Modifier : `coque/Ecrans/essai/shell.qml` (charge le singleton, outils pointés sur des faux dans
  `DUNEI_TOKENS_DIR`), `tests/test_ecrans.py` (classe `EtatEcransTest`).

**Interfaces :**
- Consomme : `ecrans.js` (tâche 2), `agencement.appliquer` (tâche 3) par `hyprctl eval`.
- Produit, propriétés : `ecrans` (liste d'écrans de la tâche 2), `cle`, `confirme` (agencement du fichier pour la
  clé, ou celui relevé), `essai` (bool), `restant` (int, s), `capotFerme` (bool), `resume` (phrase du dialogue :
  ce qui a changé), et pour les essais `hyprctl`, `systemdRun`, `systemctl`, `lecteurCapot` (listes de commande) et
  `fichier` (chemin).
- Produit, fonctions : `relire()`, `deplacer(nom, x, y)`, `regler(nom, champ, valeur)` (`champ` ∈ `mode`,
  `echelle`, `rotation`, `allume`), `garder()`, `retablir()`, `identifier()` (signal `identification(numeros)` où
  `numeros` associe un nom de sortie à son numéro de vignette).
- IPC cible « ecrans » : `etat(): string` (JSON des propriétés ci-dessus), `deplacer`, `regler(nom, champ,
  valeurJson)`, `garder`, `retablir`, `identifier`.
- Déclare à `EtatParametres` la condition « ecrans-plusieurs » (deux écrans ou plus).

- [ ] **Étape 1 : écrire les tests qui échouent.** Faux `hyprctl` (note chaque appel dans `appels`, rend un relevé
  fixe pour `monitors all -j`), faux `systemd-run` et `systemctl` (notent leurs arguments) :
  - `test_deplacer_ecrit_sans_minuteur` : `deplacer` → un `eval` contenant `appliquer`, fichier écrit (relu par
    `depuisLua` côté Python avec `lua -e`), aucun `systemd-run`.
  - `test_minuteur_arme_avant_eval` : `regler("HDMI-A-1", "echelle", 1.25)` → dans `appels`, `systemd-run --user
    --unit=dunei-ecrans-retour --on-active=15s hyprctl reload` précède l'`eval` ; fichier inchangé ; `essai` vrai.
  - `test_garder` : puis `garder` → fichier écrit, `systemctl --user stop dunei-ecrans-retour.timer`, `essai` faux.
  - `test_retablir` : `retablir` → `stop` puis `hyprctl reload`, fichier inchangé.
  - `test_deplacer_pendant_essai` : `regler` puis `deplacer` → fichier inchangé, minuteur réarmé, `restant` = 15.
  - `test_rechargement_clot_l_essai` : événement `configreloaded` simulé (fonction d'essai `simulerRechargement`)
    → `essai` faux, `relire` appelé, `garder` ensuite n'écrit rien.
  - `test_dernier_ecran_allume` : `regler(nom, "allume", false)` sur le seul allumé → aucun appel.
  - `test_capot_ferme_n_ecrit_pas_eteint` : capot fermé, interne désactivé par le couvercle, `deplacer` de l'autre
    → l'entrée de l'interne garde `allume = true`.
  - `test_ecriture_atomique` : aucun état intermédiaire lisible (fichier temporaire du même dossier puis renommage).
- [ ] **Étape 2 : lancer, constater l'échec.** `python -m unittest tests.test_ecrans.EtatEcransTest -v`.
- [ ] **Étape 3 : écrire le singleton.** Context7 sur Quickshell 0.3 d'abord (`Process`, `FileView` et son écriture
  atomique, `Hyprland.rawEvent`, `Hyprland.refreshMonitors`). Commande `eval` : une seule, `require("modules.agencement")
  .appliquer(<versLua(agencement)>, <capotFerme>)` ; si la tâche 1 a écarté `require` dans `eval`, une suite de
  `hl.monitor` mise en forme par une fonction `regleLua` ajoutée à `ecrans.js`. Ordre d'un réglage risqué : armer le
  minuteur, attendre sa sortie à zéro, puis `eval`. Échec de `systemd-run` : ne rien appliquer, journaliser. Le
  décompte `restant` est un `Timer` d'affichage ; seul le minuteur de systemd fait foi. Événements écoutés :
  `configreloaded` (clôt l'essai), `monitoradded`/`monitorremoved` (clôt l'essai puis relit). Capot : la commande
  `busctl` de `couvercle.lua`, relue à chaque `relire`.
- [ ] **Étape 4 : lancer, constater le succès.**
- [ ] **Étape 5 : committer.** `git commit -m "Écrans : état, essai à 15 s et retour par rechargement (L2-102)"`.

### Tâche 5 : composant `DialogueModal`

**Fichiers :**
- Créer : `coque/Composants/DialogueModal.qml` ; essai dans le dossier d'essai des composants existant.
- Modifier : `tests/test_coque_composants.py` (classe `DialogueModalTest`).

**Interfaces (produites) :** `DialogueModal { fenetre; ouvert: bool; titre; texte; libelleNeutre; libellePrincipal;
default property alias visuel; signal neutre(); signal principal() }`. Il se pose en enfant de la fenêtre parente,
voile `overlay` sur elle seule, carte `surface` centrée, boutons `Bouton` (neutre, principal) ; Échap → `neutre`,
Entrée → `principal` ; le focus va au bouton principal à l'ouverture et revient à l'élément d'avant à la
fermeture ; apparition et disparition au ressort de la bible (`overlay`).

- [ ] **Étape 1 : tests qui échouent** : `test_voile_sur_la_fenetre_seulement` (taille du voile = taille de la
  fenêtre d'essai, pas de l'écran), `test_echap_neutre`, `test_entree_principal`, `test_focus_rendu`,
  `test_anime` (opacité intermédiaire relevée pendant l'ouverture).
- [ ] **Étape 2 : lancer, constater l'échec.**
- [ ] **Étape 3 : écrire le composant**, d'après la ligne « Dialogue modal » de la bible (E3, `overlay` + `surface` +
  `field` + `interactive`).
- [ ] **Étape 4 : lancer, constater le succès.**
- [ ] **Étape 5 : committer.** `git commit -m "Composants : dialogue modal sur sa fenêtre parente (L2-102)"`.

### Tâche 6 : plan des écrans `PlanEcrans`

**Fichiers :**
- Créer : `coque/Ecrans/PlanEcrans.qml`.
- Modifier : `coque/Ecrans/essai/shell.qml` (une fenêtre d'essai qui porte le plan), `tests/test_ecrans.py`
  (classe `PlanEcransTest`).

**Interfaces :**
- Consomme : `ecrans.js` (`tailleLogique`, `aimanter`), `EtatEcrans.ecrans`, `EtatEcrans.capotFerme`.
- Produit : `PlanEcrans { ecrans; capotFerme; choisi: string; signal choisir(string nom); signal deposer(string nom,
  int x, int y) }` ; vignettes exposées (`vignette(nom)`) pour les essais.

Zone `field` de 250 px de haut, écrans à l'échelle commune qui fait tenir l'ensemble avec une marge en jeton ;
vignette à l'aplat du médaillon, numéro en haut à gauche, nom et résolution (« Capot fermé » pour l'interne capot
fermé) ; anneau neutre de 2 px (`textSecondary`) sur `choisi` ; liseré d'accent sur la seule vignette sous le
curseur (mémoire « curseur-sans-plaque-orange ») ; écran éteint à 40 % d'opacité ; vignette tenue au-dessus et qui
suit le pointeur ; lâchée, `deposer` en pixels logiques ; nouvelles positions et recadrage au ressort `reveal`.
Le plan n'applique rien lui-même.

- [ ] **Étape 1 : tests qui échouent** : `test_echelle_commune` (rapports de taille des vignettes = rapports logiques),
  `test_glisser_emet_deposer` (glissement simulé par l'IPC d'essai → `deposer("HDMI-A-1", x, y)` en px logiques),
  `test_eteint_pali` (opacité 0,4), `test_capot_ferme_libelle`, `test_un_seul_liseré`.
- [ ] **Étape 2 : lancer, constater l'échec.**
- [ ] **Étape 3 : écrire le composant.**
- [ ] **Étape 4 : lancer, constater le succès.**
- [ ] **Étape 5 : capture contre maquette.** Coque d'essai sur le bureau 2, `grim` de la fenêtre (visée par son
  adresse) à côté de `ecran-v1.html` ouverte dans le Firefox isolé ; écarts corrigés avant de passer à la suite.
- [ ] **Étape 6 : committer.** `git commit -m "Écrans : plan à l'échelle et glisser-déposer (L2-102)"`.

### Tâche 7 : page Écran, recherche et Identifier

**Fichiers :**
- Modifier : `coque/Luminosite/PageEcran.qml`, `coque/Parametres/Registre.qml` (index de la page `ecran`),
  `coque/shell.qml` (calque `FenetreIdentifier` dans le `Variants` des écrans, composant gardé par une propriété,
  D388), liens `Ecrans` dans chaque `coque/*/essai` qui charge la page ou la coque (`grep -rl Luminosite coque/*/essai`),
  `tests/test_parametres.py`, `tests/test_ecrans.py`.
- Créer : `coque/Ecrans/FenetreIdentifier.qml`.

**Interfaces :**
- Consomme : `EtatEcrans` (tâche 4), `PlanEcrans` (tâche 6), `DialogueModal` (tâche 5), `Interrupteur`, `Deroulant`,
  `Onglets`/`Onglet`, `Infobulle`, `ReglageLigne`, `TitreSection`, `Apparition`.
- Produit : alias d'essai `disposition`, `plan`, `reglages`, `dialogue` ; ancres de `atteindre` : `disposition`,
  `resolution`, `frequence`, `echelle`, `rotation`, `identifier`.
- Registre : six entrées d'index, chemins `["ecran", "<ancre>"]`, libellés « Disposition », « Résolution »,
  « Fréquence », « Échelle », « Rotation », « Identifier » ; `exige: "ecrans-plusieurs"` pour Disposition et
  Identifier, `""` pour les autres.

Ordre de la page et libellés : fiche, « Allure ». Phrase d'en-tête : un écran → « Écran intégré · 1920 × 1200 » (nom
et mode de l'écran) ; plusieurs → « N écrans · <noms joints par « et »> ». Titre de la section de l'écran choisi :
son nom, « Affichage » s'il est seul. Fréquences : celles du mode de la résolution choisie, à l'entier quand elles
le sont. Dialogue : anneau d'accent qui se vide en 15 s (`restant`), titre « Garder ce réglage ? », texte
`resume + " L'ancien réglage revient dans " + restant + " s."`, Rétablir → `retablir`, Garder → `garder`.
L'interrupteur Allumé est inactif et porte son infobulle dans les deux cas de la fiche.

- [ ] **Étape 1 : tests qui échouent** (`test_parametres.py`, coque d'essai des Paramètres avec le faux `hyprctl`) :
  `test_un_ecran_sans_disposition`, `test_deux_ecrans_phrase`, `test_recherche_atteint_rotation`,
  `test_echelles_filtrees_dans_la_page`, `test_regler_ouvre_le_dialogue`, `test_echap_retablit`,
  `test_dernier_allume_inactif` ; dans `test_ecrans.py` : `test_identifier_un_calque_par_ecran`.
- [ ] **Étape 2 : lancer, constater l'échec.**
- [ ] **Étape 3 : écrire la page, le registre et le calque.** Avant tout : la maquette `ecran-v1.html` ouverte à côté.
- [ ] **Étape 4 : lancer, constater le succès**, avec `test_icones` et `test_hyprland_entry` si une icône ou une
  règle de calque a été ajoutée (mémoire « recensements-tests »).
- [ ] **Étape 5 : capture contre maquette** de la page entière, un puis deux écrans, dialogue ouvert.
- [ ] **Étape 6 : committer.** `git commit -m "Paramètres : disposition et réglages des écrans (L2-102)"`.

### Tâche 8 : suite complète, recette et documentation

**Fichiers :** bible (composant Plan des écrans, ligne Dialogue modal précisée), carnet (section des écrans :
agencement, fichier d'état, module, minuteur), backlog (L2-102 fait), notes de direction (état et prochaine étape au
dernier paragraphe), journal (Dxx neuf, numéro relu sur `origin/main`), fiche (v1.0).

- [ ] **Étape 1 : suite complète.** `df -h /run/user/$UID` d'abord, puis `make test` et `make check` : tout vert.
- [ ] **Étape 2 : coque relancée** (`systemctl --user restart dunei-coque`, la bibliothèque JS n'est pas relue à chaud)
  et `make install` pour le module Hyprland ; vérifier par `qs -c dunei ipc call ecrans etat`.
- [ ] **Étape 3 : recette avec Nicolas, à l'écran** : glisser le TERRA à gauche, puis au-dessus ; changer l'échelle,
  laisser expirer (retour en 15 s), puis Garder ; `kill` de la coque pendant un compte à rebours (le minuteur
  recharge) ; débrancher et rebrancher le TERRA ; fermer le capot avec le TERRA branché ; redémarrer Hyprland
  (agencement repris). Ce qui ne peut se faire sur caladan est noté « couvert sur le banc » et validé par Nicolas.
- [ ] **Étape 4 : documentation**, puis relecture finale de la branche (sous-agent, diff découpé).
- [ ] **Étape 5 : committer, pousser, PR**, fusion par `gh pr merge <n> --merge` après validation de Nicolas ;
  arrêter le serveur d'aperçu et le Firefox isolé lancés pour la maquette.

## Historique des versions

| Version | Date | Changement |
| --- | --- | --- |
| 0.1 | 2026-12-18 | Première version, d'après la fiche 0.2 |
