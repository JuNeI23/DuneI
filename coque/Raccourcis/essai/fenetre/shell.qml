//@ pragma IconTheme DuneI
//@ pragma Env QSG_DISTANCEFIELD_ANTIALIASING=gray
import QtQuick
import Quickshell
import Quickshell.Io
import "Theme"
import "Raccourcis"

// Coque d'essai du module de l'aide-mémoire des raccourcis (L2-28), sous la plateforme offscreen.
// Rôle : réveille le singleton EtatRaccourcis (lecture de hyprctl, que le test remplace par un faux binaire, et IPC
// « raccourcis »), porte la logique de FenetreRaccourcis sans sa fenêtre de calque, que la plateforme offscreen ne sait
// pas construire (fenetree faux), et une FormeRaccourcis dans une fenêtre jamais montrée, liée à l'état : la forme,
// ses ressorts, son contenu et ses phases s'y éprouvent tels qu'en session. tests/test_raccourcis.py (FenetreTest) la
// pilote.
// Entrées : DUNEI_TOKENS_DIR, lu par Theme ; PATH, qui place le faux hyprctl en tête.
// Sortie : « essai : prêt » au démarrage ; voir l'IpcHandler. Erreurs : celles de Theme, dans le journal.
// Dépendances : quickshell ≥ 0.3 (IpcHandler, FloatingWindow), EtatRaccourcis, FenetreRaccourcis, FormeRaccourcis,
// liens Theme, Composants, Presquile et Raccourcis (Quickshell ne suit pas les imports hors du dossier de la coque).
ShellRoot {
    id: essai

    // Phases traversées depuis le dernier appel à marquer, sans répétition consécutive.
    property var phases: []

    // Component.onCompleted — réveille le singleton (première lecture) et signale que la coque est prête.
    // Entrées : aucune. Sortie : « essai : prêt » dans le journal. Erreurs : aucune. Dépendances : EtatRaccourcis.
    Component.onCompleted: { EtatRaccourcis.fermer(); console.info("essai : prêt") }

    FenetreRaccourcis { fenetree: false }

    FloatingWindow {
        implicitWidth: 1600
        implicitHeight: 900
        color: "transparent"

        FormeRaccourcis {
            id: forme
            anchors.fill: parent
            groupes: EtatRaccourcis.groupes
            ouvert: EtatRaccourcis.ouvert
            onPhaseChanged: if (essai.phases[essai.phases.length - 1] !== phase) essai.phases = essai.phases.concat([phase])
            onFermer: EtatRaccourcis.fermer()
        }
    }

    IpcHandler {
        target: "essai"

        // marquer — vide le relevé des phases. Entrées : aucune. Sortie : aucune. Erreurs : aucune.
        // Dépendances : essai.phases.
        function marquer(): void { essai.phases = [] }

        // etat — état du module et de la forme. Entrées : aucune. Sortie : JSON {ouvert, groupes (noms), lectures,
        // phase, phases, charge, hauteur, surface, masque: [x, y, l, h], formeHauteur}. Erreurs : aucune.
        // Dépendances : EtatRaccourcis, forme.
        function etat(): string {
            const m = forme.masque
            return JSON.stringify({ ouvert: EtatRaccourcis.ouvert, groupes: EtatRaccourcis.groupes.map(g => g.nom),
                lectures: EtatRaccourcis.lectures, phase: forme.phase, phases: essai.phases, charge: forme.charge,
                hauteur: forme.hauteurForme, surface: forme.hauteurSurface, masque: [m.x, m.y, m.width, m.height],
                formeHauteur: forme.height })
        }

        // evenement — simule un événement brut de Hyprland reçu par le singleton. Entrée : nom, le nom de
        // l'événement (« configreloaded »). Sortie : aucune. Erreurs : aucune. Dépendances : EtatRaccourcis.
        function evenement(nom: string): void { EtatRaccourcis.surEvenement(nom) }

        // echap — touche Échap reçue par la forme. Entrées : aucune. Sortie : aucune. Erreurs : aucune.
        // Dépendances : forme.
        function echap(): void { forme.fermer() }
    }
}
