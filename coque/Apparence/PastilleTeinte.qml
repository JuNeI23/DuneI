import QtQuick
import QtQuick.Templates as T
import "../Theme"
import "../Composants"

// PastilleTeinte — disque d'une couleur à choisir, dans la rangée d'un Nuancier (page Apparence, L4-11).
// Rôle : montre une couleur donnée par les jetons, qui glisse au ressort des états quand elle change. Choisie : anneau
// neutre. Sous le curseur, souris ou clavier : l'anneau prend l'accent, seule marque, comme sur VignetteTheme.
// Entrées : couleur, le fond du disque ; filet, couleur du contour, transparente par défaut ; choisie ; glyphe, composant
// facultatif posé au centre, qui lit encre, la couleur de son tracé, par sa propriété « couleur » ; encre, le sur-accent par
// défaut ; text, le nom lu par l'accessibilité.
// Sorties : clicked(), au clic, à Espace ou à Entrée ; sousCurseur, lu par les essais.
// Erreurs : aucune ; avant le chargement des jetons, le disque est nul.
// Clavier : membre d'un GroupeClavier (dnMembre).
// Dépendances : QtQuick.Templates (AbstractButton), Theme (apparence, color, ColorSpring, Ressort), Etat.
T.AbstractButton {
    id: pastille

    property color couleur: "transparent"
    property color filet: "transparent"
    property bool choisie: false
    property Component glyphe: null
    property color encre: Theme.color?.onAccent ?? "transparent"
    readonly property bool dnMembre: true
    readonly property alias sousCurseur: etat.sousCurseur
    readonly property real bord: (Theme.apparence?.anneau ?? 0) + (Theme.apparence?.retrait ?? 0)

    implicitWidth: Theme.apparence?.pastille ?? 0
    implicitHeight: implicitWidth
    hoverEnabled: true
    Accessible.name: text
    Accessible.checked: choisie
    Keys.onReturnPressed: clicked()
    Keys.onEnterPressed: clicked()

    HoverHandler { cursorShape: Qt.PointingHandCursor }
    Etat { id: etat; controle: pastille; suitCurseur: true; peintFond: false; peintTexte: false }

    ColorSpring { id: disque; target: pastille.couleur }
    ColorSpring { id: contour; target: pastille.filet }
    ColorSpring { id: trace; target: pastille.encre }
    ColorSpring {
        id: teinteAnneau
        target: (pastille.sousCurseur ? Theme.color?.accentStandalone : Theme.color?.textSecondary) ?? "transparent"
    }
    Ressort { id: presence; transition: "state"; nature: "fondu"; cible: pastille.choisie || pastille.sousCurseur ? 1 : 0 }

    contentItem: Item {
        Rectangle {
            anchors.fill: parent
            anchors.margins: -pastille.bord
            radius: width / 2
            color: "transparent"
            opacity: presence.value
            border.width: Theme.apparence?.anneau ?? 0
            border.color: teinteAnneau.value
        }
        Rectangle {
            anchors.fill: parent
            radius: width / 2
            color: disque.value
            border.width: 1
            border.color: contour.value
        }
        Loader {
            id: tenue
            anchors.centerIn: parent
            sourceComponent: pastille.glyphe
            Binding { target: tenue.item; property: "couleur"; value: trace.value; when: tenue.item !== null }
        }
    }
}
