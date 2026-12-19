.pragma library

// ecrans.js — calculs purs de l'agencement des écrans (L2-102).
// Rôle : lit le relevé de Hyprland (« hyprctl monitors all -j »), calcule la clé d'un ensemble d'écrans, les tailles
// logiques, les échelles permises, l'aimantation d'un écran lâché sur le plan et le recollage après un changement de
// taille, puis met en forme l'agencement et le fichier d'état Lua (~/.local/state/dunei/ecrans.lua) que lit
// config/hypr/modules/agencement.lua. Aucune fonction ne touche au système ni ne mute ses entrées.
// Un écran est { nom, description, modele, cle, modes: [{ l, h, f }], mode: { l, h, f }, x, y, echelle, rotation, allume,
// interne } : l et h en pixels, f en Hz au centième, x et y en pixels logiques, rotation la transform 0 à 3 de Hyprland.
// Un agencement est { [cle]: { mode: "LxH@F", x, y, echelle, rotation, allume } }.
// Dépendances : aucune.

// Échelles proposées par la page, de 100 à 200 %.
var ECHELLES = [1, 1.25, 1.5, 1.75, 2]
// Chevauchement minimal, en pixels logiques, sur le côté commun de deux écrans attenants.
var MARGE = 64
// Distance, en pixels logiques, sous laquelle un écran lâché se cale au début, au centre ou à la fin de son voisin.
var SEUIL = 48
// Connecteurs des dalles intégrées, ceux de config/hypr/modules/couvercle.lua.
var INTERNE = /^(eDP|LVDS|DSI)/

// centieme — arrondit une fréquence au centième. Entrée : f, en Hz. Sortie : nombre. Erreurs : aucune.
// Dépendances : aucune.
function centieme(f) { return Math.round(f * 100) / 100 }

// copier — copie profonde d'une valeur JSON. Entrée : v. Sortie : la copie. Erreurs : aucune. Dépendances : JSON.
function copier(v) { return v === undefined ? v : JSON.parse(JSON.stringify(v)) }

// sorties — écrans d'un relevé de Hyprland.
// Entrée : json, la sortie de « hyprctl monitors all -j ». Sortie : liste d'écrans, triée par x puis y, modes sans
// doublon, clé calculée (description, ou nom de sortie sans description ; « <description> (<sortie>) » quand deux
// écrans partagent une description). Un écran éteint relevé sans taille prend son premier mode, et sans échelle, 100 %.
// Erreurs : SyntaxError si le JSON est invalide. Dépendances : centieme.
function sorties(json) {
    var brut = JSON.parse(json)
    var ecrans = brut.map(function (m) {
        var vus = {}, modes = []
        ;(m.availableModes || []).forEach(function (t) {
            var r = /^(\d+)x(\d+)@([\d.]+)Hz$/.exec(t)
            if (!r || vus[t]) return
            vus[t] = true
            modes.push({ l: +r[1], h: +r[2], f: centieme(+r[3]) })
        })
        var mode = m.width && m.height || !modes.length ? { l: m.width, h: m.height, f: centieme(m.refreshRate) }
                                                        : copier(modes[0])
        return { nom: m.name, description: m.description || "", modele: m.model || "", cle: m.description || m.name,
                 modes: modes, mode: mode, x: m.x, y: m.y, echelle: m.scale > 0 ? m.scale : 1,
                 rotation: m.transform % 4, allume: !m.disabled, interne: INTERNE.test(m.name) }
    })
    ecrans.forEach(function (e) {
        if (e.description && ecrans.filter(function (o) { return o.description === e.description }).length > 1)
            e.cle = e.description + " (" + e.nom + ")"
    })
    return ecrans.sort(function (a, b) { return a.x - b.x || a.y - b.y })
}

