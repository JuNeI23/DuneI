import QtQuick
import Quickshell
import Quickshell.Wayland
import Quickshell.Hyprland

// CalqueRaccourcis — fenêtre de calque de l'aide-mémoire des raccourcis (L2-28), créée par FenetreRaccourcis.
// Rôle : PanelWindow ancrée en bas, à gauche et à droite, sur la couche Overlay (elle passe au-dessus d'une fenêtre
// en plein écran), sans zone réservée. Sa taille est constante (toute la largeur de l'écran ; la hauteur du contenu
// et le débord de l'ombre de la forme) : seule la forme qu'elle porte bouge (FormeRaccourcis ; D132, D134). Fermée,
// elle est transparente et son masque de saisie est vide : les clics la traversent ; ouverte, le masque couvre le
// corps de la forme. Elle prend le clavier en exclusivité tant que l'aide-mémoire est ouvert ; sa prise du clavier
// (HyprlandFocusGrab), posée dès que le contenu paraît, le referme au premier clic hors de la forme.
// Entrées : racine, la FenetreRaccourcis (ecran).
// Sorties : aucune ; EtatRaccourcis.fermer() à Échap et à la levée de la prise.
// Erreurs : aucune ; sans écran, Quickshell pose la fenêtre sur l'écran par défaut.
// Dépendances : quickshell ≥ 0.3 (PanelWindow, Region, WlrLayershell, HyprlandFocusGrab), EtatRaccourcis,
// FormeRaccourcis. Le namespace « dunei-raccourcis » a sa règle de calque générée depuis tokens.toml
// (glass.namespaces).
PanelWindow {
    id: fenetre

    required property QtObject racine

    screen: racine.ecran
    anchors { bottom: true; left: true; right: true }
    // Une surface de hauteur nulle n'est pas valide : un pixel avant la première lecture et le chargement des jetons.
    implicitHeight: Math.max(1, Math.ceil(forme.hauteurSurface))
    exclusiveZone: 0
    color: "transparent"
    WlrLayershell.layer: WlrLayer.Overlay
    WlrLayershell.namespace: "dunei-raccourcis"
    WlrLayershell.keyboardFocus: EtatRaccourcis.ouvert ? WlrKeyboardFocus.Exclusive : WlrKeyboardFocus.None
    // Region ne prend que des entiers : le corps est arrondi vers l'extérieur.
    mask: Region {
        x: Math.floor(forme.masque.x)
        y: Math.floor(forme.masque.y)
        width: Math.ceil(forme.masque.width)
        height: Math.ceil(forme.masque.height)
    }

    FormeRaccourcis {
        id: forme
        anchors.fill: parent
        groupes: EtatRaccourcis.groupes
        ouvert: EtatRaccourcis.ouvert
        onFermer: EtatRaccourcis.fermer()
    }

    // La prise ne commence qu'une fois le contenu en train de paraître : au moins une image après l'ouverture, quand
    // le compositeur a reçu le masque et le clavier exclusif du calque. Prise dans la même image que l'ouverture,
    // Hyprland la levait aussitôt (relevé à l'écran). Le fondu dure aussi en mouvement réduit.
    HyprlandFocusGrab {
        windows: [fenetre]
        active: EtatRaccourcis.ouvert && forme.opaciteContenu > 0
        onCleared: EtatRaccourcis.fermer()
    }
}
