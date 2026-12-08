# Creux du jour (L2-97) — plan

Version 1.0 — 2026-12-08

> **Pour les agents :** sous-compétence requise : superpowers:subagent-driven-development (recommandée) ou
> superpowers:executing-plans, tâche par tâche. Les étapes se cochent (`- [ ]`).

**But :** le jour, toutes les pistes des contrôles (interrupteur, bascule, onglets, jauge, curseur, barre de
progression, vignette neutre) prennent un remplissage translucide à la couleur de `text-primary`, lisible sur carte,
verre et fenêtre.

**Architecture :** trois opacités de jour dans `[controls]` de `tokens.toml`. Le modèle en tire un rôle `control-off`
opaque, composé sur `surface-raised`, qui sert aux contrôles de contraste. L'émetteur de la coque publie `color.controlOff`
et les états `controlOff.none` en `#AArrggbb`. Côté QML, la Jauge, le Curseur et la Progression lisent ce rôle le
jour, et `ColorSpring` mélange en couleurs prémultipliées.

**Techniques :** Python 3 (`dunei_theme`), TOML, QML (Quickshell ≥ 0.3), unittest par `tests.parallele`.

**Fiche :** `docs/superpowers/specs/2026-12-08-creux-du-jour-design.md` (version 1.1). L'exécutant lit la fiche et le
plan.

## Contraintes globales

- Opacités de départ, le jour : repos 0,16, survol 0,21, pression 0,24 ; désactivé = repos. La nuit : 0, rien ne
  change.
- `text-primary` du jour de la dominante : `#222222`. Rendus attendus sur blanc : `#dbdbdb`, `#d0d0d0`, `#cacaca`.
- Couleurs émises, le jour : `#29222222` (repos et désactivé), `#36222222` (survol), `#3d222222` (pression).
- Le plancher `knob-off` (15 le jour, 98 la nuit) se mesure sur le rôle opaque composé.
- Les champs de saisie (`Champ`, `ChampSecret`, `Recherche`, `Compteur`) et la primitive `field` ne changent pas (D87).
- Aucune couleur écrite ni calculée dans le QML hors de `ColorSpring` et `Etat` (règle de `tests/test_coque_qml.py`).
- `generated/` et `tests/golden/` ne s'éditent jamais à la main : `make tokens`, `make golden`, puis validation.
- Chaque fonction porte son en-tête : titre et rôle, entrées, sorties, erreurs, dépendances. Commentaires en phrases
  complètes, en français.
- En cours de tâche, seuls les modules de test touchés tournent ; la suite complète tourne une fois, avant la PR
  (`df -h /run/user/$UID` avant).
- Chaque commit se termine par la ligne `Co-Authored-By` du modèle qui l'a écrit.
- Essais à l'écran sur les bureaux 1 à 4 seulement ; `make install` depuis `~/DuneI` seulement.

## Points de vigilance

1. **Allumer un interrupteur ou une bascule, le jour.** Le fondu de la piste translucide vers l'accent ne passe jamais
   plus sombre que ses deux bouts → tâche 3, `test_melange_premultiplie`.
2. **Basculer de la nuit au jour avec un interrupteur éteint.** La piste passe de l'opaque au translucide sans saut ni
   valeur invalide, même quand les deux bouts sont transparents → tâche 3, cas `transparent` vers `transparent`.
3. **La nuit reste identique.** Aucune couleur de nuit de `controlOff` ne change, ni dans `color` ni dans `states` →
   tâche 2, `test_piste_nuit_inchangee`.
4. **Un interrupteur éteint et désactivé, le jour.** Sa piste garde le remplissage de repos, sans fantôme plus clair →
   tâche 2, assertion du désactivé.
5. **Un interrupteur allumé, le jour.** Les sélections `active`, `inactive` et `activeMuted` de `controlOff` restent
   opaques et inchangées → tâche 2, `test_piste_jour_translucide`.

---

### Tâche 1 : le remplissage dans les jetons et le modèle

**Fichiers :**
- Modifier : `tokens.toml` (`[controls]` vers la ligne 767, `[moments.jour.roles]` vers 815, `[moments.jour.controls]`
  vers 819, commentaire du rôle `control-off` vers 140)
