.pragma library
.import "../Composants/usage.js" as Usage

// fichiers.js — recherche d'un fichier ou d'un dossier par son nom, fonctions pures du lanceur (L2-71).
// Rôle : lit la liste que rend dunei-fichiers et y cherche une saisie, parmi tous les noms ou les seules archives (L4-32). Les noms restent un seul texte, une ligne
// « nom/rang » par élément, du plus récent au plus ancien : une recherche native dans ce texte évite de créer un objet
// par fichier et par frappe, que le moteur JavaScript de QML paie cher.
// Entrées, sorties, erreurs : voir chaque fonction. Dépendances : usage.js (normaliser).

const MINIMUM = 3       // lettres avant de chercher
// Archives qu'ouvre dunei-extraire, et verbes qui demandent d'en extraire une (forme normalisée).
const ARCHIVE = /\.(zip|7z|rar|tar|tgz|tbz2?|txz|tzst|gz|bz2|xz|zst)$/i
const VERBE = /^\s*(?:extraire|decompresser|dezipper|extract|unzip)(?:\s+|$)/
const LECTURES = 1500   // noms examinés au plus par passe : borne le temps d'une saisie très répandue

// lire — met en forme la réponse de dunei-fichiers.
// Entrée : texte, ses deux blocs séparés par une ligne vide. Sortie : {noms, lignes} : noms, le premier bloc normalisé et
// encadré de sauts de ligne ; lignes, tableau de « type/chemin relatif ». Un texte vide donne une liste vide.
// Erreurs : aucune. Dépendances : Usage.normaliser.
function lire(texte) {
    const i = (texte || "").indexOf("\n\n")
    return i < 0 ? { noms: "", lignes: [] }
                 : { noms: "\n" + Usage.normaliser(texte.slice(0, i)) + "\n", lignes: texte.slice(i + 2).split("\n") }
}

// estArchive — dit si un élément est une archive à extraire. Entrée : ligne, « type/chemin ». Sortie : booléen, faux pour
// un dossier. Erreurs : aucune. Dépendances : ARCHIVE.
function estArchive(ligne) { return ligne[0] === "f" && ARCHIVE.test(ligne) }

// archives — les seules archives d'une liste, dans le même ordre. Entrée : liste, rendue par lire. Sortie : une liste de
// même forme. Erreurs : aucune. Dépendances : estArchive, Usage.normaliser.
function archives(liste) {
    const lignes = liste.lignes.filter(estArchive)
    return { lignes, noms: "\n" + lignes.map((l, i) => Usage.normaliser(l.slice(l.lastIndexOf("/") + 1)) + "/" + i + "\n").join("") }
}

// aExtraire — archives que vise une saisie qui commence par un verbe d'extraction. Entrées : liste, rendue par archives ;
// saisie ; n, nombre au plus. Sortie : tableau de {chemin, type, pertinence}, les plus récentes si rien ne suit le verbe,
// sinon celles que trouve la suite, dès une lettre ; [] sans verbe. Erreurs : aucune. Dépendances : VERBE, chercher.
function aExtraire(liste, saisie, n) {
    const texte = Usage.normaliser(saisie), reste = texte.replace(VERBE, "")
    if (reste === texte) return []
    return reste ? chercher(liste, reste, n, 1)
                 : liste.lignes.slice(0, n).map(l => ({ chemin: l.slice(2), type: l[0], pertinence: 4 }))
}

// parcourir — visite les noms qui portent tous les mots, du plus récent au plus ancien.
// Entrées : noms, le texte de lire ; mots, chaînes normalisées ; visiter, fonction(debut, barre, fin) appelée sur chaque nom
// trouvé (saut de ligne qui le précède, « / » qui le suit, fin de sa ligne), qui rend vrai pour arrêter. Les mots avancent
// ensemble : on saute d'emblée à la ligne du plus lointain, si bien que le coût suit le mot le plus rare. Sortie : aucune.
// Erreurs : aucune. Dépendances : LECTURES.
function parcourir(noms, mots, visiter) {
    const vus = mots.map(() => -1)
    for (let d = 0, lus = 0; lus < LECTURES; lus++) {
        let loin = d
        for (let k = 0; k < mots.length; k++) {
            if (vus[k] < d && (vus[k] = noms.indexOf(mots[k], d)) < 0) return
            if (vus[k] > loin) loin = vus[k]
        }
        const debut = noms.lastIndexOf("\n", loin)
        if (debut > d) { d = debut; continue }
        const barre = noms.indexOf("/", d), fin = noms.indexOf("\n", barre)
        if (loin < barre && visiter(d, barre, fin)) return  // au-delà de la barre, c'est le rang qui répond
        d = fin
    }
}

