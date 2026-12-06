.pragma library
.import "ancrage.js" as Ancrage

// forme.js — forme et règles de passage du cadre des popovers et des surfaces surgissantes.
// Rôle : calcule la forme visée du cadre (bords et hauteur), la distance d'un trajet entre deux formes, le moment
// où le contenu peut apparaître pendant un passage, l'opacité du disque de l'ancien popover, le rayon des coins et
// l'origine du cadre d'une surface surgissante. Toutes les fonctions sont pures et sans QML : le cadre des popovers
// (CadrePopovers) et la fenêtre surgissante de l'Overlay les consomment, et les coques d'essai de la barre et du
// clavier les exposent par IPC. Aucune valeur de mouvement n'y est écrite : les seuils viennent des appelants. Le
// fichier vit dans la bibliothèque depuis L2-58 (D353), pour que l'Overlay ne dépende pas de la barre.
// Dépendances : ancrage.js (gaucheCadre).

// cibles — forme visée du cadre.
// Rôle : fermé, le cadre se réduit à l'ancre (hauteur nulle) ; ouvert, il prend sa largeur et sa hauteur, son
// bord gauche étant placé sous l'ancre puis serré dans l'écran à la marge demandée.
// Entrées : ouvert, vrai si le popover est ouvert ; ancreX, bord gauche de l'ancre sur l'écran ; ancreL, sa
// largeur ; largeur et hauteur du cadre ouvert ; ecran, largeur de l'écran ; marge, écart gardé avec chaque bord
// de l'écran ; toutes en pixels logiques.
// Sortie : {gauche, droite, hauteur}. Erreurs : aucune ; une ancre de largeur nulle donne une forme finie.
// Dépendances : Ancrage.gaucheCadre.
function cibles(ouvert, ancreX, ancreL, largeur, hauteur, ecran, marge) {
    if (!ouvert) return {gauche: ancreX, droite: ancreX + ancreL, hauteur: 0}
    const gauche = Ancrage.gaucheCadre(false, ancreX, ancreL, null, largeur, ecran, marge)
    return {gauche, droite: gauche + largeur, hauteur}
}

// trajet — distance à parcourir d'une forme à une autre.
// Entrées : depuis et vers, formes {gauche, droite, hauteur}. Sortie : le plus grand des trois écarts absolus,
// en pixels logiques. Erreurs : aucune. Dépendances : aucune.
function trajet(depuis, vers) {
    return Math.max(Math.abs(vers.gauche - depuis.gauche), Math.abs(vers.droite - depuis.droite),
                    Math.abs(vers.hauteur - depuis.hauteur))
}

// contenuPermis — autorise l'apparition du contenu pendant un passage d'un popover à un autre.
// Rôle : hors passage, le contenu est toujours permis ; pendant un passage, il attend que la forme ait parcouru
// la part `seuil` du trajet.
// Entrées : enPassage, vrai pendant un passage ; reste, distance encore à parcourir ; trajetTotal, distance du
// trajet entier ; seuil, part du trajet à franchir, entre 0 et 1.
// Sortie : vrai si le contenu peut apparaître. Erreurs : aucune ; un trajet nul permet le contenu.
// Dépendances : aucune.
function contenuPermis(enPassage, reste, trajetTotal, seuil) {
    return !enPassage || trajetTotal <= 0 || reste / trajetTotal <= 1 - seuil
}

// opaciteDisque — opacité du disque de fond d'un popover.
// Rôle : le disque de l'ancien popover reste plein tant que le nouveau ne l'a pas entièrement recouvert ;
// sinon le disque suit le fondu du contenu.
// Entrées : estAffiche, vrai pour le popover affiché (faux pour l'ancien) ; passageEnCours, vrai pendant un
// passage ; opaciteNouveau, opacité du nouveau popover, de 0 à 1 ; fondu, opacité suivant le fondu du contenu.
// Sortie : l'opacité, de 0 à 1. Erreurs : aucune. Dépendances : aucune.
function opaciteDisque(estAffiche, passageEnCours, opaciteNouveau, fondu) {
    return !estAffiche && passageEnCours && opaciteNouveau < 1 ? 1 : fondu
}

// rayon — rayon des coins du cadre.
// Rôle : le rayon du panneau, plafonné à la moitié du plus petit côté pour qu'une forme étroite ou basse
// garde des coins cohérents.
// Entrées : rayonPanneau, rayon voulu ; largeur et hauteur du cadre, en pixels logiques.
// Sortie : le rayon, jamais négatif. Erreurs : aucune. Dépendances : aucune.
function rayon(rayonPanneau, largeur, hauteur) {
    return Math.max(0, Math.min(rayonPanneau, largeur / 2, hauteur / 2))
}

// origine — segment d'où naît le cadre d'une surface surgissante, et où il se replie (L2-58).
// Rôle : le cadre naît à hauteur nulle sur son bord haut, sur un segment qui couvre son ancre : celui de l'ancre sous
// une ancre, un segment de largeur nulle au point de clic. Quand la coque place elle-même le cadre (serre), la position
// de l'ancre est exacte ; sinon, le compositeur pouvant glisser la fenêtre sans le dire, l'ancre est supposée alignée à
// gauche du cadre (contextuel) ou centrée sur lui (infobulle). Chaque bord est ramené dans les bornes du cadre.
// Entrées : bulle, vrai pour une infobulle ; serre, vrai si la coque place le cadre ; gaucheCadre, bord gauche du cadre
// relatif au bord gauche de l'ancre (lu seulement si serre) ; ancreL, largeur de l'ancre ; pointX, abscisse du point de
// clic dans le repère de l'ancre, ou null sous une ancre ; largeur, largeur du cadre ouvert ; en pixels logiques.
// Sortie : {gauche, droite}, dans le repère du cadre (0 au bord gauche du cadre ouvert).
// Erreurs : aucune ; une largeur nulle donne le segment nul en 0. Dépendances : aucune.
function origine(bulle, serre, gaucheCadre, ancreL, pointX, largeur) {
    const borne = x => Math.max(0, Math.min(largeur, x))
    if (pointX !== null && pointX !== undefined) {
        const x = borne(serre ? pointX - gaucheCadre : 0)
        return {gauche: x, droite: x}
    }
    const gauche = serre ? -gaucheCadre : bulle ? (largeur - ancreL) / 2 : 0
    return {gauche: borne(gauche), droite: borne(gauche + ancreL)}
}
