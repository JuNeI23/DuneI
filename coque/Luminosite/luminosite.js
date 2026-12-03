.pragma library

// luminosite.js — logique pure de la luminosité (L2-29) : courbe perceptive, grille de pas de 5 points (10 sur une touche tenue) et états du
// rétroéclairage du clavier. Aucun accès à Quickshell : les fonctions reçoivent des valeurs simples, pour s'éprouver
// par tests/test_luminosite.py. Dépendances : aucune.

// Exposant de la courbe perceptive : la luminosité perçue suit à peu près la puissance 2,2 de la valeur brute.
const GAMMA = 2.2
// Écart sous lequel une valeur perçue compte comme un multiple du pas (absorbe l'arrondi du va-et-vient brut/perçu).
const TOLERANCE = 0.01
// Pas de la grille, en points de luminosité perçue.
const PAS = 5
// Pas d'une touche tenue : deux fois le pas de la grille, pour parcourir l'échelle en deux fois moins d'appuis.
const PAS_RAFALE = 10
// Écart maximal entre deux appuis, en millisecondes, pour qu'ils comptent comme une touche tenue ou une rafale. Les
// touches de luminosité d'un portable passent souvent par le bus vidéo ACPI, qui envoie chaque appui déjà relâché :
// Hyprland ne peut pas les répéter, et c'est le micrologiciel qui renvoie un appui tant que la touche est tenue, toutes
// les 240 ms environ sur caladan (mesure du 3 décembre 2026). Un réglage fin, appui par appui, en laisse davantage.
const RAFALE = 300

// versBrut — convertit une luminosité perçue en valeur brute du matériel.
// Entrées : p, pourcentage perçu (réel, borné à [0, 100]) ; max, valeur brute maximale du périphérique ;
// plancher, valeur brute minimale qui laisse l'écran lisible.
// Sortie : la valeur brute entière, comprise entre plancher et max. Erreurs : aucune. Dépendances : aucune.
function versBrut(p, max, plancher) {
    return Math.round(plancher + (max - plancher) * Math.pow(Math.min(100, Math.max(0, p)) / 100, GAMMA))
}

// versPercu — convertit une valeur brute du matériel en luminosité perçue (inverse de versBrut).
// Entrées : brut, valeur brute lue ; max, valeur brute maximale ; plancher, valeur brute minimale.
// Sortie : le pourcentage perçu, réel borné à [0, 100]. Erreurs : aucune (un brut hors bornes est ramené aux bornes).
// Dépendances : aucune.
function versPercu(brut, max, plancher) {
    const x = (brut - plancher) / (max - plancher)
    return Math.min(100, Math.max(0, Math.pow(Math.max(0, x), 1 / GAMMA) * 100))
}

// taillePas — choisit la taille du pas selon l'écart avec l'appui précédent.
// Entrée : ecart, millisecondes depuis l'appui précédent. Sortie : PAS_RAFALE si l'appui suit le précédent de moins
// de RAFALE (touche tenue), sinon PAS. Erreurs : aucune. Dépendances : aucune.
function taillePas(ecart) { return ecart < RAFALE ? PAS_RAFALE : PAS }

// pasSuivant — calcule le prochain cran de la grille de pas dans un sens.
// Entrées : p, luminosité perçue actuelle ; sens, +1 pour monter ou -1 pour descendre ; taille, longueur du pas, PAS
// par défaut. Une valeur hors grille s'arrondit au multiple suivant dans le sens de l'appui, quelle que soit la
// taille ; une valeur à moins de TOLERANCE d'un multiple en fait partie.
// Sortie : { p, butee }, p le nouveau cran entier dans [0, 100], butee « haut » ou « bas » quand p est déjà au bout
// dans ce sens, sinon une chaîne vide. Erreurs : aucune. Dépendances : aucune.
function pasSuivant(p, sens, taille = PAS) {
    const proche = Math.round(p / PAS) * PAS
    const surGrille = Math.abs(p - proche) < TOLERANCE
    const butee = sens > 0 && p >= 100 - TOLERANCE ? "haut" : sens < 0 && p <= TOLERANCE ? "bas" : ""
    const cran = surGrille ? proche + sens * taille : (sens > 0 ? Math.ceil(p / PAS) : Math.floor(p / PAS)) * PAS
    return { p: butee ? Math.round(p) : Math.min(100, Math.max(0, cran)), butee: butee }
}

// etatsClavier — liste les niveaux bruts proposés pour le rétroéclairage du clavier.
// Entrées : max, niveau brut maximal du périphérique (0 sans clavier rétroéclairé).
// Sortie : la liste croissante des niveaux : tous jusqu'à 3, sinon éteint, moitié et maximum ; vide si max vaut 0.
// Erreurs : aucune. Dépendances : aucune.
function etatsClavier(max) {
    if (max <= 0) return []
    return max <= 3 ? Array.from({ length: max + 1 }, (_, i) => i) : [0, Math.round(max / 2), max]
}
