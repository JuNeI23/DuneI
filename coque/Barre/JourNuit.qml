import QtQuick
import "../Theme"
import "../Vague"
import "icones.js" as Icones

// JourNuit — interrupteur jour/nuit, seul élément cliquable de la barre.
// Rôle : l'icône suit Theme.moment ; un clic demande la transition en vague (L2-86), qui fige l'écran puis lance
// « dunei-theme bascule ». À chaque gel, l'élément donne à EtatVague le centre et le côté de son glyphe sur son
// écran, relevés à cet instant (la rangée peut s'être déplacée depuis) : l'onde en part, et ce carré reste cliquable
// pendant la vague pour l'interrompre. L'élément est nommé
// « jourNuit » pour que la fenêtre de la barre le désigne dans son masque de saisie.
// Entrées : ecran, le nom de l'écran de la barre. Sorties : clicked. Erreurs : aucune ; voir EtatVague.
// Dépendances : ElementBarre, Theme (moment), EtatVague, icones.js.
ElementBarre {
    id: jourNuit

    property string ecran: ""

    cliquable: true
    icone: Icones.iconeMoment(Theme.moment)
    onClicked: EtatVague.demander("bascule")

    // poser — retient le centre du glyphe, en coordonnées de la fenêtre de la barre, ancrée en haut à gauche de son
    // écran, donc en pixels logiques de l'écran. Entrées : aucune. Sortie : aucune. Erreurs : aucune ; sans écran
    // connu, rien n'est posé. Dépendances : cadreIcone, EtatVague.poserOrigine.
    function poser() {
        if (!ecran || !cadreIcone) return
        const c = cadreIcone.mapToItem(null, cadreIcone.width / 2, cadreIcone.height / 2)
        EtatVague.poserOrigine(ecran, c.x, c.y, Math.max(width, height))
    }

    Connections {
        target: EtatVague
        // onGelsChanged — une vague commence : relever le glyphe. Entrées : aucune. Sortie : aucune. Erreurs : aucune.
        // Dépendances : jourNuit.poser.
        function onGelsChanged() { jourNuit.poser() }
    }
}