// chercher — éléments dont le nom porte la saisie.
// Entrées : liste, rendue par lire ; saisie ; n, nombre de résultats au plus ; minimum, lettres exigées (MINIMUM). Sortie : tableau de {chemin, type,
// pertinence} : 5 si le nom est la saisie même, le moins profond d'abord ; 4 si le nom commence par le premier mot de la saisie, 3 si l'un de ses mots commence par lui, 2 s'il le
// contient ; à égalité, le plus récent d'abord. Tous les mots de la saisie doivent être dans le nom. [] sous ce minimum
// de lettres. Erreurs : aucune. Dépendances : Usage.normaliser, parcourir, MINIMUM.
function chercher(liste, saisie, n, minimum = MINIMUM) {
    const mots = Usage.normaliser(saisie).split(/\s+/).filter(m => m)
    if (mots.join("").length < minimum || saisie.includes("/")) return []
    const noms = liste.noms, premier = mots[0], paliers = { 4: [], 3: [], 2: [] }
    const exacts = [], profondeur = rang => (liste.lignes[Number(rang)] || "").split("/").length
    parcourir(noms, ["\n" + mots.join(" ") + "/"], (d, barre, fin) => { exacts.push(noms.slice(barre + 1, fin)) })
    paliers[5] = exacts.sort((a, b) => profondeur(a) - profondeur(b)).slice(0, n)
    parcourir(noms, ["\n" + premier].concat(mots.slice(1)), (d, barre, fin) => {
        const rang = noms.slice(barre + 1, fin)
        return !exacts.includes(rang) && paliers[4].push(rang) === n
    })
    if (paliers[4].length < n) parcourir(noms, mots, (d, barre, fin) => {
        let i = noms.indexOf(premier, d)
        if (i === d + 1) return false  // déjà trouvé par la première passe
        while (i >= 0 && i < barre && /[a-z0-9]/.test(noms[i - 1])) i = noms.indexOf(premier, i + 1)
        const p = i >= 0 && i < barre ? 3 : 2
        if (paliers[p].length < n) paliers[p].push(noms.slice(barre + 1, fin))
        return paliers[4].length + paliers[3].length >= n
    })
    // Un parcours interrompu peut laisser des noms sans leur chemin : ils sont ignorés.
    const resultats = p => paliers[p].filter(rang => liste.lignes[Number(rang)]).map(rang => {
        const ligne = liste.lignes[Number(rang)]
        return { chemin: ligne.slice(2), type: ligne[0], pertinence: p }
    })
    return resultats(5).concat(resultats(4), resultats(3), resultats(2)).slice(0, n)
}

// Icônes par extension : noms freedesktop génériques, présents dans tout thème. Exception : « application-zip », de Breeze,
// car le dessin d'Adwaita pour « package-x-generic » a un masque que Qt peint en carré noir (L4-32).
const ICONES = {
    "application-pdf": "pdf", "image-x-generic": "png jpg jpeg gif webp svg heic avif bmp tif tiff jxl raw",
    "video-x-generic": "mp4 mkv webm mov avi", "audio-x-generic": "mp3 flac ogg opus wav m4a",
    "application-zip": "zip 7z rar tar tgz tbz tbz2 txz tzst gz xz zst bz2 deb rpm", "x-office-document": "doc docx odt rtf",
    "x-office-spreadsheet": "xls xlsx ods csv", "x-office-presentation": "ppt pptx odp",
    "text-x-script": "sh py js ts lua qml c cpp h rs go java php rb", "text-html": "html htm"
}

// icone — nom d'icône d'un élément. Entrées : chemin ; type, celui de find (« d » pour un dossier). Sortie : nom
// freedesktop, « text-x-generic » à défaut. Erreurs : aucune. Dépendances : ICONES.
function icone(chemin, type) {
    if (type === "d") return "folder"
    const ext = chemin.slice(chemin.lastIndexOf(".") + 1).toLowerCase()
    return Object.keys(ICONES).find(i => ICONES[i].split(" ").includes(ext)) || "text-x-generic"
}
