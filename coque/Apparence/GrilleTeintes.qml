import QtQuick
import "../Theme"
import "../Composants"

// GrilleTeintes — toutes les teintes en petites cases, sous la rangée d'un Nuancier (page Apparence, L4-11).
// Rôle : un seul contrôle, et non soixante-douze, pour que le dépliement soit immédiat : les cases ne sont que des
// rectangles, et deux anneaux glissent d'une case à l'autre, le neutre sur la case choisie, l'autre, à l'accent, sur la
// case visée par la souris ou le clavier. Le jour entre deux cases appartient à la case qui le précède : aucun clic perdu.
// Entrées : couleurs, une couleur par teinte ; rang, celui de la case choisie, -1 si aucune ne l'est ; width.
// Sorties : choisi(rang), au clic, à Espace ou à Entrée ; vise, le rang de la case visée, anneau, celui de la case où
// est l'anneau neutre, et sousCurseur, lus par les essais.
// Erreurs : aucune ; avant le chargement des jetons, la grille est de hauteur nulle.
// Clavier : un seul arrêt de tabulation, qui commence sur la case choisie ; les quatre flèches la parcourent, sans boucle.
// Dépendances : Theme (apparence, radius, color, ColorSpring, Ressort), Etat.
Item {
    id: grille

    property var couleurs: []
    property int rang: -1
    signal choisi(int rang)

    property int vise: 0
    readonly property int colonnes: Theme.apparence?.grilleColonnes ?? 1
    readonly property real ecart: Theme.apparence?.grilleEcart ?? 0
    readonly property real cote: Math.max(0, (width - (colonnes - 1) * ecart) / colonnes)
    readonly property bool hovered: survol.hovered
    readonly property bool down: tape.pressed
    // Un clic ne donne pas le focus : activeFocus ne vient que du clavier.
    readonly property bool visualFocus: activeFocus
    readonly property alias sousCurseur: etat.sousCurseur
    readonly property alias anneau: marque.place

    implicitHeight: Math.ceil(couleurs.length / colonnes) * (cote + ecart) - ecart
    activeFocusOnTab: true
    Accessible.role: Accessible.ColorChooser
    onActiveFocusChanged: if (activeFocus && rang >= 0) vise = rang

    // sous — rang de la case sous un point. Entrée : p, un point de la grille. Sortie : le rang, borné à la grille.
    // Erreurs : aucune. Dépendances : colonnes, cote, ecart.
    function sous(p) {
        const pas = cote + ecart, borne = (v, n) => Math.max(0, Math.min(n - 1, Math.floor(v / pas)))
        return Math.min(couleurs.length - 1, borne(p.y, Math.ceil(couleurs.length / colonnes)) * colonnes + borne(p.x, colonnes))
    }

    Keys.onPressed: event => {
        if (event.modifiers & (Qt.ControlModifier | Qt.AltModifier | Qt.MetaModifier)) return
        const pas = { [Qt.Key_Left]: -1, [Qt.Key_Right]: 1, [Qt.Key_Up]: -colonnes, [Qt.Key_Down]: colonnes }[event.key]
        event.accepted = pas !== undefined || [Qt.Key_Return, Qt.Key_Enter, Qt.Key_Space].includes(event.key)
        if (pas !== undefined) { if (couleurs[vise + pas] !== undefined) vise += pas }
        else if (event.accepted) choisi(vise)
    }
    HoverHandler {
        id: survol
        cursorShape: Qt.PointingHandCursor
        onPointChanged: if (hovered) grille.vise = grille.sous(point.position)
    }
    TapHandler { id: tape; onTapped: p => grille.choisi(grille.sous(p.position)) }
    Etat { id: etat; controle: grille; suitCurseur: true; peintFond: false; peintTexte: false }

    Repeater {
        model: grille.couleurs.length
        Rectangle {
            required property int index
            x: index % grille.colonnes * (grille.cote + grille.ecart)
            y: Math.floor(index / grille.colonnes) * (grille.cote + grille.ecart)
            width: grille.cote
            height: width
            radius: Theme.radius?.small ?? 0
            color: teinte.value
            ColorSpring { id: teinte; target: grille.couleurs[parent.index] ?? "transparent" }
        }
    }

    // Anneau — cadre d'une case, qui glisse vers celle de son rang et fond quand il n'en a plus. Entrées : place, le rang ;
    // montre ; allure, la transition du glissement. Sortie : aucune. Erreurs : aucune.
    // Dépendances : grille (cote, ecart, colonnes), Theme (apparence, radius, Ressort).
    component Anneau: Rectangle {
        id: anneau
        property int place: 0
        property bool montre: false
        property string allure: "state"
        readonly property real bord: (Theme.apparence?.anneau ?? 0) + (Theme.apparence?.grilleRetrait ?? 0)

        // poser — met l'anneau sur sa case sans glissement : à son apparition et quand la grille change de taille.
        // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : rx, ry.
        function poser() { rx.poser(); ry.poser() }

        x: rx.value - bord
        y: ry.value - bord
        width: grille.cote + 2 * bord
        height: width
        radius: (Theme.radius?.small ?? 0) + bord
        color: "transparent"
        opacity: presence.value
        border.width: Theme.apparence?.anneau ?? 0
        onMontreChanged: if (montre) Qt.callLater(poser)

        Ressort { id: rx; transition: anneau.allure; cible: anneau.place % grille.colonnes * (grille.cote + grille.ecart) }
        Ressort { id: ry; transition: anneau.allure; cible: Math.floor(anneau.place / grille.colonnes) * (grille.cote + grille.ecart) }
        Ressort { id: presence; transition: "state"; nature: "fondu"; cible: anneau.montre ? 1 : 0 }
        Connections { target: grille; function onCoteChanged() { Qt.callLater(anneau.poser) } }
    }

    Anneau {
        id: marque
        // Le rang -1 garde la dernière place : l'anneau s'y éteint au lieu de filer vers la première case.
        Component.onCompleted: place = Math.max(0, grille.rang)
        Connections { target: grille; function onRangChanged() { if (grille.rang >= 0) marque.place = grille.rang } }
        montre: grille.rang >= 0
        allure: "reveal"
        border.color: Theme.color?.textSecondary ?? "transparent"
    }
    Anneau {
        place: grille.vise
        montre: grille.sousCurseur
        border.color: Theme.color?.accentStandalone ?? "transparent"
    }
}
