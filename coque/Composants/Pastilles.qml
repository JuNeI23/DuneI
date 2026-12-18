import QtQuick
import QtQuick.Shapes
import QtQuick.Templates as T
import "../Theme"
import "etats.js" as Etats

// Pastilles — les trois pastilles de fenêtre : fermer, détacher ou tuiler, agrandir.
// Rôle : une rangée de trois disques de density.pastille de diamètre, espacés de space.scale[1] (8), aux couleurs
// pastilles.error, pastilles.warning et pastilles.success (conception, § 7.10). Ces couleurs forment un petit jeu de
// tokens propre, identique dans tous les thèmes : comme sur macOS, les pastilles ne suivent pas le moment. Au survol
// du groupe, chaque disque montre son glyphe dessiné (QtQuick.Shapes) : une croix ; sur l'orange, le glyphe selon
// l'état de la fenêtre (orange) : « détacher », un coin de cadre d'où sort une flèche vers le haut à droite, pour une
// tuile, ou « tuiler », un cadre partagé en deux, pour une flottante (L2-42) ; et les deux flèches d'agrandissement
// de macOS (deux triangles pleins pointés vers les coins opposés). Les glyphes sont en
// pastilles.glyph, le surfaceBase de la nuit : le contraste le plus fort sur les trois teintes (4,2:1 sur error, 8,8:1
// sur warning et 8,6:1 sur success à la teinte 55), au-dessus des 3:1 demandés à un élément graphique. Le disque
// survolé s'éclaircit et le disque pressé fonce franchement : il prend la variante de survol (pastilles.errorHover,
// warningHover, successHover) ou la variante pressée (errorPressed…) de sa teinte, précalculées par l'émetteur dans
// l'espace perceptif du thème avec les écarts propres aux pastilles (tokens.toml, section pastilles), plus marqués que
// ceux des états ; le QML ne dérive aucune couleur, et le repos garde la teinte. Chaque disque rejoint sa couleur
// visée en fondu, par un ColorSpring au ressort des états (transitions.state de motion.json) : survol, pression et
// passage d'une fenêtre active à inactive ne posent plus leur teinte d'un coup (Recette 1 de L2-65, D157) ; un
// changement de thème la pose, comme partout. Sous le modificateur inactive hérité,
// comme une fenêtre inactive de macOS, les trois disques passent au neutre color.borderDefault du thème actif et ne
// montrent plus de glyphe ; un disque désactivé (reduireActif ou agrandirActif faux) prend ce même neutre, sans glyphe
// ni réaction. Les pastilles ne sont pas un arrêt de tabulation (focusPolicy Qt.NoFocus) : la fenêtre se ferme, bascule
// et s'agrandit aussi au clavier, par Hyprland. Sous le gestionnaire en tuiles, le rouge ferme la fenêtre, l'orange la
// bascule entre flottante et tuilée et le vert l'agrandit (L2-42) ; ce composant n'émet que des signaux.
// Entrées : reduireActif, agrandirActif, vrais par défaut ; orange, le glyphe de l'orange, « detacher » (défaut) ou
// « tuiler » ; inactif, le modificateur inactive, hérité par défaut
// (dnInactive) ; forcer, réservée à la planche de contrôle : "hover" montre les glyphes et la variante de survol des
// trois disques sans geste, "pressed" leur variante pressée ; vide par défaut, et jamais posée par une surface de la
// coque.
// Sorties : signaux fermer(), reduire() (la bascule flottante/tuilée) et agrandir(), émis au clic du disque
// correspondant ; survol, vrai quand le pointeur est sur le groupe (ou forcé) ; disques, le Repeater des trois disques,
// lu par les essais : chaque disque expose couleur, la couleur visée, peinte, la couleur peinte (en fondu vers
// couleur), trace, son glyphe, et chemin, le tracé SVG de ce glyphe.
// Erreurs : aucune ; avant le chargement des tokens, les cotes sont nulles et les couleurs transparentes.
// Dépendances : QtQuick.Shapes (moteur CurveRenderer), QtQuick.Templates (AbstractButton : clic, pression),
// Theme (density, space, pastilles, color.borderDefault, ColorSpring), etats.js (herite) ; HoverHandler, qui suit le
// survol du groupe, intervalles compris, et celui de chaque disque, quel que soit Qt.styleHints.useHoverEffects.
// Cotes : diamètre density.pastille, écart space.scale[1] ; les glyphes sont décrits dans le carré unité et mis à
// l'échelle du diamètre : leurs points et leur trait (un dixième du diamètre) sont des fractions, non des cotes.
Row {
    id: pastilles

    property bool reduireActif: true
    property bool agrandirActif: true
    property bool inactif: Etats.herite(pastilles, "dnInactive", false)
    property string forcer: ""
    property string orange: "detacher"
    readonly property var glyphesOrange: ({
        detacher: "M .24 .3 L .24 .76 L .7 .76 M .44 .56 L .76 .24 M .5 .24 L .76 .24 L .76 .5",
        tuiler: "M .22 .26 L .78 .26 L .78 .74 L .22 .74 Z M .5 .26 L .5 .74"
    })
    readonly property bool survol: forcer !== "" || zone.hovered
    readonly property alias disques: disques

    signal fermer()
    signal reduire()
    signal agrandir()

    spacing: Theme.space?.scale[1] ?? 0

    HoverHandler { id: zone }

    Repeater {
        id: disques

        // Chaque disque : sa teinte du thème et son glyphe dans le carré unité (chemin SVG ; plein pour les
        // flèches d'agrandissement, tracé sinon). Le modèle est fixe : l'activation, le signal et le glyphe de
        // l'orange (trace nulle, lue dans glyphesOrange) se lisent au rang, pour qu'un changement de reduireActif ou
        // d'orange ne recrée pas les disques.
        model: [
            { teinte: "error", plein: false, trace: "M .3 .3 L .7 .7 M .7 .3 L .3 .7" },
            { teinte: "warning", plein: false, trace: null },
            { teinte: "success", plein: true, trace: "M .25 .25 L .6 .25 L .25 .6 Z M .75 .75 L .4 .75 L .75 .4 Z" }
        ]

        T.AbstractButton {
            id: disque

            required property var modelData
            required property int index
            readonly property color base: Theme.pastilles?.glyph ?? "transparent"
            readonly property bool neutre: !enabled || pastilles.inactif
            readonly property bool enfonce: pressed || pastilles.forcer === "pressed"
            readonly property bool survole: survolDisque.hovered || pastilles.forcer === "hover"
            readonly property color couleur: (neutre ? Theme.color?.borderDefault
                : Theme.pastilles?.[modelData.teinte + (enfonce ? "Pressed" : survole ? "Hover" : "")]) ?? "transparent"
            readonly property color peinte: fondu.value
            readonly property alias trace: trace
            readonly property string chemin: modelData.trace ?? pastilles.glyphesOrange[pastilles.orange] ?? ""

            focusPolicy: Qt.NoFocus
            enabled: [true, pastilles.reduireActif, pastilles.agrandirActif][index]
            implicitWidth: Theme.density?.pastille ?? 0
            implicitHeight: implicitWidth
            onClicked: [pastilles.fermer, pastilles.reduire, pastilles.agrandir][index]()

            HoverHandler { id: survolDisque }
            ColorSpring { id: fondu; target: disque.couleur }

            background: Rectangle {
                radius: width / 2
                color: disque.peinte
            }

            // Le glyphe, décrit dans le carré unité puis mis à l'échelle du diamètre depuis son coin haut gauche.
            contentItem: Item {
                Shape {
                    id: trace

                    readonly property color couleur: disque.base

                    width: 1
                    height: 1
                    scale: disque.width
                    transformOrigin: Item.TopLeft
                    visible: pastilles.survol && !disque.neutre
                    preferredRendererType: Shape.CurveRenderer

                    ShapePath {
                        strokeColor: disque.modelData.plein ? "transparent" : trace.couleur
                        strokeWidth: 1 / 10
                        fillColor: disque.modelData.plein ? trace.couleur : "transparent"
                        capStyle: ShapePath.RoundCap
                        PathSvg { path: disque.chemin }
                    }
                }
            }
        }
    }
}
