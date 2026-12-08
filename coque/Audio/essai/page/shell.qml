//@ pragma IconTheme DuneI
//@ pragma Env QSG_DISTANCEFIELD_ANTIALIASING=gray
import QtQuick
import Quickshell
import Quickshell.Io
import "Theme"
import "Composants"
import "Audio"

// Coque d'essai de la page Son de l'application Paramètres (L2-66).
// Rôle : pose une PageSon dans une FloatingWindow de la largeur de la zone de page de l'application, sous un cadre qui
// déclare, comme le conteneur de page, l'arbitre du curseur (dnVue) et le relief « Doux » (dnRelief). La page est
// branchée sur un état factice, celui du banc du popover, qui journalise chaque action et la garde des gestes : aucune
// action ne touche PipeWire. Les flux de lecture sont des nœuds factices, des façades JavaScript dont chaque membre se
// lit sur une réserve QtObject (comme le banc de EtatFlux) : le volume et la sourdine qu'écrit la page restent dans
// la réserve. La page ne lie pas ses flux (lierFlux faux) et n'écoute aucun niveau (ecoute faux) tant qu'un test ne
// l'allume pas. tests/test_audio.py (PageSonTest) la pilote par IPC (cible « page ») sous la plateforme offscreen ;
// lancée dans la session, elle sert aussi aux captures de la page sur ses seuls appareils factices.
// Entrées : DUNEI_TOKENS_DIR, lu par Theme ; QT_QPA_PLATFORM=offscreen, posé par le test.
// Sortie : « essai : prêt » à l'ouverture de la fenêtre, puis les lignes « essai : poserGardeGeste », « essai :
// reglerVolume <pourcent> », « essai : reglerMicro <pourcent> », « essai : basculerSon », « essai : basculerMicro »,
// « essai : choisirSortie <nom> », « essai : choisirEntree <nom> ». Commandes : voir chaque fonction de l'IpcHandler.
// Erreurs : celles de Theme et des liaisons, dans le journal. Dépendances : quickshell ≥ 0.3 (FloatingWindow,
// LazyLoader, IpcHandler), QtTest (TestEvent), PageSon et VueCurseur, par les liens Audio, Composants, Theme,
// Parametres, Reseau, Barre, Deconnexion et Applications posés sous cette racine.
ShellRoot {
    id: essai

    // Flux factices passés à la page (façades), et leurs réserves, par clé.
    property var noeuds: []
    property var reserves: ({})
    // Hauteurs successives du pli de la rangée vide, relevées à chacun de ses changements depuis l'ouverture, et celles
    // du pli de chaque rangée de flux depuis sa création, par clé : un pli qui roule au ressort y laisse des hauteurs
    // intermédiaires, un pli posé sans animation n'en laisse aucune.
    property var relevesVide: []
    property var relevesFlux: ({})

    // journal — écrit une ligne lisible par le test. Entrées : cle ; valeur, facultative. Sortie : aucune.
    // Erreurs : aucune. Dépendances : console.
    function journal(cle, valeur = "") { console.info(("essai : " + cle + " " + valeur).trim()) }

    // facade — flux factice vu par la page. Chaque membre est lu sur la réserve à chaque lecture : une liaison qui le
    // lit dépend ainsi de la propriété de la réserve et se réévalue à son changement ; audio rend la réserve elle-même,
    // dont la page lit et écrit volume et muted. Entrée : r, réserve (Reserve). Sortie : objet {id, name, isStream,
    // isSink, audio, ready, properties}. Erreurs : aucune. Dépendances : aucune.
    function facade(r) {
        return { get id() { return r.ident }, get name() { return r.name }, get isStream() { return true },
                 get isSink() { return true }, get audio() { return r }, get ready() { return true },
                 get properties() { return r.properties } }
    }

    // trouver — premier descendant visuel qui vérifie un prédicat, en profondeur. Entrées : racine, Item ; test,
    // fonction(Item) → bool. Sortie : l'Item, ou null. Erreurs : aucune. Dépendances : aucune.
    function trouver(racine, test) {
        for (const enfant of racine?.children ?? []) {
            if (test(enfant)) return enfant
            const t = trouver(enfant, test)
            if (t) return t
        }
        return null
    }

    // tous — descendants visuels qui vérifient un prédicat, rangés de haut en bas dans la page. Entrées : racine, Item ;
    // test, prédicat ; page, l'Item dont le repère ordonne. Sortie : tableau d'Items. Erreurs : aucune.
    function tous(racine, test, page) {
        const sortie = []
        const parcourir = r => { for (const e of r?.children ?? []) { if (test(e)) sortie.push(e); parcourir(e) } }
        parcourir(racine)
        return sortie.sort((a, b) => a.mapToItem(page, 0, 0).y - b.mapToItem(page, 0, 0).y)
    }

    // Réserve d'un flux factice : les membres de PwNode et de PwNodeAudio que lisent EtatFlux et la page,
    // l'identifiant sous le nom « ident » (« id » est réservé en QML).
    component Reserve: QtObject {
        property int ident
        property string name
        property var properties: null
        property real volume: 0.5
        property bool muted: false
    }
    Component { id: fabrique; Reserve {} }

    // Appareil factice : les membres de PwNode que lisent audio.js et la page.
    component FauxNoeud: QtObject {
        property string name
        property string description
        property string nickname
        property var properties: ({})
    }
    Component { id: fabriqueNoeud; FauxNoeud {} }
    FauxNoeud { id: hautParleurs; name: "alsa_output.pci-0000_04_00.6.analog-stereo"; description: "Haut-parleurs" }
    FauxNoeud { id: bose; name: "bluez_output.4C_87_5D_A2_58_8A.1"; description: "Bose NC 700" }
    FauxNoeud { id: microIntegre; name: "alsa_input.pci-0000_04_00.6.digital"; description: "Micro intégré" }
    FauxNoeud { id: prise; name: "alsa_input.pci-0000_04_00.6.analog-stereo"; description: "Prise casque" }

    // État factice : les propriétés et les fonctions de EtatAudio qu'emploie la page.
    QtObject {
        id: faux
        property var sorties: [hautParleurs, bose]
        property var entrees: [microIntegre, prise]
        property var sortie: hautParleurs
        property var entree: microIntegre
        readonly property bool presente: sorties.length > 0
        property int volume: 50
        property int niveauMicro: 100
        property bool muet: false
        property bool micMuet: false
        // Vrai pour que reglerVolume retienne le volume jusqu'à « renvoyer », comme un PipeWire en retard.
        property bool differe: false
        property var enAttente: null
        function poserGardeGeste() { essai.journal("poserGardeGeste") }
        function reglerVolume(p) { essai.journal("reglerVolume", p); if (differe) enAttente = p; else volume = p }
        function reglerMicro(p) { essai.journal("reglerMicro", p); niveauMicro = p }
        function basculerSon() { essai.journal("basculerSon"); muet = !muet }
        function basculerMicro() { essai.journal("basculerMicro"); micMuet = !micMuet }
        function choisirSortie(n) { essai.journal("choisirSortie", n.description) }
        function choisirEntree(n) { essai.journal("choisirEntree", n.description) }
    }

    LazyLoader {
        activeAsync: Theme.ready

        FloatingWindow {
            id: fenetre
            readonly property real marge: Theme.reglages?.pageMargin ?? 0
            title: "essai-son"
            implicitWidth: (Theme.reglages?.windowWidth ?? 0) - (Theme.reglages?.sidebarWidth ?? 0)
            // Hauteur d'une fenêtre de Paramètres : le pointeur du test n'y vise que l'en-tête et le haut de la carte des
            // applications ; les gestes sur les rangées passent par leurs signaux, où qu'elles soient.
            implicitHeight: Theme.reglages?.windowHeight ?? 0
            color: Theme.color?.surfaceWindow ?? "transparent"
            Component.onCompleted: essai.journal("prêt")

            // Cadre de la page : arbitre du curseur et relief « Doux », comme dans l'application Paramètres.
            Item {
                id: cadre
                anchors.fill: parent
                property VueCurseur dnVue: VueCurseur {}
                readonly property bool dnRelief: true

                PageSon {
                    id: page
                    x: fenetre.marge
                    y: fenetre.marge
                    width: parent.width - 2 * fenetre.marge
                    etat: faux
                    noeudsFlux: essai.noeuds
                    lierFlux: false
                    ecoute: false
                }
            }

            // Relevés de la hauteur du pli de la rangée vide et de celui de chaque rangée de flux, à chacun de leurs
            // changements (voir relevesVide et relevesFlux).
            Connections {
                target: page.vide
                function onImplicitHeightChanged() { essai.relevesVide.push(page.vide.implicitHeight) }
            }
            Connections {
                target: page.flux
                function onItemAdded(index, item) {
                    const releves = essai.relevesFlux[item.cle] = [item.implicitHeight]
                    item.implicitHeightChanged.connect(() => releves.push(item.implicitHeight))
                }
            }

            IpcHandler {
                target: "page"

                // etat — état de la page, lu par le test. Entrées : aucune. Sortie : JSON {phrase ; sections, les titres
                // de section visibles, de haut en bas ; couleurSortie, la couleur du titre de la section Sortie ; sorties
                // et entrees, les rangées d'appareils ({nom, aide, pleine, glyphe, poids, teinteTitre, montre, hauteur,
                // hauteurPleine}) ; jaugeSortie et jaugeMicro ({valeur, coupe, icone, niveau, texte}) ; applications,
                // une entrée par ligne du modèle des flux ({cle, nom, aide, initiale, montre, inerte, part, hauteur, la
                // hauteur du pli, hauteurPleine, celle de la rangée dépliée, actif, coupee, valeur, opacite, desaturee,
                // teinteTitre, titreElide et aideElidee, vrais quand le titre ou l'aide sont élidés, niveau, l'activité
                // de son écoute}) ; plus et vide, le libellé de la rangée de fin montrée, vide sinon ; hauteurVide, la
                // hauteur du pli de la rangée vide, et videPleine, celle de la rangée dépliée ; relevesVide et
                // relevesFlux (voir essai.relevesVide) ; fige ; niveaux ({sortie, micro} : {nom, actif, ecoute})}.
                // Erreurs : aucune. Dépendances : essai.trouver, essai.tous.
                function etat(): string {
                    const objet = (racine, nom) => essai.trouver(racine, o => o.objectName === nom)
                    const titre = l => essai.trouver(l, o => o.text === l.libelle && o.font !== undefined)
                    // La rangée d'un appareil est posée dans un pli (Ligne, colonne du pli, pli).
                    const lignes = nom => essai.tous(objet(page, nom), o => o.objectName === "appareil" && o.visible, page)
                        .map(l => {
                            const m = essai.trouver(l, o => o.indicateur !== undefined && o.plein !== undefined)
                            return { nom: l.libelle, aide: l.aide, pleine: m.children[0].pleine, glyphe: String(m.glyphe),
                                     poids: titre(l).font.weight, teinteTitre: String(titre(l).color),
                                     montre: l.parent.parent.montre, hauteur: l.parent.parent.implicitHeight,
                                     hauteurPleine: l.implicitHeight }
                        })
                    const jauge = j => ({ valeur: Math.round(j.value), coupe: j.coupe, icone: j.icone, niveau: j.niveau,
                                          texte: j.parent.parent.children[1].text })
                    const applications = Array.from({ length: page.flux.count }, (_, i) => page.flux.itemAt(i)).map(d => {
                        const r = d.rangee, image = objet(r, "imageFlux")
                        // Texte de l'aide : le premier texte de la rangée qui la porte ; l'aide d'un flux n'est jamais
                        // son nom (audio.js, aideFlux), ce n'est donc jamais le titre.
                        const aide = r.aide ? essai.trouver(r, o => o.text === r.aide && o.font !== undefined) : null
                        return { cle: d.cle, nom: r.libelle, aide: r.aide, initiale: d.initiale, montre: d.montre,
                                 inerte: d.inerte, part: d.part, hauteur: d.implicitHeight, hauteurPleine: r.implicitHeight,
                                 actif: r.jauge.enabled, coupee: r.coupee,
                                 valeur: Math.round(r.jauge.value), opacite: image?.opacity ?? -1,
                                 desaturee: image?.layer.enabled ?? false, teinteTitre: String(titre(r).color),
                                 titreElide: titre(r).truncated, aideElidee: aide?.truncated ?? false,
                                 niveau: d.niveau.actif }
                    })
                    const niveau = n => ({ nom: n.noeud?.name ?? "", actif: n.actif, ecoute: n.ecoute })
                    return JSON.stringify({
                        phrase: page.phrase,
                        sections: essai.tous(page, o => o.objectName === "titre" && o.visible, page).map(o => o.text),
                        couleurSortie: String(objet(page.sectionSortie, "titre").color),
                        sorties: lignes("sorties"), entrees: lignes("entrees"),
                        jaugeSortie: jauge(page.jaugeSortie), jaugeMicro: jauge(page.jaugeMicro),
                        applications,
                        plus: page.plus.montre ? objet(page.plus, "plus").libelle : "",
                        vide: page.vide.montre ? objet(page.vide, "vide").libelle : "",
                        hauteurVide: page.vide.implicitHeight, videPleine: objet(page.vide, "vide").implicitHeight,
                        relevesVide: essai.relevesVide, relevesFlux: essai.relevesFlux,
                        fige: page.etatFlux.fige,
                        niveaux: { sortie: niveau(page.niveauSortie), micro: niveau(page.niveauMicro) }
                    })
                }

                // cliquerIcone — clic sur l'icône d'une jauge, qui coupe ou rétablit ce qu'elle règle. Entrée : nom, son
                // objectName (« jaugeSortie », « jaugeMicro », « jaugeFlux:<application> »). Sortie : aucune. Erreurs :
                // jauge introuvable, TypeError au journal. Dépendances : essai.trouver, Jauge (zoneIcone).
                function cliquerIcone(nom: string): void { essai.trouver(page, o => o.objectName === nom).zoneIcone.clicked(null) }

                // choisir — clic sur la rangée d'un appareil. Entrées : section, « sortie » ou « micro » ; nom, le
                // libellé de la rangée. Sortie : aucune. Erreurs : rangée introuvable, TypeError au journal.
                // Dépendances : essai.trouver, Ligne (clique).
                function choisir(section: string, nom: string): void {
                    const s = section === "sortie" ? page.sectionSortie : page.sectionMicro
                    essai.trouver(s, o => o.objectName === "appareil" && o.libelle === nom).clique()
                }

                // tenir — la jauge nommée est prise et amenée à une valeur, comme au glisser de la souris, sans être
                // lâchée. Entrées : nom, son objectName ; valeur, entier en chaîne. Sortie : la valeur de la jauge,
                // arrondie, en texte. Erreurs : jauge introuvable, TypeError au journal. Dépendances : essai.trouver,
                // T.Slider (pressed, value, moved).
                function tenir(nom: string, valeur: string): string {
                    const j = essai.trouver(page, o => o.objectName === nom)
                    j.pressed = true
                    j.value = Number(valeur)
                    j.moved()
                    return String(Math.round(j.value))
                }
                // lacher — lâche la jauge nommée, prise par tenir, comme au relâchement de la souris. Entrée : nom, son
                // objectName. Sortie : aucune. Erreurs : jauge introuvable, TypeError au journal. Dépendances :
                // essai.trouver, T.Slider (pressed).
                function lacher(nom: string): void { essai.trouver(page, o => o.objectName === nom).pressed = false }
                // valeur — valeur affichée par la jauge nommée. Entrée : nom, son objectName. Sortie : la valeur,
                // arrondie, en texte. Erreurs : jauge introuvable, TypeError au journal et réponse vide. Dépendances :
                // essai.trouver.
                function valeur(nom: string): string { return String(Math.round(essai.trouver(page, o => o.objectName === nom).value)) }

                // renvoyer — rend le volume retenu par l'état factice (differe), comme l'écho tardif de PipeWire.
                // Entrées, sortie : aucune. Erreurs : aucune ; sans volume retenu, rien. Dépendances : faux (enAttente,
                // volume).
                function renvoyer(): void {
                    if (faux.enAttente === null) return
                    faux.volume = faux.enAttente
                    faux.enAttente = null
                }

                // poser — change une valeur de l'état factice, comme une touche ou une autre application.
                // Entrées : cle (« volume », « niveauMicro », « muet », « micMuet », « differe ») ; valeur, en JSON.
                // Sortie : aucune. Erreurs : JSON illisible, au journal. Dépendances : faux.
                function poser(cle: string, valeur: string): void { faux[cle] = JSON.parse(valeur) }

                // defaut — un appareil nouveau paraît et devient le défaut d'un sens (le Bose qui se connecte).
                // Entrées : sens, « sortie » ou « entree » ; nom, le nom de son nœud. Sortie : aucune. Erreurs : aucune.
                // Dépendances : fabriqueNoeud, faux.
                function defaut(sens: string, nom: string): void {
                    const n = fabriqueNoeud.createObject(essai, { name: nom, description: "Bose NC 700" })
                    if (sens === "entree") { faux.entrees = faux.entrees.concat([n]); faux.entree = n }
                    else { faux.sorties = faux.sorties.concat([n]); faux.sortie = n }
                }

                // brancher — un appareil nouveau paraît dans la liste d'un sens, sans en devenir le défaut.
                // Entrées : sens, « sortie » ou « entree » ; nom, sa description. Sortie : aucune. Erreurs : aucune.
                // Dépendances : fabriqueNoeud, faux.
                function brancher(sens: string, nom: string): void {
                    const n = fabriqueNoeud.createObject(essai, { name: "alsa_output.usb-essai", description: nom })
                    if (sens === "entree") faux.entrees = faux.entrees.concat([n])
                    else faux.sorties = faux.sorties.concat([n])
                }
                // debrancher — un appareil posé par brancher quitte la liste d'un sens (casque éteint), puis son nœud
                // est détruit, comme un PwNode retiré par PipeWire. Entrées : sens ; nom, sa description. Sortie :
                // aucune. Erreurs : un appareil déclaré dans la coque d'essai ne peut être détruit (journal).
                // Dépendances : faux, Qt.callLater.
                function debrancher(sens: string, nom: string): void {
                    const liste = sens === "entree" ? faux.entrees : faux.sorties
                    const n = liste.find(x => x.description === nom)
                    if (sens === "entree") faux.entrees = liste.filter(x => x !== n)
                    else faux.sorties = liste.filter(x => x !== n)
                    Qt.callLater(() => n.destroy())
                }

                // ajouter — un flux de lecture paraît, lié ; la liste des nœuds est remplacée, comme Pipewire.nodes.
                // Entrée : json, {id, name, volume, properties}. Sortie : aucune. Erreurs : JSON illisible, au journal.
                // Dépendances : fabrique (Reserve), essai.facade, essai.reserves, essai.noeuds.
                function ajouter(json: string): void {
                    const d = JSON.parse(json)
                    const r = fabrique.createObject(essai, { ident: d.id, name: d.name, volume: d.volume,
                                                             properties: d.properties })
                    essai.reserves[String(d.id)] = r
                    essai.noeuds = essai.noeuds.concat([essai.facade(r)])
                }
                // enlever — un flux se termine : il quitte la liste et sa réserve est détruite. Entrée : cle, l'id du
                // nœud en chaîne. Sortie : aucune. Erreurs : clé inconnue, TypeError au journal (la liste est filtrée
                // quand même). Dépendances : essai.noeuds, essai.reserves.
                function enlever(cle: string): void {
                    essai.noeuds = essai.noeuds.filter(n => String(n.id) !== cle)
                    essai.reserves[cle].destroy()
                    delete essai.reserves[cle]
                }
                // flux — volume et sourdine d'un flux factice, tels que la page les a écrits dans sa réserve. Entrée :
                // cle, l'id du nœud en chaîne. Sortie : JSON {volume, muted}. Erreurs : clé inconnue, TypeError au
                // journal et réponse vide. Dépendances : essai.reserves.
                function flux(cle: string): string {
                    const r = essai.reserves[cle]
                    return JSON.stringify({ volume: r.volume, muted: r.muted })
                }

                // survoler — pose le pointeur sur la carte des applications (« applications ») ou sur l'en-tête
                // (« entete »). Entrée : cible ; toute autre valeur vise l'en-tête. Sortie : aucune. Erreurs : aucune.
                // Dépendances : QtTest (TestEvent).
                function survoler(cible: string): void {
                    const o = cible === "applications" ? page.carteApplications : page.enTete
                    const e = Qt.createQmlObject("import QtTest; TestEvent {}", page)
                    e.mouseMove(o, o.width / 2, o.height / 2, -1, Qt.NoButton, Qt.NoModifier)
                    e.destroy()
                }
                // marqueJauge — pose le pointeur sur la jauge nommée, ou l'en retire avec le focus, puis lit ses
                // marques. Entrées : nom, son objectName ; mode, « survol » (pointeur au centre de la jauge), « rien »
                // (pointeur sur l'en-tête, focus retiré) ou toute autre valeur (lecture seule). Sortie : JSON { zone,
                // vrai si la ZoneCurseur qui porte la jauge prend le curseur ; plaque, l'opacité de sa plaque ;
                // marquee, vrai si la jauge se marque elle-même ; survol, le survol de la jauge }. Erreurs : jauge
                // introuvable, TypeError au journal et réponse vide. Dépendances : essai.trouver, QtTest (TestEvent),
                // ZoneCurseur, Jauge (marquee).
                function marqueJauge(nom: string, mode: string): string {
                    const j = essai.trouver(page, o => o.objectName === nom)
                    const e = Qt.createQmlObject("import QtTest; TestEvent {}", page)
                    if (mode === "survol") e.mouseMove(j, j.width / 2, j.height / 2, -1, Qt.NoButton, Qt.NoModifier)
                    else if (mode === "rien") e.mouseMove(page.enTete, 1, 1, -1, Qt.NoButton, Qt.NoModifier)
                    e.destroy()
                    if (mode === "rien") j.focus = false
                    return JSON.stringify({ zone: j.parent.etat.sousCurseur, plaque: j.parent.plaque.color.a,
                        marquee: j.marquee, survol: j.hovered })
                }
                // afficher — clic sur la rangée « Afficher les N autres… » (ou « Réduire la liste »), qui déplie ou
                // replie les flux au-delà de la limite. Entrées, sortie : aucune. Erreurs : aucune ; la rangée existe
                // même repliée. Dépendances : essai.trouver, Ligne (clique).
                function afficher(): void { essai.trouver(page.plus, o => o.objectName === "plus").clique() }

                // touche — frappe une touche dans la fenêtre. Entrée : nom, « tab », « majtab », « haut », « bas »,
                // « droite », « gauche », « entree » ou « espace ». Sortie : aucune. Erreurs : un nom inconnu ne
                // désigne aucune touche, erreur au journal. Dépendances : QtTest (TestEvent).
                function touche(nom: string): void {
                    const cles = { tab: Qt.Key_Tab, majtab: Qt.Key_Backtab, haut: Qt.Key_Up, bas: Qt.Key_Down,
                                   droite: Qt.Key_Right, gauche: Qt.Key_Left, entree: Qt.Key_Return, espace: Qt.Key_Space }
                    const e = Qt.createQmlObject("import QtTest; TestEvent {}", page)
                    e.keyClick(cles[nom], nom === "majtab" ? Qt.ShiftModifier : Qt.NoModifier, -1)
                    e.destroy()
                }
                // focus — l'arrêt qui a le focus actif de la fenêtre, cherché de l'élément focalisé vers ses parents.
                // Entrées : aucune. Sortie : texte, l'objectName d'une jauge, le libellé d'une rangée membre d'un
                // groupe, vide sinon. Erreurs : aucune. Dépendances : Window (activeFocusItem).
                function focus(): string {
                    let o = page.Window.window?.activeFocusItem ?? null
                    while (o && !o.objectName.startsWith("jauge") && !(o.dnMembre === true && o.libelle !== undefined)) o = o.parent
                    return !o ? "" : o.objectName.startsWith("jauge") ? o.objectName : o.libelle
                }

                // montrer — montre ou cache la fenêtre, comme l'ouverture et la fermeture de Paramètres. Entrée :
                // valeur, vrai pour montrer. Sortie : aucune. Erreurs : aucune. Dépendances : fenetre.
                function montrer(valeur: bool): void { fenetre.visible = valeur }
                // cacher — cache ou montre la page seule, comme le conteneur quand une autre page est choisie. Entrée :
                // valeur, vrai pour cacher. Sortie : aucune. Erreurs : aucune. Dépendances : page.
                function cacher(valeur: bool): void { page.visible = !valeur }
                // ecouter — permet ou interdit les écoutes de niveau de la page (PageSon.ecoute). Entrée : valeur, vrai
                // pour permettre. Sortie : aucune. Erreurs : aucune. Dépendances : page.
                function ecouter(valeur: bool): void { page.ecoute = valeur }
            }
        }
    }
}
