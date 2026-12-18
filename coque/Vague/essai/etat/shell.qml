import QtQuick
import Quickshell
import "Theme"
import "Vague"

// Coque d'essai de l'état de la vague jour/nuit (L2-86), sans aucune fenêtre.
// Rôle : instancie EtatVague, sans calque (ecransAttendus vide : la bascule suit aussitôt la demande), pour que
// tests/test_vague.py (EtatTest) éprouve ses phases par l'IPC « vague », avec un faux dunei-theme en tête du PATH.
// Entrées : DUNEI_TOKENS_DIR et DUNEI_ETAT_DIR (jetons, theme.json, mouvement.json et applique.json de l'essai).
// Sortie : la ligne « essai : prêt » au journal, une fois les jetons et le mouvement lus. Erreurs : aucune.
// Dépendances : quickshell ≥ 0.3, Theme, EtatVague (liens Theme et Vague, car Quickshell ne suit pas les imports hors
// du dossier de la coque).
ShellRoot {
    // Le singleton n'existe qu'une fois nommé : on le nomme dès que le thème est prêt, puis on se dit prêt.
    property bool pret: Theme.ready && Theme.motion !== null && EtatVague.phase === "repos"
    onPretChanged: if (pret) console.log("essai : prêt")
}
