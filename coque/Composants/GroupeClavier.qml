import QtQuick

// GroupeClavier — ensemble de contrôles voisins qui ne forment qu'un seul arrêt de tabulation (L2-32).
// Rôle : un FocusScope dont les membres (tout descendant visible et activé qui déclare « property bool dnMembre:
// true ») se parcourent aux flèches, dans l'ordre visuel (y puis x), sans boucle ; le groupe seul est
// activeFocusOnTab, ses membres ne le sont plus. Tab y entre sur le membre courant, c'est-à-dire le dernier
// qui a eu le focus (au départ, le premier à l'écran au moment de l'entrée, quel que soit l'ordre dans lequel les
// membres ont été construits), et Maj + Tab y revient de même. Un membre qui déclare « property Item
// dnSecondaire » porte une action secondaire : dans un groupe vertical, flèche droite y entre et flèche gauche en
// revient, et ↑ ou ↓ en reviennent aussi, en passant d'un seul geste au membre voisin. Un membre courant qui
// disparaît (caché, désactivé ou détruit) passe le focus au premier membre, dans l'ordre de l'écran relu au retrait,
// placé à sa place ou après elle (celui qui la prend ou qui la suit), sinon au dernier. Cette place est lue au
// retrait si l'ancien courant est encore dans le groupe (caché ou désactivé) ; détruit ou sorti du groupe, c'est la
// dernière place suivie : le groupe suit les changements de x et de y du membre courant et de ses ancêtres jusqu'au
// groupe, si bien qu'un réordonnancement (rangées qui glissent) ne l'égare pas. Un groupe qui se vide oublie son membre
// courant et sa place : rempli de nouveau, il repart du premier membre. Un groupe sans membre n'est pas un arrêt et
// Tab le saute. Le groupe ne pose aucune marque : ses membres se
// marquent eux-mêmes par leur Etat quand ils reçoivent un focus de clavier (visualFocus), si bien qu'un clic ne
// montre rien. Les flèches donnent le focus avec la raison Qt.TabFocusReason pour que visualFocus s'allume.
// Entrées : orientation, Qt.Vertical (par défaut : ↑ et ↓ parcourent, → et ← entrent dans le secondaire et en
// reviennent) ou Qt.Horizontal (← et →) ; le contenu du groupe, déclaré dans ses enfants.
// Sorties : membreCourant, le membre qui reçoit le focus à l'entrée (null sans membre) ; nombre, le nombre de
// membres visibles et activés ; entrer(), qui donne le focus au membre courant ; recenser(), qui relit les membres
// (programmé une fois par tour de boucle par demander() à chaque changement d'enfants, de visibilité ou
// d'activation ; l'ordre visuel est relu à chaque flèche).
// Erreurs : aucune ; un membre détruit sort du recensement au changement d'enfants suivant.
// Dépendances : QtQuick (FocusScope, Keys).
FocusScope {
    id: groupe

    property int orientation: Qt.Vertical
    readonly property Item membreCourant: _courant
    readonly property int nombre: _liste.length

    // État interne : membres recensés dans l'ordre visuel, membre courant et sa place dans le groupe (point {x, y},
    // suivie tant qu'il est courant ; null tant que le groupe n'a pas de membre), chaîne du membre courant et de ses
    // ancêtres reliés à cette place, éléments déjà reliés à recenser.
    property var _liste: []
    property Item _courant: null
    property var _place: null
    property var _chaine: []
    property var _suivis: new Map()
    property bool _vivant: true
    // Vrai dès qu'un membre a reçu le focus actif. Avant, le membre courant est le premier dans l'ordre de l'écran,
    // relu à chaque recensement et à l'entrée : des délégués construits de façon asynchrone (une fenêtre incubée par
    // activeAsync) arrivent dans un ordre quelconque, et le premier arrivé n'est pas toujours le premier à l'écran.
    property bool _visite: false

    implicitWidth: childrenRect.width
    implicitHeight: childrenRect.height
    activeFocusOnTab: nombre > 0
    on_CourantChanged: if (_vivant) poursuivre()

    // entrer — donne le focus au membre courant, ou au premier membre s'il n'y en a pas encore ; tant qu'aucun membre
    // n'a eu le focus, au premier membre dans l'ordre de l'écran relu à cet instant.
    // Entrées : raison, la raison du focus, Qt.TabFocusReason par défaut (le membre montre alors sa marque) ; une autre
    // raison, comme Qt.OtherFocusReason, donne le focus sans marque (ouverture à la souris d'un popover).
    // Sortie : aucune. Erreurs : aucune ; sans membre, rien. Dépendances : _courant, _liste, _visite, ordonner.
    function entrer(raison = Qt.TabFocusReason) {
        const m = _visite ? _courant ?? _liste[0] : _liste.slice().sort(ordonner)[0]
        if (m) m.forceActiveFocus(raison)
    }

    // demander — programme un seul recensement pour le tour suivant de la boucle d'événements.
    // Rôle : la construction ou la destruction d'une liste émet un changement d'enfants par délégué ; recenser à
    // chacun parcourait tout le sous-arbre autant de fois, ce qui bloquait la coque plusieurs secondes à l'ouverture
    // de la page Wi-Fi (recette de L2-32). Qt.callLater fond les demandes d'un même tour en un seul appel.
    // Entrées : aucune. Sortie : aucune. Erreurs : aucune ; rien après la destruction du groupe.
    // Dépendances : Qt.callLater, recenser, _vivant.
    function demander() { if (_vivant) Qt.callLater(recenser) }

    // relier — branche demander sur les signaux d'un élément du groupe, une seule fois par élément.
    // Entrées : item, l'élément ; membre, vrai s'il déclare dnMembre (il suit alors aussi sa visibilité, son
    // activation et son focus ; sa position n'est pas suivie ici, l'ordre visuel étant relu à chaque flèche par
    // deplacer, et seule celle du membre courant l'est, par poursuivre). Sortie : aucune. Erreurs : aucune.
    // Dépendances : _suivis, demander, relever.
    function relier(item, membre) {
        if (_suivis.has(item)) return
        const suivre = () => { if (item.activeFocus) { _courant = item; _visite = true; relever() } }
        _suivis.set(item, [membre, suivre])
        item.childrenChanged.connect(demander)
        if (!membre) return
        item.visibleChanged.connect(demander)
        item.enabledChanged.connect(demander)
        item.activeFocusChanged.connect(suivre)
        // Le secondaire n'est pas un arrêt de tabulation non plus : Tab sort du groupe, il n'y circule pas.
        if (item.dnSecondaire) item.dnSecondaire.activeFocusOnTab = false
    }

    // parcourir — rassemble les membres sous un élément, en profondeur, qu'ils soient visibles ou non.
    // Entrées : item, l'élément à explorer ; trouves, le tableau qui reçoit les membres. Sortie : aucune (trouves
    // est complété). Erreurs : aucune. Dépendances : relier.
    function parcourir(item, trouves) {
        relier(item, false)
        for (const enfant of item.children) {
            if (enfant.dnMembre === true) {
                relier(enfant, true)
                enfant.activeFocusOnTab = false
                trouves.push(enfant)
            }
            parcourir(enfant, trouves)
        }
    }

    // comparer — compare deux places dans l'ordre visuel : y d'abord (à un pixel près), puis x.
    // Entrées : pa, pb, deux points dans le repère du groupe. Sortie : un nombre négatif, nul ou positif.
    // Erreurs : aucune. Dépendances : aucune.
    function comparer(pa, pb) { return Math.abs(pa.y - pb.y) > 1 ? pa.y - pb.y : pa.x - pb.x }

    // ordonner — compare deux membres dans l'ordre visuel, par leur place dans le groupe (comparer).
    // Entrées : a, b, deux membres. Sortie : un nombre négatif, nul ou positif. Erreurs : aucune.
    // Dépendances : mapToItem, comparer.
    function ordonner(a, b) { return comparer(a.mapToItem(groupe, 0, 0), b.mapToItem(groupe, 0, 0)) }

    // relever — relève la place du membre courant dans le groupe (point {x, y}, transformations comprises).
    // Entrées : aucune. Sortie : aucune. Erreurs : aucune ; sans membre courant, _place n'est pas touchée.
    // Dépendances : mapToItem, _courant, _place.
    function relever() { if (_courant) _place = _courant.mapToItem(groupe, 0, 0) }

    // poursuivre — relie la place retenue aux déplacements du membre courant, puis la relève.
    // Rôle : un délégué de liste qui glisse (tri par les transitions move et displaced d'une ListView) ne change aucun
    // enfant et ne déclenche donc aucun recensement ; détruit ensuite, il n'a plus de place lisible. Le groupe suit
    // donc les changements de x et de y du membre courant et de chacun de ses ancêtres jusqu'au groupe, pour que _place
    // soit à jour au retrait. Un seul membre est suivi : la chaîne du précédent est déliée à chaque changement.
    // Entrées : aucune. Sortie : aucune. Erreurs : aucune ; sans membre courant (détruit ou groupe vide), la chaîne est
    // seulement déliée et _place gardée. Dépendances : lacher, relever, _courant, _chaine.
    function poursuivre() {
        lacher()
        const chaine = []
        for (let a = _courant; a && a !== groupe; a = a.parent) {
            a.xChanged.connect(relever)
            a.yChanged.connect(relever)
            chaine.push(a)
        }
        _chaine = chaine
        relever()
    }

    // lacher — délie relever de la chaîne du membre courant précédent.
    // Entrées : aucune. Sortie : aucune. Erreurs : un élément déjà détruit, dont les signaux ne se lisent plus
    // (TypeError), est ignoré ; toute autre erreur est relancée. Dépendances : relever, _chaine.
    function lacher() {
        for (const a of _chaine) {
            try {
                a.xChanged.disconnect(relever)
                a.yChanged.disconnect(relever)
            } catch (e) {
                if (!(e instanceof TypeError)) throw e
            }
        }
        _chaine = []
    }

    // recenser — relit les membres visibles et activés, dans l'ordre visuel, et garde le membre courant valide.
    // Rôle : si le membre courant a disparu, le courant devient, dans l'ordre de l'écran relu, le premier membre placé
    // à la place de l'ancien ou après elle (y puis x, à un pixel près : celui qui prend sa place ou qui la suit), sinon
    // le dernier. Cette place est la sienne, lue maintenant, s'il est encore dans le groupe (caché ou désactivé), et
    // sinon (détruit ou sorti du groupe) la dernière relevée par poursuivre ; faute de place, c'est le premier membre.
    // Sans membre, le courant, la place et la visite sont oubliés. Tant qu'aucun membre n'a eu le focus (_visite), le
    // courant est le premier membre de l'ordre relu, et il ne porte pas le focus de la portée : Tab donne alors le
    // focus au groupe, qui le passe par entrer au premier membre de l'écran à cet instant, mise en page faite. Ensuite,
    // le membre courant porte le focus de la portée, pour que Tab y entre ; si le groupe tenait le focus sans qu'aucun
    // membre ne l'ait plus (le membre vient de disparaître), le nouveau courant le reprend.
    // Entrées : aucune. Sortie : aucune. Erreurs : aucune.
    // Dépendances : parcourir, ordonner, comparer, relever, _liste, _courant, _place, _visite.
    function recenser() {
        if (!_vivant) return
        const tous = []
        parcourir(groupe, tous)
        const apres = tous.filter(m => m.visible && m.enabled).sort(ordonner)
        _liste = apres
        if (_visite && _courant && apres.includes(_courant)) { relever(); return }
        const place = !_visite ? null : tous.includes(_courant) ? _courant.mapToItem(groupe, 0, 0) : _place
        _courant = !place ? apres[0] ?? null
            : apres.find(m => comparer(m.mapToItem(groupe, 0, 0), place) >= 0) ?? apres[apres.length - 1] ?? null
        if (!_courant) { _place = null; _visite = false; return }
        const tenait = groupe.activeFocus && !apres.some(m => m.activeFocus || m.dnSecondaire?.activeFocus)
        // Poser focus sur un groupe actif lui donnerait le focus avec une autre raison : la reprise passe donc seule.
        if (tenait) _courant.forceActiveFocus(Qt.TabFocusReason)
        else if (_visite) _courant.focus = true
    }

    // deplacer — donne le focus au voisin du membre courant, sans boucle.
    // Entrée : sens, 1 vers le suivant, -1 vers le précédent. Sortie : vrai si le focus a bougé ou si le membre est
    // déjà au bout (la flèche est consommée), faux s'il n'y a pas de membre. Erreurs : aucune.
    // Dépendances : _liste, _courant, ordonner. La liste est remise dans l'ordre de l'écran avant le pas : un
    // ancêtre des membres (la rangée d'une colonne qui glisse ou se déplie) peut les avoir déplacés sans que leur
    // propre position change, si bien que le recensement n'en a rien su.
    function deplacer(sens) {
        const triee = _liste.slice().sort(ordonner)
        if (triee.some((m, k) => m !== _liste[k])) _liste = triee
        const i = _liste.indexOf(_courant)
        if (i < 0) return false
        const voisin = _liste[i + sens]
        if (voisin) voisin.forceActiveFocus(Qt.TabFocusReason)
        return true
    }

    Keys.onPressed: event => {
        // Une flèche accompagnée de Ctrl, Alt ou Méta appartient aux raccourcis, pas au groupe.
        if (event.modifiers & (Qt.ControlModifier | Qt.AltModifier | Qt.MetaModifier)) return
        const vertical = orientation === Qt.Vertical
        const sec = _courant?.dnSecondaire
        if (vertical && event.key === Qt.Key_Right && _courant?.activeFocus && sec?.visible && sec.enabled) {
            sec.forceActiveFocus(Qt.TabFocusReason)
            event.accepted = true
        } else if (vertical && event.key === Qt.Key_Left && sec?.activeFocus) {
            _courant.forceActiveFocus(Qt.TabFocusReason)
            event.accepted = true
        } else if (_courant?.activeFocus || (vertical && sec?.activeFocus)) {
            // Depuis le secondaire, ↑ et ↓ ne sont pas une impasse : le focus revient au membre, puis passe au voisin.
            const avance = event.key === (vertical ? Qt.Key_Down : Qt.Key_Right)
            const recule = event.key === (vertical ? Qt.Key_Up : Qt.Key_Left)
            if ((avance || recule) && !_courant.activeFocus) _courant.forceActiveFocus(Qt.TabFocusReason)
            event.accepted = (avance || recule) && deplacer(avance ? 1 : -1)
        }
    }

    // Entrée par Tab : la portée elle-même a reçu le focus sans qu'aucun membre ne le porte, le membre courant le
    // prend.
    // Sortie par Tab depuis le secondaire : la portée y garderait le focus, le membre courant le reprend en repos.
    onActiveFocusChanged: {
        if (activeFocus && !_liste.some(m => m.activeFocus || m.dnSecondaire?.activeFocus)) entrer()
        else if (!activeFocus && _courant?.dnSecondaire?.focus) _courant.focus = true
    }

    // delier — débranche demander et relever des éléments suivis, à la destruction du groupe : un signal tardif d'un
    // élément qui lui survit (le contenu d'un popover refermé) appellerait sinon une fonction déjà détruite
    // (ReferenceError) ; _vivant éteint aussi un recensement déjà programmé. Entrées : aucune. Sortie : aucune.
    // Erreurs : un élément déjà détruit, dont les signaux ne se lisent plus (TypeError), est ignoré ; toute autre
    // erreur est relancée. Dépendances : _suivis, demander, lacher, _vivant.
    function delier() {
        _vivant = false
        lacher()
        for (const [item, [membre, suivre]] of _suivis) {
            try {
                item.childrenChanged.disconnect(demander)
                if (!membre) continue
                item.visibleChanged.disconnect(demander)
                item.enabledChanged.disconnect(demander)
                item.activeFocusChanged.disconnect(suivre)
            } catch (e) {
                if (!(e instanceof TypeError)) throw e
            }
        }
    }

    Component.onCompleted: recenser()
    Component.onDestruction: delier()
}
