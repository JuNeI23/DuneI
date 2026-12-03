import QtQuick
import "../Theme"
import "../ZoneEtat"

// RangeeZone — rangée des icônes d'applications tierces dans la barre système, suivie de son filet (L2-15).
// Rôle : pose une IconeTierce par élément de la zone d'état, de gauche à droite dans leur ordre d'arrivée, puis un
// filet de 1 × 14 px qui la sépare de la cloche (Theme.texteBureau à 35 %, 4 px de part et d'autre en plus du pas des
// indicateurs). La largeur de chaque icône et de son espacement suit sa présence : une arrivée ou un départ glisse
// sans saut, et le filet paraît avec la première icône et disparaît avec la dernière. Rangée vide : l'item est
// invisible, donc absent de la mise en page et la cloche garde sa place d'avant la fonctionnalité. Un Repeater lié à
// un tableau recrée tous ses délégués au moindre changement ; la rangée tient donc un ListModel synchronisé avec la
// source, où seule la nouvelle icône est ajoutée et où un élément disparu est marqué « partant » puis retiré quand
// sa présence est retombée à 0.
// Entrées : source, liste JS d'éléments SystemTrayItem (forme de EtatZone.elements), vide par défaut.
// Chaque délégué porte le PopoverZone de son icône (un Overlay par icône, créé et détruit avec elle) : le partage
// du ListModel évite qu'une arrivée recrée les popovers déjà là, et le marquage « partant » ferme le menu dès le
// départ de l'élément, avant le fondu et la destruction.
// Sorties : popovers, la liste des PopoverZone des icônes, à ajouter à celle de HotePopovers ; vide, vrai sans aucune icône ; largeurIcones, la largeur des icônes sans le filet ; presenceMax, la plus grande présence des icônes (0 à 1) ; icones, le
// Repeater, lu par les essais (chaque délégué expose icone et popover) ; filet, l'Item du filet.
// Erreurs : sans jeton de thème, les cotes sont nulles et rien ne s'affiche.
// Dépendances : Theme (space, texteBureau), IconeTierce et PopoverZone (module ZoneEtat).
Item {
    id: zone

    property var source: []
    property real presenceMax: 0
    // Popovers des icônes, dans leur ordre ; écrit par les délégués seuls, à leur création et à leur destruction.
    property var popovers: []
    readonly property bool vide: modele.count === 0
    readonly property alias icones: icones
    readonly property alias filet: filet
    // Largeur des seules icônes, filet exclu : c'est elle que couvre le masque de saisie de la barre.
    readonly property real largeurIcones: ligne.implicitWidth - emplacementFilet.width

    // Marge du filet de chaque côté, en pixels logiques, en plus du pas des indicateurs.
    readonly property int margeFilet: 4
    readonly property real pas: Theme.space?.scale[1] ?? 0

    visible: !vide
    implicitWidth: ligne.implicitWidth
    implicitHeight: 24

    // synchroniser — aligne le modèle sur la source : ajoute à la fin chaque élément nouveau et marque « partant »
    // chaque entrée dont l'élément a disparu (nul compris, un élément détruit n'est plus lisible).
    // Entrées : aucune (lit source). Sortie : aucune. Erreurs : aucune. Dépendances : modele.
    function synchroniser() {
        const presents = source ?? []
        const connus = []
        for (let i = 0; i < modele.count; i++) {
            const e = modele.get(i)
            if (!e.partant && !presents.includes(e.item)) modele.setProperty(i, "partant", true)
            else if (!e.partant) connus.push(e.item)
        }
        for (const it of presents) if (!connus.includes(it)) modele.append({ item: it, partant: false })
    }

    // recalculer — recompte la plus grande présence des icônes, d'où dépend le filet.
    // Entrées : aucune. Sortie : aucune (écrit presenceMax). Erreurs : aucune. Dépendances : icones.
    function recalculer() {
        let m = 0
        for (let i = 0; i < icones.count; i++) m = Math.max(m, icones.itemAt(i)?.icone.presence ?? 0)
        presenceMax = m
    }

    // retirerEteints — retire du modèle chaque entrée partante dont l'icône est déjà éteinte (présence sous 0,01).
    // Rôle : un élément parti entre sa création et la première image de son arrivée garde une présence à 0, qui ne
    // change plus : sans ce retrait, son délégué, son PopoverZone et son MenuZone resteraient. Appelée par
    // Qt.callLater, jamais pendant la boucle de synchroniser, dont elle décalerait les indices.
    // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : modele, icones.
    function retirerEteints() {
        for (let i = modele.count - 1; i >= 0; i--)
            if (modele.get(i).partant && (icones.itemAt(i)?.icone.presence ?? 0) < 0.01) modele.remove(i)
    }

    onSourceChanged: synchroniser()
    Component.onCompleted: synchroniser()

    ListModel { id: modele }

    Row {
        id: ligne
        spacing: 0

        Repeater {
            id: icones
            model: modele
            onCountChanged: Qt.callLater(zone.recalculer)

            Item {
                id: delegue
                required property int index
                required property var item
                required property bool partant
                readonly property alias icone: icone
                // Image de l'élément tant qu'il vit : un départ la garde quand Quickshell détruit l'élément.
                readonly property string vivante: item?.icon ?? ""
                property string derniere: ""
                onVivanteChanged: if (item) derniere = vivante
                width: (icone.taille + zone.pas) * icone.presence
                height: zone.implicitHeight

                readonly property alias popover: popover
                // Un élément qui part ferme d'abord son menu, dès le marquage, sans attendre la fin du fondu. Déjà éteint
                // (parti avant la première image de son arrivée), il est retiré sans attendre une présence qui ne
                // changera plus.
                onPartantChanged: if (partant) {
                    icone.ouvert = false
                    if (icone.presence < 0.01) Qt.callLater(zone.retirerEteints)
                }
                Component.onCompleted: {
                    derniere = vivante
                    zone.popovers = zone.popovers.concat([popover])
                }
                // Le popover quitte la liste avant sa destruction ; encore ouvert (rangée détruite d'un bloc), il se
                // ferme d'abord, pour ne laisser ni registre ni cadre orphelin.
                Component.onDestruction: {
                    if (popover.ouvert) popover.ouvert = false
                    zone.popovers = zone.popovers.filter(o => o !== popover)
                }

                IconeTierce {
                    id: icone
                    anchors.verticalCenter: parent.verticalCenter
                    item: delegue.item
                    partant: delegue.partant
                    sourceRepli: delegue.derniere
                    // « ouvert » s'affecte dans les deux sens, comme pour les indicateurs de la barre (voir Barre.qml).
                    onOuvertChanged: popover.ouvert = ouvert
                    onPresenceChanged: {
                        zone.recalculer()
                        if (partant && presence < 0.01) modele.remove(delegue.index)
                    }
                }

                // Menu de l'élément, sous son icône, rendu par le cadre des popovers de la barre (HotePopovers).
                PopoverZone {
                    id: popover
                    item: delegue.item
                    ancre: icone
                    onFerme: icone.ouvert = false
                }
            }
        }

        Item {
            id: emplacementFilet
            width: (zone.margeFilet * 2 + 1) * zone.presenceMax
            height: zone.implicitHeight

            Rectangle {
                id: filet
                x: zone.margeFilet
                anchors.verticalCenter: parent.verticalCenter
                width: 1
                height: 14
                color: Theme.texteBureau
                opacity: 0.35 * zone.presenceMax
            }
        }
    }
}
