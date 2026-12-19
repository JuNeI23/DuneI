import QtQuick
import QtQuick.Shapes
import "../Theme"

// AnneauDecompte — anneau d'accent qui se vide pendant l'essai d'un réglage d'écran (L2-102).
// Rôle : dans le dialogue « Garder ce réglage ? », montre le temps restant avant le retour à l'ancien réglage : un rail au
// fond enfoncé et, par-dessus, un arc à l'accent autonome, plein au départ, qui se vide d'un mouvement continu dans la durée
// de l'essai. Un nouveau réglage pendant l'essai le remplit de nouveau. Le temps restant se lit aussi en toutes lettres dans
// le dialogue. Mouvement réduit : l'arc suit les secondes, sans mouvement continu.
// Entrées : actif, vrai pendant l'essai ; duree et restant, en secondes.
// Sorties : part, la part de l'anneau encore pleine, de 1 à 0, lue par les essais.
// Erreurs : aucune ; avant le chargement des tokens, l'anneau est de taille nulle.
// Dépendances : Theme (ecrans.minuteur, ecrans.minuteurTrait, color.controlOff, elevation.field, color.accentStandalone,
// mouvementReduit), QtQuick.Shapes.
Item {
    id: anneau

    property bool actif: false
    property int duree: 1
    property int restant: 0
    property real ecoule: 0
    readonly property real part: Theme.mouvementReduit ? restant / duree : 1 - ecoule
    readonly property real trait: Theme.ecrans?.minuteurTrait ?? 0

    implicitWidth: Theme.ecrans?.minuteur ?? 0
    implicitHeight: implicitWidth

    onActifChanged: actif ? vidage.restart() : vidage.stop()
    onRestantChanged: if (actif && restant === duree) vidage.restart()

    NumberAnimation { id: vidage; target: anneau; property: "ecoule"; from: 0; to: 1; duration: anneau.duree * 1000 }

    Shape {
        anchors.fill: parent
        preferredRendererType: Shape.CurveRenderer

        ShapePath {
            fillColor: "transparent"
            strokeWidth: anneau.trait
            strokeColor: (Theme.controls?.offTrack ? Theme.color?.controlOff : Theme.elevation?.field?.fill) ?? "transparent"
            PathAngleArc {
                centerX: anneau.width / 2; centerY: anneau.height / 2
                radiusX: (anneau.width - anneau.trait) / 2; radiusY: radiusX
                sweepAngle: 360
            }
        }
        ShapePath {
            fillColor: "transparent"
            strokeWidth: anneau.trait
            strokeColor: Theme.color?.accentStandalone ?? "transparent"
            PathAngleArc {
                centerX: anneau.width / 2; centerY: anneau.height / 2
                radiusX: (anneau.width - anneau.trait) / 2; radiusY: radiusX
                startAngle: -90
                sweepAngle: 360 * anneau.part
            }
        }
    }
}
