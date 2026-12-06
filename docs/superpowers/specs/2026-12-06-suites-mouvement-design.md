# L2-59 — Suites du mouvement : fiche de conception

Version 1.0 · 6 décembre 2026 · branche `feat/suites-mouvement`

## 1. Intention

L2-59 solde les remarques laissées par la relecture finale de L2-06 le 4 novembre 2026. Ses onze points ont été
vérifiés le 6 décembre 2026 contre le code tel qu'il est après L2-58 : neuf restent vrais, et deux sont clos sans code.
Nicolas a validé ce périmètre le même jour, ainsi que la correction, au passage, des droits du fichier écrit par
`dunei-theme`, qui ont le même défaut que ceux de `mouvement.json`.

L'enjeu visible est modeste mais réel : trois sauts d'opacité ou de place, dans les deux cadres qui portent toutes
les surfaces de la coque (`CadrePopovers` pour les popovers de la barre, `Overlay` pour les infobulles, les listes
déroulantes et les menus ouverts au point de clic) et dans les listes des popovers Réseau et Bluetooth. Le reste
consolide la lecture de la préférence de mouvement par Hyprland et la valeur des tests.

## 2. Objectifs

1. **Disque retenu continu à une réouverture pendant la fermeture.** Scénario : un passage d'un popover A à un
   popover B, une fermeture avant que le contenu de B soit plein, puis une réouverture pendant cette fermeture. Le
   disque de la bascule de A, retenu plein jusqu'à être recouvert, ne doit pas tomber d'un coup à l'opacité du fondu
   de son contenu : il reste retenu tant qu'il se voit encore, et remonte avec le cadre.
2. **Mouvement réduit figé au début de la sortie.** Si la préférence change pendant la fermeture d'un popover, d'une
   infobulle, d'une liste déroulante ou d'un menu ouvert au point de clic, cette fermeture se termine dans le mode où
   elle a commencé. Aujourd'hui, le passage de réduit à normal pendant le fondu de sortie remet l'opacité à 1 d'un
   coup ; le passage inverse, de normal à réduit pendant le repli, rend au cadre sa forme ouverte pendant un instant
   (la condition qui tient le cadre ouvert lit la préférence en direct).
3. **Lignes qui sortent en fondu, en mouvement réduit.** Dans les popovers Réseau et Bluetooth, une ligne qui sort
   garde sa place pendant son fondu, puis la rend d'un coup ; il en va de même pour l'en-tête « Mes appareils » du
   popover Bluetooth. Aujourd'hui, la place est rendue dès le début de la sortie, et la ligne, rognée à une hauteur
   nulle, ne se voit pas fondre. L'entrée reste telle quelle : la place se prend d'un coup, puis la ligne apparaît en
   fondu.
4. **Droits des fichiers de préférence.** `mouvement.json` (écrit par `dunei-mouvement`) et le fichier écrit par
   `dunei-theme` passent de 0600, hérité de `mktemp`, à 0644, comme tout fichier de configuration du dossier.
5. **Lecture de `mouvement.json` par Hyprland.** Le motif Lua de `modules.motion` n'accepte aujourd'hui qu'un objet
   à la seule clé `reduit`. Il accepte désormais d'autres clés, avant ou après, et refuse toujours un fichier qui
   n'est pas un objet complet (tronqué, vide, ou d'un autre type), pour que Hyprland et la coque lisent la même
   préférence dans tous les cas réalistes.
6. **Tests.**
   - Une valeur strictement négative de `passage_content_at` est refusée par la vérification de `motion.toml`.
   - `forme.js` : un cadre plus large que l'écran, et une opacité du nouveau contenu à 0 pour `opaciteDisque`.
   - Les deux tests `test_recharge_rend_le_balayage` (`test_reseau.py`) et `test_recharge_rend_la_recherche`
     (`test_bluetooth.py`) sont supprimés : leur parcours est déjà inclus dans `test_recherche_suit_ouverture` et
     `test_recherche_a_la_demande`.
   - Le test du sens forcé (`test_coque_theme.py`) ne dépend plus des valeurs de `motion.toml`.
   - Le défilement de la liste « Autres appareils » (`flickProches`) et sa remise en haut à la réinitialisation
     sont testés.

## 3. Non-objectifs, clos sans code

