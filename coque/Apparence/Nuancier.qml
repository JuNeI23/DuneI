import QtQuick
import QtQuick.Layouts
import "../Theme"
import "../Composants"
import "../Parametres"
import "../Reseau"

// Nuancier — réglage d'une teinte : une rangée de pastilles et, dépliée par le chevron, la grille de toutes les teintes
// (carte « Fond d'écran » de la page Apparence, L4-11).
// Rôle : de gauche à droite, la pastille d'origine (l'accent de l'image, ou « = » pour des gris qui suivent l'accent), un
// trait, les dix teintes de Theme.apparence.nuancier, puis le chevron. Quand la teinte choisie n'est ni celle d'origine ni
// l'une des dix, le chevron en prend la couleur et l'anneau : la rangée montre toujours ce qui est choisi. Le composant
// n'écrit rien : il annonce le choix et montre la valeur que l'appelant lui rend.
// Entrées : libelle ; couleurs, une couleur par teinte de Theme.brut.teintes ; valeur, la teinte choisie en degrés, ou
// origine ; origine, ce que choisit la pastille d'origine (une teinte, ou « accent ») ; teinteOrigine, la teinte qu'elle
// montre, null pour ne pas montrer la pastille ; glypheOrigine, son glyphe, et nomOrigine, son infobulle.
// Sorties : choisi(valeur), une teinte ou origine ; deplie(), à la fin du dépliement ; ouvert ; hors, vrai quand le chevron
// porte la teinte choisie ; pastilles() et grille (null repliée), lues par les essais.
// Erreurs : aucune ; sans couleurs, les pastilles sont transparentes.
// Clavier : la rangée est un arrêt de tabulation, que les flèches parcourent ; la grille dépliée en est un autre.
// Dépendances : PastilleTeinte, GrilleTeintes ; Ligne (Reseau) ; Apparition (Parametres) ; GroupeClavier, Chevron,
// Infobulle (Composants) ; Theme (apparence, brut, color, controls, space, Ressort).
Column {
    id: nuancier

    property string libelle
    property var couleurs: []
    property var valeur: null
    property var origine: null
    property var teinteOrigine: null
    property Component glypheOrigine: null
    property string nomOrigine
    property bool ouvert: false
    signal choisi(var valeur)
    signal deplie()

    readonly property var teintes: Theme.brut?.teintes ?? []
    readonly property var visibles: Theme.apparence?.nuancier ?? []
    readonly property real ecart: Theme.apparence?.pastilleEcart ?? 0
    readonly property bool hors: valeur !== origine && !visibles.includes(valeur)
    readonly property alias grille: tenue.item

    // pastilles — pastilles de la rangée, de gauche à droite : l'origine, les dix, le chevron. Entrées : aucune. Sortie : la
    // liste. Une fonction, car aucune notification n'annonce qu'un délégué attendu est enfin construit.
    // Erreurs : aucune. Dépendances : dix.
    function pastilles() { return [pastilleOrigine, ...visibles.map((t, i) => dix.itemAt(i)), pastilleChevron] }

    // couleur — couleur d'une teinte. Entrée : t, en degrés, ou toute autre valeur. Sortie : la couleur, transparente pour
    // une teinte inconnue. Erreurs : aucune. Dépendances : couleurs, teintes.
    function couleur(t) { return couleurs[teintes.indexOf(t)] ?? "transparent" }

    Ligne {
        width: nuancier.width
        libelle: nuancier.libelle
        GroupeClavier {
            orientation: Qt.Horizontal
            // Chaque pastille porte la moitié de l'écart de part et d'autre : la dernière la rend au bord de la carte.
            Layout.rightMargin: -nuancier.ecart / 2
            Row {
                PastilleTeinte {
                    id: pastilleOrigine
                    visible: nuancier.teinteOrigine !== null
                    text: nuancier.nomOrigine
                    couleur: nuancier.couleur(nuancier.teinteOrigine)
                    glyphe: nuancier.glypheOrigine
                    choisie: nuancier.valeur === nuancier.origine
                    onClicked: nuancier.choisi(nuancier.origine)
                }
                Item {
                    visible: pastilleOrigine.visible
                    width: 1 + nuancier.ecart
                    height: pastilleOrigine.height
                    Rectangle {
                        anchors.centerIn: parent
                        width: 1
                        height: Theme.apparence?.pastilleFilet ?? 0
                        color: Theme.color?.borderDefault ?? "transparent"
                    }
                }
                // Placées par leur rang, et non par une Row : construite avec la fenêtre Paramètres, de façon asynchrone,
                // celle-ci range les délégués dans l'ordre de leur arrivée (même défaut qu'Onglets, L2-102).
                Item {
                    width: dix.count * pastilleChevron.width
                    height: pastilleChevron.height
                    Repeater {
                        id: dix
                        model: nuancier.visibles
                        PastilleTeinte {
                            required property int index
                            required property int modelData
                            readonly property int teinte: modelData
                            x: index * width
                            text: qsTr("Teinte %1°").arg(teinte)
                            couleur: nuancier.couleur(teinte)
                            choisie: nuancier.valeur === teinte && nuancier.valeur !== nuancier.origine
                            onClicked: nuancier.choisi(teinte)
                        }
                    }
                }
                PastilleTeinte {
                    id: pastilleChevron
                    text: qsTr("Toutes les teintes")
                    couleur: nuancier.hors ? nuancier.couleur(nuancier.valeur) : Theme.color?.controlRaised ?? "transparent"
                    filet: nuancier.hors ? "transparent" : Theme.controls?.outline ?? "transparent"
                    encre: (nuancier.hors ? Theme.color?.onAccent : Theme.color?.textSecondary) ?? "transparent"
                    choisie: nuancier.hors
                    onClicked: nuancier.ouvert = !nuancier.ouvert
                    glyphe: Component {
                        Chevron {
                            width: Theme.icons?.sizes.dense ?? 0
                            height: width
                            sens: "bas"
                            rotation: 180 * pivot.value
                        }
                    }
                    Ressort { id: pivot; transition: "reveal"; cible: nuancier.ouvert ? 1 : 0 }
                }
            }
        }
    }
    Apparition {
        id: pli
        width: nuancier.width
        montre: nuancier.ouvert
        onProgressionChanged: if (progression === 1) nuancier.deplie()

        Item {
            width: parent.width
            implicitHeight: tenue.height + (Theme.space?.scale[0] ?? 0) + (Theme.space?.scale[2] ?? 0)
            // La grille n'existe que dépliée ou en train de se replier.
            Loader {
                id: tenue
                active: nuancier.ouvert || pli.visible
                x: Theme.space?.scale[2] ?? 0
                y: Theme.space?.scale[0] ?? 0
                width: parent.width - 2 * x
                sourceComponent: GrilleTeintes {
                    couleurs: nuancier.couleurs
                    rang: nuancier.teintes.indexOf(nuancier.valeur)
                    onChoisi: r => nuancier.choisi(nuancier.teintes[r])
                }
            }
        }
    }
    Infobulle { cible: pastilleOrigine; texte: nuancier.nomOrigine }
    Infobulle { cible: pastilleChevron; texte: pastilleChevron.text }
}
