import QtQuick
import Quickshell
import Quickshell.Io
import "nmcli.js" as Nmcli
import "Barre"
import "Reseau"
import "Deconnexion"
import "Parametres"

// Coque d'essai du module Reseau, sans aucune fenêtre.
// Rôle : expose par IPC (cible « reseau ») les fonctions pures de nmcli.js, et le singleton EtatReseau (cible
// « etat »), avec les indicateurs Reseau et Vpn de la barre qui le lisent, pour que tests/test_reseau.py les
// éprouve dans un vrai Quickshell.
// Entrées : commande IPC appeler <fonction> <{"args": [...]} en JSON>. Sortie : le résultat encodé en JSON, ou
// « erreur : <message> » si la fonction lève. Erreurs : nom de fonction inconnu, JSON invalide (même forme de
// retour). Dépendances : quickshell ≥ 0.3 (Quickshell.Io), nmcli.js (lien essai/nmcli.js, car Quickshell ne
// suit pas les imports hors du dossier de la coque ; liens essai/Barre, essai/Reseau et essai/Deconnexion pour la
// même raison ; Deconnexion y est neutralisé : ni fenêtre, ni clavier, ni exécution réelle).
ShellRoot {
    // Component.onCompleted — neutralise le singleton Deconnexion que le module Barre importe (Logo) : aucune
    // fenêtre, aucun clavier, et une exécution remplacée par une ligne de journal, pour qu'aucun clic sur un logo ne
    // puisse lancer de vraie commande. Entrées : aucune. Sortie : la ligne « reseau : prêt ». Erreurs : aucune.
    // Dépendances : Deconnexion, console.
    Component.onCompleted: {
        Deconnexion.fenetree = false
        Deconnexion.clavierExclusif = false
        Deconnexion.executeur = a => console.log("essai : exécuté " + a.id)
        console.log("reseau : prêt")
    }

    // Les deux lecteurs de EtatReseau : un seul moniteur doit tourner quand ils sont tous deux instanciés.
    Item {
        Reseau { id: reseau }
        Vpn { id: vpn }
    }

    // Réactive EtatReseau peu après son arrêt : le moniteur réel, tué par l'arrêt, ne doit pas se voir relancé
    // par sa sortie tardive sur l'état « actif » déjà rétabli.
    Timer {
        id: reprise
        interval: 300
        onTriggered: EtatReseau.actif = true
    }

    IpcHandler {
        target: "etat"

        // injecter — remplace le moniteur et la lecture de EtatReseau par « sh -c » et les redémarre.
        // Entrées : commande (moniteur), lecture. Sortie : aucune. Erreurs : aucune. Dépendances : EtatReseau.
        function injecter(commande: string, lecture: string): void {
            EtatReseau.actif = false; EtatReseau.relances = 0
            EtatReseau.surveille = ["sh", "-c", commande]; EtatReseau.lecture = ["sh", "-c", lecture]
            reprise.start()
        }

        // suspendre — suspend EtatReseau (actif faux) sans le relancer : le test éprouve ce que l'arrêt abandonne.
        // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : EtatReseau.
        function suspendre(): void { EtatReseau.actif = false }

        // valeur — propriété de EtatReseau, en JSON. Entrée : nom. Sortie : JSON. Erreurs : nom inconnu, « null ».
        // Dépendances : EtatReseau.
        function valeur(nom: string): string { return JSON.stringify(EtatReseau[nom] ?? null) }

        // joint — la condition « joint » déclarée aux Paramètres, face à l'état qui la fonde (L2-88). Entrées : aucune.
        // Sortie : JSON { actif, vrai si EtatReseau tient un réseau Wi-Fi joint ; declare, vrai si « joint » est parmi
        // EtatParametres.presents }. Erreurs : aucune. Dépendances : EtatReseau, EtatParametres.
        function joint(): string {
            return JSON.stringify({ actif: EtatReseau.reseauActif !== null, declare: EtatParametres.presents.includes("joint") })
        }

        // visibles — visibilité de Reseau et de Vpn, « reseau;vpn ». Sortie : texte. Dépendances : reseau, vpn.
        function visibles(): string { return `${reseau.visible};${vpn.visible}` }

        // executer — lance EtatReseau.executer et attend la fin par le journal.
        // Entrées : args, JSON {"args": [...]} ; mode, « sans » (fin réellement
        // undefined), « leve » (fin qui lève) ou autre. Sortie : aucune ; journalise « etat : fin <code> <sortie> ».
        // Erreurs : JSON invalide. Dépendances : EtatReseau.
        function executer(argumentsJson: string, mode: string): void {
            const args = JSON.parse(argumentsJson).args
            if (mode === "sans") EtatReseau.executer(args, undefined)
            else if (mode === "leve") EtatReseau.executer(args, () => { throw new Error("fin factice") })
            else EtatReseau.executer(args, (code, sortie) => console.log("etat : fin " + code + " " + sortie.split("\n")[0]))
        }
    }

    IpcHandler {
        target: "reseau"

        // appeler — appelle une fonction exportée de nmcli.js.
        // Entrées : fonction, son nom ; argumentsJson, un objet JSON {"args": [...]} (un tableau nu serait
        // déformé par la ligne de commande de qs ipc).
        // Sortie : le résultat en JSON, ou « erreur : <message> ». Erreurs : voir ci-dessus.
        // Dépendances : Nmcli.
        function appeler(fonction: string, argumentsJson: string): string {
            try {
                return JSON.stringify(Nmcli[fonction](...JSON.parse(argumentsJson).args))
            } catch (e) {
                return "erreur : " + e.message
            }
        }
    }
}
