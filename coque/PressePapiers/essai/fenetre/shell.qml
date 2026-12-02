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
            lu: EtatPressePapiers.lu
            onTouche: cle => EtatPressePapiers.touche(cle)
            onSurvole: rang => EtatPressePapiers.survoler(rang)
            onChoisi: rang => EtatPressePapiers.choisir(rang)
        }
    }

    IpcHandler {
        target: "essai"

        // etat — état du module et de la forme. Entrées : aucune. Sortie : JSON {ouvert, lectures, lecture, lu, montre,
        // phase, charge, hauteur (du corps), surface (largeur), vide (texte de l'état vide), rangees: [{libelle,
        // vignette, centre: [x, y] dans la scène]}.
        // Erreurs : aucune. Dépendances : EtatPressePapiers, forme.
        function etat(): string {
            const r = forme.contenu.rangees
            const rangees = []
            for (let i = 0; i < r.count; i++)
            {
                const it = r.itemAt(i), c = it.mapToItem(null, it.width / 2, it.height / 2)
                rangees.push({ libelle: it.libelle, vignette: it.vignetteChargee, centre: [c.x, c.y] })
            }
            return JSON.stringify({ ouvert: EtatPressePapiers.ouvert, lectures: EtatPressePapiers.lectures,
                lecture: EtatPressePapiers.lecture, lu: EtatPressePapiers.lu, montre: forme.montre, phase: forme.phase,
                charge: forme.charge,
                hauteur: forme.hauteurForme, surface: forme.largeurSurface, vide: forme.contenu.vide, rangees })
        }

        // pointeur — événement de survol du pointeur à une position de la scène, comme HoverHandler le transmet.
        // Entrées : x, y. Sortie : aucune. Erreurs : aucune. Dépendances : forme.contenu.pointeur.
        function pointeur(x: real, y: real): void { forme.contenu.pointeur(Qt.point(x, y)) }

        // touche — touche reçue par la forme, comme Keys.onPressed la transmet. Entrée : nom, le nom Qt de la touche
        // sans « Key_ » (Down, Up, Return, Delete, Escape, 0 à 9). Sortie : aucune. Erreurs : un nom inconnu donne
        // une touche nulle, sans effet. Dépendances : forme.touche.
        function touche(nom: string): void { forme.touche(Qt["Key_" + nom] ?? 0) }
    }
}