// cleEnsemble — clé d'un ensemble d'écrans dans le fichier d'état. Entrée : ecrans. Sortie : les clés triées,
// jointes par « | ». Erreurs : aucune. Dépendances : aucune.
function cleEnsemble(ecrans) {
    return ecrans.map(function (e) { return e.cle }).sort().join("|")
}

// libelle — nom lisible d'un écran. Entrées : e, un écran ; interne, le nom donné à la dalle intégrée. Sortie : interne,
// le modèle d'un écran externe, ou sa sortie quand le modèle manque ou n'est qu'un code hexadécimal.
// Erreurs : aucune. Dépendances : aucune.
function libelle(e, interne) {
    return e.interne ? interne : e.modele && !/^0x/i.test(e.modele) ? e.modele : e.nom
}

// resolutions — résolutions offertes par un écran, sans doublon, dans l'ordre du relevé : la première est la native. Celle
// en service y est ajoutée si le relevé ne la donne pas. Entrée : e, un écran. Sortie : [{ l, h }]. Erreurs : aucune.
// Dépendances : aucune.
function resolutions(e) {
    return e.modes.concat([e.mode]).filter(function (m, i, t) {
        return t.findIndex(function (o) { return o.l === m.l && o.h === m.h }) === i
    }).map(function (m) { return { l: m.l, h: m.h } })
}

// frequences — fréquences offertes par un écran à sa résolution en service, sans doublon, dans l'ordre du relevé ; celle
// en service y est ajoutée si le relevé ne la donne pas. Entrée : e, un écran. Sortie : liste de Hz. Erreurs : aucune.
// Dépendances : aucune.
function frequences(e) {
    return e.modes.concat([e.mode]).filter(function (m) { return m.l === e.mode.l && m.h === e.mode.h })
        .map(function (m) { return m.f }).filter(function (f, i, t) { return t.indexOf(f) === i })
}

// hertz — fréquence écrite à la française : entière quand elle l'est, sinon à la virgule. Entrée : f, en Hz.
// Sortie : « 60 » ou « 59,95 ». Erreurs : aucune. Dépendances : aucune.
function hertz(f) { return String(f).replace(".", ",") }

// tailleLogique — taille d'un écran en pixels logiques. Entrée : e, un écran. Sortie : { l, h }, arrondis, échangés
// pour une rotation de 90° ou 270°. Erreurs : aucune. Dépendances : aucune.
function tailleLogique(e) {
    var l = Math.round(e.mode.l / e.echelle), h = Math.round(e.mode.h / e.echelle)
    return e.rotation % 2 ? { l: h, h: l } : { l: l, h: h }
}

// echellesPermises — échelles de ECHELLES que Hyprland accepte pour une résolution : la largeur et la hauteur divisées
// par l'échelle tombent sur des entiers. Entrées : l, h, en pixels. Sortie : liste croissante. Erreurs : aucune.
// Dépendances : ECHELLES.
function echellesPermises(l, h) {
    var entier = function (v) { return Math.abs(v - Math.round(v)) < 1e-6 }
    return ECHELLES.filter(function (e) { return entier(l / e) && entier(h / e) })
}

// echelleProche — échelle permise la plus proche d'une échelle donnée, la plus petite à égalité.
// Entrées : echelle ; permises, liste croissante non vide. Sortie : nombre. Erreurs : aucune. Dépendances : aucune.
function echelleProche(echelle, permises) {
    return permises.reduce(function (m, p) { return Math.abs(p - echelle) < Math.abs(m - echelle) ? p : m })
}

// rectangle — rectangle logique d'un écran. Entrée : e. Sortie : { x, y, l, h }. Erreurs : aucune.
// Dépendances : tailleLogique.
function rectangle(e) {
    var t = tailleLogique(e)
    return { x: e.x, y: e.y, l: t.l, h: t.h }
}

