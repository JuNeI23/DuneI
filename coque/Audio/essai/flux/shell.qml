import QtQuick
import Quickshell
import Quickshell.Io
import "Theme"
import "Audio"
import "Applications"

// Coque d'essai de EtatFlux, sans fenêtre, sur des nœuds factices.
// Rôle : porte un EtatFlux non lié (« lier » faux) dont tests/test_audio.py (EtatFluxTest) ajoute, change et retire
// les nœuds par IPC (cible « flux »), puis lit le modèle. Un nœud factice est une façade JavaScript dont chaque membre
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

    EtatFlux { id: flux; lier: false; noeuds: essai.noeuds }

    // Journal des insertions et des retraits du modèle, pour vérifier qu'une ligne change sur place.
    Connections {
        target: flux.modele
        function onRowsInserted(parent, premier, dernier) {
            for (let i = premier; i <= dernier; i++) essai.journal("insertion", flux.modele.get(i).cle)
        }
        function onRowsAboutToBeRemoved(parent, premier, dernier) {
            for (let i = premier; i <= dernier; i++) essai.journal("retrait", flux.modele.get(i).cle)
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

        // figer — fige ou libère la liste, comme le survol de la carte. Entrée : valeur. Sortie : aucune.
        // Erreurs : aucune.
        function figer(valeur: bool): void { flux.fige = valeur }

        // retirer — ôte une ligne partie, comme la page une fois sa rangée repliée. Entrée : cle. Sortie : aucune.
        // Erreurs : aucune. Dépendances : EtatFlux.retirer.
        function retirer(cle: string): void { flux.retirer(cle) }

        // etat — modèle de EtatFlux en JSON. Entrées : aucune. Sortie : {lignes: [{cle, inerte, part, nom, aide,
        // image}], nombre}. Erreurs : aucune.
        function etat(): string {
            const lignes = []
            for (let i = 0; i < flux.modele.count; i++) {
                const l = flux.modele.get(i)
                lignes.push({cle: l.cle, inerte: l.inerte, part: l.part, nom: l.nom, aide: l.aide, image: l.image})
            }
            return JSON.stringify({lignes, nombre: flux.nombre})
        }

        // icone — image que Applications donne à un nom d'icône, pour comparaison. Entrée : nom. Sortie : url.
        // Erreurs : aucune. Dépendances : Applications.icone.
        function icone(nom: string): string { return Applications.icone(nom) }
    }
}
