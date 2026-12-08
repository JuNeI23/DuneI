import QtQuick
import "../Theme"
import "etats.js" as Etats

// Etat — moteur d'état d'un contrôle : clés des tokens et couleurs animées de son fond et de son texte.
// Rôle : lit l'interaction du contrôle (désactivé, pressé, survolé, repos), sa sélection et le modificateur
// inactive hérité, prend le rôle de fond un cran au-dessus de son conteneur (conception, § 7.4 et 7.5), et
// fait rejoindre aux couleurs Theme.stateColors par deux ColorSpring, au ressort transitions.state.in, retour au
// repos compris (conception, § 7.8). Élément non visuel : il ne peint rien lui-même.
// Entrées : controle, le contrôle observé (enabled, down, hovered, comme un gabarit de QtQuick.Templates),
// dont les ancêtres portent dnRole et dnInactive ; selectionne ; role, rôle de fond, par défaut le cran au-dessus du
// dnRole hérité (surfaceWindow à la racine) ; forcer, réservée à la planche de contrôle : une clé d'interaction
// ("hover", "pressed"…) qui, non vide, remplace celle que lit le contrôle, pour montrer un état sans geste ; vide par
// défaut, et jamais posée par une surface de la coque ;
// selectionNeutre, faux par défaut : vrai, une sélection prend toujours la clé « inactive » (sans accent ni accent
// muet) et les couleurs au repos du rôle controlRaised, un cran levé, neutre et légèrement teinté, distinct du
// panneau et de son survol aux deux moments (la sélection inactive du jour se confond avec surfacePanel), sans
// réagir au survol ni à la pression, comme la sélection d'une barre latérale de macOS : c'est la rangée choisie
// d'une colonne de navigation ; peintFond et peintTexte, vrais par défaut : faux quand le contrôle ne peint pas
// cette couleur, qui reste alors transparente, si bien que son ressort ne démarre jamais (sobriété, D80) ;
// fondReposTransparent, faux par défaut : vrai, le fond ni survolé, ni pressé, ni sélectionné (au repos ou
// désactivé) vise sa couleur rendue transparente, pour un élément qui ne se distingue pas de son conteneur au repos
// (une rangée) et ne doit pas en repeindre la couleur opaque, qui se détacherait d'une surface de verre. L'opacité
// seule change : le ressort fond la couleur d'état depuis sa propre teinte, sans passer par le noir ;
// fondSurvolTransparent, faux par défaut :
// vrai, le survol (non sélectionné) fait de même, pour un élément qui ne se peint qu'à la pression (le segment d'une
// barre d'onglets) et dont le ressort, resté sur le fond de survol opaque, le ferait apparaître au premier instant
// de la pression ; suitCurseur, faux par défaut : vrai, l'état prend le curseur de sa vue (l'arbitre VueCurseur
// hérité par dnVue) au survol et au focus clavier, ou dès sa création, son changement de vue ou son retour à la
// visibilité s'il est déjà survolé ou focalisé, et le lâche quand l'un ou l'autre cesse ou quand le contrôle devient
// invisible (par un ancêtre compris) ou est détruit ; il le reprend aussi à la pression (down, la souris ou Espace
// sur le contrôle focalisé), et quand le curseur de la vue redevient libre alors qu'il est encore survolé (une ligne
// que le pointeur retrouve en quittant son bouton d'action) ou, à défaut d'un élément survolé, focalisé au clavier,
// pour que le focus clavier ne reste jamais sans marque. Hors du curseur, une sélection fournie (selectionne) reste
// toujours « inactive », jamais à l'accent (L2-73). Faux, la sélection suit selectionne comme avant, à l'accent, si
// bien que les contrôles allumés (interrupteur, bascule, case, radio, jauge, curseur) gardent leur accent, sous le
// curseur d'une rangée comme ailleurs : il n'y a plus d'inversion sur la plaque (D198 retirée par L2-32) ;
// peintLibelle, faux par défaut : vrai pour un contrôle qui pose un libellé à côté de sa marque sélectionnable (case,
// radio, interrupteur, bascule), dont la couleur suit alors texteNeutre en fondu ; peintIcone, faux par défaut : vrai
// pour un composant qui peint une icône à la couleur icone, dont le ressort ne démarre sinon jamais (sobriété, D80).
// Marque P2 du curseur (L2-32, choisie par Nicolas), décidée ici pour toute la coque : sous le curseur, la sélection
// vaut « inactive » et l'interaction, au repos comme au survol, est lue comme « hover », si bien que le fond est la
// plaque neutre K2, Theme.stateColors(role, "inactive", "hover"), et le texte la couleur de texte de cet état, jamais
// le sur-accent ; la pression et la désactivation gardent leurs couleurs (inactive/pressed, inactive/disabled), pour
// que le geste se lise. Seule l'icône de l'élément sous le curseur prend l'accent, color.accentStandalone (sortie
// icone). La sélection neutre levée (selectionNeutre) cède à K2 sous le curseur ; le libellé y garde sa graisse
// moyenne, que décide le composant. Survol et clavier portent la même marque, et chaque changement glisse par les
// ColorSpring de l'état.
// Sorties : interaction, selection, inactif (clés des tokens) ; interactionLue, l'interaction lue pour les couleurs
// (« hover » sous le curseur au repos) ; levee, vrai pour une sélection neutre (selectionNeutre) peinte en
// controlRaised, hors du curseur ; vue, l'arbitre du curseur hérité (null sans suitCurseur ou sans vue) ; sousCurseur,
// vrai quand le contrôle porte le curseur (toujours faux sans suitCurseur), pour un composant qui peint la marque du
// curseur ailleurs que sur ce fond ; couleurs, le couple {fill, text} visé ; fond, texte, couleurs affichées ;
// fondCible, la cible du fond sans ressort, que vise tout ressort qui suit le fond de l'état (la partie remplie de la
// Jauge) ; texteCible, la cible du texte sans ressort, que vise tout ressort qui suit le texte de l'état ; iconeCible,
// la cible de l'icône sans ressort : color.accentStandalone sous le curseur, texteCible hors de lui, pour un composant
// qui mêle l'icône de l'état à une teinte imposée dans son propre ressort ; icone, cette couleur en fondu (transparente
// sans peintIcone) ; texteNeutre, le texte du même rôle et de la même interaction sans sélection, sans ressort, pour un
// libellé posé à côté d'une marque sélectionnable ou d'un en-tête sans fond (section dépliable) ; libelle, texteNeutre
// en fondu (transparente sans peintLibelle) ; encres, les couleurs de la sélection active au repos (fill : l'accent,
// text : le sur-accent, ou celles de l'accent sans chroma sous inactive, désactivées pour un contrôle désactivé), pour
// un contrôle qui peint son accent hors de son fond (la partie remplie du Curseur).
// Erreurs : aucune ; avant le chargement des tokens ou pour une combinaison absente, les couleurs restent
// transparentes.
// Dépendances : Theme (stateColors, color.accentStandalone, motion), ColorSpring (module Theme), VueCurseur,
// Qt.callLater, etats.js (herite, cran, interaction, selection, sousCurseur). Les ColorSpring sont les premiers
// enfants de l'élément, dans cet ordre : fond, texte, libellé, icône ; la coque d'essai les lit ainsi.
Item {
    id: etat

    required property Item controle
    property bool selectionne: false
    property string forcer: ""
    property bool peintFond: true
    property bool peintTexte: true
    property bool fondReposTransparent: false
    property bool fondSurvolTransparent: false
    property bool selectionNeutre: false
    property bool suitCurseur: false
    property bool peintLibelle: false
    property bool peintIcone: false
    property string role: Etats.cran(Etats.herite(controle, "dnRole", "surfaceWindow"))
    readonly property bool inactif: Etats.herite(controle, "dnInactive", false)
    readonly property string interaction: forcer || Etats.interaction(controle)
    readonly property VueCurseur vue: suitCurseur ? Etats.herite(controle, "dnVue", null) : null
    readonly property bool sousCurseur: suitCurseur && Etats.sousCurseur(controle, vue)
    // Marque P2 : sous le curseur, la sélection inactive et le survol, que le curseur vienne du pointeur ou du clavier.
    readonly property string selection: sousCurseur || (suitCurseur || selectionNeutre) && selectionne ? "inactive"
        : Etats.selection(selectionne, true, inactif)
    readonly property string interactionLue: sousCurseur && interaction === "rest" ? "hover" : interaction
    readonly property bool levee: selectionNeutre && selectionne && !sousCurseur
    readonly property var couleurs: levee ? Theme.stateColors("controlRaised", "none", "rest")
        : Theme.stateColors(role, selection, interactionLue)
    readonly property var encres: Theme.stateColors(role, inactif ? "activeMuted" : "active",
                                                    interaction === "disabled" ? "disabled" : "rest")
    readonly property color libelle: ressortLibelle.value
    readonly property color icone: ressortIcone.value
    readonly property color fond: ressortFond.value
    readonly property color texte: ressortTexte.value
    readonly property color texteNeutre: Theme.stateColors(role, "none", interaction)?.text ?? "transparent"

    visible: false

    // fondCible — la couleur que vise le fond, sans ressort : le remplissage de l'état, rendu transparent au repos ou
    // au survol quand fondReposTransparent ou fondSurvolTransparent le demandent. Même règle que texteCible : un
    // ressort qui suit le fond de l'état vise cette cible, jamais etat.fond (L2-97, partie remplie de la Jauge).
    readonly property color fondCible: {
        const plein = etat.peintFond ? (etat.couleurs?.fill ?? "transparent") : "transparent"
        return etat.selection === "none" && (etat.fondReposTransparent
            && (etat.interaction === "rest" || etat.interaction === "disabled")
            || etat.fondSurvolTransparent && etat.interaction === "hover") ? Qt.alpha(plein, 0) : plein
    }

    ColorSpring {
        id: ressortFond
        target: etat.fondCible
    }

    // texteCible — la couleur que vise le texte, sans ressort : un ressort qui suit le texte d'un état doit viser
    // cette cible et non etat.texte, sans quoi deux ressorts s'enchaînent et le texte arrive avec un retard visible.
    readonly property color texteCible: !etat.peintTexte ? "transparent" : etat.couleurs?.text ?? "transparent"

    // iconeCible — la couleur que vise l'icône, sans ressort : la seule touche d'accent de la marque P2 sous le
    // curseur, le texte de l'état hors de lui ; même règle que texteCible pour un ressort qui la suit.
    readonly property color iconeCible: etat.sousCurseur ? Theme.color?.accentStandalone ?? "transparent"
        : etat.texteCible

    ColorSpring {
        id: ressortTexte
        target: etat.texteCible
    }

    // Libellé d'une marque sélectionnable : il suit texteNeutre en fondu. Sans peintLibelle, la cible reste
    // transparente et le ressort ne démarre jamais (sobriété, D80).
    ColorSpring {
        id: ressortLibelle
        target: etat.peintLibelle ? etat.texteNeutre : "transparent"
    }

    // Icône de l'élément : l'accent autonome sous le curseur, le texte de l'état hors de lui, en fondu. Sans
    // peintIcone, la cible reste transparente et le ressort ne démarre jamais (sobriété, D80).
    ColorSpring {
        id: ressortIcone
        target: etat.peintIcone ? etat.iconeCible : "transparent"
    }

    // suivre — prend ou lâche le curseur de la vue pour le contrôle.
    // Entrée : pris, vrai pour prendre le curseur, faux pour le lâcher. Sortie : aucune.
    // Erreurs : aucune ; sans vue, rien. Dépendances : vue (VueCurseur), controle.
    function suivre(pris: bool) {
        if (vue) pris ? vue.prendre(controle) : vue.lacher(controle)
    }

    // synchroniser — aligne le curseur sur l'état présent du contrôle : un contrôle visible déjà survolé ou focalisé
    // au clavier le prend, tout autre le lâche. Sert quand aucun signal de survol ni de focus ne viendra : à la
    // création, au changement de vue et au retour à la visibilité (un contrôle qui paraît sous le pointeur immobile).
    // Entrées : aucune. Sortie : aucune. Erreurs : aucune ; sans vue, rien. Un contrôle simulé sans visualFocus
    // compte comme sans focus. Dépendances : suivre, controle (visible, hovered, visualFocus).
    function synchroniser() {
        suivre(controle.visible && (controle.hovered || controle.visualFocus === true))
    }

    // reprendre — prend le curseur de la vue s'il est libre et que le contrôle visible est encore survolé ou focalisé
    // au clavier. Sert quand le porteur lâche le curseur : un élément survolé le reprend aussitôt, un élément focalisé
    // au tour de boucle suivant (Qt.callLater), pour que le survol, dernier mouvement, l'emporte sur le focus.
    // Entrées : aucune. Sortie : aucune. Erreurs : aucune ; sans vue ou curseur déjà porté, rien.
    // Dépendances : vue (VueCurseur), controle (visible, hovered, visualFocus).
    function reprendre() {
        if (vue && !vue.porteur && controle.visible && (controle.hovered || controle.visualFocus === true))
            vue.prendre(controle)
    }

    Component.onCompleted: synchroniser()
    Component.onDestruction: suivre(false)
    onVueChanged: synchroniser()

    // Le survol, le focus clavier et la pression du contrôle déplacent le curseur de la vue ; un contrôle caché,
    // lui-même ou par un ancêtre (visible suit la visibilité effective), le lâche, et il le reprend en reparaissant
    // survolé. Le pointeur qui quitte un contrôle lui retire le curseur même si le focus clavier y reste ; l'arbitre
    // libéré, le second Connections le rend à l'élément encore survolé, sinon à celui qui a le focus clavier. Un
    // contrôle simulé sans visualFocus ni down n'émet pas ces signaux, d'où ignoreUnknownSignals.
    Connections {
        target: etat.vue ? etat.controle : null
        ignoreUnknownSignals: true
        function onHoveredChanged() { etat.suivre(etat.controle.hovered) }
        function onVisualFocusChanged() { etat.suivre(etat.controle.visualFocus) }
        function onDownChanged() { if (etat.controle.down) etat.suivre(true) }
        function onVisibleChanged() { etat.synchroniser() }
    }

    // Curseur libéré : l'élément survolé le reprend aussitôt, l'élément focalisé au clavier au tour suivant.
    Connections {
        target: etat.vue
        function onPorteurChanged() {
            if (etat.vue.porteur) return
            if (etat.controle.hovered) etat.reprendre()
            else if (etat.controle.visualFocus === true) Qt.callLater(etat.reprendre)
        }
    }
}
