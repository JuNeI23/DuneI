import QtQuick
import Quickshell
import Quickshell.Io
import Quickshell.Services.Pipewire
import "Audio"

// Coque d'essai de Niveau, sans fenêtre, sur le vrai PipeWire de la machine.
// Rôle : porte un Niveau dont tests/test_audio.py (NiveauTest) choisit le nœud et l'activité par IPC (cible
// « niveau »), puis compte les flux « Quickshell Peak Detect » par pw-dump. Aucun volume, aucune sourdine ni aucun
// appareil par défaut n'est jamais modifié.
// Entrées : DUNEI_TOKENS_DIR, lu par Theme. Sortie : « niveau : prêt » au démarrage. Commandes : voir l'IpcHandler.
// Erreurs : celles de Theme et des liaisons, dans le journal. Dépendances : quickshell ≥ 0.3 (Quickshell.Io,
// Services.Pipewire), modules Audio et Theme, par les liens posés sous cette racine.
ShellRoot {
    id: essai

    Component.onCompleted: console.log("niveau : prêt")

    // Nœud factice d'un micro Bluetooth, qui ne doit jamais être écouté.
    QtObject { id: fauxBluetooth; property string name: "bluez_input.X" }

    // Cible choisie : le nœud se lie au puits ou à la source par défaut, qui paraissent un instant après le démarrage.
    property string cible: ""
    Niveau {
        id: niveau
        noeud: ({ sortie: Pipewire.defaultAudioSink, entree: Pipewire.defaultAudioSource, bluetooth: fauxBluetooth }[essai.cible] ?? null)
    }

    IpcHandler {
        target: "niveau"

        // poser — choisit le nœud du Niveau. Entrée : cible, « sortie » (puits par défaut), « entree » (source par
        // défaut) ou « bluetooth » (faux nœud). Sortie : aucune. Erreurs : cible inconnue, le nœud est nul.
        // Dépendances : Pipewire.
        function poser(cible: string): void {
            essai.cible = cible
        }

        // activer — allume ou éteint l'écoute. Entrée : valeur. Sortie : aucune. Erreurs : aucune.
        function activer(valeur: bool): void { niveau.actif = valeur }

        // etat — état du Niveau en JSON. Entrées : aucune. Sortie : {valeur, ecoute, nom}, nom étant celui du nœud lié (vide s'il n'y en a pas). Erreurs : aucune.
        function etat(): string { return JSON.stringify({ valeur: niveau.valeur, ecoute: niveau.ecoute, nom: niveau.noeud?.name ?? "" }) }
    }
}
