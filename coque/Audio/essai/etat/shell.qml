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

        // etat — état du banc en JSON. Entrées : aucune. Sortie : {annonces, presents}, le nombre de signaux annoncer
        // reçus et les conditions vraies des Paramètres. Erreurs : aucune.
        function etat(): string { return JSON.stringify({ annonces: essai.annonces, presents: EtatParametres.presents }) }
    }
}
