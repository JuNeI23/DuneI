# Sélecteur d'émojis dans la presqu'île : conception (L2-72)

Version 0.2, 2026-12-21.

## Intention

Écrire un émoji demande aujourd'hui de passer par un site ou par le sélecteur propre à une application, quand elle en a un.
Nicolas veut un sélecteur à lui, ouvert par son propre raccourci, et qui ne soit pas une source du lanceur (backlog L2-72).
Il se sert presque toujours des mêmes émojis : « 90 % du temps les mêmes ». Le sélecteur doit donc d'abord lui montrer ses
habituels, sans rien taper, et lui laisser une barre de recherche pour le reste.

Sans cette feature, rien ne casse : c'est un confort. Elle engage une surface de plus dans la coque, qui devient le deuxième
module de la presqu'île ouvert au clavier après la galerie (D126), et une source de données externe épinglée dans le dépôt.

## Ce qui vient après, hors de cette fiche

- Les teintes de peau : seule la forme par défaut de chaque émoji est proposée en 1.0. Un choix de teinte, par appui long
  ou par réglage, serait une suite.
- L'insertion directe dans l'application (frappe simulée) : écartée par Nicolas, voir « Décisions de Nicolas ».
- Les GIF, autocollants, symboles typographiques (flèches, caractères mathématiques) et kaomojis.
- Une page de réglages du sélecteur (effacer les récents, changer la demi-vie) : aucun besoin exprimé.

## Décisions de Nicolas

Prises le 21 décembre 2026, en conversation et sur les maquettes `.superpowers/preview/emojis-v1.html` (trois formes de
fenêtre ou de popover) et `emojis-v2.html` (deux formes de presqu'île).

1. **Des récents et une recherche.** En tête, les émojis qu'il utilise ; une barre de recherche pour les autres.
2. **Un classement fréquent et récent.** Nicolas avait d'abord parlé d'un qLRU (liste « dernier utilisé en tête » où un
   nouvel émoji n'entre qu'avec une probabilité q) ; présenté avec l'autre voie, un score qui monte à chaque usage et
   s'érode avec le temps, il a choisi ce dernier.
3. **La copie seule.** Choisir un émoji le copie dans le presse-papiers ; Nicolas colle lui-même. L'insertion directe par
   frappe simulée (`wtype`) et le collage simulé par Hyprland ont été présentés et écartés. Qu'un émoji occupe une des cinq
   places de l'historique du presse-papiers (L2-31) ne le gêne pas : l'historique est là pour retrouver la copie précédente.
4. **La presqu'île qui s'étend, en bande compacte (variante D).** Écartées : une fenêtre centrée façon lanceur (A), une
   encoche du bord gauche façon presse-papiers (B), un popover sous la presqu'île (C), et une presqu'île qui descend en
   panneau de 420 px (E), qui aurait relevé en permanence la hauteur de la surface de toutes les presqu'îles (D132).
5. **Le raccourci SUPER + F12.** La touche F12 de `caladan` porte une étoile et ne lui sert à rien. Relevée par `wev` le
   21 décembre 2026, elle émet seule `XF86Favorites` (code 164) ; F12 n'est émise qu'avec Fn. Les deux combinaisons,
   SUPER + `XF86Favorites` et SUPER + `F12`, ouvrent donc le sélecteur.
8. **Un délai d'abandon de 10 s.** Sans geste pendant 10 s, le sélecteur se referme sans rien copier ; toute touche, tout
   mouvement de souris et tout coup de molette relancent le délai. Les 2 s de la galerie étaient trop courtes pour
   parcourir la bande ou chercher un mot.
9. **Muet en plein écran.** Comme la galerie, le sélecteur ne s'ouvre pas sur un écran qui montre une fenêtre en vrai plein
   écran, et se referme si un plein écran commence : la presqu'île y est cachée. Le faire marcher demanderait une autre
   surface que la presqu'île.
6. **L'agrandissement seul marque l'émoji sous le curseur**, sans plaque derrière lui. La plaque neutre se voyait à peine
   sur le verre du jour.
7. **La source des données : emojibase-data 18.0.0 en français** (option A du repérage), voir « Les données ».

## Le comportement attendu

**Ouverture.** SUPER + F12 ouvre le sélecteur dans la presqu'île de l'écran actif ; un second appui le referme, comme pour
la galerie. Les points des bureaux s'effacent, l'encoche s'élargit et descend à la hauteur de la galerie, puis le contenu
apparaît en fondu (trois temps de D124). Le clavier est pris dès l'ouverture : on tape sans cliquer dans le champ.

```
              ╭───────────────────────────────────────────────────────────╮
  ────────────╯ 🔍 Rechercher un émoji     pouce vers le haut   ⟲ ☺ ✋ ❦ … ⚑ ╰────────────
              │ 👍 😂 ❤️ 🙏 😅 🔥 ✅ 👀 🎉 🤔 🥳 😭 🚀 ☕ │ 😀 😃 😄 …  ›   │
              ╰───────────────────────────────────────────────────────────╯
```

**La bande.** En haut, de gauche à droite : le champ de recherche, le nom français de l'émoji sous le curseur suivi de ses
mots-clés (à défaut, le nom de la section visible), puis les glyphes des catégories, « Récents » compris. Dessous, une
seule rangée qui défile à l'horizontale : les récents d'abord, puis tout le catalogue, catégorie après catégorie. Un clic
sur un glyphe de catégorie fait glisser la bande jusqu'à elle ; le glyphe de la catégorie visible est plus clair que les
autres, sans trait ni accent.

**La recherche.** Chaque frappe remplace la bande par les résultats, classés par pertinence, puis par usage à pertinence
égale. La recherche ignore la casse, les accents et les ligatures : « coeur » trouve « cœur », « oeil » trouve « œil ».
Champ vidé, la bande revient aux récents et au catalogue.

**Le choix.** Un clic, ou Entrée sur l'émoji sous le curseur, le copie, compte un usage, et la presqu'île se replie sur
« [émoji] Copié » pendant un court instant avant de revenir aux bureaux. Échap, un second SUPER + F12 ou un clic hors de
l'encoche referment sans rien copier, de même que 10 s sans aucun geste (délai relancé par le clavier, la souris et la
molette). Sur un écran en plein écran, le raccourci ne fait rien.