// placer — rectangles des écrans sur le plan : les écrans allumés à leur place, les éteints rangés à droite de
// l'ensemble, détachés d'une MARGE et calés en haut, puisqu'ils ne comptent pas dans l'agencement et qu'un écran
// rallumé revient de ce côté. Entrée : ecrans. Sortie : { <nom>: { x, y, l, h } }, en pixels logiques.
// Erreurs : aucune. Dépendances : rectangle, MARGE.
function placer(ecrans) {
    var r = {}, allumes = ecrans.filter(function (e) { return e.allume }).map(function (e) { return r[e.nom] = rectangle(e) })
    var droite = allumes.length ? Math.max.apply(null, allumes.map(function (o) { return o.x + o.l })) + MARGE : 0
    var haut = allumes.length ? Math.min.apply(null, allumes.map(function (o) { return o.y })) : 0
    ecrans.forEach(function (e) {
        if (e.allume) return
        var t = tailleLogique(e)
        r[e.nom] = { x: droite, y: haut, l: t.l, h: t.h }
        droite += t.l + MARGE
    })
    return r
}

// cadrer — échelle et décalage qui centrent des rectangles dans une zone.
// Entrées : rects, la sortie de placer ; largeur et hauteur de la zone ; part, [largeur, hauteur], la part de la zone
// que l'ensemble tient au plus ; maximum, l'échelle à ne pas dépasser. Sortie : { k, ox, oy } : un point logique x
// se pose en ox + x * k. Erreurs : aucune ; sans rectangle ou dans une zone nulle, { k: 0, ox: 0, oy: 0 }.
// Dépendances : aucune.
function cadrer(rects, largeur, hauteur, part, maximum) {
    var l = Object.keys(rects).map(function (n) { return rects[n] })
    if (!l.length || largeur <= 0 || hauteur <= 0) return { k: 0, ox: 0, oy: 0 }
    var x = Math.min.apply(null, l.map(function (o) { return o.x })), y = Math.min.apply(null, l.map(function (o) { return o.y }))
    var w = Math.max.apply(null, l.map(function (o) { return o.x + o.l })) - x
    var h = Math.max.apply(null, l.map(function (o) { return o.y + o.h })) - y
    var k = Math.min(largeur * part[0] / w, hauteur * part[1] / h, maximum)
    return { k: k, ox: (largeur - w * k) / 2 - x * k, oy: (hauteur - h * k) / 2 - y * k }
}

// recouvrent — dit si deux rectangles ont une aire commune. Entrées : a, b. Sortie : booléen. Erreurs : aucune.
// Dépendances : aucune.
function recouvrent(a, b) {
    return a.x < b.x + b.l && b.x < a.x + a.l && a.y < b.y + b.h && b.y < a.y + a.h
}

// touchent — dit si deux rectangles partagent un bord d'au moins un pixel. Entrées : a, b. Sortie : booléen.
// Erreurs : aucune. Dépendances : aucune.
function touchent(a, b) {
    var cote = (a.x + a.l === b.x || b.x + b.l === a.x) && Math.min(a.y + a.h, b.y + b.h) > Math.max(a.y, b.y)
    var dessus = (a.y + a.h === b.y || b.y + b.h === a.y) && Math.min(a.x + a.l, b.x + b.l) > Math.max(a.x, b.x)
    return cote || dessus
}

// libre — coordonnée le long du côté commun : calée au début, au centre ou à la fin du voisin si l'une est à moins de
// SEUIL, sinon gardée et bornée pour chevaucher le voisin d'au moins MARGE.
// Entrées : v, la coordonnée lâchée ; debut et longueur, ceux du voisin sur cet axe ; taille, celle de l'écran posé.
// Sortie : entier. Erreurs : aucune. Dépendances : SEUIL, MARGE.
function libre(v, debut, longueur, taille) {
    var cales = [debut, debut + Math.round((longueur - taille) / 2), debut + longueur - taille]
    var proche = cales.reduce(function (m, c) { return Math.abs(c - v) < Math.abs(m - v) ? c : m })
    if (Math.abs(proche - v) < SEUIL) return proche
    var marge = Math.min(MARGE, taille, longueur)
    return Math.round(Math.max(debut - taille + marge, Math.min(debut + longueur - marge, v)))
}

