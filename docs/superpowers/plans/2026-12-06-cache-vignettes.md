# Cache de vignettes de la galerie (L2-63) — plan d'exécution

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

Version 1.0 — 2026-12-06

**Goal :** la galerie de fonds lit des miniatures WebP précalculées hors de la coque, et ne décode plus l'image pleine
taille que pour une image pas encore traitée.

**Architecture :** un script Python `dunei-vignettes` fabrique et purge les miniatures dans
`${XDG_CACHE_HOME:-~/.cache}/dunei/vignettes` ; la coque calcule le nom de chaque miniature par `Qt.md5` sur une clé
composée dans `galerie.js`, la charge d'abord et se replie sur l'original ; l'`Ouvreuse` lance le script au démarrage,
au rechargement des jetons et à chaque ouverture.

**Tech Stack :** Python 3 et Pillow 13 (`ImageOps.fit`, `ImageOps.exif_transpose`, `Image.draft`, WebP) ; QML Qt 6.12
(`Qt.md5`, rôles `fileName`, `fileModified`, `fileSize` de `FolderListModel`) ; Quickshell (`Process`).

**Spec :** `docs/superpowers/specs/2026-12-06-cache-vignettes-design.md`

## Global Constraints

- Clé : `md5("v1|<nom>|<date en secondes entières>|<taille en octets>|<largeur>x<hauteur>")` en hexadécimal, plus `.webp` ;
  nom de fichier seul, jamais le chemin ; la date est tronquée (`Math.floor(ms / 1000)` en QML, `int(st_mtime)` en Python).
- Miniatures : WebP qualité 90, RGBA si l'image a de la transparence, RGB sinon, recadrage centré Lanczos, à
  `DENSITE = 2` fois les jetons `galerie.largeur` × `galerie.hauteur` (320 × 180 aujourd'hui).
- Dossier du cache : `$XDG_CACHE_HOME/dunei/vignettes` si `XDG_CACHE_HOME` est un chemin absolu, sinon
  `$HOME/.cache/dunei/vignettes`.
- Formats retenus : extensions `jpg`, `jpeg`, `png`, `gif`, `bmp`, `webp`, `tif`, `tiff`, sans égard à la casse.
- Codes de `dunei-vignettes` : 0 succès (images illisibles sautées, dossier absent), 1 cache non inscriptible, 2 arguments
  invalides ; message d'image illisible : `dunei-vignettes : <nom> illisible`.
- Chaque fonction est commentée (titre et rôle, entrées, sorties, erreurs, dépendances), en phrases complètes.
- En cours de feature, seuls les modules de test touchés tournent (`make test T=tests.test_xxx`) ; la suite complète une
  fois avant la PR, après un `df` de `/run/user`.
- La coque en service lit le dépôt : toute modification QML de la branche est en service aussitôt.

## Review Focus

1. Nom d'image à espace, « # », « ? » ou accent : la clé QML et la clé Python doivent coïncider (Tâche 2, test croisé
   sur `a #b?.jpg`).
2. Date à fraction de seconde : la troncature doit donner la même seconde des deux côtés (Tâche 2, date posée à
   x,7 s par `os.utime`).
3. Image remplacée sous le même nom : l'ancienne miniature ne doit jamais s'afficher (Tâche 2).
4. Dossier absent ou démonté : le cache ne doit pas être vidé (Tâche 1).
5. PNG transparent : la miniature garde sa transparence (Tâche 1).

---

### Task 1 : le générateur `dunei-vignettes`

**Files :**
- Create : `config/bin/dunei-vignettes` (exécutable, `#!/usr/bin/env python3`, en-tête au modèle de `dunei-fond`)
- Test : `tests/test_dunei_vignettes.py`

**Interfaces :**
- Produces : la commande `dunei-vignettes <dossier> <cache> <largeur> <hauteur>` ; la fonction
  `cle(nom: str, mtime: float, octets: int, largeur: int, hauteur: int) -> str` (nom de fichier avec `.webp`), que le
  test importe par `importlib.machinery.SourceFileLoader` pour calculer les noms attendus.

