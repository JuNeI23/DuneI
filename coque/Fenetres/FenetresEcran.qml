import QtQuick
import Quickshell

// FenetresEcran — porteur des calques de l'encart des pastilles sur un écran (L2-42), posé par le Variants de la coque.
// Rôle : crée sur son écran le calque des zones des flottantes (couche Top) et celui de l'encart (couche Overlay).
// Entrées : modelData, l'écran (Quickshell.screens). Sorties : aucune. Erreurs : aucune.
// Dépendances : CalqueZones, CalqueEncart.
Scope {
    id: porteur

    required property var modelData

    CalqueZones { modelData: porteur.modelData }
    CalqueEncart { modelData: porteur.modelData }
}
