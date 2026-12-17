import QtQuick
import Quickshell
import Quickshell.Io
import "maj.js" as Maj
import "Maj"

// Coque d'essai de l'avis des mises à jour, sans aucune fenêtre.
// Rôle : expose par IPC (cible « essai ») les fonctions pures de maj.js et le singleton EtatMaj, pointé vers
// <dossier>/maj.json, où <dossier> vaut DUNEI_TOKENS_DIR, pour que tests/test_maj.py les éprouve dans un vrai Quickshell.
// Entrées : DUNEI_TOKENS_DIR ; commandes IPC ci-dessous. Sorties : résultats IPC ; journal « maj : prêt ».
// Erreurs : voir appeler. Dépendances : quickshell ≥ 0.3 (Quickshell.Io), maj.js, module Maj (liens essai/maj.js,
// essai/Maj et essai/Theme, car Quickshell ne suit pas les imports hors du dossier de la coque).
ShellRoot {
    readonly property string dossier: Quickshell.env("DUNEI_TOKENS_DIR")

    Component.onCompleted: {
        EtatMaj.source = dossier + "/maj.json"
        console.log("maj : prêt")
    }

    IpcHandler {
        target: "essai"

        // appeler — appelle une fonction exportée de maj.js.
        // Entrées : fonction, son nom ; argumentsJson, un objet JSON {"args": [...]}.
        // Sortie : le résultat en JSON, ou « erreur : <message> ». Erreurs : nom de fonction inconnu, JSON invalide
        // (même forme de retour). Dépendances : Maj.
        function appeler(fonction: string, argumentsJson: string): string {
            try {
                return JSON.stringify(Maj[fonction](...JSON.parse(argumentsJson).args))
            } catch (e) {
                return "erreur : " + e.message
            }
        }

        // etat — état du singleton. Entrées : aucune. Sortie : JSON { nombre, sensibles, visible }. Erreurs : aucune.
        // Dépendances : EtatMaj.
        function etat(): string {
            return JSON.stringify({ nombre: EtatMaj.nombre, sensibles: EtatMaj.sensibles, visible: EtatMaj.visible })
        }

        // fixerMaintenant — fixe l'horloge de la règle, comme la minuterie au réveil d'une veille.
        // Entrée : iso, la date voulue. Sortie : aucune. Erreurs : aucune. Dépendances : EtatMaj.
        function fixerMaintenant(iso: string): void { EtatMaj.maintenant = new Date(iso) }
    }
}
