import QtQuick
import "physics.js" as Physics

// ColorSpring — couleur affichée qui rejoint une couleur générée par le ressort d'état.
// Rôle : à chaque nouvelle cible, y compris celle d'un changement de thème, part de la couleur affichée (une interruption en vol ne
// saute pas) et avance une progression 0 → 1 selon le ressort employé ; la couleur affichée est
// l'interpolation sRGB en couleurs prémultipliées (voir mix) entre l'origine et la cible. Aucune couleur n'est calculée
// ici : origine et cible viennent toujours de Theme.
// Entrées : target couleur visée ; params ressort {mass, stiffness, dampening}, par défaut celui des
//           changements d'état (transitions.state.in de motion.json), employé aussi pour le retour au repos
//           (conception, § 7.8).
// Sorties : value couleur affichée ; moving vrai tant que le ressort avance.
// Erreurs : aucune ; avant que Theme soit prêt (premier chargement), pendant la création du composant ou sans
//           ressort, value prend target sans animation. Un changement de thème est une cible comme une autre : toutes les couleurs glissent
//           ensemble avec le ressort des états (D83 révisée, L2-26). Une relecture qui ne change pas la cible
//           laisse un ressort en vol continuer sa course.
// Dépendances : Theme (singleton du module : ready, motion), physics.js (integrate, atRest).
// Le ressort n'est pas figé au changement de cible : chaque image de l'animation lit params.
Item {
    id: spring
    visible: false

    property color target
    property var params: Theme.motion?.transitions.state.in
    property color value
    readonly property bool moving: anim.running
    property color origin
    property var st: ({ x: 1, v: 0, acc: 0 })
    // À l'achèvement du composant, un ressort lancé pendant la création (liaisons encore en cours d'évaluation) est
    // arrêté et la couleur posée sur sa cible : elle ne part pas d'une couleur vide.
    Component.onCompleted: { anim.stop(); value = target }

    onTargetChanged: {
        if (!Theme.ready || !params) {
            anim.stop()
            value = target
            return
        }
        origin = value
        st = { x: 0, v: 0, acc: 0 }
        anim.restart()
    }

    // mix — interpolation linéaire entre deux couleurs, en couleurs prémultipliées : chaque canal est d'abord
    // multiplié par son opacité, comme la composition le fait, puis interpolé, et le résultat est redivisé par
    // l'opacité interpolée. Ainsi, un fondu ne passe jamais par une couleur plus sombre que ses deux bouts : depuis
    // transparent, la couleur ne glisse plus du noir, et une piste translucide qui rejoint l'accent passe droit de
    // l'une à l'autre (L2-97). Entre deux couleurs opaques, le résultat est celui d'une interpolation directe.
    // Entrées : a couleur d'origine, b couleur cible, p progression (0 → a, 1 → b ; un ressort peut en sortir).
    // Sortie : couleur interpolée, opacité bornée à [0, 1] ; transparente si cette opacité est nulle.
    // Erreurs : aucune. Dépendances : aucune.
    function mix(a, b, p) {
        const al = Math.max(0, Math.min(1, a.a + (b.a - a.a) * p))
        if (al <= 0)
            return Qt.rgba(0, 0, 0, 0)
        const canal = (x, y) => (x * a.a + (y * b.a - x * a.a) * p) / al
        return Qt.rgba(canal(a.r, b.r), canal(a.g, b.g), canal(a.b, b.b), al)
    }

    FrameAnimation {
        id: anim
        onTriggered: {
            const r = spring.params
            Physics.integrate(spring.st, 1, r.mass, r.stiffness, r.dampening, frameTime)
            const done = Physics.atRest(spring.st, 1)
            spring.value = done ? spring.target : spring.mix(spring.origin, spring.target, spring.st.x)
            if (done) stop()
        }
    }
}
