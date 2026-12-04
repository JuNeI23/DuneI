import QtQuick
import QtQuick.Templates as T
import Quickshell
import "../Theme"
import "etats.js" as Etats

// Bouton — bouton de la coque, texte et icône facultative sur le fond de son état.
// Rôle : habille le gabarit sans style T.AbstractButton (conception, § 7.1) : fond au rôle un cran au-dessus
// de son conteneur, animé par Etat ; pressé, il descend sous le repos (bible, annexe E) sans se déplacer ni se
// réduire. Un clic ne vole pas le focus d'un champ (focusPolicy Qt.TabFocus, § 7.3). Le bouton suit le curseur de
// sa vue (L2-73) : survolé ou focalisé au clavier, il en porte la marque P2 de l'Etat (L2-32), la plaque neutre K2
// (le gris de survol de la sélection inactive), son texte au texte de l'état et son icône, seule, à l'accent autonome
// (Etat.icone) ; aucun anneau de focus. Hors du curseur, il reste neutre. Quand le thème donne un contour aux
// contrôles blancs (controls.outline, au jour), le bouton non plat porte un filet d'un pixel physique, comme la case,
// à la couleur du contour hors du curseur ; sous le curseur, le filet rejoint le fond visé et se fond dans la plaque
// neutre, comme celui de l'onglet. Sa couleur suit le ressort des états, comme le fond, et son épaisseur ne change
// pas d'un état à l'autre.
// Un bouton destructeur (danger) actif écrit son texte et son icône en color.error, sous le curseur comme hors de
// lui : la plaque neutre le laisse lisible, et aucun aplat rouge ni orange ne marque le curseur. Posé dans une ligne
// qui porte le curseur, un bouton garde ses propres couleurs. Ses couleurs passent par des ColorSpring.
// Entrées : text, clicked et le reste de l'API de T.AbstractButton ; icone, nom freedesktop
// facultatif, posé avant le texte (seule, sans text, le bouton est réduit à son icône) ; danger, vrai pour une
// action destructrice, faux par défaut ; plat, vrai pour un bouton sans fond hors du curseur, faux par défaut ;
// marque, vrai par défaut : faux, le bouton ne prend jamais le curseur de sa vue ni sa plaque, et reste un lien
// en texte (action d'en-tête d'un popover, recette de L2-73).
// Sorties : etat, l'Etat du bouton (rôle, interaction, sélection, couleurs), lu par la planche et les essais ;
// rouge, vrai pour un bouton destructeur actif ; teinte, la couleur affichée de son texte ; teinteIcone, celle de son
// icône.
// Erreurs : aucune ; avant le chargement des tokens, les cotes sont nulles et les couleurs transparentes.
// Dépendances : QtQuick.Templates, Quickshell (QsWindow : rapport de pixels, pour le filet), Theme (density,
// radius, space, controls, hairline, color.error, ColorSpring), etats.js (contoure), Etat, VueCurseur (par Etat),
// Texte, Icone.
// Cotes : retrait horizontal space.scale[2] (12), écart entre l'icône et le texte space.scale[0] (4) ; icône de
// icons.sizes.dense (16), plus petite que la taille par défaut, à côté du texte (conception, § 7.10, v0.7).
T.AbstractButton {
    id: bouton

    property string icone
    property bool danger: false
    property bool plat: false
    property bool marque: true
    readonly property alias etat: etat

    focusPolicy: Qt.TabFocus
    // Clavier (bible, « Clavier ») : Espace est géré par le gabarit ; Entrée active aussi le bouton qui a le focus,
    // une fois par frappe (la répétition automatique est absorbée), et y ramène le curseur de la vue, comme la
    // pression.
    Keys.onPressed: event => {
        event.accepted = [Qt.Key_Return, Qt.Key_Enter].includes(event.key)
        if (event.accepted && !event.isAutoRepeat) { etat.suivre(true); click() }
    }
    implicitWidth: implicitContentWidth + leftPadding + rightPadding
    implicitHeight: Theme.density?.controlHeight ?? 0
    horizontalPadding: Theme.space?.scale[2] ?? 0
    spacing: Theme.space?.scale[0] ?? 0

    Etat {
        id: etat
        controle: bouton
        suitCurseur: bouton.marque
        peintIcone: !bouton.danger && bouton.icone !== ""
        fondReposTransparent: bouton.plat
        fondSurvolTransparent: bouton.plat
    }

    // Encre d'un bouton destructeur : color.error actif, le texte de son état désactivé, en fondu ; pour un bouton
    // ordinaire, sa cible reste transparente et son ressort ne démarre jamais (sobriété, D80).
    readonly property color teinte: rangee.teinte
    readonly property color teinteIcone: rangee.teinteIcone
    readonly property bool rouge: danger && enabled
    ColorSpring {
        id: encreDanger
        target: (!bouton.danger ? "transparent" : bouton.rouge ? Theme.color?.error : etat.texteCible) ?? "transparent"
    }

    // Filet du jour : sa couleur rejoint le contour quand la sélection laisse le fond clair, hors du curseur, et le
    // fond visé sinon, où il se fond dans la plaque neutre (comme l'Onglet) ; sans contour (la nuit) ou pour un bouton
    // plat, sa cible reste transparente et le ressort ne démarre jamais (sobriété, D80).
    ColorSpring {
        id: filet
        target: (!Theme.controls?.outline || bouton.plat ? "transparent"
                 : Etats.contoure(etat.selection) && !etat.sousCurseur
                 ? Theme.controls.outline : etat.couleurs?.fill) ?? "transparent"
    }

    background: Rectangle {
        radius: Theme.radius?.control ?? 0
        color: etat.fond
        border.width: !bouton.plat && Theme.controls?.outline
            ? Theme.hairline(QsWindow.window?.devicePixelRatio ?? 1) ?? 0 : 0
        border.color: filet.value
    }

    // L'icône et le texte forment une rangée centrée dans le bouton, quelle que soit sa largeur.
    contentItem: Item {
        implicitWidth: rangee.implicitWidth
        implicitHeight: rangee.implicitHeight

        Row {
            id: rangee
            readonly property color teinte: bouton.danger ? encreDanger.value : etat.texte
            readonly property color teinteIcone: bouton.danger ? encreDanger.value : etat.icone
            anchors.centerIn: parent
            spacing: bouton.spacing

            Icone {
                anchors.verticalCenter: parent.verticalCenter
                visible: bouton.icone !== ""
                nom: bouton.icone
                taille: Theme.icons?.sizes.dense ?? 0
                couleur: rangee.teinteIcone
            }

            // Un bouton réduit à son icône n'a pas de texte : l'écart ne le décentre pas.
            Texte {
                anchors.verticalCenter: parent.verticalCenter
                visible: text !== ""
                text: bouton.text
                color: rangee.teinte
            }
        }
    }
}
