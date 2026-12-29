pragma Singleton
import Quickshell
import "../Theme"

// EtatApparence — réglages de la page Apparence que portent des commandes de DuneI (L2-52).
// Rôle : relie la page aux commandes dunei-theme (famille de la nuit, couleurs du fond d'écran) et dunei-mouvement (mouvement réduit), et ouvre la
// galerie des fonds par l'IPC de la coque. Les valeurs viennent de Theme, qui relit les fichiers écrits : un changement
// fait par la barre, la galerie ou le terminal se voit donc aussi. Le moment n'est pas ici : la vague s'en charge
// (EtatVague).
// Entrées : commandeTheme, commandeFond, commandeMouvement et ipc, préfixes des commandes, que les essais remplacent.
// Sorties : nuitThematisee et mouvementReduit, ReglageCommande à deux états ; accent (degrés), intensite (nom) et gris
// (degrés, ou « accent » quand ils le suivent), ReglageCommande des couleurs que retient le fond d'écran (L4-11) ; texteBarre
// (« auto », « blanc » ou « noir »), celui du texte de la barre sur ce fond (D459) ; familleNuit, la famille que prend la nuit ;
// choisirFond().
// Erreurs : voir ReglageCommande ; une galerie qui ne s'ouvre pas (plein écran) ne dit rien.
// Dépendances : Theme (familleVoulue, reglage, texteFichier, mouvementReduit), ReglageCommande, quickshell ≥ 0.3 (execDetached), dunei-theme, dunei-fond,
// dunei-mouvement, IPC « galerie ».
Singleton {
    id: racine

    property var commandeTheme: ["dunei-theme"]
    property var commandeFond: ["dunei-fond"]
    property var commandeMouvement: ["dunei-mouvement"]
    property var ipc: ["qs", "ipc", "-c", "dunei", "call"]
    readonly property string familleNuit: nuitThematisee.valeur ? "thematisee" : "dominante"
    readonly property alias nuitThematisee: nuitThematisee
    readonly property alias mouvementReduit: mouvementReduit
    readonly property alias accent: accent
    readonly property alias intensite: intensite
    readonly property alias gris: gris
    readonly property alias texteBarre: texteBarre

    // choisirFond — ouvre la galerie des fonds dans la presqu'île, ou la referme. Entrées : aucune. Sortie : aucune.
    // Erreurs : aucune. Dépendances : ipc.
    function choisirFond() { Quickshell.execDetached(ipc.concat(["galerie", "basculer"])) }

    ReglageCommande {
        id: nuitThematisee
        reel: Theme.familleVoulue === "thematisee"
        commande: v => racine.commandeTheme.concat(["famille", v ? "thematisee" : "dominante"])
    }
    ReglageCommande {
        id: accent
        reel: Theme.reglage.teinte
        commande: v => racine.commandeTheme.concat(["teinte", String(v)])
    }
    ReglageCommande {
        id: intensite
        reel: Theme.reglage.intensite
        commande: v => racine.commandeTheme.concat(["intensite", v])
    }
    ReglageCommande {
        id: gris
        reel: Theme.reglage.gris ?? "accent"
        commande: v => racine.commandeTheme.concat(["gris", String(v)])
    }
    ReglageCommande {
        id: texteBarre
        reel: Theme.texteFichier || "auto"
        commande: v => racine.commandeFond.concat(["texte", v])
    }
    ReglageCommande {
        id: mouvementReduit
        reel: Theme.mouvementReduit
        commande: v => racine.commandeMouvement.concat([v ? "reduit" : "normal"])
    }
}
