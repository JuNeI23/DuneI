import QtQuick
import Quickshell
import Quickshell.Wayland
import "../Theme"
import "vague.js" as Logique

// CalqueVague — fenêtre de calque de la vague jour/nuit sur un écran (L2-86), créée par FenetreVague.
// Rôle : PanelWindow ancrée aux quatre bords, sur la couche Overlay, sans zone réservée, de taille constante, posée en
// permanence et transparente au repos (D132, D134) : son masque de saisie est vide et elle ne prend pas le clavier.
// À chaque gel (EtatVague.gels), si son écran est attendu, elle crée un ScreencopyView figé de son écran (live faux,
// sans curseur) dans l'un de deux emplacements qui alternent : l'image affichée reste en place jusqu'à l'arrivée de la
// nouvelle, si bien qu'une interruption en pleine onde fige l'écran tel qu'il est, onde comprise. Rien n'est montré
// avant hasContent ; l'image reçue, elle le signale (EtatVague.imagePrete). Le ShaderEffect de vague.frag peint alors
// l'image figée : entière pendant le gel ; pendant l'attente, une crête se forme en anneau autour du glyphe et respire,
// sans rien révéler ; puis l'onde, partie du rayon de l'anneau, l'efface pendant la phase « onde », ou un fondu de son
// opacité sous mouvement réduit. De l'appui au repos, elle prend
// toute la surface en saisie, sauf le carré du glyphe jour/nuit (nouvel appui), et le clavier en exclusivité : Échap
// termine la vague, les autres touches sont absorbées.
// Entrées : modelData, l'écran (Quickshell.screens, par Variants) ; EtatVague (phase, gels, progres, enCours, reduit,
// attendus, la liste figée à l'appui, origines) ; Theme.motion.vague, Theme.color.accentStandalone (le thème d'arrivée, déjà appliqué
// quand l'onde part), Theme.fichier.
// Sorties : aucune ; imagePrete et terminer passent à EtatVague. Erreurs : aucune levée.
// Dépendances : quickshell ≥ 0.3 (PanelWindow, Region, WlrLayershell, ScreencopyView), EtatVague, Theme, vague.js,
// vague.frag.qsb (make shaders, copié par make install).
PanelWindow {
    id: calque

    required property var modelData
    readonly property string nom: modelData?.name ?? ""
    readonly property bool concerne: EtatVague.attendus.includes(nom)
    readonly property bool actif: concerne && EtatVague.phase !== "repos"
    readonly property var reglages: Theme.motion?.vague ?? null
    // Emplacement de l'image montrée (0 ou 1, -1 aucune) et de celle qu'on attend.
    property int montre: -1
    property int attendu: -1
    // Emplacement d'une image neuve reçue, pas encore montrée : pendant une interruption, l'ancienne image reste
    // jusqu'à la bascule, pour qu'aucun écran ne montre l'onde figée sur une image qui la contient déjà.
    property int recu: -1
    property bool vueA: false
    property bool vueB: false

    screen: modelData
    anchors { left: true; top: true; right: true; bottom: true }
    exclusionMode: ExclusionMode.Ignore
    color: "transparent"
    WlrLayershell.layer: WlrLayer.Overlay
    WlrLayershell.namespace: "dunei-vague"
    WlrLayershell.keyboardFocus: actif ? WlrKeyboardFocus.Exclusive : WlrKeyboardFocus.None
    mask: Region {
        width: calque.actif ? calque.width : 0
        height: calque.actif ? calque.height : 0
        Region {
            readonly property var carre: Logique.zoneGlyphe(EtatVague.origines[calque.nom] ?? null)
            intersection: Intersection.Subtract
            x: carre.x
            y: carre.y
            width: carre.largeur
            height: carre.hauteur
        }
    }

    // geler — crée une image figée neuve dans l'emplacement libre. Entrées : aucune. Sortie : aucune.
    // Erreurs : aucune. Dépendances : montre, attendu, vueA, vueB.
    function geler() {
        if (!concerne) return
        attendu = montre === 0 ? 1 : 0
        if (attendu === 0) { vueA = false; vueA = true } else { vueB = false; vueB = true }
    }

    // recue — une image figée est arrivée : elle est retenue, montrée aussitôt s'il n'y en avait aucune, sinon à la
    // bascule (adopter). Entrée : i, l'emplacement. Sortie : aucune. Erreurs : aucune ; une image d'un gel dépassé
    // est ignorée. Dépendances : adopter, EtatVague.imagePrete.
    function recue(i) {
        if (i !== attendu) return
        recu = i
        if (montre < 0) adopter()
        EtatVague.imagePrete(nom)
    }

    // adopter — l'image reçue devient l'image montrée, l'autre emplacement est libéré. Entrées : aucune.
    // Sortie : aucune. Erreurs : aucune ; sans image reçue, rien ne change. Dépendances : recu, montre, vueA, vueB.
    function adopter() {
        if (recu < 0) return
        montre = recu
        attendu = -1
        recu = -1
        if (montre === 0) vueB = false
        else vueA = false
    }

    Connections {
        target: EtatVague
        // onGelsChanged — une demande de bascule : figer cet écran. Entrées : aucune. Sortie : aucune.
        // Erreurs : aucune. Dépendances : calque.geler.
        function onGelsChanged() { calque.geler() }
        // onPhaseChanged — à la bascule, l'image neuve est montrée ; au repos, les images sont libérées.
        // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : adopter, montre, attendu, recu, vueA, vueB.
        function onPhaseChanged() {
            if (EtatVague.phase === "attente") return calque.adopter()
            if (EtatVague.phase !== "repos") return
            calque.montre = -1
            calque.attendu = -1
            calque.recu = -1
            calque.vueA = false
            calque.vueB = false
        }
    }

    Item {
        id: zone
        anchors.fill: parent
        focus: calque.actif
        Keys.onPressed: (e) => { if (e.key === Qt.Key_Escape) EtatVague.terminer(); e.accepted = true }

        Loader {
            id: vue0
            active: calque.vueA
            sourceComponent: ScreencopyView {
                width: zone.width
                height: zone.height
                captureSource: calque.modelData
                live: false
                paintCursor: false
                onHasContentChanged: if (hasContent) calque.recue(0)
            }
        }
        Loader {
            id: vue1
            active: calque.vueB
            sourceComponent: ScreencopyView {
                width: zone.width
                height: zone.height
                captureSource: calque.modelData
                live: false
                paintCursor: false
                onHasContentChanged: if (hasContent) calque.recue(1)
            }
        }
        // Les images figées ne se peignent pas elles-mêmes : seul le shader les montre.
        ShaderEffectSource { id: source0; sourceItem: vue0.item; hideSource: true; visible: false }
        ShaderEffectSource { id: source1; sourceItem: vue1.item; hideSource: true; visible: false }

        ShaderEffect {
            readonly property var image: calque.montre === 1 ? vue1.item : vue0.item
            readonly property real echelle: (image?.sourceSize.width ?? 0) > 0 ? image.sourceSize.width / calque.width : 1
            readonly property var o: EtatVague.origines[calque.nom] ?? { x: calque.width, y: 0 }
            readonly property real tw: calque.width * echelle
            readonly property real th: calque.height * echelle

            anchors.fill: parent
            visible: calque.actif && calque.montre >= 0
            opacity: EtatVague.reduit && EtatVague.enCours ? 1 - EtatVague.progres : 1
            fragmentShader: Theme.fichier("vague.frag.qsb")
            property var fige: calque.montre === 1 ? source1 : source0
            // Pendant l'attente, la crête forme un anneau autour du glyphe sans rien révéler ; pendant l'onde, le front
            // part du rayon de l'anneau ; ailleurs, et sous mouvement réduit, il est rejeté loin : l'image entière.
            readonly property bool anneau: EtatVague.phase === "attente" && !EtatVague.reduit
            readonly property real rayonFinal: Logique.rayonFinal(o.x * echelle, o.y * echelle, tw, th, crete)
            property real rayon: EtatVague.enCours && !EtatVague.reduit
                ? EtatVague.r0 + EtatVague.progres * (rayonFinal - EtatVague.r0)
                : anneau ? EtatVague.rayonAnneau : -100000
            property real amplitude: anneau ? EtatVague.amplitudeAnneau : 1
            property real revele: anneau ? 0 : 1
            property vector2d origine: Qt.vector2d(o.x * echelle, o.y * echelle)
            property vector2d taille: Qt.vector2d(tw, th)
            property real crete: calque.reglages?.crete_px ?? 28
            property real deplacement: calque.reglages?.deplacement_px ?? 14
            property real adoucissement: calque.reglages?.adoucissement_px ?? 18
            property real frange: calque.reglages?.frange ?? 0
            property color accent: Theme.color?.accentStandalone ?? "transparent"
        }
    }
}
