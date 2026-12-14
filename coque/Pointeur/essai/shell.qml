import QtQuick
import Quickshell
import Quickshell.Io
import "Theme"
import "Pointeur"

// Coque d'essai du module de localisation du pointeur (L2-36), sous la plateforme offscreen.
// Rôle : réveille le singleton EtatPointeur (IPC « pointeur », position lue par hyprctl, que le test remplace par un
// faux script) et lui injecte deux écrans côte à côte, puisque la plateforme offscreen n'a pas d'écran réel :
// « ESSAI-1 », 1536 × 960 points logiques à l'origine, et « ESSAI-2 », 1920 × 1080 à x = 1536. Elle porte, sans
// fenêtre de calque, que la plateforme offscreen ne sait pas construire, une FormePointeur liée à EtatPointeur pour
// l'écran « ESSAI-1 », dans une fenêtre flottante de la taille de cet écran, et un FenetrePointeur sans ses calques
// (fenetree faux), qui éprouve que le porteur se charge sous offscreen. tests/test_pointeur.py la pilote.
// Entrées : PATH, qui place le faux hyprctl en tête ; mouvement.json, dans le dossier des jetons.
// Sortie : « essai : prêt » au démarrage ; voir l'IpcHandler. Erreurs : celles du module, dans le journal.
// Dépendances : quickshell ≥ 0.3 (IpcHandler, FloatingWindow), EtatPointeur, FenetrePointeur, FormePointeur,
// Theme, liens Theme et Pointeur (Quickshell ne suit pas les imports hors du dossier de la coque).
ShellRoot {
    // Component.onCompleted — injecte les écrans d'essai et signale que la coque est prête.
    // Entrées : aucune. Sortie : « essai : prêt » dans le journal. Erreurs : aucune. Dépendances : EtatPointeur.
    Component.onCompleted: {
        EtatPointeur.substitut = { ecrans: {
            "ESSAI-1": { x: 0, y: 0, largeur: 1536, hauteur: 960 },
            "ESSAI-2": { x: 1536, y: 0, largeur: 1920, hauteur: 1080 }
        } }
        console.info("essai : prêt")
    }

    FloatingWindow {
        implicitWidth: 1536
        implicitHeight: 960
        color: "transparent"

        FormePointeur {
            id: forme
            cible: EtatPointeur.ecran === "ESSAI-1"
            salve: EtatPointeur.salve
            px: EtatPointeur.px
            py: EtatPointeur.py
        }
    }

    FenetrePointeur { fenetree: false }

    IpcHandler {
        target: "essai"

        // releve — état dessiné par la forme d'« ESSAI-1 ». Entrées : aucune. Sortie : JSON de FormePointeur.releve().
        // Erreurs : aucune. Dépendances : FormePointeur.
        function releve(): string { return JSON.stringify(forme.releve()) }

        // reduit — préférence de mouvement réduit lue par Theme. Entrées : aucune. Sortie : vrai si réduit.
        // Erreurs : aucune. Dépendances : Theme.mouvementReduit.
        function reduit(): bool { return Theme.mouvementReduit }

        // reduire — allume le mouvement réduit sur Theme, comme le fait la lecture de mouvement.json, et rend le relevé
        // de la forme à l'instant même de la bascule, sans l'attente du fichier. Entrées : aucune.
        // Sortie : JSON de FormePointeur.releve(). Erreurs : aucune. Dépendances : Theme.mouvementReduit, FormePointeur.
        function reduire(): string { Theme.mouvementReduit = true; return JSON.stringify(forme.releve()) }
    }
}
