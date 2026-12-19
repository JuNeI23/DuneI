import QtQuick
import "Ecrans"

// CalqueTemoin — tient lieu de CalqueIdentifier dans la coque d'essai des écrans : aucune fenêtre, une ligne au journal.
// Entrée : modelData, l'écran ({ name }). Sortie : « essai : calque <écran> <numéro> » à la construction, « essai :
// calque retiré <écran> » à la destruction. Erreurs : aucune. Dépendances : EtatEcrans (numeros).
QtObject {
    required property var modelData
    readonly property string nom: modelData.name
    Component.onCompleted: console.info("essai : calque " + nom + " " + EtatEcrans.numeros[nom])
    Component.onDestruction: console.info("essai : calque retiré " + nom)
}
