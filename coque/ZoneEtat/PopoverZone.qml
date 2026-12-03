import QtQuick
import "../Composants"

// PopoverZone — popover du menu d'une application tierce, sous son icône dans la barre (L2-15).
// Rôle : un Overlay contextuel hébergé par CadrePopovers (heberge), exclusif comme les autres popovers de la barre
// (D108), qui se ferme au départ du pointeur sauf tant que le clavier navigue dans le menu (retenu). Son contenu est
// un MenuZone : en-tête de l'application, lignes du menu DBusMenu et sous-menus en pile. Échap remonte d'un niveau ;
// à la racine, le cadre des popovers le reçoit et ferme le popover. Un clic sur une ligne simple ferme le popover.
// Entrées : item, le SystemTrayItem ; ancre, l'icône de la barre ; ouvert, à affecter (voir Overlay) ; auClavier,
// vrai quand l'ouverture vient du clavier : le menu garde alors le curseur.
// Sorties : menu, le MenuZone construit (null tant qu'il ne l'est pas, ou une fois détruit), lu par les essais ;
// ferme(), voir Overlay.
// Erreurs : aucune ; sans élément, le menu ne montre que sa ligne d'attente.
// Dépendances : Overlay (famille contextuel, hébergé), MenuZone.
Overlay {
    id: popover

    property var item: null
    property bool auClavier: false
    // Écrit par le menu seul, à sa construction et à sa destruction.
    property Item menu: null

    famille: "contextuel"
    exclusif: true
    heberge: true
    fermeAuDepart: true
    retenu: menu !== null && menu.navigation

    MenuZone {
        id: contenu
        item: popover.item
        ouvert: popover.ouvert
        auClavier: popover.auClavier
        onFermer: popover.ouvert = false
        Component.onCompleted: popover.menu = contenu
        Component.onDestruction: if (popover.menu === contenu) popover.menu = null
    }
}
