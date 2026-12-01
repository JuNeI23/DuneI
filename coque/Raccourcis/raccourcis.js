// raccourcis.js — décodage de `hyprctl binds -j` en groupes de lignes fusionnées pour l'aide-mémoire (L2-28).
// La description d'une liaison s'écrit « <Groupe> : <description> » (table raccourcis.lua) ; les touches matérielles
// (XF86…) n'ont pas de groupe et sont ignorées, comme les interrupteurs (« switch: ») et les liaisons d'une submap.
// Dépendances : aucune. Fonctions pures, sans état.
.pragma library

// MODIFICATEURS — bit du modmask de Hyprland et nom affiché, dans l'ordre d'affichage (Super, Ctrl, Alt, Shift).
const MODIFICATEURS = [[64, "Super"], [4, "Ctrl"], [8, "Alt"], [1, "Shift"]]

// NOMS — nom affiché des touches que hyprctl nomme autrement ; toute autre touche s'affiche telle quelle.
const NOMS = {
    "Print": "Impr", "Escape": "Échap", "slash": "/", "Tab": "Tab",
    "left": "←", "up": "↑", "right": "→", "down": "↓",
    "mouse:272": "Clic", "mouse:273": "Clic droit", "mouse_up": "Molette", "mouse_down": "Molette"
}

// CODES — touche affichée d'un code clavier, pour les liaisons que hyprctl rend sans nom (key vide). « tous » vaut
// pour toute disposition (rangée des chiffres) ; les autres entrées sont propres à une disposition (input:kb_layout).
const CODES = {
    "tous": { 10: "1", 11: "2", 12: "3", 13: "4", 14: "5", 15: "6", 16: "7", 17: "8", 18: "9", 19: "0" },
    "fr": { 60: ":" }
}

const FLECHES = ["←", "↑", "→", "↓"]

// nomTouche — nom affiché de la touche d'une liaison.
// Entrées : liaison, un objet de hyprctl binds -j ; disposition, la chaîne de input:kb_layout.
// Sortie : le nom affiché (« code:N » pour un code inconnu sans nom, ou quand la liaison n'a pas de key).
// Erreurs : aucune levée. Dépendances : NOMS, CODES.
function nomTouche(liaison, disposition) {
    if (!liaison.key) {
        const d = String(disposition || "").split(",")[0].trim()
        return (CODES[d] || {})[liaison.keycode] || CODES.tous[liaison.keycode] || "code:" + liaison.keycode
    }
    return NOMS[liaison.key] || liaison.key
}

// num — vrai pour un chiffre isolé.
// Entrée : x, un nom de touche. Sortie : un booléen. Erreurs : aucune. Dépendances : aucune.
const num = x => /^[0-9]$/.test(x)

// resumer — réduit une liste de touches : doublons retirés, quatre flèches en un seul capuchon, chiffres consécutifs
// en « a–b ».
// Entrée : touches, noms dans l'ordre d'apparition. Sortie : la liste réduite. Erreurs : aucune.
// Dépendances : FLECHES, num.
function resumer(touches) {
    let t = touches.filter((x, i) => touches.indexOf(x) === i)
    if (FLECHES.every(f => t.includes(f))) {
        const i = Math.min(...FLECHES.map(f => t.indexOf(f)))
        t = t.filter(x => !FLECHES.includes(x))
        t.splice(i, 0, FLECHES.join(" "))
    }
    const r = []
    for (let i = 0; i < t.length; i++) {
        let j = i
        while (num(t[j]) && j + 1 < t.length && num(t[j + 1]) && +t[j + 1] === +t[j] + 1) j++
        r.push(j > i ? t[i] + "–" + t[j] : t[i])
        i = j
    }
    return r
}

// grouper — groupes de lignes décodés depuis la sortie JSON de hyprctl binds -j.
// Entrées : texteJson, la sortie de hyprctl ; disposition, la chaîne de input:kb_layout (« gb », « fr »).
// Sortie : [{ nom, lignes: [{ description, modificateurs, touches }] }], dans l'ordre de première apparition ; les
// lignes de même (groupe, description, modmask) sont fusionnées. Un JSON vide ou illisible donne [].
// Erreurs : aucune levée ; un élément qui n'est pas un objet est ignoré. Dépendances : MODIFICATEURS, nomTouche, resumer.
function grouper(texteJson, disposition) {
    let liaisons
    try { liaisons = JSON.parse(texteJson) } catch (e) { return [] }
    if (!Array.isArray(liaisons)) return []
    const groupes = [], lignes = {}
    for (const l of liaisons) {
        if (!l || typeof l !== "object") continue
        const d = String(l.description || ""), i = d.indexOf(" : ")
        if (!d || i < 0 || l.submap || String(l.key).startsWith("switch:")) continue
        const nom = d.slice(0, i), description = d.slice(i + 3), cle = JSON.stringify([nom, description, l.modmask])
        if (!lignes[cle]) {
            let g = groupes.find(x => x.nom === nom)
            if (!g) groupes.push(g = { nom: nom, lignes: [] })
            g.lignes.push(lignes[cle] = {
                description: description,
                modificateurs: MODIFICATEURS.filter(m => l.modmask & m[0]).map(m => m[1]), brutes: []
            })
        }
        lignes[cle].brutes.push(nomTouche(l, disposition))
    }
    for (const g of groupes) for (const l of g.lignes) { l.touches = resumer(l.brutes); delete l.brutes }
    return groupes
}

// colonnes — répartition des groupes en colonnes contiguës de hauteur maximale minimale.
// Entrées : groupes, au format de grouper ; n, le nombre maximal de colonnes. Sortie : [[indexDeGroupe]], dans l'ordre
// des groupes ; la hauteur d'un groupe est 1 titre + ses lignes. Erreurs : aucune. Dépendances : aucune.
function colonnes(groupes, n) {
    const h = groupes.map(g => 1 + g.lignes.length)
    // decouper — découpe gloutonne sous une hauteur maximale ; rend les colonnes obtenues.
    // Entrée : cap, la hauteur maximale d'une colonne. Sortie : [[indexDeGroupe]]. Erreurs : aucune.
    // Dépendances : h, la hauteur de chaque groupe.
    const decouper = cap => {
        const c = [[]]
        let somme = 0
        h.forEach((x, i) => {
            if (somme + x > cap && c[c.length - 1].length) { c.push([]); somme = 0 }
            c[c.length - 1].push(i)
            somme += x
        })
        return c
    }
    let cap = Math.max(0, ...h)
    while (decouper(cap).length > Math.max(1, n)) cap++
    return groupes.length ? decouper(cap) : []
}