- [ ] **Étape 1 : écrire les tests qui échouent.** Classe `DuneiVignettesTest`, dossier temporaire, script lancé par
  `subprocess.run([str(SCRIPT), images, cache, "320", "180"])` :
  - `test_fabrique` : trois images (JPEG 1600 × 900, PNG 900 × 1600, `.JPG` en majuscules) et un `notes.txt` ; code 0 ;
    exactement trois fichiers dans le cache, chacun nommé `cle(nom, st_mtime, st_size, 320, 180)`, au format WebP,
    de taille (320, 180).
  - `test_recadrage_centre` : image 2000 × 900, rouge, avec une bande verte de 200 px à chaque bord gauche et droit ;
    le recadrage en 16:9 ôte exactement ces bandes : la composante verte des pixels de la première et de la dernière
    colonne de la miniature reste sous 40.
  - `test_exif` : JPEG 900 × 1600 portant l'orientation EXIF 6 ; la miniature est du contenu redressé (la couleur du
    quart haut est celle attendue après rotation).
  - `test_transparence` : PNG RGBA entièrement transparent ; la miniature est en mode `RGBA` et son pixel central a un
    alpha de 0.
  - `test_deja_faite` : deuxième exécution, `st_mtime_ns` de chaque miniature inchangé.
  - `test_purge` : un `orphelin.webp` et un `travail.part` posés dans le cache ; après exécution, l'orphelin a disparu, le
    `.part` est intact.
  - `test_dossier_absent` : un cache contenant une miniature, un dossier inexistant ; code 0 et la miniature est toujours
    là.
  - `test_illisible` : `casse.jpg` contenant `b"pas une image"` à côté d'une image valide ; code 0, une seule miniature,
    `dunei-vignettes : casse.jpg illisible` sur la sortie d'erreur.
  - `test_arguments` : trois arguments seulement, puis largeur `0`, puis largeur `abc` ; code 2 à chaque fois.
  - `test_cache_inscriptible` : le cache est un fichier ordinaire ; code 1.

- [ ] **Étape 2 : lancer `make test T=tests.test_dunei_vignettes`** ; attendu : échec, script absent.

- [ ] **Étape 3 : écrire le script.** Fonctions `cle(...)`, `fabriquer(source: Path, cible: Path, taille: tuple[int, int]) -> None`
  (écrit `cible.with_suffix(".part")` puis `os.replace`), `main(argv: list[str]) -> int`. `os.nice(19)` au début de
  `main`. Une exception de Pillow ou d'`OSError` sur une image l'ajoute aux illisibles sans arrêter la boucle. Le
  dossier absent ou illisible rend 0 avant toute purge. Le `.part` doit porter un nom propre à l'exécution
  (`<clé>.<pid>.part`) pour que deux exécutions simultanées ne s'écrasent pas.

- [ ] **Étape 4 : relancer `make test T=tests.test_dunei_vignettes`** ; attendu : tous verts.

- [ ] **Étape 5 : valider.** `git add config/bin/dunei-vignettes tests/test_dunei_vignettes.py`, message
  « Galerie : générateur de miniatures dunei-vignettes (L2-63) ».

### Task 2 : la galerie lit ses miniatures

**Files :**
- Modify : `coque/Galerie/galerie.js` (DENSITE, `cleVignette`, `dossierCache`)
- Modify : `coque/Galerie/Galerie.qml` (propriété `cache`, fonction `apercu`, rôles du délégué)
- Modify : `coque/Galerie/Vignette.qml` (propriété `apercu`, repli)
- Modify : `coque/Galerie/essai/shell.qml` (fonctions IPC `cle`, `dossiercache` ; `monter` accepte un cache ; `etat`
  rend la source de chaque délégué)
- Test : `tests/test_galerie.py`

**Interfaces :**
- Consumes : la clé de la Tâche 1 (`cle` du script, chargé par le test).
- Produces : `galerie.js` → `DENSITE` (2), `cleVignette(nom: string, modifieMs: number, octets: number, largeur: int,
  hauteur: int) -> string` (la chaîne avant hachage, `"v1|nom|secondes|octets|LxH"`), `dossierCache(xdgCache: string,
  home: string) -> string` ; `Galerie.cache: string` (dossier du cache, vide = aucune miniature) ; `Vignette.apercu: string`
  (URL de la miniature, vide = original seul) ; `Vignette.source` exposé en lecture pour les essais.

- [ ] **Étape 0 : capture de référence.** Avant toute modification QML, ouvrir la galerie de la coque en service
  (`qs ipc -c dunei call galerie basculer`, sur un bureau de 1 à 4, sans plein écran) et capturer la presqu'île avec
  `grim` dans `.superpowers/preview/vignettes-avant.png`.

- [ ] **Étape 1 : écrire les tests qui échouent.**
  - `LogiqueTest.test_cle_vignette` : `cle("a #b?.jpg", 1765000000700, 12345, 320, 180)` vaut
    `"v1|a #b?.jpg|1765000000|12345|320x180"`.
  - `LogiqueTest.test_dossier_cache` : `("/x/cache", "/home/n")` → `/x/cache/dunei/vignettes` ; `("", "/home/n")` et
    `("relatif", "/home/n")` → `/home/n/.cache/dunei/vignettes`.
  - `ModuleTest.test_miniatures_lues` : poser sur chaque image du dossier d'essai une date à fraction de seconde
    (`os.utime(ns=…)` à x,7 s), lancer le vrai script sur ce dossier et un cache temporaire, monter la galerie sur ce
    cache ; chaque délégué chargé, `casse.jpg` excepté, a le statut `pret` et une source dans le cache, celle de
    `a #b?.jpg` comprise (clés croisées Python et QML).
  - `ModuleTest.test_repli_original` : cache vide ; chaque délégué chargé lisible a le statut `pret` et une source dans
    le dossier des images ; `casse.jpg` a le statut `erreur`.
  - `ModuleTest.test_image_remplacee` : après le script, réécrire `b.jpg` avec un autre contenu et une autre date, puis
    monter ; le délégué de `b.jpg` a une source dans le dossier des images, pas dans le cache.

