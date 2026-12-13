//@ pragma IconTheme DuneI
//@ pragma Env QSG_DISTANCEFIELD_ANTIALIASING=gray
import QtQuick
import Quickshell
import Quickshell.Io
import QtTest
import "Theme"
import "Notifications"
import "Notifications/essai"
import "Parametres"

// Coque d'essai du contenu du panneau des notifications, sous la plateforme offscreen.
// Rôle : pose un Panneau, dans une fenêtre jamais montrée, sur une Attente de notifications factices créées par IPC ;
// déclenche les gestes du panneau par ses fonctions (les boutons et les touches appellent les mêmes) et rend son état.
// tests/test_notifications.py (PanneauTest) la pilote.
// Entrées : DUNEI_TOKENS_DIR, lu par Theme ; DUNEI_ETAT_DIR, où EtatNotifications lit et écrit son fichier.
// Sortie : « essai : prêt » au démarrage ; voir l'IpcHandler. Erreurs : celles de Theme, dans le journal.
// Dépendances : quickshell ≥ 0.3 (IpcHandler, FloatingWindow), QtTest (TestEvent : survol, molette, barre), Panneau, Attente,
// EtatNotifications, FausseNotification, FauxVerrou, liens Theme, Composants et Notifications ; thème d'icônes DuneI.
ShellRoot {
    id: essai

    // Le panneau monté, ou un objet vide tant qu'il est démonté.
    readonly property var panneau: chargeur.item ?? ({})

    property int suivant: 1
    property var notifications: ({})
    property var journal: []
    // Nombre de demandes de fermeture émises par le panneau (signal fermer).
    property int fermetures: 0

    Component.onCompleted: console.info("essai : prêt")

    Attente {
        id: attenteEssai
        verrou: Component { FauxVerrou {} }
    }

    Component {
        id: fabrique
        FausseNotification {}
    }

    TestEvent { id: souris }

    FloatingWindow {
        implicitWidth: 400
        implicitHeight: 1000
        color: "transparent"

        // Le panneau est monté par un Loader, comme dans FormePanneau : l'essai le démonte et le remonte.
        Loader {
            id: chargeur
            sourceComponent: Panneau {
                width: Theme.panneau?.largeur ?? 0
                height: implicitHeight
                attente: attenteEssai
            }
        }
        Connections {
            target: chargeur.item
            ignoreUnknownSignals: true
            function onFermer() { essai.fermetures += 1 }
        }
    }

    // attendue — entrée de l'attente qui tient une notification. Entrée : id. Sortie : Attendue ou undefined.
    // Erreurs : aucune. Dépendances : attenteEssai.
    function attendue(id) { return attenteEssai.entrees.find(a => a.notification && a.notification.id === id) }

    // nomFocus — nom de l'arrêt de tabulation qui a le focus actif de la fenêtre du panneau (voir etat, focus).
    // Entrées : aucune. Sortie : texte, vide sans focus actif. Erreurs : aucune. Dépendances : panneau.
    function nomFocus() {
        let o = panneau.Window?.window?.activeFocusItem ?? null
        const porteur = o
        while (o && o !== panneau) {
            if (o === panneau.effacer) return "effacer"
            if (o === panneau.bascule) return "bascule"
            if (o === panneau.lienReglages) return "reglages"
            if (o === panneau.liste) return porteur === o ? "liste" : "liste:" + (porteur.text ?? "autres")
            o = o.parent
        }
        return ""
    }

    // barre — relevé de la barre de défilement du panneau, dans les coordonnées du panneau. Entrées : aucune.
    // Sortie : {saisie, zone, utile, active, droite et haut (bord droit et haut de la barre), largeur (du panneau),
    // listeHaut, bas et listeBas (bas de la barre et de la liste), contentY, maximum, retrait (jeton), hauteur (de la
    // barre), pouce {y, h}}, ou null sans barre. Erreurs : aucune. Dépendances : panneau (barre, liste), Theme.
    function barre() {
        const b = panneau.barre, l = panneau.liste
        if (!b) return null
        const h = b.mapToItem(panneau, 0, 0).y, lh = l.mapToItem(panneau, 0, 0).y
        return {saisie: b.saisie, zone: b.zone, utile: b.utile, active: b.active,
                droite: b.mapToItem(panneau, b.width, 0).x, haut: h, largeur: panneau.width, listeHaut: lh,
                bas: h + b.height, listeBas: lh + l.height, contentY: b.vue.contentY,
                maximum: b.vue.contentHeight - b.vue.height, retrait: Theme.defilement?.retrait ?? 0,
                hauteur: b.height, pouce: {y: b.pouce.y, h: b.pouce.height}}
    }

    IpcHandler {
        target: "essai"

        // pret — vrai une fois les jetons chargés. Entrées : aucune. Sortie : « true » ou « false ».
        // Erreurs : aucune. Dépendances : Theme.
        function pret(): string { return String(Theme.panneau !== undefined) }

        // creer — crée une notification factice suivie et l'ajoute à l'attenteEssai.
        // Entrées : app (appName, « » pour une anonyme), resume, urgence (0, 1 ou 2). Sortie : son identifiant.
        // Erreurs : aucune. Dépendances : fabrique, attenteEssai.
        function creer(app: string, resume: string, urgence: int): string {
            const id = essai.suivant++
            const n = fabrique.createObject(essai, {id: id, appName: app, summary: resume, body: "Corps",
                                                    urgency: urgence, tracked: true})
            n.appel.connect(t => essai.journal = essai.journal.concat([t]))
            essai.notifications[id] = n
            attenteEssai.ajouter(n, "", new Date(Date.now() + id))
            return String(id)
        }

        // appels — journal des appels reçus par les notifications, séparés par des virgules. Sortie : texte.
        function appels(): string { return essai.journal.join(",") }

        // etat — JSON de l'état du panneau (monté) : hauteur (implicite), vide (état vide montré), toutEffacer (action
        // offerte), groupes [{nom, nombre, deplie, autres (libellé « N autres » ou « »), retirable, lignes}],
        // texteEtat (état de « ne pas déranger »), nePasDeranger, retirees, nombre (celui de l'attente), courante
        // (identifiant de la notification de l'entrée courante au clavier, 0 sans elle), defilable, montree, entrees
        // (nombre d'entrées de l'attente, sortantes comprises), vue (position de la ligne courante dans la vue),
        // bascule {allumee, glyphe}, lien (libellé du lien des réglages), extra (texte de l'élément de la ligne courante qui
        // a le focus, « autres » pour « N autres »), clavier (la liste a le focus actif), focus (arrêt qui a le focus actif
        // de la fenêtre : « effacer », « bascule », « liste », « reglages », ou le texte d'une action, vide ailleurs), parametres {ouverte, page} (EtatParametres),
        // fermetures (demandes de fermeture du panneau) et barre (voir essai.barre, null sans barre).
        // Entrées : aucune. Sortie : texte. Erreurs : aucune. Dépendances : panneau, attente, EtatNotifications.
        function etat(): string {
            return JSON.stringify({hauteur: panneau.implicitHeight, vide: panneau.vide,
                toutEffacer: panneau.effacable, groupes: panneau.releve?.() ?? [], texteEtat: panneau.texteEtat,
                nePasDeranger: EtatNotifications.nePasDeranger, retirees: EtatNotifications.retirees,
                nombre: attenteEssai.nombre, courante: panneau.courante?.notification?.id ?? 0,
                defilable: panneau.defilable, montree: attenteEssai.montree, entrees: attenteEssai.entrees.length,
                vue: panneau.vueCourante?.() ?? null,
                bascule: {allumee: panneau.bascule?.checked ?? null, glyphe: panneau.bascule?.icone ?? null},
                lien: panneau.lienReglages?.text ?? null,
                extra: panneau.extra ? (panneau.extra.text ?? panneau.extra.objectName) : "", clavier: panneau.clavier ?? false,
                focus: essai.nomFocus(),
                parametres: {ouverte: EtatParametres.ouverte, page: EtatParametres.page},
                fermetures: essai.fermetures, barre: essai.barre()})
        }

        // molette — joue un cran de molette, comme un vrai événement de souris au centre de la liste. Entrée : angle,
        // rotation en huitièmes de degré (−120 pour un cran vers le bas). Sortie : aucune. Erreurs : TypeError au
        // journal sans panneau monté. Dépendances : panneau (liste), souris (TestEvent).
        function molette(angle: int): void {
            const l = panneau.liste
            souris.mouseWheel(l, l.width / 2, l.height / 2, Qt.NoButton, Qt.NoModifier, 0, angle, -1)
        }

        // glisserBarre — lance l'animation de la liste vers le bas de sa course, puis, dans le même appel, tire la pilule
        // de la barre d'un geste réel de souris : pression en son milieu, déplacement de dy pixels, relâchement.
        // Entrée : dy. Sortie : JSON {avant, apres}, le contentY de la liste avant et après le geste. Erreurs :
        // TypeError au journal sans panneau monté. Dépendances : panneau (barre, defilerVers), souris (TestEvent).
        function glisserBarre(dy: real): string {
            const b = panneau.barre, v = b.vue
            panneau.defilerVers(v.contentHeight - v.height)
            const avant = v.contentY, x = b.width / 2, y = b.pouce.y + b.pouce.height / 2
            souris.mousePress(b, x, y, Qt.LeftButton, Qt.NoModifier, -1)
            souris.mouseMove(b, x, y + dy, -1, Qt.LeftButton, Qt.NoModifier)
            souris.mouseRelease(b, x, y + dy, Qt.LeftButton, Qt.NoModifier, -1)
            return JSON.stringify({avant: avant, apres: v.contentY})
        }

        // monter — monte ou démonte le panneau, comme l'ouverture et la fermeture de sa forme. Entrée : v.
        function monter(v: bool): void { chargeur.active = v }

        // fermerParApp — fermeture d'une notification par son application. Entrée : id.
        function fermerParApp(id: int): void { essai.notifications[id].fermer(3) }

        // hauteurMax — borne la hauteur du panneau, comme le fait sa fenêtre. Entrée : h. Sortie : aucune.
        function hauteurMax(h: real): void { chargeur.item.hauteurMax = h }

        // deplier — clic sur « N autres » d'un groupe. Entrée : identifiant de l'application. Sortie : aucune.
        function deplier(identifiant: string): void { panneau.deplier(identifiant) }

        // ouvrir, ecarter — clic sur une entrée, clic sur son bouton d'écart. Entrée : id de la notification.
        // Sortie : aucune. Erreurs : TypeError au journal si aucune entrée ne la tient.
        function ouvrir(id: int): void { attenteEssai.ouvrir(essai.attendue(id)) }
        function ecarter(id: int): void { attenteEssai.ecarter(essai.attendue(id)) }

        // effacerGroupe, nePlusGarder, toutEffacer, basculer — les actions en texte du panneau et sa bascule.
        // Entrée : identifiant de l'application. Sortie : aucune. Erreurs : aucune. Dépendances : panneau.
        function effacerGroupe(identifiant: string): void { panneau.effacerGroupe(identifiant) }
        function nePlusGarder(identifiant: string): void { panneau.nePlusGarder(identifiant) }
        function toutEffacer(): void { panneau.toutEffacer() }
        function basculer(): void { panneau.bascule.toggle(); panneau.bascule.toggled() }

        // curseur — pose le curseur de la vue sur la ligne qui montre une notification, comme le survol de la souris.
        // Entrée : id de la notification, 0 pour lâcher le curseur. Sortie : aucune. Erreurs : TypeError au journal si
        // aucune ligne ne la montre. Dépendances : panneau (dnVue, ligneDe).
        function curseur(id: int): void {
            const l = id === 0 ? null : panneau.ligneDe(essai.attendue(id))
            if (l) panneau.dnVue.prendre(l); else panneau.dnVue.porteur = null
        }

        // survoler — pose le pointeur au centre de la ligne qui montre une notification, comme la souris. Entrée : id
        // de la notification. Sortie : aucune. Erreurs : TypeError au journal si aucune ligne ne la montre.
        // Dépendances : panneau (ligneDe), souris (TestEvent).
        function survoler(id: int): void {
            const l = panneau.ligneDe(essai.attendue(id))
            souris.mouseMove(l, l.width / 2, l.height / 2, -1, Qt.NoButton, Qt.NoModifier)
        }

        // croix — JSON de l'état du bouton d'écart de la ligne qui montre une notification : {survolee (pointeur sur
        // lui), couleur (affichée), opacite, anime (son ressort de couleur avance)}. Entrée : id de la notification.
        // Sortie : texte. Erreurs : TypeError au journal si aucune ligne ne la montre. Dépendances : panneau (ligneDe).
        function croix(id: int): string {
            const c = panneau.ligneDe(essai.attendue(id)).croix
            return JSON.stringify({survolee: c.survolee, couleur: String(c.couleur), opacite: c.opacity,
                                   anime: Array.from(c.children).some(e => e.moving === true)})
        }

        // survolerCroix — pose le pointeur au centre du bouton d'écart d'une ligne, comme la souris, puis rend l'état
        // du bouton dans le même appel (voir croix), pour saisir le départ du fondu. Entrée : id de la notification.
        // Sortie : texte. Erreurs : TypeError au journal si aucune ligne ne la montre. Dépendances : panneau
        // (ligneDe), souris (TestEvent), croix.
        function survolerCroix(id: int): string {
            const c = panneau.ligneDe(essai.attendue(id)).croix
            souris.mouseMove(c, c.width / 2, c.height / 2, -1, Qt.NoButton, Qt.NoModifier)
            return croix(id)
        }

        // plaques — JSON {id: {sous, fond, encre, role}} des lignes montrées : vrai quand la ligne porte le curseur, son
        // fond, la couleur de son titre et le rôle de fond de son Etat.
        // Entrées : aucune. Sortie : texte. Erreurs : aucune. Dépendances : panneau, attenteEssai.
        function plaques(): string {
            const sortie = {}
            for (const a of attenteEssai.entrees) {
                const l = panneau.ligneDe(a)
                if (l) sortie[a.notification.id] = {sous: l.etat.sousCurseur, fond: String(l.etat.fond),
                                                    encre: String(l.contenuNotification.couleurTitre), role: l.etat.role}
            }
            return JSON.stringify(sortie)
        }

        // boutons — JSON des boutons de texte du panneau : « Tout effacer » (effacer), les deux actions du premier
        // groupe (groupe : nePlusGarder, effacer) et les actions de la première ligne (actions), chacun {danger, plat,
        // texte, fond, neutre} (couleurs affichées, texte neutre de son état). Entrées : aucune. Sortie : texte.
        // Erreurs : aucune. Dépendances : panneau.
        function boutons(): string {
            const lire = b => ({danger: b.danger, plat: b.plat, texte: String(b.teinte), fond: String(b.background.color),
                                neutre: String(b.etat.texteNeutre)})
            const g = panneau.groupesVus.itemAt(0)
            const l = g ? g.ligneDe(g.vivantes[0]) : null
            return JSON.stringify({effacer: lire(panneau.effacer),
                groupe: g ? {nePlusGarder: lire(g.boutonNePlusGarder), effacer: lire(g.boutonEffacer)} : null,
                actions: l ? l.contenuNotification.boutonsRendus().map(lire) : []})
        }

        // reglages — clic sur « Réglages des notifications… », par le signal de sa rangée. Entrées : aucune.
        // Sortie : aucune. Erreurs : TypeError au journal sans panneau monté. Dépendances : panneau.
        function reglages(): void { panneau.lienReglages.active() }

        // touche — touche reçue par la liste : « bas », « haut », « entree » ou « suppr ». Entrée : nom.
        // Sortie : aucune. Erreurs : aucune. Dépendances : panneau.touche.
        function touche(nom: string): void {
            panneau.touche({bas: Qt.Key_Down, haut: Qt.Key_Up, entree: Qt.Key_Return, suppr: Qt.Key_Delete,
                            droite: Qt.Key_Right, gauche: Qt.Key_Left}[nom])
        }

        // clavier — donne le focus du clavier à la liste, comme l'ouverture du panneau. Entrées : aucune. Sortie :
        // « true » si la liste a le focus actif. Erreurs : TypeError au journal sans panneau. Dépendances : panneau.
        function clavier(): string {
            panneau.liste.forceActiveFocus(Qt.TabFocusReason)
            return String(panneau.clavier)
        }

        // frapper — frappe une vraie touche dans la fenêtre du panneau, qui suit le chemin du focus. Entrée : nom,
        // « tab », « majtab », « bas », « haut », « droite », « gauche », « entree » ou « suppr ». Sortie : aucune.
        // Erreurs : nom inconnu, TypeError au journal. Dépendances : QtTest (TestEvent).
        function frapper(nom: string): void {
            const cles = {tab: Qt.Key_Tab, majtab: Qt.Key_Backtab, bas: Qt.Key_Down, haut: Qt.Key_Up, droite: Qt.Key_Right,
                          gauche: Qt.Key_Left, entree: Qt.Key_Return, suppr: Qt.Key_Delete}
            const e = Qt.createQmlObject("import QtTest; TestEvent {}", panneau)
            e.keyClick(cles[nom], nom === "majtab" ? Qt.ShiftModifier : Qt.NoModifier, -1)
            e.destroy()
        }
    }
}