// normaliser — ramène l'ensemble des écrans allumés pour que son coin haut gauche soit en 0,0.
// Entrée : ecrans. Sortie : nouvelle liste, le même décalage appliqué à tous. Erreurs : aucune.
// Dépendances : copier.
function normaliser(ecrans) {
    var r = copier(ecrans), allumes = r.filter(function (e) { return e.allume })
    if (!allumes.length) return r
    var dx = Math.min.apply(null, allumes.map(function (e) { return e.x }))
    var dy = Math.min.apply(null, allumes.map(function (e) { return e.y }))
    r.forEach(function (e) { e.x -= dx; e.y -= dy })
    return r
}

// poser — position d'un écran lâché contre les écrans posés : contre le côté le plus proche du point lâché, sans
// recouvrir aucun d'eux ; à droite de l'ensemble, calé en haut, si aucun côté ne convient ; inchangée sans voisin.
// Entrées : e, l'écran ; x, y, le point lâché ; poses, les écrans allumés déjà en place. Sortie : { x, y }.
// Erreurs : aucune. Dépendances : rectangle, libre, recouvrent.
function poser(e, x, y, poses) {
    if (!poses.length) return { x: x, y: y }
    var t = tailleLogique(e), rects = poses.map(rectangle), meilleur = null
    rects.forEach(function (o) {
        var candidats = [
            { x: o.x - t.l, y: libre(y, o.y, o.h, t.h) }, { x: o.x + o.l, y: libre(y, o.y, o.h, t.h) },
            { x: libre(x, o.x, o.l, t.l), y: o.y - t.h }, { x: libre(x, o.x, o.l, t.l), y: o.y + o.h }]
        candidats.forEach(function (c) {
            var r = { x: c.x, y: c.y, l: t.l, h: t.h }
            if (rects.some(function (p) { return recouvrent(r, p) })) return
            c.d = Math.hypot(c.x - x, c.y - y)
            if (!meilleur || c.d < meilleur.d) meilleur = c
        })
    })
    if (meilleur) return { x: meilleur.x, y: meilleur.y }
    return { x: Math.max.apply(null, rects.map(function (o) { return o.x + o.l })),
             y: Math.min.apply(null, rects.map(function (o) { return o.y })) }
}

// aimanter — pose un écran lâché sur le plan contre le côté le plus proche d'un autre écran allumé, rattache ceux que
// son départ a détachés, puis ramène l'ensemble en 0,0. Entrées : ecrans ; nom, la sortie lâchée ; x, y, le point lâché
// en pixels logiques. Sortie : nouvelle liste. Erreurs : aucune ; un nom inconnu rend la liste recollée.
// Dépendances : poser, recoller.
function aimanter(ecrans, nom, x, y) {
    var r = copier(ecrans), e = r.find(function (o) { return o.nom === nom })
    if (e) {
        var p = poser(e, x, y, r.filter(function (o) { return o !== e && o.allume }))
        e.x = p.x
        e.y = p.y
    }
    return recoller(r, nom)
}

