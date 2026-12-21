import QtQuick
import "../Theme"
import "../Composants"
import "emojis.js" as Logique
import "../Galerie/galerie.js" as Galerie

// Emojis — module de presqu'île (D98) du sélecteur d'émojis (L2-72, variante D de la maquette emojis-v2 : bande
// compacte, à la hauteur de la galerie).
// Rôle : en haut, le champ de recherche (Recherche, curseur de texte à l'accent), le libellé de l'émoji sous le curseur
// (son nom en texte primaire, puis ses mots-clés en texte secondaire ; à défaut, le nom de la catégorie, « Aucun
// émoji » ou « Catalogue d'émojis absent » en texte secondaire) et les glyphes des catégories, « Récents » compris
// (texte primaire pour celle du curseur, tertiaire pour les autres, accent pour celui sous le pointeur, couleurs au
// ressort des états ; un clic vide la recherche et saute à la catégorie). En bas, une seule rangée qui défile à
// l'horizontale : les récents puis tout le catalogue (emojis.js bande), ou les résultats de la saisie (rechercher). La
// rangée est une fenêtre glissante d'emplacements réutilisés, assez pour couvrir la partie visible plus deux :
// l'élément e est porté par l'emplacement e modulo leur nombre tant qu'il est visible, placé à e × pas − la position
// du ressort de défilement (« navigate », nature « deplacement »), sans Repeater sur tout le catalogue ni ListView qui
// reprendrait la main sur la position (leçon de L2-60). L'émoji sous le curseur grandit à emojis.agrandi au ressort
// « state », sans plaque (D199). Un seul curseur (D197) : les flèches, Tab, la molette et le survol réel du pointeur
// (un mouvement de la souris, jamais le glissement de la bande sous un pointeur immobile) pilotent le même index, le
// dernier geste l'emporte ; les flèches et la molette (un pas par cran, où que soit le
// pointeur sur le module) font défiler la bande juste assez pour garder un emplacement de marge, un saut
// (Tab, glyphe) met la cible au bord gauche, le pointeur ne la fait pas défiler. Le clavier est pris dès l'ouverture :
// les touches vont au champ, dont le gestionnaire passe d'abord chacune à touche(). Chaque touche, survol, clic et
// coup de molette relance le délai d'abandon (emojis.delai). Valider (Entrée, clic) émet choisi(c), efface le contenu
// en fondu (« reveal »), puis la largeur et la hauteur implicites se resserrent sur « c Copié ✓ », qui apparaît en
// fondu au centre ; emojis.tenue millisecondes après, fini(c). Dès la validation, plus rien n'agit. Échap ou le délai
// émettent fini("") aussitôt. Chacun des deux signaux n'est émis qu'une fois. En mouvement réduit, le défilement et
// l'agrandi se posent aussitôt, seuls les fondus restent.
// Entrées : ecran, écran de la presqu'île (contrat D98, inutilisé ici) ; Catalogue (émojis, catégories, poids lus une
//           fois à la création).
// Sorties : implicitWidth, emojis.largeur, puis la ligne « Copié » plus deux marges après la validation ;
//           implicitHeight, galerie.hauteur + 2 × presquile.marge (la hauteur de la galerie : la réserve de la surface
//           ne change pas), puis presquile.hauteur après la validation ; saisie, le texte du champ ; elements et debuts,
//           la bande ({c, n, m, g, r} et {cle, index}) ; index, le curseur (−1 sans élément) ; categorie, la clé de la
//           catégorie du curseur (« » pendant une recherche) ; libelle, le texte du libellé ; copie, le caractère
//           validé (« » avant) ; fenetreActive, vrai quand la fenêtre a le clavier du compositeur ; signal choisi(c),
//           à la validation ; signal fini(c), après la tenue, ou "" pour un abandon.
// Erreurs : aucune ; un catalogue absent laisse la bande vide et le dit dans le libellé ; une saisie sans résultat
//           aussi, et Entrée n'y copie rien. Avant le chargement des jetons, le module est de taille nulle.
// Dépendances : Theme (emojis, galerie, tokens.presquile, density, icons, space, color, Ressort, ColorSpring),
//               Composants (Recherche, Texte, Icone), Catalogue, emojis.js, galerie.js (cran, CRAN). La police des
//               émojis est celle des jetons (type.emoji, Theme.typo.emoji).
FocusScope {
    id: module

    required property var ecran
    readonly property string saisie: champ.text
    readonly property var elements: _vide ? [] : _cherche ? Logique.rechercher(Catalogue.emojis, saisie, _poids)
                                                          : _base.elements
    readonly property var debuts: _cherche ? [] : _base.debuts
    property int index: -1
    readonly property string categorie: _cherche ? "" : Logique.categorieA(debuts, index)
    readonly property string libelle: Catalogue.absent ? "Catalogue d'émojis absent"
        : _sous ? _sous.n + (_sous.m.length ? " · " + _sous.m.join(", ") : "")
        : _cherche ? "Aucun émoji" : (_onglet(categorie)?.nom ?? "")
    readonly property string copie: _copie
    // Vrai quand la fenêtre qui porte le module a le clavier du compositeur (lu par l'IPC « emojis », etat).
    readonly property bool fenetreActive: Window.active

    signal choisi(string emoji)
    signal fini(string emoji)

    readonly property var jetons: Theme.emojis
    readonly property var gabarit: Theme.tokens?.presquile
    readonly property real marge: gabarit?.marge ?? 0
    readonly property real pas: jetons?.pas ?? 0
    readonly property real largeurBande: (jetons?.largeur ?? 0) - 2 * marge

    property var _poids: ({})
    readonly property bool _cherche: saisie.trim() !== ""
    readonly property bool _vide: !Catalogue.pret
    readonly property var _base: Logique.bande(Catalogue.emojis, Catalogue.categories,
                                               Logique.recents(Catalogue.emojis, _poids, jetons?.recents ?? 0))
    readonly property var _sous: index >= 0 && index < elements.length ? elements[index] : null
    // Glyphes des catégories : ceux des débuts de la bande sans saisie, « Récents » compris s'il y en a.
    readonly property var onglets: _base.debuts.map(d => Object.assign({ index: d.index }, _onglet(d.cle)))
    property real _defil: 0
    property bool _ferme: false
    property string _copie: ""
    property bool _replie: false
    property bool _tenu: false
    // Dernière position du pointeur dans la fenêtre, par écouteur (voir bouger).
    property var _souris: ({})
    // Défilement de molette et de pavé tactile pas encore converti en pas (voir defiler).
    property real _resteAngle: 0
    property real _restePixel: 0

    implicitWidth: _replie ? ligneCopie.implicitWidth + 2 * marge : jetons?.largeur ?? 0
    implicitHeight: _replie ? gabarit?.hauteur ?? 0 : (Theme.galerie?.hauteur ?? 0) + 2 * marge
    clip: true
    focus: true

    // Lecture unique des poids : une copie notée pendant « Copié » ne réordonne pas la bande qui s'efface.
    Component.onCompleted: {
        _poids = Catalogue.poids()
        index = elements.length ? 0 : -1
    }

    // Bande remplacée (saisie, catalogue lu) : le curseur part sur le premier élément, la bande au début, sans glisser.
    onElementsChanged: {
        index = elements.length ? 0 : -1
        _defil = 0
        defil.poser()
    }

    // _onglet — description d'une catégorie de la bande. Entrée : cle, clé du catalogue ou « recents ».
    // Sortie : {cle, nom, icone}, ou undefined pour une clé inconnue. Erreurs : aucune. Dépendances : Catalogue.
    function _onglet(cle) {
        return cle === "recents" ? { cle: cle, nom: "Récents", icone: "dunei-emojis-recents" }
                                 : Catalogue.categories.find(k => k.cle === cle)
    }

    // relancer — repart le délai d'abandon de zéro. Entrées : aucune. Sortie : aucune. Erreurs : aucune.
    // Dépendances : delai.
    function relancer() { if (delai.running) delai.restart() }

    // placer — pose le curseur et la position visée de la bande. Entrées : i, indice ; mode, « fleche » (défilement
    // minimal), « saut » (cible au bord gauche) ou « souris » (aucun défilement). Sortie : aucune.
    // Erreurs : sans effet une fois le module validé ou abandonné. Dépendances : Logique.defilement.
    function placer(i, mode) {
        if (_ferme) return
        index = i
        if (mode !== "souris") _defil = Logique.defilement(_defil, i, pas, largeurBande, elements.length, mode === "saut")
    }

    // aller — déplace le curseur d'un pas signé, sans bouclage. Entrée : pas. Sortie : aucune. Erreurs : aucune.
    // Dépendances : Logique.deplacer, placer.
    function aller(n) { placer(Logique.deplacer(index, n, elements.length), "fleche") }

    // sauter — saute à la catégorie suivante (sens 1) ou au début de la catégorie courante, puis à la précédente
    // (sens −1). Entrée : sens. Sortie : aucune. Erreurs : sans effet pendant une recherche, ou sans catégorie visée
    // (Maj + Tab au début de la bande, Tab dans la dernière) : ni le curseur ni la bande ne bougent.
    // Dépendances : Logique.sauter, placer.
    function sauter(sens) { const j = Logique.sauter(debuts, index, sens); if (j !== index) placer(j, "saut") }

    // ouvrirCategorie — répond au clic sur un glyphe : vide la recherche et saute au début de la catégorie.
    // Entrée : i, indice du début de la catégorie dans la bande sans saisie. Sortie : aucune. Erreurs : sans effet une
    // fois le module fini. Dépendances : champ, placer.
    function ouvrirCategorie(i) {
        if (_ferme) return
        relancer()
        champ.clear()
        placer(i, "saut")
    }

    // valider — choisit l'émoji d'indice i : émet choisi, puis efface le contenu, que suivent le repli sur « Copié »,
    // la tenue et fini. Entrée : i. Sortie : aucune. Erreurs : sans effet si i est hors de la bande ou si le module est
    // déjà fini. Dépendances : choisi, efface (par sa cible), replier.
    function valider(i) {
        if (_ferme || i < 0 || i >= elements.length) return
        _ferme = true
        _copie = elements[i].c
        choisi(_copie)
        Qt.callLater(replier)
    }

    // replier — resserre le module sur « Copié » une fois le contenu effacé. Entrées : aucune ; appelée après la
    // validation et à chaque arrêt du ressort d'effacement. Sortie : _replie. Erreurs : sans effet avant la validation
    // ou pendant l'effacement. Dépendances : efface, tenir.
    function replier() {
        if (_copie === "" || efface.moving || efface.value !== 0) return
        _replie = true
        Qt.callLater(tenir)
    }

    // tenir — lance la tenue une fois « Copié » apparu ; fini part à son échéance. Entrées : aucune. Sortie : aucune.
    // Erreurs : sans effet avant le repli, pendant l'apparition ou une fois la tenue lancée. Dépendances : montre, tenue.
    function tenir() {
        if (!_replie || montre.moving || montre.value !== 1 || _tenu) return
        _tenu = true
        tenue.start()
    }

    // abandonner — referme sans rien copier : émet fini(""). Entrées : aucune. Sortie : aucune.
    // Erreurs : sans effet si le module est déjà fini. Dépendances : fini.
    function abandonner() {
        if (_ferme) return
        _ferme = true
        fini("")
    }

    // touche — traite une touche avant le champ ; toutes relancent le délai, et après la validation toutes sont
    // absorbées sans effet. Entrées : cle, code Qt.Key_* ; modificateurs, Qt.KeyboardModifiers. Sortie : vrai si la
    // touche est traitée (le champ ne la reçoit pas). Erreurs : aucune. Dépendances : aller, sauter, valider, abandonner.
    function touche(cle, modificateurs) {
        relancer()
        if (_ferme) return true
        switch (cle) {
        case Qt.Key_Left: aller(-1); return true
        case Qt.Key_Right: aller(1); return true
        case Qt.Key_Tab: sauter(modificateurs & Qt.ShiftModifier ? -1 : 1); return true
        case Qt.Key_Backtab: sauter(-1); return true
        case Qt.Key_Return: case Qt.Key_Enter: valider(index); return true
        case Qt.Key_Escape: abandonner(); return true
        }
        return false
    }

    // bouger — reconnaît un mouvement réel du pointeur, comparé dans le repère de la fenêtre, qui ne bouge pas : un
    // événement de survol sans déplacement (la bande qui glisse, la presqu'île qui s'étire, ou l'image redessinée par
    // le clignotement du curseur de texte, sous un pointeur immobile) n'en est pas un, ni le premier, qui ne fait que
    // situer le pointeur (le sélecteur qui s'ouvre sous lui). Un mouvement relance le délai.
    // Entrées : p, position dans la fenêtre ; qui, nom de l'écouteur (le module, la bande), chacun gardant sa
    // dernière position, l'ordre de remise d'un même survol aux deux n'étant pas garanti. Sortie : vrai pour un
    // mouvement réel. Erreurs : aucune. Dépendances : relancer.
    function bouger(p, qui) {
        const avant = _souris[qui]
        if (avant && avant.x === p.x && avant.y === p.y) return false
        _souris[qui] = { x: p.x, y: p.y }
        if (avant) relancer()
        return !!avant
    }

    // survoler — suit un mouvement réel du pointeur sur la bande : le curseur passe à l'émoji pointé (le dernier geste
    // l'emporte). Entrées : x, y, position dans la zone de la bande. Sortie : aucune. Erreurs : aucune.
    // Dépendances : zone, bouger, pointe, placer.
    function survoler(x, y) {
        if (!bouger(zone.mapToItem(null, x, y), "bande")) return
        const i = pointe(x)
        if (i >= 0) placer(i, "souris")
    }

    // pointe — indice de l'élément sous une abscisse de la bande. Entrée : x. Sortie : l'indice, −1 hors des éléments.
    // Erreurs : aucune. Dépendances : defil.
    function pointe(x) {
        const i = Math.floor((x + defil.value) / pas)
        return pas > 0 && i >= 0 && i < elements.length ? i : -1
    }

    // defiler — convertit un défilement de molette ou de pavé tactile en pas du curseur, où que soit le pointeur sur le
    // module, le reste étant gardé pour l'événement suivant ; la bande suit le curseur comme aux flèches (un seul
    // curseur, D197). L'axe dominant compte, vers le bas ou vers la droite pour avancer.
    // Entrées : dx, dy, défilement de l'événement (angleDelta, ou pixelDelta si pixel) ; pixel, vrai pour le pavé
    // tactile, dont un emplacement (emojis.pas) vaut un pas. Sortie : aucune. Erreurs : sans effet une fois le module
    // fini. Dépendances : relancer, Galerie.cran et Galerie.CRAN (un cran de molette), aller.
    function defiler(dx, dy, pixel) {
        relancer()
        if (_ferme) return
        const delta = -(Math.abs(dx) > Math.abs(dy) ? dx : dy)
        const r = Galerie.cran(pixel ? _restePixel : _resteAngle, delta, pixel ? pas || 1 : Galerie.CRAN)
        if (pixel) _restePixel = r.reste
        else _resteAngle = r.reste
        if (r.pas !== 0) aller(r.pas)
    }

    // Délai d'abandon : lancé à la création, relancé par chaque geste, arrêté une fois le module fini.
    Timer {
        id: delai
        interval: module.jetons?.delai ?? 0
        running: !module._ferme && interval > 0
        onTriggered: module.abandonner()
    }
    // Tenue de « Copié » avant la fermeture.
    Timer {
        id: tenue
        interval: module.jetons?.tenue ?? 0
        onTriggered: module.fini(module._copie)
    }

    Ressort { id: defil; transition: "navigate"; nature: "deplacement"; cible: module._defil }
    Ressort {
        id: efface
        transition: "reveal"
        nature: "fondu"
        cible: module._copie === "" ? 1 : 0
        onMovingChanged: Qt.callLater(module.replier)
    }
    Ressort {
        id: montre
        transition: "reveal"
        nature: "fondu"
        cible: module._replie ? 1 : 0
        onMovingChanged: Qt.callLater(module.tenir)
    }

    // Contenu du sélecteur, à la largeur des jetons et centré : le module qui se resserre sur « Copié » le découpe.
    Item {
        id: corps
        x: (module.width - width) / 2
        width: module.jetons?.largeur ?? 0
        height: (Theme.galerie?.hauteur ?? 0) + 2 * module.marge
        y: (module.height - height) / 2
        opacity: efface.value
        visible: opacity > 0

        Recherche {
            id: champ
            x: module.marge
            y: module.marge
            focus: true
            readOnly: module._ferme
            placeholderText: "Rechercher un émoji"
            effaceSurEchap: false
            couleurCurseur: Theme.color?.accentStandalone ?? "transparent"
            onTextChanged: module.relancer()
            Keys.onPressed: event => { event.accepted = module.touche(event.key, event.modifiers) }
        }

        // Libellé : nom de l'émoji sous le curseur puis ses mots-clés, ou le texte de repli.
        Item {
            id: ligneLibelle
            x: champ.x + champ.width + (Theme.space?.scale[2] ?? 0)
            width: rangeeOnglets.x - x - (Theme.space?.scale[2] ?? 0)
            height: champ.height
            y: champ.y
            clip: true

            Texte {
                id: nom
                anchors.verticalCenter: parent.verticalCenter
                width: Math.min(implicitWidth, parent.width)
                elide: Text.ElideRight
                moyen: !!module._sous
                color: (module._sous ? Theme.color?.textPrimary : Theme.color?.textSecondary) ?? "transparent"
                text: module._sous ? module._sous.n : module.libelle
            }
            Texte {
                anchors.verticalCenter: parent.verticalCenter
                x: nom.width
                width: Math.max(0, parent.width - x)
                elide: Text.ElideRight
                color: Theme.color?.textSecondary ?? "transparent"
                text: module._sous?.m.length ? " · " + module._sous.m.join(", ") : ""
            }
        }

        // Glyphes des catégories, calés à droite.
        Row {
            id: rangeeOnglets
            x: corps.width - module.marge - width
            y: champ.y

            Repeater {
                model: module.onglets

                delegate: Item {
                    id: onglet
                    required property var modelData
                    width: Theme.density?.controlHeight ?? 0
                    height: width

                    Icone {
                        anchors.centerIn: parent
                        nom: onglet.modelData.icone
                        taille: Theme.icons?.sizes.dense ?? 0
                        couleur: encre.value
                    }
                    ColorSpring {
                        id: encre
                        target: (survol.hovered ? Theme.color?.accentStandalone
                                 : onglet.modelData.cle === module.categorie ? Theme.color?.textPrimary
                                 : Theme.color?.textTertiary) ?? "transparent"
                    }
                    HoverHandler { id: survol; enabled: !module._ferme }
                    MouseArea {
                        anchors.fill: parent
                        enabled: !module._ferme
                        onClicked: module.ouvrirCategorie(onglet.modelData.index)
                    }
                }
            }
        }

        // Bande : fenêtre découpée sur la partie visible, dont les emplacements réutilisés sont placés par le seul
        // ressort de défilement.
        Item {
            id: bande
            x: module.marge
            y: champ.y + champ.height + (module.gabarit?.ecart ?? 0)
            width: module.largeurBande
            height: corps.height - module.marge - y
            clip: true

            Repeater {
                id: emplacements
                // Assez d'emplacements pour couvrir la partie visible, plus un coupé de chaque côté.
                model: module.pas > 0 ? Math.ceil(module.largeurBande / module.pas) + 2 : 0

                delegate: Item {
                    id: emplacement
                    required property int index
                    readonly property int premier: Math.max(0, Math.floor(defil.value / module.pas))
                    // Élément porté : celui de la fenêtre [premier, premier + nombre) congru à cet emplacement.
                    readonly property int element: premier + ((index - premier) % emplacements.count
                                                              + emplacements.count) % emplacements.count
                    readonly property var donnee: module.elements[element] ?? null

                    x: element * module.pas - defil.value
                    width: module.pas
                    height: bande.height
                    visible: donnee !== null

                    // taille — échelle visée de l'émoji porté : emojis.agrandi sous le curseur, 1 sinon.
                    // Entrées : aucune (lit element et module.index). Sortie : réel. Erreurs : aucune.
                    // Dépendances : module (index, jetons).
                    function taille() { return element === module.index ? module.jetons?.agrandi ?? 1 : 1 }

                    // Emplacement réemployé par un autre élément (saut long) : l'échelle repart de celle du nouvel
                    // élément, sans hériter de l'agrandi de l'ancien. Le gestionnaire passe avant la liaison de la
                    // cible, d'où la valeur lue par taille() plutôt que poser().
                    onElementChanged: agrandi.reprendre(taille(), 0)

                    // Glyphe redessiné à chaque taille plutôt que mis à l'échelle : une police d'émojis en couleur
                    // est une image, que toute échelle autre que 1 rééchantillonne et rend floue, en agrandissant
                    // comme en réduisant. La taille entière avance par pas d'un pixel au fil du ressort.
                    Text {
                        anchors.centerIn: parent
                        text: emplacement.donnee?.c ?? ""
                        font.family: Theme.typo?.emoji ?? ""
                        font.pixelSize: Math.round((module.jetons?.taille ?? 1) * agrandi.value)
                    }
                    Ressort {
                        id: agrandi
                        transition: "state"
                        nature: "deplacement"
                        cible: emplacement.taille()
                    }
                }
            }

            // Survol, clic : une seule zone pour toute la bande, qui ne suit que les vrais mouvements du pointeur.
            MouseArea {
                id: zone
                anchors.fill: parent
                hoverEnabled: true
                enabled: !module._ferme
                onPositionChanged: mouse => module.survoler(mouse.x, mouse.y)
                onClicked: mouse => { module.relancer(); module.valider(module.pointe(mouse.x)) }
            }
        }
    }

    // « Copié » : l'émoji validé, le mot et une coche, centrés dans le module resserré.
    Row {
        id: ligneCopie
        anchors.centerIn: parent
        spacing: module.gabarit?.ecart ?? 0
        opacity: montre.value
        visible: opacity > 0

        Text {
            anchors.verticalCenter: parent.verticalCenter
            text: module._copie
            font.family: Theme.typo?.emoji ?? ""
            font.pixelSize: Theme.icons?.sizes.dense ?? 1
        }
        Texte {
            anchors.verticalCenter: parent.verticalCenter
            moyen: true
            text: "Copié"
        }
        Icone {
            anchors.verticalCenter: parent.verticalCenter
            nom: "object-select"
            taille: Theme.icons?.sizes.dense ?? 0
            couleur: Theme.color?.textSecondary ?? "transparent"
        }
    }

    // Molette et pavé tactile sur tout le module, sur les deux axes, comme dans la galerie : une MouseArea qui
    // n'accepte aucun bouton (les clics passent à la bande et aux glyphes). Tout mouvement réel du pointeur relance le
    // délai (bouger).
    MouseArea {
        anchors.fill: parent
        acceptedButtons: Qt.NoButton
        onWheel: event => {
            const pixel = event.pixelDelta.x !== 0 || event.pixelDelta.y !== 0
            const d = pixel ? event.pixelDelta : event.angleDelta
            module.defiler(d.x, d.y, pixel)
        }
    }
    HoverHandler { onPointChanged: module.bouger(point.scenePosition, "module") }
}
