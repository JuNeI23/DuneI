import QtQuick
import Quickshell
import Quickshell.Io
import "luminosite.js" as Luminosite
import "Luminosite"

// Coque d'essai de la luminosité, sans aucune fenêtre.
// Rôle : expose par IPC (cible « essai ») les fonctions pures de luminosite.js et le singleton EtatLuminosite, pour
// que tests/test_luminosite.py les éprouve dans un vrai Quickshell. Le singleton est pointé vers un faux sysfs
// (<dossier>/backlight, <dossier>/leds) et un faux busctl (<dossier>/busctl), où <dossier> vaut DUNEI_TOKENS_DIR. La
// cible « luminosite » reste celle du singleton, que cette coque charge aussi.
// Entrées : DUNEI_TOKENS_DIR ; commandes IPC ci-dessous. Sorties : résultats IPC ; journal « luminosite : prêt » et
// « luminosite : annonce <annonce en JSON> » à chaque annonce du singleton.
// Erreurs : voir appeler. Dépendances : quickshell ≥ 0.3 (Quickshell.Io), luminosite.js, module Luminosite (liens
// essai/luminosite.js, essai/Luminosite et essai/Theme, car Quickshell ne suit pas les imports hors du dossier de la
// coque).
ShellRoot {
    readonly property string dossier: Quickshell.env("DUNEI_TOKENS_DIR")

    Component.onCompleted: {
        EtatLuminosite.racineEcran = dossier + "/backlight"
        EtatLuminosite.racineLeds = dossier + "/leds"
        EtatLuminosite.ecrivain = [dossier + "/busctl"]
        console.log("luminosite : prêt")
    }

    Connections {
        target: EtatLuminosite
        function onAnnoncer(annonce) { console.log("luminosite : annonce " + JSON.stringify(annonce)) }
    }

    IpcHandler {
        target: "essai"

        // appeler — appelle une fonction exportée de luminosite.js.
        // Entrées : fonction, son nom ; argumentsJson, un objet JSON {"args": [...]}.
        // Sortie : le résultat en JSON, ou « erreur : <message> ». Erreurs : nom de fonction inconnu, JSON invalide
        // (même forme de retour). Dépendances : Luminosite.
        function appeler(fonction: string, argumentsJson: string): string {
            try {
                return JSON.stringify(Luminosite[fonction](...JSON.parse(argumentsJson).args))
            } catch (e) {
                return "erreur : " + e.message
            }
        }

        // etat — état du singleton. Entrées : aucune. Sortie : JSON { present, percu, cible, clavierPresent, clavier,
        // etatsClavier }. Erreurs : aucune. Dépendances : EtatLuminosite.
        function etat(): string {
            const e = EtatLuminosite
            return JSON.stringify({ present: e.present, percu: e.percu, cible: e.cible, clavierPresent: e.clavierPresent,
                                    clavier: e.clavier, etatsClavier: e.etatsClavier })
        }

        // monter, baisser, regler, reglerClavier — relais des fonctions du singleton. Entrées : p, luminosité perçue ;
        // niveau, niveau brut du clavier. Sortie : aucune. Erreurs : aucune. Dépendances : EtatLuminosite.
        function monter(): void { EtatLuminosite.monter() }
        function baisser(): void { EtatLuminosite.baisser() }
        function regler(p: real): void { EtatLuminosite.regler(p) }
        function reglerClavier(niveau: int): void { EtatLuminosite.reglerClavier(niveau) }

        // reperer — relance le repérage du singleton, comme l'ouverture de la page Écran. Entrées : aucune.
        // Sortie : aucune ; journal « luminosite : repéré ». Erreurs : aucune. Dépendances : EtatLuminosite.
        function reperer(): void { EtatLuminosite.reperer() }

        // changerEcrivain — remplace l'écrivain du singleton par une seule commande, pour éprouver un écrivain absent.
        // Entrée : chemin, la commande. Sortie : aucune. Erreurs : aucune. Dépendances : EtatLuminosite.
        function changerEcrivain(chemin: string): void { EtatLuminosite.ecrivain = [chemin] }
    }
}
