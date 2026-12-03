pragma Singleton
import QtQuick
import Quickshell
import Quickshell.Services.SystemTray

// EtatZone — état de la zone d'état des applications tierces, adossé à Quickshell.Services.SystemTray (L2-15).
// Rôle : donne à la coque la liste des éléments du bandeau système (StatusNotifierItem) dans leur ordre d'arrivée.
// La liaison par défaut de source lit SystemTray.items : c'est elle qui démarre le veilleur SNI de Quickshell.
// Entrées : source, modèle d'éléments (défaut SystemTray.items) que les essais peuvent remplacer.
// Sorties : elements, liste des SystemTrayItem dans l'ordre d'arrivée, vide si la source est nulle.
// Erreurs : aucune. Dépendances : quickshell ≥ 0.3 (Quickshell.Services.SystemTray).
Singleton {
    property var source: SystemTray.items
    readonly property var elements: source ? source.values : []
}
