import QtQuick
import Quickshell
import Quickshell.Hyprland
import "../Composants"

// OuvreuseModule — ouvreuse générique d'un module de la presqu'île (L2-72, tirée de l'ouvreuse de la galerie, L2-60) :
// ouverture, prise du clavier et fermeture. Rôle : ouvrir monte le module dans la presqu'île de l'écran actif seule,
// par une demande de l'arbitre de la presqu'île sous la clé cle et la priorité priorite, libérée à la fermeture ; rien
// ne s'ouvre si l'écran actif montre une fenêtre en vrai plein écran (la presqu'île, sur la couche Top, serait cachée
// tout en prenant le clavier). L'ouvreuse est un contextuel exclusif du registre Overlays (D108) : l'ouvrir ferme le
// popover de la barre ou l'autre ouvreuse éventuellement ouverts, et un popover qui s'ouvre la referme. L'ordre
// d'ouverture (demande à l'arbitre, puis ouvert, puis Overlays) fait qu'une ouvreuse qui en remplace une autre sur la
// même presqu'île y change le module en une seule fois : à priorité égale, l'arbitre garde le premier arrivé jusqu'à ce
// que la fermeture de l'ancienne libère sa demande, et la presqu'île ne repasse jamais par les bureaux entre les deux.
// Pendant l'ouverture, un HyprlandFocusGrab sur la fenêtre de la presqu'île prend le clavier ; sa levée (clic en
// dehors) referme le module. Quand la presqu'île passe en phase « entree », le module monté est relancé (relancer, qui
// fait repartir son délai d'abandon) et prend le focus : Nicolas dispose de tout le délai une fois le module visible.
// À la fin du module (signal fini), l'ouvreuse se referme. Une presqu'île retirée (écran débranché) pendant
// l'ouverture remet l'ouvreuse à l'état fermé.
// Contrat d'un module ouvert par elle : un FocusScope, avec required property var ecran, function relancer() et
// signal fini(string valeur).
// Entrées : cle, la clé de la demande à l'arbitre ; module, le composant du module ; priorite, celle de la demande
//           (4 par défaut) ; les presqu'îles, inscrites par inscrire() et retirées par retirer() ; chacune porte
//           modelData (son écran), module (composant arbitré, lu), demander() et liberer() (par lesquelles l'ouvreuse
//           réclame et rend la presqu'île), contenu et phase (lus), et fenetre (la fenêtre du grab, ou null) ;
//           ecranActif, l'écran du moniteur focalisé d'Hyprland ; pleinEcran, vrai s'il montre un vrai plein écran
//           (PleinEcran), dont le début referme le module. Les essais remplacent ecranActif et pleinEcran.
// Sorties : ouvert ; cible, la presqu'île qui porte le module (null fermée) ; famille et exclusif, lus par Overlays ;
//           montee, le module monté et visible (null sinon) ; signal ouverture(), émis au début de chaque ouvrir(),
//           avant ses refus.
// Erreurs : sans presqu'île sur l'écran actif, en plein écran ou déjà ouverte, ouvrir() n'ouvre rien.
// Dépendances : quickshell ≥ 0.3 (Hyprland, HyprlandFocusGrab), Overlays, PleinEcran, l'arbitre de chaque presqu'île.
Scope {
    id: ouvreuse

    // Contrat du registre Overlays : un contextuel exclusif, comme les popovers de la barre.
    readonly property string famille: "contextuel"
    readonly property bool exclusif: true
    property bool ouvert: false
    property var cible: null
    property var presquiles: []
    property string cle
    property Component module
    property int priorite: 4
    signal ouverture()

    // Écran actif, rapproché par son nom comme dans Overlay et évalué dès la création, car Hyprland.focusedMonitor
    // vaut undefined au premier accès. Une liaison sur Hyprland.monitorFor(s) === focusedMonitor ne se réévalue pas
    // quand focusedMonitor se remplit (constaté sous Quickshell 0.3.2) : elle resterait nulle.
    property var ecranActif: Quickshell.screens.find(s => s.name === Hyprland.focusedMonitor?.name) ?? null
    property bool pleinEcran: PleinEcran.sur(Hyprland.focusedMonitor?.name ?? "")

    // Module monté et visible pour l'ouvreuse : nul pendant le fondu de sortie de l'ancien contenu, pour qu'un module
    // sur le départ ne puisse pas refermer une ouverture neuve.
    readonly property var montee: ouvert && cible?.module === module && cible?.phase !== "sortie" ? cible.contenu : null

    // inscrire — fait connaître une presqu'île à l'ouvreuse. Entrée : p, la presqu'île. Sortie : aucune.
    // Erreurs : aucune ; une presqu'île déjà inscrite ne l'est pas deux fois. Dépendances : presquiles.
    function inscrire(p) { if (!presquiles.includes(p)) presquiles = [...presquiles, p] }

    // retirer — oublie une presqu'île détruite ; si elle portait le module, l'ouvreuse revient à l'état fermé sans
    // toucher à la presqu'île qui disparaît. Entrée : p. Sortie : aucune. Erreurs : aucune. Dépendances : presquiles.
    function retirer(p) {
        presquiles = presquiles.filter(q => q !== p)
        if (p === cible) { cible = null; ouvert = false }
    }

    // basculer — ouvre le module s'il est fermé, le referme sinon. Entrées : aucune. Sortie : aucune.
    // Erreurs : aucune. Dépendances : ouvrir, ouvert.
    function basculer() { if (ouvert) ouvert = false; else ouvrir() }

    // ouvrir — émet ouverture, puis monte le module dans la presqu'île de l'écran actif et s'inscrit comme popover
    // exclusif, dans cet ordre : demande à l'arbitre, ouvert, Overlays.
    // Entrées : aucune (lit ecranActif, pleinEcran, presquiles). Sortie : aucune.
    // Erreurs : sans effet en plein écran, déjà ouverte, ou sans presqu'île sur l'écran actif.
    // Dépendances : Overlays.ouvrir, cle, module, priorite.
    function ouvrir() {
        ouverture()
        const p = presquiles.find(q => q.modelData === ecranActif)
        if (ouvert || pleinEcran || !p) return
        cible = p
        p.demander(cle, module, priorite)
        ouvert = true
        Overlays.ouvrir(ouvreuse)
    }

    // rendre — défait l'ouverture : quitte le registre et libère la demande du module, ce qui rend la presqu'île au
    // module suivant dans l'arbitre.
    // Entrées : aucune ; appelée quand ouvert passe à faux, quelle qu'en soit la cause (basculer, fin du module,
    // popover ou autre ouvreuse, clic en dehors, presqu'île retirée). Sortie : aucune. Erreurs : aucune.
    // Dépendances : Overlays.fermer, cle.
    function rendre() {
        Overlays.fermer(ouvreuse)
        cible?.liberer(cle)
        cible = null
    }

    onOuvertChanged: if (!ouvert) rendre()
    // Un plein écran qui commence recouvre la presqu'île : le module garderait le clavier sans être visible.
    onPleinEcranChanged: if (pleinEcran) ouvert = false

    // Module monté : sa fin (abandon ou choix) referme l'ouvreuse.
    Connections {
        target: ouvreuse.montee
        ignoreUnknownSignals: true
        function onFini() { ouvreuse.ouvert = false }
    }

    // Module visible : son délai d'abandon repart, et il prend le focus clavier de sa fenêtre.
    Connections {
        target: ouvreuse.ouvert ? ouvreuse.cible : null
        function onPhaseChanged() {
            const m = ouvreuse.montee
            if (ouvreuse.cible.phase !== "entree" || !m) return
            m.relancer()
            m.forceActiveFocus()
        }
    }

    // Prise du clavier, motif d'Overlay ; Échap n'est pas traité par le grab mais par le module.
    HyprlandFocusGrab {
        windows: ouvreuse.cible?.fenetre ? [ouvreuse.cible.fenetre] : []
        active: ouvreuse.ouvert && windows.length > 0
        onCleared: ouvreuse.ouvert = false
    }
}
