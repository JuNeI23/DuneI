import QtQuick
import "../Theme"

// FormePointeur — dessin du halo qui localise le pointeur (L2-36) : des ondes à l'accent autour de sa pointe.
// Rôle : la partie de CalquePointeur qui se charge sans fenêtre de calque. Elle remplit l'écran et, à chaque salve qui
// vise cet écran, fait partir autour du point (px, py) les ondes de la table [pointeur] des jetons : l'onde i part
// i × decalage ms après la première et s'élargit de rayon_depart à rayon_fin au ressort « spectacle », son opacité
// allant de opacite à zéro avec sa progression. Chaque onde est un anneau à l'accent (color.accent) d'épaisseur
// epaisseur, posé sur un liseré material.shade qui le déborde d'un pixel de chaque côté, pour rester lisible sur un
// fond clair comme sur un fond sombre ; anneau et liseré s'éteignent ensemble, comme un seul objet.
// Une nouvelle salve pendant les ondes les fait toutes repartir de la nouvelle position, sans empiler deux jeux
// d'ondes ; une salve sur un autre écran (cible faux) éteint aussitôt celles-ci.
// Mouvement réduit (Theme.mouvementReduit, D115) : un seul anneau, fixe, au rayon rayon_reduit, paraît au fondu
// « reduced », reste visible le temps de l'entrée du ressort « spectacle » (settle_ms), puis s'efface au même fondu.
// Le mode est lu au départ de chaque salve et tenu jusqu'à sa fin, comme une surface tient le sien (D354) ; un ressort
// de déplacement se pose toutefois aussitôt sur sa cible quand la préférence devient réduite (bible, ch. 6) : les ondes
// d'une salve normale prennent alors leur rayon final et finissent leur fondu au ressort réduit, sans changer de
// nombre.
// Le nombre d'anneaux est constant (le Repeater ne recrée rien en vol) ; au repos, aucune animation ne tourne et
// aucun anneau n'est dessiné.
// Entrées : cible, vrai si la salve courante vise l'écran de cette forme ; salve, compteur des salves (chaque
// changement en lance une) ; px, py, la pointe du pointeur en points logiques de l'écran.
// Sorties : actif, vrai tant qu'une onde est visible ou en attente de départ ; releve(), l'état dessiné, pour les
// essais.
// Erreurs : aucune ; sans jetons chargés, aucun anneau n'existe et les couleurs sont transparentes.
// Dépendances : Theme (pointeur, color.accent, material.shade, motion.transitions.spectacle, mouvementReduit),
// Ressort.
Item {
    id: forme

    required property bool cible
    required property int salve
    required property real px
    required property real py

    // Cotes et rythme des ondes, lus des jetons [pointeur].
    readonly property int nombre: Theme.pointeur?.ondes ?? 0
    readonly property real rayonDepart: Theme.pointeur?.rayonDepart ?? 0
    readonly property real rayonFin: Theme.pointeur?.rayonFin ?? 0
    readonly property real rayonReduit: Theme.pointeur?.rayonReduit ?? 0
    readonly property real epaisseur: Theme.pointeur?.epaisseur ?? 0
    readonly property real opacite: Theme.pointeur?.opacite ?? 0
    // Mode de mouvement de la salve en cours, lu à son départ (vrai pour le mouvement réduit).
    property bool reduit: false
    // Nombre d'ondes de la salve en cours déjà parties.
    property int lancees: 0

    readonly property bool actif: minuterie.running || tenue.running || fondu.moving || fondu.value > 0
                                  || Array.from({ length: vagues.count }, (_, i) => vagues.itemAt(i)).some(v => v?.enVol)

    anchors.fill: parent

    onSalveChanged: cible ? lancer() : eteindre(false)
    onCibleChanged: if (!cible) eteindre(false)

    // lancer — fait partir une salve depuis (px, py), dans le mode de mouvement du moment.
    // Entrées : aucune. Sortie : aucune ; reduit retient le mode de la salve. En mouvement normal, les ondes en vol
    // s'éteignent et la première repart aussitôt, les suivantes à chaque battement de la minuterie ; en mouvement
    // réduit, l'anneau unique rejoint son opacité depuis la valeur courante, sans repasser par zéro, et sa tenue
    // repart. Erreurs : aucune. Dépendances : eteindre, partir, minuterie, tenue, fondu, Theme.mouvementReduit.
    function lancer(): void {
        reduit = Theme.mouvementReduit
        eteindre(reduit)
        if (reduit) {
            fondu.cible = opacite
            // Déjà à son opacité, l'anneau tient de nouveau ; sinon la tenue partira quand le fondu sera arrivé.
            fondu.moving ? tenue.stop() : tenue.restart()
            return
        }
        lancees = 0
        minuterie.restart()
        partir()
    }

    // partir — fait partir l'onde suivante de la salve, et arrête la minuterie après la dernière.
    // Entrées : aucune. Sortie : aucune ; lancees augmente de un. Erreurs : aucune. Dépendances : vagues, minuterie.
    function partir(): void {
        vagues.itemAt(lancees)?.partir()
        if (++lancees >= vagues.count) minuterie.stop()
    }

    // eteindre — éteint aussitôt les ondes, et l'anneau du mouvement réduit sauf demande contraire.
    // Entrée : garderFondu, vrai pour laisser l'anneau du mouvement réduit où il en est (relance en mouvement réduit).
    // Sortie : aucune ; plus rien n'est visible ni ne tourne, l'anneau réduit excepté s'il est gardé.
    // Erreurs : aucune. Dépendances : vagues, minuterie, tenue, fondu.
    function eteindre(garderFondu: bool): void {
        minuterie.stop()
        for (let i = 0; i < vagues.count; i++) vagues.itemAt(i).eteindre()
        if (garderFondu) return
        tenue.stop()
        fondu.cible = 0
        fondu.poser()
    }

    // releve — état dessiné, pour les essais.
    // Entrées : aucune. Sortie : {px, py, actif, anneaux: [{rayon, opacite}]}, un élément par anneau de la salve
    // (un seul en mouvement réduit). Erreurs : aucune. Dépendances : vagues.
    function releve(): var {
        const n = reduit ? Math.min(1, vagues.count) : vagues.count
        const anneaux = Array.from({ length: n }, (_, i) => ({ rayon: vagues.itemAt(i).rayon, opacite: vagues.itemAt(i).opacity }))
        return { px, py, actif, anneaux }
    }

    // Départ des ondes suivantes, une par battement.
    Timer {
        id: minuterie
        interval: Theme.pointeur?.decalage ?? 0
        repeat: true
        onTriggered: forme.partir()
    }

    // Tenue de l'anneau du mouvement réduit à son opacité, le temps de l'entrée du ressort « spectacle ».
    Timer {
        id: tenue
        interval: Theme.motion?.transitions?.spectacle?.in?.settle_ms ?? 0
        onTriggered: fondu.cible = 0
    }

    // Opacité de l'anneau du mouvement réduit : un fondu, que la préférence réduite ne pose pas d'un coup.
    Ressort {
        id: fondu
        transition: "spectacle"
        nature: "fondu"
        cible: 0
        onMovingChanged: if (!moving && cible > 0) tenue.restart()
    }

    Repeater {
        id: vagues
        model: forme.nombre

        // Une onde : un carré de taille fixe centré sur la pointe, qui porte le liseré et l'anneau. Sa taille ne change
        // pas pendant l'onde, pour que la couche qui fond anneau et liseré en un seul objet ne soit pas réallouée à
        // chaque image ; elle n'existe que pendant que l'onde est visible.
        Item {
            id: vague

            required property int index
            readonly property bool enVol: course.moving || eclat.moving
            readonly property real rayon: forme.reduit ? forme.rayonReduit
                                                       : forme.rayonDepart + course.value * (forme.rayonFin - forme.rayonDepart)

            // partir — relance l'onde depuis son rayon de départ, à son opacité pleine. Entrées : aucune.
            // Sortie : aucune. Erreurs : aucune. Dépendances : course, eclat (Ressort.reprendre).
            function partir(): void { course.reprendre(0, 0); eclat.reprendre(0, 0) }

            // eteindre — pose l'onde à sa fin, éteinte. Entrées : aucune. Sortie : aucune. Erreurs : aucune.
            // Dépendances : course, eclat (Ressort.poser).
            function eteindre(): void { course.poser(); eclat.poser() }

            width: 2 * (Math.max(forme.rayonFin, forme.rayonReduit) + forme.epaisseur / 2 + 2)
            height: width
            x: forme.px - width / 2
            y: forme.py - height / 2
            opacity: forme.reduit ? (index === 0 ? Math.max(0, fondu.value) : 0)
                                  : Math.max(0, forme.opacite * (1 - eclat.value))
            visible: opacity > 0
            layer.enabled: visible

            // Progression de l'onde, de 0 au départ à 1 à son extinction ; au repos, posée à 1, donc éteinte. La course
            // porte le rayon, l'éclat l'opacité : partis ensemble au même ressort, ils restent égaux à chaque image. Si le
            // mouvement réduit s'allume pendant l'onde, la course se pose à son rayon final et l'éclat finit son fondu
            // au ressort réduit, comme tout fondu de la coque, au lieu de couper l'onde d'un coup.
            Ressort { id: course; transition: "spectacle"; cible: 1; seuil: 0.002 }
            Ressort { id: eclat; transition: "spectacle"; nature: "fondu"; cible: 1; seuil: 0.002 }

            // Liseré : déborde l'anneau d'un pixel de chaque côté.
            Rectangle {
                anchors.centerIn: parent
                width: 2 * (vague.rayon + forme.epaisseur / 2 + 1)
                height: width
                radius: width / 2
                antialiasing: true
                color: "transparent"
                border.width: forme.epaisseur + 2
                border.color: Theme.material?.shade ?? "transparent"
            }

            // Anneau à l'accent, centré sur le rayon de l'onde.
            Rectangle {
                anchors.centerIn: parent
                width: 2 * (vague.rayon + forme.epaisseur / 2)
                height: width
                radius: width / 2
                antialiasing: true
                color: "transparent"
                border.width: forme.epaisseur
                border.color: Theme.color?.accent ?? "transparent"
            }
        }
    }
}
