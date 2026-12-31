pragma Singleton
import QtQuick
import Quickshell
import Quickshell.Io
import Quickshell.Hyprland
import "../Theme"
import "../Composants"
import "../Applications"
import "lanceur.js" as Logique
import "../Applications/applications.js" as Apps

// Lanceur — contrôleur unique du lanceur d'applications (L2-16) : état, clavier, exécution et IPC.
// Rôle : tient l'état du lanceur (ouvert, saisie, sélection), interroge les sources à chaque
// changement de la saisie, du calcul, des états des commandes, des fenêtres ou du relevé d'usage (liaisons de
// accueil et resultats), et exécute l'action choisie avant de se fermer. Ouverture, fenêtre et sortie sont confiées à
// une Scene (L2-81), comme pour le sélecteur et le menu de déconnexion : elle inscrit le lanceur au registre Overlays
// (famille « attention » : l'ouvrir ferme l'attention déjà ouverte, et une autre qui s'ouvre le ferme), construit sa
// FenetreScene, dont le cadre est un CadreLanceur tenu au tiers haut de l'écran (positionner), seulement pendant
// l'ouverture et le fondu de sortie : fermé, le lanceur ne garde en mémoire que son relevé d'usage, et ses sources ne
// suivent plus les fenêtres (Sources.actif). Le clavier est traité ici, par touche(), qu'appellent le cadre et l'IPC
// des essais : un seul chemin. Une action choisie n'est exécutée qu'une fois le calque du lanceur retiré par le
// compositeur (closelayer de son propre namespace, dunei-attention-lanceur), à la fin du fondu de sortie : c'est à ce
// retrait que Hyprland rend le clavier à la fenêtre précédente, et une surface de la coque ouverte avant lui (galerie)
// perdait aussitôt le clavier qu'elle venait de prendre (recette 2). La copie fait exception : sous Wayland, le
// presse-papiers ne s'écrit que depuis une fenêtre qui a le focus, elle se fait donc avant la fermeture.
// Entrées : ouvert ; saisie ; clavierExclusif, vrai par défaut, que la fenêtre applique (une coque d'essai le met à
//           faux pour ne jamais prendre le clavier de JuneI) ; executeur, null par défaut : une fonction qui reçoit
//           l'action à la place de son exécution réelle (coques d'essai) ; fenetree, vrai par défaut : faux,
//           aucune fenêtre n'est construite (coque d'essai hors écran, qui pose elle-même un CadreLanceur) ; tous trois
//           sont transmis à la scène.
//           IPC « lanceur » : basculer, ouvrir, fermer, etat, taper, touche.
// Sorties : present (ouvert, ou fenêtre encore en sortie), sortant, differee (l'action en attente du retrait du
//           calque, ou null), vue (« accueil » ou « scission »), accueil ({medaillons, puces}), resultats (classés),
//           sel ({zone, rang, index, rangee}, forme de lanceur.js deplacer ; rangee pour l'aperçu seulement),
//           choisi (le résultat de la ligne retenue), elements (ceux de son aperçu), libellePrincipal,
//           ecran (figé à l'ouverture), fenetre (la FenetreScene ouverte, ou null), espace (le namespace du calque),
//           cotes (mesures de la maquette v3 rapportées aux jetons) ; present, sortant, differee, ecran et fenetre
//           sont lus sur la scène.
// Erreurs : aucune ; une fenêtre qui ne peut être construite est journalisée et le lanceur se referme ; une action
//           inconnue ne fait que fermer.
// Dépendances : Quickshell (Singleton, execDetached, clipboardText), Quickshell.Io (IpcHandler),
//           Quickshell.Hyprland (dispatch), Theme, Scene, Applications, Sources, Calcul, MemoireLanceur, CadreLanceur,
//           lanceur.js, applications.js.
Singleton {
    id: lanceur

    property alias ouvert: scene.ouvert
    readonly property string espace: "dunei-attention-lanceur"
    property string saisie: ""
    property var sel: ({ zone: "medaillons", rang: 0, index: 0 })
    // Ce que désigne sel (voir retenir), et vrai si la sélection a bougé depuis la dernière frappe.
    property string cleChoisie: ""
    property string adresseChoisie: ""
    property bool bouge: false
    property bool clavierExclusif: true
    property var executeur: null
    property bool fenetree: true
    readonly property bool sortant: scene.sortant
    readonly property bool present: scene.present
    readonly property var differee: scene.differee
    readonly property var fenetre: scene.fenetre
    readonly property var ecran: scene.ecran
    readonly property alias sources: sources

    readonly property string vue: saisie === "" ? "accueil" : "scission"
    readonly property var accueil: present ? sources.accueil() : ({ medaillons: [], puces: [] })
    readonly property var resultats: present && saisie !== "" ? Logique.classer(Logique.filtrer(sources.chercher(saisie)), sources.poids) : []
    readonly property var choisi: sel.zone === "liste" || sel.zone === "apercu" ? resultats[sel.rang] : undefined
    readonly property var elements: Logique.elementsApercu(choisi)

    // boutons — actions des boutons de l'aperçu de la ligne retenue. Entrées : aucune. Sortie : tableau d'actions.
    // Erreurs : aucune. Dépendances : elements.
    function boutons() { return elements.filter(e => e.genre === "bouton").map(e => e.action) }
    readonly property string libellePrincipal: choisi?.principale?.libelle ?? ""

    // Mesures de la maquette v3, rapportées aux jetons les plus proches ; celles qu'aucun jeton ne porte (tailles du
    // cadre, colonne de la liste, tuile) sont écrites ici, une fois.
    readonly property var cotes: ({
        accueil: Qt.size(700, 330), scission: Qt.size(900, 470),
        rayonAccueil: 2 * (Theme.radius?.window ?? 0), rayonScission: Theme.radius?.window ?? 0,
        retrait: Theme.space?.scale[2] ?? 0, champ: Theme.space?.scale[6] ?? 0,
        liste: 340, ligne: Theme.reglages?.row ?? 0, tuile: 92,
        medaillonAccueil: Theme.reglages?.rowLead ?? 0, medaillonApercu: Theme.space?.scale[7] ?? 0,
        resultat: Theme.space?.scale[7] ?? 0,
        // Parts : glyphe dans le médaillon de l'aperçu, échelle ajoutée à la tuile survolée, échelle perdue par
        // l'accueil qui s'efface.
        glypheApercu: 0.52, survolTuile: 0.06, retraitAccueil: 0.04
    })

    // basculer — ouvre le lanceur fermé, ferme le lanceur ouvert. Entrées : aucune. Sortie : aucune.
    // Erreurs : aucune. Dépendances : ouvert.
    function basculer() { ouvert = !ouvert }

    // fermer — ferme le lanceur. Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : ouvert.
    function fermer() { ouvert = false }

    // fenetreDe — fenêtre des sources désignée par son adresse. Entrée : adresse. Sortie : {adresse, classe, titre,
    // bureau, historique} ou undefined si elle a disparu. Erreurs : aucune. Dépendances : sources.fenetres.
    function fenetreDe(adresse) { return sources.fenetres.find(f => f.adresse === adresse) }

    // compter — nombre d'éléments de l'aperçu d'un genre. Entrées : liste, éléments (Logique.elementsApercu) ; genre,
    // « bouton » ou « vignette ». Sortie : entier. Erreurs : aucune. Dépendances : aucune.
    function compter(liste, genre) { return liste.filter(e => e.genre === genre).length }

    // dispo — nombre d'éléments de chaque zone, pour Logique.deplacer. Entrées : aucune. Sortie : {medaillons, puces,
    // lignes, vignettes, boutons}, ces deux derniers pour l'aperçu de la ligne retenue. Erreurs : aucune.
    // Dépendances : accueil, resultats, elements, compter.
    function dispo() {
        return { medaillons: accueil.medaillons.length, puces: accueil.puces.length, lignes: resultats.length,
            vignettes: compter(elements, "vignette"), boutons: compter(elements, "bouton") }
    }

    // retenir — retient ce que désigne la sélection, pour la suivre quand ce qui est affiché change. Entrées : aucune.
    // Sortie : aucune ; cleChoisie reçoit la clé du résultat retenu et adresseChoisie celle de la vignette de l'aperçu
    // (« » faute d'élément). Elle lit resultats et non choisi ni elements : quand resultats change, ces liaisons ne
    // sont pas encore réévaluées et désignent l'ancienne liste. Erreurs : aucune. Dépendances : sel, accueil,
    // resultats, Logique (elementsApercu, elementApercu).
    function retenir() {
        const r = sel.zone === "medaillons" || sel.zone === "puces" ? accueil[sel.zone][sel.index] : resultats[sel.rang]
        cleChoisie = r?.cle ?? ""
        adresseChoisie = Logique.elementApercu(Logique.elementsApercu(r), sel)?.adresse ?? ""
    }

    // borner — fait suivre à la sélection l'élément retenu quand l'accueil ou les résultats changent sans nouvelle
    // frappe (fenêtre ouverte, fermée ou renommée, réponse du calcul) ; tant que rien n'a bougé depuis la dernière
    // frappe, un calcul arrivé en tête prend la sélection. Un élément disparu laisse sa place à son voisin ; une
    // sélection d'aperçu dont le résultat a disparu ou dont l'élément ne tient plus revient à la liste.
    // Entrées : aucune. Sortie : aucune ; sel, cleChoisie et adresseChoisie sont remises à jour. Erreurs : aucune.
    // Dépendances : sel, accueil, resultats, cleChoisie, adresseChoisie, bouge, retenir, Logique (suivre,
    // elementsApercu, elementApercu).
    function borner() {
        const z = sel.zone, apercu = z === "apercu"
        const liste = z === "medaillons" || z === "puces" ? accueil[z] : resultats
        const i = Logique.suivre(liste.map(r => r.cle), cleChoisie, apercu ? sel.rang : sel.index,
            z === "liste" && !bouge && resultats[0]?.genre === "calcul")
        if (apercu) {
            const elems = Logique.elementsApercu(resultats[i])
            const v = adresseChoisie ? Logique.suivre(elems.filter(e => e.genre === "vignette").map(e => e.adresse),
                adresseChoisie, sel.index, false) : sel.index
            const voulue = { zone: z, rang: i, index: v, rangee: sel.rangee }
            const tient = resultats[i]?.cle === cleChoisie && Logique.elementApercu(elems, voulue)
            sel = tient ? voulue : { zone: "liste", rang: i, index: i }
        } else if (i !== sel.index) sel = { zone: z, rang: z === "liste" ? i : sel.rang, index: i }
        retenir()
    }

    // touche — traite une touche du lanceur. Entrée : nom, « escape », « return », « ctrl+return », « backspace »,
    // « up », « down », « left », « right », « tab », « shift+tab », « ctrl+j » ou « ctrl+k ». Sortie : vrai si la
    // touche est prise (← est laissée au champ dans la liste ; → y entre dans l'aperçu, comme Tab). Échap ramène
    // l'aperçu à la liste, sinon vide la saisie, sinon ferme ; Ctrl + Entrée lance une nouvelle instance de
    // l'application retenue dans la liste, ou extrait l'archive retenue. Erreurs : aucune.
    // Dépendances : Logique.deplacer, dispo, bouger, entree, raccourci, fermer.
    function touche(nom) {
        if (nom === "escape") {
            if (sel.zone === "apercu") { sel = Logique.deplacer(sel, nom, dispo()); bouger() }
            else if (saisie !== "") saisie = ""
            else fermer()
            return true
        }
        if (nom === "return") { entree(); return true }
        if (nom === "ctrl+return") { raccourci(); return true }
        if (nom === "backspace") { saisie = saisie.slice(0, -1); return true }
        if (!["up", "down", "left", "right", "tab", "shift+tab", "ctrl+j", "ctrl+k"].includes(nom)) return false
        if (nom === "left" && sel.zone === "liste") return false
        sel = Logique.deplacer(sel, nom, dispo())
        bouger()
        return true
    }

    // bouger — note que la sélection a été déplacée à la main et retient ce qu'elle désigne. Entrées : aucune.
    // Sortie : aucune ; bouge devient vrai. Erreurs : aucune. Dépendances : bouge, retenir.
    function bouger() { bouge = true; retenir() }

    // choix — résultat et action désignés par la sélection. Entrées : aucune. Sortie : {resultat, action, cle} ou
    // null si rien n'est choisi ; la clé soumise au relevé d'usage est celle du résultat, ou « fen:<adresse> »
    // pour une vignette, que le relevé écarte.
    // Erreurs : aucune. Dépendances : sel, accueil, resultats, elements.
    function choix() {
        const z = sel.zone
        const r = z === "medaillons" ? accueil.medaillons[sel.index] : z === "puces" ? accueil.puces[sel.index] : choisi
        const e = z === "apercu" ? Logique.elementApercu(elements, sel) : null
        if (!r || (z === "apercu" && !e)) return null
        return { resultat: r, action: e ? e.action : r.principale, cle: e?.genre === "vignette" ? "fen:" + e.adresse : r.cle }
    }

    // entree — Entrée : exécute ce qui est choisi ; les actions de session ouvrent le menu de déconnexion, qui s'arme seul.
    // Entrées : aucune. Sortie : aucune. Erreurs : aucune ; sans choix, rien. Dépendances : choix, executer.
    function entree() {
        const c = choix()
        if (!c) return
        executer(c.action, c.cle)
    }

    // raccourci — Ctrl + Entrée : extrait l'archive de la ligne retenue (L4-32), ou lance une nouvelle instance de l'application de la ligne retenue (qu'elle ait
    // ou non des fenêtres), par le même chemin que « Nouvelle fenêtre », puis ferme. Entrées : aucune. Sortie : aucune.
    // Erreurs : aucune ; hors d'une ligne d'application ou d'archive de la liste, rien. Dépendances : sel, choisi, executer.
    function raccourci() {
        const extraire = sel.zone === "liste" ? choisi?.secondaires.find(a => a.genre === "extraire") : undefined
        if (extraire) executer(extraire, choisi.cle)
        else if (sel.zone === "liste" && choisi?.genre === "application")
            executer({ libelle: "Nouvelle fenêtre", genre: "nouvelle", cible: choisi.cle.slice(4) }, choisi.cle)
    }

    // choisir — sélectionne un élément au pointeur, puis l'exécute. Entrées : zone, index (dans la rangée pour
    // « apercu », qui garde sa ligne) ; rangee, « boutons » ou « vignettes » pour l'aperçu. Sortie : aucune.
    // Erreurs : aucune. Dépendances : sel, bouger, entree.
    function choisir(zone, index, rangee) {
        sel = zone === "apercu" ? { zone, rang: sel.rang, index, rangee } : { zone, rang: zone === "liste" ? index : sel.rang, index }
        bouger()
        entree()
    }

    // viser — retient une ligne de la liste sans l'exécuter (mouvement réel du pointeur, D461) : le dernier geste, souris
    // ou clavier, l'emporte. Entrée : index, rang de la ligne. Sortie : aucune. Erreurs : aucune ; ligne déjà retenue,
    // rien. Dépendances : bouger.
    function viser(index) {
        if (sel.zone === "liste" && sel.rang === index) return
        sel = { zone: "liste", rang: index, index }
        bouger()
    }

    // executer — soumet la clé au relevé d'usage, ferme le lanceur et fait exécuter l'action : aussitôt pour une copie
    // (sous Wayland, le presse-papiers n'est écrit que depuis une fenêtre qui a le focus) ; sinon par la scène
    // (Scene.executer), qui la fait partir une fois le fondu de sortie fini et le calque du lanceur retiré par le
    // compositeur, pour que l'action trouve le clavier rendu, comme si elle partait de son raccourci, ou aussitôt sans
    // fenêtre (coque d'essai hors écran) ; la scène la rend par son signal realiser.
    // Entrées : action, {libelle, genre (« amener », « lancer », « nouvelle », « action », « commande », « copier »,
    // « ouvrir », « extraire »), cible} ; cle, la clé notée au relevé d'usage (facultative ; une fenêtre n'y entre pas). Sortie : aucune.
    // Erreurs : aucune. Dépendances : memoire, realiser, scene.executer, ouvert.
    function executer(action, cle) {
        if (cle) memoire.noter(cle)
        if (action.genre !== "copier") return scene.executer(action)
        realiser(action)
        ouvert = false
    }

    // realiser — exécute une action. « nouvelle » lance toujours une nouvelle instance de l'entrée, sans amener.
    // Entrée : action (voir executer). Sortie : aucune. Erreurs : aucune ; une commande inconnue ne lance rien.
    // Dépendances : executeur, Hyprland.dispatch, Apps.commandeFocus, Applications (amenerOuLancer, lancerAction),
    // Apps.commandeLancement, Apps.commandeOuverture, Apps.commandeExtraction, sources (entrees, ligne), Quickshell (execDetached, clipboardText).
    function realiser(action) {
        if (executeur) executeur(action)
        else if (action.genre === "amener") Hyprland.dispatch(Apps.commandeFocus(action.cible))
        else if (action.genre === "lancer")
            Applications.amenerOuLancer(Array.from(sources.entrees).find(e => e.id === action.cible) ?? { id: action.cible })
        else if (action.genre === "nouvelle") Quickshell.execDetached(Apps.commandeLancement({ id: action.cible }))
        else if (action.genre === "action") Applications.lancerAction(action.cible)
        else if (action.genre === "copier") Quickshell.clipboardText = action.cible
        else if (action.genre === "ouvrir") Quickshell.execDetached(Apps.commandeOuverture(action.cible))
        else if (action.genre === "extraire") Quickshell.execDetached(Apps.commandeExtraction(action.cible))
        else if (action.genre === "commande") {
            const l = sources.ligne(action.cible)
            if (l) Quickshell.execDetached(l)
        }
    }

    // onOuvertChanged — à l'ouverture, repart d'une saisie vide sur l'accueil et relit les états des commandes ;
    // l'écran, le registre des attentions et l'action en attente sont l'affaire de la scène. Entrées : aucune.
    // Sortie : aucune. Erreurs : aucune. Dépendances : saisie, reprendre, sources.rafraichir.
    onOuvertChanged: {
        if (!ouvert) return
        saisie = ""
        reprendre()
        sources.rafraichir()
    }

    // reprendre — repose la sélection en tête de la vue, rien n'étant encore retenu : resultats et accueil peuvent ne
    // pas être à jour, et c'est borner qui retient l'élément de tête, à leur changement ou au plus tard au tour suivant.
    // Entrées : aucune. Sortie : aucune ; sel, cleChoisie, adresseChoisie et bouge repartent de zéro. Erreurs : aucune.
    // Dépendances : saisie, borner.
    function reprendre() {
        cleChoisie = ""
        adresseChoisie = ""
        bouge = false
        sel = { zone: saisie === "" ? "medaillons" : "liste", rang: 0, index: 0 }
        Qt.callLater(borner)
    }

    // onPresentChanged — la saisie n'est vidée qu'à la fin du fondu de sortie, quand la fenêtre est déchargée
    // (aussitôt sans fenêtre), sans quoi le cadre repasserait à l'accueil en s'effaçant ; la prochaine fenêtre naît sur
    // l'accueil.
    // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : present, saisie.
    onPresentChanged: if (!present) saisie = ""

    // onSaisieChanged — pose la sélection en tête de la vue, avant que la réponse effacée du calcul ne change les
    // résultats, puis soumet la saisie au calcul. Entrées : aucune. Sortie : aucune. Erreurs : aucune.
    // Dépendances : reprendre, calcul.demander.
    onSaisieChanged: {
        reprendre()
        calcul.demander(saisie)
    }
    // onResultatsChanged, onAccueilChanged — font suivre la sélection quand ce qui est affiché change. Entrées : aucune.
    // Sortie : aucune. Erreurs : aucune. Dépendances : borner.
    onResultatsChanged: borner()
    onAccueilChanged: borner()

    MemoireLanceur { id: memoire }
    Calcul { id: calcul; actif: lanceur.ouvert }
    Sources {
        id: sources
        actif: lanceur.present
        calcul: calcul
        poids: Logique.poids(memoire.usage, Date.now())
    }

    // Scène du lanceur : ouverture, registre des attentions, fenêtre, fondu de sortie et action différée. Le cadre
    // est tenu au tiers haut de l'écran, bord haut fixe : le centre de la scission y tombe, jamais plus haut que
    // cotes.retrait, et l'accueil, moins haut, garde le même bord haut. La scène ne reçoit pas d'executeur : realiser
    // lit celui du lanceur.
    Scene {
        id: scene
        cadre: Component { CadreLanceur {} }
        espace: lanceur.espace
        clavierExclusif: lanceur.clavierExclusif
        fenetree: lanceur.fenetree
        positionner: h => Math.max(lanceur.cotes.retrait, Math.round(h / 3 - lanceur.cotes.scission.height / 2))
        // onRealiser — exécute l'action que la scène fait partir. Entrée : action. Sortie : aucune. Erreurs : aucune.
        // Dépendances : realiser.
        onRealiser: action => lanceur.realiser(action)
    }

    IpcHandler {
        target: "lanceur"

        // basculer, ouvrir, fermer — ouvrent ou ferment le lanceur (SUPER + R appelle basculer). Sortie : aucune.
        function basculer(): void { lanceur.basculer() }
        function ouvrir(): void { lanceur.ouvert = true }
        function fermer(): void { lanceur.ouvert = false }

        // taper — ajoute du texte à la saisie d'un lanceur ouvert (essais). Entrée : texte. Sortie : aucune.
        function taper(texte: string): void { if (lanceur.ouvert) lanceur.saisie += texte }

        // touche — presse une touche dans un lanceur ouvert (essais). Entrée : nom (voir touche). Sortie : aucune.
        function touche(nom: string): void { if (lanceur.ouvert) lanceur.touche(nom) }

        // etat — état du lanceur en JSON : ouvert, saisie, vue, sel, cles (des résultats), medaillons et puces (clés
        // de l'accueil), apercu (genres de ses éléments), principal (libellé du bouton principal),
        // fenetre (vrai si elle existe), sortant (fenêtre en sortie), differee (vrai si une action attend le retrait du
        // calque), boutons (libellés des actions de l'aperçu),
        // largeur et hauteur du cadre, vignettes (affichées dans l'aperçu), liste (repères de la plaque et de la ligne
        // retenue, voir Liste.reperes), haut
        // (le haut du cadre dans la fenêtre, ou null sans fenêtre).
        // Sortie : texte. Erreurs : aucune. Dépendances : lanceur, fenetre.
        function etat(): string {
            const f = lanceur.fenetre
            return JSON.stringify({ ouvert: lanceur.ouvert, saisie: lanceur.saisie, vue: lanceur.vue, sel: lanceur.sel,
                cles: lanceur.resultats.map(r => r.cle), medaillons: lanceur.accueil.medaillons.map(r => r.cle),
                puces: lanceur.accueil.puces.map(r => r.cle), apercu: lanceur.elements.map(e => e.genre),
                principal: lanceur.libellePrincipal, fenetre: f !== null,
                sortant: lanceur.sortant, differee: lanceur.differee !== null, boutons: lanceur.boutons().map(a => a.libelle),
                largeur: f?.cadre.width ?? 0, hauteur: f?.cadre.height ?? 0, vignettes: f?.cadre.vignettes ?? 0,
                liste: f?.cadre.reperes() ?? null, haut: f?.cadre.parent.y ?? null })
        }
    }
}
