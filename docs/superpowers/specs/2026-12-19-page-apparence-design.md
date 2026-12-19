# Page « Apparence » des Paramètres (L2-52) — conception

Version 1.1 — 2026-12-19

## Intention

L2-52 demandait un popover réunissant le thème et la luminosité. Nicolas n'en veut plus : le bouton jour/nuit de la barre
garde sa bascule en un clic, et le thème reçoit une page dans l'application Paramètres. Aujourd'hui, la famille du thème
(dominante ou thématisée) ne se choisit qu'en terminal, le fond d'écran ne se choisit que par la galerie et son raccourci, et le
mouvement réduit que par `dunei-mouvement`. La page donne une interface à ces trois réglages.

Elle corrige au passage un défaut : passer de la nuit thématisée au jour fait oublier la famille choisie, et le retour à la nuit
donne la nuit neutre.

## Objectifs

- Une page « Apparence », groupe « Système », après Écran, conforme à la maquette validée
  (`.superpowers/preview/parametres/apparence-v3.html`, variante B).
- Trois sections : « Thème », « Fond d'écran », « Mouvement ».
- La nuit choisie est retenue : le bouton de la barre, la page et la commande rendent toujours la famille voulue.

## Hors de la feature

- Le choix de la teinte et l'aperçu à chaud : panneau de thème du lot 4 (L4-11). La presqu'île continue de proposer la teinte du
  fond (D268).
- La bascule automatique selon l'heure.
- La luminosité, qui reste dans la page « Écran » (D296). Aucun popover.
- Le retour du jour thématisé (D102).

## Ce qui ferait échouer la page

- Un interrupteur sans effet visible ni explication : le jour, « Nuit thématisée » change l'aperçu de la vignette « Nuit ».
- Un état qui ment : la page suit les fichiers, et non le dernier clic ; un changement fait par la barre, par le terminal ou par la
  galerie s'y voit aussitôt.

## Approches

**Choix du thème.** A, trois vignettes (Jour, Nuit, Nuit thématisée) : un seul clic, mais des aperçus plus petits. B, deux
vignettes et un interrupteur « Nuit thématisée » : aperçus plus grands, la famille devient une préférence de la nuit. **Nicolas a
choisi B.**

**Mémoire de la nuit** (choix de Claude).
1. *Retenue : `theme.json` garde la famille voulue, et chaque lecteur la replie.* `dunei-theme` écrit aujourd'hui le couple déjà
   replié ; il écrira le couple demandé. `Theme.qml` et `choisir_theme` (`dunei_theme/appliquer/__main__.py`) replient déjà un
   couple retiré. Aucune clé nouvelle.
2. *Écartée : une clé de plus* (`famille_nuit`). Deux valeurs à tenir d'accord dans le même fichier.
3. *Écartée : une mémoire dans la coque.* La commande en terminal continuerait d'oublier.

## Conception

### La page

`PageApparence.qml`, dans un module neuf `coque/Apparence/`, suit le contrat de `ConteneurPage` et le motif de la fenêtre de
réglages (bible, chapitre 7) : `EnTetePage`, `TitreSection`, `Groupe`, `Ligne`, `Interrupteur`, `Bouton`, `ZoneCurseur`,
`GroupeClavier`.

- **En-tête.** Glyphe `preferences-desktop-theme` (Phosphor `palette`, à ajouter à `icones/correspondances.toml`). La phrase d'état
  vaut « Jour », « Nuit » ou « Nuit thématisée », en fondu croisé.
- **Thème.** Deux vignettes, « Jour » et « Nuit », puis, sous un filet, la rangée « Nuit thématisée » et son interrupteur.
  - Choisir une vignette appelle `EtatVague.demander("jour")` ou `("nuit")` : la vague part du glyphe de la barre, comme pour le
    bouton. Choisir la vignette en place ne fait rien.
  - L'interrupteur lance `dunei-theme famille thematisee` ou `dunei-theme famille dominante`. La nuit, le thème change au ressort
    des couleurs (D268) ; le jour, seule la vignette « Nuit » change d'aperçu, et le choix vaut pour la prochaine nuit.
