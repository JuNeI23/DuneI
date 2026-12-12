import QtQuick
import "../Theme"

// BarreDefilement — barre de défilement superposée, à la façon de macOS (L2-33).
// Rôle : montre la position et la part visible d'une vue qui défile, sans lui prendre de place. Invisible au repos,
// elle paraît dès que la vue défile et s'efface en fondu après Theme.motion.delays.defilement sans mouvement. En
// saisie (barre complète : Paramètres, panneau des notifications), le pointeur qui entre dans sa zone l'élargit de
// l'épaisseur fine à la large, l'éclaircit et fait paraître une piste derrière la pilule ; on peut alors tirer la
// pilule, et un clic dans la piste avance ou recule d'une hauteur de vue. En témoin (popovers, menus, lanceur), elle
// montre seulement la position : elle ne prend jamais le pointeur, et la molette comme le clic vont à la vue dessous.
// Entrées : vue — le Flickable suivi, ListView d'origine non nulle comprise ; saisie — vrai pour une barre complète,
//          faux (défaut) pour un témoin ; zone — largeur de l'élément en saisie (défaut Theme.defilement.zone), que
//          l'hôte peut poser sur sa marge ; poser(y) et aller(y) — fonctions de l'hôte qui placent la vue d'un coup
//          (pilule tirée) ou par son animation (clic dans la piste), sur une valeur de contentY déjà bornée ; par
//          défaut, contentY d'un coup ; forcee — vraie, la barre se comporte comme visée par le pointeur (planche,
//          essais). L'hôte pose l'élément au bord droit de la vue, sur toute sa hauteur.
// Sorties : course (contentHeight − height, jamais négative), utile (la course dépasse un demi-pixel), visee (barre
//          complète sous le pointeur ou forcée), active (la vue a défilé il y a moins du délai) ; pouce, piste, souris,
//          apparition, epaisseur et teinte en lecture ; signaler(), borner(y), presser(y), tirer(y), lacher().
// Erreurs : aucune ; sans vue, ou quand le contenu tient dans la vue, la barre reste cachée et ne prend aucun clic, y
//          compris quand le contenu raccourcit pendant qu'elle est affichée. Avant que Theme soit prêt, les cotes
//          valent 0.
// Dépendances : Theme (defilement, motion.delays, color, controls, elevation, stateColors), Ressort, ColorSpring.
// Mouvement réduit : porté par les ressorts ; l'apparition et le fondu de la piste suivent le fondu réduit, et
// l'épaisseur, ressort de déplacement, se pose d'un coup.
Item {
    id: barre

    property Flickable vue: null
    property bool saisie: false
    property real zone: Theme.defilement?.zone ?? 0
    property var poser: y => { vue.contentY = y }
    property var aller: y => { vue.contentY = y }
    property bool forcee: false

    readonly property real course: vue ? Math.max(0, vue.contentHeight - vue.height) : 0
    readonly property bool utile: course > 0.5
    readonly property bool visee: saisie && (forcee || souris.containsMouse || souris.pressed)
    readonly property bool active: _active

    readonly property alias pouce: pouce
    readonly property alias piste: piste
    readonly property alias souris: souris
    readonly property alias apparition: apparition
    readonly property alias epaisseur: epaisseur
    readonly property alias teinte: teinte

    readonly property real _fine: Theme.defilement?.fine ?? 0
    readonly property real _r: Theme.defilement?.retrait ?? 0
    // Longueur parcourue par la pilule dans sa piste, retraits ôtés aux deux bouts (H − 4r), et position de la vue
    // dans sa course, de 0 en haut à 1 en bas.
    readonly property real _jeu: height - 4 * _r
    readonly property real _f: utile ? Math.max(0, Math.min(1, (vue.contentY - vue.originY) / course)) : 0
    property bool _active: false
    // Écart entre le pointeur et le haut de la pilule saisie ; -1 quand aucune pilule n'est tenue.
    property real _prise: -1

    width: saisie ? zone : _fine + 4 * _r

    // signaler — montre la barre comme après un défilement et relance son extinction.
    // Entrées : aucune. Sortie : aucune ; active devient vrai jusqu'à l'échéance du délai. Erreurs : aucune ; sans
    // course, la barre s'éteint au lieu de s'allumer. Dépendances : extinction, utile.
    function signaler() {
        _active = utile
        if (utile) extinction.restart()
        else extinction.stop()
    }

    // borner — ramène une valeur de contentY dans la course de la vue.
    // Entrée : y, valeur de contentY visée. Sortie : y borné entre originY et originY + course. Erreurs : aucune.
    // Dépendances : vue, course.
    function borner(y) {
        const origine = vue?.originY ?? 0
        return Math.max(origine, Math.min(origine + course, y))
    }

    // presser — début d'un geste : sur la pilule, la saisit ; dans la piste, avance ou recule d'une hauteur de vue.
    // Entrée : y, ordonnée du pointeur dans l'élément. Sortie : aucune ; la prise est retenue, ou aller() reçoit la
    // position bornée, vers le haut au-dessus de la pilule et vers le bas au-dessous. Erreurs : aucune.
    // Dépendances : pouce, vue, borner, aller.
    function presser(y) {
        if (y >= pouce.y && y <= pouce.y + pouce.height) _prise = y - pouce.y
        else {
            _prise = -1
            aller(borner(vue.contentY + (y < pouce.y ? -1 : 1) * vue.height))
        }
    }

    // tirer — suit le pointeur qui tient la pilule et pose la vue à la position correspondante.
    // Entrée : y, ordonnée du pointeur dans l'élément. Sortie : aucune ; poser() reçoit la position bornée. Erreurs :
    // aucune ; sans pilule tenue, ou sans jeu pour la pilule, ne fait rien. Dépendances : pouce, borner, poser.
    function tirer(y) {
        const jeu = _jeu - pouce.height
        if (_prise >= 0 && jeu > 0) poser(borner(vue.originY + (y - _prise - 2 * _r) / jeu * course))
    }

    // lacher — fin d'un geste : la pilule n'est plus tenue. Entrées : aucune. Sortie : aucune. Erreurs : aucune.
    // Dépendances : aucune.
    function lacher() { _prise = -1 }

    onUtileChanged: signaler()

    Connections {
        target: barre.vue
        function onContentYChanged() { barre.signaler() }
    }
    Timer { id: extinction; interval: Theme.motion?.delays?.defilement ?? 0; onTriggered: barre._active = false }

    Ressort { id: apparition; transition: "reveal"; nature: "fondu"; cible: barre.utile && (barre.active || barre.visee) ? 1 : 0 }
    Ressort { id: epaisseur; transition: "state"; cible: (barre.visee ? Theme.defilement?.large : barre._fine) ?? 0 }
    Ressort { id: fondPiste; transition: "state"; nature: "fondu"; cible: barre.visee ? 1 : 0 }
    ColorSpring { id: teinte; target: (barre.visee ? Theme.color?.textSecondary : Theme.color?.textTertiary) ?? "transparent" }

    // Piste : la piste éteinte des contrôles le jour et le fond enfoncé des champs la nuit, comme sous une jauge. Elle
    // ne paraît que sous le pointeur, donc jamais pour un témoin.
    Rectangle {
        id: piste
        width: epaisseur.value + 2 * barre._r
        height: barre.height - 2 * barre._r
        x: barre.width - barre._r - width
        y: barre._r
        radius: width / 2
        opacity: apparition.value * fondPiste.value
        visible: opacity > 0
        color: (Theme.controls?.offTrack ? Theme.stateColors("controlOff", "none", "rest")?.fill
            : Theme.elevation?.field?.fill) ?? "transparent"
    }

    // Pilule : sa longueur rend la part visible du contenu, jamais moins que la longueur minimale.
    Rectangle {
        id: pouce
        width: epaisseur.value
        height: Math.max(Theme.defilement?.minimum ?? 0,
            (barre.utile ? barre.vue.height / barre.vue.contentHeight : 1) * barre._jeu)
        x: barre.width - 2 * barre._r - width
        y: 2 * barre._r + barre._f * (barre._jeu - height)
        radius: width / 2
        opacity: apparition.value
        visible: opacity > 0
        color: teinte.value
    }

    // Zone du pointeur de la barre complète : survol, saisie de la pilule et clic dans la piste. Sans gestionnaire de
    // molette, elle laisse la molette à la vue dessous ; un geste annulé (barre devenue inutile) lâche la pilule.
    MouseArea {
        id: souris
        anchors.fill: parent
        enabled: barre.saisie && barre.utile
        hoverEnabled: true
        preventStealing: true
        onPressed: e => barre.presser(e.y)
        onPositionChanged: e => barre.tirer(e.y)
        onReleased: barre.lacher()
        onCanceled: barre.lacher()
    }
}
