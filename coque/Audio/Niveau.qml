import QtQuick
import Quickshell.Services.Pipewire
import "../Theme"
import "audio.js" as Audio

// Niveau — l'écoute d'un nœud PipeWire et la dynamique de sa bande de niveau (L2-66).
// Rôle : ouvre une écoute de crête (PwNodePeakMonitor) sur un nœud tant qu'elle est demandée, et en tire une valeur de
// 0 à 1 pour la bande d'une jauge : montée instantanée, retombée linéaire en une durée fixée par les jetons. L'écoute
// est un vrai flux de capture : elle n'existe que tant que « actif » est vrai, et jamais sur un micro Bluetooth (« bluez_input » :
// son niveau n'est jamais rendu ; la règle est celle de la fiche, pas une économie ; une sortie Bluetooth s'écoute). Hors écoute, la
// valeur retombe à 0 d'un coup.
// Entrées : noeud, nœud PipeWire (ou objet portant un « name » : l'essai y passe un faux nœud), nul permis ; actif,
// vrai tant que la page est montrée et la jauge audible (le propriétaire coupe aussi pour une jauge muette).
// Sorties : valeur, de 0 à 1 ; ecoute, vrai quand une écoute est demandée (actif) et permise (un nœud, qui n'est pas
// un micro Bluetooth) : c'est elle qui ouvre le PwNodePeakMonitor, ce n'est pas la preuve qu'il est déjà ouvert. La
// FrameAnimation de retombée ne tourne que tant que la valeur est au-dessus de sa cible : aucun travail par image au
// repos.
// Erreurs : aucune ; un nœud absent, micro Bluetooth, un « actif » faux ou des jetons non lus donnent une valeur de 0.
// Dépendances : Quickshell.Services.Pipewire (PwNodePeakMonitor, PwObjectTracker), Theme.son (niveauPlancherDb,
// niveauRetombee), audio.js (positionNiveau, retomber, estMicroBluetooth).
Item {
    id: niveau

    property var noeud: null
    property bool actif: false
    readonly property bool ecoute: actif && !!noeud && !Audio.estMicroBluetooth(noeud)
    readonly property real valeur: _valeur

    property real _valeur: 0
    // Position visée : celle de la crête, ou 0 hors écoute et tant que les jetons ne sont pas lus.
    readonly property real _cible: ecoute && Theme.son ? Audio.positionNiveau(moniteur.peak, Theme.son.niveauPlancherDb) : 0

    on_CibleChanged: if (_cible >= _valeur) _valeur = _cible
    onEcouteChanged: if (!ecoute) _valeur = 0

    // L'objet doit être suivi pour que ses propriétés soient lues ; il ne l'est que pendant l'écoute.
    PwObjectTracker { objects: niveau.ecoute ? [niveau.noeud] : [] }
    PwNodePeakMonitor { id: moniteur; node: niveau.ecoute ? niveau.noeud : null; enabled: niveau.ecoute }

    // Retombée : une image après l'autre, seulement tant que la valeur dépasse sa cible.
    FrameAnimation {
        running: niveau._valeur > niveau._cible
        // Sans jetons, la durée nulle fait retomber la valeur d'un coup (audio.js, retomber).
        onTriggered: niveau._valeur = Audio.retomber(niveau._valeur, niveau._cible, frameTime * 1000, Theme.son?.niveauRetombee ?? 0)
    }
}
