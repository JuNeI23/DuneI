//@ pragma IconTheme DuneI
import QtQuick
import QtTest
import Quickshell
import Quickshell.Io
import "Theme"
import "Composants"
import "Barre"
import "ZoneEtat"

// Coque d'essai du menu d'une application tierce, dans une fenêtre offscreen.
// Rôle : porte une ancre de la taille d'une icône de la barre, un PopoverZone sur le premier élément SNI du bus privé
// et le CadrePopovers qui l'héberge, comme la barre ; tests/test_zone_etat.py (MenuZoneTest) les pilote par IPC
// (cible « menu ») et y synthétise de vrais clics, de vraies touches et de vrais mouvements du pointeur, qui
// n'atteignent jamais le bureau.
// Garde de plateforme : la fenêtre n'est construite que sous offscreen, où elle ne paraît jamais à l'écran.
// Entrées : DUNEI_TOKENS_DIR, lu par Theme ; QT_QPA_PLATFORM=offscreen et DBUS_SESSION_BUS_ADDRESS (bus privé), posés
// par le test. Sortie : « menu : prêt » à l'ouverture de la fenêtre, « menu : ferme » à chaque fermeture, et le
// résultat de chaque appel IPC. Erreurs : celles de Theme et des liaisons, dans le journal.
// Dépendances : quickshell ≥ 0.3 (FloatingWindow, LazyLoader, IpcHandler), QtTest (TestEvent), modules Theme,
// Composants, Barre (CadrePopovers) et ZoneEtat, par les liens posés sous cette racine.
ShellRoot {
    id: essai

    // Hauteurs successives du menu depuis le dernier appel à marquer().
    property var hauteurs: []
    // Échantillons des deux pages, une image chacun, depuis suivre() : {x, opacite, xSortante, opaciteSortante,
    // sortanteActive, hauteurSortante, conteneur (hauteur du conteneur des pages), cadre (hauteur du cadre)}.
    property var echantillons: []

    LazyLoader {
        activeAsync: Theme.ready && Qt.platform.pluginName === "offscreen"

        FloatingWindow {
            id: racine
            implicitWidth: 800
            implicitHeight: 600
            Component.onCompleted: console.info("menu : prêt")

            TestEvent { id: evenement }

            // rangee — rangée de la page courante dont le libellé est donné. Entrée : texte. Sortie : la Rangee, ou
            // null. Erreurs : aucune. Dépendances : popover, essai.trouver.
            function rangee(texte) {
                return essai.trouver(popover.menu.courante.liste.contentItem, o => o.text === texte && o.active !== undefined)
            }

            Rectangle { id: ancre; x: 500; y: 2; width: 24; height: 24 }
            Rectangle { id: dehors; x: 10; y: 560; width: 24; height: 24 }

            PopoverZone {
                id: popover
                ancre: ancre
                item: EtatZone.elements[0] ?? null
                onFerme: console.info("menu : ferme")
            }

            Loader {
                id: hote
                anchors.fill: parent
                // Un Loader est une portée de focus : sans cela, le cadre n'aurait jamais le focus actif de la fenêtre.
                focus: true
                sourceComponent: Component {
                    CadrePopovers { popovers: [popover]; largeurEcran: racine.implicitWidth; hauteurBarre: 28 }
                }
            }

            Connections {
                target: popover.menu
                function onImplicitHeightChanged() { essai.hauteurs = essai.hauteurs.concat([popover.menu.implicitHeight]) }
            }

            // Relevé image par image de la position et de l'opacité des deux pages, pendant suivre().
            FrameAnimation {
                id: releve
                property int reste: 0
                running: reste > 0
                onTriggered: {
                    const m = popover.menu
                    essai.echantillons = essai.echantillons.concat([{ x: m.courante.x, opacite: m.courante.opacity,
                        xSortante: m.sortante.x, opaciteSortante: m.sortante.opacity, sortanteActive: m.sortante.actif,
                        hauteurSortante: m.sortante.implicitHeight, conteneur: m.courante.parent.height,
                        cadre: hote.item.cadre.height }])
                    reste--
                }
            }

            IpcHandler {
                target: "menu"

                // etat — relevé du popover et de son menu, en JSON. Entrées : aucune.
                // Sortie : {present, ouvert, retenu, construit, niveaux, aucuneAction, enTete, lignes ({texte,
                // separateur, actif, type, coche, enfants}), courant (texte de la ligne courante), curseur (texte de la
                // rangée qui porte le curseur, ou null), focus (la Liste a le focus actif), hauteur, hauteurs, x, repos}. repos est vrai quand le cadre a
                // rejoint sa forme et qu'aucun glissement de page n'est en cours : avant, un clic ou un survol peut
                // tomber hors du cadre qui se forme ou hors de la page qui glisse, et se perdre. Erreurs : aucune.
                // Dépendances : popover, essai, hote (CadrePopovers.reste et seuil).
                function etat(): string {
                    const m = popover.menu
                    if (!m) return JSON.stringify({ present: popover.item !== null, construit: false, ouvert: popover.ouvert })
                    const l = m.courante.liste
                    const porteur = l.dnVue.porteur
                    return JSON.stringify({
                        present: popover.item !== null, construit: true, ouvert: popover.ouvert, retenu: popover.retenu,
                        niveaux: m.niveaux, aucuneAction: m.aucuneAction, enTete: m.enTete,
                        lignes: m.lignes.map(x => ({ texte: x.texte, separateur: x.separateur, actif: x.actif,
                                                     type: x.type, coche: x.coche, enfants: x.enfants })),
                        courant: m.lignes[l.currentIndex]?.texte ?? null,
                        curseur: porteur && porteur.parent === l.contentItem ? porteur.text : null,
                        focus: l.activeFocus,
                        hauteur: m.implicitHeight, hauteurs: essai.hauteurs, x: m.courante.x,
                        repos: hote.item.reste <= hote.item.seuil && !m.glissement.moving && m.courante.x === 0,
                        enTeteAffiche: essai.trouver(m.courante, o => o.objectName === "enTete") !== null,
                    })
                }

                // ouvrir — ouvre ou ferme le popover. Entrée : valeur. Sortie : aucune. Dépendances : popover.
                function ouvrir(valeur: bool): void { popover.ouvert = valeur }

                // marquer — remet à zéro le relevé des hauteurs. Entrées : aucune. Sortie : aucune. Erreurs : aucune.
                function marquer(): void { essai.hauteurs = [] }

                // reduit — active ou coupe le mouvement réduit. Entrée : valeur. Sortie : aucune. Dépendances : Theme.
                function reduit(valeur: bool): void { Theme.mouvementReduit = valeur }

                // cliquer — clic réel au milieu de la ligne courante de ce libellé.
                // Entrée : texte, le libellé. Sortie : aucune. Erreurs : TypeError si la ligne est introuvable.
                // Dépendances : evenement (TestEvent), racine.rangee.
                function cliquer(texte: string): void {
                    const r = racine.rangee(texte)
                    const q = r.mapToItem(racine.contentItem, r.width / 2, r.height / 2)
                    evenement.mouseClick(racine.contentItem, q.x, q.y, Qt.LeftButton, Qt.NoModifier, -1)
                }

                // cliquerEnTete — clic réel sur l'en-tête de la page courante. Entrées : aucune. Sortie : aucune.
                function cliquerEnTete(): void {
                    const t = essai.trouver(popover.menu.courante, o => o.objectName === "enTete")
                    const q = t.mapToItem(racine.contentItem, t.width / 2, t.height / 2)
                    evenement.mouseClick(racine.contentItem, q.x, q.y, Qt.LeftButton, Qt.NoModifier, -1)
                }

                // survolerLigne — amène le pointeur au milieu de la ligne de ce libellé. Entrée : texte.
                // Sortie : aucune. Erreurs : TypeError si la ligne est introuvable. Dépendances : evenement, racine.rangee.
                function survolerLigne(texte: string): void {
                    const r = racine.rangee(texte)
                    evenement.mouseMove(r, r.width / 2, r.height / 2, -1, Qt.NoButton, Qt.NoModifier)
                }

                // sortir — amène le pointeur hors du cadre et de l'ancre. Entrées : aucune. Sortie : aucune.
                function sortir(): void { evenement.mouseMove(dehors, 1, 1, -1, Qt.NoButton, Qt.NoModifier) }

                // touche — frappe une touche dans la fenêtre. Entrée : nom, « bas », « haut », « gauche », « droite »,
                // « entree », « echap » ou « tab ». Sortie : aucune. Erreurs : aucune. Dépendances : evenement.
                function touche(nom: string): void {
                    const k = { bas: Qt.Key_Down, haut: Qt.Key_Up, gauche: Qt.Key_Left, droite: Qt.Key_Right,
                                entree: Qt.Key_Return, echap: Qt.Key_Escape, tab: Qt.Key_Tab }[nom]
                    evenement.keyClick(k, Qt.NoModifier, -1)
                }

                // suivre — pousse la ligne de ce libellé par le menu et relève les deux pages pendant les images
                // suivantes. Entrées : texte ; images, nombre d'images relevées. Sortie : aucune.
                // Erreurs : TypeError si la ligne est introuvable. Dépendances : popover, releve.
                function suivre(texte: string, images: int): void {
                    essai.echantillons = []
                    releve.reste = images
                    popover.menu.pousser(popover.menu.lignes.find(l => l.texte === texte).entree)
                }

                // releves — échantillons du dernier suivi, en JSON. Entrées : aucune. Sortie : tableau d'objets
                // décrits par essai.echantillons. Erreurs : aucune.
                function releves(): string { return JSON.stringify(essai.echantillons) }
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
