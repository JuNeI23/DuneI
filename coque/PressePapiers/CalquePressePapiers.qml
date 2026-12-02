import QtQuick
import Quickshell
import Quickshell.Wayland
import Quickshell.Hyprland

// CalquePressePapiers — fenêtre de calque de l'historique du presse-papiers (L2-31), créée par FenetrePressePapiers.
// Rôle : PanelWindow ancrée à gauche, en haut et en bas, sur la couche Overlay (elle passe au-dessus d'une fenêtre en
// plein écran), sans zone réservée. Sa taille est constante (toute la hauteur de l'écran ; la largeur du contenu et
// le débord de l'ombre de la forme) : seule la forme qu'elle porte bouge (FormePressePapiers ; D132, D134). Fermée,
// elle est transparente et son masque de saisie est vide : les clics la traversent ; ouverte, le masque couvre le
// corps de la forme. Elle prend le clavier en exclusivité tant que la surface est ouverte ; sa prise du clavier
// (HyprlandFocusGrab), demandée une fois le clavier reçu, la referme au premier clic hors de la forme.
// Entrées : racine, la FenetrePressePapiers (ecran).
// Sorties : aucune ; les touches, le survol et le clic de la forme passent à EtatPressePapiers (touche, survoler,
// choisir) ; EtatPressePapiers.fermer() à la levée de la prise.
// Erreurs : aucune ; sans écran, Quickshell pose la fenêtre sur l'écran par défaut.
// Dépendances : quickshell ≥ 0.3 (PanelWindow, Region, WlrLayershell, HyprlandFocusGrab), Window.active (QtQuick),
// EtatPressePapiers, FormePressePapiers. Le namespace « dunei-presse-papiers » a sa règle de calque générée depuis
// tokens.toml (glass.namespaces).
PanelWindow {
    id: fenetre

    required property QtObject racine

    screen: racine.ecran
    anchors { left: true; top: true; bottom: true }
    // Une surface de largeur nulle n'est pas valide : un pixel avant le chargement des jetons.
    implicitWidth: Math.max(1, Math.ceil(forme.largeurSurface))
    exclusiveZone: 0
    color: "transparent"
    WlrLayershell.layer: WlrLayer.Overlay
    WlrLayershell.namespace: "dunei-presse-papiers"
    WlrLayershell.keyboardFocus: EtatPressePapiers.ouvert ? WlrKeyboardFocus.Exclusive : WlrKeyboardFocus.None
    // Region ne prend que des entiers : le corps est arrondi vers l'extérieur.
    mask: Region {
        x: Math.floor(forme.masque.x)
        y: Math.floor(forme.masque.y)
        width: Math.ceil(forme.masque.width)
        height: Math.ceil(forme.masque.height)
    }

    FormePressePapiers {
        id: forme
        anchors.fill: parent
        entrees: EtatPressePapiers.entrees
        max: EtatPressePapiers.max
        curseur: EtatPressePapiers.curseur
        ecrans: EtatPressePapiers.ecrans
        maintenant: EtatPressePapiers.maintenant
        ouvert: EtatPressePapiers.ouvert
        lu: EtatPressePapiers.lu
        onTouche: cle => EtatPressePapiers.touche(cle)
        onSurvole: rang => EtatPressePapiers.survoler(rang)
        onChoisi: rang => EtatPressePapiers.choisir(rang)
    }

    // Prise du clavier : elle n'est demandée qu'une fois le clavier reçu (fenêtre active). Hyprland, au commit qui
    // rend un calque exclusif, met fin à toute prise en cours, la nôtre comprise : l'attendre ordonne les deux (voir
    // CalqueRaccourcis, L2-28).
    readonly property bool prise: forme.Window.active

    HyprlandFocusGrab {
        windows: [fenetre]
        active: EtatPressePapiers.ouvert && fenetre.prise
        onCleared: EtatPressePapiers.fermer()
    }
}
