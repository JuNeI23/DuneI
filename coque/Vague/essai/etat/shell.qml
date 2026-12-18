import QtQuick
import Quickshell
import Quickshell.Io
import "Theme"
import "Vague"

// Coque d'essai de l'état de la vague jour/nuit (L2-86), sans aucune fenêtre.
// Rôle : instancie EtatVague, sans calque (ecransAttendus vide : la bascule suit aussitôt la demande), pour que
// tests/test_vague.py (EtatTest) éprouve ses phases par l'IPC « vague », avec un faux dunei-theme en tête du PATH.
// Entrées : DUNEI_TOKENS_DIR et DUNEI_ETAT_DIR (jetons, theme.json, mouvement.json et applique.json de l'essai) ;
// IPC « essai » : attendre (écrans attendus simulés, en JSON), image (image reçue d'un écran simulé).
// Sortie : la ligne « essai : prêt » au journal, une fois les jetons et le mouvement lus. Erreurs : aucune.
// Dépendances : quickshell ≥ 0.3, Theme, EtatVague (liens Theme et Vague, car Quickshell ne suit pas les imports hors
// du dossier de la coque).
ShellRoot {
    // Le singleton n'existe qu'une fois nommé : on le nomme dès que le thème est prêt, puis on se dit prêt.
    property bool pret: Theme.ready && Theme.motion !== null && EtatVague.phase === "repos"
    onPretChanged: if (pret) console.log("essai : prêt")

    IpcHandler {
        target: "essai"
        // attendre — simule les écrans attendus, comme FenetreVague. Entrée : liste, un objet JSON {"ecrans": [...]}
        // (un tableau nu serait déformé par la ligne de commande de qs ipc). Sortie : aucune. Erreurs : JSON invalide
        // (exception de l'IPC). Dépendances : EtatVague.ecransAttendus.
        function attendre(liste: string): void { EtatVague.ecransAttendus = JSON.parse(liste).ecrans }
        // image — simule l'image figée reçue par le calque d'un écran. Entrée : nom. Sortie : aucune. Erreurs : aucune.
        // Dépendances : EtatVague.imagePrete.
        function image(nom: string): void { EtatVague.imagePrete(nom) }
    }
}
