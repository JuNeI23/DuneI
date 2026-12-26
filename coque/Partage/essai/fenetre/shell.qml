import QtQuick
import Quickshell
import Quickshell.Io
import "Theme"
import "Composants" as C
import "Partage"

// Coque d'essai du partage d'écran (L3-02), dans la vraie session Wayland, sans jamais prendre le clavier.
// Rôle : charge le singleton EtatPartage, ouvre sa prise au chemin de l'essai (jamais celui de la coque de session) et
// nourrit l'état de fausses fenêtres. tests/test_partage.py (PriseTest) la pilote, avec le vrai script dunei-partage.
// Entrées : DUNEI_TOKENS_DIR et DUNEI_ETAT_DIR ; DUNEI_ESSAI_PRISE, le chemin de la prise ; IPC « essai » : injecter,
// verrouiller, recharger. Sortie : « essai : prêt » au démarrage et à chaque rechargement. Erreurs : celles
// d'EtatPartage, dans le journal. Dépendances : quickshell ≥ 0.3, Partage, Composants ; liens essai/fenetre/ vers les
// modules, car Quickshell ne suit pas les imports hors du dossier de la coque.
ShellRoot {
    // Component.onCompleted — nourrit l'état de deux fausses fenêtres, ouvre la prise et signale que la coque est prête.
    // Entrées : aucune. Sortie : la ligne « essai : prêt ». Erreurs : aucune. Dépendances : EtatPartage, Quickshell.env.
    Component.onCompleted: {
        EtatPartage.source = [
            { adresse: "b1", classe: "kitty", titre: "Terminal", bureau: "1", historique: 1 },
            { adresse: "b2", classe: "firefox", titre: "DuneI — Firefox", bureau: "2", historique: 0 }]
        EtatPartage.prise = Quickshell.env("DUNEI_ESSAI_PRISE")
        console.log("essai : prêt")
    }

    IpcHandler {
        target: "essai"

        // injecter — remplace les fenêtres vues par la coque. Entrée : json, objet {fenetres}, au format
        // d'Applications.toplevels(). Sortie : aucune. Erreurs : aucune. Dépendances : EtatPartage.source.
        function injecter(json: string): void { EtatPartage.source = JSON.parse(json).fenetres }

        // verrouiller — simule le verrou de session. Entrée : verrou, vrai pour verrouiller. Sortie : aucune.
        // Erreurs : aucune. Dépendances : C.Overlays.verrou.
        function verrouiller(verrou: bool): void { C.Overlays.verrou = verrou }

        // recharger — recharge toute la coque, comme un fichier modifié. Entrées : aucune. Sortie : aucune.
        // Erreurs : aucune. Dépendances : Quickshell.reload.
        function recharger(): void { Quickshell.reload(true) }
    }
}
