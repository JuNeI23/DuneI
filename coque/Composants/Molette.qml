import QtQuick
import "../Theme"

// Molette — défilement lissé d'une vue à la molette, commun aux vues de la coque qui ne glissent pas au pointeur.
// Rôle : à déclarer dans le Flickable ou la ListView qu'il fait défiler, rendue non interactive (interactive: false),
// pour que la molette y passe par lui seul et que la vue ne se tire pas à la souris. À la souris, chaque cran déplace
// une cible cumulée de motion.wheel.step pixels, rejointe par une animation de motion.wheel.duration millisecondes,
// suivant la courbe motion.wheel.easing, relancée à chaque cran : des crans rapides s'additionnent. Au pavé tactile
// (événement portant un déplacement en pixels), la vue suit le doigt au pixel, sans animation. En mouvement réduit
// (Theme.mouvementReduit), la vue se pose sur sa cible sans animation. La cible reste bornée à la course de la vue,
// origine comprise (une ListView peut avoir un originY non nul) ; quand le contenu raccourcit, une animation en cours
// est ramenée à la nouvelle fin, et une vue au repos y est posée. Déclaré après les enfants de la vue, il ne prend que
// la molette qu'aucun d'eux n'a consommée (une liste, un compteur).
// Entrées : vue, le Flickable ou la ListView à faire défiler (requis).
// Sorties : cible, la position visée par la dernière demande ; anime, vrai tant que l'animation court ; arrivee, la
// position où la vue s'arrêtera (cible pendant l'animation, la position présente sinon) ; course, la plus grande
// distance de défilement, jamais négative. Fonctions : borner, poser, aller, cran, contenir.
// Erreurs : aucune ; avant le chargement du mouvement (Theme.motion absent), un cran ne déplace rien.
// Dépendances : QtQuick (WheelHandler, NumberAnimation, Flickable), Theme (motion.wheel, mouvementReduit).
WheelHandler {
    id: molette

    required property Flickable vue
    property real cible: 0
    readonly property bool anime: _elan.running
    readonly property real arrivee: anime ? cible : (vue?.contentY ?? 0)
    readonly property real course: vue ? Math.max(0, vue.contentHeight - vue.height) : 0
    // Courbes que la molette sait suivre, sous le nom que leur donne motion.toml (wheel.easing).
    readonly property var courbes: ({ OutCubic: Easing.OutCubic })

    readonly property NumberAnimation _elan: NumberAnimation {
        target: molette.vue
        property: "contentY"
        duration: Theme.motion?.wheel?.duration ?? 0
        easing.type: molette.courbes[Theme.motion?.wheel?.easing] ?? Easing.OutCubic
    }

    acceptedDevices: PointerDevice.Mouse | PointerDevice.TouchPad
    onWheel: event => cran(event.angleDelta.y, event.pixelDelta.y)
    onCourseChanged: {
        if (anime) { if (borner(cible) !== cible) aller(borner(cible)) }
        else if (vue && borner(vue.contentY) !== vue.contentY) poser(borner(vue.contentY))
    }

    // borner — ramène une position dans la course de la vue. Entrée : y, valeur de contentY. Sortie : y borné entre
    // originY et originY + course. Erreurs : aucune. Dépendances : vue, course.
    function borner(y) {
        const origine = vue?.originY ?? 0
        return Math.max(origine, Math.min(origine + course, y))
    }

    // poser — place la vue d'un coup, toute animation arrêtée. Entrée : y, position déjà bornée. Sortie : aucune.
    // Erreurs : aucune. Dépendances : _elan, vue.
    function poser(y) {
        _elan.stop()
        cible = y
        vue.contentY = y
    }

    // aller — conduit la vue à une position par l'animation de la molette, ou d'un coup en mouvement réduit.
    // Entrée : y, position déjà bornée. Sortie : aucune. Erreurs : aucune. Dépendances : _elan, poser,
    // Theme.mouvementReduit.
    function aller(y) {
        if (Theme.mouvementReduit) return poser(y)
        cible = y
        _elan.to = y
        _elan.restart()
    }

    // cran — applique un événement de molette. Entrées : angle, rotation verticale en huitièmes de degré (120 pour un
    // cran de souris, positif vers le haut) ; pixels, déplacement vertical d'un pavé tactile, 0 pour une souris.
    // Sortie : aucune ; déplace cible et la vue. Erreurs : aucune. Dépendances : poser, aller, borner, arrivee,
    // Theme.motion.wheel.
    function cran(angle, pixels) {
        if (pixels !== 0) return poser(borner(vue.contentY - pixels))
        aller(borner(arrivee - angle / 120 * (Theme.motion?.wheel?.step ?? 0)))
    }

    // contenir — fait défiler la vue, par l'animation de la molette, juste assez pour qu'une bande du contenu y soit
    // entière, à une marge du bord (son haut seul si elle est plus haute que la vue). Entrées : haut et bas de la bande,
    // dans le repère de contentY ; marge, 0 par défaut. Sortie : aucune. Erreurs : aucune ; une bande déjà entière ne
    // déplace rien. Dépendances : arrivee, aller, borner, vue.
    function contenir(haut, bas, marge = 0) {
        if (haut < arrivee) aller(borner(haut - marge))
        else if (bas > arrivee + vue.height) aller(borner(bas - haut > vue.height ? haut - marge : bas - vue.height + marge))
    }
}
