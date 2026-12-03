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
// exclusivité et toute la surface en saisie, dès que la forme est montrée ; pendant le fondu de sortie, ni clavier ni
// saisie. Sur enregistrer pour son écran, elle rogne l'image figée : l'Item découpé qui la porte prend la taille
// logique de la sélection, l'image y est décalée de son origine, et grabToImage reçoit cette taille logique, que Qt
// multiplie lui-même par l'échelle (méthode éprouvée au pixel contre grim sur caladan le 3 décembre 2026 ; une taille
// physique agrandirait l'image de 25 %). Ce rognage montre, à la même place, les mêmes pixels : rien ne bouge à
// l'écran. Le fichier écrit, elle rend la main à EtatCapture.sauvee, qui annonce et referme.
// Entrées : modelData, l'écran (Quickshell.screens, par Variants).
// Sorties : aucune ; les gestes et les touches de la forme passent à EtatCapture (appuyer, glisser, relacher,
// survoler, annuler, touche) avec le nom de l'écran.
// Erreurs : aucune levée ; un rognage refusé par Qt rend sauvee(chemin, faux).
// Dépendances : quickshell ≥ 0.3 (PanelWindow, Region, WlrLayershell, ScreencopyView), EtatCapture, FormeCapture.
PanelWindow {
    id: fenetre

    required property var modelData
    readonly property string nom: modelData?.name ?? ""
    // Vrai tant que l'image figée doit exister ; regel, vrai pendant l'attente d'une image présentée sans la forme.
    property bool gele: false
    property bool regel: false
    // Sélection en cours de rognage, null sinon.
    property var rognage: null

    screen: modelData
    anchors { left: true; top: true; right: true; bottom: true }
    exclusionMode: ExclusionMode.Ignore
    color: "transparent"
    WlrLayershell.layer: WlrLayer.Overlay
    WlrLayershell.namespace: "dunei-capture"
    WlrLayershell.keyboardFocus: EtatCapture.ouvert ? WlrKeyboardFocus.Exclusive : WlrKeyboardFocus.None
    mask: Region { width: forme.montre ? fenetre.width : 0; height: forme.montre ? fenetre.height : 0 }

    // geler — fige l'écran pour une ouverture ; une forme encore visible est d'abord effacée, et l'image attend la
    // présentation d'une image sans elle. Entrées : aucune. Sortie : aucune. Erreurs : aucune.
    // Dépendances : gele, regel, rognage, forme.eteindre, QQuickWindow.update.
    function geler() {
        rognage = null
        if (!gele) return void (gele = true)
        gele = false
        forme.eteindre()
        regel = true
        sonde.Window.window?.update()
    }

    // rogner — écrit dans chemin la sélection de l'image figée, à sa taille en pixels réels.
    // Entrées : s, la sélection ({x, y, w, h} logiques) ; chemin, le fichier. Sortie : aucune.
    // Erreurs : un rognage refusé ou une écriture manquée rendent sauvee(chemin, faux).
    // Dépendances : cadre.grabToImage, EtatCapture.sauvee.
    function rogner(s: var, chemin: string) {
        rognage = s
        if (!cadre.grabToImage(r => EtatCapture.sauvee(chemin, r.saveToFile(chemin)), Qt.size(s.w, s.h)))
            EtatCapture.sauvee(chemin, false)
    }

    Connections {
        target: EtatCapture
        // onGelsChanged — une ouverture depuis l'état fermé : figer cet écran. Entrées : aucune. Sortie : aucune.
        // Erreurs : aucune. Dépendances : fenetre.geler.
        function onGelsChanged() { fenetre.geler() }
        // onOuvertChanged — fermé avant que la forme ait paru (image jamais reçue) : l'image est libérée aussitôt.
        // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : forme.charge, gele.
        function onOuvertChanged() { if (!EtatCapture.ouvert && !forme.charge) fenetre.gele = false }
        // onEnregistrer — une sélection à écrire ; seul le calque de son écran répond.
        // Entrées : ecran, selection, chemin. Sortie : aucune. Erreurs : aucune. Dépendances : fenetre.rogner.
        function onEnregistrer(ecran, selection, chemin) { if (ecran === fenetre.nom) fenetre.rogner(selection, chemin) }
    }

    // Sonde des images présentées : frameSwapped appartient à la QQuickWindow, atteinte par un élément visuel.
    Item { id: sonde }

    Connections {
        target: sonde.Window.window
        // onFrameSwapped — une image sans la forme est présentée : le regel peut capturer l'écran.
        // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : regel, gele.
        function onFrameSwapped() { if (fenetre.regel) { fenetre.regel = false; fenetre.gele = true } }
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
        onChargeChanged: if (!charge && !EtatCapture.ouvert) fenetre.gele = false

        // Image figée, découpée à la sélection pendant le rognage seulement.
        Item {
            id: cadre
            x: fenetre.rognage?.x ?? 0
            y: fenetre.rognage?.y ?? 0
            width: fenetre.rognage?.w ?? forme.width
            height: fenetre.rognage?.h ?? forme.height
            clip: fenetre.rognage !== null

            Loader {
                id: vue
                x: -cadre.x
                y: -cadre.y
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
}
