import QtQuick
import Quickshell.Hyprland

// PastillesFenetre — les pastilles de fenêtre branchées sur une fenêtre Hyprland.
// Rôle : une Pastilles dont les disques agissent sur la fenêtre d'adresse adresse (L2-42) : rouge, fermer() est émis
// et rien n'est envoyé, car une fenêtre de la coque se ferme elle-même (sa destruction lui appartient, D80) ;
// l'encart des fenêtres appelle envoyer("fermer") lui-même ; orange, la fenêtre bascule entre flottante et tuilée ;
// vert, elle s'agrandit (mode maximized, comme SUPER + M) ou revient. Le glyphe de l'orange suit l'état : « tuiler »
// pour une flottante, « détacher » pour une tuile. Chaque commande passe par Hyprland.dispatch, sur l'adresse de la
// fenêtre, jamais sur la fenêtre active. Les disques sont neutres quand la fenêtre n'est pas la fenêtre active de
// Hyprland, comme une fenêtre inactive de macOS ; l'encart pose inactif à faux.
// Entrées : titre, le titre de la fenêtre de la coque, vide par défaut ; appId, sa classe Wayland, « org.quickshell »
// (celle de toute fenêtre de Quickshell) par défaut ; adresse, l'adresse Hyprland de la fenêtre, lue dans
// Hyprland.toplevels par défaut (l'encart et les essais la posent) ; flottante, lue dans lastIpcObject.floating du
// toplevel par défaut (l'encart la pose) ; et les entrées de Pastilles.
// Sorties : toplevel, le HyprlandToplevel trouvé par titre, null avant que Hyprland l'ait annoncé ; commande(action),
// l'expression passée à Hyprland.dispatch ; adresseNormale(a) ; signal fermer(), hérité de Pastilles.
// Erreurs : aucune ; sans adresse (avant l'annonce de Hyprland, ou sous la plateforme offscreen des essais), les
// disques orange et vert n'émettent rien et les pastilles restent colorées.
// Dépendances : Pastilles, Quickshell.Hyprland (Hyprland.toplevels, dispatch, refreshToplevels, rawEvent ;
// HyprlandToplevel : title, address, activated, lastIpcObject, wayland.appId), API Lua hl.dsp de Hyprland ≥ 0.56.
Pastilles {
    id: racine

    property string titre: ""
    property string appId: "org.quickshell"
    readonly property var toplevel: titre === "" ? null : trouver(Hyprland.toplevels.values, titre, appId)
    property string adresse: toplevel?.address ?? ""
    property bool flottante: toplevel?.lastIpcObject?.floating ?? false

    inactif: toplevel !== null && !toplevel.activated
    orange: flottante ? "tuiler" : "detacher"
    onReduire: envoyer("flottant")
    onAgrandir: envoyer("agrandir")

    // onRawEvent — relit les fenêtres quand l'une change de mode flottant : lastIpcObject, d'où flottante est lue,
    // n'est à jour qu'après refreshToplevels. Entrée : e, l'événement brut de Hyprland. Sortie : aucune.
    // Erreurs : aucune. Dépendances : Hyprland (rawEvent, refreshToplevels).
    Connections {
        target: racine.toplevel ? Hyprland : null
        function onRawEvent(e) { if (e.name === "changefloatingmode") Hyprland.refreshToplevels() }
    }

    // trouver — fenêtre Hyprland de ce titre et de cette classe ; la fenêtre active l'emporte sur une homonyme.
    // Entrées : toplevels, liste de HyprlandToplevel (ou d'objets de même forme) ; titre ; appId.
    // Sortie : le toplevel trouvé, ou null. Erreurs : aucune ; un toplevel sans poignée Wayland est écarté.
    // Dépendances : aucune.
    function trouver(toplevels, titre, appId) {
        const l = toplevels.filter(t => t.title === titre && t.wayland?.appId === appId)
        return l.find(t => t.activated) ?? l[0] ?? null
    }

    // adresseNormale — adresse Hyprland sous sa forme « 0x… », qu'elle arrive avec ou sans préfixe.
    // Entrée : a, l'adresse. Sortie : "0x" suivi des chiffres, ou "" pour une adresse vide. Erreurs : aucune.
    // Dépendances : aucune.
    function adresseNormale(a) {
        return a ? "0x" + a.replace(/^0x/, "") : ""
    }

    // commande — expression Lua d'une action sur la fenêtre, à passer à Hyprland.dispatch.
    // Entrée : action, « fermer », « flottant » (bascule flottante/tuilée) ou « agrandir » (bascule de l'agrandissement).
    // Sortie : l'expression hl.dsp.window.*, ou "" sans adresse connue ou pour une action inconnue. Erreurs : aucune.
    // Dépendances : adresse, adresseNormale.
    function commande(action) {
        if (adresse === "") return ""
        const fenetre = `window = "address:${adresseNormale(adresse)}"`
        return {
            fermer: `hl.dsp.window.close({ ${fenetre} })`,
            flottant: `hl.dsp.window.float({ ${fenetre}, action = "toggle" })`,
            agrandir: `hl.dsp.window.fullscreen({ ${fenetre}, mode = "maximized", action = "toggle" })`
        }[action] ?? ""
    }

    // envoyer — passe l'expression d'une action à Hyprland. Entrée : action. Sortie : aucune.
    // Erreurs : aucune ; sans adresse, rien n'est envoyé. Dépendances : commande, Hyprland.dispatch.
    function envoyer(action) {
        const c = commande(action)
        if (c !== "") Hyprland.dispatch(c)
    }
}
