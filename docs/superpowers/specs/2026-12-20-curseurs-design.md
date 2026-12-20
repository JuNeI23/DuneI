# L2-43 · Thème de curseurs : conception

Version 1.1 · 20 décembre 2026

## Enjeu

Aucun thème de curseurs n'est réglé : le pointeur est l'Adwaita par défaut, en images matricielles, flou à
l'échelle 1,25, et rien ne garantit que GTK, Qt, XWayland et Firefox montrent le même curseur ni la même taille.
L2-43 donne à DuneI un curseur unique, net, qui suit le moment du thème. Hors du périmètre : un dessin de
curseur propre à DuneI, les curseurs de texte de la coque (L2-73) et le comportement du pointeur.

## Choix de Nicolas (20 décembre 2026)

Repérage : Bibata Modern (défaut de Linux Mint, choisi par end-4 et ML4W), Apple (`apple_cursor`), Phinger,
Capitaine, Breeze et Adwaita ; maquettes `.superpowers/preview/curseurs-v1.html` puis `curseurs-v2.html`.

1. **Dessin :** Bibata Modern pour toutes les formes, sauf l'attente, empruntée à macOS.
2. **Bascule :** le curseur suit le moment du thème. Le jour, Bibata Classic (flèche noire, liseré blanc) ; la
   nuit, Bibata Ice (flèche blanche, liseré noir).
3. **Attente, variante B :** la roue de macOS est tenue dans l'anneau de Bibata, aux couleurs du moment.
   L'attente bloquante (`wait`) est la roue seule dans l'anneau ; l'attente en cours (`left_ptr_watch`,
   `progress`) est la flèche réduite de Bibata accompagnée de la petite roue cerclée. La roue de macOS a déjà la
   présence de celle de Bibata (écart de 4 %) : elle n'est que ramenée au disque intérieur de l'anneau.
4. **Taille :** 24, la taille courante.
5. **Limite acceptée :** au changement de moment, les clients XWayland déjà ouverts gardent l'ancien curseur
   jusqu'à leur relance.

## Fabrication

DuneI fabrique ses deux thèmes, `DuneI-Curseurs-Jour` et `DuneI-Curseurs-Nuit`, à partir des SVG sources de
Bibata 2.0.7 et d'`apple_cursor` 2.0.1, tous deux sous GPL-3.0. Aucun paquet de thème tiers n'est installé :
le portage hyprcursor communautaire, point faible du repérage, n'est plus nécessaire.

- **Sources versionnées.** `curseurs.py` télécharge à la main les deux archives épinglées (sha256), comme
  `phosphor.py`, et n'en extrait que les SVG, les tables de construction et les licences, dans `curseurs/`.
- **Génération.** `generate_curseurs.py` (cible `make curseurs`, comprise dans `make generes`) écrit dans
  `generated/curseurs/` l'état de travail hyprcursor de chaque thème : `manifest.hl`, un dossier par forme
  avec son `meta.hl` (point chaud normalisé, `define_override` tirés des alias X11 de Bibata, images de
  l'animation et leur délai) et les SVG recolorés selon la table de rendu de Bibata. Les SVG composés de
  l'attente y sont écrits aussi. Tout est texte et reproductible.
- **Compilation à l'installation.** `make install` compile chaque thème dans
  `~/.local/share/icons/DuneI-Curseurs-<Moment>/` : `hyprcursor-util --create` pour le format hyprcursor
  (vectoriel), `rsvg-convert` puis `xcursorgen` pour le format XCursor (tailles 24, 30, 36, 48 et 60, soit 24
  aux échelles 1 ; 1,25 ; 1,5 ; 2 et 2,5), lu par GTK et XWayland. Une empreinte évite de recompiler un thème
  inchangé.
- **Nom stable.** Un lien `~/.local/share/icons/DuneI-Curseurs` désigne le thème du moment. Les variables de
  session (`XCURSOR_THEME`, `HYPRCURSOR_THEME`, et leurs tailles à 24) le nomment : toute application lancée
  ensuite, XWayland compris, trouve le bon thème sans connaître le moment.

## Bascule

Le démon de thème, à chaque changement de moment, repointe le lien puis lance
`hyprctl setcursor DuneI-Curseurs-<Moment> 24`. Hyprland recharge son curseur (bureau, Qt donc la coque,
Chromium, Electron) et, par `cursor:sync_gsettings_theme` laissé à son défaut, écrit le nom réel dans
GSettings : GTK reçoit un changement de valeur et suit. Firefox est à éprouver.

**Correction (version 1.1, recette du 20 décembre 2026).** Hyprland 0.57 ne recopie pas le nom dans GSettings : le
démon de thème y pose lui-même `cursor-theme`. Avec la vague (L2-86), le curseur ne change plus sous l'image figée mais
au passage du front de l'onde sous le pointeur, lancé par la coque (D401).

## Dépendances

- Paquet ajouté à `paquets.toml` : `xorg-xcursorgen`. `librsvg` (`rsvg-convert`) et `hyprcursor`
  (`hyprcursor-util`) sont déjà présents, déclarés explicitement.
- Démon de thème (L2-26) pour la bascule ; `config/uwsm/env.d` (L1-10) pour les variables de session.
