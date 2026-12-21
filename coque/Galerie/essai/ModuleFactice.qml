import QtQuick

// ModuleFactice — module d'essai au contrat d'un module ouvert par OuvreuseModule, sans rien d'autre.
// Rôle : tient la place d'un second module de la presqu'île (celui des émojis, par exemple) dans la coque d'essai de
// la galerie, pour éprouver le remplacement d'une ouvreuse par une autre sur la même presqu'île.
// Entrées : ecran, l'écran de la presqu'île (lu par personne).
// Sorties : signal fini(valeur), émis par finir() ; relances, nombre d'appels à relancer().
// Erreurs : aucune.
// Dépendances : QtQuick.
FocusScope {
    required property var ecran
    property int relances: 0
    signal fini(string valeur)

    implicitWidth: 320
    implicitHeight: 60

    // relancer — compte l'appel, que l'ouvreuse fait au passage de la presqu'île en phase « entree ».
    // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : relances.
    function relancer() { relances++ }

    // finir — émet fini, comme un module qui se clôt de lui-même. Entrée : valeur. Sortie : aucune.
    // Erreurs : aucune. Dépendances : aucune.
    function finir(valeur) { fini(valeur) }
}
