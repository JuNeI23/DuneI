pragma Singleton
import QtQuick
import Quickshell
import Quickshell.Io
import "pressepapiers.js" as Logique

// EtatPressePapiers — état unique de l'historique du presse-papiers (L2-31) : entrées lues, curseur, ouverture et IPC.
// Rôle : lit l'historique (« dunei-presse-papiers liste ») à chaque ouverture, et seulement alors : rien n'est lu tant
// que la surface est fermée. Une seule lecture tourne à la fois ; une demande qui arrive pendant une lecture est
// retenue et relancée à sa fin, une seule fois, si la surface est encore ouverte. Tant qu'une lecture ou un oubli
// tourne, le clavier ne déplace rien et ne choisit rien : une entrée périmée ne peut pas être remise. Il tient aussi
// le curseur (rang de l'entrée courante, -1 sans entrée) et traduit les touches de la surface en actions : flèches,
// chiffres 1 à max, Entrée (remettre), Suppr (oublier), Échap (fermer).
// Entrées : aucune ; IPC « pressepapiers » : basculer, ouvrir, fermer, etat.
// Sorties : ouvert ; entrees, les entrées lues, la plus récente en premier ; max, le nombre d'entrées gardées ;
//           curseur ; maintenant, l'instant courant en secondes, pour l'âge des copies ; ecrans, dimensions en pixels
//           des écrans branchés, tels qu'affichés ; lectures, nombre de lectures achevées, et lecture, vrai pendant une
//           lecture, lus par les essais ; basculer(), ouvrir(), fermer(), lire(), remettre(rang), oublier(rang),
//           touche(cle).
// Erreurs : aucune levée ; une sortie illisible garde les entrées précédentes et se journalise par console.warn ; un
//           script absent n'émet pas exited : la lecture s'arrête là.
// Dépendances : quickshell ≥ 0.3 (Singleton, Process, StdioCollector, IpcHandler, Quickshell.execDetached,
//           Quickshell.screens), dunei-presse-papiers (liste, remettre, oublier), pressepapiers.js
//           (curseurApresOubli).
Singleton {
    id: racine

    property bool ouvert: false
    property var entrees: []
    property int max: 5
    property int curseur: -1
    property real maintenant: Date.now() / 1000
    property int lectures: 0
    readonly property bool lecture: lectureListe.running
    readonly property bool pret: !lectureListe.running && !oubli.running
    readonly property var ecrans: Array.from(Quickshell.screens).map(
        s => [Math.round(s.width * s.devicePixelRatio), Math.round(s.height * s.devicePixelRatio)])
    // Vrai quand une lecture a été demandée pendant qu'une autre tournait.
    property bool relire: false
    // Rang de l'entrée dont l'oubli attend la relecture, -1 sinon : la relecture y replace le curseur.
    property int oublie: -1

    // basculer — ouvre la surface si elle est fermée, la referme sinon (SUPER + SHIFT + V).
    // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : ouvrir, fermer.
    function basculer() { ouvert ? fermer() : ouvrir() }

    // ouvrir — ouvre la surface et relit l'historique ; déjà ouverte, rien ne change.
    // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : ouvert, lire.
    function ouvrir() { if (!ouvert) { ouvert = true; lire() } }

    // fermer — referme la surface (Échap, clic dehors, IPC, remise d'une entrée). Entrées : aucune. Sortie : aucune.
    // Erreurs : aucune. Dépendances : ouvert.
    function fermer() { ouvert = false }

    // lire — lance une lecture de l'historique ; pendant une lecture, la demande est retenue pour la fin de celle-ci.
    // Entrées : aucune. Sortie : aucune ; entrees, curseur et lectures changent à la fin. Erreurs : aucune.
    // Dépendances : lectureListe, relire.
    function lire() {
        if (lectureListe.running) return void (relire = true)
        lectureListe.running = true
    }

    // remettre — remet une entrée comme copie courante, puis referme la surface. La commande est détachée : le
    // wl-copy qui sert la copie survit à la fermeture. Entrée : rang, celui de l'entrée. Sortie : aucune.
    // Erreurs : aucune ; un rang sans entrée ne fait rien. Dépendances : Quickshell.execDetached, dunei-presse-papiers.
    function remettre(rang: int) {
        const e = entrees[rang]
        if (!e) return
        Quickshell.execDetached(["dunei-presse-papiers", "remettre", e.id])
        fermer()
    }

    // oublier — retire une entrée de l'historique, puis le relit ; la surface reste ouverte et le curseur suit
    // curseurApresOubli. Entrée : rang, celui de l'entrée. Sortie : aucune. Erreurs : aucune ; un rang sans entrée, ou
    // un oubli déjà en cours, ne fait rien. Dépendances : oubli, oublie.
    function oublier(rang: int) {
        const e = entrees[rang]
        if (!e || oubli.running) return
        oublie = rang
        oubli.command = ["dunei-presse-papiers", "oublier", e.id]
        oubli.running = true
    }

    // touche — action d'une touche reçue par la surface. Entrée : cle, code Qt de la touche (Qt.Key_*).
    // Sortie : aucune. Erreurs : aucune ; une autre touche, ou toute touche autre qu'Échap pendant une lecture, ne
    // fait rien. Dépendances : fermer, remettre, oublier, curseur, pret.
    function touche(cle: int) {
        const rang = cle - Qt.Key_1
        if (cle === Qt.Key_Escape) fermer()
        else if (!pret) return
        else if (cle === Qt.Key_Down || cle === Qt.Key_Up)
            curseur = Math.min(entrees.length - 1, Math.max(0, curseur + (cle === Qt.Key_Down ? 1 : -1)))
        else if (cle === Qt.Key_Return || cle === Qt.Key_Enter) remettre(curseur)
        else if (cle === Qt.Key_Delete) oublier(curseur)
        else if (rang >= 0 && rang < max) remettre(rang)
    }

    Process {
        id: lectureListe
        command: ["dunei-presse-papiers", "liste"]
        stdout: StdioCollector { id: sortieListe }

        // onExited — retient les entrées lues, place le curseur (sur la première entrée, ou au rang de l'entrée
        // oubliée), puis relance la lecture retenue si la surface est encore ouverte.
        // Entrée : code, code de sortie du script. Sortie : aucune. Erreurs : sortie illisible, entrées gardées.
        // Dépendances : sortieListe, Logique.curseurApresOubli, oublie, relire, lire.
        onExited: code => {
            try {
                const d = code === 0 ? JSON.parse(sortieListe.text) : null
                if (d) { racine.max = d.max ?? racine.max; racine.entrees = d.entrees ?? [] }
            } catch (e) { console.warn("presse-papiers : liste illisible") }
            const n = racine.entrees.length
            racine.curseur = racine.oublie >= 0 ? Logique.curseurApresOubli(racine.oublie, n) : n ? 0 : -1
            racine.oublie = -1
            racine.maintenant = Date.now() / 1000
            racine.lectures++
            if (racine.relire) { racine.relire = false; if (racine.ouvert) racine.lire() }
        }
    }

    Process {
        id: oubli

        // onExited — relit l'historique une fois l'entrée oubliée. Entrées : aucune. Sortie : aucune.
        // Erreurs : aucune ; un échec du script relit quand même la liste. Dépendances : lire.
        onExited: racine.lire()
    }

    // L'âge des copies avance tant que la surface est ouverte.
    Timer { interval: 30000; repeat: true; running: racine.ouvert; onTriggered: racine.maintenant = Date.now() / 1000 }

    IpcHandler {
        target: "pressepapiers"

        // basculer — ouvre ou referme la surface (liaison SUPER + SHIFT + V). Entrées : aucune. Sortie : aucune.
        // Erreurs : aucune. Dépendances : racine.basculer.
        function basculer(): void { racine.basculer() }

        // ouvrir — ouvre la surface. Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : racine.ouvrir.
        function ouvrir(): void { racine.ouvrir() }

        // fermer — referme la surface. Entrées : aucune. Sortie : aucune. Erreurs : aucune.
        // Dépendances : racine.fermer.
        function fermer(): void { racine.fermer() }

        // etat — état pour les essais. Entrées : aucune. Sortie : JSON {ouvert, curseur, entrees (nombre)}.
        // Erreurs : aucune. Dépendances : racine.
        function etat(): string {
            return JSON.stringify({ ouvert: racine.ouvert, curseur: racine.curseur, entrees: racine.entrees.length })
        }
    }
}
