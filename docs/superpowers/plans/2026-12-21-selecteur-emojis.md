# Sélecteur d'émojis (L2-72) : plan d'implémentation

Version 0.1, 2026-12-21.

> **Pour les agents :** sous-compétence requise : superpowers:subagent-driven-development (recommandée) ou
> superpowers:executing-plans, tâche par tâche. Les étapes se cochent (`- [ ]`).

**But :** un sélecteur d'émojis dans la presqu'île, ouvert par SUPER + F12 (étoile), qui montre d'abord les émojis
habituels de Nicolas, cherche en français sans accents ni ligatures, et copie l'émoji choisi.

**Architecture :** une chaîne de données épinglée sur le modèle des curseurs (D401) produit `generated/emojis.json`,
déployé à côté des jetons. La logique pure (recherche, usage, bande) vit en JavaScript, l'usage étant mis en commun avec
le lanceur. L'ouvreuse de la galerie est généralisée en une ouvreuse de module de presqu'île, dont la galerie et le
sélecteur héritent ; le module `Emojis` est une bande compacte de la hauteur de la galerie.

**Technologies :** Python 3 (tomllib, urllib, hashlib), Quickshell 0.3.2 (QML, Qt 6), emojibase-data 18.0.0, wl-copy,
Hyprland (Lua), Phosphor bold.

**Fiche :** `docs/superpowers/specs/2026-12-21-selecteur-emojis-design.md` (version 0.2). L'exécutant lit les deux.

## Contraintes globales

- Branche `feat/emojis`, travail dans `~/DuneI` ; `generated/` ne s'édite jamais à la main.
- Chaque fonction porte son commentaire d'en-tête : titre et rôle, entrées, sorties, erreurs, dépendances.
- Commentaires, documentation et messages de commit en français complet ; chaque commit finit par la ligne
  `Co-Authored-By` du modèle qui l'a écrit.
- Couleurs, tailles, durées : jetons seulement (`tokens.toml`, `motion.toml`) ; aucune couleur inventée.
- Données : emojibase-data **18.0.0**, fichiers `fr/data.json` et `fr/messages.json`, version d'émojis admise **≤ 18.0**,
  sans teintes ni groupe `component` (clé 2) ni entrée sans groupe : **1 923 émojis** attendus.
- Jetons `[emojis]` : `recents = 16`, `agrandi = 1.15`, `delai = 10000` (ms), `tenue` entre 600 et 1 000 ms.
- Demi-vie de l'usage : 14 jours (`poids` du lanceur, inchangé).
- Raccourcis : SUPER + `XF86Favorites` et SUPER + `F12` → `qs ipc -c dunei call emojis basculer`.
- Icônes Phosphor en graisse bold (D101). Accent seulement sur l'élément sous le curseur (D197, D199).
- Essais de la coque : `qs -n -c dunei` ; liens `essai/` partout où un module est chargé ; un `.pragma library` modifié
  demande un redémarrage de `dunei-coque` avant toute vérification par IPC ; icône neuve : redémarrer la coque.
- Tests ciblés en cours de tâche (`make test T="emojis lanceur"`) ; suite complète (`make check`) une seule fois avant la PR.

## Écart à la fiche, décidé par Claude

- **`fr/data.json` au lieu de `fr/compact.json`.** Le fichier compact ne porte pas la version d'émoji de chaque entrée,
  nécessaire au filtre ≤ 18.0 ; `data.json` (796 Ko) porte tout ce que le compact porte, plus `version`.
- **Une fenêtre glissante de délégués plutôt qu'une `ListView`.** La bande est un `Repeater` d'environ vingt délégués
  réemployés, dont chacun affiche l'élément `premier + i` et se place à `x = (premier + i) × pas − ressort.value`.
  C'est le recyclage voulu par la fiche sans aucun `contentX` qu'une vue reprendrait d'elle-même (leçon de L2-60).

## Points de relecture

Cinq cas que la fiche implique sans qu'aucune tâche ne les nomme ; chacun a son test dans la tâche indiquée.

