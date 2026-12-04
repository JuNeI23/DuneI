pragma Singleton
import QtQuick
import Quickshell

// EtatParametres — état de l'application Paramètres, partagé par la coque entière.
// Rôle : dit si l'application est demandée, quelle page elle montre et quel réglage elle doit atteindre. La fenêtre
// (FenetreParametres) se construit quand ouverte passe à vrai et se détruit quand elle repasse à faux ; la page est
// gardée d'une ouverture à l'autre, si bien que rouvrir sans page rend la dernière vue de la session.
// Entrées : les conditions déclarées par les services de la coque (fonction declarer), par exemple « joint » quand un
// réseau Wi-Fi est joint ou « ecran » quand un écran réglable est repéré (L2-88). Ce sont les services, toujours
// vivants, qui les déclarent, et non les pages : une page n'existe que montrée, alors que la recherche les couvre
// toutes. Les Paramètres ne connaissent aucun service ; un service neuf déclare lui-même ses conditions.
// Sorties : ouverte, vrai tant que l'application est demandée ; page, identifiant de la page montrée
// (« notifications » par défaut, la page la plus légère : Wi-Fi n'ouvre plus l'application, recette de L2-32) ;
// chemin, l'ancre demandée (liste de chaînes au format de recherche.js : page, puis sous-page ou dépliant
// éventuel, puis réglage), vide sans demande : le conteneur de page la consomme dès que la page l'a suivie ;
// conditions, l'état de chaque condition déclarée ({ nom: bool }) ; presents, les noms des conditions vraies à
// l'instant, que la recherche lit pour écarter un réglage dont la cible n'existe pas (vide tant que rien n'est déclaré).
// Fonctions : ouvrir, montrer, fermer, declarer.
// Erreurs : aucune ; une page inconnue du registre laisse la page courante.
// Dépendances : Quickshell (Singleton), Registre (pages).
Singleton {
    id: racine

    property bool ouverte: false
    property string page: "notifications"
    property var chemin: []
    property var conditions: ({})
    readonly property var presents: Object.keys(conditions).filter(c => conditions[c])

    // ouvrir — demande l'application sur une page, et au besoin sur un de ses réglages.
    // Entrées : page, identifiant du registre, ou chaîne vide pour la dernière page vue ; chemin, ancre à atteindre
    // (liste de chaînes), vide ou absente pour la page seule.
    // Sortie : aucune ; écrit page, chemin et ouverte. Erreurs : aucune ; une page inconnue est ignorée, la page
    // courante reste. Dépendances : Registre.pages.
    function ouvrir(page, chemin) {
        if (Registre.pages.some(p => p.id === page)) racine.page = page
        racine.chemin = chemin ?? []
        ouverte = true
    }

    // montrer — demande l'application sans changer de page : la dernière page vue, ou la page courante si elle est déjà
    // ouverte. Entrées : aucune. Sortie : aucune ; écrit ouverte, et laisse page et chemin à leur valeur. Erreurs :
    // aucune. Dépendances : aucune.
    function montrer() { ouverte = true }

    // declarer — pose l'état d'une condition, dont l'index de la recherche peut faire dépendre un réglage (exige).
    // Entrées : condition, son nom ; vrai, son état. Sortie : aucune ; remplace conditions par un nouvel objet, pour que
    // presents se réévalue, sauf si l'état ne change pas. Erreurs : aucune. Dépendances : conditions.
    function declarer(condition, vrai) {
        if (!!conditions[condition] !== !!vrai) conditions = Object.assign({}, conditions, { [condition]: !!vrai })
    }

    // fermer — retire la demande : la fenêtre se détruit. Entrées : aucune. Sortie : aucune ; écrit ouverte et vide
    // chemin. Erreurs : aucune. Dépendances : aucune. Pour fermer sans retenir la fenêtre à l'écran le temps de sa
    // démolition, passer par FenetreParametres.fermer, qui la cache d'abord.
    function fermer() {
        chemin = []
        ouverte = false
    }
}
