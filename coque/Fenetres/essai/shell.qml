import QtQuick
import Quickshell
import Quickshell.Io
import "Theme"
import "Fenetres"
import "Fenetres/zones.js" as Zones

// Coque d'essai des fenêtres (L2-42), sans aucune fenêtre : calcul des zones et singleton EtatFenetres.
// Rôle : expose par IPC (cible « essai ») les fonctions pures de zones.js, et pilote EtatFenetres nourri d'un substitut
// de fenêtres et d'écrans, ses commandes étant consignées au lieu d'être envoyées à Hyprland, pour que
// tests/test_fenetres.py les éprouve dans un vrai Quickshell.
// Entrées : commandes IPC essai calcul <fonction> <{"args": [...]} en JSON> ; pret ; substituer <JSON {fenetres,
// ecrans}> ; miseAJour ; survolFond <gx> <gy> ; quitterFond ; survolZone <adresse> ; quitterZone <adresse> ;
// survolEncart <true|false> ; agir <action> ; cacher ; evenement <nom> <données> ; etat.
// Sorties : calcul rend le résultat encodé en JSON, ou « erreur : <message> » si la fonction lève ; etat rend
// {cible, encart, glyphe, demandes, envois, changements} en JSON ; changements compte les réaffectations de la
// géométrie connue.
// Erreurs : nom de fonction inconnu ou JSON invalide (même forme de retour pour calcul).
// Dépendances : quickshell ≥ 0.3 (Quickshell.Io), Theme, EtatFenetres, zones.js (liens dans essai/Theme,
// essai/Composants et essai/Fenetres/, car Quickshell ne suit pas les imports hors du dossier de la coque).
ShellRoot {
    id: racine

    property int changements: 0

    Component.onCompleted: console.log("essai : prêt")

    // onFenetresChanged — compte les réaffectations de la géométrie connue, pour vérifier qu'une relecture identique
    // n'en fait aucune. Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : EtatFenetres.
    Connections {
        target: EtatFenetres
        function onFenetresChanged() { racine.changements++ }
    }

    IpcHandler {
        target: "essai"

        // calcul — appelle une fonction exportée de zones.js.
        // Entrées : nom, le nom de la fonction ; json, un objet JSON {"args": [...]}.
        // Sortie : le résultat en JSON, ou « erreur : <message> ». Erreurs : voir ci-dessus. Dépendances : Zones.
        function calcul(nom: string, json: string): string {
            try {
                return JSON.stringify(Zones[nom](...JSON.parse(json).args))
            } catch (e) {
                return "erreur : " + e.message
            }
        }

        // pret — vrai quand les jetons sont chargés. Entrées : aucune. Sortie : booléen. Dépendances : Theme.
        function pret(): bool { return Theme.ready }

        // substituer — pose le substitut de Hyprland, sans le relire. Entrée : json, {fenetres, ecrans}.
        // Sortie : aucune. Erreurs : JSON invalide, journalisé par Quickshell. Dépendances : EtatFenetres.
        function substituer(json: string): void { EtatFenetres.substitut = JSON.parse(json) }

        // miseAJour — simule la mise à jour qui suit une relecture : la géométrie connue devient celle du substitut.
        // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : EtatFenetres.relire.
        function miseAJour(): void { EtatFenetres.relire() }

        // survolFond, quitterFond, survolZone, quitterZone, survolEncart, agir, cacher, evenement — relais vers les
        // fonctions de même nom d'EtatFenetres. Entrées : les leurs. Sortie : aucune. Erreurs : aucune.
        // Dépendances : EtatFenetres.
        function survolFond(gx: real, gy: real): void { EtatFenetres.survolFond(gx, gy) }
        function quitterFond(): void { EtatFenetres.quitterFond() }
        function survolZone(adresse: string): void { EtatFenetres.survolZone(adresse) }
        function quitterZone(adresse: string): void { EtatFenetres.quitterZone(adresse) }
        function survolEncart(dedans: bool): void { EtatFenetres.survolEncart(dedans) }
        function agir(action: string): void { EtatFenetres.agir(action) }
        function cacher(): void { EtatFenetres.cacher() }
        function evenement(nom: string, donnees: string): void { EtatFenetres.evenement(nom, donnees) }

        // etat — état publié par EtatFenetres. Entrées : aucune. Sortie : JSON {cible, encart (coin de la plaque, local
        // à l'écran de la fenêtre visée, ou null), glyphe, demandes, envois, changements}. Erreurs : aucune.
        // Dépendances : EtatFenetres, zones.js (encart, glyphe).
        function etat(): string {
            const f = EtatFenetres.fenetreCible
            const e = f ? EtatFenetres.ecrans.find(e => e.bureau === f.bureau) : null
            return JSON.stringify({ cible: EtatFenetres.cible, encart: f && e ? Zones.encart(f, e, EtatFenetres.jetons) : null,
                                    glyphe: f ? Zones.glyphe(f) : "", demandes: EtatFenetres.demandes,
                                    envois: EtatFenetres.envois, changements: racine.changements })
        }
    }
}
