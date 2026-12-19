import QtQuick
import Quickshell
import Quickshell.Services.Pipewire
import "../Theme"
import "../Applications"
import "audio.js" as Audio

// EtatFlux — la liste vivante des flux de lecture des applications, pour la section « Applications » de la page Son
// (L2-66).
// Rôle : retient parmi les nœuds PipeWire les flux de lecture, les lie par un PwObjectTracker, écarte les flux masqués
// (audio.js, fluxMasque) et tient un modèle synchronisé d'une ligne par flux, avec le nom, l'aide et l'image tirés de
// ses propriétés. Un flux est lisible quand il est lié (ready) et non masqué ; il ne paraît qu'après une présence
// continue de Theme.son.presence comptée depuis l'instant où il l'est devenu, si bien qu'un son plus bref ne paraît
// jamais. Exception, la fenêtre d'ouverture : un flux devenu lisible pendant le premier Theme.son.presence qui suit la
// construction (ou le passage de lier à vrai) jouait déjà à l'ouverture de la page ; son arrivée est antidatée du
// délai, il paraît aussitôt, et sa ligne est marquée « initiale » pour que la page la montre sans animation d'arrivée.
// Les lignes gardent leur ordre d'arrivée. Quand un flux disparaît, sa ligne reste en place, inerte et inchangée,
// tant que la liste est figée (pointeur sur la carte, D351), puis passe « part » : ce départ est définitif (un nouveau
// gel ne la rend pas inerte), et la ligne reste au modèle jusqu'à ce que la page, sa rangée repliée, appelle retirer.
// Le modèle n'est jamais reconstruit : une ligne s'insère, change sur place ou s'ôte une à une, ce que la vue peut
// animer, là où un Repeater lié à un tableau recréerait toutes ses rangées à chaque changement. Aucun travail par
// image : le tri ne court qu'au changement de la liste des nœuds, de ready ou de properties d'un candidat, de fige,
// des jetons, et des entrées de bureau (lues de façon asynchrone : une image cherchée trop tôt se retrouve à leur
// arrivée), et à l'échéance d'une présence. Cette échéance n'est pas une période fixe : le minuteur est réglé sur le
// temps qui reste avant que le prochain flux en attente atteigne le délai, pour que des arrivées échelonnées
// paraissent chacune à l'heure ; un déclenchement précoce se replanifie de lui-même. La racine est un Scope, objet
// non visuel qui ne prend aucune place dans la mise en page qui le porte.
// Entrées : noeuds, tableau de nœuds (ceux de Pipewire.nodes par défaut ; l'essai y passe des nœuds factices qui
// portent id, name, isStream, isSink, audio, ready et properties) ; lier, vrai par défaut : faux, les candidats ne
// sont pas liés (nœuds factices) ; fige, vrai tant que le pointeur survole la carte.
// Sorties : modele, ListModel de lignes {cle (numéro de série du nœud, audio.js cleFlux), inerte, part, nom, aide, image, initiale (vrai
// pour une ligne insérée pendant la fenêtre d'ouverture)} ; nombre, compte des lignes ni « part » ni « inerte » ;
// fonctions noeud et retirer.
// Erreurs : aucune ; tant que les jetons ne sont pas lus, la liste ne change pas.
// Dépendances : Quickshell (Scope, DesktopEntries), Quickshell.Services.Pipewire (Pipewire, PwObjectTracker),
// Theme.son.presence, Applications.icone, audio.js (cleFlux, estFluxLecture, fluxMasque, nomFlux, aideFlux, iconeFlux,
// rechercheFlux, presents, ordonnerFlux).
Scope {
    id: etat

    property var noeuds: Array.from(Pipewire.nodes.values ?? [])
    property bool lier: true
    property bool fige: false
    readonly property ListModel modele: ListModel {}
    readonly property int nombre: _nombre

    // Flux de lecture, puis ceux qui sont lisibles. La seconde liaison lit ready et properties de chaque candidat :
    // un nœud qui change sur place la réévalue, comme une arrivée ou un départ.
    readonly property var _candidats: noeuds.filter(Audio.estFluxLecture)
    readonly property var _lisibles: _candidats.filter(n => n.ready && !Audio.fluxMasque(n.properties))
    // Présence minimale en ms, indéfinie tant que les jetons ne sont pas lus.
    readonly property var _delai: Theme.son?.presence
    property int _nombre: 0
    // Instant, en ms, où chaque clé lisible l'est devenue (antidaté du délai pendant la fenêtre d'ouverture).
    property var _arrivees: ({})
    // Début de la fenêtre d'ouverture, en ms : la construction, puis chaque passage de lier à vrai.
    property real _ouverture: Date.now()

    on_LisiblesChanged: trier()
    onFigeChanged: trier()
    on_DelaiChanged: trier()
    onLierChanged: if (lier) _ouverture = Date.now()
    Component.onCompleted: trier()

    // Les candidats sont liés pour que leurs propriétés, leur volume et leur sourdine soient lus.
    PwObjectTracker { objects: etat.lier ? etat._candidats : [] }

    // Échéance de la présence : relance le tri quand le prochain flux en attente atteint le délai.
    Timer { id: echeance; onTriggered: etat.trier() }

    // Entrées de bureau : une image cherchée avant leur lecture se retrouve à leur arrivée.
    Connections { target: DesktopEntries.applications; function onValuesChanged() { etat.trier() } }

    // trier — met le modèle au pas des flux lisibles : note l'arrivée des nouveaux (antidatée du délai pendant la
    // fenêtre d'ouverture), oublie les disparus, ordonne les lignes sur les flux présents depuis le délai (audio.js,
    // presents et ordonnerFlux), puis synchronise le modèle comme PageWifi.ordonner : retraits à rebours, insertions
    // (marquées « initiale » pendant la fenêtre d'ouverture), déplacements, et mise à jour sur place (set) du nom, de
    // l'aide et de l'image des lignes ni « part » ni « inerte », seulement s'ils ont changé. Planifie enfin l'échéance
    // du prochain flux en attente.
    // Entrées : aucune (_lisibles, fige, _delai, _ouverture, _arrivees, modele). Sortie : aucune ; écrit modele,
    // _nombre et _arrivees. Erreurs : aucune ; sans jetons, ne fait rien. Dépendances : audio.js (presents,
    // ordonnerFlux), details, echeance.
    function trier() {
        if (_delai === undefined) return
        const maintenant = Date.now(), ouverture = maintenant - _ouverture < _delai, vus = {}
        for (const n of _lisibles) vus[Audio.cleFlux(n)] = n
        for (const c in vus) if (!(c in _arrivees)) _arrivees[c] = ouverture ? maintenant - _delai : maintenant
        for (const c in _arrivees) if (!(c in vus)) delete _arrivees[c]
        const presents = Audio.presents(_arrivees, maintenant, _delai)
        const attentes = Object.keys(_arrivees).filter(c => !presents.includes(c))
            .map(c => _arrivees[c] + _delai - maintenant)
        if (attentes.length) { echeance.interval = Math.max(1, Math.min(...attentes)); echeance.restart() }
        const lignes = []
        for (let i = 0; i < modele.count; i++) {
            const m = modele.get(i)
            lignes.push({cle: m.cle, inerte: m.inerte, part: m.part})
        }
        const voulu = Audio.ordonnerFlux(lignes, presents, fige)
        for (let i = modele.count - 1; i >= 0; i--)
            if (!voulu.some(v => v.cle === modele.get(i).cle)) modele.remove(i)
        voulu.forEach((v, i) => {
            const ligne = v.part || v.inerte ? v : Object.assign(v, details(vus[v.cle]))
            let j = i
            while (j < modele.count && modele.get(j).cle !== v.cle) j++
            if (j === modele.count) return modele.insert(i, Object.assign(ligne, {initiale: ouverture}))
            if (j !== i) modele.move(j, i, 1)
            const m = modele.get(i)
            if (Object.keys(ligne).some(k => m[k] !== ligne[k])) modele.set(i, ligne)
        })
        _nombre = voulu.filter(v => !v.part && !v.inerte).length
    }

    // details — nom, aide et image d'une ligne, tirés des propriétés de son nœud. L'image se cherche par
    // application.icon-name, puis par l'entrée de bureau du binaire ou du nom de l'application, puis se replie sur
    // l'icône d'exécutable du thème.
    // Entrée : n, nœud lisible. Sortie : {nom, aide, image}, image étant une url d'Applications.icone. Erreurs : aucune.
    // Dépendances : audio.js (nomFlux, aideFlux, iconeFlux, rechercheFlux), DesktopEntries.heuristicLookup,
    // Applications.icone.
    function details(n) {
        const p = n.properties, recherche = Audio.rechercheFlux(p)
        return {nom: Audio.nomFlux(p, n.name), aide: Audio.aideFlux(p, n.name),
                image: Applications.icone(Audio.iconeFlux(p) || (recherche && DesktopEntries.heuristicLookup(recherche)?.icon)
                    || "application-x-executable")}
    }

    // noeud — nœud d'une ligne, pour la jauge de sa rangée. Entrée : cle (audio.js, cleFlux). Sortie : le candidat
    // de cette clé, ou null quand le flux est parti. Erreurs : aucune. Dépendances : _candidats.
    function noeud(cle) { return _candidats.find(n => Audio.cleFlux(n) === cle) ?? null }

    // retirer — ôte du modèle la ligne d'un flux parti, une fois sa rangée repliée.
    // Entrée : cle. Sortie : aucune. Erreurs : aucune ; une clé absente, ou dont la ligne n'est pas « part » (flux
    // revenu entre-temps), ne change rien. Dépendances : modele.
    function retirer(cle) {
        for (let i = 0; i < modele.count; i++) if (modele.get(i).cle === cle && modele.get(i).part) return modele.remove(i)
    }
}
