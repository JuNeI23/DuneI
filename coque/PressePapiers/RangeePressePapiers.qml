import QtQuick
import Quickshell.Widgets
import "../Theme"
import "../Composants"
import "pressepapiers.js" as Logique

// RangeePressePapiers — une rangée de l'historique du presse-papiers (L2-31) : numéro, vignette, libellé et âge.
// Rôle : pose, de gauche à droite et à 8 px l'un de l'autre, le numéro de l'entrée (rang + 1, 12 px, chiffres
// tabulaires), la vignette d'une image s'il y en a une, le libellé de l'entrée (pressepapiers.js, libelle) élidé
// d'une ellipse, et à droite son âge (pressepapiers.js, age ; 11 px, textDisabled). Le curseur n'est jamais une
// plaque : la rangée courante grandit (pressepapiers.rangee → rangeeCourante), son texte passe du corps de base à
// pressepapiers.corpsCourant et de textTertiary à textPrimary, son numéro de textDisabled à l'accent, sa vignette de
// pressepapiers.vignette à vignetteCourante et de l'opacité disabled.opacity à 1. Tout suit une progression unique,
// au ressort « state » (posée d'un coup en mouvement réduit), et les couleurs leur ColorSpring.
// Le libellé est rendu au corps de son état (de base ou courant), net au repos ; pendant la progression, une mise à
// l'échelle fait la transition d'un corps à l'autre sans saut de taille.
// La vignette est une Image asynchrone, réduite au décodage à vignetteCourante (sourceSize) ; sans chemin, ou si le
// fichier ne se lit pas (purgé, format inconnu), elle n'est pas montrée et la rangée garde sa place et son libellé.
// Entrées : entree, une entrée de « dunei-presse-papiers liste » ; rang ; courante, vrai sous le curseur ; ecrans,
// dimensions des écrans pour le libellé ; maintenant, l'instant courant en secondes pour l'âge.
// Sorties : implicitHeight, animée ; libelle, le libellé montré ; vignetteChargee, vrai quand une image est demandée,
// lus par les essais ; signaux survole() à l'entrée du pointeur et choisi() au clic.
// Erreurs : aucune ; avant le chargement des jetons, la rangée est de hauteur nulle.
// Dépendances : Quickshell.Widgets (ClippingRectangle), pressepapiers.js (libelle, age), Ressort, ColorSpring, Texte,
// Theme (tokens.pressepapiers, typo, space, color, radius, disabled).
Item {
    id: rangee

    property var entree: ({})
    property int rang: 0
    property bool courante: false
    property var ecrans: []
    property real maintenant: 0
    readonly property string libelle: entree.id === undefined ? "" : Logique.libelle(entree, ecrans)
    readonly property bool vignetteChargee: image.source != ""

    readonly property var jetons: Theme.tokens?.pressepapiers
    readonly property var espaces: Theme.space?.scale ?? [0, 0, 0, 0]
    readonly property real p: progression.value
    readonly property real corpsBase: Theme.typo?.scale[2] ?? 13
    readonly property real corpsCourant: jetons?.corpsCourant ?? corpsBase

    signal survole()
    signal choisi()

    // entre — valeur intermédiaire entre deux mesures, selon la progression. Entrées : a, la mesure de base ; b, la
    // mesure courante. Sortie : a + (b − a) × p. Erreurs : aucune. Dépendances : p.
    function entre(a: real, b: real): real { return a + (b - a) * p }

    implicitHeight: entre(jetons?.rangee ?? 0, jetons?.rangeeCourante ?? 0)
    height: implicitHeight

    Ressort { id: progression; transition: "state"; cible: rangee.courante ? 1 : 0 }
    ColorSpring {
        id: encre
        target: (rangee.courante ? Theme.color?.textPrimary : Theme.color?.textTertiary) ?? "transparent"
    }
    ColorSpring {
        id: chiffre
        target: (rangee.courante ? Theme.color?.accent : Theme.color?.textDisabled) ?? "transparent"
    }

    // onHoveredChanged — le pointeur entré sur la rangée y pose le curseur. Entrées : aucune. Sortie : survole().
    // Erreurs : aucune. Dépendances : survole.
    HoverHandler { onHoveredChanged: if (hovered) rangee.survole() }
    // onTapped — un clic remet l'entrée. Entrées : aucune. Sortie : choisi(). Erreurs : aucune. Dépendances : choisi.
    TapHandler { onTapped: rangee.choisi() }

    Row {
        x: rangee.espaces[0]
        width: rangee.width - 2 * x
        anchors.verticalCenter: parent.verticalCenter
        spacing: rangee.espaces[1]

        Texte {
            id: numero
            anchors.verticalCenter: parent.verticalCenter
            text: rangee.rang + 1
            echelon: 1
            tabulaire: true
            color: chiffre.value
        }

        ClippingRectangle {
            id: cadre
            anchors.verticalCenter: parent.verticalCenter
            visible: rangee.vignetteChargee && image.status !== Image.Error
            width: rangee.entre(rangee.jetons?.vignette[0] ?? 0, rangee.jetons?.vignetteCourante[0] ?? 0)
            height: rangee.entre(rangee.jetons?.vignette[1] ?? 0, rangee.jetons?.vignetteCourante[1] ?? 0)
            radius: Theme.radius?.small ?? 0
            color: "transparent"
            opacity: rangee.entre(Theme.disabled?.opacity ?? 1, 1)

            Image {
                id: image
                anchors.fill: parent
                source: rangee.entree.image && rangee.entree.vignette ? "file://" + rangee.entree.vignette : ""
                asynchronous: true
                fillMode: Image.PreserveAspectCrop
                sourceSize.width: rangee.jetons?.vignetteCourante[0] ?? 0
                sourceSize.height: rangee.jetons?.vignetteCourante[1] ?? 0
            }
        }

        // Le libellé prend la place laissée par le numéro, la vignette et l'âge ; sa largeur d'élision tient compte
        // de sa mise à l'échelle.
        Item {
            anchors.verticalCenter: parent.verticalCenter
            width: parent.width - numero.width - age.width - (cadre.visible ? cadre.width + parent.spacing : 0)
                   - 2 * parent.spacing
            height: texte.height

            Text {
                id: texte
                readonly property real echelle: rangee.entre(rangee.corpsBase, rangee.corpsCourant) / font.pixelSize
                width: parent.width / echelle
                scale: echelle
                transformOrigin: Item.Left
                anchors.verticalCenter: parent.verticalCenter
                text: rangee.libelle
                elide: Text.ElideRight
                maximumLineCount: 1
                textFormat: Text.PlainText
                font: Qt.font({ family: Theme.typo?.interface ?? "", weight: Theme.typo?.weightRegular ?? Font.Normal,
                                pixelSize: rangee.courante ? rangee.corpsCourant : rangee.corpsBase })
                color: encre.value
            }
        }

        Texte {
            id: age
            anchors.verticalCenter: parent.verticalCenter
            text: Logique.age(rangee.entree.horodatage ?? null, rangee.maintenant)
            echelon: 0
            color: Theme.color?.textDisabled ?? "transparent"
        }
    }
}
