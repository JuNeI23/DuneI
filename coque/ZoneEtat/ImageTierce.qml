import QtQuick
import QtQuick.Effects
import "../Theme"

// ImageTierce — image d'une application tierce, intacte, et son ombre légère (L2-15).
// Rôle : peint l'image telle que l'application l'a dessinée (ni recoloration, ni redessin : bible, « Marques
// tierces »), à la taille demandée et nette à l'échelle de l'écran, et la détache du fond par l'ombre des jetons
// Theme.tierce (noir à 45 %, 1 px vers le bas, flou de 1,5 px), posée par un MultiEffect sans aucune colorisation.
// Sert à l'icône de la barre (IconeTierce) et à l'en-tête du menu (MenuZone).
// Entrées : source, adresse de l'image (image://icon/… ou image://qspixmap/…) ; taille, côté en pixels logiques.
// Sorties : image, l'Image (invisible : seul l'effet la peint) ; ombre, le MultiEffect, lus par les essais.
// Erreurs : aucune ; une source vide ne peint rien ; avant les jetons, l'ombre est transparente et sans décalage.
// Dépendances : QtQuick.Effects (MultiEffect), Theme (tierce).
Item {
    id: racine

    property string source
    property real taille: 0
    readonly property alias image: image
    readonly property alias ombre: ombre

    implicitWidth: taille
    implicitHeight: taille

    Image {
        id: image
        anchors.fill: parent
        visible: false
        source: racine.source
        sourceSize: Qt.size(racine.taille * Math.ceil(Screen.devicePixelRatio),
                            racine.taille * Math.ceil(Screen.devicePixelRatio))
        fillMode: Image.PreserveAspectFit
    }

    // Ombre seule : aucune colorisation, l'image reste telle que l'application l'a dessinée.
    MultiEffect {
        id: ombre
        anchors.fill: image
        source: image
        shadowEnabled: true
        shadowColor: Theme.tierce?.ombre ?? "transparent"
        shadowVerticalOffset: Theme.tierce?.ombreY ?? 0
        shadowHorizontalOffset: 0
        shadowBlur: (Theme.tierce?.ombreFlou ?? 0) / blurMax
    }
}
