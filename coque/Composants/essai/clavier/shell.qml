import QtQuick
import QtTest
import Quickshell
import Quickshell.Io
import "Theme"
import "Composants"
import "Composants/forme.js" as Forme
import "Composants/etats.js" as Etats

// Coque d'essai du clavier : parcours de tabulation et curseur de texte, dans une vraie fenêtre.
// Rôle : ouvre une FloatingWindow (un Bouton « avant », une barre Onglets avec les onglets « tokens » et « composants
// », ce dernier coché, un Bouton « apres », un Champ, une Jauge, un Compteur, un Deroulant, des Pastilles, une
// Recherche, une Depliable, une Bascule, une Activite, un Bouton « bulle » qui porte une Infobulle sans texte (jamais
// de fenêtre), une vue munie d'un arbitre du curseur (VueCurseur) et de deux Bouton A et B qui le suivent, puis deux
// Liste côte à côte, un menu et un témoin, dont chaque rangée retient son activation, une ReglageLigne R qui porte un
// Interrupteur allumé, une ZoneCurseur Z autour d'une Case cochée et une Valeur copiable V dans sa propre vue) et y
// synthétise des touches et des mouvements du pointeur par le TestEvent de QtTest, pour que
// tests/test_coque_composants.py éprouve ce que la coque sans fenêtre ne peut pas exécuter : le focus actif, la
// tabulation, le clignotement du curseur, la mise en page de la barre (qui attend le polissage d'une fenêtre) et le
// survol. Garde de plateforme : la coque journalise Qt.platform.pluginName dès son chargement, et son LazyLoader ne
// construit la fenêtre que sous la plateforme offscreen, où elle ne paraît jamais à l'écran et où ni les touches ni le
// pointeur n'atteignent le bureau. Lancée sous une autre plateforme (wayland compris), elle n'ouvre donc aucune fenêtre
// et ne se déclare jamais prête ; le test lit la ligne de plateforme avant d'attendre « prêt » et échoue en la nommant.
// Entrées : DUNEI_TOKENS_DIR, lu par Theme ; QT_QPA_PLATFORM, posé à offscreen par le test.
// Sortie : journal de Theme, « essai : plateforme <nom> » au chargement, « essai : prêt true » à l'ouverture de la
// fenêtre, puis une ligne par commande IPC de lecture : « essai : focus <élément> <onglet courant> <sélection de
// tokens> <sélection de composants> <visualFocus> », « essai : curseur <cursorVisible> <délégué visible>
// <cursorFlashTime> », « essai : onglets <géométrie de la barre et de ses segments> », « essai : menu <rangée
// courante du menu> <rangée courante du témoin> », « essai : ongletSurvole <interaction> <fond> » et « essai : jauge
// <valeur> <focus clavier> », ainsi que contours, attention, anneaux, reglageCurseur, compteur, deroulant, pastilles,
// pastillesCouleurs, bascule, activite, materiauDpr, contextuel, ancrage, curseurBoutons, plaqueListe, rangeeSeule,
// allumes, marque et valeurCurseur (voir chaque fonction) ; « essai caseActive <bool> » active ou désactive la case de
// la zone Z, « essai listeNavigation <bool> » fait de la liste du menu une colonne de navigation ; « essai touche
// <tab|majtab|gauche|droite|haut|bas|espace|entree|echap> » frappe une touche, « essai activiteMarche <bool> » lance
// ou arrête l'indicateur d'activité, « essai activiteCliches <dossier> <nombre> <pas> <affichage> <pause> » le
// photographie à intervalle régulier, « essai molette <1|-1> » tourne la molette sur le compteur, « essai
// cliquerDeroulant » clique le déroulant, « essai ouvrirAttention » ouvre l'Overlay d'attention, « essai
// ouvrirContextuel » celui du contextuel, « essai pointerRangee <rang> <bool> » pose le pointeur sur une rangée du
// menu ouvert et l'y clique si demandé, « essai pointerPastille <rang> <bool> » pose le pointeur sur une pastille et
// l'y clique si demandé, « essai appuyerPastille <rang> <bool> » enfonce ou relâche le bouton sur une pastille, «
// essai pastillesReduire <bool> » active ou désactive la pastille de réduction, « essai rechercheTexte <texte> »
// remplit la recherche, « essai cliquerEffacer » clique son bouton d'effacement, « essai cliquerDepliable » clique
// l'en-tête de la section, « essai survolerBulle », « essai quitterBulle » et « essai appuyerBulle » posent le
// pointeur sur le bouton « bulle », l'en retirent ou l'y cliquent ; « essai cibleNouvelle », « essai cibleDetruire »
// et « essai survolerMobile » créent, détruisent ou survolent la cible de l'infobulle mobile ; recherche, depliable,
// bulle, survolerBulle et mobile journalisent (voir chaque fonction), « essai survoler <rang> » pose le pointeur sur
// une rangée de chaque liste, « essai survolerOnglet » sur l'onglet « tokens » et « essai ongletActif <bool> » active
// ou désactive l'onglet « composants », « essai survol <A|B|C|D|E|R|Z|V|T|rr0|rr1|rr2|rang|aucun> » pose le pointeur
// sur le bouton A, B, la rangée C, D, son bouton E, la rangée R, la zone Z, la valeur V, l'onglet « tokens », une
// rangée du groupe de rangées, une rangée du menu ou ailleurs, « essai
// curseurVisible <A|B|vue|menu> <bool> » montre ou cache l'un d'eux, leur vue ou le menu, « essai curseurAutreVue »
// leur donne un autre arbitre, « essai boutonDanger <A|B> <bool> » fait de l'un d'eux un bouton destructeur, « essai
// appuyer <A|B> <bool> » l'enfonce ou le relâche, « essai boutonCouleurs <A|B> » journalise ses couleurs, « essai
// curseurInactif <bool> » pose le modificateur inactive sur leur vue et « essai curseurSelectionne <bool> » sélectionne
// A, sans journaliser. Erreurs : celles de Theme et des liaisons, dans le journal ; un nom de touche inconnu lève une
// TypeError. Dépendances : quickshell ≥ 0.3 (FloatingWindow, LazyLoader, IpcHandler), QtTest (TestEvent), modules Theme
// et Composants. Import : les liens Theme -> ../Theme et Composants -> ../Composants les posent sous la racine de cette
// coque, comme dans la coque d'essai voisine.
ShellRoot {
    id: essai

    // journal — écrit une ligne lisible par le test.
    // Entrées : cle, nom de la mesure ; valeur, son résultat. Sortie : aucune ; « essai : <cle> <valeur> ».
    // Erreurs : aucune. Dépendances : console.
    function journal(cle, valeur) {
        console.info("essai : " + cle + " " + valeur)
    }

    Component.onCompleted: journal("plateforme", Qt.platform.pluginName)

    // Suivi des surfaces surgissantes (L2-58), par nom d'Overlay d'essai : releves, forme à la naissance de la fenêtre,
    // changements de forme depuis et hauteur minimale depuis la dernière bascule ; contenus, instanciations du contenu ;
    // jetable, l'Overlay jetable vivant ; rouvert, vrai une fois la réouverture différée faite.
    property var releves: ({})
    property var contenus: ({ contextuel: 0, bulle: 0 })
    property Overlay jetable: null
    property bool rouvert: false
    // Course de réouverture : nom de l'Overlay à rouvrir dès que sa fenêtre, achevée après sa fermeture, lui est remise.
    property string rouvrirANaissance: ""
    // Bouton posé dans le contenu de l'Overlay roleEssai, pour lire le rôle de fond qu'il hérite.
    property Item boutonRole: null

    // suivreForme — ouvre le relevé d'une fenêtre d'Overlay qui naît, et le tient à jour à chaque changement de forme.
    // Entrées : nom, nom de l'Overlay suivi ; f, sa fenêtre (chargeur.item), ou null à sa destruction.
    // Sortie : aucune ; releves[nom] est remplacé. Erreurs : aucune. Dépendances : la propriété forme de la fenêtre.
    function suivreForme(nom, f) {
        if (!f) return
        const r = { naissance: f.forme, changements: 0, hmin: f.forme.hauteur, image: null }
        releves[nom] = r
        f.formeChanged.connect(() => { r.changements++; r.hmin = Math.min(r.hmin, f.forme.hauteur) })
        // Dernière image présentée par la fenêtre : hauteur et opacité du cadre à chaque image échangée, relevées par
        // une sonde posée dans le cadre, qui lit l'image de sa fenêtre (Window.window, frameSwapped).
        const sonde = Qt.createQmlObject(`import QtQuick
            Item {
                id: s
                signal image()
                Connections { target: s.Window.window; function onFrameSwapped() { s.image() } }
            }`, f.cadre)
        sonde.image.connect(() => r.image = [f.forme.hauteur, f.cadre.opacity])
    }

    LazyLoader {
        activeAsync: Theme.ready && Qt.platform.pluginName === "offscreen"

        FloatingWindow {
            id: fenetre

            // suivi — Overlay d'essai suivi, par nom. Entrée : nom, « contextuel », « bulle » ou « jetable ».
            // Sortie : l'Overlay, ou null. Erreurs : aucune. Dépendances : contextuelAncre, bulleAncree, essai.jetable.
            function suivi(nom) {
                return ({ contextuel: contextuelAncre, bulle: bulleAncree, jetable: essai.jetable })[nom] ?? null
            }

            // ligneForme — décrit la forme courante du cadre d'un Overlay d'essai, telle que tests.lire_forme la lit.
            // Entrée : nom, voir suivi. Sortie : « <nom> <gauche> <droite> <hauteur> <largeur> <hauteurCadre> <opacite>
            // <enSortie> <ouvert> <transition> <masque> », ou « <nom> absent » sans fenêtre. Erreurs : aucune.
            // Dépendances : suivi, chargeur et fenêtre de l'Overlay (forme, cadre, transition, mask).
            function ligneForme(nom) {
                const o = fenetre.suivi(nom), f = o?.chargeur.item
                if (!f) return nom + " absent"
                return [nom, f.forme.gauche, f.forme.droite, f.forme.hauteur, f.cadre.width, f.cadre.height,
                        f.cadre.opacity, o.enSortie, o.ouvert, f.transition, f.mask?.item ? "plein" : "vide"].join(" ")
            }

            implicitWidth: colonne.implicitWidth
            // Hauteur plancher : la fenêtre offscreen ne suit pas toujours la croissance de la colonne, et un contrôle
            // du bas resterait hors de la fenêtre, sans survol possible (L2-87).
            implicitHeight: Math.max(colonne.implicitHeight, 1000)
            Component.onCompleted: essai.journal("prêt", true)

            Column {
                id: colonne

                Bouton { objectName: "avant"; text: "Avant" }
                Onglets {
                    id: barre
                    Onglet { id: tokens; objectName: "tokens"; text: "Tokens"; hoverEnabled: true }
                    Onglet { id: composants; objectName: "composants"; text: "Composants" }
                    Component.onCompleted: currentIndex = 1
                }
                Bouton { id: boutonApres; objectName: "apres"; text: "Après" }

                // Groupes d'essai (L2-32), dans une vue munie de son arbitre du curseur : un groupe vertical de trois
                // membres dont le deuxième porte une action secondaire, un groupe horizontal de trois membres, puis un
                // groupe dont tous les membres sont cachés. Chaque membre compte ses activations.
                Column {
                    id: vueGroupes
                    property VueCurseur dnVue: VueCurseur {}
                    component MembreEssai: Bouton {
                        property bool dnMembre: true
                        property int activations: 0
                        // Déplacement vertical par transformation, comme une rangée qui glisse : aucun changement
                        // d'enfants ne prévient le groupe.
                        property real glissement: 0
                        transform: Translate { y: glissement }
                        hoverEnabled: true
                        onClicked: activations++
                    }

                    GroupeClavier {
                        id: groupeV
                        Column {
                            MembreEssai { id: gv1; objectName: "gv1"; text: "V1" }
                            Row {
                                MembreEssai { id: gv2; objectName: "gv2"; text: "V2"; property Item dnSecondaire: gs2 }
                                Bouton { id: gs2; objectName: "gs2"; text: "S2"; hoverEnabled: true }
                            }
                            MembreEssai { id: gv3; objectName: "gv3"; text: "V3" }
                        }
                    }
                    GroupeClavier {
                        id: groupeH
                        orientation: Qt.Horizontal
                        Row {
                            MembreEssai { id: gh1; objectName: "gh1"; text: "H1" }
                            MembreEssai { id: gh2; objectName: "gh2"; text: "H2" }
                            MembreEssai { id: gh3; objectName: "gh3"; text: "H3" }
                        }
                    }
                    GroupeClavier {
                        id: groupeVide
                        Column {
                            MembreEssai { id: gvide1; objectName: "gvide1"; text: "X1"; visible: false }
                            MembreEssai { id: gvide2; objectName: "gvide2"; text: "X2"; visible: false }
                            MembreEssai { id: gvide3; objectName: "gvide3"; text: "X3"; visible: false }
                        }
                    }
                    // Groupe dynamique : ses membres naissent d'un modèle, vide au départ (le groupe n'est alors pas
                    // un arrêt). Un déplacement dans le modèle les réordonne sans changer d'enfant, un retrait les
                    // détruit.
                    GroupeClavier {
                        id: groupeD
                        Column {
                            Repeater {
                                id: repeteurD
                                model: ListModel { id: modeleD }
                                MembreEssai { required property string nom; objectName: nom; text: nom }
                            }
                        }
                    }
                }
                Champ { id: champ; objectName: "champ" }
                Jauge { id: jaugeEssai; objectName: "jauge"; value: 0.5 }
                Compteur { id: compteurEssai; objectName: "compteur"; from: 0; to: 3; value: 1 }

                Deroulant {
                    id: deroulantEssai
                    property int activations: 0
                    objectName: "deroulant"
                    model: ["Un", "Deux", "Trois"]
                    onActivated: activations++
                }

                // Pastilles dont chaque signal compte ses émissions ; elles ne sont pas un arrêt de tabulation.
                Pastilles {
                    id: pastillesEssai
                    property var emis: ({ fermer: 0, reduire: 0, agrandir: 0 })
                    onFermer: emis = Object.assign({}, emis, { fermer: emis.fermer + 1 })
                    onReduire: emis = Object.assign({}, emis, { reduire: emis.reduire + 1 })
                    onAgrandir: emis = Object.assign({}, emis, { agrandir: emis.agrandir + 1 })
                }

                Recherche { id: rechercheEssai; objectName: "recherche" }

                Depliable {
                    id: depliableEssai
                    text: "Section"
                    Texte { text: "Contenu" }
                }

                Bascule { id: basculeEssai; objectName: "bascule"; icone: "network-wireless"; text: "Wi-Fi" }

                // L'indicateur d'activité, arrêté : « essai activiteMarche » le lance.
                Activite { id: activiteEssai; running: false }

                // Clichés de l'indicateur d'activité : toutes les « interval » ms, son rendu est écrit dans un
                // fichier, agrandi de « zoom » pour mesurer ses grains au pixel. Les Animators ne mettent pas à
                // jour les propriétés des grains pendant leur course : seul le rendu dit où en est la vague.
                // Avec un affichage non nul, l'indicateur alterne marche (affichage ms) et arrêt (pause ms).
                Timer {
                    id: cliches
                    readonly property int zoom: 12
                    property string dossier
                    property int nombre: 0
                    property int affichage: 0
                    property int pause: 0
                    property real debut: 0
                    property var instants: []
                    repeat: true
                    onTriggered: {
                        const rang = instants.length, t = Date.now() - debut
                        if (affichage > 0) activiteEssai.running = t % (affichage + pause) < affichage
                        instants.push(t)
                        if (rang + 1 >= nombre) stop()
                        activiteEssai.grabToImage(r => {
                            if (!r.saveToFile(dossier + "/" + rang + ".png")) console.warn("essai : cliché non écrit")
                            if (rang + 1 === nombre) essai.journal("activiteCliches", instants.join(","))
                        }, Qt.size(activiteEssai.width * zoom, activiteEssai.height * zoom))
                    }
                }

                // Bouton qui porte l'infobulle et compte ses clics. L'infobulle n'a pas de texte : son délai et sa
                // fermeture s'éprouvent sans qu'aucune fenêtre ne s'ouvre.
                Bouton {
                    id: boutonBulle
                    property int clics: 0
                    objectName: "bulle"
                    text: "Bulle"
                    onClicked: clics++
                }

                // Vue munie d'un arbitre du curseur (VueCurseur), qui peut porter le modificateur inactive : deux
                // boutons A et B, dont l'état suit le curseur, juste après le bouton « bulle » dans la tabulation, et
                // une Rangee C hors de toute liste, qui peint son propre fond et porte à droite un bouton d'action E,
                // comme la ligne d'une liste ses actions.
                Row {
                    id: vueCurseur
                    property VueCurseur dnVue: VueCurseur {}
                    readonly property VueCurseur autreVue: VueCurseur {}
                    property bool dnInactive: false
                    Bouton { id: boutonA; text: "A"; hoverEnabled: true; etat.suitCurseur: true }
                    Bouton { id: boutonB; text: "B"; hoverEnabled: true; etat.suitCurseur: true }
                    Rangee {
                        id: rangeeSeule; index: 0; width: 120; text: "C"; icone: "network-wireless"; hoverEnabled: true
                        Bouton { id: boutonE; anchors.right: parent.right; text: "E"; hoverEnabled: true }
                    }
                }

                // Rangee D hors de toute liste et de toute vue munie d'un arbitre : elle suit la règle locale du
                // curseur (survolée ou focalisée au clavier).
                Rangee { id: rangeeLibre; index: 0; width: 60; text: "D"; hoverEnabled: true }

                Infobulle { id: infobulleEssai; cible: boutonBulle }

                // Infobulle sans texte dont la cible, un Bouton « mobile » créé et détruit à la demande, change en
                // cours de vie.
                Infobulle { id: infobulleMobile }

                Row {
                    Liste { id: listeMenu; property int activee: -1; model: 3; delegate: rangee; width: 100; height: 3 * Theme.density.rowHeight }
                    Liste { id: listeTemoin; property int activee: -1; model: 3; delegate: rangee; width: 100; height: 3 * Theme.density.rowHeight }
                }

                // Rangée de réglage R qui porte un Interrupteur allumé, dernier arrêt de tabulation : le focus
                // clavier de l'interrupteur ou le survol de la rangée y pose le curseur.
                ReglageLigne {
                    id: reglageEssai
                    width: 200
                    titre: "Réglage"
                    Interrupteur { id: interrupteurReglage; checked: true }
                }

                // Zone du curseur Z autour d'une Case cochée, contrôle isolé : son focus clavier ou son survol y pose
                // le curseur, sous lequel la case cochée garde son accent (marque P2, L2-32).
                ZoneCurseur {
                    id: zoneEssai
                    Case { id: caseZone; checked: true }
                }

                // Valeur copiable V, dans une vue munie de son propre arbitre : son focus clavier ou son survol y pose
                // la plaque du curseur, sans contour de focus (L2-73).
                Item {
                    property VueCurseur dnVue: VueCurseur {}
                    implicitWidth: valeurEssai.implicitWidth
                    implicitHeight: valeurEssai.implicitHeight
                    Valeur { id: valeurEssai; text: "192.168.1.10" }
                }

                // GroupeClavier vertical de trois Rangee hors de toute Liste (L2-32), dernier arrêt de tabulation : la
                // première est écrite à la main et porte le bouton « Oublier » en action secondaire, les deux autres
                // naissent d'un Repeater. La propriété rangeesCachee masque la rangée de ce rang dans le Repeater.
                Column {
                    id: vueRangees
                    property VueCurseur dnVue: VueCurseur {}
                    property int rangeesCachee: -1

                    GroupeClavier {
                        id: groupeR
                        Column {
                            Rangee {
                                id: rr0; objectName: "rr0"; index: 0; width: 200; text: "R0"; hoverEnabled: true
                                property int activations: 0
                                property Item dnSecondaire: oublier
                                onActive: activations++
                                Bouton {
                                    id: oublier; objectName: "oublier"; anchors.right: parent.right; text: "Oublier"
                                    hoverEnabled: true
                                    property int clics: 0
                                    onClicked: clics++
                                }
                            }
                            Repeater {
                                id: repeteurR
                                model: 2
                                Rangee {
                                    objectName: "rr" + (index + 1)
                                    width: 200; text: "R" + (index + 1); hoverEnabled: true
                                    visible: index + 1 !== vueRangees.rangeesCachee
                                    property int activations: 0
                                    onActive: activations++
                                }
                            }
                        }
                    }
                }
            }

            // Rangée des deux listes, qui sont assez hautes pour les montrer toutes. La plateforme offscreen met
            // Qt.styleHints.useHoverEffects à faux, ce qui ôte le survol aux gabarits : il est rendu ici, comme
            // sur un bureau. Chaque rangée activée inscrit son rang dans la propriété activee de sa liste.
            Component {
                id: rangee
                Rangee { text: "Rangée " + index; hoverEnabled: true; onActive: vue.activee = index }
            }

            // Overlay d'attention : sous offscreen, sa fenêtre (PanelWindow) ne peut pas se construire, ce qui éprouve
            // le repli de l'Overlay (échec journalisé, ouvert rendu à faux, registre vidé).
            Overlay {
                id: attentionEssai
                famille: "attention"
                Texte { text: "attention" }
            }

            // Overlay contextuel, ancré sur le bouton « bulle » : « essai ouvrirContextuel » l'ouvre, pour mesurer sa
            // fenêtre et la marge de son ombre.
            Overlay {
                id: contextuelEssai
                famille: "contextuel"
                ancre: boutonBulle
                Texte { text: "contextuel" }
            }

            // Ancres haute (80 px) et courte (28 px, la hauteur d'un bouton de la coque), sur lesquelles se posent un
            // contextuel et une infobulle d'essai pour éprouver l'ancrage.
            Item { id: ancreHaute; width: 100; height: 80 }
            Overlay {
                id: contextuelAncre
                famille: "contextuel"
                ancre: ancreHaute
                Texte { text: "contextuel"; Component.onCompleted: essai.contenus.contextuel++ }
            }
            Overlay {
                id: bulleAncree
                famille: "infobulle"
                ancre: ancreHaute
                Texte { text: "bulle"; Component.onCompleted: essai.contenus.bulle++ }
            }
            Item { id: ancreCourte; width: 100; height: 28 }
            Overlay { id: contextuelCourte; famille: "contextuel"; ancre: ancreCourte; Texte { text: "contextuel" } }
            Overlay { id: bulleCourteAncree; famille: "infobulle"; ancre: ancreCourte; Texte { text: "bulle" } }

            // Mouvement des surfaces surgissantes (L2-58) : le contextuel et la bulle de l'ancre haute, et un contextuel
            // jetable sur l'ancre courte, créé et détruit à la demande, sont suivis dès la naissance de leur fenêtre.
            Component {
                id: modeleOverlay
                Overlay { famille: "contextuel"; ancre: ancreCourte; Texte { text: "jetable" } }
            }
            Connections {
                target: contextuelAncre.chargeur
                function onItemChanged() {
                    essai.suivreForme("contextuel", target.item)
                    if (essai.rouvrirANaissance === "contextuel" && target.item) {
                        essai.rouvrirANaissance = ""
                        contextuelAncre.ouvert = true
                    }
                }
            }
            // Overlay dont le contenu porte un Bouton, pour lire le rôle de fond hérité dans un cadre ouvert.
            Overlay {
                id: roleEssai
                famille: "contextuel"
                ancre: ancreCourte
                Bouton {
                    text: "rôle"
                    Component.onCompleted: essai.boutonRole = this
                }
            }
            Connections {
                target: bulleAncree.chargeur
                function onItemChanged() { essai.suivreForme("bulle", target.item) }
            }
            Connections {
                target: essai.jetable?.chargeur ?? null
                function onItemChanged() { essai.suivreForme("jetable", target.item) }
            }
            Timer {
                id: reouverture
                interval: 50
                property Overlay cible: null
                onTriggered: { cible.ouvert = true; essai.rouvert = true }
            }

            // Infobulle créée et détruite à la demande sur le bouton « bulle », qui lui survit ; ses gestionnaires sont
            // gardés dans des propriétés typées, que le moteur remet à null quand ils sont détruits.
            property Infobulle jetable: null
            property HoverHandler gardeSurvol: null
            property TapHandler gardeAppui: null

            Component {
                id: modeleInfobulle
                Infobulle { cible: boutonBulle }
            }

            // Cible créée à la demande dans le contenu de la fenêtre, pour l'infobulle mobile.
            Component {
                id: modeleCible
                Bouton { objectName: "mobile"; text: "Mobile" }
            }

            TestEvent { id: clavier }

            IpcHandler {
                target: "essai"

                // focaliser — donne le focus du clavier au bouton « bulle », au déroulant, à la liste du menu, à
                // l'interrupteur de la rangée de réglage, à la case de la zone Z ou à la valeur V. Entrée : nom,
                // « bulle », « deroulant », « menu », « interrupteur », « case » ou « valeur ». Sortie : aucune.
                // Erreurs : TypeError pour un nom inconnu.
                // Dépendances : boutonBulle, deroulantEssai, listeMenu, interrupteurReglage, caseZone, valeurEssai.
                function focaliser(nom: string): void {
                    ({ bulle: boutonBulle, deroulant: deroulantEssai, menu: listeMenu,
                       interrupteur: interrupteurReglage, case: caseZone, valeur: valeurEssai })[nom]
                        .forceActiveFocus(Qt.TabFocusReason)
                }

                // touche — frappe une touche dans la fenêtre, comme le clavier.
                // Entrée : nom, "tab", "majtab" (Maj+Tab, reçu comme Backtab), "gauche", "droite", "haut", "bas",
                // "espace", "entree", "entreepave" (Entrée du pavé numérique, avec le modificateur Keypad) ou "echap".
                // Sortie : aucune. Erreurs : TypeError pour un nom inconnu. Dépendances : clavier (TestEvent).
                function touche(nom: string): void {
                    const cle = ({ tab: Qt.Key_Tab, majtab: Qt.Key_Backtab, gauche: Qt.Key_Left, droite: Qt.Key_Right,
                                   haut: Qt.Key_Up, bas: Qt.Key_Down, espace: Qt.Key_Space, entree: Qt.Key_Return,
                                   echap: Qt.Key_Escape, entreepave: Qt.Key_Enter })[nom]
                    clavier.keyClick(cle, nom === "majtab" ? Qt.ShiftModifier : nom === "entreepave" ? Qt.KeypadModifier
                                     : Qt.NoModifier, -1)
                }

                // ouvrirAttention — ouvre l'Overlay d'attention d'essai. Entrées : aucune. Sortie : aucune.
                // Erreurs : aucune ; l'échec de construction de la fenêtre est journalisé par l'Overlay.
                // Dépendances : attentionEssai.
                function ouvrirAttention(): void {
                    attentionEssai.ouvert = true
                }

                // attention — journalise l'état ouvert de l'Overlay d'attention d'essai et l'attention retenue par le
                // registre (null si aucune). Entrées : aucune. Sortie : aucune ; « essai : attention <bool>
                // <null|retenue> ». Erreurs : aucune. Dépendances : attentionEssai, Overlays, journal.
                function attention(): void {
                    essai.journal("attention", attentionEssai.ouvert + " "
                        + (Overlays.attention === null ? "null" : "retenue"))
                }

                // ouvrirContextuel — ouvre l'Overlay contextuel d'essai. Entrées : aucune. Sortie : aucune.
                // Erreurs : aucune. Dépendances : contextuelEssai.
                function ouvrirContextuel(): void {
                    contextuelEssai.ouvert = true
                    contextuelAncre.ouvert = true
                    bulleAncree.ouvert = true
                    contextuelCourte.ouvert = true
                    bulleCourteAncree.ouvert = true
                }

                // contextuel — journalise la largeur et la hauteur de la fenêtre du contextuel, celles de son cadre,
                // puis la marge de son ombre. Entrées : aucune. Sortie : aucune ; « essai : contextuel <l> <h> <l> <h>
                // <marge> » ; « absent » tant que la fenêtre n'est pas construite. Erreurs : aucune.
                // Dépendances : contextuelEssai (chargeur, fenêtre, cadre), journal.
                function contextuel(): void {
                    const f = contextuelEssai.chargeur.item
                    essai.journal("contextuel", f ? [f.width, f.height, f.cadre.width, f.cadre.height, f.cadre.marge].join(" ") : "absent")
                }

                // ancrage — journalise où l'ancrage de la fenêtre d'un Overlay d'essai posera le cadre visible, d'après
                // le modèle d'xdg_popup : la fenêtre se pose sous le bord bas du rectangle d'ancrage, alignée sur son
                // bord gauche (contextuel) ou centrée sur lui (infobulle), et le cadre est en retrait de la marge.
                // Entrée : nom, "contextuel", "bulle", "contextuelCourt" ou "bulleCourte" (ancre haute de 80 px ou
                // courte de 28 px). Sortie : aucune ; « essai : ancrage <nom> <dx> <dy> <marge> <flipY> », où dx est
                // le décalage du coin haut gauche du cadre (contextuel) ou de son centre horizontal (infobulle) au
                // coin bas gauche de l'ancre, dy celui de son bord haut au bord bas de l'ancre, et flipY vrai si
                // l'ajustement contient le retournement vertical ; « absent » tant que la fenêtre n'est pas
                // construite. Erreurs : aucune. Dépendances : les Overlay d'ancrage, journal.
                function ancrage(nom: string): void {
                    const o = ({ contextuel: contextuelAncre, bulle: bulleAncree, contextuelCourt: contextuelCourte,
                                 bulleCourte: bulleCourteAncree })[nom]
                    const ancre = o.ancre
                    const f = o.chargeur.item
                    if (!f) return essai.journal("ancrage", nom + " absent")
                    const r = f.anchor.rect, m = f.cadre.marge
                    const dx = nom.startsWith("bulle") ? r.x + r.width / 2 - ancre.width / 2 : r.x + m
                    const flipY = (f.anchor.adjustment & PopupAdjustment.FlipY) !== 0
                    essai.journal("ancrage", [nom, dx, r.y + r.height + m - ancre.height, m, flipY].join(" "))
                }

                // origine — journalise le segment d'où naît le cadre d'une surface surgissante (Forme.origine).
                // Entrées : bulle et serre, "true" ou "false" ; gaucheCadre, ancreL et largeur, nombres en texte ; pointX,
                // nombre en texte ou chaîne vide pour null. Sortie : aucune ; « essai : origine <gauche> <droite> ».
                // Erreurs : aucune. Dépendances : forme.js, journal.
                function origine(bulle: string, serre: string, gaucheCadre: string, ancreL: string, pointX: string,
                                 largeur: string): void {
                    const o = Forme.origine(bulle === "true", serre === "true", Number(gaucheCadre), Number(ancreL),
                                            pointX === "" ? null : Number(pointX), Number(largeur))
                    essai.journal("origine", o.gauche + " " + o.droite)
                }

                // forme — journalise la forme courante du cadre d'un Overlay d'essai. Entrée : nom, voir suivi.
                // Sortie : aucune ; « essai : forme <ligneForme> ». Erreurs : aucune. Dépendances : ligneForme, journal.
                function forme(nom: string): void {
                    essai.journal("forme", fenetre.ligneForme(nom))
                }

                // basculer — ouvre l'Overlay d'essai s'il est fermé, le ferme sinon, puis journalise aussitôt sa forme.
                // Entrée : nom, voir suivi. Sortie : aucune ; « essai : basculer <ligneForme> ». Erreurs : aucune.
                // Dépendances : suivi, ligneForme, journal.
                function basculer(nom: string): void {
                    const o = fenetre.suivi(nom)
                    o.ouvert = !o.ouvert
                    const r = essai.releves[nom]
                    if (r && o.chargeur.item) r.hmin = o.chargeur.item.forme.hauteur
                    essai.journal("basculer", fenetre.ligneForme(nom))
                }

                // regler — règle le mouvement réduit de la coque d'essai, puis journalise aussitôt la forme d'un
                // Overlay.
                // Entrées : nom, voir suivi ; reduit, « true » pour le mouvement réduit, autre valeur pour le normal.
                // Sortie : aucune ; « essai : regler <ligneForme> ». Erreurs : aucune. Dépendances : Theme, ligneForme,
                // journal.
                function regler(nom: string, reduit: string): void {
                    Theme.mouvementReduit = reduit === "true"
                    essai.journal("regler", fenetre.ligneForme(nom))
                }

                // releve — journalise le relevé de forme d'un Overlay d'essai. Entrée : nom, voir suivi. Sortie : aucune ;
                // « essai : releve <gauche> <droite> <hauteur> <changements> <hauteurMin> », la forme étant celle de la
                // naissance de la fenêtre. Erreurs : TypeError sans relevé. Dépendances : essai.releves, journal.
                function releve(nom: string): void {
                    const r = essai.releves[nom], n = r.naissance
                    essai.journal("releve", [n.gauche, n.droite, n.hauteur, r.changements, r.hmin].join(" "))
                }

                // derniereImage — journalise la hauteur et l'opacité du cadre dans la dernière image présentée par la
                // fenêtre d'un Overlay d'essai, détruite ou non. Entrée : nom, voir suivi. Sortie : aucune ;
                // « essai : derniereImage <hauteur> <opacite> », « aucune » sans image. Erreurs : TypeError sans relevé.
                // Dépendances : essai.releves, journal.
                function derniereImage(nom: string): void {
                    const i = essai.releves[nom].image
                    essai.journal("derniereImage", i ? i.join(" ") : "aucune")
                }

                // roleOverlay — ouvre l'Overlay roleEssai si besoin, puis journalise le rôle de fond et le modificateur
                // inactive que son Bouton hérite. Entrées : aucune. Sortie : aucune ; « essai : roleOverlay <rôle>
                // <inactive> », « absent » tant que le contenu n'est pas construit. Erreurs : aucune.
                // Dépendances : roleEssai, essai.boutonRole, etats.js, journal.
                function roleOverlay(): void {
                    roleEssai.ouvert = true
                    const b = essai.boutonRole
                    essai.journal("roleOverlay", b ? Etats.herite(b, "dnRole", "aucun") + " "
                                                     + Etats.herite(b, "dnInactive", "aucun") : "absent")
                }

                // courseReouverture — ouvre puis ferme l'Overlay d'essai dans le même tour, et le rouvre dès que sa fenêtre,
                // achevée malgré la fermeture, lui est remise, avant que cette fenêtre ne se lâche. Entrée : nom,
                // « contextuel ». Sortie : aucune. Erreurs : aucune. Dépendances : fenetre.suivi, essai.rouvrirANaissance.
                function courseReouverture(nom: string): void {
                    const o = fenetre.suivi(nom)
                    essai.rouvrirANaissance = nom
                    o.ouvert = true
                    o.ouvert = false
                }

                // fermerEtCacherFenetre — ferme l'Overlay d'essai puis cache la fenêtre de son ancre dans le même tour ;
                // montrerFenetre la remontre. Entrée : nom, voir suivi. Sortie : aucune. Erreurs : aucune.
                // Dépendances : fenetre.suivi, fenetre.
                function fermerEtCacherFenetre(nom: string): void {
                    fenetre.suivi(nom).ouvert = false
                    fenetre.visible = false
                }
                function montrerFenetre(): void {
                    fenetre.visible = true
                }

                // sortie — journalise enSortie d'un Overlay d'essai. Entrée : nom, voir suivi. Sortie : aucune ;
                // « essai : sortie <bool> ». Erreurs : aucune. Dépendances : suivi, journal.
                function sortie(nom: string): void {
                    essai.journal("sortie", fenetre.suivi(nom).enSortie)
                }

                // contenus — journalise le nombre d'instanciations du contenu d'un Overlay d'essai. Entrée : nom,
                // « contextuel » ou « bulle ». Sortie : aucune ; « essai : contenus <n> ». Erreurs : aucune.
                // Dépendances : essai.contenus, journal.
                function contenus(nom: string): void {
                    essai.journal("contenus", essai.contenus[nom])
                }

                // rouvrirEnSortie — ferme l'Overlay d'essai, puis le rouvre 50 ms plus tard, pendant la sortie de son
                // cadre ; la hauteur minimale du relevé repart de la hauteur courante. Entrée : nom, voir suivi.
                // Sortie : aucune. Erreurs : aucune. Dépendances : suivi, reouverture, essai.releves.
                function rouvrirEnSortie(nom: string): void {
                    const o = fenetre.suivi(nom)
                    essai.rouvert = false
                    o.ouvert = false
                    const r = essai.releves[nom]
                    if (r && o.chargeur.item) r.hmin = o.chargeur.item.forme.hauteur
                    reouverture.cible = o
                    reouverture.restart()
                }

                // rouvert — journalise si la réouverture différée a eu lieu. Entrées : nom, ignoré (voir suivi).
                // Sortie : aucune ; « essai : rouvert <bool> ». Erreurs : aucune. Dépendances : essai.rouvert, journal.
                function rouvert(nom: string): void {
                    essai.journal("rouvert", essai.rouvert)
                }

                // ouvrirFermer — ouvre puis ferme l'Overlay d'essai dans le même tour, avant toute construction.
                // Entrée : nom, voir suivi. Sortie : aucune. Erreurs : aucune. Dépendances : suivi.
                function ouvrirFermer(nom: string): void {
                    const o = fenetre.suivi(nom)
                    o.ouvert = true
                    o.ouvert = false
                }

                // fermerEtCacher — ferme l'Overlay d'essai puis cache son ancre dans le même tour, et la remontre une fois
                // la fenêtre détruite. Entrée : nom, voir suivi. Sortie : aucune. Erreurs : aucune.
                // Dépendances : suivi.
                function fermerEtCacher(nom: string): void {
                    const o = fenetre.suivi(nom)
                    o.ouvert = false
                    o.ancre.visible = false
                    Qt.callLater(() => o.ancre.visible = true)
                }

                // creerJetable — crée l'Overlay jetable et l'ouvre. Entrées : aucune. Sortie : aucune.
                // Erreurs : aucune. Dépendances : modeleOverlay, essai.jetable.
                function creerJetable(): void {
                    essai.jetable = modeleOverlay.createObject(fenetre)
                    essai.jetable.ouvert = true
                }

                // detruireJetableEnSortie — ferme l'Overlay jetable puis le détruit pendant la sortie de son cadre.
                // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : essai.jetable.
                function detruireJetableEnSortie(): void {
                    essai.jetable.ouvert = false
                    essai.jetable.destroy()
                }

                // anneaux — journalise, pour la barre d'onglets, le segment « composants », la jauge, le compteur, la
                // bascule, la section et l'interrupteur de la rangée de réglage, s'ils déclarent encore un anneau de
                // focus (L2-73 les a tous retirés). Entrées : aucune. Sortie : aucune ; « essai : anneaux <bool>… ».
                // Erreurs : aucune. Dépendances : ces sept contrôles, journal.
                function anneaux(): void {
                    essai.journal("anneaux", [barre, composants, jaugeEssai, compteurEssai, basculeEssai, depliableEssai,
                                              interrupteurReglage].map(o => "anneau" in o).join(" "))
                }

                // reglageCurseur — journalise la sélection de l'Etat de la rangée de réglage R, vrai si elle porte le
                // curseur, puis la sélection de son interrupteur. Entrées : aucune. Sortie : aucune ; « essai :
                // reglageCurseur <sélection> <bool> <sélection> ». Erreurs : aucune.
                // Dépendances : reglageEssai, interrupteurReglage, journal.
                function reglageCurseur(): void {
                    essai.journal("reglageCurseur", [reglageEssai.etat.selection, reglageEssai.etat.sousCurseur,
                                                     interrupteurReglage.etat.selection].join(" "))
                }

                // caseActive — active ou désactive la case de la zone Z. Entrée : valeur. Sortie : aucune.
                // Erreurs : aucune. Dépendances : caseZone.
                function caseActive(valeur: bool): void {
                    caseZone.enabled = valeur
                }

                // zoneMarque — pose la propriété marque de la zone Z. Entrée : valeur. Sortie : aucune.
                // Erreurs : aucune. Dépendances : zoneEssai.
                function zoneMarque(valeur: bool): void {
                    zoneEssai.marque = valeur
                }

                // zonePlaque — journalise, pour la zone Z : vrai si elle porte le curseur, vrai si elle relaie une
                // pression, puis la couleur visée par le ressort de sa plaque. Entrées : aucune. Sortie : aucune ;
                // « essai : zonePlaque <bool> <bool> <#fond> ». Erreurs : aucune. Dépendances : zoneEssai, journal.
                function zonePlaque(): void {
                    essai.journal("zonePlaque", [zoneEssai.etat.sousCurseur, zoneEssai.down,
                                                 zoneEssai.etat.children[0].target].join(" "))
                }

                // valeurCurseur — journalise, pour la valeur V : vrai si elle porte le curseur, la couleur visée par le
                // ressort de sa plaque, puis le nombre de ses enfants dont le contour prend la couleur de focus
                // (Theme.focus.color, celle de l'ancien contour de focus). Entrées : aucune. Sortie : aucune ;
                // « essai : valeurCurseur <bool> <#fond> <n> ». Erreurs : aucune.
                // Dépendances : valeurEssai (Etat, ressort de fond premier enfant), Theme (focus), journal.
                function valeurCurseur(): void {
                    essai.journal("valeurCurseur", [valeurEssai.etat.sousCurseur, valeurEssai.etat.children[0].target,
                        valeurEssai.children.filter(c => c.border && Qt.colorEqual(c.border.color, Theme.focus.color))
                            .length].join(" "))
                }

                // arretRangee — dit si une rangée hors liste est un arrêt de tabulation. Entrée : nom, « C » ou « D » (la
                // rangée seule, la rangée libre hors de tout groupe). Sortie : aucune ; « essai : arretRangee <bool> ».
                // Erreurs : TypeError pour un nom inconnu. Dépendances : rangeeSeule, rangeeLibre, journal.
                function arretRangee(nom: string): void {
                    essai.journal("arretRangee", String(({ C: rangeeSeule, D: rangeeLibre })[nom].activeFocusOnTab))
                }

                // allumes — journalise, pour la rangée R puis la zone Z : vrai si elle porte le curseur, puis la
                // couleur visée par le ressort du fond du contrôle allumé qu'elle porte (l'interrupteur de R, la case
                // cochée de Z). Entrées : aucune. Sortie : aucune ; « essai : allumes <bool> <#fond> <bool> <#fond> ».
                // Erreurs : aucune. Dépendances : reglageEssai, interrupteurReglage, zoneEssai, caseZone (Etat,
                // ressort de fond premier enfant), journal.
                function allumes(): void {
                    essai.journal("allumes", [reglageEssai.etat.sousCurseur, interrupteurReglage.etat.children[0].target,
                                              zoneEssai.etat.sousCurseur, caseZone.etat.children[0].target].join(" "))
                }

                // marque — journalise la marque du curseur d'un élément (L2-32) : vrai s'il porte le curseur, le rôle de
                // son Etat et la couleur visée par le ressort de son fond, puis, pour une rangée, la couleur peinte de
                // son icône, celle de son libellé et vrai en graisse moyenne. Pour « menu », la
                // rangée courante de la liste du menu, le premier champ étant vrai si le curseur est dans la liste.
                // Entrée : nom, "C", "D", "R", "Z", "V", "T" (l'onglet « tokens »), "rr0", "rr1", "rr2" ou "menu".
                // Sortie : aucune ; « essai : marque <bool> <rôle> <#fond> [<#icône> <#libellé> <gras>] ».
                // Erreurs : TypeError pour un nom inconnu. Dépendances : les éléments nommés, listeMenu
                // (curseurDedans, currentItem), journal.
                function marque(nom: string): void {
                    const rangee = r => [r.glyphe.couleur, r.libelle.color, r.gras]
                    if (nom === "menu") {
                        const l = listeMenu
                        essai.journal("marque", [l.curseurDedans, l.currentItem.etat.role, l.currentItem.etat.fondCible,
                                                 ...rangee(l.currentItem)].join(" "))
                        return
                    }
                    const e = ({ C: rangeeSeule, D: rangeeLibre, R: reglageEssai, Z: zoneEssai, V: valeurEssai, T: tokens,
                                 rr0: rr0, rr1: repeteurR.itemAt(0), rr2: repeteurR.itemAt(1) })[nom]
                    essai.journal("marque", [e.etat.sousCurseur, e.etat.role, e.etat.children[0].target,
                                             ...(e.glyphe ? rangee(e) : [])].join(" "))
                }

                // listeNavigation — fait de la liste du menu une colonne de navigation, ou l'en retire.
                // Entrée : valeur, nouvelle propriété navigation. Sortie : aucune. Erreurs : aucune.
                // Dépendances : listeMenu.
                function listeNavigation(valeur: bool): void {
                    listeMenu.navigation = valeur
                }

                // materiauDpr — journalise le rapport de pixels que reçoit le Materiau du fond du champ, celui de la
                // fenêtre (QT_SCALE_FACTOR compris). Entrées : aucune. Sortie : aucune ; « essai : materiauDpr <dpr> ».
                // Erreurs : aucune. Dépendances : champ (background, un Materiau), journal.
                function materiauDpr(): void {
                    essai.journal("materiauDpr", champ.background.dpr)
                }

                // compteur — journalise la valeur du compteur, son focus clavier (visualFocus), puis l'activation des
                // demi-boutons haut et bas. Entrées : aucune. Sortie : aucune ; « essai : compteur <valeur> <bool>
                // <bool> <bool> ». Erreurs : aucune. Dépendances : compteurEssai, journal.
                function compteur(): void {
                    const c = compteurEssai
                    essai.journal("compteur", [c.value, c.visualFocus, c.up.indicator.enabled,
                                               c.down.indicator.enabled].join(" "))
                }

                // molette — fait tourner la molette d'un cran au-dessus du compteur.
                // Entrée : sens, 1 vers le haut, -1 vers le bas. Sortie : aucune. Erreurs : aucune.
                // Dépendances : compteurEssai, clavier (TestEvent).
                function molette(sens: int): void {
                    const c = compteurEssai
                    clavier.mouseWheel(c, c.width / 4, c.height / 2, Qt.NoButton, Qt.NoModifier, 0, 120 * sens, -1)
                }

                // deroulant — journalise le rang et le texte du déroulant, le nombre d'activations, l'état ouvert de
                // son menu, puis, menu ouvert, la rangée courante de la liste, son drapeau focusClavier et la
                // visibilité de la coche de chaque rangée. Entrées : aucune. Sortie : aucune ; « essai : deroulant
                // <rang> <texte> <n> <bool> [<rang> <bool> <bool>…] ». Erreurs : aucune.
                // Dépendances : deroulantEssai (menu, liste), journal.
                function deroulant(): void {
                    const d = deroulantEssai, l = d.liste
                    // La coche d'une rangée se trouve par son objectName (« glyphe », celui de Coche), à toute
                    // profondeur.
                    const glyphe = e => e?.objectName === "glyphe" ? e
                        : Array.from(e?.children ?? []).map(glyphe).find(g => g) ?? null
                    const coches = l ? [0, 1, 2].map(i => glyphe(l.itemAtIndex(i))?.visible) : []
                    essai.journal("deroulant", [d.currentIndex, d.displayText, d.activations, d.menu.ouvert]
                        .concat(l ? [l.currentIndex, l.focusClavier] : [], coches).join(" "))
                }

                // cliquerDeroulant — clique au centre du déroulant, comme la souris.
                // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : deroulantEssai, clavier.
                function cliquerDeroulant(): void {
                    const d = deroulantEssai
                    clavier.mouseClick(d, d.width / 2, d.height / 2, Qt.LeftButton, Qt.NoModifier, -1)
                }

                // pointerRangee — pose le pointeur sur une rangée du menu ouvert du déroulant, et l'y clique si
                // demandé. Les événements de la souris vont à la fenêtre de la rangée, le menu, même sans focus
                // clavier. Entrées : rang, rang de la rangée ; clic, vrai pour cliquer. Sortie : aucune. Erreurs :
                // TypeError si le menu est fermé. Dépendances : deroulantEssai (liste), clavier.
                function pointerRangee(rang: int, clic: bool): void {
                    const r = deroulantEssai.liste.itemAtIndex(rang)
                    clavier.mouseMove(r, r.width / 2, r.height / 2, -1, Qt.NoButton, Qt.NoModifier)
                    if (clic) clavier.mouseClick(r, r.width / 2, r.height / 2, Qt.LeftButton, Qt.NoModifier, -1)
                }

                // pastilles — journalise le survol du groupe, la visibilité des trois glyphes et le nombre
                // d'émissions de fermer, reduire et agrandir. Entrées : aucune. Sortie : aucune ; « essai :
                // pastilles <bool> <bool> <bool> <bool> <n> <n> <n> ». Erreurs : aucune.
                // Dépendances : pastillesEssai (survol, disques, emis), journal.
                function pastilles(): void {
                    const p = pastillesEssai, e = p.emis
                    essai.journal("pastilles", [p.survol, ...[0, 1, 2].map(i => p.disques.itemAt(i).trace.visible),
                                                e.fermer, e.reduire, e.agrandir].join(" "))
                }

                // pastillesCouleurs — journalise la couleur peinte de chacune des trois pastilles.
                // Entrées : aucune. Sortie : aucune ; « essai : pastillesCouleurs <#> <#> <#> ». Erreurs : aucune.
                // Dépendances : pastillesEssai (disques), journal.
                function pastillesCouleurs(): void {
                    essai.journal("pastillesCouleurs", [0, 1, 2].map(i => pastillesEssai.disques.itemAt(i).couleur)
                        .join(" "))
                }

                // appuyerPastille — pose le pointeur au centre d'une pastille, comme la souris qui s'y déplace, puis
                // y enfonce le bouton gauche, ou l'y relâche.
                // Entrées : rang, 0, 1 ou 2 ; appui, vrai pour enfoncer, faux pour relâcher. Sortie : aucune.
                // Erreurs : TypeError pour un rang absent. Dépendances : pastillesEssai, clavier (TestEvent).
                function appuyerPastille(rang: int, appui: bool): void {
                    const d = pastillesEssai.disques.itemAt(rang)
                    clavier.mouseMove(d, d.width / 2, d.height / 2, -1, Qt.NoButton, Qt.NoModifier)
                    if (appui) clavier.mousePress(d, d.width / 2, d.height / 2, Qt.LeftButton, Qt.NoModifier, -1)
                    else clavier.mouseRelease(d, d.width / 2, d.height / 2, Qt.LeftButton, Qt.NoModifier, -1)
                }

                // bascule — journalise la bascule d'essai : allumée, sélection de son Etat, focus clavier.
                // Entrées : aucune. Sortie : aucune ; « essai : bascule <bool> <sélection> <bool> ». Erreurs : aucune.
                // Dépendances : basculeEssai, journal.
                function bascule(): void {
                    const b = basculeEssai
                    essai.journal("bascule", [b.checked, b.etat.selection, b.visualFocus].join(" "))
                }

                // pointerPastille — pose le pointeur au centre d'une pastille, et l'y clique si demandé.
                // Entrées : rang, 0 (fermer), 1 (réduire) ou 2 (agrandir) ; clic, vrai pour cliquer.
                // Sortie : aucune. Erreurs : TypeError pour un rang absent. Dépendances : pastillesEssai, clavier.
                function pointerPastille(rang: int, clic: bool): void {
                    const d = pastillesEssai.disques.itemAt(rang)
                    clavier.mouseMove(d, d.width / 2, d.height / 2, -1, Qt.NoButton, Qt.NoModifier)
                    if (clic) clavier.mouseClick(d, d.width / 2, d.height / 2, Qt.LeftButton, Qt.NoModifier, -1)
                }

                // pastillesReduire — active ou désactive la pastille de réduction.
                // Entrée : valeur, nouveau reduireActif. Sortie : aucune. Erreurs : aucune.
                // Dépendances : pastillesEssai.
                function pastillesReduire(valeur: bool): void {
                    pastillesEssai.reduireActif = valeur
                }

                // activite — journalise l'état en marche de l'animation de chacun des trois grains de l'indicateur.
                // Entrées : aucune. Sortie : aucune ; « essai : activite <bool> <bool> <bool> ». Erreurs : aucune.
                // Dépendances : activiteEssai (repeteur), journal.
                function activite(): void {
                    essai.journal("activite", [0, 1, 2].map(i => activiteEssai.repeteur.itemAt(i).animation.running)
                                                     .join(" "))
                }

                // activiteMarche — lance ou arrête l'indicateur.
                // Entrée : valeur, nouvelle marche. Sortie : aucune. Erreurs : aucune. Dépendances : activiteEssai.
                function activiteMarche(valeur: bool): void {
                    activiteEssai.running = valeur
                }

                // activiteCliches — photographie l'indicateur à intervalle régulier, en marche continue ou par
                // affichages courts répétés, puis journalise l'instant de chaque cliché.
                // Entrées : dossier, où écrire <rang>.png ; nombre de clichés ; pas, intervalle en ms ; affichage
                // et pause, durées en ms de la marche et de l'arrêt alternés (affichage nul : la marche n'est
                // pas touchée). Sortie : aucune ; « essai : activiteCliches <ms,ms,…> », instants comptés depuis
                // l'appel, une fois le dernier cliché écrit. Erreurs : « essai : cliché non écrit » au journal.
                // Dépendances : cliches, activiteEssai.
                function activiteCliches(dossier: string, nombre: int, pas: int, affichage: int, pause: int): void {
                    Object.assign(cliches, { dossier, nombre, affichage, pause, interval: pas, instants: [],
                                             debut: Date.now() })
                    cliches.start()
                }

                // recherche — journalise le texte de la recherche, entre chevrons, et la visibilité de son bouton
                // d'effacement. Entrées : aucune. Sortie : aucune ; « essai : recherche «<texte>» <bool> ».
                // Erreurs : aucune. Dépendances : rechercheEssai (effacer), journal.
                function recherche(): void {
                    essai.journal("recherche", "«" + rechercheEssai.text + "» " + rechercheEssai.effacer.visible)
                }

                // rechercheTexte — remplace le texte de la recherche.
                // Entrée : texte, nouveau contenu. Sortie : aucune. Erreurs : aucune. Dépendances : rechercheEssai.
                function rechercheTexte(texte: string): void {
                    rechercheEssai.text = texte
                }

                // cliquerEffacer — clique au centre du bouton d'effacement de la recherche, comme la souris.
                // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : rechercheEssai, clavier.
                function cliquerEffacer(): void {
                    const e = rechercheEssai.effacer
                    clavier.mouseClick(e, e.width / 2, e.height / 2, Qt.LeftButton, Qt.NoModifier, -1)
                }

                // depliable — journalise l'état de la section : ouverte, bloc de contenu visible, en-tête sous le
                // curseur. Entrées : aucune. Sortie : aucune ; « essai : depliable <bool> <bool> <bool> ». Erreurs :
                // aucune. Dépendances : depliableEssai (bloc, etat), journal.
                function depliable(): void {
                    const d = depliableEssai
                    essai.journal("depliable", [d.ouvert, d.bloc.visible, d.etat.sousCurseur].join(" "))
                }

                // chevronDepliable — journalise la couleur du chevron de la section et l'accent autonome du thème, pour
                // la marque P2 du chevron (D330). Entrées : aucune. Sortie : aucune ; « essai : chevronDepliable
                // <couleur> <accent> ». Erreurs : aucune. Dépendances : depliableEssai (chevron), journal, Theme.
                function chevronDepliable(): void {
                    essai.journal("chevronDepliable", [String(depliableEssai.chevron.couleur),
                                                       String(Theme.color.accentStandalone)].join(" "))
                }

                // cliquerDepliable — clique au centre de l'en-tête de la section, comme la souris.
                // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : depliableEssai, clavier.
                function cliquerDepliable(): void {
                    const e = depliableEssai.entete
                    clavier.mouseClick(e, e.width / 2, e.height / 2, Qt.LeftButton, Qt.NoModifier, -1)
                }

                // bulle — journalise l'état de l'infobulle (délai armé, délai écoulé, overlay ouvert) et le nombre
                // de clics reçus par le bouton qui la porte. Entrées : aucune. Sortie : aucune ; « essai : bulle
                // <bool> <bool> <bool> <n> ». Erreurs : aucune. Dépendances : infobulleEssai, boutonBulle, journal.
                function bulle(): void {
                    const i = infobulleEssai
                    essai.journal("bulle", [i.armee, i.due, i.bulle.ouvert, boutonBulle.clics].join(" "))
                }

                // survolerBulle — pose le pointeur au centre du bouton « bulle », puis journalise aussitôt, dans le
                // même appel, l'état de l'infobulle, pour que la lecture ne coure pas après le délai.
                // Entrées : aucune. Sortie : aucune ; « essai : survolerBulle <bool> <bool> <bool> <n> », comme bulle.
                // Erreurs : aucune. Dépendances : boutonBulle, infobulleEssai, clavier, journal.
                function survolerBulle(): void {
                    clavier.mouseMove(boutonBulle, boutonBulle.width / 2, boutonBulle.height / 2, -1, Qt.NoButton,
                                      Qt.NoModifier)
                    const i = infobulleEssai
                    essai.journal("survolerBulle", [i.armee, i.due, i.bulle.ouvert, boutonBulle.clics].join(" "))
                }

                // cibleNouvelle — crée un Bouton « mobile » dans le contenu de la fenêtre, en haut à gauche, par-dessus
                // la colonne (posé au bas de la colonne, il tomberait hors de la fenêtre, qui ne s'agrandit pas
                // aussitôt), et en fait la cible de l'infobulle mobile. Entrées : aucune. Sortie : aucune.
                // Erreurs : aucune. Dépendances : modeleCible, colonne, infobulleMobile.
                function cibleNouvelle(): void {
                    infobulleMobile.cible = modeleCible.createObject(colonne.parent)
                }

                // cibleDetruire — détruit la cible courante de l'infobulle mobile, sans la retirer de l'infobulle.
                // Entrées : aucune. Sortie : aucune. Erreurs : aucune ; sans cible, rien.
                // Dépendances : infobulleMobile.
                function cibleDetruire(): void {
                    infobulleMobile.cible?.destroy()
                }

                // cibleVisible — montre ou cache la cible de l'infobulle mobile, sans la détruire.
                // Entrée : visible, vrai pour la montrer. Sortie : aucune. Erreurs : aucune ; sans cible, rien.
                // Dépendances : infobulleMobile.
                function cibleVisible(visible: bool): void {
                    if (infobulleMobile.cible) infobulleMobile.cible.visible = visible
                }

                // survolerMobile — pose le pointeur au centre de la cible de l'infobulle mobile.
                // Entrées : aucune. Sortie : aucune. Erreurs : TypeError sans cible. Dépendances : infobulleMobile.
                function survolerMobile(): void {
                    const c = infobulleMobile.cible
                    clavier.mouseMove(c, c.width / 2, c.height / 2, -1, Qt.NoButton, Qt.NoModifier)
                }

                // infobulleJetable — crée une Infobulle sur le bouton « bulle » et garde ses deux gestionnaires.
                // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : modeleInfobulle, fenêtre d'essai.
                function infobulleJetable(): void {
                    fenetre.jetable = modeleInfobulle.createObject(fenetre)
                    fenetre.gardeSurvol = fenetre.jetable.survol
                    fenetre.gardeAppui = fenetre.jetable.appui
                }

                // detruireInfobulle — détruit l'Infobulle jetable, sans toucher au bouton « bulle ».
                // Entrées : aucune. Sortie : aucune. Erreurs : aucune ; sans Infobulle, rien. Dépendances : fenêtre.
                function detruireInfobulle(): void {
                    fenetre.jetable?.destroy()
                }

                // jetable — journalise la présence de l'Infobulle jetable, puis celle de ses deux gestionnaires.
                // Entrées : aucune. Sortie : aucune ; « essai : jetable <bool> <bool> <bool> ». Erreurs : aucune.
                // Dépendances : fenêtre, journal.
                function jetable(): void {
                    essai.journal("jetable", [fenetre.jetable !== null, fenetre.gardeSurvol !== null,
                                              fenetre.gardeAppui !== null].join(" "))
                }

                // mobile — journalise l'état de l'infobulle mobile : cible présente, gestionnaires posés sur elle,
                // délai armé, délai écoulé, survol. Entrées : aucune. Sortie : aucune ; « essai : mobile <bool> × 5 ».
                // Erreurs : aucune. Dépendances : infobulleMobile, journal.
                function mobile(): void {
                    const i = infobulleMobile, c = i.cible
                    const poses = c !== null && i.survol?.parent === c && i.appui?.parent === c
                    essai.journal("mobile", [c !== null, poses, i.armee, i.due, i.survolee].join(" "))
                }

                // quitterBulle — retire le pointeur du bouton « bulle » en le posant sur la recherche.
                // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : rechercheEssai, clavier.
                function quitterBulle(): void {
                    clavier.mouseMove(rechercheEssai, rechercheEssai.width / 2, rechercheEssai.height / 2, -1,
                                      Qt.NoButton, Qt.NoModifier)
                }

                // appuyerBulle — clique au centre du bouton « bulle », comme la souris.
                // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : boutonBulle, clavier.
                function appuyerBulle(): void {
                    clavier.mouseClick(boutonBulle, boutonBulle.width / 2, boutonBulle.height / 2, Qt.LeftButton,
                                       Qt.NoModifier, -1)
                }

                // boutonDanger — fait du bouton A ou B un bouton destructeur, ou un bouton ordinaire.
                // Entrées : nom, "A" ou "B" ; valeur, nouvelle valeur de danger. Sortie : aucune.
                // Erreurs : TypeError pour un nom inconnu. Dépendances : boutonA, boutonB.
                function boutonDanger(nom: string, valeur: bool): void {
                    ({ A: boutonA, B: boutonB })[nom].danger = valeur
                }

                // boutonCouleurs — journalise la couleur peinte du fond du bouton A ou B, celle de son texte, le fond
                // visé par son Etat, puis la couleur peinte de son filet (le contour du jour). Entrée : nom, "A" ou
                // "B". Sortie : aucune ; « essai : boutonCouleurs <#fond> <#texte> <#fond d'état> <#filet> ».
                // Erreurs : TypeError pour un nom inconnu. Dépendances : boutonA, boutonB (le texte, second enfant de
                // la rangée centrée de son contenu), journal.
                function boutonCouleurs(nom: string): void {
                    const b = ({ A: boutonA, B: boutonB })[nom]
                    essai.journal("boutonCouleurs", [b.background.color, b.contentItem.children[0].children[1].color,
                                                     b.etat.couleurs?.fill, b.background.border.color].join(" "))
                }

                // appuyer — enfonce ou relâche le bouton de la souris au centre du bouton A ou B, ou de la case de
                // la zone Z. Entrées : nom, "A", "B" ou "Z" ; appui, vrai pour enfoncer, faux pour relâcher.
                // Sortie : aucune. Erreurs : TypeError pour un nom inconnu. Dépendances : boutonA, boutonB, caseZone,
                // clavier (TestEvent).
                function appuyer(nom: string, appui: bool): void {
                    const b = ({ A: boutonA, B: boutonB, Z: caseZone })[nom]
                    if (appui) clavier.mousePress(b, b.width / 2, b.height / 2, Qt.LeftButton, Qt.NoModifier, -1)
                    else clavier.mouseRelease(b, b.width / 2, b.height / 2, Qt.LeftButton, Qt.NoModifier, -1)
                }

                // curseurBoutons — journalise la sélection de l'Etat des boutons A et B, puis le porteur du curseur
                // de leur vue. Entrées : aucune. Sortie : aucune ; « essai : curseurBoutons <sélection A> <sélection
                // B> <A|B|aucun> ». Erreurs : aucune. Dépendances : boutonA, boutonB, vueCurseur, journal.
                function curseurBoutons(): void {
                    const p = vueCurseur.dnVue.porteur
                    essai.journal("curseurBoutons", [boutonA.etat.selection, boutonB.etat.selection,
                        p === boutonA ? "A" : p === boutonB ? "B" : "aucun"].join(" "))
                }

                // survol — pose le pointeur au centre du bouton A ou B, ou d'une rangée de la liste du menu, ou l'en
                // retire en le posant sur la recherche. Entrée : nom, "A", "B", "C" (la rangée seule), "D" (la rangée
                // libre), "E" (le bouton d'action de C), "R" (la rangée de réglage), "Z" (la zone du curseur), "V" (la
                // valeur), "T" (l'onglet « tokens »), "rr0", "rr1", "rr2" (le groupe de rangées), un rang de rangée du
                // menu ("0", "1", "2") ou "aucun". Sortie : aucune. Erreurs : TypeError pour un nom inconnu.
                // Dépendances : boutonA, boutonB, rangeeSeule, rangeeLibre, boutonE, reglageEssai, zoneEssai,
                // valeurEssai, tokens, rr0, repeteurR, listeMenu, rechercheEssai, clavier (TestEvent).
                function survol(nom: string): void {
                    const c = ({ A: boutonA, B: boutonB, C: rangeeSeule, D: rangeeLibre, E: boutonE, R: reglageEssai,
                                 Z: zoneEssai, V: valeurEssai, T: tokens, rr0: rr0, rr1: repeteurR.itemAt(0),
                                 rr2: repeteurR.itemAt(1), aucun: rechercheEssai })[nom]
                        ?? listeMenu.itemAtIndex(Number(nom))
                    clavier.mouseMove(c, c.width / 2, c.height / 2, -1, Qt.NoButton, Qt.NoModifier)
                }

                // curseurVisible — montre ou cache le bouton A ou B, leur vue entière (un ancêtre du porteur) ou la
                // liste du menu, comme une vue qui se ferme ou s'ouvre. Entrées : nom, "A", "B", "vue" ou "menu" ;
                // visible, vrai pour le montrer. Sortie : aucune. Erreurs : TypeError pour un nom inconnu.
                // Dépendances : boutonA, boutonB, vueCurseur, listeMenu.
                function curseurVisible(nom: string, visible: bool): void {
                    ({ A: boutonA, B: boutonB, vue: vueCurseur, menu: listeMenu })[nom].visible = visible
                }

                // rangeeSeule — journalise la couleur visée par le ressort de fond de la rangée C (dans la vue A/B) ou
                // D (hors de toute vue), hors de toute liste, et vrai si elle porte le curseur. Entrée : nom, "C" ou
                // "D". Sortie : aucune ; « essai : rangeeSeule <#fond> <bool> ». Erreurs : TypeError pour un nom
                // inconnu. Dépendances : rangeeSeule, rangeeLibre (Etat, ressort de fond premier enfant), journal.
                function rangeeSeule(nom: string): void {
                    const r = ({ C: rangeeSeule, D: rangeeLibre })[nom]
                    essai.journal("rangeeSeule", r.etat.children[0].target + " " + r.etat.sousCurseur)
                }

                // curseurAutreVue — donne aux boutons A et B un autre arbitre du curseur, encore vide, comme un
                // contrôle qui change de vue. Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances :
                // vueCurseur.
                function curseurAutreVue(): void {
                    vueCurseur.dnVue = vueCurseur.autreVue
                }

                // curseurInactif — pose ou retire le modificateur inactive sur la vue des boutons A et B.
                // Entrée : valeur, nouveau dnInactive. Sortie : aucune. Erreurs : aucune. Dépendances : vueCurseur.
                function curseurInactif(valeur: bool): void {
                    vueCurseur.dnInactive = valeur
                }

                // curseurSelectionne — fait du bouton A un élément sélectionné, en posant la sélection de son Etat.
                // Entrée : valeur, nouvelle sélection. Sortie : aucune. Erreurs : aucune. Dépendances : boutonA.
                function curseurSelectionne(valeur: bool): void {
                    boutonA.etat.selectionne = valeur
                }

                // focus — journalise l'élément qui a le focus actif, l'onglet courant et la sélection des onglets.
                // Entrées : aucune. Sortie : aucune ; « essai : focus … », « aucun » si rien n'a le focus.
                // Erreurs : aucune. Dépendances : colonne, barre, journal.
                function focus(): void {
                    const elus = [...colonne.children, tokens, composants, depliableEssai.entete]
                        .filter(e => e.activeFocus && e.objectName)
                    const elu = elus[elus.length - 1]
                    essai.journal("focus", [elu?.objectName ?? "aucun", barre.currentIndex, tokens.etat.selection,
                                            composants.etat.selection, elu?.visualFocus ?? false].join(" "))
                }

                // groupe — journalise l'état des groupes d'essai : l'élément focalisé parmi « apres », les membres des
                // groupes, « champ » (« aucun » sinon), sa marque de clavier (visualFocus), le membre courant et le nombre
                // de membres du groupe vertical, du groupe horizontal, le nombre de membres du groupe vide, le porteur du
                // curseur de leur vue, puis les activations de V1, V2, V3, H1, H2 et H3.
                // Entrées : aucune. Sortie : aucune ; « essai : groupe <focus> <visuel> <courantV> <nV> <courantH> <nH>
                // <nVide> <porteur> <activations>… ». Erreurs : aucune.
                // Dépendances : les groupes et leurs membres, boutonApres, champ, vueGroupes, journal.
                function groupe(): void {
                    const nom = o => o?.objectName ?? "aucun"
                    const tous = [boutonApres, gv1, gv2, gs2, gv3, gh1, gh2, gh3, gvide1, gvide2, gvide3, champ]
                    const elu = tous.find(e => e.activeFocus)
                    essai.journal("groupe", [nom(elu), elu?.visualFocus ?? false, nom(groupeV.membreCourant), groupeV.nombre,
                        nom(groupeH.membreCourant), groupeH.nombre, groupeVide.nombre, nom(vueGroupes.dnVue.porteur),
                        ...[gv1, gv2, gv3, gh1, gh2, gh3].map(m => m.activations)].join(" "))
                }

                // groupeCacher — montre ou cache un membre d'un groupe d'essai, ou tous ceux du groupe vide.
                // Entrées : nom, « gv1 », « gv2 », « gv3 » ou « vide » ; visible, vrai pour montrer. Sortie : aucune.
                // Erreurs : TypeError pour un nom inconnu. Dépendances : gv1, gv2, gv3, gvide1, gvide2, gvide3.
                function groupeCacher(nom: string, visible: bool): void {
                    const cibles = ({ gv1: [gv1], gv2: [gv2], gv3: [gv3], vide: [gvide1, gvide2, gvide3] })[nom]
                    cibles.forEach(c => c.visible = visible)
                }

                // groupeGlisser — déplace un membre du groupe vertical de dy pixels vers le bas, sans changer ses
                // enfants ni ceux du groupe. Entrées : nom, « gv1 », « gv2 » ou « gv3 » ; dy. Sortie : aucune.
                // Erreurs : TypeError pour un nom inconnu. Dépendances : gv1, gv2, gv3.
                function groupeGlisser(nom: string, dy: real): void {
                    ({ gv1: gv1, gv2: gv2, gv3: gv3 })[nom].glissement = dy
                }

                // dynamique — journalise l'état du groupe dynamique : son membre focalisé (« aucun » sinon), son membre
                // courant et son nombre de membres.
                // Entrées : aucune. Sortie : aucune ; « essai : dynamique <focus> <courant> <n> ». Erreurs : aucune.
                // Dépendances : groupeD, repeteurD, journal.
                function dynamique(): void {
                    const membres = Array.from({ length: repeteurD.count }, (_, i) => repeteurD.itemAt(i))
                    essai.journal("dynamique", [membres.find(m => m?.activeFocus)?.objectName ?? "aucun",
                        groupeD.membreCourant?.objectName ?? "aucun", groupeD.nombre].join(" "))
                }

                // dynamiqueRemplir — remplace les membres du groupe dynamique par ceux nommés.
                // Entrée : noms, séparés par des virgules ; une chaîne vide vide le groupe. Sortie : aucune.
                // Erreurs : aucune. Dépendances : modeleD.
                function dynamiqueRemplir(noms: string): void {
                    modeleD.clear()
                    noms.split(",").filter(n => n).forEach(n => modeleD.append({ nom: n }))
                }

                // dynamiqueDeplacer — déplace un membre du groupe dynamique dans son modèle : la colonne le replace,
                // sans changement d'enfants. Entrées : de, vers, rangs dans le modèle. Sortie : aucune.
                // Erreurs : avertissement de ListModel pour un rang hors limites. Dépendances : modeleD.
                function dynamiqueDeplacer(de: int, vers: int): void {
                    modeleD.move(de, vers, 1)
                }

                // dynamiqueRetirer — retire un membre du modèle du groupe dynamique, ce qui détruit son délégué.
                // Entrée : rang dans le modèle. Sortie : aucune. Erreurs : avertissement de ListModel hors limites.
                // Dépendances : modeleD.
                function dynamiqueRetirer(rang: int): void {
                    modeleD.remove(rang)
                }

                // dynamiqueEntrer — donne le focus du clavier au membre courant du groupe dynamique.
                // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : groupeD.
                function dynamiqueEntrer(): void {
                    groupeD.entrer()
                }

                // groupeClic — pose le pointeur sur un membre d'un groupe d'essai et le clique.
                // Entrée : nom, « gv1 », « gv2 » ou « gv3 ». Sortie : aucune. Erreurs : TypeError pour un nom inconnu.
                // Dépendances : gv1, gv2, gv3, clavier (TestEvent).
                function groupeClic(nom: string): void {
                    const c = ({ gv1: gv1, gv2: gv2, gv3: gv3 })[nom]
                    clavier.mouseMove(c, c.width / 2, c.height / 2, -1, Qt.NoButton, Qt.NoModifier)
                    clavier.mouseClick(c, c.width / 2, c.height / 2, Qt.LeftButton, Qt.NoModifier, -1)
                }

                // rangees — journalise l'état du groupe de rangées d'essai : l'élément focalisé (« aucun » sinon), sa
                // marque de clavier (visualFocus), le membre courant, le nombre de membres, le porteur du curseur de leur
                // vue, les activations de R0, R1 et R2, puis les clics du bouton « Oublier ».
                // Entrées : aucune. Sortie : aucune ; « essai : rangees <focus> <visuel> <courant> <n> <porteur>
                // <a0> <a1> <a2> <clics> ». Erreurs : aucune. Dépendances : rr0, oublier, repeteurR, groupeR, vueRangees,
                // journal.
                function rangees(): void {
                    const nom = o => o?.objectName ?? "aucun"
                    const rr = [rr0, repeteurR.itemAt(0), repeteurR.itemAt(1)]
                    const elu = [...rr, oublier, boutonApres, champ].find(e => e?.activeFocus)
                    essai.journal("rangees", [nom(elu), elu?.visualFocus ?? false, nom(groupeR.membreCourant), groupeR.nombre,
                        nom(vueRangees.dnVue.porteur), ...rr.map(r => r?.activations ?? -1), oublier.clics].join(" "))
                }

                // rangeesCacher — montre ou cache la rangée de rang donné issue du Repeater (1 ou 2).
                // Entrées : rang, 1, 2 ou -1 pour tout montrer. Sortie : aucune. Erreurs : aucune.
                // Dépendances : vueRangees.
                function rangeesCacher(rang: int): void {
                    vueRangees.rangeesCachee = rang
                }

                // rangeesClic — pose le pointeur sur une rangée du groupe d'essai et la clique.
                // Entrée : nom, « rr0 », « rr1 » ou « rr2 ». Sortie : aucune. Erreurs : TypeError pour un nom inconnu.
                // Dépendances : rr0, repeteurR, clavier (TestEvent).
                function rangeesClic(nom: string): void {
                    const c = ({ rr0: rr0, rr1: repeteurR.itemAt(0), rr2: repeteurR.itemAt(1) })[nom]
                    clavier.mouseMove(c, 20, c.height / 2, -1, Qt.NoButton, Qt.NoModifier)
                    clavier.mouseClick(c, 20, c.height / 2, Qt.LeftButton, Qt.NoModifier, -1)
                }

                // onglets — journalise la géométrie de la barre d'onglets : fond et rayon de la piste, hauteur,
                // retrait des segments, largeur de chaque segment, plus grande largeur implicite, hauteur et rayon
                // du premier segment (« tokens », non coché), puis le fond de ce segment au repos.
                // Entrées : aucune. Sortie : aucune ; « essai : onglets … ». Erreurs : aucune.
                // Dépendances : barre, tokens, composants, journal.
                function onglets(): void {
                    const b = barre.background
                    essai.journal("onglets", [b.color, b.radius, barre.height, barre.leftPadding, tokens.width,
                        composants.width, Math.max(tokens.implicitWidth, composants.implicitWidth), tokens.height,
                        tokens.background.radius, tokens.background.color].join(" "))
                }

                // survolerOnglet — pose le pointeur au centre de l'onglet « tokens », non coché.
                // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : tokens, clavier (TestEvent).
                function survolerOnglet(): void {
                    clavier.mouseMove(tokens, tokens.width / 2, tokens.height / 2, -1, Qt.NoButton, Qt.NoModifier)
                }

                // ongletSurvole — journalise l'interaction de l'onglet « tokens », la couleur de son fond peint et
                // celle de son ressort d'état. Entrées : aucune. Sortie : aucune ; « essai : ongletSurvole
                // <interaction> <#aarrggbb du fond peint> <#aarrggbb du fond d'état> ». Erreurs : aucune. Dépendances :
                // tokens, journal.
                function ongletSurvole(): void {
                    essai.journal("ongletSurvole", tokens.etat.interaction + " " + tokens.background.color + " " + tokens.etat.fond)
                }

                // ongletActif — active ou désactive l'onglet coché « composants ».
                // Entrée : valeur, nouvel état enabled. Sortie : aucune. Erreurs : aucune. Dépendances : composants.
                function ongletActif(valeur: bool): void {
                    composants.enabled = valeur
                }

                // jauge — journalise la valeur de la jauge, arrondie au centième, et son focus clavier (visualFocus).
                // Entrées : aucune. Sortie : aucune ; « essai : jauge <valeur> <bool> ».
                // Erreurs : aucune. Dépendances : jaugeEssai, journal.
                function jauge(): void {
                    essai.journal("jauge", Math.round(jaugeEssai.value * 100) / 100 + " " + jaugeEssai.visualFocus)
                }

                // survoler — pose le pointeur au centre de la rangée de rang donné du menu, puis du témoin.
                // Entrée : rang, rang de la rangée. Sortie : aucune. Erreurs : aucune ; un rang absent ne survole
                // rien. Dépendances : listeMenu, listeTemoin, clavier (TestEvent).
                function survoler(rang: int): void {
                    for (const l of [listeMenu, listeTemoin]) {
                        const r = l.itemAtIndex(rang)
                        if (r) clavier.mouseMove(r, r.width / 2, r.height / 2, -1, Qt.NoButton, Qt.NoModifier)
                    }
                }

                // menu — journalise la rangée courante du menu, puis celle du témoin.
                // Entrées : aucune. Sortie : aucune ; « essai : menu <index> <index> ». Erreurs : aucune.
                // Dépendances : listeMenu, listeTemoin, journal.
                function menu(): void {
                    essai.journal("menu", listeMenu.currentIndex + " " + listeTemoin.currentIndex)
                }

                // contours — donne le focus au menu, puis au témoin, chacun avec focusClavier vrai, et journalise
                // chaque fois le nombre de rangées dont le fond montre un contour de focus : un rectangle visible
                // bordé de la couleur de focus (focus.color ou focus.colorMuted). Entrées : aucune. Sortie : aucune ;
                // « essai : contours <menu> <témoin> ». Erreurs : aucune. Dépendances : listeMenu, listeTemoin,
                // Theme (focus), journal.
                function contours(): void {
                    const focus = [Theme.focus.color, Theme.focus.colorMuted]
                    const bordes = e => (e.visible && e.border?.width > 0 && focus.some(c => Qt.colorEqual(c, e.border.color)) ? 1 : 0)
                        + [...e.children].reduce((n, f) => n + bordes(f), 0)
                    const vus = [listeMenu, listeTemoin].map(l => {
                        l.forceActiveFocus()
                        l.focusClavier = true
                        return [0, 1, 2].filter(i => bordes(l.itemAtIndex(i).background) > 0).length
                    })
                    essai.journal("contours", vus.join(" "))
                }

                // plaqueListe — journalise la rangée courante de la liste du menu, la teinte visée par la
                // rangée peinte (« aucune » si aucune ne l'est), le rang de cette rangée (-1 si aucune), le rang du porteur du curseur de la
                // liste (« aucun » s'il n'est pas une de ses rangées) et le rang de la dernière rangée activée (-1
                // avant toute activation). Entrées : aucune. Sortie : aucune ; « essai : plaqueListe <courante>
                // <#teinte> <rang> <porteur> <activée> ». Erreurs : aucune.
                // Dépendances : listeMenu (itemAtIndex, dnVue, curseurDedans), journal.
                function plaqueListe(): void {
                    const l = listeMenu, p = l.dnVue.porteur
                    const peintes = [0, 1, 2].filter(i => l.itemAtIndex(i)?.etat.fondCible.a > 0)
                    essai.journal("plaqueListe", [l.currentIndex,
                        peintes.length ? l.itemAtIndex(peintes[0]).etat.fondCible : "aucune",
                        peintes.length ? peintes.join(",") : -1,
                        l.curseurDedans ? p.index : "aucun", l.activee].join(" "))
                }

                // curseur — journalise l'état du curseur de texte du champ.
                // Entrées : aucune. Sortie : aucune ; « essai : curseur … ». Erreurs : aucune ; avant la première
                // prise de focus, le délégué n'existe pas et compte invisible. Dépendances : champ, journal.
                function curseur(): void {
                    const delegue = champ.children.find(e => e.objectName === "curseur")
                    essai.journal("curseur", [champ.cursorVisible, delegue?.visible ?? false,
                                              Qt.styleHints.cursorFlashTime].join(" "))
                }
            }
        }
    }
}
