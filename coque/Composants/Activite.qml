import QtQuick
import "../Theme"
import "etats.js" as Etats

// Activite — indicateur d'activité indéterminée de la coque : il dit « ça travaille » dans l'interface.
// Rôle : se pose là où un travail sans durée connue est en cours (une recherche de réseaux dans un popover, un
// chargement dans un panneau), à côté de ce qu'il concerne. Il ne remplace pas le curseur de la souris : le curseur
// d'attente reste l'affaire du système et des applications, l'indicateur ne parle que de sa zone. Une progression
// mesurable prend la Progression. Trois grains en ligne grossissent et s'éclairent tour à tour, en vague continue de
// gauche à droite (conception, § 7.10) : le cycle d'un grain, d'une période, enchaîne une montée, une descente et un
// repos d'un tiers chacun, décalé d'un tiers sur son voisin. Chaque étape est un Pas, un ScaleAnimator et un
// OpacityAnimator sur le fil de rendu, image par image, sans pas discrets, selon la courbe spinner.easing du mouvement
// (InOutSine), que douceur() reproduit pour les poses. La vague suit une horloge commune (l'heure, modulo la période) :
// un indicateur qui paraît, reparaît ou vient d'être créé la prend où elle en est, par un raccord qui mène chaque grain
// de sa pose du moment à la fin de l'étape en cours, puis la boucle enchaîne les étapes entières. Repartie de zéro à
// chaque affichage, elle n'éclairait jamais le grain central d'un indicateur montré brièvement ou recréé souvent, car
// ce grain ne monte qu'au deuxième tiers du cycle. La couleur est l'accent du rôle de son conteneur (sélection active),
// ou activeMuted sous le modificateur inactive hérité (§ 7.5) ; les grains y arrivent par un ColorSpring, au ressort
// des états, si bien que le passage d'un accent à l'autre s'anime. Sobriété (D80) : les animations ne tournent que si
// l'indicateur est visible, ancêtre masqué compris, et en marche ; arrêté, il reprend aussitôt la pose de sa phase.
// Seul le ressort de couleur des grains peut encore tourner, indicateur caché compris, quand l'accent change (thème,
// modificateur inactive) : quelques images, un coût négligeable. Mouvement réduit (Theme.mouvementReduit) : la taille
// des grains ne varie plus (échelle constante, à 1, car grossir est un mouvement) ; seule l'opacité garde sa vague,
// avec la même période.
// Entrées : running, vrai par défaut ; phase, fraction du cycle que montre la pose arrêtée (0 par défaut ; la
//           planche fige ainsi l'indicateur à mi-cycle), sans effet en marche, où la vague suit l'horloge
//           commune ; visible.
// Sorties : anime, vrai si les animations doivent tourner, et marche, qui le suit un tour de boucle plus tard et les
//           mène ; depart, phase de l'horloge commune relevée à la mise en marche ; accent, la couleur des grains ;
//           repeteur, qui porte les trois grains (leur animation et sa boucle), lu par les essais.
// Erreurs : aucune ; détruit en marche, l'indicateur ne lit pas d'objet nul (les liaisons et gestionnaires se gardent
//           d'un indicateur ou d'un grain déjà libéré) ; avant le chargement des tokens et du mouvement, les cotes
//           sont nulles, les couleurs transparentes et rien ne s'anime. Réduit, la période et les opacités sont
//           celles du mouvement normal.
// Dépendances : Theme (icons.sizes, stateColors, motion.periods, motion.spinner), ColorSpring (couleur des grains),
//               etats.js (herite) ; le rôle (dnRole) et le modificateur (dnInactive) viennent de la Surface englobante.
// Cotes : grains du tiers de icons.sizes.default, espacés d'un demi-grain, sur la hauteur icons.sizes.default. Au
//         repos, un grain tombe à l'échelle spinner.rest_scale (0,6) et à l'opacité spinner.rest_opacity (0,35) du
//         mouvement ; il vaut 1 et 1 au sommet. Le tiers et le demi-grain restent ici : ce sont des proportions du
//         dessin, alors que les valeurs de mouvement viennent de motion.toml (D82).
Item {
    id: activite

    property bool running: true
    property real phase: 0
    readonly property bool anime: visible && running && periode > 0
    // marche suit anime un tour de boucle plus tard : au chargement du mouvement, la période change en même temps
    // qu'anime, et un Animator qui partirait avant que sa durée ait suivi la période lirait une durée nulle.
    property bool marche: false
    // depart est relevé quand anime devient vrai, donc un tour de boucle avant le départ des Animators, qui figent
    // leurs bornes en partant ; palier est le rang de l'étape entière qui suit, où le raccord s'achève.
    property real depart: 0
    readonly property int palier: Math.floor(3 * depart) + 1
    readonly property real periode: Theme.motion?.periods?.spinner ?? 0
    readonly property real diametre: (Theme.icons?.sizes.default ?? 0) / 3
    readonly property real bas: Theme.motion?.spinner?.rest_scale ?? 0
    readonly property real creux: Theme.motion?.spinner?.rest_opacity ?? 0
    // Courbes que l'indicateur sait suivre, sous le nom que leur donne motion.toml (spinner.easing) : le type Easing
    // des Animators, et sa formule f, qui reproduit les poses. dunei_motion/checks.py n'accepte que ces noms.
    readonly property var courbes: ({
        Linear: { type: Easing.Linear, f: t => t },
        InOutSine: { type: Easing.InOutSine, f: t => (1 - Math.cos(Math.PI * t)) / 2 },
        InOutQuad: { type: Easing.InOutQuad, f: t => t < 0.5 ? 2 * t * t : 1 - 2 * (1 - t) * (1 - t) }
    })
    // Mouvement réduit : les grains gardent leur taille et ne varient plus qu'en opacité.
    readonly property bool reduit: Theme.mouvementReduit
    readonly property var courbe: courbes[Theme.motion?.spinner?.easing] ?? courbes.Linear
    readonly property string role: Etats.herite(activite, "dnRole", "surfaceWindow")
    readonly property bool inactif: Etats.herite(activite, "dnInactive", false)
    readonly property color accent: Theme.stateColors(role, inactif ? "activeMuted" : "active", "rest")?.fill
                                    ?? "transparent"
    readonly property alias repeteur: repeteur

    // Couleur des grains : elle rejoint l'accent au ressort des états. La cible est l'accent, jamais un autre ressort.
    ColorSpring { id: fondu; target: activite.accent }

    // douceur — avancée adoucie d'une étape, selon la courbe des Animators.
    // Entrée : t, fraction de l'étape écoulée, de 0 à 1. Sortie : fraction du chemin parcouru, de 0 à 1.
    // Erreurs : aucune. Dépendances : courbe.
    function douceur(t: real): real {
        return courbe.f(t)
    }

    // vague — hauteur d'un grain dans sa vague : 0 au repos, 1 au sommet. Son cycle enchaîne une montée, une
    // descente et un repos d'un tiers chacun, décalé d'un tiers par rang.
    // Entrées : rang, 0 à 2 de gauche à droite ; p, phase dans le cycle. Sortie : fraction de 0 à 1.
    // Erreurs : aucune. Dépendances : douceur.
    function vague(rang: int, p: real): real {
        const e = Math.floor(3 * p), s = ((e - rang) % 3 + 3) % 3, de = [0, 1, 0][s]
        return de + ([1, 0, 0][s] - de) * douceur(3 * p - e)
    }

    Binding on marche { value: activite.anime; delayed: true }
    onAnimeChanged: if (anime) depart = Date.now() % periode / periode

    implicitWidth: 4 * diametre
    implicitHeight: 3 * diametre

    // Pas — une étape du cycle d'un grain : son échelle et son opacité vont ensemble d'une pose à l'autre.
    // Entrées : cible, le grain ; de et a, poses [échelle, opacité] de départ et d'arrivée ; duree, en ms.
    // Sortie : l'animation de l'étape, sur le fil de rendu. Erreurs : aucune. Dépendances : aucune.
    component Pas: ParallelAnimation {
        id: pas
        required property Item cible
        required property var de
        required property var a
        required property real duree
        ScaleAnimator {
            target: pas.cible; from: pas.de[0]; to: pas.a[0]; duration: pas.duree; easing.type: activite.courbe.type
        }
        OpacityAnimator {
            target: pas.cible; from: pas.de[1]; to: pas.a[1]; duration: pas.duree; easing.type: activite.courbe.type
        }
    }

    Row {
        anchors.centerIn: parent
        spacing: activite.diametre / 2

        Repeater {
            id: repeteur
            model: 3

            Rectangle {
                id: grain

                required property int index
                readonly property alias animation: cycle
                readonly property alias boucle: boucle
                readonly property real tiers: activite.periode / 3
                // Pose tenue hors des Animators : celle de la phase à l'arrêt, celle du départ de la vague dès
                // qu'elle doit tourner, pour que les images rendues avant le départ des Animators ne montrent pas
                // une autre pose que celle d'où part le raccord.
                readonly property var repos: activite ? pose(activite.anime ? activite.depart : activite.phase) : [1, 0]

                // pose — échelle et opacité du grain à une phase de son cycle.
                // Entrée : p, phase. Sortie : [échelle, opacité] ; la pose neutre [1, 0] si l'indicateur est déjà
                // détruit. Erreurs : aucune. Dépendances : activite (vague, bas, creux, reduit).
                function pose(p: real): var {
                    if (!activite) return [1, 0]
                    const v = activite.vague(index, p)
                    return [activite.reduit ? 1 : activite.bas + (1 - activite.bas) * v, activite.creux + (1 - activite.creux) * v]
                }

                // palier — pose du grain au début d'une étape entière, comptée depuis celle où le raccord s'achève.
                // Entrée : n, nombre d'étapes après le raccord. Sortie : [échelle, opacité]. Erreurs : aucune.
                // Dépendances : pose, activite.palier.
                function palier(n: int): var {
                    return pose((activite.palier + n) % 3 / 3)
                }

                width: activite.diametre
                height: width
                radius: width / 2
                color: fondu.value
                scale: repos[0]
                opacity: repos[1]

                // Arrêté, le grain reprend la pose de sa phase : la liaison est rétablie après la recopie des
                // Animators.
                SequentialAnimation {
                    id: cycle
                    running: activite.marche
                    // onRunningChanged — rend au grain la pose de sa phase quand l'animation s'arrête.
                    // Entrées : aucune. Sortie : aucune. Erreurs : aucune ; un grain déjà détruit n'est pas touché.
                    // Dépendances : grain (repos).
                    onRunningChanged: if (!running && grain) {
                        grain.scale = Qt.binding(() => grain.repos[0])
                        grain.opacity = Qt.binding(() => grain.repos[1])
                    }
                    // Raccord : de la pose du moment à la fin de l'étape en cours, sur le temps qu'il lui reste.
                    Pas {
                        cible: grain; de: grain.pose(activite.depart); a: grain.palier(0)
                        duree: (activite.palier - 3 * activite.depart) * grain.tiers
                    }
                    SequentialAnimation {
                        id: boucle
                        loops: Animation.Infinite
                        Pas { cible: grain; de: grain.palier(0); a: grain.palier(1); duree: grain.tiers }
                        Pas { cible: grain; de: grain.palier(1); a: grain.palier(2); duree: grain.tiers }
                        Pas { cible: grain; de: grain.palier(2); a: grain.palier(3); duree: grain.tiers }
                    }
                }
            }
        }
    }
}
