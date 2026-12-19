import QtQuick
import QtQuick.Effects
import Quickshell
import "../Theme"
import "../Composants"
import "../Composants/etats.js" as Etats
import "ecrans.js" as Ecrans

// PlanEcrans — plan à l'échelle des écrans branchés, où on les fait glisser (page Écran, L2-102).
// Rôle : dans une zone enfoncée (niveau field), chaque écran est une vignette à l'échelle commune, à l'aplat du
// médaillon, qui porte son numéro, son nom et sa résolution. L'écran choisi porte un anneau neutre ; seule la vignette
// sous le curseur, souris ou clavier, prend un liseré d'accent. Un écran éteint est pâli et rangé à droite de
// l'ensemble ; il se choisit, mais ne se déplace pas. La vignette tenue suit le pointeur et passe au-dessus des autres.
// Lâchée, elle rejoint au ressort « reveal » la place que lui donne l'aimantation, les autres restant immobiles ; puis
// le plan se recadre, au même ressort. Le plan n'applique rien : il montre cet aperçu jusqu'à ce que l'appelant lui
// rende de nouveaux écrans.
// Entrées : ecrans, la liste de ecrans.js ; capotFerme, vrai quand le couvercle a éteint l'écran interne ; choisi, la
// sortie de l'écran choisi.
// Sorties : choisir(nom) à l'appui sur une vignette, ou à Espace ou Entrée quand elle a le focus ; deposer(nom, x, y)
// au lâcher d'un glissement, en pixels logiques ; vignette(nom), la vignette d'un écran ; cadre ({ k, ox, oy }) et
// mouvement, vrai tant qu'une vignette bouge ou que le recadrage est attendu, lus par les essais.
// Erreurs : aucune ; avant le chargement des tokens, le plan est de hauteur nulle.
// Dépendances : ecrans.js (placer, cadrer, aimanter, libelle), Theme (ecrans, color, elevation, motion, radius, space,
// material, Ressort, ColorSpring), Composants (Materiau, OmbreElevation, Texte, VueCurseur, etats.js), Quickshell
// (ScriptModel), QtQuick.Effects (RectangularShadow).
Item {
    id: plan

    property var ecrans: []
    property bool capotFerme: false
    property string choisi: ""
    signal choisir(string nom)
    signal deposer(string nom, int x, int y)

    // Agencement montré entre le lâcher et la relecture des écrans ; null le reste du temps.
    property var apercu: null
    readonly property var rects: Ecrans.placer(apercu ?? ecrans)
    readonly property var cadreVise: Ecrans.cadrer(rects, width, height, Theme.ecrans?.part ?? [0, 0],
                                                   Theme.ecrans?.echelleMax ?? 0)
    // Cadrage figé pendant un glissement et l'aimantation qui le suit ; null le reste du temps.
    property var cadreFige: null
    readonly property var cadre: cadreFige ?? cadreVise
    property bool tenue: false
    readonly property bool mouvement: {
        if (tenue || recadrage.running) return true
        for (let i = 0; i < vignettes.count; i++) if (vignettes.itemAt(i)?.mouvement) return true
        return false
    }
    // Arbitre du curseur : celui de la vue qui porte le plan, ou le sien s'il n'y en a pas.
    readonly property VueCurseur vue: Etats.herite(plan, "dnVue", curseurLocal)
    VueCurseur { id: curseurLocal }

    implicitHeight: Theme.ecrans?.hauteur ?? 0
    height: implicitHeight

    onEcransChanged: apercu = null
    // Une zone redimensionnée n'anime pas le plan : les vignettes suivent la fenêtre.
    onWidthChanged: poser()

    // vignette — vignette d'un écran. Entrée : nom, la sortie. Sortie : l'élément, ou null si l'écran est absent.
    // Erreurs : aucune. Dépendances : vignettes.
    function vignette(nom) {
        for (let i = 0; i < vignettes.count; i++) if (vignettes.itemAt(i)?.nom === nom) return vignettes.itemAt(i)
        return null
    }

    // poser — pose toutes les vignettes à leur place, sans animation. Entrées : aucune. Sortie : aucune.
    // Erreurs : aucune. Dépendances : vignettes.
    function poser() { for (let i = 0; i < vignettes.count; i++) vignettes.itemAt(i)?.poser() }

    // lacher — clôt un glissement : montre l'agencement aimanté sans bouger les autres écrans, l'annonce, puis
    // attend la fin du ressort pour recadrer. Entrées : nom, la sortie ; px, py, le coin de la vignette dans la zone.
    // Sortie : signal deposer. Erreurs : aucune. Dépendances : Ecrans.aimanter, cadre, recadrage.
    function lacher(nom, px, py) {
        const x = Math.round((px - cadre.ox) / cadre.k), y = Math.round((py - cadre.oy) / cadre.k)
        const pose = Ecrans.aimanter(ecrans, nom, x, y)
        // L'aimantation ramène l'ensemble en 0,0 : le cadrage figé compense ce décalage, lu sur un autre écran.
        const avant = ecrans.find(e => e.allume && e.nom !== nom), apres = pose.find(e => e.nom === avant?.nom)
        if (avant) cadreFige = { k: cadre.k, ox: cadre.ox + (avant.x - apres.x) * cadre.k,
                                 oy: cadre.oy + (avant.y - apres.y) * cadre.k }
        apercu = pose
        tenue = false
        recadrage.restart()
        deposer(nom, x, y)
    }

    // Le recadrage attend que le ressort de l'aimantation se soit posé.
    Timer {
        id: recadrage
        interval: Theme.mouvementReduit ? 0 : Theme.motion?.transitions?.reveal?.in.settle_ms ?? 0
        onTriggered: plan.cadreFige = null
    }

    Materiau {
        anchors.fill: parent
        niveau: "field"
        rayon: Theme.radius?.control ?? 0

        Rectangle {
            anchors.fill: parent
            radius: parent.rayon
            color: "transparent"
            border.width: Theme.hairline(parent.dpr) ?? 0
            border.color: Theme.color?.borderSubtle ?? "transparent"
        }
    }

    Item {
        anchors.fill: parent
        clip: true

        Repeater {
            id: vignettes
            // Des noms, et non les écrans : une relecture garde ainsi les vignettes, donc leurs ressorts.
            model: ScriptModel { values: plan.ecrans.map(e => e.nom) }

            Item {
                id: vignette

                required property string modelData
                required property int index
                readonly property string nom: modelData
                readonly property int numero: index + 1
                readonly property var ecran: plan.ecrans.find(e => e.nom === nom) ?? null
                readonly property bool allume: ecran?.allume ?? false
                readonly property string legende: !ecran ? "" : allume ? ecran.mode.l + " × " + ecran.mode.h
                    : plan.capotFerme && ecran.interne ? qsTr("Capot fermé") : qsTr("Éteint")
                readonly property bool sousCurseur: plan.vue.porteur === vignette
                readonly property rect cible: {
                    const r = plan.rects[nom], c = plan.cadre, ecart = Theme.ecrans?.ecart ?? 0
                    return r ? Qt.rect(c.ox + r.x * c.k, c.oy + r.y * c.k, Math.max(0, r.l * c.k - ecart),
                                       Math.max(0, r.h * c.k - ecart)) : Qt.rect(0, 0, 0, 0)
                }
                // Coin de la vignette tenue, qui suit le pointeur sans ressort.
                property bool tenue: false
                property point coin
                readonly property bool mouvement: rx.moving || ry.moving || rl.moving || rh.moving || presence.moving
                readonly property real radius: Theme.radius?.small ?? 0

                x: tenue ? coin.x : rx.value
                y: tenue ? coin.y : ry.value
                z: tenue ? 2 : rx.moving || ry.moving ? 1 : 0
                width: rl.value
                height: rh.value
                opacity: presence.value
                activeFocusOnTab: true
                Accessible.role: Accessible.Button
                Accessible.name: libelle.text + ", " + legende
                Keys.onSpacePressed: plan.choisir(nom)
                Keys.onReturnPressed: plan.choisir(nom)
                onActiveFocusChanged: activeFocus ? plan.vue.prendre(vignette) : plan.vue.lacher(vignette)
                Component.onCompleted: Qt.callLater(poser)
                Component.onDestruction: {
                    plan.vue?.lacher(vignette)
                    if (tenue) { plan.tenue = false; plan.cadreFige = null }
                }

                // poser — pose la vignette à sa place et à sa taille, sans animation. Entrées : aucune.
                // Sortie : aucune. Erreurs : aucune. Dépendances : les quatre ressorts.
                function poser() { for (const r of [rx, ry, rl, rh]) r.poser() }

                Ressort { id: rx; transition: "reveal"; cible: vignette.cible.x }
                Ressort { id: ry; transition: "reveal"; cible: vignette.cible.y }
                Ressort { id: rl; transition: "reveal"; cible: vignette.cible.width }
                Ressort { id: rh; transition: "reveal"; cible: vignette.cible.height }
                Ressort {
                    id: presence
                    transition: "reveal"
                    nature: "fondu"
                    cible: vignette.allume ? 1 : Theme.ecrans?.eteint ?? 0
                }
                Ressort { id: choix; transition: "state"; nature: "fondu"; cible: plan.choisi === vignette.nom || vignette.tenue ? 1 : 0 }
                Ressort { id: elevation; transition: "state"; nature: "fondu"; cible: vignette.tenue ? 1 : 0 }
                ColorSpring {
                    id: lisere
                    target: (vignette.sousCurseur ? Theme.color?.accentStandalone : Theme.color?.borderDefault) ?? "transparent"
                }
                ColorSpring {
                    id: anneau
                    target: (vignette.sousCurseur ? Theme.color?.accentStandalone : Theme.color?.textSecondary) ?? "transparent"
                }

                // Ombre courte d'une carte au repos ; celle d'une surface flottante quand la vignette est tenue.
                RectangularShadow {
                    anchors.fill: parent
                    radius: vignette.radius
                    blur: Theme.material?.cardShadowBlur ?? 0
                    offset.y: Theme.material?.cardShadowOffsetY ?? 0
                    color: Theme.material?.cardShadow ?? "transparent"
                }
                Item {
                    anchors.fill: parent
                    opacity: elevation.value
                    OmbreElevation { cible: parent; niveau: "e3" }
                }
                Rectangle {
                    anchors.fill: parent
                    radius: vignette.radius
                    color: Theme.stateColors("controlRaised", "none", "rest")?.fill ?? "transparent"
                    border.width: 1
                    border.color: lisere.value
                }
                Rectangle {
                    anchors.fill: parent
                    radius: vignette.radius
                    color: "transparent"
                    opacity: choix.value
                    border.width: Theme.ecrans?.anneau ?? 0
                    border.color: anneau.value
                }

                Texte {
                    x: Theme.space?.scale[1] ?? 0
                    y: Theme.space?.scale[0] ?? 0
                    echelon: 0
                    moyen: true
                    tabulaire: true
                    text: vignette.numero
                    color: Theme.color?.textTertiary ?? "transparent"
                }
                Column {
                    anchors.centerIn: parent
                    width: parent.width - 2 * (Theme.space?.scale[0] ?? 0)

                    Texte {
                        id: libelle
                        width: parent.width
                        horizontalAlignment: Text.AlignHCenter
                        elide: Text.ElideRight
                        moyen: true
                        text: vignette.ecran ? Ecrans.libelle(vignette.ecran, qsTr("Écran intégré")) : ""
                        color: Theme.color?.textEmphasis ?? "transparent"
                    }
                    Texte {
                        width: parent.width
                        horizontalAlignment: Text.AlignHCenter
                        elide: Text.ElideRight
                        echelon: 0
                        text: vignette.legende
                        color: Theme.color?.textSecondary ?? "transparent"
                    }
                }

                // La souris est gardée pendant le glissement, que la page qui défile prendrait sinon.
                MouseArea {
                    id: souris
                    // Au début du geste : point du pointeur dans le plan, et coin de la vignette.
                    property point depart
                    property point origine

                    anchors.fill: parent
                    hoverEnabled: true
                    preventStealing: true
                    cursorShape: !vignette.allume ? Qt.PointingHandCursor : vignette.tenue ? Qt.ClosedHandCursor : Qt.OpenHandCursor
                    onContainsMouseChanged: containsMouse ? plan.vue.prendre(vignette) : plan.vue.lacher(vignette)
                    onPressed: e => {
                        depart = mapToItem(plan, e.x, e.y)
                        plan.choisir(vignette.nom)
                    }
                    onPositionChanged: e => {
                        plan.vue.prendre(vignette)
                        if (!pressed || !vignette.allume) return
                        const p = mapToItem(plan, e.x, e.y), dx = p.x - depart.x, dy = p.y - depart.y
                        if (!vignette.tenue) {
                            if (Math.hypot(dx, dy) < Application.styleHints.startDragDistance) return
                            recadrage.stop()
                            plan.cadreFige = plan.cadre
                            plan.tenue = true
                            vignette.coin = Qt.point(rx.value, ry.value)
                            origine = vignette.coin
                            vignette.tenue = true
                        }
                        vignette.coin = Qt.point(origine.x + dx, origine.y + dy)
                    }
                    onReleased: relacher(true)
                    onCanceled: relacher(false)

                    // relacher — termine le geste : la vignette repart du point lâché, au ressort, vers la place que le
                    // plan lui donne. Entrée : poser, vrai pour un lâcher, faux pour un geste interrompu, qui la
                    // ramène à sa place. Sortie : aucune. Erreurs : aucune. Dépendances : plan.lacher, Ressort.
                    function relacher(poser) {
                        if (!vignette.tenue) return
                        const c = vignette.coin
                        if (poser) plan.lacher(vignette.nom, c.x, c.y)
                        else { plan.tenue = false; plan.cadreFige = null }
                        rx.reprendre(c.x, 0)
                        ry.reprendre(c.y, 0)
                        vignette.tenue = false
                    }
                }
            }
        }
    }
}
