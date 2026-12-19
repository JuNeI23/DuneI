import QtQuick
import Quickshell
import Quickshell.Widgets
import "../Theme"
import "../Theme/fichiers.js" as Fichiers

// ImageFond — fond d'écran réduit, recadré au centre et arrondi (page Apparence, L2-52).
// Rôle : montre Theme.imageBureau comme le bureau la montre (PreserveAspectCrop, rotation EXIF), décodée de façon
// asynchrone à une taille fixe (apparence.decodage), que les aperçus voisins partagent et qu'une fenêtre redimensionnée ne
// change pas ; quand le fond change, la nouvelle image paraît en fondu sur l'ancienne. Sans image,
// ou si elle est illisible, la couleur du fond reste seule.
// Entrées : les éléments posés par-dessus, déclarés comme enfants, sont découpés avec elle.
// Sorties : lisible, vrai si une image est montrée ; statut, l'état de décodage (Image.status), lu par les essais.
// Erreurs : aucune ; une image illisible laisse lisible à faux.
// Dépendances : Quickshell (QsWindow), Quickshell.Widgets (ClippingRectangle), Theme (apparence, imageBureau, fondBureau, radius,
// color, hairline), Ressort, fichiers.js.
Item {
    id: apercu

    default property alias dessus: dessus.data
    readonly property int statut: nouvelle.status
    readonly property bool lisible: Theme.imageBureau !== "" && nouvelle.status !== Image.Error
    readonly property real dpr: QsWindow.window?.devicePixelRatio ?? 1
    readonly property real decodage: Math.round((Theme.apparence?.decodage ?? 0) * dpr)
    readonly property string adresse: Theme.imageBureau ? Fichiers.url(Theme.imageBureau) : ""

    // L'image en place devient l'ancienne, sous la nouvelle, dont le fondu repart de zéro.
    onAdresseChanged: {
        ancienne.source = nouvelle.source
        nouvelle.source = adresse
        fondu.reprendre(0, 0)
    }
    Component.onCompleted: {
        nouvelle.source = adresse
        ancienne.source = ""
    }

    ClippingRectangle {
        anchors.fill: parent
        radius: Theme.radius?.control ?? 0
        color: Theme.fondBureau

        component Fond: Image {
            anchors.fill: parent
            fillMode: Image.PreserveAspectCrop
            autoTransform: true
            asynchronous: true
            sourceSize: Qt.size(apercu.decodage, Math.round(apercu.decodage * 9 / 16))
        }
        Fond { id: ancienne; visible: fondu.value < 1 }
        Fond { id: nouvelle; opacity: fondu.value }
        Ressort {
            id: fondu
            transition: "reveal"
            nature: "fondu"
            cible: nouvelle.status === Image.Ready ? 1 : 0
        }
        Item { id: dessus; anchors.fill: parent }
    }

    // Liseré tracé à part : la bordure du rectangle de découpe n'accepte que des pixels logiques entiers.
    Rectangle {
        anchors.fill: parent
        radius: Theme.radius?.control ?? 0
        color: "transparent"
        border.color: Theme.color?.borderDefault ?? "transparent"
        border.width: Theme.hairline(apercu.dpr) ?? 0
    }
}
