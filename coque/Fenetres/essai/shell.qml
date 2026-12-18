import QtQuick
import Quickshell
import Quickshell.Io
import "Fenetres/zones.js" as Zones

// Coque d'essai du calcul des zones de révélation des pastilles (L2-42), sans aucune fenêtre.
// Rôle : expose par IPC (cible « essai ») les fonctions pures de zones.js, pour que tests/test_fenetres.py les éprouve
// dans un vrai Quickshell.
// Entrée : commande IPC essai calcul <fonction> <{"args": [...]} en JSON>.
// Sortie : le résultat encodé en JSON, ou « erreur : <message> » si la fonction lève.
// Erreurs : nom de fonction inconnu ou JSON invalide (même forme de retour).
// Dépendances : quickshell ≥ 0.3 (Quickshell.Io), zones.js (lien dans essai/Fenetres/, car Quickshell ne suit pas les
// imports hors du dossier de la coque).
ShellRoot {
    Component.onCompleted: console.log("essai : prêt")

    IpcHandler {
        target: "essai"

        // calcul — appelle une fonction exportée de zones.js.
        // Entrées : nom, le nom de la fonction ; json, un objet JSON {"args": [...]}.
        // Sortie : le résultat en JSON, ou « erreur : <message> ». Erreurs : voir ci-dessus. Dépendances : Zones.
        function calcul(nom: string, json: string): string {
            try {
                return JSON.stringify(Zones[nom](...JSON.parse(json).args))
            } catch (e) {
                return "erreur : " + e.message
            }
        }
    }
}
