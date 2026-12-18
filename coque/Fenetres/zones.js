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

// memeAdresse — dit si deux adresses de Hyprland désignent la même fenêtre : les événements les donnent sans « 0x ».
// Entrées : a, b, deux adresses. Sortie : booléen, faux si l'une est vide. Erreurs : aucune.
function memeAdresse(a, b) {
    const nue = x => String(x ?? "").replace(/^0x/, "")
    return nue(a) !== "" && nue(a) === nue(b)
}

// eligible — dit si une fenêtre reçoit une zone de révélation.
// Entrées : fenetre ; ecrans, la liste des écrans décrits ; fenetres, toutes les fenêtres connues (facultatif).
// Sortie : faux pour la coque elle-même (org.quickshell), un plein écran vrai (pleinEcran 2) ou toute fenêtre de son
// bureau, que le plein écran cache et sous lequel Hyprland ne donne plus le pointeur au calque Top, un bureau spécial
// (« special: ») ou un bureau affiché par aucun écran ; vrai sinon, agrandie comprise (pleinEcran 1). Erreurs : aucune.
function eligible(fenetre, ecrans, fenetres = []) {
    return fenetre.classe !== "org.quickshell" && fenetre.pleinEcran !== 2 && !String(fenetre.bureau).startsWith("special:")
        && ecrans.some(e => e.bureau === fenetre.bureau)
        && !fenetres.some(g => g.pleinEcran === 2 && g.bureau === fenetre.bureau)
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

// soustraire — les morceaux d'un rectangle que ne couvre pas un autre : bandes au-dessus et au-dessous du trou sur
// toute la largeur, puis à gauche et à droite sur la hauteur du trou.
// Entrées : r, le rectangle ; trou, le rectangle retiré. Sortie : de zéro à quatre rectangles, [r] sans recouvrement.
// Erreurs : aucune.
function soustraire(r, trou) {
    const g = Math.max(r.x, trou.x), d = Math.min(r.x + r.largeur, trou.x + trou.largeur)
    const h = Math.max(r.y, trou.y), b = Math.min(r.y + r.hauteur, trou.y + trou.hauteur)
    if (g >= d || h >= b) return [r]
    return [{x: r.x, y: r.y, largeur: r.largeur, hauteur: h - r.y},
            {x: r.x, y: b, largeur: r.largeur, hauteur: r.y + r.hauteur - b},
            {x: r.x, y: h, largeur: g - r.x, hauteur: b - h},
            {x: d, y: h, largeur: r.x + r.largeur - d, hauteur: b - h}].filter(m => m.largeur > 0 && m.hauteur > 0)
}

// surCalque — dit si une fenêtre reçoit sa zone sur le calque des zones plutôt que par le fond : une flottante, qui
// chevauche souvent des tuiles, ou une agrandie (pleinEcran 1), à qui Hyprland envoie le pointeur jusque dans les
// gouttières de son bureau, que le fond ne voit donc plus.
// Entrée : fenetre. Sortie : booléen. Erreurs : aucune.
function surCalque(fenetre) {
    return fenetre.flottante || fenetre.pleinEcran === 1
}

// devant — les fenêtres du calque éligibles plus récentes qu'une fenêtre, sur son bureau : celles qui la couvrent.
// Entrées : f, la fenêtre ; fenetres ; ecrans. Sortie : la liste. Erreurs : aucune. Dépendances : surCalque, eligible.
function devant(f, fenetres, ecrans) {
    return fenetres.filter(g => surCalque(g) && g.historique < f.historique && g.bureau === f.bureau
                                && eligible(g, ecrans, fenetres))
}

// flottantesVisibles — les fenêtres du calque (surCalque) éligibles dont le coin haut gauche n'est couvert par aucune
// fenêtre du calque plus récente du même bureau.
// Entrées : fenetres ; ecrans. Sortie : la liste filtrée, de la plus récente à la plus ancienne. Erreurs : aucune.
// Dépendances : surCalque, eligible, devant, contient.
function flottantesVisibles(fenetres, ecrans) {
    return fenetres.filter(f => surCalque(f) && eligible(f, ecrans, fenetres)
                                && !devant(f, fenetres, ecrans).some(g => contient(g, f.x, f.y)))
        .sort((a, b) => a.historique - b.historique)
}

// zonesLibres — les bandes d'une fenêtre du calque, amputées des parties que couvrent les fenêtres du calque plus
// récentes de son bureau : posées au-dessus des fenêtres, elles y prendraient le pointeur à celle de devant.
// Entrées : f ; fenetres ; ecrans ; jetons. Sortie : rectangles globaux. Erreurs : aucune.
// Dépendances : zones, devant, soustraire.
function zonesLibres(f, fenetres, ecrans, jetons) {
    return devant(f, fenetres, ecrans).reduce(
        (morceaux, g) => morceaux.reduce((reste, m) => reste.concat(soustraire(m, g)), []), zones(f, jetons))
}

// zonesFlottantes — les zones du calque d'un écran (flottantes et agrandies visibles), dans les coordonnées locales de
// cet écran. Entrées : fenetres ; ecran ; jetons. Sortie : [{adresse, x, y, largeur, hauteur}], deux rectangles par
// fenêtre.
// Erreurs : aucune. Dépendances : flottantesVisibles, zonesLibres.
function zonesFlottantes(fenetres, ecran, jetons) {
    // Le moteur JavaScript de QML n'a pas Array.prototype.flatMap : les paires se concatènent par reduce.
    return flottantesVisibles(fenetres, [ecran]).reduce((liste, f) => liste.concat(zonesLibres(f, fenetres, [ecran], jetons).map(
        z => ({adresse: f.adresse, x: z.x - ecran.x, y: z.y - ecran.y, largeur: z.largeur, hauteur: z.hauteur}))), [])
}

// cible — la fenêtre dont une zone contient un point global du pointeur.
// Entrées : fenetres ; ecrans ; gx, gy, le point global ; jetons. Sortie : l'adresse trouvée, les fenêtres du calque
// visibles passant avant les tuiles, ou « » si aucune zone ne contient le point. Erreurs : aucune.
// Dépendances : flottantesVisibles, zonesLibres, surCalque, eligible, zones, contient.
function cible(fenetres, ecrans, gx, gy, jetons) {
    const dedans = z => contient(z, gx, gy)
    const trouvee = flottantesVisibles(fenetres, ecrans).find(f => zonesLibres(f, fenetres, ecrans, jetons).some(dedans))
        ?? fenetres.find(f => !surCalque(f) && eligible(f, ecrans, fenetres) && zones(f, jetons).some(dedans))
    return trouvee ? trouvee.adresse : ""
}

// cache — dit si un événement de Hyprland cache aussitôt l'encart affiché : seulement s'il touche la fenêtre visée,
// son bureau ou son écran. Un changement de bureau ordinaire ne nomme pas son écran : la relecture qui le suit rend la
// fenêtre visée inéligible si son bureau n'est plus affiché, et l'encart se cache alors.
// Entrées : nom, donnees, le nom et les données de l'événement ; cible, l'adresse visée ; fenetres ; ecrans ; actif,
// l'adresse de la fenêtre active (activewindowv2), ou « » inconnue.
// Sortie : vrai pour la fermeture, le déplacement ou la bascule flottante de la fenêtre visée, un plein écran de la
// fenêtre active sur son bureau (ou d'une fenêtre active inconnue), l'accueil ouvert ou fermé sur son écran, ou une
// fenêtre visée déjà inconnue ; faux sinon. Erreurs : aucune. Dépendances : memeAdresse.
function cache(nom, donnees, cible, fenetres, ecrans, actif) {
    const visee = fenetres.find(f => memeAdresse(f.adresse, cible))
    if (!visee) return true
    const champs = String(donnees).split(",")
    if (["closewindow", "movewindowv2", "changefloatingmode"].includes(nom)) return memeAdresse(champs[0], cible)
    if (nom === "fullscreen") return (fenetres.find(f => memeAdresse(f.adresse, actif))?.bureau ?? visee.bureau) === visee.bureau
    if (nom === "activespecialv2") return ecrans.some(e => e.nom === champs[2] && e.bureau === visee.bureau)
    return false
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
