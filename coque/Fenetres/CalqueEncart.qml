import QtQuick
import Quickshell
import Quickshell.Wayland
import "../Theme"
import "../Composants"
import "zones.js" as Zones

// CalqueEncart — fenêtre de calque de l'encart des pastilles sur un écran (L2-42), créée par FenetresEcran.
// Rôle : PanelWindow ancrée aux quatre bords, sur la couche Overlay, sans zone réservée, transparente, de taille
// constante et jamais retirée (D132). Quand la fenêtre visée par EtatFenetres est sur son écran, elle pose une plaque
// de verre (Surface surfaceRaised, glass.e3, radius.control) au coin haut gauche de cette fenêtre, les disques au
// retrait space.scale[2] du coin, et ne prend le pointeur que sur la plaque ; sinon son masque est vide. La plaque
// paraît et s'efface au ressort overlay (opacité, échelle de 0,96 à 1) ; en mouvement réduit, en fondu seul. Elle garde
// sa dernière place et son dernier glyphe pendant qu'elle s'efface. Les pastilles sont toujours en couleur (inactif
// faux) et agissent sur la fenêtre visée, quelle que soit la fenêtre active ; le calque ne prend jamais le clavier.
// Entrées : modelData, l'écran (Quickshell.screens, par FenetresEcran) ; EtatFenetres (fenetreCible, ecrans, jetons).
// Sorties : une fenêtre de calque au namespace « dunei-encart », floutée par sa règle de verre (glass.namespaces) ;
//           ici, vrai quand l'encart est affiché sur cet écran ; place, coin local de la plaque ; glyphe.
// Erreurs : aucune ; un écran inconnu d'EtatFenetres n'affiche rien.
// Dépendances : quickshell ≥ 0.3 (PanelWindow, Region, WlrLayershell), Theme (radius.control, mouvementReduit),
//           Composants (Surface, Pastilles), Ressort, EtatFenetres, zones.js (encart, glyphe).
PanelWindow {
    id: calque

    required property var modelData
    readonly property var ecran: EtatFenetres.ecrans.find(e => e.nom === (modelData?.name ?? "")) ?? null
    readonly property var fenetre: EtatFenetres.fenetreCible
    readonly property bool ici: fenetre !== null && ecran !== null && fenetre.bureau === ecran.bureau
    property var place: ({ x: 0, y: 0 })
    property string glyphe: "detacher"

    // poser — retient la place et le glyphe de la fenêtre visée, tant qu'elle est sur cet écran. La condition est relue
    // sur fenetre et ecran eux-mêmes : à la disparition de la cible, ce gestionnaire peut s'exécuter avant que la liaison
    // de ici soit réévaluée. Entrées : aucune. Sortie : aucune. Erreurs : aucune.
    // Dépendances : zones.js (encart, glyphe), EtatFenetres.jetons.
    function poser() {
        if (!fenetre || !ecran || !EtatFenetres.jetons || fenetre.bureau !== ecran.bureau) return
        place = Zones.encart(fenetre, ecran, EtatFenetres.jetons)
        glyphe = Zones.glyphe(fenetre)
    }
    onIciChanged: poser()
    onFenetreChanged: poser()
    onEcranChanged: poser()

    screen: modelData
    anchors { left: true; top: true; right: true; bottom: true }
    exclusionMode: ExclusionMode.Ignore
    color: "transparent"
    mask: Region { x: plaque.x; y: plaque.y; width: calque.ici ? plaque.width : 0; height: calque.ici ? plaque.height : 0 }
    WlrLayershell.layer: WlrLayer.Overlay
    WlrLayershell.namespace: "dunei-encart"
    WlrLayershell.keyboardFocus: WlrKeyboardFocus.None

    Ressort { id: apparition; transition: "overlay"; nature: "fondu"; cible: calque.ici ? 1 : 0 }
    Ressort { id: montee; transition: "overlay"; cible: calque.ici ? 1 : 0 }

    Surface {
        id: plaque
        readonly property real marge: EtatFenetres.jetons?.marge ?? 0
        x: calque.place.x
        y: calque.place.y
        width: pastilles.implicitWidth + 2 * marge
        height: pastilles.implicitHeight + 2 * marge
        role: "surfaceRaised"
        verre: true
        radius: Theme.radius?.control ?? 0
        visible: apparition.value > 0
        opacity: apparition.value
        scale: Theme.mouvementReduit ? 1 : 0.96 + 0.04 * montee.value

        // onHoveredChanged — rapporte l'entrée et la sortie de la plaque à EtatFenetres. Entrées : aucune.
        // Sortie : aucune. Erreurs : aucune. Dépendances : EtatFenetres.survolEncart.
        HoverHandler { onHoveredChanged: EtatFenetres.survolEncart(hovered) }

        Pastilles {
            id: pastilles
            x: plaque.marge
            y: plaque.marge
            inactif: false
            orange: calque.glyphe
            onFermer: EtatFenetres.agir("fermer")
            onReduire: EtatFenetres.agir("flottant")
            onAgrandir: EtatFenetres.agir("agrandir")
        }
    }
}
