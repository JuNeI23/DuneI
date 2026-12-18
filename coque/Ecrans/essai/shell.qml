import QtQuick
import Quickshell
import Quickshell.Io
import "ecrans.js" as Ecrans
import "Ecrans"

// Coque d'essai des écrans, sans aucune fenêtre.
// Rôle : expose par IPC (cible « essai ») les fonctions pures de ecrans.js et la simulation d'un événement de
// Hyprland, pour que tests/test_ecrans.py les éprouve dans un vrai Quickshell. Le singleton EtatEcrans, qui publie la
// cible « ecrans », est pointé vers de faux outils (<dossier>/hyprctl, systemd-run, systemctl, busctl) et un fichier
// d'état <dossier>/etat/ecrans.lua, où <dossier> vaut DUNEI_TOKENS_DIR.
// Entrées : DUNEI_TOKENS_DIR ; commandes IPC ci-dessous. Sorties : résultats IPC ; journal « ecrans : prêt » et
// « ecrans : identification <numéros en JSON> ».
// Erreurs : voir appeler. Dépendances : quickshell ≥ 0.3 (Quickshell.Io), ecrans.js, module Ecrans (liens
// essai/ecrans.js, essai/Ecrans, essai/Parametres et essai/Theme, car Quickshell ne suit pas les imports hors du
// dossier de la coque).
ShellRoot {
    readonly property string dossier: Quickshell.env("DUNEI_TOKENS_DIR")

    Component.onCompleted: {
        EtatEcrans.hyprctl = [dossier + "/hyprctl"]
        EtatEcrans.systemdRun = [dossier + "/systemd-run"]
        EtatEcrans.systemctl = [dossier + "/systemctl"]
        EtatEcrans.lecteurCapot = [dossier + "/busctl"]
        EtatEcrans.fichier = dossier + "/etat/ecrans.lua"
        EtatEcrans.relire()
        console.log("ecrans : prêt")
    }

    Connections {
        target: EtatEcrans
        function onIdentification(numeros) { console.log("ecrans : identification " + JSON.stringify(numeros)) }
    }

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

        // simuler — transmet à EtatEcrans un événement de Hyprland, sans données. Entrée : nom, l'événement
        // (« configreloaded », « monitoradded »…). Sortie : aucune. Erreurs : aucune. Dépendances : EtatEcrans.
        function simuler(nom: string): void { EtatEcrans.surEvenement(nom, "") }
    }
}
