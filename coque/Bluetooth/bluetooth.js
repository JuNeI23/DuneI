.pragma library

// bluetooth.js — logique pure du popover Bluetooth (L2-14) : filtre des appareils anonymes, tri des listes, icône
// d'un type d'appareil, nom affiché, transport de l'appairage, connexion audio, index par adresse (indexer) et
// résumé de l'en-tête. Aucun accès à Quickshell : les fonctions reçoivent des valeurs simples, pour s'éprouver par
// tests/test_bluetooth.py.
// Dépendances : aucune.

// Correspondance des icônes de BlueZ (propriété Icon d'un appareil) vers les noms du thème d'icônes DuneI.
const ICONES = {
    "audio-headset": "audio-headphones", "audio-headphones": "audio-headphones", "audio-card": "audio-speakers",
    "input-mouse": "input-mouse", "input-keyboard": "input-keyboard", "input-gaming": "input-gaming",
    "phone": "phone", "computer": "computer", "audio-input-microphone": "microphone-sensitivity-high",
}

// nomAffiche — nom d'appareil sans le préfixe « LE- », « LE_ » ou « LE » que certains appareils doubles (classique et
// basse consommation) ajoutent à leur nom LE. Entrée : nom. Sortie : le nom nettoyé. Erreurs : aucune.
// Dépendances : aucune.
function nomAffiche(nom) {
    return String(nom ?? "").replace(/^LE[-_ ]/, "")
}

// transport — filtre de transport de l'appairage : « bredr » (Bluetooth classique) pour un appareil audio, dont la
// connexion audio exige une clé classique, « auto » sinon (une souris LE doit rester joignable).
// Entrée : icone, la valeur Icon de BlueZ. Sortie : « bredr » ou « auto ». Erreurs : aucune. Dépendances : aucune.
function transport(icone) {
    return String(icone ?? "").startsWith("audio-") ? "bredr" : "auto"
}

// audioPret — dit si PipeWire a le nœud audio d'un appareil : un micro (icône « audio-input-* ») par son entrée,
// « bluez_input.<adresse, deux-points en tirets bas>.<n> » ; tout autre appareil audio par sa sortie,
// « bluez_output.<…>.<n> ». Un casque en profil mains libres, qui n'a qu'une entrée, n'est donc pas prêt.
// Entrées : noms, les noms des nœuds PipeWire ; adresse ; icone, la valeur Icon de BlueZ (absente : une sortie).
// Sortie : vrai ou faux. Erreurs : aucune. Dépendances : aucune.
function audioPret(noms, adresse, icone) {
    const sens = String(icone ?? "").startsWith("audio-input-") ? "input" : "output"
    const prefixe = "bluez_" + sens + "." + String(adresse ?? "").replace(/:/g, "_") + "."
    return (noms ?? []).some(n => String(n).startsWith(prefixe))
}

// indexer — range des appareils par adresse, pour les retrouver sans parcourir la liste.
// Entrée : appareils, une liste de BluetoothDevice (ou d'objets portant « address »), entrées nulles admises.
// Sortie : un objet adresse → appareil, sans les entrées nulles ; une liste absente donne un objet vide.
// Erreurs : aucune. Dépendances : aucune.
function indexer(appareils) {
    return (appareils ?? []).filter(a => a).reduce((index, a) => {
        index[a.address] = a
        return index
    }, {})
}

// estConnecte — connexion telle que l'utilisateur l'entend : un appareil audio n'est connecté que si son audio l'est
// (une liaison LE seule, ou la liaison de l'appairage, dit « Connected » sans aucun son) ; un autre l'est dès la liaison.
// Entrées : connecte, Connected de BlueZ ; icone, la valeur Icon ; audio, audioPret pour cet appareil.
// Sortie : vrai ou faux. Erreurs : aucune. Dépendances : aucune.
function estConnecte(connecte, icone, audio) {
    return !!connecte && (!String(icone ?? "").startsWith("audio-") || !!audio)
}

// anonyme — dit si un appareil n'a pas de vrai nom : BlueZ lui donne alors son adresse, en tirets.
// Entrées : nom, le nom affiché ; adresse, l'adresse MAC. Sortie : vrai si le nom est vide ou n'est que l'adresse,
// tirets et deux-points confondus, sans tenir compte de la casse. Erreurs : aucune. Dépendances : aucune.
function anonyme(nom, adresse) {
    const norme = t => String(t ?? "").replace(/-/g, ":").toUpperCase()
    return !nom || norme(nom) === norme(adresse)
}

// trierAppareils — range les appareils dans les deux listes du popover.
// Entrées : appareils, tableau de {nom, adresse, appaire, connecte}.
// Sortie : {mes, proches}, deux tableaux d'adresses. mes : les appareils appairés, connectés d'abord, puis par nom ;
// proches : les appareils non appairés et nommés, par nom (affiché). Erreurs : aucune. Dépendances : anonyme,
// nomAffiche.
function trierAppareils(appareils) {
    const parNom = (a, b) => nomAffiche(a.nom).localeCompare(nomAffiche(b.nom), "fr")
    const mes = appareils.filter(a => a.appaire).sort((a, b) => (b.connecte - a.connecte) || parNom(a, b))
    const proches = appareils.filter(a => !a.appaire && !anonyme(a.nom, a.adresse)).sort(parNom)
    return { mes: mes.map(a => a.adresse), proches: proches.map(a => a.adresse) }
}

// iconeAppareil — nom d'icône d'un type d'appareil.
// Entrées : icone, la valeur Icon de BlueZ. Sortie : le nom du thème DuneI ; « bluetooth-active » pour tout type
// inconnu. Erreurs : aucune. Dépendances : ICONES.
function iconeAppareil(icone) {
    return ICONES[icone] ?? "bluetooth-active"
}

// resume — ligne d'état de l'en-tête du popover.
// Entrées : allume, l'état de l'adaptateur ; connecte, {nom, batterie} du premier appareil connecté, ou null ;
// batterie est une fraction de 0 à 1, ou null quand l'appareil ne la donne pas.
// Sortie : « Désactivé », « Aucun appareil connecté », le nom affiché, ou le nom suivi de « · <n> % ».
// Erreurs : aucune. Dépendances : nomAffiche.
function resume(allume, connecte) {
    if (!allume) return "Désactivé"
    if (!connecte) return "Aucun appareil connecté"
    const nom = nomAffiche(connecte.nom)
    return connecte.batterie === null || connecte.batterie === undefined ? nom
        : nom + " · " + Math.round(connecte.batterie * 100) + " %"
}
