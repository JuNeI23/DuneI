//@ pragma IconTheme DuneI
//@ pragma Env QSG_DISTANCEFIELD_ANTIALIASING=gray
import QtQuick
import Quickshell
import Quickshell.Io
import QtTest
import "Composants"
import "Theme"
import "Parametres"
import "Luminosite"
import "Ecrans"
import "Apparence"
import "Vague"

// Coque d'essai de la coquille de l'application Paramètres.
// Rôle : instancie FenetreParametres sur des pages factices : les pages du registre, qui liraient le réseau de la
// machine, y sont remplacées au démarrage par les pages Provisoire* du dossier pages et leurs réglages factices (le
// registre d'origine reste lisible par l'IPC registre). Seules les pages Écran (L2-29) et Apparence (L2-52) restent les vraies : EtatLuminosite y
// est pointé vers un faux sysfs (<dossier>/backlight, <dossier>/leds) et un faux busctl (<dossier>/busctl), où
// <dossier> vaut DUNEI_TOKENS_DIR, que le test remplit avant d'ouvrir la page ; EtatEcrans (L2-102) l'est de même vers
// de faux hyprctl, systemd-run, systemctl et busctl, et un fichier d'état <dossier>/etat/ecrans.lua ; EtatApparence et
// EtatVague, vers de faux dunei-theme, dunei-mouvement et qs du même dossier. La fenêtre s'ouvre et se ferme par l'IPC réelle
// (cible « parametres ») ; la cible « essai » lit son état et y joue les gestes de l'utilisateur (saisie, molette,
// touches, par un TestEvent de QtTest). tests/test_parametres.py (CoquilleTest) la pilote sous la plateforme
// offscreen ; lancée dans la session, elle sert aussi à la mesure d'ouverture et aux captures.
// Entrées : DUNEI_TOKENS_DIR, lu par Theme ; QT_QPA_PLATFORM=offscreen, posé par le test.
// Sortie : « essai : prêt » au démarrage ; voir chaque fonction de l'IpcHandler.
// Erreurs : celles de Theme et des liaisons, dans le journal. Dépendances : quickshell ≥ 0.3 (IpcHandler), QtTest,
// FenetreParametres, EtatLuminosite, EtatEcrans, par les liens Theme, Composants, Parametres, Luminosite et Ecrans posés sous cette racine (de même Apparence et Vague),
// et Reseau (Groupe et Ligne de la page Écran), avec Barre, Deconnexion et Applications, que le module Reseau importe.
ShellRoot {
    id: essai

    // Mesure d'ouverture : instant (ms) de la demande, délai jusqu'à la deuxième image (-1 avant), pire intervalle
    // entre images (ms) et nombre d'images comptées, sur les soixante premières.
    property double t0: 0
    property int premiere: -1
    property real pire: 0
    property int images: 0

    // Registre tel qu'il est déclaré, relevé avant le remplacement des pages.
    property var registre: []

    Component.onCompleted: {
        const dossier = Quickshell.env("DUNEI_TOKENS_DIR")
        EtatLuminosite.racineEcran = dossier + "/backlight"
        EtatLuminosite.racineLeds = dossier + "/leds"
        EtatLuminosite.ecrivain = [dossier + "/busctl"]
        EtatEcrans.hyprctl = [dossier + "/hyprctl"]
        EtatEcrans.systemdRun = [dossier + "/systemd-run"]
        EtatEcrans.systemctl = [dossier + "/systemctl"]
        EtatEcrans.lecteurCapot = [dossier + "/busctl"]
        EtatEcrans.fichier = dossier + "/etat/ecrans.lua"
        EtatEcrans.relire()
        EtatVague.commande = [dossier + "/dunei-theme"]
        EtatApparence.commandeTheme = [dossier + "/dunei-theme"]
        EtatApparence.commandeFond = [dossier + "/dunei-fond"]
        EtatApparence.commandeMouvement = [dossier + "/dunei-mouvement"]
        EtatApparence.ipc = [dossier + "/qs"]
        registre = Registre.pages
        const factices = {
            wifi: [{ page: "wifi", chemin: ["wifi", "masque"], libelle: "Réseau masqué", motsCles: ["caché", "SSID"], exige: "" },
                   { page: "wifi", chemin: ["wifi", "enregistres"], libelle: "Réseaux enregistrés", motsCles: ["profils", "connus"], exige: "" }],
            filaire: [{ page: "filaire", chemin: ["filaire", "mac"], libelle: "Adresse MAC", motsCles: ["matérielle", "ethernet"], exige: "" }],
            vpn: [{ page: "vpn", chemin: ["vpn", "demarrage"], libelle: "Connexion au démarrage", motsCles: ["automatique"], exige: "" }] }
        Registre.pages = Registre.pages.map(p => ["ecran", "apparence"].includes(p.id) ? p : Object.assign({}, p, {
            composant: Qt.resolvedUrl("pages/Provisoire" + p.id[0].toUpperCase() + p.id.slice(1) + ".qml"), index: factices[p.id] ?? p.index }))
        console.info("essai : prêt")
    }

    FenetreParametres { id: fenetre }

    FrameAnimation {
        running: !!fenetre.fenetre?.visible && essai.t0 > 0 && essai.images < 60
        onTriggered: {
            essai.images++
            if (essai.images === 2) essai.premiere = Date.now() - essai.t0
            if (essai.images > 2) essai.pire = Math.max(essai.pire, frameTime * 1000)
        }
    }

    // frapper — frappe une touche dans la fenêtre, comme le clavier. Entrée : cle, un Qt.Key_*. Sortie : aucune.
    // Erreurs : fenêtre fermée, TypeError au journal. Dépendances : QtTest (TestEvent).
    function frapper(cle) {
        const e = Qt.createQmlObject("import QtTest; TestEvent {}", fenetre.barre)
        e.keyClick(cle, Qt.NoModifier, -1)
        e.destroy()
    }

    // marque — état de la marque d'une Liste. Entrée : l, la Liste. Sortie : { courant, dedans, teinte (visée par le fond
    // de la rangée courante), marquees (rangs des rangées peintes) }.
    // Erreurs : aucune. Dépendances : Liste (currentIndex, curseurDedans), Rangee (etat).
    function marque(l) {
        return { courant: l.currentIndex, dedans: l.curseurDedans, teinte: String(l.currentItem?.etat.fondCible ?? ""),
                 marquees: Array.from({ length: l.count }, (_, i) => i).filter(i => l.itemAtIndex(i)?.etat.fondCible.a > 0) }
    }

    // marques — segments d'un contrôle segmenté qui se montrent cochés, que currentIndex seul ne dit pas.
    // Entrée : o, les Onglets. Sortie : liste de textes. Erreurs : aucune. Dépendances : Onglet (checked).
    function marques(o) { return Array.from(o.contentChildren).filter(c => c.checked).map(c => c.text) }

    // ombres — compte les OmbreControle sous un élément, lui compris. Entrée : o, l'élément. Sortie : le compte.
    // Erreurs : aucune. Dépendances : aucune.
    function ombres(o) {
        return (String(o).startsWith("OmbreControle") ? 1 : 0)
            + Array.from(o.children ?? []).reduce((n, e) => n + essai.ombres(e), 0)
    }

    // Sous-page courte, qui tient dans la vue : éprouve une page sans barre de défilement après une page qui dépassait.
    property Component courte: Component { Item { property var conteneur: null; implicitHeight: 40; function atteindre(chemin) {} } }

    // barre — état de la barre de défilement d'un ConteneurPage. Entrée : c, le conteneur. Sortie : { saisie, zone ;
    // droite et haut, bord droit et haut de la barre, vueDroite et vueHaut, ceux de la vue, dans le repère du
    // conteneur ; hauteur de la barre ; retrait (Theme.defilement.retrait) ; pouce { y, h } ; active, utile ; souris,
    // vrai quand la zone de saisie est active ; apparition, cible du fondu }. Erreurs : aucune.
    // Dépendances : ConteneurPage (barre, defilement), BarreDefilement (pouce, souris, apparition), Theme.
    function barre(c) {
        const b = c.barre, v = c.defilement
        return { saisie: b.saisie, zone: b.zone, droite: b.mapToItem(c, b.width, 0).x, haut: b.mapToItem(c, 0, 0).y,
            vueDroite: v.mapToItem(c, v.width, 0).x, vueHaut: v.mapToItem(c, 0, 0).y, hauteur: b.height,
            retrait: Theme.defilement?.retrait ?? 0, pouce: { y: b.pouce.y, h: b.pouce.height }, active: b.active,
            utile: b.utile, souris: b.souris.enabled, apparition: b.apparition.cible }
    }

    IpcHandler {
        target: "essai"

        // etat — état de la coquille. Entrées : aucune. Sortie : JSON { ouverte, page, chemin (EtatParametres) ;
        // fenetre (construite) ; titre ; entrees (libellés des pages), groupes (titres de groupe), ys (ordonnées
        // des entrées), gras (libellé de l'entrée en graisse moyenne), entreesVisibles ;
        // champ (texte de la recherche) ; resultats [{ libelle, origine }] ; chargees (pages construites) ;
        // defilement { y, cible, max, anime } ; niveau, retour, glisse (pile de sous-pages) ; barre (barre de
        // défilement du conteneur, voir essai.barre) ; temoin (témoin de défilement de la liste des pages : { saisie,
        // souris (zone du pointeur active), utile, active }, null sans témoin) ; pages (liste des pages : { y, position
        // depuis son origine ; course ; hauteur de la vue ; courant, ordonnée de l'entrée courante depuis l'origine, -1
        // sans entrée courante ; hauteurCourant }) ; evidence (objectName
        // de l'élément mis en évidence, vide sinon) ; curseur { pages, resultats : { courant (currentIndex),
        // dedans (curseurDedans), teinte (visée par la rangée courante), marquees (rangs peints) } ; neutre, le fond controlRaised ; ombres,
        // nombre d'OmbreControle dans la barre } }. Erreurs : aucune ; fenêtre fermée, seuls les quatre premiers
        // champs sont renseignés. Dépendances : fenetre, EtatParametres, Registre, Theme (stateColors).
        function etat(): string {
            const e = { ouverte: EtatParametres.ouverte, page: EtatParametres.page, chemin: EtatParametres.chemin, fenetre: !!fenetre.fenetre }
            if (!e.fenetre) return JSON.stringify(e)
            const b = fenetre.barre, c = fenetre.conteneur
            const rangees = Registre.pages.map((p, i) => b.liste.itemAtIndex(i))
            return JSON.stringify(Object.assign(e, {
                titre: fenetre.fenetre.title,
                entrees: Registre.pages.map(p => p.libelle),
                groupes: Array.from(b.liste.contentItem.children).filter(o => o.section !== undefined && o.visible).map(o => o.section),
                ys: rangees.map(r => r?.y ?? -1),
                gras: Registre.pages.filter((p, i) => rangees[i]?.gras).map(p => p.libelle).join(","),
                entreesVisibles: b.liste.visible,
                champ: b.champ.text,
                resultats: b.cherche ? b.trouves.map(r => ({ libelle: r.libelle, origine: Registre.page(r.page).libelle })) : [],
                chargees: c.chargees,
                defilement: { y: c.defilement.contentY, cible: c.molette.cible, max: c.molette.course, anime: c.molette.anime },
                niveau: c.niveau, retour: c.niveau ? "‹ " + c.retour : "", glisse: c.glisse, barre: essai.barre(c),
                temoin: b.temoin ? { saisie: b.temoin.saisie, souris: b.temoin.souris.enabled, utile: b.temoin.utile,
                    active: b.temoin.active } : null,
                pages: { y: b.liste.contentY - b.liste.originY, course: Math.max(0, b.liste.contentHeight - b.liste.height),
                    hauteur: b.liste.height, courant: b.liste.currentItem ? b.liste.currentItem.y - b.liste.originY : -1,
                    hauteurCourant: b.liste.currentItem?.height ?? 0 },
                evidence: c.enEvidence?.objectName ?? "",
                curseur: { pages: essai.marque(b.liste), resultats: essai.marque(b.resultats),
                    neutre: String(Theme.stateColors("controlRaised", "none", "rest").fill), ombres: essai.ombres(b) }
            }))
        }

        // survoler — pose le pointeur sur une rangée de la liste visible de la barre (pages, ou résultats pendant une
        // recherche), ou hors des listes, au bas de la barre, pour un rang négatif. Entrée : rang. Sortie : aucune.
        // Erreurs : rang absent, TypeError au journal. Dépendances : QtTest (TestEvent), fenetre.barre.
        function survoler(rang: int): void {
            const b = fenetre.barre, r = rang < 0 ? null : (b.cherche ? b.resultats : b.liste).itemAtIndex(rang)
            const e = Qt.createQmlObject("import QtTest; TestEvent {}", b)
            r ? e.mouseMove(r, r.width / 2, r.height / 2, -1, Qt.NoButton, Qt.NoModifier)
              : e.mouseMove(b, b.width / 2, b.height - 2, -1, Qt.NoButton, Qt.NoModifier)
            e.destroy()
        }

        // survolerPage — pose le pointeur au centre de la page, hors de la barre latérale. Entrées : aucune.
        // Sortie : aucune. Erreurs : fenêtre fermée, TypeError au journal. Dépendances : QtTest (TestEvent), fenetre.
        function survolerPage(): void {
            const c = fenetre.conteneur
            const e = Qt.createQmlObject("import QtTest; TestEvent {}", c)
            e.mouseMove(c, c.width / 2, c.height / 2, -1, Qt.NoButton, Qt.NoModifier)
            e.destroy()
        }

        // saisir — écrit un terme dans le champ de recherche, qui prend le focus. Entrée : texte. Sortie : aucune.
        // Erreurs : fenêtre fermée, TypeError au journal. Dépendances : fenetre.barre.
        function saisir(texte: string): void {
            fenetre.barre.champ.forceActiveFocus()
            fenetre.barre.champ.text = texte
        }

        // activer — clique le résultat de rang donné. Entrée : rang. Sortie : aucune. Erreurs : rang absent, rien.
        // Dépendances : fenetre.barre.
        function activer(rang: int): void { fenetre.barre.resultats.itemAtIndex(rang)?.clicked() }

        // touche — frappe une touche nommée dans la fenêtre. Entrée : nom, « haut », « bas », « gauche », « droite »,
        // « entree » ou « echap ».
        // Sortie : aucune. Erreurs : nom inconnu, rien. Dépendances : frapper.
        function touche(nom: string): void {
            const cle = { haut: Qt.Key_Up, bas: Qt.Key_Down, gauche: Qt.Key_Left, droite: Qt.Key_Right, entree: Qt.Key_Return, echap: Qt.Key_Escape }[nom]
            if (cle) essai.frapper(cle)
        }

        // molette — joue un événement de molette sur la page. Entrées : angle, rotation en huitièmes de degré (120
        // pour un cran), envoyée comme un vrai événement de souris au centre de la page ; pixels, déplacement d'un
        // pavé tactile, passé à Molette.cran car QtTest ne sait pas le forger. Sortie : aucune.
        // Erreurs : fenêtre fermée, TypeError au journal. Dépendances : QtTest (TestEvent), fenetre.conteneur.
        function molette(angle: int, pixels: int): void {
            const c = fenetre.conteneur
            if (pixels !== 0) return c.molette.cran(0, pixels)
            const e = Qt.createQmlObject("import QtTest; TestEvent {}", c)
            e.mouseWheel(c, c.width / 2, c.height / 2, Qt.NoButton, Qt.NoModifier, 0, angle, -1)
            e.destroy()
        }

        // moletteBarre — joue un cran de molette, comme un vrai événement de souris, au centre de la liste visible de
        // la barre latérale (pages, ou résultats pendant une recherche). Entrée : angle, rotation en huitièmes de degré
        // (120 pour un cran, positif vers le haut). Sortie : aucune. Erreurs : fenêtre fermée, TypeError au journal.
        // Dépendances : QtTest (TestEvent), fenetre.barre.
        function moletteBarre(angle: int): void {
            const b = fenetre.barre, l = b.cherche ? b.resultats : b.liste
            const e = Qt.createQmlObject("import QtTest; TestEvent {}", l)
            e.mouseWheel(l, l.width / 2, l.height / 2, Qt.NoButton, Qt.NoModifier, 0, angle, -1)
            e.destroy()
        }

        // glisserBarre — tire la pilule de la barre de défilement d'un geste réel de souris : pression en son milieu,
        // déplacement de dy pixels, relâchement. Entrées : dy ; elan, vrai pour lancer d'abord l'animation de la
        // molette vers le bas de la page (Molette.aller(course)), comme un cran encore en cours. Sortie : JSON
        // { animait, vrai si l'animation tournait à la pression ; avant, contentY à la pression ; apres, contentY
        // après le relâchement ; anime ; barre, l'état de la barre à la pression (voir essai.barre) }.
        // Erreurs : fenêtre fermée, TypeError au journal. Dépendances : QtTest (TestEvent), fenetre.conteneur, barre.
        function glisserBarre(dy: real, elan: bool): string {
            const c = fenetre.conteneur, b = c.barre
            if (elan) c.molette.aller(c.molette.course)
            const r = { animait: c.molette.anime, avant: c.defilement.contentY, barre: essai.barre(c) }
            const x = b.width / 2, y = b.pouce.y + b.pouce.height / 2
            const e = Qt.createQmlObject("import QtTest; TestEvent {}", b)
            e.mousePress(b, x, y, Qt.LeftButton, Qt.NoModifier, -1)
            e.mouseMove(b, x, y + dy, -1, Qt.LeftButton, Qt.NoModifier)
            e.mouseRelease(b, x, y + dy, Qt.LeftButton, Qt.NoModifier, -1)
            e.destroy()
            return JSON.stringify(Object.assign(r, { apres: c.defilement.contentY, anime: c.molette.anime }))
        }

        // pousserCourte — ouvre la sous-page courte, qui tient dans la vue, au-dessus de la page montrée.
        // Entrées : aucune. Sortie : aucune. Erreurs : fenêtre fermée, TypeError au journal.
        // Dépendances : courte, ConteneurPage.pousser.
        function pousserCourte(): void { fenetre.conteneur.pousser(essai.courte) }

        // allonger — ajoute au registre des pages factices du groupe « Essai », pour que la liste des pages dépasse la
        // barre latérale. Entrée : n, nombre de pages. Sortie : aucune. Erreurs : aucune. Dépendances : Registre.
        function allonger(n: int): void {
            const page = i => ({ id: "essai" + i, groupe: "Essai", libelle: "Essai " + i, glyphe: "video-display",
                teinte: 0, composant: Qt.resolvedUrl("pages/ProvisoireWifi.qml"), index: [] })
            Registre.pages = Registre.pages.concat(Array.from({ length: n }, (_, i) => page(i)))
        }

        // atteindre — ouvre une page sur un de ses réglages, comme un résultat de recherche. Entrées : page ;
        // cheminJson, un objet JSON {"chemin": [...]} (un tableau nu serait déformé par la ligne de commande).
        // Sortie : aucune. Erreurs : JSON invalide, SyntaxError au journal. Dépendances : EtatParametres.
        function atteindre(page: string, cheminJson: string): void { EtatParametres.ouvrir(page, JSON.parse(cheminJson).chemin) }

        // registre — pages du registre telles qu'elles sont déclarées, avant le remplacement des pages.
        // Entrées : aucune. Sortie : JSON [{ id, groupe, libelle, glyphe, teinte, composant (URL en texte), index }].
        // Erreurs : aucune.
        function registre(): string {
            return JSON.stringify(essai.registre.map(p => ({ id: p.id, groupe: p.groupe, libelle: p.libelle, glyphe: p.glyphe,
                                                             teinte: p.teinte, composant: String(p.composant), index: p.index })))
        }

        // ecran — état de la page Écran ouverte (la page au sommet du conteneur). Entrées : aucune. Sortie : JSON
        // { jauge, vrai si la jauge est visible ; iconeCliquable ; valeur, celle de la jauge ; clavier, vrai si la
        // section Clavier est visible ; libelles, ceux des onglets ; coche, le rang de l'onglet coché ; marques, les
        // onglets qui se montrent cochés ; progressionClavier et
        // hauteurClavier, la progression et la hauteur de l'Apparition de la carte Clavier }. Erreurs : page Écran
        // absente, TypeError au journal. Dépendances : fenetre.conteneur (courante), PageEcran.
        function ecran(): string {
            const p = fenetre.conteneur.courante
            return JSON.stringify({ jauge: p.jauge.visible, iconeCliquable: p.jauge.iconeCliquable, valeur: p.jauge.value,
                clavier: p.carteClavier.visible, libelles: Array.from(p.onglets.contentChildren, o => o.text),
                coche: p.onglets.currentIndex, marques: essai.marques(p.onglets), progressionClavier: p.apparitionClavier.progression,
                hauteurClavier: p.apparitionClavier.height })
        }

        // ecrans — état des sections des écrans de la page Écran (L2-102). Entrées : aucune. Sortie : JSON { noms,
        // sorties lues ; capot, vrai capot fermé ; phrase ; titre de la section de l'écran choisi ; disposition,
        // visible ; reglable, vrai si ses réglages sont actifs ; allume { visible, coche, actif, bulle } ; resolutions,
        // frequences, echelles et rotations, les choix offerts, et resolution, frequence, echelle et rotation, le rang
        // choisi ; marques, les segments marqués de l'échelle et de la rotation ; dialogue { ouvert, presence, titre, texte, part (de l'anneau), voile et fenetre, leurs tailles } }.
        // Erreurs : page Écran absente, TypeError au journal. Dépendances : EtatEcrans, PageEcran.
        function ecrans(): string {
            const p = fenetre.conteneur.courante, r = p.reglages, d = p.dialogue
            const textes = o => Array.from(o.contentChildren, c => c.text)
            return JSON.stringify({ noms: EtatEcrans.ecrans.map(e => e.nom), capot: EtatEcrans.capotFerme,
                phrase: p.phrase, titre: r.titre, disposition: p.disposition.visible, reglable: r.reglable,
                allume: { visible: r.rangeeAllume.visible, coche: r.allume.checked, actif: r.allume.enabled, bulle: r.bulle.texte },
                resolutions: r.resolution.model, resolution: r.resolution.currentIndex,
                frequences: r.frequence.model, frequence: r.frequence.currentIndex,
                echelles: textes(r.echelle), echelle: r.echelle.currentIndex,
                rotations: textes(r.rotation), rotation: r.rotation.currentIndex,
                marques: [essai.marques(r.echelle), essai.marques(r.rotation)],
                dialogue: { ouvert: d.ouvert, presence: d.presence, titre: d.titre, texte: d.texte, part: p.anneau.part,
                    voile: [d.voile.width, d.voile.height], fenetre: [fenetre.fenetre.width, fenetre.fenetre.height] } })
        }

        // apparence — état de la page Apparence (L2-52). Entrées : aucune. Sortie : JSON { phrase ; choisies, si la
        // vignette Jour puis la vignette Nuit est choisie ; familleNuit, celle de la vignette Nuit ; curseurs, si chacune est
        // sous le curseur ; nuit et mouvement, l'état montré par les deux interrupteurs ; nom et taille (« » si cachée)
        // du fond }. Erreurs : page Apparence absente, TypeError au journal. Dépendances : PageApparence.
        function apparence(): string {
            const p = fenetre.conteneur.courante, v = [p.vignetteJour, p.vignetteNuit]
            return JSON.stringify({ phrase: p.phrase, choisies: v.map(x => x.choisie), familleNuit: p.vignetteNuit.famille,
                curseurs: v.map(x => x.sousCurseur), nuit: p.interrupteurNuit.checked, mouvement: p.interrupteurMouvement.checked,
                nom: p.nomFond.text, taille: p.tailleFond.visible ? p.tailleFond.text : "" })
        }

        // couleursFond — état des couleurs du fond d'écran sur la page Apparence (L4-11). Entrées : aucune. Sortie : JSON
        // { accent et gris, chacun { valeur ; choisies, les rangs des pastilles à l'anneau (0 l'origine, 1 à 10 les teintes, 11 le
        // chevron) ; origine, si sa pastille est montrée ; ouvert ; rang, anneau (la case où il est) et vise de la grille (null repliée) ; couleurs, celles
        // de l'origine et du chevron ; curseurs, les rangs sous le curseur ; grille, si elle porte le curseur ; hauteur } ;
        // intensite et barre, le segment coché ; replie, la part dépliée du bloc des gris }.
        // Erreurs : page Apparence absente, TypeError au journal. Dépendances : PageApparence, Nuancier.
        function couleursFond(): string {
            const p = fenetre.conteneur.courante, rangs = (l, f) => l.map((x, i) => f(x) ? i : -1).filter(i => i >= 0)
            const lire = n => ({ valeur: n.valeur, choisies: rangs(n.pastilles(), x => x.choisie), origine: n.pastilles()[0].visible,
                ouvert: n.ouvert, rang: n.grille?.rang ?? null, anneau: n.grille?.anneau ?? null, vise: n.grille?.vise ?? null, grille: n.grille?.sousCurseur ?? false,
                couleurs: [String(n.pastilles()[0].couleur), String(n.pastilles()[11].couleur)],
                curseurs: rangs(n.pastilles(), x => x.sousCurseur), hauteur: n.height })
            return JSON.stringify({ accent: lire(p.nuancierAccent), gris: lire(p.nuancierGris),
                intensite: p.segmentsIntensite.currentIndex, barre: p.segmentsBarre.currentIndex, replie: p.blocGris.progression })
        }

        // pastille — clique une pastille d'un nuancier. Entrées : nuancier, « nuancierAccent » ou « nuancierGris » ; rang,
        // celui de couleursFond. Sortie : aucune. Erreurs : rang inconnu, TypeError au journal. Dépendances : Nuancier.
        function pastille(nuancier: string, rang: int): void { fenetre.conteneur.courante[nuancier].pastilles()[rang].click() }

        // balayageRangee — clique à la souris tous les 3 px en largeur et 4 px en hauteur, de la première des dix pastilles au
        // chevron exclu, sur toute la hauteur de la rangée d'accent. Entrées : aucune. Sortie : « <clics entendus>/<clics> ».
        // Erreurs : aucune. Dépendances : TestEvent, Nuancier.
        function balayageRangee(): string {
            const n = fenetre.conteneur.courante.nuancierAccent, p = n.pastilles(), x0 = p[1].mapToItem(n, 0, 0).x
            const x1 = p[10].mapToItem(n, p[10].width, 0).x, e = Qt.createQmlObject("import QtTest; TestEvent {}", n)
            let entendus = 0, clics = 0
            const compter = () => entendus++
            n.choisi.connect(compter)
            for (let x = x0 + 1; x < x1; x += 3) for (let y = 2; y < n.height; y += 4) {
                e.mouseClick(n, x, y, Qt.LeftButton, Qt.NoModifier, -1)
                clics++
            }
            n.choisi.disconnect(compter)
            e.destroy()
            return entendus + "/" + clics
        }

        // caseTeinte — clique une case d'une grille dépliée, à la souris. Entrées : nuancier, comme pastille ; rang, celui de
        // la teinte. Sortie : aucune. Erreurs : grille repliée, TypeError au journal. Dépendances : TestEvent, GrilleTeintes.
        function caseTeinte(nuancier: string, rang: int): void {
            const g = fenetre.conteneur.courante[nuancier].grille, pas = g.cote + g.ecart
            const e = Qt.createQmlObject("import QtTest; TestEvent {}", g)
            e.mouseClick(g, rang % g.colonnes * pas + g.cote / 2, Math.floor(rang / g.colonnes) * pas + g.cote / 2, Qt.LeftButton, Qt.NoModifier, -1)
            e.destroy()
        }

        // segmentBarre — clique un segment du texte de la barre. Entrée : rang. Sortie : aucune. Erreurs : rang inconnu,
        // TypeError au journal. Dépendances : PageApparence.
        function segmentBarre(rang: int): void { fenetre.conteneur.courante.segmentsBarre.contentChildren[rang].click() }

        // segmentIntensite — clique un segment de l'intensité. Entrée : rang. Sortie : aucune. Erreurs : rang inconnu,
        // TypeError au journal. Dépendances : PageApparence.
        function segmentIntensite(rang: int): void { fenetre.conteneur.courante.segmentsIntensite.contentChildren[rang].click() }

        // entrerNuancier — donne le focus du clavier à la rangée ou à la grille d'un nuancier. Entrées : nuancier, comme
        // pastille ; grille, vrai pour la grille. Sortie : aucune. Erreurs : grille repliée, TypeError au journal.
        // Dépendances : Nuancier.
        function entrerNuancier(nuancier: string, grille: bool): void {
            const n = fenetre.conteneur.courante[nuancier]
            ;(grille ? n.grille : n.pastilles()[1]).forceActiveFocus(Qt.TabFocusReason)
        }

        // presser — clique un contrôle de la page Apparence, comme à la souris. Entrée : nom, la sortie de PageApparence
        // qui le désigne. Sortie : aucune. Erreurs : nom inconnu, TypeError au journal. Dépendances : PageApparence.
        function presser(nom: string): void { fenetre.conteneur.courante[nom].click() }

        // entrerThemes — donne le focus du clavier à la vignette Jour. Entrées : aucune. Sortie : aucune.
        // Erreurs : aucune. Dépendances : PageApparence.
        function entrerThemes(): void { fenetre.conteneur.courante.vignetteJour.forceActiveFocus(Qt.TabFocusReason) }

        // choisirEcran — choisit un écran sur le plan. Entrée : nom, la sortie. Sortie : aucune. Erreurs : page Écran
        // absente, TypeError au journal. Dépendances : PageEcran (plan).
        function choisirEcran(nom: string): void { fenetre.conteneur.courante.plan.choisir(nom) }

        // reglerEcran — joue un geste sur un réglage de l'écran choisi. Entrées : controle, « resolution » ou
        // « frequence » (choix au menu), « echelle » ou « rotation » (clic d'un segment), « flecheRotation » (flèche
        // droite depuis le segment coché) ou « allume » (bascule) ; rang, celui du choix. Sortie : aucune.
        // Erreurs : contrôle inconnu, TypeError au journal. Dépendances : PageEcran (reglages), TestEvent.
        function reglerEcran(controle: string, rang: int): void {
            const r = fenetre.conteneur.courante.reglages
            if (controle === "allume") { r.allume.toggle(); r.allume.toggled() }
            else if (controle === "flecheRotation") {
                r.rotation.currentItem.forceActiveFocus(Qt.TabFocusReason)
                essai.frapper(Qt.Key_Right)
            } else if (controle === "echelle" || controle === "rotation") r[controle].contentChildren[rang].click()
            else r[controle].choisir(rang)
        }

        // marqueJauge — place le survol ou le focus du clavier sur la jauge de luminosité, puis lit les marques.
        // Entrée : mode, « survol » (pointeur au centre de la jauge), « clavier » (focus par Tab, pointeur ailleurs) ou
        // « rien » (pointeur et focus retirés). Sortie : JSON { zone, vrai si la zone porte le curseur ; plaque,
        // l'opacité de la plaque de la zone ; marquee, vrai si la jauge se marque elle-même ; survol, le survol de la
        // jauge ; icone et neutre, la couleur de l'icône de la jauge et celle de son texte d'état ; accent,
        // accentStandalone ; marquePropre }.
        // Erreurs : page Écran absente, TypeError au journal. Dépendances : TestEvent, PageEcran (jauge, zoneJauge).
        function marqueJauge(mode: string): string {
            const p = fenetre.conteneur.courante, j = p.jauge
            const e = Qt.createQmlObject("import QtTest; TestEvent {}", p)
            if (mode === "survol") e.mouseMove(j, j.width / 2, j.height / 2, -1, Qt.NoButton, Qt.NoModifier)
            else e.mouseMove(p, 1, 1, -1, Qt.NoButton, Qt.NoModifier)
            e.destroy()
            if (mode === "clavier") j.forceActiveFocus(Qt.TabFocusReason)
            else if (mode === "rien") j.focus = false
            return JSON.stringify({ zone: p.zoneJauge.etat.sousCurseur, plaque: p.zoneJauge.plaque.color.a,
                marquee: j.marquee, survol: j.hovered, icone: String(j.fondIcone.value),
                neutre: String(j.etat.texteCible), accent: String(Theme.color.accentStandalone), marquePropre: j.marquePropre })
        }

        // reperer — relance le repérage du matériel de la page Écran, comme un branchement à chaud. Entrées : aucune.
        // Sortie : aucune. Erreurs : aucune. Dépendances : EtatLuminosite.reperer.
        function reperer(): void { EtatLuminosite.reperer() }

        // presents — conditions vraies déclarées aux Paramètres. Entrées : aucune. Sortie : JSON, tableau de noms.
        // Erreurs : aucune. Dépendances : EtatParametres.presents.
        function presents(): string { return JSON.stringify(EtatParametres.presents) }

        // cocherClavier — clique un onglet du rétroéclairage du clavier. Entrée : rang.
        // Sortie : aucune. Erreurs : page Écran absente, TypeError au journal. Dépendances : PageEcran (onglets).
        function cocherClavier(rang: int): void { fenetre.conteneur.courante.onglets.itemAt(rang).click() }

        // rien — ne fait rien : sert à mesurer le coût d'un appel IPC à vide. Entrées : aucune. Sortie : aucune.
        function rien(): void {}
        // deployer — tient lieu des cadres de popovers : pose le nombre de cadres déployés ou en repli
        // (Overlays.deployes). Entrée : n. Sortie : aucune.
        function deployer(n: int): void { Overlays.deployes = n }

        // armer — remet la mesure d'ouverture à zéro et note l'instant de la demande. Entrées : aucune.
        // Sortie : aucune. Erreurs : aucune. Dépendances : Date.
        function armer(): void { essai.t0 = Date.now(); essai.premiere = -1; essai.pire = 0; essai.images = 0 }

        // ouvrirMesure — arme la mesure puis ouvre l'application, dans le même appel. Entrée : page. Sortie : aucune.
        // Erreurs : aucune. Dépendances : armer, EtatParametres.
        function ouvrirMesure(page: string): void { armer(); EtatParametres.ouvrir(page, []) }

        // mesure — rend la mesure d'ouverture. Entrées : aucune. Sortie : JSON { premiere (ms jusqu'à la deuxième
        // image, -1 avant), pire (ms, pire intervalle entre images), images }. Erreurs : aucune.
        function mesure(): string { return JSON.stringify({ premiere: essai.premiere, pire: essai.pire, images: essai.images }) }
    }
}
