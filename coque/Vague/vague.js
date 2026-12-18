// vague.js — logique pure de la transition jour/nuit en vague (L2-86) : moment visé par une demande, rayon final du
// front, courbe de la vague et lecture du signal de fin du service de thème.
// Dépendances : aucune. Fonctions pures, sans état.
.pragma library

// cibleDe — moment visé par une demande de bascule.
// Entrées : momentCourant, « jour » ou « nuit » ; demande, « jour », « nuit » ou « bascule ». Sortie : le moment visé,
// ou "" s'il n'y a rien à faire (moment déjà en place, demande inconnue). Erreurs : aucune levée. Dépendances : aucune.
function cibleDe(momentCourant, demande) {
    const cible = demande === "bascule" ? (momentCourant === "nuit" ? "jour" : "nuit") : demande
    return (cible === "jour" || cible === "nuit") && cible !== momentCourant ? cible : ""
}

// rayonFinal — rayon du front à la fin de la vague : il atteint le coin le plus lointain, crête comprise.
// Entrées : ox, oy, l'origine ; largeur, hauteur, la taille de l'écran ; crete, la demi-largeur de la crête (mêmes
// unités). Sortie : la distance au coin le plus lointain plus deux demi-largeurs de crête. Erreurs : aucune levée.
// Dépendances : Math.
function rayonFinal(ox, oy, largeur, hauteur, crete) {
    return Math.hypot(Math.max(ox, largeur - ox), Math.max(oy, hauteur - oy)) + 2 * crete
}

// adoucir — courbe de Bézier cubique de la vague, évaluée à une progression linéaire.
// Entrées : x, la progression dans [0, 1] ; courbe, [x1, y1, x2, y2]. Sortie : la progression adoucie, 0 en 0 et 1
// en 1. L'abscisse est inversée par dichotomie, en 30 pas, comme dans la maquette. Erreurs : aucune levée.
// Dépendances : aucune.
function adoucir(x, courbe) {
    if (x <= 0) return 0
    if (x >= 1) return 1
    const c = (a, b, s) => 3 * a * s * (1 - s) * (1 - s) + 3 * b * s * s * (1 - s) + s * s * s
    let bas = 0, haut = 1
    for (let i = 0; i < 30; i++) {
        const m = (bas + haut) / 2
        if (c(courbe[0], courbe[2], m) < x) bas = m
        else haut = m
    }
    return c(courbe[1], courbe[3], (bas + haut) / 2)
}

// signalAtteint — dit si le service de thème a fini d'appliquer le moment visé.
// Entrées : texteApplique, le contenu d'applique.json ; moment, le moment visé. Sortie : vrai si le champ theme du
// fichier (copie de theme.json) porte ce moment. Erreurs : aucune levée ; un JSON illisible rend faux.
// Dépendances : JSON.
function signalAtteint(texteApplique, moment) {
    try {
        return JSON.parse(texteApplique)?.theme?.moment === moment
    } catch (e) {
        return false
    }
}

// ecransSansPleinEcran — écrans qui reçoivent la vague : ceux dont le bureau affiché ne porte aucune fenêtre en plein
// écran vrai (une fenêtre agrandie ne compte pas), comme pour l'encart des pastilles (L2-100).
// Entrées : ecrans, [{nom, bureau}] ; fenetres, [{bureau, pleinEcran}] (0, 1 agrandie, 2 plein écran vrai), tels que
// les décrit EtatFenetres. Sortie : les noms retenus, dans l'ordre des écrans. Erreurs : aucune levée.
// Dépendances : aucune.
function ecransSansPleinEcran(ecrans, fenetres) {
    return ecrans.filter(e => !fenetres.some(f => f.pleinEcran === 2 && f.bureau === e.bureau)).map(e => e.nom)
}

// zoneGlyphe — carré du glyphe jour/nuit, laissé au pointeur pendant la vague pour qu'un nouvel appui l'interrompe.
// Entrée : origine, {x, y, cote} en pixels logiques de l'écran, ou null. Sortie : {x, y, largeur, hauteur}, vide sans
// origine. Erreurs : aucune levée. Dépendances : aucune.
function zoneGlyphe(origine) {
    if (!origine) return { x: 0, y: 0, largeur: 0, hauteur: 0 }
    return { x: origine.x - origine.cote / 2, y: origine.y - origine.cote / 2, largeur: origine.cote, hauteur: origine.cote }
}
