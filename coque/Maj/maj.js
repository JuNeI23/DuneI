.pragma library

// maj.js — logique pure de l'avis des mises à jour prêtes (L2-38) : nom d'un paquet, paquet sensible, règle
// d'apparition. Aucun accès à Quickshell : les fonctions reçoivent des valeurs simples, pour s'éprouver par
// tests/test_maj.py. Dépendances : aucune.

// Durée d'un jour, en millisecondes.
const JOUR = 86400000

// estSensible — dit si un paquet est sensible (noyau, micrologiciel, microcode, glibc, systemd).
// Entrées : nom, le nom du paquet ; motifs, les noms sensibles, un motif finissant par « * » valant pour tout nom qui
// commence par ce qui le précède. Sortie : vrai si un motif correspond. Erreurs : aucune. Dépendances : aucune.
function estSensible(nom, motifs) {
    return motifs.some(m => m.endsWith("*") ? nom.startsWith(m.slice(0, -1)) : nom === m)
}

// nomPaquet — nom du paquet d'une ligne de « pacman -Qu » (« linux 6.1-1 -> 6.2-1 »).
// Entrée : ligne. Sortie : son premier mot, ou "" pour une ligne vide. Erreurs : aucune. Dépendances : aucune.
function nomPaquet(ligne) { return String(ligne).trim().split(/\s+/)[0] }

// visible — règle d'apparition de l'avis : au moins un paquet attend, et l'un est sensible ou la dernière mise à jour
// complète réussie date d'au moins delaiJours jours.
// Entrées : paquets, lignes de « pacman -Qu » ; derniere, date ISO de la dernière mise à jour complète, ou null
// (comptée comme ancienne) ; maintenant, date ou chaîne ISO ; delaiJours, entier ; motifs, voir estSensible.
// Sortie : booléen. Erreurs : aucune ; une date illisible compte comme ancienne. Dépendances : estSensible, nomPaquet.
function visible(paquets, derniere, maintenant, delaiJours, motifs) {
    if (!paquets.length) return false
    if (paquets.some(l => estSensible(nomPaquet(l), motifs))) return true
    const d = Date.parse(derniere)
    return isNaN(d) || new Date(maintenant).getTime() - d >= delaiJours * JOUR
}
