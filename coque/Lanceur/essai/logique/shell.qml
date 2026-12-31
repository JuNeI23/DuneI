import QtQuick
import Quickshell
import Quickshell.Io
import "Lanceur"
import "Lanceur/lanceur.js" as Logique
import "Lanceur/calcul.js" as Calcul
import "Lanceur/fichiers.js" as Fichiers

// Coque d'essai de la logique du lanceur, sans aucune fenêtre.
// Rôle : expose par IPC (cible « essai ») les fonctions pures de lanceur.js, pour que tests/test_lanceur.py
// (LogiqueTest) les éprouve dans un vrai Quickshell.
// Entrées : commande IPC appeler <fonction> <{"args": [...]} en JSON>. Sortie : le résultat encodé en JSON, ou
// « erreur : <message> » si la fonction lève. Erreurs : nom de fonction inconnu, JSON invalide (même forme de
// retour). Dépendances : quickshell ≥ 0.3 (Quickshell.Io), lanceur.js, calcul.js et MemoireLanceur, par les liens
// du dossier essai/logique/Lanceur (des fichiers seuls, sans le qmldir du module, dont le singleton Lanceur
// exigerait le thème) et le lien essai/logique/Composants : Quickshell ne suit pas les imports hors du dossier de la
// coque, et lanceur.js comme MemoireLanceur importent ../Composants, résolu depuis leur lien.
// Commande IPC noter <clé> : note un lancement dans lanceur.json de DUNEI_ETAT_DIR.
ShellRoot {
    // Component.onCompleted — signale que la coque d'essai est prête.
    // Entrées : aucune. Sortie : la ligne « essai : prêt » dans le journal, que les tests attendent.
    // Erreurs : aucune. Dépendances : console.
    Component.onCompleted: console.log("essai : prêt")

    MemoireLanceur { id: memoire }

    IpcHandler {
        target: "essai"

        // appeler — appelle une fonction exportée de lanceur.js, à défaut de calcul.js.
        // Entrées : fonction, son nom ; argumentsJson, un objet JSON {"args": [...]} (un tableau nu serait déformé
        // par la ligne de commande de qs ipc). Sortie : le résultat en JSON, ou « erreur : <message> ».
        // Erreurs : voir ci-dessus. Dépendances : Logique, Calcul.
        function appeler(fonction: string, argumentsJson: string): string {
            try {
                return JSON.stringify((Logique[fonction] || Calcul[fonction])(...JSON.parse(argumentsJson).args))
            } catch (e) {
                return "erreur : " + e.message
            }
        }

        // chercherFichiers — recherche de fichiers dans une liste. Entrées : texte, réponse de dunei-fichiers ; saisie.
        // Sortie : les résultats en JSON. Erreurs : aucune. Dépendances : Fichiers.
        function chercherFichiers(texte: string, saisie: string): string {
            return JSON.stringify(Fichiers.chercher(Fichiers.lire(texte), saisie, 5))
        }

        // iconeFichier — nom d'icône d'un élément. Entrées : chemin, type. Sortie : texte. Dépendances : Fichiers.
        function iconeFichier(chemin: string, type: string): string { return Fichiers.icone(chemin, type) }

        // mesurerFichiers — temps de lecture puis de recherche sur n noms factices. Entrées : n ; saisies, séparées par des
        // virgules. Sortie : JSON {lecture, archives, saisie: ms, …}. Erreurs : aucune. Dépendances : Fichiers.
        function mesurerFichiers(n: int, saisies: string): string {
            const noms = [], lignes = []
            for (let i = 0; i < n; i++) {
                const nom = ["Facture", "photo de vacances", "compte-rendu", "image"][i % 4] + " " + i + [".pdf", ".png", ".txt"][i % 3]
                noms.push(nom + "/" + i)
                lignes.push("f/Documents/dossier " + i % 200 + "/" + nom)
            }
            const texte = noms.join("\n") + "\n\n" + lignes.join("\n")
            let t = Date.now()
            const liste = Fichiers.lire(texte), r = { lecture: Date.now() - t }
            t = Date.now()
            Fichiers.archives(liste)
            r.archives = Date.now() - t
            for (const s of saisies.split(",")) {
                t = Date.now()
                for (let k = 0; k < 10; k++) Fichiers.chercher(liste, s, 5)
                r[s] = (Date.now() - t) / 10
            }
            return JSON.stringify(r)
        }

        // noter — note un lancement dans le relevé d'usage de l'essai.
        // Entrée : cle, la clé du résultat. Sortie : le relevé encodé en JSON. Erreurs : aucune.
        // Dépendances : MemoireLanceur.
        function noter(cle: string): string {
            memoire.noter(cle)
            return JSON.stringify(memoire.usage)
        }
    }
}
