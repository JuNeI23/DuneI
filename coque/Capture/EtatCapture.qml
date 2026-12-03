pragma Singleton
import QtQuick
import Quickshell
import Quickshell.Io
import Quickshell.Hyprland
import "capture.js" as Logique

// EtatCapture — état unique de la capture d'écran de la coque (L2-30) : mode, sélection, fenêtre survolée et IPC.
// Rôle : ouvre le calque de capture dans un mode (« zone » ou « fenetre »), le referme, et traduit les gestes reçus
// des calques (appui, glisser, relâcher, survol, clic, touches) en une sélection tenue en pixels réels (capture.js).
// Chaque ouverture depuis l'état fermé est un gel (gels) : les calques figent alors leur écran, et la liste des
// fenêtres de chaque écran, lue à la première demande après l'ouverture, reste figée jusqu'à la fermeture. Une
// sélection valide demande un chemin à « dunei-capture chemin », puis émet enregistrer(ecran, selection, chemin) ;
// le calque de cet écran écrit l'image et rend la main par sauvee(chemin, reussi), qui lance
// « dunei-capture annoncer <chemin> » (copie et notification) puis referme. Tant que ce chemin et cette écriture
// sont en cours (attente), les gestes sont ignorés.
// Entrées : IPC « capture » : zone, fenetre, annuler, etat ; substitut, réservé aux coques d'essai : {ecrans: {nom:
//           {largeur, hauteur, echelle, moniteur}}, clients: [lastIpcObject…]}, à la place de Quickshell.screens et
//           de Hyprland, que la plateforme offscreen n'a pas.
// Sorties : mode (« », « zone » ou « fenetre ») ; ouvert ; ecran, nom de l'écran où la sélection a commencé (« »
//           sinon) ; selection ({x, y, w, h} logiques et {pw, ph} réels, ou null) ; survol (fenêtre sous le pointeur,
//           même forme plus adresse, ou null) ; rayon, decoration:rounding de Hyprland lu à l'ouverture ; gels ;
//           attente ; signal enregistrer(ecran, selection, chemin). Sélection et survol restent posés après la
//           fermeture, pour le fondu de sortie, et sont effacés à l'ouverture suivante.
// Erreurs : aucune levée ; un chemin introuvable ou une écriture manquée referment le calque sans annonce et se
//           journalisent par console.warn.
// Dépendances : quickshell ≥ 0.3 (Singleton, Process, StdioCollector, IpcHandler, Quickshell.execDetached,
//           Hyprland.toplevels, Hyprland.monitors), dunei-capture (chemin, annoncer), hyprctl (getoption),
//           capture.js (rectangle, assezGrand, SEUIL, fenetres, sous).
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
    // Point de départ de la sélection de zone pendant l'appui, null sinon.
    property var depart: null
    // Fenêtres figées de chaque écran pour l'ouverture en cours, par nom d'écran.
    property var listes: ({})

    signal enregistrer(string ecran, var selection, string chemin)

    // Les toplevels de Hyprland se chargent de façon asynchrone au premier accès : les amorcer dès le démarrage.
    Component.onCompleted: if (!substitut) Hyprland.refreshToplevels()

    // demander — réponse à une touche de capture. Fermé, ouvre dans la variante (un gel) ; ouvert dans la même
    // variante, annule ; ouvert dans l'autre, change de mode sans nouveau gel.
    // Entrée : variante, « zone » ou « fenetre ». Sortie : aucune. Erreurs : aucune ; une autre variante, ou une
    // demande pendant l'écriture, ne fait rien. Dépendances : ouvrir, annuler.
    function demander(variante: string) {
        if (attente || (variante !== "zone" && variante !== "fenetre")) return
        if (!ouvert) ouvrir(variante)
        else if (variante === mode) annuler()
        else { mode = variante; selection = null; survol = null; depart = null }
    }

    // ouvrir — gèle les écrans et ouvre le calque dans un mode : efface la sélection précédente, relit le rayon des
    // fenêtres et rafraîchit fenêtres et moniteurs de Hyprland. Entrée : variante. Sortie : aucune. Erreurs : aucune.
    // Dépendances : arrondi, Hyprland.refreshToplevels, Hyprland.refreshMonitors.
    function ouvrir(variante: string) {
        ecran = ""; selection = null; survol = null; depart = null; listes = ({})
        gels++
        mode = variante
        arrondi.running = true
        if (!substitut) { Hyprland.refreshToplevels(); Hyprland.refreshMonitors() }
    }

    // annuler — referme le calque sans rien enregistrer (Échap, clic droit, IPC, rechargement de la coque).
    // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : mode, attente, depart.
    function annuler() { mode = ""; attente = false; depart = null }

    // geometrie — taille logique, échelle et moniteur Hyprland d'un écran.
    // Entrée : nom, celui de l'écran. Sortie : {largeur, hauteur, echelle, moniteur (lastIpcObject ou null)}.
    // Erreurs : aucune ; un écran inconnu donne une taille nulle à l'échelle 1. Dépendances : substitut,
    // Quickshell.screens, Hyprland.monitors.
    function geometrie(nom: string): var {
        if (substitut) return substitut.ecrans[nom] ?? { largeur: 0, hauteur: 0, echelle: 1, moniteur: null }
        const s = Array.from(Quickshell.screens).find(s => s.name === nom)
        const m = Hyprland.monitors.values.find(m => m.name === nom)
        return { largeur: s?.width ?? 0, hauteur: s?.height ?? 0, echelle: m?.scale ?? s?.devicePixelRatio ?? 1,
                 moniteur: m?.lastIpcObject ?? null }
    }

    // borne — rectangle normalisé, borné à un écran et aligné sur ses pixels réels.
    // Entrées : nom, l'écran ; ax, ay, bx, by, deux points logiques. Sortie : voir Logique.rectangle.
    // Erreurs : aucune. Dépendances : geometrie, Logique.rectangle.
    function borne(nom: string, ax: real, ay: real, bx: real, by: real): var {
        const g = geometrie(nom)
        return Logique.rectangle(ax, ay, bx, by, g.echelle, g.largeur, g.hauteur)
    }

    // fenetresDe — fenêtres candidates d'un écran, lues à la première demande de l'ouverture puis figées.
    // Entrée : nom, l'écran. Sortie : la liste de Logique.fenetres. Erreurs : aucune ; un client encore sans
    // position, ou un écran sans moniteur connu, est ignoré. Dépendances : listes, substitut, geometrie,
    // Hyprland.toplevels, Logique.fenetres.
    function fenetresDe(nom: string): var {
        if (!listes[nom]) {
            const moniteur = geometrie(nom).moniteur
            const clients = (substitut ? substitut.clients : Hyprland.toplevels.values.map(t => t.lastIpcObject))
                .filter(c => c?.at && c?.size && c?.workspace)
            listes[nom] = moniteur?.activeWorkspace ? Logique.fenetres(clients, moniteur) : []
        }
        return listes[nom]
    }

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

    // survoler — survol du pointeur en mode fenêtre : la fenêtre figée sous le point devient le survol, bornée à
    // l'écran. Entrées : nom, l'écran ; x, y, le point logique. Sortie : aucune. Erreurs : aucune ; hors du mode
    // fenêtre ou pendant l'écriture, rien. Dépendances : fenetresDe, borne, Logique.sous.
    function survoler(nom: string, x: real, y: real) {
        if (mode !== "fenetre" || attente) return
        const f = Logique.sous(x, y, fenetresDe(nom))
        ecran = nom
        survol = f ? Object.assign(borne(nom, f.x, f.y, f.x + f.w, f.y + f.h), { adresse: f.adresse }) : null
    }

    // cliquer — enregistre la fenêtre survolée. Entrées : aucune. Sortie : aucune. Erreurs : aucune ; sans fenêtre
    // sous le pointeur, hors du mode fenêtre ou pendant l'écriture, rien. Dépendances : survol, valider.
    function cliquer() {
        if (mode !== "fenetre" || !survol || attente) return
        const s = survol
        selection = { x: s.x, y: s.y, w: s.w, h: s.h, pw: s.pw, ph: s.ph }
        valider()
    }

    // touche — action d'une touche reçue par un calque. Entrée : cle, code Qt de la touche (Qt.Key_*).
    // Sortie : aucune. Erreurs : aucune ; une autre touche ne fait rien. Dépendances : annuler, cliquer.
    function touche(cle: int) {
        if (cle === Qt.Key_Escape) annuler()
        else if (cle === Qt.Key_Return || cle === Qt.Key_Enter) cliquer()
    }

    // valider — fige la sélection et demande un chemin de fichier ; la suite vient à la fin de demandeChemin.
    // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : attente, demandeChemin.
    function valider() {
        attente = true
        demandeChemin.running = true
    }

    // sauvee — fin de l'écriture de l'image par le calque : annonce le fichier s'il est écrit, puis referme. La
    // commande est détachée : la notification et son action survivent à la fermeture.
    // Entrées : chemin, le fichier ; reussi, vrai si l'image est écrite. Sortie : aucune.
    // Erreurs : une écriture manquée se journalise et referme sans annonce. Dépendances : Quickshell.execDetached,
    // dunei-capture (annoncer), annuler.
    function sauvee(chemin: string, reussi: bool) {
        if (reussi) Quickshell.execDetached(["dunei-capture", "annoncer", chemin])
        else console.warn("capture : image non écrite : " + chemin)
        annuler()
    }

    Process {
        id: demandeChemin
        command: ["dunei-capture", "chemin"]
        stdout: StdioCollector { id: sortieChemin }

        // onExited — émet enregistrer avec le chemin reçu, si le calque attend encore ; sinon referme.
        // Entrée : code, code de sortie du script. Sortie : aucune. Erreurs : chemin vide ou script en échec,
        // journalisés, calque refermé. Dépendances : sortieChemin, attente, enregistrer, annuler.
        onExited: code => {
            const chemin = sortieChemin.text.trim()
            if (!racine.attente) return
            if (code === 0 && chemin) racine.enregistrer(racine.ecran, racine.selection, chemin)
            else { console.warn("capture : chemin indisponible"); racine.annuler() }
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
