import QtQuick
import Quickshell
import "Pointeur"

// Coque d'essai du module de localisation du pointeur (L2-36), sous la plateforme offscreen.
// Rôle : réveille le singleton EtatPointeur (IPC « pointeur », position lue par hyprctl, que le test remplace par un
// faux script) et lui injecte deux écrans côte à côte, puisque la plateforme offscreen n'a pas d'écran réel :
// « ESSAI-1 », 1536 × 960 points logiques à l'origine, et « ESSAI-2 », 1920 × 1080 à x = 1536.
// tests/test_pointeur.py la pilote.
// Entrées : PATH, qui place le faux hyprctl en tête. Sortie : « essai : prêt » au démarrage.
// Erreurs : celles du module, dans le journal.
// Dépendances : quickshell ≥ 0.3, EtatPointeur, liens Theme et Pointeur (Quickshell ne suit pas les imports hors du
// dossier de la coque).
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
}
