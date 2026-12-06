import QtQuick
import "../Theme"
import "../Composants"
import "../Composants/forme.js" as Forme

// CadrePopovers — cadre de verre unique des popovers de la barre et contenu de chacun (L2-06, L2-56).
// Rôle : partie visuelle et logique de HotePopovers, séparée de la fenêtre de calque pour se charger aussi sous la
// plateforme offscreen des coques d'essai. Trois ressorts au même réglage (bord gauche, bord droit, hauteur)
// décrivent le cadre : il naît de l'icône, y retourne, et passe d'un popover à l'autre sans se refermer. Le verre
// n'est jamais estompé, hors mouvement réduit.
// Le contenu de chaque Overlay est construit une fois pour toutes, de façon asynchrone, et reste fixe sur l'écran : le
// cadre le découvre sans le déplacer. Seule exception : tant qu'un popover est affiché, si son ancre se déplace (icône
// tierce décalée par une arrivée, L2-15), le cadre et son contenu la suivent ensemble au ressort « overlay ». Mouvement
// réduit (Theme.mouvementReduit, figé par MouvementFige : une sortie se termine dans le mode où elle a commencé, même
// si la préférence change entre-temps) : le cadre paraît à sa forme finale (ses ressorts, de déplacement, se posent
// aussitôt) et s'efface ou apparaît par un fondu court de tout le cadre, au ressort `reduced` ; il garde sa forme
// pendant le fondu de sortie, puis se replie sur l'icône. Le verre n'est alors estompé que pendant ce fondu :
// sous le seuil ignore_alpha du calque, le flou s'éteint (seule exception à la règle du verre, bible ch. 6), et le
// cadre à pleine opacité retrouve son flou. Au passage, le cadre se pose à la nouvelle forme et les contenus se
// croisent en fondu court. En mouvement normal, l'ancien contenu s'efface aussitôt, le nouveau attend la part
// motion.popover.passage_content_at du trajet et s'affiche au-dessus, et le disque de l'ancienne bascule reste plein
// jusqu'à être recouvert, sauf si le nouveau contenu n'a pas de bascule ronde pour le recouvrir (disque faux) : il
// s'efface alors avec son contenu. Un contenu fermé ne reçoit plus aucun clic, même pendant son fondu : son bouclier
// les arrête, car le désactiver (enabled) changerait la couleur de sa bascule sous les yeux. Une fois qu'il ne se voit
// plus, il est remis à neuf par reinitialiser(). Une ouverture faite avant la fin de la construction attend le contenu.
// Clavier (L2-32) : le contenu qui s'ouvre donne le focus à son premier arrêt de tabulation, sans marque (focaliser) :
// un popover ouvert à la souris ne montre aucun curseur. La première touche Tab ne fait alors que montrer le curseur
// sur ce premier arrêt (reveler), les suivantes avancent. Le premier arrêt silencieux n'agit jamais (D321, amendée le
// 2026-12-04) : la première touche parmi Tab, Maj+Tab, les flèches, Entrée et Espace ne fait que montrer le curseur ;
// les touches autres que Tab sont avalées (premiereTouche, garde), sauf les flèches d'une Liste, qui ne font que
// déplacer son curseur visible, si bien qu'un Espace ne coupe pas le son ni ne bascule la radio sous un curseur
// invisible, et qu'une flèche ne règle pas le volume ; les suivantes agissent normalement.
// Qt exécute Tab avant de livrer la touche à Keys.onTabPressed : reveler se branche donc sur ShortcutOverride, qui sert
// aussi à passer le focus à la garde, élément qui reçoit la touche à la place de l'arrêt silencieux.
// Entrées : popovers, les Overlay hébergés (heberge: true) de cette barre, liste qui peut changer en cours de vie
// (un contenu n'est construit qu'une fois, même quand d'autres arrivent ou partent), dont le contenu offre sur sa
// racine fonduContenu, fonduDisque et reinitialiser(), et peut déclarer disque, faux s'il n'a pas de bascule ronde
// (vrai par défaut) ; largeurEcran, largeur de l'écran ; hauteurBarre, hauteur de la barre, sous laquelle se tient
// le cadre.
// Sorties : courant, l'Overlay ouvert parmi popovers, ou null ; affiche, l'Overlay dont le cadre a la forme, ou null ;
// deploye, vrai tant qu'un popover est ouvert ou que le cadre n'a pas fini de se refermer ; passage, vrai tant qu'un
// nouveau contenu attend le trajet du cadre ; sens, réglage des ressorts du cadre ; cadre, l'élément du cadre, dont la
// fenêtre tire son masque de saisie.
// Erreurs : aucune ; avant le chargement des jetons, les ressorts se posent sans animation et les cotes sont nulles.
// À la destruction de ce composant, l'Overlay encore ouvert passe à faux, pour ne rester ni au registre ni sans
// fenêtre.
// Dépendances : Theme (motion, radius, space), MouvementFige, Overlays, Ressort, Surface, OmbreElevation, forme.js.
Item {
    id: racine

    property var popovers: []
    property real largeurEcran: 0
    property real hauteurBarre: 0
    readonly property alias cadre: cadre

    readonly property var courant: popovers.indexOf(Overlays.popover) >= 0 ? Overlays.popover : null
    property var affiche: null
    property var vueAffichee: null
    // Vue dont le disque reste plein pendant un passage, null hors passage : l'ancienne, ou celle qu'on rouvre en plein
    // passage. Le disque retenu s'efface avec presence si le popover se ferme avant d'être recouvert ; s'il est rouvert
    // pendant cette fermeture, tant que presence n'est pas tombée à 0, il est gardé et reprend sa pleine opacité.
    property var vueRetenue: null
    readonly property real opaciteAffichee: vueAffichee?.opaciteContenu ?? 1
    // Cadre assez haut pour se dessiner ; la stricte positivité vaut pour le repos d'avant le chargement des jetons.
    readonly property bool dessine: hauteur.value > 0 && hauteur.value >= seuil
    readonly property bool deploye: courant !== null || dessine || hauteur.moving
    readonly property string sens: affiche ? "in" : "out"
    readonly property real seuil: Theme.motion?.popover.rest_threshold_px ?? 0
    readonly property real retrait: Theme.space?.scale[0] ?? 0
    readonly property real marge: Theme.space?.scale[1] ?? 0

    // Ancre et largeur retenues à l'affichage : le cadre garde une place valide si l'ancre disparaît ensuite. Tant
    // qu'un popover est affiché, un déplacement de son ancre (une icône tierce décalée par l'arrivée d'une autre,
    // L2-15) met l'ancre retenue à jour : le cadre et le contenu la suivent au ressort « overlay », sans
    // redimensionner le calque.
    property real ancreX: 0
    // Somme des abscisses de l'ancre et de ses parents, lue pour ses seules dépendances : elle change quand l'ancre
    // bouge dans sa fenêtre, ce que mapToItem, appel impératif, ne signale pas. La lecture est remise à la fin du tour
    // (Qt.callLater, qui fusionne les appels) : pendant une arrivée ou un départ, la RowLayout de droite et celle qui
    // la contient se recalculent l'une après l'autre, et l'ancre d'un popover fixe (le son, la batterie) passe par des
    // abscisses transitoires, à quelques pixels de sa place, qui feraient trembler le cadre ; seule la place finale,
    // une fois les deux mises en page posées, est suivie.
    readonly property real ancreVive: affiche?.ancre ? abscisseVive(affiche.ancre) : 0
    onAncreViveChanged: Qt.callLater(suivreAncre)
    property real ancreL: 0
    property real largeurOuverte: 0
    readonly property real hauteurOuverte: vueAffichee?.item ? vueAffichee.item.implicitHeight + 2 * retrait : 0
    // Mode de mouvement du cadre : suit la préférence tant qu'un popover est affiché, puis reste figé jusqu'à la fin de
    // la sortie (MouvementFige).
    MouvementFige { id: mode; actif: racine.affiche !== null }
    // Mouvement réduit : le cadre reste à sa forme ouverte tant que son fondu de sortie n'est pas terminé.
    readonly property bool tenu: affiche !== null || (mode.reduit && presence.value > 0)
    readonly property var visee: Forme.cibles(tenu, ancreX, ancreL, largeurOuverte, hauteurOuverte,
                                              largeurEcran, marge)

    // Passage : la distance restante ne dépend pas de passage, que sa notification écrit ; elle ne varie que pendant un
    // mouvement, donc rien ne se calcule au repos.
    property bool passage: false
    property real trajetTotal: 0
    readonly property real reste: Forme.trajet(formeActuelle(), visee)
    readonly property real partPassage: Theme.motion?.popover.passage_content_at ?? 0

    onResteChanged: if (passage && Forme.contenuPermis(passage, reste, trajetTotal, partPassage)) passage = false
    onOpaciteAfficheeChanged: if (opaciteAffichee >= 1) vueRetenue = null
    // Le registre compte les cadres déployés, pour qui doit attendre la fin d'un repli (Overlays.deployes).
    onDeployeChanged: {
        if (!deploye) vueRetenue = null
        Overlays.deployes += deploye ? 1 : -1
    }
    onCourantChanged: {
        if (courant) {
            // Le pointeur a pu rester sur le cadre : le survol passe au nouveau popover, que sa minuterie ne le ferme
            // pas.
            courant.survolCadre = survol.hovered
            // Le contenu choisi peut se faire attendre (pretAMontrer) : le disque de l'ancien tient dès le clic.
            if (affiche && affiche !== courant && !vueRetenue) vueRetenue = vueAffichee
        } else {
            affiche = null
            passage = false
        }
    }
    // Liste des popovers dynamique (zone d'état, L2-15) : un Repeater lié au tableau recréerait tous les contenus à
    // chaque arrivée ou départ, popover ouvert compris ; le modèle n'ajoute que les nouveaux et ne retire que les
    // partis.
    ListModel { id: vues }
    onPopoversChanged: synchroniser()
    Component.onCompleted: synchroniser()

    // synchroniser — aligne le modèle des contenus sur popovers : retire chaque entrée dont l'Overlay n'y est plus (ou
    // est détruit), puis ajoute à la fin chaque Overlay nouveau. Entrées : aucune (lit popovers). Sortie : aucune.
    // Erreurs : aucune. Dépendances : vues.
    function synchroniser() {
        for (let i = vues.count - 1; i >= 0; i--) if (!popovers.includes(vues.get(i).ov)) vues.remove(i)
        const connus = Array.from({length: vues.count}, (_, i) => vues.get(i).ov)
        for (const o of popovers) if (!connus.includes(o)) vues.append({ ov: o })
    }

    Component.onDestruction: {
        if (deploye) Overlays.deployes--
        if (courant) courant.ouvert = false
    }

    // abscisseVive — somme des abscisses d'un élément et de ses parents, dont la liaison qui l'appelle dépend.
    // Entrée : item. Sortie : réel. Erreurs : aucune. Dépendances : aucune.
    function abscisseVive(item) {
        let x = 0
        for (let i = item; i; i = i.parent) x += i.x
        return x
    }

    // suivreAncre — reprend la position de l'ancre du popover affiché et y envoie le cadre et le contenu.
    // Rôle : met à jour ancreX (le cadre vise sa nouvelle place par visee) et la place figée du contenu, que son
    // ressort de suivi rejoint au même réglage que le cadre : le contenu reste aligné sur lui pendant le trajet.
    // Entrées : aucune. Sortie : aucune. Erreurs : aucune ; sans popover affiché ou sans ancre, ne fait rien.
    // Dépendances : Forme.cibles, mapToItem, vueAffichee.
    function suivreAncre() {
        if (!affiche?.ancre || !vueAffichee) return
        const x = affiche.ancre.mapToItem(null, 0, 0).x
        if (x === ancreX) return
        ancreX = x
        vueAffichee.xFixe = Forme.cibles(true, ancreX, ancreL, largeurOuverte, 0, largeurEcran, marge).gauche
    }

    // Dernier élément à avoir reçu le focus par focaliser, sans marque ; null dès que le focus passe ailleurs ou que la
    // marque est montrée (reveler).
    property Item arretMuet: null
    // Racine du contenu où arretMuet a reçu le focus.
    property Item contenuMuet: null

    // premierArret — premier arrêt de tabulation sous un élément, dans l'ordre de lecture (celui de Tab).
    // Entrée : depart, l'élément à explorer. Sortie : l'élément (activeFocusOnTab, visible, activé), ou null. Erreurs :
    // aucune ; un élément caché ou désactivé, et ce qu'il porte, est ignoré. Dépendances : aucune.
    function premierArret(depart) {
        for (const e of depart.children) {
            if (!e.visible || !e.enabled) continue
            if (e.activeFocusOnTab) return e
            const r = premierArret(e)
            if (r) return r
        }
        return null
    }

    // focaliser — donne le focus au premier arrêt du contenu qui vient de s'ouvrir, sans marque : le popover s'ouvre à
    // la souris, et le curseur n'apparaît qu'à la première touche (visualFocus, raison Qt.OtherFocusReason). Un groupe
    // clavier donne le focus à son membre courant ; une Liste, qui prend le curseur avec le focus, le rend aussitôt.
    // Idempotente par ouverture : une fois le focus donné (vue.focalisee, remis à faux à la fermeture), un nouvel appel
    // ne fait rien tant que le focus actif reste dans le contenu ; il n'efface donc pas une marque déjà révélée par une
    // touche (contenu rouvert pendant son fondu de sortie, puis passage). Si le focus a quitté le contenu, il le lui
    // rend, sans marque.
    // Entrée : vue, le Loader du contenu. Sortie : aucune. Erreurs : aucune ; contenu fermé, caché, qui n'est plus
    // l'affiché ou sans arrêt, rien ne se passe. Dépendances : premierArret, GroupeClavier.entrer, arretMuet.
    function focaliser(vue) {
        if (!vue?.item || !vue.ov?.ouvert || vueAffichee !== vue || !vue.visible) return
        if (vue.focalisee)
            for (let e = racine.Window.window?.activeFocusItem ?? null; e; e = e.parent) if (e === vue.item) return
        const arret = premierArret(vue.item)
        if (!arret) return
        if (arret.entrer) arret.entrer(Qt.OtherFocusReason)
        else arret.forceActiveFocus(Qt.OtherFocusReason)
        if (arret.focusClavier !== undefined) arret.focusClavier = false
        contenuMuet = vue.item
        arretMuet = racine.Window.window?.activeFocusItem ?? arret
        vue.focalisee = true
    }

    // reveler — prépare la première touche Tab d'une ouverture à la souris pour qu'elle montre le curseur sur le
    // premier arrêt au lieu d'avancer au second. Le focus remonte du contenu : l'arrêt, puis chaque portée qui le porte
    // jusqu'à la racine du contenu, le perdent, si bien que Tab, que Qt exécute ensuite, arrive de nouveau au premier
    // arrêt avec la raison Qt.TabFocusReason, qui allume la marque. Une Liste, qui est seule dans son contenu, montre
    // son curseur par focusClavier : Tab ne la quitte pas.
    // Entrées, sortie : aucune. Erreurs : aucune ; sans arrêt silencieux, ne fait rien. Dépendances : arretMuet,
    // contenuMuet.
    function reveler(): void {
        const arret = arretMuet
        arretMuet = null
        if (!arret) return
        // Le focus d'une liste est porté par sa rangée courante : la liste est l'ancêtre qui sait montrer son curseur.
        for (let e = arret; e && e !== contenuMuet; e = e.parent)
            if (e.focusClavier !== undefined) { e.focusClavier = true; return }
        for (let e = arret; e && e !== contenuMuet; e = e.parent) e.focus = false
    }

    // Vrai tant que la garde tient le focus à la place de l'arrêt silencieux, le temps d'avaler la première touche.
    property bool avalement: false
    // Touches qui agissent sur un arrêt : la première, après une ouverture à la souris, ne fait que montrer le curseur.
    readonly property var touchesMuettes: [Qt.Key_Tab, Qt.Key_Backtab, Qt.Key_Left, Qt.Key_Right, Qt.Key_Up,
                                           Qt.Key_Down, Qt.Key_Return, Qt.Key_Enter, Qt.Key_Space]

    // premiereTouche — traite une touche au passage « ShortcutOverride », avant qu'elle n'atteigne l'arrêt silencieux.
    // Rôle : Tab prépare sa propre exécution (reveler) ; les autres touches de touchesMuettes passent le focus à la
    // garde, qui les reçoit à la place de l'arrêt (rendre). Les combinaisons avec Ctrl, Alt ou Méta ne sont pas
    // concernées.
    // Entrée : event, l'événement ShortcutOverride. Sortie : aucune ; l'événement n'est jamais accepté.
    // Erreurs : aucune ; sans arrêt silencieux ou pour une autre touche, rien.
    // Dépendances : arretMuet, reveler, garde, rendre.
    function premiereTouche(event): void {
        if (!arretMuet || !touchesMuettes.includes(event.key)
            || (event.modifiers & (Qt.ControlModifier | Qt.AltModifier | Qt.MetaModifier))) return
        if (event.key === Qt.Key_Tab) return reveler()
        // Les flèches d'une Liste ne font que déplacer son curseur, qu'elle montre aussitôt : rien n'agit sans se voir.
        if (event.key >= Qt.Key_Left && event.key <= Qt.Key_Down && porteUneListe(arretMuet)) {
            arretMuet = null
            return
        }
        avalement = true
        garde.forceActiveFocus()
        // Filet : si la touche n'arrive pas à la garde, le focus revient à la fin du tour.
        Qt.callLater(rendre)
    }

    // porteUneListe — dit si un élément est, ou est porté par, une Liste (qui montre son curseur par focusClavier).
    // Entrée : arret, l'élément qui a le focus. Sortie : booléen. Erreurs : aucune. Dépendances : contenuMuet.
    function porteUneListe(arret): bool {
        for (let e = arret; e && e !== contenuMuet; e = e.parent) if (e.focusClavier !== undefined) return true
        return false
    }

    // rendre — reprend le focus à la garde, rend l'arrêt silencieux au focus avec la raison Qt.TabFocusReason, qui
    // allume la marque, et montre le curseur d'une Liste (focusClavier). Idempotente : la touche avalée et le filet
    // l'appellent.
    // Entrées, sortie : aucune. Erreurs : aucune ; hors avalement, ne fait rien. Dépendances : arretMuet, avalement.
    function rendre(): void {
        if (!avalement) return
        avalement = false
        const arret = arretMuet
        arretMuet = null
        if (!arret) return
        arret.forceActiveFocus(Qt.TabFocusReason)
        for (let e = arret; e && e !== contenuMuet; e = e.parent)
            if (e.focusClavier !== undefined) { e.focusClavier = true; return }
    }

    Connections {
        target: racine.Window.window
        // Le focus a quitté l'arrêt silencieux (touche, clic, fermeture) : la prochaine touche Tab avance normalement.
        function onActiveFocusItemChanged() {
            if (racine.arretMuet && !racine.avalement && racine.Window.window.activeFocusItem !== racine.arretMuet)
                racine.arretMuet = null
        }
    }

    // formeActuelle — forme affichée du cadre.
    // Entrées : aucune. Sortie : {gauche, droite, hauteur}. Erreurs : aucune. Dépendances : les trois ressorts.
    function formeActuelle() { return { gauche: gauche.value, droite: droite.value, hauteur: hauteur.value } }

    // montrer — fait prendre au cadre la forme d'un popover dont le contenu est construit.
    // Rôle : retient l'ancre, fige la place du contenu sur l'écran, pose le cadre sur l'icône s'il était fermé, et
    // ouvre
    // un passage si le cadre a un vrai trajet à faire depuis une autre forme.
    // Entrées : ov, l'Overlay ; vue, son Loader, prêt. Sortie : aucune. Erreurs : aucune ; sans ancre, le cadre part du
    // bord gauche de l'écran.
    // Dépendances : Forme (cibles, trajet), Ressort.poser, mapToItem (repère de la fenêtre de la barre, qui couvre la
    // largeur de l'écran).
    function montrer(ov, vue) {
        const ferme = !dessine && !hauteur.moving
        const precedente = affiche ? vueAffichee : presence.value > 0 ? vueRetenue : null
        ancreX = ov.ancre?.mapToItem(null, 0, 0).x ?? 0
        ancreL = ov.ancre?.width ?? 0
        largeurOuverte = vue.item.implicitWidth + 2 * retrait
        vue.xFixe = Forme.cibles(true, ancreX, ancreL, largeurOuverte, 0, largeurEcran, marge).gauche
        vue.poserSuivi()
        if (ferme) { gauche.poser(); droite.poser() }
        // Le disque déjà retenu reste le seul plein, même si son popover est rouvert, jusqu'à ce que le dernier contenu
        // choisi soit plein. Un contenu sans bascule ronde ne recouvrira jamais l'ancien disque : rien n'est retenu, et
        // l'ancien disque s'efface avec son contenu. Rouvert pendant la fermeture d'un passage (affiche nul), le disque
        // retenu dont le fondu n'est pas fini reste la précédente : il ne retombe pas, puis reprend sa pleine opacité.
        if (!precedente || !(vue.item.disque ?? true)) vueRetenue = null
        else if (!vueRetenue && precedente !== vue) vueRetenue = precedente
        vueAffichee = vue
        affiche = ov
        trajetTotal = Forme.trajet(formeActuelle(), visee)
        passage = !ferme && trajetTotal > seuil
        Qt.callLater(focaliser, vue)
    }

    Ressort { id: gauche; transition: "overlay"; sens: racine.sens; seuil: racine.seuil; cible: racine.visee.gauche }
    Ressort { id: droite; transition: "overlay"; sens: racine.sens; seuil: racine.seuil; cible: racine.visee.droite }
    Ressort { id: hauteur; transition: "overlay"; sens: racine.sens; seuil: racine.seuil; cible: racine.visee.hauteur }
    Ressort { id: presence; transition: "reveal"; nature: "fondu"; cible: racine.affiche ? 1 : 0 }

    FocusScope {
        id: cadre
        x: gauche.value
        y: racine.hauteurBarre + racine.retrait
        width: droite.value - gauche.value
        height: hauteur.value
        visible: racine.dessine
        // Verre jamais estompé, sauf en mouvement réduit où tout le cadre s'efface en fondu court (objectif 6).
        opacity: mode.reduit ? presence.value : 1
        focus: true
        Keys.onEscapePressed: if (racine.courant) racine.courant.ouvert = false
        // Qt traite Tab avant de livrer la touche à Keys.onTabPressed : seul le passage « ShortcutOverride », qui le
        // précède, permet de préparer la première touche Tab d'une ouverture à la souris (reveler).
        Keys.onShortcutOverride: event => racine.premiereTouche(event)

        // Garde : reçoit la première touche d'un arrêt silencieux, qu'elle avale, puis rend le focus (rendre).
        Item {
            id: garde
            Keys.onPressed: event => { racine.rendre(); event.accepted = true }
        }

        OmbreElevation { cible: corps; niveau: "e3"; evidee: true }

        Surface {
            id: corps
            anchors.fill: parent
            role: "surfaceRaised"
            radius: Forme.rayon(Theme.radius?.panel ?? 0, cadre.width, cadre.height)
            verre: true
        }

        Item {
            anchors.fill: parent
            clip: true

            Repeater {
                model: vues

                Loader {
                    id: vue
                    required property var ov
                    // Un contenu qui connaît sa vraie hauteur un instant après l'ouverture le dit par pretAMontrer : le
                    // cadre
                    // attend pour viser directement sa forme, au lieu de passer par une forme vide (D118).
                    readonly property bool pret: (ov?.ouvert ?? false) && status === Loader.Ready
                                                 && (item?.pretAMontrer ?? true)
                    readonly property bool estAffichee: racine.vueAffichee === vue
                    readonly property real opaciteContenu: fondu.value
                    readonly property bool retenue: racine.vueRetenue === vue
                    readonly property real opaciteDisque: Forme.opaciteDisque(estAffichee && !retenue, retenue,
                                                                              racine.opaciteAffichee, fondu.value)
                                                          * (retenue ? presence.value : 1)
                    readonly property bool montree: opaciteContenu > 0 || opaciteDisque > 0
                    // Plus rien ne se voit : son fondu est terminé (fin de passage), ou le cadre est refermé, ce qui
                    // arrive
                    // avant la fin de la traîne invisible du fondu.
                    readonly property bool effacee: !montree || !racine.deploye
                    // Place du contenu sur l'écran, figée quand il est montré : le cadre le découvre sans le déplacer.
                    // Elle ne bouge que si l'ancre se déplace (suivreAncre), au ressort de suivi, réglé comme le cadre.
                    property real xFixe: 0
                    // Vrai une fois que focaliser a donné le focus au contenu pour l'ouverture en cours ; remis à faux
                    // à sa fermeture.
                    property bool focalisee: false
                    readonly property bool ouvert: ov?.ouvert ?? false
                    onOuvertChanged: if (!ouvert) focalisee = false

                    // poserSuivi — pose le ressort de suivi sur xFixe, sans trajet (à chaque affichage).
                    // Entrées, sortie : aucune. Erreurs : aucune. Dépendances : suivi.
                    function poserSuivi() { suivi.poser() }

                    x: suivi.value + racine.retrait - cadre.x
                    y: racine.retrait
                    z: estAffichee ? 1 : 0
                    visible: montree
                    focus: ouvert
                    asynchronous: true
                    sourceComponent: ov?.contenu ?? null
                    onLoaded: {
                        item.fonduContenu = Qt.binding(() => vue.opaciteContenu)
                        item.fonduDisque = Qt.binding(() => vue.opaciteDisque)
                    }
                    onPretChanged: if (pret) racine.montrer(ov, vue)
                    // Le contenu qui se montre prend le focus au premier arrêt (sans marque), dès qu'il est visible :
                    // visible suit aussi le cadre, si bien qu'un contenu rouvert pendant la traîne de son fondu, déjà
                    // montré quand le cadre refermé n'est pas encore redessiné, le reçoit quand le cadre reparaît. Seul
                    // un contenu ouvert le demande : Qt.callLater fond les appels de focaliser et ne garde que les
                    // derniers arguments, si bien qu'un contenu fermé qui redevient visible avec le cadre (traîne
                    // invisible de son fondu) remplacerait la demande du contenu ouvert.
                    onVisibleChanged: if (visible && ouvert) Qt.callLater(racine.focaliser, vue)
                    onEffaceeChanged: if (effacee && !(ov?.ouvert ?? false)) item?.reinitialiser()

                    Ressort {
                        id: suivi
                        transition: "overlay"
                        sens: racine.sens
                        seuil: racine.seuil
                        cible: vue.xFixe
                    }

                    Ressort {
                        id: fondu
                        transition: "reveal"
                        nature: "fondu"
                        cible: vue.pret && !(racine.passage && vue.estAffichee) ? 1 : 0
                    }

                    // Bouclier d'un contenu fermé encore visible, au-dessus de lui : il arrête clics et molette.
                    MouseArea {
                        anchors.fill: parent
                        z: 1
                        enabled: !vue.pret
                        acceptedButtons: Qt.AllButtons
                        onWheel: wheel => wheel.accepted = true
                    }
                }
            }
        }

        HoverHandler {
            id: survol
            onHoveredChanged: if (racine.courant) racine.courant.survolCadre = hovered
        }
    }
}
