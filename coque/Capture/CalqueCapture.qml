import QtQuick
import Quickshell
import Quickshell.Wayland

// CalqueCapture — fenêtre de calque de la capture d'écran sur un écran (L2-30), créée par FenetreCapture.
// Rôle : PanelWindow ancrée aux quatre bords, sur la couche Overlay (elle passe au-dessus d'une fenêtre en plein
// écran), sans zone réservée, de taille constante : seule la forme qu'elle porte paraît et s'efface (D132, D134).
// Elle reste posée, transparente, entre deux captures : son masque de saisie est vide et elle ne prend pas le clavier,
// de sorte que les clics la traversent ; elle n'est jamais montrée ni retirée pendant un geste, et Hyprland n'y joue
// donc pas son animation de calque. À chaque gel (EtatCapture.gels), elle crée un ScreencopyView de son écran
// (live faux, sans curseur) : l'image figée, posée sous le voile de FormeCapture, qui ne paraît qu'une fois cette image
// reçue (hasContent). Un gel demandé pendant le fondu de sortie efface d'abord la forme d'un coup et attend une image
// présentée sans elle, pour que la nouvelle capture ne contienne pas l'ancien voile. Ouverte, elle prend le clavier en
// exclusivité dès l'ouverture, avant même l'arrivée de l'image, pour qu'un Échap pressé aussitôt annule bien la
// capture au lieu d'atteindre l'application dessous ; elle prend toute la surface en saisie dès que la forme est
// montrée seulement, pour qu'aucun clic ne tombe sur un calque encore invisible. Pendant le fondu de sortie, ni
// clavier ni saisie. Sur enregistrer pour son écran, elle fait l'image de l'écran figé entier : grabToImage reçoit la
// taille logique de l'écran, entière, que Qt multiplie lui-même par l'échelle (méthode éprouvée au pixel contre grim
// sur caladan le 3 décembre 2026 ; Hyprland n'admet que des échelles qui donnent une taille logique entière, d'où une
// image exacte). Le rognage en pixels réels se fait ensuite hors de la coque (dunei-capture rogner) : une taille
// logique fractionnaire serait arrondie par Qt, puis multipliée, d'où un pixel de trop pour certaines largeurs. Rien
// ne bouge à l'écran : l'image figée reste sous le voile jusqu'à la fin du fondu. L'image faite, elle la confie à
// EtatCapture.ecrire, qui l'écrit, la fait rogner et annoncer, et referme. Pour une zone demandée (partage d'écran,
// L3-02), aucune image n'est faite : le calque de l'écran tracé annonce à EtatCapture.effacer la première image
// présentée sans la forme.
// Entrées : modelData, l'écran (Quickshell.screens, par Variants).
// Sorties : aucune ; les gestes et les touches de la forme passent à EtatCapture (appuyer, glisser, relacher,
// survoler, annuler, touche) avec le nom de l'écran.
// Erreurs : aucune levée ; une image refusée par Qt (sans image figée) est notifiée (« Capture échouée ») et annule
// la capture.
// Dépendances : quickshell ≥ 0.3 (PanelWindow, Region, WlrLayershell, ScreencopyView), EtatCapture, FormeCapture.
PanelWindow {
    id: fenetre

    required property var modelData
    readonly property string nom: modelData?.name ?? ""
    // Vrai tant que l'image figée doit exister ; regel, vrai pendant l'attente d'une image présentée sans la forme.
    property bool gele: false
    property bool regel: false
    // Vrai entre l'effacement de la forme et la première image présentée sans elle, pour une zone demandée ici.
    property bool efface: false

    screen: modelData
    anchors { left: true; top: true; right: true; bottom: true }
    exclusionMode: ExclusionMode.Ignore
    color: "transparent"
    WlrLayershell.layer: WlrLayer.Overlay
    WlrLayershell.namespace: "dunei-capture"
    WlrLayershell.keyboardFocus: EtatCapture.ouvert && EtatCapture.saisie ? WlrKeyboardFocus.Exclusive : WlrKeyboardFocus.None
    readonly property bool saisit: forme.montre && EtatCapture.saisie
    mask: Region { width: fenetre.saisit ? fenetre.width : 0; height: fenetre.saisit ? fenetre.height : 0 }

    // geler — fige l'écran pour une ouverture ; une forme encore visible est d'abord effacée, et l'image attend la
    // présentation d'une image sans elle. Entrées : aucune. Sortie : aucune. Erreurs : aucune.
    // Dépendances : gele, regel, forme.eteindre, QQuickWindow.update.
    function geler() {
        if (!gele) return void (gele = true)
        gele = false
        forme.eteindre()
        regel = true
        sonde.Window.window?.update()
    }

    // liberer — la forme n'est plus visible : l'image figée est libérée et, si une zone tracée sur cet écran attend,
    // la prochaine image présentée l'annoncera. Entrées, sortie : aucune. Erreurs : aucune.
    // Dépendances : gele, efface, EtatCapture.zone, QQuickWindow.update.
    function liberer() {
        gele = false
        if (EtatCapture.zone?.ecran !== nom) return
        efface = true
        sonde.Window.window?.update()
    }

    // photographier — fait l'image de l'écran figé entier, à sa taille en pixels réels, et la confie à EtatCapture.
    // Entrée : chemin, le fichier. Sortie : aucune. Erreurs : une image refusée par Qt passe par EtatCapture.echouer.
    // Dépendances : vue.item.grabToImage, EtatCapture.ecrire, EtatCapture.echouer.
    function photographier(chemin: string) {
        if (vue.item?.grabToImage(r => EtatCapture.ecrire(chemin, r), Qt.size(vue.item.width, vue.item.height)))
            return
        EtatCapture.echouer("l'image de l'écran a été refusée")
    }

    Connections {
        target: EtatCapture
        // onGelsChanged — une ouverture depuis l'état fermé : figer cet écran. Entrées : aucune. Sortie : aucune.
        // Erreurs : aucune. Dépendances : fenetre.geler.
        function onGelsChanged() { fenetre.geler() }
        // onOuvertChanged — fermé avant que la forme ait paru (image jamais reçue) : l'image est libérée aussitôt.
        // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : forme.charge, fenetre.liberer.
        function onOuvertChanged() { if (!EtatCapture.ouvert && !forme.charge) fenetre.liberer() }
        // onEnregistrer — une sélection à écrire ; seul le calque de son écran répond, par l'image de l'écran entier.
        // Entrées : ecran, selection, chemin. Sortie : aucune. Erreurs : aucune. Dépendances : fenetre.photographier.
        function onEnregistrer(ecran, selection, chemin) { if (ecran === fenetre.nom) fenetre.photographier(chemin) }
    }

    // Sonde des images présentées : frameSwapped appartient à la QQuickWindow, atteinte par un élément visuel.
    Item { id: sonde }

    Connections {
        target: sonde.Window.window
        // onFrameSwapped — une image sans la forme est présentée : le regel peut capturer l'écran, et une zone demandée
        // peut être rendue. Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : regel, gele, efface,
        // EtatCapture.effacer.
        function onFrameSwapped() {
            if (fenetre.regel) { fenetre.regel = false; fenetre.gele = true }
            if (fenetre.efface) { fenetre.efface = false; EtatCapture.effacer() }
        }
    }

    FormeCapture {
        id: forme
        anchors.fill: parent
        mode: EtatCapture.mode
        ouvert: EtatCapture.ouvert
        pret: vue.item?.hasContent ?? false
        selection: EtatCapture.ecran === fenetre.nom ? EtatCapture.selection : null
        survol: EtatCapture.ecran === fenetre.nom ? EtatCapture.survol : null
        rayonFenetre: EtatCapture.rayon
        onAppui: (x, y) => EtatCapture.appuyer(fenetre.nom, x, y)
        onGlisse: (x, y) => EtatCapture.glisser(x, y)
        onRelache: EtatCapture.relacher()
        onSurvole: (x, y) => EtatCapture.survoler(fenetre.nom, x, y)
        onAnnule: EtatCapture.annuler()
        onTouche: cle => EtatCapture.touche(cle)
        // Le fondu de sortie fini, l'image figée est libérée.
        onChargeChanged: if (!charge && !EtatCapture.ouvert) fenetre.liberer()

        // Image figée de l'écran entier, à sa taille logique.
        Loader {
            id: vue
            active: fenetre.gele
            sourceComponent: ScreencopyView {
                width: forme.width
                height: forme.height
                captureSource: fenetre.modelData
                live: false
                paintCursor: false
            }
        }
    }
}
