import QtQuick
import QtQuick.Layouts
import "../Theme"
import "../Composants"
import "raccourcis.js" as Logique

// ContenuRaccourcis — contenu de l'aide-mémoire des raccourcis (L2-28) : en-tête et colonnes de groupes.
// Rôle : pose l'en-tête « Raccourcis » (15 px, weightMedium, textPrimary) suivi de « Échap pour fermer » (12 px,
// textTertiary) sur la même ligne de base, puis les groupes répartis en colonnes par raccourcis.js (colonnes), dans
// leur ordre, à raccourcis.ecartColonnes l'une de l'autre. Chaque groupe a son titre en capitales (12 px,
// weightMedium, textTertiary, espacement de 0,06 em) et ses lignes, hautes de raccourcis.ligne : la description en
// textPrimary à gauche, les capuchons (modificateurs puis touches, écart de 4) à droite. Une colonne prend la largeur
// de sa plus longue ligne, description et capuchons séparés d'au moins 16 px.
// Les hauteurs de texte suivent l'interligne CSS de la maquette (taille × typo.lineHeightBody, Text.FixedHeight) :
// en QML, un interligne proportionnel multiplierait la hauteur de ligne de la police, et non sa taille.
// Écarts verticaux, pris dans l'échelle d'espacement : 8 entre le titre et sa mention, 16 entre l'en-tête et les
// colonnes, 12 au-dessus du titre d'un groupe qui en suit un autre, 4 sous un titre de groupe.
// Entrées : groupes, sortie de grouper.
// Sorties : implicitWidth et implicitHeight, marges du corps comprises (raccourcis.margeHorizontale et
// margeVerticale).
// Erreurs : aucune ; avant le chargement des jetons, la taille est celle du texte seul et les couleurs transparentes.
// Dépendances : QtQuick.Layouts, raccourcis.js (colonnes), Capuchon, Texte, Theme (tokens.raccourcis, typo, space,
// color).
Item {
    id: contenu

    property var groupes: []
    readonly property var jetons: Theme.tokens?.raccourcis
    readonly property var espaces: Theme.space?.scale ?? [0, 0, 0, 0]
    readonly property real interligne: Theme.typo?.lineHeightBody ?? 1

    implicitWidth: pile.implicitWidth + 2 * (jetons?.margeHorizontale ?? 0)
    implicitHeight: pile.implicitHeight + 2 * (jetons?.margeVerticale ?? 0)

    Column {
        id: pile
        x: contenu.jetons?.margeHorizontale ?? 0
        y: contenu.jetons?.margeVerticale ?? 0
        spacing: contenu.espaces[3]

        Row {
            spacing: contenu.espaces[1]

            Texte {
                id: titre
                text: "Raccourcis"
                echelon: 3
                moyen: true
                lineHeightMode: Text.FixedHeight
                lineHeight: Math.round(font.pixelSize * contenu.interligne)
            }
            Texte {
                anchors.baseline: titre.baseline
                text: "Échap pour fermer"
                echelon: 1
                color: Theme.color?.textTertiary ?? "transparent"
            }
        }

        Row {
            spacing: contenu.jetons?.ecartColonnes ?? 0

            Repeater {
                model: Logique.colonnes(contenu.groupes, contenu.jetons?.colonnes ?? 1)

                // Une colonne : ses groupes, l'un sous l'autre, tous à la largeur de la plus longue ligne.
                ColumnLayout {
                    id: colonne
                    required property var modelData
                    spacing: contenu.espaces[2]

                    Repeater {
                        model: colonne.modelData

                        ColumnLayout {
                            id: groupe
                            required property var modelData
                            readonly property var donnees: contenu.groupes[modelData]
                            Layout.fillWidth: true
                            spacing: 0

                            Texte {
                                Layout.bottomMargin: contenu.espaces[0]
                                text: (groupe.donnees?.nom ?? "").toUpperCase()
                                // Police posée en entier, pour y ajouter l'espacement des lettres sans supplanter
                                // une seule propriété de Theme.police (voir Texte).
                                font: Qt.font({ family: Theme.typo?.interface ?? "", pixelSize: Theme.typo?.scale[1] ?? 12,
                                                weight: Theme.typo?.weightMedium ?? Font.Medium,
                                                letterSpacing: 0.06 * (Theme.typo?.scale[1] ?? 0) })
                                color: Theme.color?.textTertiary ?? "transparent"
                                lineHeightMode: Text.FixedHeight
                                lineHeight: Math.round(font.pixelSize * contenu.interligne)
                            }

                            Repeater {
                                model: groupe.donnees?.lignes ?? []

                                // Une ligne : description à gauche, capuchons à droite.
                                Item {
                                    id: ligne
                                    required property var modelData
                                    Layout.fillWidth: true
                                    implicitWidth: description.implicitWidth + contenu.espaces[3] + touches.implicitWidth
                                    implicitHeight: contenu.jetons?.ligne ?? 0

                                    Texte {
                                        id: description
                                        anchors.verticalCenter: parent.verticalCenter
                                        text: ligne.modelData.description
                                    }
                                    Row {
                                        id: touches
                                        anchors.right: parent.right
                                        anchors.verticalCenter: parent.verticalCenter
                                        spacing: contenu.espaces[0]

                                        Repeater {
                                            model: ligne.modelData.modificateurs.concat(ligne.modelData.touches)
                                            Capuchon { required property string modelData; texte: modelData }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}
