import QtQuick
import Quickshell
import Quickshell.Io
import "ecrans.js" as Ecrans

// Coque d'essai des écrans, sans aucune fenêtre.
// Rôle : expose par IPC (cible « essai ») les fonctions pures de ecrans.js, pour que tests/test_ecrans.py les éprouve
// dans un vrai Quickshell.
// Entrées : commandes IPC ci-dessous. Sorties : résultats IPC ; journal « ecrans : prêt ».
// Erreurs : voir appeler. Dépendances : quickshell ≥ 0.3 (Quickshell.Io), ecrans.js (lien essai/ecrans.js, car
// Quickshell ne suit pas les imports hors du dossier de la coque).
ShellRoot {
    Component.onCompleted: console.log("ecrans : prêt")

    IpcHandler {
        target: "essai"

        // appeler — appelle une fonction exportée de ecrans.js.
        // Entrées : fonction, son nom ; argumentsJson, un objet JSON {"args": [...]}.
        // Sortie : le résultat en JSON, ou « erreur : <message> ». Erreurs : nom de fonction inconnu, JSON invalide
        // (même forme de retour). Dépendances : Ecrans.
        function appeler(fonction: string, argumentsJson: string): string {
            try {
                return JSON.stringify(Ecrans[fonction](...JSON.parse(argumentsJson).args))
            } catch (e) {
                return "erreur : " + e.message
            }
        }
    }
}
