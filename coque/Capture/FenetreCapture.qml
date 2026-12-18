import QtQuick
import Quickshell

// FenetreCapture — porteur des fenêtres de calque de la capture d'écran (L2-30).
// Rôle : crée une fenêtre de calque (CalqueCapture) par écran présent, et la suit quand un écran est branché ou
// débranché (Variants sur Quickshell.screens). L'état (mode, sélection, survol) vit dans le singleton EtatCapture.
// Entrées : fenetree, vrai par défaut : faux, aucune fenêtre de calque n'est construite (coque d'essai sous offscreen,
// qui n'en a pas).
// Sorties : aucune. Erreurs : aucune ; un calque indisponible est journalisé par console.warn.
// Dépendances : quickshell ≥ 0.3 (Scope, Variants), CalqueCapture.
Scope {
    id: racine

    property bool fenetree: true

    // Composant du calque, gardé ici : Variants ne le possède pas, et le ramasse-miettes de JavaScript détruirait
    // un composant tenu par une seule variable locale ; l'écran branché suivant ferait alors planter Quickshell.
    property var composant: null

    // Sans modèle ni vrai délégué jusqu'à la fin de la création : un délégué vide évite l'avertissement de Variants.
    Variants { id: calques; delegate: Component { QtObject {} } }

    // La fenêtre de calque vit dans son propre fichier, créé à la demande : sous la plateforme offscreen, le type
    // PanelWindow ne se compile pas, et le nommer ici rendrait ce fichier inchargeable par les coques d'essai. Le
    // modèle n'est lié qu'une fois le délégué posé : Variants ne crée rien sans lui.
    Component.onCompleted: {
        if (!fenetree) return
        const c = Qt.createComponent("CalqueCapture.qml")
        if (c.status !== Component.Ready) return console.warn("capture : calque indisponible : " + c.errorString())
        composant = c
        calques.delegate = c
        calques.model = Qt.binding(() => Quickshell.screens)
    }
}
