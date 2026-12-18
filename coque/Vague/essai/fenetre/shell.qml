import QtQuick
import Quickshell
import Quickshell.Io
import "Theme"
import "Vague"

// Coque d'essai des calques de la vague jour/nuit (L2-86), sur l'écran réel.
// Rôle : construit FenetreVague comme la coque (un calque Overlay transparent par écran, sans saisie au repos), sans
// demander de vague, pour que tests/test_vague.py (FenetreTest) vérifie que les calques se construisent et que les
// écrans attendus sont connus. Le déroulé à l'écran se juge à la recette.
// Entrées : DUNEI_TOKENS_DIR et DUNEI_ETAT_DIR ; IPC « essai » : attendus. Sortie : « essai : prêt » au journal.
// Erreurs : aucune. Dépendances : quickshell ≥ 0.3, Theme, EtatVague, FenetreVague (liens Vague, Theme, Fenetres et
// Composants, car Quickshell ne suit pas les imports hors du dossier de la coque).
ShellRoot {
    FenetreVague {}

    property bool pret: Theme.ready && Theme.motion !== null && EtatVague.phase === "repos"
    onPretChanged: if (pret) console.log("essai : prêt")

    IpcHandler {
        target: "essai"
        // attendus — écrans qui gèleraient. Entrées : aucune. Sortie : leurs noms en JSON. Erreurs : aucune.
        // Dépendances : EtatVague.ecransAttendus.
        function attendus(): string { return JSON.stringify(EtatVague.ecransAttendus) }
    }
}
