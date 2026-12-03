import QtQuick
import QtQuick.Effects
import QtQuick.Templates as T
import "../Theme"
import "zone.js" as Zone

// IconeTierce — icône d'une application tierce dans la barre système (L2-15).
// Rôle : montre l'image de l'application, intacte (ni recoloration, ni redessin, bible « Marques tierces »), et porte
// ses gestes : un clic gauche ou droit ouvre le menu de l'élément, ou l'active s'il n'en a pas ; la molette lui est
// transmise. La couleur d'état qui porte le survol des glyphes ne peut pas toucher une image : l'état passe par
// l'opacité (0,82 au repos, 1 au survol, à l'appui et menu ouvert, au ressort « state »). Menu ouvert, l'icône
// descend de Theme.motion.popover.icon_travel_px au ressort « overlay », comme les glyphes d'ElementBarre (sa descente
// et son seuil de repos sont repris tels quels ; le mouvement réduit supprime la descente). Une ombre légère (1 px
// vers le bas, flou de 1,5 px, noir à 45 %), posée par un MultiEffect sans aucune colorisation, détache l'image du fond.
// La boule n'est pas atténuée : seule l'image porte l'opacité d'état. Demande d'attention : la boule de la pastille de la cloche (Theme.cloche.boule, en bouleX, bouleY depuis le coin
// haut gauche de l'image), à l'encre de la barre (Theme.texteBureau), avec le mouvement de PastilleCloche : fondu et
// échelle au ressort « state », le mouvement réduit ne garde que le fondu. PastilleCloche n'est pas réutilisée : sa
// boule est à la couleur d'erreur et son API n'offre pas d'en changer sans la déformer ; seul son mouvement est repris.
// Entrées : item, le SystemTrayItem ; sourceRepli, la dernière image connue, gardée à l'image tant que l'élément est nul pendant un départ ; ouvert, vrai tant que le menu de l'élément est ouvert, écrit dans les deux
// sens comme pour les indicateurs de la barre ; partant, vrai quand l'élément s'en va (la présence retombe à 0).
// Sorties : presence, 0 à 1 au ressort « state » à l'arrivée (la rangée en tire sa largeur) ; pastille, l'Item de
// la boule d'attention ; clicked, secondaire (clic droit) et defiler(angle) pour les essais, qui ne peuvent pas
// simuler un geste sans fenêtre ; opacite, le ressort d'opacité, image, l'Image, ombre, le MultiEffect, cadre,
// l'Item de l'image, lus par les essais.
// Erreurs : sans élément (item nul), l'icône est invisible et ne répond à rien ; avant les jetons, les cotes sont
// nulles.
// Dépendances : Theme (icons, cloche, texteBureau, motion, mouvementReduit), Ressort, zone.js (clicOuvreMenu,
// attention), QtQuick.Effects (MultiEffect).
T.AbstractButton {
    id: icone

    property var item: null
    property bool ouvert: false
    property bool partant: false
    // Dernière image connue de l'élément, tenue par la rangée : un élément détruit en partant ne la fournit plus, et
    // l'image reste peinte le temps que la présence retombe.
    property string sourceRepli: ""
    // Vrai une fois l'icône créée : la présence part de 0 à la création pour paraître en fondu.
    property bool _arrivee: false
    // Angle de molette reçu et pas encore envoyé, en 120es de cran.
    property real _reste: 0

    readonly property real presence: apparition.value
    readonly property alias pastille: boule
    readonly property alias opacite: opaciteRessort
    readonly property alias image: image
    readonly property alias ombre: ombreImage
    readonly property alias cadre: cadreImage
    readonly property int taille: Theme.icons?.sizes.dense ?? 0

    signal secondaire()

    focusPolicy: Qt.NoFocus
    hoverEnabled: true
    visible: !!item || partant
    implicitWidth: taille
    implicitHeight: 24

    // Component.onCompleted — déclenche l'arrivée un tour de boucle plus tard : l'ordre d'achèvement des composants
    // n'est pas garanti (dans un délégué de Repeater, l'icône s'achève avant son ressort, qui prendrait alors la cible 1
    // pour sa position de départ et sauterait). Entrées, sortie : aucune. Erreurs : aucune. Dépendances : Qt.callLater.
    Component.onCompleted: Qt.callLater(() => _arrivee = true)

    // basculer — réaction à un clic, gauche ou droit : ouvre ou ferme le menu de l'élément, ou l'active s'il n'en a pas.
    // Entrées : aucune. Sortie : aucune. Erreurs : sans élément, ne fait rien. Dépendances : item, zone.js.
    function basculer() {
        if (!item) return
        Zone.clicOuvreMenu(item) ? ouvert = !ouvert : item.activate()
    }

    // defiler — transmet un cran de molette à l'élément.
    // Entrée : angle, l'angleDelta.y de la molette (120 par cran, positif vers le haut). Sortie : aucune.
    // Erreurs : sans élément, ne fait rien. Dépendances : item (scroll, delta entier). L'angle s'accumule dans
    // _reste : un pavé tactile ou une molette haute résolution n'envoient un cran qu'une fois 120 atteints, jamais 0.
    function defiler(angle) {
        if (!item) return
        _reste += angle
        const crans = Math.trunc(_reste / 120)
        if (crans === 0) return
        _reste -= crans * 120
        item.scroll(crans, false)
    }

    onClicked: basculer()
    onSecondaire: basculer()

    // Présence : 0 à la création, puis 1 ; retombe à 0 quand l'élément part.
    Ressort { id: apparition; transition: "state"; nature: "fondu"; cible: icone._arrivee && !icone.partant ? 1 : 0 }

    // Opacité d'état, au ressort « state » : 0,82 au repos, 1 au survol, à l'appui et menu ouvert.
    Ressort {
        id: opaciteRessort
        transition: "state"
        nature: "fondu"
        cible: icone.hovered || icone.down || icone.ouvert ? 1 : 0.82
    }

    // Descente de l'icône, au ressort « overlay », comme celle d'ElementBarre (même seuil de repos, jamais en
    // mouvement réduit).
    Ressort {
        id: abaisse
        transition: "overlay"
        seuil: Theme.motion?.popover.rest_threshold_px ?? 0
        cible: icone.ouvert && !Theme.mouvementReduit ? Theme.motion?.popover.icon_travel_px ?? 0 : 0
    }

    TapHandler {
        acceptedButtons: Qt.RightButton
        onTapped: icone.secondaire()
    }

    WheelHandler {
        acceptedDevices: PointerDevice.Mouse | PointerDevice.TouchPad
        onWheel: event => icone.defiler(event.angleDelta.y)
    }

    contentItem: Item {
        transform: Translate { y: abaisse.value }
        opacity: apparition.value

        Item {
            id: cadreImage
            anchors.verticalCenter: parent.verticalCenter
            width: icone.taille
            height: icone.taille

            Image {
                id: image
                anchors.fill: parent
                visible: false
                source: icone.item ? icone.item.icon : icone.sourceRepli
                sourceSize: Qt.size(icone.taille * Math.ceil(Screen.devicePixelRatio),
                                    icone.taille * Math.ceil(Screen.devicePixelRatio))
                fillMode: Image.PreserveAspectFit
            }

            // Ombre seule : aucune colorisation, l'image reste telle que l'application l'a dessinée.
            MultiEffect {
                id: ombreImage
                opacity: opaciteRessort.value
                anchors.fill: image
                source: image
                shadowEnabled: true
                shadowColor: Qt.rgba(0, 0, 0, 0.45)
                shadowVerticalOffset: 1
                shadowHorizontalOffset: 0
                shadowBlur: 1.5 / blurMax
            }

            // Boule d'attention : fondu et échelle au ressort « state », comme celle de la cloche.
            Item {
                id: boule
                readonly property bool active: !!icone.item && Zone.attention(icone.item)
                readonly property alias boule: pastille
                Ressort { id: fondu; transition: "state"; nature: "fondu"; cible: boule.active ? 1 : 0 }
                Ressort { id: echelle; transition: "state"; cible: fondu.cible }

                Rectangle {
                    id: pastille
                    x: Theme.cloche?.bouleX ?? 0
                    y: Theme.cloche?.bouleY ?? 0
                    width: Theme.cloche?.boule ?? 0
                    height: width
                    radius: width / 2
                    color: Theme.texteBureau
                    visible: opacity > 0
                    opacity: fondu.value
                    scale: 0.5 + 0.5 * echelle.value
                }
            }
        }
    }
}
