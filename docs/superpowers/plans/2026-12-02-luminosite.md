# Contrôle de la luminosité (L2-29) — plan d'implémentation

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**But :** les touches de luminosité passent par la coque, qui fait glisser l'écran sur une courbe perceptive et montre le niveau dans la presqu'île ; une butée (luminosité ou volume) se signale par un rebond ; la fenêtre Paramètres gagne une page « Écran ».

**Architecture :** un module JavaScript pur (`luminosite.js`) porte la courbe, la grille et les états du clavier ; un singleton `EtatLuminosite` lit sysfs, anime le pourcentage perçu et écrit par logind (`busctl`), une écriture à la fois ; l'Annonceur de la presqu'île écoute aussi ce singleton et monte `Volume.qml`, généralisé au genre « luminosite » et au rebond de butée. Le volume garde `wpctl`, enveloppé par `dunei-volume`, qui ne prévient la coque que lorsque la valeur n'a pas bougé.

**Pile :** Quickshell (QML, `Quickshell.Io` : Process, FileView, IpcHandler), logind `SetBrightness` par `busctl`, `brightnessctl` en repli, `wpctl`, tests `unittest` sur coques d'essai.

**Fiche :** `docs/superpowers/specs/2026-12-02-luminosite-design.md` (version 0.2).

## Contraintes globales

- Courbe : `brut = round(plancher + (max − plancher) × (p/100)^2,2)` ; inverse `p = ((brut − plancher)/(max − plancher))^(1/2,2) × 100`, bornée à [0, 100]. `plancher = 2`. Valeurs de contrôle pour `max = 65535` : p 0 → 2, 5 → 92, 50 → 14264, 55 → 17592, 100 → 65535 ; brut 7146 → 36,52 %.
- Pas : 5 points perçus ; grille des multiples de 5 ; une valeur hors grille s'arrondit au multiple suivant dans le sens de l'appui (36,5 → 40 en montant, 35 en descendant).
- Écriture : `busctl call org.freedesktop.login1 /org/freedesktop/login1/session/auto org.freedesktop.login1.Session SetBrightness ssu <classe> <nom> <valeur>` (6 ms mesurées) ; jamais deux à la fois, la dernière valeur demandée l'emporte.
- Fondu : environ 200 ms, par un `Ressort` nommé (bible) ; sous `Theme.mouvementReduit`, la valeur se pose sans fondu.
- Périphériques repérés par classe : premier de `/sys/class/backlight/*`, premier `/sys/class/leds/*::kbd_backlight` ; absence = fonction masquée ou sans effet, jamais d'erreur.
- Repli des touches : `qs -c dunei ipc call luminosite monter || brightnessctl -e2.2 -n2 set 5%+` (et `baisser`, `5%-`). `qs` sort en code 255 sans instance (vérifié) ; l'appel IPC coûte 68 ms mesurées.
- Annonce : objet `{ genre, appareil, texte, coupe, butee }`, `butee` valant `""`, `"haut"` ou `"bas"`. La sourdine n'est pas une butée.
- Conventions : commentaires de fonction complets (rôle, entrées, sorties, erreurs, dépendances), en français soigné ; couleurs par jetons ; icônes Phosphor bold ; `generated/` ne s'édite jamais ; tests ciblés en cours de route (`make test T="…"`), suite complète une fois avant la PR.

## Points d'attention de la relecture

1. Touche tenue (répétition de Hyprland, environ 25 Hz) pendant un fondu : la cible avance de 5 à chaque appel et le fondu reprend depuis la valeur en cours, sans retour en arrière ni écritures empilées. Test : `EtatLuminositeTest.test_appuis_rapides_cumulent`.
2. Changement extérieur (`dunei-attenuer`) puis appui : la coque relit sysfs avant de calculer, n'annonce pas le changement extérieur et part de la valeur relue. Test : `EtatLuminositeTest.test_relit_avant_appui`.
3. Machine sans rétroéclairage d'écran : `monter()` ne fait rien, n'annonce rien, n'écrit rien ; la page Écran masque la jauge. Test : `EtatLuminositeTest.test_sans_peripherique`.
4. Coque arrêtée : le repli `brightnessctl` agit. Test : `DuneiVolumeTest` et `ClavierTest` vérifient la chaîne de repli littérale ; l'essai réel se fait à la recette.
5. Volume coupé et touche `son −` : pas de rebond tant que le volume baisse. Test : `DuneiVolumeTest.test_sourdine_nest_pas_butee`.

