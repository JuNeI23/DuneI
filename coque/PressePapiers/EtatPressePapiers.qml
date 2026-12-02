pragma Singleton
import QtQuick
import Quickshell
import Quickshell.Io
import Quickshell.Hyprland
import "pressepapiers.js" as Logique

// EtatPressePapiers — état unique de l'historique du presse-papiers (L2-31) : entrées lues, curseur, ouverture et IPC.
// Rôle : lit l'historique (« dunei-presse-papiers liste ») à chaque ouverture, et seulement alors : rien n'est lu tant
// que la surface est fermée. Une seule lecture tourne à la fois ; une demande qui arrive pendant une lecture est
// retenue et relancée à sa fin, une seule fois, si la surface est encore ouverte. Tant qu'une lecture ou un oubli
// tourne, et tant que la lecture déclenchée par l'ouverture n'est pas finie (lu faux), ni le clavier ni la souris ne
// déplacent ou ne choisissent rien : une entrée périmée ne peut pas être remise, et la forme ne montre pas son
// contenu (anciennes entrées, ancien curseur, état vide) avant cette lecture. Il tient aussi le curseur (rang de
// l'entrée courante, -1 sans entrée) et traduit les touches de la surface en actions : flèches, chiffres 1 à 9 puis 0 pour la dixième (jusqu'à max),
// Entrée (remettre), Suppr (oublier), Échap (fermer).
// Entrées : aucune ; IPC « pressepapiers » : basculer, ouvrir, fermer, etat.
// Sorties : ouvert ; entrees, les entrées lues, la plus récente en premier ; max, le nombre d'entrées gardées ;
//           curseur, sur la première entrée à chaque ouverture ; lu, vrai une fois la lecture de l'ouverture finie ;
//           pret, vrai quand le clavier et la souris agissent ; maintenant, l'instant courant en secondes, pour l'âge
//           des copies ; ecrans, dimensions en pixels des écrans branchés, tels qu'affichés (mode physique de
//           Hyprland, largeur et hauteur échangées pour un écran tourné d'un quart de tour) ; lectures, nombre de
//           lectures achevées, et lecture, vrai pendant une lecture, lus par les essais ; basculer(), ouvrir(),
//           fermer(), lire(), remettre(rang), oublier(rang), touche(cle), survoler(rang), choisir(rang).
// Erreurs : aucune levée ; une sortie illisible garde les entrées précédentes et se journalise par console.warn ; un
//           script absent n'émet pas exited : la lecture s'arrête là.
// Dépendances : quickshell ≥ 0.3 (Singleton, Process, StdioCollector, IpcHandler, Quickshell.execDetached,
//           Hyprland.monitors), dunei-presse-papiers (liste, remettre, oublier), pressepapiers.js
//           (curseurApresOubli).
Singleton {
    id: racine

    property bool ouvert: false
    property var entrees: []
    property int max: 10
    property int curseur: -1
    property real maintenant: Date.now() / 1000
    property int lectures: 0
    readonly property bool lecture: lectureListe.running
    property bool lu: false
    readonly property bool pret: lu && !lectureListe.running && !oubli.running
    // Hyprland donne la taille du mode en pixels physiques, avant rotation : les transformations impaires (1, 3, 5, 7)
    // tournent l'écran d'un quart de tour. Sous une échelle fractionnaire, la taille logique de Quickshell.screens
    // multipliée par devicePixelRatio ne redonne pas ces pixels.
    readonly property var ecrans: Hyprland.monitors.values.map(
        m => (m.lastIpcObject?.transform ?? 0) % 2 ? [m.height, m.width] : [m.width, m.height])
    // Vrai quand une lecture a été demandée pendant qu'une autre tournait.
    property bool relire: false
    // Rang de l'entrée dont l'oubli attend la relecture, -1 sinon : la relecture y replace le curseur.
    property int oublie: -1

    // basculer — ouvre la surface si elle est fermée, la referme sinon (SUPER + SHIFT + V).
    // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : ouvrir, fermer.
    function basculer() { ouvert ? fermer() : ouvrir() }

    // ouvrir — ouvre la surface et relit l'historique ; le contenu attend la fin de cette lecture (lu). Déjà ouverte,
    // rien ne change. Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : ouvert, lu, lire.
    function ouvrir() { if (!ouvert) { ouvert = true; lu = false; lire() } }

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

    // survoler — le pointeur, réellement déplacé sur une rangée, y pose le curseur. Entrée : rang, celui de la rangée.
    // Sortie : aucune. Erreurs : aucune ; hors de pret, ou sur un rang sans entrée, rien. Dépendances : pret, curseur.
    function survoler(rang: int) { if (pret && entrees[rang]) curseur = rang }

    // choisir — un clic sur une rangée la remet. Entrée : rang, celui de la rangée. Sortie : aucune.
    // Erreurs : aucune ; hors de pret, rien. Dépendances : pret, remettre.
    function choisir(rang: int) { if (pret) remettre(rang) }

    // touche — action d'une touche reçue par la surface. Entrée : cle, code Qt de la touche (Qt.Key_*).
    // Sortie : aucune. Erreurs : aucune ; une autre touche, ou toute touche autre qu'Échap pendant une lecture, ne
    // fait rien. Dépendances : fermer, remettre, oublier, curseur, pret.
    function touche(cle: int) {
        const rang = cle === Qt.Key_0 ? 9 : cle - Qt.Key_1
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
        // oubliée), puis relance la lecture retenue si la surface est encore ouverte ; sans lecture relancée, la
        // lecture de l'ouverture est finie (lu).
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
            const relancer = racine.relire && racine.ouvert
            racine.relire = false
            if (relancer) racine.lire()
            else racine.lu = true
        }
    }

    Process {
        id: oubli

        // onExited — relit l'historique une fois l'entrée oubliée, si la surface est encore ouverte ; fermée, la
        // prochaine ouverture relira, et le rang oublié est abandonné. Entrées : aucune. Sortie : aucune.
        // Erreurs : aucune ; un échec du script relit quand même la liste. Dépendances : lire, oublie.
        onExited: racine.ouvert ? racine.lire() : racine.oublie = -1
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