**Le clavier.** Les flèches gauche et droite déplacent le curseur dans la bande ; Tab et Maj + Tab sautent à la catégorie
suivante ou précédente ; Entrée copie ; Échap referme. Le curseur part sur le premier émoji de la bande à l'ouverture et
sur le premier résultat après chaque frappe.

## Les données

**Source.** Le paquet npm `emojibase-data` 18.0.0 (licence MIT, publié le 16 octobre 2026, dérivé d'Unicode et de CLDR),
fichiers `fr/compact.json` (liste, noms, mots-clés, groupe, sous-groupe, rang) et `fr/messages.json` (noms français des
groupes). Il suit la version Emoji 18.0, celle que dessine la police Noto Color Emoji installée (`noto-fonts-emoji`
20260924) : aucun des 1 923 émojis sans teinte ne manque à la police, vérifié par `fc-query` lors du repérage. Les mots-clés
français sont ceux de CLDR (❤️ « cœur rouge » : amour, cœur, sentiment).

Écartées : les fichiers d'Unicode et de CLDR pris directement (mêmes mots-clés, trois fichiers à joindre ; c'est le repli,
qui ne toucherait que le générateur) ; le paquet Arch `unicode-emoji`, sans aucun texte français ; les listes anglaises
écrites à la main des rices (end-4, Noctalia, DankMaterialShell).

**Épinglage, sur le modèle des curseurs (D401).** Un fichier de dépôt épingle l'URL de chaque source et sa somme sha256,
ainsi que la version d'émojis la plus haute admise (18.0). Une cible `make` télécharge et vérifie les sources dans le
dépôt, où elles sont versionnées ; une autre, comprise dans `make generes`, écrit sans réseau un fichier allégé dans
`generated/` : sans teintes ni composants, filtré sur la version admise, avec pour chaque émoji le caractère, le nom, les
mots-clés, la catégorie et une forme de recherche déjà normalisée. `make install` n'a donc jamais besoin du réseau.

