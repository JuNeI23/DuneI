//@ pragma IconTheme DuneI
import QtQuick
import Quickshell
import Quickshell.Io
import Quickshell.Services.Pipewire
import "Theme"
import "Partage"
import "Barre" as B

// Coque d'essai du témoin de partage (L3-02), dans une fenêtre offscreen.
// Rôle : accroche l'indicateur de la barre et son popover comme le fait Barre.qml, sur le vrai EtatPartage nourri de faux
// nœuds PipeWire ; l'arrêt d'un partage est consigné au lieu d'être lancé. tests/test_partage.py (TemoinTest) la pilote.
// Entrées : DUNEI_TOKENS_DIR, lu par Theme ; QT_QPA_PLATFORM=offscreen, posé par le test ; IPC « essai ».
// Sortie : « essai : prêt » à l'ouverture de la fenêtre. Erreurs : celles des liaisons, dans le journal.
// Dépendances : quickshell ≥ 0.3 (FloatingWindow, LazyLoader, IpcHandler, Pipewire), Partage, Barre ; liens essai/temoin/.
ShellRoot {
    id: essai
    property var lances: []

    Component.onCompleted: {
        EtatPartage.noeuds = []
        EtatPartage.lanceur = c => { lances = lances.concat([c]) }
    }

    LazyLoader {
        activeAsync: Theme.ready && Theme.motion !== null && Qt.platform.pluginName === "offscreen"

        FloatingWindow {
            implicitWidth: 400
            implicitHeight: 600
            Component.onCompleted: console.info("essai : prêt")

            B.Partage { id: temoin; x: 300; onOuvertChanged: popover.ouvert = ouvert }
            PopoverPartage { id: popover; heberge: true; ancre: temoin; onFerme: temoin.ouvert = false }
            // Contenu construit comme par CadrePopovers : un Loader asynchrone.
            Loader { y: 60; asynchronous: true; sourceComponent: popover.contenu }

            IpcHandler {
                target: "essai"

                // noeuds — remplace les nœuds PipeWire. Entrée : json, {"n": [[id, nom, genre], …]}, genre « VideoSource »,
                // « AudioSink » ou autre nom de PwNodeType. Sortie : aucune. Erreurs : JSON invalide, l'appel échoue.
                function noeuds(json: string): void {
                    EtatPartage.noeuds = JSON.parse(json).n.map(([id, name, genre]) => ({ id, name, type: PwNodeType[genre] }))
                }
                // reprendre — le partage 41 se termine, puis un nouveau reprend aussitôt son identifiant. Entrées, sortie : aucune.
                function reprendre(): void {
                    const n = id => ({ id, name: "xdg-desktop-portal-hyprland", type: PwNodeType.VideoSource })
                    EtatPartage.noeuds = [n(52)]
                    EtatPartage.noeuds = [n(52), n(41)]
                }
                // accorder — comme un choix fait dans la coque. Entrée : libelle. Sortie : aucune.
                function accorder(libelle: string): void { EtatPartage.annoncer(libelle) }
                // cliquer — clic sur l'indicateur. Entrées, sortie : aucune.
                function cliquer(): void { temoin.clicked() }
                // arreter — clic sur « Arrêter » de la ligne i. Entrée : i. Sortie : aucune.
                function arreter(i: int): void { popover.panneau.lignes.itemAt(i).bouton.clicked() }

                // etat — en JSON : partages, commandes lancées, indicateur (visible, presence, ouvert), popover (ouvert,
                // hauteur, exclusif) et ses lignes {titre, libelle, y, hauteur, opacite}. Erreurs : aucune.
                function etat(): string {
                    const l = popover.panneau?.lignes
                    return JSON.stringify({ partages: EtatPartage.partages, lances: essai.lances, visible: temoin.visible,
                        icone: temoin.icone, presence: temoin.presence, temoin: temoin.ouvert, popover: popover.ouvert,
                        hauteur: popover.panneau?.implicitHeight ?? 0, largeur: popover.panneau?.implicitWidth ?? 0,
                        lignes: Array.from({ length: l?.count ?? 0 }, (_, i) => l.itemAt(i)).map(e => ({
                            titre: e.titre, libelle: e.libelle, y: e.y, hauteur: e.height, opacite: e.opacity })) })
                }
            }
        }
    }
}
