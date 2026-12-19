.pragma library

// audio.js — logique pure de l'audio (L2-12) : filtres des nœuds PipeWire, pourcentage du volume, libellé, icône et
// nature d'un appareil, garde anti-écho et construction de l'annonce de la presqu'île. Aucun accès à Quickshell : les
// fonctions reçoivent des valeurs simples, pour s'éprouver par tests/test_audio.py.
// Dépendances : aucune.

// estSortie — dit si un nœud PipeWire est une sortie audio matérielle.
// Entrée : n, nœud PipeWire (ou null). Sortie : booléen. Erreurs : aucune.
function estSortie(n) {
    return !!n && !!n.audio && n.isSink && !n.isStream
}

// estEntree — dit si un nœud PipeWire est une entrée audio matérielle.
// Entrée : n, nœud PipeWire (ou null). Sortie : booléen. Erreurs : aucune.
function estEntree(n) {
    return !!n && !!n.audio && !n.isSink && !n.isStream
}

// pourcent — convertit un volume de 0 à 1 en entier de 0 à 100.
// Entrée : v, volume (peut dépasser 1, ou être NaN ou indéfini). Sortie : entier borné à 0–100 ; 0 si non numérique.
// Erreurs : aucune.
function pourcent(v) {
    return Math.max(0, Math.min(100, Math.round(v * 100) || 0))
}

// libelle — nom affiché d'un nœud. Les appareils internes (bus PCI) que le profil UCM nomme par leur rôle prennent un
// nom français court, la description d'ALSA n'étant que le nom de la puce ; les autres gardent leur description (L2-96).
// Entrée : n, nœud PipeWire. Sortie : « Haut-parleurs », « Casque », « Écran HDMI <n> », « Micro numérique » ou « Micro
// du casque » ; sinon description, à défaut surnom, à défaut nom, à défaut chaîne vide.
// Erreurs : aucune pour un nœud défini.
function libelle(n) {
    const role = /^alsa_(output|input)\.pci-.*__(Speaker|Headphones|Headset|HDMI\d+|Mic\d*)__/.exec(n.name || "")
    if (role && role[1] === "output" && role[2] === "Speaker") return "Haut-parleurs"
    if (role && role[1] === "output" && role[2].startsWith("HDMI")) return "Écran HDMI " + role[2].slice(4)
    if (role && role[1] === "output" && role[2].startsWith("Head")) return "Casque"
    if (role && /digital microphone/i.test(n.description || "")) return "Micro numérique"
    if (role && /stereo microphone|headset/i.test(n.description || "")) return "Micro du casque"
    return n.description || n.nickname || n.name || ""
}

// iconeAppareil — nom freedesktop de l'icône d'un appareil audio, d'après son nom, son facteur de forme et sa
// description.
// Entrées : n, nœud PipeWire ; entree, vrai pour une entrée. Sortie : « audio-headphones » ou « audio-speakers » pour
// une sortie ; « audio-headset » ou « audio-input-microphone » pour une entrée. Erreurs : aucune.
function iconeAppareil(n, entree) {
    const forme = (n.properties && n.properties["device.form-factor"]) || ""
    const casque = (n.name || "").startsWith("bluez_") || /^(headphones|headset)$/.test(forme)
    if (!entree) return casque ? "audio-headphones" : "audio-speakers"
    return casque || /headset|jack|stereo microphone/i.test(n.description || "") ? "audio-headset" : "audio-input-microphone"
}

// natureAppareil — nature d'un appareil audio, montrée en aide sous son nom dans la page Son (L2-66).
// Entrées : n, nœud PipeWire ; entree, vrai pour une entrée. Sortie : « Bluetooth » pour un nœud « bluez_ » ; « USB »
// pour un nœud ALSA d'un appareil USB ; « HDMI » pour une sortie HDMI ou DisplayPort ; « Prise casque » pour un casque
// ou un micro branché sur la prise jack (icône de casque d'iconeAppareil, ou route « Headphones » ou « Headset ») ;
// sinon « Intégrés » pour une sortie (les haut-parleurs) et « Intégré » pour une entrée (le micro). Seuls le nom et la
// description sont lus : ils le sont sans que le nœud soit lié. Erreurs : aucune. Dépendances : iconeAppareil.
function natureAppareil(n, entree) {
    const nom = n.name || ""
    if (nom.startsWith("bluez_")) return "Bluetooth"
    if (/^alsa_(output|input)\.usb-/.test(nom)) return "USB"
    if (/hdmi|displayport/i.test(nom)) return "HDMI"
    if (/head(phone|set)/i.test(nom) || iconeAppareil(n, entree) !== (entree ? "audio-input-microphone" : "audio-speakers"))
        return "Prise casque"
    return entree ? "Intégré" : "Intégrés"
}

