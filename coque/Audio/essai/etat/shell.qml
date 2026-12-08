import QtQuick
import Quickshell
import Quickshell.Io
import "Audio"
import "Parametres"

// Coque d'essai de EtatAudio, sans fenêtre, sur le vrai PipeWire de la machine.
// Rôle : charge le vrai EtatAudio, compte les signaux annoncer et expose par IPC (cible « etatAudio ») la garde des
// gestes et les conditions de recherche déclarées aux Paramètres. Aucun volume, aucune sourdine ni aucun appareil par
// défaut n'est jamais modifié : le test appelle emettre directement.
// Entrées : DUNEI_TOKENS_DIR, lu par Theme. Sortie : « essai : prêt » au démarrage. Commandes : voir l'IpcHandler.
// Erreurs : celles de EtatAudio et de Theme, dans le journal. Dépendances : quickshell ≥ 0.3 (Quickshell.Io), modules
// Audio, Parametres et Theme, par les liens posés sous cette racine.
ShellRoot {
    id: essai

    property int annonces: 0

    Connections {
        target: EtatAudio
        function onAnnoncer() { essai.annonces += 1 }
    }

    Component.onCompleted: console.log("essai : prêt")

    IpcHandler {
        target: "etatAudio"

        // emettre — demande une annonce de volume à EtatAudio, comme le ferait un changement de volume.
        // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : EtatAudio.emettre.
        function emettre(): void { EtatAudio.emettre("volume") }

        // geste — pose la garde des gestes de la page. Entrées, sortie, erreurs : aucune. Dépendances :
        // EtatAudio.poserGardeGeste.
        function geste(): void { EtatAudio.poserGardeGeste() }

        // emettreApresGeste — pose la garde des gestes puis demande une annonce de volume, dans le même appel : la
        // demande tombe dans la garde quelle que soit la charge de la machine, ce que deux appels IPC successifs ne
        // garantissent pas. Entrées, sortie, erreurs : aucune. Dépendances : EtatAudio (poserGardeGeste, emettre).
        function emettreApresGeste(): void {
            EtatAudio.poserGardeGeste()
            EtatAudio.emettre("volume")
        }

        // etat — état du banc en JSON. Entrées : aucune. Sortie : {annonces, presents, sorties, entrees}, le nombre de
        // signaux annoncer reçus, les conditions vraies des Paramètres et le nombre de sorties et d'entrées que
        // PipeWire montre. Erreurs : aucune. Dépendances : EtatAudio (sorties, entrees), EtatParametres (presents).
        function etat(): string {
            return JSON.stringify({ annonces: essai.annonces, presents: EtatParametres.presents,
                                    sorties: EtatAudio.sorties.length, entrees: EtatAudio.entrees.length })
        }
    }
}
