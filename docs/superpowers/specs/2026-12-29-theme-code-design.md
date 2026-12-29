# Thème de Code - OSS et recensement du palier D (L3-25)

29 décembre 2026. Version 0.2, validée par JuneI, complétée à la recette.

## Intention

Dire quelles applications DuneI ne peut pas thématiser, pour ne pas prendre une limite acceptée pour un défaut. Le recensement en a sorti une
qui peut l'être, et que JuneI regarde longtemps : Code - OSS. Elle suit déjà le jour et la nuit, mais garde les couleurs de VS Code.

## Recensement

| Application | Traitement |
|---|---|
| Steam et ses jeux | Palier D : la gouttière les encadre, rien d'autre |
| Bitwarden | Palier D : ses thèmes intégrés seulement ; réglé sur « système » |
| ColbertI | Palier D : application de JuneI, avec sa propre identité |
| LibreOffice | Hors palier D : prend nos couleurs, à la réouverture seulement |
| Code - OSS | Thématisé par cette fiche |

## Voies examinées

- **A. Laisser Code tel quel.** Rien à entretenir ; l'éditeur reste bleu et gris.
- **B. Deux thèmes, jour et nuit, réécrits par le démon. Choisie par JuneI.** Code relit à chaud le thème qu'il affiche.
- **Écartées.** Un thème unique pour les deux moments : les couleurs non fixées resteraient celles d'un thème sombre. Réécrire
  `workbench.colorCustomizations` à chaque teinte : ce fichier de réglages appartient à JuneI.

## Ce que JuneI voit

- **Fonds** : l'éditeur, le terminal et le panneau au fond des documents (E0) ; barres, onglets et volets au corps de fenêtre (E1) ; menus, palette
  de commandes, suggestions et notifications à la surface relevée (E3).
- **Accent** : ligne active des listes, curseur, focus, boutons principaux, sélection de texte en voile. La barre d'état reste neutre.
- **Coloration syntaxique** : les cinq couleurs de KWrite, avec la même répartition.
- **Terminal intégré** : fond, texte, sélection et curseur de DuneI ; les seize couleurs ANSI restent celles de Code.
- **Boutons de fenêtre** : masqués, remplacés par les pastilles de la coque.
- **États** (Git, erreurs, avertissements) : nos couleurs sémantiques.

## Construction

- `dunei_theme/emitters/code.py` produit les deux thèmes et le paquet de l'extension `dunei.dunei-theme`.
- `make install` la pose par `code --install-extension` : un dossier déposé à la main est ignoré dès qu'une autre extension existe. Il ajoute aux
  réglages les deux thèmes préférés et le masquage des boutons si ces clés manquent, jamais si JuneI en a choisi d'autres.
- Le démon de thème réécrit les deux fichiers dans l'extension à chaque changement de teinte ou de famille.
- **Bascule.** Code garde en mémoire un thème déjà chargé et ne relit pas celui qu'il n'affiche pas. Après un changement de moment, le démon
  redate donc les fichiers, 0,3 s puis 1 s plus tard : Code relit alors le bon.

## Limites

- La relecture à chaud tient à la clé interne `_watch`, non documentée. Sans elle, le thème ne changerait de teinte qu'au redémarrage de Code.
- Après une bascule, l'ancienne teinte peut se voir jusqu'à la relecture.
- Code absent : l'extension n'est pas posée et rien n'échoue ; ses réglages sont préparés, comme depuis L2-26.

## Essais

Fonctions pures, contrastes sur toutes les teintes permises, clés de couleur connues de Code, déploiement sur un faux `code`, démon sur un dossier
personnel jetable ; puis Code réel sur un profil jetable, et recette.

## Historique des versions

| Version | Date | Changement |
|---|---|---|
| 0.2 | 2026-12-29 | Boutons de fenêtre masqués, demandé à la recette |
| 0.1 | 2026-12-29 | Première rédaction |
