# Couleurs du fond d'écran : accent, intensité et gris choisis à la main (L4-11)

29 décembre 2026. Version 0.1, à relire par JuneI. Maquette validée : `.superpowers/preview/parametres/accent-v2.html`.

## Intention

Certains accents extraits d'un fond ne plaisent pas à JuneI, et rien ne permet de les corriger sans terminal. Il veut choisir l'accent dans la page
« Apparence », parmi toutes les teintes, et jouer sur le reste de l'ambiance. Tout ce qu'il règle appartient au fond d'écran affiché : revenir sur un
fond rend sa configuration entière, et la page doit le faire comprendre par sa seule disposition.

## Objectifs

- Trois réglages par fond : l'accent (72 teintes), l'intensité (Sourde, Douce, Vive) et la teinte des gris de la nuit thématisée.
- Les 22 teintes interdites par D263 deviennent permises, sans changer une couleur du thème en service.
- La lisibilité est garantie pour toutes les combinaisons, par un contrôle à la construction et non par un calcul sur la machine.

## Hors du périmètre

- Choisir chaque couleur librement (fonds, textes) : écarté avec JuneI, car rien n'y garantirait plus la lisibilité ni l'unité.
- Teinter les gris du jour ou de la nuit neutre : ils restent neutres par définition.
- Plusieurs configurations nommées pour un même fond.
- **Ce qui serait un échec** : une page qui se lit comme un sélecteur de couleurs technique, ou un réglage dont on ne sait pas à quoi il s'applique.

## Voies examinées

**Forme du choix.** Une rangée de pastilles (choisie : un clic, toujours propre) ; une réglette de teinte (précise, mais il faut chercher sa couleur) ;
les deux. La grille des 72 teintes, dépliée par le chevron, couvre le besoin de précision sans réglette.

**Étendue du réglage.** Changer seulement les pastilles ; régler aussi l'intensité et les gris (choisie par JuneI) ; choisir chaque couleur (écartée).

**Place dans la page.** L'accent dans sa propre carte, ou les gris sous « Nuit thématisée », ont été écartés : JuneI veut que l'accent et les gris se
lisent comme appartenant au fond. Les trois réglages sont donc dans la carte « Fond d'écran », sous l'image.

## Ce que JuneI voit

La page garde sa carte d'en-tête et trois sections :

1. **Thème**, ce qui vaut partout : les vignettes Jour et Nuit, et l'interrupteur « Nuit thématisée ». Rien n'y change.
2. **Fond d'écran**, ce qui appartient à l'image : l'aperçu, le nom, la taille et « Choisir… », puis trois rangées.
   - **Accent** : la pastille du fond (glyphe d'image), un trait, dix couleurs (20, 50, 80, 120, 155, 195, 235, 270, 305 et 345°), puis le chevron.
   - **Intensité** : contrôle segmenté Sourde, Douce, Vive.
   - **Gris de la nuit** : la pastille « = », qui suit l'accent, un trait, les dix mêmes teintes en version sourde, puis le chevron. La rangée se replie
     quand la nuit thématisée est coupée ; sa valeur est gardée. De jour, elle reste réglable et se voit dans la vignette Nuit.
3. **Mouvement**, inchangée.

Le chevron déplie sous la rangée une grille de 72 teintes, en trois lignes de 24. Quand la teinte choisie n'est pas parmi les dix, le chevron prend sa
couleur et l'anneau de sélection. L'anneau suit la règle des vignettes : neutre pour la pastille choisie, à l'accent sous le curseur. Le dépliement, l'anneau et
les couleurs s'animent par les ressorts existants. Au clavier, chaque rangée et chaque grille est un arrêt de tabulation que les flèches parcourent.

Un clic marque aussitôt la pastille ; le bureau suit en une demi-seconde environ. Un fond nouveau propose toujours son accent dans la presqu'île : « Adopter »
le prend en intensité Vive, avec des gris qui le suivent ; « Garder » conserve les trois réglages en vigueur.

## Lisibilité

Mesures du 29 décembre 2026 : les 22 teintes interdites manquent leur plancher de 0,7 point Lc au plus. Ces planchers avaient été mesurés sur
quatre teintes, puis arrondis. Sur les accents et les gris pris tous les 10°, à cinq intensités de 0,4 à 1,07, et à la chroma neutre actuelle (0,014),
aucun écart ne dépasse 1,3 point, à une exception de 0,1 point pour une intensité de 1,07, qui n'est pas retenue.

- Planchers visés, à confirmer par la mesure complète : `on-accent-muted` 78 (40 le jour), `knob-accent` 71, `text-emphasis` 97, `knob-off` 97.
- `make check` parcourt toutes les combinaisons permises (72 accents, 72 gris, trois intensités, chaque thème) et échoue à la première faute. Le calcul ne
  mesure qu'une fois chaque paire de couleurs, pour rester court.
- Toute teinte multiple de 5 étant alors permise, la liste des teintes permises et son cache (`teintes-permises.json`, D269) disparaissent. D263 et D269 sont révisées.

## Construction

- **Jetons.** Une table `[intensites]` donne le facteur de chroma d'accent : sourde 0,45, douce 0,72, vive 1,0. Elle remplace `chroma_scale`, que rien
  ne réglait. L'intensité n'agit que sur l'accent : les gris, les couleurs catégorielles et les sémantiques n'en dépendent pas.
- **Modèle.** `model.resolve` reçoit une configuration (teinte, intensité, gris) au lieu d'une teinte seule. Les gris prennent leur propre teinte.
- **`theme.json`.** Deux clés facultatives s'ajoutent à `teinte` : `intensite` (absente : « vive ») et `gris` (absente : suit l'accent). Les fichiers
  existants restent valables.
