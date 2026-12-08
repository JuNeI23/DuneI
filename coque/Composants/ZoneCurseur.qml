import QtQuick
import "../Theme"
import "etats.js" as Etats

// ZoneCurseur — plaque du curseur posée derrière un contrôle isolé, qui n'a ni rangée ni plaque naturelle.
// Rôle : depuis que l'anneau de focus a disparu (L2-73), un contrôle seul (un interrupteur d'en-tête, un bouton texte
// comme « Actualiser ») montrerait son focus clavier par rien. La zone enveloppe ce contrôle et suit le curseur de sa
// vue (Etat.suitCurseur) : survolée, ou quand le contrôle a le focus clavier (visualFocus, ou activeFocus pour un
// simple Item atteint à la tabulation), et tant que le contrôle est actif (enabled : un contrôle désactivé ne prend
// jamais le curseur), elle prend le curseur et peint derrière lui la marque P2 de l'Etat (L2-32), la plaque neutre K2
// (le gris de survol de la sélection inactive), sans ombre, au rayon radius.control, débordant de marge autour du
// contrôle sans changer sa mise en page. La plaque paraît et s'efface au ressort des états ; hors du curseur, elle est
// transparente. Un contrôle allumé y garde son accent, sans inversion ; un contenu qui peint son propre texte prend
// etat.texte (le texte de l'état), et une icône qui le demande (peintIcone) prend etat.icone, la seule touche d'accent
// (color.accentStandalone) sous le curseur.
// Entrées : le contrôle, déclaré comme unique enfant (cible) : la zone l'adopte et il la remplit ; marge, débord de la
// plaque autour du contrôle, space.scale[0] par défaut ; marque, vrai par défaut : faux, la zone n'est plus qu'une
// enveloppe neutre, qui ne prend jamais le curseur et ne peint rien, et le contrôle garde son propre survol (les
// popovers, où Nicolas a refusé la plaque autour des glyphes et des jauges, recette de L2-73 ; toute jauge, dont la
// plaque débordait de la barre, recette de L2-97) ; peintIcone, faux par défaut : vrai pour un contenu qui lit
// etat.icone (« Actualiser ») ; sans lui, le ressort de l'icône ne démarre jamais (sobriété, D80) ; survolable, vrai
// par défaut : faux, le survol de la souris ne donne plus le curseur à la zone, qui garde sa marque au focus clavier
// (« Actualiser » pendant la recherche Wi-Fi).
// Sorties : etat, l'Etat de la plaque (couleurs, texte, icone si peintIcone, sousCurseur) ; hovered, visualFocus,
// down (down du contrôle, ou pressed pour un gabarit qui n'a pas down, comme T.Slider), lus par l'Etat ; plaque, le
// rectangle peint, lu par les essais.
// Taille : la taille implicite du contrôle ; posée par l'appelant (largeur d'une mise en page), elle s'impose au
// contrôle.
// Erreurs : aucune ; sans contrôle, la zone est nulle et ne prend jamais le focus.
// Dépendances : Etat, VueCurseur (par Etat), Theme (space, radius), etats.js (cran, herite).
Item {
    id: zone

    default property Item cible
    property real marge: Theme.space?.scale[0] ?? 0
    property bool marque: true
    property bool peintIcone: false
    property bool survolable: true
    readonly property alias etat: etat
    readonly property alias plaque: plaque
    readonly property bool actif: marque && (cible?.enabled ?? false)
    readonly property bool hovered: survol.hovered && actif && survolable
    readonly property bool visualFocus: actif && (cible.visualFocus ?? cible.activeFocus)
    readonly property bool down: actif && (cible?.down ?? cible?.pressed) === true

    implicitWidth: cible?.implicitWidth ?? 0
    implicitHeight: cible?.implicitHeight ?? 0

    // adopter — fait du contrôle déclaré un enfant visuel de la zone, au-dessus de la plaque, qu'il remplit.
    // Entrées : aucune (cible). Sortie : aucune. Erreurs : aucune ; sans cible, rien. Dépendances : cible.
    onCibleChanged: if (cible) { cible.parent = zone; cible.anchors.fill = zone }

    HoverHandler { id: survol }
    Etat {
        id: etat
        controle: zone
        role: Etats.cran(Etats.herite(zone, "dnRole", "surfaceWindow"))
        suitCurseur: true
        peintIcone: zone.marque && zone.peintIcone
        fondReposTransparent: true
        fondSurvolTransparent: true
    }
    Rectangle {
        id: plaque
        anchors.fill: parent
        anchors.margins: -zone.marge
        radius: Theme.radius?.control ?? 0
        color: etat.fond
    }
}