**Normalisation.** La décomposition NFD ne sépare pas « œ » ni « æ » : sans traitement, « coeur » ne trouverait pas « cœur »
(117 occurrences dans les données). La forme de recherche remplace `œ` par `oe` et `æ` par `ae`, l'espace fine insécable
U+202F (336 occurrences) par une espace, et l'apostrophe typographique « ’ » (141) par « ' », puis retire les diacritiques
et passe en minuscules. La saisie reçoit la même normalisation.

## La conception

**Un module de presqu'île.** Le sélecteur suit le contrat des modules de la presqu'île (D98) et la mécanique de la galerie :
ouverture par IPC, choix de la presqu'île de l'écran actif, exclusivité avec les popovers de la barre (D108), clavier pris
pendant l'ouverture, clic hors de l'encoche qui referme. La largeur de la bande est d'environ 720 px logiques, la hauteur
celle de la galerie (`galerie.hauteur`, 90 px de contenu) : la réserve de hauteur de la surface (D132) ne change pas.
L'ouverture de la galerie (`coque/Galerie/Ouvreuse.qml`) porte aujourd'hui seule ces responsabilités ; la règle de
modularité demande de la généraliser pour qu'elle serve aux deux modules plutôt que d'en écrire une copie.

**L'arbitre.** Le sélecteur a le rang de la galerie dans l'arbitre de la presqu'île (D143) : c'est un module demandé par
Nicolas, qui passe devant le volume et les bureaux. À rang égal, l'arbitre donne la victoire au premier arrivé : le
remplacement de la galerie par le sélecteur, ou l'inverse, passe donc par l'exclusivité des surfaces ouvertes (D108), qui
referme l'une avant d'ouvrir l'autre.

**Le délai d'abandon.** L'ouvreuse de la galerie relance un délai (`galerie.delai`, 2 s) à chaque touche. L'ouvreuse
généralisée reçoit son délai du module ; celui du sélecteur est un jeton de `[emojis]` (10 000 ms), relancé aussi par
le survol et la molette.

**Le raccourci.** Une ligne de `config/hypr/donnees/raccourcis.lua` lance `qs ipc -c dunei call emojis basculer` sur
SUPER + `XF86Favorites` et sur SUPER + `F12` ; `test_hyprland_entry` et le recensement des raccourcis sont tenus à
jour.

**La recherche et le classement.** Tout se fait en mémoire, en JavaScript, comme dans le lanceur : environ 1 900 objets,
filtrés et triés à chaque frappe pour un coût négligeable. La pertinence reprend les paliers de `lanceur.js` (`score` :
nom exact, début du nom, début d'un mot, contenu ; mots-clés un cran plus bas). L'usage reprend `noter` et `poids` du
lanceur : chaque copie ajoute un point, le poids vaut le nombre d'usages multiplié par 0,5 puissance l'âge en demi-vies de
14 jours. La rangée des récents montre les seize premiers poids non nuls.

**La mémoire.** L'usage est retenu dans un fichier JSON d'état, à côté de celui du lanceur (`DUNEI_ETAT_DIR`, à défaut
`Quickshell.stateDir`), par le même mécanisme que `MemoireLanceur.qml` (`FileView`). Les fonctions communes au lanceur et
au sélecteur sont mises en commun plutôt que copiées.

**La copie.** `wl-copy` reçoit l'émoji choisi (`Quickshell.execDetached`) ; le veilleur de L2-31 le range dans l'historique.

**La bande.** Une `ListView` horizontale à délégués recyclés, jamais un `Repeater` sur 1 900 éléments. La position est
pilotée par un ressort (`navigate`), comme la bande de la galerie, et non par une liaison de `contentX` (leçon de L2-60).

**Le curseur.** L'émoji sous le curseur grandit à `emojis.agrandi` (1,15, la valeur de `selecteur.agrandi` du sélecteur
de fenêtres, mais un jeton propre pour que les deux modules restent indépendants) au ressort `state`, sans plaque : c'est
l'exception des petits contrôles des popovers (D199) appliquée au module, et l'esprit du relief de la galerie. Un seul
curseur dans la vue (D197) : souris et clavier le déplacent, le dernier mouvement l'emporte. L'accent n'apparaît qu'au
glyphe de catégorie sous le curseur et au curseur de texte du champ.