1. **Saisie sans résultat** (« zzzz ») : bande vide, libellé « Aucun émoji » en `textSecondary`, Entrée sans effet,
   rien de copié (tâche 4, `test_saisie_sans_resultat`).
2. **Catalogue absent** (`emojis.json` non déployé) : le sélecteur s'ouvre sur « Catalogue d'émojis absent » et se
   referme normalement ; aucune erreur QML (tâche 4, `test_catalogue_absent`).
3. **Relevé d'usage périmé** : une clé d'usage qui n'est plus au catalogue n'entre pas dans les récents (tâche 2,
   `test_recents_ignore_inconnus`).
4. **Émojis à plusieurs points de code** (❤️ avec VS16, 👨‍👩‍👧 avec ZWJ, 🇫🇷) : copiés à l'octet près (tâche 4,
   `test_copie_multipoints`).
5. **Galerie puis émojis, et l'inverse** : un seul changement de module dans la presqu'île, jamais un passage par les
   bureaux (tâche 3, `test_remplacement_sans_saut`).

---

### Task 1: données épinglées et générées

**Fichiers :**
- Créer : `emojis/emojis.toml`, `emojis.py`, `generate_emojis.py`, `emojis/sources/` (versionné)
- Modifier : `Makefile` (cibles `sources-emojis`, `emojis` ; `emojis` dans `generes` et `install`), `deploy.py`
  (`COQUE` : `("emojis.json", None, "emojis")`, la marque étant la clé `_generated` du JSON comme pour `energie.json` :
  suivre ce que `deploy.py` fait d'`energie.json`)
- Tests : `tests/test_emojis_donnees.py`, `tests/test_deploy.py` (le recensement de `COQUE` suit)

**Interfaces :**
- Produit `generated/emojis.json` :
  `{"_generated": "GÉNÉRÉ depuis emojis/emojis.toml par generate_emojis.py. Ne pas modifier à la main.",
  "version": "0.1.0", "emoji": "18.0", "categories": [{"cle", "nom", "debut"}], "emojis": [{"c", "n", "m", "g", "r"}]}`
  où `c` est le caractère (`emoji` d'emojibase), `n` le nom (`label`), `m` les mots-clés (`tags`), `g` l'indice de
  catégorie, `r` la forme de recherche : `[normaliser(n)] + [normaliser(k) for k in m]`. Émojis rangés par `order` ;
  `categories` dans l'ordre des groupes, `nom` tiré de `messages.json` avec la majuscule initiale, `debut` l'indice du
  premier émoji de la catégorie.
- Produit `normaliser(texte: str) -> str` dans `generate_emojis.py` : minuscules, `œ`→`oe`, `æ`→`ae`, U+202F et U+00A0
  → espace, `’`→`'`, NFD puis retrait des diacritiques (catégorie Unicode `Mn`). La tâche 2 en fait le jumeau JS.

- [ ] **Étape 1 : la table.** `emojis/emojis.toml` : `version = "0.1.0"`, `emoji_max = 18.0`, et
  `[sources.donnees]` (`url = "https://cdn.jsdelivr.net/npm/emojibase-data@18.0.0/fr/data.json"`,
  `sha256 = "cc3a46bc4bf443823325ac30cfbd77484d6c355e2643f9794a93361e29114cb7"`), `[sources.messages]`
  (`.../fr/messages.json`, `sha256 = "c0ef317d83462c4207662812054f6949d6d04dc9f64267e819e0b7fbebc38449"`), plus
  `[categories]` : clé emojibase → nom d'icône (`smileys-emotion` → `dunei-emojis-visages`, `people-body` → `…-personnes`,
  `animals-nature` → `…-nature`, `food-drink` → `…-nourriture`, `travel-places` → `…-voyages`, `activities` →
  `…-activites`, `objects` → `…-objets`, `symbols` → `…-symboles`, `flags` → `…-drapeaux`). L'icône s'ajoute alors
  aux catégories générées (`"icone"`).

- [ ] **Étape 2 : tests qui échouent.** `tests/test_emojis_donnees.py` :

```python
def test_normaliser(self):
    self.assertEqual(normaliser("Cœur"), "coeur")
    self.assertEqual(normaliser("ŒIL"), "oeil")
    self.assertEqual(normaliser("ex\u202faequo"), "ex aequo")
    self.assertEqual(normaliser("aujourd’hui"), "aujourd'hui")
    self.assertEqual(normaliser("Éléphant"), "elephant")

def test_filtre(self):  # sur un data.json factice : teinte, component, sans groupe, version 19 → exclus
    ...  # assertEqual([e["c"] for e in genere["emojis"]], ["😀", "🐶"])

def test_genere_reel(self):  # sur emojis/sources/
    self.assertEqual(len(genere["emojis"]), 1923)
    self.assertEqual([c["cle"] for c in genere["categories"]][0], "smileys-emotion")
    self.assertNotIn("component", [c["cle"] for c in genere["categories"]])
    self.assertIn("coeur", " ".join(next(e for e in genere["emojis"] if e["c"] == "❤️")["r"]))

def test_genere_a_jour(self):  # generated/emojis.json == sortie du générateur
def test_somme_refusee(self):  # emojis.verifier lève ValueError sur une somme fausse
def test_police_couvre(self):  # skipUnless fc-query et Noto Color Emoji : chaque point de code hors U+200D/U+FE0F couvert
```

- [ ] **Étape 3 :** lancer `python3 -m unittest tests.test_emojis_donnees -v` → échec (modules absents).
- [ ] **Étape 4 : `emojis.py`** (`make sources-emojis`), sur le modèle de `curseurs.py` : `verifier(donnees, attendue)`
  (réutiliser celle de `curseurs.py` par import plutôt que la copier), `rafraichir(repo) -> list[str]` qui écrit chaque
  source telle quelle sous `emojis/sources/<nom>.json`. Lancer `make sources-emojis` et versionner les deux fichiers.
- [ ] **Étape 5 : `generate_emojis.py --out generated`** (`make emojis`) : `normaliser`, `generer(table, donnees,
  messages) -> dict`, `main()` ; écriture JSON en UTF-8 sans échappement ASCII, indentation nulle (le fichier est lu,
  pas relu par un humain) mais `_generated` en première clé.
- [ ] **Étape 6 :** tests de l'étape 2 et `tests.test_deploy` → verts ; `make generes` passe après `git add generated/emojis.json`.
- [ ] **Étape 7 : commit** « Émojis : données épinglées et catalogue généré (L2-72) ».

### Task 2: logique JavaScript commune et mémoire d'usage

**Fichiers :**
- Créer : `coque/Composants/usage.js`, `coque/Composants/MemoireUsage.qml`, `coque/Emojis/emojis.js`,
  `coque/Emojis/qmldir`, `coque/Emojis/essai/logique/shell.qml` (+ liens), `tests/test_emojis.py`
- Modifier : `coque/Lanceur/lanceur.js` (délègue à `usage.js`), `coque/Lanceur/MemoireLanceur.qml` (devient un
  `MemoireUsage`), `coque/Composants/qmldir`, les dossiers `coque/Lanceur/essai/*` (lien `Composants` pour que
  `../Composants/usage.js` se résolve depuis le lien de `lanceur.js`)

**Interfaces :**
- `usage.js` (`.pragma library`) : `normaliser(texte) -> string` (même règle que la tâche 1 : minuscules, puis `œ`/`æ`,
  U+202F/U+00A0, `’`, NFD sans diacritiques) ; `scoreNormalise(t, s) -> 0..4` (les paliers de `score` sur des
  chaînes déjà normalisées) ; `score(texte, saisie)` ; `pertinence(champs, saisie)` ; `depuis(paires)` ;
  `noter(usage, cle, maintenant)` ; `poids(usage, maintenant)` ; `assainir(brut, garder)` où `garder(cle) -> bool`
  (toutes les clés si absent).
- `lanceur.js` garde ses noms exportés : `normaliser`, `score`, `pertinence`, `depuis`, `poids` délèguent ; `noter` et
  `assainir` appliquent `duree` puis délèguent. Aucun appelant du lanceur ne change.
- `MemoireUsage.qml` : `property string nom` (nom du fichier dans `DUNEI_ETAT_DIR`, à défaut `Quickshell.stateDir`),
  `property var garder`, `property var usage`, `function noter(cle)`. `MemoireLanceur` = `MemoireUsage { nom:
  "lanceur.json"; garder: Logique.duree }`.
- `emojis.js` (`.pragma library`, importe `../Composants/usage.js`) :
  - `rang(emoji, s) -> int` : `max(scoreNormalise(r[0], s), max(scoreNormalise(r[k], s)) − 1 pour k ≥ 1, 0)`.
  - `rechercher(emojis, saisie, poids) -> Array<emoji>` : rang > 0, triés par rang, poids (`poids[c]`), puis ordre.
  - `recents(emojis, poids, n) -> Array<emoji>` : clés de poids > 0 présentes au catalogue, poids décroissant, n au plus.
  - `bande(emojis, categories, recents) -> {elements: Array<emoji>, debuts: Array<{cle, index}>}` : récents puis
    catalogue ; `debuts` commence par `{cle: "recents", index: 0}` si des récents existent.
  - `categorieA(debuts, i) -> string` ; `sauter(debuts, i, sens) -> int` (début de catégorie suivant ou précédent,
    borné, sans bouclage ; `sens` vaut ±1) ; `deplacer(i, pas, n) -> int` (borné, −1 si n = 0).

- [ ] **Étape 1 : tests qui échouent** (`tests/test_emojis.py`, classe `LogiqueTest(EssaiCoque)` sur le modèle de
  `test_lanceur.LogiqueTest`, IPC `appeler`) :

```python
def test_normaliser_jumeau(self):  # JS == Python (generate_emojis.normaliser) sur 50 noms et mots-clés tirés du catalogue
def test_ligatures(self): self.assertEqual(self.appeler("normaliser", "Cœur"), "coeur")
def test_rechercher_coeur(self):   # "coeur" et "cœur" donnent le même premier résultat, ❤️ parmi les dix premiers
def test_rang_nom_avant_motcle(self):  # un émoji dont le NOM commence par la saisie passe devant un mot-clé
def test_usage_departage(self):    # à rang égal, le plus gros poids passe devant
def test_recents_ignore_inconnus(self):  # poids {"❤️": 3, "🦖x": 9} → ["❤️"] seulement
def test_recents_seize(self):      # 20 clés de poids positif → 16
def test_bande_debuts(self):       # debuts[0] == {"cle": "recents", "index": 0}, debuts[1]["index"] == nombre de récents
def test_sauter(self):             # Tab depuis le milieu d'une catégorie → début de la suivante ; au bout, reste
def test_memoire(self):            # noter("😀") deux fois → usage["😀"]["n"] == 2 dans emojis.json de l'essai
```

- [ ] **Étape 2 :** `make test T="emojis"` → échec.
- [ ] **Étape 3 :** écrire `usage.js` en déplaçant le code de `lanceur.js` (mêmes commentaires, `normaliser` étendu),
  puis faire déléguer `lanceur.js` ; `MemoireUsage` et `MemoireLanceur` ; `emojis.js` ; coque d'essai de la logique.
- [ ] **Étape 4 :** `make test T="emojis lanceur"` → vert, le lanceur sans régression. Redémarrer `dunei-coque`
  (bibliothèque JS relue) et vérifier qu'une recherche du lanceur répond.
- [ ] **Étape 5 : commit** « Émojis : logique de recherche et usage mis en commun avec le lanceur (L2-72) ».

### Task 3: ouvreuse de module généralisée

**Fichiers :**
- Créer : `coque/Presquile/OuvreuseModule.qml` (+ `qmldir`)
- Modifier : `coque/Galerie/Ouvreuse.qml` (racine `OuvreuseModule`), `coque/Galerie/essai/shell.qml` si besoin
- Tests : `tests/test_galerie.py` (inchangé, doit rester vert), `tests/test_presquile.py` ou `test_emojis.py`

**Interfaces :**
- `OuvreuseModule` (Scope) reprend de l'ouvreuse actuelle, sans rien de propre à la galerie : `famille`, `exclusif`,
  `ouvert`, `cible`, `presquiles`, `ecranActif`, `pleinEcran`, `inscrire(p)`, `retirer(p)`, `basculer()`, `ouvrir()`,
  `rendre()`, la prise du clavier (`HyprlandFocusGrab`), la phase « entree » qui appelle `montee.relancer()` puis
  `montee.forceActiveFocus()`, et `onFini` du module monté qui referme. Paramètres : `property string cle` (clé de
  l'arbitre), `property Component module`, `property int priorite: 4`. Sorties : `readonly property var montee` (l'ex
  `_montee`, renommé partout, essai compris), `signal ouverture()` émis au début d'`ouvrir()` avant les refus.
- Contrat d'un module ouvert par elle : `FocusScope`, `required property var ecran`, `function relancer()`,
  `signal fini(string valeur)`.
- `Ouvreuse.qml` (galerie) : `OuvreuseModule { cle: "galerie"; module: galerie; onOuverture: preparer() }`, garde
  `galerie`, `hauteurModule`, `prechauffer`, `preparer`, `appliquer`, les processus, la `Connections` sur `montee.choisi`
  et l'IPC « galerie ». L'ordre d'`ouvrir()` ne change pas : `demander`, puis `ouvert`, puis `Overlays.ouvrir`.

- [ ] **Étape 1 : test qui échoue** `test_remplacement_sans_saut` : dans la coque d'essai des émojis (tâche 4 la
  complète ; ici avec un module factice de même contrat), ouvrir la galerie, puis l'autre ouvreuse sur la même
  presqu'île ; relever la suite des `module` de la presqu'île : `[galerie, autre]`, sans `Bureaux` entre les deux ;
  et l'inverse. La galerie se retrouve fermée (`ouvert` faux) et hors du registre `Overlays`.
