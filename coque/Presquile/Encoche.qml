import QtQuick
import QtQuick.Effects
import QtQuick.Shapes
import "../Theme"
import "../Composants"
import "encoche.js" as Forme

// Encoche — forme de la presqu'île : l'encoche continue qui descend du bord haut de l'écran (variante D de la
// planche forme.html), peinte dans la matière E3 de la coque.
// Rôle : trace, à partir de quatre dimensions, un bord haut plein sur toute la largeur ; de chaque côté, une cubique
// qui part tangente au bord haut et plonge dans le flanc du corps ; un flanc vertical ; un angle bas continu (une
// cubique tangente au flanc et au bas, plus douce qu'un quart de cercle) ; le bas du corps. Le tracé remplit la
// matière E3 (Materiau rendu en texture : reflet tramé, liserés d'un pixel physique, verre le jour) et la même
// silhouette, floutée, donne l'ombre portée : reflet, liserés et ombre épousent la courbe, évasements compris.
// Le tracé est une liaison : changer largeurCorps ou hauteur le redessine sans autre intervention (étirement par
// ressorts, conception § 5). Rien ne s'anime de soi-même : la texture et le flou ne se recalculent qu'au changement.
// Côté : « haut » (défaut), la forme descend du bord haut et ses évasements sont à gauche et à droite du corps ;
//           « bas » (aide-mémoire des raccourcis, L2-28), miroir vertical du haut : elle monte du bord bas, ses
//           évasements sont à gauche et à droite du corps, ses angles arrondis en haut, et l'ombre déborde vers le
//           haut ;
//           « droite » (panneau des notifications, L2-67), elle sort du bord droit, ses évasements sont au-dessus et
//           au-dessous du corps, et ses angles arrondis à gauche : largeurCorps et hauteur restent la largeur et la
//           hauteur du corps ;
//           « gauche » (historique du presse-papiers, L2-31), miroir horizontal de « droite » : elle sort du bord
//           gauche et ses angles sont arrondis à droite.
// Entrées : cote, « haut », « bas », « droite » ou « gauche » ; largeurCorps, largeur du corps sans les évasements, 0 par défaut ; hauteur, evasement, rayon, lus dans
//           Theme.tokens.presquile par défaut (28, 13 et 10 px logiques) ; verre, vrai pour la forme d'une fenêtre de
//           coque, que le compositeur floute, vrai par défaut comme les autres surfaces de coque.
// Sorties : implicitWidth, largeurCorps + 2 × evasement ; implicitHeight, hauteur (côtés latéraux : largeurCorps, et
//           hauteur + 2 × evasement) ; corps, rectangle du corps sans
//           les évasements, masque de saisie de la surface ; trace, tracé SVG de la forme, lu par les essais ; marge,
//           débord de l'ombre sur les côtés et le bas, ou le haut pour le côté « bas »
//           (portée plus décalage, 0 sans ombre), à réserver dans la fenêtre qui porte la forme.
// Géométrie : sur la planche (132 × 34, évasement 13, rayon 10), l'évasement est la cubique 0 0 → 13 12, de
//           poignées 8 0 et 12 3 : ses ordonnées et abscisses sont des fractions de l'évasement (8, 12 et 3
//           treizièmes, creux de 12 treizièmes). L'angle bas s'étend sur 1,4 × rayon (14), de poignées 9/14 et 10/14
//           de son étendue : ces rapports redonnent exactement le tracé validé (tests/test_presquile.py). L'étendue
//           de l'angle est bornée par la moitié du corps et par la hauteur sous le creux, pour qu'une forme étroite
//           ou basse reste fermée.
// Erreurs : aucune ; avant le chargement des tokens, les dimensions sont nulles et rien n'est peint.
// Dépendances : encoche.js (tracer), QtQuick.Shapes (ShapePath.fillItem, Qt 6.8 et plus), QtQuick.Effects
//               (MultiEffect), Theme (tokens, elevation, material, glass.presquile), Materiau (niveau e3, verre
//               glass.presquile, D137).
Item {
    id: encoche

    property string cote: "haut"
    readonly property bool laterale: cote === "droite" || cote === "gauche"
    property real largeurCorps: 0
    property real hauteur: Theme.tokens?.presquile?.hauteur ?? 0
    property real evasement: Theme.tokens?.presquile?.evasement ?? 0
    property real rayon: Theme.tokens?.presquile?.rayon ?? 0
    property bool verre: true
    readonly property Item corps: corps
    readonly property bool ombree: !!Theme.elevation?.e3?.shadow
    readonly property real marge: ombree
        ? (Theme.material?.shadowBlur ?? 0) + Math.abs(Theme.material?.shadowOffsetY ?? 0) : 0
    readonly property bool basse: cote === "bas"
    readonly property string trace: laterale ? (cote === "gauche" ? Forme.tracerGauche(largeurCorps, hauteur, evasement, rayon)
                                                           : Forme.tracerLateral(largeurCorps, hauteur, evasement, rayon))
                                             : basse ? Forme.tracerBas(largeurCorps, hauteur, evasement, rayon)
                                                     : tracer(largeurCorps, hauteur, evasement, rayon)

    implicitWidth: largeurCorps + (laterale ? 0 : 2 * evasement)
    implicitHeight: hauteur + (laterale ? 2 * evasement : 0)

    // tracer — tracé SVG de l'encoche continue aux dimensions données, relais de encoche.js gardé pour les lecteurs
    // de l'Encoche. Entrées : l, largeur du corps ; h, hauteur ; e, évasement ; r, rayon des angles du bas (px
    // logiques). Sortie : chaîne de chemin SVG depuis le coin haut gauche. Erreurs : aucune ; des dimensions nulles
    // donnent un tracé vide de surface. Dépendances : encoche.js (tracer).
    function tracer(l: real, h: real, e: real, r: real): string { return Forme.tracer(l, h, e, r) }

    Item {
        id: corps
        x: encoche.laterale ? 0 : encoche.evasement
        y: encoche.laterale ? encoche.evasement : 0
        width: encoche.largeurCorps
        height: encoche.hauteur
    }

    // Matière E3 sur tout le rectangle de l'encoche, rendue en texture et jamais montrée telle quelle : la forme
    // s'en remplit. Son opacité de verre n'entre pas dans la texture ; la forme la reprend.
    Materiau {
        id: matiere
        anchors.fill: parent
        niveau: "e3"
        verre: encoche.verre
        cleVerre: "presquile"
        visible: false
        layer.enabled: true
    }

    // Silhouette de l'ombre : la forme pleine, de la teinte d'ombrage, que l'effet floute et décale.
    Shape {
        id: silhouette
        anchors.fill: parent
        visible: false
        layer.enabled: true
        preferredRendererType: Shape.CurveRenderer
        ShapePath {
            strokeWidth: -1
            fillColor: Theme.material?.shade ?? "transparent"
            PathSvg { path: encoche.trace }
        }
    }

    // Ombre portée, des jetons de l'ombre flottante (OmbreElevation). Le flou de MultiEffect ne porte qu'à environ la
    // moitié de blurMax : le doubler redonne, mesuré sur capture, le profil de RectangularShadow à la même portée.
    MultiEffect {
        anchors.fill: parent
        source: silhouette
        visible: encoche.ombree
        blurEnabled: true
        blur: 1
        blurMax: 2 * (Theme.material?.shadowBlur ?? 0)
        autoPaddingEnabled: true
        transform: Translate { y: (encoche.basse ? -1 : 1) * (Theme.material?.shadowOffsetY ?? 0) }
    }

    // La forme visible : le tracé rempli de la texture de la matière, à l'opacité du verre.
    Shape {
        anchors.fill: parent
        opacity: matiere.opacite
        preferredRendererType: Shape.CurveRenderer
        ShapePath {
            strokeWidth: -1
            fillItem: matiere
            PathSvg { path: encoche.trace }
        }
    }
}
