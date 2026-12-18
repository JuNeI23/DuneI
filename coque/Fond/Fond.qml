import QtQuick
import Quickshell
import Quickshell.Wayland
import "../Theme"

// Fond — le calque du fond d'écran, posé sur chaque écran sous toutes les autres fenêtres (L2-27).
// Rôle : fenêtre de calque plein écran, au niveau Background, qui contient l'Affichage. Elle ne réserve aucune place et
// ne prend jamais le focus clavier. Elle prend le pointeur sur tout l'écran (masque plein) : sous les fenêtres, elle ne
// le reçoit que dans les gouttières et sur un bureau vide, et rapporte sa position globale, d'où l'encart des
// pastilles de fenêtre se révèle (L2-42). Sa couleur est l'aplat du bureau, qui se voit tant qu'aucune image n'est
// posée. Aucune animation d'apparition : la règle de calque générée l'en prive.
// Entrées : modelData, l'écran que lui donne le Variants de la coque (obligatoire) ; Theme.bureau.
// Sorties : une fenêtre de calque au namespace « dunei-fond » (le jeton [bureau].namespace, accordé par un test) ;
// signal survol(gx, gy), la position du pointeur sur le fond en coordonnées logiques globales, à chaque mouvement ;
// signal quitte(), quand le pointeur quitte le fond.
// Erreurs : sans jeton de thème, la fenêtre est transparente ; l'image absente ou illisible se signale dans Affichage.
// Dépendances : quickshell ≥ 0.3 (PanelWindow, WlrLayershell, QsWindow.devicePixelRatio, le rapport réel de la
// fenêtre, non l'échelle entière de la sortie), HoverHandler, Affichage, Theme.
PanelWindow {
    id: surface

    required property var modelData

    signal survol(real gx, real gy)
    signal quitte()

    screen: modelData
    anchors { top: true; bottom: true; left: true; right: true }
    exclusionMode: ExclusionMode.Ignore
    color: Theme.bureau?.fond ?? "transparent"
    WlrLayershell.namespace: "dunei-fond"
    WlrLayershell.layer: WlrLayer.Background
    WlrLayershell.keyboardFocus: WlrKeyboardFocus.None

    Affichage {
        anchors.fill: parent
        echelle: surface.devicePixelRatio

        // onPointChanged, onHoveredChanged — rapportent la position globale du pointeur sur le fond, puis sa sortie.
        // Entrées : aucune. Sortie : signaux survol et quitte. Erreurs : aucune. Dépendances : modelData (x, y).
        HoverHandler {
            onPointChanged: if (hovered) surface.survol(surface.modelData.x + point.position.x,
                                                       surface.modelData.y + point.position.y)
            onHoveredChanged: if (!hovered) surface.quitte()
        }
    }
}