- [ ] **Étape 2 :** extraire `OuvreuseModule`, faire hériter la galerie.
- [ ] **Étape 3 :** `make test T="galerie presquile emojis"` → vert ; à l'écran, SUPER + W ouvre et referme toujours la
  galerie (capture grim).
- [ ] **Étape 4 : commit** « Presqu'île : ouvreuse de module généralisée, la galerie en hérite (L2-72) ».

### Task 4: le module Émojis

**Fichiers :**
- Créer : `coque/Emojis/Catalogue.qml` (singleton), `coque/Emojis/Emojis.qml`, `coque/Emojis/OuvreuseEmojis.qml`,
  `coque/Emojis/essai/shell.qml` (+ liens `Composants`, `Presquile`, `Theme`)
- Modifier : `tokens.toml` (table `[emojis]`), le générateur ou le schéma des jetons s'il filtre les tables (suivre le
  chemin de `[galerie]` jusqu'à `coque-tokens.json`, golden compris), `icones/correspondances.toml` (groupe `[emojis]` :
  les neuf noms de la tâche 1 → `smiley`, `hand-waving`, `leaf`, `fork-knife`, `airplane`, `soccer-ball`, `lightbulb`,
  `heart`, `flag` ; `dunei-emojis-recents` → `clock-counter-clockwise`), `icones/phosphor/` (par `make phosphor`),
  `generated/icons/` (par `make icones`), `coque/shell.qml` (instance `OuvreuseEmojis`, inscription des presqu'îles,
  `reserve` inchangée), `coque/Barre/` ou tout autre endroit qui charge `Presquile` et a besoin du lien `essai/`
