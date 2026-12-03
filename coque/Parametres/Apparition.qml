import QtQuick
import "../Theme"

// Apparition — bloc d'une page des Paramètres qui paraît et disparaît avec la présence de ce qu'il règle.
// Rôle : une carte dont le matériel peut manquer (écran réglable, clavier rétroéclairé) n'apparaît pas d'un saut quand
// ce matériel est repéré ou retiré à chaud : sa hauteur se déplie de zéro à celle de son contenu, et son opacité la
// suit, sur le ressort reveal, comme une section Depliable (D296, L2-88). Le bloc est découpé tant qu'il bouge et
// caché replié, si bien qu'une carte absente ne prend aucune place et ne reçoit ni clic ni focus. À la construction,
// le ressort est posé sur sa cible : une page ouverte sur une machine qui a le matériel montre la carte sans animation.
// Entrées : montre, vrai si le contenu doit paraître ; contenu, propriété par défaut : les éléments déclarés dans
// l'Apparition, posés en colonne à la largeur du bloc.
// Sorties : progression, de 0 (caché) à 1 (montré), lue par les essais ; colonne, la colonne du contenu.
// Erreurs : aucune ; avant le chargement des tokens, le ressort se pose d'un coup.
// Dépendances : Theme (Ressort, transition reveal ; le mouvement réduit pose le ressort d'un coup).
Item {
    id: apparition

    property bool montre: false
    default property alias contenu: colonne.data
    readonly property real progression: ressort.value
    readonly property alias colonne: colonne

    implicitHeight: colonne.implicitHeight * progression
    height: implicitHeight
    opacity: progression
    visible: progression > 0
    clip: ressort.moving

    Column { id: colonne; width: apparition.width }
    Ressort { id: ressort; transition: "reveal"; cible: apparition.montre ? 1 : 0 }
    Component.onCompleted: ressort.poser()
}
