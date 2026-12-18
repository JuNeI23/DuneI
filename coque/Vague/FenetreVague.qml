import QtQuick
import Quickshell
import "../Fenetres"
import "vague.js" as Logique

// FenetreVague — porteur des fenêtres de calque de la vague jour/nuit (L2-86).
// Rôle : crée une fenêtre de calque (CalqueVague) par écran présent, et la suit quand un écran est branché ou débranché
// (Variants sur Quickshell.screens) ; tient à jour la liste des écrans qui gèlent (EtatVague.ecransAttendus) : tous,
// sauf ceux dont le bureau affiché porte une fenêtre en plein écran vrai, qui basculent sans vague.
// Entrées : fenetree, vrai par défaut : faux, aucune fenêtre de calque n'est construite et aucun écran n'est attendu
// (coque d'essai sous offscreen). Sorties : aucune. Erreurs : aucune ; un calque indisponible est journalisé par
// console.warn. Dépendances : quickshell ≥ 0.3 (Scope, Variants), CalqueVague, EtatVague, EtatFenetres, vague.js.
Scope {
    id: racine

    property bool fenetree: true

    // Composant du calque, gardé ici : Variants ne le possède pas, et le ramasse-miettes de JavaScript détruirait
    // un composant tenu par une seule variable locale ; l'écran branché suivant ferait alors planter Quickshell.
    property var composant: null

    // Sans modèle ni vrai délégué jusqu'à la fin de la création : un délégué vide évite l'avertissement de Variants.
    Variants { id: calques; delegate: Component { QtObject {} } }

    // La fenêtre de calque vit dans son propre fichier, créé à la demande, comme celle de la capture : sous la
    // plateforme offscreen, le type PanelWindow ne se compile pas.
    Component.onCompleted: {
        if (!fenetree) return
        EtatVague.ecransAttendus = Qt.binding(() => Logique.ecransSansPleinEcran(EtatFenetres.ecrans, EtatFenetres.fenetres))
        const c = Qt.createComponent("CalqueVague.qml")
        if (c.status !== Component.Ready) return console.warn("vague : calque indisponible : " + c.errorString())
        composant = c
        calques.delegate = c
        calques.model = Qt.binding(() => Quickshell.screens)
    }
}
