import QtQuick
import "../Theme"
import "../Composants"

// CroixEcart — petite croix qui écarte une notification, sur une ligne du panneau et sur une carte de la pile (L2-70).
// Rôle : prend en fondu la place de l'heure quand le parent est survolé ; grise, puis à l'accent autonome quand le
// pointeur est sur elle (D333), au ressort des états. Elle saisit son clic dès l'appui : il n'atteint pas le parent,
// qui ouvrirait la notification. Transparente, elle est invisible et ne prend aucun clic. Placée par le parent.
// Entrées : presence, de 0 à 1 : son opacité. Sorties : survolee, vrai sous le pointeur ; signal ecartee(), au clic.
// Erreurs : aucune ; sans jetons chargés, elle est de taille nulle.
// Dépendances : Theme (icons, space, color, ColorSpring), Composants (Icone).
Icone {
    id: croix

    property real presence: 0
    readonly property bool survolee: survol.hovered
    signal ecartee()

    visible: opacity > 0
    opacity: presence
    taille: Theme.icons?.sizes.dense ?? 0
    nom: "edit-clear"
    couleur: encre.value

    ColorSpring {
        id: encre
        target: (croix.survolee ? Theme.color?.accentStandalone : Theme.color?.textSecondary) ?? "transparent"
    }
    // La zone sensible déborde la croix d'un échelon d'espace : le glyphe seul est une cible trop petite.
    readonly property real debord: Theme.space?.scale[0] ?? 0
    HoverHandler { id: survol; margin: croix.debord }
    TapHandler { margin: croix.debord; gesturePolicy: TapHandler.ReleaseWithinBounds; onTapped: croix.ecartee() }
}
