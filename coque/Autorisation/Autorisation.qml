pragma Singleton
import QtQuick
import Quickshell
import Quickshell.Io
import "../Composants" as C
import "../Theme"
import "autorisation.js" as Logique

// Autorisation — contrôleur unique de l'agent d'authentification (L2-24) et du trousseau (L2-25) : demande en cours,
// saisie, état et IPC.
// Rôle : reçoit un flux par surFlux, d'une des deux sources : polkit (AuthFlow de Quickshell, ou un faux flux d'essai,
// sans genre) ou le trousseau (FluxTrousseau, genre « trousseau », remis par AgentTrousseau) ; ouvre une Scene (famille
// « attention » du registre Overlays), tient la garde de frappe, transmet la réponse et annule. Toute fermeture d'une
// demande en cours vaut annulation ; une demande close par sa source ferme sans annuler. flux repasse à null avant
// l'appel d'annulation : celui-ci ne part donc qu'une fois, et jamais après une demande close. Une seconde demande de
// la même source remplace la première, qui est laissée : l'annuler fermerait la seconde (essai réel 2a). Polkit a la
// priorité : sa conversation PAM, lecteur d'empreinte compris, court dès la demande, et ne doit jamais attendre sans
// être montrée. Une demande polkit prend donc l'île aussitôt ; la demande du trousseau ouverte n'est pas annulée,
// elle repasse en tête de file (suspendre : champ vidé, rien d'elle n'est écouté) et revient une fois la fenêtre
// partie, avec son annonce. Une demande du trousseau arrivée pendant une demande polkit attend dans file, sans la
// remplacer ni l'annuler ; file ne tient donc que des demandes du trousseau. Le titre et le bouton viennent du flux
// s'il les porte (trousseau), « Autorisation requise » et « Autoriser » sinon ; une demande de confirmation (demande
// « confirm ») se soumet sans texte. Le choix de l'identité, le relevé de faillock et la rafale d'échecs ne jouent
// que pour polkit : rien de ce que fait une demande du trousseau, annulation comprise, ne lit ni ne touche faillock.
// Le mot de passe ne fait que passer de soumettre à flux.submit : il n'est ni journalisé, ni rendu par l'IPC, ni lié à aucun texte visible. Tapé pendant
// l'attente du doigt (L2-37), il est seulement gardé dans prive.enAttente, hors de portée des autres composants,
// jusqu'à ce que PAM le demande, puis effacé aussitôt envoyé ; une fin de demande, une annulation, un échec ou une
// nouvelle demande l'effacent aussi.
// Entrées : surFlux(f, genre), retenu sous le verrou (C.Overlays.verrou) jusqu'à la remontée du bloc ; lecteur, null par
//           défaut : une fonction qui rend {faillock, conf}, à la place de la commande faillock et de faillock.conf
//           (coques d'essai) ; clavierExclusif et fenetree, vrais par défaut, transmis à la scène ; marche
//           (autorisation.active), regle, fabrique, reprises et avertir, remplacés par les essais ; marcheTrousseau
//           (trousseau.active), fabriqueTrousseau et avertirTrousseau, de même pour l'agent du trousseau.
//           demarrer() charge les agents réels : la coque de session seule l'appelle. IPC « autorisation » : etat.
// Sorties : flux (null au repos) ; file (demandes du trousseau en attente derrière polkit) ; titre, bouton, confirmation (gardés
//           pendant la sortie de la fenêtre) ; agentTrousseau ; ouvert ; etat (voir Logique.etat ; garde sa dernière
//           valeur pendant la sortie de la fenêtre) ; message, action (textes reçus, à peindre en texte brut) ; ligne
//           ({texte, erreur}) ; saisieOuverte (état saisie et garde écoulée) ; fenetre ; ecran ; prendClavier ; armer(),
//           frappe(), soumettre(texte), annuler() ; signal vider(), émis quand le champ doit se vider.
// Erreurs : règle PAM absente ou agent non enregistré après trois reprises : journal, puis une notification ; pont du
//           trousseau non enregistré, ou perdu, après trois reprises : une notification (les demandes partent alors
//           dans la fenêtre GTK de gcr-prompter) ; faillock ou faillock.conf absents ou illisibles laissent le champ
//           ouvert, sans essais restants : PAM décide.
// Dépendances : Quickshell (Singleton), Quickshell.Io (Process, StdioCollector, FileView, IpcHandler), C.Scene, CadreAutorisation, Theme
//           (motion.delays : gardeFrappe, autorise ; autorisation, trousseau), C.Overlays (ecranCouvert, verrou),
//           AgentPolkit, AgentTrousseau, autorisation.js.
Singleton {
    id: autorisation

    property var flux: null
    property string etat: "attente"
    property string message: ""
    property string action: ""
    // Textes et nature de la demande, lus du flux (textes) ; ils gardent leur valeur pendant la sortie de la fenêtre.
    property string titre: "Autorisation requise"
    property string bouton: "Autoriser"
    property bool confirmation: false
    // Demandes du trousseau en attente derrière une demande polkit, ouverte ou retenue sous le verrou, ou écartées par
    // elle (suspendre), la suspendue en tête ; une nouvelle demande du trousseau remplace la précédente. Tableau
    // JavaScript : il tient les flux du trousseau, nés sans parent, à l'abri du ramasse-miettes.
    property var file: []
    property bool enVol: false
    property bool echec: false
    // Dernier échec dû à deux saisies de création différentes (FluxTrousseau.ecart), et non à un mot de passe refusé.
    property bool ecart: false
    property var echecs: []
    property var restants: null
    property var jusqua: null
    property string supplement: ""
    // Agent réel (AgentPolkit), construit par demarrer, que seule la coque de session appelle.
    property bool marche: Theme.autorisation?.active ?? false
    property bool demarree: false
    property string regle: "/etc/pam.d/polkit-1"
    property Component fabrique: null
    property var reprises: [2000, 10000, 60000]
    property var avertir: () => Quickshell.execDetached(["notify-send", "-a", "DuneI", "-i", "system-lock-screen",
        "Autorisations indisponibles", "La coque n'a pas pu s'enregistrer auprès de polkit."])
    property var agent: null
    property int tentatives: 0
    // Agent du trousseau (AgentTrousseau), construit par demarrerTrousseau, avec les mêmes reprises que l'agent polkit.
    property bool marcheTrousseau: Theme.trousseau?.active ?? false
    property bool trousseauDemarre: false
    property Component fabriqueTrousseau: null
    property var avertirTrousseau: () => Quickshell.execDetached(["notify-send", "-a", "DuneI", "-i", "system-lock-screen",
        "Trousseau hors de la coque", "Les demandes du trousseau s'ouvriront dans une fenêtre GTK."])
    property var agentTrousseau: null
    property int tentativesTrousseau: 0
    property bool enDestruction: false
    property bool aConstruire: false
    // Vrai une fois la garde de frappe écoulée. Timer.running ne convient pas : restart() le fait passer un instant à faux,
    // ce qui ouvrirait la saisie le temps d'une notification.
    property bool gardeEchue: false
    property var lecteur: null
    property bool clavierExclusif: true
    property bool fenetree: true
    // Demande reçue sous le verrou (L2-22), reprise à la remontée du bloc ; null sinon. repriseVerrou : vraie de cette
    // reprise à l'arrivée de la fenêtre ou à la fermeture : l'écran est annoncé couvert dès la reprise.
    property var attendu: null
    property bool repriseVerrou: false
    // onFenetreChanged — la fenêtre de la demande reprise est là : elle annonce désormais seule l'écran couvert. Sa
    // destruction effective, qui suit de peu son retrait du porteur, est suivie : la demande suivante de la file ne
    // s'ouvre qu'ensuite, car une fenêtre encore vivante recevrait l'ouverture et lancerait sa montée sur des objets
    // détruits. Seule la fenêtre suivie, la dernière construite, compte : la destruction tardive d'une fenêtre plus
    // ancienne ne la déclare pas partie. Entrées : aucune. Sortie : repriseVerrou, prive.suivie. Erreurs : aucune.
    // Dépendances : prive, oublierFenetre.
    onFenetreChanged: {
        if (!fenetre) return
        repriseVerrou = false
        const w = fenetre
        prive.suivie = w
        w.Component.destruction.connect(() => autorisation.oublierFenetre(w))
    }

    // oublierFenetre — une fenêtre de la scène est détruite ; si c'est la fenêtre suivie, la file peut reprendre. Une
    // propriété var qui tient un objet en destruction peut déjà valoir null : une suivie nulle compte aussi comme partie.
    // Entrée : w, la fenêtre détruite. Sortie : prive.suivie null, voir reprendre. Erreurs : aucune ; une fenêtre plus
    // ancienne que la suivie, encore vivante, ne change rien. Dépendances : prive, reprendre.
    function oublierFenetre(w) {
        if (prive.suivie && prive.suivie !== w) return
        prive.suivie = null
        Qt.callLater(autorisation.reprendre)
    }
    property alias ouvert: scene.ouvert
    readonly property var fenetre: scene.fenetre
    // Écran de la demande, figé à l'ouverture : il borne la hauteur du cadre.
    readonly property var ecran: scene.ecran
    readonly property bool saisieOuverte: flux !== null && etat === "saisie" && Theme.motion !== null && gardeEchue
    // Attente du doigt et doigt refusé (L2-37) : un message de PAM présent alors qu'aucune réponse n'est attendue, selon
    // supplementaryIsError ; jamais d'après son texte, traduit.
    readonly property bool doigt: flux !== null && supplement !== "" && !flux.isResponseRequired && !flux.supplementaryIsError
    readonly property bool doigtRefus: flux !== null && supplement !== "" && !flux.isResponseRequired && flux.supplementaryIsError
    readonly property var ligne: Logique.ligne(etat, { echec: echec, ecart: ecart, restants: restants, jusqua: jusqua,
                                                      supplement: supplement,
                                                      doigt: doigt, doigtRefus: doigtRefus })
    readonly property string utilisateur: Quickshell.env("USER") ?? ""

    // Le clavier est pris pendant une demande, et rendu dès qu'elle est accordée, avant que l'île ne se replie.
    readonly property bool prendClavier: etat !== "succes"

    signal vider()

    C.Scene {
        id: scene
        cadre: Component { CadreAutorisation {} }
        clavierExclusif: autorisation.clavierExclusif && autorisation.prendClavier
        fenetree: autorisation.fenetree
        montee: false
        grandit: false
        positionner: () => 0
        voileFerme: false
        espace: "dunei-attention-autorisation"

        // onOuvertChanged — toute fermeture d'une demande en cours vaut annulation (autre attention ouverte, fenêtre non
        // construite). Entrées : aucune. Sortie : aucune ; sans flux, rien. Erreurs : aucune. Dépendances : annuler.
        onOuvertChanged: if (!ouvert) { sortie.stop(); autorisation.annuler() }
        // onPresentChanged — la fenêtre de la demande close est partie, fondu compris : la demande suivante de la file
        // s'ouvre au tour de boucle suivant, sur une île neuve qui refait son annonce. Entrées : aucune. Sortie : voir
        // reprendre. Erreurs : aucune. Dépendances : reprendre.
        onPresentChanged: if (!present) Qt.callLater(autorisation.reprendre)
    }

    // demarrer — construit l'agent du trousseau si sa mise en marche le permet, puis l'agent polkit si la sienne le
    // permet et si la règle PAM de DuneI est posée : sans elle, chaque annulation compterait comme un échec. Appelée par
    // la coque de session, jamais par une coque d'essai avec les vrais agents. Entrées : aucune. Sortie : agent,
    // agentTrousseau. Erreurs : règle absente : avertissement au journal, agent polkit non chargé.
    // Dépendances : demarrerTrousseau, marche, lecteurRegle, construire.
    function demarrer() {
        demarree = true
        demarrerTrousseau()
        if (!marche || agent) return
        // Un FileView neuf à chaque lecture : rechargé, il garderait le texte d'un fichier disparu.
        const pam = lecteurRegle.createObject(autorisation)
        const posee = (pam.text().split("\n")[1] ?? "").includes("Posé par DuneI")
        pam.destroy()
        if (!posee) {
            console.warn("Autorisation : " + regle + " n'est pas la règle de DuneI, agent non chargé (make install)")
            return
        }
        tentatives = 0
        construire()
    }

    // construire — construit l'agent, en lit aussitôt la demande (rechargement de la coque) et arme la vérification de
    // son enregistrement ; tant que le précédent n'est pas détruit, l'attend : Quickshell ignore un second agent.
    // Entrées : aucune. Sortie : agent. Erreurs : composant illisible : avertissement au journal.
    // Dépendances : fabrique, surFlux, verification, enDestruction.
    function construire() {
        if (enDestruction) { aConstruire = true; return }
        aConstruire = false
        const c = fabrique ?? Qt.createComponent("AgentPolkit.qml")
        agent = c.createObject(autorisation)
        if (!agent) console.warn("Autorisation : agent non construit. " + c.errorString())
        else surFlux(agent.flux)
        verification.interval = reprises[tentatives] ?? reprises[0]
        verification.restart()
    }

    // detruire — détruit l'agent ; une construction demandée entre-temps part une fois la destruction achevée.
    // Entrées : aucune. Sortie : agent null, enDestruction. Erreurs : aucune ; sans agent, rien. Dépendances : construire.
    function detruire() {
        const ancien = agent
        agent = null
        if (!ancien) return
        enDestruction = true
        ancien.Component.destruction.connect(() => Qt.callLater(() => {
            autorisation.enDestruction = false
            if (autorisation.aConstruire && autorisation.marche) autorisation.construire()
        }))
        ancien.destroy()
    }

    // verifier — reprend l'enregistrement manqué après chaque délai de reprises, puis le signale une fois.
    // Entrées : aucune. Sortie : agent reconstruit, ou avertissement. Erreurs : aucune. Dépendances : detruire, construire, avertir.
    function verifier() {
        if (agent?.enregistre) return
        if (tentatives < reprises.length) { tentatives++; detruire(); construire() }
        else avertir()
    }

    Timer { id: verification; onTriggered: autorisation.verifier() }
    Component { id: lecteurRegle; FileView { path: autorisation.regle; blockLoading: true; printErrors: false } }

    // demarrerTrousseau — construit l'agent du trousseau si sa mise en marche le permet ; aucune règle PAM n'est requise,
    // ses demandes ne passant pas par PAM. Entrées : aucune. Sortie : agentTrousseau, trousseauDemarre. Erreurs : aucune.
    // Dépendances : marcheTrousseau, construireTrousseau.
    function demarrerTrousseau() {
        trousseauDemarre = true
        if (!marcheTrousseau || agentTrousseau) return
        tentativesTrousseau = 0
        construireTrousseau()
    }

    // construireTrousseau — construit l'agent du trousseau et arme la vérification de son enregistrement.
    // Entrées : aucune. Sortie : agentTrousseau. Erreurs : composant illisible : avertissement au journal.
    // Dépendances : fabriqueTrousseau, AgentTrousseau.qml, verificationTrousseau.
    function construireTrousseau() {
        const c = fabriqueTrousseau ?? Qt.createComponent("AgentTrousseau.qml")
        agentTrousseau = c.createObject(autorisation)
        if (!agentTrousseau) console.warn("Autorisation : agent du trousseau non construit. " + c.errorString())
        armerTrousseau()
    }

    // armerTrousseau — relance la vérification de l'enregistrement du pont après le délai de la reprise en cours.
    // Entrées : aucune. Sortie : verificationTrousseau. Erreurs : aucune. Dépendances : reprises, tentativesTrousseau.
    function armerTrousseau() {
        verificationTrousseau.interval = reprises[tentativesTrousseau] ?? reprises[0]
        verificationTrousseau.restart()
    }

    // detruireTrousseau — détruit l'agent du trousseau ; sa demande ouverte est d'abord annulée, pont encore vivant, et
    // ses demandes en attente sont oubliées. Entrées : aucune. Sortie : agentTrousseau null. Erreurs : aucune ; sans
    // agent, rien. Dépendances : source, annuler, surFlux.
    function detruireTrousseau() {
        const ancien = agentTrousseau
        if (!ancien) return
        if (source(flux) === "trousseau") annuler()
        agentTrousseau = null
        surFlux(null, "trousseau")
        ancien.destroy()
    }

    // verifierTrousseau — reconstruit l'agent du trousseau dont le pont n'est pas, ou plus, enregistré (gcr-prompter a
    // pu prendre le nom pendant une relance), après chaque délai de reprises, puis le signale une fois par série.
    // Entrées : aucune. Sortie : agent reconstruit, ou avertissement. Erreurs : aucune ; sans agent, rien.
    // Dépendances : detruireTrousseau, construireTrousseau, avertirTrousseau.
    function verifierTrousseau() {
        if (!agentTrousseau || agentTrousseau.enregistre) return
        if (tentativesTrousseau < reprises.length) { tentativesTrousseau++; detruireTrousseau(); construireTrousseau() }
        else avertirTrousseau()
    }

    // retirerTrousseau — débraye l'agent du trousseau à chaud. Entrées : aucune. Sortie : agentTrousseau null.
    // Erreurs : aucune. Dépendances : verificationTrousseau, detruireTrousseau.
    function retirerTrousseau() {
        verificationTrousseau.stop()
        detruireTrousseau()
    }

    Timer { id: verificationTrousseau; onTriggered: autorisation.verifierTrousseau() }

    // onMarcheTrousseauChanged — les jetons peuvent se charger, ou changer, après demarrerTrousseau. Entrées : aucune.
    // Sortie : agent du trousseau construit ou retiré. Erreurs : aucune. Dépendances : trousseauDemarre,
    // demarrerTrousseau, retirerTrousseau.
    onMarcheTrousseauChanged: if (trousseauDemarre) marcheTrousseau ? demarrerTrousseau() : retirerTrousseau()

    Connections {
        target: autorisation.agentTrousseau
        ignoreUnknownSignals: true
        // onFluxChanged — la demande de l'agent du trousseau change. Entrées : aucune. Sortie : voir surFlux.
        function onFluxChanged() { autorisation.surFlux(autorisation.agentTrousseau.flux, "trousseau") }
        // onEnregistreChanged — pont enregistré : la série de reprises repart de zéro. Pont perdu : la vérification est
        // réarmée seulement si l'agent ne se relance pas lui-même (pont enregistré mort : il le relance une fois, après
        // sa reprise) ; un pont qui a perdu le nom n'est pas relancé par l'agent. Une seule relance par mort, jamais
        // deux. Entrées : aucune. Sortie : tentativesTrousseau, verificationTrousseau. Erreurs : aucune.
        // Dépendances : armerTrousseau, AgentTrousseau (enregistre, seRelance).
        function onEnregistreChanged() {
            const a = autorisation.agentTrousseau
            if (a.enregistre) { autorisation.tentativesTrousseau = 0; verificationTrousseau.stop() }
            else if (!a.seRelance) autorisation.armerTrousseau()
        }
        // onSeRelanceChanged — l'agent vient de relancer son pont : la vérification part de cette relance, pour
        // reconstruire l'agent si ce pont-là ne s'enregistre pas. Entrées : aucune. Sortie : verificationTrousseau.
        // Erreurs : aucune ; pont déjà enregistré, rien. Dépendances : armerTrousseau, AgentTrousseau (seRelance).
        function onSeRelanceChanged() {
            const a = autorisation.agentTrousseau
            if (!a.seRelance && !a.enregistre) autorisation.armerTrousseau()
        }
    }

    // retirer — débraye l'agent à chaud : sa demande en cours est annulée, celle qui attendait oubliée, l'agent détruit ;
    // une demande du trousseau ouverte reste. Entrées : aucune. Sortie : agent null. Erreurs : aucune.
    // Dépendances : source, annuler, surFlux, verification, detruire.
    function retirer() {
        verification.stop()
        aConstruire = false
        if (source(flux) !== "trousseau") annuler()
        surFlux(null, "polkit")
        detruire()
    }

    // onMarcheChanged — les jetons peuvent se charger, ou changer, après demarrer. Entrées : aucune. Sortie : agent
    // construit ou retiré. Erreurs : aucune. Dépendances : demarree, demarrer, retirer.
    onMarcheChanged: if (demarree) marche ? demarrer() : retirer()

    Connections {
        target: C.Overlays
        // onAttentionChanged — l'autre attention qui retenait la file s'est fermée : la demande suivante reprend.
        // Entrées : aucune. Sortie : voir reprendre. Erreurs : aucune ; une attention ouverte, rien.
        // Dépendances : reprendre.
        function onAttentionChanged() { if (!C.Overlays.attention) Qt.callLater(autorisation.reprendre) }
        // onVerrouChanged — le bloc du verrou remonté, la demande retenue reprend, ou à défaut la première de la file
        // (la retenue a pu être retirée par sa source) ; les autres attendent la fin de celle-ci. Son écran est annoncé
        // couvert sans attendre la fenêtre (reprise), pour que la presqu'île, qui décide au tour de boucle suivant,
        // reste couverte sans saut. Entrées : aucune. Sortie : voir surFlux ; repriseVerrou. Erreurs : aucune ; sans
        // demande retenue ni en attente, ou demande déjà ouverte, rien. Dépendances : attendu, prendre, repriseVerrou,
        // surFlux.
        function onVerrouChanged() {
            if (C.Overlays.verrou) return
            const f = autorisation.attendu ?? (autorisation.flux ? null : autorisation.prendre())
            if (!f) return
            autorisation.repriseVerrou = !f.isCompleted
            autorisation.surFlux(f)
            // surFlux a pu sortir sans ouvrir (flux déjà courant ou clos) : rien n'est alors repris.
            if (autorisation.flux !== f || !autorisation.ouvert) autorisation.repriseVerrou = false
        }
    }

    Connections {
        target: autorisation.agent
        ignoreUnknownSignals: true
        // onFluxChanged — la demande de l'agent change. Entrées : aucune. Sortie : voir surFlux.
        function onFluxChanged() { autorisation.surFlux(autorisation.agent.flux) }
    }

    // surFlux — reçoit la demande courante d'un agent. Entrées : f, le flux, ou null quand l'agent n'en a plus ; genre,
    // la source d'un null (« trousseau », ou polkit si absent), celle d'un flux étant lue sur lui.
    // Sortie : fenêtre ouverte, ou reprise en place, sur la nouvelle demande, champ vidé et garde relancée ; null ferme
    // la demande ouverte de sa source sans annuler, après « Autorisé » si elle est accordée, et oublie celle qui
    // attendait. La demande ouverte est celle de la fenêtre ou, sous le verrou, la retenue à défaut de celle-ci. Une
    // demande du trousseau arrivée pendant une demande polkit entre dans file, à la place de la précédente du
    // trousseau, et s'ouvre une fois celle-ci finie (reprendre) ; une demande polkit arrivée pendant une demande du
    // trousseau la suspend (suspendre) et prend sa place. Tant que le bloc du verrou est là (Overlays.verrou, L2-22),
    // une demande est retenue dans attendu, sans fenêtre, et reprise à la fin de sa remontée.
    // Erreurs : aucune ; le flux déjà courant ou un flux déjà clos ne change rien.
    // Dépendances : source, suspendre, choisirIdentite, textes, lire, evaluer, garde, finir, C.Overlays.verrou.
    function surFlux(f, genre) {
        const s = f ? source(f) : genre ?? "polkit"
        file = file.filter(g => source(g) !== s && !g.isCompleted)
        if (!f) {
            if (source(attendu) === s) attendu = null
            if (source(flux) === s) finir(accordee())
            return
        }
        const ouverte = C.Overlays.verrou ? attendu ?? flux : flux
        const autre = ouverte && ouverte !== f && !ouverte.isCompleted && source(ouverte) !== s
        if (autre && s === "trousseau") { file = file.concat([f]); return }
        if (autre) suspendre(ouverte)
        if (C.Overlays.verrou) { attendu = f; return }
        attendu = null
        if (f === flux || f.isCompleted) return
        sortie.stop()
        if (s === "polkit") choisirIdentite(f)
        flux = f
        textes()
        action = f.actionId
        supplement = f.supplementaryMessage
        prive.enAttente = ""
        enVol = false
        echec = false
        ecart = false
        echecs = []
        jusqua = null
        armer()
        vider()
        lire()
        evaluer()
        ouvert = true
    }

    // suspendre — écarte une demande du trousseau devant une demande polkit, sans l'annuler : elle repasse en tête de
    // file et sa première saisie de création est oubliée (FluxTrousseau.suspendre) ; ouverte sous le verrou, sa fenêtre
    // se ferme sans annulation, sinon la demande polkit reprend la fenêtre en place et vide le champ.
    // Entrée : g, la demande ouverte ou retenue. Sortie : file, attendu. Erreurs : aucune. Dépendances : file, attendu,
    // finir, FluxTrousseau.suspendre, C.Overlays.verrou.
    function suspendre(g) {
        if (g === attendu) attendu = null
        file = [g].concat(file)
        g.suspendre?.()
        if (g === flux && C.Overlays.verrou) finir(false)
    }

    // source — source d'une demande. Entrée : f, un flux, ou null. Sortie : « trousseau » pour un flux qui porte ce
    // genre, « polkit » pour un autre flux, « » pour null. Erreurs : aucune. Dépendances : aucune.
    function source(f) { return f ? f.genre || "polkit" : "" }

    // textes — relit du flux courant son titre, son bouton, son message et sa nature : ceux du trousseau changent en
    // cours de demande (« Confirmer » à la seconde saisie d'une création, confirmation qui suit). Entrées : aucune.
    // Sortie : titre, bouton, message, confirmation ; un flux sans titre ni bouton (polkit) prend « Autorisation
    // requise » et « Autoriser ». Erreurs : aucune. Dépendances : flux.
    function textes() {
        titre = flux.titre || "Autorisation requise"
        bouton = flux.bouton || "Autoriser"
        message = flux.message
        confirmation = flux.demande === "confirm"
    }

    // prendre — retire de file sa première demande encore ouverte. Entrées : aucune. Sortie : ce flux, ou null ; les
    // demandes closes entre-temps sont oubliées. Erreurs : aucune. Dépendances : file.
    function prendre() {
        file = file.filter(g => !g.isCompleted)
        const f = file[0] ?? null
        file = file.slice(1)
        return f
    }

    // reprendre — ouvre la demande suivante de file, une fois la précédente close et sa fenêtre détruite (une fenêtre
    // encore en démontage recevrait l'ouverture et lancerait sa montée sur des objets détruits), hors du verrou
    // (qui la reprendra à sa remontée) et sans prendre l'écran à une autre attention ouverte (sa fermeture la relance).
    // Entrées : aucune. Sortie : voir surFlux. Erreurs : aucune ; file vide, demande ouverte, fenêtre encore là ou autre
    // attention ouverte, rien. Dépendances : prendre, surFlux, scene, C.Overlays (verrou, attention).
    function reprendre() {
        if (flux || scene.present || prive.suivie || C.Overlays.verrou || !file.length) return
        if (C.Overlays.attention && C.Overlays.attention !== scene) return
        const f = prendre()
        if (f) surFlux(f)
    }

    // choisirIdentite — retient l'utilisateur courant s'il figure dans la liste ; sinon le choix de polkit reste. Écrire
    // une identité relance la conversation PAM, et Quickshell l'annonce comme un échec : rien n'est écrit si elle est déjà
    // retenue, et le flux n'est écouté qu'ensuite.
    // Entrée : f, un flux. Sortie : f.selectedIdentity. Erreurs : aucune. Dépendances : utilisateur.
    function choisirIdentite(f) {
        const moi = Array.from(f.identities ?? []).find(i => !i.isGroup && i.string === utilisateur)
        if (moi && f.selectedIdentity?.string !== moi.string) f.selectedIdentity = moi
    }

    // evaluer — recalcule l'état de la demande en cours ; l'attente du doigt, ou son refus, ouvre la saisie comme une
    // réponse attendue, pour qu'une phrase puisse être tapée pendant ce temps. Entrées : aucune. Sortie : etat ; sans
    // flux, il garde sa dernière valeur pendant la sortie de la fenêtre. Erreurs : aucune. Dépendances : Logique.etat,
    // doigt, doigtRefus.
    function evaluer() {
        if (flux) etat = Logique.etat({ termine: false, verrouille: jusqua !== null, enVol: enVol,
                                        requis: flux.isResponseRequired || doigt || doigtRefus })
    }

    // armer — relance la garde de frappe, quand la fenêtre est prête puis quand elle reçoit le clavier : jusque-là, les
    // touches vont ailleurs. Entrées : aucune. Sortie : garde, gardeEchue. Erreurs : aucune ; sans demande, rien. Dépendances : garde.
    function armer() {
        if (!flux) return
        gardeEchue = false
        garde.restart()
    }

    // frappe — une touche pressée tant que la garde court la relance ; ensuite, taper ne la relance plus.
    // Entrées : aucune. Sortie : garde. Erreurs : aucune. Dépendances : garde.
    function frappe() { if (flux && !gardeEchue) garde.restart() }

    // soumettre — envoie la réponse à PAM ; pendant l'attente du doigt, PAM ne la demandant pas encore, elle est gardée
    // dans prive.enAttente et partira à la demande (onIsResponseRequiredChanged). Entrée : texte, la réponse.
    // Une demande de confirmation (trousseau) part sans texte : le flux envoie sa confirmation quel que soit le texte.
    // Sortie : aucune ; enVol vrai (état « Vérification »), champ vidé. Erreurs : aucune ; texte vide hors confirmation,
    // garde en cours, compte verrouillé ou demande sans saisie ouverte : rien ne part ni n'est gardé.
    // Dépendances : saisieOuverte, confirmation, flux.submit, evaluer, vider.
    function soumettre(texte: string) {
        if ((!texte && !confirmation) || !saisieOuverte) return
        enVol = true
        supplement = ""
        if (flux.isResponseRequired) flux.submit(texte)
        else prive.enAttente = texte
        vider()
        evaluer()
    }

    // annuler — annule la demande en cours et ferme. Entrées : aucune. Sortie : aucune. Erreurs : aucune ; sans demande
    // en cours, la fenêtre se ferme seulement. Dépendances : flux.cancelAuthenticationRequest, finir.
    function annuler() {
        const f = flux
        finir(false)
        if (f && !f.isCompleted) f.cancelAuthenticationRequest()
    }

    // finir — oublie la demande et ferme la fenêtre, sans annuler ; accordée, « Autorisé » tient d'abord
    // delays.autorise. Entrée : reussi, vrai si polkit l'a accordée.
    // Sortie : flux null, etat « succes » si reussi, champ et phrase gardée vidés, garde arrêtée. Erreurs : aucune. Dépendances : scene.
    function finir(reussi: bool) {
        repriseVerrou = false
        prive.enAttente = ""
        if (!flux) { ouvert = false; return }
        flux = null
        garde.stop()
        gardeEchue = false
        vider()
        if (!reussi) { ouvert = false; return }
        etat = "succes"
        sortie.restart()
    }

    // accordee — la demande en cours vient-elle d'être accordée ? Quickshell ne termine un flux que s'il est accordé ou
    // annulé, mais en émet la fin avant de poser isSuccessful (0.3.2) : seul « terminé et non annulé » est sûr.
    // Entrées : aucune. Sortie : booléen. Erreurs : aucune. Dépendances : flux.
    function accordee() { return flux.isCompleted && !flux.isCancelled }

    // echouer — un mot de passe refusé : la ligne le dit et le compte est relu ; trois échecs polkit en chaîne annulent,
    // car Quickshell rouvre une conversation PAM à chaque échec, sans plafond ; le trousseau n'échoue qu'après une
    // saisie (redemande, ou deux saisies de création différentes) et n'y est pas soumis. Une phrase encore gardée est
    // effacée, pour ne pas partir dans la conversation suivante. Entrées : aucune. Sortie : echec, echecs, phrase
    // gardée effacée. Erreurs : aucune. Dépendances : Logique.rafale, source, annuler, lire, evaluer.
    function echouer() {
        prive.enAttente = ""
        const maintenant = Date.now()
        if (source(flux) === "polkit" && Logique.rafale(echecs, maintenant)) { annuler(); return }
        echecs = echecs.concat([maintenant])
        enVol = false
        echec = true
        ecart = flux.ecart === true
        lire()
        evaluer()
    }

    // lire — relit les échecs du compte, pour une demande polkit seulement : par lecteur s'il est posé, sinon par
    // faillock et faillock.conf ; une demande du trousseau ne passe pas par PAM et ne lit rien.
    // Entrées : aucune. Sortie : restants et jusqua, aussitôt ou à la fin de la commande. Erreurs : un lecteur qui lève
    // ou une commande absente laisse restants à null. Dépendances : source, lecteur, compte, reglages, retenir.
    function lire() {
        restants = null
        if (source(flux) !== "polkit") return
        if (!lecteur) { compte.running = true; return }
        try {
            const r = lecteur()
            retenir(r.faillock, r.conf)
        } catch (e) { restants = null }
    }

    // retenir — retient un relevé, sauf pendant une demande du trousseau : un relevé tardif ne la verrouille jamais.
    // Sans demande ouverte, il est retenu comme avant le trousseau. Entrées : faillock, conf, textes. Sortie : restants,
    // jusqua, etat. Erreurs : aucune. Dépendances : source, Logique (lireConf, verrou), evaluer.
    function retenir(faillock: string, conf: string) {
        if (source(flux) === "trousseau") return
        const v = Logique.verrou(faillock, Logique.lireConf(conf), Date.now() / 1000)
        restants = v.restants
        jusqua = v.jusqua
        evaluer()
    }

    // Garde de frappe : silence du clavier exigé avant que le champ n'accepte les touches, à partir de chaque flux, de la fenêtre prête, puis du clavier reçu.
    Timer { id: garde; interval: Theme.motion?.delays.gardeFrappe ?? 0; onTriggered: autorisation.gardeEchue = true }

    // Tenue d'« Autorisé » avant la fermeture.
    Timer { id: sortie; interval: Theme.motion?.delays.autorise ?? 0; onTriggered: autorisation.ouvert = false }

    // La presqu'île de l'écran s'efface sous l'île de la demande, et revient à la fermeture.
    // Une demande reprise à la remontée du verrou couvre son écran dès la reprise, avant sa fenêtre.
    Binding {
        target: C.Overlays
        property: "ecranCouvert"
        value: scene.ouvert && (scene.fenetre || autorisation.repriseVerrou) ? scene.ecran?.name ?? "" : ""
    }

    // Phrase tapée pendant l'attente du doigt (L2-37), retenue jusqu'à ce que PAM la demande. Elle vit dans cet objet
    // sans nom public : ni l'IPC, ni le journal, ni aucun texte visible ne la lisent.
    QtObject {
        id: prive
        property string enAttente: ""
        // Dernière fenêtre construite de la scène, de sa construction à sa destruction effective (onFenetreChanged).
        property var suivie: null
    }

    Connections {
        target: autorisation.flux
        ignoreUnknownSignals: true

        // Retours du flux courant : réponse attendue ou non, message de PAM, échec, fin. Un flux remplacé n'est plus
        // écouté. Une réponse attendue alors qu'une phrase est gardée la reçoit, une seule fois, et la vérification
        // continue ; sans phrase gardée, la saisie se rouvre. Une réponse attendue efface aussi le message de PAM
        // reçu avant elle : celui qu'un module envoie juste avant sa propre question (le message anglais de
        // pam_fprintd, quand le mot de passe est demandé après le doigt) disparaît, tandis qu'un message arrivé après
        // la question reste affiché. Entrées : aucune. Sortie : etat, ligne, fermeture, supplement et enAttente
        // effacés. Erreurs : aucune. Dépendances : evaluer, echouer, finir, flux.submit.
        function onIsResponseRequiredChanged() {
            const f = autorisation.flux
            if (f.isResponseRequired) autorisation.supplement = ""
            if (f.isResponseRequired && prive.enAttente) {
                const texte = prive.enAttente
                prive.enAttente = ""
                f.submit(texte)
            } else if (f.isResponseRequired) autorisation.enVol = false
            autorisation.evaluer()
        }
        function onSupplementaryMessageChanged() {
            autorisation.supplement = autorisation.flux.supplementaryMessage
            autorisation.evaluer()
        }
        // onTitreChanged — le titre du flux du trousseau a changé (« Confirmer », retour à la création). Entrées :
        // aucune.
        // Sortie : voir textes. Erreurs : aucune. Dépendances : textes.
        function onTitreChanged() { autorisation.textes() }
        // onMessageChanged — le message du flux a changé (redemande, étape suivante). Entrées : aucune. Sortie : voir
        // textes. Erreurs : aucune. Dépendances : textes.
        function onMessageChanged() { autorisation.textes() }
        // onDemandeChanged — la demande passe d'un mot de passe à une confirmation, ou l'inverse. Entrées : aucune.
        // Sortie : voir textes (bouton, confirmation). Erreurs : aucune. Dépendances : textes.
        function onDemandeChanged() { autorisation.textes() }
        function onAuthenticationFailed() { autorisation.echouer() }
        function onAuthenticationSucceeded() { autorisation.finir(true) }
        function onIsCompletedChanged() { if (autorisation.flux?.isCompleted) autorisation.finir(autorisation.accordee()) }
    }

    Process {
        id: compte
        command: ["faillock", "--user", autorisation.utilisateur]
        stdout: StdioCollector {
            // onStreamFinished — retient le relevé. Entrées : aucune. Sortie : restants, jusqua. Erreurs : un relevé
            // vide laisse restants à null. Dépendances : retenir, reglages.
            onStreamFinished: {
                reglages.reload()
                autorisation.retenir(text, reglages.text())
            }
        }
    }

    // Réglages de faillock, relus à chaque relevé ; absents, les défauts de pam_faillock s'appliquent.
    FileView {
        id: reglages
        path: "/etc/security/faillock.conf"
        blockLoading: true
        printErrors: false
    }

    IpcHandler {
        target: "autorisation"

        // etat — état de l'agent en JSON : ouvert, etat, ligne, saisieOuverte, fenetre (vrai si construite), clavier (vrai
        // si la demande le prend), enregistre (agent reçu par polkit), trousseau (pont du trousseau enregistré), titre,
        // bouton, confirmation, attente (demandes dans file) ; jamais le texte saisi. Entrées : aucune. Sortie : texte.
        // Erreurs : aucune. Dépendances : autorisation.
        function etat(): string {
            return JSON.stringify({ ouvert: autorisation.ouvert, etat: autorisation.etat, ligne: autorisation.ligne,
                                    saisieOuverte: autorisation.saisieOuverte, fenetre: autorisation.fenetre !== null, clavier: autorisation.prendClavier,
                                    enregistre: autorisation.agent?.enregistre ?? false,
                                    trousseau: autorisation.agentTrousseau?.enregistre ?? false, titre: autorisation.titre,
                                    bouton: autorisation.bouton, confirmation: autorisation.confirmation,
                                    attente: autorisation.file.length })
        }
    }
}
