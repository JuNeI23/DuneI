import QtQuick
import Quickshell
import Quickshell.Hyprland
import "../Theme"
import "../Applications"
import "../Composants" as C
import "../Selecteur/selecteur.js" as Logique

// CadrePartage — contenu du choix de partage d'écran (L3-02), posé sur le voile de la Scene d'EtatPartage, sans verre,
// plaque ni accent, comme le sélecteur de fenêtres dont il reprend l'aspect.
// Rôle : de haut en bas, le titre, les trois onglets en texte seul, puis le contenu de l'onglet : la rangée des fenêtres
// ou celle des écrans avec sa légende, ou l'invite de la zone. Les trois contenus sont construits dès l'ouverture et se
// croisent en fondu au ressort state : l'image d'un écran doit être prise pendant le délai d'affichage de la scène, sans
// quoi elle montrerait le choix lui-même. La sélection se marque comme dans le sélecteur : la vignette choisie grandit à
// selecteur.agrandi, les autres sont estompées à selecteur.estompe, et la rangée défile au ressort navigate. Le survol
// ne prend la sélection qu'une fois le pointeur bougé : un pointeur immobile sous le choix qui apparaît n'y touche pas.
// Le cadre reçoit le clavier et le transmet à EtatPartage.touche. Sa largeur, paire, est celle de l'onglet montré : un
// clic à côté des vignettes tombe sur le voile et refuse, et le contenu reste centré d'un onglet à l'autre.
// Entrées : largeurDispo, largeur à ne pas dépasser, par défaut celle de la fenêtre de la scène moins space.scale[6] de
// chaque côté.
// Sorties, lues par les essais : fenetres et ecrans, les deux rangées (vignettes, index, opacity) ; onglets, le Repeater
// des onglets. Erreurs : aucune ; avant le chargement des jetons, le cadre est nul.
// Dépendances : Quickshell (DesktopEntries, screens), Quickshell.Hyprland (toplevels, taille des fenêtres), Applications
// (icone), EtatPartage, selecteur.js (largeur, decalage), Ressort, C.VignetteFenetre, C.Medaillon, C.Texte, Theme
// (selecteur, space, bureau).
// Cotes (maquette partage-v1) : titre à l'échelon 5, onglets à l'échelon 4, espacés de space.scale[4] (24), à
// space.scale[2] (12) sous le titre et space.scale[5] (32) au-dessus des vignettes ; légende à space.scale[4] sous elles.
Item {
    id: cadre

    property real largeurDispo: (parent?.parent?.width ?? 0) - 2 * (Theme.space?.scale[6] ?? 0)
    readonly property bool dnRelief: true
    readonly property alias fenetres: fenetres
    readonly property alias ecrans: ecrans
    readonly property alias onglets: onglets
    readonly property real haut: Theme.selecteur?.hauteur ?? 0
    readonly property real jeuY: Math.ceil(((Theme.selecteur?.agrandi ?? 1) - 1) / 2 * haut)

    width: 2 * Math.ceil(Math.max(entete.width, EtatPartage.onglet === "fenetres" ? fenetres.width
        : EtatPartage.onglet === "ecran" ? ecrans.width : zone.width) / 2)
    height: contenu.y + contenu.height
    focus: true

    // Noms donnés par EtatPartage.touche aux touches du choix.
    readonly property var touches: ({ [Qt.Key_Left]: "gauche", [Qt.Key_Right]: "droite", [Qt.Key_Tab]: "onglet",
        [Qt.Key_Backtab]: "ongletInverse", [Qt.Key_Return]: "entree", [Qt.Key_Enter]: "entree", [Qt.Key_Escape]: "echap" })
    // Keys.onPressed — transmet la touche à EtatPartage ; une touche sans nom, sans doute destinée à l'application, relance
    // la garde de frappe, et une touche tenue ne valide pas : l'Entrée encore enfoncée dans l'application qui demande ne
    // doit rien partager. Entrée : event. Sortie : event.accepted. Erreurs : aucune. Dépendances : touches, EtatPartage
    // (touche, frappe).
    Keys.onPressed: event => {
        const nom = event.key === Qt.Key_Tab && (event.modifiers & Qt.ShiftModifier) ? "ongletInverse" : cadre.touches[event.key]
        if (!nom) EtatPartage.frappe()
        else if (!(event.isAutoRepeat && nom === "entree")) EtatPartage.touche(nom)
        event.accepted = true
    }

    // Le pointeur a-t-il bougé depuis l'apparition du cadre ? origine, sa première position vue.
    property point origine: Qt.point(-1, -1)
    property bool bouge: false
    HoverHandler {
        // onPointChanged — note la première position du pointeur, puis le déclare bougé au-delà de space.scale[0].
        // Entrées : aucune (point.scenePosition). Sortie : origine, bouge. Erreurs : aucune. Dépendances : Theme (space).
        onPointChanged: {
            const p = point.scenePosition
            if (cadre.origine.x < 0) cadre.origine = p
            else if (Math.hypot(p.x - cadre.origine.x, p.y - cadre.origine.y) > (Theme.space?.scale[0] ?? 0)) cadre.bouge = true
        }
    }

    // Rangee — une rangée de vignettes et la légende de celle qui est choisie. Entrées : genre, l'onglet qu'elle montre ;
    // elements, ses éléments ; tailles, leurs dimensions [largeur, hauteur]. Sorties : vignettes, le Repeater ; index, sa
    // sélection. Erreurs : aucune. Dépendances : celles du cadre.
    component Rangee: Item {
        id: rangee
        required property string genre
        property var elements: []
        property var tailles: []
        property string vide: ""
        readonly property alias vignettes: vignettes
        readonly property alias icone: medaillon.image
        readonly property int index: EtatPartage.rangs[genre] ?? 0
        readonly property bool montree: EtatPartage.onglet === genre
        readonly property var choisi: elements[index] ?? null
        readonly property real ecart: Theme.selecteur?.ecart ?? 0
        readonly property real jeuX: Math.ceil(((Theme.selecteur?.agrandi ?? 1) - 1) / 2 * (Theme.selecteur?.largeurMax ?? 0))
        readonly property var largeurs: tailles.map(t => Theme.selecteur ? Logique.largeur(t[0], t[1], Theme.selecteur) : 0)
        readonly property var abscisses: largeurs.map((w, i) => largeurs.slice(0, i).reduce((s, l) => s + l + ecart, 0))
        readonly property real total: largeurs.reduce((s, w) => s + w, 0) + ecart * Math.max(0, largeurs.length - 1)
        readonly property real vue: Math.max(0, Math.min(total, cadre.largeurDispo - 2 * jeuX))

        width: elements.length ? vue + 2 * jeuX : absence.width
        height: cadre.haut + 2 * cadre.jeuY + (Theme.space?.scale[4] ?? 0) + legende.height
        anchors.horizontalCenter: parent.horizontalCenter
        enabled: montree
        opacity: presence.value
        Ressort { id: presence; transition: "state"; nature: "fondu"; cible: rangee.montree ? 1 : 0 }

        C.Texte {
            id: absence
            visible: !rangee.elements.length
            anchors.horizontalCenter: parent.horizontalCenter
            y: cadre.jeuY + (cadre.haut - height) / 2
            text: rangee.vide
            echelon: 4
            color: Theme.bureau?.texteClairSurvol ?? "transparent"
        }

        Item {
            width: rangee.width
            height: cadre.haut + 2 * cadre.jeuY
            clip: true

            Ressort {
                id: defilement
                transition: "navigate"
                cible: Logique.decalage(rangee.index, rangee.largeurs, rangee.ecart, rangee.vue)
            }
            Item {
                x: rangee.jeuX + defilement.value
                y: cadre.jeuY

                Repeater {
                    id: vignettes
                    model: rangee.elements
                    delegate: C.VignetteFenetre {
                        id: v
                        required property int index
                        required property var modelData
                        adresse: modelData.adresse ?? ""
                        source: rangee.genre === "ecran" ? Quickshell.screens.find(s => s.name === modelData.nom) ?? null
                                                         : toplevel?.wayland ?? null
                        anneau: false
                        survolActif: false
                        choisie: index === rangee.index
                        agrandi: Theme.selecteur?.agrandi ?? 1
                        estompe: choisie ? 1 : Theme.selecteur?.estompe ?? 1
                        x: rangee.abscisses[index] ?? 0
                        width: rangee.largeurs[index] ?? 0
                        height: cadre.haut

                        // Survol après un mouvement du pointeur : la vignette prend la sélection.
                        readonly property bool visee: cadre.bouge && survolee
                        onViseeChanged: if (visee) EtatPartage.choisir(index)
                        // onActivee — un clic choisit la vignette et la partage. Entrées, sortie : aucune. Erreurs :
                        // aucune. Dépendances : EtatPartage (choisir, valider).
                        onActivee: { EtatPartage.choisir(index); EtatPartage.valider() }
                    }
                }
            }
        }

        // Légende : médaillon de l'application (fenêtres seulement), titre, puis bureau ou nom de sortie.
        Row {
            id: legende
            visible: rangee.choisi !== null
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.bottom: parent.bottom
            height: medaillon.height
            spacing: Theme.space?.scale[1] ?? 0

            C.Medaillon {
                id: medaillon
                visible: rangee.genre === "fenetres"
                // Lire la liste des entrées de bureau relance la recherche quand elles arrivent : heuristicLookup ne
                // prévient pas, et l'icône générique resterait si le choix s'ouvrait avant elles.
                image: DesktopEntries.applications.values.length
                    && Applications.icone(DesktopEntries.heuristicLookup(rangee.choisi?.classe ?? "")?.icon ?? "")
                    || Applications.icone("application-x-executable")
                refletRepos: true
            }
            C.Texte {
                anchors.verticalCenter: parent.verticalCenter
                width: Math.min(implicitWidth, Math.max(0, cadre.largeurDispo / 2))
                elide: Text.ElideRight
                textFormat: Text.PlainText
                text: rangee.choisi?.titre || rangee.choisi?.classe || ""
                echelon: 4
                moyen: true
                color: Theme.bureau?.texteClair ?? "transparent"
            }
            C.Texte {
                anchors.verticalCenter: parent.verticalCenter
                visible: text !== ""
                text: rangee.genre === "ecran" ? (rangee.choisi?.titre !== rangee.choisi?.nom ? rangee.choisi?.nom ?? "" : "")
                    : rangee.choisi?.bureau ? "bureau " + rangee.choisi.bureau : ""
                color: Theme.bureau?.texteClairSurvol ?? "transparent"
            }
        }
    }

    Column {
        id: entete
        anchors.horizontalCenter: parent.horizontalCenter
        spacing: Theme.space?.scale[2] ?? 0

        C.Texte {
            anchors.horizontalCenter: parent.horizontalCenter
            text: "Partager l’écran"
            echelon: 5
            moyen: true
            color: Theme.bureau?.texteClair ?? "transparent"
        }
        Row {
            anchors.horizontalCenter: parent.horizontalCenter
            spacing: Theme.space?.scale[4] ?? 0

            Repeater {
                id: onglets
                model: [{ nom: "fenetres", texte: "Fenêtres" }, { nom: "ecran", texte: "Écran" }, { nom: "zone", texte: "Zone" }]
                // Un onglet : son texte moyen et clair, et son texte normal et gris, se croisent ; la place tenue est celle du
                // plus large, pour que rien ne bouge quand la graisse change.
                delegate: Item {
                    id: onglet
                    required property var modelData
                    readonly property bool actif: EtatPartage.onglet === modelData.nom
                    width: fort.implicitWidth
                    height: fort.implicitHeight
                    // clic — montre l'onglet ; celui de la zone, qui n'a rien à choisir, commence aussitôt le tracé. Entrées,
                    // sortie : aucune. Erreurs : aucune ; pendant la garde de frappe, l'onglet se montre seulement.
                    // Dépendances : EtatPartage (montrerOnglet, valider).
                    function clic() {
                        EtatPartage.montrerOnglet(modelData.nom)
                        if (modelData.nom === "zone") EtatPartage.valider()
                    }

                    Ressort { id: eclat; transition: "state"; nature: "fondu"; cible: onglet.actif ? 1 : 0 }
                    C.Texte {
                        id: fort
                        text: onglet.modelData.texte
                        echelon: 4
                        moyen: true
                        color: Theme.bureau?.texteClair ?? "transparent"
                        opacity: eclat.value
                    }
                    C.Texte {
                        anchors.centerIn: parent
                        text: onglet.modelData.texte
                        echelon: 4
                        color: Theme.bureau?.texteClairSurvol ?? "transparent"
                        opacity: 1 - eclat.value
                    }
                    HoverHandler { cursorShape: Qt.PointingHandCursor }
                    TapHandler { onTapped: onglet.clic() }
                }
            }
        }
    }

    Item {
        id: contenu
        y: entete.height + (Theme.space?.scale[5] ?? 0)
        width: parent.width
        height: fenetres.height

        Rangee {
            id: fenetres
            genre: "fenetres"
            vide: "Aucune fenêtre ouverte"
            elements: EtatPartage.demande?.fenetres ?? []
            tailles: elements.map(f => f.taille
                ?? Hyprland.toplevels.values.find(t => t.address === f.adresse)?.lastIpcObject?.size ?? [0, 0])
        }
        Rangee {
            id: ecrans
            genre: "ecran"
            elements: EtatPartage.demande?.ecrans ?? []
            tailles: elements.map(e => [e.largeur, e.hauteur])
        }
        // Invite de la zone, pour qui arrive à l'onglet au clavier : Entrée, ou un clic, passe au tracé.
        C.Texte {
            id: zone
            readonly property bool montree: EtatPartage.onglet === "zone"
            anchors.horizontalCenter: parent.horizontalCenter
            y: cadre.jeuY + (cadre.haut - height) / 2
            enabled: montree
            opacity: presenceZone.value
            text: "Tracer une zone de l’écran"
            echelon: 4
            moyen: true
            color: Theme.bureau?.texteClair ?? "transparent"
            Ressort { id: presenceZone; transition: "state"; nature: "fondu"; cible: zone.montree ? 1 : 0 }
            HoverHandler { cursorShape: Qt.PointingHandCursor }
            TapHandler { onTapped: EtatPartage.valider() }
        }
    }
}