// recoller — après un changement de taille, de place ou d'allumage, garde en place tout ce qui tient à l'ancre, de proche
// en proche et sans recouvrement, et repose contre l'ensemble chaque écran allumé qui en est détaché ou le recouvre ;
// puis ramène l'ensemble en 0,0. Un écran rallumé loin de tout se pose ainsi contre le côté le plus proche, à droite de
// l'ensemble s'il était à droite. Entrées : ecrans ; ancre, la sortie qui ne bouge pas, le premier écran allumé dans
// l'ordre (x, y) sans elle. Sortie : nouvelle liste. Erreurs : aucune. Dépendances : poser, rectangle, recouvrent,
// touchent, normaliser.
function recoller(ecrans, ancre) {
    var r = copier(ecrans), poses = []
    var reste = r.filter(function (e) { return e.allume }).sort(function (a, b) {
        return (b.nom === ancre) - (a.nom === ancre) || a.x - b.x || a.y - b.y
    })
    while (reste.length) {
        var rects = poses.map(rectangle)
        var i = poses.length ? reste.findIndex(function (e) {
            var moi = rectangle(e)
            return rects.some(function (p) { return touchent(moi, p) }) && !rects.some(function (p) { return recouvrent(moi, p) })
        }) : 0
        var e = reste.splice(Math.max(i, 0), 1)[0]
        if (i < 0) {
            var p = poser(e, e.x, e.y, poses)
            e.x = p.x
            e.y = p.y
        }
        poses.push(e)
    }
    return normaliser(r)
}

// deplier — écrans tels qu'ils seront capot ouvert : l'écran interne, que le couvercle a éteint, reprend sa géométrie
// enregistrée, ou reste à sa place présente, allumé. Sans cela, un changement capot fermé placerait les autres écrans sur
// le sien, et le couvercle s'écrirait comme une extinction voulue. Entrées : ecrans ; capotFerme ; confirme, l'agencement
// enregistré de l'ensemble ({} s'il n'y en a pas). Sortie : nouvelle liste, pareille capot ouvert. Erreurs : aucune ; une
// entrée enregistrée sans mode lisible est ignorée. Dépendances : copier, lireMode.
function deplier(ecrans, capotFerme, confirme) {
    var r = copier(ecrans)
    if (capotFerme) r.filter(function (e) { return e.interne }).forEach(function (e) {
        var c = confirme && confirme[e.cle], m = c && lireMode(c.mode)
        e.allume = !(m && c.allume === false)
        if (!m) return
        e.mode = m
        e.x = c.x
        e.y = c.y
        e.echelle = c.echelle
        e.rotation = c.rotation
    })
    return r
}

// lireMode — lit un mode au format de Hyprland. Entrée : texte, « LxH@F ». Sortie : { l, h, f }, ou null s'il n'en est pas
// un. Erreurs : aucune. Dépendances : aucune.
function lireMode(texte) {
    var m = /^(\d+)x(\d+)@([\d.]+)$/.exec(String(texte))
    return m ? { l: +m[1], h: +m[2], f: +m[3] } : null
}

// texteMode — mode d'un écran au format de Hyprland. Entrée : m, { l, h, f }. Sortie : « LxH@F », F entier s'il l'est,
// au centième sinon. Erreurs : aucune. Dépendances : centieme.
function texteMode(m) {
    return m.l + "x" + m.h + "@" + centieme(m.f)
}

// agencement — agencement à enregistrer pour un ensemble d'écrans. Entrée : ecrans, dépliés (voir deplier).
// Sortie : agencement par clé. Erreurs : aucune. Dépendances : texteMode.
function agencement(ecrans) {
    var a = {}
    ecrans.forEach(function (e) {
        a[e.cle] = { mode: texteMode(e.mode), x: e.x, y: e.y, echelle: e.echelle, rotation: e.rotation, allume: e.allume }
    })
    return a
}