---

### Tâche 1 : module pur `luminosite.js`

**Fichiers :**
- Créer : `coque/Luminosite/luminosite.js`, `coque/Luminosite/essai/shell.qml`, lien `coque/Luminosite/essai/luminosite.js → ../luminosite.js`
- Test : `tests/test_luminosite.py`

**Interfaces :**
- Produit (`.pragma library`) :
  - `versBrut(p: real, max: int, plancher: int): int`
  - `versPercu(brut: int, max: int, plancher: int): real`
  - `pasSuivant(p: real, sens: int): object` → `{ p: int, butee: string }`, `sens` = +1 ou −1 ; `butee` vaut `"haut"`/`"bas"` quand `p` est déjà au bout dans ce sens, sinon `""`.
  - `etatsClavier(max: int): list<int>` → niveaux bruts proposés.
- La coque d'essai expose `IpcHandler { target: "luminosite"; function appeler(fonction: string, argumentsJson: string): string }` sur le modèle exact de `coque/Audio/essai/shell.qml`, et écrit « luminosite : prêt » au journal.

- [ ] **Étape 1 : écrire les tests** — `class LuminositeJsTest(EssaiCoque, unittest.TestCase)`, garde `skipUnless(WAYLAND_DISPLAY and QS)`, aide `appeler` copiée de `tests/test_audio.py:27`.
  - `test_courbe` : `versBrut(0,65535,2)==2`, `(5)==92`, `(50)==14264`, `(55)==17592`, `(100)==65535` ; `round(versPercu(7146,65535,2),2)==36.52` ; `versPercu(1,65535,2)==0` ; `versPercu(70000,65535,2)==100`.
  - `test_pas` : `pasSuivant(36.52,+1)=={p:40,butee:""}`, `(36.52,-1)=={p:35,…}`, `(40,+1)=={p:45,…}`, `(100,+1)=={p:100,butee:"haut"}`, `(0,-1)=={p:0,butee:"bas"}`, `(97,+1)=={p:100,butee:""}`, `(2,-1)=={p:0,butee:""}`.
  - `test_etats_clavier` : `etatsClavier(0)==[]`, `(1)==[0,1]`, `(2)==[0,1,2]`, `(3)==[0,1,2,3]`, `(255)==[0,128,255]`.
