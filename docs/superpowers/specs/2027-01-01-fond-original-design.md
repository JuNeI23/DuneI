# Fond d'écran original de DuneI (L4-23)

Validé par JuneI le 1er janvier 2027.

## Intention

Une machine neuve s'ouvre aujourd'hui sur un aplat. Le fond original donne une première impression de grandeur et
d'abstraction, volontairement neutre : chaque machine prend ensuite son ambiance propre avec son propre fond.

## Ce qui est décidé

- **L'image.** Une seule grande dune, crête arrondie en S ample, lumière rasante, gris sable. Pas de dunes voisines, pas
  d'arête pointue, pas de sol vide exposé.
- **Le haut de l'image est assombri**, pour que le texte blanc de la barre se lise sur toute la largeur.
- **Une seule image**, de jour comme de nuit.
- **Dans le dépôt** : `fonds/dune.jpg`, en 3840 × 2400, et `fonds/dune.py`, le script Blender qui la fabrique.
- **À l'installation** : l'image rejoint le dossier des fonds. Elle n'est affichée que si aucun fond n'a été choisi, et
  rien n'est jamais écrasé.
- **La teinte** de ce fond est celle du système par défaut : le premier démarrage ne propose aucun changement.

## Approches

- **Image livrée, calculée par Blender** : retenue.
- **Programme numpy** : essayé d'abord ; lumière et matière jugées d'un niveau amateur par JuneI.
- **Générateur d'images** : trop petit, et difficile à retoucher avec précision.
- **Calcul à l'installation** : imposerait Blender et une longue attente à chaque machine.
- **Simple fichier dans la galerie** : laisserait l'aplat au premier démarrage.

## Hors périmètre

Le fond actuel de `caladan`, une variante de jour, l'écran de connexion, les fonds des autres machines.

## Vérifications

Tests de `plan_fonds` (machine neuve, fond choisi, fichier présent, réglages présents, image absente, échec de
`dunei-fond`), taille et teinte de l'image livrée, installation sur un dossier personnel jetable, puis recette à l'écran.
