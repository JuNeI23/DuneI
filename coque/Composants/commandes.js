.pragma library

// commandes.js — expressions Lua des actions sur une fenêtre Hyprland, partagées par PastillesFenetre et l'encart des
// pastilles (EtatFenetres, L2-42). Chaque expression vise la fenêtre par son adresse, jamais la fenêtre active.
// Dépendances : API Lua hl.dsp de Hyprland ≥ 0.56 (window.close, window.float, window.fullscreen).

// adresseNormale — adresse Hyprland sous sa forme « 0x… », qu'elle arrive avec ou sans préfixe.
// Entrée : a, l'adresse. Sortie : "0x" suivi des chiffres, ou "" pour une adresse vide. Erreurs : aucune.
function adresseNormale(a) {
    return a ? "0x" + a.replace(/^0x/, "") : ""
}

// commande — expression Lua d'une action sur une fenêtre, à passer à Hyprland.dispatch.
// Entrées : adresse, l'adresse Hyprland de la fenêtre ; action, « fermer », « flottant » (bascule flottante/tuilée) ou
// « agrandir » (bascule de l'agrandissement, mode maximized comme SUPER + M).
// Sortie : l'expression hl.dsp.window.*, ou "" sans adresse ou pour une action inconnue. Erreurs : aucune.
// Dépendances : adresseNormale.
function commande(adresse, action) {
    if (!adresse) return ""
    const fenetre = `window = "address:${adresseNormale(adresse)}"`
    return {
        fermer: `hl.dsp.window.close({ ${fenetre} })`,
        flottant: `hl.dsp.window.float({ ${fenetre}, action = "toggle" })`,
        agrandir: `hl.dsp.window.fullscreen({ ${fenetre}, mode = "maximized", action = "toggle" })`
    }[action] ?? ""
}
