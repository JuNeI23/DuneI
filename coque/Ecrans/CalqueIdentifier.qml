import QtQuick
import Quickshell
import Quickshell.Wayland
import "../Theme"
import "../Composants"

// CalqueIdentifier — numéro d'un écran, en grand au centre de cet écran (L2-102), créé par FenetreIdentifier.
// Rôle : PanelWindow centrée, sur la couche Overlay, sans zone réservée, dont la carte porte le numéro de la vignette de
// l'écran sur le plan. Elle paraît et s'efface au ressort « overlay », en fondu, en grandissant de 96 % à 100 % ; les clics
// et les touches la traversent.
// Entrées : modelData, l'écran (Quickshell.screens, par Variants).
// Sorties : aucune. Erreurs : aucune ; un écran sans numéro ne montre rien.
// Dépendances : quickshell ≥ 0.3 (PanelWindow, Region, WlrLayershell), EtatEcrans (numeros, identifie), Theme (ecrans,
// space, radius, typo, color, Ressort), Surface, OmbreElevation.
PanelWindow {
    id: fenetre

    required property var modelData
    readonly property var numero: EtatEcrans.numeros[modelData?.name ?? ""]
    // Place laissée à l'ombre autour de la carte.
    readonly property real marge: Theme.space?.scale[5] ?? 0

    screen: modelData
    implicitWidth: (Theme.ecrans?.numeroCarte ?? 0) + 2 * marge
    implicitHeight: implicitWidth
    exclusionMode: ExclusionMode.Ignore
    color: "transparent"
    mask: Region {}
    WlrLayershell.layer: WlrLayer.Overlay
    WlrLayershell.namespace: "dunei-identifier"
    WlrLayershell.keyboardFocus: WlrKeyboardFocus.None

    Ressort {
        id: presence
        transition: "overlay"
        nature: "fondu"
        cible: EtatEcrans.identifie ? 1 : 0
        Component.onCompleted: reprendre(0, 0)
    }

    Item {
        anchors { fill: parent; margins: fenetre.marge }
        visible: fenetre.numero !== undefined
        opacity: presence.value
        scale: 0.96 + 0.04 * presence.value

        OmbreElevation { cible: carte; niveau: "e3" }
        Surface {
            id: carte
            anchors.fill: parent
            role: "surfaceRaised"
            radius: Theme.radius?.panel ?? 0

            Text {
                anchors.centerIn: parent
                text: fenetre.numero ?? ""
                color: Theme.color?.textPrimary ?? "transparent"
                font: Qt.font({ family: Theme.typo?.interface ?? Qt.application.font.family,
                                pixelSize: Theme.ecrans?.numero ?? 1, weight: Theme.typo?.weightMedium ?? Font.Normal })
            }
        }
    }
}
