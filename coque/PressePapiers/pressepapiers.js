// pressepapiers.js — logique pure de l'historique du presse-papiers (L2-31) : âge d'une copie, libellé d'une entrée
// et rang du curseur après l'oubli d'une entrée.
// Dépendances : aucune. Fonctions pures, sans état.
.pragma library

// age — âge d'une copie, en mots.
// Entrées : horodatage, l'instant de la copie en secondes (null s'il est inconnu) ; maintenant, l'instant courant
// en secondes. Sortie : « à l'instant » sous 60 s, « il y a N min » sous une heure, « il y a N h » sous 24 h,
// « hier » entre 24 et 48 h, « il y a N j » au-delà ; « » si l'horodatage est inconnu.
// Erreurs : aucune levée. Dépendances : aucune.
function age(horodatage, maintenant) {
    if (horodatage === null || horodatage === undefined)
        return ""
    const s = maintenant - horodatage
    if (s < 60) return "à l'instant"
    if (s < 3600) return "il y a " + Math.floor(s / 60) + " min"
    if (s < 86400) return "il y a " + Math.floor(s / 3600) + " h"
    if (s < 172800) return "hier"
    return "il y a " + Math.floor(s / 86400) + " j"
}

// libelle — libellé d'une rangée de l'historique.
// Entrées : entree, une entrée de « dunei-presse-papiers liste » (image, largeur, hauteur, apercu) ; ecrans, la liste
// des dimensions [largeur, hauteur] des écrans. Sortie : pour une image, « Capture L × H » si ses dimensions sont
// celles d'un écran, « Image L × H » sinon (espaces insécables autour de « × ») ; pour un texte, sa première ligne
// non vide sans espaces de tête ni de queue, ou « Texte vide » s'il n'en a pas.
// Erreurs : aucune levée. Dépendances : aucune.
function libelle(entree, ecrans) {
    if (entree.image) {
        const dims = entree.largeur + " × " + entree.hauteur
        const capture = ecrans.some(e => e[0] === entree.largeur && e[1] === entree.hauteur)
        return (capture ? "Capture " : "Image ") + dims
    }
    const ligne = String(entree.apercu || "").split("\n").map(l => l.trim()).find(l => l !== "")
    return ligne === undefined ? "Texte vide" : ligne
}

// curseurApresOubli — rang du curseur une fois une entrée oubliée.
// Entrées : rang, celui de l'entrée oubliée ; restantes, le nombre d'entrées qui restent.
// Sortie : le même rang s'il existe encore, sinon le dernier, -1 s'il ne reste rien. Erreurs : aucune. Dépendances : aucune.
function curseurApresOubli(rang, restantes) {
    return Math.min(rang, restantes - 1)
}
