import QtQuick
import QtQuick.Layouts
import "../Theme"
import "../Composants"
import "../Parametres"
import "../Reseau"
import "../Vague"

// PageApparence — page Apparence de l'application Paramètres (L2-52).
// Rôle : de haut en bas, la carte d'en-tête (vignette, « Apparence », phrase d'état : « Jour », « Nuit » ou « Nuit
// thématisée »), puis trois cartes. « Thème » : deux VignetteTheme, Jour et Nuit, dont le choix lance la vague
// (EtatVague), comme le bouton de la barre, puis l'interrupteur « Nuit thématisée », qui choisit la famille de la nuit ;
// le jour, il ne change que l'aperçu de la vignette Nuit, et vaut pour la nuit suivante. « Fond d'écran » : l'aperçu, le nom
// et la taille de l'image, et le bouton « Choisir… », qui ouvre la galerie de la presqu'île, puis les couleurs que le
// service de thème retient pour ce fond (L4-11) : l'accent, son intensité et la teinte des gris de la nuit, cette dernière
// repliée quand la nuit n'est pas thématisée. Une dernière rangée choisit le texte de la barre sur ce fond (D459), que
// l'automatique prend blanc ou noir selon l'image. Les trois rangées de couleurs attendent les jetons qui portent le nuancier. « Mouvement » :
// l'interrupteur « Réduire les animations ». La page suit les fichiers écrits par les commandes : un changement fait
// ailleurs s'y voit.
// Contrat de page (voir ConteneurPage) : conteneur, atteindre, implicitHeight.
// Entrées : conteneur, le ConteneurPage, posé par lui.
// Sorties : phrase ; enTete, vignetteJour, vignetteNuit, interrupteurNuit, interrupteurMouvement, boutonFond, nomFond,
// tailleFond, nuancierAccent, segmentsIntensite, nuancierGris, blocGris et
// segmentsBarre, lus par les essais. Fonction : atteindre.
// Erreurs : aucune ; sans image, ou si elle est illisible, le nom vaut « Aucune image ». Voir EtatApparence.
// Dépendances : EtatApparence, VignetteTheme, ImageFond, Nuancier ; EtatVague ; EnTetePage, TitreSection, Apparition,
// Registre (Parametres) ;
// Groupe, Ligne (Reseau) ; GroupeClavier, Interrupteur, ZoneCurseur, Bouton, Texte, Icone, Onglets (Composants) ; Theme.
Item {
    id: page

    property var conteneur: null
    readonly property var inscription: Registre.page("apparence")
    readonly property string phrase: Theme.moment === "jour" ? qsTr("Jour")
        : Theme.famille === "thematisee" ? qsTr("Nuit thématisée") : qsTr("Nuit")
    readonly property alias enTete: enTete
    readonly property alias vignetteJour: vignetteJour
    readonly property alias vignetteNuit: vignetteNuit
    readonly property alias interrupteurNuit: interrupteurNuit
    readonly property alias interrupteurMouvement: interrupteurMouvement
    readonly property alias boutonFond: boutonFond
    readonly property alias nomFond: nomFond
    readonly property alias tailleFond: tailleFond
    readonly property alias nuancierAccent: nuancierAccent
    readonly property alias segmentsIntensite: segmentsIntensite
    readonly property alias nuancierGris: nuancierGris
    readonly property alias blocGris: blocGris
    readonly property alias segmentsBarre: segmentsBarre
    // Textes de la barre dans l'ordre des segments ; les noms sont ceux de dunei-fond.
    readonly property var textes: ["auto", "blanc", "noir"]
    // Intensités dans l'ordre des segments ; les noms sont ceux des jetons.
    readonly property var intensites: ["sourde", "douce", "vive"]

    implicitHeight: colonne.implicitHeight

    // atteindre — conduit à un réglage de la page. Entrée : chemin, ancre au format de recherche.js (la page, puis
    // « theme », « nuit », « fond », « accent », « intensite », « gris », « barre » ou « mouvement »). Sortie : aucune. Erreurs : aucune ;
    // une ancre inconnue montre l'en-tête, et « gris », quand la nuit n'est pas thématisée, l'interrupteur qui les montre. Dépendances : conteneur (montrer).
    function atteindre(chemin) {
        conteneur.montrer({ theme: carteTheme, nuit: ligneNuit, fond: carteFond, accent: nuancierAccent,
            intensite: ligneIntensite, gris: blocGris.montre ? nuancierGris : ligneNuit, barre: ligneBarre, mouvement: carteMouvement }[chemin[1]] ?? enTete)
    }

    Column {
        id: colonne
        width: parent.width

        EnTetePage {
            id: enTete
            objectName: "enTete"
            width: parent.width
            glyphe: page.inscription?.glyphe ?? ""
            teinte: page.inscription?.teinte ?? 0
            titre: page.inscription?.libelle ?? ""
            etat: page.phrase
        }

        TitreSection { text: qsTr("Thème") }
        Groupe {
            id: carteTheme
            objectName: "theme"
            width: parent.width

            GroupeClavier {
                id: themes
                orientation: Qt.Horizontal
                Layout.fillWidth: true
                Layout.margins: Theme.space?.scale[1] ?? 0
                implicitHeight: vignetteNuit.implicitHeight
                readonly property real ecart: Theme.space?.scale[1] ?? 0

                VignetteTheme {
                    id: vignetteJour
                    width: (themes.width - themes.ecart) / 2
                    famille: "dominante"
                    moment: "jour"
                    text: qsTr("Jour")
                    choisie: Theme.moment === moment
                    onClicked: EtatVague.demander(moment)
                }
                VignetteTheme {
                    id: vignetteNuit
                    x: width + themes.ecart
                    width: vignetteJour.width
                    famille: EtatApparence.familleNuit
                    moment: "nuit"
                    text: qsTr("Nuit")
                    choisie: Theme.moment === moment
                    onClicked: EtatVague.demander(moment)
                }
            }
            Ligne {
                id: ligneNuit
                objectName: "nuit"
                width: carteTheme.width
                libelle: qsTr("Nuit thématisée")
                ZoneCurseur {
                    Interrupteur {
                        id: interrupteurNuit
                        checked: EtatApparence.nuitThematisee.valeur
                        onToggled: {
                            EtatApparence.nuitThematisee.poser(checked)
                            checked = Qt.binding(() => EtatApparence.nuitThematisee.valeur)
                        }
                    }
                }
            }
        }

        TitreSection { text: qsTr("Fond d'écran") }
        Groupe {
            id: carteFond
            objectName: "fond"
            width: parent.width

            RowLayout {
                Layout.fillWidth: true
                Layout.margins: Theme.space?.scale[1] ?? 0
                // Aligné sur l'image des vignettes, en retrait de leur anneau, et sur le texte des lignes.
                Layout.leftMargin: Theme.space?.scale[2] ?? 0
                Layout.rightMargin: Theme.space?.scale[2] ?? 0
                spacing: Theme.space?.scale[3] ?? 0

                ImageFond {
                    id: apercu
                    implicitWidth: Theme.apparence?.fondLargeur ?? 0
                    implicitHeight: implicitWidth * 9 / 16
                }
                Column {
                    Layout.fillWidth: true
                    Texte {
                        id: nomFond
                        width: parent.width
                        elide: Text.ElideMiddle
                        text: apercu.lisible ? Theme.imageBureau.split("/").pop() : qsTr("Aucune image")
                    }
                    Texte {
                        id: tailleFond
                        visible: apercu.lisible && Theme.tailleBureau.width > 0
                        echelon: 1
                        tabulaire: true
                        text: Theme.tailleBureau.width + " × " + Theme.tailleBureau.height
                        color: Theme.color?.textSecondary ?? "transparent"
                    }
                }
                Bouton {
                    id: boutonFond
                    text: qsTr("Choisir…")
                    onClicked: EtatApparence.choisirFond()
                }
            }
            Nuancier {
                id: nuancierAccent
                objectName: "accent"
                visible: !!Theme.nuancier
                width: carteFond.width
                libelle: qsTr("Accent")
                couleurs: Theme.nuancier?.accent[Theme.moment]?.[EtatApparence.intensite.valeur] ?? []
                valeur: EtatApparence.accent.valeur
                origine: Theme.teinteExtraite
                teinteOrigine: Theme.teinteExtraite
                nomOrigine: qsTr("Accent du fond d'écran")
                glypheOrigine: Component { Icone { nom: "folder-pictures"; taille: Theme.apparence?.pastilleGlyphe ?? 0 } }
                onChoisi: v => EtatApparence.accent.poser(v)
                onDeplie: page.conteneur?.montrerFocus(nuancierAccent)
            }
            Ligne {
                id: ligneIntensite
                objectName: "intensite"
                visible: !!Theme.nuancier
                width: carteFond.width
                libelle: qsTr("Intensité")
                Onglets {
                    id: segmentsIntensite
                    readonly property int voulu: page.intensites.indexOf(EtatApparence.intensite.valeur)
                    onVouluChanged: cocher(voulu)
                    Component.onCompleted: cocher(voulu)
                    onActivated: i => EtatApparence.intensite.poser(page.intensites[i])
                    Onglet { text: qsTr("Sourde") }
                    Onglet { text: qsTr("Douce") }
                    Onglet { text: qsTr("Vive") }
                }
            }
            Apparition {
                id: blocGris
                width: carteFond.width
                montre: !!Theme.nuancier && EtatApparence.nuitThematisee.valeur

                Nuancier {
                    id: nuancierGris
                    objectName: "gris"
                    width: parent.width
                    libelle: qsTr("Gris de la nuit")
                    couleurs: Theme.nuancier?.gris ?? []
                    valeur: EtatApparence.gris.valeur
                    origine: "accent"
                    teinteOrigine: EtatApparence.accent.valeur
                    nomOrigine: qsTr("Comme l'accent")
                    glypheOrigine: Component {
                        // Signe égal, tracé comme le Chevron : deux traits aux bouts ronds, en parts du côté.
                        Item {
                            id: egal
                            property color couleur
                            implicitWidth: Theme.apparence?.pastilleGlyphe ?? 0
                            implicitHeight: implicitWidth
                            Repeater {
                                model: [3 / 8, 5 / 8]
                                Rectangle {
                                    required property real modelData
                                    x: egal.width * 3 / 16
                                    y: egal.height * modelData - height / 2
                                    width: egal.width * 5 / 8
                                    height: egal.height / 8
                                    radius: height / 2
                                    color: egal.couleur
                                }
                            }
                        }
                    }
                    onChoisi: v => EtatApparence.gris.poser(v)
                    onDeplie: page.conteneur?.montrerFocus(nuancierGris)
                }
            }
            Ligne {
                id: ligneBarre
                objectName: "barre"
                width: carteFond.width
                libelle: qsTr("Texte de la barre")
                Onglets {
                    id: segmentsBarre
                    readonly property int voulu: page.textes.indexOf(EtatApparence.texteBarre.valeur)
                    onVouluChanged: cocher(voulu)
                    Component.onCompleted: cocher(voulu)
                    onActivated: i => EtatApparence.texteBarre.poser(page.textes[i])
                    Onglet { text: qsTr("Auto") }
                    Onglet { text: qsTr("Blanc") }
                    Onglet { text: qsTr("Noir") }
                }
            }
        }

        TitreSection { text: qsTr("Mouvement") }
        Groupe {
            id: carteMouvement
            objectName: "mouvement"
            width: parent.width

            Ligne {
                width: carteMouvement.width
                filet: false
                libelle: qsTr("Réduire les animations")
                ZoneCurseur {
                    Interrupteur {
                        id: interrupteurMouvement
                        checked: EtatApparence.mouvementReduit.valeur
                        onToggled: {
                            EtatApparence.mouvementReduit.poser(checked)
                            checked = Qt.binding(() => EtatApparence.mouvementReduit.valeur)
                        }
                    }
                }
            }
        }
    }
}
