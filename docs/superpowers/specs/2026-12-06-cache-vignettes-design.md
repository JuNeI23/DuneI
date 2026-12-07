# Cache de vignettes de la galerie de fonds (L2-63) — fiche

Version 1.0 — 2026-12-06

## Intention

La galerie de fonds d'écran (`SUPER + W`, L2-60) tire aujourd'hui chacune de ses vignettes de l'image pleine taille :
la coque la décode à la taille affichée, de façon asynchrone et sans cache. Sur le dossier réel de Nicolas (six images,
9,6 Mo), rien ne se voit ; sur un gros dossier (trente images lourdes, 467 Mo), les vignettes centrales arrivent environ
0,6 s après la fin de l'étirement, et le décodage d'un PNG 4K a une crête de 32 Mio dans la coque (D135). L2-63 rend
l'ouverture instantanée quelle que soit la taille du dossier et retire ce décodage du processus de la coque, en lisant
des miniatures précalculées sur disque.

## Objectifs

- Une vignette déjà calculée s'affiche depuis une miniature de quelques kilo-octets, jamais depuis l'image d'origine.
- Les miniatures sont fabriquées hors du processus de la coque, à basse priorité, une seule fois par état d'image.
- Une image modifiée, remplacée ou renommée ne montre jamais une miniature périmée.
- Rien ne change à l'écran : mêmes dimensions, même recadrage centré, même redressement EXIF, même transparence.

## Hors du périmètre

- Le partage des miniatures avec un gestionnaire de fichiers (cache freedesktop `~/.cache/thumbnails`).
- La veille du dossier pendant que la coque tourne : une image ajoutée s'affiche en pleine taille à la première ouverture
  qui suit, et sa miniature est prête dès la suivante.
- Un plafond de taille du cache : une seule galerie, un seul dossier, et les miniatures orphelines sont effacées.

## Approches considérées

- **A. Cache propre à DuneI, généré hors de la coque (retenue par Nicolas le 2026-12-06).** Un script Pillow fabrique les
  miniatures recadrées ; la clé de chaque fichier porte sa propre invalidation ; la coque calcule le nom par `Qt.md5` à
  partir des rôles de `FolderListModel`, sans lire le disque. C'est le modèle de caelestia et de noctalia (repérage du
  2026-12-06).
- **B. Cache freedesktop partagé.** Choix d'end-4. Écarté : le nom (md5 de l'URI) ne change pas quand l'image change ;
  la date vit dans les métadonnées du PNG, que QML ne lit pas, si bien qu'une image modifiée garderait une miniature
  périmée, défaut qu'end-4 reconnaît dans son code ; les tailles freedesktop ne sont pas recadrées en 16:9.
- **C. Cache tenu dans la coque.** Choix de DankMaterialShell (`grabToImage` de l'image décodée) ou de caelestia (module
  C++ sur un fil à part). Écarté : la coque décoderait encore l'image pleine taille au moins une fois, ou il faudrait un
  module C++ à compiler, contre le but même de L2-63.

## Conception

### Générateur : `dunei-vignettes`

Script Python, dans `config/bin/`, installé comme les autres par `make install`.

- **Appel** : `dunei-vignettes <dossier> <cache> <largeur> <hauteur>`, tous les arguments obligatoires ; largeur et
  hauteur en pixels réels.
- **Images retenues** : les fichiers du dossier, sans sous-dossiers, dont l'extension, sans égard à la casse, est l'un des
  formats de `galerie.js` (`jpg`, `jpeg`, `png`, `gif`, `bmp`, `webp`, `tif`, `tiff`).
- **Clé** : `md5("v1|<nom>|<date en secondes entières>|<taille en octets>|<largeur>x<hauteur>")`, en hexadécimal, plus
  `.webp`. Le nom est le nom de fichier seul, et non le chemin, pour que la coque et le script n'aient aucune
  normalisation de chemin à accorder. `v1` est la version du format des miniatures : la changer les invalide toutes.
