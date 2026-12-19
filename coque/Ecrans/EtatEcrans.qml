pragma Singleton

import QtQuick
import Quickshell
import Quickshell.Io
import Quickshell.Hyprland
import "ecrans.js" as Ecrans
import "../Parametres"
import "../Theme"

// EtatEcrans — état et réglage des écrans de la machine (L2-102).
// Rôle : lit les écrans par « hyprctl monitors all -j », l'état du couvercle auprès de logind et le fichier d'état
// (~/.local/state/dunei/ecrans.lua) ; applique un agencement à chaud en appelant, par « hyprctl eval », la fonction
// appliquer de config/hypr/modules/agencement.lua, qui seule met les règles en forme. Un déplacement s'applique et
// s'écrit aussitôt. Tout autre réglage ouvre un essai : un minuteur transitoire de systemd, armé avant l'application,
// recharge Hyprland au bout de 15 s, ce qui efface les règles évaluées et réapplique le fichier, donc l'ancien
// réglage, même si la coque est tombée ; garder arrête le minuteur puis écrit le fichier, retablir l'arrête et
// recharge. Un déplacement pendant l'essai le rejoint et relance les 15 s. Un rechargement venu d'ailleurs, ou un
// changement d'ensemble, clôt l'essai sans rien écrire. Déclare la condition « ecrans-plusieurs » à EtatParametres.
// Entrées : hyprctl, systemdRun, systemctl, lecteurCapot (commandes, remplacées par les essais) ; fichier, chemin du
// fichier d'état ; IPC « ecrans » ci-dessous ; événements bruts de Hyprland.
// Sorties : ecrans, cle, fichierLu, confirme, essai, restant, capotFerme, resume, numeros, identifie ; signaux relu() après chaque
// lecture et identification(numeros) ; journal « ecrans : relu ».
// Erreurs : un outil qui échoue interrompt la suite en cours avec une ligne au journal ; un minuteur refusé rétablit et
// n'applique rien. Dépendances : quickshell ≥ 0.3 (Quickshell.Io : Process, FileView ; Quickshell.Hyprland : Hyprland),
// ecrans.js, EtatParametres, Theme (durées d'Identifier), hyprctl, systemd-run, systemctl, busctl.
Singleton {
    id: racine

    property var hyprctl: ["hyprctl"]
    property var systemdRun: ["systemd-run"]
    property var systemctl: ["systemctl"]
    property var lecteurCapot: ["busctl", "get-property", "org.freedesktop.login1", "/org/freedesktop/login1",
                                "org.freedesktop.login1.Manager", "LidClosed"]
    property string fichier: (Quickshell.env("XDG_STATE_HOME") || Quickshell.env("HOME") + "/.local/state")
                             + "/dunei/ecrans.lua"
    // Durée de l'essai, en secondes, et nom de l'unité transitoire du minuteur de retour.
    readonly property int duree: 15
    readonly property string unite: "dunei-ecrans-retour"

    property var ecrans: []
    readonly property string cle: Ecrans.cleEnsemble(ecrans)
    property var fichierLu: null
    readonly property var confirme: (fichierLu && fichierLu.ensembles && fichierLu.ensembles[cle]) || ({})
    property bool essai: false
    property int restant: 0
    property bool capotFerme: false
    // Ce qui a changé, pour le dialogue de l'essai : « Échelle : 125 % », par exemple.
    property string resume: ""
    // Agencement appliqué pendant l'essai, et clé de l'ensemble essayé.
    property var propose: null
    property string cleEssai: ""
    // Numéros montrés sur les écrans par « Identifier », { <sortie>: <numéro> }, vide le reste du temps ; identifie, vrai
    // tant qu'ils s'affichent, faux pendant leur effacement.
    property var numeros: ({})
    property bool identifie: false

    signal relu()
    signal identification(var numeros)

    // Suite d'étapes en attente : { commande, requis, lire, echec, si } ou { ecrire, requis, echec } ; la première est en
    // cours. ecrire rend le texte au moment d'écrire ; une étape dont la fonction si rend faux est sautée. Une étape qui
    // porte un numéro d'essai est sautée si cet essai n'est plus le présent.
    property var _file: []
    property int _essai: 0
    property bool _occupe: false

    Component.onCompleted: relire()
    onEcransChanged: EtatParametres.declarer("ecrans-plusieurs", ecrans.length >= 2)

    // relire — relit le couvercle, les écrans et le fichier d'état. Entrées : aucune. Sortie : aucune ; signal relu
    // et « ecrans : relu » au journal une fois fait. Erreurs : aucune. Dépendances : enfiler.
    function relire() {
        enfiler([{ commande: lecteurCapot, lire: t => { capotFerme = /^b true/.test(t) } },
                 { commande: hyprctl.concat(["monitors", "all", "-j"]), requis: true, lire: t => adopter(t) }])
    }

    // adopter — pose le relevé des écrans et le fichier d'état lu ; clôt un essai si l'ensemble a changé.
    // Entrée : json, le relevé de Hyprland. Sortie : aucune. Erreurs : un relevé invalide est journalisé et ignoré.
    // Dépendances : Ecrans.sorties, Ecrans.depuisLua, vue, fermerEssai.
    function adopter(json) {
        try {
            ecrans = Ecrans.sorties(json)
        } catch (e) {
            console.warn("ecrans : relevé illisible : " + e.message)
            return
        }
        lireFichier()
        if (essai && cle !== cleEssai) fermerEssai()
        console.log("ecrans : relu")
        relu()
    }

    // lireFichier — relit le fichier d'état. Entrées : aucune. Sortie : vrai si le fichier porte un texte que la coque ne
    // reconnaît pas, et que l'écriture suivante perdrait ; fichierLu est posé. Erreurs : aucune.
    // Dépendances : vue, Ecrans.depuisLua, Ecrans.reconnu.
    function lireFichier() {
        vue.reload()
        const texte = vue.text()
        fichierLu = Ecrans.depuisLua(texte)
        return texte.trim() !== "" && !Ecrans.reconnu(fichierLu)
    }

    // ecran — écran de la liste par son nom de sortie. Entrée : nom. Sortie : l'écran, ou undefined.
    // Erreurs : aucune. Dépendances : ecrans.
    function ecran(nom) { return ecrans.find(e => e.nom === nom) }

    // commandeEval — code Lua envoyé à Hyprland pour appliquer un agencement. Entrée : ag, l'agencement.
    // Sortie : « require("modules.agencement").appliquer(<table>) », sur une seule ligne ; le module lit lui-même le
    // couvercle à cet instant. Erreurs : aucune. Dépendances : Ecrans.versLua.
    function commandeEval(ag) {
        return 'require("modules.agencement").appliquer(' + Ecrans.versLua(ag).replace(/^return /, "").trim().replace(/\n\s*/g, " ") + ")"
    }

    // ecrireFichier — étapes d'écriture du fichier d'état avec l'agencement de l'ensemble courant.
    // Entrée : ag, l'agencement. Sortie : liste d'étapes. Le fichier est relu juste avant, pour garder une retouche faite à
    // la main ; un texte que la coque ne reconnaît pas est d'abord copié en « <fichier>.copie ». Erreurs : copie ou écriture
    // impossible → rien n'est écrit et Hyprland recharge l'agencement enregistré, pour que l'écran ne montre pas un réglage
    // perdu. Dépendances : lireFichier, Ecrans.fusionner, Ecrans.versLua, recharger, cp.
    function ecrireFichier(ag) {
        const ensemble = cle
        return [{ commande: ["mkdir", "-p", fichier.replace(/\/[^/]*$/, "")], requis: true, echec: recharger },
                { commande: ["cp", "-T", fichier, fichier + ".copie"], si: lireFichier, requis: true, echec: recharger },
                { ecrire: () => Ecrans.versLua(Ecrans.fusionner(fichierLu, ensemble, ag)), requis: true, echec: recharger }]
    }

    // deplacer — pose un écran lâché sur le plan, aimanté au côté le plus proche. Hors essai, l'agencement s'applique
    // et s'écrit aussitôt ; pendant un essai, il le rejoint. Entrées : nom, la sortie ; x, y, le point lâché en pixels
    // logiques. Sortie : aucune. Sans autre écran allumé, la place ne veut rien dire : le plan revient au réel.
    // Erreurs : aucune. Dépendances : Ecrans.deplier, Ecrans.aimanter, Ecrans.agencement, essayer, enfiler, relire.
    function deplacer(nom, x, y) {
        if (!ecrans.some(e => e.allume && e.nom !== nom)) return relire()
        const r = Ecrans.aimanter(Ecrans.deplier(ecrans, capotFerme, confirme), nom, x, y)
        if (essai) return essayer(r)
        const ag = Ecrans.agencement(r)
        enfiler([{ commande: hyprctl.concat(["eval", commandeEval(ag)]), requis: true }].concat(ecrireFichier(ag)))
        rafraichir()
    }

    // regler — change un réglage d'un écran et ouvre (ou prolonge) l'essai.
    // Entrées : nom, la sortie ; champ, « mode » (valeur « LxH@F »), « echelle », « rotation » (0 à 3) ou « allume » ;
    // valeur. Sortie : aucune. Refusé sans effet : éteindre le dernier écran allumé, ou toucher à l'allumage de l'écran
    // interne capot fermé. Une échelle que la nouvelle résolution refuse est ramenée à la plus proche ; un écran
    // rallumé se pose à droite de l'ensemble. Erreurs : aucune. Dépendances : ecrans.js, essayer.
    function regler(nom, champ, valeur) {
        const avant = ecran(nom)
        if (!avant) return
        if (champ === "allume" && (capotFerme && avant.interne
                                   || !valeur && !ecrans.some(e => e.allume && e.nom !== nom))) return
        const r = Ecrans.deplier(ecrans, capotFerme, confirme), e = r.find(o => o.nom === nom)
        if (champ === "mode") {
            const m = Ecrans.lireMode(valeur)
            if (!m) return
            e.mode = m
            const permises = Ecrans.echellesPermises(e.mode.l, e.mode.h)
            if (permises.length && permises.indexOf(e.echelle) < 0) e.echelle = Ecrans.echelleProche(e.echelle, permises)
            resume = qsTr("Résolution : %1 × %2, %3 Hz").arg(e.mode.l).arg(e.mode.h).arg(Ecrans.hertz(e.mode.f))
        } else if (champ === "echelle") {
            e.echelle = valeur
            resume = qsTr("Échelle : %1 %").arg(Math.round(valeur * 100))
        } else if (champ === "rotation") {
            e.rotation = valeur
            resume = qsTr("Rotation : %1°").arg(valeur * 90)
        } else if (champ === "allume") {
            e.allume = valeur
            if (valeur) { e.x = 1e6; e.y = 0 }
            resume = valeur ? qsTr("Écran allumé") : qsTr("Écran éteint")
        } else return
        essayer(Ecrans.recoller(r))
    }

    // essayer — applique un agencement en essai : minuteur de retour arrêté puis réarmé, application seulement si
    // systemd l'a accepté, décompte relancé. Entrée : r, la liste d'écrans voulue, dépliée. Sortie : aucune.
    // Erreurs : minuteur ou application refusés → l'essai se rétablit, une ligne au journal.
    // Choix : sans AccuracySec, systemd s'accorde jusqu'à une minute de retard (22 s relevées pour 5 demandées) ;
    // --collect libère le nom de l'unité même si le rechargement échoue.
    // Dépendances : Ecrans.agencement, commandeEval, enfiler, rafraichir, decompte.
    function essayer(r) {
        const n = ++_essai
        propose = Ecrans.agencement(r)
        cleEssai = cle
        essai = true
        restant = duree
        decompte.restart()
        enfiler([{ commande: systemctl.concat(["--user", "stop", unite + ".timer"]), essai: n },
                 { commande: systemdRun.concat(["--user", "--unit=" + unite, "--on-active=" + duree + "s",
                                                "--timer-property=AccuracySec=100ms", "--collect", "hyprctl", "reload"]),
                   essai: n, requis: true, echec: retablir },
                 { commande: hyprctl.concat(["eval", commandeEval(propose)]), essai: n, applique: true, requis: true,
                   echec: retablir }])
        rafraichir()
    }

    // garder — confirme l'essai : le minuteur s'arrête, puis le fichier s'écrit. Les étapes de l'essai encore en attente
    // s'exécutent d'abord. Entrées : aucune. Sortie : aucune. Erreurs : celles d'ecrireFichier ; sans essai, rien.
    // Dépendances : ecrireFichier, enfiler, relecture.
    function garder() {
        if (!essai) return
        const ag = propose
        essai = false
        propose = null
        decompte.stop()
        enfiler([{ commande: systemctl.concat(["--user", "stop", unite + ".timer"]) }].concat(ecrireFichier(ag)))
        relecture.restart()
    }

    // retablir — annule l'essai : le minuteur s'arrête et Hyprland recharge le réglage enregistré.
    // Entrées : aucune. Sortie : aucune. Erreurs : aucune ; sans essai, rien. Dépendances : fermerEssai, recharger.
    function retablir() {
        if (!essai) return
        fermerEssai()
        recharger()
    }

    // recharger — fait relire à Hyprland sa configuration, donc l'agencement enregistré. Entrées : aucune.
    // Sortie : aucune. Erreurs : aucune. Dépendances : enfiler, hyprctl.
    function recharger() { enfiler([{ commande: hyprctl.concat(["reload"]) }]) }

    // fermerEssai — clôt l'essai sans rien écrire : ses étapes en attente sont périmées, et le minuteur de retour
    // s'arrête. Une application déjà partie est annulée par un rechargement. Entrées : aucune. Sortie : aucune.
    // Erreurs : aucune. Dépendances : decompte, enfiler, recharger.
    function fermerEssai() {
        const partie = _occupe && _file[0]?.applique
        _essai++
        essai = false
        propose = null
        decompte.stop()
        enfiler([{ commande: systemctl.concat(["--user", "stop", unite + ".timer"]) }])
        if (partie) recharger()
    }

    // identifier — affiche sur chaque écran le numéro de sa vignette, pendant ecrans.identifier_ms ; un nouvel appel
    // relance l'affichage. Entrées : aucune. Sortie : numeros et identifie ; signal identification({ nom de sortie:
    // numéro }), numéros dans l'ordre de ecrans. Erreurs : aucune. Dépendances : ecrans, affichage, effacement.
    function identifier() {
        const n = {}
        ecrans.forEach((e, i) => { n[e.nom] = i + 1 })
        effacement.stop()
        numeros = n
        identifie = true
        affichage.restart()
        identification(n)
    }

    // surEvenement — suit les événements bruts de Hyprland. Entrées : nom, data. Sortie : aucune. Un rechargement clôt
    // l'essai, car il a rétabli l'agencement enregistré ; un écran ajouté ou retiré fait relire, ce qui clôt l'essai si
    // l'ensemble a changé (un écran éteint reste dans l'ensemble). Hyprland n'applique ses règles qu'un peu après
    // l'événement, et sans le dire : une seconde lecture suit. Erreurs : aucune. Dépendances : fermerEssai, relire,
    // relecture.
    function surEvenement(nom, data) {
        if (nom === "configreloaded") {
            if (essai) fermerEssai()
        } else if (nom !== "monitoradded" && nom !== "monitorremoved") return
        relire()
        relecture.restart()
    }

    // rafraichir — après une application, demande à Quickshell de relire les écrans, puis relit le relevé complet, et
    // encore une fois quand Hyprland a fini d'appliquer. Entrées : aucune. Sortie : aucune. Erreurs : aucune.
    // Dépendances : Hyprland.refreshMonitors, relire, relecture.
    function rafraichir() {
        enfiler([{ fin: () => { Hyprland.refreshMonitors(); relecture.restart() } }])
        relire()
    }

    // enfiler — ajoute des étapes à la suite et la lance si elle est au repos. Entrée : etapes, liste. Sortie : aucune.
    // Erreurs : aucune. Dépendances : suivante.
    function enfiler(etapes) {
        _file = _file.concat(etapes)
        if (!_occupe) suivante()
    }

    // suivante — exécute la première étape en attente : une commande (Process), une écriture (FileView) ou une
    // fonction (fin). Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : execution, vue.
    function suivante() {
        if (!_file.length) { _occupe = false; return }
        _occupe = true
        const e = _file[0]
        if (e.essai !== undefined && e.essai !== _essai) { _file.shift(); return suivante() }
        if (e.si && !e.si()) { _file.shift(); return suivante() }
        if (e.fin) { e.fin(); return terminer(true) }
        if (e.ecrire !== undefined) {
            vue.path = fichier
            return vue.setText(e.ecrire())
        }
        execution.command = e.commande
        execution.running = true
    }

    // terminer — clôt l'étape en cours. Entrées : reussi, son issue ; sortie, le texte rendu. Sortie : aucune. Une étape
    // requise qui échoue vide la suite, appelle son echec s'il existe et, sauf si c'était une lecture, fait relire les
    // écrans, pour que la page montre ce qui est vraiment appliqué. Erreurs : aucune. Dépendances : suivante, relire.
    function terminer(reussi, sortie) {
        const e = _file.shift()
        if (reussi && e.lire) e.lire(sortie)
        if (!reussi && e.requis) {
            console.warn("ecrans : échec de « " + (e.commande || ["écriture"]).join(" ") + " », suite abandonnée")
            _file = []
            if (e.echec) e.echec()
            if (!e.lire) relire()
        }
        Qt.callLater(suivante)
    }

    Process {
        id: execution
        stdout: StdioCollector { id: collecte }
        // La collecte se termine après exited : on attend son texte avant de clore l'étape.
        property int code: 0
        onExited: code => { execution.code = code }
        onRunningChanged: if (!running) Qt.callLater(() => racine.terminer(execution.code === 0, collecte.text))
    }

    // Fichier d'état : lu d'un bloc à la demande, écrit de façon atomique (fichier temporaire puis renommage).
    FileView {
        id: vue
        path: racine.fichier
        blockAllReads: true
        printErrors: false
        atomicWrites: true
        onSaved: racine.terminer(true)
        onSaveFailed: err => racine.terminer(false)
    }

    // Seconde lecture des écrans, une fois les règles de Hyprland appliquées ; le module d'agencement les émet 50 ms après
    // un branchement (DELAI), et elles ne valent qu'au rendu suivant.
    Timer {
        id: relecture
        interval: 200
        onTriggered: racine.relire()
    }

    // Décompte affiché de l'essai. À zéro, la coque rétablit elle-même ; le minuteur de systemd le fait si elle est morte.
    Timer {
        id: decompte
        interval: 1000
        repeat: true
        onTriggered: if (--racine.restant <= 0) racine.retablir()
    }

    // Affichage des numéros, puis leur effacement au ressort, au terme duquel les calques sont retirés.
    Timer {
        id: affichage
        interval: Theme.ecrans?.identifierMs ?? 0
        onTriggered: { racine.identifie = false; effacement.restart() }
    }
    Timer {
        id: effacement
        interval: Theme.motion?.transitions?.overlay?.out?.settle_ms ?? 0
        onTriggered: racine.numeros = ({})
    }

    Connections {
        target: Hyprland
        function onRawEvent(e) { racine.surEvenement(e.name, e.data) }
    }

    IpcHandler {
        target: "ecrans"

        // etat — état du singleton. Entrées : aucune. Sortie : JSON { ecrans, cle, confirme, essai, restant,
        // capotFerme, resume }. Erreurs : aucune. Dépendances : propriétés du singleton.
        function etat(): string {
            return JSON.stringify({ ecrans: racine.ecrans, cle: racine.cle, confirme: racine.confirme, essai: racine.essai,
                                    restant: racine.restant, capotFerme: racine.capotFerme, resume: racine.resume })
        }
        // deplacer, regler, garder, retablir, identifier — relais des fonctions du singleton. Entrées : nom, la
        // sortie ; x, y, le point lâché ; champ et valeurJson, le réglage et sa valeur en JSON. Sortie : aucune.
        // Erreurs : JSON invalide → exception au journal. Dépendances : fonctions du singleton.
        function deplacer(nom: string, x: int, y: int): void { racine.deplacer(nom, x, y) }
        function regler(nom: string, champ: string, valeurJson: string): void {
            racine.regler(nom, champ, champ === "mode" ? valeurJson : JSON.parse(valeurJson))
        }
        function garder(): void { racine.garder() }
        function retablir(): void { racine.retablir() }
        function identifier(): void { racine.identifier() }
    }
}
