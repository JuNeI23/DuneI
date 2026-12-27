# Gestionnaire de fichiers (L3-12) — plan

> **Exécution :** superpowers:executing-plans, dans la session. Les étapes se cochent.

**But :** Dolphin épuré, aux aperçus complets, aux raccourcis versionnés et aux dossiers nets.

**Architecture :** quatre fichiers de défauts dans `systeme/`, que `plan_systeme` copie déjà avec sudo ; les réglages de
JuneI, dans son dossier personnel, gardent la priorité. Le terminal et les icônes passent par les générateurs existants.

**Fiche :** `docs/superpowers/specs/2026-12-27-gestionnaire-fichiers-design.md`

## Contraintes

- Chaque fichier de `systeme/` porte « Posé par DuneI » en deuxième ligne.
- Aucune couleur propre à Dolphin ; `generated/` ne s'édite jamais à la main.
- Aucun fichier écrit dans `~/.config` ni `~/.local` au nom de Dolphin.

## Points de vigilance

- Dolphin relève la version de son interface : la nôtre serait ignorée en silence. Un test compare les deux versions.
- Une action retirée du fichier d'origine : le menu complet est conservé, et un test compare les noms d'actions.
- Un raccourci en double : Qt n'exécute alors ni l'un ni l'autre. `toggle_selection_mode` perd `Espace`.
- L'ordre des icônes change la coque et GTK : captures avant et après.
- Un choix de JuneI dans « Ouvrir avec » doit l'emporter sur le défaut de DuneI.

## Tâche 1 : défauts de système

Fichiers : `systeme/etc/xdg/dolphinrc`, `systeme/etc/xdg/hyprland-mimeapps.list`,
`systeme/etc/xdg/menus/hyprland-applications.menu`, `systeme/usr/local/share/kxmlgui5/dolphin/dolphinui.rc`,
`tests/test_fichiers.py`.

- [ ] Tests : marque en deuxième ligne ; `inode/directory` donne `org.kde.dolphin.desktop` ; `kbuildsycoca6 --menutest` liste
      Dolphin sous un dossier jetable ; barre égale à `go_back, go_forward, url_navigators, toggle_search, hamburger_menu` ;
      raccourcis `F11; Space`, `Shift+F4; Ctrl+Alt+T` et vide pour `toggle_selection_mode` ; aucun raccourci en double.
- [ ] Les voir échouer, écrire les fichiers, les voir passer, valider.

## Tâche 2 : terminal, paquets et icônes

Fichiers : `dunei_theme/emitters/kde.py`, `tokens.toml`, `paquets.toml`, `tests/test_kde_emitter.py`, `tests/test_icones.py`,
`tests/test_paquets.py`.

- [ ] Tests : `kdeglobals` porte `TerminalApplication=kitty` et `TerminalService=kitty.desktop` ; l'héritage est
      `breeze-dark,Adwaita,hicolor` ; `dolphin`, `kdegraphics-thumbnailers` et `ffmpegthumbs` sont définitifs.
- [ ] Captures de la coque et d'une fenêtre GTK avant le changement d'icônes.
- [ ] Réaliser, régénérer (`make tokens`, `make golden`), modules de test touchés, valider.

## Tâche 3 : essai réel et recette

- [ ] Paquets et `make install`, puis Dolphin relancé : barre, volet, `Espace`, terminal, « Ouvrir avec », aperçu de chaque
      type (`.docx` et `.xlsx` compris), dossiers nets en jour, en nuit et après un changement de teinte.
- [ ] Captures d'après, comparées à celles d'avant.
- [ ] Recette par JuneI, puis journal (D433), bible, carnet, backlog (« Coup d'œil » compris), notes de direction ;
      `make check`, PR et fusion.
