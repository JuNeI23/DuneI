import QtQuick
import Quickshell
import Quickshell.Wayland
import "zones.js" as Zones

// CalqueZones — fenêtre de calque des zones de révélation des flottantes sur un écran (L2-42), créée par FenetresEcran.
// Rôle : une flottante n'a souvent aucune gouttière libre au-dessus de son coin (elle chevauche des tuiles), et une
// fenêtre agrandie reçoit de Hyprland le pointeur jusque dans les gouttières de son bureau : ce calque leur pose une
// bande en L à l'extérieur de son coin haut gauche (zones.js, zonesFlottantes), au-dessus des fenêtres. Il
// est ancré aux quatre bords, sur la couche Top (sous un plein écran vrai, que zones.js écarte de toute façon), sans
// zone réservée, transparent, de taille constante et jamais retiré : seul son masque de saisie change (D132). Hors des
// zones, clics et survol le traversent ; il ne prend jamais le clavier. Chaque zone rapporte son survol à EtatFenetres.
// Un glisser de fenêtre à la souris (SUPER) n'émet aucun événement de Hyprland : pendant le glisser, le pointeur est
// tenu par le compositeur et ne survole aucune zone ; l'entrée suivante dans une zone relit la géométrie.
// Entrées : modelData, l'écran (Quickshell.screens, par FenetresEcran) ; EtatFenetres (fenetres, ecrans, jetons).
// Sorties : une fenêtre de calque au namespace « dunei-zones » ; zones, les rectangles locaux posés.
// Erreurs : aucune ; un écran inconnu d'EtatFenetres n'a aucune zone.
// Dépendances : quickshell ≥ 0.3 (PanelWindow, Region, Variants, WlrLayershell), EtatFenetres, zones.js.
PanelWindow {
    id: calque

    required property var modelData
    readonly property var ecran: EtatFenetres.ecrans.find(e => e.nom === (modelData?.name ?? "")) ?? null
    readonly property var zones: ecran && EtatFenetres.jetons ? Zones.zonesFlottantes(EtatFenetres.fenetres, ecran, EtatFenetres.jetons) : []

    screen: modelData
    anchors { left: true; top: true; right: true; bottom: true }
    exclusionMode: ExclusionMode.Ignore
    color: "transparent"
    mask: Region { regions: decoupe.instances }
    WlrLayershell.layer: WlrLayer.Top
    WlrLayershell.namespace: "dunei-zones"
    WlrLayershell.keyboardFocus: WlrKeyboardFocus.None

    // Une région de saisie par zone.
    Variants {
        id: decoupe
        model: calque.zones

        Region {
            required property var modelData
            x: modelData.x
            y: modelData.y
            width: modelData.largeur
            height: modelData.hauteur
        }
    }

    Repeater {
        model: calque.zones

        Item {
            required property var modelData
            x: modelData.x
            y: modelData.y
            width: modelData.largeur
            height: modelData.hauteur

            // Component.onDestruction — un délégué détruit sous le pointeur (zone déplacée ou retirée) n'émet aucune
            // sortie : il la rapporte lui-même, sinon la zone périmée l'emporterait sur le fond ; un délégué neuf sous
            // le pointeur refait l'entrée. Entrées : aucune. Sortie : aucune. Erreurs : aucune.
            // Dépendances : EtatFenetres.quitterZone.
            Component.onDestruction: if (survol.hovered) EtatFenetres.quitterZone(modelData.adresse)

            // onHoveredChanged — rapporte l'entrée et la sortie de la zone à EtatFenetres. Entrées : aucune.
            // Sortie : aucune. Erreurs : aucune. Dépendances : EtatFenetres (survolZone, quitterZone).
            HoverHandler {
                id: survol
                onHoveredChanged: hovered ? EtatFenetres.survolZone(parent.modelData.adresse)
                                          : EtatFenetres.quitterZone(parent.modelData.adresse)
            }
        }
    }
}
