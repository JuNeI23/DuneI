pragma Singleton
import QtQuick
import Quickshell
import Quickshell.Io
import Quickshell.Hyprland
import Quickshell.Services.Pipewire
import "../Applications"
import "../Capture"
import "../Theme"
import "../Composants" as C
import "../Ecrans/ecrans.js" as Ecrans
import "partage.js" as Logique

// EtatPartage — contrôleur unique du partage d'écran (L3-02) : prise, scène, choix en cours et IPC.
// Rôle : tient la prise Unix à laquelle se connecte config/bin/dunei-partage, lancé par le portail à chaque demande.
// Chaque demande est accusée aussitôt, car sans accusé le script ouvre le sélecteur d'origine ; elle est refusée si elle
// est illisible, si un autre choix est ouvert, si la session est verrouillée ou si une demande d'autorisation est ouverte,
// que le choix annulerait. Sinon le choix s'ouvre sur les fenêtres, figées pour toute sa durée, ou sur les écrans s'il n'y
// a aucune fenêtre. Une seule réponse part, par repondre() : le choix, ou « refus » pour Échap, une fermeture, le
// verrouillage, une fenêtre ou un écran disparu. Si le script s'en va (portail relancé), le choix se referme. Le choix est montré par une Scene de la famille « attention » (CadrePartage) : le choix
// accordé ne part qu'au retrait de son calque, pour que la première image partagée ne le montre pas, tandis qu'un refus
// part aussitôt ; un choix que la scène abandonne (une autre attention s'ouvre avant ce retrait) vaut un refus. La scène
// ne se montre qu'après delays.selecteur, le temps de prendre l'image des écrans sans elle ; une demande reçue pendant le
// fondu de sortie du choix précédent attend donc qu'il soit fini. Jusque-là, aucune touche n'agit ; ensuite, Échap, les
// flèches et les onglets agissent aussitôt, mais rien ne se valide, au clavier ou à la souris, avant un silence de
// delays.gardeFrappe : une frappe ou un clic destiné à l'application ne partage rien. L'onglet « Zone » passe la main, au
// retrait de la scène, au calque de la capture (EtatCapture.demanderZone) : la demande reste ouverte pendant le tracé, sa
// zone est rendue au script une fois ce calque effacé, un abandon la refuse, et un refus venu d'ailleurs referme le
// calque. Le clavier est traité ici, par touche() et frappe(), qu'appellent la scène et l'IPC des essais.
// Il tient aussi le témoin de la barre : chaque partage en cours est un nœud vidéo que le portail publie dans PipeWire,
// quel que soit le sélecteur qui l'a accordé ; l'arrêter, c'est supprimer ce nœud.
// Entrées : prise, le chemin de la prise, vide par défaut : seule la coque de session la pose (coque/shell.qml, sur
//           priseSession), pour qu'une coque d'essai qui charge ce singleton ne prenne jamais les demandes du portail ;
//           source, null par défaut : un tableau de fenêtres qui remplace Applications.toplevels() (coques d'essai).
//           clavierExclusif et fenetree, vrais par défaut, transmis à la scène (coques d'essai) ; espace, le namespace du
//           calque ; sorties, les noms des écrans branchés ; noeuds, les PwNode de PipeWire par défaut, et lanceur, la fonction qui reçoit la commande d'arrêt,
//           Quickshell.execDetached par défaut (coques d'essai).
//           IPC « partage » : etat, refuser, touche.
// Sorties : ouvert (alias de la scène ; le mettre à faux refuse) ; montre (la scène est visible) ; arme (le choix peut
//           être validé) ; fenetre (la FenetreScene ouverte, ou null) ; demande ({fenetres, ecrans}, ou null) ; onglet
//           (« fenetres », « ecran » ou « zone ») ; liste (les éléments de l'onglet, vide pour la zone) ; rangs (la
//           sélection de chaque onglet) ; index (celle de l'onglet montré) ; choisi (l'élément sous la sélection, ou
//           null) ; dernier (libellé du dernier choix accordé, « » sans aucun) ; priseSession ;
//           partages, les partages en cours, du plus ancien au plus récent ({id, libelle}) ; arreter(id).
// Erreurs : une prise qui ne peut être ouverte est journalisée par Quickshell ; le script ouvre alors le sélecteur
//           d'origine.
// Dépendances : Quickshell (Singleton, env), Quickshell.Io (SocketServer, Socket, SplitParser, IpcHandler),
//           Quickshell.Hyprland (refreshToplevels), Applications.toplevels, C.Scene, C.Overlays (verrou, ecranCouvert), CadrePartage,
//           EtatCapture (demanderZone, annuler), Quickshell.Services.Pipewire (nodes, PwNodeType), pw-cli (destroy),
//           Theme.motion, ecrans.js (libelle), partage.js.
Singleton {
    id: partage

    readonly property string priseSession: Quickshell.env("XDG_RUNTIME_DIR") + "/dunei-partage.sock"
    readonly property var onglets: ["fenetres", "ecran", "zone"]
    property string prise: ""
    property var source: null
    property alias ouvert: scene.ouvert
    readonly property alias montre: scene.montre
    // Vrai une fois la garde de frappe écoulée depuis l'affichage.
    property bool arme: false
    readonly property var fenetre: scene.fenetre
    property bool clavierExclusif: true
    property bool fenetree: true
    property string espace: "dunei-attention-partage"
    property var sorties: Quickshell.screens.map(s => s.name)
    property var demande: null
    // Demande lue qui attend la fin du fondu de sortie du choix précédent, null sinon.
    property var suivante: null
    property string onglet: "fenetres"
    property var rangs: ({})
    readonly property int index: rangs[onglet] ?? 0
    property string dernier: ""
    // Prise du script dont la demande est ouverte, null sans demande.
    property var client: null
    // Vrai pendant que la zone se trace sur le calque de la capture, scène fermée et demande encore ouverte.
    property bool trace: false
    readonly property var liste: !demande || onglet === "zone" ? [] : onglet === "ecran" ? demande.ecrans : demande.fenetres
    readonly property var choisi: liste[index] ?? null

    property var noeuds: Pipewire.nodes.values
    property var lanceur: commande => Quickshell.execDetached(commande)
    property var partages: []
    // Libellé du choix qui vient d'être accordé, tant que son nœud n'a pas paru.
    property string attendu: ""
    // Identifiants des nœuds du portail ; la caméra et le son, d'un autre nom ou d'un autre type, en sont exclus.
    readonly property var flux: noeuds.filter(n => n?.name === "xdg-desktop-portal-hyprland" && n.type === PwNodeType.VideoSource)
                                      .map(n => n.id)

    // onFluxChanged — accorde partages aux nœuds, chacun gardant son libellé ; un nouveau prend celui du choix qui vient
    // d'être accordé, « Écran partagé » sinon. Rien ne change quand un nœud étranger va ou vient. Entrées, sortie :
    // aucune. Erreurs : aucune. Dépendances : flux, attendu, partages.
    onFluxChanged: {
        if (flux.join() === partages.map(p => p.id).join()) return
        partages = flux.map(id => {
            const connu = partages.find(p => p.id === id)
            if (connu) return connu
            const libelle = attendu || "Écran partagé"
            attendu = ""
            return { id, libelle }
        })
    }

    // annoncer — retient le libellé du choix accordé pour le nœud à venir. Entrée : libelle. Sortie : attendu.
    // Erreurs : aucune ; une application qui n'ouvre pas son partage en cinq secondes le fait oublier, pour qu'il ne passe
    // pas à un autre. Dépendances : attendu, oubli.
    function annoncer(libelle: string) { attendu = libelle; oubli.restart() }
    Timer { id: oubli; interval: 5000; onTriggered: partage.attendu = "" }

    // arreter — met fin à un partage en supprimant son nœud ; le portail et les autres partages demeurent. Entrée : id.
    // Sortie : aucune. Erreurs : aucune ; un partage déjà terminé est ignoré, car PipeWire peut avoir donné son
    // identifiant à un autre nœud. Dépendances : partages, lanceur, pw-cli.
    function arreter(id: int) { if (partages.some(p => p.id === id)) lanceur(["pw-cli", "destroy", String(id)]) }

    C.Scene {
        id: scene
        cadre: Component { CadrePartage {} }
        clavierExclusif: partage.clavierExclusif
        fenetree: partage.fenetree
        espace: partage.espace
        montee: false
        delai: Theme.motion?.delays.selecteur ?? 0

        // onRealiser — le calque est retiré : le choix accordé part, ou le tracé de la zone commence. Entrée : action,
        // {genre, valeur, libelle}, ou {zone: true}. Sortie : aucune. Erreurs : aucune ; une demande refusée entre-temps
        // n'est plus servie. Dépendances : client, accorder, tracer.
        onRealiser: action => {
            if (!partage.client) return
            if (action.zone) partage.tracer()
            else partage.accorder(action.genre, action.valeur, action.libelle)
        }
        // onMontreChanged — le choix paraît : la garde de frappe commence. Entrées, sortie : aucune. Erreurs : aucune.
        // Dépendances : montre, frappe.
        onMontreChanged: if (montre) partage.frappe()
        // onSortantChanged — le fondu de sortie est fini : la demande qui l'attendait s'ouvre au tour de boucle suivant, une
        // fois la fenêtre déchargée. Entrées, sortie : aucune. Erreurs : aucune. Dépendances : sortant, ouvrir.
        onSortantChanged: if (!sortant && partage.suivante) Qt.callLater(partage.ouvrir)
        // onOuvertChanged — le choix se ferme : plus rien ne se valide, et sans choix en attente ni tracé en cours, c'est un
        // refus. Entrées, sortie : aucune. Erreurs : aucune. Dépendances : differee, trace, arme, armement, refuser.
        onOuvertChanged: {
            if (ouvert) return
            armement.stop()
            partage.arme = false
            if (differee === null && !partage.trace) partage.refuser()
        }
        // onDiffereeChanged — le choix en attente est parti ou a été abandonné : s'il reste une demande sans réponse au tour
        // de boucle suivant, elle est refusée, car le script attendrait sans fin. Entrées, sortie : aucune. Erreurs :
        // aucune. Dépendances : differee, ouvert, trace, refuser, Qt.callLater.
        onDiffereeChanged: if (differee === null) Qt.callLater(() => {
            if (!scene.ouvert && scene.differee === null && !partage.trace && !partage.suivante) partage.refuser()
        })
    }

    // Garde de frappe : silence exigé avant qu'un choix puisse être validé.
    Timer { id: armement; interval: Theme.motion?.delays.gardeFrappe ?? 0; onTriggered: partage.arme = true }

    // frappe — un geste qui pourrait être destiné à l'application relance la garde tant qu'elle court. Entrées, sortie :
    // aucune. Erreurs : aucune ; choix fermé, pas encore montré ou garde écoulée, rien. Dépendances : arme, armement.
    function frappe() { if (ouvert && montre && !arme) armement.restart() }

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

    // recevoir — accuse une demande, puis ouvre le choix, aussitôt ou à la fin du fondu de sortie du précédent, ou la
    // refuse. Entrées : s, la prise du script ; ligne, sa demande en JSON. Sortie : client, suivante. Erreurs : aucune ;
    // demande illisible, choix déjà ouvert, session verrouillée ou demande d'autorisation ouverte : refus ; script déjà
    // parti, faute d'accusé à temps : rien, le sélecteur d'origine est ouvert. Dépendances : ecrire, ouvrir,
    // Logique.lireDemande, C.Overlays (verrou, ecranCouvert), Hyprland.refreshToplevels (relève la taille des fenêtres,
    // sans attendre).
    function recevoir(s, ligne: string) {
        ecrire(s, "accuse")
        if (!s.connected) return
        const d = Logique.lireDemande(ligne)
        if (!d || client || C.Overlays.verrou || C.Overlays.ecranCouvert) { ecrire(s, "refus"); return }
        if (!source) Hyprland.refreshToplevels()
        client = s
        suivante = d
        if (!scene.sortant) ouvrir()
    }

    // ouvrir — ouvre le choix sur la demande qui attend. Entrées : aucune (suivante). Sortie : demande, onglet, rangs,
    // ouvert. Erreurs : aucune ; demande refusée entre-temps, rien. Dépendances : suivante, releve, Logique.ordonner,
    // Ecrans (libelle, INTERNE).
    function ouvrir() {
        const d = suivante
        if (!d) return
        suivante = null
        demande = { fenetres: Logique.ordonner(d.fenetres, releve()), ecrans: d.ecrans.map(e => Object.assign({}, e, {
            titre: Ecrans.libelle({ nom: e.nom, interne: Ecrans.INTERNE.test(e.nom),
                modele: Quickshell.screens.find(s => s.name === e.nom)?.model }, "Écran intégré") })) }
        onglet = d.fenetres.length ? "fenetres" : "ecran"
        rangs = {}
        ouvert = true
    }

    // tracer — passe la main au calque de la capture, en mode zone. Entrées, sortie : aucune. Erreurs : aucune ; un tracé
    // abandonné, ou un calque déjà ouvert par une capture, vaut un refus. Dépendances : trace, EtatCapture.demanderZone,
    // accorder, refuser.
    function tracer() {
        trace = true
        EtatCapture.demanderZone(z => {
            trace = false
            if (z) accorder("zone", { ecran: z.ecran, x: z.x, y: z.y, largeur: z.w, hauteur: z.h }, "Zone de l’écran")
            else refuser()
        })
    }

    // present — dit si ce qui a été choisi existe encore. Entrées : genre et valeur, ceux de Logique.reponse. Sortie :
    // booléen ; une fenêtre que la coque ne connaissait pas à l'ouverture ne peut être vérifiée et passe. Erreurs :
    // aucune. Dépendances : releve, sorties.
    function present(genre: string, valeur: var): bool {
        if (genre === "fenetres") return !valeur.connue || releve().some(f => f.adresse === valeur.adresse)
        return sorties.includes(genre === "zone" ? valeur.ecran : valeur.nom)
    }

    // accorder — rend un choix au script et retient son libellé. Entrées : genre et valeur, ceux de Logique.reponse ;
    // libelle. Sortie : dernier. Erreurs : aucune ; sans demande, rien ; une fenêtre ou un écran disparu depuis le choix
    // vaut un refus, car le portail pourrait avoir donné son identifiant à un autre. Dépendances : client, present,
    // Logique.reponse, dernier, annoncer, repondre.
    function accorder(genre: string, valeur: var, libelle: string) {
        if (!client) return
        if (!present(genre, valeur)) { refuser(); return }
        dernier = libelle
        annoncer(libelle)
        repondre(Logique.reponse(genre, valeur))
    }

    // repondre — rend la réponse au script et referme le choix, ou le calque si une zone se traçait. La prise est oubliée
    // d'abord : une seule réponse part. La demande est gardée jusqu'à la suivante : le cadre la montre encore pendant son
    // fondu de sortie. Entrée : ligne, « refus » ou un choix de Logique.reponse. Sortie : aucune. Erreurs : aucune ; sans
    // demande, rien. Dépendances : client, suivante, ecrire, ouvert, trace, EtatCapture.annuler.
    function repondre(ligne: string) {
        if (!client) return
        const s = client
        client = null
        suivante = null
        ouvert = false
        if (trace) EtatCapture.annuler()
        ecrire(s, ligne)
    }

    // refuser — refuse la demande en cours. Entrées, sortie : aucune. Erreurs : aucune ; sans demande, rien.
    // Dépendances : repondre.
    function refuser() { repondre("refus") }

    // choisir — pose la sélection de l'onglet montré. Entrée : i, son rang dans liste. Sortie : aucune. Erreurs : aucune ;
    // hors de la liste, rien. Dépendances : liste, onglet, rangs.
    function choisir(i: int) { if (i >= 0 && i < liste.length) rangs = Object.assign({}, rangs, { [onglet]: i }) }

    // montrerOnglet — montre un onglet, sur l'élément qui y était choisi. Entrée : nom, l'un d'onglets. Sortie : aucune.
    // Erreurs : aucune ; fermé, rien. Dépendances : ouvert, onglet.
    function montrerOnglet(nom: string) { if (ouvert) onglet = nom }

    // changerOnglet — passe à un autre onglet, en boucle. Entrée : pas, +1 ou -1. Sortie : aucune. Erreurs : aucune.
    // Dépendances : onglets, onglet, montrerOnglet.
    function changerOnglet(pas: int) {
        montrerOnglet(onglets[(onglets.indexOf(onglet) + pas + onglets.length) % onglets.length])
    }

    // valider — partage l'élément choisi, ou commence le tracé dans l'onglet « Zone ». La réponse part au retrait du
    // calque. Entrées, sortie : aucune. Erreurs : aucune ; choix fermé ou sans élément choisi, rien ; pendant la garde de
    // frappe, rien non plus, et la garde repart. Dépendances : ouvert, arme, frappe, choisi, scene.executer.
    function valider() {
        const c = choisi
        if (!arme) frappe()
        else if (ouvert && onglet === "zone") scene.executer({ zone: true })
        else if (ouvert && c) scene.executer({ genre: onglet, valeur: c, libelle: c.titre || c.nom || c.classe })
    }

    // touche — entrée clavier unique du choix. Entrée : nom, « gauche », « droite », « onglet », « ongletInverse »,
    // « entree » ou « echap ». Sortie : aucune. Erreurs : aucune ; choix fermé ou pas encore montré, ou autre nom, rien.
    // Dépendances : choisir, changerOnglet, valider, refuser.
    function touche(nom: string) {
        if (!ouvert || !scene.montre) return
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

        // etat — état du choix en JSON : ouvert, montre (visible, touches actives), arme (validation possible), onglet,
        // index, ids (identifiants des fenêtres proposées), dernier. Entrées : aucune. Sortie : texte. Erreurs : aucune. Dépendances : partage.
        function etat(): string {
            return JSON.stringify({ ouvert: partage.ouvert, montre: partage.montre, arme: partage.arme,
                onglet: partage.onglet, index: partage.index, ids: (partage.demande?.fenetres ?? []).map(f => f.id),
                dernier: partage.dernier })
        }
    }
}
