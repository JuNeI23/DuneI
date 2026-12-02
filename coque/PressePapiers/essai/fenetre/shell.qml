//@ pragma IconTheme DuneI
//@ pragma Env QSG_DISTANCEFIELD_ANTIALIASING=gray
import QtQuick
import Quickshell
import Quickshell.Io
import "Theme"
import "PressePapiers"

// Coque d'essai du module de l'historique du presse-papiers (L2-31), sous la plateforme offscreen.
// Rôle : réveille le singleton EtatPressePapiers (IPC « pressepapiers », lecture par dunei-presse-papiers, que le test
// remplace par un faux script), porte la logique de FenetrePressePapiers sans sa fenêtre de calque, que la plateforme
// offscreen ne sait pas construire (fenetree faux), et une FormePressePapiers dans une fenêtre jamais montrée, liée à
// l'état comme dans CalquePressePapiers : la forme, ses ressorts, son contenu et ses rangées s'y éprouvent tels qu'en
// session. tests/test_presse_papiers.py (FenetreTest) la pilote.
// Entrées : DUNEI_TOKENS_DIR, lu par Theme ; PATH, qui place le faux dunei-presse-papiers en tête.
// Sortie : « essai : prêt » au démarrage ; voir l'IpcHandler. Erreurs : celles de Theme, dans le journal.
// Dépendances : quickshell ≥ 0.3 (IpcHandler, FloatingWindow), EtatPressePapiers, FenetrePressePapiers,
// FormePressePapiers, liens Theme, Composants, Presquile et PressePapiers (Quickshell ne suit pas les imports hors du
// dossier de la coque).
ShellRoot {
    id: essai

    // Component.onCompleted — réveille le singleton et signale que la coque est prête.
    // Entrées : aucune. Sortie : « essai : prêt » dans le journal. Erreurs : aucune. Dépendances : EtatPressePapiers.
    Component.onCompleted: { EtatPressePapiers.fermer(); console.info("essai : prêt") }

    FenetrePressePapiers { fenetree: false }

    FloatingWindow {
        implicitWidth: 1600
        implicitHeight: 900
        color: "transparent"

        FormePressePapiers {
            id: forme
            anchors.fill: parent
            entrees: EtatPressePapiers.entrees
            max: EtatPressePapiers.max
            curseur: EtatPressePapiers.curseur
            ecrans: EtatPressePapiers.ecrans
            maintenant: EtatPressePapiers.maintenant
            ouvert: EtatPressePapiers.ouvert
            onTouche: cle => EtatPressePapiers.touche(cle)
            onSurvole: rang => EtatPressePapiers.curseur = rang
            onChoisi: rang => EtatPressePapiers.remettre(rang)
        }
    }

    IpcHandler {
        target: "essai"

        // etat — état du module et de la forme. Entrées : aucune. Sortie : JSON {ouvert, lectures, lecture, phase,
        // charge, hauteur (du corps), surface (largeur), vide (texte de l'état vide), rangees: [{libelle, vignette}]}.
        // Erreurs : aucune. Dépendances : EtatPressePapiers, forme.
        function etat(): string {
            const r = forme.contenu.rangees
            const rangees = []
            for (let i = 0; i < r.count; i++)
                rangees.push({ libelle: r.itemAt(i).libelle, vignette: r.itemAt(i).vignetteChargee })
            return JSON.stringify({ ouvert: EtatPressePapiers.ouvert, lectures: EtatPressePapiers.lectures,
                lecture: EtatPressePapiers.lecture, phase: forme.phase, charge: forme.charge,
                hauteur: forme.hauteurForme, surface: forme.largeurSurface, vide: forme.contenu.vide, rangees })
        }

        // touche — touche reçue par la forme, comme Keys.onPressed la transmet. Entrée : nom, le nom Qt de la touche
        // sans « Key_ » (Down, Up, Return, Delete, Escape, 1 à 5). Sortie : aucune. Erreurs : un nom inconnu donne
        // une touche nulle, sans effet. Dépendances : forme.touche.
        function touche(nom: string): void { forme.touche(Qt["Key_" + nom] ?? 0) }
    }
}
