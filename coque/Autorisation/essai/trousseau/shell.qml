import QtQuick
import Quickshell
import Quickshell.Io
import "Autorisation"

// Coque d'essai de l'agent du trousseau (L2-25), sans jamais lancer le vrai pont ni toucher gnome-keyring.
// Rôle : construit AgentTrousseau sur le faux pont de tests/donnees/trousseau/faux-pont, qui rejoue un scénario de
// lignes JSON relevées, et rend compte du flux courant et de ses issues. tests/test_trousseau.py la pilote. L'IPC
// soumettre n'existe que dans cette coque d'essai, pour un secret factice : la coque de session ne reçoit jamais de
// mot de passe par l'IPC ni en argument. La saisie n'est ni journalisée ni rendue par etat ou tout.
// Entrées : DUNEI_FAUX_PONT (chemin du faux pont) et DUNEI_ETAT_DIR (dossier du test, où le faux pont écrit ce qu'il
// reçoit) ; IPC « essai » : lancer, etat, tout, soumettre, annuler.
// Sorties : « essai : prêt » au démarrage ; « essai : échec », « essai : réussi », « essai : clos » au journal.
// Erreurs : celles d'AgentTrousseau, dans le journal. Dépendances : quickshell ≥ 0.3 (IpcHandler), AgentTrousseau ;
// lien essai/trousseau/Autorisation vers le module, car Quickshell ne suit pas les imports hors du dossier de la coque.
ShellRoot {
    id: essai

    property var agent: null
    property int echecs: 0
    property int succes: 0
    property int annules: 0
    property int accordes: 0

    // Component.onCompleted — signale que la coque est prête. Entrées : aucune. Sortie : la ligne « essai : prêt ».
    // Erreurs : aucune. Dépendances : aucune.
    Component.onCompleted: console.log("essai : prêt")

    Component { id: fabrique; AgentTrousseau {} }

    Connections {
        target: essai.agent?.flux ?? null
        ignoreUnknownSignals: true
        // Issues du flux courant, comptées et journalisées sans aucun texte saisi. Entrées : aucune. Sortie : compteurs.
        function onAuthenticationFailed() { essai.echecs++; console.log("essai : échec") }
        function onAuthenticationSucceeded() { essai.succes++; console.log("essai : réussi") }
        function onIsCompletedChanged() {
            const f = essai.agent.flux
            if (!f.isCompleted) return
            if (f.isCancelled) essai.annules++
            else essai.accordes++
            console.log("essai : clos")
        }
    }

    IpcHandler {
        target: "essai"

        // lancer — construit l'agent sur le faux pont. Entrée : scenario, nom du scénario rejoué. Sortie : aucune.
        function lancer(scenario: string): void {
            essai.agent = fabrique.createObject(essai, {
                commande: ["python3", Quickshell.env("DUNEI_FAUX_PONT"), scenario, Quickshell.env("DUNEI_ETAT_DIR")],
                reprise: 300 })
        }

        // etat — état de l'agent et du flux courant, en JSON ; jamais la saisie. Entrées : aucune. Sortie : texte.
        function etat(): string {
            const f = essai.agent?.flux ?? null
            return JSON.stringify({
                enregistre: essai.agent?.enregistre ?? false, echecs: essai.echecs, succes: essai.succes,
                annules: essai.annules, accordes: essai.accordes,
                flux: f && { genre: f.genre, demande: f.demande, titre: f.titre, bouton: f.bouton, message: f.message,
                             description: f.description, avertissement: f.avertissement, nouveau: f.nouveau,
                             repondu: f.repondu, actionId: f.actionId, isResponseRequired: f.isResponseRequired,
                             isCompleted: f.isCompleted, isCancelled: f.isCancelled } })
        }

        // tout — chaque propriété de l'agent et du flux courant, sans liste choisie, en JSON ; un objet est rendu par
        // son texte. Entrées : aucune. Sortie : texte.
        function tout(): string {
            const vider = o => {
                if (!o) return null
                const r = {}
                for (const k in o) if (typeof o[k] !== "function") r[k] = o[k] !== null && typeof o[k] === "object" ? String(o[k]) : o[k]
                return r
            }
            return JSON.stringify({ agent: vider(essai.agent), flux: vider(essai.agent?.flux) })
        }

        // soumettre — soumet une saisie au flux courant. Entrée : texte. Sortie : aucune.
        function soumettre(texte: string): void { essai.agent.flux.submit(texte) }

        // annuler — annule le flux courant. Entrées : aucune. Sortie : aucune.
        function annuler(): void { essai.agent.flux.cancelAuthenticationRequest() }
    }
}
