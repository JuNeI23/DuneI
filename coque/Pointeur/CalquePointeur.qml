import QtQuick
import Quickshell
import Quickshell.Wayland

// CalquePointeur — fenêtre de calque de la localisation du pointeur sur un écran (L2-36), créée par FenetrePointeur.
// Rôle : PanelWindow ancrée aux quatre bords, sur la couche Overlay (elle passe au-dessus d'une fenêtre en plein
// écran et de la barre), sans zone réservée, de taille constante, posée une fois et jamais retirée : seules les ondes
// de la forme qu'elle porte paraissent et s'effacent (D132, D134), et Hyprland ne joue jamais son animation de calque
// à un appui. Son masque de saisie est vide et elle ne prend jamais le clavier : les clics et les touches la
// traversent, ondes comprises. Sa forme ne dessine que les salves publiées pour son écran.
// Entrées : modelData, l'écran (Quickshell.screens, par Variants).
// Sorties : aucune. Erreurs : aucune.
// Dépendances : quickshell ≥ 0.3 (PanelWindow, Region, WlrLayershell), EtatPointeur, FormePointeur.
PanelWindow {
    id: fenetre

    required property var modelData

    screen: modelData
    anchors { left: true; top: true; right: true; bottom: true }
    exclusionMode: ExclusionMode.Ignore
    color: "transparent"
    mask: Region {}
    WlrLayershell.layer: WlrLayer.Overlay
    WlrLayershell.namespace: "dunei-pointeur"
    WlrLayershell.keyboardFocus: WlrKeyboardFocus.None

    FormePointeur {
        cible: EtatPointeur.ecran === (fenetre.modelData?.name ?? "")
        salve: EtatPointeur.salve
        px: EtatPointeur.px
        py: EtatPointeur.py
    }
}
