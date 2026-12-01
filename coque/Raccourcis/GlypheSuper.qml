import QtQuick
import "../Theme"

// GlypheSuper — le logo de la touche Super : quatre carrés pleins égaux, séparés d'un jour d'un pixel.
// Rôle : remplace le mot « Super » dans un capuchon ; dessiné à la main, car le « windows-logo » de Phosphor est
// l'ancien drapeau en perspective, et non le logo moderne à quatre carrés.
// Entrées : aucune ; la taille vient de Theme.tokens.raccourcis.glyphe, la couleur de color.textEmphasis.
// Sorties : un Item carré de côté « glyphe ».
// Erreurs : aucune ; avant le chargement des tokens, la taille est nulle et la couleur transparente.
// Dépendances : Theme (tokens.raccourcis, color).
Item {
    id: glyphe

    readonly property real cote: Theme.tokens?.raccourcis?.glyphe ?? 0
    // Côté d'un carré : le glyphe moins le jour central de 1 px, partagé entre deux carrés.
    readonly property real carre: (cote - 1) / 2

    implicitWidth: cote
    implicitHeight: cote

    Repeater {
        model: 4

        Rectangle {
            required property int index

            x: index % 2 === 0 ? 0 : glyphe.carre + 1
            y: index < 2 ? 0 : glyphe.carre + 1
            width: glyphe.carre
            height: glyphe.carre
            color: Theme.color?.textEmphasis ?? "transparent"
        }
    }
}
