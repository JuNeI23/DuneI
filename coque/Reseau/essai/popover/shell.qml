//@ pragma IconTheme DuneI
import QtQuick
import Quickshell
import Quickshell.Io
import Quickshell.Networking
import "Theme"
import "Parametres"
import "Reseau"

// Coque d'essai du popover réseau, dans une fenêtre offscreen.
// Rôle : ouvre une FloatingWindow qui porte une ancre de la taille d'un indicateur de la barre, et un
// PopoverReseau, dans un Loader pour pouvoir le détruire, branché sur un état factice : aucune action ne touche
// le réseau réel. Les réseaux factices journalisent leurs appels (connect, disconnect, connectWithPsk avec la seule
// longueur du mot de passe), executer journalise ses arguments, mot de passe masqué. tests/test_reseau.py (PopoverTest) les
// pilote par IPC (cible « popover »).
// Garde de plateforme : la fenêtre n'est construite que sous offscreen, où elle ne paraît jamais à l'écran.
// Entrées : DUNEI_TOKENS_DIR, lu par Theme ; QT_QPA_PLATFORM=offscreen, posé par le test.
// Sortie : « essai : prêt » à l'ouverture de la fenêtre, et les lignes « essai : connect <nom> », « essai :
// disconnect <nom> », « essai : connectWithPsk <nom> <longueur> », « essai : executer <arguments JSON> », « essai :
// allumer <bool> », « essai : ouvrirPortail », « essai : verifier ». Commandes : voir chaque fonction de
// l'IpcHandler (ajouterReseau et retirerReseau imitent le balayage, joindre la réussite d'une connexion).
// Erreurs : celles de Theme et des liaisons, dans le journal. Dépendances : quickshell ≥ 0.3 (FloatingWindow,
// LazyLoader, IpcHandler), Quickshell.Networking (énumérations), modules Theme et Reseau, par les liens
// Theme, Composants, Reseau et Barre posés sous cette racine.
ShellRoot {
    id: essai

    // journal — écrit une ligne lisible par le test. Entrées : cle, valeur. Sortie : aucune. Erreurs : aucune.
    // Liste mise de côté par viderReseaux, le temps que le balayage reprenne.
    property var reseauxTenus: []
    function journal(cle, valeur) { console.info("essai : " + cle + " " + valeur) }

    // Réseau factice : les membres de WifiNetwork que lit le popover.
    component FauxReseau: QtObject {
        property string name
        property real signalStrength
        property bool connected: false
        property bool known: false
        property int security: WifiSecurityType.Wpa2Psk
        signal connectionFailed(int reason)
        function connect() { essai.journal("connect", name) }
        function disconnect() { essai.journal("disconnect", name) }
        function connectWithPsk(psk) { essai.journal("connectWithPsk", name + " " + psk.length) }
    }

    // Réseaux factices, créés dynamiquement pour que retirerReseau puisse les détruire comme le fait Quickshell
    // quand un réseau quitte le balayage. « Nouveau » n'est montré que par ajouterReseau.
    Component { id: fabriqueReseau; FauxReseau {} }
    property var tous: []
    // reseau — réseau factice par son nom. Entrée : nom. Sortie : l'objet, ou undefined (absent ou détruit).
    function reseau(nom) { return tous.find(r => r?.name === nom) }
    Component.onCompleted: {
        const c = proprietes => fabriqueReseau.createObject(essai, proprietes)
        tous = [c({ name: "Wifi_TRIADES", signalStrength: 0.9, connected: true, known: true }),
                c({ name: "Connu", signalStrength: 0.3, known: true }), c({ name: "Inconnu", signalStrength: 0.7 }),
                c({ name: "Nouveau", signalStrength: 0.95 }), c({ name: "Telephone", signalStrength: 0.4, known: true }),
                c({ name: "Voisin1", signalStrength: 0.2 }), c({ name: "Voisin2", signalStrength: 0.15 }),
                c({ name: "Voisin3", signalStrength: 0.1 }),
                c({ name: "Ouvert", signalStrength: 0.5, security: WifiSecurityType.Open })]
        faux.reseaux = ["Connu", "Ouvert", "Wifi_TRIADES", "Inconnu"].map(reseau)
    }

    // État factice : les propriétés et les fonctions de EtatReseau qu'emploie le popover.
    QtObject {
        id: faux
        property bool carte: true
        property bool radio: true
        property bool filaire: false
        property bool connecte: true
        property string connectivite: "full"
        property bool facture: false
        property string nomActif: "Wifi_TRIADES"
        property var ip4: ["192.168.1.42/24"]
        property string icone: "network-wireless-signal-excellent"
        property bool recherche: false
        // Profils enregistrés : le réseau joint, un réseau connu et le partage de connexion du téléphone, vu facturé.
        property var profils: [
            {nom: "Wifi_TRIADES", uuid: "wifi-1", type: "802-11-wireless", appareil: "wlan0", actif: true},
            {nom: "Connu", uuid: "connu-1", type: "802-11-wireless", appareil: "", actif: false},
            {nom: "Telephone", uuid: "telephone-1", type: "802-11-wireless", appareil: "", actif: false}
        ]
        property var facturesVues: ["Telephone"]
        property var reseaux: []
        function allumer(actif) { essai.journal("allumer", actif) }
        function ouvrirPortail() { essai.journal("ouvrirPortail", true) }
        function verifier() { essai.journal("verifier", true) }
        function executer(args, fin) {
            essai.journal("executer", JSON.stringify(args.map((a, i) => args[i - 1] === "password" ? "<masqué>" : a)))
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
                sourceComponent: Component { PopoverReseau { ancre: cible; etat: faux } }
            }

            // Contenu tenu comme par l'hôte des popovers : construit une fois, il survit aux fermetures.
            Loader { id: hebergeur; active: false; sourceComponent: porteur.item?.contenu ?? null }

            IpcHandler {
                id: ipc
                target: "popover"

                // heberger — passe le popover au contenu permanent, comme hébergé dans la barre. Entrées : aucune.
                // Sortie : aucune. Erreurs : aucune. Dépendances : porteur, hebergeur.
                function heberger(): void { porteur.item.heberge = true; hebergeur.active = true }

                // ouvrir — ouvre ou ferme le popover. Entrée : valeur. Sortie : aucune. Dépendances : porteur.
                function ouvrir(valeur: bool): void { porteur.item.ouvert = valeur }
                // ouvert — état ouvert du popover, en JSON (faux s'il est détruit). Sortie : texte.
                function ouvert(): string { return JSON.stringify(porteur.item?.ouvert ?? false) }
                // detruire — détruit le popover, ouvert ou non. Entrées : aucune. Sortie : aucune.
                function detruire(): void { porteur.active = false }
                // regler — change la force d'un réseau factice puis republie la liste, comme un balayage : le tri peut
                // alors réordonner les lignes. Entrées : nom ; force, réel entre 0 et 1 (chaîne). Sortie : aucune.
                // Erreurs : aucune ; un nom inconnu ne change que la liste. Dépendances : essai, faux.
                function regler(nom: string, force: string): void {
                    const r = essai.reseau(nom)
                    if (r) r.signalStrength = Number(force)
                    faux.reseaux = faux.reseaux.slice()
                }
                // cacherPanneau — cache ou montre le panneau construit, comme le fait le cadre des popovers hébergés
                // d'un popover fermé (son contenu reste construit mais n'est plus visible).
                // Entrée : valeur, vrai pour le cacher. Sortie : aucune. Erreurs : aucune ; sans panneau, rien.
                // Dépendances : porteur.
                function cacherPanneau(valeur: bool): void { if (porteur.item?.panneau) porteur.item.panneau.visible = !valeur }
                // recherche — valeur de l'état factice, en JSON. Sortie : texte.
                function recherche(): string { return JSON.stringify(faux.recherche) }
                // parametres — ouverture demandée à l'application Paramètres, en JSON : {ouverte, page}. Sortie : texte.
                function parametres(): string { return JSON.stringify({ouverte: EtatParametres.ouverte, page: EtatParametres.page}) }
                // connectivite — change la connectivité factice. Entrée : valeur. Sortie : aucune.
                function connectivite(valeur: string): void { faux.connectivite = valeur }
                // sansCarte — machine en filaire seul, sans carte Wi-Fi. Entrées : aucune. Sortie : aucune.
                function sansCarte(): void {
                    faux.carte = false; faux.filaire = true; faux.nomActif = "enp3s0"; faux.reseaux = []
                    faux.icone = "network-wired"
                }

                // forcerRecherche — pose recherche à vrai, comme un popover ouvert sur un autre écran.
                function forcerRecherche(): void { faux.recherche = true }
                // ajouterReseau — fait paraître un réseau, comme le balayage. Entrées : aucune. Sortie : aucune.
                // viderReseaux, rendreReseaux — la liste se vide à l'arrêt du balayage et revient à sa reprise, comme sous
                // Quickshell. Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : faux.
                function viderReseaux(): void { essai.reseauxTenus = faux.reseaux; faux.reseaux = [] }
                function rendreReseaux(): void { faux.reseaux = essai.reseauxTenus }
                // rouvrirAvecListe — rouvre le popover et rend la liste dans la même passe, puis lit l'état du panneau :
                // l'attente de l'ouverture est plus courte qu'un appel IPC. Sortie : texte JSON. Erreurs : aucune.
                function rouvrirAvecListe(): string { porteur.item.ouvert = true; rendreReseaux(); return panneau() }
                function ajouterReseau(): void { faux.reseaux = faux.reseaux.concat([essai.reseau("Nouveau")]) }
                // montrerReseau — fait entrer au balayage un réseau factice nommé (« Telephone », « Voisin1 »…). Entrée :
                // nom. Sortie : aucune. Erreurs : nom inconnu, le balayage reçoit undefined.
                function montrerReseau(nom: string): void { faux.reseaux = faux.reseaux.concat([essai.reseau(nom)]) }
                // retirerReseau — le réseau nommé quitte le balayage, puis son objet est détruit, comme sous
                // Quickshell. Entrée : nom. Sortie : aucune.
                function retirerReseau(nom: string): void {
                    const r = essai.reseau(nom)
                    faux.reseaux = faux.reseaux.filter(x => x !== r)
                    r.destroy()
                }
                // reduit — impose ou lève la préférence de mouvement réduit. Entrée : valeur. Sortie : aucune.
                // Erreurs : aucune. Dépendances : Theme.
                function reduit(valeur: bool): void { Theme.mouvementReduit = valeur }
                // joindre — la connexion au réseau nommé réussit : il devient le réseau joint (et connu), l'ancien
                // ne l'est plus, comme le rapporte Quickshell. Entrée : nom. Sortie : aucune.
                function joindre(nom: string): void {
                    essai.tous.forEach(r => { if (r) r.connected = false })
                    const r = essai.reseau(nom)
                    r.known = true
                    r.connected = true
                    faux.nomActif = nom
                }

                // panneau — état du panneau construit, en JSON, sans aucun texte saisi ; {} s'il n'existe pas.
                // Sortie : {titre, etat, bascule {visible, actif, allumee}, reseaux (rangées montrées, dans l'ordre),
                // deplie, erreur, portail, ip (une adresse est-elle affichée), autre (« Autre réseau… »
                // affiché), chevron (« Réglages réseau… » porte un suffixe), balayage, activite (indicateur de la
                // recherche visible), infobulle (texte de l'infobulle de la recherche), connexion (noms des lignes
                // « Connexion… »), glisse (une ligne glisse), lignes (nom → {depliage, deplieEnCours, charge, y,
                // hauteur, apparition, apparitionEnCours}),
                // margeEcran (du popover), saisie (longueur du mot de passe de la ligne dépliée, -1 sans ligne),
                // temoin (témoin de défilement de la liste : {saisie, souris (zone du pointeur active), utile, active},
                // null sans témoin)}.
                // Erreurs : aucune.
                function panneau(): string {
                    const p = porteur.item?.panneau
                    if (!p) return "{}"
                    const objet = nom => essai.trouver(p, o => o.objectName === nom)
                    const bascule = objet("bascule")
                    const delegues = Object.values(p.delegues)
                    const lignes = {}
                    for (const d of delegues) lignes[d.cle] = {
                        depliage: d.depliage.value, deplieEnCours: d.depliage.moving, charge: d.bloc !== null || d.depliage.value > 0,
                        y: d.y, hauteur: d.height, apparition: d.apparition.value,
                        apparitionEnCours: d.apparition.moving, icone: d.icone,
                    }
                    return JSON.stringify({
                        titre: p.resume.titre, etat: p.resume.etat,
                        bascule: { visible: bascule.visible, actif: bascule.enabled, allumee: bascule.checked },
                        reseaux: p.listeVisible ? p.ordre.filter((n, i) => p.present(p.reseaux[i])) : [],
                        deplie: p.deplie, erreur: p.erreur,
                        portail: p.etat.connectivite === "portal",
                        ip: essai.trouver(p, o => o.visible && String(o.text ?? "").includes("192.168")) !== null,
                        autre: essai.trouver(p, o => o.text === "Autre réseau…") !== null,
                        chevron: essai.trouver(p, o => o.text === "Réglages réseau…").suffixe !== null,
                        balayage: p.balayage, activite: objet("activiteRecherche").visible,
                        infobulle: Array.from(objet("recherche").data).find(o => o.objectName === "infobulleRecherche")?.texte ?? "",
                        connexion: delegues.filter(d => d.enConnexion).map(d => d.cle),
                        glisse: delegues.some(d => d.decalage.moving), lignes,
                        margeEcran: porteur.item.margeEcran,
                        exclusif: porteur.item.exclusif, fermeAuDepart: porteur.item.fermeAuDepart,
                        retenu: porteur.item.retenu,
                        saisie: p.bloc ? p.bloc.secret.length : -1,
                        revele: p.bloc ? p.bloc.secret.revele : false,
                        enCours: p.enCours !== null, defile: objet("liste").contentY, hauteurListe: objet("liste").height,
                        hauteurLigne: p.hauteurLigne,
                        fonduContenu: p.fonduContenu, fonduDisque: p.fonduDisque, pretAMontrer: p.pretAMontrer,
                        temoin: p.temoin ? { saisie: p.temoin.saisie, souris: p.temoin.souris.enabled,
                                             utile: p.temoin.utile, active: p.temoin.active } : null,
                    })
                }

                // touche — frappe une touche dans la fenêtre du popover, comme le clavier (L2-55). Entrée : nom, « tab »,
                // « majtab », « haut », « bas », « droite », « gauche », « entree » ou « espace ». Sortie : aucune.
                // Erreurs : popover fermé ou nom inconnu, TypeError au journal. Dépendances : QtTest (TestEvent).
                function touche(nom: string): void {
                    const cles = { tab: Qt.Key_Tab, majtab: Qt.Key_Backtab, haut: Qt.Key_Up, bas: Qt.Key_Down,
                                   droite: Qt.Key_Right, gauche: Qt.Key_Left, entree: Qt.Key_Return, espace: Qt.Key_Space }
                    const e = Qt.createQmlObject("import QtTest; TestEvent {}", porteur.item.panneau)
                    e.keyClick(cles[nom], nom === "majtab" ? Qt.ShiftModifier : Qt.NoModifier, -1)
                    e.destroy()
                }
                // focus — nom de l'élément qui a le focus actif de la fenêtre du popover : « bascule » pour l'interrupteur
                // d'en-tête, « recherche » pour le bouton de nouvelle recherche, le libellé de la rangée sinon, vide si le focus est ailleurs ou nulle part. Entrées :
                // aucune. Sortie : texte. Erreurs : aucune ; popover fermé, vide.
                function focus(): string {
                    let o = porteur.item?.panneau?.Window.window?.activeFocusItem ?? null
                    while (o && o.objectName !== "bascule" && o.objectName !== "boutonRecherche" && !(o.dnMembre === true && o.text !== undefined)) o = o.parent
                    return !o ? "" : o.objectName === "bascule" ? "bascule" : o.objectName === "boutonRecherche" ? "recherche" : o.text
                }

                // iconeRecherche — couleurs du bouton de recherche, en JSON : {couleur (celle de son icône), fond (celui de son
                // Etat, transparent sans plaque), accent (color.accentStandalone), secondaire (color.textSecondary), curseur
                // (le bouton porte le curseur)}. Entrées : aucune. Sortie : texte. Erreurs : popover fermé, TypeError au journal.
                function iconeRecherche(): string {
                    const p = porteur.item.panneau
                    const b = essai.trouver(p, o => o.objectName === "boutonRecherche")
                    const icone = essai.trouver(b, o => o.couleur !== undefined)
                    const etat = essai.trouver(b, o => o.peintFond !== undefined)
                    return JSON.stringify({ couleur: String(icone.couleur), fond: String(etat.fond), curseur: etat.sousCurseur,
                                            accent: String(Theme.color.accentStandalone), secondaire: String(Theme.color.textSecondary) })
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
                // survoler — pose le pointeur au milieu de la rangée d'un réseau, ou hors du panneau. Entrée : nom de la
                // rangée, vide pour quitter. Sortie : aucune. Erreurs : rangée absente, TypeError au journal.
                // Dépendances : QtTest (TestEvent).
                function survoler(nom: string): void {
                    const p = porteur.item.panneau
                    const e = Qt.createQmlObject("import QtTest; TestEvent {}", p)
                    const r = nom === "" ? null : essai.trouver(p, o => o.text === nom && o.dnMembre === true)
                    if (r) e.mouseMove(r, r.width / 2, r.height / 2, -1, Qt.NoButton, Qt.NoModifier)
                    else e.mouseMove(p, 1, 1, -1, Qt.NoButton, Qt.NoModifier)
                    e.destroy()
                }
                // puisLire — appelle une fonction de cette cible puis rend l'état du panneau dans la même passe,
                // avant toute image : un état en plein mouvement se lit sans dépendre de la charge de la machine.
                // Entrées : fonction, son nom ; argument, passé tel quel (ignoré par une fonction sans argument).
                // Sortie : texte JSON, voir panneau. Erreurs : fonction inconnue, TypeError au journal.
                function puisLire(fonction: string, argument: string): string {
                    ipc[fonction](argument)
                    return panneau()
                }
                // profilActif — l'état factice porte un profil Wi-Fi actif lu, d'uuid donné, au nom du réseau joint.
                // Entrée : uuid. Sortie : aucune.
                function profilActif(uuid: string): void {
                    faux.profils = [{ nom: faux.nomActif, uuid, type: "802-11-wireless", actif: true }]
                }

                // fondus — pose les deux fondus du panneau et rend les opacités effectives (produit des opacités de
                // l'élément et de ses parents jusqu'au panneau) de la bascule et du titre de l'en-tête, en JSON.
                // Entrées : contenu, disque (réels, en chaîne). Sortie : {bascule, titre}. Erreurs : aucune.
                function fondus(contenu: string, disque: string): string {
                    const p = porteur.item.panneau
                    p.fonduContenu = Number(contenu)
                    p.fonduDisque = Number(disque)
                    const effective = o => { let v = 1; for (let i = o; i && i !== p.parent; i = i.parent) v *= i.opacity; return v }
                    return JSON.stringify({ bascule: effective(essai.trouver(p, o => o.objectName === "bascule")),
                                            titre: effective(essai.trouver(p, o => o.text === p.resume.titre)) })
                }
                // remplir — ajoute douze réseaux au balayage, pour que la liste dépasse sa hauteur et défile.
                // Entrées : aucune. Sortie : aucune. Erreurs : aucune.
                function remplir(): void {
                    const c = proprietes => fabriqueReseau.createObject(essai, proprietes)
                    faux.reseaux = faux.reseaux.concat(Array.from({ length: 12 }, (_, i) => c({ name: "Voisin " + i, signalStrength: 0.2, known: true })))
                }
                // enregistrerVoisins — donne un profil enregistré aux douze réseaux de remplir : la règle des cinq les montre
                // tous, si bien que la liste dépasse sa fenêtre. Entrées : aucune. Sortie : aucune. Erreurs : aucune.
                // Dépendances : faux.
                function enregistrerVoisins(): void {
                    faux.profils = faux.profils.concat(Array.from({ length: 12 }, (_, i) =>
                        ({nom: "Voisin " + i, uuid: "voisin-" + i, type: "802-11-wireless", appareil: "", actif: false})))
                }
                // reinitialiser, defiler — rendent le panneau à neuf ; font défiler la liste. Entrée : y (defiler).
                function reinitialiser(): void { porteur.item.panneau.reinitialiser() }
                // reveler — montre le mot de passe de la ligne dépliée, comme l'œil. Entrées : aucune. Sortie : aucune.
                function reveler(): void { porteur.item.panneau.bloc.secret.revele = true }
                function defiler(y: string): void { essai.trouver(porteur.item.panneau, o => o.objectName === "liste").contentY = Number(y) }

                // choisir — clic sur le réseau nommé. Entrée : nom. Sortie : aucune.
                function choisir(nom: string): void {
                    const p = porteur.item.panneau
                    p.choisir(p.reseaux.find(r => r?.name === nom))
                }
                // echouer — émet connectionFailed (secrets absents) sur le réseau factice nommé. Entrée : nom.
                function echouer(nom: string): void {
                    essai.reseau(nom).connectionFailed(ConnectionFailReason.NoSecrets)
                }
                // saisir — remplit le mot de passe de la ligne dépliée. Entrée : texte.
                function saisir(texte: string): void { porteur.item.panneau.bloc.secret.text = texte }
                // encres — couleurs des textes nommés du panneau, montrés ou non, et l'accent du thème, en JSON :
                // {textes: {texte: [couleurs]}, accent, accentStandalone}. Entrée : liste, textes séparés par « | ».
                // Sortie : texte JSON. Erreurs : aucune.
                function encres(liste: string): string {
                    const p = porteur.item.panneau
                    const tous = (r, t) => Array.from(r.children).reduce((l, e) => l.concat(t(e) ? [e] : [], tous(e, t)), [])
                    const textes = {}
                    for (const t of liste.split("|"))
                        textes[t] = tous(p, o => o.text === t && o.color !== undefined).map(o => String(o.color))
                    return JSON.stringify({textes, accent: String(Theme.color.accent),
                                           accentStandalone: String(Theme.color.accentStandalone)})
                }
                // activer — action nommée : rejoindre, reglages, portail, bascule (clic sur la bascule du Wi-Fi),
                // rechercher (bouton de recherche), deconnecter (« Se déconnecter » du pied). Entrée : cle.
                function activer(cle: string): void {
                    const p = porteur.item.panneau
                    const texte = t => essai.trouver(p, o => o.text === t && o.visible)
                    if (cle === "rejoindre") p.rejoindre()
                    else if (cle === "reglages") texte("Réglages réseau…").active()
                    else if (cle === "portail") texte("Ouvrir la page de connexion").clicked()
                    else if (cle === "bascule") {
                        const b = essai.trouver(p, o => o.objectName === "bascule")
                        b.toggle()
                        b.toggled()
                    }
                    else if (cle === "rechercher") essai.trouver(p, o => o.nom === "view-refresh").clique()
                    else if (cle === "deconnecter") texte("Se déconnecter").active()
                }
            }
        }
    }

    // trouver — premier descendant visuel qui vérifie un prédicat, en profondeur.
    // Entrées : racine, Item ; test, fonction(Item) → bool. Sortie : l'Item, ou null. Erreurs : aucune.
    function trouver(racine, test) {
        for (const enfant of racine.children) {
            if (test(enfant)) return enfant
            const r = trouver(enfant, test)
            if (r) return r
        }
        return null
    }
}
