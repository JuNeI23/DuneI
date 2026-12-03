import QtQuick
import Quickshell
import Quickshell.Io
import "ZoneEtat"
import "ZoneEtat/zone.js" as Zone

// Coque d'essai de l'état de la zone, sans aucune fenêtre.
// Rôle : expose par IPC (cible « zone ») la liste des éléments d'EtatZone et les fonctions de zone.js, pour que
// tests/test_zone_etat.py les éprouve contre un élément SNI factice, sur un bus de session privé.
// Entrées : DBUS_SESSION_BUS_ADDRESS, posée par le test ; commandes IPC lister et appeler.
// Sorties : « zone : prêt » au démarrage ; lister rend un JSON [{nom, attention, icone, menu}] ; appeler rend le
// résultat de la fonction en JSON, ou « erreur : <message> ». Erreurs : nom de fonction ou JSON invalides.
// Dépendances : quickshell ≥ 0.3, EtatZone et zone.js par le lien ZoneEtat (Quickshell ne suit pas les imports
// hors du dossier de la coque).
ShellRoot {
    // Lue par une liaison pour que le veilleur SNI démarre dès le lancement.
    readonly property int nombre: EtatZone.elements.length
    Component.onCompleted: console.log("zone : prêt")

    IpcHandler {
        target: "zone"

        // lister — décrit les éléments de la zone, dans l'ordre d'arrivée.
        // Entrée : aucune. Sortie : JSON [{nom, attention, icone, menu}]. Erreurs : aucune. Dépendances : EtatZone, Zone.
        function lister(): string {
            return JSON.stringify(EtatZone.elements.map(i => ({nom: Zone.nom(i), attention: Zone.attention(i),
                                                               icone: i.icon, menu: i.hasMenu})))
        }

        // appeler — appelle une fonction de zone.js sur un objet simulé.
        // Entrées : fonction, son nom ; objetJson, l'objet en JSON. Sortie : le résultat en JSON, ou « erreur : … ».
        // Erreurs : nom inconnu, JSON invalide (même forme de retour). Dépendances : Zone.
        function appeler(fonction: string, objetJson: string): string {
            try {
                return JSON.stringify(Zone[fonction](JSON.parse(objetJson)))
            } catch (e) {
                return "erreur : " + e.message
            }
        }
    }
}
