import QtQuick
import Quickshell.Io

// AgentTrousseau — pont des demandes de gnome-keyring vers l'îlot d'autorisation (L2-25), mêmes noms qu'AgentPolkit.
// Rôle : lance dunei-trousseau-prompter comme processus enfant, lit ses lignes JSON et tient la demande courante sous
// la forme d'un FluxTrousseau, qu'Autorisation reçoit comme un AuthFlow. Une demande reçue alors que la réponse du
// flux ouvert est partie, du même type, est un mot de passe refusé : le flux échoue puis se rouvre. La fin de la
// session de demandes accorde le flux s'il a répondu, l'annule sinon. Le pont mort, la demande ouverte est annulée et
// le pont relancé après reprise s'il était enregistré ; un pont qui n'a jamais pris le nom n'est pas relancé ici :
// Autorisation reconstruit l'agent par ses reprises.
// Entrées : commande, la ligne de commande du pont (défaut ["dunei-trousseau-prompter"]), lue au lancement ;
//           reprise, délai de relance en ms (défaut 2000).
// Sorties : enregistre, vrai après {"pret": true} et jusqu'à {"perdu": true} ou la mort du pont ; flux, le
//           FluxTrousseau courant, ou null.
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

    // recevoir — une demande du pont : redemande sur le flux ouvert après une réponse du même type, nouveau flux
    // sinon (le précédent, s'il en est, est laissé). Entrée : m, le message « demande ». Sortie : flux. Erreurs : aucune.
    // Dépendances : fabrique, FluxTrousseau (recevoir, redemander), oublier.
    function recevoir(m) {
        if (flux && !flux.isCompleted && flux.repondu && flux.demande === m.demande) { flux.redemander(m); return }
        const ancien = flux
        const f = fabrique.createObject(agent, { canal: pont })
        f.recevoir(m)
        flux = f
        oublier(ancien)
    }

    // clore — fin de la session de demandes : le flux ouvert est accordé s'il a répondu, annulé sinon, puis retiré.
    // Entrées : aucune. Sortie : flux null. Erreurs : aucune ; sans flux, rien. Dépendances : FluxTrousseau (reussir,
    // abandonner), oublier.
    function clore() {
        const f = flux
        if (!f) return
        if (!f.isCompleted) f.repondu ? f.reussir() : f.abandonner()
        flux = null
        oublier(f)
    }

    // perdre — le pont est mort : la demande ouverte est annulée et retirée ; relancé après reprise s'il était
    // enregistré. Entrées : aucune. Sortie : enregistre faux, flux null, relance. Erreurs : aucune ; pendant la
    // destruction de l'agent, rien. Dépendances : clore, relance.
    function perdre() {
        if (enDestruction) return
        const relancer = enregistre
        enregistre = false
        if (flux && !flux.isCompleted) flux.abandonner()
        clore()
        if (relancer) relance.restart()
    }

    // oublier — détruit un flux retiré, au tour de boucle suivant, quand ses lecteurs l'ont lâché. Entrée : f, le flux
    // ou null. Sortie : aucune. Erreurs : aucune. Dépendances : Qt.callLater.
    function oublier(f) { if (f) Qt.callLater(() => f.destroy()) }
}
