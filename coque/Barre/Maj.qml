import QtQuick
import QtQuick.Layouts
import Quickshell
import Quickshell.Hyprland
import "../Theme"
import "../Maj"

// Maj — avis « N mises à jour prêtes » de la barre (L2-38).
// Rôle : dit, sans qu'on lance rien, que des paquets préchargés attendent dunei-maj, selon la règle d'EtatMaj (un
// paquet sensible, ou le délai des jetons [maj] passé depuis la dernière mise à jour complète). Le glyphe « package »
// porte la pastille de la cloche (PastilleCloche, mêmes jetons [cloche], « 99+ » au-delà de 99, jamais de boule).
// L'élément paraît et disparaît en fondu et en échelle au ressort « state », sa largeur suivant sa présence pour que
// les icônes voisines glissent sans saut ; le mouvement réduit ne garde que le fondu. Un clic ramène le terminal de
// dunei-maj s'il est ouvert (focus par son adresse : Hyprland saute sur son bureau), sinon le lance, flottant et
// centré par la règle « fenetre-maj » de regles.lua. Aucun popover, donc aucune descente d'icône.
// Entrées : etat, l'objet à l'interface d'EtatMaj (visible, nombre), EtatMaj par défaut ; fenetres, liste de
// HyprlandToplevel (ou d'objets de même forme : address, wayland.appId), Hyprland.toplevels par défaut ; lanceur,
// fonction qui reçoit la commande (tableau d'arguments), Quickshell.execDetached par défaut ; envoyeur, fonction qui
// reçoit une expression hl.dsp, Hyprland.dispatch par défaut. Les essais remplacent les trois dernières.
// Sorties : presence, la part d'apparition (0 à 1) ; pastille, la PastilleCloche ; adresse, celle du terminal ouvert,
// « » sans lui ; commande, celle du lancement ; lus par les essais.
// Erreurs : aucune ; uwsm écrit l'échec d'un lancement dans son journal.
// Dépendances : ElementBarre, PastilleCloche, Ressort, EtatMaj, Quickshell (execDetached), Quickshell.Hyprland
// (toplevels, dispatch, API Lua hl.dsp ≥ 0.56), uwsm, kitty, dunei-maj (option --attendre).
ElementBarre {
    id: maj

    property QtObject etat: EtatMaj
    property var fenetres: Hyprland.toplevels.values
    property var lanceur: commande => Quickshell.execDetached(commande)
    property var envoyeur: expression => Hyprland.dispatch(expression)
    readonly property real presence: fondu.value
    readonly property alias pastille: pastille
    readonly property string adresse: fenetres.find(t => (t.wayland?.appId || t.lastIpcObject?.class) === "dunei-maj")
                                          ?.address ?? ""
    readonly property var commande: ["uwsm", "app", "--", "kitty", "-1", "--class", "dunei-maj", "-e", "dunei-maj",
                                     "--attendre"]

    cliquable: true
    // Le glyphe reste posé pendant le fondu de sortie ; sans lui, l'élément quitte la rangée (ElementBarre).
    icone: etat.visible || fondu.value > 0 ? "software-update-available" : ""
    opacity: fondu.value
    scale: 0.5 + 0.5 * echelle.value
    Layout.preferredWidth: implicitWidth * largeur.value

    Ressort { id: fondu; transition: "state"; nature: "fondu"; cible: maj.etat.visible ? 1 : 0 }
    Ressort { id: echelle; transition: "state"; cible: fondu.cible }
    Ressort { id: largeur; transition: "state"; cible: fondu.cible }

    // Clic : focus du terminal ouvert, bureau compris, sinon lancement dans sa propre unité systemd.
    onClicked: adresse !== "" ? envoyeur(`hl.dsp.focus({ window = "address:0x${adresse.replace(/^0x/, "")}" })`)
                              : lanceur(commande)

    PastilleCloche {
        id: pastille
        parent: maj.cadreIcone
        nombre: maj.etat.visible ? maj.etat.nombre : 0
        couleur: maj.couleurRessort.value
    }
}
