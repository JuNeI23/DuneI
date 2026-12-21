import QtQuick
import Quickshell
import Quickshell.Io
import "usage.js" as Usage

// MemoireUsage — relevé d'usage générique, persistant dans un fichier JSON (L2-16, rendu générique en L2-72).
// Rôle : retient combien de fois et quand chaque clé a été utilisée, pour classer ce qu'un module propose (applications
// du lanceur, émojis récents). Le fichier est lu par Usage.assainir : absent, vide ou corrompu, il donne un relevé
// vide, et le premier noter le réécrit sain.
// Entrées : nom, le nom du fichier du relevé dans DUNEI_ETAT_DIR (à défaut Quickshell.stateDir) ; garder, fonction
// (clé) → booléen qui écarte les clés qui ne méritent pas d'être retenues (toutes le sont si elle est absente) ;
// noter(cle). Sorties : usage, objet {clé: {n, dernier}}. Erreurs : aucune ; une lecture impossible laisse usage vide.
// Dépendances : Quickshell (env, stateDir), Quickshell.Io (FileView), usage.js (noter, assainir).
Scope {
    id: memoire

    property string nom
    property var garder: null
    property var usage: ({})

    // onGarderChanged — refiltre le relevé quand le filtre arrive : l'ordre d'affectation des propriétés n'étant pas
    // garanti en QML, le FileView bloquant peut avoir lu le fichier avant que garder soit posé. Entrées : aucune.
    // Sortie : usage assaini avec le filtre. Erreurs : aucune. Dépendances : Usage.assainir.
    onGarderChanged: usage = Usage.assainir(usage, garder)

    // noter — enregistre une utilisation et réécrit le fichier.
    // Entrée : cle, la clé de l'élément utilisé. Sortie : aucune ; usage est remplacé et le fichier écrit, sauf pour
    // une clé que garder écarte. Erreurs : aucune. Dépendances : Usage.noter, fichier.
    function noter(cle) {
        if (garder && !garder(cle)) return
        usage = Usage.noter(usage, cle, Date.now())
        fichier.setText(JSON.stringify(usage))
    }

    FileView {
        id: fichier
        path: memoire.nom ? (Quickshell.env("DUNEI_ETAT_DIR") || Quickshell.stateDir) + "/" + memoire.nom : ""
        printErrors: false
        blockLoading: true
        // L'écriture est synchrone : le fichier est complet dès le retour de noter.
        blockWrites: true

        // onLoaded — lit le relevé du disque. Entrées : aucune. Sortie : usage assaini ({} si le JSON est invalide).
        // Erreurs : aucune (l'exception d'analyse est rattrapée). Dépendances : Usage.assainir.
        onLoaded: {
            try { memoire.usage = Usage.assainir(JSON.parse(text()), memoire.garder) } catch (e) { memoire.usage = ({}) }
        }
    }
}
