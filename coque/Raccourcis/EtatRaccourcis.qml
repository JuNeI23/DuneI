pragma Singleton
import QtQuick
import Quickshell
import Quickshell.Io
import Quickshell.Hyprland
import "raccourcis.js" as Logique

// EtatRaccourcis — état unique de l'aide-mémoire des raccourcis (L2-28) : groupes lus, ouverture et IPC.
// Rôle : lit la disposition du clavier (hyprctl getoption input:kb_layout -j), puis les liaisons (hyprctl binds -j),
// au démarrage et à chaque événement « configreloaded » de Hyprland, et les décode en groupes par raccourcis.js
// (grouper). Une lecture vide ou illisible (Hyprland en plein rechargement, hyprctl en échec) garde les groupes
// précédents. Une demande qui arrive pendant une lecture est retenue et relancée à sa fin, une seule fois. Il tient
// aussi l'état ouvert, que FenetreRaccourcis et sa forme suivent.
// Entrées : aucune ; IPC « raccourcis » : basculer, ouvrir, fermer, etat.
// Sorties : groupes, sortie de grouper ; ouvert ; lectures, nombre de lectures achevées, lu par les essais ;
//           basculer(), ouvrir(), fermer(), lire(), surEvenement(nom).
// Erreurs : aucune levée ; une sortie de disposition illisible laisse la disposition précédente ; un hyprctl qui ne
//           démarre pas (absent) n'émet pas exited : la lecture s'arrête là et les groupes restent.
// Dépendances : quickshell ≥ 0.3 (Singleton, Process, StdioCollector, IpcHandler, Hyprland.rawEvent), hyprctl,
//           raccourcis.js (grouper).
Singleton {
    id: racine

    property var groupes: []
    property bool ouvert: false
    property int lectures: 0
    property string disposition: ""
    // Vrai quand une lecture a été demandée pendant qu'une autre tournait.
    property bool relire: false

    // basculer — ouvre l'aide-mémoire s'il est fermé, le referme s'il est ouvert (SUPER + /).
    // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : ouvert.
    function basculer() { ouvert = !ouvert }

    // ouvrir — ouvre l'aide-mémoire, ou le laisse ouvert. Entrées : aucune. Sortie : aucune. Erreurs : aucune.
    // Dépendances : ouvert.
    function ouvrir() { ouvert = true }

    // fermer — referme l'aide-mémoire (Échap, clic dehors, IPC). Entrées : aucune. Sortie : aucune. Erreurs : aucune.
    // Dépendances : ouvert.
    function fermer() { ouvert = false }

    // lire — lance une lecture : la disposition d'abord, puis les liaisons ; pendant une lecture, la demande est
    // retenue pour la fin de celle-ci. Entrées : aucune. Sortie : aucune ; groupes et lectures changent à la fin.
    // Erreurs : aucune. Dépendances : lectureDisposition, lectureLiaisons, relire.
    function lire() {
        if (lectureDisposition.running || lectureLiaisons.running) return void (relire = true)
        lectureDisposition.running = true
    }

    // surEvenement — relit les liaisons quand Hyprland a rechargé sa configuration.
    // Entrée : nom, le nom d'un événement brut de Hyprland. Sortie : aucune. Erreurs : aucune ; tout autre événement
    // est ignoré. Dépendances : lire.
    function surEvenement(nom: string) { if (nom === "configreloaded") lire() }

    Process {
        id: lectureDisposition
        command: ["hyprctl", "getoption", "input:kb_layout", "-j"]
        stdout: StdioCollector { id: sortieDisposition }

        // onExited — retient la disposition lue, puis lance la lecture des liaisons.
        // Entrée : code, code de sortie de hyprctl. Sortie : aucune. Erreurs : sortie illisible, disposition gardée.
        // Dépendances : sortieDisposition, lectureLiaisons.
        onExited: code => {
            try { if (code === 0) racine.disposition = JSON.parse(sortieDisposition.text).str ?? racine.disposition }
            catch (e) { console.warn("raccourcis : disposition illisible") }
            lectureLiaisons.running = true
        }
    }

    Process {
        id: lectureLiaisons
        command: ["hyprctl", "binds", "-j"]
        stdout: StdioCollector { id: sortieLiaisons }

        // onExited — décode les liaisons ; un résultat vide garde les groupes précédents. Relance la lecture retenue.
        // Entrée : code, code de sortie de hyprctl. Sortie : aucune. Erreurs : aucune levée (grouper rend [] sur un
        // JSON illisible). Dépendances : Logique.grouper, sortieLiaisons, relire, lire.
        onExited: code => {
            const g = code === 0 ? Logique.grouper(sortieLiaisons.text, racine.disposition) : []
            if (g.length) racine.groupes = g
            racine.lectures++
            if (racine.relire) { racine.relire = false; racine.lire() }
        }
    }

    // onRawEvent — transmet chaque événement brut de Hyprland à surEvenement. Entrée : e, l'événement (name, data).
    // Sortie : aucune. Erreurs : aucune. Dépendances : Hyprland.rawEvent, surEvenement.
    Connections {
        target: Hyprland
        function onRawEvent(e) { racine.surEvenement(e.name) }
    }

    IpcHandler {
        target: "raccourcis"

        // basculer — ouvre ou referme l'aide-mémoire (liaison SUPER + /). Entrées : aucune. Sortie : aucune.
        // Erreurs : aucune. Dépendances : racine.basculer.
        function basculer(): void { racine.basculer() }

        // ouvrir — ouvre l'aide-mémoire. Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : racine.ouvrir.
        function ouvrir(): void { racine.ouvrir() }

        // fermer — referme l'aide-mémoire. Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : racine.fermer.
        function fermer(): void { racine.fermer() }

        // etat — état pour les essais. Entrées : aucune. Sortie : JSON {ouvert, groupes}. Erreurs : aucune.
        // Dépendances : racine.
        function etat(): string { return JSON.stringify({ ouvert: racine.ouvert, groupes: racine.groupes }) }
    }

    Component.onCompleted: lire()
}
