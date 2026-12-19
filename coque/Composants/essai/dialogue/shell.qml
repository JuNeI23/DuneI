import QtQuick
import QtTest
import Quickshell
import Quickshell.Io
import "Theme"
import "Composants"

// Coque d'essai du dialogue modal (L2-102) : une FloatingWindow de 480 × 320, plus petite que l'écran virtuel, porte un
// Bouton « avant », focalisé au départ, et un DialogueModal ; les touches y sont synthétisées par le TestEvent de
// QtTest. Garde de plateforme, comme la coque d'essai du clavier : la fenêtre ne se construit que sous offscreen, où
// elle ne paraît jamais à l'écran et où les touches n'atteignent pas le bureau.
// Entrées : DUNEI_TOKENS_DIR, lu par Theme ; QT_QPA_PLATFORM, posé à offscreen par le test.
// Sortie : « essai : plateforme <nom> » au chargement, « essai : prêt true » à l'ouverture de la fenêtre, puis
// « essai : etat <json> » à chaque appel de etat ; « essai ouvrir » ouvre le dialogue et « essai touche
// <entree|echap|tab> » frappe une touche.
// Erreurs : celles de Theme et des liaisons, dans le journal ; un nom de touche inconnu lève une TypeError.
// Dépendances : quickshell ≥ 0.3 (FloatingWindow, LazyLoader, IpcHandler), QtTest (TestEvent), modules Theme et
// Composants, par les liens Theme -> ../../../Theme et Composants -> ../../../Composants.
ShellRoot {
    id: essai

    // journal — écrit une ligne lisible par le test.
    // Entrées : cle, nom de la mesure ; valeur, son résultat. Sortie : aucune ; « essai : <cle> <valeur> ».
    // Erreurs : aucune. Dépendances : console.
    function journal(cle, valeur) {
        console.info("essai : " + cle + " " + valeur)
    }

    Component.onCompleted: journal("plateforme", Qt.platform.pluginName)

    LazyLoader {
        activeAsync: Theme.ready && Qt.platform.pluginName === "offscreen"

        FloatingWindow {
            id: fenetre

            property int neutres: 0
            property int principaux: 0

            implicitWidth: 480
            implicitHeight: 320
            color: "transparent"
            Component.onCompleted: { avant.forceActiveFocus(); essai.journal("prêt", true) }

            Surface {
                anchors.fill: parent

                Bouton { id: avant; text: "avant"; x: 16; y: 16 }

                DialogueModal {
                    id: dialogue
                    titre: "Garder ce réglage ?"
                    texte: "L'ancien réglage revient dans 15 s."
                    libelleNeutre: "Rétablir"
                    libellePrincipal: "Garder"
                    onNeutre: { fenetre.neutres++; ouvert = false }
                    onPrincipal: { fenetre.principaux++; ouvert = false }
                }
            }

            TestEvent { id: clavier }

            IpcHandler {
                target: "essai"

                // ouvrir — ouvre le dialogue. Entrées : aucune. Sortie : aucune. Erreurs : aucune.
                // Dépendances : dialogue.
                function ouvrir(): void { dialogue.ouvert = true }

                // touche — frappe une touche dans la fenêtre. Entrée : nom, « entree », « echap » ou « tab ».
                // Sortie : aucune. Erreurs : TypeError pour un nom inconnu. Dépendances : clavier (TestEvent).
                function touche(nom: string): void {
                    clavier.keyClick(({ entree: Qt.Key_Return, echap: Qt.Key_Escape, tab: Qt.Key_Tab })[nom],
                                     Qt.NoModifier, -1)
                }

                // etat — journalise l'état du dialogue : ouvert, opacité de la carte, tailles du voile, de la fenêtre
                // et de l'écran, élément focalisé (avant, neutre, principal ou autre) et compte des signaux.
                // Entrées : aucune. Sortie : aucune ; « essai : etat <json> ». Erreurs : aucune.
                // Dépendances : dialogue, avant, fenetre, journal.
                function etat(): void {
                    const f = avant.Window.activeFocusItem
                    essai.journal("etat", JSON.stringify({
                        ouvert: dialogue.ouvert, opacite: dialogue.presence,
                        voile: [dialogue.voile.width, dialogue.voile.height],
                        fenetre: [fenetre.width, fenetre.height],
                        ecran: [fenetre.screen?.width ?? 0, fenetre.screen?.height ?? 0],
                        focus: f === avant ? "avant" : f === dialogue.boutonNeutre ? "neutre"
                             : f === dialogue.boutonPrincipal ? "principal" : String(f),
                        neutres: fenetre.neutres, principaux: fenetre.principaux }))
                }
            }
        }
    }
}
