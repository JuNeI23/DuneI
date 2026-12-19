import QtQuick
import Quickshell

// FenetreIdentifier — porteur des calques d'« Identifier », qui affichent sur chaque écran son numéro (L2-102).
// Rôle : le temps de l'affichage (EtatEcrans.numeros non vide), crée un CalqueIdentifier par écran présent ; hors de ce
// temps, aucune fenêtre n'existe.
// Entrées : ecrans, la liste des écrans (Quickshell.screens par défaut) ; calque, l'URL du calque : les essais y mettent un
// témoin, faute de fenêtre de calque sous offscreen.
// Sorties : aucune. Erreurs : un calque indisponible est journalisé par console.warn.
// Dépendances : quickshell ≥ 0.3 (Scope, Variants), EtatEcrans (numeros), CalqueIdentifier.
Scope {
    id: porteur

    property var ecrans: Quickshell.screens
    property url calque: Qt.resolvedUrl("CalqueIdentifier.qml")

    // Composant du calque, gardé ici : Variants ne le possède pas, et le ramasse-miettes le détruirait (D388).
    property var composant: null

    Variants { id: calques; delegate: Component { QtObject {} } }

    // Créé à la demande, comme celui du pointeur : PanelWindow ne se compile pas sous offscreen. Le modèle n'est lié
    // qu'une fois le délégué posé.
    Component.onCompleted: {
        const c = Qt.createComponent(calque)
        if (c.status !== Component.Ready) return console.warn("identifier : calque indisponible : " + c.errorString())
        composant = c
        calques.delegate = c
        calques.model = Qt.binding(() => Object.keys(EtatEcrans.numeros).length ? porteur.ecrans : [])
    }
}
