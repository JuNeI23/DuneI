import QtQuick
import QtQuick.Layouts
import "../Theme"
import "../Partage"

// Partage — témoin d'un partage d'écran en cours (L3-02).
// Rôle : paraît tant qu'une application reçoit l'image d'un écran, d'une fenêtre ou d'une zone par le portail, que le
// choix ait été fait dans la coque ou dans la fenêtre de secours (EtatPartage.partages). Il paraît et disparaît en fondu
// et en échelle au ressort « state », sa largeur suivant sa présence pour que les icônes voisines glissent sans saut ;
// le mouvement réduit ne garde que le fondu. Un clic bascule « ouvert », auquel la barre accroche PopoverPartage.
// Entrées : ouvert (hérité d'ElementBarre), vrai tant que le popover est ouvert. Sorties : clicked ; presence, la part
// d'apparition (0 à 1), lue par les essais. Erreurs : aucune ; sans partage, l'élément quitte la rangée.
// Dépendances : ElementBarre, Ressort, EtatPartage.
ElementBarre {
    id: temoin

    readonly property bool actif: EtatPartage.partages.length > 0
    readonly property real presence: fondu.value

    cliquable: true
    onClicked: ouvert = !ouvert
    icone: actif || fondu.value > 0 ? "screen-shared" : ""
    opacity: fondu.value
    scale: 0.5 + 0.5 * echelle.value
    Layout.preferredWidth: implicitWidth * largeur.value

    Ressort { id: fondu; transition: "state"; nature: "fondu"; cible: temoin.actif ? 1 : 0 }
    Ressort { id: echelle; transition: "state"; cible: fondu.cible }
    Ressort { id: largeur; transition: "state"; cible: fondu.cible }
}
