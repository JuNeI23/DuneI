import QtQuick
import "../Theme"
import "../Composants"
import "../Composants/etats.js" as Etats

// LigneAttente — une notification en attente, dans un groupe du panneau (L2-67).
// Rôle : montre le contenu de la notification (CorpsNotification, sans ligne d'en-tête : le groupe nomme déjà
// l'application) sans plaque propre : on ne pose pas de verre sur du verre. Au survol, elle prend l'état de rangée de
// la bible (pastille de survol, transparente au repos), déplie ses actions en texte et montre, à la place de l'heure,
// son bouton d'écart. Un clic hors des actions ouvre la notification (Attente.ouvrir) ; le bouton l'écarte. Au survol
// comme au clavier (l'entrée courante du panneau), elle prend le curseur de la vue du panneau (VueCurseur) : la
// marque P2 de l'Etat (L2-32), la plaque neutre K2 (le gris de survol de la sélection inactive), sans contour de
// focus ; ses textes gardent leurs couleurs, lisibles sur la plaque neutre. Le bouton d'écart est gris (texte
// secondaire) tant que le pointeur survole la ligne ; il passe à l'accent autonome, en fondu, seulement quand le
// pointeur est sur lui. Survolée, elle devient aussi l'entrée courante du panneau, comme la rangée d'un menu de
// macOS : Entrée et Suppr agissent sur la ligne qui porte la plaque (conception L2-73, arbitrage 1).
// Mouvement : la ligne se déplie et se replie en hauteur et en fondu au ressort « reveal », découpée pendant le
// mouvement (D157) : quand son groupe se déplie ou se replie (montree), quand elle arrive dans un panneau déjà
// monté, et quand sa notification est fermée (sortante) ; repliée et sortante, elle fait oublier son entrée à
// l'attente.
// Entrées : attendue, l'Attendue montrée ; attente, l'Attente ; hote, le Panneau (courante, clavier, pret) ;
// montree, faux quand le groupe replié la cache.
// Sorties : extras, les actions que le clavier atteint ; hovered, down et visualFocus (vrai pour l'entrée courante
// au clavier), lus par son Etat ; etat, contenuNotification et croix (le bouton d'écart, avec survolee, vrai sous le
// pointeur), lus par les essais ; height, hauteur montrée.
// Erreurs : aucune. Dépendances : CorpsNotification, Etat, Icone, Ressort, ColorSpring, etats.js, VueCurseur (par
// Etat), Theme (panneau, space, radius, icons, color.textSecondary, color.accentStandalone), Attente (ouvrir, agir,
// ecarter, oublier).
// Cotes : retrait intérieur de space.scale[1] (8) ; pastille au rayon radius.control ; bouton d'écart de
// icons.sizes.dense, glyphe edit-clear.
Item {
    id: ligne

    required property QtObject attendue
    required property QtObject attente
    required property QtObject hote
    property bool montree: true
    readonly property bool hovered: survol.hovered
    readonly property bool down: clic.pressed
    readonly property alias etat: etat
    readonly property alias contenuNotification: contenu
    readonly property alias croix: croix
    readonly property bool visualFocus: courante
    readonly property bool courante: hote.courante === attendue && hote.clavier
    readonly property real retrait: Theme.space?.scale[1] ?? 0
    readonly property bool presente: montree && !(attendue?.sortante ?? true)

    height: Math.max(0, presence.value) * (contenu.implicitHeight + 2 * retrait)
    opacity: Math.max(0, Math.min(1, fondu.value))
    visible: height > 0
    clip: presence.moving

    // extras — éléments de la ligne que le clavier atteint par la flèche droite (voir Panneau.touche) : les actions de
    // la notification, dans l'ordre de l'écran, qui se déplient avec le curseur du clavier comme au survol.
    // Entrées : aucune. Sortie : tableau de Bouton visibles et activés. Erreurs : aucune.
    // Dépendances : contenu (boutonsRendus).
    function extras() { return contenu.boutonsRendus().filter(b => b && b.visible && b.enabled) }

    // verifier — fait oublier l'entrée sortante une fois la ligne repliée. Entrées, sortie, erreurs : aucune.
    // Dépendances : presence, Attente.oublier.
    function verifier() {
        if (attendue?.sortante && !presence.moving && presence.value <= 0) attente.oublier(attendue)
    }

    Ressort { id: presence; transition: "reveal"; cible: ligne.presente ? 1 : 0; onMovingChanged: ligne.verifier() }
    Ressort { id: fondu; transition: "reveal"; nature: "fondu"; cible: presence.cible }
    Ressort { id: ecartable; transition: "state"; nature: "fondu"; cible: ligne.hovered ? 1 : 0 }

    // Une ligne qui naît dans un panneau déjà monté se déplie ; à l'ouverture du panneau, elle est posée.
    Component.onCompleted: if (hote.pret && presente) { presence.reprendre(0, 0); fondu.reprendre(0, 0) }

    Connections {
        target: ligne.attendue
        function onSortanteChanged() { Qt.callLater(ligne.verifier) }
    }

    HoverHandler { id: survol }
    // survol — fait de la ligne survolée l'entrée courante du panneau ; le pointeur qui la quitte ne change rien.
    // Entrées, sortie, erreurs : aucune. Dépendances : hote (courante), attendue.
    onHoveredChanged: if (hovered) hote.courante = attendue
    // Clic hors des actions et du bouton d'écart, qui saisissent le leur dès l'appui.
    TapHandler {
        id: clic
        gesturePolicy: TapHandler.ReleaseWithinBounds
        onTapped: ligne.attente.ouvrir(ligne.attendue)
    }

    Etat {
        id: etat
        controle: ligne
        role: Etats.herite(ligne, "dnRole", "surfaceWindow")
        suitCurseur: true
        fondReposTransparent: true
        fondSurvolTransparent: true
        peintTexte: false
    }

    Rectangle {
        id: pastille
        anchors.fill: parent
        radius: Theme.radius?.control ?? 0
        color: etat.fond
    }

    CorpsNotification {
        id: contenu
        x: ligne.retrait
        y: ligne.retrait
        width: ligne.width - 2 * ligne.retrait
        notification: ligne.attendue?.notification ?? null
        arrivee: ligne.attendue?.arrivee ?? new Date(0)
        lignes: Theme.panneau?.lignes ?? 1
        enTete: false
        survolee: ligne.hovered || ligne.courante
        estompe: ecartable.value
        onAction: a => ligne.attente.agir(ligne.attendue, a)
    }

    // Bouton d'écart, à la place de l'heure tant que la ligne est survolée : gris, puis à l'accent autonome quand le
    // pointeur est sur lui. La couleur rejoint sa cible au ressort des états (transition « state »).
    Icone {
        id: croix

        readonly property bool survolee: survolCroix.hovered

        anchors.right: parent.right
        anchors.rightMargin: ligne.retrait
        y: ligne.retrait
        visible: opacity > 0
        opacity: ecartable.value
        taille: Theme.icons?.sizes.dense ?? 0
        nom: "edit-clear"
        couleur: encreCroix.value

        ColorSpring {
            id: encreCroix
            target: croix.survolee ? Theme.color?.accentStandalone ?? "transparent"
                : Theme.color?.textSecondary ?? "transparent"
        }
        HoverHandler { id: survolCroix }
        TapHandler { gesturePolicy: TapHandler.ReleaseWithinBounds; onTapped: ligne.attente.ecarter(ligne.attendue) }
    }
}
