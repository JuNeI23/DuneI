.pragma library

// zone.js — logique pure de la zone d'état des applications tierces (L2-15) : nom affiché d'un élément, état
// d'attention et règle du clic. Aucun accès à Quickshell : les fonctions reçoivent des objets simples, pour
// s'éprouver par tests/test_zone_etat.py.
// Dépendances : aucune.

// Valeur de SystemTray.Status.NeedsAttention dans Quickshell (Passive 0, Active 1, NeedsAttention 2).
const ATTENTION = 2

// nom — donne le nom lisible d'un élément de la zone.
// Entrée : item, élément du bandeau système (ou objet simulé) portant title, tooltipTitle et id.
// Sortie : le titre, à défaut le titre de l'infobulle, à défaut l'identifiant. Erreurs : aucune.
function nom(item) {
    return item.title || item.tooltipTitle || item.id
}

// attention — dit si un élément réclame l'attention de l'utilisateur.
// Entrée : item, élément portant status. Sortie : vrai pour le statut NeedsAttention seul. Erreurs : aucune.
function attention(item) {
    return item.status === ATTENTION
}

// clicOuvreMenu — dit si un clic sur l'élément doit ouvrir son menu, plutôt que l'activer.
// Entrée : item, élément portant hasMenu. Sortie : vrai si l'élément a un menu. Erreurs : aucune.
function clicOuvreMenu(item) {
    return !!item.hasMenu
}
