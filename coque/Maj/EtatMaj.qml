pragma Singleton
import QtQuick
import Quickshell
import Quickshell.Io
import "maj.js" as Maj
import "../Theme"

// EtatMaj — état de l'avis « N mises à jour prêtes » pour toute la coque (L2-38).
// Rôle : surveille le fichier d'état que tient le système (dunei-maj-etat, après chaque préchargement et chaque
// transaction pacman) et dit si l'avis paraît : au moins un paquet attend, et l'un est sensible ou la dernière mise à
// jour complète réussie date d'au moins Theme.maj.delaiJours jours. Une minuterie d'une heure avance l'horloge, pour
// que la règle se réévalue après une veille sans attendre une nouvelle écriture du fichier.
// Entrées : source, chemin du fichier (surchargé par la coque d'essai) ; maintenant, l'horloge de la règle (avancée par
//          la minuterie et à chaque lecture, fixée par la coque d'essai) ; jetons Theme.maj (delaiJours, sensibles).
// Sorties : nombre, paquets en attente ; sensibles, noms des paquets sensibles en attente ; visible, l'avis paraît.
// Erreurs : aucune ; un fichier absent, vide ou invalide donne un état vide, sans rien écrire au journal.
// Dépendances : quickshell ≥ 0.3 (Quickshell.Io : FileView), maj.js, Theme.
Singleton {
    id: etat

    property string source: "/var/lib/dunei/maj.json"
    property date maintenant: new Date()
    property var paquets: []
    property var derniere: null
    readonly property int nombre: paquets.length
    readonly property var sensibles: paquets.map(Maj.nomPaquet).filter(n => Maj.estSensible(n, Theme.maj?.sensibles ?? []))
    readonly property bool visible: Theme.maj !== undefined && Theme.maj !== null
                                    && Maj.visible(paquets, derniere, maintenant, Theme.maj.delaiJours, Theme.maj.sensibles)

    // lire — adopte le contenu du fichier d'état et remet l'horloge à l'heure.
    // Entrée : texte, le contenu lu. Sortie : aucune. Erreurs : aucune ; un contenu invalide vide l'état.
    // Dépendances : aucune.
    function lire(texte) {
        let d = null
        try { d = JSON.parse(texte) } catch (e) {}
        const valide = Array.isArray(d?.paquets) && d.paquets.every(p => typeof p === "string")
        paquets = valide ? d.paquets : []
        derniere = valide && typeof d.derniere === "string" ? d.derniere : null
        maintenant = new Date()
    }

    Timer { interval: 3600000; running: true; repeat: true; onTriggered: etat.maintenant = new Date() }

    // Le fichier est remplacé par renommage : chaque changement le relit ; son absence vide l'état.
    FileView {
        path: etat.source
        watchChanges: true
        printErrors: false
        onFileChanged: reload()
        onLoaded: etat.lire(text())
        onLoadFailed: etat.lire("")
    }
}