- Tests : `tests/test_emojis.py` (classe `ModuleTest`), `tests/test_icones.py` (recensement)

**Interfaces :**
- Jetons `[emojis]` : `largeur = 720`, `taille = 28` (px de police des émojis de la bande), `pas = 40` (px d'un
  emplacement), `recents = 16`, `agrandi = 1.15`, `delai = 10000`, `tenue = 800` ; commentaires à la manière de
  `[galerie]`. Hauteur : celle de la galerie (`galerie.hauteur` + 2 × `presquile.marge`), aucune nouvelle réserve.
- `Catalogue` (singleton) : `emojis`, `categories` (lus de `Theme.dir + "/emojis.json"` par `FileView`, une fois),
  `pret`, `absent` ; `memoire` (`MemoireUsage { nom: "emojis.json" }`) ; `poids()` ; `noter(c)`. Les essais remplacent
  le chemin.
- `Emojis.qml` (FocusScope, contrat de la tâche 3) : `saisie`, `elements`, `debuts`, `index`, `categorie`,
  `copie` (caractère validé, "" avant) ; `relancer()`, `aller(pas)`, `sauter(sens)`, `valider(i)`, `abandonner()`,
  `touche(cle, modificateurs) -> bool` ; `signal choisi(string emoji)`, `signal fini(string emoji)`.
  Haut : champ (`elevation.field.fill`, `borderSubtle`, `insetShadow`, curseur de texte en `accentStandalone`), libellé
  (nom en `textPrimary` puis mots-clés en `textSecondary`, à défaut nom de la catégorie visible), glyphes de catégories
  (`textPrimary` pour la visible, `textTertiary` sinon, accent pour celui sous le pointeur ; clic → `sauter` jusqu'à
  elle). Bas : la bande à fenêtre glissante, ressort `navigate` nature « deplacement » ; l'émoji sous le curseur grandit
  à `agrandi` au ressort `state`, sans plaque. Souris et clavier pilotent le même `index` (D197). Toute touche, survol et
  molette relancent le délai. Valider : `choisi(c)`, puis le contenu passe en fondu sur « c Copié » centré (la largeur
  implicite se resserre si `Scene` suit un changement de `implicitWidth` du module monté, sinon elle reste), puis
  `fini(c)` après `tenue`. Après la validation, plus rien n'agit. En mouvement réduit, fondus seulement.
