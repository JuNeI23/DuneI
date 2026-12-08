pragma Singleton
import QtQuick
import Quickshell
import Quickshell.Io
import Quickshell.Services.Pipewire
import "audio.js" as Audio
import "../Parametres"

// EtatAudio — état et actions de l'audio pour la coque, adossés à Quickshell.Services.Pipewire (L2-12).
// Rôle : lit les sorties et entrées matérielles, la sortie et l'entrée par défaut, leur volume et leur sourdine ; porte
// les actions de la barre et du popover ; et décide seul des annonces de la presqu'île (spec, « Déclenchement »).
// Règles d'annonce :
// - une garde de liaison d'une seconde suit le démarrage, chaque liaison d'un nœud (ready qui passe à vrai, réveil
//   compris) et chaque changement de défaut ; volume et sourdine y sont ignorés ;
// - un défaut est comparé au dernier nœud non nul connu, par son identifiant : une phase nulle suivie du même nœud
//   (micro d'un casque qui s'éteint) n'annonce rien, et le premier défaut connu ne compte pas ;
// - un changement de sortie annonce « sortie » avant de poser la garde ; un changement d'entrée attend 150 ms et
//   s'efface si une annonce de sortie survient dans l'intervalle, ou s'il suit une annonce de sortie de moins d'une
//   seconde (audio.js, fusionner) : la sortie l'emporte, qu'elle arrive avant ou après l'entrée ;
// - le volume de la sortie hors garde annonce « volume », sa sourdine « son », la sourdine de l'entrée « micro » ;
// - tant qu'un popover audio est ouvert, sur quelque écran que ce soit, rien n'est annoncé ;
// - la page Son des Paramètres pose une garde de geste d'une seconde (poserGardeGeste) juste avant chaque geste : la
//   page montre déjà la valeur, la presqu'île se tait ; les touches de volume du clavier, elles, annoncent.
// Entrées : tenirPopover(proprietaire, ouvert), appelé par l'indicateur de chaque barre à chaque changement de son
// popover et à sa destruction ; poserGardeGeste(), appelé par la page Son avant chaque geste.
// Sorties : sorties, entrees, listes de PwNode ; sortie, entree, défauts courants (null pendant une bascule) ;
// presente, vrai si une sortie existe ; popoverOuvert, vrai tant qu'au moins un popover audio est ouvert ; volume,
// niveauMicro (0 à 100), muet, micMuet, qui gardent leur dernière valeur tant que le défaut est nul ;
// annonceCourante, dernière annonce émise ; signal annoncer(annonce), objet { genre, appareil, texte, coupe, butee }
// (butee : « haut », « bas » ou vide) construit par audio.js (annonce). À l'instant où annoncer est émis, volume et
// muet peuvent valoir encore leur valeur précédente (les liaisons se réévaluent après le gestionnaire du signal de
// PipeWire) : un lecteur lie EtatAudio.volume, il ne le recopie jamais dans son gestionnaire d'annoncer.
// Les Paramètres reçoivent les conditions « sortie » (une sortie existe) et « micro » (une entrée existe), à la
// construction et à chaque changement : la recherche ne propose Sortie et Micro que sur une machine qui les a.
// Erreurs : aucune ; sans défaut, les actions ne font rien.
// Dépendances : Quickshell (Singleton), Quickshell.Services.Pipewire (Pipewire, PwObjectTracker), audio.js (estSortie,
// estEntree, pourcent, dansGarde, fusionner, annonce), EtatParametres (declarer).
Singleton {
    id: etat

    readonly property var noeuds: Array.from(Pipewire.nodes.values ?? [])
    readonly property var sorties: noeuds.filter(Audio.estSortie)
    readonly property var entrees: noeuds.filter(Audio.estEntree)
    readonly property var sortie: Pipewire.defaultAudioSink
    readonly property var entree: Pipewire.defaultAudioSource
    readonly property bool presente: sorties.length > 0
    readonly property int volume: memoire.volume
    readonly property int niveauMicro: memoire.niveauMicro
    readonly property bool muet: memoire.muet
    readonly property bool micMuet: memoire.micMuet
    // Propriétaires des popovers audio ouverts (un indicateur par barre, donc par écran) : un ensemble et non un
    // drapeau, pour qu'une barre ne referme pas le popover d'une autre et qu'une fermeture répétée reste sans effet.
    property var proprietaires: []
    readonly property bool popoverOuvert: proprietaires.length > 0
    property var annonceCourante: null
    signal annoncer(var annonce)

    // Mémoire de l'état : dernières valeurs lues sur un défaut lié, identifiants des derniers défauts non nuls (-1 :
    // aucun encore), fin de la garde de liaison et instant de la dernière annonce de sortie.
    QtObject {
        id: memoire
        property int volume: 0
        property int niveauMicro: 0
        property bool muet: false
        property bool micMuet: false
        property int idSortie: -1
        property int idEntree: -1
        property real finGarde: Date.now() + 1000
        property real finGeste: 0
        property real derniereSortieMs: -Infinity
    }

    // Les valeurs suivent le défaut lié ; défaut nul ou non lié, la liaison se suspend et la valeur reste.
    Binding { target: memoire; property: "volume"; when: etat.sortie?.ready ?? false; restoreMode: Binding.RestoreNone; value: Audio.pourcent(etat.sortie?.audio?.volume) }
    Binding { target: memoire; property: "muet"; when: etat.sortie?.ready ?? false; restoreMode: Binding.RestoreNone; value: etat.sortie?.audio?.muted ?? false }
    Binding { target: memoire; property: "niveauMicro"; when: etat.entree?.ready ?? false; restoreMode: Binding.RestoreNone; value: Audio.pourcent(etat.entree?.audio?.volume) }
    Binding { target: memoire; property: "micMuet"; when: etat.entree?.ready ?? false; restoreMode: Binding.RestoreNone; value: etat.entree?.audio?.muted ?? false }

    // Défauts déjà connus à la création du singleton (création tardive, rechargement) : ils sont le premier défaut,
    // que onSortieChanged et onEntreeChanged ne voient pas passer.
    Component.onCompleted: {
        memoire.idSortie = sortie?.id ?? -1
        memoire.idEntree = entree?.id ?? -1
        declarer()
    }
    onPresenteChanged: declarer()
    onEntreesChanged: declarer()

    // Appelé par le script dunei-volume quand le volume reste inchangé après une pression de touche.
    IpcHandler {
        target: "audio"

        // buter — voir etat.buter. Entrée : sens, « haut » ou « bas ». Sortie : aucune. Erreurs : aucune.
        // Dépendances : etat.buter.
        function buter(sens: string): void { etat.buter(sens) }
    }

    // Sans liaison, volume et sourdine des défauts valent 0 et ne se notifient pas.
    PwObjectTracker { objects: [etat.sortie, etat.entree] }

    onSortieChanged: if (sortie && sortie.id !== memoire.idSortie) {
        const premier = memoire.idSortie === -1
        memoire.idSortie = sortie.id
        if (!premier) {
            attenteEntree.stop()
            memoire.derniereSortieMs = Date.now()
            emettre("sortie")
        }
        poserGarde()
    }

    onEntreeChanged: if (entree && entree.id !== memoire.idEntree) {
        const premier = memoire.idEntree === -1
        memoire.idEntree = entree.id
        if (!premier && !Audio.fusionner("entree", memoire.derniereSortieMs, Date.now())) attenteEntree.restart()
        poserGarde()
    }

    // Attente d'une annonce d'entrée, que la sortie du même appareil peut encore effacer ; une entrée redevenue nulle
    // entre-temps n'est pas annoncée.
    Timer { id: attenteEntree; interval: 150; onTriggered: if (etat.entree) etat.emettre("entree") }

    // Liaison d'un défaut (démarrage, reconnexion, réveil) : WirePlumber rétablit ses valeurs, rien n'est annoncé.
    Connections {
        target: etat.sortie
        function onReadyChanged() { if (etat.sortie.ready) etat.poserGarde() }
    }
    Connections {
        target: etat.entree
        function onReadyChanged() { if (etat.entree.ready) etat.poserGarde() }
    }

    Connections {
        target: etat.sortie?.audio ?? null
        function onVolumesChanged() { etat.signaler("volume") }
        function onMutedChanged() { etat.signaler("son") }
    }
    Connections {
        target: etat.entree?.audio ?? null
        function onMutedChanged() { etat.signaler("micro") }
    }

    // tenirPopover — inscrit ou retire le popover audio d'un propriétaire parmi les popovers ouverts ; idempotent.
    // Entrées : proprietaire, l'indicateur qui porte le popover (toute valeur comparable par identité) ; ouvert, vrai
    // s'il est ouvert. Sortie : met à jour proprietaires, donc popoverOuvert. Erreurs : aucune ; retirer un
    // propriétaire absent ne change rien. Dépendances : aucune.
    function tenirPopover(proprietaire, ouvert: bool): void {
        const autres = proprietaires.filter(p => p !== proprietaire)
        proprietaires = ouvert ? autres.concat([proprietaire]) : autres
    }

    // poserGarde — ouvre la garde de liaison pour une seconde.
    // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : memoire.
    function poserGarde(): void {
        memoire.finGarde = Date.now() + 1000
    }

    // poserGardeGeste — ouvre la garde des gestes de la page Son pour une seconde, la durée de la garde de liaison.
    // Entrées : aucune. Sortie : aucune ; emettre se tait tant qu'elle dure. Erreurs : aucune. Dépendances : memoire.
    function poserGardeGeste(): void {
        memoire.finGeste = Date.now() + 1000
    }

    // declarer — déclare aux Paramètres les conditions « sortie » et « micro », vraies quand une sortie ou une entrée
    // existe. Entrées, sortie, erreurs : aucune. Dépendances : EtatParametres.declarer, presente, entrees.
    function declarer(): void {
        EtatParametres.declarer("sortie", presente)
        EtatParametres.declarer("micro", entrees.length > 0)
    }

    // signaler — annonce un changement de volume ou de sourdine, sauf pendant la garde de liaison.
    // Entrée : genre, « volume », « son » ou « micro ». Sortie : aucune. Erreurs : aucune.
    // Dépendances : audio.js (dansGarde), emettre.
    function signaler(genre: string): void {
        if (!Audio.dansGarde(Date.now(), memoire.finGarde)) emettre(genre)
    }

    // emettre — construit l'annonce, la retient dans annonceCourante et l'émet, sauf popover ouvert ou garde des
    // gestes posée.
    // Entrées : genre, « volume », « micro », « sortie » ou « entree » ; butee, « haut » ou « bas » (facultatif,
    // vide par défaut), propre au genre « volume ». Sortie : aucune ; signal annoncer, émis avant
    // que volume et muet ne suivent le nœud : les lecteurs les lient, ils ne les recopient pas ici.
    // Erreurs : aucune. Dépendances : audio.js (annonce, dansGarde), sortie, entree, muet, micMuet.
    function emettre(genre: string, butee): void {
        if (popoverOuvert || Audio.dansGarde(Date.now(), memoire.finGeste)) return
        annonceCourante = Audio.annonce(genre, sortie, entree, sortie?.audio?.muted ?? muet,
                                        entree?.audio?.muted ?? micMuet, butee ?? "")
        annoncer(annonceCourante)
    }

    // buter — annonce que le volume ne peut plus monter ou descendre (butée), appelée par dunei-volume.
    // Entrée : sens, « haut » ou « bas ». Sortie : aucune ; annonce « volume » portant butee, sauf popover ouvert.
    // Erreurs : aucune. Dépendances : emettre.
    function buter(sens: string): void {
        emettre("volume", sens)
    }

    // reglerVolume — règle le volume de la sortie par défaut, sans toucher sa sourdine.
    // Entrée : pourcent, de 0 à 100. Sortie : aucune. Erreurs : sans sortie liée, rien. Dépendances : sortie.
    function reglerVolume(pourcent: int): void {
        if (sortie?.audio) sortie.audio.volume = pourcent / 100
    }

    // reglerMicro — règle le niveau de l'entrée par défaut, sans toucher sa sourdine.
    // Entrée : pourcent, de 0 à 100. Sortie : aucune. Erreurs : sans entrée liée, rien. Dépendances : entree.
    function reglerMicro(pourcent: int): void {
        if (entree?.audio) entree.audio.volume = pourcent / 100
    }

    // basculerSon — coupe ou rétablit la sortie par défaut.
    // Entrées : aucune. Sortie : aucune. Erreurs : sans sortie liée, rien. Dépendances : sortie.
    function basculerSon(): void {
        if (sortie?.audio) sortie.audio.muted = !sortie.audio.muted
    }

    // basculerMicro — coupe ou rétablit l'entrée par défaut.
    // Entrées : aucune. Sortie : aucune. Erreurs : sans entrée liée, rien. Dépendances : entree.
    function basculerMicro(): void {
        if (entree?.audio) entree.audio.muted = !entree.audio.muted
    }

    // choisirSortie — fait d'un nœud la sortie par défaut ; WirePlumber l'applique en quelques millisecondes.
    // Entrée : n, un PwNode de sorties. Sortie : aucune. Erreurs : aucune. Dépendances : Pipewire.
    function choisirSortie(n): void {
        Pipewire.preferredDefaultAudioSink = n
    }

    // choisirEntree — fait d'un nœud l'entrée par défaut.
    // Entrée : n, un PwNode de entrees. Sortie : aucune. Erreurs : aucune. Dépendances : Pipewire.
    function choisirEntree(n): void {
        Pipewire.preferredDefaultAudioSource = n
    }
}
