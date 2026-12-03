import QtQuick
import QtQuick.Shapes
import Quickshell
import "../Theme"
import "../Composants"
import "capture.js" as Logique

// FormeCapture — dessin du calque de capture d'écran (L2-30) : voile découpé, liseré, dimensions et pointeur.
// Rôle : la partie de CalqueCapture qui se charge sans fenêtre de calque. Elle remplit l'écran et porte, sous son
// voile, les enfants qu'on lui donne (le fond : l'image figée de l'écran, posée par CalqueCapture). Le voile, à la
// couleur render.scrim des jetons (scrim_opacity), sans flou, couvre tout l'écran sauf une découpe : la sélection en
// mode zone, qui suit le pointeur sans ressort, aux angles radius.control ; la fenêtre survolée en mode fenêtre, qui
// glisse d'une fenêtre à l'autre au ressort reflow, aux angles de decoration:rounding, et paraît ou s'efface au
// ressort state (une plaque de voile sur la découpe s'estompe). Une sélection de zone qui disparaît (bascule vers le
// mode fenêtre, simple clic) s'efface de même à sa place, puis la découpe glisse de là vers la première fenêtre
// survolée ; le rayon passe d'un mode à l'autre au ressort state. La découpe est bordée, à l'extérieur, d'un liseré
// d'un pixel réel à l'accent. En mode zone, les dimensions de la sélection en pixels réels s'écrivent sur le voile, en
// texte de la coque sans plaque, au coin bas droit de la sélection, alignées sur son bord droit ; quand elles
// sortiraient du bas de l'écran, elles rentrent dans la sélection, et ne passent jamais le bord gauche ; elles
// paraissent dès que la sélection passe le seuil d'un simple clic, et s'effacent, au ressort state. Le libellé est
// écrit en texte clair du bureau (bureau.texteClair, le texte des fonds sombres), puisque le voile assombrit l'écran
// quel que soit le thème. Le tout, fond compris, paraît et s'efface au ressort overlay, et ne paraît qu'une fois le
// fond prêt (pret) : on ne voit jamais de cadre vide.
// Le pointeur passe par une MouseArea (les gestionnaires de pointeur ne reçoivent rien sous offscreen) : réticule en
// zone, flèche en fenêtre ; clic gauche, glisser et relâcher, survol, clic droit pour annuler. La forme prend le
// focus à l'ouverture et transmet chaque touche par touche(cle).
// Entrées : mode, « zone » ou « fenetre » ; ouvert, l'état voulu ; pret, vrai quand le fond est prêt ; selection et
// survol, ceux d'EtatCapture quand ils concernent cet écran, null sinon ; rayonFenetre, decoration:rounding, sauf
// pour une fenêtre en plein écran réel (survol.pleinEcran), découpée sans arrondi ;
// contenu, ses enfants par défaut, posés sous le voile.
// Sorties : montre, vrai quand la forme doit être visible et saisir ; charge, vrai tant qu'elle est visible, même en
// partie ; signaux appui(x, y), glisse(x, y), relache(), survole(x, y), annule(), touche(cle) ; eteindre().
// Erreurs : aucune ; sans jetons chargés, voile, liseré et texte sont transparents.
// Dépendances : QtQuick.Shapes (Shape, PathRectangle), Ressort, Theme (render.scrim, color.accent, radius.control,
// space.scale, bureau.texteClair, hairline), Texte, capture.js (dimensions, assezGrand, SEUIL).
Item {
    id: forme

    property string mode: ""
    property bool ouvert: false
    property bool pret: false
    property var selection: null
    property var survol: null
    property real rayonFenetre: 0
    default property alias contenu: fond.data

    readonly property bool zone: mode === "zone"
    readonly property bool montre: ouvert && pret
    readonly property bool charge: montre || opacite.value > 0 || opacite.moving
    // Vrai pendant qu'une sélection de zone est tracée : elle est montrée telle quelle, sans ressort.
    readonly property bool tracee: zone && selection !== null
    // Découpe courante : la sélection tracée, sinon le rectangle des ressorts (fenêtre survolée, ou dernière
    // sélection de zone qui s'efface).
    readonly property rect decoupe: tracee ? Qt.rect(selection.x, selection.y, selection.w, selection.h)
                                           : Qt.rect(dx.value, dy.value, Math.max(0, dw.value), Math.max(0, dh.value))
    readonly property real presenceDecoupe: tracee ? 1 : presence.value
    readonly property real rayon: Math.max(0, Math.min(arrondi.value, decoupe.width / 2, decoupe.height / 2))
    readonly property real lisere: Theme.hairline(QsWindow.window?.devicePixelRatio ?? 1) ?? 0
    // Dernière sélection de zone tracée : le libellé la garde pendant qu'il s'efface.
    property var derniere: null

    signal appui(real x, real y)
    signal glisse(real x, real y)
    signal relache()
    signal survole(real x, real y)
    signal annule()
    signal touche(int cle)

    // eteindre — rend la forme invisible d'un coup, sans fondu (regel d'un calque encore en fondu de sortie).
    // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : opacite.poser.
    function eteindre() { opacite.poser() }

    visible: charge
    opacity: Math.max(0, Math.min(1, opacite.value))
    focus: true
    Keys.onPressed: e => { forme.touche(e.key); e.accepted = true }
    onOuvertChanged: if (ouvert) forceActiveFocus()
    // viser — donne aux ressorts de la découpe un rectangle à rejoindre, ou à prendre d'un coup.
    // Entrées : r, {x, y, w, h} ; aussitot, vrai pour poser les ressorts sans mouvement. Sortie : aucune.
    // Erreurs : aucune. Dépendances : dx, dy, dw, dh.
    function viser(r: var, aussitot: bool) {
        dx.cible = r.x; dy.cible = r.y; dw.cible = r.w; dh.cible = r.h
        if (aussitot) { dx.poser(); dy.poser(); dw.poser(); dh.poser() }
    }
    // Les ressorts suivent la sélection tracée sans mouvement : elle s'effacera à sa dernière place.
    onSelectionChanged: if (tracee) { derniere = selection; viser(selection, true) }
    // La découpe saute sur la première fenêtre survolée, puis glisse d'une fenêtre à l'autre.
    onSurvolChanged: if (survol) viser(survol, presence.value === 0 && !presence.moving)

    Ressort { id: opacite; transition: "overlay"; nature: "fondu"; cible: forme.montre ? 1 : 0 }
    Ressort { id: presence; transition: "state"; nature: "fondu"; cible: (forme.zone ? forme.selection : forme.survol) ? 1 : 0 }
    // Le plein écran réel n'a pas d'arrondi (règle Hyprland « plein-ecran-nu ») : sa découpe non plus.
    Ressort {
        id: arrondi
        transition: "state"
        cible: forme.zone ? Theme.radius?.control ?? 0 : forme.survol?.pleinEcran ? 0 : forme.rayonFenetre
    }
    Ressort {
        id: etiquette
        transition: "state"
        nature: "fondu"
        cible: forme.zone && forme.selection && Logique.assezGrand(forme.selection, Logique.SEUIL) ? 1 : 0
    }
    Ressort { id: dx; transition: "reflow" }
    Ressort { id: dy; transition: "reflow" }
    Ressort { id: dw; transition: "reflow" }
    Ressort { id: dh; transition: "reflow" }

    Item { id: fond; anchors.fill: parent }

    // Voile percé : l'écran entier moins la découpe, en règle pair-impair.
    Shape {
        anchors.fill: parent
        preferredRendererType: Shape.CurveRenderer
        ShapePath {
            fillColor: Theme.render?.scrim ?? "transparent"
            fillRule: ShapePath.OddEvenFill
            strokeWidth: -1
            PathRectangle { width: forme.width; height: forme.height }
            PathRectangle {
                x: forme.decoupe.x; y: forme.decoupe.y
                width: forme.decoupe.width; height: forme.decoupe.height
                radius: forme.rayon
            }
        }
    }

    // Plaque de voile sur la découpe d'une fenêtre qui paraît ou s'efface.
    Rectangle {
        x: forme.decoupe.x; y: forme.decoupe.y
        width: forme.decoupe.width; height: forme.decoupe.height
        radius: forme.rayon
        color: Theme.render?.scrim ?? "transparent"
        opacity: 1 - forme.presenceDecoupe
        visible: width > 0 && opacity > 0
    }

    // Liseré d'un pixel réel à l'accent, posé à l'extérieur de la découpe.
    Rectangle {
        x: forme.decoupe.x - forme.lisere; y: forme.decoupe.y - forme.lisere
        width: forme.decoupe.width + 2 * forme.lisere; height: forme.decoupe.height + 2 * forme.lisere
        radius: forme.rayon > 0 ? forme.rayon + forme.lisere : 0
        color: "transparent"
        border.color: Theme.color?.accent ?? "transparent"
        border.width: forme.lisere
        opacity: forme.presenceDecoupe
        visible: forme.decoupe.width > 0 && opacity > 0
    }

    // Dimensions de la zone en pixels réels, au coin bas droit de la sélection.
    Texte {
        readonly property var r: forme.derniere
        readonly property real ecart: Theme.space?.scale[1] ?? 0
        text: r ? Logique.dimensions(r) : ""
        tabulaire: true
        color: Theme.bureau?.texteClair ?? "transparent"
        opacity: Math.max(0, Math.min(1, etiquette.value))
        visible: r !== null && opacity > 0
        x: r ? Math.max(0, r.x + r.w - width) : 0
        y: !r ? 0 : r.y + r.h + ecart + height <= forme.height ? r.y + r.h + ecart : Math.max(0, r.y + r.h - ecart - height)
    }

    MouseArea {
        anchors.fill: parent
        enabled: forme.montre
        hoverEnabled: true
        acceptedButtons: Qt.LeftButton | Qt.RightButton
        cursorShape: forme.zone ? Qt.CrossCursor : Qt.ArrowCursor
        // onPressed — clic droit : annuler ; clic gauche : début d'une sélection. Entrée : e, l'événement.
        // Sortie : aucune. Erreurs : aucune. Dépendances : forme.annule, forme.appui.
        onPressed: e => e.button === Qt.RightButton ? forme.annule() : forme.appui(e.x, e.y)
        // onPositionChanged — bouton gauche tenu : glisser ; sinon : survol. Entrée : e. Sortie : aucune.
        // Erreurs : aucune. Dépendances : forme.glisse, forme.survole.
        onPositionChanged: e => (e.buttons & Qt.LeftButton) ? forme.glisse(e.x, e.y) : forme.survole(e.x, e.y)
        // onReleased — relâchement du bouton gauche. Entrée : e. Sortie : aucune. Erreurs : aucune.
        // Dépendances : forme.relache.
        onReleased: e => { if (e.button === Qt.LeftButton) forme.relache() }
        // onEntered — le pointeur arrive sur le calque : la fenêtre sous lui est survolée sans attendre un mouvement.
        // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : forme.survole.
        onEntered: forme.survole(mouseX, mouseY)
    }
}
