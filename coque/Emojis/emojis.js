.pragma library
.import "../Composants/usage.js" as Usage

// emojis.js — logique pure du sélecteur d'émojis (L2-72), sans dépendance à Quickshell.
// Rôle : recherche dans le catalogue (rang d'un émoji, résultats triés), émojis récents tirés du relevé d'usage,
// bande affichée (récents puis catalogue) avec ses débuts de catégorie, déplacements du curseur au clavier et position
// de la bande qui le garde visible.
// Un émoji est un objet du catalogue generated/emojis.json : {c, n, m, g, r}, où c est le caractère, qui sert aussi de
// clé d'usage, et r le nom puis les mots-clés déjà normalisés. Entrées, sorties, erreurs : voir chaque fonction.
// Dépendances : usage.js (normaliser, scoreNormalise).

// rang — qualité de la correspondance d'une saisie avec un émoji ; une correspondance par le nom passe toujours
// devant une correspondance de même nature par un mot-clé, et un mot-clé exact ne rejoint jamais un début de nom.
// Entrées : emoji, un émoji du catalogue ; s, la saisie déjà normalisée. Sortie : entier de 0 à 10,
// max(2 × palier du nom, 2 × palier du meilleur mot-clé − 3, 0), où le palier d'un texte vaut 5 s'il égale la saisie,
// sinon scoreNormalise (4 début, 3 début de mot, 2 contenu, 1 lettres dans l'ordre, 0). Échelle obtenue : nom exact
// 10, début du nom 8, mot-clé exact 7, début de mot du nom 6, début de mot-clé 5, nom contenant 4, début de mot d'un
// mot-clé 3, nom par lettres 2, mot-clé contenant 1. Boucle simple, arrêtée dès 7 (aucun mot-clé ne fait mieux), parce
// qu'elle tourne sur tout le catalogue à chaque frappe. Erreurs : aucune. Dépendances : Usage.scoreNormalise.
function rang(emoji, s) {
    const r = emoji.r
    let meilleur = 2 * (s && r[0] === s ? 5 : Usage.scoreNormalise(r[0], s))
    for (let k = 1; k < r.length && meilleur < 7; k++)
        meilleur = Math.max(meilleur, 2 * (s && r[k] === s ? 5 : Usage.scoreNormalise(r[k], s)) - 3)
    return Math.max(0, meilleur)
}

// rechercher — émojis qui répondent à une saisie, du meilleur au moins bon.
// Entrées : emojis, le tableau du catalogue ; saisie, chaîne brute ; poids, objet {caractère: nombre} d'usage.
// Sortie : les émojis de rang positif, triés par rang, puis poids décroissant, puis ordre du catalogue ; [] pour une
// saisie vide. Erreurs : aucune. Dépendances : Usage.normaliser, rang.
function rechercher(emojis, saisie, poids) {
    const s = Usage.normaliser(saisie), p = e => poids[e.c] || 0
    return emojis.map((e, i) => ({e, i, r: rang(e, s)})).filter(x => x.r > 0)
        .sort((a, b) => b.r - a.r || p(b.e) - p(a.e) || a.i - b.i).map(x => x.e)
}

// recents — émojis les plus utilisés, pour la tête de la bande.
// Entrées : emojis, le tableau du catalogue ; poids, objet {caractère: nombre} d'usage ; n, nombre maximal.
// Sortie : au plus n émojis du catalogue de poids positif, par poids décroissant. Erreurs : aucune (une clé absente du
// catalogue, émoji retiré ou relevé abîmé, est sautée). Dépendances : aucune.
function recents(emojis, poids, n) {
    const parCaractere = new Map(emojis.map(e => [e.c, e]))
    return Object.keys(poids).filter(c => poids[c] > 0 && parCaractere.has(c)).sort((a, b) => poids[b] - poids[a])
        .slice(0, n).map(c => parCaractere.get(c))
}

// bande — contenu de la bande sans saisie : les récents, puis tout le catalogue.
// Entrées : emojis, le tableau du catalogue ; categories, tableau de {cle, debut} (debut : indice du premier émoji de
// la catégorie dans emojis) ; recents, tableau d'émojis. Sortie : {elements, debuts}, elements étant recents suivis
// d'emojis, debuts le tableau de {cle, index} des débuts de catégorie dans elements, ouvert par {cle: « recents »,
// index: 0} s'il y a des récents. Erreurs : aucune. Dépendances : aucune.
function bande(emojis, categories, recents) {
    const tete = recents.length ? [{cle: "recents", index: 0}] : []
    return {elements: recents.concat(emojis),
            debuts: tete.concat(categories.map(k => ({cle: k.cle, index: recents.length + k.debut})))}
}

// categorieA — catégorie de l'élément d'indice i de la bande.
// Entrées : debuts, tableau de {cle, index} rangé par index ; i, indice dans la bande. Sortie : la clé du dernier
// début d'index au plus égal à i, « » s'il n'y en a pas. Erreurs : aucune. Dépendances : aucune.
function categorieA(debuts, i) {
    const avant = debuts.filter(d => d.index <= i)
    return avant.length ? avant[avant.length - 1].cle : ""
}

// sauter — indice où mène Tab (sens 1) ou Maj + Tab (sens −1).
// Entrées : debuts, tableau de {cle, index} rangé par index ; i, indice courant ; sens, 1 ou −1. Sortie : le premier
// début après i (sens 1), ou le dernier avant i (sens −1, ce qui ramène d'abord au début de la catégorie courante) ;
// i lui-même s'il n'y en a pas, sans bouclage. Erreurs : aucune. Dépendances : aucune.
function sauter(debuts, i, sens) {
    const cibles = debuts.map(d => d.index).filter(x => sens > 0 ? x > i : x < i)
    return cibles.length ? (sens > 0 ? cibles[0] : cibles[cibles.length - 1]) : i
}

// deplacer — indice après une flèche.
// Entrées : i, indice courant ; pas, déplacement (−1 ou 1) ; n, nombre d'éléments. Sortie : i + pas borné à [0, n − 1],
// −1 si la bande est vide. Erreurs : aucune. Dépendances : aucune.
function deplacer(i, pas, n) {
    return n > 0 ? Math.max(0, Math.min(n - 1, i + pas)) : -1
}

// defilement — position de la bande (décalage de sa rangée, en px) qui garde le curseur visible.
// Entrées : courant, position actuelle ; i, indice du curseur ; pas, largeur d'un emplacement ; largeur, largeur
// visible de la bande ; n, nombre d'éléments ; saut, vrai pour un saut (Tab, glyphe de catégorie), qui met le curseur
// au bord gauche. Sortie : la position, bornée à [0, max(0, n × pas − largeur)] ; sans saut, la position actuelle si le
// curseur est visible avec un emplacement de marge de chaque côté, sinon la plus proche qui l'est ; 0 sans curseur.
// Erreurs : aucune. Dépendances : aucune.
function defilement(courant, i, pas, largeur, n, saut) {
    const borner = x => Math.max(0, Math.min(Math.max(0, n * pas - largeur), x))
    if (i < 0) return 0
    if (saut) return borner(i * pas)
    return borner(Math.min(Math.max(courant, (i + 2) * pas - largeur), (i - 1) * pas))
}