- **`dunei-theme`.** Nouvelles formes `intensite <nom>`, `gris <degrés|accent>` et `configuration <teinte> <intensité> <gris>`, cette dernière en une seule
  écriture, pour « Adopter ». Les autres formes recopient les clés qu'elles ne changent pas.
- **Service `dunei-theme-appliquer`.** `teintes.json` range les trois réglages sous l'empreinte de l'image, ainsi que la teinte extraite, pour la pastille
  du fond. Les six entrées actuelles sont lues telles quelles ; la teinte extraite y est ajoutée quand leur fond revient. `decider` compare des
  configurations et non plus des teintes.
- **Coque.** Elle ne calcule aucune couleur : le service écrit dans `coque-tokens.json` le nuancier des 72 accents (par moment et par intensité) et des 72
  gris. La teinte extraite du fond courant passe par `applique.json`. Si elle manque (image illisible), la pastille du fond n'est pas affichée.
- **Composants.** `Nuancier.qml`, la rangée de pastilles et sa grille, sert à l'accent et aux gris. `EtatApparence` porte les trois réglages.

## KWrite

KWrite choisit son thème de coloration parmi ceux lus à son démarrage (D437). Poser d'avance toutes les combinaisons est exclu : il y en aurait des
dizaines de milliers. `make install` pose les 72 teintes en réglage par défaut (216 thèmes au lieu de 150), et le service ajoute un thème pour chaque
configuration particulière retenue par un fond, puis retire ceux qui ne servent plus.

**Limite acceptée, à valider par JuneI :** une fenêtre de KWrite déjà ouverte pendant qu'on crée une configuration nouvelle garde un fond gris jusqu'à
sa réouverture. Changer de fond entre des configurations déjà connues ne pose pas ce problème.

## Erreurs

- Valeur inconnue dans `theme.json` : rien n'est appliqué et le journal la nomme, comme aujourd'hui pour une teinte interdite.
- Commande refusée : la pastille revient à la valeur réelle, comme les interrupteurs de la page.

## Essais

- Python : modèle à trois variables, mémoire par fond (aller et retour, adoption, refus, anciennes entrées), sorties, planchers sur toutes les combinaisons.
- `dunei-theme` : les nouvelles formes, les refus, la conservation des autres clés.
- Coque : la page, le nuancier, le clavier, le repli des gris, une teinte hors des dix.
- Écran : captures de la page réelle, nuit thématisée, nuit et jour, comparées à la maquette avant la recette.

## Documents à réviser

Notes de direction (parti pris n° 2 : un thème est une fonction à trois variables, teinte, intensité et teinte des gris) ; bible, chapitre 2 et
panneau de thème ; journal (révision de D263 et D269) ; backlog (L4-11, et L4-08 pour la part réalisée) ; carnet (thèmes de KWrite).

## Laissé au constructeur

Les noms internes, le format exact du nuancier, les cotes des pastilles (en jetons, d'après la maquette) et le découpage des essais.
