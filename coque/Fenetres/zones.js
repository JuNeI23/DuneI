.pragma library

// zones.js — calcul pur des zones de révélation des pastilles de fenêtre (L2-42) : quelles fenêtres en reçoivent, où
// tombent leurs bandes de gouttière, quelle fenêtre vise un point du pointeur, où se pose l'encart et quel glyphe
// porte l'orange. Aucun accès à Quickshell ni à Hyprland : les fonctions reçoivent des descriptions simples, pour
// s'éprouver par tests/test_fenetres.py.
// Fenêtre décrite : {adresse, x, y, largeur, hauteur, flottante, pleinEcran, classe, bureau, historique}, en
// coordonnées globales ; bureau est le nom du bureau, historique le focusHistoryID (0 : la plus récente).
// Écran décrit : {nom, x, y, largeur, hauteur, bureau}, où bureau est le nom du bureau affiché.
// Jetons : {bande, haut, gauche, marge} (section encart) et retrait (space.scale[2], écart du premier disque au coin).
// Dépendances : aucune.

// eligible — dit si une fenêtre reçoit une zone de révélation.
// Entrées : fenetre ; ecrans, la liste des écrans décrits. Sortie : faux pour la coque elle-même (org.quickshell), un
// plein écran vrai (pleinEcran 2), un bureau spécial (« special: ») ou un bureau affiché par aucun écran ; vrai sinon,
// agrandie comprise (pleinEcran 1). Erreurs : aucune.
function eligible(fenetre, ecrans) {
    return fenetre.classe !== "org.quickshell" && fenetre.pleinEcran !== 2 && !String(fenetre.bureau).startsWith("special:")
        && ecrans.some(e => e.bureau === fenetre.bureau)
}

// zones — les deux bandes de gouttière d'une fenêtre, à l'extérieur de son coin haut gauche.
// Entrées : fenetre ; jetons. Sortie : [bande haute, bande gauche], rectangles globaux {x, y, largeur, hauteur}.
// Erreurs : aucune.
function zones(fenetre, jetons) {
    return [{x: fenetre.x, y: fenetre.y - jetons.bande, largeur: jetons.haut, hauteur: jetons.bande},
            {x: fenetre.x - jetons.bande, y: fenetre.y, largeur: jetons.bande, hauteur: jetons.gauche}]
}

// contient — dit si un point tombe dans un rectangle, bord droit et bord bas exclus.
// Entrées : r, un rectangle {x, y, largeur, hauteur} ; px, py. Sortie : booléen. Erreurs : aucune.
function contient(r, px, py) {
    return px >= r.x && px < r.x + r.largeur && py >= r.y && py < r.y + r.hauteur
}

// surCalque — dit si une fenêtre reçoit sa zone sur le calque des zones plutôt que par le fond : une flottante, qui
// chevauche souvent des tuiles, ou une agrandie (pleinEcran 1), à qui Hyprland envoie le pointeur jusque dans les
// gouttières de son bureau, que le fond ne voit donc plus.
// Entrée : fenetre. Sortie : booléen. Erreurs : aucune.
function surCalque(fenetre) {
    return fenetre.flottante || fenetre.pleinEcran === 1
}

// flottantesVisibles — les fenêtres du calque (surCalque) éligibles dont le coin haut gauche n'est couvert par aucune
// fenêtre du calque plus récente du même bureau.
// Entrées : fenetres ; ecrans. Sortie : la liste filtrée, de la plus récente à la plus ancienne. Erreurs : aucune.
// Dépendances : surCalque, eligible, contient.
function flottantesVisibles(fenetres, ecrans) {
    const flottantes = fenetres.filter(f => surCalque(f) && eligible(f, ecrans)).sort((a, b) => a.historique - b.historique)
    return flottantes.filter(f => !flottantes.some(g => g.historique < f.historique && g.bureau === f.bureau
                                                       && contient(g, f.x, f.y)))
}

// zonesFlottantes — les zones du calque d'un écran (flottantes et agrandies visibles), dans les coordonnées locales de
// cet écran. Entrées : fenetres ; ecran ; jetons. Sortie : [{adresse, x, y, largeur, hauteur}], deux rectangles par
// fenêtre.
// Erreurs : aucune. Dépendances : flottantesVisibles, zones.
function zonesFlottantes(fenetres, ecran, jetons) {
    // Le moteur JavaScript de QML n'a pas Array.prototype.flatMap : les paires se concatènent par reduce.
    return flottantesVisibles(fenetres, [ecran]).reduce((liste, f) => liste.concat(zones(f, jetons).map(
        z => ({adresse: f.adresse, x: z.x - ecran.x, y: z.y - ecran.y, largeur: z.largeur, hauteur: z.hauteur}))), [])
}

// cible — la fenêtre dont une zone contient un point global du pointeur.
// Entrées : fenetres ; ecrans ; gx, gy, le point global ; jetons. Sortie : l'adresse trouvée, les fenêtres du calque
// visibles passant avant les tuiles, ou « » si aucune zone ne contient le point. Erreurs : aucune.
// Dépendances : flottantesVisibles, surCalque, eligible, zones, contient.
function cible(fenetres, ecrans, gx, gy, jetons) {
    const tuiles = fenetres.filter(f => !surCalque(f) && eligible(f, ecrans))
    const trouvee = [...flottantesVisibles(fenetres, ecrans), ...tuiles]
        .find(f => zones(f, jetons).some(z => contient(z, gx, gy)))
    return trouvee ? trouvee.adresse : ""
}

// encart — le coin haut gauche de la plaque de l'encart, local à l'écran : la marge de la plaque avant le premier
// disque, posé au retrait du coin de la fenêtre.
// Entrées : fenetre ; ecran ; jetons. Sortie : {x, y}. Erreurs : aucune.
function encart(fenetre, ecran, jetons) {
    return {x: fenetre.x - ecran.x + jetons.retrait - jetons.marge, y: fenetre.y - ecran.y + jetons.retrait - jetons.marge}
}

// glyphe — le glyphe de la pastille orange selon l'état de la fenêtre.
// Entrée : fenetre. Sortie : « tuiler » pour une flottante, « detacher » sinon. Erreurs : aucune.
function glyphe(fenetre) {
    return fenetre.flottante ? "tuiler" : "detacher"
}
