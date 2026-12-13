//@ pragma IconTheme DuneI
import QtQuick
import Quickshell
import Quickshell.Io
import Quickshell.Bluetooth
import "Theme"
import "Bluetooth"
import "Bluetooth/bluetooth.js" as Bt

// Coque d'essai du popover Bluetooth, dans une fenêtre offscreen.
// Rôle : ouvre une FloatingWindow qui porte une ancre de la taille d'un indicateur de la barre, et un
// PopoverBluetooth, dans un Loader pour pouvoir le détruire, branché sur un état factice : aucune action ne touche la
// radio réelle, et l'oubli d'un appareil le retire de la liste factice, comme BlueZ. tests/test_bluetooth.py
// (PopoverBluetoothTest) le pilote par IPC (cible « popover »).
// Garde de plateforme : la fenêtre n'est construite que sous offscreen, où elle ne paraît jamais à l'écran.
// Entrées : DUNEI_TOKENS_DIR, lu par Theme ; QT_QPA_PLATFORM=offscreen, posé par le test.
// Sortie : « essai : prêt » à l'ouverture de la fenêtre, et les lignes « essai : allumer <bool> », « essai :
// basculer <adresse> », « essai : appairer <adresse> », « essai : oublier <adresse> » et « essai : recherche <bool> »
// (à chaque changement de la demande de recherche). Commandes : voir chaque fonction de l'IpcHandler.
// Erreurs : celles de Theme et des liaisons, dans le journal. Dépendances : quickshell ≥ 0.3 (FloatingWindow,
// LazyLoader, IpcHandler), Quickshell.Bluetooth (BluetoothDeviceState), modules Theme, Composants et Bluetooth, par
// les liens posés sous cette racine.
ShellRoot {
    id: essai

    // journal — écrit une ligne lisible par le test. Entrées : cle, valeur. Sortie : aucune. Erreurs : aucune.
    function journal(cle, valeur) { console.info("essai : " + cle + " " + valeur) }
    // temoin — état d'un témoin de défilement du panneau (L2-33). Entrée : b, le BarreDefilement, ou undefined.
    // Sortie : {saisie, souris (zone du pointeur active), utile, active}, ou null sans témoin. Erreurs : aucune.
    // Dépendances : aucune.
    function temoin(b) { return b ? { saisie: b.saisie, souris: b.souris.enabled, utile: b.utile, active: b.active } : null }

    // Appareil factice : les membres de BluetoothDevice que lit le popover.
    component FauxAppareil: QtObject {
        property string name
        property string address
        property string icon
        property bool paired: false
        property bool connected: false
        property bool pairing: false
        property int state: connected ? BluetoothDeviceState.Connected : BluetoothDeviceState.Disconnected
        property bool batteryAvailable: false
        property real battery: 0
    }

    Component { id: fabriqueAppareil; FauxAppareil {} }
    FauxAppareil {
        id: bose; name: "Bose NC 700 Headphones"; address: "4C:87:5D:A2:58:8A"; icon: "audio-headset"
        paired: true; connected: true; batteryAvailable: true; battery: 0.62
    }
    FauxAppareil { id: souris; name: "Souris"; address: "11:22:33:44:55:66"; icon: "input-mouse"; paired: true }
    // Casque relié sans audio, comme le Bose après une reconnexion LE seule (recette du 2026-11-03).
    FauxAppareil {
        id: demi; name: "Casque"; address: "22:33:44:55:66:77"; icon: "audio-headset"; paired: true; connected: true
        property bool sansAudio: true
    }
    FauxAppareil { id: enceinte; name: "LE-Enceinte"; address: "77:88:99:AA:BB:CC"; icon: "audio-card" }
    FauxAppareil { id: anonyme; name: "AA-BB-CC-DD-EE-FF"; address: "AA:BB:CC:DD:EE:FF" }

    // État factice : les propriétés et les fonctions de EtatBluetooth qu'emploie le popover.
    QtObject {
        id: faux
        property bool disponible: true
        property bool allume: true
        property bool recherche: false
        onRechercheChanged: essai.journal("recherche", recherche)
        readonly property bool enRecherche: recherche && allume
        property var appareils: [bose, souris, demi, enceinte, anonyme]
        readonly property var connecte: appareils.find(a => pret(a)) ?? null
        // Les appareils par adresse, comme EtatBluetooth.parAdresse, que lit le popover.
        readonly property var parAdresse: Bt.indexer(appareils)
        function pret(a) { return !!a && a.connected && !a.sansAudio }
        readonly property string resumeTexte: !allume ? "Désactivé" : connecte
            ? connecte.name + (connecte.batteryAvailable ? " · " + Math.round(connecte.battery * 100) + " %" : "")
            : "Aucun appareil connecté"
        property var appairages: ({})
        signal echec(string adresse, string message)
        function allumer(actif) { essai.journal("allumer", actif) }
        function basculer(a) { essai.journal("basculer", a.address) }
        function appairer(a) {
            essai.journal("appairer", a.address)
            appairages = Object.assign({}, appairages, { [a.address]: true })
        }
        function finir(adresse) { const r = Object.assign({}, appairages); delete r[adresse]; appairages = r }
        // L'appareil oublié quitte la liste, comme BlueZ retire un appareil après forget().
        function oublier(a) {
            essai.journal("oublier", a.address)
            appareils = appareils.filter(x => x !== a)
        }
    }

    LazyLoader {
        activeAsync: Theme.ready && Qt.platform.pluginName === "offscreen"

        FloatingWindow {
            implicitWidth: 400
            implicitHeight: 40
            Component.onCompleted: essai.journal("prêt", true)

            Rectangle { id: cible; x: 300; width: 28; height: 28 }

            Loader {
                id: porteur
                sourceComponent: Component { PopoverBluetooth { ancre: cible; etat: faux } }
            }

            // Contenu tenu comme par l'hôte des popovers : posé dans cette fenêtre, la seule qui soit active.
            Loader { id: hebergeur; active: false; sourceComponent: porteur.item?.contenu ?? null }

            IpcHandler {
                id: ipc
                target: "popover"

                // heberger — passe le popover au contenu permanent, comme hébergé dans la barre : la fenêtre d'un
                // popover non hébergé n'est jamais active et ne reçoit aucune touche. Entrées : aucune.
                // Sortie : aucune. Erreurs : aucune. Dépendances : porteur, hebergeur.
                function heberger(): void { porteur.item.heberge = true; hebergeur.active = true }

                // ouvrir — ouvre ou ferme le popover. Entrée : valeur. Sortie : aucune. Dépendances : porteur.
                function ouvrir(valeur: bool): void { porteur.item.ouvert = valeur }

                // touche — frappe une touche dans la fenêtre du popover, comme le clavier (L2-32). Entrée : nom,
                // « tab », « majtab », « haut », « bas », « droite », « gauche », « entree » ou « espace ».
                // Sortie : aucune. Erreurs : popover fermé ou nom inconnu, TypeError au journal.
                // Dépendances : QtTest (TestEvent).
                function touche(nom: string): void {
                    const cles = { tab: Qt.Key_Tab, majtab: Qt.Key_Backtab, haut: Qt.Key_Up, bas: Qt.Key_Down,
                                   droite: Qt.Key_Right, gauche: Qt.Key_Left, entree: Qt.Key_Return,
                                   espace: Qt.Key_Space }
                    const e = Qt.createQmlObject("import QtTest; TestEvent {}", porteur.item.panneau)
                    e.keyClick(cles[nom], nom === "majtab" ? Qt.ShiftModifier : Qt.NoModifier, -1)
                    e.destroy()
                }

                // focus — nom de l'élément qui a le focus actif de la fenêtre du popover : « bascule » pour la
                // bascule d'en-tête, « recherche » pour le bouton de nouvelle recherche, « chevron » pour le chevron
                // d'une ligne, le libellé de la rangée sinon, vide si le focus est ailleurs ou nulle part.
                // Entrées : aucune. Sortie : texte. Erreurs : aucune ; popover fermé, vide.
                function focus(): string {
                    const noms = { bascule: "bascule", boutonRecherche: "recherche", chevron: "chevron" }
                    let o = porteur.item?.panneau?.Window.window?.activeFocusItem ?? null
                    while (o && !noms[o.objectName] && !(o.dnMembre === true && o.text !== undefined)) o = o.parent
                    return !o ? "" : noms[o.objectName] ?? o.text
                }

                // marque — couleurs de la bascule d'en-tête en JSON : {couleur (glyphe), disque, texte (texte de
                // l'état, sur accent quand elle est allumée), accent (accent autonome du thème)}.
                // Entrées : aucune. Sortie : texte. Erreurs : TypeError si le panneau n'existe pas.
                function marque(): string {
                    const b = essai.trouver(porteur.item.panneau, o => o.objectName === "bascule")
                    return JSON.stringify({ couleur: String(b.glyphe.couleur), disque: String(b.disque.color),
                                            texte: String(b.etat.texteCible),
                                            accent: String(Theme.color.accentStandalone) })
                }

                // finirRecherche — la recherche de l'état factice s'arrête, comme l'adaptateur qui cesse de balayer.
                // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : faux.
                function finirRecherche(): void { faux.recherche = false }

                // rechercher — le clic du bouton « Rechercher les appareils ». Entrées : aucune. Sortie : aucune.
                // Erreurs : TypeError si le panneau n'existe pas. Dépendances : porteur.
                function rechercher(): void { porteur.item.panneau.relancer() }

                // duree — raccourcit la durée de la recherche, pour l'essai de son arrêt. Entrée : ms. Sortie : aucune.
                function duree(ms: int): void { porteur.item.dureeRecherche = ms }

                // detruire — détruit le popover, ouvert ou non. Entrées : aucune. Sortie : aucune.
                function detruire(): void { porteur.active = false }

                // recherche — demande de recherche de l'état factice, en JSON. Sortie : texte.
                function recherche(): string { return JSON.stringify(faux.recherche) }

                // panneau — état du panneau construit, en JSON ; {} s'il n'existe pas.
                // Sortie : {titre, etat, bascule {actif, allumee}, mes et proches (adresses des lignes montrées, dans
                // l'ordre), deplie, lignes (adresse → {nom, icone, statut, apparition, y, hauteur}), exclusif,
                // fermeAuDepart, retenu, glisse (une ligne glisse), defile et hauteurMes (défilement et hauteur de
                // « Mes appareils »), temoinMes et temoinProches (témoins de défilement des deux listes, voir
                // essai.temoin)}. Erreurs : aucune.
                function panneau(): string {
                    const p = porteur.item?.panneau
                    if (!p) return "{}"
                    const bascule = essai.trouver(p, o => o.objectName === "bascule")
                    const lignes = {}
                    for (const d of Object.values(p.delegues)) lignes[d.cle] = {
                        nom: d.rangee.text, icone: d.icone, statut: d.statut, apparition: d.apparition.value, y: d.y,
                        hauteur: d.height,
                    }
                    return JSON.stringify({
                        titre: "Bluetooth", etat: p.etat.resumeTexte,
                        bascule: { actif: bascule.enabled, allumee: bascule.checked },
                        mes: p.listeVisible ? p.mes.ordre.filter(c => p.mes.delegues[c]?.montre) : [],
                        proches: p.listeVisible ? p.proches.ordre.filter(c => p.proches.delegues[c]?.montre) : [],
                        deplie: p.deplie, lignes,
                        exclusif: porteur.item.exclusif, fermeAuDepart: porteur.item.fermeAuDepart,
                        retenu: porteur.item.retenu,
                        hauteurProches: p.hauteurProches, hauteurLigne: p.hauteurLigne,
                        glisse: Object.values(p.delegues).some(d => d.decalage.moving), occupe: p.occupe,
                        defile: essai.trouver(p, o => o.objectName === "listeMes").contentY,
                        hauteurMes: essai.trouver(p, o => o.objectName === "listeMes").height,
                        defileProches: essai.trouver(p, o => o.objectName === "listeProches").contentY,
                        hauteurVueProches: essai.trouver(p, o => o.objectName === "listeProches").height,
                        fonduContenu: p.fonduContenu, fonduDisque: p.fonduDisque,
                        temoinMes: essai.temoin(p.temoinMes), temoinProches: essai.temoin(p.temoinProches),
                    })
                }
                // puisLire — appelle une fonction de cette cible puis rend l'état du panneau dans la même passe.
                // Entrées : fonction, son nom ; argument, passé tel quel. Sortie : texte JSON, voir panneau.
                function puisLire(fonction: string, argument: string): string {
                    ipc[fonction](argument)
                    return panneau()
                }

                // fondus — pose les deux fondus du panneau et rend les opacités effectives (produit des opacités de
                // l'élément et de ses parents jusqu'au panneau) de la bascule et du titre de l'en-tête, en JSON.
                // Entrées : contenu, disque (réels, en chaîne). Sortie : {bascule, titre}. Erreurs : aucune.
                function fondus(contenu: string, disque: string): string {
                    const p = porteur.item.panneau
                    p.fonduContenu = Number(contenu)
                    p.fonduDisque = Number(disque)
                    const effective = o => {
                        let v = 1
                        for (let i = o; i && i !== p.parent; i = i.parent) v *= i.opacity
                        return v
                    }
                    return JSON.stringify({ bascule: effective(essai.trouver(p, o => o.objectName === "bascule")),
                                            titre: effective(essai.trouver(p, o => o.text === "Bluetooth")) })
                }
                // remplir — ajoute six appareils appairés, pour que « Mes appareils » dépasse sa hauteur et défile.
                // Entrées : aucune. Sortie : aucune. Erreurs : aucune.
                // vider — tous les appareils quittent la liste en même temps. Entrées : aucune. Sortie : aucune.
                // Erreurs : aucune. Dépendances : faux.
                function vider(): void { faux.appareils = [] }
                function remplir(): void {
                    const c = proprietes => fabriqueAppareil.createObject(essai, proprietes)
                    faux.appareils = faux.appareils.concat(Array.from({ length: 6 }, (_, i) =>
                        c({ name: "Appairé " + i, address: "00:00:00:00:00:0" + i, paired: true })))
                }
                // reduit — impose ou lève la préférence de mouvement réduit. Entrée : valeur. Sortie : aucune.
                // Erreurs : aucune. Dépendances : Theme.
                function reduit(valeur: bool): void { Theme.mouvementReduit = valeur }
                // remplirProches — ajoute six appareils non appairés (« Proche 0 » à « Proche 5 »), pour que « Autres
                // appareils » dépasse sa hauteur et défile. Entrées : aucune. Sortie : aucune. Erreurs : aucune.
                // Dépendances : faux, fabriqueAppareil.
                function remplirProches(): void {
                    const c = proprietes => fabriqueAppareil.createObject(essai, proprietes)
                    faux.appareils = faux.appareils.concat(Array.from({ length: 6 }, (_, i) =>
                        c({ name: "Proche " + i, address: "00:00:00:00:01:0" + i, paired: false })))
                }
                // retirerAppareil — l'appareil d'adresse donnée quitte la liste, sans passer par « Oublier ». Entrée :
                // adresse. Sortie : aucune. Erreurs : aucune ; une adresse inconnue ne change rien. Dépendances : faux.
                function retirerAppareil(adresse: string): void {
                    faux.appareils = faux.appareils.filter(x => x.address !== adresse)
                }
                // reinitialiser, defiler — rendent le panneau à neuf ; font défiler « Mes appareils ».
                // Entrée : y (defiler).
                function reinitialiser(): void { porteur.item.panneau.reinitialiser() }
                function defiler(y: string): void {
                    essai.trouver(porteur.item.panneau, o => o.objectName === "listeMes").contentY = Number(y)
                }
                // defilerProches — fait défiler « Autres appareils ». Entrée : y. Sortie : aucune. Erreurs : aucune.
                // Dépendances : essai.trouver.
                function defilerProches(y: string): void {
                    essai.trouver(porteur.item.panneau, o => o.objectName === "listeProches").contentY = Number(y)
                }

                // choisir — clic sur la ligne de l'appareil d'adresse donnée. Entrée : adresse.
                function choisir(adresse: string): void { porteur.item.panneau.delegues[adresse].rangee.active() }
                // deplier — clic sur le chevron de la ligne d'adresse donnée. Entrée : adresse.
                function deplier(adresse: string): void { porteur.item.panneau.delegues[adresse].deplier() }
                // oublier — clic sur « Oublier cet appareil » de la ligne dépliée. Entrées : aucune.
                function oublier(): void {
                    const p = porteur.item.panneau
                    essai.trouver(p, o => o.text === "Oublier cet appareil" && o.visible).active()
                }
                // echouer — l'appairage de l'appareil d'adresse donnée échoue. Entrée : adresse.
                function echouer(adresse: string): void {
                    faux.finir(adresse)
                    faux.echec(adresse, "Appairage impossible")
                }
                // appaire — l'appairage de l'appareil d'adresse donnée réussit. Entrée : adresse.
                function appaire(adresse: string): void {
                    const a = faux.appareils.find(x => x.address === adresse)
                    faux.finir(adresse)
                    a.paired = true
                }
                // connecter — change l'état relié d'un appareil, ce qui réordonne les lignes, comme une connexion.
                // Entrées : adresse ; valeur, « true » ou « false ». Sortie : aucune. Erreurs : TypeError si l'adresse
                // est inconnue.
                function connecter(adresse: string, valeur: string): void {
                    faux.appareils.find(x => x.address === adresse).connected = valeur === "true"
                }
                // cacherPanneau — cache ou montre le panneau construit, comme le fait le cadre des popovers hébergés
                // d'un popover fermé (son contenu reste construit mais n'est plus visible).
                // Entrée : valeur, vrai pour le cacher. Sortie : aucune. Erreurs : aucune ; sans panneau, rien.
                function cacherPanneau(valeur: bool): void {
                    if (porteur.item?.panneau) porteur.item.panneau.visible = !valeur
                }
                // mesurer — mesure de coût du tri : charge 80 faux appareils, dont 70 anonymes (nom réduit à
                // l'adresse), puis change cent fois le nom d'un appareil nommé, et rend en JSON {reevaluations, ms},
                // le nombre de réévaluations de panneau.tri et le temps cumulé de l'ensemble, en millisecondes.
                // Entrées : aucune. Sortie : texte. Erreurs : TypeError si le panneau n'existe pas (ouvrir d'abord).
                // Dépendances : porteur, faux, fabriqueAppareil.
                function mesurer(): string {
                    const p = porteur.item.panneau
                    let n = 0
                    const compter = () => n++
                    p.triChanged.connect(compter)
                    const debut = Date.now()
                    const hex = i => ("0" + i.toString(16).toUpperCase()).slice(-2)
                    faux.appareils = Array.from({ length: 80 }, (_, i) => fabriqueAppareil.createObject(essai, {
                        address: "00:00:00:00:00:" + hex(i), paired: i % 4 === 0,
                        name: i < 10 ? "Appareil " + i : "00-00-00-00-00-" + hex(i) }))
                    const cible = faux.appareils[0]
                    for (let i = 0; i < 100; i++) cible.name = "Appareil renommé " + i
                    p.triChanged.disconnect(compter)
                    return JSON.stringify({ reevaluations: n, ms: Date.now() - debut })
                }
                // survoler — pose le pointeur au milieu de l'élément portant ce libellé (rangée ou en-tête), sur le
                // bouton de recherche (« recherche »), ou, pour un nom vide, au coin haut gauche du panneau : le
                // pointeur reste dans le panneau, hors des listes. Entrée : nom. Sortie : aucune.
                // Erreurs : élément absent, le pointeur va au même coin ; sans panneau, TypeError au journal.
                // Dépendances : QtTest (TestEvent).
                function survoler(nom: string): void {
                    const p = porteur.item.panneau
                    const e = Qt.createQmlObject("import QtQuick; import QtTest; TestEvent {}", p)
                    const r = nom === "recherche" ? essai.trouver(p, o => o.objectName === "boutonRecherche")
                        : nom === "" ? null : essai.trouver(p, o => o.text === nom)
                    if (r) e.mouseMove(r, r.width / 2, r.height / 2, -1, Qt.NoButton, Qt.NoModifier)
                    else e.mouseMove(p, 1, 1, -1, Qt.NoButton, Qt.NoModifier)
                    e.destroy()
                }
                // retirer — un appareil quitte la liste de l'état factice, comme un appareil temporaire que BlueZ
                // retire 30 s après la fin d'une recherche. Entrée : adresse. Sortie : aucune. Erreurs : aucune ;
                // une adresse inconnue ne retire rien. Dépendances : faux.
                function retirer(adresse: string): void {
                    faux.appareils = faux.appareils.filter(a => a.address !== adresse)
                }
                // ajouter — un appareil voisin, nommé et non appairé, rejoint la liste de l'état factice.
                // Entrées : nom ; adresse. Sortie : aucune. Erreurs : aucune. Dépendances : faux, fabriqueAppareil.
                function ajouter(nom: string, adresse: string): void {
                    faux.appareils = faux.appareils.concat([fabriqueAppareil.createObject(essai,
                        { name: nom, address: adresse })])
                }
                // mesure — hauteur et clés ordonnées des deux listes, en JSON, pour juger d'un gel.
                // Entrées : aucune. Sortie : {gel, hauteurMes, hauteurProches, cleMes, cleProches, entete,
                // opaciteEntete, survol}, où entete dit si l'en-tête « Mes appareils » est visible, opaciteEntete donne
                // l'opacité de son porteur (son ressort), et survol dit si le pointeur est dans la zone de gel
                // (survolListes). Erreurs : TypeError sans panneau.
                function mesure(): string {
                    const p = porteur.item.panneau
                    const entete = essai.trouver(p, o => o.text === "Mes appareils")
                    return JSON.stringify({ gel: p.mes.gel, hauteurMes: p.mes.implicitHeight,
                        hauteurProches: p.proches.implicitHeight, cleMes: p.mes.ordre, cleProches: p.proches.ordre,
                        entete: entete.visible, opaciteEntete: entete.parent.opacity, survol: p.survolListes })
                }
                // echecs — message d'échec d'une ligne et sa couleur, en JSON : {erreurs (adresse → message),
                // couleur (encre du statut de la ligne), erreur (jeton color.error)}. Entrée : adresse.
                // Erreurs : TypeError si la ligne n'existe pas. Dépendances : panneau.delegues.
                function echecs(adresse: string): string {
                    const p = porteur.item.panneau
                    const rangee = p.delegues[adresse].rangee
                    return JSON.stringify({ erreurs: p.erreurs, couleur: String(rangee.encreSecondaire),
                                            erreur: String(Theme.color.error) })
                }
                // activiteRecherche — couleur du premier grain de l'indicateur de recherche, et les deux couleurs que
                // les jetons du rôle donnent à l'état actif et à l'état atténué, en JSON : {couleur, active, sourdine}.
                // Entrées : aucune. Erreurs : TypeError sans panneau. Dépendances : Theme (stateColors), Activite.
                function activiteRecherche(): string {
                    const a = essai.trouver(porteur.item.panneau, o => o.objectName === "activiteRecherche")
                    const t = etat => String(Theme.stateColors(a.role, etat, "rest").fill)
                    return JSON.stringify({ couleur: String(a.repeteur.itemAt(0).color), active: t("active"),
                                            sourdine: t("activeMuted") })
                }
                // couper — la radio est coupée. Entrées : aucune.
                function couper(): void { faux.allume = false }
            }
        }
    }

    // trouver — premier descendant visuel qui vérifie un prédicat, en profondeur.
    // Entrées : racine, Item ; test, fonction(Item) → bool. Sortie : l'Item, ou null. Erreurs : aucune.
    function trouver(racine, test) {
        for (const enfant of racine.children) {
            if (test(enfant)) return enfant
            const t = trouver(enfant, test)
            if (t) return t
        }
        return null
    }
}