// dansGarde — dit si l'instant courant est encore dans la garde qui suit une action de l'utilisateur.
// Entrées : maintenant, finGarde, instants en millisecondes. Sortie : booléen. Erreurs : aucune.
function dansGarde(maintenant, finGarde) {
    return maintenant < finGarde
}

// annonce — construit l'annonce affichée dans la presqu'île.
// Entrées : genre, « volume », « son » (bascule de la sourdine), « micro », « sortie » ou « entree » ; sortie, entree,
// nœuds courants ; muetSortie, muetEntree, états muets ; butee, « haut » ou « bas » quand
// le volume bute (genre « volume » seul), vide sinon. Précondition : le nœud du genre (sortie pour « sortie », entree
// pour « entree ») est non nul ; les autres genres ignorent les nœuds. Sortie : { genre, appareil, texte, coupe } ; le genre « volume » porte en plus butee.
// Erreurs : libelle lève si le nœud d'un genre « sortie » ou « entree » est nul ; le choix de l'icône de seuil ou de
// micro revient à Volume.qml. Dépendances : iconeAppareil, libelle.
function annonce(genre, sortie, entree, muetSortie, muetEntree, butee = "") {
    if (genre === "micro") return { genre, appareil: "", texte: muetEntree ? "Micro coupé" : "Micro actif", coupe: muetEntree }
    if (genre === "son") return { genre, appareil: "", texte: muetSortie ? "Coupé" : "Son actif", coupe: muetSortie }
    if (genre === "volume") return { genre, appareil: "", texte: "", coupe: muetSortie, butee }
    const n = genre === "sortie" ? sortie : entree
    return { genre, appareil: iconeAppareil(n, genre === "entree"), texte: libelle(n), coupe: false }
}

// fusionner — dit si une annonce doit se fondre dans l'annonce de sortie qui la précède : quand sortie et entrée
// changent vers le même appareil dans la seconde, seul le message de la sortie est montré (spec, décision 14).
// Entrées : genre, genre de l'annonce candidate ; derniereSortieMs, instant de la dernière annonce de sortie ;
// maintenant, instant courant, en millisecondes. Sortie : vrai si l'annonce est une entrée survenue moins de 1000 ms
// après une annonce de sortie. Erreurs : aucune.
function fusionner(genre, derniereSortieMs, maintenant) {
    return genre === "entree" && maintenant - derniereSortieMs < 1000
}

// cleFlux — clé d'un flux dans la liste des applications. PipeWire réemploie l'id d'un nœud disparu, jamais son numéro
// de série : la clé en est tirée, pour qu'une rangée gardée inerte ne revive pas avec une autre application (L2-96).
// Entrée : n, nœud PipeWire. Sortie : « s » suivi de object.serial, à défaut l'id, en chaîne. Erreurs : aucune.
function cleFlux(n) {
    const serie = n.properties?.["object.serial"]
    return serie ? "s" + serie : String(n.id)
}

// estFluxLecture — dit si un nœud PipeWire est le flux de lecture d'une application.
// Entrée : n, nœud PipeWire. Sortie : booléen. Erreurs : aucune.
function estFluxLecture(n) {
    return n.isStream && n.isSink && !!n.audio
}

// fluxMasque — dit si un flux de lecture doit rester caché de la liste des applications : la coque elle-même, les
// flux de surveillance ou de gestion, les nœuds virtuels ou liés en groupe, et les sons d'événement ou de notification.
// Entrée : p, table « properties » du nœud, ou null tant qu'elle n'est pas liée (traitée comme vide). Sortie : booléen.
// Erreurs : aucune.
function fluxMasque(p) {
    p = p || {}
    return p["application.name"] === "DuneI" || String(p["stream.monitor"]) === "true"
        || ["Monitor", "Manager"].includes(p["media.category"]) || "node.link-group" in p
        || String(p["node.virtual"]) === "true" || ["event", "notification"].includes((p["media.role"] || "").toLowerCase())
}

// nomFlux — nom affiché d'un flux de lecture.
// Entrées : p, table « properties » du nœud (null toléré, traité comme vide) ; nomNoeud, nom du nœud, repli. Sortie : nom de l'application, à défaut
// nomNoeud. Erreurs : aucune.
function nomFlux(p, nomNoeud) {
    return (p || {})["application.name"] || nomNoeud
}

// Titres génériques, en minuscules, qui n'apprennent rien sur ce que joue un flux.
const GENERIQUES = ["playback", "audiostream", "audio stream", "audio-stream", "media stream", "stream"]

// aideFlux — précision affichée sous le nom d'un flux : le titre du média qu'il joue.
// Entrées : p, table « properties » du nœud (null toléré, traité comme vide) ; nomNoeud, nom du nœud. Sortie : « media.name », ou chaîne vide quand il
// est absent, égal au nom affiché ou générique. Erreurs : aucune. Dépendances : nomFlux, GENERIQUES.
function aideFlux(p, nomNoeud) {
    const titre = (p || {})["media.name"] || ""
    return !titre || titre === nomFlux(p, nomNoeud) || GENERIQUES.includes(titre.trim().toLowerCase()) ? "" : titre
}

