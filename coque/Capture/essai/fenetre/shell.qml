//@ pragma IconTheme DuneI
//@ pragma Env QSG_DISTANCEFIELD_ANTIALIASING=gray
import QtQuick
import Quickshell
import Quickshell.Io
import "Theme"
import "Capture"

// Coque d'essai du module de capture d'écran (L2-30), sous la plateforme offscreen.
// Rôle : réveille le singleton EtatCapture (IPC « capture », chemin et annonce par dunei-capture, que le test remplace
// par un faux script) et lui injecte un écran et deux fenêtres, puisque la plateforme offscreen n'a ni échelle réelle
// ni Hyprland : l'écran « ESSAI-1 » de 1536 × 960 points logiques à l'échelle 1,25, une fenêtre tuilée (0xa, 800 × 600
// à l'origine) et une flottante posée dessus (0xb, 400 × 300 en (300, 248)). Elle porte la logique de FenetreCapture
// sans ses fenêtres de calque, que la plateforme offscreen ne sait pas construire (fenetree faux), et une FormeCapture
// dans une fenêtre jamais montrée, liée à l'état comme dans CalqueCapture : la forme, ses ressorts et son libellé s'y
// éprouvent tels qu'en session. Faute de calque, elle répond elle-même au signal enregistrer : elle le consigne et
// simule l'écriture réussie du fichier (EtatCapture.sauvee). tests/test_capture.py (FenetreTest) la pilote.
// Entrées : DUNEI_TOKENS_DIR, lu par Theme ; PATH, qui place les faux dunei-capture et hyprctl en tête.
// Sortie : « essai : prêt » au démarrage ; voir l'IpcHandler. Erreurs : celles de Theme, dans le journal.
// Dépendances : quickshell ≥ 0.3 (IpcHandler, FloatingWindow, Quickshell.reload), EtatCapture, FenetreCapture,
// FormeCapture, liens Theme, Composants et Capture (Quickshell ne suit pas les imports hors du dossier de la coque).
ShellRoot {
    id: essai

    // Signaux enregistrer reçus, dans l'ordre : {ecran, selection, chemin}.
    property var enregistrements: []

    // Component.onCompleted — injecte l'écran et les fenêtres d'essai, annule la capture comme le fait la coque de
    // session au rechargement, et signale que la coque est prête.
    // Entrées : aucune. Sortie : « essai : prêt » dans le journal. Erreurs : aucune. Dépendances : EtatCapture.
    Component.onCompleted: {
        const client = (adresse, at, size, flottante, rang) => ({ address: adresse, at: at, size: size,
            floating: flottante, fullscreen: 0, focusHistoryID: rang, workspace: { id: 1 } })
        EtatCapture.substitut = {
            ecrans: { "ESSAI-1": { largeur: 1536, hauteur: 960, echelle: 1.25,
                                   moniteur: { x: 0, y: 0, activeWorkspace: { id: 1 } } } },
            clients: [client("0xa", [0, 0], [800, 600], false, 0), client("0xb", [300, 248], [400, 300], true, 1)]
        }
        EtatCapture.annuler()
        console.info("essai : prêt")
    }

    // La fenêtre d'annonce du rechargement est une PanelWindow, que la plateforme offscreen n'a pas : elle est tue.
    Connections {
        target: Quickshell
        function onReloadCompleted() { Quickshell.inhibitReloadPopup() }
        function onReloadFailed() { Quickshell.inhibitReloadPopup() }
    }

    FenetreCapture { fenetree: false }

    Connections {
        target: EtatCapture

        // onEnregistrer — consigne le signal et simule l'écriture réussie du fichier, à la place du calque.
        // Entrées : ecran, selection, chemin (voir EtatCapture). Sortie : aucune. Erreurs : aucune.
        // Dépendances : enregistrements, EtatCapture.sauvee.
        function onEnregistrer(ecran, selection, chemin) {
            essai.enregistrements = essai.enregistrements.concat([{ ecran, selection, chemin }])
            EtatCapture.sauvee(chemin, true)
        }
    }

    FloatingWindow {
        implicitWidth: 1536
        implicitHeight: 960
        color: "transparent"

        FormeCapture {
            id: forme
            anchors.fill: parent
            mode: EtatCapture.mode
            ouvert: EtatCapture.ouvert
            pret: true
            selection: EtatCapture.ecran === "ESSAI-1" ? EtatCapture.selection : null
            survol: EtatCapture.ecran === "ESSAI-1" ? EtatCapture.survol : null
            rayonFenetre: EtatCapture.rayon
            // Le pointeur n'est pas relié : Qt Quick rejoue un survol synthétique au point (0, 0) quand la scène change
            // sous le pointeur, qui viendrait contredire les gestes donnés par l'IPC. Seules les touches passent.
            onTouche: cle => EtatCapture.touche(cle)
        }
    }

    IpcHandler {
        target: "essai"

        // appuyer — appui du bouton gauche sur un écran. Entrées : ecran, son nom ; x, y, en points logiques.
        // Sortie : aucune. Erreurs : aucune. Dépendances : EtatCapture.appuyer.
        function appuyer(ecran: string, x: real, y: real): void { EtatCapture.appuyer(ecran, x, y) }

        // glisser — déplacement du pointeur, bouton tenu. Entrées : x, y. Sortie : aucune. Erreurs : aucune.
        // Dépendances : EtatCapture.glisser.
        function glisser(x: real, y: real): void { EtatCapture.glisser(x, y) }

        // relacher — relâchement du bouton gauche. Entrées : aucune. Sortie : aucune. Erreurs : aucune.
        // Dépendances : EtatCapture.relacher.
        function relacher(): void { EtatCapture.relacher() }

        // survoler — survol du pointeur sur un écran. Entrées : ecran, x, y. Sortie : aucune. Erreurs : aucune.
        // Dépendances : EtatCapture.survoler.
        function survoler(ecran: string, x: real, y: real): void { EtatCapture.survoler(ecran, x, y) }

        // cliquer — clic sur la fenêtre survolée. Entrées : aucune. Sortie : aucune. Erreurs : aucune.
        // Dépendances : EtatCapture.cliquer.
        function cliquer(): void { EtatCapture.cliquer() }

        // touche — touche reçue par la forme, comme Keys.onPressed la transmet. Entrée : nom, le nom Qt de la touche
        // sans « Key_ » (Escape, Return). Sortie : aucune. Erreurs : un nom inconnu donne une touche nulle, sans effet.
        // Dépendances : forme.touche.
        function touche(nom: string): void { forme.touche(Qt["Key_" + nom] ?? 0) }

        // gels — nombre de gels de l'écran depuis le démarrage. Entrées : aucune. Sortie : l'entier.
        // Erreurs : aucune. Dépendances : EtatCapture.gels.
        function gels(): int { return EtatCapture.gels }

        // survol — fenêtre survolée. Entrées : aucune. Sortie : JSON de EtatCapture.survol, « null » sans fenêtre.
        // Erreurs : aucune. Dépendances : EtatCapture.survol.
        function survol(): string { return JSON.stringify(EtatCapture.survol) }

        // enregistrements — signaux enregistrer reçus. Entrées : aucune. Sortie : JSON de la liste.
        // Erreurs : aucune. Dépendances : essai.enregistrements.
        function enregistrements(): string { return JSON.stringify(essai.enregistrements) }

        // recharger — recharge la coque d'essai, comme le fait Quickshell à la modification d'un fichier surveillé.
        // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : Quickshell.reload.
        function recharger(): void { Quickshell.reload(false) }
    }
}
