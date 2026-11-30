import QtQuick
import Quickshell
import "../Theme"
import "../Composants"

// Capuchon — une touche du clavier dessinée en capuchon, pour l'aide-mémoire des raccourcis (L2-28).
// Rôle : montre le nom d'une touche (« Ctrl », « F5 », « C ») sur un fond de contrôle levé, au liseré du haut ; le
// texte « Super » est remplacé par GlypheSuper. Le jour, il porte le contour d'un pixel et l'ombre des contrôles
// clairs (OmbreControle), comme les autres contrôles blancs ; la nuit, ni l'un ni l'autre.
// Entrées : texte, le nom de la touche.
// Sorties : un Rectangle de hauteur raccourcis.capuchonHauteur et de largeur au moins raccourcis.capuchonLargeurMin.
// Erreurs : aucune ; avant le chargement des tokens, la taille est nulle et les couleurs transparentes.
// Dépendances : Theme (tokens.raccourcis, color, material, radius, controls), Texte, OmbreControle, GlypheSuper.
Rectangle {
    id: capuchon

    property string texte: ""
    readonly property var jetons: Theme.tokens?.raccourcis
    readonly property bool super_: texte === "Super"

    implicitHeight: jetons?.capuchonHauteur ?? 0
    implicitWidth: Math.max(jetons?.capuchonLargeurMin ?? 0,
                            (super_ ? glypheSuper.implicitWidth : libelle.implicitWidth) + 2 * (jetons?.capuchonMarge ?? 0))
    radius: Theme.radius?.small ?? 0
    color: Theme.color?.controlRaised ?? "transparent"
    border.width: Theme.controls?.outline ? Theme.hairline(QsWindow.window?.devicePixelRatio ?? 1) ?? 0 : 0
    border.color: Theme.controls?.outline ?? "transparent"

    OmbreControle { cible: capuchon }

    // Liseré clair du haut, retiré des angles arrondis (nul le jour).
    Rectangle {
        x: capuchon.radius
        width: parent.width - 2 * capuchon.radius
        height: 1
        color: Theme.material?.edgeLight ?? "transparent"
    }

    Texte {
        id: libelle
        anchors.centerIn: parent
        visible: !capuchon.super_
        text: capuchon.texte
        color: Theme.color?.textSecondary ?? "transparent"
        echelon: 1
        moyen: true
    }

    GlypheSuper {
        id: glypheSuper
        anchors.centerIn: parent
        visible: capuchon.super_
    }
}
