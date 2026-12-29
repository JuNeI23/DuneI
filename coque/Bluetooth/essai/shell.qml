import QtQuick
import Quickshell
import Quickshell.Io
import "bluetooth.js" as Bt
import "Bluetooth"
import Quickshell.Bluetooth

// Coque d'essai de la logique du Bluetooth, sans aucune fenêtre.
// Rôle : expose par IPC (cible « bluetooth ») les fonctions pures de bluetooth.js, pour que tests/test_bluetooth.py
// les éprouve dans un vrai Quickshell, et la ligne d'état du singleton EtatBluetooth réel (lien essai/Bluetooth).
// Entrées : commande IPC appeler <fonction> <{"args": [...]} en JSON>. Sortie : le résultat encodé en JSON, ou
// « erreur : <message> » si la fonction lève. Erreurs : nom de fonction inconnu, JSON invalide (même forme de
// retour). Dépendances : quickshell ≥ 0.3 (Quickshell.Io), bluetooth.js (lien essai/bluetooth.js, car Quickshell ne
// suit pas les imports hors du dossier de la coque).
ShellRoot {
    id: racine
    Component.onCompleted: {
        EtatBluetooth.adaptateur = fauxAdaptateur
        console.log("bluetooth : prêt")
    }

    // Adaptateur factice, allumé et sans appareil : les scénarios ne lancent jamais de recherche sur la vraie radio.
    QtObject {
        id: fauxAdaptateur
        property bool enabled: true
        property bool discovering: false
        readonly property var devices: ({ values: [] })
    }

    // Appareil factice pour les scénarios du singleton : ses appels sont relevés dans appels.
    component FauxAppareil: QtObject {
        property string name: "Factice"
        property string address
        property string icon
        property bool paired: false
        property bool connected: false
        property bool pairing: false
        property bool trusted: false
        property int state: BluetoothDeviceState.Disconnected
        property var appels: []
        function pair() { appels = appels.concat(["pair"]); pairing = true }
        function connect() { appels = appels.concat(["connect"]) }
        function disconnect() { appels = appels.concat(["disconnect"]); connected = false; state = BluetoothDeviceState.Disconnected }
        function forget() { appels = appels.concat(["forget"]) }
    }
    Component { id: fabrique; FauxAppareil {} }
    // Échecs émis par le singleton, relevés pour les scénarios.
    property var echecs: []
    property int lancements: 0
    // Appareil dont le scénario « oubliPendantAppairage » laisse l'appairage en cours, pour oublierEnAttente.
    property var enAttente: null
    Connections {
        target: EtatBluetooth
        function onEchec(adresse, message) { racine.echecs = racine.echecs.concat([adresse + " " + message]) }
        function onAppairageLance(adresse) { racine.lancements++ }
    }

    IpcHandler {
        target: "bluetooth"

        // scenario — joue un scénario d'EtatBluetooth sur un appareil factice neuf, puis rend en JSON {appels, echecs,
        // suivi, rechercheVoulue, connexions}. Entrée : cle, « deconnexionVoulue » (connexion suivie puis déconnexion
        // voulue), « oubliPurge » (connexion suivie, oubli, puis échéance dépassée), « lien » (un appairage dont le
        // test relève la commande), « appairageEchoue » (deux appairages coup sur coup, par une commande qui sort
        // en 1 au bout d'une seconde ; l'issue se lit ensuite par echecs, lancements et rechercheVoulue) ou
        // « oubliPendantAppairage » (un appairage par une commande qui attend 5 s puis sort en 2, comme une connexion
        // qui échoue, et qui sort en 143 sur TERM, comme le piège de l'exécutable ; l'appareil est gardé pour
        // oublierEnAttente). Erreurs : un scénario inconnu rend les valeurs de l'appareil intact.
        // Dépendances : EtatBluetooth, fabrique.
        function scenario(cle: string): string {
            racine.echecs = []
            racine.lancements = 0
            const a = fabrique.createObject(racine, { address: cle })
            if (cle === "deconnexionVoulue") {
                a.connected = true; a.state = BluetoothDeviceState.Connected
                EtatBluetooth.connexions = Object.assign({}, EtatBluetooth.connexions,
                                                         { [a.address]: { appareil: a, fin: 0 } })
                EtatBluetooth.basculer(a)
                EtatBluetooth.suiviEtat(a)
            } else if (cle === "connexionSansAudio") {
                a.icon = "audio-headset"
                EtatBluetooth.basculer(a)
                a.connected = true; a.state = BluetoothDeviceState.Connected
                EtatBluetooth.suiviEtat(a)
                EtatBluetooth.verifierConnexions(Date.now() + 60000)
            } else if (cle === "introuvable") {
                EtatBluetooth.commandeAppairage = ["dunei-commande-introuvable-xyz"]
                EtatBluetooth.recherche = true
                EtatBluetooth.appairer(a)
            } else if (cle === "oubliPurge") {
                EtatBluetooth.basculer(a)
                EtatBluetooth.oublier(a)
                EtatBluetooth.verifierConnexions(Date.now() + 30000)
            } else if (cle === "lien") {
                EtatBluetooth.commandeAppairage = ["dunei-commande-essai"]
                EtatBluetooth.appairer(a)
            } else if (cle === "appairageEchoue") {
                EtatBluetooth.commandeAppairage = ["sh", "-c", "sleep 1; exit 1"]
                EtatBluetooth.recherche = true
                EtatBluetooth.appairer(a)
                EtatBluetooth.appairer(a)
            } else if (cle === "oubliPendantAppairage") {
                EtatBluetooth.commandeAppairage = ["sh", "-c",
                                                   "trap 'kill $!; exit 143' TERM; sleep 5 & wait $!; exit 2"]
                EtatBluetooth.appairer(a)
                racine.enAttente = a
            }
            const r = JSON.stringify({ appels: a.appels, echecs: racine.echecs, suivi: !!EtatBluetooth.appairages[cle],
                                       rechercheVoulue: EtatBluetooth.rechercheVoulue,
                                       connexions: Object.keys(EtatBluetooth.connexions).length })
            if (a !== racine.enAttente) a.destroy()
            return r
        }
        // oublierEnAttente — oublie l'appareil du scénario « oubliPendantAppairage » pendant que son appairage tourne,
        // puis le détruit. Entrées : aucune. Sortie : ses appels, en JSON. Erreurs : TypeError sans ce scénario
        // préalable. Dépendances : EtatBluetooth (oublier), enAttente.
        function oublierEnAttente(): string {
            const a = racine.enAttente
            EtatBluetooth.oublier(a)
            racine.enAttente = null
            const appels = JSON.stringify(a.appels)
            a.destroy()
            return appels
        }
        // suivi — vrai tant que l'appairage de l'adresse donnée est suivi par l'état, en JSON. Entrée : adresse.
        // Sortie : texte. Erreurs : aucune. Dépendances : EtatBluetooth (appairages).
        function suivi(adresse: string): string { return JSON.stringify(!!EtatBluetooth.appairages[adresse]) }
        // musique — fait changer d'état trois appareils factices (casque connecté, souris connectée, casque déconnecté)
        // et rend en JSON, mises bout à bout, les commandes que l'état lancerait pour redemander le canal musique.
        // Entrées : aucune. Sortie : texte. Erreurs : aucune. Dépendances : EtatBluetooth (commandeMusiquePour).
        function musique(): string {
            EtatBluetooth.commandeMusique = ["dunei-essai-musique"]
            const cas = [["AA:01", "audio-headphones", BluetoothDeviceState.Connected],
                         ["AA:02", "input-mouse", BluetoothDeviceState.Connected],
                         ["AA:03", "audio-headphones", BluetoothDeviceState.Disconnected]]
            return JSON.stringify(cas.reduce((suite, [address, icon, state]) =>
                suite.concat(EtatBluetooth.commandeMusiquePour({ address, icon, state })), []))
        }
        // echecs, lancements, rechercheVoulue — relevés du dernier scénario, en JSON. Sortie : texte.
        function echecs(): string { return JSON.stringify(racine.echecs) }
        function lancements(): string { return JSON.stringify(racine.lancements) }
        function rechercheVoulue(): string { return JSON.stringify(EtatBluetooth.rechercheVoulue) }

        // resume — rend la ligne d'état du vrai singleton EtatBluetooth, preuve qu'il se charge sur cette machine.
        // Entrées : aucune. Sortie : resumeTexte. Erreurs : aucune. Dépendances : EtatBluetooth.
        function resume(): string { return EtatBluetooth.resumeTexte }

        // appeler — appelle une fonction exportée de bluetooth.js.
        // Entrées : fonction, son nom ; argumentsJson, un objet JSON {"args": [...]}.
        // Sortie : le résultat en JSON, ou « erreur : <message> ». Erreurs : voir ci-dessus. Dépendances : Bt.
        function appeler(fonction: string, argumentsJson: string): string {
            try {
                return JSON.stringify(Bt[fonction](...JSON.parse(argumentsJson).args))
            } catch (e) {
                return "erreur : " + e.message
            }
        }
    }
}
