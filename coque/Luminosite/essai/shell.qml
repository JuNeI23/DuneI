import QtQuick
import Quickshell
import Quickshell.Io
import "luminosite.js" as Luminosite

// Coque d'essai de la logique de la luminosité, sans aucune fenêtre.
// Rôle : expose par IPC (cible « essai ») les fonctions pures de luminosite.js, pour que tests/test_luminosite.py
// les éprouve dans un vrai Quickshell. La cible « luminosite » est réservée au singleton de production.
// Entrées : commande IPC appeler <fonction> <{"args": [...]} en JSON>. Sortie : le résultat encodé en JSON, ou
// « erreur : <message> » si la fonction lève. Erreurs : nom de fonction inconnu, JSON invalide (même forme de
// retour). Dépendances : quickshell ≥ 0.3 (Quickshell.Io), luminosite.js (lien essai/luminosite.js, car Quickshell
// ne suit pas les imports hors du dossier de la coque).
ShellRoot {
    Component.onCompleted: console.log("luminosite : prêt")

    IpcHandler {
        target: "essai"

        // appeler — appelle une fonction exportée de luminosite.js.
        // Entrées : fonction, son nom ; argumentsJson, un objet JSON {"args": [...]}.
        // Sortie : le résultat en JSON, ou « erreur : <message> ». Erreurs : voir ci-dessus.
        // Dépendances : Luminosite.
        function appeler(fonction: string, argumentsJson: string): string {
            try {
                return JSON.stringify(Luminosite[fonction](...JSON.parse(argumentsJson).args))
            } catch (e) {
                return "erreur : " + e.message
            }
        }
    }
}
