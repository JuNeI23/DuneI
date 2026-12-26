pragma Singleton
import QtQuick
import Quickshell
import Quickshell.Io
import Quickshell.Hyprland
import "../Applications"
import "../Composants" as C
import "partage.js" as Logique

// EtatPartage — contrôleur unique du partage d'écran (L3-02) : prise, choix en cours et IPC.
// Rôle : tient la prise Unix à laquelle se connecte config/bin/dunei-partage, lancé par le portail à chaque demande.
// Chaque demande est accusée aussitôt, car sans accusé le script ouvre le sélecteur d'origine ; elle est refusée si elle
// est illisible, si un autre choix est ouvert ou si la session est verrouillée. Sinon le choix s'ouvre sur les fenêtres,
// figées pour toute sa durée, ou sur les écrans s'il n'y a aucune fenêtre. Une seule réponse part, par repondre() : le
// choix, ou « refus » pour Échap, une fermeture, le verrouillage ou une fenêtre disparue. Si le script s'en va (portail
// relancé), le choix se referme. Le clavier est traité ici, par touche(), qu'appellent la scène et l'IPC des essais.
// Entrées : prise, le chemin de la prise, vide par défaut : seule la coque de session la pose (coque/shell.qml, sur
//           priseSession), pour qu'une coque d'essai qui charge ce singleton ne prenne jamais les demandes du portail ;
//           source, null par défaut : un tableau de fenêtres qui remplace Applications.toplevels() (coques d'essai).
//           IPC « partage » : etat, refuser, touche.
// Sorties : ouvert (le mettre à faux refuse) ; demande ({fenetres, ecrans}, ou null) ; onglet (« fenetres », « ecran »
//           ou « zone ») ; liste (les éléments de l'onglet, vide pour la zone) ; index (la sélection) ; choisi (l'élément
//           sous la sélection, ou null) ; dernier (libellé du dernier choix accordé, « » sans aucun) ; priseSession.
// Erreurs : une prise qui ne peut être ouverte est journalisée par Quickshell ; le script ouvre alors le sélecteur
//           d'origine.
// Dépendances : Quickshell (Singleton, env), Quickshell.Io (SocketServer, Socket, SplitParser, IpcHandler),
//           Quickshell.Hyprland (refreshToplevels), Applications.toplevels, C.Overlays.verrou, partage.js.
Singleton {
    id: partage

    readonly property string priseSession: Quickshell.env("XDG_RUNTIME_DIR") + "/dunei-partage.sock"
    readonly property var onglets: ["fenetres", "ecran", "zone"]
    property string prise: ""
    property var source: null
    property bool ouvert: false
    property var demande: null
    property string onglet: "fenetres"
    property int index: 0
    property string dernier: ""
    // Prise du script dont la demande est ouverte, null sans demande.
    property var client: null
    readonly property var liste: !demande || onglet === "zone" ? [] : onglet === "ecran" ? demande.ecrans : demande.fenetres
    readonly property var choisi: liste[index] ?? null

    // onOuvertChanged — une fermeture venue d'ailleurs que d'un choix vaut un refus. Entrées, sortie : aucune.
    // Erreurs : aucune. Dépendances : refuser.
    onOuvertChanged: if (!ouvert) refuser()

    Connections {
        target: C.Overlays
        // onVerrouChanged — le verrouillage refuse le choix en cours. Entrées, sortie : aucune. Erreurs : aucune.
        // Dépendances : C.Overlays.verrou, refuser.
        function onVerrouChanged() { if (C.Overlays.verrou) partage.refuser() }
    }

    // Au rechargement à chaud, l'instance sortante de la coque efface le fichier de sa prise en se détruisant, après que
    // la nouvelle a démarré : la nouvelle attend donc une seconde pour ouvrir la sienne, sans quoi elle la perdrait
    // aussitôt. Pendant cette seconde, une demande trouve le sélecteur d'origine.
    Timer { interval: 1000; running: partage.prise !== ""; onTriggered: serveur.active = true }

    SocketServer {
        id: serveur
        path: partage.prise
        handler: Socket {
            id: connexion
            parser: SplitParser { onRead: ligne => partage.recevoir(connexion, ligne) }
            // onConnectedChanged — le script est parti sans attendre la réponse : son choix se referme. Entrées,
            // sortie : aucune. Erreurs : aucune. Dépendances : partage.client, partage.refuser.
            onConnectedChanged: if (!connected && partage.client === connexion) partage.refuser()
        }
    }

    // releve — fenêtres vues par la coque à cet instant. Entrées : aucune. Sortie : source s'il est posé, sinon
    // Applications.toplevels(). Erreurs : aucune. Dépendances : source, Applications.toplevels.
    function releve() { return source ?? Applications.toplevels() }

    // ecrire — envoie une ligne au script. Entrées : s, sa prise ; ligne. Sortie : aucune. Erreurs : aucune ; une prise
    // déjà fermée ou détruite ne reçoit rien. Dépendances : Socket (write, flush).
    function ecrire(s, ligne: string) { if (s?.connected) { s.write(ligne + "\n"); s.flush() } }

    // recevoir — accuse une demande, puis ouvre le choix ou la refuse. Entrées : s, la prise du script ; ligne, sa
    // demande en JSON. Sortie : aucune. Erreurs : aucune ; demande illisible, choix déjà ouvert ou session verrouillée :
    // refus. Dépendances : ecrire, Logique (lireDemande, ordonner), releve, C.Overlays.verrou, Hyprland.refreshToplevels
    // (relève la taille des fenêtres, sans attendre).
    function recevoir(s, ligne: string) {
        ecrire(s, "accuse")
        const d = Logique.lireDemande(ligne)
        if (!d || client || C.Overlays.verrou) { ecrire(s, "refus"); return }
        if (!source) Hyprland.refreshToplevels()
        client = s
        demande = { fenetres: Logique.ordonner(d.fenetres, releve()), ecrans: d.ecrans }
        onglet = d.fenetres.length ? "fenetres" : "ecran"
        index = 0
        ouvert = true
    }

    // repondre — rend la réponse au script et referme le choix. La prise est oubliée d'abord : une seule réponse part.
    // Entrée : ligne, « refus » ou un choix de Logique.reponse. Sortie : aucune. Erreurs : aucune ; sans demande, rien.
    // Dépendances : client, ecrire, ouvert, demande.
    function repondre(ligne: string) {
        if (!client) return
        const s = client
        client = null
        ouvert = false
        demande = null
        ecrire(s, ligne)
    }

    // refuser — refuse la demande en cours. Entrées, sortie : aucune. Erreurs : aucune ; sans demande, rien.
    // Dépendances : repondre.
    function refuser() { repondre("refus") }

    // choisir — pose la sélection. Entrée : i, son rang dans liste. Sortie : aucune. Erreurs : aucune ; hors de la liste,
    // rien. Dépendances : liste, index.
    function choisir(i: int) { if (i >= 0 && i < liste.length) index = i }

    // changerOnglet — passe à un autre onglet, en boucle, sur son premier élément. Entrée : pas, +1 ou -1. Sortie :
    // aucune. Erreurs : aucune. Dépendances : onglets, onglet, index.
    function changerOnglet(pas: int) {
        onglet = onglets[(onglets.indexOf(onglet) + pas + onglets.length) % onglets.length]
        index = 0
    }

    // valider — partage l'élément choisi. Entrées, sortie : aucune. Erreurs : aucune ; sans élément choisi, rien ; une
    // fenêtre que la coque connaissait et qui a disparu depuis vaut un refus, car le portail pourrait avoir donné son
    // identifiant à une autre. Dépendances : choisi, releve, Logique.reponse, repondre, dernier.
    function valider() {
        const c = choisi
        if (!c) return
        if (c.connue && !releve().some(f => f.adresse === c.adresse)) { refuser(); return }
        dernier = c.titre || c.nom || c.classe
        repondre(Logique.reponse(onglet, c))
    }

    // touche — entrée clavier unique du choix. Entrée : nom, « gauche », « droite », « onglet », « ongletInverse »,
    // « entree » ou « echap ». Sortie : aucune. Erreurs : aucune ; fermé, ou pour un autre nom, rien.
    // Dépendances : choisir, changerOnglet, valider, refuser.
    function touche(nom: string) {
        if (!ouvert) return
        if (nom === "gauche") choisir(index - 1)
        else if (nom === "droite") choisir(index + 1)
        else if (nom === "onglet") changerOnglet(1)
        else if (nom === "ongletInverse") changerOnglet(-1)
        else if (nom === "entree") valider()
        else if (nom === "echap") refuser()
    }

    IpcHandler {
        target: "partage"

        // refuser, touche — refusent la demande ou pressent une touche (voir plus haut). Sortie : aucune.
        function refuser(): void { partage.refuser() }
        function touche(nom: string): void { partage.touche(nom) }

        // etat — état du choix en JSON : ouvert, onglet, index, ids (identifiants des fenêtres proposées), dernier.
        // Entrées : aucune. Sortie : texte. Erreurs : aucune. Dépendances : partage.
        function etat(): string {
            return JSON.stringify({ ouvert: partage.ouvert, onglet: partage.onglet, index: partage.index,
                ids: (partage.demande?.fenetres ?? []).map(f => f.id), dernier: partage.dernier })
        }
    }
}
