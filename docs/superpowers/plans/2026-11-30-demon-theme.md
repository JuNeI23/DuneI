# L2-26 · Démon de thème et rechargement à chaud — plan d'implémentation

> **Pour les agents d'exécution :** sous-compétence exigée : superpowers:subagent-driven-development (recommandée)
> ou superpowers:executing-plans, tâche par tâche. Les étapes se cochent (`- [ ]`).

Version 0.1. Historique en fin de document.

**But :** faire suivre le thème (famille, moment, teinte) par la coque, Hyprland, kitty, GTK, Qt/KDE, le portail et
Code, sans processus au repos, et lier la teinte au fond d'écran.

**Architecture :** une unité systemd utilisateur `dunei-theme.path` surveille `theme.json` et `bureau.json` et lance
un service `oneshot`, `dunei-theme-appliquer`, qui décide la teinte du fond, régénère en mémoire par `dunei_theme`,
écrit les seules sorties changées, recharge dans un ordre fixe, puis reboucle tant que ses entrées bougent. La coque
anime la bascule et présente la proposition de teinte d'un fond neuf dans la presqu'île.

**Technologies :** Python 3 (bibliothèque standard, Pillow et numpy déjà présents pour l'extraction), unittest,
bash et jq, systemd utilisateur (`.path`), Quickshell/QML, gsettings, hyprctl, D-Bus (`gdbus` ou `busctl`).

**Fiche :** `docs/superpowers/specs/2026-11-29-demon-theme-design.md` (version 0.3, voir tâche 0). Les exécutants
lisent la fiche et le plan.

## Contraintes globales

- `generated/` ne s'édite jamais à la main (D77) : il se régénère par `make tokens` et `make golden`.
- Code agnostique de la machine : aucun chemin propre à `caladan`, chemins tirés de `XDG_CONFIG_HOME`,
  `XDG_STATE_HOME`, `XDG_DATA_HOME` (défauts `~/.config`, `~/.local/state`, `~/.local/share`).
- Chaque fonction porte un commentaire : titre et rôle, entrées, sorties, erreurs, dépendances. Français soigné.
- Toute écriture d'un fichier de l'utilisateur se fait par fichier temporaire dans le même dossier puis `os.replace`.
- DuneI n'écrase jamais un fichier écrit par l'utilisateur : il ajoute un import ou fusionne ses seules clés.
- `theme.json` : `make install` ne le crée ni ne l'écrase (D83).
- Teintes : entiers de 0 à 355 par pas de 5 ; défaut `theme.hue` (55), repli `theme.fallback_hue` (255).
- Regroupement : 100 ms de calme, 500 ms au plus ; Hyprland rechargé une fois au plus par tour.
- Ordre des rechargements : Hyprland → GTK3 (`gtk-theme`) → `color-scheme` → pulsation `reduced-motion` (100 ms) →
  `notifyChange(0, 0)` KDE → `SIGUSR1` kitty. Un outil absent : étape sautée et notée, jamais fatale.
- Tests : unittest, `python3 -m unittest tests.test_<module>` ciblé en cours de tâche ; la suite complète
  (`make check`) une seule fois avant la PR. Faux binaires : groupe de processus tué en fin de test.
- Essais visibles sur les bureaux 1 à 4 seulement. Commits signés `Co-Authored-By` du modèle qui les écrit.

## Points de relecture

Cas que la fiche implique sans qu'un test d'émetteur les couvre ; chacun reçoit son test dans la tâche indiquée.

1. **« Garder » réécrit une teinte identique** : le contenu de `theme.json` ne change pas, seul son inode change ;
   le service doit y voir une réponse (empreinte des entrées comprenant `st_mtime_ns` et `st_ino`) — tâche 4.
2. **Bascule jour/nuit pendant qu'une proposition attend** : ce n'est pas une réponse, la proposition reste — tâche 4.
3. **Image du fond disparue ou illisible** : le fond est traité comme inconnu sans extraction, aucune proposition,
   erreur au journal, le reste du tour s'applique — tâche 4.
4. **`theme.json` absent, vide ou invalide** : famille et moment par défaut, teinte de `tokens.toml`, aucun plantage
   et `theme.json` jamais créé par le service hors réponse à un fond connu — tâche 6.
5. **`kdeglobals` ou `settings.json` de l'utilisateur avec ses propres clés et commentaires** : tout reste en place
   au caractère près hors des clés DuneI — tâches 5 et 9.

---

### Tâche 0 : fiche 0.3, GTK3 sur adw-gtk3

La fiche dit « sur Adwaita claire ou sombre », mais `emit_gtk3` émet les couleurs nommées de libadwaita, que seul
adw-gtk3 lit ; Adwaita de GTK3 les ignore. Corriger la fiche avant tout code.

**Fichiers :** modifier `docs/superpowers/specs/2026-11-29-demon-theme-design.md`.

- [ ] Ligne GTK3 du tableau « Cibles » : « sur `adw-gtk3` ou `adw-gtk3-dark` selon le moment (paquet
  `adw-gtk-theme`) ». Paquets : ajouter `adw-gtk-theme`. Version 0.3 et ligne d'historique.
- [ ] Commit `Conception : GTK3 posé sur adw-gtk3, version 0.3 (L2-26)`.

### Tâche 1 : teintes valides

**Fichiers :** créer `dunei_theme/teintes.py`, `tests/test_teintes.py` ; modifier `Makefile` (cible `check`).

**Interfaces produites :**
- `echecs(data: dict, teinte: int) -> list[str]` : pour chaque couple de `model.themes(data)`, les messages de
  `checks.planchers(m)` et ceux de `checks.contrast(m)` qui portent sur `meta.contrast_floor` (pas sur la cible), où
  `m = model.resolve(model.theme_data(data, f, mo), teinte)`. Liste vide : teinte permise.
- `valides(data: dict) -> list[int]` : teintes de 0 à 355 par `hue_step`, triées, `echecs` vide. Mise en cache par
  identité de `data` (le calcul résout 72 × nombre de thèmes).
- `recaler(teinte: float, permises: list[int]) -> int` : la permise la plus proche sur le cercle ; à égalité, la plus
  basse. `ValueError` si `permises` est vide.
- `python3 -m dunei_theme.teintes [tokens.toml]` : imprime les teintes interdites, code 1 si `theme.hue` ou
  `theme.fallback_hue` en fait partie.

- [ ] **Tests** `test_teintes.py` : `test_defaut_et_repli_permis` (55 et 255 dans `valides`) ;
  `test_interdites_connues` (10, 75, 80, 150, 290, 350 absentes — valeurs relevées par la relecture de la fiche ;
  si une de ces valeurs passe, la retirer après vérification par `echecs`) ; `test_recaler_plus_proche`
  (`recaler(77, [55, 70, 85]) == 70`) ; `test_recaler_egalite_plus_basse` (`recaler(77.5, [70, 85]) == 70`) ;
  `test_recaler_cercle` (`recaler(358, [5, 340]) == 5`) ; `test_cli_echoue_si_defaut_interdit` (copie de
  `tokens.toml` avec `hue = 10`, code 1).
- [ ] Lancer, constater l'échec, implémenter, relancer : `python3 -m unittest tests.test_teintes`.
- [ ] `Makefile` : `check` lance `python3 -m dunei_theme.teintes tokens.toml` avant `test`.
- [ ] Commit `Teintes : liste des teintes permises et recalage (L2-26)`.

### Tâche 2 : émetteurs neufs, schéma et cibles

**Fichiers :** modifier `dunei_theme/emitters/__init__.py`, `quickshell.py`, `gtk.py` ; créer
`dunei_theme/emitters/kitty.py` ; `tests/test_emetteurs_l226.py` ; régénérer `generated/` et `tests/golden/`.

**Interfaces produites :**
- `quickshell.emit` ajoute `"_schema": 1` juste après `_generated`, et `"teintes": valides(raw)` (liste d'entiers),
  lue par `dunei-theme` et par la coque.
- `kitty.emit(model) -> str` : en-tête de marque (ligne 2 `GÉNÉRÉ depuis tokens.toml`), puis `background`,
  `foreground`, `selection_background`, `selection_foreground`, `cursor`, `cursor_text_color`, tirés des rôles
  existants (fond = surface E0 de la coque, texte = `role_text`, sélection = accent de sélection et `on_accent`,
  curseur = accent). Aucune couleur hors du modèle.
- `gtk.emit_gtk3_theme(model) -> str` : `@import url("file:///usr/share/themes/adw-gtk3{-dark}/gtk-3.0/gtk.css");`
  (`-dark` si le moment est sombre, d'après `meta.mode`), puis `emit_gtk3(model)`.
- `TARGETS` perd `tokens.css` et `appearance-portal.conf` (les émetteurs `css` et `portal` et leurs tests partent
  aussi s'ils n'ont plus d'usage ; vérifier les tests du crochet qui citaient `tokens.css` et les repointer sur un
  autre fichier de `generated/`) ; gagne `kitty-couleurs.conf` → `kitty.emit`.

- [ ] **Tests** : `test_schema_present` (`_schema == 1`, deuxième clé) ; `test_teintes_dans_coque` (55 dans
  `teintes`) ; `test_kitty_six_cles` (six clés exactement, valeurs `#rrggbb`, pour les trois thèmes) ;
  `test_gtk3_theme_importe_adw` (nuit → `adw-gtk3-dark`, jour → `adw-gtk3`) ; `test_cibles_retirees`.
- [ ] Échec, implémentation, `python3 -m unittest tests.test_emetteurs_l226`.
- [ ] `make tokens && make golden`, contrôler le diff de `generated/` (clés neuves, fichiers retirés), commit
  `Émetteurs : kitty, thème GTK3, schéma et teintes permises dans la coque (L2-26)`.

### Tâche 3 : `dunei-theme teinte`

**Fichiers :** modifier `config/bin/dunei-theme`, `tests/test_dunei_theme.py`.

**Interfaces :** consomme `.teintes` de `coque-tokens.json` (tâche 2). Produit `theme.json`
`{"famille", "moment", "teinte"?}` ; la forme `teinte <degrés>` quantifie au pas de 5 (arrondi au plus proche),
refuse une valeur non numérique ou interdite (code 2, message sur la sortie d'erreur) ; toutes les autres formes
recopient la `teinte` présente si elle existe.

- [ ] **Tests** : `test_teinte_quantifiee` (`teinte 57` → 55) ; `test_teinte_interdite_refusee` (code 2, fichier
  intact) ; `test_bascule_garde_teinte` ; `test_teinte_sans_theme_json` (famille et moment par défaut) ;
  `test_teinte_reecrit_meme_valeur` (inode changé : la réponse « Garder » doit déclencher l'unité `.path`).
- [ ] Échec, implémentation, `python3 -m unittest tests.test_dunei_theme`, commit
  `dunei-theme : forme teinte, validée contre les teintes permises (L2-26)`.

### Tâche 4 : état et décision du fond

**Fichiers :** créer `dunei_theme/appliquer/__init__.py`, `etat.py`, `fond.py` ; `tests/test_appliquer_fond.py`.

**Interfaces produites :**
- `Chemins` (dataclass) : `theme`, `bureau`, `coque_dir`, `teintes`, `proposition`, `applique`, `verrou` ;
  `Chemins.depuis_env(env: Mapping[str, str]) -> Chemins`.
- `empreinte_entrees(ch: Chemins) -> str` : SHA-256 du contenu, de `st_ino` et de `st_mtime_ns` de `theme.json` et
  `bureau.json` (absent compte comme une valeur).
- `lire_json(p: Path, defaut)` (absent ou invalide → `defaut`, erreur notée), `ecrire_atomique(p: Path, texte: str)
  -> bool` (`False` et rien d'écrit si identique), `supprimer(p: Path)`.
- `cle_fond(bureau: dict) -> str | None` : `"theme"` pour `origine: theme` ; SHA-256 du fichier `image` sinon ;
  `None` si l'image manque (point de relecture 3).
- `Decision` (dataclass) : `teinte_a_ecrire: int | None`, `proposition: dict | None`, `effacer_proposition: bool`,
  `memoire: dict`.
- `decider(cle: str | None, image: str | None, teinte: int, theme_change: bool, theme_avant: dict | None,
  theme_maintenant: dict, memoire: dict, proposition: dict | None, applique: dict, extraire: Callable[[str], int])
  -> Decision`, pure. `extraire` rend la teinte déjà recalée (injectée pour les tests). Règles, dans l'ordre :
  1. `cle is None` : rien.
  2. Fond changé (`cle != applique.get("fond")`) : connu (`memoire[cle]`, et `"theme"` vaut `theme.hue` par
     défaut) → `teinte_a_ecrire` si elle diffère de `teinte`, proposition effacée ; inconnu → `proposition =
     {image, empreinte: cle, teinte: extraire(image), achromatique}`, teinte en vigueur inchangée.
  3. Même fond, proposition en attente pour `cle`, `theme_change` vrai, et la réécriture n'a pas changé famille ni
     moment (ou a changé la teinte) → réponse : `memoire[cle] = teinte`, proposition effacée.
  4. Même fond, pas de proposition : `memoire[cle] = teinte` si elle diffère.

- [ ] **Tests** (un par règle, plus les points de relecture 1 à 3) : `test_fond_connu_ecrit_teinte`,
  `test_fond_theme_defaut_55`, `test_fond_inconnu_propose`, `test_garder_meme_valeur_repond`,
  `test_adopter_repond`, `test_bascule_moment_ne_repond_pas`, `test_teinte_main_memorisee`,
  `test_image_absente_rien`, `test_ecrire_atomique_identique_false`, `test_empreinte_change_si_inode_change`.
- [ ] Échec, implémentation, `python3 -m unittest tests.test_appliquer_fond`, commit
  `Démon : état, empreintes et décision de la teinte du fond (L2-26)`.

### Tâche 5 : sorties et rechargements

**Fichiers :** créer `dunei_theme/appliquer/sorties.py`, `recharges.py` ; `tests/test_appliquer_sorties.py`.

**Interfaces produites :**
- `Sortie` (dataclass) : `cible: str` (`coque`, `hyprland`, `kitty`, `gtk3`, `gtk4`, `kde`), `chemin: Path`,
  `texte: str`.
- `calculer(data: dict, famille: str, moment: str, teinte: int, home: Path, xdg: Chemins, emplacement_gtk3: str)
  -> list[Sortie]` : `coque-tokens.json` (`quickshell.emit` résolu au thème par défaut et à `teinte`), et pour le
  thème actif `hyprland-tokens.lua` (même dossier que la copie de `deploy.py`), `kitty/dunei-couleurs.conf`,
  `~/.local/share/themes/DuneI-<A|B>/gtk-3.0/gtk.css` (avec `index.theme` minimal la première fois),
  `gtk-4.0/dunei.css` (`emit_gtk4`), `kdeglobals` (fusionné, ci-dessous). `ValueError` si `teinte` n'est pas
  permise : rien n'est rendu.
- `fusionner_ini(existant: str, ajout: str) -> str` : pour chaque groupe de `ajout`, remplace les valeurs des clés
  DuneI dans le groupe existant ou ajoute clés et groupe ; toute autre ligne (commentaires, ordre, autres groupes)
  reste à l'identique. Pas de `configparser` (il réécrit).
- `Etape` : `(nom: str, outil: str, commande: Callable[[], None])` ; `recharger(changees: set[str], moment: str,
  emplacement_gtk3: str, executer=subprocess.run, journal=print) -> list[str]` rend les noms d'étapes exécutées,
  dans l'ordre des contraintes globales. Hyprland si `hyprland` ∈ `changees` ; GTK3 si `gtk3` ; `color-scheme`
  seulement si `gsettings get` diffère ; pulsation si `gtk4` (bascule, `time.sleep(0.1)`, retour à la valeur lue) ;
  KDE si `kde` (`gdbus emit --session --object-path /KGlobalSettings --signal
  org.kde.KGlobalSettings.notifyChange 0 0`) ; kitty si `kitty` (`SIGUSR1` aux pid dont `/proc/<pid>/comm` vaut
  `kitty` ou `.kitty-wrapped`, de l'utilisateur courant). Outil absent (`shutil.which`) : étape notée « sautée ».

- [ ] **Tests** : `test_sorties_trois_themes` (six cibles, textes non vides) ; `test_teinte_interdite_valueerror` ;
  `test_fusion_garde_lignes_utilisateur` (point de relecture 5 : commentaire et clé étrangère intacts, clé DuneI
  remplacée) ; `test_ordre_recharges` (tout changé : ordre exact) ; `test_rien_si_rien_change` ;
  `test_outil_absent_saute` ; `test_color_scheme_inchange_pas_d_appel`.
- [ ] Échec, implémentation, `python3 -m unittest tests.test_appliquer_sorties`, commit
  `Démon : sorties par cible, fusion de kdeglobals et rechargements ordonnés (L2-26)`.

### Tâche 6 : boucle du service

**Fichiers :** créer `dunei_theme/appliquer/__main__.py`, `config/bin/dunei-theme-appliquer` ;
`tests/test_appliquer_service.py`.

**Interfaces :** consomme les tâches 1, 4 et 5. `config/bin/dunei-theme-appliquer` (Python, quelques lignes) ajoute
`$DUNEI_THEME_LIB` (défaut `$XDG_DATA_HOME/dunei/theme`) en tête de `sys.path` et appelle
`dunei_theme.appliquer.__main__.main()`. `main(env=os.environ) -> int` :
`fcntl.flock` sur `verrou` (fichier `theme.verrou` : `dunei/verrou/` est le dossier de l'écran de verrouillage ; bloquant) ; regroupement (sonde de `empreinte_entrees` toutes les 20 ms, sortie après
100 ms stables ou 500 ms) ; tour = lecture (point de relecture 4) → `decider` (avec `hue.from_image` + `hue.decide`
+ `recaler`) → si `teinte_a_ecrire`, écrire `theme.json` et reboucler → `calculer` → `ecrire_atomique` de chaque
sortie → `recharger(cibles changées)` → `applique.json = {empreinte, fond, theme, emplacement_gtk3}` ; puis
reboucler tant que l'empreinte diffère, dix tours au plus (garde contre une boucle d'écriture). L'emplacement GTK3
alterne (`A` ↔ `B`) à chaque tour où le CSS GTK3 change. Code 0, sauf `tokens.toml` illisible (1).

- [ ] **Tests** (faux binaires `hyprctl`, `gsettings`, `gdbus`, journal `$FAKE_LOG`, `HOME` et `XDG_*` dans un
  dossier temporaire, groupe de processus tué en fin de test) : `test_premier_tour_ecrit_tout`,
  `test_second_tour_identique_rien`, `test_rafale_un_seul_reload_hyprland` (trois écritures en 60 ms),
  `test_changement_pendant_traitement_repris`, `test_fond_inconnu_ecrit_proposition`,
  `test_theme_json_invalide_defaut` (point de relecture 4), `test_gtk3_alterne`,
  `test_teinte_interdite_main_rien_ecrit` (`theme.json` écrit à la main avec 10 : rien écrit, erreur au journal).
- [ ] Échec, implémentation, `python3 -m unittest tests.test_appliquer_service`, commit
  `Démon : service dunei-theme-appliquer, regroupement et rebouclage (L2-26)`.

### Tâche 7 : coque — schéma et bascule animée

**Fichiers :** modifier `coque/Theme/Theme.qml` (`parse`, source `coque-tokens.json`), `coque/Theme/ColorSpring.qml`
(`seen`, `onTargetChanged`, lignes 33 à 47) ; test de coque suivant le modèle existant (skip sans Wayland ni `qs`).

- [ ] `Theme.qml` : constante `schema: 1` ; un document dont `_schema` diffère ou dont `defaut`, `familles`,
  `moments`, `themes` ou `teintes` manque est refusé, `brut` inchangé, `console.warn` en français.
- [ ] `ColorSpring.qml` : ne plus sauter quand `Theme.tokens` change d'identité ; seul `!Theme.ready || !params`
  (premier chargement) saute. Le ressort des états s'applique à la bascule.
- [ ] Tests : document de schéma 2 refusé, groupe manquant refusé. Essai à l'écran sur un bureau de 1 à 4 :
  `dunei-theme bascule`, capture grim au milieu de la transition ; relevé de la charge (`pidstat -p $(pgrep -x qs)
  1 10`) pendant et après la bascule, retour à zéro au repos.
- [ ] Commit `Coque : bascule de thème animée et schéma des jetons validé (L2-26, révise D83)`.

### Tâche 8 : maquette de la proposition — validation de Nicolas

Pas de code de coque avant cette validation.

- [ ] Maquette HTML dans `.superpowers/preview/proposition-teinte.html`, composants de la bible cités (presqu'île,
  pastille, actions en texte, règles « Popover sobre » et « Libellé d'état »), nuit et jour, entrée et sortie
  animées, comportement sous « ne pas déranger » proposé. Ouverte dans le Firefox isolé, capturée par grim.
- [ ] Présenter à Nicolas ; reporter ses retours ; noter la version validée dans la fiche.

### Tâche 9 : coque — proposition dans la presqu'île

**Fichiers :** créer `coque/Presquile/PropositionTeinte.qml` et son annonceur ; modifier `coque/shell.qml`
(`inscrire`), liens `essai/` selon la règle « module de coque neuf ».

**Interfaces :** consomme `proposition.json` (`$XDG_STATE_HOME/dunei/`, surveillé par `FileView`, absent = rien) et
`dunei-theme teinte <h>` (tâche 3). `demander("teinte", PropositionTeinte, <priorité validée en tâche 8>)` à
l'arrivée, `liberer("teinte")` à la disparition du fichier. « Adopter » → `dunei-theme teinte <proposée>` ;
« Garder » → `dunei-theme teinte <Theme.brut.hue>`.

- [ ] Implémenter selon la maquette validée ; tests de coque : proposition affichée quand le fichier paraît,
  retirée quand il part, les deux actions lancent la bonne commande (faux `dunei-theme`).
- [ ] Capture de l'écran réel comparée à la maquette ; commit
  `Coque : proposition de la teinte du fond dans la presqu'île (L2-26)`.

### Tâche 10 : déploiement

**Fichiers :** modifier `deploy.py`, `session.toml`, `paquets.toml`, `config/kitty/kitty.conf` ; créer
`config/systemd/user/dunei-theme.path`, `dunei-theme-appliquer.service`,
`config/xdg-desktop-portal/hyprland-portals.conf` ; `tests/test_deploy*.py` existant à étendre.

- [ ] Unités (ligne 2 `Posé par DuneI`) : `.path` avec `PathChanged=%h/.config/dunei/theme.json` et
  `PathChanged=%h/.config/dunei/bureau.json`, `Unit=dunei-theme-appliquer.service`, `WantedBy=graphical-session.target` ;
  service `Type=oneshot`, `ExecStart=%h/.local/bin/dunei-theme-appliquer`. `SUFFIXES_SESSION` admet `.path` ;
  `session.toml` nomme `dunei-theme.path`.
- [ ] `deploy.py` :
  - `COQUE` perd `coque-tokens.json`, `COPIES` perd `hyprland-tokens.lua` ;
  - nouvelle destination `plan_theme` : copie de `dunei_theme/` et `tokens.toml` sous
    `$XDG_DATA_HOME/dunei/theme/` (remplacement atomique du dossier), puis action `("lancer",
    "dunei-theme-appliquer")` après les copies ;
  - `gtk-4.0/gtk.css` : ligne `@import url("dunei.css");` ajoutée en tête si absente, fichier créé sinon ;
  - `Code - OSS/User/settings.json` : créé à `{"window.autoDetectColorScheme": true}` s'il manque, sinon clé insérée
    après la première `{` si la chaîne `"window.autoDetectColorScheme"` est absente ; jamais réécrit autrement ;
  - `hyprland-portals.conf` copié sous `~/.config/xdg-desktop-portal/` ; s'il a changé, `restart
    xdg-desktop-portal.service` ;
  - `gtk-theme` posé sur l'emplacement courant par le démon seulement, jamais par `deploy.py`.
- [ ] `paquets.toml` : `xdg-desktop-portal-gtk` et `adw-gtk-theme`, avec leur raison. `kitty.conf` : `include
  dunei-couleurs.conf`, en-tête mis à jour (quatre rôles maintenant, ANSI au lot 4).
- [ ] **Tests** : `test_import_gtk4_ajoute_sans_ecraser`, `test_import_gtk4_deja_present`,
  `test_code_settings_cree`, `test_code_settings_cle_inseree_commentaires_gardes`, `test_code_settings_cle_presente`,
  `test_theme_json_jamais_cree`, `test_unite_path_admise`, `test_coque_tokens_plus_copie`.
- [ ] Échec, implémentation, tests ciblés, puis `make install` réel ; contrôler `systemctl --user status
  dunei-theme.path`, `busctl --user call org.freedesktop.portal.Desktop /org/freedesktop/portal/desktop
  org.freedesktop.portal.Settings ReadOne ss org.freedesktop.appearance color-scheme`.
- [ ] Commit `Déploiement : unité du démon, générateur sous XDG_DATA_HOME, portail et imports (L2-26)`.

### Tâche 11 : documentation

- [ ] Relire sur `origin/main` les derniers Dxx et les versions des documents (sessions parallèles).
- [ ] Journal : décisions neuves (démon à la demande, teinte liée au fond, teintes interdites et recalage,
  propriété des jetons par le démon, portail gtk, révision de D83). Bible, chapitre 2 : plancher garanti pour toute
  teinte permise. Carnet : section L2-26 (installation, unités, recette) et clôture du reliquat de L2-01. Backlog :
  L2-26 fait. Notes de direction : état et prochaine étape, L2-28.
- [ ] `make check` complet ; commit `Docs : L2-26, démon de thème (…)`.

### Tâche 12 : recette, PR, fusion

- [ ] Recette à l'écran (bureaux 1 à 4) : kitty, Code et une application GTK3 ouverts, `dunei-theme bascule` →
  tout suit sans retard d'un cran ; fond inconnu → proposition ; « Garder » ; retour au fond → plus de question ;
  fond du thème → teinte mémorisée ; relevé du coût au repos (aucun processus DuneI vivant hors coque).
- [ ] Push, PR, relecture finale, validation de Nicolas, `gh pr merge <n> --merge`, procédure après fusion (D32).

## Historique des versions

| Version | Date | Changement |
|---|---|---|
| 0.1 | 2026-11-30 | Première rédaction, d'après la fiche 0.2 et le relevé du code |
