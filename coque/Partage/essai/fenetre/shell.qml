//@ pragma IconTheme DuneI
//@ pragma Env QSG_DISTANCEFIELD_ANTIALIASING=gray
import QtQuick
import Quickshell
import Quickshell.Io
import "Theme"
import "Composants" as C
import "Partage"
import "Capture"

// Coque d'essai du partage d'écran (L3-02), dans la vraie session Wayland, sans jamais prendre le clavier.
// Rôle : charge le singleton EtatPartage, ouvre sa prise au chemin de l'essai (jamais celui de la coque de session) et
// nourrit l'état de fausses fenêtres. Le clavier exclusif est coupé et le pointeur réel de JuneI est retiré de la
// fenêtre (masque d'entrée vide). tests/test_partage.py (PriseTest, SceneTest) la pilote, avec le vrai script.
// Entrées : DUNEI_TOKENS_DIR et DUNEI_ETAT_DIR ; DUNEI_ESSAI_PRISE, le chemin de la prise ;
// DUNEI_ESSAI_FENETRE, non vide pour construire la scène ; IPC « essai » : pret, injecter, verrouiller, recharger, cadre,
// cliquer, inviter, voile, attention, fermer, couvrir, debrancher, hatif, appuyer, glisser, relacher. Les calques de la capture, pour la zone, ne sont
// posés qu'avec la scène, sans clavier ni pointeur (EtatCapture.saisie) ; sans eux, un écran « eDP-1 » de 1536 × 960 à
// l'échelle 1,25 est injecté. Sortie : « essai : prêt » au démarrage et à chaque rechargement. Erreurs : celles
// d'EtatPartage, dans le journal. Dépendances : quickshell ≥ 0.3, Partage, Composants ; liens essai/fenetre/ vers les
// modules, car Quickshell ne suit pas les imports hors du dossier de la coque.
ShellRoot {
    id: essai

    // Presser Entrée à l'instant où le choix s'ouvre, puis à celui où il paraît (voir hatif).
    property bool frappeHative: false

    // Component.onCompleted — nourrit l'état de deux fausses fenêtres, ouvre la prise et signale que la coque est prête.
    // Entrées : aucune. Sortie : la ligne « essai : prêt ». Erreurs : aucune. Dépendances : EtatPartage, Quickshell.env.
    Component.onCompleted: {
        EtatPartage.source = [
            { adresse: "b1", classe: "kitty", titre: "Terminal", bureau: "1", historique: 1 },
            { adresse: "b2", classe: "firefox", titre: "DuneI — Firefox", bureau: "2", historique: 0 }]
        EtatPartage.sorties = [...EtatPartage.sorties, "eDP-1", "DP-1"]
        EtatPartage.clavierExclusif = false
        EtatPartage.fenetree = Boolean(Quickshell.env("DUNEI_ESSAI_FENETRE"))
        EtatCapture.saisie = false
        if (!EtatPartage.fenetree)
            EtatCapture.substitut = { ecrans: { "eDP-1": { largeur: 1536, hauteur: 960, echelle: 1.25 } } }
        EtatPartage.prise = Quickshell.env("DUNEI_ESSAI_PRISE")
        console.log("essai : prêt")
    }

    FenetreCapture { fenetree: Boolean(Quickshell.env("DUNEI_ESSAI_FENETRE")) }

    // Masque d'entrée vide, posé sur la fenêtre de la scène.
    Region { id: sansPointeur }
    Connections {
        target: EtatPartage
        // onFenetreChanged — retire le pointeur réel de la fenêtre construite. Entrées, sortie : aucune. Erreurs :
        // aucune. Dépendances : EtatPartage.fenetre, sansPointeur.
        function onFenetreChanged() { if (EtatPartage.fenetre) EtatPartage.fenetre.mask = sansPointeur }
        // onOuvertChanged — la frappe hâtive : Entrée, avant que le choix soit montré. Entrées : aucune. Sortie : « essai :
        // frappe hâtive ». Erreurs : aucune. Dépendances : frappeHative, EtatPartage.
        function onOuvertChanged() {
            if (!EtatPartage.ouvert || !essai.frappeHative) return
            EtatPartage.touche("entree")
            console.log("essai : frappe hâtive")
        }
        // onMontreChanged — la seconde frappe et le second clic d'une application, à l'instant où le choix paraît. Entrées :
        // aucune. Sortie : « essai : geste hâtif ». Erreurs : aucune. Dépendances : frappeHative, EtatPartage.
        function onMontreChanged() {
            if (!EtatPartage.montre || !essai.frappeHative) return
            EtatPartage.touche("entree")
            EtatPartage.valider()
            console.log("essai : geste hâtif")
        }
    }

    IpcHandler {
        target: "essai"

        // pret — vrai une fois les jetons et le mouvement chargés. Sortie : « true » ou « false ».
        function pret(): string { return String(Theme.ready && Theme.motion !== null) }

        // cadre — état affiché, en JSON : pour les deux rangées, l'opacité, le nombre de vignettes, celles dont l'image est
        // arrivée et leurs largeurs ; l'icône de la légende des fenêtres ; « null » sans fenêtre. Erreurs : aucune. Dépendances : EtatPartage.fenetre.cadre.
        function cadre(): string {
            const c = EtatPartage.fenetre?.cadre
            const r = x => { const v = Array.from({ length: x.vignettes.count }, (_, i) => x.vignettes.itemAt(i))
                return { opacite: x.opacity, largeurs: v.map(e => e.width), capturees: v.map(e => e.capturee) } }
            return c ? JSON.stringify({ fenetres: r(c.fenetres), ecrans: r(c.ecrans), icone: String(c.fenetres.icone), largeur: c.width }) : "null"
        }

        // cliquer — clique la vignette i de la rangée (« fenetres » ou « ecrans »), ou l'onglet i (« onglets »).
        // Sortie : aucune. Erreurs : sans fenêtre ou hors de la rangée, l'erreur part au journal.
        function cliquer(rangee: string, i: int): void {
            const c = EtatPartage.fenetre.cadre
            if (rangee === "onglets") c.onglets.itemAt(i).clic()
            else c[rangee].vignettes.itemAt(i).activee()
        }

        // inviter — clique l'invite de la zone. Entrées, sortie : aucune. Dépendances : EtatPartage.valider.
        function inviter(): void { EtatPartage.valider() }

        // appuyer, glisser, relacher — gestes du tracé de la zone. Entrées : ecran, son nom ; x, y, en points logiques.
        // Sortie : aucune. Erreurs : aucune. Dépendances : EtatCapture.
        function appuyer(ecran: string, x: real, y: real): void { EtatCapture.appuyer(ecran, x, y) }
        function glisser(x: real, y: real): void { EtatCapture.glisser(x, y) }
        function relacher(): void { EtatCapture.relacher() }

        // hatif — arme la frappe hâtive de la prochaine ouverture. Entrées, sortie : aucune. Dépendances : frappeHative.
        function hatif(): void { essai.frappeHative = true }

        // voile — clique le voile près du coin de l'écran. Entrées, sortie : aucune. Dépendances : FenetreScene.
        function voile(): void { EtatPartage.fenetre.cliquerVoile(5, 5) }

        // attention — valide le choix si valider est vrai, puis ouvre une autre attention dans le même appel, avant le
        // retrait du calque. Entrée : valider. Sortie : aucune. Erreurs : aucune. Dépendances : EtatPartage, C.Overlays.
        function attention(valider: bool): void {
            if (valider) EtatPartage.valider()
            C.Overlays.ouvrir({ famille: "attention", ouvert: true })
        }

        // fermer — le compositeur ferme le calque de la scène, comme au débranchement de son écran. Entrées, sortie :
        // aucune. Dépendances : EtatPartage.fenetre.
        function fermer(): void { EtatPartage.fenetre.closed() }

        // couvrir — simule une demande d'autorisation ouverte. Entrée : ecran, le sien, « » pour la retirer. Sortie :
        // aucune. Dépendances : C.Overlays.ecranCouvert.
        function couvrir(ecran: string): void { C.Overlays.ecranCouvert = ecran }

        // debrancher — valide le choix si valider est vrai, puis fait disparaître fenêtres et écrans dans le même appel,
        // avant le retrait du calque. Entrée : valider. Sortie : aucune. Dépendances : EtatPartage.
        function debrancher(valider: bool): void {
            if (valider) EtatPartage.valider()
            EtatPartage.source = []
            EtatPartage.sorties = []
        }

        // injecter — remplace les fenêtres vues par la coque. Entrée : json, objet {fenetres}, au format
        // d'Applications.toplevels(). Sortie : aucune. Erreurs : aucune. Dépendances : EtatPartage.source.
        function injecter(json: string): void { EtatPartage.source = JSON.parse(json).fenetres }

        // verrouiller — simule le verrou de session. Entrée : verrou, vrai pour verrouiller. Sortie : aucune.
        // Erreurs : aucune. Dépendances : C.Overlays.verrou.
        function verrouiller(verrou: bool): void { C.Overlays.verrou = verrou }

        // recharger — recharge toute la coque, comme un fichier modifié. Entrées : aucune. Sortie : aucune.
        // Erreurs : aucune. Dépendances : Quickshell.reload.
        function recharger(): void { Quickshell.reload(true) }
    }
}
