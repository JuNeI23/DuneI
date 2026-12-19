import QtQuick
import QtQuick.Layouts
import "../Theme"

// DialogueModal — question posée dans une fenêtre de la coque, qui suspend son travail jusqu'à la réponse (L2-102).
// Rôle : bible, « Dialogue modal » (E3, overlay + surface + field + interactive) et « Deux familles d'overlay » : un
// overlay d'attention qui ne voile que sa fenêtre parente, jamais l'écran. Déclaré n'importe où dans la fenêtre, il se
// pose sur l'élément racine de celle-ci (fenetre), la couvre d'un voile render.scrim qui absorbe le pointeur, et
// centre une carte Surface surfaceRaised (e3) au rayon radius.panel, centrée comme la maquette : contenu libre (visuel),
// titre, texte et deux Bouton, le neutre puis le principal. Échap émet neutre, Entrée émet principal, quel que soit le
// bouton focalisé ; la tabulation reste prisonnière des deux boutons. À l'ouverture, le focus va au bouton principal ;
// à la fermeture, il revient à l'élément qui l'avait avant. Voile et carte apparaissent et disparaissent au ressort
// de la transition overlay, en fondu (presence), la carte grandissant de 96 % à 100 %.
// Entrées : ouvert, vrai pour montrer le dialogue ; titre ; texte ; libelleNeutre et libellePrincipal, textes des
//           boutons ; visuel (propriété par défaut), éléments posés au-dessus du titre ; fenetre, élément
//           racine de la fenêtre qui le porte, déduit à la construction s'il n'est pas donné.
// Sorties : signaux neutre() et principal() — l'appelant décide de fermer (ouvert = false) ; presence, valeur
//           du ressort d'apparition (0 à 1) ; voile, boutonNeutre et boutonPrincipal, lus par les essais.
// Erreurs : aucune ; avant le chargement des tokens, voile et carte restent transparents et les cotes nulles.
// Dépendances : QtQuick.Layouts, Theme (render.scrim, radius, space, Ressort), Surface, Texte, Bouton.
// Choix : le clic sur le voile ne ferme pas le dialogue, car la question attend une décision explicite ; les touches
//         passent par des Shortcut de fenêtre, servis avant le bouton focalisé, pour qu'Entrée vise toujours le
//         principal.
Item {
    id: dialogue

    property bool ouvert: false
    property string titre
    property string texte
    property string libelleNeutre
    property string libellePrincipal
    property Item fenetre: null
    default property alias visuel: contenu.data
    readonly property real presence: apparition.value
    readonly property alias voile: voile
    readonly property alias boutonNeutre: neutreB
    readonly property alias boutonPrincipal: principalB
    // Élément qui avait le focus avant l'ouverture, rendu à la fermeture.
    property Item precedent: null

    signal neutre()
    signal principal()

    // racine — élément racine de l'arbre qui porte le dialogue, par remontée des parents.
    // Entrées : aucune. Sortie : l'ancêtre sans parent (la racine de la fenêtre), ou le parent déclaré s'il n'y en a
    // pas d'autre. Erreurs : aucune. Dépendances : aucune.
    // Choix : lue une fois construit, par la chaîne des parents ; Window.contentItem n'est pas encore résolu à ce
    // moment, et une liaison parent: fenetre vaudrait null au départ et sortirait le dialogue de sa fenêtre.
    function racine() {
        let r = parent
        while (r && r.parent) r = r.parent
        return r
    }

    Component.onCompleted: { fenetre = fenetre ?? racine(); parent = fenetre }
    onFenetreChanged: if (fenetre) parent = fenetre
    anchors.fill: parent
    z: 1000
    visible: ouvert || presence > 0
    enabled: ouvert

    onOuvertChanged: {
        if (ouvert) {
            precedent = Window.activeFocusItem
            // Différé : enabled et visible, liés à ouvert, ne sont peut-être pas encore à jour dans ce gestionnaire.
            Qt.callLater(() => { if (ouvert) principalB.forceActiveFocus(Qt.OtherFocusReason) })
        } else if (precedent) {
            precedent.forceActiveFocus(Qt.OtherFocusReason)
            precedent = null
        }
    }

    Ressort { id: apparition; transition: "overlay"; nature: "fondu"; cible: dialogue.ouvert ? 1 : 0 }

    Shortcut { sequences: ["Escape"]; enabled: dialogue.ouvert; onActivated: dialogue.neutre() }
    // Sans répétition : une Entrée encore tenue, du choix qui a ouvert le dialogue, ne le confirme pas.
    Shortcut { sequences: ["Return", "Enter"]; autoRepeat: false; enabled: dialogue.ouvert; onActivated: dialogue.principal() }

    Rectangle {
        id: voile
        anchors.fill: parent
        color: Theme.render?.scrim ?? "transparent"
        opacity: dialogue.presence

        MouseArea { anchors.fill: parent; hoverEnabled: true; acceptedButtons: Qt.AllButtons }
    }

    Surface {
        id: carte

        readonly property real marge: Theme.space?.scale[4] ?? 0

        role: "surfaceRaised"
        radius: Theme.radius?.panel ?? 0
        anchors.centerIn: parent
        width: Math.min(360, parent.width - 2 * marge)
        height: colonne.implicitHeight + 2 * marge
        opacity: dialogue.presence
        scale: 0.96 + 0.04 * dialogue.presence

        ColumnLayout {
            id: colonne
            anchors { fill: parent; margins: carte.marge }
            spacing: Theme.space?.scale[2] ?? 0

            Item {
                id: contenu
                Layout.alignment: Qt.AlignHCenter
                implicitWidth: childrenRect.width
                implicitHeight: childrenRect.height
                visible: children.length > 0
            }
            ColumnLayout {
                spacing: Theme.space?.scale[0] ?? 0
                Texte {
                    Layout.fillWidth: true
                    text: dialogue.titre
                    echelon: 3
                    moyen: true
                    wrapMode: Text.Wrap
                    horizontalAlignment: Text.AlignHCenter
                }
                Texte {
                    Layout.fillWidth: true
                    visible: text !== ""
                    text: dialogue.texte
                    tabulaire: true
                    wrapMode: Text.Wrap
                    horizontalAlignment: Text.AlignHCenter
                    color: Theme.color?.textSecondary ?? "transparent"
                }
            }
            RowLayout {
                Layout.alignment: Qt.AlignHCenter
                spacing: Theme.space?.scale[1] ?? 0

                Bouton {
                    id: neutreB
                    text: dialogue.libelleNeutre
                    KeyNavigation.tab: principalB
                    KeyNavigation.backtab: principalB
                    onClicked: dialogue.neutre()
                }
                Bouton {
                    id: principalB
                    text: dialogue.libellePrincipal
                    KeyNavigation.tab: neutreB
                    KeyNavigation.backtab: neutreB
                    onClicked: dialogue.principal()
                }
            }
        }
    }
}
