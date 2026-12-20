pragma Singleton
import QtQuick
import Quickshell
import Quickshell.Io
import "../Theme"
import "vague.js" as Logique

// EtatVague — état unique de la transition jour/nuit en vague (L2-86) : phases, moment visé, progression et IPC.
// Rôle : à une demande de bascule, mène quatre phases. « gel » : chaque calque de la vague fige son écran et signale
// son image (imagePrete) ; « attente » : une fois toutes les images reçues, lance dunei-theme vers le moment visé et
// attend qu'applique.json, écrit par le service de thème à la fin de ses rechargements, porte ce moment, puis la marge
// de redessin, avec un plafond au-delà duquel l'onde part quand même ; « onde » : la progression x va de 0 à 1 en
// duree_ms (en reduced_fade_ms sous mouvement réduit, où les calques font un fondu au lieu de l'onde) ; puis « repos ».
// Un appui pendant le gel ou l'attente est ignoré ; pendant l'onde, il l'interrompt par un nouveau gel vers le moment
// opposé (bible : toute animation est interruptible).
// Entrées : demander(demande), imagePrete(ecran), terminer(), poserOrigine(ecran, x, y, cote) ; ecransAttendus, posé par
// FenetreVague (écrans qui gèleraient), figé dans attendus à chaque appui, avec un plafond de gel (gel_ms) ; commande, la commande du service de thème ; Theme.moment, Theme.motion.vague,
// Theme.motion.rules.reduced_fade_ms, Theme.mouvementReduit ; applique.json dans DUNEI_ETAT_DIR, sinon
// $XDG_STATE_HOME/dunei (~/.local/state/dunei par défaut). IPC « vague » : jour, nuit, bascule, terminer, etat.
// Sorties : phase (« repos », « gel », « attente », « onde »), cible, x, progres (x adouci par la courbe), enCours
// (onde visible, interruption comprise), rayonAnneau et amplitudeAnneau (crête du chargement), r0 (rayon de départ de
// l'onde), reduit
// (mode figé au départ de la vague), gels (nombre de gels, que les calques suivent), origines (écran → {x, y, cote}).
// Curseur (L2-43) : à la bascule, le témoin curseur-vague (à côté d'applique.json) nomme le moment visé ; le service
// de thème ne change alors que le lien du thème de curseurs, et la vague montre le nouveau curseur quand le front de
// l'onde passe sous le pointeur (commandeCurseur, à l'instant calculé par Logique.delaiCurseur d'après la position du
// pointeur et la géométrie des écrans que rend commandePointeur). Une fin anticipée le montre aussitôt ; une
// interruption l'annule, la vague suivante montrant celui de son propre moment.
// Erreurs : aucune levée ; un dunei-theme en échec ou un signal absent sont notés au journal, l'onde part au plafond.
// Dépendances : quickshell ≥ 0.3 (Quickshell.env, Quickshell.Io : Process, StdioCollector, FileView, IpcHandler), Theme, vague.js ;
// dunei-theme-appliquer --curseur et hyprctl (cursorpos, monitors) pour le curseur.
Singleton {
    id: racine

    property string phase: "repos"
    property string cible: ""
    property real x: 0
    readonly property real progres: Logique.adoucir(x, reglages?.courbe ?? [0.5, 0, 0.5, 1])
    // Vrai pendant l'onde, et pendant le gel qui l'interrompt : l'onde reste figée où elle en était jusqu'à la
    // nouvelle image, au lieu de rendre l'ancienne image entière.
    readonly property bool enCours: phase === "onde" || (phase === "gel" && x > 0)
    // Crête du chargement : ta, le temps passé en attente (secondes) ; l'anneau approche anneau_px et respire entre
    // 50 % et 100 % de son éclat ; aucun anneau sous mouvement réduit. r0, son rayon quand l'onde part.
    property real ta: 0
    property real r0: 0
    readonly property real formation: reduit || phase !== "attente" ? 0
        : 1 - Math.exp(-ta * 1000 / (reglages?.formation_ms ?? 180))
    readonly property real rayonAnneau: (reglages?.anneau_px ?? 34) * formation
    readonly property real amplitudeAnneau: formation
        * (0.75 + 0.25 * Math.sin(2 * Math.PI * ta * 1000 / (reglages?.respiration_ms ?? 1100) - Math.PI / 2))
    property bool reduit: false
    property int gels: 0
    property var origines: ({})
    property var ecransAttendus: []
    // Écrans attendus, figés à l'appui : un écran branché, débranché ou passé en plein écran pendant la vague ne
    // change plus ce qu'on attend ni ce que les calques montrent.
    property var attendus: []
    property var _prets: []
    // Contenu d'applique.json au moment de la bascule : seul un fichier réécrit depuis vaut signal de fin.
    property string _avant: ""
    property var commande: ["dunei-theme"]
    // Commande qui montre le curseur d'un moment (le moment est ajouté) ; commande qui rend, en JSON, [pointeur, écrans]
    // tels que les décrit hyprctl (cursorpos, monitors : x, y, width et height en pixels réels, scale).
    property var commandeCurseur: ["dunei-theme-appliquer", "--curseur"]
    property var commandePointeur: ["sh", "-c", "printf '[%s,%s]' \"$(hyprctl -j cursorpos)\" \"$(hyprctl -j monitors)\""]
    // Vrai entre le départ de l'onde et le changement du curseur ; _departOnde, l'horloge du départ (ms).
    property bool curseurEnAttente: false
    property real _departOnde: 0
    readonly property var reglages: Theme.motion?.vague ?? null
    readonly property string chemin: (Quickshell.env("DUNEI_ETAT_DIR")
        || (Quickshell.env("XDG_STATE_HOME") || Quickshell.env("HOME") + "/.local/state") + "/dunei") + "/applique.json"

    // demander — demande une bascule animée. Entrée : demande, « jour », « nuit » ou « bascule ». Sortie : aucune.
    // Erreurs : aucune ; sans effet pendant le gel ou l'attente, ou si le moment visé est déjà en place.
    // Dépendances : Logique.cibleDe, basculer.
    function demander(demande) {
        if (phase === "gel" || phase === "attente") return
        const c = Logique.cibleDe(Theme.moment, demande)
        if (!c) return
        onde.stop()
        curseurEnAttente = false
        minuteurCurseur.stop()
        cible = c
        reduit = Theme.mouvementReduit
        _prets = []
        attendus = ecransAttendus.slice()
        phase = "gel"
        gels++
        if (attendus.length === 0) return basculer()
        gel.interval = reglages?.gel_ms ?? 500
        gel.restart()
    }

    // imagePrete — un calque a reçu l'image figée de son écran. Entrée : ecran, le nom de l'écran. Sortie : aucune.
    // Erreurs : aucune ; ignorée hors du gel. Dépendances : basculer.
    function imagePrete(ecran) {
        if (phase !== "gel") return
        if (!_prets.includes(ecran)) _prets = [..._prets, ecran]
        if (attendus.every(e => _prets.includes(e))) basculer()
    }

    // basculer — toutes les images sont figées : lance le service de thème et attend son signal de fin.
    // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : processus, plafond, applique.
    function basculer() {
        gel.stop()
        _avant = applique.text()
        marque.setText(cible)
        ta = 0
        phase = "attente"
        x = 0
        processus.command = commande.concat([cible])
        processus.running = true
        plafond.interval = reglages?.plafond_ms ?? 2000
        plafond.restart()
        applique.reload()
    }

    // verifier — passe à la marge de redessin dès qu'applique.json porte le moment visé. Entrées : aucune.
    // Sortie : aucune. Erreurs : aucune. Dépendances : Logique.signalAtteint, applique, marge, plafond.
    function verifier() {
        const texte = applique.text()
        if (phase !== "attente" || marge.running || texte === _avant || !Logique.signalAtteint(texte, cible)) return
        plafond.stop()
        marge.interval = reglages?.marge_ms ?? 150
        marge.restart()
    }

    // lancerOnde — fait partir l'onde (ou le fondu sous mouvement réduit). Entrées : aucune. Sortie : aucune.
    // Erreurs : aucune. Dépendances : onde, reglages, Theme.motion.
    function lancerOnde() {
        marge.stop()
        plafond.stop()
        r0 = rayonAnneau
        phase = "onde"
        onde.duration = reduit ? (Theme.motion?.rules?.reduced_fade_ms ?? 100) : (reglages?.duree_ms ?? 1000)
        onde.restart()
        _departOnde = Date.now()
        curseurEnAttente = true
        pointeur.running = true
    }

    // programmerCurseur — calcule l'instant du passage du front sous le pointeur et y programme le curseur.
    // Entrée : texte, la sortie de commandePointeur. Sortie : aucune. Erreurs : aucune ; une sortie illisible montre le
    // curseur à mi-onde. Dépendances : Logique.delaiCurseur, minuteurCurseur, reglages.
    function programmerCurseur(texte) {
        if (!curseurEnAttente) return
        let delai = onde.duration / 2
        try {
            const [p, ecrans] = JSON.parse(texte)
            delai = Logique.delaiCurseur(p, ecrans.map(m => ({ nom: m.name, x: m.x, y: m.y, largeur: m.width / m.scale,
                                                               hauteur: m.height / m.scale, echelle: m.scale })),
                                         origines, attendus, r0, reglages?.crete_px ?? 28,
                                         reglages?.courbe ?? [0.5, 0, 0.5, 1], onde.duration, reduit, onde.duration)
        } catch (e) {
            console.warn("EtatVague : position du pointeur illisible, curseur montré à mi-onde")
        }
        minuteurCurseur.interval = Math.max(0, delai - (Date.now() - _departOnde))
        minuteurCurseur.restart()
    }

    // montrerCurseur — montre le curseur du moment visé, une fois par onde. Entrées : aucune. Sortie : aucune.
    // Erreurs : aucune. Dépendances : commandeCurseur, processusCurseur.
    function montrerCurseur() {
        if (!curseurEnAttente) return
        curseurEnAttente = false
        minuteurCurseur.stop()
        processusCurseur.command = commandeCurseur.concat([cible])
        processusCurseur.running = true
    }

    // terminer — fin immédiate : l'image figée disparaît d'un coup (Échap, capture d'écran). Un gel en cours est
    // annulé sans bascule. Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : onde, marge, plafond.
    function terminer() {
        // Pendant l'attente, le témoin est déjà écrit : le service ne montrera pas le curseur, la vague le fait ici.
        if (phase === "attente") curseurEnAttente = true
        montrerCurseur()
        gel.stop()
        onde.stop()
        marge.stop()
        plafond.stop()
        phase = "repos"
        x = 0
    }

    // poserOrigine — retient le centre et le côté du glyphe jour/nuit d'un écran, en pixels logiques de l'écran.
    // Entrées : ecran, son nom ; ox, oy, le centre ; cote, le côté du bouton. Sortie : aucune. Erreurs : aucune.
    // Dépendances : origines.
    function poserOrigine(ecran, ox, oy, cote) {
        const o = origines[ecran]
        if (o && o.x === ox && o.y === oy && o.cote === cote) return
        origines = Object.assign({}, origines, { [ecran]: { x: ox, y: oy, cote: cote } })
    }

    // NumberAnimation onde — progression linéaire de x ; la courbe de la vague s'applique dans progres, d'où une
    // animation visible jamais linéaire. À la fin, retour au repos.
    property NumberAnimation onde: NumberAnimation {
        target: racine
        property: "x"
        from: 0
        to: 1
        onFinished: racine.terminer()
    }

    property Process processus: Process {
        onExited: (code) => { if (code !== 0) console.warn("EtatVague : " + racine.commande.join(" ") + " a échoué (" + code + ")") }
    }

    property FileView applique: FileView {
        path: racine.chemin
        watchChanges: true
        printErrors: false
        onFileChanged: reload()
        onLoaded: racine.verifier()
    }

    property Timer marge: Timer { onTriggered: racine.lancerOnde() }

    // Témoin du curseur : le moment visé, écrit avant le service de thème (écriture bloquante, pour qu'il le trouve).
    property FileView marque: FileView {
        path: racine.chemin.replace(/applique\.json$/, "curseur-vague")
        blockWrites: true
        printErrors: false
    }

    property Process pointeur: Process {
        command: racine.commandePointeur
        stdout: StdioCollector { onStreamFinished: racine.programmerCurseur(text) }
    }

    property Timer minuteurCurseur: Timer { onTriggered: racine.montrerCurseur() }

    property Process processusCurseur: Process {
        onExited: (code) => { if (code !== 0) console.warn("EtatVague : " + racine.commandeCurseur.join(" ") + " a échoué (" + code + ")") }
    }

    // FrameAnimation chargement — fait avancer ta à chaque image pendant l'attente, pour la crête qui respire.
    property FrameAnimation chargement: FrameAnimation {
        running: racine.phase === "attente" && !racine.reduit
        onTriggered: racine.ta += frameTime
    }

    // Timer gel — une image figée qui n'arrive pas (écran débranché, capture refusée) ne retient pas la saisie : au
    // plafond du gel, la bascule part avec les seuls écrans prêts, et l'écart est noté.
    property Timer gel: Timer {
        onTriggered: {
            console.warn("EtatVague : image absente pour " + racine.attendus.filter(e => !racine._prets.includes(e)).join(", ")
                         + " après " + interval + " ms, bascule avec les écrans prêts")
            racine.attendus = racine._prets.slice()
            racine.basculer()
        }
    }

    property Timer plafond: Timer {
        onTriggered: {
            console.warn("EtatVague : signal de fin absent après " + interval + " ms, l'onde part quand même")
            racine.lancerOnde()
        }
    }

    IpcHandler {
        target: "vague"

        // jour, nuit, bascule — demandent une bascule animée. Entrées : aucune. Sortie : aucune. Erreurs : aucune.
        // Dépendances : racine.demander.
        function jour(): void { racine.demander("jour") }
        function nuit(): void { racine.demander("nuit") }
        function bascule(): void { racine.demander("bascule") }

        // terminer — fin immédiate de la vague (appelée par dunei-capture avant une capture). Entrées : aucune.
        // Sortie : vrai si une vague était en cours (l'appelant laisse alors une image se présenter sans elle).
        // Erreurs : aucune. Dépendances : racine.terminer.
        function terminer(): bool { const enCours = racine.phase !== "repos"; racine.terminer(); return enCours }

        // etat — état courant, pour les essais. Entrées : aucune. Sortie : JSON {phase, cible, progres, reduit, gels, curseurEnAttente,
        // attendus, prets}.
        // Erreurs : aucune. Dépendances : racine.
        function etat(): string {
            return JSON.stringify({ phase: racine.phase, cible: racine.cible, progres: racine.progres,
                                    reduit: racine.reduit, gels: racine.gels, attendus: racine.attendus,
                                    prets: racine._prets, rayonAnneau: racine.rayonAnneau,
                                    amplitudeAnneau: racine.amplitudeAnneau, r0: racine.r0,
                                    curseurEnAttente: racine.curseurEnAttente })
        }
    }
}
