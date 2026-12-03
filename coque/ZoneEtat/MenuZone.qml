import QtQuick
import QtQuick.Effects
import QtQuick.Layouts
import Quickshell
import "../Theme"
import "../Composants"
import "zone.js" as Zone

// MenuZone — menu DBusMenu d'une application tierce, rendu par la coque dans le popover de son icône (L2-15).
// Rôle : contenu du PopoverZone, hébergé par CadrePopovers. En tête, l'icône de l'application (icons.sizes.default,
// 20 px, intacte, avec l'ombre légère de la barre : 1 px vers le bas, flou de 1,5 px, noir à 45 %, par un MultiEffect
// sans colorisation) et son nom (Zone.nom) en graisse moyenne ; au niveau 2 et au-delà, l'en-tête devient le chevron de
// retour suivi du libellé parent, et un clic sur lui remonte. Les lignes sont une Liste de Rangee, au curseur de la
// plaque d'accent de la Liste (variante C1) : séparateur (filet Separateur), ligne simple, case (Case) ou bouton radio
// (Radio) en fin de ligne, chevron d'une ligne à enfants, icône fournie par l'application en tête (Image, intacte).
// Une ligne désactivée est grisée et ne prend pas le curseur ; les séparateurs en tête, en fin ou doublés sont omis.
// Clic ou Entrée : une ligne simple émet triggered() puis demande la fermeture (fermer) ; une case ou un radio émet
// triggered() puis relit l'entrée (updateLayout, bogue n° 1438 de Quickshell : une mise à jour partielle remet
// buttonType à None), le popover restant ouvert ; une ligne à enfants pousse son sous-menu. Pile : deux QsMenuOpener
// au plus, la racine et le sommet. Pousser fait glisser la page courante vers la gauche et entrer la nouvelle par la
// droite au ressort « navigate », remonter fait l'inverse ; la page qui sort est une copie figée de ses lignes ; en
// mouvement réduit, les deux pages se croisent sur place par un fondu court. La hauteur suit le nombre de lignes du
// niveau affiché ; le cadre de CadrePopovers transforme sa forme, le calque ne se redimensionne jamais (D132). Le menu
// n'est lu qu'à partir de la première ouverture et rendu à reinitialiser() ; il arrive de façon asynchrone : tant
// qu'il manque, une ligne d'attente vide tient la hauteur d'une ligne, et les lignes paraissent ensuite en fondu. Un
// menu vide ou fait de séparateurs montre une ligne grisée « Aucune action ». Clavier : la Liste est l'unique arrêt ;
// haut et bas sautent les séparateurs et les lignes désactivées, Entrée active, droite pousse une ligne à enfants,
// gauche ou Échap remonte ; Échap à la racine n'est pas consommé et parvient au cadre, qui ferme le popover.
// Entrées : item, le SystemTrayItem ; ouvert, vrai tant que le popover est ouvert (la lecture du menu commence à la
// première ouverture) ; auClavier, vrai si le popover a été ouvert au clavier : la Liste garde alors le curseur à
// l'ouverture, sinon il lui est retiré comme après un clic.
// Sorties : niveaux, profondeur de la pile (1 à la racine) ; lignes, lignes affichées du niveau courant, objets
// {texte, separateur, actif, type ("simple", "case" ou "radio"), coche, enfants, icone, entree, attente} ;
// aucuneAction, vrai quand le menu chargé n'a aucune ligne d'action ; enTete, {retour, texte} de la page courante ;
// navigation, vrai tant que le clavier navigue dans la Liste (le popover en tire retenu) ; fermer(), signal émis
// après l'activation d'une ligne simple ; pousser(entree), remonter() ; courante et sortante, les deux pages, et
// glissement, fondu, apparition, les ressorts, lus par les essais. Contrat de CadrePopovers : fonduContenu,
// fonduDisque, disque (faux) et reinitialiser().
// Erreurs : aucune ; sans élément ou sans menu, la ligne d'attente reste vide ; remonter() rend faux à la racine.
// Dépendances : quickshell ≥ 0.3 (QsMenuOpener, QsMenuButtonType, DBusMenuItem.updateLayout), QtQuick.Effects
// (MultiEffect), Theme (density, space, icons, color, mouvementReduit), Ressort, Liste, Rangee, Separateur, Case,
// Radio, Icone, Texte, VueCurseur, zone.js (nom).
// Cotes : largeur 70 * space.scale[0] (280, soit 288 avec le retrait du cadre, D105) ; lignes de
// density.controlHeight (28 px, fiche « Le menu ») ; séparateur de space.scale[1] (8) ; contenu à space.scale[2] (12)
// du bord ; marges haute et basse space.scale[1].
FocusScope {
    id: menu

    property var item: null
    property bool ouvert: false
    property bool auClavier: false

    // Arbitre du curseur du popover : une seule rangée porte le curseur à la fois (L2-73).
    property VueCurseur dnVue: VueCurseur {}
    // Fondus que l'hôte des popovers pose, de 0 à 1 ; sans hôte, ils restent à 1.
    property real fonduContenu: 1
    property real fonduDisque: 1
    // Pas de bascule ronde : l'hôte ne retient pas le disque du popover précédent.
    readonly property bool disque: false

    readonly property real marge: Theme.space?.scale[2] ?? 0
    readonly property real hauteurLigne: Theme.density?.controlHeight ?? 0
    readonly property real hauteurFilet: Theme.space?.scale[1] ?? 0

    // Entrées poussées, de la première sous la racine au sommet : {entree, texte}.
    property var pile: []
    // Vrai de la première ouverture jusqu'à reinitialiser() : les ouvreurs ne lisent le menu que pendant ce temps.
    property bool _tenu: false
    // Sens du dernier passage : 1 pour une poussée, -1 pour un retour.
    property int sens: 1

    readonly property int niveaux: pile.length + 1
    readonly property var ouvreur: pile.length ? sommet : racine
    readonly property var lignes: lire(ouvreur.children.values, ouvreur.charge)
    readonly property bool aucuneAction: ouvreur.charge && !lignes[0].entree
    readonly property var enTete: pile.length ? { retour: true, texte: pile[pile.length - 1].texte }
                                              : { retour: false, texte: item ? Zone.nom(item) : "" }
    readonly property bool navigation: vueCourante.liste.auClavier
    readonly property alias courante: vueCourante
    readonly property alias sortante: vueSortante
    readonly property alias glissement: glisse
    readonly property alias fondu: croise

    signal fermer()

    focus: true
    implicitWidth: 70 * (Theme.space?.scale[0] ?? 0)
    implicitHeight: vueCourante.implicitHeight + 2 * (Theme.space?.scale[1] ?? 0)
    onOuvertChanged: if (ouvert) _tenu = true

    // Échap remonte d'un niveau ; à la racine, il n'est pas consommé et le cadre des popovers ferme le popover.
    Keys.onEscapePressed: event => event.accepted = remonter()

    // Ouvreur — QsMenuOpener qui dit quand son menu est arrivé.
    // Rôle : un menu DBusMenu se lit de façon asynchrone ; l'émission de children qui suit l'affectation du menu, dans
    // la même passe, ne compte pas ; la suivante, ou toute émission non vide, marque le menu chargé, même vide.
    // Entrées : menu, celui de QsMenuOpener. Sorties : charge, vrai une fois le menu arrivé ; children, celui de
    // QsMenuOpener. Erreurs : aucune ; un menu nul n'est jamais chargé. Dépendances : QsMenuOpener, Qt.callLater.
    component Ouvreur: QsMenuOpener {
        id: ouvreurMenu
        property bool charge: false
        property bool _arme: false
        onMenuChanged: {
            charge = false
            _arme = false
            if (menu) Qt.callLater(() => ouvreurMenu._arme = true)
        }
        onChildrenChanged: if (menu && (_arme || children.values.length > 0)) charge = true
    }

    Ouvreur { id: racine; menu: menu._tenu && menu.item ? menu.item.menu : null }
    Ouvreur { id: sommet; menu: menu.pile.length ? menu.pile[menu.pile.length - 1].entree : null }

    // lire — décrit les lignes affichées d'un niveau du menu.
    // Rôle : omet les séparateurs en tête, en fin et doublés ; sans ligne d'action, rend la seule ligne grisée
    // « Aucune action » une fois le menu chargé, une ligne d'attente vide avant.
    // Entrées : entrees, les QsMenuEntry du niveau ; charge, vrai une fois le menu arrivé.
    // Sortie : tableau d'objets {texte, separateur, actif, type, coche, enfants, icone, entree, attente}.
    // Erreurs : aucune. Dépendances : QsMenuButtonType.
    function lire(entrees, charge) {
        const sortie = []
        for (const e of entrees) {
            if (e.isSeparator) {
                if (sortie.length && !sortie[sortie.length - 1].separateur) sortie.push({ separateur: true, texte: "",
                    actif: false, type: "simple", coche: false, enfants: false, icone: "", entree: e, attente: false })
                continue
            }
            sortie.push({ texte: e.text, separateur: false, actif: e.enabled, enfants: e.hasChildren, icone: e.icon ?? "",
                          type: e.buttonType === QsMenuButtonType.CheckBox ? "case"
                              : e.buttonType === QsMenuButtonType.RadioButton ? "radio" : "simple",
                          coche: e.checkState === Qt.Checked, entree: e, attente: false })
        }
        if (sortie.length && sortie[sortie.length - 1].separateur) sortie.pop()
        if (sortie.length) return sortie
        return [{ texte: charge ? "Aucune action" : "", separateur: false, actif: false, type: "simple", coche: false,
                  enfants: false, icone: "", entree: null, attente: !charge }]
    }

    // figer — copie la page courante dans la page sortante, qui glisse ou s'efface pendant le passage.
    // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : vueCourante, vueSortante.
    function figer() {
        vueSortante.voulu = vueCourante.liste.currentIndex
        vueSortante.lignes = menu.lignes.slice()
        vueSortante.enTete = menu.enTete
        vueSortante.actif = true
    }

    // passer — lance le passage d'une page à l'autre dans le sens donné, puis place le curseur sur la première ligne
    // active de la nouvelle page. Entrée : s, 1 pour une poussée, -1 pour un retour. Sortie : aucune. Erreurs : aucune.
    // Dépendances : glisse, croise (Ressort.reprendre), vueCourante.
    function passer(s) {
        sens = s
        glisse.reprendre(1, 0)
        croise.reprendre(0, 0)
        vueCourante.premiere()
    }

    // pousser — affiche le sous-menu d'une entrée à enfants.
    // Entrée : entree, la QsMenuEntry. Sortie : aucune. Erreurs : aucune ; une entrée nulle ne fait rien.
    // Dépendances : figer, passer, DBusMenuItem.updateLayout (relecture du sous-menu).
    function pousser(entree) {
        if (!entree) return
        figer()
        pile = pile.concat([{ entree: entree, texte: entree.text }])
        entree.updateLayout?.()
        passer(1)
    }

    // remonter — revient au niveau parent.
    // Entrées : aucune. Sortie : vrai si un niveau a été quitté, faux à la racine. Erreurs : aucune.
    // Dépendances : figer, passer.
    function remonter() {
        if (!pile.length) return false
        figer()
        pile = pile.slice(0, -1)
        passer(-1)
        return true
    }

    // activer — action d'une ligne, au clic ou à Entrée.
    // Entrée : ligne, objet de lignes. Sortie : aucune ; fermer() est émis après une ligne simple.
    // Erreurs : aucune ; une ligne inactive, un séparateur ou la ligne d'attente ne font rien.
    // Dépendances : pousser, QsMenuEntry.triggered, DBusMenuItem.updateLayout.
    function activer(ligne) {
        if (!ligne.actif || ligne.separateur || !ligne.entree) return
        if (ligne.enfants) return pousser(ligne.entree)
        ligne.entree.triggered()
        if (ligne.type === "simple") return fermer()
        // Relecture complète après une case ou un radio : la case reste une case (bogue n° 1438).
        ligne.entree.updateLayout?.()
    }

    // reinitialiser — rend au contenu l'aspect d'un popover neuf : racine, aucun passage en cours, menu relâché.
    // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : glisse, croise, vueSortante, vueCourante.
    function reinitialiser() {
        pile = []
        _tenu = ouvert
        glisse.poser()
        croise.poser()
        vueSortante.actif = false
        vueCourante.liste.focusClavier = false
        vueCourante.premiere()
    }

    // Passage : glissement va de 1 à 0 (part du trajet qui reste) ; fondu de 0 à 1, en mouvement réduit seulement lu.
    Ressort {
        id: glisse
        transition: "navigate"
        cible: 0
        onMovingChanged: if (!moving && !croise.moving) vueSortante.actif = false
    }
    Ressort {
        id: croise
        transition: "navigate"
        nature: "fondu"
        cible: 1
        onMovingChanged: if (!moving && !glisse.moving) vueSortante.actif = false
    }

    // Page — en-tête et lignes d'un niveau du menu.
    // Entrées : lignes, voir lire ; enTete, {retour, texte} ; interactive, vrai pour la page courante.
    // Les délégués suivent le nombre de lignes, et non le tableau : un changement d'état (case cochée, ligne
    // réactivée) relit leurs propriétés sans les recréer, et la ligne courante reste sous le curseur. Quand le nombre
    // change, la ligne voulue reste courante si elle est active, sinon la première ligne active le devient.
    // Sorties : liste, la Liste ; apparition, le ressort du fondu des lignes ; voulu, indice de la ligne courante à
    // garder ; premiere(), qui place le curseur sur la première ligne active ; implicitHeight, qui suit les lignes.
    // Erreurs : aucune. Dépendances : menu (activer, remonter, pousser), Liste, Rangee.
    component Page: Item {
        id: page
        property var lignes: []
        property var enTete: ({ retour: false, texte: "" })
        property bool interactive: true
        property int voulu: 0
        readonly property alias liste: liste
        readonly property alias apparition: apparition
        readonly property bool colonneIcones: lignes.some(l => l.icone !== "")
        readonly property real hauteurLignes: lignes.reduce((h, l) => h + (l.separateur ? menu.hauteurFilet
                                                                                       : menu.hauteurLigne), 0)

        // premiere — place le curseur sur la première ligne active. Entrées : aucune. Sortie : aucune.
        // Erreurs : aucune ; sans ligne active, l'indice reste 0. Dépendances : lignes, liste.
        function premiere() {
            voulu = Math.max(0, lignes.findIndex(l => l.actif))
            liste.currentIndex = voulu
        }

        onLignesChanged: {
            const v = lignes[voulu]?.actif ? voulu : Math.max(0, lignes.findIndex(l => l.actif))
            if (liste.model !== lignes.length) liste.model = lignes.length
            liste.currentIndex = v
        }

        // pas — déplace le curseur au clavier vers la ligne active suivante ou précédente, en sautant séparateurs et
        // lignes désactivées. Entrée : d, 1 vers le bas, -1 vers le haut. Sortie : aucune. Erreurs : aucune ; au bout
        // de la liste, le curseur reste. Dépendances : liste (focusClavier, dnVue).
        function pas(d) {
            liste.focusClavier = true
            for (let i = liste.currentIndex + d; i >= 0 && i < lignes.length; i += d)
                if (lignes[i].actif) { liste.currentIndex = i; break }
            if (liste.currentItem) liste.dnVue.prendre(liste.currentItem)
        }

        width: menu.width
        implicitHeight: tete.height + hauteurLignes

        // En-tête : icône et nom de l'application à la racine, chevron de retour et libellé parent au-delà.
        Item {
            id: tete
            objectName: "enTete"
            width: parent.width
            height: menu.hauteurLigne + (Theme.space?.scale[0] ?? 0)

            RowLayout {
                anchors.fill: parent
                anchors.leftMargin: menu.marge
                anchors.rightMargin: menu.marge
                anchors.bottomMargin: Theme.space?.scale[0] ?? 0
                spacing: Theme.space?.scale[1] ?? 0

                Item {
                    visible: !page.enTete.retour
                    implicitWidth: Theme.icons?.sizes.default ?? 0
                    implicitHeight: implicitWidth

                    Image {
                        id: image
                        anchors.fill: parent
                        visible: false
                        source: menu.item?.icon ?? ""
                        sourceSize: Qt.size(parent.width * Math.ceil(Screen.devicePixelRatio),
                                            parent.height * Math.ceil(Screen.devicePixelRatio))
                        fillMode: Image.PreserveAspectFit
                    }
                    // Ombre seule : aucune colorisation, l'image reste telle que l'application l'a dessinée.
                    MultiEffect {
                        anchors.fill: image
                        source: image
                        shadowEnabled: true
                        shadowColor: Qt.rgba(0, 0, 0, 0.45)
                        shadowVerticalOffset: 1
                        shadowHorizontalOffset: 0
                        shadowBlur: 1.5 / blurMax
                    }
                }
                // Chevron de retour : celui des lignes à enfants, retourné.
                Icone {
                    visible: page.enTete.retour
                    nom: "go-next"
                    mirror: true
                    taille: Theme.icons?.sizes.dense ?? 0
                    couleur: Theme.color?.textSecondary ?? "transparent"
                }
                Texte {
                    Layout.fillWidth: true
                    text: page.enTete.texte
                    echelon: 2
                    moyen: true
                    elide: Text.ElideRight
                    color: Theme.color?.textEmphasis ?? "transparent"
                }
            }
            TapHandler {
                enabled: page.interactive && page.enTete.retour
                onTapped: menu.remonter()
            }
        }

        Liste {
            id: liste
            y: tete.height
            width: parent.width
            height: page.hauteurLignes
            focus: page.interactive
            interactive: false
            model: 0
            onCurrentIndexChanged: if (count) page.voulu = currentIndex
            // Les lignes paraissent en fondu à l'arrivée du menu ; la ligne d'attente ne se voit pas.
            opacity: apparition.value

            Ressort {
                id: apparition
                transition: "reveal"
                nature: "fondu"
                cible: page.lignes.length && !page.lignes[0].attente ? 1 : 0
            }

            // Ouvert à la souris, le popover retire le curseur que la Liste prend avec le focus.
            onActiveFocusChanged: if (activeFocus && !menu.auClavier) Qt.callLater(() => liste.focusClavier = false)
            Keys.onUpPressed: page.pas(-1)
            Keys.onDownPressed: page.pas(1)
            Keys.onRightPressed: event => {
                liste.focusClavier = true
                const l = page.lignes[liste.currentIndex]
                if (l?.enfants && l.actif) menu.pousser(l.entree)
                else event.accepted = false
            }
            Keys.onLeftPressed: event => {
                liste.focusClavier = true
                event.accepted = menu.remonter()
            }

            delegate: Rangee {
                id: rangee
                // Ligne lue à chaque changement d'état, sans recréer la rangée ; vide le temps d'un retrait.
                readonly property var modelData: page.lignes[index] ?? { texte: "", separateur: false, actif: false,
                    type: "simple", coche: false, enfants: false, icone: "", entree: null, attente: false }
                implicitHeight: modelData.separateur ? menu.hauteurFilet : menu.hauteurLigne
                enabled: modelData.actif
                // Une rangée désactivée ne suit pas le pointeur : elle ne devient jamais courante au survol.
                hoverEnabled: modelData.actif
                text: modelData.texte
                onActive: menu.activer(modelData)

                // Icône fournie par l'application, intacte ; la colonne est tenue dès qu'une ligne du niveau en a une.
                accessoire: page.colonneIcones && !modelData.separateur ? icone : null
                suffixe: modelData.enfants ? chevron : modelData.type === "case" ? caseLigne
                    : modelData.type === "radio" ? radioLigne : null

                Component {
                    id: icone
                    Item {
                        implicitWidth: Theme.icons?.sizes.dense ?? 0
                        implicitHeight: implicitWidth
                        Image {
                            anchors.fill: parent
                            source: rangee.modelData.icone
                            sourceSize: Qt.size(width * Math.ceil(Screen.devicePixelRatio),
                                                height * Math.ceil(Screen.devicePixelRatio))
                            fillMode: Image.PreserveAspectFit
                        }
                    }
                }
                Component {
                    id: chevron
                    Icone { nom: "go-next"; taille: Theme.icons?.sizes.dense ?? 0; couleur: rangee.fondIcone.value }
                }
                // Case et radio : l'état suit la relecture du menu ; un clic passe par la rangée.
                Component {
                    id: caseLigne
                    Case {
                        checked: rangee.modelData.coche
                        checkable: false
                        focusPolicy: Qt.NoFocus
                        onClicked: rangee.clicked()
                    }
                }
                Component {
                    id: radioLigne
                    Radio {
                        checked: rangee.modelData.coche
                        checkable: false
                        autoExclusive: false
                        focusPolicy: Qt.NoFocus
                        onClicked: rangee.clicked()
                    }
                }

                // Filet d'un séparateur, au milieu de sa hauteur, en retrait du bord comme le contenu.
                Separateur {
                    visible: rangee.modelData.separateur
                    x: menu.marge
                    width: rangee.width - 2 * menu.marge
                    anchors.verticalCenter: parent.verticalCenter
                }
            }
        }
    }

    Item {
        anchors.fill: parent
        anchors.topMargin: Theme.space?.scale[1] ?? 0
        clip: true
        opacity: menu.fonduContenu

        // Page courante : vivante, elle suit le niveau affiché. Elle entre du côté du sens du passage.
        Page {
            id: vueCourante
            objectName: "courante"
            lignes: menu.lignes
            enTete: menu.enTete
            x: menu.sens * glisse.value * menu.width
            opacity: Theme.mouvementReduit ? croise.value : 1
        }

        // Page sortante : copie figée de la page quittée, sans clic ni focus, visible le temps du passage.
        Page {
            id: vueSortante
            objectName: "sortante"
            property bool actif: false
            interactive: false
            visible: actif
            x: Theme.mouvementReduit ? 0 : vueCourante.x - menu.sens * menu.width
            opacity: Theme.mouvementReduit ? 1 - croise.value : 1
            onActifChanged: if (!actif) lignes = []

            // Bouclier : la page qui sort ne reçoit ni clic ni survol.
            MouseArea { anchors.fill: parent; hoverEnabled: true; acceptedButtons: Qt.AllButtons }
        }
    }
}