- **Fabrication** : ouverture par Pillow, `draft` pour un JPEG (décodage réduit), redressement EXIF
  (`ImageOps.exif_transpose`), conversion en RGBA si l'image a de la transparence et en RGB sinon, recadrage centré à la
  taille exacte (`ImageOps.fit`, rééchantillonnage Lanczos), enregistrement en WebP qualité 90. Un GIF animé donne sa
  première image. L'écriture passe par un fichier `.part` renommé à la fin : une coque qui lit pendant la fabrication ne
  voit jamais une miniature à moitié écrite, et deux exécutions simultanées ne se gênent pas.
- **Purge** : après la fabrication, tout `*.webp` du cache qui ne correspond à aucune image retenue est effacé, sauf si le
  dossier est absent, illisible ou vide (un disque démonté, qui laisse son point de montage vide, ne doit pas vider le
  cache). Une image dont le nom n'est pas de l'UTF-8 est sautée : la clé ne peut s'en calculer, et la galerie ne la
  montre pas.
- **Priorité** : le script s'abaisse lui-même au niveau 19 (`os.nice`).
- **Codes** : 0 en cas de succès, y compris quand des images illisibles sont sautées (une ligne
  « dunei-vignettes : <nom> illisible » par image sur la sortie d'erreur) et quand le dossier est absent ou vide ; 1 si
  le cache
  ne peut être créé ou écrit ; 2 pour des arguments invalides.

### Coque

- **`galerie.js`** reçoit la densité des miniatures, `DENSITE = 2` (elles couvrent un rapport de pixels jusqu'à 2, soit
  320 × 180 pour des vignettes de 160 × 90), la fonction pure qui compose la chaîne de la clé à partir du nom, de la date
  en millisecondes, de la taille et des dimensions, et la fonction qui donne le dossier du cache
  (`${XDG_CACHE_HOME:-$HOME/.cache}/dunei/vignettes`).
- **`Galerie`** passe à chaque vignette, en plus du chemin, l'URL de sa miniature : `Qt.md5` de la clé, calculée sur les
  rôles `fileName`, `fileModified` et `fileSize` de son `FolderListModel`. Le dossier du cache est une propriété, que les
  essais remplacent.
- **`Vignette`** charge la miniature d'abord ; si elle échoue (absente, illisible), elle se replie sur l'image d'origine,
  comme aujourd'hui. Le statut « erreur » n'est rendu que si l'origine échoue aussi.
- **`Ouvreuse`** lance `dunei-vignettes` sur le dossier de la galerie : au démarrage de la coque et à chaque rechargement
  des jetons (avec le préchauffage existant), et à chaque ouverture de la galerie. Une seule exécution à la fois : si la
  précédente tourne encore, l'appel est sans effet. Un code de sortie non nul s'écrit au journal, comme pour
  `dunei-fond`. La commande est une propriété, que les essais remplacent.

## Décisions de Claude, à vérifier par Nicolas

- WebP plutôt que PNG ou JPEG : il garde la transparence, pèse 5 à 9 Kio par miniature, et `qt6-imageformats` est déjà une
  dépendance déclarée (D123).
- Densité fixe de 2 dans `galerie.js`, et non un jeton : c'est une limite technique, pas une valeur de design.
- Lancement par la coque plutôt que par une unité systemd `.path` : une seule source pour le dossier (les jetons), aucun
  service de plus, et la coque est toujours là quand la galerie s'ouvre.

## Mesures de départ

Sur les six fonds de Nicolas, Pillow fabrique une miniature en 20 à 265 ms selon l'image (les JPEG profitent du mode
`draft`), et chaque miniature pèse 5 à 9 Kio.

## Historique des versions

| Version | Date | Changement |
|---|---|---|
| 1.0 | 2026-12-06 | Première version, approche A retenue par Nicolas |
