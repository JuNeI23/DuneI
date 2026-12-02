import QtQuick
import "../Theme"
import "../Composants"

// ContenuPressePapiers — contenu de l'historique du presse-papiers (L2-31) : en-tête, rangées et pied.
// Rôle : pose, dans les marges pressepapiers.marge, l'en-tête « Presse-papiers » (15 px, weightMedium, textPrimary)
// avec, à droite et sur la même ligne de base, « N dernières copies » (12 px, textTertiary), N tiré de max ; puis la
// zone des rangées, haute de max rangées dont une courante (pressepapiers.rangee et rangeeCourante), réservée même
// avec moins d'entrées ; puis, sous un filet (Separateur), le pied « Entrée Remettre », « Suppr Oublier »,
// « Échap Fermer » (12 px, textTertiary), réparti sur la largeur. Sans entrée, la zone porte une seule ligne grisée,
// « Aucune copie pour l'instant ».
// Les rangées suivent un ListModel synchronisé sur les identifiants des entrées, et non un Repeater lié au tableau :
// une rangée garde son délégué quand une autre part, et son ressort de position la fait remonter en s'animant. La
// position d'une rangée est la somme des rangées au-dessus d'elle, la courante comptant pour rangeeCourante : elle
// suit le même ressort « state » que la hauteur de la rangée qui grandit, et les deux restent jointives.
// Survol : seul un mouvement réel du pointeur (une nouvelle position dans la scène) déplace le curseur. Les rangées
// qui glissent sous un pointeur immobile, à l'ouverture ou quand une rangée part, ne le prennent pas.
// Écarts verticaux, pris dans l'échelle d'espacement : 8 sous l'en-tête, 8 au-dessus et au-dessous du filet.
// Entrées : entrees, max, curseur, ecrans, maintenant (voir EtatPressePapiers).
// Sorties : implicitWidth (pressepapiers.largeur) et implicitHeight, marges comprises, indépendante du nombre
// d'entrées ; rangees, le Repeater des rangées, et vide, le texte de l'état vide (« » s'il y a des entrées), lus par
// les essais ; pointeur(p) ; signaux survole(rang), au mouvement du pointeur sur une rangée, et choisi(rang), relayé
// du clic d'une rangée.
// Erreurs : aucune ; avant le chargement des jetons, la taille est celle du texte seul et les couleurs transparentes.
// Dépendances : RangeePressePapiers, Ressort, Texte, Separateur, Theme (tokens.pressepapiers, typo, space, color).
Item {
    id: contenu

    property var entrees: []
    property int max: 5
    property int curseur: -1
    property var ecrans: []
    property real maintenant: 0
    readonly property alias rangees: rangees
    readonly property string vide: entrees.length ? "" : "Aucune copie pour l'instant"

    readonly property var jetons: Theme.tokens?.pressepapiers
    readonly property var espaces: Theme.space?.scale ?? [0, 0, 0, 0]
    readonly property real interligne: Theme.typo?.lineHeightBody ?? 1
    readonly property real rangee: jetons?.rangee ?? 0
    readonly property real ecart: (jetons?.rangeeCourante ?? 0) - rangee

    // Dernière position du pointeur dans la scène, null avant le premier événement.
    property var dernier: null

    signal survole(int rang)
    signal choisi(int rang)

    implicitWidth: jetons?.largeur ?? 0
    implicitHeight: pile.implicitHeight + 2 * (jetons?.marge ?? 0)

    // synchroniser — aligne le modèle des rangées sur les identifiants des entrées, sans recréer les délégués des
    // entrées qui restent : les absentes sont retirées, les nouvelles insérées, les autres déplacées à leur rang.
    // Entrées : aucune (entrees). Sortie : aucune ; modele change. Erreurs : aucune. Dépendances : modele.
    function synchroniser() {
        const ids = entrees.map(e => e.id)
        for (let i = modele.count - 1; i >= 0; i--) if (!ids.includes(modele.get(i).ident)) modele.remove(i)
        ids.forEach((id, i) => {
            let j = i
            while (j < modele.count && modele.get(j).ident !== id) j++
            if (j === modele.count) modele.insert(i, { ident: id })
            else if (j !== i) modele.move(j, i, 1)
        })
    }

    // pointeur — position du pointeur sur la zone des rangées : si elle a changé depuis le dernier événement, le
    // curseur va à la rangée sous le pointeur. Le premier événement ne fait que retenir la position.
    // Entrée : p, position dans la scène. Sortie : aucune ; survole(rang) sur un mouvement réel au-dessus d'une rangée.
    // Erreurs : aucune ; hors de toute rangée, rien. Dépendances : rangees, zone, dernier.
    function pointeur(p: point) {
        const bouge = dernier !== null && (dernier.x !== p.x || dernier.y !== p.y)
        dernier = p
        if (!bouge) return
        const y = zone.mapFromItem(null, p.x, p.y).y
        for (let i = 0; i < rangees.count; i++) {
            const r = rangees.itemAt(i)
            if (y >= r.y && y < r.y + r.height) return void survole(i)
        }
    }

    onEntreesChanged: synchroniser()
    Component.onCompleted: synchroniser()

    ListModel { id: modele }

    Column {
        id: pile
        x: contenu.jetons?.marge ?? 0
        y: x
        width: contenu.width - 2 * x
        spacing: contenu.espaces[1]

        Item {
            width: parent.width
            implicitHeight: titre.height

            Texte {
                id: titre
                x: contenu.espaces[0]
                text: "Presse-papiers"
                echelon: 3
                moyen: true
                lineHeightMode: Text.FixedHeight
                lineHeight: Math.round(font.pixelSize * contenu.interligne)
            }
            Texte {
                anchors.right: parent.right
                anchors.rightMargin: contenu.espaces[0]
                anchors.baseline: titre.baseline
                text: contenu.max + " dernières copies"
                echelon: 1
                color: Theme.color?.textTertiary ?? "transparent"
            }
        }

        Item {
            id: zone
            width: parent.width
            implicitHeight: contenu.max * contenu.rangee + contenu.ecart

            // onPointChanged — transmet chaque position du pointeur à pointeur. Entrées : aucune (point.scenePosition).
            // Sortie : aucune. Erreurs : aucune. Dépendances : pointeur.
            HoverHandler { onPointChanged: if (hovered) contenu.pointeur(point.scenePosition) }

            Texte {
                x: contenu.espaces[0]
                height: contenu.rangee
                verticalAlignment: Text.AlignVCenter
                text: contenu.vide
                color: Theme.color?.textTertiary ?? "transparent"
                opacity: fonduVide.value
                Ressort { id: fonduVide; transition: "state"; nature: "fondu"; cible: contenu.vide ? 1 : 0 }
            }

            Repeater {
                id: rangees
                model: modele

                RangeePressePapiers {
                    id: rangee
                    required property string ident
                    required property int index
                    width: zone.width
                    entree: contenu.entrees.find(e => e.id === ident) ?? ({})
                    rang: index
                    courante: contenu.curseur === index
                    ecrans: contenu.ecrans
                    maintenant: contenu.maintenant
                    y: position.value
                    onChoisi: contenu.choisi(index)

                    Ressort {
                        id: position
                        transition: "state"
                        cible: rangee.index * contenu.rangee
                               + (contenu.curseur >= 0 && contenu.curseur < rangee.index ? contenu.ecart : 0)
                    }
                }
            }
        }

        Separateur { width: parent.width }

        Item {
            width: parent.width
            implicitHeight: Math.round((Theme.typo?.scale[1] ?? 0) * contenu.interligne)

            Repeater {
                model: ["Entrée Remettre", "Suppr Oublier", "Échap Fermer"]

                // Un repère du pied : le premier à gauche, le deuxième au centre, le dernier à droite.
                Texte {
                    required property string modelData
                    required property int index
                    x: index === 0 ? contenu.espaces[0]
                       : index === 1 ? (parent.width - width) / 2 : parent.width - width - contenu.espaces[0]
                    text: modelData
                    echelon: 1
                    color: Theme.color?.textTertiary ?? "transparent"
                    lineHeightMode: Text.FixedHeight
                    lineHeight: Math.round(font.pixelSize * contenu.interligne)
                }
            }
        }
    }
}