- Modifier : `dunei_theme/color.py` (nouvelle fonction après `from_srgb255`)
- Modifier : `dunei_theme/model.py` (`resolve`, après le calcul de `roles`)
- Tests : `tests/test_color.py`, `tests/test_model.py`

**Interfaces :**
- Produit : `color.compose(dessus: Oklch, alpha: float, dessous: Oklch) -> Oklch`. Clés TOML
  `controls.off_fill_opacity`, `controls.off_fill_hover_opacity`, `controls.off_fill_pressed_opacity`, et le rôle
  `model["roles"]["control-off"]` composé quand `off_fill_opacity > 0`.

- [ ] **Étape 1 : écrire les tests qui échouent**

```python
# tests/test_color.py, nouvelle classe ComposeTest
def test_compose_comme_qt(self):
    # Opacité ramenée sur 8 bits (41/255), mélange canal par canal sur les valeurs sRGB, arrondi : le rendu de Qt.
    gris = compose(from_srgb255(0x22, 0x22, 0x22), 0.16, from_srgb255(255, 255, 255))
    self.assertEqual(to_hex(gris), "#dbdbdb")
def test_compose_bornes(self):
    dessus, dessous = from_srgb255(10, 20, 30), from_srgb255(200, 100, 50)
    self.assertEqual(to_hex(compose(dessus, 0.0, dessous)), to_hex(dessous))
    self.assertEqual(to_hex(compose(dessus, 1.0, dessous)), to_hex(dessus))

# tests/test_model.py, ModelTest
def test_piste_du_jour_composee(self):
    # Le jour, control-off est text-primary à off_fill_opacity sur surface-raised ; la nuit, l'échelon du rôle.
    for hue in (0, 55, 200, 265):
        jour, nuit = <modèles dominante/jour et thematisee/nuit à cette teinte, comme les tests voisins>
        self.assertEqual(to_hex(jour["roles"]["control-off"]), "#dbdbdb")
        self.assertEqual(nuit["roles"]["control-off"], nuit["roles"]["surface-raised"])
```

- [ ] **Étape 2 : lancer les tests et constater l'échec**

Commande : `python3 -m unittest tests.test_color tests.test_model -k compose -k piste_du_jour -v`
Attendu : ÉCHEC, `compose` introuvable.

- [ ] **Étape 3 : écrire `compose` dans `dunei_theme/color.py`**

`a8 = round(alpha * 255)` ; chaque canal vaut `round((a8 * dessus + (255 - a8) * dessous) / 255)` sur
`to_srgb255` ; le résultat repasse par `from_srgb255`.

- [ ] **Étape 4 : ajouter les jetons**

Dans `[controls]`, à la base : `off_fill_opacity = 0.0`, `off_fill_hover_opacity = 0.0`,
`off_fill_pressed_opacity = 0.0`, commentés (0 : piste au rôle opaque `control-off` ; au-dessus de 0 : `text-primary`
à cette opacité, quel que soit le support, D103). Dans `[moments.jour.controls]` : 0.16, 0.21, 0.24, avec cette
raison en commentaire : sur blanc, ces valeurs reproduisent le gris plein validé par Nicolas (L 0,89). Retirer
`control-off = 4` de `[moments.jour.roles]`, et réécrire le commentaire du rôle à la base (ligne 140) : le jour, le
modèle compose le rôle.

- [ ] **Étape 5 : composer le rôle dans `model.resolve`**

Si `data["controls"]["off_fill_opacity"] > 0`, `roles["control-off"] = compose(roles["text-primary"], α,
roles["surface-raised"])`. Compléter la docstring de `resolve` et ses dépendances.

- [ ] **Étape 6 : lancer les tests du modèle, des couleurs et des contrôles**

Commande : `python3 -m tests.parallele color model checks`
Attendu : tout passe, `knob-off` du jour compris (≥ 15).

- [ ] **Étape 7 : valider**

`git add tokens.toml dunei_theme/color.py dunei_theme/model.py tests/test_color.py tests/test_model.py` puis
`git commit -m "Thème : piste éteinte du jour composée de text-primary translucide (L2-97)"`.

