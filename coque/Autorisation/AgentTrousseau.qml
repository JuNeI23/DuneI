import QtQuick
import Quickshell.Io

// AgentTrousseau — pont des demandes de gnome-keyring vers l'îlot d'autorisation (L2-25), mêmes noms qu'AgentPolkit.
// Rôle : lance dunei-trousseau-prompter comme processus enfant, lit ses lignes JSON et tient la demande courante sous
// la forme d'un FluxTrousseau, qu'Autorisation reçoit comme un AuthFlow. Une demande reçue alors que la réponse du
// flux ouvert est partie est la suite de la même session : du même type, c'est un mot de passe refusé, et le flux
// échoue puis se rouvre ; d'un autre type (confirm après password-new), le flux se poursuit sur la nouvelle étape. La
// fin de la session de demandes n'accorde le flux que si sa dernière demande a reçu une réponse ; elle l'annule sinon,
// redemande restée sans réponse comprise. Le pont mort, la demande ouverte est annulée, même après une réponse, et le
// pont relancé après reprise s'il était enregistré ; un pont qui n'a jamais pris le nom, ou qui l'a perdu, n'est pas
// relancé ici : Autorisation reconstruit l'agent par ses reprises. Les flux naissent sans parent, à la charge du
// ramasse-miettes JavaScript : un flux qu'Autorisation garde encore n'est jamais détruit sous elle.
// Entrées : commande, la ligne de commande du pont (défaut ["dunei-trousseau-prompter"]), lue au lancement ;
//           reprise, délai de relance en ms (défaut 2000).
// Sorties : enregistre, vrai après {"pret": true} et jusqu'à {"perdu": true} ou la mort du pont ; seRelance, vrai
//           pendant l'attente d'une relance ; flux, le FluxTrousseau courant, ou null.
// Erreurs : une ligne illisible est ignorée ; un pont qui ne démarre pas laisse enregistre à faux (journalisé par
// Quickshell). Dépendances : Quickshell.Io (Process, SplitParser), FluxTrousseau, dunei-trousseau-prompter.
QtObject {
    id: agent

    property list<string> commande: ["dunei-trousseau-prompter"]
    property int reprise: 2000
    property bool enregistre: false
    property var flux: null
    property bool enDestruction: false

    readonly property Component fabrique: Component { FluxTrousseau {} }

    readonly property Process pont: Process {
        command: agent.commande
        stdinEnabled: true
        stdout: SplitParser { onRead: ligne => agent.lire(ligne) }
        // onExited — le pont est mort : demande annulée, relance s'il était enregistré. Entrées : aucune. Sortie : voir
        // perdre. Erreurs : aucune. Dépendances : perdre.
        onExited: agent.perdre()
    }

    readonly property Timer relance: Timer { interval: agent.reprise; onTriggered: agent.pont.running = true }
    // Vrai pendant l'attente de la relance du pont : Autorisation ne reconstruit pas l'agent en même temps.
    readonly property bool seRelance: relance.running

    // Le pont part une fois la commande posée par qui construit l'agent : jamais le vrai pont à la place d'un faux.
    Component.onCompleted: pont.running = true
    Component.onDestruction: enDestruction = true

    // lire — traite une ligne du pont. Entrée : ligne, un objet JSON. Sortie : enregistre, ou voir recevoir et clore.
    // Erreurs : une ligne qui n'est pas un objet JSON est ignorée. Dépendances : recevoir, clore.
    function lire(ligne) {
        let m = null
        try { m = JSON.parse(ligne) } catch (e) { return }
        if (m?.pret === true) enregistre = true
        else if (m?.perdu === true) enregistre = false
        else if (typeof m?.demande === "string") recevoir(m)
        else if (m?.fin === true) clore()
    }

    // recevoir — une demande du pont. Sur un flux ouvert qui a répondu : redemande si elle est du même type,
    // poursuite sur la nouvelle étape sinon. Sans flux ouvert, ou sur un flux ouvert resté sans réponse (hors
    // séquence), nouveau flux ; l'ancien est d'abord annulé, jamais laissé ouvert. Entrée : m, le message « demande ».
    // Sortie : flux. Erreurs : aucune. Dépendances : fabrique, FluxTrousseau (recevoir, redemander, poursuivre,
    // abandonner).
    function recevoir(m) {
        if (flux && !flux.isCompleted && flux.repondu) {
            flux.demande === m.demande ? flux.redemander(m) : flux.poursuivre(m)
            return
        }
        if (flux && !flux.isCompleted) flux.abandonner()
        const f = fabrique.createObject(null, { canal: pont })
        f.recevoir(m)
        flux = f
    }

    // clore — fin de la session de demandes : le flux ouvert est accordé si sa dernière demande a reçu une réponse
    // (redemander et poursuivre remettent repondu à faux), annulé sinon, puis retiré. Règle arbitrée : un « fin » qui
    // suit une réponse, sans redemande, vaut réussite, faute de signal plus fin dans le protocole de gcr (le prompter
    // ne sait pas si gnome-keyring a accepté le mot de passe ; il ne voit qu'une redemande, ou la fin de la session).
    // Entrées : aucune. Sortie : flux null. Erreurs : aucune ; sans flux, rien. Dépendances : FluxTrousseau (reussir,
    // abandonner).
    function clore() {
        const f = flux
        if (!f) return
        if (!f.isCompleted) f.repondu ? f.reussir() : f.abandonner()
        flux = null
    }

    // perdre — le pont est mort : la demande ouverte est annulée et retirée ; relancé après reprise s'il était
    // enregistré. La relance est armée avant qu'enregistre ne passe à faux : Autorisation lit alors seRelance et ne
    // reconstruit pas l'agent en même temps. Entrées : aucune. Sortie : enregistre faux, flux null, relance.
    // Erreurs : aucune ; pendant la destruction de l'agent, rien. Dépendances : clore, relance.
    function perdre() {
        if (enDestruction) return
        if (enregistre) relance.restart()
        enregistre = false
        if (flux && !flux.isCompleted) flux.abandonner()
        clore()
    }
}
