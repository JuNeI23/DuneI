// capture.js — logique pure de la sélection de capture d'écran (L2-30) : alignement sur les pixels réels,
// rectangle normalisé et borné, seuil de taille, fenêtres candidates du bureau visible et dimensions affichées.
// Dépendances : aucune. Fonctions pures, sans état.
.pragma library

// SEUIL — côté minimal, en pixels réels, en dessous duquel une sélection est refusée.
const SEUIL = 4

// aligner — cale une coordonnée logique sur la grille des pixels réels.
// Entrées : v, la coordonnée logique ; echelle, l'échelle de l'écran. Sortie : la coordonnée arrondie au pixel réel
// le plus proche, en coordonnée logique. Erreurs : aucune levée. Dépendances : aucune.
function aligner(v, echelle) {
    return Math.round(v * echelle) / echelle
}

// rectangle — rectangle formé par deux points, normalisé, borné à l'écran et aligné sur les pixels réels.
// Entrées : ax, ay, bx, by, les deux points en coordonnées logiques (dans n'importe quel sens) ; echelle, l'échelle
// de l'écran ; largeur, hauteur, la taille logique de l'écran. Sortie : {x, y, w, h} logiques et {pw, ph} entiers en
// pixels réels. Erreurs : aucune levée. Dépendances : aligner.
function rectangle(ax, ay, bx, by, echelle, largeur, hauteur) {
    const borne = (v, max) => aligner(Math.min(Math.max(v, 0), max), echelle)
    const x0 = borne(Math.min(ax, bx), largeur), x1 = borne(Math.max(ax, bx), largeur)
    const y0 = borne(Math.min(ay, by), hauteur), y1 = borne(Math.max(ay, by), hauteur)
    return { x: x0, y: y0, w: x1 - x0, h: y1 - y0,
             pw: Math.round((x1 - x0) * echelle), ph: Math.round((y1 - y0) * echelle) }
}

// assezGrand — dit si une sélection dépasse le seuil minimal.
// Entrées : r, un rectangle de rectangle() ; seuil, le côté minimal en pixels réels. Sortie : vrai si pw et ph
// valent au moins seuil. Erreurs : aucune levée. Dépendances : aucune.
function assezGrand(r, seuil) {
    return r.pw >= seuil && r.ph >= seuil
}

// fenetres — fenêtres candidates à la capture, dans le repère de l'écran.
// Entrées : clients, les lastIpcObject des toplevels (address, at, size, floating, fullscreen, focusHistoryID,
// workspace.id, et hidden et mapped quand hyprctl les donne) ; ecran, le lastIpcObject du moniteur (x, y,
// activeWorkspace.id). Sortie : la liste {x, y, w, h, adresse} des fenêtres visibles du bureau visible (ni cachées,
// comme les onglets d'un groupe qui ne sont pas au premier plan, ni démappées), triées plein écran, puis flottantes, puis tuilées, la plus récente au
// focus d'abord dans chaque groupe. Erreurs : aucune levée. Dépendances : aucune.
function fenetres(clients, ecran) {
    const groupe = c => c.fullscreen ? 0 : c.floating ? 1 : 2
    return clients.filter(c => c.workspace.id === ecran.activeWorkspace.id && !c.hidden && c.mapped !== false)
        .sort((a, b) => groupe(a) - groupe(b) || a.focusHistoryID - b.focusHistoryID)
        .map(c => ({ x: c.at[0] - ecran.x, y: c.at[1] - ecran.y, w: c.size[0], h: c.size[1], adresse: c.address }))
}

// sous — fenêtre sous un point.
// Entrées : px, py, le point en coordonnées de l'écran ; liste, la sortie de fenetres(). Sortie : la première
// fenêtre qui contient le point, ou null. Erreurs : aucune levée. Dépendances : aucune.
function sous(px, py, liste) {
    return liste.find(f => px >= f.x && px < f.x + f.w && py >= f.y && py < f.y + f.h) || null
}

// dimensions — dimensions affichées d'une sélection.
// Entrées : r, un rectangle de rectangle(). Sortie : « pw × ph » avec des espaces insécables autour de « × ».
// Erreurs : aucune levée. Dépendances : aucune.
function dimensions(r) {
    return r.pw + " × " + r.ph
}
