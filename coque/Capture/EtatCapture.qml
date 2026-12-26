pragma Singleton
import QtQuick
import Quickshell
import Quickshell.Io
import Quickshell.Hyprland
import "../Theme"
import "capture.js" as Logique

// EtatCapture — état unique de la capture d'écran de la coque (L2-30) : mode, sélection, fenêtre survolée et IPC.
// Rôle : ouvre le calque de capture dans un mode (« zone » ou « fenetre »), le referme, et traduit les gestes reçus
// des calques (appui, glisser, relâcher, survol, clic, touches) en une sélection tenue en pixels réels (capture.js).
// Chaque ouverture depuis l'état fermé est un gel (gels) : les calques figent alors leur écran, et les fenêtres et
// les moniteurs sont relevés au même instant par « hyprctl -j clients » et « hyprctl -j monitors », avec la position
// du pointeur (« hyprctl -j cursorpos »), qui devient la position connue du pointeur (pointeur) : un pointeur
// immobile reçoit aussitôt la découpe de sa fenêtre, sans attendre l'entrée du pointeur sur le calque. Ce relevé, et non
// Hyprland.refreshToplevels, dont la réponse arrive sans signal de fin et dont les lastIpcObject peuvent dater du
// relevé précédent, donne la liste des fenêtres de chaque écran, figée jusqu'à la fermeture ; tant qu'il n'est pas
// arrivé (quelques millisecondes), aucune fenêtre n'est survolée. Une sélection valide demande un chemin à
// « dunei-capture chemin », puis émet enregistrer(ecran, selection, chemin) ; le calque de cet écran fait l'image de
// l'écran figé entier et la confie à ecrire(chemin, resultat), qui l'écrit dans <chemin>.plein.png et lance, détaché,
// « dunei-capture rogner <chemin>.plein.png <chemin> <px> <py> <pw> <ph> » : le rognage en pixels réels sous le nom
// final, le retrait de l'image entière, puis la copie et la
// notification. Tant que ce chemin et cette écriture sont en cours (attente), les gestes sont ignorés ; une
// annulation pendant ce temps (Échap, rechargement) n'écrit ni n'annonce rien.
// Le partage d'écran (L3-02) emprunte le mode zone par demanderZone(rendre) : la zone tracée n'est alors ni écrite ni
// annoncée, mais rendue à rendre, une fois le calque effacé de son écran, pour que la première image partagée ne le
// montre pas ; tout abandon, Print et SHIFT + Print compris, rend null aussitôt.
// Entrées : IPC « capture » : zone, fenetre, annuler, etat ; substitut, réservé aux coques d'essai : {ecrans: {nom:
//           {largeur, hauteur, echelle}}}, à la place de Quickshell.screens et de Hyprland.monitors, que la plateforme
//           offscreen n'a pas ; saisie, vrai par défaut : faux, les calques ne prennent ni clavier ni pointeur (coques
//           d'essai) ; demanderZone, effacer.
// Sorties : mode (« », « zone » ou « fenetre ») ; ouvert ; ecran, nom de l'écran où la sélection a commencé (« »
//           sinon) ; selection ({x, y, w, h} logiques et {pw, ph} réels, ou null) ; survol (fenêtre sous le pointeur,
//           même forme plus adresse, ou null) ; rayon, decoration:rounding de Hyprland lu à l'ouverture ; gels ;
//           listes, les fenêtres figées de chaque écran ;
//           attente ; zone, la zone demandée qui attend l'effacement du calque ({ecran, x, y, w, h}, ou null) ; signal enregistrer(ecran, selection, chemin). Sélection et survol restent posés après la
//           fermeture, pour le fondu de sortie, et sont effacés à l'ouverture suivante.
// Erreurs : aucune levée ; un chemin introuvable, un script qui ne démarre pas ou une écriture manquée referment le
//           calque, se journalisent par console.warn et sont notifiés (« Capture échouée », echouer) : une capture
//           n'est jamais perdue en silence ; un relevé illisible laisse les écrans sans fenêtre ; un calque qui ne
//           s'annonce pas effacé en delays.garde (écran débranché) est journalisé et la zone est rendue quand même.
// Dépendances : quickshell ≥ 0.3 (Singleton, Process, StdioCollector, IpcHandler, Quickshell.execDetached,
//           Hyprland.monitors), dunei-capture (chemin, rogner), hyprctl (clients, monitors, cursorpos, getoption),
//           notify-send (« Capture échouée »), capture.js
//           (rectangle, assezGrand, SEUIL, fenetres, sous), Theme.motion (delays.garde).
Singleton {
    id: racine

    property string mode: ""
    readonly property bool ouvert: mode !== ""
    property string ecran: ""
    property var selection: null
    property var survol: null
    property real rayon: 0
    property int gels: 0
    property bool attente: false
    property var substitut: null
    property bool saisie: true
    // Demandeur d'une zone (voir demanderZone), null pour une capture ordinaire ; zone tracée qui attend l'effacement.
    property var rendre: null
    property var zone: null
    // Point de départ de la sélection de zone pendant l'appui, null sinon.
    property var depart: null
    // Fenêtres figées de chaque écran pour l'ouverture en cours, par nom d'écran.
    property var listes: ({})
    // Relevé de l'ouverture : clients et moniteurs de hyprctl, null tant qu'ils ne sont pas arrivés.
    property var clients: null
    property var moniteurs: null
    property var curseur: null
    // Vrai tant que le chemin demandé n'est pas revenu.
    property bool demande: false
    // Dernière position connue du pointeur depuis l'ouverture ({ecran, x, y}), null sinon : le relevé des fenêtres et
    // la bascule vers le mode fenêtre y découpent aussitôt la fenêtre, sans attendre un mouvement.
    property var pointeur: null

    signal enregistrer(string ecran, var selection, string chemin)

    // demander — réponse à une touche de capture. Fermé, ouvre dans la variante (un gel) ; ouvert dans la même
    // variante, annule ; ouvert dans l'autre, change de mode sans nouveau gel, et découpe aussitôt la fenêtre sous la
    // dernière position connue du pointeur.
    // Entrée : variante, « zone » ou « fenetre ». Sortie : aucune. Erreurs : aucune ; une autre variante, ou une
    // demande pendant l'écriture, ne fait rien ; pendant une zone demandée, l'une ou l'autre l'abandonne.
    // Dépendances : ouvrir, annuler, pointeur, survoler, rendre.
    function demander(variante: string) {
        if (attente || (variante !== "zone" && variante !== "fenetre")) return
        if (!ouvert) ouvrir(variante)
        else if (variante === mode || rendre) annuler()
        else {
            mode = variante; selection = null; survol = null; depart = null
            if (pointeur) survoler(pointeur.ecran, pointeur.x, pointeur.y)
        }
    }

    // demanderZone — ouvre le calque en mode zone pour un demandeur, sans rien écrire ni annoncer.
    // Entrée : rendre, une fonction appelée une seule fois, avec {ecran, x, y, w, h} (points logiques, relatifs à
    // l'écran) après l'effacement du calque, ou avec null si le tracé est abandonné. Sortie : aucune. Erreurs : aucune ;
    // un calque déjà ouvert rend null aussitôt et n'est pas touché. Dépendances : ouvrir, rendre.
    function demanderZone(rendre: var) {
        if (ouvert) return rendre(null)
        ouvrir("zone")
        racine.rendre = rendre
    }

    // effacer — le calque de l'écran tracé n'est plus visible : la zone demandée est rendue. Appelée par CalqueCapture.
    // Entrées, sortie : aucune. Erreurs : aucune ; sans zone en attente, rien. Dépendances : zone, rendreZone.
    function effacer() { if (zone) rendreZone(zone) }

    // rendreZone — remet sa réponse au demandeur, oublié d'abord : une seule réponse part.
    // Entrée : valeur, la zone ou null. Sortie : aucune. Erreurs : aucune ; sans demandeur, rien.
    // Dépendances : rendre, zone, garde.
    function rendreZone(valeur: var) {
        const r = rendre
        rendre = null; zone = null
        garde.stop()
        if (r) r(valeur)
    }

    // ouvrir — gèle les écrans et ouvre le calque dans un mode : efface la sélection précédente, relève fenêtres,
    // moniteurs et rayon des fenêtres ; une zone demandée qui attendait l'effacement est abandonnée, car le calque
    // reparaîtrait dans le partage. Entrée : variante. Sortie : aucune. Erreurs : aucune.
    // Dépendances : rendreZone, releveClients, releveMoniteurs, releveCurseur, arrondi.
    function ouvrir(variante: string) {
        rendreZone(null)
        ecran = ""; selection = null; survol = null; depart = null; listes = ({}); clients = null; moniteurs = null
        pointeur = null; curseur = null
        gels++
        mode = variante
        releveClients.running = true
        releveMoniteurs.running = true
        releveCurseur.running = true
        arrondi.running = true
    }

    // figer — une fois clients, moniteurs et pointeur relevés, fige la liste des fenêtres candidates de chaque écran,
    // pose la position connue du pointeur et y survole. Entrées : aucune. Sortie : aucune ; listes est remplacée.
    // Erreurs : aucune ; un client sans position, un moniteur sans bureau actif, ou un pointeur illisible ou hors de
    // tout écran, est ignoré. Dépendances : clients, moniteurs, curseur, pointeur, geometrie, survoler,
    // Logique.fenetres.
    function figer() {
        if (!clients || !moniteurs || !curseur) return
        const valides = clients.filter(c => c?.at && c?.size && c?.workspace)
        const l = {}
        for (const m of moniteurs) if (m?.activeWorkspace) l[m.name] = Logique.fenetres(valides, m)
        listes = l
        // Le pointeur relevé, dans le repère de l'écran qui le contient, sauf si un survol réel l'a déjà donné.
        const m = moniteurs.find(m => { const g = geometrie(m.name)
            return curseur.x >= m.x && curseur.x < m.x + g.largeur && curseur.y >= m.y && curseur.y < m.y + g.hauteur })
        if (!pointeur && m) pointeur = { ecran: m.name, x: curseur.x - m.x, y: curseur.y - m.y }
        if (pointeur) survoler(pointeur.ecran, pointeur.x, pointeur.y)
    }

    // annuler — referme le calque sans rien enregistrer (Échap, clic droit, IPC, rechargement de la coque) ; une zone
    // demandée est rendue nulle.
    // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : mode, attente, depart, rendreZone.
    function annuler() { mode = ""; attente = false; demande = false; depart = null; rendreZone(null) }

    // geometrie — taille logique et échelle d'un écran.
    // Entrée : nom, celui de l'écran. Sortie : {largeur, hauteur, echelle}.
    // Erreurs : aucune ; un écran inconnu donne une taille nulle à l'échelle 1. Dépendances : substitut,
    // Quickshell.screens, Hyprland.monitors.
    function geometrie(nom: string): var {
        if (substitut) return substitut.ecrans[nom] ?? { largeur: 0, hauteur: 0, echelle: 1 }
        const s = Array.from(Quickshell.screens).find(s => s.name === nom)
        const m = Hyprland.monitors.values.find(m => m.name === nom)
        return { largeur: s?.width ?? 0, hauteur: s?.height ?? 0, echelle: m?.scale ?? s?.devicePixelRatio ?? 1 }
    }

    // borne — rectangle normalisé, borné à un écran et aligné sur ses pixels réels.
    // Entrées : nom, l'écran ; ax, ay, bx, by, deux points logiques. Sortie : voir Logique.rectangle.
    // Erreurs : aucune. Dépendances : geometrie, Logique.rectangle.
    function borne(nom: string, ax: real, ay: real, bx: real, by: real): var {
        const g = geometrie(nom)
        return Logique.rectangle(ax, ay, bx, by, g.echelle, g.largeur, g.hauteur)
    }

    // fenetresDe — fenêtres candidates d'un écran, figées à l'ouverture.
    // Entrée : nom, l'écran. Sortie : la liste de Logique.fenetres, vide avant l'arrivée du relevé.
    // Erreurs : aucune. Dépendances : listes.
    function fenetresDe(nom: string): var { return listes[nom] ?? [] }

    // appuyer — appui du bouton gauche en mode zone : la sélection commence sur cet écran.
    // Entrées : nom, l'écran ; x, y, le point logique dans l'écran. Sortie : aucune. Erreurs : aucune ; hors du mode
    // zone ou pendant l'écriture, rien. Dépendances : borne.
    function appuyer(nom: string, x: real, y: real) {
        if (mode !== "zone" || attente) return
        ecran = nom
        depart = { x, y }
        selection = borne(nom, x, y, x, y)
    }

    // glisser — déplacement du pointeur, bouton tenu : la sélection suit, bornée à l'écran de départ, sans ressort.
    // Entrées : x, y, le point logique dans l'écran de départ. Sortie : aucune. Erreurs : aucune ; sans appui, rien.
    // Dépendances : depart, borne.
    function glisser(x: real, y: real) {
        if (depart && !attente) selection = borne(ecran, depart.x, depart.y, x, y)
    }

    // relacher — relâchement du bouton gauche : en zone, une sélection assez grande s'enregistre, une trop petite
    // (simple clic) s'efface et le calque reste ouvert ; en mode fenêtre, vaut un clic.
    // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : cliquer, valider, Logique.assezGrand.
    function relacher() {
        if (mode === "fenetre") return cliquer()
        if (!depart || attente) return
        depart = null
        if (selection && Logique.assezGrand(selection, Logique.SEUIL)) valider()
        else selection = null
    }

    // survoler — survol du pointeur : sa position est retenue (pointeur) dans les deux modes ; en mode fenêtre, la
    // fenêtre figée sous le point devient le survol, bornée à l'écran. Entrées : nom, l'écran ; x, y, le point
    // logique. Sortie : aucune. Erreurs : aucune ; hors du mode fenêtre ou pendant l'écriture, pas de survol.
    // Dépendances : pointeur, fenetresDe, borne, Logique.sous.
    function survoler(nom: string, x: real, y: real) {
        if (ouvert) pointeur = { ecran: nom, x, y }
        if (mode !== "fenetre" || attente) return
        const f = Logique.sous(x, y, fenetresDe(nom))
        ecran = nom
        survol = f ? Object.assign(borne(nom, f.x, f.y, f.x + f.w, f.y + f.h),
                                   { adresse: f.adresse, pleinEcran: f.pleinEcran }) : null
    }

    // cliquer — enregistre la fenêtre survolée. Entrées : aucune. Sortie : aucune. Erreurs : aucune ; sans fenêtre
    // sous le pointeur, hors du mode fenêtre ou pendant l'écriture, rien. Dépendances : survol, valider.
    function cliquer() {
        if (mode !== "fenetre" || !survol || attente) return
        const s = survol
        selection = { x: s.x, y: s.y, w: s.w, h: s.h, pw: s.pw, ph: s.ph }
        valider()
    }

    // parcourir — au clavier, fait passer le survol à la fenêtre voisine, dans l'ordre de l'écran (de haut en bas, puis de
    // gauche à droite) ; sans survol, la première ou la dernière. Le survol clavier est le survol du pointeur : même
    // découpe, même marque. Entrée : sens, 1 vers la suivante, -1 vers la précédente. Sortie : aucune. Erreurs : aucune ;
    // hors du mode fenêtre, pendant l'écriture ou sans fenêtre, rien ; aux extrémités, la fenêtre reste. Dépendances :
    // listes, ecran, pointeur, survol, borne.
    function parcourir(sens: int) {
        if (mode !== "fenetre" || attente) return
        const nom = ecran !== "" ? ecran : pointeur?.ecran ?? Object.keys(listes)[0] ?? ""
        const l = fenetresDe(nom).slice().sort((a, b) => a.y - b.y || a.x - b.x)
        if (!l.length) return
        const i = l.findIndex(f => f.adresse === survol?.adresse)
        const f = l[i < 0 ? (sens > 0 ? 0 : l.length - 1) : Math.max(0, Math.min(l.length - 1, i + sens))]
        ecran = nom
        survol = Object.assign(borne(nom, f.x, f.y, f.x + f.w, f.y + f.h), { adresse: f.adresse, pleinEcran: f.pleinEcran })
    }

    // touche — action d'une touche reçue par un calque. Entrée : cle, code Qt de la touche (Qt.Key_*). Échap annule,
    // Entrée enregistre la fenêtre survolée, les flèches, Tab et Maj+Tab parcourent les fenêtres (mode fenêtre). La sélection d'une
    // zone, geste de pointage continu, reste au pointeur : seule exception au clavier.
    // Sortie : aucune. Erreurs : aucune ; une autre touche ne fait rien. Dépendances : annuler, cliquer, parcourir.
    function touche(cle: int) {
        if (cle === Qt.Key_Escape) annuler()
        else if (cle === Qt.Key_Return || cle === Qt.Key_Enter) cliquer()
        else if (cle === Qt.Key_Down || cle === Qt.Key_Right || cle === Qt.Key_Tab) parcourir(1)
        else if (cle === Qt.Key_Up || cle === Qt.Key_Left || cle === Qt.Key_Backtab) parcourir(-1)
    }

    // echouer — une capture perdue ne l'est jamais en silence : journal, notification « Capture échouée », puis
    // fermeture. Entrée : raison, la cause en clair. Sortie : aucune. Erreurs : aucune ; un échec de notify-send est
    // sans suite. Dépendances : Quickshell.execDetached, notify-send, annuler.
    function echouer(raison: string) {
        console.warn("capture : " + raison)
        Quickshell.execDetached(["notify-send", "-u", "critical", "Capture échouée", raison])
        annuler()
    }

    // valider — fige la sélection et demande un chemin de fichier ; la suite vient à la fin de demandeChemin. Une zone
    // demandée referme seulement le calque : elle est rendue à son effacement (effacer), au plus tard à la garde.
    // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : attente, demandeChemin, rendre, zone, garde.
    function valider() {
        if (rendre) {
            zone = { ecran, x: selection.x, y: selection.y, w: selection.w, h: selection.h }
            garde.restart()
            mode = ""
            return
        }
        attente = true
        demande = true
        demandeChemin.running = true
    }

    // ecrire — fin de l'image de l'écran figé entier, faite par le calque : l'écrit dans un fichier voisin de chemin
    // (<chemin>.plein.png), puis lance, détaché,
    // le rognage à la sélection en pixels réels suivi de l'annonce, et referme. La commande détachée survit à la
    // fermeture, notification et action comprises. Annulée entre-temps, la capture n'écrit ni n'annonce rien.
    // Entrées : chemin, le fichier ; resultat, l'objet de grabToImage (saveToFile). Sortie : aucune.
    // Erreurs : une écriture manquée passe par echouer. Dépendances : attente, ecran, selection, geometrie,
    // Quickshell.execDetached, dunei-capture (rogner), annuler, echouer.
    function ecrire(chemin: string, resultat: var) {
        if (!attente) return
        const s = selection, e = geometrie(ecran).echelle
        // L'image entière ne porte jamais le nom final : un rognage manqué ne laisse pas d'écran entier sous ce nom.
        const plein = chemin + ".plein.png"
        if (resultat.saveToFile(plein))
            Quickshell.execDetached(["dunei-capture", "rogner", plein, chemin, String(Math.round(s.x * e)),
                                     String(Math.round(s.y * e)), String(s.pw), String(s.ph)])
        else return echouer("l'image de l'écran n'a pas pu être écrite")
        annuler()
    }

    Timer {
        id: garde
        interval: Theme.motion?.delays.garde ?? 0
        // onTriggered — le calque ne s'est pas annoncé effacé : la zone est rendue quand même. Entrées, sortie :
        // aucune. Erreurs : journalisée par console.warn. Dépendances : racine.effacer.
        onTriggered: { console.warn("capture : calque non effacé à temps"); racine.effacer() }
    }

    Process {
        id: demandeChemin
        command: ["dunei-capture", "chemin"]
        stdout: StdioCollector { id: sortieChemin }

        // onExited — émet enregistrer avec le chemin reçu, si le calque attend encore ; sinon referme.
        // Entrée : code, code de sortie du script. Sortie : aucune. Erreurs : chemin vide ou script en échec,
        // journalisés, calque refermé. Dépendances : sortieChemin, attente, demande, enregistrer, annuler.
        onExited: code => {
            const chemin = sortieChemin.text.trim()
            racine.demande = false
            if (!racine.attente) return
            if (code === 0 && chemin) racine.enregistrer(racine.ecran, racine.selection, chemin)
            else racine.echouer("aucun chemin de fichier n'a été obtenu")
        }

        // onRunningChanged — un script qui ne démarre pas n'émet jamais exited : si le chemin n'est toujours pas revenu
        // au tour suivant l'arrêt, la capture est annulée, et les touches agissent de nouveau.
        // Entrées : aucune. Sortie : aucune. Erreurs : journalisée par console.warn. Dépendances : demande, annuler.
        onRunningChanged: if (!running) Qt.callLater(() => {
            if (!racine.demande) return
            racine.echouer("dunei-capture n'a pas démarré")
        })
    }

    Process {
        id: releveClients
        command: ["hyprctl", "-j", "clients"]
        stdout: StdioCollector {
            // onStreamFinished — retient les clients relevés et fige les listes si les moniteurs sont là.
            // Entrées : aucune. Sortie : aucune. Erreurs : une sortie illisible donne une liste vide.
            // Dépendances : racine.clients, racine.figer.
            onStreamFinished: { try { racine.clients = JSON.parse(text) } catch (e) { racine.clients = [] } racine.figer() }
        }
    }

    Process {
        id: releveCurseur
        command: ["hyprctl", "-j", "cursorpos"]
        stdout: StdioCollector {
            // onStreamFinished — retient la position globale du pointeur et fige les listes si le reste est là.
            // Entrées : aucune. Sortie : aucune. Erreurs : une sortie illisible donne un pointeur inconnu.
            // Dépendances : racine.curseur, racine.figer.
            onStreamFinished: { try { racine.curseur = JSON.parse(text) } catch (e) { racine.curseur = {} } racine.figer() }
        }
    }

    Process {
        id: releveMoniteurs
        command: ["hyprctl", "-j", "monitors"]
        stdout: StdioCollector {
            // onStreamFinished — retient les moniteurs relevés et fige les listes si les clients sont là.
            // Entrées : aucune. Sortie : aucune. Erreurs : une sortie illisible donne une liste vide.
            // Dépendances : racine.moniteurs, racine.figer.
            onStreamFinished: { try { racine.moniteurs = JSON.parse(text) } catch (e) { racine.moniteurs = [] } racine.figer() }
        }
    }

    Process {
        id: arrondi
        command: ["hyprctl", "getoption", "decoration:rounding", "-j"]
        stdout: StdioCollector {
            // onStreamFinished — retient le rayon des fenêtres. Entrées : aucune. Sortie : aucune.
            // Erreurs : une sortie illisible garde le rayon précédent. Dépendances : racine.rayon.
            onStreamFinished: { try { racine.rayon = JSON.parse(text).int ?? racine.rayon } catch (e) {} }
        }
    }

    IpcHandler {
        target: "capture"

        // zone — touche Print : sélection d'une zone. Entrées : aucune. Sortie : aucune. Erreurs : aucune.
        // Dépendances : racine.demander.
        function zone(): void { racine.demander("zone") }

        // fenetre — touche SHIFT + Print : choix d'une fenêtre. Entrées : aucune. Sortie : aucune. Erreurs : aucune.
        // Dépendances : racine.demander.
        function fenetre(): void { racine.demander("fenetre") }

        // annuler — referme le calque sans rien enregistrer. Entrées : aucune. Sortie : aucune. Erreurs : aucune.
        // Dépendances : racine.annuler.
        function annuler(): void { racine.annuler() }

        // etat — mode courant, pour les essais. Entrées : aucune. Sortie : « zone », « fenetre » ou « ».
        // Erreurs : aucune. Dépendances : racine.mode.
        function etat(): string { return racine.mode }
    }
}
