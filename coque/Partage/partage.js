.pragma library

// partage.js — logique pure du partage d'écran (L3-02), sans dépendance à Quickshell.
// Rôle : lecture de la demande que transmet config/bin/dunei-partage, ordre des fenêtres proposées et écriture de la
// réponse. Toute valeur absente ou inconnue donne « refus » : rien n'est jamais partagé par défaut.
// Entrées, sorties, erreurs : voir chaque fonction. Dépendances : aucune.

// lireDemande — lit la ligne JSON du script. Entrée : ligne, texte. Sortie : {fenetres, ecrans}, deux tableaux
// (fenêtres {id, classe, titre, adresse}, écrans {nom, x, y, largeur, hauteur}), ou null si la ligne est illisible ou
// incomplète. Erreurs : aucune. Dépendances : aucune.
function lireDemande(ligne) {
    try {
        const d = JSON.parse(ligne)
        return Array.isArray(d.fenetres) && Array.isArray(d.ecrans) ? { fenetres: d.fenetres, ecrans: d.ecrans } : null
    } catch (e) { return null }
}

// ordonner — relie les fenêtres du portail à celles de la coque, de la plus récemment utilisée à la plus ancienne.
// Entrées : fenetres, celles de la demande ; toplevels, celles d'Applications.toplevels(). Sortie : nouveau tableau de
// {id, adresse, classe, titre, bureau, historique, connue}. Une fenêtre connue de la coque prend sa classe, son titre et
// son bureau, plus sûrs que ceux du portail, qui n'échappe pas les titres ; une inconnue garde ceux du portail, un bureau
// vide, et passe en fin de liste, dans l'ordre reçu. Erreurs : aucune. Dépendances : aucune.
function ordonner(fenetres, toplevels) {
    return fenetres.map(f => {
        const t = toplevels.find(x => x.adresse === f.adresse)
        return Object.assign({ bureau: "", historique: Number.MAX_SAFE_INTEGER }, f, t, { connue: t !== undefined })
    }).sort((a, b) => a.historique - b.historique)
}

// reponse — ligne rendue au script pour un choix. Entrées : genre, l'onglet (« fenetres », « ecran » ou « zone ») ;
// valeur, la fenêtre ({id}), l'écran ({nom}) ou la zone ({ecran, x, y, largeur, hauteur}, en pixels logiques relatifs à
// l'écran). Sortie : « window:<id> », « screen:<nom> » ou « region:<nom>@<x>,<y>,<l>,<h> », les quatre bords de la zone
// arrondis à l'entier et son origine bornée à zéro : arrondir la largeur elle-même pourrait passer d'un point le bord de
// l'écran, que le portail ne vérifie pas ; « refus » si le genre est inconnu, la valeur vide ou la zone sans surface.
// Erreurs : aucune. Dépendances : aucune.
function reponse(genre, valeur) {
    if (genre === "fenetres" && valeur?.id) return "window:" + valeur.id
    if (genre === "ecran" && valeur?.nom) return "screen:" + valeur.nom
    if (genre !== "zone" || !valeur?.ecran) return "refus"
    const x0 = Math.max(0, valeur.x), y0 = Math.max(0, valeur.y), x = Math.round(x0), y = Math.round(y0)
    const l = Math.round(x0 + valeur.largeur) - x, h = Math.round(y0 + valeur.hauteur) - y
    return l > 0 && h > 0 ? "region:" + valeur.ecran + "@" + [x, y, l, h].join(",") : "refus"
}
