# Visionneuse d'images (L3-14)

28 décembre 2026 · forme validée par JuneI.

## Intention
JuneI regarde ses images : il zoome, lit les métadonnées et passe à la photo suivante. Firefox, qui ouvre aujourd'hui la plupart
des formats, ne permet pas les deux derniers usages, et rien n'ouvre HEIC, TIFF, JPEG XL ni RAW.

## Approches
- **Gwenview, retenu** : famille coopérative (bible, chapitre 12) ; les trois usages sont couverts par ses propres réglages.
- Loupe : épuré, mais à la géométrie figée. swayimg et imv : ni panneau ni boutons. Koko : une photothèque.

## Forme
- Zoom à la molette ; image ajustée à la fenêtre à l'ouverture.
- Image voisine par les flèches, et par `Page préc.` et `Page suiv.` même quand l'image est zoomée.
- Panneau d'informations par `I`, `F4` ou un bouton de la barre ; fermé au départ, toujours ouvert sur les métadonnées au lancement.
- Fond du thème actif ; noir en plein écran. JuneI ne veut pas du pourtour gris neutre de la bible : la règle tombe pour la
  visionneuse. L'aperçu vidéo se tranchera à L3-17.
- Barre : précédente, suivante, informations, outils, plein écran, menu. Recadrer, pivoter et annoter restent dans les outils.

## Hors périmètre
Retouche, photothèque, « Coup d'œil » (L3-28).

## Réalisation
1. `paquets.toml` : `gwenview`, `kimageformats`.
2. `systeme/etc/xdg/gwenviewrc` : défauts ; ceux de JuneI l'emportent.
3. `systeme/usr/local/share/kxmlgui5/gwenview/gwenviewui.rc` : barre et raccourcis.
4. `systeme/etc/xdg/hyprland-mimeapps.list` : types d'images.
5. `tests/test_visionneuse.py`, essai à l'écran, puis documentation (D438).
