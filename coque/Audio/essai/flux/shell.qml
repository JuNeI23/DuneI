import QtQuick
import Quickshell
import Quickshell.Io
import "Theme"
import "Audio"
import "Applications"

// Coque d'essai de EtatFlux, sans fenêtre, sur des nœuds factices.
// Rôle : porte un EtatFlux non lié (« lier » faux), construit et détruit à la commande « ouvrir » comme la page qui
// le porte, dont tests/test_audio.py (EtatFluxTest) ajoute, change et retire les nœuds par IPC (cible « flux »), puis
// lit le modèle. Les nœuds vivent dans la coque d'essai et non dans EtatFlux : un nœud ajouté avant « ouvrir » joue
// déjà quand EtatFlux est construit. Un nœud factice est une façade JavaScript dont chaque membre
// se lit, au moment de la lecture, sur une réserve QtObject : « id » est un nom réservé en QML, qu'aucun QtObject ne
// peut porter, et la façade garde les signaux de changement de la réserve. Un changement sur place (ready,
// properties) touche donc la seule réserve, sans remplacer la liste des nœuds, comme pour un vrai PwNode : EtatFlux
// ne le voit que s'il suit les propriétés de chaque nœud. Aucun nœud PipeWire réel n'est lié ni modifié.
// Entrées : DUNEI_TOKENS_DIR, lu par Theme. Sortie : « essai : prêt » une fois les jetons lus ; « essai : insertion
// <clé> » à chaque ligne insérée dans le modèle, « essai : retrait <clé> » à chaque ligne ôtée. Commandes : voir
// l'IpcHandler.
// Erreurs : celles de Theme et des liaisons, dans le journal. Dépendances : quickshell ≥ 0.3 (Quickshell.Io), modules
// Audio, Theme et Applications, par les liens posés sous cette racine.
ShellRoot {
    id: essai

    // Nœuds factices passés à EtatFlux (façades), et leurs réserves, par clé.
    property var noeuds: []
    property var reserves: ({})

    // journal — écrit une ligne lisible par le test. Entrées : cle ; valeur, facultative. Sortie : aucune.
    // Erreurs : aucune.
    function journal(cle, valeur = "") { console.info(("essai : " + cle + " " + valeur).trim()) }

    // facade — nœud factice vu par EtatFlux. Chaque membre est lu sur la réserve à chaque lecture : une liaison qui le
    // lit dépend ainsi de la propriété de la réserve et se réévalue à son changement.
    // Entrée : r, réserve (Reserve). Sortie : objet {id, name, isStream, isSink, audio (la réserve, ou null sans
    // audio), ready, properties}. Erreurs : aucune.
    function facade(r) {
        return { get id() { return r.ident }, get name() { return r.name }, get isStream() { return r.isStream },
                 get isSink() { return r.isSink }, get audio() { return r.audio ? r : null },
                 get ready() { return r.ready }, get properties() { return r.properties } }
    }

    // Réserve d'un nœud factice : les membres de PwNode que lit EtatFlux, l'identifiant sous le nom « ident ».
    component Reserve: QtObject {
        property int ident
        property string name
        property bool isStream
        property bool isSink
        property bool audio
        property bool ready
        property var properties: null
    }
    Component { id: fabrique; Reserve {} }

    // EtatFlux, construit à la commande « ouvrir » comme par la page qui le porte : sa fenêtre d'ouverture part de là.
    LazyLoader {
        id: porteur
        active: false
        EtatFlux { lier: false; noeuds: essai.noeuds }
    }
    readonly property var flux: porteur.item

    // Journal des insertions et des retraits du modèle, pour vérifier qu'une ligne change sur place. Les lignes
    // insérées pendant la construction de EtatFlux précèdent ce branchement et ne sont pas journalisées.
    Connections {
        target: essai.flux?.modele ?? null
        function onRowsInserted(parent, premier, dernier) {
            for (let i = premier; i <= dernier; i++) essai.journal("insertion", essai.flux.modele.get(i).cle)
        }
        function onRowsAboutToBeRemoved(parent, premier, dernier) {
            for (let i = premier; i <= dernier; i++) essai.journal("retrait", essai.flux.modele.get(i).cle)
        }
    }

    // Prêt une fois les jetons lus, la présence minimale en venant.
    Component.onCompleted: if (Theme.ready) essai.journal("prêt")
    Connections { target: Theme; function onReadyChanged() { if (Theme.ready) essai.journal("prêt") } }

    IpcHandler {
        target: "flux"

        // ajouter — ajoute un nœud factice à la liste, qui est remplacée comme Pipewire.nodes à l'arrivée d'un nœud.
        // Entrée : json, {id, name, isStream, isSink, audio (booléen), ready, properties (objet ou null)}.
        // Sortie : aucune. Erreurs : JSON illisible, au journal. Dépendances : fabrique, facade.
        function ajouter(json: string): void {
            const d = JSON.parse(json)
            const r = fabrique.createObject(essai, {ident: d.id, name: d.name, isStream: d.isStream, isSink: d.isSink,
                                                    audio: d.audio, ready: d.ready, properties: d.properties})
            essai.reserves[String(d.id)] = r
            essai.noeuds = essai.noeuds.concat([essai.facade(r)])
        }

        // changer — change sur place la réserve d'un nœud, sans toucher à la liste : les propriétés d'abord, puis
        // ready, dans l'ordre où PipeWire lie un nœud. Entrées : cle ; json, {properties?, ready?}. Sortie : aucune.
        // Erreurs : clé inconnue, au journal. Dépendances : reserves.
        function changer(cle: string, json: string): void {
            const d = JSON.parse(json), r = essai.reserves[cle]
            if ("properties" in d) r.properties = d.properties
            if ("ready" in d) r.ready = d.ready
        }

        // enlever — retire un nœud de la liste et détruit sa réserve, comme PipeWire à la fin d'un flux.
        // Entrée : cle. Sortie : aucune. Erreurs : clé inconnue, au journal. Dépendances : reserves.
        function enlever(cle: string): void {
            essai.noeuds = essai.noeuds.filter(n => String(n.id) !== cle)
            essai.reserves[cle].destroy()
            delete essai.reserves[cle]
        }

        // ouvrir — construit ou détruit EtatFlux, comme l'ouverture ou la fermeture de la page. Entrée : valeur.
        // Sortie : aucune ; vrai, EtatFlux est construit avant le retour. Erreurs : aucune. Dépendances : porteur.
        function ouvrir(valeur: bool): void { porteur.active = valeur }

        // figer — fige ou libère la liste, comme le survol de la carte. Entrée : valeur. Sortie : aucune.
        // Erreurs : EtatFlux non construit, au journal.
        function figer(valeur: bool): void { essai.flux.fige = valeur }

        // retirer — ôte une ligne partie, comme la page une fois sa rangée repliée. Entrée : cle. Sortie : aucune.
        // Erreurs : EtatFlux non construit, au journal. Dépendances : EtatFlux.retirer.
        function retirer(cle: string): void { essai.flux.retirer(cle) }

        // etat — modèle de EtatFlux en JSON. Entrées : aucune. Sortie : {lignes: [{cle, inerte, part, nom, aide,
        // image, initiale}], nombre} ; sans EtatFlux construit, aucune ligne. Erreurs : aucune.
        function etat(): string {
            const f = essai.flux, lignes = []
            for (let i = 0; i < (f?.modele.count ?? 0); i++) {
                const l = f.modele.get(i)
                lignes.push({cle: l.cle, inerte: l.inerte, part: l.part, nom: l.nom, aide: l.aide, image: l.image,
                             initiale: l.initiale})
            }
            return JSON.stringify({lignes, nombre: f?.nombre ?? 0})
        }

        // icone — image que Applications donne à un nom d'icône, pour comparaison. Entrée : nom. Sortie : url.
        // Erreurs : aucune. Dépendances : Applications.icone.
        function icone(nom: string): string { return Applications.icone(nom) }
    }
}
