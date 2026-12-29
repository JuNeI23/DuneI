import QtQuick
import Quickshell
import Quickshell.Io

// ReglageCommande — réglage tenu par un fichier qu'une commande écrit (page Apparence, L2-52, L4-11).
// Rôle : montre aussitôt la valeur demandée, lance la commande qui l'écrit, puis suit de nouveau la valeur réelle, si bien
// qu'un interrupteur ou une pastille ne recule pas entre le clic et la relecture du fichier. Une demande faite pendant que la commande
// tourne est retenue et part à sa sortie ; seule la dernière compte.
// Entrées : reel, la valeur lue dans le fichier, booléen, nombre ou texte, jamais null ; commande, fonction(valeur) → liste d'arguments.
// Sorties : valeur, la valeur à montrer ; poser(valeur), qui demande un changement.
// Erreurs : une commande en échec, ou introuvable, est notée au journal et rend la valeur réelle.
// Dépendances : quickshell ≥ 0.3 (Scope, Quickshell.Io : Process).
Scope {
    id: reglage

    property var reel: false
    property var commande: () => []
    readonly property var valeur: _demande ?? reel
    // Valeur demandée et pas encore lue, ou null ; valeur de la commande en cours ; son code, -1 tant qu'il est inconnu.
    property var _demande: null
    property var _lancee: null
    // Vrai du lancement jusqu'à clore, qui suit la sortie d'un tour : une demande en attente n'y est pas abandonnée.
    property bool _occupe: false
    property int _code: -1

    onReelChanged: if (reel === _demande || !_occupe) _demande = null

    // poser — demande une valeur. Entrée : v, la valeur voulue. Sortie : aucune. Erreurs : voir clore.
    // Dépendances : lancer.
    function poser(v) {
        _demande = v
        if (!_occupe) lancer()
    }

    // lancer — lance la commande de la valeur demandée. Entrées : aucune. Sortie : aucune. Erreurs : voir clore.
    // Dépendances : commande, processus.
    function lancer() {
        _lancee = _demande
        _code = -1
        _occupe = true
        processus.command = commande(_lancee)
        processus.running = true
    }

    // clore — à la fin de la commande, lance la demande arrivée entre-temps, ou abandonne celle qui a échoué.
    // Entrées : aucune. Sortie : aucune. Erreurs : un échec est noté au journal. Dépendances : lancer.
    function clore() {
        if (processus.running) return
        _occupe = false
        if (_code !== 0) console.warn("Apparence : " + processus.command.join(" ") + " a échoué (" + _code + ")")
        if (_demande !== null && _demande !== _lancee) lancer()
        else if (_code !== 0) _demande = null
    }

    Process {
        id: processus
        onExited: code => reglage._code = code
        // Différé : le code de sortie est alors connu, et une commande introuvable n'en donne aucun.
        onRunningChanged: if (!running) Qt.callLater(reglage.clore)
    }
}
