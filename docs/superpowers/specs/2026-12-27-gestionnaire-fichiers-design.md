# Gestionnaire de fichiers (L3-12) — fiche de conception

Version 0.6 — 2026-12-27, validée par JuneI

## Intention

Dolphin est installé à titre provisoire et presque sans réglage. JuneI en attend cinq choses : des raccourcis, un thème
coloré cohérent, l'aperçu des documents, la légèreté et la beauté.

## Buts

- Une fenêtre épurée : une seule barre fine, les emplacements à gauche, l'aperçu à droite, affiché ou masqué au clavier.
- L'aperçu des PDF, des images, des textes, des documents bureautiques et des vidéos.
- Des icônes de dossiers nettes à toute taille, dans la teinte de DuneI.
- Un jeu de raccourcis court, versionné dans le dépôt.
- « Ouvrir avec » propose les applications installées, « Ouvrir un terminal » lance kitty, et un dossier s'ouvre dans Dolphin.
- Une machine neuve retrouve le tout par `make paquets` et `make install`.

## Hors champ

- Les volumes amovibles (L3-07, L3-08), les archives (L3-16).
- Un dessin de dossier propre à DuneI, qui reste à L4-12.
- La légèreté : JuneI juge Dolphin déjà très léger, aucune mesure ni mise en veille n'est faite.
- La fenêtre « Ouvrir un fichier » des applications, servie par le portail GTK (D425).
- L'application par défaut des autres types de fichiers : chaque élément de L3-13 à L3-17 ajoutera la sienne.
- Un « Coup d'œil » à la barre d'espace, où l'on feuillette le document : Dolphin n'en a pas. Il sera proposé au backlog.

## Anti-buts

- Une couleur propre à Dolphin : il lit `kdeglobals`, déjà suivi à chaud (L2-49).
- Écraser un réglage que JuneI change ensuite dans Dolphin.
- Tirer les paquets de Plasma.

## Voies examinées

| Voie | Ce qu'elle coûte | Sort |
|---|---|---|
| Dolphin réglé | Une présentation à épurer ; pas de Coup d'œil | **Retenue par JuneI le 27 décembre 2026** |
| Yazi dans kitty | Un thème à générer, pas de vraie fenêtre, bureautique sans aperçu fourni | Écartée |
| Les deux | Deux thèmes à entretenir, deux langages visuels | Écartée |

## Ce que l'essai a montré

Dolphin 26.12.0, `caladan`, 27 décembre 2026.

- La session porte `XDG_MENU_PREFIX=hyprland-`, et aucun menu d'applications n'existe : `kbuildsycoca6 --menutest` ne liste
  aucune application. Un fichier `hyprland-applications.menu` minimal, dans un dossier de configuration jetable, les fait
  apparaître. Le paquet `archlinux-xdg-menu` est donc inutile.
- `inode/directory` revient à `kitty-open.desktop`.
- Les modules d'aperçu des images, des textes et de la bureautique OpenDocument sont là ; ceux des PDF et des vidéos manquent.
- Les dossiers sont pixelisés, dans la vue comme dans le volet des emplacements. Le thème DuneI hérite d'Adwaita avant
  Breeze, et le dossier affiché a le dessin d'Adwaita, dont une variante est une image de 16 pixels : tout indique qu'elle
  est agrandie. Les dossiers de Breeze sont vectoriels et leur couleur suit l'accent du système (`ColorScheme-Accent`).

## Conception

1. **Paquets.** `dolphin` passe de provisoire à définitif ; `kdegraphics-thumbnailers` (PDF) et `ffmpegthumbs` (vidéos)
   s'ajoutent, pour moins de 1 Mio hors dépendances.
2. **Réglages.** Des valeurs par défaut de système, dans `systeme/etc/xdg/dolphinrc` : celles de JuneI, dans
   `~/.config/dolphinrc`, gardent la priorité, et Dolphin peut les écrire librement.
3. **Barre et raccourcis.** Le fichier d'interface de Dolphin, posé dans `/usr/local/share/kxmlgui5/dolphin/dolphinui.rc`. Barre :
   précédent, suivant, chemin, recherche, menu. Les raccourcis d'origine sont conservés, avec deux ajouts : `Espace` bascule
   le volet d'aperçu, comme `F11`, à la place du mode de sélection ; `Ctrl+Alt+T` ouvre kitty, comme `Maj+F4`.
4. **Menu d'applications.** `/etc/xdg/menus/hyprland-applications.menu`.
5. **Applications par défaut.** `/etc/xdg/hyprland-mimeapps.list`, avec une première ligne : les dossiers à Dolphin. Placé dans
   `~/.config`, ce fichier l'emporterait sur les choix de JuneI ; dans `/etc/xdg`, il leur cède.
6. **Terminal.** `kdeglobals`, déjà généré, reçoit kitty comme terminal de KDE.
7. **Icônes de dossiers.** Un second thème, `DuneI-KDE`, reprend les pictogrammes de DuneI par un lien et place Breeze avant
   Adwaita ; `kdeglobals` seul le nomme. Changer l'ordre du thème DuneI, première idée, aurait remplacé 263 icônes
   symboliques d'Adwaita communes aux deux thèmes : la coque et les applications GTK gardent donc le leur.
   Ce thème porte aussi, sans suffixe et en petite taille, les pictogrammes de lieux de DuneI (groupe `[lieux]`) pour la
   colonne de gauche, dont JuneI n'aimait pas les icônes fines ; les grands dossiers restent ceux de Breeze.
8. **Volet d'aperçu.** `/etc/xdg/baloofileinformationrc` masque les étiquettes, la note et le commentaire.

**Après la recette.** La colonne de gauche passe en Phosphor plein, à l'accent, avec une marge (D434) ; le Bureau et la corbeille
reçoivent un dossier à la teinte. Les dossiers à miniatures suivent la teinte parce que le démon de thème arrête les processus de vignettes
et recharge Dolphin (D435).

## À éprouver pendant la réalisation

- Dolphin accepte un `dolphinui.rc` posé par nous, et ce qu'il en fait lorsque JuneI modifie sa barre.
- Le volet d'aperçu peut être ouvert par défaut : son état vit dans un fichier d'état binaire. Sinon, une touche l'ouvre une
  première fois et Dolphin s'en souvient.
- L'aperçu des fichiers `.docx` et `.xlsx` : vérifié, il n'existe pas ; ils gardent leur icône. Les `.odt` ont le leur.
- Les dossiers de Breeze sont nets à l'échelle 1,25 et suivent un changement de teinte à chaud.

## Vérification

Tests automatiques sur les fichiers posés, le menu, l'association des dossiers et le terminal. Recette à l'écran, de jour et
de nuit : allure, aperçu de chaque type, raccourcis, « Ouvrir avec », terminal.

## Historique des versions

| Version | Date | Changement |
|---|---|---|
| 0.6 | 2026-12-27 | Recette validée : colonne pleine à l'accent, corbeille assortie, miniatures de dossiers à la teinte (D434, D435) |
| 0.5 | 2026-12-27 | Première recette : allure validée, pictogrammes de la coque dans la colonne |
| 0.4 | 2026-12-27 | Après essai : thème DuneI-KDE, volet allégé, limite des fichiers de Microsoft Office |
| 0.3 | 2026-12-27 | Fiche validée ; emplacements de système pour les trois fichiers ; les deux raccourcis ajoutés |
| 0.2 | 2026-12-27 | Icônes de dossiers ajoutées, légèreté retirée, à la demande de JuneI |
| 0.1 | 2026-12-27 | Première rédaction, voie A retenue par JuneI |
