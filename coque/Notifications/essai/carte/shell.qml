//@ pragma IconTheme DuneI
import QtQuick
import QtTest
import Quickshell
import Quickshell.Io
import "Theme"
import "Notifications"
import "Notifications/essai"

// Coque d'essai de la carte de notification, sous la plateforme offscreen.
// Rôle : ouvre une fenêtre jamais montrée à l'écran qui porte une seule Carte ; sa notification factice
// (FausseNotification, sans délai d'expiration) est remise à une Pile au démarrage, puis réglée sur place par IPC.
// tests/test_notifications.py (CarteTest) la pilote et relève l'état de la carte.
// Entrées : DUNEI_TOKENS_DIR, lu par Theme ; QT_QPA_PLATFORM, posé à offscreen par le test.
// Sortie : « essai : prêt » au démarrage ; voir l'IpcHandler. Erreurs : celles de Theme, dans le journal.
// Les notifications factices ne sont pas Retainable : la pile reçoit FauxVerrou à la place de RetainableLock.
// Dépendances : quickshell ≥ 0.3 (IpcHandler, FloatingWindow), Pile, Carte, FausseNotification, FauxVerrou,
// liens Theme, Composants et Notifications ; thème d'icônes DuneI (cloche de l'icône générique).
ShellRoot {
    id: essai

    Pile {
        id: pile
        verrou: Component { FauxVerrou {} }
    }

    // La propriété id de la notification factice ne peut s'écrire qu'à la création.
    readonly property QtObject notification: fabrique.createObject(essai, {id: 1, appName: "App", summary: "Titre",
                                                                           expireTimeout: 0})

    Component { id: fabrique; FausseNotification {} }

    // Appels reçus par la notification factice, dans l'ordre.
    property var journal: []
    Connections { target: essai.notification; function onAppel(texte) { essai.journal = essai.journal.concat([texte]) } }

    Component.onCompleted: {
        pile.recevoir(notification)
        console.info("essai : prêt")
    }

    FloatingWindow {
        implicitWidth: 400
        implicitHeight: 300
        color: "transparent"

        // Écartée de l'origine, où se tient le pointeur virtuel de la plateforme offscreen : il la survolerait.
        Carte { id: carte; x: 40; y: 40; entree: pile.affichees[0] ?? null; pile: pile }
        TestEvent { id: souris }
    }

    IpcHandler {
        target: "essai"

        // pret — vrai une fois les jetons chargés et la notification affichée. Entrées : aucune.
        // Sortie : « true » ou « false ». Erreurs : aucune. Dépendances : Theme, carte.
        function pret(): string { return String(Theme.notifications !== undefined && carte.entree !== null) }

        // regler — règle la notification sur place.
        // Entrées : app, resume, corps ; urgence (0, 1 ou 2) ; image, chemin de l'image jointe ; icone, appIcon ;
        // actions, « identifiant:texte » séparés par des virgules, « » pour aucune. Sortie : aucune.
        // Erreurs : aucune ; une image ou une icône introuvable laisse un refus de chargement de Qt au journal.
        // Dépendances : notification, FausseNotification.poserActions.
        function regler(app: string, resume: string, corps: string, urgence: int, image: string, icone: string,
                        actions: string): void {
            Object.assign(essai.notification, {appName: app, summary: resume, body: corps, urgency: urgence, image: image,
                                         appIcon: icone})
            essai.notification.poserActions(actions === "" ? [] : actions.split(",").map(a => a.split(":")))
        }

        // nettete — opacité du texte juste après un changement de titre. Entrées : resume, le nouveau titre ; surPlace, vrai
        // pour une notification qui change sur place. Sortie : l'opacité, en texte. Erreurs : aucune.
        // Dépendances : notification, carte (nettete).
        function nettete(resume: string, surPlace: bool): string {
            Object.assign(essai.notification, {resident: surPlace, hints: {"x-dunei-sur-place": surPlace}, summary: resume})
            return String(carte.nettete)
        }

        // survoler — pose le survol de l'entrée, comme le ferait le pointeur. Entrée : v. Sortie : aucune.
        // Erreurs : aucune. Dépendances : carte.
        function survoler(v: bool): void { carte.entree.survolee = v }

        // curseurAction — pose le curseur de la carte sur une de ses actions, comme le survol, ou le lâche. Entrée : rang
        // de l'action, -1 pour lâcher. Sortie : aucune. Erreurs : TypeError au journal sans cette action.
        // Dépendances : carte (dnVue, boutonsRendus).
        function curseurAction(rang: int): void {
            if (rang < 0) carte.dnVue.porteur = null; else carte.dnVue.prendre(carte.boutonsRendus()[rang])
        }

        // actionsCouleurs — JSON [{sous, fond, role}] des boutons d'action : vrai sous le curseur, fond affiché, rôle de
        // fond de son Etat. Entrées : aucune. Sortie : texte. Erreurs : aucune. Dépendances : carte (boutonsRendus).
        function actionsCouleurs(): string {
            return JSON.stringify(carte.boutonsRendus().map(b => ({sous: b.etat.sousCurseur, fond: String(b.background.color), role: b.etat.role})))
        }

        // croix — JSON de la croix d'écart : {opacite, heure (opacité de l'heure), survolee, couleur}. Entrées : aucune.
        // Sortie : texte. Erreurs : aucune. Dépendances : carte (croix, opaciteHeure).
        function croix(): string {
            const c = carte.croix
            return JSON.stringify({opacite: c.opacity, heure: carte.opaciteHeure, survolee: c.survolee,
                                   couleur: String(c.couleur)})
        }

        // pointer — amène le pointeur simulé au centre de la croix ; cliquer — y clique. Entrées : aucune. Sortie : aucune.
        // Erreurs : aucune. Dépendances : souris (TestEvent), carte.croix.
        function pointer(): void {
            souris.mouseMove(carte.croix, carte.croix.width / 2, carte.croix.height / 2, -1, Qt.NoButton, Qt.NoModifier)
        }
        function cliquer(): void {
            souris.mouseClick(carte.croix, carte.croix.width / 2, carte.croix.height / 2, Qt.LeftButton, Qt.NoModifier, -1)
        }

        // appels — appels reçus par la notification factice, séparés par des virgules. Entrées : aucune. Sortie : texte.
        // Erreurs : aucune. Dépendances : journal.
        function appels(): string { return essai.journal.join(",") }

        // etat — « source=…;titre=<couleur>;actions=<n>;libelles=a|b;rendus=a|b;visibles=…;mouvement=…;largeur=…;hauteur=…;
        // lignesCorps=…;app=…;heure=HH:mm ». Entrées : aucune. Sortie : texte. Erreurs : aucune.
        // Dépendances : carte.
        function etat(): string {
            return ["source=" + carte.sourceIcone, "titre=" + carte.couleurTitre, "actions=" + carte.actions.length,
                    "libelles=" + carte.libelles.join("|"), "rendus=" + carte.libellesRendus().join("|"),
                    "visibles=" + carte.actionsVisibles,
                    "mouvement=" + carte.enMouvement, "largeur=" + carte.width, "hauteur=" + carte.implicitHeight,
                    "lignesCorps=" + carte.lignesCorps, "app=" + carte.texteApplication,
                    "heure=" + carte.texteHeure].join(";")
        }
    }
}