- **Largeur et position du cadre figées à l'affichage.** `largeurOuverte` n'est lue qu'à `montrer()` ; aucun effet
  aujourd'hui, puisque tous les contenus de popover ont une largeur fixe (`70 × space.scale[0]`), son et énergie
  compris. La limite est inscrite au journal : un futur contenu à largeur variable devra relire sa largeur.
- **Image isolée de 87 ms.** Jamais reproduite, et le dépôt n'a aucun outil de mesure de cadence. Elle ne vaudra une
  recherche que si une saccade se revoit à l'écran.
- **Ressort de déplacement qui se pose quand la préférence devient réduite.** C'est la règle de `Ressort` (bible
  ch. 6) : passer en mouvement réduit pendant le repli d'un cadre le pose aussitôt sur sa forme fermée. L'objectif 2
  n'y touche pas ; il évite seulement le retour à la forme ouverte et l'opacité qui saute.

## 4. Contraintes

- Le verre n'est jamais estompé en mouvement normal (D111) ; en mouvement réduit, tout le cadre s'efface au fondu
  court (D115).
- Une fenêtre de calque ne change jamais de taille pendant un mouvement (D132).
- Aucune valeur de mouvement n'est écrite en dur : tout vient de `motion.json`, généré depuis `motion.toml`.

## 5. Approches

Une seule voie sensée pour chaque point ; les autres sont écartées :

- **Objectif 2.** Faire suivre l'opacité à `presence` dans les deux modes estomperait le verre en mouvement normal,
  contre D111. Reste à figer le mode à la sortie.
- **Objectif 3.** Faire rétrécir la ligne pendant son fondu serait un mouvement, refusé en mode réduit. Reste à
  garder la place jusqu'à la fin du fondu.
- **Objectif 5.** Hyprland n'offre pas d'analyseur JSON à sa configuration Lua ; un analyseur écrit à la main serait
  disproportionné pour une clé. Reste un motif plus tolérant.

## 6. Conception

- **`MouvementFige`** (nouveau, module `Theme`) : objet sans rendu qui expose `reduit`. Tant que `actif` est vrai
  (la surface est ouverte), `reduit` suit `Theme.mouvementReduit` ; quand `actif` passe à faux, la valeur du moment
  est retenue jusqu'à la réouverture. `CadrePopovers` (actif : un popover affiché) et la fenêtre surgissante de
  `Overlay` (actif : l'overlay ouvert) lisent `reduit` à la place de `Theme.mouvementReduit` pour l'opacité du cadre,
  la forme tenue pendant le fondu et la fin de la sortie. Choix de Claude : un composant plutôt que trois lignes
  copiées dans deux fichiers, pour que la règle n'existe qu'une fois.
- **`Ressort.place()`** (nouvelle fonction) : part de place tenue par un élément qui paraît et s'efface au fondu de
  ce ressort. En mouvement normal, la valeur du fondu ; en mouvement réduit, 1 tant que le fondu est visé ou encore
  visible, sinon 0. Les trois liaisons `place` des popovers Réseau et Bluetooth l'appellent. Choix de Claude : une
  fonction et non une propriété, pour ne rien calculer sur les autres ressorts de la coque.
- **`CadrePopovers.montrer()`** : quand aucun popover n'est affiché (fermeture en cours) mais qu'un disque est encore
  retenu, ce disque reste retenu, sauf si le nouveau contenu n'a pas de bascule ronde (`disque` faux), comme pour un
  passage ordinaire.
- **`dunei-mouvement`, `dunei-theme`** : `chmod 644` sur le temporaire avant le `mv`.
- **`modules.motion`** : le fichier doit être un objet entier (`^%s*{.*}%s*$`), et la clé `reduit` y est cherchée
  précédée d'une accolade ou d'une virgule et suivie d'une virgule ou d'une accolade.

## 7. Recette à l'écran

En jour, par Nicolas :

1. Un popover de la barre et une infobulle, en mouvement normal puis réduit : ouverture et fermeture inchangées.
2. En mouvement réduit, un balayage Wi-Fi et une recherche Bluetooth : une ligne qui disparaît fond avant que sa
   place se libère.
3. Le scénario du disque (passage, fermeture, réouverture rapides), si le geste se laisse faire à la main ; sinon,
   couvert par le test seul, noté comme tel.

## Historique des versions

| Version | Date | Changement |
|---|---|---|
| 1.0 | 2026-12-06 | Fiche courte de L2-59, validée par Nicolas le jour même. |