- **Fond d'écran.** Aperçu en 16:9 de `Theme.imageBureau`, nom du fichier, dimensions de l'image, bouton « Choisir… » qui ouvre la
  galerie de la presqu'île. L'aperçu change en fondu quand le fond change. Sans image, ou si elle est illisible, le cadre reste à la
  couleur du fond et le texte dit « Aucune image ».
- **Mouvement.** Rangée « Réduire les animations », qui lance `dunei-mouvement reduit` ou `normal` et suit `Theme.mouvementReduit`.
- **Recherche.** Quatre entrées au registre : thème, nuit thématisée, fond d'écran, animations, avec leurs mots-clés.
- **Commande en échec.** L'interrupteur revient à l'état réel, et l'erreur est notée au journal.

### La vignette de thème (composant neuf)

`VignetteTheme.qml` : le fond d'écran réduit et, par-dessus, une fenêtre miniature (colonne, texte, cartes, touche d'accent) aux
couleurs du thème qu'elle représente, lues dans `Theme.brut.themes[famille][moment]`, jamais recopiées. Choisie : anneau neutre et
libellé en graisse moyenne. Sous le curseur, souris ou clavier : l'anneau passe à l'accent autonome, comme les vignettes du plan des
écrans (L2-102). Les deux vignettes forment un `GroupeClavier` horizontal. L'anneau et l'aperçu changent au ressort des états. Les
cotes propres à la vignette vont dans `tokens.toml`. Le composant entre dans la bible, annexe E.

### La mémoire de la nuit

- `dunei-theme` : `theme.json` reçoit la famille voulue, même si le moment ne l'offre pas. La sortie standard affiche toujours le
  couple appliqué, donc replié. `dunei-theme thematisee jour` retient la thématisée et applique la dominante jour.
- `Theme.qml` : nouvelle propriété en lecture seule, `familleVoulue`, la famille de `theme.json` ou celle par défaut. L'interrupteur la
  suit. `famille` reste la famille appliquée.
- `dunei-verrou` : sa lecture abrégée retombe sur le thème par défaut quand le couple est retiré. Ce cas, rare jusqu'ici, devient
  courant le jour ; le repli y est donc écrit, pour que le rideau garde la couleur du jour.
- D102 est révisée sur ce seul point.

### La teinte de la page

Règle de Nicolas, jusqu'ici suivie sans être écrite : les pages d'un même groupe ont des teintes similaires, donc voisines sur le
cercle. Système va de l'orange au rose (Notifications 0°, Son −30°, Écran −60°), Réseau du jaune au cyan (VPN 40°, Filaire 95°,
Wi-Fi 160°). Elle complète D362, qui donne à chaque page une teinte à elle, à au moins 30° des autres.

Une septième teinte, à −90° de l'accent, est ajoutée en fin de `categorical.hue_offsets`. Elle prolonge la suite de Système, à 30°
d'Écran, et ne déplace aucune autre page. La page se range après Écran, pour que le dégradé se lise dans l'ordre de la barre
latérale. La règle entre dans la bible, à côté de D362.

## Vérification

- Tests : `test_dunei_theme` (famille retenue par jour, nuit, bascule et famille), `test_coque_theme` (`familleVoulue`),
  `test_appliquer_service` (couple retiré écrit dans `theme.json`), `test_dunei_verrou` (couleur du jour), `test_parametres`
  (inscription, recherche), un essai de la page (commandes envoyées, suivi des fichiers, échec), recensement des icônes.
- Capture de la page réelle, nuit, nuit thématisée et jour, comparée à la maquette avant la recette.
- Recette par Nicolas : vignettes et vague, interrupteur le jour puis retour à la nuit par la barre, galerie, mouvement réduit,
  parcours au clavier.

## Laissé au plan

- Le chemin par lequel la page ouvre la galerie (l'`Ouvreuse` vit dans `shell.qml`) et son comportement devant la fenêtre
  Paramètres.
- La source des dimensions de l'image, sans décoder le fichier entier dans la coque.

## Historique des versions

| Version | Date | Changement |
| --- | --- | --- |
| 1.1 | 2026-12-19 | Teintes voisines dans un même groupe : septième teinte à −90° au lieu de −130°, page rangée après Écran |
| 1.0 | 2026-12-19 | Première version |
