import QtQuick
import QtQuick.Effects
import QtQuick.Templates as T
import "../Theme"
import "../Composants"

// VignetteTheme — un thème en miniature : le fond d'écran et, par-dessus, une fenêtre à ses couleurs (bible, annexe E ;
// page Apparence, L2-52).
// Rôle : donne à voir un thème avant de le choisir. La fenêtre miniature (colonne, lignes de texte, cartes, touche
// d'accent) lit ses couleurs dans les jetons du thème représenté, et non dans ceux du thème en service ; quand ce thème
// change, elles glissent au ressort des états. Choisie : anneau neutre et libellé en graisse moyenne. Sous le curseur,
// souris ou clavier : l'anneau prend l'accent, seule marque, comme sur le plan des écrans (L2-102).
// Entrées : famille et moment, le thème représenté ; text, son libellé ; choisie, vrai s'il est en service ; width.
// Sorties : clicked(), au clic, à Espace ou à Entrée ; sousCurseur et couleurs, lus par les essais.
// Erreurs : aucune ; un thème absent des jetons laisse la fenêtre miniature transparente.
// Clavier : membre d'un GroupeClavier (dnMembre).
// Dépendances : QtQuick.Templates (AbstractButton), QtQuick.Effects (RectangularShadow), Theme (brut, apparence, color,
// radius, space, ColorSpring, Ressort), ImageFond, Etat, Texte.
T.AbstractButton {
    id: vignette

    property string famille: ""
    property string moment: ""
    property bool choisie: false
    readonly property bool dnMembre: true
    readonly property var jetons: Theme.brut?.themes[famille]?.[moment] ?? null
    readonly property var couleurs: jetons?.color ?? null
    readonly property alias sousCurseur: etat.sousCurseur
    readonly property real bord: (Theme.apparence?.anneau ?? 0) + (Theme.apparence?.retrait ?? 0)

    implicitHeight: cadre.height + libelle.implicitHeight + (Theme.space?.scale[0] ?? 0)
    hoverEnabled: true
    Accessible.name: text
    Accessible.checked: choisie
    Keys.onReturnPressed: clicked()
    Keys.onEnterPressed: clicked()

    HoverHandler { cursorShape: Qt.PointingHandCursor }
    Etat { id: etat; controle: vignette; suitCurseur: true; peintFond: false }

    ColorSpring { id: colonne; target: vignette.couleurs?.surfacePanel ?? "transparent" }
    ColorSpring { id: corps; target: vignette.couleurs?.surfaceWindow ?? "transparent" }
    ColorSpring { id: carte; target: vignette.couleurs?.surfaceRaised ?? "transparent" }
    ColorSpring { id: encre; target: vignette.couleurs?.textPrimary ?? "transparent" }
    ColorSpring { id: accent; target: vignette.couleurs?.accent ?? "transparent" }
    ColorSpring {
        id: teinteAnneau
        target: (vignette.sousCurseur ? Theme.color?.accentStandalone : Theme.color?.textSecondary) ?? "transparent"
    }
    ColorSpring {
        id: teinteLibelle
        target: (vignette.choisie ? Theme.color?.textEmphasis : Theme.color?.textSecondary) ?? "transparent"
    }
    Ressort { id: presence; transition: "state"; nature: "fondu"; cible: vignette.choisie || vignette.sousCurseur ? 1 : 0 }

    contentItem: Item {
        Item {
            id: cadre
            width: parent.width
            height: (width - 2 * vignette.bord) / (Theme.apparence?.ratio ?? 1) + 2 * vignette.bord

            ImageFond {
                id: image
                anchors.fill: parent
                anchors.margins: vignette.bord

                Item {
                    id: fenetre
                    // Déborde à droite et en bas : le bord de l'image la coupe, comme une fenêtre qui dépasse.
                    x: parent.width * (Theme.apparence?.fenetre[0] ?? 0)
                    y: parent.height * (Theme.apparence?.fenetre[1] ?? 0)
                    width: parent.width
                    height: parent.height
                    readonly property real rayon: Theme.radius?.control ?? 0
                    readonly property real pas: Theme.space?.scale[0] ?? 0

                    RectangularShadow {
                        anchors.fill: parent
                        radius: fenetre.rayon
                        blur: Theme.material?.cardShadowBlur ?? 0
                        offset.y: Theme.material?.cardShadowOffsetY ?? 0
                        color: Theme.material?.cardShadow ?? "transparent"
                    }
                    // La colonne est de verre, comme celle de l'application Paramètres : le fond y transparaît le jour.
                    Rectangle {
                        id: pan
                        width: parent.width * (Theme.apparence?.colonne ?? 0)
                        height: parent.height
                        topLeftRadius: fenetre.rayon
                        color: colonne.value
                        opacity: vignette.jetons?.glass.sidebar ?? 1
                    }
                    Column {
                        x: 2 * fenetre.pas
                        y: 2 * fenetre.pas
                        width: pan.width - 4 * fenetre.pas
                        spacing: fenetre.pas + 1
                        Repeater {
                            model: 4
                            Rectangle {
                                required property int index
                                width: parent.width * (index ? 1 : 0.7)
                                height: Theme.apparence?.trait ?? 0
                                radius: height / 2
                                color: index ? encre.value : accent.value
                                opacity: index ? Theme.apparence?.discret ?? 1 : 1
                            }
                        }
                    }
                    Rectangle {
                        x: pan.width
                        width: parent.width - x
                        height: parent.height
                        color: corps.value

                        Column {
                            x: 2 * fenetre.pas
                            y: 2 * fenetre.pas
                            width: parent.width
                            spacing: fenetre.pas + 1
                            Rectangle {
                                width: parent.width * 0.4
                                height: Theme.apparence?.trait ?? 0
                                radius: height / 2
                                color: encre.value
                            }
                            Repeater {
                                model: 5
                                Rectangle {
                                    width: parent.width
                                    height: Theme.apparence?.carte ?? 0
                                    radius: Theme.radius?.small ?? 0
                                    color: carte.value
                                }
                            }
                        }
                    }
                }
            }
            Rectangle {
                anchors.fill: parent
                radius: (Theme.radius?.control ?? 0) + vignette.bord
                color: "transparent"
                opacity: presence.value
                border.width: Theme.apparence?.anneau ?? 0
                border.color: teinteAnneau.value
            }
        }
        Texte {
            id: libelle
            anchors.bottom: parent.bottom
            width: parent.width
            horizontalAlignment: Text.AlignHCenter
            moyen: vignette.choisie
            text: vignette.text
            color: teinteLibelle.value
        }
    }
}