---

### Tâche 2 : l'émetteur de la coque publie la piste translucide

**Fichiers :**
- Modifier : `dunei_theme/emitters/quickshell.py` (`_states`, `_theme`, nouvelle fonction `_piste_eteinte`)
- Régénérer : `generated/coque-tokens.json` (`make tokens`), `tests/golden/` (`make golden`)
- Test : `tests/test_quickshell_emitter.py`

**Interfaces :**
- Consomme : les clés `controls.off_fill_*` de la tâche 1.
- Produit : `_piste_eteinte(model: dict) -> dict | None`, qui rend `{"rest", "hover", "pressed", "disabled"}` en
  `#AArrggbb`, ou None quand `off_fill_opacity` vaut 0. En sortie, `color.controlOff` vaut `rest` ; dans
  `states.controlOff.none`, chaque `fill` vaut l'entrée correspondante et `text` reste inchangé.

- [ ] **Étape 1 : écrire les tests qui échouent**

```python
def test_piste_jour_translucide(self):
    t = <branche dominante/jour de l'émission, comme les tests voisins>
    self.assertEqual(t["color"]["controlOff"], "#29222222")
    none = t["states"]["controlOff"]["none"]
    self.assertEqual([none[k]["fill"] for k in ("rest", "hover", "pressed", "disabled")],
                     ["#29222222", "#36222222", "#3d222222", "#29222222"])
    for sel in ("active", "inactive", "activeMuted"):
        self.assertEqual(len(t["states"]["controlOff"][sel]["rest"]["fill"]), 7)   # opaque, inchangé
def test_piste_nuit_inchangee(self):
    for t in <branches de nuit, dominante et thématisée>:
        self.assertEqual(len(t["color"]["controlOff"]), 7)
        self.assertTrue(all(len(v["fill"]) == 7 for v in t["states"]["controlOff"]["none"].values()))
```

- [ ] **Étape 2 : lancer les tests et constater l'échec**

Commande : `python3 -m unittest tests.test_quickshell_emitter -k piste -v`
Attendu : ÉCHEC, `controlOff` vaut `#dbdbdb`.

- [ ] **Étape 3 : écrire `_piste_eteinte` et la brancher**

`_argb(model["roles"]["text-primary"], α)` pour chaque opacité. `_theme` remplace `color.controlOff` ; `_states`
remplace les `fill` de `combinaisons("control-off", "none")`. Mettre à jour les docstrings de `_states` et `_theme`.

- [ ] **Étape 4 : régénérer et lancer les tests**

Commandes : `make tokens && make golden && python3 -m tests.parallele quickshell_emitter golden model checks`
Attendu : tout passe. `git diff --stat generated/ tests/golden/` ne touche que `coque-tokens.json`.

- [ ] **Étape 5 : valider**

`git add dunei_theme/emitters/quickshell.py tests/test_quickshell_emitter.py generated/ tests/golden/` puis
`git commit -m "Coque : piste éteinte du jour émise en text-primary translucide (L2-97)"`.

---

### Tâche 3 : le ressort de couleur mélange en couleurs prémultipliées

