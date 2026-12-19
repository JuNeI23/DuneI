pragma Singleton
import Quickshell
import "../Theme"

// EtatApparence — réglages de la page Apparence que portent des commandes de DuneI (L2-52).
// Rôle : relie la page aux commandes dunei-theme (famille de la nuit) et dunei-mouvement (mouvement réduit), et ouvre la
// galerie des fonds par l'IPC de la coque. Les valeurs viennent de Theme, qui relit les fichiers écrits : un changement
// fait par la barre, la galerie ou le terminal se voit donc aussi. Le moment n'est pas ici : la vague s'en charge
// (EtatVague).
// Entrées : commandeTheme, commandeMouvement et ipc, préfixes des commandes, que les essais remplacent.
// Sorties : nuitThematisee et mouvementReduit, BasculeCommande ; familleNuit, la famille que prend la nuit ;
// choisirFond().
// Erreurs : voir BasculeCommande ; une galerie qui ne s'ouvre pas (plein écran) ne dit rien.
// Dépendances : Theme (familleVoulue, mouvementReduit), BasculeCommande, quickshell ≥ 0.3 (execDetached), dunei-theme,
// dunei-mouvement, IPC « galerie ».
Singleton {
    id: racine

    property var commandeTheme: ["dunei-theme"]
    property var commandeMouvement: ["dunei-mouvement"]
    property var ipc: ["qs", "ipc", "-c", "dunei", "call"]
    readonly property string familleNuit: nuitThematisee.valeur ? "thematisee" : "dominante"
    readonly property alias nuitThematisee: nuitThematisee
    readonly property alias mouvementReduit: mouvementReduit

    // choisirFond — ouvre la galerie des fonds dans la presqu'île, ou la referme. Entrées : aucune. Sortie : aucune.
    // Erreurs : aucune. Dépendances : ipc.
    function choisirFond() { Quickshell.execDetached(ipc.concat(["galerie", "basculer"])) }

    BasculeCommande {
        id: nuitThematisee
        reel: Theme.familleVoulue === "thematisee"
        commande: v => racine.commandeTheme.concat(["famille", v ? "thematisee" : "dominante"])
    }
    BasculeCommande {
        id: mouvementReduit
        reel: Theme.mouvementReduit
        commande: v => racine.commandeMouvement.concat([v ? "reduit" : "normal"])
    }
}