- [ ] **Étape 2 :** `make test T="luminosite"` → échec (coque d'essai ou fonctions absentes).
- [ ] **Étape 3 :** écrire `luminosite.js` et la coque d'essai. Arrondi de la grille : une valeur à moins de 0,01 d'un multiple de 5 compte comme ce multiple.
- [ ] **Étape 4 :** `make test T="luminosite"` → succès.
- [ ] **Étape 5 :** commit « Luminosité : courbe perceptive, grille de pas et états du clavier (L2-29) ».

### Tâche 2 : singleton `EtatLuminosite`

**Fichiers :**
- Créer : `coque/Luminosite/EtatLuminosite.qml`, `coque/Luminosite/qmldir` (`singleton EtatLuminosite 1.0 EtatLuminosite.qml`), liens d'essai nécessaires
- Modifier : `coque/Luminosite/essai/shell.qml` (expose aussi l'état)
- Test : `tests/test_luminosite.py`

**Interfaces :**
- Consomme : tâche 1.
- Produit :
  - propriétés `racineEcran: string` (défaut `/sys/class/backlight`), `racineLeds: string` (défaut `/sys/class/leds`), `ecrivain: list<string>` (défaut le préfixe `busctl … SetBrightness ssu`), toutes trois surchargées par la coque d'essai ;
  - `present: bool`, `percu: real` (valeur animée, 0–100), `cible: int`, `clavierPresent: bool`, `clavier: int`, `etatsClavier: list<int>` ;
  - `annonceCourante: var`, `signal annoncer(var annonce)` avec `{ genre: "luminosite", appareil: "", texte: "", coupe: false, butee }` ;
  - `monter(): void`, `baisser(): void` (relisent sysfs, avancent d'un pas, annoncent, y compris en butée) ; `regler(p: real): void` (sans annonce) ; `reglerClavier(niveau: int): void` ;
  - `IpcHandler { target: "luminosite"; function monter(): void; function baisser(): void; function niveau(): string }` en production.
- Lecture : `FileView` sur `brightness` et `max_brightness`, `reload()` avant chaque appui ; repérage des périphériques par un `Process` `sh -c` au démarrage (modèle `Reseau/EtatReseau.qml:232`).
- Écriture : un `Process` unique ; à chaque changement de `percu`, si le processus tourne, retenir la valeur en attente ; à sa sortie, envoyer la dernière en attente.
- Fondu : `Ressort { transition: "reflow"; nature: "deplacement" }` sur `percu` ; `reprendre()` à chaque nouvelle cible (le choix du ressort se confirme à l'écran à la tâche 7).

- [ ] **Étape 1 : écrire les tests** `class EtatLuminositeTest`. La coque d'essai pointe `racineEcran`/`racineLeds` vers un dossier temporaire (`ecran0/brightness`, `max_brightness = 65535`, `clavier::kbd_backlight` avec max 2) et `ecrivain` vers un faux `busctl` (script du test) qui écrit la valeur dans le fichier et la journalise, avec un délai de 20 ms.
  - `test_monter_ecrit_la_cible` : brut 14264 (50 %) → `monter()` → après 600 ms, fichier == 17592 ; journal du faux busctl non vide ; l'annonce porte `genre == "luminosite"`, `butee == ""`.
  - `test_appuis_rapides_cumulent` : depuis 50 %, cinq `monter()` à 40 ms d'écart → fichier final == `versBrut(75)` ; les valeurs journalisées sont croissantes ; jamais deux écritures en cours en même temps (le faux busctl pose un verrou et note tout chevauchement).
  - `test_butee_haut` : fichier à 65535 → `monter()` → une annonce `butee == "haut"`, aucune écriture.
  - `test_relit_avant_appui` : écrire 7146 dans le fichier à la main → aucune annonce ; `monter()` → cible 40.
  - `test_regler_sans_annonce` : `regler(30)` → fichier == `versBrut(30)`, aucune annonce.
  - `test_clavier` : `etatsClavier == [0,1,2]` ; `reglerClavier(1)` → fichier du clavier == 1.
  - `test_sans_peripherique` : racines vides → `present == false`, `clavierPresent == false`, `monter()` sans annonce ni écriture ni erreur au journal.
- [ ] **Étape 2 :** `make test T="luminosite"` → échecs attendus.
- [ ] **Étape 3 :** écrire `EtatLuminosite.qml` selon les interfaces ci-dessus.
- [ ] **Étape 4 :** `make test T="luminosite"` → succès.
- [ ] **Étape 5 :** commit « Luminosité : état de la coque, fondu et écriture par logind (L2-29) ».

### Tâche 3 : butée du volume

**Fichiers :**
- Créer : `config/bin/dunei-volume`
- Modifier : `coque/Audio/audio.js` (`annonce` reçoit `butee`), `coque/Audio/EtatAudio.qml` (fonction `buter`, `IpcHandler` de production)
- Test : `tests/test_dunei_volume.py`, `tests/test_audio.py`

**Interfaces :**
- Produit :
  - `dunei-volume haut|bas` : lit `wpctl get-volume @DEFAULT_AUDIO_SINK@`, applique `wpctl set-volume -l 1 @DEFAULT_AUDIO_SINK@ 5%+` (ou `5%-`), relit ; seulement si le nombre est identique, `qs -c dunei ipc call audio buter haut|bas`, échec ignoré. Argument invalide : message d'usage sur stderr, code 2.
  - `EtatAudio.buter(sens: string): void` émet une annonce « volume » avec `butee: sens` (même garde : rien si le popover audio est ouvert) ; `IpcHandler { target: "audio"; function buter(sens: string): void }`.
  - `Audio.annonce(genre, sortie, entree, muet, micMuet, butee = "")`.

- [ ] **Étape 1 : écrire les tests.**
  - `DuneiVolumeTest` (faux `wpctl` et faux `qs` dans le PATH, modèle `tests/test_energie_scripts.py`) : `test_monte_sans_butee` (0.40 → 0.45 : aucun appel à `qs`) ; `test_butee_haut` (1.00 reste 1.00 : `qs -c dunei ipc call audio buter haut`) ; `test_butee_bas` (0.00 : `buter bas`) ; `test_sourdine_nest_pas_butee` (`Volume: 0.40 [MUTED]` → 0.35 : aucun appel) ; `test_qs_absent` (faux `qs` qui sort en 255 : le script sort en 0) ; `test_argument_invalide` (code 2).
  - `AudioJsTest.test_annonce_butee` : `annonce("volume", …, "haut").butee == "haut"`, et `""` par défaut.
- [ ] **Étape 2 :** `make test T="dunei_volume audio"` → échecs.
- [ ] **Étape 3 :** écrire le script (exécutable, `set -eu`, compatible shellcheck) et les modifications d'Audio.
- [ ] **Étape 4 :** `make test T="dunei_volume audio shellcheck"` → succès.
- [ ] **Étape 5 :** commit « Volume : la butée prévient la coque par dunei-volume (L2-29) ».

### Tâche 4 : presqu'île, jauge de luminosité et rebond

**Fichiers :**
- Modifier : `coque/Presquile/Annonceur.qml`, `coque/Presquile/Volume.qml`, `coque/Barre/icones.js`, `icones/correspondances.toml` (et `make phosphor icones` pour `sun-dim`), liens d'essai de la presqu'île vers `Luminosite/`
- Test : `tests/test_presquile.py`

**Interfaces :**
- Consomme : `EtatLuminosite.annoncer`, `percu` (tâche 2) ; `annonce.butee` (tâche 3).
- Produit :
  - `Annonceur` : `property var derniere` (la dernière annonce, audio ou luminosité) ; un `Connections` par source ; `volume: Component { Volume { annonce: annonceur.derniere } }`.
  - `Volume` : `property var annonce` (défaut `EtatAudio.annonceCourante`, pour les autres usages) ; le genre « luminosite » prend la disposition du genre « volume » avec `niveau = Math.round(EtatLuminosite.percu)`, l'icône `Icones.iconeLuminosite(niveau)` et le texte `niveau + " %"`, jamais coupé ; `property real rebond` (px) ajouté à `implicitWidth`, poussé à 8 puis ramené à 0 par un `Ressort { transition: "window" }` (le seul autorisé à dépasser) à chaque annonce dont `butee` n'est pas vide.
  - `Icones.iconeLuminosite(p: int): string` → `"display-brightness-low"` sous 50, `"display-brightness-high"` à partir de 50 ; correspondances Phosphor `sun-dim` et `sun`.

- [ ] **Étape 1 : écrire les tests** dans `VolumeTest` (l'IPC d'essai `volumeAnnoncer` reçoit en plus `butee`, et un nouvel appel `luminositeAnnoncer(percu, butee)`) :
  - `test_genre_luminosite` : `luminositeAnnoncer(40, "")` → texte affiché « 40 % », icône `display-brightness-low`, remplissage cible 0,40 ;
  - `test_rebond_butee` : `volumeAnnoncer("volume", "", "haut")` → `implicitWidth` dépasse 240 dans les 150 ms puis revient à 240 ;
  - `test_sans_butee_sans_rebond` : annonce sans butée → `implicitWidth` reste 240.
- [ ] **Étape 2 :** `make test T="presquile"` → échecs.
- [ ] **Étape 3 :** implémenter ; récupérer `sun-dim` par `make phosphor` puis `make icones`.
- [ ] **Étape 4 :** `make test T="presquile barre"` → succès.
- [ ] **Étape 5 :** commit « Presqu'île : jauge de luminosité et rebond de butée (L2-29) ».

### Tâche 5 : raccourcis

**Fichiers :**
- Modifier : `config/hypr/donnees/raccourcis.lua:128-139`, `tests/test_hyprland_clavier.py:49-56`

- [ ] **Étape 1 :** mettre à jour la table `HW` du test : volume `dunei-volume haut` / `dunei-volume bas` ; luminosité `qs -c dunei ipc call luminosite monter || brightnessctl -e2.2 -n2 set 5%+` et l'inverse ; drapeaux inchangés.
- [ ] **Étape 2 :** `make test T="hyprland_clavier"` → échec.
- [ ] **Étape 3 :** modifier `raccourcis.lua` ; descriptions inchangées.
- [ ] **Étape 4 :** `make test T="hyprland_clavier raccourcis"` → succès.
- [ ] **Étape 5 :** commit « Raccourcis : luminosité par la coque, volume par dunei-volume (L2-29) ».

### Tâche 6 : page « Écran » des Paramètres

**Fichiers :**
- Créer : `coque/Luminosite/PageEcran.qml`
- Modifier : `coque/Composants/Jauge.qml` (`property bool iconeCliquable: true`, `zoneIcone.enabled: jauge.icone !== "" && jauge.iconeCliquable`), `coque/Parametres/Registre.qml` (entrée `{ id: "ecran", groupe: "Système", libelle: "Écran", glyphe: "video-display", composant: Qt.resolvedUrl("../Luminosite/PageEcran.qml"), index: [luminosité, rétroéclairage du clavier] }`), liens d'essai des Paramètres
- Test : `tests/test_parametres.py`

**Interfaces :**
- Consomme : `EtatLuminosite` (`present`, `percu`, `regler`, `clavierPresent`, `clavier`, `etatsClavier`, `reglerClavier`).
- Page : contrat `ConteneurPage` (`conteneur`, `atteindre(chemin)`, `implicitHeight`) ; `EnTetePage`, `TitreSection`, `Groupe`/`Ligne` de `../Reseau` ; une `Jauge` (`iconeCliquable: false`, pas 1, de 0 à 100) ; `Onglets` à un `Onglet` par état de `etatsClavier`, libellés « Éteint », « Bas », « Haut » pour trois états, « Éteint », « Allumé » pour deux, « Niveau n » au-delà.

- [ ] **Étape 1 : écrire les tests** : `CoquilleTest.test_ouvrir_page_ecran` (la page s'ouvre, une jauge et trois onglets) ; `test_page_ecran_sans_clavier` (racine des LEDs vide : aucun onglet, aucune erreur) ; `RechercheTest.test_recherche_retroeclairage` (« clavier » trouve la page Écran) ; dans `tests/test_composants.py` ou le test de la jauge existant, `iconeCliquable: false` n'émet pas `iconeCliquee`.
- [ ] **Étape 2 :** `make test T="parametres composants"` → échecs.
- [ ] **Étape 3 :** implémenter.
- [ ] **Étape 4 :** `make test T="parametres composants"` → succès.
- [ ] **Étape 5 :** commit « Paramètres : page Écran, luminosité et rétroéclairage du clavier (L2-29) ».

### Tâche 7 : essai à l'écran, documentation, PR

- [ ] **Étape 1 :** `make check`, `make install`, redémarrer la coque ; sur `caladan`, bureaux 1 à 4 seulement, capturer avec grim : jauge de luminosité, rebond en butée (luminosité et volume), page Écran. Juger la fluidité du fondu, touche tenue comprise ; si elle saccade, le noter et proposer l'assistant D-Bus permanent avant toute autre chose.
- [ ] **Étape 2 :** documenter : backlog L2-29 (« fait », recette en attente) ; carnet (section des touches, ligne 1157, et nouvelle section luminosité) ; journal D290 et suivants (approche A, courbe 2,2 et plancher « 0 % », `dunei-volume`, rebond, page Écran, `iconeCliquable`), en relisant d'abord `origin/main` pour les numéros ; bible chapitre 7 (`Jauge.iconeCliquable`, rebond de butée) ; notes de direction, dernier paragraphe = prochaine étape ; fiche passée en version 1.0 si des écarts sont apparus.
- [ ] **Étape 3 :** suite complète `make test` une fois ; relecture finale du diff.
- [ ] **Étape 4 :** pousser `feat/luminosite`, ouvrir la PR ; recette de Nicolas à l'écran avant fusion.
