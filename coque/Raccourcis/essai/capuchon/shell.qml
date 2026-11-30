import QtQuick
import Quickshell
import Quickshell.Io
import "Theme"
import "Raccourcis"

// Coque d'essai du capuchon de touche et du glyphe Super (L2-28), sans fenêtre.
// Rôle : instancie un capuchon « C » et un capuchon « Super » et en expose la géométrie par IPC, pour que
// tests/test_raccourcis.py (CapuchonTest) vérifie la largeur minimale et le remplacement du texte par le glyphe.
// Entrées : commande IPC « essai capuchon <C|Super> ». Sortie : une ligne JSON {largeur, hauteur, texteVisible,
// carres, cote}, où carres compte les carrés visibles du glyphe. Erreurs : aucune. Dépendances : quickshell ≥ 0.3,
// Theme, Raccourcis (liens essai/capuchon/, car Quickshell ne suit pas les imports hors du dossier de la coque).
ShellRoot {
    Capuchon { id: lettre; texte: "C" }
    Capuchon { id: touche; texte: "Super" }

    // Component.onCompleted — signale que la coque d'essai est prête.
    // Entrées : aucune. Sortie : « essai : prêt » dans le journal. Erreurs : aucune. Dépendances : console.
    Component.onCompleted: console.log("essai : prêt")

    IpcHandler {
        target: "essai"

        // capuchon — décrit un des deux capuchons.
        // Entrées : nom, « C » ou « Super ». Sortie : la description en JSON.
        // Erreurs : aucune. Dépendances : lettre, touche.
        function capuchon(nom: string): string {
            const c = nom === "Super" ? touche : lettre
            const textes = c.children.filter(e => e instanceof Text && e.visible)
            const glyphes = c.children.filter(e => e.carre !== undefined && e.visible)
            const carres = glyphes.length ? glyphes[0].children.filter(e => e instanceof Rectangle).length : 0
            return JSON.stringify({ largeur: c.width, hauteur: c.height, texteVisible: textes.length,
                                    carres: carres, cote: glyphes.length ? glyphes[0].carre : 0 })
        }
    }
}
