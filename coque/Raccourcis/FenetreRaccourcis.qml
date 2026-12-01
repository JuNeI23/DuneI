import QtQuick
import Quickshell
import Quickshell.Hyprland

// FenetreRaccourcis — porteur de la fenêtre de calque de l'aide-mémoire des raccourcis (L2-28).
// Rôle : choisit l'écran de l'aide-mémoire, celui qui a le focus à chaque ouverture, et crée une seule fois la fenêtre
// de calque (CalqueRaccourcis) qui le dessine. L'état (ouvert, groupes) vit dans le singleton EtatRaccourcis. Si
// l'écran de l'aide-mémoire disparaît pendant qu'il est ouvert, il se referme.
// Aucun arbitrage avec les autres calques : la prise du clavier de l'aide-mémoire lève celle du panneau des
// notifications, d'un popover ou du menu de déconnexion, qui se ferment comme à un clic dehors (fiche, « Autres
// calques ouverts »).
// Entrées : ecrans, les écrans présents (Quickshell.screens), remplaçable par une coque d'essai ; fenetree, vrai par
// défaut : faux, la fenêtre de calque n'est pas construite (coque d'essai sous offscreen, qui n'en a pas).
// Sorties : ecran, l'écran de l'aide-mémoire.
// Erreurs : aucune ; sans écran connu, Quickshell pose la fenêtre sur l'écran par défaut ; un calque indisponible est
// journalisé par console.warn.
// Dépendances : quickshell ≥ 0.3 (Scope, Hyprland.focusedMonitor), EtatRaccourcis, CalqueRaccourcis.
Scope {
    id: racine

    property var ecrans: Quickshell.screens
    property var ecran: null
    property bool fenetree: true
    readonly property bool ouvert: EtatRaccourcis.ouvert

    // ecranActif — l'écran qui a le focus selon Hyprland, ou le premier écran présent.
    // Entrées : aucune. Sortie : un écran de ecrans, ou null s'il n'y en a aucun. Erreurs : aucune.
    // Dépendances : ecrans, Hyprland.focusedMonitor.
    function ecranActif() {
        const liste = Array.from(ecrans ?? [])
        return liste.find(s => s.name === Hyprland.focusedMonitor?.name) ?? liste[0] ?? null
    }

    // L'écran n'est choisi qu'à l'ouverture : il ne change jamais pendant que la forme est sortie.
    onOuvertChanged: if (ouvert) ecran = ecranActif()
    // L'écran de l'aide-mémoire a disparu : absent de la liste, ou déjà détruit (la référence est alors nulle).
    onEcransChanged: if (ouvert && (!ecran || !Array.from(ecrans).includes(ecran))) EtatRaccourcis.fermer()

    // La fenêtre de calque vit dans son propre fichier, créé à la demande : sous la plateforme offscreen, le type
    // PanelWindow ne se compile même pas, et le nommer ici rendrait ce fichier inchargeable par les coques d'essai.
    // L'écran est posé avant la création, pour que la surface ne soit pas recréée à la première ouverture.
    Component.onCompleted: {
        ecran = ecranActif()
        if (!fenetree) return
        const c = Qt.createComponent("CalqueRaccourcis.qml")
        if (c.status === Component.Ready) c.createObject(racine, { racine: racine })
        else console.warn("raccourcis : calque indisponible : " + c.errorString())
    }
}
