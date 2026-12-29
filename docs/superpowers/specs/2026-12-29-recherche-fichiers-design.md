# Recherche de fichiers dans le lanceur (L2-71)

29 décembre 2026. Version 0.2, validée par JuneI, précisée à la réalisation.

## Intention

Retrouver un fichier dont on connaît un bout du nom, mais plus l'endroit. JuneI passe aujourd'hui par l'arborescence de Dolphin, ce qui
suppose de savoir où il est rangé.

## Voies examinées

- **A. Les fichiers à la suite des résultats du lanceur. Choisie par JuneI.** Rien à apprendre ; la liste est un peu plus longue.
- **B. Un mode à part**, derrière un préfixe. Le lanceur reste aussi net, mais il faut y penser.
- **C. Ne rien faire** : l'arborescence suffit.

Pour lire les fichiers : un **parcours à l'ouverture du lanceur** plutôt qu'un index (`plocate`, Baloo). Mesuré sur la machine de JuneI :
environ 9 000 éléments en 0,3 s, en arrière-plan, une fois les dossiers de fabrication écartés. Ni paquet, ni service, et un fichier neuf y est aussitôt.

## Ce que JuneI voit

- Dès **trois lettres**, **cinq** fichiers ou dossiers au plus, **toujours après** les applications, actions, commandes et fenêtres.
- La liste garde sa forme : le nom, et à droite le dossier qui le contient ; l'aperçu dit « Fichier » ou « Dossier » et le chemin. L'icône est celle de son type.
- **Entrée** l'ouvre dans son application habituelle ; un dossier s'ouvre dans Dolphin.
- L'aperçu, à droite, montre l'icône, le nom, le dossier, et deux boutons : « Ouvrir » et « Ouvrir le dossier ».

## Règles

- **Correspondance franche seulement** : la saisie, sans accents ni majuscules, doit se trouver telle quelle dans le nom. La recherche floue des
  applications ferait remonter n'importe quoi parmi des milliers de noms. Plusieurs mots doivent tous s'y trouver, dans n'importe quel ordre.
- **Ordre** : nom exact, le moins profond d'abord ; puis nom qui commence par la saisie, puis mot qui commence par elle, puis le reste ; à égalité, le plus récemment modifié.
- **Dossier personnel seulement**, sans suivre les liens ni sortir du disque. Sont écartés : tout ce qui est caché, `node_modules`,
  `__pycache__`, `venv`, et tout dossier qui contient un `PKGBUILD`, donc `azahar`, dossier de fabrication d'un paquet et non de documents.
- **Une saisie comprise comme un calcul** ne cherche pas de fichier, sauf un nombre ou une date seuls.
- **Rien n'est retenu** : ni liste écrite sur le disque, ni nom de fichier ouvert dans le relevé d'usage.
- **Fluidité** : la frappe ne doit pas ralentir. Le parcours se fait hors de la coque ; la recherche tient en moins de 8 ms par frappe, mesurée.
- Un fichier disparu entre-temps, ou un parcours en échec : aucun résultat, jamais d'erreur à l'écran.

## Construction

- Une source de plus dans `Sources.qml`, comme la fiche du lanceur le prévoit ; la logique (lecture de la liste, correspondance, ordre) va en
  fonctions pures dans un fichier `fichiers.js`.
- Ouverture par `xdg-open` à travers `uwsm app`, hors de la coque (D189).

## Hors périmètre

Chercher dans le contenu, dans les clés USB, dans le système ; renommer, déplacer ou supprimer depuis le lanceur ; l'aperçu du contenu.

## Essais

Fonctions pures ; lanceur d'essai sur un faux dossier personnel ; mesure par frappe sur 40 000 noms ; captures comparées à l'existant ; recette.

## Historique des versions

| Version | Date | Changement |
|---|---|---|
| 0.2 | 2026-12-29 | Nom exact en tête ; dossier à droite dans la liste ; durée du parcours corrigée (0,3 s, et non 45 ms, mesure faite avec un autre `find`) |
| 0.1 | 2026-12-29 | Première rédaction |
