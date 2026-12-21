pragma Singleton
import QtQuick
import Quickshell
import Quickshell.Io
import "../Theme"
import "../Composants"
import "../Composants/usage.js" as Usage

// Catalogue — données du sélecteur d'émojis (L2-72) et relevé de leur usage, partagés par tous ses modules.
// Rôle : lit une fois le catalogue généré (emojis.json, déployé par make install à côté de coque-tokens.json) et tient
// la mémoire d'usage des émojis copiés (emojis.json de l'état de la coque, par MemoireUsage), d'où le poids de chacun.
// Le fichier n'est pas surveillé : un catalogue redéployé se lit au redémarrage de la coque.
// Entrées : chemin, fichier du catalogue, Theme.dir + « /emojis.json » par défaut (les essais le remplacent ; vide :
//           aucun catalogue) ; noter(c).
// Sorties : emojis, tableau de {c, n, m, g, r} ; categories, tableau de {cle, nom, debut, icone} ; pret, vrai une fois
//           le catalogue lu ; absent, vrai si le fichier manque, est illisible ou invalide, ou si chemin est vide ;
//           memoire, la MemoireUsage ; poids(), objet {caractère: poids} à cet instant.
// Erreurs : un catalogue absent ou invalide laisse emojis et categories vides et absent vrai, sans message au journal.
// Dépendances : Quickshell.Io (FileView), Theme (dir), MemoireUsage, usage.js (poids).
Singleton {
    id: catalogue

    property string chemin: Theme.dir + "/emojis.json"
    readonly property var emojis: _lu?.emojis ?? []
    readonly property var categories: _lu?.categories ?? []
    readonly property bool pret: _lu !== null
    readonly property bool absent: chemin === "" || _echec
    readonly property alias memoire: memoire

    // Dernier catalogue lu, et échec de la dernière lecture ; un chemin vide masque le catalogue lu auparavant.
    property var _donnees: null
    property bool _echec: false
    readonly property var _lu: chemin === "" || _echec ? null : _donnees

    // poids — poids d'usage de chaque émoji copié, qui s'éteint de moitié tous les quatorze jours.
    // Entrées : aucune. Sortie : objet {caractère: nombre}. Erreurs : aucune. Dépendances : Usage.poids, memoire.
    function poids() { return Usage.poids(memoire.usage, Date.now()) }

    // noter — compte un usage de l'émoji copié et réécrit le relevé. Entrée : c, le caractère. Sortie : aucune.
    // Erreurs : aucune. Dépendances : memoire.
    function noter(c) { memoire.noter(c) }

    MemoireUsage { id: memoire; nom: "emojis.json" }

    FileView {
        path: catalogue.chemin
        printErrors: false
        blockLoading: true

        // onLoaded — décode le catalogue. Entrées : aucune. Sortie : _donnees et _echec faux, ou _echec vrai si le
        // JSON est invalide ou sans tableaux emojis et categories. Erreurs : aucune (l'exception d'analyse est
        // rattrapée). Dépendances : JSON.
        onLoaded: {
            try {
                const d = JSON.parse(text())
                if (!Array.isArray(d.emojis) || !Array.isArray(d.categories)) throw new Error("forme")
                catalogue._donnees = d
                catalogue._echec = false
            } catch (e) {
                catalogue._echec = true
            }
        }
        onLoadFailed: catalogue._echec = true
    }
}