- `OuvreuseEmojis` : `OuvreuseModule { cle: "emojis"; module: Component { Emojis {} } }` ; `property var commande:
  ["wl-copy"]` ; `onChoisi` du module monté → processus `[...commande, emoji]` (journal « émojis : wl-copy a échoué
  (<code>) » sur un code non nul) et `Catalogue.noter(emoji)` ; `IpcHandler { target: "emojis" }` avec `basculer()` et
  `etat()` (JSON `{ouvert, montee, focus, clavier, saisie, index, copie}`).

- [ ] **Étape 1 : tests qui échouent** (`ModuleTest`, coque d'essai avec presqu'îles factices comme celle de la galerie,
  commande de copie remplacée par un script qui écrit son argument dans un fichier) :

```python
def test_ouvrir_fermer(self):          # basculer deux fois ; Échap ; clic hors de l'encoche
def test_plein_ecran_muet(self):       # pleinEcran vrai → rien ne s'ouvre ; un plein écran qui commence referme
def test_delai_relance(self):          # délai d'essai court : une touche avant l'échéance le repousse
def test_frappe_sans_clic(self):       # taper "coeur" → saisie "coeur", index 0, élément 0 contient "coeur" dans r
def test_saisie_sans_resultat(self):   # "zzzz" → elements vide, Entrée ne copie rien, libellé "Aucun émoji"
def test_fleches_tab(self):            # Droite ×3 → index 3 ; Tab → debuts[1] ; Maj+Tab → debuts[0]
def test_copie_multipoints(self):      # valider ❤️ puis 👨‍👩‍👧 puis 🇫🇷 : le fichier reçoit les octets exacts
def test_copie_note_usage(self):       # après une copie, Catalogue.poids()[c] > 0 et c en tête des récents à la réouverture
def test_catalogue_absent(self):       # chemin vide → "Catalogue d'émojis absent", fermeture normale, aucun warning QML
def test_hauteur_egale_galerie(self):  # implicitHeight du module == hauteurModule de l'ouvreuse de la galerie
def test_remplacement_sans_saut(self): # celui de la tâche 3, cette fois avec le vrai module
```

