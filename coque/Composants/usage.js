.pragma library

// usage.js — logique pure commune de recherche et de relevé d'usage (L2-16, mise en commun en L2-72).
// Rôle : recherche floue (normalisation, score, pertinence) et relevé d'usage qui s'éteint avec le temps (noter,
// poids, assainir), partagés par le lanceur (lanceur.js) et le sélecteur d'émojis (emojis.js).
// Entrées, sorties, erreurs : voir chaque fonction. Dépendances : aucune.

// normaliser — forme comparable d'un texte, jumelle de normaliser dans generate_emojis.py : minuscules, ligatures œ
// et æ dépliées, espaces insécables (U+202F, U+00A0) en espaces, apostrophe typographique en apostrophe droite, puis
// signes diacritiques retirés après décomposition NFD. Le moteur JavaScript de QML ignore \p{Mn} : les marques non
// espaçantes sont donc nommées par leurs blocs de diacritiques combinants et par les sélecteurs de variante U+FE00–FE0F,
// eux aussi de catégorie Mn (tous ceux que le catalogue et le français produisent ; Python les retire par leur
// catégorie Unicode).
// Entrée : texte, chaîne (ou undefined). Sortie : chaîne normalisée, vide si le texte est absent.
// Erreurs : aucune. Dépendances : aucune.
function normaliser(texte) {
    return (texte || "").toLowerCase().replace(/œ/g, "oe").replace(/æ/g, "ae").replace(/[\u202f\u00a0]/g, " ")
        .replace(/’/g, "'").normalize("NFD")
        .replace(/[\u0300-\u036f\u1ab0-\u1aff\u1dc0-\u1dff\u20d0-\u20dc\u20e1\u20e5-\u20f0\ufe00-\ufe0f\ufe20-\ufe2f]/g, "")
}

// Caractère qui sépare deux mots d'un texte normalisé (voir scoreNormalise).
const SEPARATEUR = /[^a-z0-9]/

// scoreNormalise — paliers de score sur des chaînes déjà normalisées.
// Entrées : t, texte normalisé où chercher ; s, saisie normalisée. Sortie : 4 si t commence par s, 3 si un mot de t
// la commence (un mot suit un caractère hors de [a-z0-9], et une saisie qui en contient un ne commence aucun mot),
// 2 si elle en est une sous-chaîne, 1 si ses lettres s'y suivent dans l'ordre, sinon 0 (toujours 0 pour une saisie
// vide). Appelée sur des milliers de textes à chaque frappe (sélecteur d'émojis) : recherches natives sans tableau ni
// découpage, parce que le moteur JavaScript de QML paie cher chaque allocation. Erreurs : aucune. Dépendances : aucune.
function scoreNormalise(t, s) {
    if (!s) return 0
    let i = t.indexOf(s)
    if (i === 0) return 4
    if (i > 0) {
        if (!SEPARATEUR.test(s))
            for (; i > 0; i = t.indexOf(s, i + 1)) if (SEPARATEUR.test(t[i - 1])) return 3
        return 2
    }
    for (let k = 0, j = 0; k < s.length; k++, j++) if ((j = t.indexOf(s[k], j)) < 0) return 0
    return 1
}


// score — qualité de la correspondance d'une saisie dans un texte, accents et casse ignorés.
// Entrées : texte, chaîne où chercher ; saisie, chaîne cherchée. Sortie : le palier de scoreNormalise sur leurs formes
// normalisées. Erreurs : aucune. Dépendances : normaliser, scoreNormalise.
function score(texte, saisie) {
    return scoreNormalise(normaliser(texte), normaliser(saisie))
}

// pertinence — meilleure correspondance d'une saisie parmi plusieurs champs d'un résultat.
// Entrées : champs, tableau de chaînes (nom, nom générique, mots-clés) ; saisie, chaîne cherchée. Sortie : le plus
// grand score, 0 si aucun champ. Erreurs : aucune. Dépendances : score.
function pertinence(champs, saisie) {
    return Math.max(0, ...champs.map(c => score(c, saisie)))
}

// depuis — équivalent d'Object.fromEntries, absent du moteur JavaScript de QML.
// Entrée : paires, tableau de [clé, valeur]. Sortie : l'objet correspondant, sans la clé « __proto__ ». Erreurs : aucune. Dépendances : aucune.
function depuis(paires) {
    const o = {}
    for (const [c, v] of paires) if (c !== "__proto__") o[c] = v
    return o
}

// noter — enregistre une utilisation dans le relevé d'usage.
// Entrées : usage, objet {clé: {n, dernier}} ; cle, la clé de l'élément utilisé ; maintenant, l'instant en
// millisecondes. Sortie : un nouvel objet d'usage où n de la clé augmente de un et dernier vaut maintenant (l'entrée
// n'est pas modifiée). Erreurs : aucune. Dépendances : aucune.
function noter(usage, cle, maintenant) {
    return Object.assign({}, usage, {[cle]: {n: ((usage[cle] || {}).n || 0) + 1, dernier: maintenant}})
}

// poids — poids de chaque clé du relevé d'usage, qui s'éteint de moitié tous les quatorze jours.
// Entrées : usage, objet {clé: {n, dernier}} ; maintenant, l'instant en millisecondes. Sortie : objet {clé: nombre},
// n × 0,5 puissance (âge en jours / 14), l'âge étant borné à zéro. Erreurs : aucune. Dépendances : depuis.
function poids(usage, maintenant) {
    const jour = 86400000
    return depuis(Object.entries(usage).map(([c, u]) =>
        [c, u.n * Math.pow(0.5, Math.max(0, maintenant - u.dernier) / jour / 14)]))
}

// assainir — remet d'aplomb un relevé d'usage lu sur le disque.
// Entrées : brut, n'importe quelle valeur lue du fichier ; garder, fonction (clé) → booléen qui dit si une clé mérite
// d'être gardée (toutes le sont si elle est absente). Sortie : un objet {clé: {n, dernier}} ne gardant que les
// entrées dont la clé est gardée, n est un entier au moins égal à un et dernier un nombre fini ; {} si brut n'est pas
// un objet simple. Erreurs : aucune. Dépendances : depuis.
function assainir(brut, garder) {
    if (!brut || typeof brut !== "object" || Array.isArray(brut)) return {}
    return depuis(Object.entries(brut).filter(([c, u]) => (!garder || garder(c)) && u && Number.isInteger(u.n)
        && u.n >= 1 && typeof u.dernier === "number" && isFinite(u.dernier))
        .map(([c, u]) => [c, {n: u.n, dernier: u.dernier}]))
}