**Le mouvement.** Ouverture et fermeture en trois temps (D124) ; « Copié » s'annonce comme un changement de module, puis
la presqu'île revient aux bureaux après une tenue à fixer en jeton. Chaque changement visible s'anime (glissement de la
bande, agrandi, éclaircissement du glyphe de catégorie). En mouvement réduit, les fondus remplacent les déplacements.

**Les icônes.** Les glyphes de catégories sont des Phosphor en graisse bold (D101) : smiley, hand-waving, leaf,
fork-knife, soccer-ball, airplane, lightbulb, heart et flag manquent au jeu du dépôt et y entrent ; le recensement de
`test_icones` est tenu à jour.

## Les jetons

Une table `[emojis]` de `tokens.toml` porte la largeur de la bande, la taille des émojis de la bande, le nombre de récents
(16), l'agrandi (1,15), le délai d'abandon (10 000 ms) et la tenue de « Copié ». Tout le reste vient des jetons existants, tels quels : `glass.presquile`, `presquile.*`,
`galerie.hauteur`, `elevation.field.fill`, `borderSubtle`, `insetShadow`, `textPrimary`, `textSecondary`,
`textTertiary`, `accentStandalone`, ressorts `navigate`, `state`, `window` et `reveal`.

## Choix de Claude

- La demi-vie de 14 jours et le mécanisme d'usage du lanceur, déjà éprouvés, plutôt qu'un réglage propre au sélecteur.
- Seize récents : la largeur de la bande en montre environ quinze ; le seizième amorce le défilement.
- Tab pour les catégories, les flèches haut et bas n'ayant rien à faire sur une rangée unique.
- Le glyphe de la catégorie visible en `textPrimary`, les autres en `textTertiary`, sans trait : la maquette ajoutait un
  trait que la bible ne prévoit pas.
- Le rang du sélecteur dans l'arbitre, égal à celui de la galerie.
- Le filtre de version à la génération, plutôt qu'un test de la police à l'exécution ; un test compare les points de code
  générés à la couverture de Noto.

## Recette

Sur `caladan`, Nicolas valide à l'écran, de jour et de nuit :

1. SUPER + F12 ouvre la bande dans la presqu'île de l'écran sous le pointeur, puis la referme ; Échap et un clic hors de
   l'encoche referment aussi, et 10 s sans geste ; en plein écran, rien ne s'ouvre.
2. Taper « coeur » sans cliquer montre les cœurs ; « oeil » trouve « œil » ; vider le champ rend les récents.
3. Flèches, Tab et Entrée ; la souris et le clavier se partagent un seul curseur.
4. Un émoji copié se colle dans Firefox, kitty et Dolphin, et apparaît dans l'historique du presse-papiers.
5. Après quelques copies, les émojis choisis passent en tête des récents, y compris après un redémarrage de la coque.
6. La galerie et le sélecteur se remplacent l'un l'autre sans saut ; la presqu'île ne change pas de hauteur de surface.
7. Mouvement réduit : fondus seulement.

## Documentation à mettre à jour

Backlog (L2-72), notes de direction, carnet (raccourci, données, cibles `make`), journal des décisions, bible (le module
dans la section « Presqu'île »).

## Laissé au constructeur

- Le nom des cibles `make` et du fichier d'épinglage, dans l'esprit de ceux des curseurs.
- La forme exacte de la généralisation de l'ouvreuse.
- La tenue de « Copié », à essayer entre 600 et 1 000 ms.

## Historique des versions

| Version | Date | Changement |
| --- | --- | --- |
| 0.1 | 2026-12-21 | Première rédaction, après les maquettes v1 et v2 et le repérage technique |
| 0.2 | 2026-12-21 | Relecture du constructeur : touche relevée (`XF86Favorites`), délai de 10 s, muet en plein écran, arbitre et jeton d'agrandi précisés |
