//@ pragma IconTheme DuneI
//@ pragma Env QSG_DISTANCEFIELD_ANTIALIASING=gray
import QtQuick
import QtTest
import Quickshell
import Quickshell.Io
import "Theme"
import "Composants"
import "Emojis"
import "Galerie"
import "Presquile"

// Coque d'essai du module Emojis (L2-72).
// Rôle : porte la vraie ouvreuse des émojis (OuvreuseEmojis, cible IPC « emojis ») et une vraie ouvreuse de la galerie
// (sans dossier ni générateur de miniatures), sur deux presqu'îles d'essai (écrans « A » et « B », une Scene chacune,
// bureaux sans Hyprland) ; chaque Scene vit dans une fenêtre flottante qui ne paraît jamais sous la plateforme
// offscreen, avec un TestCase de QtTest qui y presse de vraies touches (keyClick) : la frappe suit le chemin réel, du
// champ de recherche jusqu'au module. L'écran actif, le plein écran, la commande de copie (le faux wl-copy des essais)
// et le chemin du catalogue sont réglés par l'IPC ; la levée de la prise du clavier (clic hors de l'encoche), que
// HyprlandFocusGrab ne peut pas produire sans compositeur, est simulée. tests/test_emojis.py (ModuleTest, DelaiTest)
// la pilote.
// Entrées : DUNEI_TOKENS_DIR et DUNEI_ETAT_DIR, lus par Theme et par la mémoire d'usage ; QT_QPA_PLATFORM, posé à
// offscreen par le test. Commandes IPC (cible « emojis-essai ») : regler, cheminCatalogue, catalogue, presquiles,
// module, cle, molette, taper, valider, dehors, popover, poids, hauteurGalerie, jeton, modules, basculerGalerie, capturer.
// Sorties : « essai : prêt » au journal au démarrage ; le résultat de chaque appel IPC (JSON pour les objets).
// Erreurs : celles de Theme, dans le journal ; les commandes du module sont sans effet tant qu'il n'est pas monté.
// Dépendances : quickshell ≥ 0.3 (Quickshell.Io, FloatingWindow, Instantiator), QtTest (TestCase), modules Theme,
// Composants (Overlays), Emojis (OuvreuseEmojis, Catalogue), Galerie (Ouvreuse, Galerie), Presquile (Scene, Bureaux,
// Arbitre). Import : liens essai/Theme, Composants, Emojis, Galerie et Presquile ; catalogue.json, lien vers
// generated/emojis.json, remplace le catalogue déployé (et laisse DUNEI_ETAT_DIR à la seule mémoire d'usage).
ShellRoot {
    id: racine

    // Suite des modules arbitrés des presqu'îles d'essai, une entrée {nom, module} à chaque changement, module valant
    // « emojis », « galerie » ou « bureaux ».
    property var modules: []

    // Component.onCompleted — charge Theme, remplace le chemin du catalogue et signale que la coque est prête.
    // Entrées : aucune. Sortie : « essai : prêt » au journal. Erreurs : aucune. Dépendances : Theme, Catalogue.
    Component.onCompleted: {
        void Theme.tokens
        Catalogue.chemin = Quickshell.shellPath("catalogue.json")
        console.log("essai : prêt")
    }

    OuvreuseEmojis {
        id: emojis
        ecranActif: null
        pleinEcran: false
        commande: []
    }
    Ouvreuse {
        id: galerie
        ecranActif: emojis.ecranActif
        pleinEcran: emojis.pleinEcran
        commande: []
        vignettes: []
        galerie: Component { Galerie { dossier: ""; cache: "" } }
    }

    // nommer — nom lisible d'un module arbitré. Entrée : m, un composant. Sortie : « emojis », « galerie » ou
    // « bureaux ». Erreurs : aucune. Dépendances : emojis, galerie.
    function nommer(m) { return m === emojis.module ? "emojis" : m === galerie.module ? "galerie" : "bureaux" }

    Component { id: bureauxEssai; Bureaux { idActif: 0; special: "" } }

    // Presqu'îles d'essai, au contrat de Presquile vu par les ouvreuses : modelData (un écran factice, comparé par
    // identité), module, contenu, phase et fenetre nulle (aucune prise du clavier sans compositeur) ; testeur, le
    // TestCase de sa fenêtre.
    Instantiator {
        model: ListModel {
            ListElement { nom: "A" }
            ListElement { nom: "B" }
        }
        delegate: Item {
            id: presquileEssai
            required property string nom
            readonly property var modelData: ({ name: nom })
            readonly property Component module: arbitre.module
            readonly property alias contenu: scene.contenu
            readonly property alias phase: scene.phase
            readonly property var fenetre: null
            readonly property alias testeur: testeur
            readonly property alias sceneEssai: scene

            function demander(cle: string, composant: Component, priorite: int): void { arbitre.demander(cle, composant, priorite) }
            function liberer(cle: string): void { arbitre.liberer(cle) }
            Arbitre { id: arbitre; defaut: bureauxEssai }

            FloatingWindow {
                implicitWidth: 800
                implicitHeight: 200
                color: "transparent"

                Scene {
                    id: scene
                    ecran: presquileEssai.modelData
                    module: presquileEssai.module
                    reserve: galerie.hauteurModule
                }
                TestCase { id: testeur; when: false; optional: true }
            }
            onModuleChanged: racine.modules.push({ nom: nom, module: racine.nommer(module) })
            Component.onCompleted: { emojis.inscrire(presquileEssai); galerie.inscrire(presquileEssai) }
            Component.onDestruction: { emojis.retirer(presquileEssai); galerie.retirer(presquileEssai) }
        }
    }

    IpcHandler {
        target: "emojis-essai"

        // regler — règle les ouvreuses d'essai. Entrées : actif, nom de l'écran actif ; plein, plein écran simulé ;
        // commande, programme de copie. Sortie : aucune. Erreurs : un nom inconnu laisse l'écran actif nul.
        // Dépendances : emojis (galerie suit son écran actif et son plein écran).
        function regler(actif: string, plein: bool, commande: string): void {
            emojis.ecranActif = emojis.presquiles.find(p => p.nom === actif)?.modelData ?? null
            emojis.pleinEcran = plein
            emojis.commande = [commande]
        }
        // cheminCatalogue — remplace le fichier du catalogue. Entrée : chemin, vide pour aucun. Sortie : aucune.
        // Erreurs : aucune. Dépendances : Catalogue.
        function cheminCatalogue(chemin: string): void { Catalogue.chemin = chemin }
        // catalogue — état du catalogue. Sortie : JSON {pret, absent, nombre}. Erreurs : aucune. Dépendances : Catalogue.
        function catalogue(): string {
            return JSON.stringify({ pret: Catalogue.pret, absent: Catalogue.absent, nombre: Catalogue.emojis.length })
        }
        // presquiles — les presqu'îles d'essai. Sortie : JSON [{nom, module, phase}]. Erreurs : aucune.
        // Dépendances : emojis.presquiles, nommer.
        function presquiles(): string {
            return JSON.stringify(emojis.presquiles.map(p => ({ nom: p.nom, module: racine.nommer(p.module), phase: p.phase })))
        }
        // module — photographie du module monté. Sortie : JSON {saisie, index, nombre, premiers (cinq premiers
        // éléments, {c, r}), debuts, categorie, libelle, copie, largeur, hauteur, defil (position visée de la bande),
        // largeurBande, pas}, « null » sans module monté.
        // Erreurs : aucune. Dépendances : emojis.montee.
        function module(): string {
            const m = emojis.montee
            return JSON.stringify(m ? { saisie: m.saisie, index: m.index, nombre: m.elements.length,
                premiers: m.elements.slice(0, 5).map(e => ({ c: e.c, r: e.r })), debuts: m.debuts,
                categorie: m.categorie, libelle: m.libelle, copie: m.copie, largeur: m.implicitWidth,
                hauteur: m.implicitHeight, defil: m._defil, largeurBande: m.largeurBande, pas: m.pas } : null)
        }
        // cle — presse une vraie touche dans la fenêtre de la presqu'île du module. Entrée : nom, « droite », « gauche »,
        // « tab », « majtab », « entree » ou « echap ». Sortie : aucune. Erreurs : un nom inconnu, ou l'ouvreuse
        // fermée, est sans effet. Dépendances : emojis.cible (testeur).
        function cle(nom: string): void {
            const cles = { droite: Qt.Key_Right, gauche: Qt.Key_Left, tab: Qt.Key_Tab, majtab: Qt.Key_Tab,
                           entree: Qt.Key_Return, echap: Qt.Key_Escape }
            if (nom in cles) emojis.cible?.testeur.keyClick(cles[nom], nom === "majtab" ? Qt.ShiftModifier : Qt.NoModifier)
        }
        // molette — envoie un vrai événement de molette (angleDelta vertical) au module monté, par sa fenêtre, à une
        // position donnée. Entrées : x, y, dans le repère du module ; dy, angleDelta. Sortie : aucune.
        // Erreurs : sans effet sans module monté. Dépendances : emojis (montee, cible.testeur).
        function molette(x: real, y: real, dy: int): void {
            const m = emojis.montee
            if (m) emojis.cible.testeur.mouseWheel(m, x, y, 0, dy)
        }
        // taper — tape un texte, caractère par caractère, par de vraies touches. Entrée : texte. Sortie : aucune.
        // Erreurs : sans effet l'ouvreuse fermée. Dépendances : emojis.cible (testeur).
        function taper(texte: string): void { for (const c of texte) emojis.cible?.testeur.keyClick(c) }
        // valider — valide un émoji de la bande par son caractère. Entrée : c. Sortie : aucune.
        // Erreurs : sans effet sans module monté ou si c n'est pas dans la bande. Dépendances : emojis.montee.
        function valider(c: string): void {
            const m = emojis.montee
            m?.valider(m.elements.findIndex(e => e.c === c))
        }
        // dehors — simule la levée de la prise du clavier (clic hors de l'encoche), comme HyprlandFocusGrab.onCleared.
        // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : emojis.
        function dehors(): void { emojis.ouvert = false }
        // popover — le contextuel exclusif ouvert. Sortie : JSON « emojis », « galerie », « autre » ou null.
        // Erreurs : aucune. Dépendances : Overlays.
        function popover(): string {
            const o = Overlays.popover
            return JSON.stringify(o === emojis ? "emojis" : o === galerie ? "galerie" : o ? "autre" : null)
        }
        // poids — poids d'usage des émojis. Sortie : JSON {caractère: poids}. Erreurs : aucune. Dépendances : Catalogue.
        function poids(): string { return JSON.stringify(Catalogue.poids()) }
        // hauteurGalerie — hauteur du module de la galerie mesurée par son ouvreuse. Sortie : réel. Erreurs : aucune.
        // Dépendances : galerie.hauteurModule.
        function hauteurGalerie(): real { return galerie.hauteurModule }
        // jeton — lit un jeton de Theme.emojis. Entrée : nom. Sortie : sa valeur en JSON. Erreurs : aucune.
        // Dépendances : Theme.
        function jeton(nom: string): string { return JSON.stringify(Theme.emojis?.[nom]) }
        // modules — la suite des modules arbitrés. Sortie : JSON [{nom, module}]. Erreurs : aucune.
        // Dépendances : racine.modules.
        function modules(): string { return JSON.stringify(racine.modules) }
        // basculerGalerie — basculer() de l'ouvreuse de la galerie. Sortie : aucune. Erreurs : aucune.
        // Dépendances : galerie.
        function basculerGalerie(): void { galerie.basculer() }
        // capturer — enregistre la scène de la presqu'île du sélecteur en PNG, de façon asynchrone (sous offscreen, avec
        // QT_QUICK_BACKEND=rhi et QSG_RHI_BACKEND=opengl pour un rendu fidèle). Entrée : chemin, fichier à écrire.
        // Sortie : aucune ; « essai : capturé » au journal une fois l'image écrite. Erreurs : sans effet l'ouvreuse
        // fermée. Dépendances : emojis.cible (sceneEssai), grabToImage.
        function capturer(chemin: string): void {
            emojis.cible?.sceneEssai.grabToImage(r => { r.saveToFile(chemin); console.log("essai : capturé") })
        }
    }
}