- [ ] **Étape 2 : lancer `make test T=tests.test_galerie`** ; attendu : les cinq tests neufs échouent.

- [ ] **Étape 3 : écrire le code.** `Galerie.cache` vaut par défaut `dossierCache(env XDG_CACHE_HOME, env HOME)` ; le
  délégué reçoit `fileName`, `fileModified`, `fileSize` en propriétés requises et passe à la Vignette
  `Fichiers.url(cache + "/" + Qt.md5(cleVignette(...)) + ".webp")`, avec les dimensions `jetons.largeur * DENSITE` et
  `jetons.hauteur * DENSITE` arrondies. La Vignette charge `apercu` tant qu'il n'a pas échoué, puis l'original ; son
  statut ne vaut « erreur » que si l'original échoue. Les en-têtes de `Galerie`, `Vignette`, `galerie.js` et de l'essai
  disent le cache, la clé et le repli.

- [ ] **Étape 4 : relancer `make test T=tests.test_galerie`** ; attendu : tous verts, les anciens compris.

- [ ] **Étape 5 : valider** `coque/Galerie tests/test_galerie.py`, message « Galerie : vignettes lues depuis le cache de
  miniatures, repli sur l'original (L2-63) ».

### Task 3 : l'ouvreuse fait fabriquer les miniatures

**Files :**
- Modify : `coque/Galerie/Ouvreuse.qml` (propriété `vignettes`, fonction `preparer`, processus unique)
- Modify : `coque/Galerie/essai/shell.qml` (l'ouvreuse d'essai lit sa commande dans `DUNEI_ESSAI_VIGNETTES`)
- Test : `tests/test_galerie.py` (classe de l'ouvreuse, ligne 416 environ)

**Interfaces :**
- Consumes : `galerie.js` → `DENSITE`, `dossierCache` ; `Fichiers.developper`.
- Produces : `Ouvreuse.vignettes: var` (commande, `["dunei-vignettes"]` par défaut, vide = aucun lancement) ;
  `Ouvreuse.preparer()` ; la commande lancée est `[...vignettes, dossier, cache, largeur, hauteur]`.

- [ ] **Étape 1 : écrire les tests qui échouent.** Un faux script, chemin passé par `DUNEI_ESSAI_VIGNETTES` dans
  l'environnement de la coque d'essai, ajoute ses arguments en une ligne à un fichier journal puis dort 0,5 s.
  - `test_vignettes_au_demarrage` : une ligne apparaît sans aucune ouverture ; ses arguments valent le dossier des
    jetons développé, le dossier du cache, `320`, `180`.
  - `test_vignettes_a_l_ouverture` : après la fin de la première exécution, `basculer` ajoute une ligne.
  - `test_vignettes_une_a_la_fois` : deux ouvertures et fermetures pendant une même exécution n'ajoutent qu'une ligne.

- [ ] **Étape 2 : lancer `make test T=tests.test_galerie`** ; attendu : les trois tests neufs échouent.

- [ ] **Étape 3 : écrire le code.** `preparer()` ne fait rien si `vignettes` est vide, si les jetons ne sont pas prêts
  ou si le processus tourne ; elle est appelée à la fin de `prechauffer()` et au début d'`ouvrir()`. Un code de sortie
  non nul écrit « galerie : dunei-vignettes a échoué (<code>) » au journal. L'en-tête de l'ouvreuse le dit.

- [ ] **Étape 4 : relancer `make test T=tests.test_galerie`** ; attendu : tous verts.

- [ ] **Étape 5 : valider**, message « Galerie : l'ouvreuse fait fabriquer les miniatures au démarrage et à
  l'ouverture (L2-63) ».

### Task 4 : installation, recette et documentation

**Files :**
- Modify : `docs/journal-decisions.md` (D359, après vérification du dernier numéro sur `origin/main`)
- Modify : backlog (ligne L2-63, version, historique), notes de direction (paragraphe et prochaine étape, version),
  carnet (section de la galerie : `dunei-vignettes`, emplacement du cache, purge à la main), fiche (version si écart)

- [ ] **Étape 1 :** `make install` (lien de `dunei-vignettes` dans `~/.local/bin`), redémarrage de `dunei-coque`,
  vérification que `~/.cache/dunei/vignettes` contient six miniatures.
- [ ] **Étape 2 :** capture de la galerie ouverte dans `.superpowers/preview/vignettes-apres.png`, comparée à la
  référence de la Tâche 2.
- [ ] **Étape 3 :** suite complète (`df /run/user/$UID` d'abord), `make check`.
- [ ] **Étape 4 :** documentation ; prochaine étape des notes : L2-66, à confirmer par Nicolas.
- [ ] **Étape 5 :** relecture finale du diff de la branche, PR, recette de Nicolas à l'écran, fusion par
  `gh pr merge <n> --merge`.

## Historique des versions

| Version | Date | Changement |
|---|---|---|
| 1.0 | 2026-12-06 | Première version |
