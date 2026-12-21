import QtQuick
import Quickshell
import Quickshell.Io
import "Composants"
import "Composants/usage.js" as Usage
import "Emojis/emojis.js" as Logique

// Coque d'essai de la logique du sélecteur d'émojis, sans aucune fenêtre.
// Rôle : expose par IPC (cible « essai ») les fonctions pures d'emojis.js et d'usage.js, et une MemoireUsage, pour que
// tests/test_emojis.py (LogiqueTest) les éprouve dans un vrai Quickshell.
// Entrées : commande IPC appeler <fonction> <{"args": [...]} en JSON>, où l'argument « @emojis » désigne les émojis du
// catalogue et « @categories » ses catégories ; commande IPC noter <caractère>. Sortie : le résultat encodé en JSON,
// ou « erreur : <message> » si la fonction lève. Erreurs : nom de fonction inconnu, JSON invalide (même forme de
// retour). Dépendances : quickshell ≥ 0.3 (Quickshell.Io), liens essai/logique/ vers Emojis, Composants (Quickshell
// ne suit pas les imports hors du dossier de la coque) et catalogue.json (generated/emojis.json).
ShellRoot {
    id: racine

    property var catalogue: JSON.parse(fichier.text())

    // Component.onCompleted — signale que la coque d'essai est prête.
    // Entrées : aucune. Sortie : la ligne « essai : prêt » dans le journal, que les tests attendent.
    // Erreurs : aucune. Dépendances : console.
    Component.onCompleted: console.log("essai : prêt")

    FileView { id: fichier; path: Quickshell.shellPath("catalogue.json"); blockLoading: true }

    MemoireUsage { id: memoire; nom: "emojis.json" }

    IpcHandler {
        target: "essai"

        // appeler — appelle une fonction exportée d'emojis.js, à défaut d'usage.js.
        // Entrées : fonction, son nom ; argumentsJson, un objet JSON {"args": [...]} (un tableau nu serait déformé
        // par la ligne de commande de qs ipc). Sortie : le résultat en JSON, ou « erreur : <message> ».
        // Erreurs : voir ci-dessus. Dépendances : Logique, Usage, racine.catalogue.
        function appeler(fonction: string, argumentsJson: string): string {
            const lier = a => a === "@emojis" ? racine.catalogue.emojis : a === "@categories" ? racine.catalogue.categories : a
            try {
                return JSON.stringify((Logique[fonction] || Usage[fonction])(...JSON.parse(argumentsJson).args.map(lier)))
            } catch (e) {
                return "erreur : " + e.message
            }
        }

        // noter — note une utilisation dans le relevé d'usage de l'essai (emojis.json de DUNEI_ETAT_DIR).
        // Entrée : cle, le caractère de l'émoji. Sortie : le relevé encodé en JSON. Erreurs : aucune.
        // Dépendances : MemoireUsage.
        function noter(cle: string): string {
            memoire.noter(cle)
            return JSON.stringify(memoire.usage)
        }
    }
}
