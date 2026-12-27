import QtQuick
import QtQuick.Layouts
import Quickshell
import Quickshell.Wayland
import "../Theme"
import "../Reseau"
import "../Bluetooth"
import "../Audio"
import "../Energie"
import "../Partage"
import "../ZoneEtat"

// Barre — barre système de DuneI, posée en haut de chaque écran (L2-08, L2-09).
// Rôle : fenêtre de calque transparente, haute de layout.systemBarHeight (28 px), qu'elle réserve en haut de l'écran ;
// à gauche le logo et l'horloge, à droite les indicateurs, au centre rien. Aucun fond ni capsule : les éléments se
// posent sur le bureau. Le masque de saisie ne couvre que le logo, la rangée des icônes tierces, la cloche, les
// indicateurs partage, batterie, réseau, Bluetooth et audio, l'interrupteur jour/nuit et l'entrée des réglages, seuls éléments
// cliquables : partout ailleurs les clics traversent la barre jusqu'au bureau. Elle ne prend jamais le focus clavier.
// Elle porte le popover du réseau, ceux du Bluetooth, du son, de l'énergie et des partages d'écran, chacun ancré sous son indicateur et rendu
// par la fenêtre unique HotePopovers, qui rend aussi le menu de chaque icône tierce (PopoverZone, porté par la rangée).
// Entrées : modelData, l'écran que lui donne le Variants de la coque ; panneau, le panneau des notifications
// (FenetrePanneau) que sa cloche ouvre et dont elle lit l'attente, null par défaut (coques d'essai) ; sourceZone, la
// liste JS des éléments SystemTrayItem de la zone d'état (forme de EtatZone.elements), null par défaut : la rangée
// des icônes tierces est alors vide et la barre ne touche jamais SystemTray (seule la coque principale la renseigne).
// Sorties : une fenêtre de calque au namespace « dunei-barre » (floutée par les règles de calque générées) ;
// rangeeZone, la rangée des icônes tierces (RangeeZone), posée avant la cloche et couverte par le masque (icônes seules, filet exclu : ses pixels laissent passer les clics).
// Erreurs : sans jeton de thème, les éléments restent invisibles (voir chacun), et la fenêtre n'est pas montrée tant
// que sa hauteur n'est pas lue : une fenêtre de calque de hauteur nulle, ancrée en haut seulement, serait refusée.
// Dépendances : quickshell ≥ 0.3 (PanelWindow, Region, WlrLayershell), QtQuick.Layouts, indicateurs du module
// Barre (Logo, Horloge, Partage, Notifications, Batterie, JourNuit, Reseau, Vpn, Bluetooth, Audio, Parametres), PopoverReseau
// (module Reseau), RangeeZone (module Barre), IconeTierce (module ZoneEtat), PopoverBluetooth (module Bluetooth), PopoverAudio (module Audio),
// PopoverEnergie (module Energie), PopoverPartage (module Partage), HotePopovers, Theme.
PanelWindow {
    id: barre

    required property var modelData
    property QtObject panneau: null
    property var sourceZone: null
    readonly property alias rangeeZone: zone

    // Marge de la rangée au bord de l'écran, en pixels logiques.
    readonly property int marge: 10

    screen: modelData
    anchors { top: true; left: true; right: true }
    implicitHeight: Theme.layout?.systemBarHeight ?? 0
    exclusiveZone: implicitHeight
    visible: implicitHeight > 0
    color: "transparent"
    // Masque de saisie posé sur chaque élément cliquable (voir l'en-tête), leurs coordonnées cumulées rangée par
    // rangée (D100). Un élément cliquable absent du masque ne reçoit aucun clic réel : le compositeur le laisse passer
    // au bureau (le logo, recette 1 de L2-23) : une Region qui nomme un item ne suit que ses déplacements dans son parent, et l'apparition
    // d'une icône à leur droite (le réseau au lancement ou au réveil) faisait glisser la rangée sans déplacer le
    // masque, laissé sur l'icône voisine. Invisible (matériel absent), l'indicateur sort de la rangée (un Item
    // invisible n'y occupe plus de place) : sa région est alors mise à zéro, pour ne pas intercepter les clics du
    // bureau à la position qu'il garde.
    mask: Region {
        x: rangee.x + droite.x + jourNuit.x
        y: rangee.y + droite.y + jourNuit.y
        width: jourNuit.width
        height: jourNuit.height

        Region {
            x: rangee.x + droite.x + reseau.x
            y: rangee.y + droite.y + reseau.y
            width: reseau.visible ? reseau.width : 0
            height: reseau.height
        }
        Region {
            x: rangee.x + droite.x + bluetooth.x
            y: rangee.y + droite.y + bluetooth.y
            width: bluetooth.visible ? bluetooth.width : 0
            height: bluetooth.height
        }
        Region {
            x: rangee.x + droite.x + audio.x
            y: rangee.y + droite.y + audio.y
            width: audio.visible ? audio.width : 0
            height: audio.height
        }
        Region {
            x: rangee.x + droite.x + batterie.x
            y: rangee.y + droite.y + batterie.y
            width: batterie.visible ? batterie.width : 0
            height: batterie.height
        }
        Region {
            x: rangee.x + droite.x + zone.x
            y: rangee.y + droite.y + zone.y
            width: zone.visible ? zone.largeurIcones : 0
            height: zone.height
        }
        Region {
            x: rangee.x + droite.x + maj.x
            y: rangee.y + droite.y + maj.y
            width: maj.visible ? maj.width : 0
            height: maj.height
        }
        Region {
            x: rangee.x + droite.x + partage.x
            y: rangee.y + droite.y + partage.y
            width: partage.visible ? partage.width : 0
            height: partage.height
        }
        Region {
            x: rangee.x + droite.x + cloche.x
            y: rangee.y + droite.y + cloche.y
            width: cloche.visible ? cloche.width : 0
            height: cloche.height
        }
        Region {
            x: rangee.x + droite.x + parametres.x
            y: rangee.y + droite.y + parametres.y
            width: parametres.visible ? parametres.width : 0
            height: parametres.height
        }
        Region {
            x: rangee.x + gauche.x + logo.x
            y: rangee.y + gauche.y + logo.y
            width: logo.visible ? logo.width : 0
            height: logo.height
        }
    }
    WlrLayershell.namespace: "dunei-barre"
    WlrLayershell.keyboardFocus: WlrKeyboardFocus.None

    RowLayout {
        id: rangee
        anchors { fill: parent; leftMargin: barre.marge; rightMargin: barre.marge }
        spacing: 0

        RowLayout {
            id: gauche
            Layout.alignment: Qt.AlignLeft | Qt.AlignVCenter
            spacing: Theme.space?.scale[1] ?? 0

            Logo { id: logo }
            Horloge {}
        }

        Item { Layout.fillWidth: true }

        RowLayout {
            id: droite
            Layout.alignment: Qt.AlignRight | Qt.AlignVCenter
            spacing: Theme.space?.scale[1] ?? 0

            RangeeZone { id: zone; source: barre.sourceZone ?? [] }
            Maj { id: maj }
            Partage {
                id: partage
                onOuvertChanged: popoverPartage.ouvert = ouvert
            }
            Notifications { id: cloche; panneau: barre.panneau; barre: barre }
            Batterie {
                id: batterie
                onOuvertChanged: popoverEnergie.ouvert = ouvert
            }
            JourNuit { id: jourNuit; ecran: barre.screen?.name ?? "" }
            Reseau {
                id: reseau
                onOuvertChanged: popoverReseau.ouvert = ouvert
            }
            Vpn {}
            Bluetooth {
                id: bluetooth
                onOuvertChanged: popoverBluetooth.ouvert = ouvert
            }
            Audio {
                id: audio
                onOuvertChanged: popoverAudio.ouvert = ouvert
            }
            Parametres { id: parametres }
        }
    }

    // Popover du réseau, sous l'indicateur. « ouvert » s'affecte dans les deux sens (voir Overlay) : l'indicateur
    // l'ouvre et le ferme, et toute fermeture du popover (Échap, clic à l'extérieur, action) rend la main à
    // l'indicateur. La fenêtre hôte associe la barre à sa prise du clavier : un clic sur l'indicateur ne lève pas la
    // prise et ferme le popover par l'indicateur, au lieu de le fermer à l'appui puis de le rouvrir au relâchement.
    PopoverReseau {
        id: popoverReseau
        heberge: true
        ancre: reseau
        onFerme: reseau.ouvert = false
    }

    // Popover du Bluetooth, accroché comme celui du réseau (voir ci-dessus).
    PopoverBluetooth {
        id: popoverBluetooth
        heberge: true
        ancre: bluetooth
        onFerme: bluetooth.ouvert = false
    }

    // Popover du son, accroché comme celui du réseau (voir ci-dessus).
    PopoverAudio {
        id: popoverAudio
        heberge: true
        ancre: audio
        onFerme: audio.ouvert = false
    }

    // Popover de l'énergie, accroché comme celui du réseau (voir ci-dessus).
    PopoverEnergie {
        id: popoverEnergie
        heberge: true
        ancre: batterie
        onFerme: batterie.ouvert = false
    }

    // Popover des partages d'écran, accroché comme celui du réseau (voir ci-dessus).
    PopoverPartage {
        id: popoverPartage
        heberge: true
        ancre: partage
        onFerme: partage.ouvert = false
    }

    // Fenêtre unique qui porte le cadre et le contenu de ces cinq popovers (D109), puis de ceux des icônes tierces,
    // un par icône, créés et détruits avec elle par la rangée (L2-15).
    HotePopovers {
        barre: barre
        popovers: [popoverReseau, popoverBluetooth, popoverAudio, popoverEnergie, popoverPartage].concat(zone.popovers)
    }
}
