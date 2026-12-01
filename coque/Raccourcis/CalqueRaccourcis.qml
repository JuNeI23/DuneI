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
// (HyprlandFocusGrab), demandée une fois le clavier reçu, le referme au premier clic hors de la forme.
// Entrées : racine, la FenetreRaccourcis (ecran).
// Sorties : aucune ; EtatRaccourcis.fermer() à Échap et à la levée de la prise.
// Erreurs : aucune ; sans écran, Quickshell pose la fenêtre sur l'écran par défaut.
// Dépendances : quickshell ≥ 0.3 (PanelWindow, Region, WlrLayershell, HyprlandFocusGrab), Window.active
// (QtQuick), EtatRaccourcis, FormeRaccourcis. Le namespace « dunei-raccourcis » a sa règle de calque générée depuis
// tokens.toml (glass.namespaces).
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

    // Prise du clavier : elle n'est demandée qu'une fois le clavier reçu (fenêtre active). Le clavier exclusif est un
    // état de surface, appliqué par Hyprland au commit de l'image suivante ; la demande de prise, elle, part aussitôt.
    // Or Hyprland, au commit qui rend un calque exclusif, met fin à toute prise en cours (setGrab(nullptr),
    // src/desktop/view/LayerSurface.cpp, v0.57.2), la nôtre comprise : posée dans le même tour que l'ouverture, elle
    // était levée aussitôt. Le clavier n'arrive (wl_keyboard.enter) qu'après ce commit : l'attendre ordonne les deux.
    readonly property bool prise: forme.Window.active

    HyprlandFocusGrab {
        windows: [fenetre]
        active: EtatRaccourcis.ouvert && fenetre.prise
        onCleared: EtatRaccourcis.fermer()
    }
}
