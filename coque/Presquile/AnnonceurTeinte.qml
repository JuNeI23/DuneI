import QtQuick
import Quickshell
import Quickshell.Io
import "../Theme"

// AnnonceurTeinte — contrôleur unique de la proposition de teinte dans la presqu'île (L2-26).
// Rôle : surveille proposition.json, que le service dunei-theme-appliquer écrit (par renommage) quand un fond nouveau
// donne une teinte, et supprime à la réponse. Tant que le fichier porte une proposition valide, chaque presqu'île inscrite
// demande le module PropositionTeinte en priorité 1, sous le volume (2), l'alerte (3) et la galerie (4) : la proposition
// persiste et ne doit pas masquer un module passager, qui la rend à sa fin. Le fichier supprimé ou invalide libère la
// demande ; un fichier remplacé par un fond suivant garde le module et fait glisser la pastille vers le nouvel accent. La
// proposition paraît sur toutes les presqu'îles, pour rester visible quel que soit l'écran actif ; une réponse sur l'une
// efface le fichier, donc toutes. Elle ne sonne jamais et ne se relance pas d'elle-même : sous « ne pas déranger », elle
// reste affichée, puisqu'elle répond à un geste (D181). En plein écran, la presqu'île de cet écran se cache par son
// Glissement et revient à la sortie avec son module arbitré, la proposition comprise : rien n'est à faire ici.
// « Adopter » lance « dunei-theme configuration <proposée> vive accent » : un fond nouveau part d'un réglage neuf (L4-11).
// « Garder » lance « dunei-theme teinte <en vigueur> » (Theme.brut.hue, la teinte des jetons chargés), forme qui recopie
// l'intensité et les gris. Dans les deux cas le service range les trois réglages sous le fond et supprime le fichier.
// Entrées : les presqu'îles, inscrites par inscrire() et retirées par retirer() ; chacune porte demander() et liberer() ;
//           chemin, le fichier surveillé, $XDG_STATE_HOME/dunei/proposition.json (défaut ~/.local/state), que les essais
//           redirigent ; module, le composant du module (les essais le lisent pour nommer le module arbitré).
// Sorties : proposition, { teinte, accent } lue et validée, ou null ; adopter() et garder() ; demandes « teinte » et
//           leur libération.
// Erreurs : un fichier absent vaut « aucune proposition », en silence ; un contenu invalide (JSON illisible, teinte non
//           entière, accent hors #rrggbb) vaut de même, avec un console.warn ; sans dunei-theme dans le PATH, un clic est
//           sans effet (journal de Quickshell).
// Dépendances : quickshell ≥ 0.3 (Quickshell.env, Quickshell.Io : FileView, Process), Theme (brut.hue),
//               PropositionTeinte.
Scope {
    id: annonceur

    property var presquiles: []
    property string chemin: (Quickshell.env("XDG_STATE_HOME") || Quickshell.env("HOME") + "/.local/state")
        + "/dunei/proposition.json"
    property var proposition: null
    property Component module: Component {
        PropositionTeinte {
            accent: annonceur.proposition?.accent ?? "transparent"
            onAdopter: annonceur.adopter()
            onGarder: annonceur.garder()
        }
    }

    onPropositionChanged: presquiles.forEach(annonceur.poser)

    // poser — demande ou libère le module sur une presqu'île selon la proposition courante. Entrée : p, la presqu'île.
    // Sortie : aucune. Erreurs : aucune ; une demande identique est sans effet dans l'arbitre. Dépendances : module.
    function poser(p) { proposition ? p.demander("teinte", module, 1) : p.liberer("teinte") }

    // inscrire — fait connaître une presqu'île et y pose la proposition en cours. Entrée : p, la presqu'île.
    // Sortie : aucune. Erreurs : aucune ; une presqu'île déjà inscrite ne l'est pas deux fois. Dépendances : poser.
    function inscrire(p) { if (!presquiles.includes(p)) { presquiles = [...presquiles, p]; poser(p) } }

    // retirer — oublie une presqu'île détruite, sans toucher à son arbitre qui disparaît avec elle. Entrée : p.
    // Sortie : aucune. Erreurs : aucune. Dépendances : presquiles.
    function retirer(p) { presquiles = presquiles.filter(q => q !== p) }

    // lire — valide le contenu de proposition.json. Entrée : texte, le contenu du fichier.
    // Sortie : { teinte, accent }, ou null pour un contenu invalide. Erreurs : console.warn pour un contenu invalide.
    // Dépendances : aucune.
    function lire(texte) {
        let d = null
        try { d = JSON.parse(texte) } catch (e) {}
        if (Number.isInteger(d?.teinte) && /^#[0-9a-fA-F]{6}$/.test(d?.accent)) return { teinte: d.teinte, accent: d.accent }
        console.warn("AnnonceurTeinte : " + chemin + " ignoré, contenu invalide")
        return null
    }

    // adopter — applique la teinte proposée, en accent vif et gris assortis. Entrées : aucune. Sortie : aucune. Erreurs : sans effet sans proposition.
    // Dépendances : lancer.
    function adopter() { if (proposition) lancer(["configuration", proposition.teinte, "vive", "accent"]) }

    // garder — garde les trois réglages en vigueur, que le service range sous le fond. Entrées : aucune. Sortie : aucune.
    // Erreurs : sans effet avant le chargement des jetons. Dépendances : lancer, Theme.brut.
    function garder() { if (Number.isInteger(Theme.brut?.hue)) lancer(["teinte", Theme.brut.hue]) }

    // lancer — lance dunei-theme. Entrée : arguments_, la liste de ses arguments. Sortie : aucune.
    // Erreurs : un échec de lancement s'écrit au journal de Quickshell. Dépendances : commande.
    function lancer(arguments_) { commande.command = ["dunei-theme", ...arguments_.map(String)]; commande.running = true }

    Process { id: commande }

    // Le fichier est remplacé par renommage et supprimé à la réponse : chaque changement le relit, et son absence
    // (au lancement comme à la suppression) efface la proposition.
    FileView {
        path: annonceur.chemin
        watchChanges: true
        printErrors: false
        onFileChanged: reload()
        onLoaded: annonceur.proposition = annonceur.lire(text())
        onLoadFailed: annonceur.proposition = null
    }
}