**Fichiers :**
- Modifier : `coque/Theme/ColorSpring.qml` (`mix`, et l'en-tête du fichier)
- Modifier : `coque/Theme/essai/shell.qml` (IPC `melange`)
- Test : `tests/test_coque_theme.py` (`CoqueThemeTest`)

**Interfaces :**
- Produit : `ColorSpring.mix(a: color, b: color, p: real) -> color`, à la même signature qu'aujourd'hui. L'opacité est
  interpolée et bornée à [0, 1], les canaux sont interpolés une fois prémultipliés, puis divisés par l'opacité. À
  opacité nulle, le résultat est `Qt.rgba(0, 0, 0, 0)`. Entre deux couleurs opaques, le résultat est identique à
  aujourd'hui.

- [ ] **Étape 1 : écrire le test qui échoue**

Ajouter à `coque/Theme/essai/shell.qml` l'IPC `melange(a: string, b: string, p: real)`. Elle journalise
`essai : melange <spring.mix(a, b, p)>` et porte l'en-tête de fonction habituel. Puis :

```python
def test_melange_premultiplie(self):
    # Chaque cas : origine, cible, progression, couleur attendue (#AArrggbb, ou #rrggbb si opaque), à 1 près par canal.
    cas = [("#00000000", "#808080", 0.5, "#80808080"),     # depuis transparent : plus de passage vers le noir
           ("#000000", "#ffffff", 0.5, "#808080"),         # opaque vers opaque : inchangé
           ("#00000000", "#00000000", 0.5, "#00000000"),   # opacité nulle : aucune division
           ("#29222222", "#a35300", 0.5, None)]            # piste du jour vers l'accent
    # Pour le dernier cas, la couleur rendue, composée sur blanc, vaut à 1 près (191, 151, 110), la moyenne des deux
    # bouts composés : (219, 219, 219) et (163, 83, 0).
```

- [ ] **Étape 2 : lancer le test et constater l'échec**

Commande : `python3 -m unittest tests.test_coque_theme -k melange -v`
Attendu : ÉCHEC sur le premier cas, `#80404040` au lieu de `#80808080`.

- [ ] **Étape 3 : réécrire `mix`** et l'en-tête de `ColorSpring.qml`, qui décrira l'interpolation prémultipliée et sa
  raison (un fondu ne fonce jamais).

- [ ] **Étape 4 : lancer les tests du thème et des composants**

Commande : `python3 -m tests.parallele coque_theme coque_composants coque_qml`
Attendu : tout passe ; `test_fondus` et les ressorts existants restent verts.

- [ ] **Étape 5 : valider**

`git commit -m "Coque : le ressort de couleur mélange en couleurs prémultipliées (L2-97)"`, avec les trois fichiers.

---

### Tâche 4 : la jauge, le curseur et la barre de progression lisent la piste du jour

**Fichiers :**
- Modifier : `coque/Composants/Jauge.qml:119` et son en-tête, `coque/Composants/Curseur.qml:60` et son en-tête,
  `coque/Composants/Progression.qml:27` et son en-tête
- Modifier, commentaires seulement : `Interrupteur.qml:23-24`, `Bascule.qml:36-37`, `Onglets.qml:7`,
  `VignetteVerre.qml:12`. « Gris plein » y devient « remplissage translucide des pistes, le jour ».
- Modifier : `coque/Composants/essai/shell.qml` (IPC `pistes`)
- Test : `tests/test_coque_composants.py` (`CoqueComposantsTest`)

**Interfaces :**
- Consomme : `Theme.controls.offTrack` (vrai le jour) et `Theme.color.controlOff` (tâche 2).
- Produit : la barre de la Jauge vaut `offTrack ? color.controlOff : elevation.field.fill`. La piste du Curseur et
  celle de la Progression valent `offTrack ? color.controlOff : elevation.e0.fill`.

- [ ] **Étape 1 : écrire le test qui échoue**

Ajouter l'IPC `pistes()`, qui journalise `essai : pistes <jaugeEssai.background.color> <curseurEssai.background.color>
<progressionEssai.color>`. Puis, sur le modèle de `test_controles_blancs` :

```python
def test_pistes(self):
    # La nuit : barre de jauge au fond du creux, pistes du curseur et de la progression à E0. Le jour : toutes au
    # remplissage translucide controlOff.
    self.demarrer()
    for famille, moment in ((None, None), ("dominante", "jour")):
        ...
        vue = self.vue(55, famille, moment)
        attendu = (" ".join([vue["color"]["controlOff"]] * 3) if moment == "jour" else
                   f'{vue["elevation"]["field"]["fill"]} {vue["elevation"]["e0"]["fill"]} {vue["elevation"]["e0"]["fill"]}')
        self.assertEqual(self.lire_jusqua("pistes", attendu), attendu.lower())
```

- [ ] **Étape 2 : lancer le test et constater l'échec**

Commande : `python3 -m unittest tests.test_coque_composants -k pistes -v`
Attendu : ÉCHEC le jour, `#ffffff #e6e6e6 #e6e6e6`.

- [ ] **Étape 3 : changer les trois liaisons** et mettre à jour les en-têtes et les commentaires listés.

- [ ] **Étape 4 : lancer les tests des composants**

Commande : `python3 -m tests.parallele coque_composants coque_qml`
Attendu : tout passe, `test_controles_blancs` compris : le jour, il lit désormais `#29222222`.

- [ ] **Étape 5 : valider**

`git commit -m "Coque : jauge, curseur et progression sur la piste translucide du jour (L2-97)"`.

---

### Tâche 5 : la planche avant/après

**Fichiers :** aucun fichier versionné. Les images vont dans `.superpowers/preview/creux-du-jour/`, hors de git.

- [ ] **Étape 1 : préparer un arbre jetable d'`origin/main`** avec
  `git worktree add <scratchpad>/avant origin/main`.
- [ ] **Étape 2 : capturer la page « Composants » de la planche**, avant puis après, en `dominante jour` puis en
  `dominante nuit`. Chaque planche se lance avec `DUNEI_PLANCHE_DIR` distinct :
  `coque/outils/planche/planche.sh`, `planche.sh theme dominante <moment>`, puis
  `qs ipc -p coque/outils/planche call planche onglet composants` et `… capture <chemin>`.
- [ ] **Étape 3 : préparer la variante de nuit.** Dans une copie de `tokens.toml` placée dans le scratchpad, mettre
  à la base de `[controls]` `off_track = true`, `off_fill_opacity = 0.10`, `off_fill_hover_opacity = 0.14` et
  `off_fill_pressed_opacity = 0.07`. Si la génération refuse le plancher `knob-off` de nuit, l'abaisser dans cette
  copie seulement. Générer ensuite dans le brouillon de la planche « après » :
  `python3 generate_tokens.py --src <copie> --out <brouillon>`. Puis capturer `dominante nuit` et
  `thematisee nuit`.
- [ ] **Étape 4 : assembler les images côte à côte** avec Pillow, une image par moment, légendée « avant »,
  « après » et, la nuit, « proposition ». Les regarder avant de les montrer : les pistes doivent être lisibles,
  et aucune ombre ne doit transparaître.
- [ ] **Étape 5 : retirer l'arbre jetable** avec `git worktree remove`, et fermer les planches.

---

### Tâche 6 : suite, installation, documentation, recette et PR

- [ ] **Étape 1 : suite complète**, après `df -h /run/user/$UID` : `make check`. Attendu : tout passe.
- [ ] **Étape 2 : installer les jetons** avec `make install` depuis `~/DuneI`, puis redémarrer `dunei-coque`, la
  bibliothèque JS et les jetons n'étant pas relus à chaud. Vérifier par IPC que la coque en service lit `#29222222`
  le jour.
- [ ] **Étape 3 : documenter.** Avant d'écrire, relire les numéros sur `origin/main`.
  - Bible : chapitre 2 (`control-off`), chapitre 5 (règle de `field`), annexe E (Curseur, Jauge), version et
    historique.
  - Journal : décisions D368 et suivantes (périmètre A, approche 1, opacités, mélange prémultiplié).
  - Backlog : statut de L2-97, version.
  - Notes de direction : un paragraphe, et la prochaine étape.
  - Fiche : épreuves, version.
- [ ] **Étape 4 : recette à l'écran avec Nicolas.** Montrer la planche avant/après, puis la coque réelle de jour
  selon la section « Recette à l'écran » de la fiche ; les popovers se capturent pendant la recette. Il tranche la
  nuit : si le remplissage translucide s'étend à la nuit, ce sera une version 1.2 de la fiche et une tâche de plus.
- [ ] **Étape 5 : relecture finale** par superpowers:requesting-code-review, sur toute la branche ; corriger ce
  qu'elle relève.
- [ ] **Étape 6 : envoyer la branche et ouvrir la PR.** Fusionner par `gh pr merge <n> --merge` une fois la recette
  validée, puis appliquer la procédure après fusion (D32).

## Historique des versions

| Version | Date | Changement |
|---------|------|------------|
| 1.0 | 2026-12-08 | Première version, d'après la fiche 1.1. |
