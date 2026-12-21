import QtQuick
import Quickshell.Io
import "../Presquile"

// OuvreuseEmojis — contrôleur du sélecteur d'émojis (L2-72) : une OuvreuseModule (ouverture dans la presqu'île de l'écran
// actif, prise du clavier, fermeture, voir coque/Presquile/OuvreuseModule.qml) sous la clé « emojis », au rang de la
// galerie, à laquelle elle ajoute la copie.
// Rôle : expose par IPC (cible « emojis ») basculer(), que lient SUPER + F12 et SUPER + XF86Favorites, et etat(). Dès
// qu'un émoji est choisi (signal choisi du module monté), il est passé en un seul argument à la commande de copie
// (wl-copy), dont un échec s'écrit au journal, et son usage est compté (Catalogue.noter) ; la fin du module (signal
// fini, après « Copié » ou aussitôt pour un abandon) la referme, par OuvreuseModule.
// Entrées : celles d'OuvreuseModule (presqu'îles, ecranActif, pleinEcran) ; commande, le programme de copie,
//           ["wl-copy"] par défaut. Les essais remplacent ecranActif, pleinEcran et commande.
// Sorties : celles d'OuvreuseModule (ouvert, cible, montee, famille, exclusif) ; un processus « commande <émoji> » à
//           chaque validation.
// Erreurs : celles d'OuvreuseModule ; un code de sortie non nul de la commande écrit « émojis : <programme> a échoué
//           (<code>) » au journal (le nom de base du premier élément de la commande, « commande » si elle est vide), le
//           presse-papiers reste inchangé.
// Dépendances : quickshell ≥ 0.3 (IpcHandler, Process), OuvreuseModule, Emojis, Catalogue (réveillé à la création).
OuvreuseModule {
    id: ouvreuse

    cle: "emojis"
    module: Component { Emojis {} }
    property var commande: ["wl-copy"]

    // Réveil du catalogue au démarrage de la coque : le singleton naît ici, sa lecture se fait en arrière-plan
    // (FileView, preload) et son analyse avant la première ouverture, qui ne la paie donc plus.
    Component.onCompleted: Catalogue.pret

    // copier — passe l'émoji à la commande de copie et compte son usage. Entrée : emoji, le caractère, transmis intact
    // en un seul argument. Sortie : aucune. Erreurs : un code non nul s'écrit au journal par le processus.
    // Dépendances : fabrique, Catalogue.noter.
    function copier(emoji) {
        fabrique.createObject(ouvreuse, { command: [...commande, emoji] })
        Catalogue.noter(emoji)
    }

    // Sélecteur monté : l'émoji choisi est copié aussitôt (sa fin referme, par OuvreuseModule).
    Connections {
        target: ouvreuse.montee
        ignoreUnknownSignals: true
        function onChoisi(emoji) { ouvreuse.copier(emoji) }
    }

    // Processus de copie, un par validation, détruit à sa sortie.
    Component {
        id: fabrique
        Process {
            running: true
            onExited: code => {
                if (code !== 0) console.warn("émojis : " + String(ouvreuse.commande[0] ?? "commande").split("/").pop()
                                             + " a échoué (" + code + ")")
                destroy()
            }
        }
    }

    IpcHandler {
        target: "emojis"

        // basculer — voir la fonction de l'ouvreuse. Entrées : aucune. Sortie : aucune. Erreurs : aucune.
        // Dépendances : ouvreuse.basculer.
        function basculer(): void { ouvreuse.basculer() }

        // etat — état du sélecteur en JSON : ouvert ; montee, vrai si le module est monté et visible ; focus, vrai s'il
        // a le focus de sa fenêtre ; clavier, vrai si sa fenêtre a le clavier du compositeur (la frappe l'atteint
        // seulement quand focus et clavier sont vrais) ; saisie, index et copie du module (« », −1 et « » sans module).
        // Entrées : aucune. Sortie : texte. Erreurs : aucune. Dépendances : ouvreuse (ouvert, montee).
        function etat(): string {
            const m = ouvreuse.montee
            return JSON.stringify({ ouvert: ouvreuse.ouvert, montee: !!m, focus: m?.activeFocus ?? false,
                clavier: m?.fenetreActive ?? false, saisie: m?.saisie ?? "", index: m?.index ?? -1, copie: m?.copie ?? "" })
        }
    }
}
