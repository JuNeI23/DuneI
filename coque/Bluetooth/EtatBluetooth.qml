pragma Singleton
import QtQuick
import Quickshell
import Quickshell.Io
import Quickshell.Bluetooth
import Quickshell.Services.Pipewire
import "bluetooth.js" as Bt

// EtatBluetooth — état et actions du Bluetooth pour la coque, adossés à Quickshell.Bluetooth (L2-14).
// Rôle : lit l'adaptateur par défaut et ses appareils, compose la ligne d'état de l'en-tête, et porte les actions du
// popover. L'appairage d'un nouvel appareil passe par l'exécutable dunei-bluetooth-appairer (fiche 0.3, objectif 10) :
// Pair() de Quickshell n'enregistre aucun agent, ce que BlueZ refuse, et ne choisit pas le transport. L'exécutable,
// lancé ici et non dans le popover pour survivre à sa fermeture, appaire avec un agent et le transport voulu
// (bluetooth.js, transport), marque de confiance et connecte ; la recherche du popover se suspend pendant ce temps,
// car BlueZ fusionne les filtres de ses clients. Le popover lit ce singleton par sa propriété etat, que la coque
// d'essai remplace par un factice aux mêmes noms.
// Entrées : recherche, en écriture : vrai demande la recherche des appareils voisins (discovering), faux la rend ;
// commandeAppairage, la commande lancée avec l'adresse et le transport (« dunei-bluetooth-appairer » par défaut,
// remplacée par la coque d'essai) ; elle est lancée sous lien (setpriv --pdeathsig TERM), pour mourir avec la coque ;
// commandeMusique, la commande qui redemande le canal musique d'un appareil audio connecté (L3-05).
// Sorties : disponible, vrai si un adaptateur existe ; allume ; recherche ; rechercheVoulue, la recherche demandée
// hors appairage en cours ; enRecherche, vrai tant que l'adaptateur recherche ; appareils, les BluetoothDevice de
// l'adaptateur ; parAdresse, ces appareils indexés par adresse (bluetooth.js, indexer) ; connecte, le premier
// appareil connecté, ou null ; resumeTexte, la ligne d'état de l'en-tête (bluetooth.js, resume) ; noeuds, les noms des
// nœuds PipeWire ; pret(appareil), la connexion telle que l'utilisateur l'entend (audio monté : l'entrée PipeWire d'un
// micro, la sortie de tout autre appareil audio) ; appairages, adresse → Process de l'exécutable, tant que son
// appairage est en cours ; signaux appairageLance(adresse) et echec(adresse, message).
// Erreurs : echec(adresse, « Appairage impossible ») si l'exécutable sort en 1 ou autrement (refus, appareil à code,
// hors de portée) ; echec(adresse, « Connexion impossible ») s'il sort en 2, ou si une connexion demandée revient à
// l'état déconnecté. Un appareil oublié pendant son appairage n'émet aucun échec : son exécutable est arrêté.
// Dépendances : Quickshell (Singleton, Instantiator, ObjectModel de adaptateur.devices), Quickshell.Io (Process),
// Quickshell.Bluetooth (Bluetooth, BluetoothDeviceState), Quickshell.Services.Pipewire (Pipewire.nodes), bluetooth.js
// (resume, transport, estConnecte, audioPret, indexer), setpriv (util-linux), dunei-bluetooth-appairer et
// dunei-bluetooth-musique (config/bin).
Singleton {
    id: etat

    // Remplacé par un adaptateur factice dans les essais, pour qu'aucun scénario ne touche la vraie radio (L2-78).
    property var adaptateur: Bluetooth.defaultAdapter
    readonly property bool disponible: adaptateur !== null
    readonly property bool allume: adaptateur?.enabled ?? false
    property bool recherche: false
    readonly property bool enRecherche: adaptateur?.discovering ?? false
    readonly property var appareils: adaptateur?.devices.values ?? []
    // Les mêmes appareils, par adresse : recalculé une fois par changement de appareils, et non à chaque lecture.
    readonly property var parAdresse: Bt.indexer(appareils)
    // Noms des nœuds PipeWire, lus sans liaison (PwNode.name), pour savoir si l'audio d'un appareil est monté.
    readonly property var noeuds: Array.from(Pipewire.nodes.values ?? []).map(n => n?.name ?? "")
    readonly property var connecte: appareils.find(a => pret(a)) ?? null
    readonly property string resumeTexte: Bt.resume(allume, connecte ? {
        nom: connecte.name, batterie: connecte.batteryAvailable ? connecte.battery : null } : null)
    property var commandeAppairage: ["dunei-bluetooth-appairer"]
    property var commandeMusique: ["dunei-bluetooth-musique"]
    // Préfixe qui lie un processus à la coque : à sa mort, le noyau envoie TERM au processus lancé (comme Relance.qml).
    readonly property var lien: ["setpriv", "--pdeathsig", "TERM"]
    signal appairageLance(string adresse)
    signal echec(string adresse, string message)

    // Appairages en cours (adresse → Process de l'exécutable), et connexions demandées (adresse → {appareil, fin})
    // suivies jusqu'à leur issue ; tous deux réaffectés à chaque changement, pour notifier leurs lecteurs.
    property var appairages: ({})
    property var connexions: ({})
    readonly property bool rechercheVoulue: recherche && Object.keys(appairages).length === 0

    // La recherche suit la demande tant que la radio est allumée ; une radio rallumée pendant l'ouverture la reprend.
    onRechercheVoulueChanged: suivreRecherche()
    onAllumeChanged: suivreRecherche()

    // suivreRecherche — accorde discovering à la demande de recherche, suspendue pendant un appairage.
    // Entrées : aucune. Sortie : aucune. Erreurs : aucune ; sans adaptateur ou radio coupée, rien n'est fait.
    // Dépendances : adaptateur, allume, rechercheVoulue.
    function suivreRecherche(): void {
        if (adaptateur && allume && adaptateur.discovering !== rechercheVoulue) adaptateur.discovering = rechercheVoulue
    }

    // pret — connexion telle que l'utilisateur l'entend (bluetooth.js, estConnecte) : un appareil audio n'est prêt que
    // si PipeWire a son nœud, l'entrée pour un micro et la sortie pour tout autre.
    // Entrée : a, un BluetoothDevice. Sortie : vrai ou faux. Erreurs : aucune.
    // Dépendances : noeuds, bluetooth.js (estConnecte, audioPret).
    function pret(a): bool {
        return !!a && Bt.estConnecte(a.connected, a.icon, Bt.audioPret(noeuds, a.address, a.icon))
    }

    // allumer — allume ou coupe la radio. Entrées : actif. Sortie : aucune. Erreurs : sans adaptateur, rien.
    // Dépendances : adaptateur.
    function allumer(actif: bool): void {
        if (adaptateur) adaptateur.enabled = actif
    }

    // basculer — déconnecte un appareil prêt, connecte les autres : un appareil audio relié sans audio (liaison LE
    // seule, recette du 2026-11-03) reçoit connect(), qui monte ses profils. Toute connexion demandée est suivie
    // jusqu'à ce que l'appareil soit prêt (audio monté pour un appareil audio), au plus delaiConnexion ; une
    // déconnexion voulue efface ce suivi : elle n'est jamais un échec.
    // Entrées : appareil, un BluetoothDevice. Sortie : aucune. Erreurs : voir echec. Dépendances : connexions.
    function basculer(appareil): void {
        if (pret(appareil)) {
            oublierConnexion(appareil.address)
            return appareil.disconnect()
        }
        const fin = Date.now() + delaiConnexion
        connexions = Object.assign({}, connexions, { [appareil.address]: { appareil, fin } })
        appareil.connect()
    }

    // oublierConnexion — retire une adresse du suivi des connexions. Entrée : adresse. Sortie : aucune.
    function oublierConnexion(adresse: string): void {
        if (!connexions[adresse]) return
        const reste = Object.assign({}, connexions)
        delete reste[adresse]
        connexions = reste
    }

    // verifierConnexions — une connexion suivie devenue prête quitte le suivi ; une connexion échue sans l'être
    // devient echec(« Connexion impossible »). Entrée : maintenant, en millisecondes (Date.now()).
    // Sortie : aucune. Erreurs : voir echec. Dépendances : connexions, pret.
    function verifierConnexions(maintenant: real): void {
        for (const [adresse, c] of Object.entries(connexions)) {
            if (pret(c.appareil)) oublierConnexion(adresse)
            else if (maintenant >= c.fin) {
                oublierConnexion(adresse)
                echec(adresse, "Connexion impossible")
            }
        }
    }

    // Délai laissé à une connexion pour devenir prête, en millisecondes ; vérifié chaque seconde et à chaque
    // changement des nœuds PipeWire.
    readonly property int delaiConnexion: 20000
    onNoeudsChanged: verifierConnexions(Date.now())
    Timer {
        interval: 1000
        repeat: true
        running: Object.keys(etat.connexions).length > 0
        onTriggered: etat.verifierConnexions(Date.now())
    }

    // appairer — lance l'exécutable d'appairage pour un appareil voisin, avec le transport de son type.
    // Entrées : appareil, un BluetoothDevice non appairé. Sortie : aucune. Erreurs : voir echec ; un appareil dont
    // l'appairage est déjà en cours est ignoré (un second clic).
    // Dépendances : appairages, lien, commandeAppairage, fabriqueAppairage, bluetooth.js (transport).
    function appairer(appareil): void {
        const adresse = appareil.address
        if (appairages[adresse]) return
        const command = lien.concat(commandeAppairage, [adresse, Bt.transport(appareil.icon)])
        const processus = fabriqueAppairage.createObject(etat, { adresse, command })
        appairages = Object.assign({}, appairages, { [adresse]: processus })
        appairageLance(adresse)
    }

    // finAppairage — issue de l'exécutable : l'adresse quitte les appairages en cours, et un code non nul devient un
    // echec, sauf pour un appairage arrêté par oublier (muet). Un second appel pour la même adresse, déjà sortie des
    // appairages, ne fait rien. Entrées : adresse ; code, le code de sortie. Sortie : aucune. Erreurs : voir echec.
    // Dépendances : appairages.
    function finAppairage(adresse: string, code: int): void {
        const processus = appairages[adresse]
        if (!processus) return
        const reste = Object.assign({}, appairages)
        delete reste[adresse]
        appairages = reste
        if (code !== 0 && !processus.muet) echec(adresse, code === 2 ? "Connexion impossible" : "Appairage impossible")
    }

    // Un processus par appairage, détruit à sa sortie. Une commande qui ne démarre pas (absente du PATH) n'émet pas
    // exited : quand running retombe, un appairage encore en cours finit au tour suivant en échec (code 127). muet,
    // posé par oublier, tait l'issue de l'appairage.
    Component {
        id: fabriqueAppairage
        Process {
            id: processus
            property string adresse
            property bool muet: false
            running: true
            onExited: (code, statut) => { etat.finAppairage(adresse, code); destroy() }
            onRunningChanged: if (!running) {
                const a = adresse
                Qt.callLater(() => { if (etat.appairages[a]) { etat.finAppairage(a, 127); processus.destroy() } })
            }
        }
    }

    // oublier — retire un appareil appairé (forget) et purge ce que l'état suivait pour lui, pour qu'aucun « Connexion
    // impossible » ne vienne plus tard d'un appareil disparu. Un appareil passe dans « Mes appareils » dès son
    // appairage, pendant que l'exécutable le connecte encore : son Process est alors arrêté (running faux, donc
    // SIGTERM, que le piège de l'exécutable traduit en code 143) et rendu muet ; il quitte les appairages à sa fin,
    // ce qui garde la recherche suspendue jusque-là. Sans cet arrêt, la session gardait « scan on » et son connect
    // pouvait réappairer l'appareil. Entrées : appareil. Sortie : aucune. Erreurs : aucune.
    // Dépendances : appairages, oublierConnexion.
    function oublier(appareil): void {
        const processus = appairages[appareil.address]
        if (processus) {
            processus.muet = true
            processus.running = false
        }
        oublierConnexion(appareil.address)
        appareil.forget()
    }

    // suiviEtat — l'état de connexion d'un appareil change : une connexion suivie aboutit si l'appareil est prêt, ou
    // échoue (echec(« Connexion impossible ») s'il revient à l'état déconnecté) ; sinon, l'échéance tranchera.
    // Entrées : a, l'appareil. Sortie : aucune. Erreurs : voir echec. Dépendances : connexions, pret.
    function suiviEtat(a): void {
        if (!connexions[a.address]) return
        if (pret(a)) oublierConnexion(a.address)
        else if (a.state === BluetoothDeviceState.Disconnected) {
            oublierConnexion(a.address)
            echec(a.address, "Connexion impossible")
        }
    }

    // commandeMusiquePour — la commande qui redemande le canal musique d'un appareil audio connecté : un casque peut le
    // refuser à sa connexion et ne garder que le canal d'appel (L3-05). L'exécutable est sans effet si le canal est ouvert.
    // Entrée : a, un BluetoothDevice. Sortie : la commande, ou un tableau vide si l'appareil n'est pas audio ou pas
    // connecté. Erreurs : aucune. Dépendances : commandeMusique, bluetooth.js (transport).
    function commandeMusiquePour(a): var {
        return a.state === BluetoothDeviceState.Connected && Bt.transport(a.icon) === "bredr"
            ? commandeMusique.concat([a.address]) : []
    }

    // demanderMusique — lance cette commande, détachée : elle est bornée et finit seule.
    // Entrée : a, un BluetoothDevice. Sortie : aucune. Erreurs : un refus répété reste muet, car le casque garde un son.
    // Dépendances : commandeMusiquePour, Quickshell.execDetached.
    function demanderMusique(a): void {
        const commande = commandeMusiquePour(a)
        if (commande.length) Quickshell.execDetached(commande)
    }

    // Suivi de chaque appareil : issue d'une connexion demandée, et canal musique d'un appareil audio, y compris s'il
    // était déjà connecté au démarrage de la coque. Le modèle est l'ObjectModel de l'adaptateur, dont
    // le seul rôle est modelData : un appareil ajouté ou retiré n'ajoute ou ne retire que son délégué.
    Instantiator {
        model: etat.adaptateur?.devices ?? null
        delegate: Connections {
            required property var modelData
            target: modelData
            function onStateChanged() { etat.suiviEtat(modelData); etat.demanderMusique(modelData) }
            Component.onCompleted: etat.demanderMusique(modelData)
        }
    }
}
