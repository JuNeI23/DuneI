pragma Singleton
import QtQuick
import Quickshell
import Quickshell.Hyprland
import "../Theme"
import "../Composants/commandes.js" as Commandes
import "zones.js" as Zones

// EtatFenetres — état unique de l'encart des pastilles de fenêtre (L2-42) : fenêtres et écrans connus, position du
// pointeur sur les surfaces qui révèlent l'encart, fenêtre visée et commandes.
// Rôle : décrit les fenêtres de Hyprland.toplevels et les écrans de Quickshell.screens pour zones.js ; reçoit le survol
// du fond (gouttières des tuiles), des zones des flottantes et de l'encart lui-même ; en déduit cible, l'adresse de la
// fenêtre dont l'encart est affiché. La cible est posée dès le survol, sur la géométrie connue, et l'entrée sur le fond
// ou dans une zone demande une relecture (Hyprland.refreshToplevels) : un redimensionnement au clavier n'émet aucun
// événement, et la mise à jour qui suit corrige la place de l'encart. Hyprland ne signale rien quand la relecture ne
// change rien : attendre la mise à jour pour poser la cible la laisserait vide. Quand le pointeur quitte toutes ces
// surfaces, l'encart reste affiché pendant motion.delays.encart (passage de la gouttière à la plaque), puis se cache.
// Aucun sondage, aucune minuterie au repos : la géométrie se relit à l'entrée et aux événements de Hyprland.
// Entrées : survolFond(gx, gy), quitterFond(), survolZone(adresse), quitterZone(adresse), survolEncart(dedans),
//           appelés par le fond et les calques ; agir(action) par les pastilles de l'encart ; Hyprland.rawEvent, nom
//           et données ;
//           substitut, réservé aux coques d'essai : {fenetres, ecrans}, décrits comme dans zones.js, à la place de
//           Hyprland et de Quickshell.screens, relu par relire() seulement.
// Sorties : fenetres, ecrans, les descriptions connues ; jetons, ceux de zones.js, null avant le thème ; cible ; fenetreCible, sa
//           description ou null ; envois, les expressions consignées sous substitut au lieu d'être envoyées ;
//           demandes, le nombre de relectures demandées sous substitut.
// Erreurs : aucune levée ; une fenêtre sans géométrie connue (lastIpcObject vide) est ignorée, et une action sur une
//           cible disparue ne part pas.
// Dépendances : quickshell ≥ 0.3 (Singleton, Quickshell.screens, Quickshell.Hyprland : toplevels, monitorFor,
//           refreshToplevels, refreshMonitors, rawEvent, dispatch), Theme (encart, space, motion.delays.encart),
//           zones.js, commandes.js.
Singleton {
    id: racine

    property var substitut: null
    property var envois: []
    property int demandes: 0
    property var fenetres: []
    property var ecrans: []
    property string cible: ""
    readonly property var fenetreCible: cible === "" ? null : fenetres.find(f => f.adresse === cible) ?? null
    // Jetons de zones.js, null tant que le thème n'est pas chargé : aucune zone ni cible n'est alors calculée.
    readonly property var jetons: Theme.tokens?.encart && Theme.space
                                  ? Object.assign({ retrait: Theme.space.scale[2] }, Theme.tokens.encart) : null

    // Événements de Hyprland qui relisent la géométrie ; zones.js (cache) décide lesquels cachent aussitôt l'encart.
    readonly property var relecteurs: ["openwindow", "closewindow", "movewindowv2", "changefloatingmode", "fullscreen",
                                       "workspacev2", "activespecialv2", "activewindowv2"]
    // Adresse de la fenêtre active, tenue par activewindowv2 : un plein écran ne nomme pas sa fenêtre.
    property string actif: ""

    // Position du pointeur sur les surfaces qui révèlent l'encart.
    property bool dansFond: false
    property real gx: 0
    property real gy: 0
    property string zone: ""
    property bool dansEncart: false

    // Descriptions tirées de Hyprland, réévaluées quand un lastIpcObject change (après refreshToplevels ou
    // refreshMonitors) ou quand un écran change de bureau ; nulles sous substitut.
    readonly property var reelles: substitut ? null : Hyprland.toplevels.values.map(decrire).filter(f => f !== null)
    readonly property var ecransReels: substitut ? null : Quickshell.screens.map(decrireEcran)
    onReellesChanged: if (!substitut) relire()
    onEcransReelsChanged: if (!substitut) relire()

    // decrire — description d'une fenêtre de Hyprland pour zones.js.
    // Entrée : t, un HyprlandToplevel. Sortie : {adresse, x, y, largeur, hauteur, flottante, pleinEcran, classe,
    // bureau, historique}, ou null tant que Hyprland n'a pas rapporté sa géométrie. Erreurs : aucune.
    // Dépendances : HyprlandToplevel (address, lastIpcObject).
    function decrire(t) {
        const o = t.lastIpcObject
        if (!o?.at || !o?.size) return null
        return { adresse: t.address, x: o.at[0], y: o.at[1], largeur: o.size[0], hauteur: o.size[1],
                 flottante: !!o.floating, pleinEcran: o.fullscreen ?? 0, classe: o.class ?? "",
                 bureau: o.workspace?.name ?? "", historique: o.focusHistoryID ?? 0 }
    }

    // decrireEcran — description d'un écran : rectangle logique et bureau affiché, le bureau spécial ouvert (l'accueil)
    // l'emportant sur le bureau ordinaire qu'il couvre.
    // Entrée : s, un ShellScreen. Sortie : {nom, x, y, largeur, hauteur, bureau}. Erreurs : aucune ; un écran inconnu de
    // Hyprland a un bureau vide, et aucune fenêtre n'y est éligible. Dépendances : Hyprland.monitorFor.
    function decrireEcran(s) {
        const m = Hyprland.monitorFor(s)
        return { nom: s.name, x: s.x, y: s.y, largeur: s.width, hauteur: s.height,
                 bureau: m?.lastIpcObject?.specialWorkspace?.name || m?.activeWorkspace?.name || "" }
    }

    // relire — remplace la géométrie connue par celle de Hyprland, ou celle du substitut, puis réévalue la cible.
    // Rôle : une géométrie identique n'est pas réaffectée. refreshMonitors signale chaque écran même inchangé : sans
    // cette garde, chaque relecture recréerait les zones des flottantes, et Qt renverrait un survol au délégué neuf
    // sous le pointeur, qui relancerait une relecture (relecture finale, C1).
    // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : reelles, ecransReels, substitut, reevaluer.
    function relire() {
        const f = substitut ? substitut.fenetres : reelles
        const e = substitut ? substitut.ecrans : ecransReels
        if (JSON.stringify(f) !== JSON.stringify(fenetres)) fenetres = f
        if (JSON.stringify(e) !== JSON.stringify(ecrans)) ecrans = e
        reevaluer()
    }

    // rafraichir — demande à Hyprland une relecture des fenêtres et des écrans ; la réponse arrive par reelles.
    // Sous substitut, la demande est seulement comptée. Entrées : aucune. Sortie : aucune. Erreurs : aucune.
    // Dépendances : Hyprland.refreshToplevels, Hyprland.refreshMonitors.
    function rafraichir() {
        if (substitut) return demandes++
        Hyprland.refreshToplevels()
        Hyprland.refreshMonitors()
    }

    // presente — dit si une adresse désigne une fenêtre connue qui reçoit encore un encart.
    // Entrée : a, une adresse. Sortie : booléen. Erreurs : aucune. Dépendances : zones.js (eligible).
    function presente(a) {
        return a !== "" && fenetres.some(f => f.adresse === a && Zones.eligible(f, ecrans, fenetres))
    }

    // reevaluer — déduit la cible de la position du pointeur et de la géométrie connue.
    // Rôle : une zone de flottante survolée l'emporte, puis le point du fond ; sans fenêtre visée, l'encart survolé
    // garde sa cible ; une cible disparue s'efface aussitôt ; sinon le délai de grâce part, s'il ne court pas déjà.
    // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : presente, jetons, zones.js (cible), grace.
    function reevaluer() {
        const visee = presente(zone) ? zone : dansFond && jetons ? Zones.cible(fenetres, ecrans, gx, gy, jetons) : ""
        if (visee !== "") {
            grace.stop()
            cible = visee
        } else if (!presente(cible)) {
            cacher()
        } else if (dansEncart) {
            grace.stop()
        } else if (!grace.running) {
            grace.start()
        }
    }

    // survolFond — le pointeur bouge sur le fond, en coordonnées globales ; l'entrée demande une relecture.
    // Entrées : x, y. Sortie : aucune. Erreurs : aucune. Dépendances : rafraichir, reevaluer.
    function survolFond(x: real, y: real): void {
        gx = x
        gy = y
        if (!dansFond) {
            dansFond = true
            rafraichir()
        }
        reevaluer()
    }

    // quitterFond — le pointeur quitte le fond. Entrées : aucune. Sortie : aucune. Erreurs : aucune.
    // Dépendances : reevaluer.
    function quitterFond(): void {
        dansFond = false
        reevaluer()
    }

    // survolZone — le pointeur entre dans la zone d'une flottante ; seule une entrée nouvelle demande une relecture.
    // Entrée : adresse, celle de la flottante. Sortie : aucune. Erreurs : aucune. Dépendances : rafraichir, reevaluer.
    function survolZone(adresse: string): void {
        if (zone !== adresse) {
            zone = adresse
            rafraichir()
        }
        reevaluer()
    }

    // quitterZone — le pointeur quitte la zone d'une flottante ; la sortie d'une zone déjà remplacée par l'entrée dans
    // une autre, arrivée après elle, est ignorée. Entrée : adresse. Sortie : aucune. Erreurs : aucune.
    // Dépendances : reevaluer.
    function quitterZone(adresse: string): void {
        if (zone !== adresse) return
        zone = ""
        reevaluer()
    }

    // survolEncart — le pointeur entre sur la plaque de l'encart, ou la quitte. Entrée : dedans. Sortie : aucune.
    // Erreurs : aucune. Dépendances : reevaluer.
    function survolEncart(dedans: bool): void {
        dansEncart = dedans
        reevaluer()
    }

    // agir — envoie l'action d'une pastille à la fenêtre visée, puis cache l'encart.
    // Entrée : action, « fermer », « flottant » ou « agrandir ». Sortie : aucune.
    // Erreurs : aucune ; une cible disparue ne reçoit rien. Dépendances : presente, commandes.js, envoyer, cacher.
    function agir(action: string): void {
        if (presente(cible)) envoyer(Commandes.commande(cible, action))
        cacher()
    }

    // envoyer — passe une expression à Hyprland, ou la consigne sous substitut. Entrée : expression. Sortie : aucune.
    // Erreurs : aucune ; une expression vide n'est pas envoyée. Dépendances : Hyprland.dispatch.
    function envoyer(expression: string): void {
        if (expression === "") return
        if (substitut) envois = envois.concat([expression])
        else Hyprland.dispatch(expression)
    }

    // cacher — cache l'encart aussitôt. Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : grace.
    function cacher(): void {
        grace.stop()
        cible = ""
    }

    // evenement — un événement de Hyprland : relit la géométrie, et cache l'encart affiché si l'événement touche la
    // fenêtre visée, son bureau ou son écran ; activewindowv2 tient aussi l'adresse de la fenêtre active.
    // Entrées : nom, donnees, le nom et les données de l'événement. Sortie : aucune.
    // Erreurs : aucune ; un nom absent de relecteurs est ignoré. Dépendances : relecteurs, zones.js (cache), cacher,
    // rafraichir.
    function evenement(nom: string, donnees: string): void {
        if (!relecteurs.includes(nom)) return
        if (nom === "activewindowv2") actif = donnees
        if (cible !== "" && Zones.cache(nom, donnees, cible, fenetres, ecrans, actif)) cacher()
        rafraichir()
    }

    // Délai de grâce ; sans jetons de mouvement, nul : l'encart se cache aussitôt.
    Timer {
        id: grace
        interval: Theme.motion?.delays?.encart ?? 0
        onTriggered: racine.cacher()
    }

    Connections {
        target: racine.substitut ? null : Hyprland
        // onRawEvent — confie chaque événement brut de Hyprland à evenement. Entrée : e (name, data). Sortie : aucune.
        // Erreurs : aucune. Dépendances : racine.evenement.
        function onRawEvent(e) { racine.evenement(e.name, e.data) }
    }
}