- [ ] **Étape 2 :** `make test T="emojis"` → échec.
- [ ] **Étape 3 :** jetons (`make tokens`, golden à jour s'il le faut), icônes (`make phosphor`, `make icones`,
  `test_icones` à jour), `Catalogue`, `Emojis`, `OuvreuseEmojis`, branchement dans `shell.qml`.
- [ ] **Étape 4 :** `make test T="emojis galerie icones coque_theme"` → vert. `make install`, redémarrer `dunei-coque`,
  puis `qs ipc -c dunei call emojis basculer` et `etat` répondent.
- [ ] **Étape 5 : commit** « Émojis : module de la presqu'île, catalogue et copie (L2-72) ».

### Task 5: raccourci

**Fichiers :** modifier `config/hypr/donnees/raccourcis.lua` (après la galerie, commentaire « Coque : le sélecteur
d'émojis (L2-72) ; la touche étoile émet XF86Favorites sans Fn, F12 avec. »), `tests/test_hyprland_clavier.py`
(`"SUPER + XF86Favorites"` et `"SUPER + F12"` → `("dsp.exec_cmd(qs ipc -c dunei call emojis basculer)", "{}")`), et
`tests/test_hyprland_entry.py` si son recensement l'exige.

- [ ] **Étape 1 :** test qui échoue, `make test T="hyprland_clavier hyprland_entry"`.
- [ ] **Étape 2 :** deux `ajouter({ …, groupe = g, description = "Émojis" })`.
- [ ] **Étape 3 :** tests verts ; `make install`, recharger Hyprland, SUPER + étoile ouvre le sélecteur sur `caladan`.
- [ ] **Étape 4 : commit** « Raccourci : SUPER + F12 ouvre le sélecteur d'émojis (L2-72) ».

### Task 6: vérification

- [ ] **Étape 1 :** capture grim de l'écran réel, jour et nuit, sélecteur ouvert sur le bureau 1 ; comparaison à
  `.superpowers/preview/emojis-v2.html` (variante D) ; corriger les écarts avant de montrer quoi que ce soit.
- [ ] **Étape 2 :** `df -h /run/user/1000`, puis `make check` complet : vert.
- [ ] **Étape 3 :** relecture finale du diff entier par un sous-agent (découpée si le diff est gros), contre la fiche,
  ce plan et la bible ; corriger ce qu'elle trouve.
- [ ] **Étape 4 :** recette 1 à 7 de la fiche avec Nicolas, à l'écran.

### Task 7: documentation

- [ ] Journal : décisions de L2-72 (numéros Dxx relus sur `origin/main` avant d'écrire) : choix de Nicolas, `data.json`,
  fenêtre glissante, ouvreuse généralisée, partage de `usage.js`.
- [ ] Backlog : L2-72 fait. Notes de direction : état, correction de « la PR #123 reste à fusionner », dernier
  paragraphe nommant la prochaine étape (recette de sortie du lot 2, étiquette `lot2`).
- [ ] Carnet : raccourci, cibles `make sources-emojis` et `make emojis`, fichier déployé, relevé d'usage.
- [ ] Bible : le module Émojis dans la section « Presqu'île ».
- [ ] Commit « Documentation : sélecteur d'émojis (L2-72) », push, PR.

## Historique des versions

| Version | Date | Changement |
| --- | --- | --- |
| 0.1 | 2026-12-21 | Première rédaction, d'après la fiche 0.2 et le plan validé par Nicolas |
