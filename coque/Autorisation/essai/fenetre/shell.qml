//@ pragma IconTheme DuneI
//@ pragma Env QSG_DISTANCEFIELD_ANTIALIASING=gray
import QtQuick
import Quickshell
import Quickshell.Io
import "Theme"
import "Composants"
import "Autorisation"

// Coque d'essai de l'agent d'authentification (L2-24), sans jamais toucher polkit, PAM ni faillock, ni prendre le
// clavier.
// Rôle : charge le singleton Autorisation, lui donne de faux flux (objets QtObject aux propriétés, signaux et fonctions
// d'AuthFlow) et un faux lecteur de faillock, qui compte ses relevés ; les flux retiennent en mémoire leurs appels à
// submit et à cancelAuthenticationRequest, jamais le texte au journal. Les demandes du trousseau sont de vrais
// FluxTrousseau, dont le pont est un faux canal qui retient en mémoire les lignes écrites ; ou bien un vrai
// AgentTrousseau, sur le faux pont de tests/donnees/trousseau (DUNEI_FAUX_PONT), jamais le vrai pont : la mise en marche
// du trousseau est coupée au démarrage. tests/test_autorisation.py (ControleurTest, CadreTest) et tests/test_trousseau.py
// (IlotTrousseauTest) la pilotent ; elle sert aussi aux captures. Elle sert la cible « notifications », dont l'état
// « ne pas déranger » vaut toujours « true ».
// Entrées : DUNEI_TOKENS_DIR, DUNEI_ETAT_DIR et DUNEI_FAUX_PONT ; IPC « essai » : pret, fenetree, lire, releves,
// demander, trousseau, appliquer, poser, emettre, appels, soumettre, annuler, frapper, identite, agent, agentEtat,
// agentTrousseau, trousseauEtat, perdreTrousseau, pont, fluxAgent, terminerSansSucces, clore, cloreTrousseau, cadre,
// taper, entree, touche, cliquer, voile, armer, couvert, verrou, attention, finAttention.
// Sorties : « essai : prêt » au démarrage. Erreurs : celles de Theme et d'Autorisation, dans le journal.
// Dépendances : quickshell ≥ 0.3 (IpcHandler), Autorisation, FluxTrousseau, AgentTrousseau, Overlays, Theme ; liens
// essai/fenetre/ vers les modules de la coque, car Quickshell ne suit pas les imports hors du dossier de la coque.
ShellRoot {
    id: essai

    property var flux: []
    // Faux canaux des flux du trousseau, par rang.
    property var canaux: ({})
    property int vides: 0
    property int releves: 0
    property string scenario: ""

    // Component.onCompleted — retire le clavier et la fenêtre, coupe la mise en marche du trousseau (jamais le vrai
    // pont), pose un relevé vide, signale que la coque est prête. Entrées : aucune. Sortie : la ligne « essai : prêt ».
    // Erreurs : aucune. Dépendances : Autorisation.
    Component.onCompleted: {
        Autorisation.clavierExclusif = false
        Autorisation.fenetree = false
        Autorisation.marcheTrousseau = false
        Autorisation.lecteur = () => { essai.releves++; return { faillock: "", conf: "" } }
        console.log("essai : prêt")
    }

    // Faux pont d'un flux du trousseau : retient chaque ligne écrite, décodée.
    Component {
        id: fauxCanal
        QtObject {
            property var lignes: []
            // write — retient une ligne, décodée. Entrée : texte, une ligne JSON. Sortie : lignes. Erreurs : une ligne
            // illisible lève (JSON.parse), ce que FluxTrousseau n'écrit jamais. Dépendances : aucune.
            function write(texte) { lignes = lignes.concat([JSON.parse(texte)]) }
        }
    }
    Component { id: fluxTrousseau; FluxTrousseau {} }

    // Faux agent du trousseau : enregistré ou non selon bonTrousseau ; chaque construction est comptée.
    property bool bonTrousseau: false
    property int trousseaux: 0
    property int avisTrousseau: 0
    Component {
        id: fauxTrousseau
        QtObject {
            property bool enregistre: essai.bonTrousseau
            property var flux: null
            Component.onCompleted: essai.trousseaux++
        }
    }

    // Vrai agent du trousseau sur le faux pont, qui rejoue essai.scenario ; chaque construction est comptée.
    Component {
        id: agentFauxPont
        AgentTrousseau {
            commande: ["python3", Quickshell.env("DUNEI_FAUX_PONT"), essai.scenario, Quickshell.env("DUNEI_ETAT_DIR")]
            // Plus longue que les reprises d'Autorisation (300 ms) : une reconstruction concurrente se verrait.
            reprise: 600
            Component.onCompleted: essai.trousseaux++
        }
    }

    // Faux AuthFlow : mêmes noms ; appels retient [fonction, texte éventuel].
    Component {
        id: faux
        QtObject {
            property string message
            property string actionId
            property var identities: []
            property var selectedIdentity: null
            // Changer l'identité relance la conversation : Quickshell émet alors un échec (flow.cpp).
            onSelectedIdentityChanged: if (pret) authenticationFailed()
            property bool pret: false
            Component.onCompleted: pret = true
            property bool isResponseRequired: false
            property bool responseVisible: false
            property string inputPrompt: "Password: "
            property string supplementaryMessage: ""
            property bool supplementaryIsError: false
            property bool isCompleted: false
            property bool isSuccessful: false
            property bool isCancelled: false
            property bool failed: false
            property var appels: []
            signal authenticationSucceeded()
            signal authenticationFailed()
            signal authenticationRequestCancelled()
            // submit, cancelAuthenticationRequest — retiennent l'appel. Entrée : texte, la réponse. Sortie : appels.
            function submit(texte) { appels = appels.concat([["submit", texte]]); isResponseRequired = false }
            function cancelAuthenticationRequest() { appels = appels.concat([["annuler"]]); isCancelled = true; isCompleted = true }
        }
    }

    // Faux agent : enregistré ou non selon bonAgent ; chaque construction est comptée.
    property bool bonAgent: false
    property int agents: 0
    property int vivants: 0
    property int chevauchements: 0
    property int avis: 0
    Component {
        id: fauxAgent
        QtObject {
            property bool enregistre: essai.bonAgent
            property var flux: null
            // Quickshell ignore un agent né avant la fin du précédent : deux agents ne doivent jamais coexister.
            Component.onCompleted: { essai.agents++; essai.vivants++; if (essai.vivants > 1) essai.chevauchements++ }
            Component.onDestruction: essai.vivants--
        }
    }

    // Autre attention, pour l'essai du registre.
    QtObject {
        id: autre
        property string famille: "attention"
        property bool ouvert: false
    }

    Connections {
        target: Autorisation
        // onVider — compte les vidages du champ. Entrées : aucune. Sortie : vides.
        function onVider() { essai.vides++ }
    }

    // Frappe continue, un appui toutes les 100 ms.
    Timer { id: frappes; interval: 100; repeat: true; triggeredOnStart: true; onTriggered: Autorisation.frappe() }

    IpcHandler {
        target: "essai"

        // pret — vrai une fois les jetons et le mouvement chargés. Sortie : « true » ou « false ».
        function pret(): string { return String(Theme.ready && Theme.motion !== null) }

        // fenetree — construit ou non la fenêtre. Entrée : oui. Sortie : aucune.
        function fenetree(oui: bool): void { Autorisation.fenetree = oui }

        // lire — pose le faux lecteur. Entrée : json, {faillock, conf} ; « leve » fait lever le lecteur. Sortie : aucune.
        function lire(json: string): void {
            const r = json === "leve" ? null : JSON.parse(json)
            Autorisation.lecteur = () => { essai.releves++; if (!r) throw new Error("illisible"); return r }
        }

        // releves — nombre d'appels au faux lecteur de faillock. Entrées : aucune. Sortie : texte de l'entier.
        function releves(): string { return String(essai.releves) }

        // demander — crée un faux flux, réponse attendue, et le remet au contrôleur. Entrée : json, propriétés.
        // Sortie : son rang.
        function demander(json: string): string {
            const f = faux.createObject(essai, Object.assign({ message: "Message", actionId: "org.dunei.essai",
                                                               isResponseRequired: true }, JSON.parse(json)))
            essai.flux = essai.flux.concat([f])
            Autorisation.surFlux(f)
            return String(essai.flux.length - 1)
        }

        // trousseau — crée un flux du trousseau sur un faux canal, reçoit la demande et le remet au contrôleur.
        // Entrée : json, le message « demande » du pont, complété d'une ouverture par défaut. Sortie : son rang.
        function trousseau(json: string): string {
            const canal = fauxCanal.createObject(essai)
            const f = fluxTrousseau.createObject(essai, { canal: canal })
            f.recevoir(Object.assign({ demande: "password", titre: "Ouvrir le trousseau", message: "Message" },
                                     JSON.parse(json)))
            essai.flux = essai.flux.concat([f])
            essai.canaux[essai.flux.length - 1] = canal
            Autorisation.surFlux(f)
            return String(essai.flux.length - 1)
        }

        // appliquer — appelle une fonction d'un flux avec un argument JSON (redemander, poursuivre du trousseau).
        // Entrées : i, son rang ; nom, la fonction ; json, l'argument. Sortie : aucune.
        function appliquer(i: int, nom: string, json: string): void { essai.flux[i][nom](JSON.parse(json)) }

        // agentTrousseau — prépare le faux agent du trousseau et le démarre. Entrée : bon, l'agent s'enregistre ou non.
        // Sortie : aucune.
        function agentTrousseau(bon: bool): void {
            essai.bonTrousseau = bon
            Autorisation.fabriqueTrousseau = fauxTrousseau
            Autorisation.reprises = [100, 150, 200]
            Autorisation.avertirTrousseau = () => essai.avisTrousseau++
            Autorisation.marcheTrousseau = true
            Autorisation.demarrerTrousseau()
        }

        // perdreTrousseau — le pont du faux agent perd son nom, comme quand gcr-prompter le prend. Sortie : aucune.
        function perdreTrousseau(): void { Autorisation.agentTrousseau.enregistre = false }

        // pont — démarre le vrai agent du trousseau sur le faux pont. Entrée : scenario, rejoué par le faux pont.
        // Sortie : aucune.
        function pont(scenario: string): void {
            essai.scenario = scenario
            Autorisation.fabriqueTrousseau = agentFauxPont
            Autorisation.reprises = [300, 300, 300]
            Autorisation.marcheTrousseau = true
            Autorisation.demarrerTrousseau()
        }

        // agent — prépare le faux agent et démarre l'enregistrement. Entrées : actif, la mise en marche ; regle, chemin
        // de la règle PAM ; bon, l'agent s'enregistre ou non. Sortie : aucune.
        function agent(actif: bool, regle: string, bon: bool): void {
            essai.bonAgent = bon
            Autorisation.fabrique = fauxAgent
            Autorisation.regle = regle
            Autorisation.reprises = [100, 150, 200]
            Autorisation.avertir = () => essai.avis++
            Autorisation.marche = actif
            Autorisation.demarrer()
        }

        // agentEtat — agents construits et avis émis. Entrées : aucune. Sortie : JSON {agents, avis, chevauchements, present}.
        function agentEtat(): string { return JSON.stringify({ agents: essai.agents, avis: essai.avis, chevauchements: essai.chevauchements, present: Autorisation.agent !== null }) }

        // trousseauEtat — agents du trousseau construits et avis émis. Entrées : aucune. Sortie : JSON {trousseaux,
        // avis}.
        function trousseauEtat(): string { return JSON.stringify({ trousseaux: essai.trousseaux, avis: essai.avisTrousseau }) }

        // fluxAgent — flux porté par le faux agent, comme le ferait polkit, ou null. Entrée : i, rang, −1 pour null.
        // Sortie : aucune.
        function fluxAgent(i: int): void { Autorisation.agent.flux = i < 0 ? null : essai.flux[i] }

        // terminerSansSucces — fin d'un flux accordé dans l'ordre de Quickshell 0.3.2 : le flux, terminé mais pas encore
        // marqué réussi, est retiré avant que sa fin ne nous soit signalée. Entrée : i, son rang. Sortie : aucune.
        function terminerSansSucces(i: int): void {
            const f = essai.flux[i]
            f.isCompleted = true
            Autorisation.surFlux(null)
            f.isSuccessful = true
        }

        // clore — fait passer le flux courant à null, comme l'agent. Entrées : aucune. Sortie : aucune.
        function clore(): void { Autorisation.surFlux(null) }

        // cloreTrousseau — fait passer le flux du trousseau à null, comme son agent. Entrées : aucune. Sortie : aucune.
        function cloreTrousseau(): void { Autorisation.surFlux(null, "trousseau") }

        // poser — écrit des propriétés d'un flux. Entrées : i, son rang ; json, propriétés. Sortie : aucune.
        function poser(i: int, json: string): void {
            const p = JSON.parse(json)
            for (const k in p) essai.flux[i][k] = p[k]
        }

        // emettre — émet un signal d'un flux. Entrées : i, son rang ; nom, le signal. Sortie : aucune.
        function emettre(i: int, nom: string): void { essai.flux[i][nom]() }

        // appels — appels reçus par un flux (lignes écrites au faux canal pour le trousseau) et vidages du champ.
        // Entrée : i, son rang. Sortie : JSON {appels, vides}.
        function appels(i: int): string {
            const f = essai.flux[i]
            return JSON.stringify({ appels: f.genre ? essai.canaux[i].lignes : f.appels, vides: essai.vides })
        }

        // identite — identité retenue par un flux. Entrée : i, son rang. Sortie : JSON.
        function identite(i: int): string { return JSON.stringify(essai.flux[i].selectedIdentity) }

        // soumettre, annuler, frapper — appellent le contrôleur ; frapper répète une touche toutes les 100 ms.
        // Entrées : texte factice ; oui. Sortie : aucune.
        function soumettre(texte: string): void { Autorisation.soumettre(texte) }
        function annuler(): void { Autorisation.annuler() }
        function frapper(oui: bool): void { frappes.running = oui }

        // cadre — ce que montre le cadre. Entrées : aucune. Sortie : JSON, ou « null » sans cadre : titre, message et
        // leur
        // format, format de l'annonce, texte du bouton, champ visible, ligne peinte (identifiant, ou état), longueur
        // du champ (jamais son texte), champ actif, autoriser
        // (visible et actif), fermer (visible), activite (visible), annonce peinte et son opacité, hauteur de l'île
        // ouverte, forme courante (largeur, hauteur), écran, bas des boutons, y du cadre, largeur du champ, écran
        // couvert annoncé à la presqu'île.
        function cadre(): string {
            const c = Autorisation.fenetre?.cadre
            if (!c) return "null"
            return JSON.stringify({ titre: c.titre.text, message: c.message.text, brut: c.message.textFormat === Text.PlainText,
                titreBrut: c.titre.textFormat === Text.PlainText, annonceBrut: c.annonce.textFormat === Text.PlainText,
                bouton: c.autoriser.text, saisieVisible: c.champ.visible,
                ligne: c.ligne.text, longueur: c.champ.length, annulable: c.champ.canUndo, champ: c.champ.enabled,
                autoriser: [c.autoriser.visible, c.autoriser.enabled], fermer: c.fermer.visible,
                activite: c.activite.visible, annonce: c.annonce.text, annonceOpacite: c.annonce.parent.opacity,
                hauteur: c.hauteurOuverte, forme: [c.encoche.largeurCorps, c.encoche.hauteur], saisieLargeur: c.champ.width,
                ecran: Autorisation.fenetre.height, y: c.parent.y, couvert: Overlays.ecranCouvert, role: c.autoriser.etat.role,
                bas: c.autoriser.mapToItem(c, 0, c.autoriser.height).y })
        }

        // armer — simule l'arrivée du clavier au cadre. Entrées : aucune. Sortie : aucune.
        function armer(): void { Autorisation.fenetre.cadre.armer() }

        // couvert — écran dont la presqu'île est couverte. Entrées : aucune. Sortie : son nom, ou « ».
        function couvert(): string { return Overlays.ecranCouvert }

        // taper, entree, touche — écrit le texte factice dans le champ, valide le champ, presse une touche du cadre.
        // Entrées : texte ; nom, « escape » ou une autre. Sortie : aucune.
        function taper(texte: string): void { Autorisation.fenetre.cadre.champ.text = texte }
        function entree(): void { Autorisation.fenetre.cadre.champ.accepted() }
        function touche(nom: string): void { Autorisation.fenetre.cadre.touche(nom) }

        // cliquer — clique un bouton. Entrée : nom, « autoriser » ou « fermer ». Sortie : aucune.
        function cliquer(nom: string): void { const b = Autorisation.fenetre.cadre[nom]; if (b.enabled) b.clicked() }

        // voile — clic simulé au coin de la fenêtre. Entrées : aucune. Sortie : aucune.
        function voile(): void { Autorisation.fenetre.cliquerVoile(1, 1) }

        // verrou — simule le bloc du verrou (Overlays.verrou, L2-22). Entrée : oui. Sortie : aucune.
        function verrou(oui: bool): void { Overlays.verrou = oui }

        // attention — ouvre une autre attention, qui ferme celle de l'agent. Sortie : aucune.
        function attention(): void { autre.ouvert = true; Overlays.ouvrir(autre) }

        // finAttention — ferme l'autre attention ouverte par attention. Entrées : aucune. Sortie : aucune.
        function finAttention(): void { autre.ouvert = false; Overlays.fermer(autre) }
    }

    IpcHandler {
        target: "notifications"

        // nePasDeranger — faux état de « ne pas déranger ». Sortie : « true ».
        function nePasDeranger(): string { return "true" }
    }
}
