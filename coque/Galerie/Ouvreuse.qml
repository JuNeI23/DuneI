import QtQuick
import Quickshell
import Quickshell.Io
import "../Theme"
import "../Presquile"
import "galerie.js" as Logique
import "../Theme/fichiers.js" as Fichiers

// Ouvreuse — contrôleur de la galerie de fonds d'écran (L2-60) : une OuvreuseModule (ouverture, prise du clavier,
// fermeture, voir coque/Presquile/OuvreuseModule.qml) sous la clé « galerie », à laquelle elle ajoute l'application du
// fond, les miniatures et la hauteur du module.
// Rôle : expose par IPC (cible « galerie ») basculer(), que lie SUPER + W. Dès qu'une image est choisie (signal choisi
// du module monté), son chemin, s'il n'est pas déjà le fond actuel, est passé à dunei-fond, dont un échec s'écrit au
// journal : la montée du fond part pendant que la galerie met le choix en valeur ; la fin de la galerie (signal fini,
// après cette tenue ou aussitôt pour un abandon) la referme, par OuvreuseModule. Au démarrage, l'ouvreuse crée puis
// détruit aussitôt une galerie sans dossier : la première instance d'un composant prépare ses types, ce qui coûtait
// 12 à 19 ms dans l'image où la presqu'île cède l'ancien contenu et monte la galerie, contre 1 ou 2 ms ensuite
// (recette de L2-60) ; aucune galerie ni image ne reste en mémoire. Cette galerie de préchauffage donne aussi la
// hauteur du module (hauteurModule), que chaque presqu'île réserve pour que sa surface ne change jamais de taille.
// Elle est mesurée dès que Theme est prêt, dans la notification même, pour que la première taille de la surface soit
// déjà la bonne, puis remesurée à chaque rechargement des jetons. À chacune de ces mesures et à chaque ouverture
// (signal ouverture), l'ouvreuse lance dunei-vignettes sur le dossier de la galerie, pour que les miniatures
// manquantes soient fabriquées hors de la coque (L2-63) ; une seule exécution à la fois, un appel pendant qu'elle
// tourne restant sans effet.
// Entrées : celles d'OuvreuseModule (presqu'îles, ecranActif, pleinEcran) ;
//           commande, le programme d'application, dunei-fond par défaut ; galerie, le composant du module ;
//           vignettes, le générateur de miniatures, dunei-vignettes par défaut (liste vide : aucun lancement) ;
//           dossier et cache, ceux que la galerie lit par défaut (jetons et galerie.js dossierCache).
//           Les essais remplacent ecranActif, pleinEcran, commande, galerie et vignettes.
// Sorties : celles d'OuvreuseModule (ouvert, cible, montee, famille, exclusif) ;
//           hauteurModule, hauteur implicite d'une galerie (0 avant la première mesure ou sans jetons) ;
//           un processus « commande <chemin> » à chaque validation d'une autre image que le fond actuel, lancé dès le
//           signal choisi ; un processus « vignettes <dossier> <cache> <largeur> <hauteur> » (dimensions des jetons
//           multipliées par galerie.js DENSITE) au démarrage, au rechargement des jetons et à chaque ouverture.
// Erreurs : celles d'OuvreuseModule ; un code de sortie non nul de la commande écrit « galerie : <programme> a échoué
//           (<code>) » au journal (le nom de base du premier élément de la commande, dunei-fond par défaut), le fond
//           reste inchangé ; un code non nul du générateur écrit « galerie : <programme> a échoué (<code>) » de même,
//           et la galerie se replie sur les images d'origine.
// Dépendances : quickshell ≥ 0.3 (IpcHandler, Process), OuvreuseModule, Theme (imageBureau), Galerie,
//               galerie.js (identique, DENSITE, dossierCache), fichiers.js (developper).
OuvreuseModule {
    id: ouvreuse

    cle: "galerie"
    module: galerie
    onOuverture: preparer()
    readonly property real hauteurModule: _hauteurModule
    property real _hauteurModule: 0

    property var commande: ["dunei-fond"]
    property Component galerie: Component { Galerie {} }
    property var vignettes: ["dunei-vignettes"]
    property string dossier: Fichiers.developper(Theme.galerie?.dossier ?? "", Quickshell.env("HOME"))
    property string cache: Logique.dossierCache(Quickshell.env("XDG_CACHE_HOME") ?? "", Quickshell.env("HOME"))

    // prechauffer — crée une galerie sans dossier, hors de toute fenêtre, en relève la hauteur et la détruit au tour de
    // boucle suivant, pour que la première vraie ouverture ne paie pas la préparation des types du composant.
    // Une galerie sans dossier n'est jamais lue : elle a la hauteur d'une bande de vignettes, pas celle du message de
    // dossier vide. Entrées : aucune (lit galerie). Sortie : met à jour _hauteurModule. Erreurs : sans composant, ou
    // avec un composant invalide (écrit au journal de Quickshell), la hauteur vaut 0.
    // Dépendances : galerie (le module Galerie, dont ecran, dossier et implicitHeight).
    function prechauffer() {
        const g = galerie?.createObject(null, { ecran: null, dossier: "" }) ?? null
        _hauteurModule = g?.implicitHeight ?? 0
        g?.destroy()
        preparer()
    }

    // preparer — lance le générateur de miniatures sur le dossier de la galerie, hors de la coque.
    // Entrées : aucune (lit vignettes, dossier, cache, Theme.galerie). Sortie : aucune.
    // Erreurs : sans effet si vignettes est vide, avant les jetons, ou si une exécution tourne encore.
    // Dépendances : miniatures, Logique.DENSITE.
    function preparer() {
        const j = Theme.galerie
        if (vignettes.length === 0 || !j || miniatures.running) return
        miniatures.command = [...vignettes, dossier, cache, String(Math.round(j.largeur * Logique.DENSITE)),
                              String(Math.round(j.hauteur * Logique.DENSITE))]
        miniatures.running = true
    }

    // appliquer — passe une image à la commande d'application, sauf si elle est déjà le fond actuel.
    // Entrée : chemin, chemin absolu de l'image, transmis intact en un seul argument. Sortie : aucune.
    // Erreurs : un code non nul s'écrit au journal par le processus. Dépendances : Logique.identique, Theme, fabrique.
    function appliquer(chemin) {
        if (!Logique.identique(chemin, Theme.imageBureau)) fabrique.createObject(ouvreuse, { command: [...commande, chemin] })
    }

    // Au tour de boucle suivant si Theme est déjà prêt : le démarrage de la coque finit d'abord de créer ses fenêtres.
    // Sinon, la mesure attend Theme : une galerie sans jetons n'a pas de hauteur.
    Component.onCompleted: if (Theme.ready) Qt.callLater(prechauffer)
    // Theme prêt : ready est posé après les données, la mesure peut se faire dans la notification. Jetons rechargés
    // ensuite : la hauteur du module peut changer, elle est remesurée au tour de boucle suivant, une fois les raccourcis
    // de Theme réévalués.
    Connections {
        target: Theme
        function onReadyChanged() { if (Theme.ready) ouvreuse.prechauffer() }
        function onTokensChanged() { if (Theme.ready) Qt.callLater(ouvreuse.prechauffer) }
    }

    // Galerie montée : une image choisie s'applique aussitôt (sa fin referme, par OuvreuseModule).
    Connections {
        target: ouvreuse.montee
        ignoreUnknownSignals: true
        function onChoisi(chemin) { ouvreuse.appliquer(chemin) }
    }

    // Générateur de miniatures, une exécution à la fois.
    Process {
        id: miniatures
        onExited: code => {
            if (code !== 0) console.warn("galerie : " + ouvreuse.vignettes[0].split("/").pop() + " a échoué (" + code + ")")
        }
    }

    // Processus d'application, un par validation, détruit à sa sortie.
    Component {
        id: fabrique
        Process {
            running: true
            onExited: code => {
                if (code !== 0) console.warn("galerie : " + ouvreuse.commande[0].split("/").pop() + " a échoué (" + code + ")")
                destroy()
            }
        }
    }

    IpcHandler {
        target: "galerie"

        // basculer — voir la fonction de l'ouvreuse. Entrées : aucune. Sortie : aucune. Erreurs : aucune.
        // Dépendances : ouvreuse.basculer.
        function basculer(): void { ouvreuse.basculer() }

        // etat — état de la galerie en JSON : ouvert ; montee, vrai si le module est monté et visible ; focus, vrai si
        // le module a le focus de sa fenêtre ; clavier, vrai si sa fenêtre a le clavier du compositeur (les flèches
        // l'atteignent seulement quand focus et clavier sont vrais). Entrées : aucune. Sortie : texte.
        // Erreurs : aucune. Dépendances : ouvreuse (ouvert, montee).
        function etat(): string {
            const g = ouvreuse.montee
            return JSON.stringify({ ouvert: ouvreuse.ouvert, montee: !!g, focus: g?.activeFocus ?? false,
                clavier: g?.fenetreActive ?? false })
        }
    }
}
