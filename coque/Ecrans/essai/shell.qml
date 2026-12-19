import QtQuick
import QtTest
import Quickshell
import Quickshell.Io
import "ecrans.js" as Ecrans
import "Theme"
import "Composants"
import "Ecrans"

// Coque d'essai des écrans.
// Rôle : expose par IPC (cible « essai ») les fonctions pures de ecrans.js et la simulation d'un événement de
// Hyprland, pour que tests/test_ecrans.py les éprouve dans un vrai Quickshell. Le singleton EtatEcrans, qui publie la
// cible « ecrans », est pointé vers de faux outils (<dossier>/hyprctl, systemd-run, systemctl, busctl) et un fichier
// d'état <dossier>/etat/ecrans.lua, où <dossier> vaut DUNEI_TOKENS_DIR.
// Le plan des écrans (cible IPC « plan ») paraît dans une fenêtre, sous la plateforme offscreen des tests, où la souris et le clavier sont
// synthétisés par le TestEvent de QtTest, ou à l'écran si DUNEI_ESSAI_PLAN vaut 1, pour une capture ; sinon, la coque
// n'ouvre aucune fenêtre.
// Entrées : DUNEI_TOKENS_DIR, DUNEI_ESSAI_PLAN ; commandes IPC ci-dessous. Sorties : résultats IPC ; journal « ecrans :
// prêt », « ecrans : identification <numéros en JSON> », « essai : jetons lus », « essai : plan prêt » et, par
// CalqueTemoin, « essai : calque <écran> <numéro> » puis « essai : calque retiré <écran> ».
// Erreurs : voir appeler. Dépendances : quickshell ≥ 0.3 (Quickshell.Io, FloatingWindow), QtTest, ecrans.js, module
// Ecrans (liens essai/ecrans.js, essai/Ecrans, essai/Composants, essai/Parametres et essai/Theme, car Quickshell ne suit pas les imports hors du
// dossier de la coque).
ShellRoot {
    readonly property string dossier: Quickshell.env("DUNEI_TOKENS_DIR")

    Component.onCompleted: {
        EtatEcrans.hyprctl = [dossier + "/hyprctl"]
        EtatEcrans.systemdRun = [dossier + "/systemd-run"]
        EtatEcrans.systemctl = [dossier + "/systemctl"]
        EtatEcrans.lecteurCapot = [dossier + "/busctl"]
        EtatEcrans.fichier = dossier + "/etat/ecrans.lua"
        EtatEcrans.relire()
        console.log("ecrans : prêt")
    }

    Connections {
        target: EtatEcrans
        function onIdentification(numeros) { console.log("ecrans : identification " + JSON.stringify(numeros)) }
    }

    IpcHandler {
        target: "essai"

        // appeler — appelle une fonction exportée de ecrans.js.
        // Entrées : fonction, son nom ; argumentsJson, un objet JSON {"args": [...]}.
        // Sortie : le résultat en JSON, ou « erreur : <message> ». Erreurs : nom de fonction inconnu, JSON invalide
        // (même forme de retour). Dépendances : Ecrans.
        function appeler(fonction: string, argumentsJson: string): string {
            try {
                return JSON.stringify(Ecrans[fonction](...JSON.parse(argumentsJson).args))
            } catch (e) {
                return "erreur : " + e.message
            }
        }

        // simuler — transmet à EtatEcrans un événement de Hyprland, sans données. Entrée : nom, l'événement
        // (« configreloaded », « monitoradded »…). Sortie : aucune. Erreurs : aucune. Dépendances : EtatEcrans.
        function simuler(nom: string): void { EtatEcrans.surEvenement(nom, "") }
    }

    // Calques d'Identifier, remplacés par des témoins qui n'écrivent qu'au journal : rien ne paraît à l'écran.
    FenetreIdentifier {
        calque: Qt.resolvedUrl("CalqueTemoin.qml")
        ecrans: EtatEcrans.ecrans.map(e => ({ name: e.nom }))
    }
    readonly property bool jetons: Theme.ready
    onJetonsChanged: if (jetons) console.info("essai : jetons lus")

    LazyLoader {
        id: chargeur
        activeAsync: Theme.ready && (Qt.platform.pluginName === "offscreen" || Quickshell.env("DUNEI_ESSAI_PLAN") === "1")

        FloatingWindow {
            id: fenetre

            property var depots: []
            // Dernier point de la souris synthétisée, dans la fenêtre.
            property point souris

            title: "Essai du plan des écrans"
            implicitWidth: 552
            implicitHeight: 300
            color: "transparent"
            Component.onCompleted: console.info("essai : plan prêt")

            Surface {
                id: fond
                anchors.fill: parent
                role: "surfaceRaised"

                PlanEcrans {
                    id: vuePlan
                    anchors { left: parent.left; right: parent.right; top: parent.top; margins: 18 }
                    ecrans: EtatEcrans.ecrans
                    capotFerme: EtatEcrans.capotFerme
                    onChoisir: nom => { choisi = nom }
                    onDeposer: (nom, x, y) => {
                        fenetre.depots = fenetre.depots.concat([[nom, x, y]])
                        EtatEcrans.deplacer(nom, x, y)
                    }
                }
            }

            TestEvent { id: gestes }

            IpcHandler {
                target: "plan"

                // etat — état du plan. Entrées : aucune. Sortie : JSON { choisi, cadre, hauteur, mouvement, depots,
                // vignettes: { nom: { numero, x, y, l, h, z, opacite, legende, curseur } } }. Erreurs : aucune.
                // Dépendances : vuePlan, EtatEcrans.
                function etat(): string {
                    const r = {}
                    EtatEcrans.ecrans.forEach(e => {
                        const v = vuePlan.vignette(e.nom)
                        if (v) r[e.nom] = { numero: v.numero, x: v.x, y: v.y, l: v.width, h: v.height, z: v.z,
                                            opacite: v.opacity, legende: v.legende, curseur: v.sousCurseur }
                    })
                    return JSON.stringify({ choisi: vuePlan.choisi, cadre: vuePlan.cadre, hauteur: vuePlan.height,
                                            mouvement: vuePlan.mouvement, depots: fenetre.depots, vignettes: r })
                }

                // survoler — amène la souris au centre d'une vignette, en deux pas, pour qu'elle bouge même si elle y était
                // déjà. Entrée : nom. Sortie : aucune.
                // Erreurs : TypeError pour un nom inconnu. Dépendances : gestes.
                function survoler(nom: string): void {
                    const v = vuePlan.vignette(nom)
                    fenetre.souris = v.mapToItem(fond, v.width / 2, v.height / 2)
                    gestes.mouseMove(fond, fenetre.souris.x - 1, fenetre.souris.y, -1, Qt.NoButton, Qt.NoModifier)
                    gestes.mouseMove(fond, fenetre.souris.x, fenetre.souris.y, -1, Qt.NoButton, Qt.NoModifier)
                }

                // saisir — enfonce le bouton gauche au centre d'une vignette. Entrée : nom. Sortie : aucune.
                // Erreurs : TypeError pour un nom inconnu. Dépendances : survoler, gestes.
                function saisir(nom: string): void {
                    survoler(nom)
                    gestes.mousePress(fond, fenetre.souris.x, fenetre.souris.y, Qt.LeftButton, Qt.NoModifier, -1)
                }

                // glisser — déplace la souris, bouton tenu, en deux pas. Entrées : dx, dy, en px. Sortie : aucune.
                // Erreurs : aucune. Dépendances : gestes.
                function glisser(dx: int, dy: int): void {
                    const x = fenetre.souris.x, y = fenetre.souris.y
                    gestes.mouseMove(fond, x + dx / 2, y + dy / 2, -1, Qt.LeftButton, Qt.NoModifier)
                    gestes.mouseMove(fond, x + dx, y + dy, -1, Qt.LeftButton, Qt.NoModifier)
                    fenetre.souris = Qt.point(x + dx, y + dy)
                }

                // lacher — relâche le bouton gauche. Entrées : aucune. Sortie : aucune. Erreurs : aucune.
                // Dépendances : gestes.
                function lacher(): void {
                    gestes.mouseRelease(fond, fenetre.souris.x, fenetre.souris.y, Qt.LeftButton, Qt.NoModifier, -1)
                }

                // focaliser — donne le focus clavier à une vignette, comme la tabulation. Entrée : nom.
                // Sortie : aucune. Erreurs : TypeError pour un nom inconnu. Dépendances : vuePlan.
                function focaliser(nom: string): void { vuePlan.vignette(nom).forceActiveFocus(Qt.TabFocusReason) }

                // capturer — enregistre l'image de la fenêtre, pour la comparer à la maquette sans occuper l'écran.
                // Entrée : chemin du fichier PNG. Sortie : aucune ; « essai : capture <booléen> » au journal.
                // Erreurs : écriture refusée → faux. Dépendances : fond (grabToImage).
                function capturer(chemin: string): void {
                    fond.grabToImage(r => console.info("essai : capture " + r.saveToFile(chemin)))
                }

                // espace — frappe la barre d'espace dans la fenêtre. Entrées : aucune. Sortie : aucune.
                // Erreurs : aucune. Dépendances : gestes.
                function espace(): void { gestes.keyClick(Qt.Key_Space, Qt.NoModifier, -1) }
            }
        }
    }
}