// chaineLua — chaîne Lua entre guillemets. Entrée : s. Sortie : texte, barres obliques inverses, guillemets et fins
// de ligne échappés. Erreurs : aucune. Dépendances : aucune.
function chaineLua(s) {
    return '"' + String(s).replace(/\\/g, "\\\\").replace(/"/g, '\\"').replace(/\n/g, "\\n") + '"'
}

// versLua — met une valeur JSON en texte de données Lua, que loadfile lit dans un environnement vide.
// Entrée : v, objet, chaîne, nombre ou booléen (pas de tableau ni de null). Sortie : « return <table> », clés triées,
// indentées de deux espaces. Erreurs : TypeError pour une valeur non prise en charge. Dépendances : chaineLua.
function versLua(v) {
    var ecrire = function (x, retrait) {
        if (typeof x === "string") return chaineLua(x)
        if (typeof x === "number" && isFinite(x)) return String(x)
        if (typeof x === "boolean") return String(x)
        if (x === null || typeof x !== "object" || Array.isArray(x)) throw new TypeError("valeur non prise en charge")
        var cles = Object.keys(x).sort()
        if (!cles.length) return "{}"
        var dedans = retrait + "  "
        return "{\n" + cles.map(function (k) {
            var cle = /^[A-Za-z_][A-Za-z0-9_]*$/.test(k) ? k : "[" + chaineLua(k) + "]"
            return dedans + cle + " = " + ecrire(x[k], dedans) + ","
        }).join("\n") + "\n" + retrait + "}"
    }
    return "return " + ecrire(v, "") + "\n"
}

// depuisLua — lit le texte de données Lua écrit par versLua : « return », tables à clés nommées ou entre crochets,
// chaînes entre guillemets, nombres, true et false, séparateurs « , » et « ; ».
// Entrée : texte. Sortie : la valeur, ou null pour tout autre texte (appel, expression, texte tronqué ou en trop).
// Erreurs : aucune. Dépendances : aucune.
function depuisLua(texte) {
    var i = 0, s = String(texte)
    var blanc = function () { while (i < s.length && /\s/.test(s[i])) i++ }
    var lire = function (motif) {
        blanc()
        motif.lastIndex = i
        var r = motif.exec(s)
        if (!r) return null
        i = motif.lastIndex
        return r
    }
    var chaine = function () {
        var r = lire(/"((?:[^"\\\n]|\\[\\"n])*)"/y)
        if (!r) throw 0
        return r[1].replace(/\\([\\"n])/g, function (_, c) { return c === "n" ? "\n" : c })
    }
    var table
    var valeur = function () {
        blanc()
        if (s[i] === "{") return table()
        if (s[i] === '"') return chaine()
        var r = lire(/(-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?|true|false)(?![\w.(])/y)
        if (!r) throw 0
        return r[1] === "true" ? true : r[1] === "false" ? false : Number(r[1])
    }
    table = function () {
        i++
        var t = {}
        for (;;) {
            blanc()
            if (s[i] === "}") { i++; return t }
            var cle
            if (s[i] === "[") {
                i++
                blanc()
                cle = chaine()
                if (!lire(/\]/y)) throw 0
            } else {
                var r = lire(/[A-Za-z_][A-Za-z0-9_]*/y)
                if (!r) throw 0
                cle = r[0]
            }
            if (!lire(/=/y)) throw 0
            t[cle] = valeur()
            blanc()
            if (s[i] === "," || s[i] === ";") i++
            else if (s[i] !== "}") throw 0
        }
    }
    try {
        if (!lire(/return\b/y)) return null
        blanc()
        if (s[i] !== "{") return null
        var v = table()
        blanc()
        return i === s.length ? v : null
    } catch (e) {
        return null
    }
}

// reconnu — dit si une valeur lue est un fichier d'état que fusionner sait compléter. Entrée : fichier, la valeur lue.
// Sortie : booléen. Erreurs : aucune. Dépendances : aucune.
function reconnu(fichier) {
    return !!fichier && fichier.version === 1 && !!fichier.ensembles && typeof fichier.ensembles === "object"
}

// fusionner — fichier d'état où l'agencement d'un ensemble est posé, les autres ensembles gardés.
// Entrées : fichier, la valeur lue (null ou invalide : fichier neuf) ; cle, celle de l'ensemble ; ag, son agencement.
// Sortie : { version: 1, ensembles }. Erreurs : aucune. Dépendances : reconnu, copier.
function fusionner(fichier, cle, ag) {
    var f = reconnu(fichier) ? copier(fichier) : { version: 1, ensembles: {} }
    f.ensembles[cle] = copier(ag)
    return f
}
