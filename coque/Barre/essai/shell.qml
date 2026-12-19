//@ pragma IconTheme DuneI
import QtQuick
import QtQuick.Layouts
import Quickshell
import Quickshell.Io
import Quickshell.Services.UPower
import Quickshell.Networking
import Quickshell.Services.SystemTray
import "Theme"
import "Composants"
import "Barre"
import "Reseau"
import "Notifications"
import "Deconnexion"
import "Maj"
import "Barre/icones.js" as Icones
import "Composants/forme.js" as Forme

// Coque d'essai du module Barre, sans aucune fenêtre visible (une seule, offscreen, pour la rangée des icônes tierces).
// Rôle : expose par IPC (cible « barre ») les fonctions pures de icones.js, et porte un ElementBarre que le test
// pilote, pour que tests/test_barre.py éprouve les correspondances dans un vrai Quickshell.
// Entrées : DUNEI_TOKENS_DIR, lu par Theme. Commandes IPC : normaliserPourcent, iconeBatterie, iconeReseau,
// iconeBluetooth, iconeMoment, iconeAudio, iconeMicro, iconeLuminosite, texteBatterie (chacune retourne son
// résultat), et regler <icone> <texte> qui règle l'élément, ouvrirElement, decalageElement et ressortCouleur qui en
// éprouvent le mouvement, puis elementVisible qui retourne sa visibilité et policeTexte qui retourne la taille et les
// chiffres tabulaires de son texte.
// Sortie : le résultat de chaque appel IPC, sur la sortie de « qs ipc call ». Erreurs : celles de Theme, dans le
// journal. La cible « zone » (injecterZone, etatZone, cliquerIcone, ouvrirSon, marquerCadre, etatCadre) n'existe que
// sous offscreen ; sa fenêtre porte aussi un CadrePopovers, le popover fixe d'un faux son et ceux de la rangée
// (L2-15).
// Dépendances : quickshell ≥ 0.3 (Quickshell.Io, LazyLoader, SystemTray), modules Theme, Composants et Barre.
// Import : liens essai/Theme, essai/Composants et essai/Barre, comme dans les autres coques d'essai.
ShellRoot {
    // Le conteneur donne un parent à l'élément : sans lui, ShellRoot ne le rattache à rien et visible reste faux.
    Item {
        ElementBarre {
            id: element
        }

        // Indicateurs de la tâche 5 ; les deux processus résidents ne démarrent que sur ordre de l'essai.
        Horloge { id: horloge }
        Logo { id: logo }
        Batterie { id: batterie }
        JourNuit { id: jourNuit }
        Reseau { id: reseau }
        Bluetooth { id: bluetooth }
        Parametres { id: parametres }
        Vpn { id: vpn }
        Notifications { id: notifications; panneau: fauxPanneau; barre: fausseBarre }
        // Avis des mises à jour (L2-38) : EtatMaj réel, pointé sur maj.json du dossier des jetons ; fenêtres, lanceur
        // et envoi à Hyprland factices, qui consignent sans rien lancer ni rien envoyer.
        Maj {
            id: maj
            property var lances: []
            property var envois: []
            fenetres: []
            lanceur: c => lances = lances.concat([c])
            envoyeur: x => envois = envois.concat([x])
        }
    }

    // Rangée des icônes tierces de la barre, dans une fenêtre offscreen : la mise en page ne se calcule qu'avec une
    // fenêtre. Elle reproduit la mise en page de droite de la barre : une RowLayout extérieure (un ressort de remplissage,
    // puis la RowLayout de droite), et dans celle-ci la rangée (vide tant que l'essai n'y injecte rien, jamais
    // SystemTray de lui-même), la cloche et l'ancre du faux son, sœurs comme dans Barre.qml, calées à droite d'un cadre
    // de 400 px. Pendant une arrivée ou un départ, les deux mises en page se recalculent comme dans la vraie barre. Un
    // second cadre porte la même mise en page sans la rangée, référence d'avant la fonctionnalité. La fenêtre ne paraît
    // jamais à l'écran (offscreen).
    LazyLoader {
        activeAsync: Theme.ready && Qt.platform.pluginName === "offscreen"

        FloatingWindow {
            id: fenetreZone
            implicitWidth: 1000
            implicitHeight: 600

            Item {
                id: cadreZone
                width: 400; height: 28
                RowLayout {
                    anchors.fill: parent
                    spacing: 0
                    Item { Layout.fillWidth: true }
                    RowLayout {
                        Layout.alignment: Qt.AlignRight | Qt.AlignVCenter
                        spacing: Theme.space?.scale[1] ?? 0
                        RangeeZone { id: rangeeZone; Layout.alignment: Qt.AlignVCenter }
                        Notifications { id: clocheZone; panneau: fauxPanneau; barre: fausseBarre }
                        // Ancre du faux son, à droite de la cloche comme l'icône du son dans la barre.
                        Rectangle { id: ancreSon; implicitWidth: 28; implicitHeight: 24 }
                    }
                }
            }
            Item {
                id: cadreSans
                y: 40; width: 400; height: 28
                RowLayout {
                    anchors.fill: parent
                    spacing: 0
                    Item { Layout.fillWidth: true }
                    RowLayout {
                        Layout.alignment: Qt.AlignRight | Qt.AlignVCenter
                        spacing: Theme.space?.scale[1] ?? 0
                        Notifications { id: clocheSans; panneau: fauxPanneau; barre: fausseBarre }
                        Item { implicitWidth: 28; implicitHeight: 24 }
                    }
                }
            }

            // Popover fixe qui tient la place du son : un contenu de 288 px sans bascule ronde (disque faux), comme
            // PopoverAudio, sans rien lire de PipeWire.
            property Item contenuSon: null
            Overlay {
                id: son
                famille: "contextuel"; exclusif: true; heberge: true; ancre: ancreSon
                Item {
                    id: panneauSon
                    property real fonduContenu: 1
                    property real fonduDisque: 1
                    property bool disque: false
                    property int remises: 0
                    // reinitialiser — compte les remises à neuf. Entrées, sortie : aucune. Erreurs : aucune.
                    function reinitialiser(): void { remises++ }
                    implicitWidth: 288
                    implicitHeight: 200
                    Component.onCompleted: fenetreZone.contenuSon = panneauSon
                }
            }

            // Cadre des popovers, la partie de HotePopovers qui se charge sous offscreen : le popover fixe du son, puis
            // ceux de la rangée, comme dans Barre.qml. La fenêtre de 1000 px tient lieu d'écran.
            CadrePopovers {
                id: cadrePopovers
                anchors.fill: parent
                largeurEcran: 1000
                hauteurBarre: 28
                popovers: [son].concat(rangeeZone.popovers ?? [])
            }

            // Bords gauches successifs du cadre, et décalages du contenu affiché dans le cadre (vue.x, qui vaut le
            // retrait quand le contenu est aligné), et ancres retenues successives (ancreX, qui change même quand le
            // cadre n'a pas le temps de bouger entre deux images), depuis le dernier marquerCadre().
            property var traceCadre: []
            property var traceContenu: []
            property var traceAncre: []
            Connections {
                target: cadrePopovers
                function onAncreXChanged() { fenetreZone.traceAncre.push(cadrePopovers.ancreX) }
            }
            Connections {
                target: cadrePopovers.cadre
                function onXChanged() {
                    fenetreZone.traceCadre.push(cadrePopovers.cadre.x)
                    if (cadrePopovers.vueAffichee) fenetreZone.traceContenu.push(cadrePopovers.vueAffichee.x)
                }
            }

            // Largeurs successives de la rangée, une par changement, pour éprouver l'animation sans échantillonner.
            property var trace: []
            property var traceOpacite: []
            property var imageFin: []
            Connections {
                target: rangeeZone
                function onWidthChanged() {
                    trace.push(rangeeZone.width)
                    const d = rangeeZone.icones.count ? rangeeZone.icones.itemAt(0) : null
                    traceOpacite.push(d ? d.icone.contentItem.opacity : -1)
                    if (d) imageFin = [d.icone.image.status, String(d.icone.image.source), d.icone.image.sourceSize.width]
                }
            }

            IpcHandler {
                target: "zone"

                // injecterZone — pose sur la rangée d'essai les éléments du bandeau système du bus de session de la
                // coque (le bus privé du test) ; sans cet appel la rangée reste vide et aucune icône réelle ne s'y
                // montre. Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : rangeeZone, SystemTray.
                function injecterZone(): void { rangeeZone.source = Qt.binding(() => SystemTray.items.values) }

                // eclair — un élément paraît puis disparaît dans le même appel, avant que son icône n'ait commencé son
                // arrivée (Qt.callLater) : le délégué naît et part avec une présence à 0, qui ne changera jamais.
                // Rangée vide et non injectée seulement : la source est remplacée, sa liaison à SystemTray rompue.
                // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : rangeeZone.
                function eclair(): void {
                    rangeeZone.source = [{ id: "eclair", title: "Éclair", icon: "", status: 1 }]
                    rangeeZone.source = []
                }

                // cliquerIcone — clic sur l'icône d'indice i de la rangée, par son geste (basculer).
                // Entrée : i. Sortie : aucune. Erreurs : indice absent, rien ne se passe. Dépendances : rangeeZone.
                function cliquerIcone(i: int): void { rangeeZone.icones.itemAt(i)?.icone.basculer() }

                // ouvrirSon — ouvre ou ferme le popover fixe du son. Entrée : v. Sortie : aucune. Erreurs : aucune.
                // Dépendances : son.
                function ouvrirSon(v: bool): void { son.ouvert = v }

                // marquerCadre — vide les traces des bords gauches du cadre, du contenu et de l'ancre retenue.
                // Entrées, sortie : aucune. Erreurs : aucune.
                function marquerCadre(): void {
                    fenetreZone.traceCadre = []; fenetreZone.traceContenu = []; fenetreZone.traceAncre = []
                }

                // etatCadre — JSON du cadre des popovers : courant et affiche (« son », « zone<i> » ou null), deploye,
                // bords et hauteur du cadre, bord gauche visé, ancre retenue, abscisse de l'ancre du son, icônes de la
                // rangée ({x, ouvert, partant, popover}), état du son, identité et remises de son contenu, traces des
                // bords gauches, des décalages du contenu et de l'ancre retenue, décalage courant du contenu et retrait. Entrées : aucune. Sortie : texte JSON. Erreurs : aucune.
                // Dépendances : cadrePopovers, rangeeZone, son.
                function etatCadre(): string {
                    const c = cadrePopovers
                    const pops = rangeeZone.popovers ?? []
                    const nomDe = o => !o ? null : o === son ? "son" : "zone" + pops.indexOf(o)
                    const icones = Array.from({length: rangeeZone.icones.count}, (_, i) => {
                        const d = rangeeZone.icones.itemAt(i)
                        return {x: d.icone.mapToItem(null, 0, 0).x, ouvert: d.icone.ouvert, partant: d.partant,
                                popover: d.popover?.ouvert ?? null}
                    })
                    return JSON.stringify({courant: nomDe(c.courant), affiche: nomDe(c.affiche), deploye: c.deploye,
                        gauche: c.cadre.x, droite: c.cadre.x + c.cadre.width, hauteur: c.cadre.height,
                        visee: c.visee.gauche, ancreX: c.ancreX, xSon: ancreSon.mapToItem(null, 0, 0).x, icones, popovers: pops.length,
                        son: son.ouvert, contenuSon: String(fenetreZone.contenuSon),
                        remisesSon: fenetreZone.contenuSon?.remises ?? -1, trace: fenetreZone.traceCadre,
                        traceContenu: fenetreZone.traceContenu, traceAncre: fenetreZone.traceAncre, decalage: c.vueAffichee?.x ?? null, retrait: c.retrait})
                }

                // etatZone — JSON de la rangée d'essai : largeur, visibilité, nombre de délégués et d'icônes visibles,
                // abscisses de la rangée, du filet et de la cloche dans le cadre de droite, opacité du filet, abscisse
                // de la cloche de référence, identités des délégués (stables par objet), présence maximale trace des largeurs, trace de l'opacité de la première icône et état de son image.
                // Entrées : aucune. Sortie : texte JSON. Erreurs : aucune. Dépendances : rangeeZone, clocheZone,
                // clocheSans.
                function etatZone(): string {
                    const r = rangeeZone
                    const n = r.icones.count
                    const delegues = Array.from({length: n}, (_, i) => r.icones.itemAt(i))
                    return JSON.stringify({largeur: r.width, visible: r.visible, vide: r.vide, enfants: n,
                        visibles: delegues.filter(d => d.icone.visible).length,
                        xRangee: r.mapToItem(cadreZone, 0, 0).x, xFilet: r.filet.mapToItem(cadreZone, 0, 0).x,
                        opaciteFilet: r.filet.opacity, xCloche: clocheZone.mapToItem(cadreZone, 0, 0).x,
                        xClocheSans: clocheSans.mapToItem(cadreSans, 0, 0).x, largeurCloche: clocheZone.width,
                        ids: delegues.map(d => String(d)), presenceMax: r.presenceMax, trace, traceOpacite, imageFin})
                }
            }
        }
    }

    // Component.onCompleted — réveille le singleton Deconnexion (son IPC) sans fenêtre ni exécution réelle : le clic
    // du logo n'ouvre qu'un état. Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : Deconnexion.
    Component.onCompleted: {
        EtatMaj.source = Quickshell.env("DUNEI_TOKENS_DIR") + "/maj.json"
        Deconnexion.fenetree = false
        Deconnexion.clavierExclusif = false
        Deconnexion.executeur = a => console.log("essai : exécuté " + a.id)
    }

    // Faux panneau des notifications, à l'interface que la cloche lit (FenetrePanneau) : il compte les bascules.
    QtObject {
        id: fauxPanneau
        property bool ouvert: false
        property var ecran: null
        property int bascules: 0
        property var derniere: null
        readonly property QtObject attente: QtObject {
            property int nombre: 0
            property bool critique: false
        }
        function basculer(barre) { bascules++; derniere = barre }
    }
    // Fausse barre : la cloche n'en lit que l'écran (modelData).
    QtObject {
        id: fausseBarre
        property var modelData: null
    }

    // Réactive EtatReseau peu après son arrêt : le moniteur réel, tué par l'arrêt, ne doit pas se voir relancé
    // par sa sortie tardive sur l'état « actif » déjà rétabli.
    Timer {
        id: reprise
        interval: 300
        onTriggered: EtatReseau.actif = true
    }

    IpcHandler {
        target: "barre"

        function normaliserPourcent(p: real): int { return Icones.normaliserPourcent(p) }
        function iconeBatterie(presente: bool, pourcent: int, enCharge: bool, pleine: bool): string {
            return Icones.iconeBatterie(presente, pourcent, enCharge, pleine)
        }
        function iconeReseau(carte: bool, radio: bool, filaire: bool, connecte: bool, connectivite: string,
                             facture: bool, force: real): string {
            return Icones.iconeReseau({carte, radio, filaire, connecte, connectivite, facture, force})
        }
        function iconeBluetooth(adaptateur: bool, allume: bool): string { return Icones.iconeBluetooth(adaptateur, allume) }
        function iconeMoment(moment: string): string { return Icones.iconeMoment(moment) }
        function iconeAudio(presente: bool, muet: bool, pourcent: int): string { return Icones.iconeAudio(presente, muet, pourcent) }
        function iconeMicro(muet: bool): string { return Icones.iconeMicro(muet) }
        function iconeLuminosite(pourcent: int): string { return Icones.iconeLuminosite(pourcent) }
        function texteBatterie(pourcent: int): string { return Icones.texteBatterie(pourcent) }

        // cibles — forme visée du cadre (forme.js), en JSON {gauche, droite, hauteur}.
        // Entrées : celles de Forme.cibles. Sortie : texte JSON. Erreurs : aucune. Dépendances : forme.js.
        function cibles(ouvert: bool, ancreX: real, ancreL: real, largeur: real, hauteur: real, ecran: real,
                        marge: real): string {
            return JSON.stringify(Forme.cibles(ouvert, ancreX, ancreL, largeur, hauteur, ecran, marge))
        }

        // trajet — distance entre deux formes JSON (forme.js). Entrées : depuis, vers (texte JSON).
        // Sortie : réel. Erreurs : JSON invalide, l'appel échoue. Dépendances : forme.js.
        function trajet(depuis: string, vers: string): real { return Forme.trajet(JSON.parse(depuis), JSON.parse(vers)) }

        // contenuPermis — règle de passage du contenu (forme.js). Entrées : celles de Forme.contenuPermis.
        // Sortie : booléen. Erreurs : aucune. Dépendances : forme.js.
        function contenuPermis(enPassage: bool, reste: real, trajetTotal: real, seuil: real): bool {
            return Forme.contenuPermis(enPassage, reste, trajetTotal, seuil)
        }

        // opaciteDisque — opacité du disque (forme.js). Entrées : celles de Forme.opaciteDisque.
        // Sortie : réel. Erreurs : aucune. Dépendances : forme.js.
        function opaciteDisque(estAffiche: bool, passageEnCours: bool, opaciteNouveau: real, fondu: real): real {
            return Forme.opaciteDisque(estAffiche, passageEnCours, opaciteNouveau, fondu)
        }

        // rayon — rayon des coins (forme.js). Entrées : rayonPanneau, largeur, hauteur. Sortie : réel.
        // Erreurs : aucune. Dépendances : forme.js.
        function rayon(rayonPanneau: real, largeur: real, hauteur: real): real {
            return Forme.rayon(rayonPanneau, largeur, hauteur)
        }

        // textePastille — texte de la pastille de la cloche (icones.js). Entrée : nombre. Sortie : texte.
        // Erreurs : aucune. Dépendances : icones.js.
        function textePastille(nombre: int): string { return Icones.textePastille(nombre) }

        // cloche — règle l'attente du faux panneau. Entrées : nombre, critique. Sortie : aucune. Erreurs : aucune.
        // Dépendances : fauxPanneau.
        function cloche(nombre: int, critique: bool): void {
            fauxPanneau.attente.nombre = nombre; fauxPanneau.attente.critique = critique
        }

        // ouvrirPanneau — ouvre ou ferme le faux panneau. Entrée : v. Sortie : aucune. Erreurs : aucune.
        // Dépendances : fauxPanneau.
        function ouvrirPanneau(v: bool): void { fauxPanneau.ouvert = v }

        // cliquerCloche — clic gauche (« gauche ») ou droit (« droit ») sur la cloche, par ses signaux.
        // Entrée : bouton. Sortie : aucune. Erreurs : aucune. Dépendances : notifications (clicked, secondaire).
        function cliquerCloche(bouton: string): void {
            bouton === "droit" ? notifications.secondaire() : notifications.clicked()
        }

        // etatCloche — JSON {icone, pleine, cliquable, ouvert, forme, texte, bascules, barre, nePasDeranger} de la
        // cloche ; barre est vrai si la dernière bascule a reçu la barre de la cloche. Entrées : aucune.
        // Sortie : texte. Erreurs : aucune. Dépendances : notifications, fauxPanneau, EtatNotifications.
        function etatCloche(): string {
            const p = notifications.pastille
            return JSON.stringify({icone: notifications.icone, pleine: notifications.pleine,
                cliquable: notifications.cliquable, ouvert: notifications.ouvert, forme: p.forme, texte: p.texte,
                bascules: fauxPanneau.bascules, barre: fauxPanneau.derniere === fausseBarre,
                nePasDeranger: EtatNotifications.nePasDeranger})
        }

        // etatMaj — JSON {nombre, visible, presence, icone, texte, lances, envois} de l'avis des mises à jour : nombre et
        // visible d'EtatMaj, part d'apparition, glyphe, texte de la pastille, commandes consignées par les faux.
        // Entrées : aucune. Sortie : texte. Erreurs : aucune. Dépendances : maj, EtatMaj.
        function etatMaj(): string {
            return JSON.stringify({nombre: EtatMaj.nombre, visible: EtatMaj.visible, presence: maj.presence,
                icone: maj.icone, texte: maj.pastille.texte, lances: maj.lances, envois: maj.envois})
        }

        // fenetreMaj — fait voir à l'avis une fenêtre kitty ordinaire, puis une fenêtre de cette adresse et de cette
        // classe (qs ipc ne transmet pas un tableau JSON intact en argument). Entrées : adresse, classe.
        // Sortie : aucune. Erreurs : aucune. Dépendances : maj.
        function fenetreMaj(adresse: string, classe: string): void {
            maj.fenetres = [{address: "0x1111", wayland: {appId: "kitty"}}, {address: adresse, wayland: {appId: classe}}]
        }

        // cliquerMaj — clic sur l'avis, par son signal. Entrées, sortie : aucune. Erreurs : aucune.
        // Dépendances : maj (clicked).
        function cliquerMaj(): void { maj.clicked() }

        // cliquerLogo — clic gauche sur le logo, par son signal. Entrées : aucune. Sortie : aucune. Erreurs : aucune.
        // Dépendances : logo (clicked).
        function cliquerLogo(): void { logo.clicked() }

        // etatLogo — JSON {cliquable, ouvert} du logo. Entrées : aucune. Sortie : texte. Erreurs : aucune.
        // Dépendances : logo.
        function etatLogo(): string { return JSON.stringify({cliquable: logo.cliquable, ouvert: logo.ouvert}) }

        // mouvementPastille — JSON {pilule, boule, ancien} : opacité de la pilule, de la boule et de l'ancien texte.
        // Entrées : aucune. Sortie : texte. Erreurs : aucune. Dépendances : notifications.pastille.
        function mouvementPastille(): string {
            const p = notifications.pastille
            return JSON.stringify({pilule: p.pilule.opacity, boule: p.boule.opacity, ancien: p.ancien.opacity})
        }

        // centrageChiffres — JSON [dx, dy] : écart entre le centre du dessin des chiffres et celui de la pilule.
        // Entrées : aucune. Sortie : texte. Erreurs : aucune. Dépendances : notifications.pastille.
        function centrageChiffres(): string { return JSON.stringify(notifications.pastille.decalage) }

        // reglerElement — pose pleine et fondu sur l'ElementBarre d'essai. Entrées : pleine, fondu. Sortie : aucune.
        // Erreurs : aucune. Dépendances : element.
        function reglerElement(pleine: bool, fondu: bool): void { element.pleine = pleine; element.fondu = fondu }

        // mouvementElement — JSON {remplissage, sortant, couleur} de l'ElementBarre d'essai : part de la variante
        // pleine (0 à 1), opacité de la couche du glyphe sortant, couleur visée. Entrées : aucune. Sortie : texte.
        // Erreurs : aucune. Dépendances : element.
        function mouvementElement(): string {
            return JSON.stringify({remplissage: element.remplissage, sortant: element.sortant.opacity,
                                   couleur: String(element.couleurRessort.target)})
        }

        // regler — règle l'icône et le texte de l'ElementBarre d'essai. Entrées : icone, texte (vides permis).
        // Sortie : aucune. Erreurs : aucune. Dépendances : element.
        function regler(icone: string, texte: string): void { element.icone = icone; element.texte = texte }

        // ouvrirElement — ouvre ou ferme l'ElementBarre d'essai, comme le fait son popover.
        // Entrée : valeur. Sortie : la raideur du ressort de couleur juste après, lue dans le même appel : une lecture
        // séparée arrivait parfois après la remontée de l'icône, machine chargée (L2-78). Erreurs : aucune.
        // Dépendances : element, ressortCouleur.
        function ouvrirElement(valeur: bool): string { element.ouvert = valeur; return ressortCouleur() }

        // decalageElement — ordonnée de la rangée de l'ElementBarre d'essai dans l'élément, transformation comprise :
        // la différence entre ouvert et fermé est la descente de l'icône.
        // Entrées : aucune. Sortie : réel. Erreurs : aucune. Dépendances : element (contentItem).
        function decalageElement(): real { return element.contentItem.mapToItem(element, 0, 0).y }

        // ressortCouleur — raideur du ressort que le ColorSpring de l'ElementBarre d'essai emploie, et si l'icône bouge.
        // Entrées : aucune. Sortie : texte « raideur ». Erreurs : aucune. Dépendances : element (couleurRessort).
        function ressortCouleur(): string { return String(element.couleurRessort.params?.stiffness) }

        // elementVisible — lit la visibilité de l'ElementBarre d'essai.
        // Entrées : aucune. Sortie : vrai s'il est visible. Erreurs : aucune. Dépendances : element.
        function elementVisible(): bool { return element.visible }

        // policeTexte — relevé de la police du texte de l'ElementBarre d'essai : « taille;tnum ».
        // Entrées : aucune. Sortie : texte, tnum vide si la police ne demande pas de chiffres tabulaires.
        // Erreurs : aucune. Dépendances : element (le Texte est le second enfant de sa rangée).
        function policeTexte(): string {
            const f = element.contentItem.children[1].font
            return `${f.pixelSize};${f.features?.tnum ?? ""}`
        }

        // surveillerVpn — remplace la surveillance et la lecture de EtatReseau (que le Vpn lit) par « sh -c » et
        // les redémarre ; le compteur de démarrages repart de zéro.
        // Entrées : commande (surveillance), lecture. Sortie : aucune. Erreurs : aucune. Dépendances : EtatReseau.
        function surveillerVpn(commande: string, lecture: string): void {
            EtatReseau.actif = false; EtatReseau.relances = 0
            EtatReseau.surveille = ["sh", "-c", commande]; EtatReseau.lecture = ["sh", "-c", lecture]
            reprise.start()
        }

        // relancesVpn — nombre de démarrages de la surveillance de EtatReseau. Sortie : entier.
        // Dépendances : EtatReseau.
        function relancesVpn(): int { return EtatReseau.relances }

        // etat — relevé des indicateurs en texte « clé=valeur » séparé par des « ; » : visibilité, texte, icône.
        // Entrée : nom de l'indicateur (horloge, logo, batterie, jourNuit, reseau, bluetooth, parametres, notifications).
        // Sortie : texte. Erreurs : nom inconnu, chaîne vide. Dépendances : les indicateurs ci-dessus.
        function etat(nom: string): string {
            const e = {horloge, logo, batterie, jourNuit, reseau, bluetooth, parametres, notifications, vpn}[nom]
            return e ? `visible=${e.visible};icone=${e.icone};texte=${e.texte};cliquable=${e.cliquable}` : ""
        }

        // releve — relevé brut des sources matérielles, pour la note du commit : percentage de UPower brut,
        // état, et nombre de cartes Wi-Fi, de réseaux sans scan et de réseaux joints. Sortie : texte.
        function releve(): string {
            const d = UPower.displayDevice
            const cartes = Array.from(Networking.devices.values).filter(c => c.type === DeviceType.Wifi)
            const reseaux = cartes.reduce((t, c) => t.concat(Array.from(c.networks.values)), [])
            return `percentage=${d.percentage};etat=${d.state};laptop=${d.isLaptopBattery};cartes=${cartes.length};`
                 + `reseaux=${reseaux.length};joints=${reseaux.filter(n => n.connected).length};`
                 + `force=${reseaux.filter(n => n.connected).map(n => n.signalStrength)}`
        }
    }
}