// iconeFlux — nom freedesktop de l'icône d'un flux.
// Entrée : p, table « properties » du nœud (null toléré, traité comme vide). Sortie : « application.icon-name », ou chaîne vide. Erreurs : aucune.
function iconeFlux(p) {
    return (p || {})["application.icon-name"] || ""
}

// rechercheFlux — clé de recherche d'une entrée de bureau pour un flux.
// Entrée : p, table « properties » du nœud (null toléré, traité comme vide). Sortie : binaire du processus, à défaut nom de l'application, à défaut
// chaîne vide. Erreurs : aucune.
function rechercheFlux(p) {
    p = p || {}
    return p["application.process.binary"] || p["application.name"] || ""
}

// estMicroBluetooth — dit si un nœud est un micro Bluetooth, dont l'écoute de niveau est proscrite (elle ne rend jamais
// de niveau). Une sortie Bluetooth (« bluez_output ») s'écoute comme toute autre.
// Entrée : n, nœud PipeWire (ou null). Sortie : booléen, vrai quand le nom commence par « bluez_input ». Erreurs : aucune.
function estMicroBluetooth(n) {
    return !!n && (n.name || "").startsWith("bluez_input")
}

// positionNiveau — position de 0 à 1 d'une crête sur une jauge graduée en décibels.
// Entrées : crete, crête de Quickshell (racine cubique de l'amplitude, d'où le facteur 60) ; plancherDb, décibels
// négatifs au pied de la jauge. Sortie : réel borné à 0–1 ; 0 pour une crête nulle, négative ou qui n'est pas un
// nombre fini, et pour un plancher nul, positif ou absent, qui ne gradue rien. Erreurs : aucune.
function positionNiveau(crete, plancherDb) {
    return !Number.isFinite(crete) || crete <= 0 || !(plancherDb < 0) ? 0
        : Math.max(0, Math.min(1, (60 * Math.log10(crete) - plancherDb) / -plancherDb))
}

// retomber — fait redescendre linéairement une valeur vers sa cible, et la fait monter d'un bond.
// Entrées : valeur, valeur courante ; cible, valeur visée ; ecouleMs, temps écoulé depuis l'image précédente ;
// dureeMs, durée d'une chute complète de 1 à 0. Sortie : nouvelle valeur ; la cible si elle est au moins égale à la
// valeur ou si la durée est nulle. Erreurs : aucune.
function retomber(valeur, cible, ecouleMs, dureeMs) {
    return cible >= valeur || dureeMs <= 0 ? cible : Math.max(cible, valeur - ecouleMs / dureeMs)
}

// presents — clés dont la présence dure depuis assez longtemps pour être montrées.
// Entrées : arrivees, table { clé : instant d'arrivée en ms } ; maintenant, instant courant ; delai, présence minimale
// en ms. Sortie : clés triées par instant d'arrivée. Erreurs : aucune.
function presents(arrivees, maintenant, delai) {
    return Object.keys(arrivees).filter(c => maintenant - arrivees[c] >= delai).sort((a, b) => arrivees[a] - arrivees[b])
}

// fluxCaches — nombre de flux que la carte Applications de la page Son cache derrière « Afficher les N autres… ».
// La carte ne replie que deux flux ou plus : un seul flux de trop est montré, jamais « Afficher les 1 autres… ».
// Entrées : nombre, flux de la carte ; limite, rangées montrées d'emblée (reglages.networksShown). Sortie : entier,
// nombre - limite à partir de deux flux cachés, 0 sinon. Erreurs : aucune.
function fluxCaches(nombre, limite) {
    return nombre - limite >= 2 ? nombre - limite : 0
}

// ordonnerFlux — met à jour l'ordre des lignes de la liste des flux : les lignes existantes gardent leur place, les
// nouvelles s'ajoutent à la fin, celles qui disparaissent partent ou, liste figée, restent inertes. Le départ est
// définitif : une ligne déjà « part » le reste même si la liste est de nouveau figée, car sa rangée se replie déjà.
// Entrées : lignes, [{ cle, inerte, part }] courantes ; visibles, clés présentes, dans l'ordre ; fige, vrai pour garder
// les lignes disparues. Sortie : nouvelles lignes ; seule une ligne revenue dans visibles perd « inerte » et « part ».
// Erreurs : aucune.
function ordonnerFlux(lignes, visibles, fige) {
    const connues = lignes.map(l => l.cle)
    return lignes.map(l => {
        const absente = !visibles.includes(l.cle)
        return { cle: l.cle, inerte: absente && fige && !l.part, part: absente && (!fige || !!l.part) }
    }).concat(visibles.filter(c => !connues.includes(c)).map(c => ({ cle: c, inerte: false, part: false })))
}
