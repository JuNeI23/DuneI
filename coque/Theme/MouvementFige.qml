import QtQuick

// MouvementFige — mode de mouvement d'une surface, figé dès qu'elle se ferme (L2-59).
// Rôle : une surface qui s'ouvre puis se ferme doit finir sa sortie dans le mode où elle a commencé ; si la préférence
// de mouvement réduit change pendant la sortie, celle-ci ne saute pas d'un mode à l'autre. Tant que la surface est
// ouverte (`actif` vrai), `reduit` suit Theme.mouvementReduit en direct ; au passage de `actif` à faux, la valeur du
// moment est retenue jusqu'à la prochaine ouverture. Avant toute ouverture, la valeur retenue suit Theme.mouvementReduit,
// et cette liaison initiale se rompt à la première sortie.
// Entrées : actif, vrai tant que la surface est ouverte.
// Sorties : reduit, le mode de mouvement à appliquer à cette surface (vrai pour le mouvement réduit).
// Erreurs : aucune.
// Dépendances : Theme (singleton du module).
QtObject {
    id: fige

    property bool actif: false
    readonly property bool reduit: actif ? Theme.mouvementReduit : _retenu
    // Valeur retenue à la fermeture ; liée à la préférence jusqu'à la première sortie, puis affectée une fois pour toutes.
    property bool _retenu: Theme.mouvementReduit

    onActifChanged: if (!actif) _retenu = Theme.mouvementReduit
}
