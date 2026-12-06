import QtQuick
import Quickshell
import Quickshell.Hyprland
import "../Theme"
import "ancrage.js" as Ancrage
import "forme.js" as Forme

// Overlay — surface posée au-dessus de tout, construite à l'ouverture et détruite à la fermeture.
// Rôle : primitive des surfaces passagères de la coque (conception, § 7.7), en trois familles.
//   - attention (lanceur, sélecteurs, déconnexion, dialogue) : FenetreAttention, PanelWindow plein écran sur
//     l'écran du moniteur focalisé d'Hyprland, couche overlay, clavier exclusif, aucun espace réservé ; voile
//     material.shade sur tout l'écran ; une seule à la fois, par le singleton Overlays ; Échap ou un clic sur le
//     voile la ferment. Elle n'est compilée qu'à l'ouverture d'une attention, si bien que l'Overlay se charge
//     aussi sous la plateforme offscreen, qui n'a pas de PanelWindow.
//   - contextuel (menu, popover, liste déroulante) : PopupWindow ancrée sous l'élément ancre, à un écart de
//     space.scale[0] de son bord bas, ou sur le point de clic (sans écart) si point est fourni ;
//     horizontalement, la coque serre le cadre dans l'écran quand l'ancre est dans
//     un calque (ancrage.js), le compositeur retourne et glisse la fenêtre sinon ; verticalement, elle est
//     retournée puis glissée (sous une ancre, elle ne se retourne pas et glisse : la marge d'ombre de la fenêtre
//     n'a qu'une correction exacte par sens, voir fenetreContextuel) ; sans voile ; le clavier
//     est pris par HyprlandFocusGrab, dont la levée (clic à l'extérieur) ferme, comme Échap ; plusieurs
//     peuvent coexister.
//   - infobulle : la même PopupWindow, centrée sous l'ancre et serrée dans l'écran comme un contextuel, au même
//     écart de son bord, sans retournement vertical (elle glisse faute de place) ; sans voile ni
//     HyprlandFocusGrab : elle ne prend jamais le clavier et seule son ouvreuse, l'Infobulle, la ferme.
// Mouvement d'un contextuel non hébergé et d'une infobulle (L2-58, D352) : la fenêtre garde sa taille ; le cadre se
// déploie depuis son ancre, au ressort reveal (infobulle, menu au point de clic) ou overlay (sous une ancre), sans
// jamais estomper son verre (D111), et s'y replie à la fermeture ; la fenêtre n'est détruite qu'une fois le cadre
// replié. En mouvement réduit, le cadre entier s'efface en fondu court (D115). Voir fenetreContextuel.
// Le contenu est posé au centre d'une Surface surfaceRaised (e3), dont il hérite le rôle de fond, entourée d'un
// retrait ; sa taille est celle du contenu. Les formes suivent macOS (conception, § 7.10) : une attention a les coins radius.window et le retrait
// space.scale[2] (12), comme une feuille d'alerte ; un contextuel a les coins radius.panel et le retrait
// space.scale[0] (4), comme un menu, dont la pastille de sélection se tient ainsi près du bord ; une infobulle a
// les coins radius.small et le même retrait (conception, § 7.10). Sobriété (D80) : la fenêtre et le contenu ne
// sont construits qu'à l'ouverture et sont détruits à la fermeture, ceux d'un contextuel ou d'une infobulle une fois
// leur cadre replié (L2-58) ; ces derniers sont incubés par le LazyLoader entre deux images, alors que la fenêtre
// d'attention, créée par le porteur que le LazyLoader incube, se construit d'un bloc. Si elle ne peut l'être (fichier en erreur, plateforme sans dorsale
// de couches), l'échec est journalisé et l'Overlay se referme, pour que le registre Overlays ne retienne pas une
// attention sans fenêtre.
// Entrées : famille, "attention", "contextuel" ou "infobulle" ; ouvert, vrai pour ouvrir, faux pour fermer, qui
//           s'affecte et ne se lie pas : le registre Overlays, Échap, le clic sur le voile et la levée du focus
//           l'écrivent impérativement, ce qui romprait une liaison ; l'appelant se resynchronise sur ferme() ; ancre,
//           élément déclencheur d'un contextuel ou d'une infobulle, dans une fenêtre déjà affichée ; point, point de
//           clic dans le repère de l'ancre (Qt.point), null par défaut pour s'ancrer sous l'ancre entière ; contenu,
//           propriété par défaut : l'élément déclaré dans l'Overlay, instancié à chaque ouverture ; associees,
//           fenêtres ajoutées à la prise du clavier d'un contextuel (HyprlandFocusGrab), vide par défaut : un clic
//           dans l'une d'elles ne lève pas la prise, si bien que l'ouvreur, posé dans la barre, ferme lui-même le
//           contextuel au lieu de le voir fermé à l'appui puis rouvert au relâchement ; exclusif, faux par défaut :
//           vrai pour un popover de la barre, dont l'ouverture ferme le popover exclusif déjà ouvert (D108) ;
//           fermeAuDepart, faux par défaut : vrai pour un contextuel qui se ferme quand le pointeur l'a quitté, lui et
//           son ancre, depuis motion.delays.dismiss (D108, MinuterieDepart) ; retenu, faux par défaut : vrai suspend
//           cette fermeture, tant qu'une saisie ou une action est en cours ; heberge, faux par défaut : vrai pour un
//           contextuel dont une fenêtre tierce (celle des popovers de la barre) instancie contenu et tient le cadre :
//           l'Overlay garde ouvert, ferme(), l'exclusion, fermeAuDepart, retenu et survolCadre, mais ne crée ni
//           fenêtre ni prise du clavier, et se ferme si son ancre devient invisible ; la fenêtre tierce le ferme à sa
//           destruction.
// Sorties : ferme(), émis à chaque fermeture, quelle qu'en soit la cause ; margeEcran, écart que garde le cadre
//           d'un overlay ancré dans un calque (la barre) avec chaque bord de l'écran quand il y est serré,
//           space.scale[1] (8), à la demande de Nicolas (L2-11 : le popover réseau ne colle plus au bord droit) ;
//           sous une fenêtre flottante, le compositeur garde la fenêtre dans l'écran sans marge ; chargeur, le LazyLoader de la
//           fenêtre, exposé pour les essais et les relevés de mémoire ; fenetreAttention (un porteur de
//           FenetreAttention) et fenetreContextuel, les composants que le chargeur instancie, internes à la
//           primitive ; bulle, vrai pour la famille infobulle. La fenêtre d'une infobulle est fenetreContextuel ; elle
//           expose forme ({gauche, droite, hauteur}, le cadre dessiné) et transition, lus par les essais. vive, la
//           fenêtre surgissante construite et pas encore repliée, inscrite par elle seule, et vivant, vrai tant
//           qu'elle l'est ;
//           enSortie, vrai quand l'overlay est fermé mais que sa fenêtre replie encore son cadre : le chargeur et son
//           item ne reviennent à leur état fermé qu'à la fin de la sortie, et non à ouvert = false.
// Erreurs : aucune ; un contextuel sans ancre affichée ne se montre pas (règle de PopupWindow) ; avant le
//           chargement des tokens, voile et fond restent transparents et le retrait vaut 0.
// Dépendances : Quickshell (LazyLoader, PopupWindow, QsWindow, Edges, PopupAdjustment, Region pour le masque
//               des clics), Quickshell.Hyprland (Hyprland, HyprlandFocusGrab), ancrage.js (origine, gaucheCadre),
//               Theme (radius, space, motion, mouvementReduit, Ressort), forme.js (origine, rayon), Surface,
//               OmbreElevation, Overlays, MinuterieDepart, FenetreAttention (chargée par son adresse,
//               qui emploie le Cadre déclaré ici).
// Liste ouverte à la souris : Liste passe focusClavier à vrai dès qu'elle reçoit le focus, et donne alors le curseur
// à sa rangée courante ; l'ouvreur d'un Overlay ouvert à la souris pose focusClavier = false sur elle une fois le
// focus donné, pour le lui retirer ; l'Overlay ne le détecte pas.
QtObject {
    id: overlay

    property string famille: "attention"
    property bool ouvert: false
    property Item ancre: null
    property var point: null
    default property Component contenu
    property list<QtObject> associees
    // Contextuel exclusif (popover de la barre, D108) : l'ouvrir ferme le popover exclusif déjà ouvert, par Overlays.
    property bool exclusif: false
    // Fermeture au départ du pointeur (D108) : un contextuel qui la demande se ferme quand la souris l'a quitté, lui
    // et son ancre, depuis motion.delays.dismiss ; retenu la suspend (saisie ou action en cours). Voir MinuterieDepart.
    property bool fermeAuDepart: false
    property bool retenu: false
    // Hébergé : l'Overlay garde son rôle logique et ne crée aucune fenêtre ; une fenêtre tierce rend son contenu.
    property bool heberge: false
    // Pointeur sur le cadre, tenu par la fenêtre qui le rend ; remis à faux à la fermeture.
    property bool survolCadre: false
    readonly property MinuterieDepart depart: MinuterieDepart {
        actif: overlay.ouvert && overlay.fermeAuDepart && !overlay.bulle
        retenu: overlay.retenu
        // L'ancre compte comme survolée si elle expose hovered (un Control, comme ElementBarre), sinon jamais.
        survole: overlay.survolCadre || (overlay.ancre?.hovered ?? false)
        onEcheance: overlay.ouvert = false
    }
    readonly property real margeEcran: Theme.space?.scale[1] ?? 0
    signal ferme()
    readonly property bool bulle: famille === "infobulle"
    // Fenêtre surgissante construite et pas encore repliée (L2-58) : la fenêtre s'y inscrit à sa construction et à
    // chaque réouverture, et s'en retire quand son cadre a rejoint sa forme fermée ; une propriété d'objet typée revient
    // d'elle-même à null à la destruction de la fenêtre. Tenir la fenêtre, et non un booléen, empêche une ancienne
    // fenêtre, détruite en différé, d'effacer l'inscription de la suivante. Le chargeur reste actif tant qu'elle vit.
    property QtObject vive: null
    readonly property bool vivant: vive !== null
    // Sortie en cours : fermé, mais la fenêtre surgissante replie encore son cadre ; en lecture pour les appelants.
    readonly property bool enSortie: vivant && !ouvert

    // Cadre — Surface surfaceRaised qui porte le contenu, commune aux trois familles ; seule surface de la fenêtre
    // de l'overlay, elle porte le verre et l'ombre d'élévation e3.
    // Rôle : instancie le contenu dans un Loader, l'entoure du retrait et capte Échap, qu'il signale par echap() ;
    // c'est une FocusScope qui demande le focus, pour que les touches non consommées par le contenu y remontent.
    // Avec une forme (L2-58), la Surface et son ombre ne couvrent que ce rectangle, posé sur le bord haut du cadre, et
    // le contenu, qui garde sa place au centre du cadre entier, n'est vu qu'à travers lui : le cadre le découvre sans
    // le déplacer (D111). Ce composant en ligne n'accède à rien hors de lui : son API est explicite, car un composant
    // en ligne ne partage pas la portée du document qui le déclare.
    // Entrées : contenu, composant à instancier ; rayon, rayon des coins de la Surface, plafonné à la moitié du plus
    // petit côté de la forme ; retrait, marge entre la Surface et le contenu ; forme, null (défaut) pour le cadre
    // entier, ou {gauche, droite, hauteur} dans le repère du cadre ; seuil, hauteur sous laquelle une forme n'est pas
    // dessinée. Sorties : echap(), émis sur Échap non consommé par le contenu ; implicitWidth, implicitHeight, taille
    // du contenu et du retrait ; marge, débord de l'ombre autour de la Surface, que la fenêtre réserve ; surface, la
    // Surface dessinée, dont le rectangle est celui de la forme. Erreurs : aucune.
    // Dépendances : Surface, OmbreElevation (niveau e3, sœur de la Surface, évidée sous le verre, D103), forme.js
    // (rayon).
    component Cadre: FocusScope {
        id: cadre

        property Component contenu
        property real rayon
        property real retrait
        property var forme: null
        property real seuil: 0
        signal echap()
        readonly property real marge: ombre.marge
        readonly property Item surface: corps

        focus: true
        implicitWidth: charge.implicitWidth + 2 * retrait
        implicitHeight: charge.implicitHeight + 2 * retrait
        Keys.onEscapePressed: echap()

        OmbreElevation {
            id: ombre
            cible: corps
            niveau: "e3"
            evidee: true
            visible: corps.visible
        }

        Surface {
            id: corps
            x: cadre.forme?.gauche ?? 0
            width: cadre.forme ? cadre.forme.droite - cadre.forme.gauche : cadre.width
            height: cadre.forme?.hauteur ?? cadre.height
            visible: !cadre.forme || height >= cadre.seuil
            role: "surfaceRaised"
            radius: cadre.forme ? Forme.rayon(cadre.rayon, width, height) : cadre.rayon
            verre: true
        }

        // Découpe à la forme, par laquelle le contenu est vu ; sans forme, elle couvre le cadre entier sans découper.
        // Elle reste visible à hauteur nulle : le contenu, seulement rogné, garde sa visibilité et peut prendre le focus
        // dès la naissance du cadre (une Liste invisible ne le prendrait pas, et GroupeClavier ignore un membre caché).
        // Le contenu n'est plus l'enfant de la Surface : la découpe relaie son rôle de fond et son modificateur
        // inactive, que les contrôles lisent par Etats.herite, pour qu'ils gardent les couleurs d'un contenu posé sur
        // surfaceRaised.
        Item {
            id: decoupe
            readonly property string dnRole: corps.dnRole
            readonly property bool dnInactive: corps.dnInactive
            x: corps.x
            width: corps.width
            height: corps.height
            clip: cadre.forme !== null

            Loader {
                id: charge
                x: (cadre.width - width) / 2 - decoupe.x
                y: (cadre.height - height) / 2
                focus: true
                sourceComponent: cadre.contenu
            }
        }
    }

    // Écran du moniteur focalisé d'Hyprland, le premier écran en repli, suivi en continu. Il est évalué dès la
    // création : Hyprland.focusedMonitor vaut undefined au tout premier accès et ne se remplit qu'ensuite (constaté
    // sous Quickshell 0.3.2), et une première lecture faite seulement à l'ouverture enverrait toujours la première
    // attention sur le premier écran.
    readonly property var ecranFocalise: Quickshell.screens.find(s => s.name === Hyprland.focusedMonitor?.name)
        ?? Quickshell.screens[0]
    // Écran de l'attention, figé à l'ouverture pour que la fenêtre ne suive pas le pointeur d'un écran à l'autre.
    property var ecran: null

    // Ouverture d'une attention : l'écran focalisé est figé dans ecran, puis Overlays.ouvrir retient cet Overlay et,
    // s'il y en avait une autre, passe son ouvert à faux, ce qui la ferme par ce même gestionnaire. Ouverture d'un
    // contextuel exclusif : Overlays.ouvrir le retient de même et ferme le popover exclusif précédent. Ouverture d'un
    // contextuel ordinaire ou d'une infobulle : le registre l'ignore. Fermeture, pour les trois familles :
    // Overlays.fermer oublie cet Overlay s'il était l'attention retenue, puis ferme() est émis, registre déjà à jour.
    // Dans tous les cas, le chargeur est commandé ici, et non par une liaison (voir lacher) : l'ouverture le lance
    // en asynchrone, hors Overlay hébergé ; la fermeture le lâche, sauf si une fenêtre surgissante vit encore, qui le
    // lâchera à la fin de sa sortie (L2-58). Protocole repris par essai/shell.qml (ouvrirFactice, fermerFactice).
    onOuvertChanged: {
        if (ouvert) {
            if (famille === "attention") ecran = ecranFocalise
            if (!heberge) chargeur.activeAsync = true
            Overlays.ouvrir(overlay)
        } else {
            survolCadre = false
            lacher()
            Overlays.fermer(overlay)
            ferme()
        }
    }
    onVivantChanged: if (!vivant) lacher()
    Component.onCompleted: if (ouvert && !heberge) chargeur.activeAsync = true

    // lacher — détruit la fenêtre de l'overlay, ou abandonne son chargement, s'il est fermé et qu'aucune fenêtre
    // surgissante n'achève sa sortie.
    // Rôle : le chargeur est commandé par écriture plutôt que par une liaison, parce qu'une fenêtre dont le chargement
    // asynchrone a commencé s'achève même si activeAsync repasse à faux pendant l'incubation (constaté sous
    // Quickshell 0.3.2, ouverture et fermeture dans le même tour) : la fenêtre ainsi achevée appelle lacher au tour
    // suivant, ce qu'une liaison, déjà à faux, ne saurait refaire.
    // Entrées : aucune. Sortie : aucune ; chargeur.active passe à faux si les conditions sont réunies.
    // Erreurs : aucune. Dépendances : chargeur, ouvert, vivant.
    function lacher() {
        if (!ouvert && !vivant) chargeur.active = false
    }

    // Un Overlay hébergé se ferme si son ancre devient invisible (matériel retiré). Le chemin non hébergé ne change pas.
    readonly property bool ancreVisible: ancre?.visible ?? true
    onAncreVisibleChanged: if (heberge && ouvert && !ancreVisible) ouvert = false

    readonly property LazyLoader chargeur: LazyLoader {
        component: overlay.famille === "attention" ? overlay.fenetreAttention : overlay.fenetreContextuel
    }

    // La fenêtre d'attention vit dans FenetreAttention.qml, que ce porteur ne compile qu'à l'ouverture d'une
    // attention (Qt.createComponent, mis en cache par le moteur) : nommer PanelWindow ici empêcherait de charger
    // l'Overlay sous une plateforme sans dorsale de couches, comme la plateforme offscreen des coques d'essai. Le
    // porteur est l'objet du chargeur ; la fenêtre, son enfant, est détruite avec lui à la fermeture. Si le
    // composant n'est pas prêt, ou si la création échoue, l'échec est journalisé et ouvert repasse à faux, après la
    // fin de l'incubation du porteur (Qt.callLater), ce qui ferme l'Overlay et le retire du registre.
    readonly property Component fenetreAttention: QtObject {
        id: porteur
        readonly property Component composant: Qt.createComponent("FenetreAttention.qml")
        readonly property var fenetre: composant.status === Component.Ready
            ? composant.createObject(porteur, { overlay }) : null

        Component.onCompleted: {
            if (fenetre) return
            console.warn("Overlay : fenêtre d'attention non construite. " + composant.errorString())
            Qt.callLater(() => overlay.ouvert = false)
        }
    }

    readonly property Component fenetreContextuel: PopupWindow {
        id: popup
        anchor.item: overlay.ancre
        // Tout overlay ancré à un élément (contextuel et infobulle) se tient à un écart sous lui, comme sur macOS ;
        // un contextuel ouvert au point de clic n'en a pas.
        readonly property real ecart: overlay.point ? 0 : Theme.space?.scale[0] ?? 0
        // Le cadre est en retrait de la marge de l'ombre dans la fenêtre : le rectangle d'ancrage est corrigé pour que
        // le cadre visible tombe là où il tomberait sans marge. Sous une ancre, la fenêtre se pose sous le bord bas
        // du rectangle, alignée sur son bord gauche (contextuel) ou centrée sur lui (infobulle) : le rectangle est
        // donc réduit à une ligne de 1 px, la hauteur minimale de PopupAnchor, dont le bord bas est remonté de la
        // marge au-dessus du bord bas de l'ancre (agrandie de l'écart, sauf à un point de clic), et il est élargi de la
        // marge de chaque côté. Pour un point de clic, le rectangle est élargi de la marge de chaque côté, dans les
        // deux sens, ce qui reste exact aussi une fois retourné. Sous une ancre, la fenêtre ne se retourne pas
        // verticalement mais glisse : retournée, elle aurait demandé un rectangle différent, et PopupAnchor ne
        // connaît aucun décalage qui permette de satisfaire les deux sens ; la coque est une barre en haut de
        // l'écran, dont les menus s'ouvrent vers le bas.
        readonly property real marge: cadrePopup.marge
        readonly property bool surAncre: !overlay.point
        // Serrage horizontal : le compositeur garde dans l'écran la fenêtre entière, marge comprise ; près d'un bord,
        // il la déplacerait dès que la seule marge transparente déborde, et le cadre avec elle. Quand la fenêtre de
        // l'ancre est un calque (PanelWindow), dont la position sur l'écran se déduit (ancrage.js, origine), la
        // coque place elle-même le bord gauche du cadre (gaucheCadre) et ne demande aucun ajustement horizontal : le
        // rectangle d'ancrage est une colonne de 1 px à la marge à gauche de ce bord, et la marge peut sortir de
        // l'écran. La position de l'ancre dans sa fenêtre est lue à la construction de la fenêtre de l'overlay, qui
        // a lieu à chaque ouverture. Sinon (fenêtre flottante), le rectangle reste élargi de la marge et l'ajustement
        // horizontal revient au compositeur.
        readonly property var fenetreAncre: overlay.ancre?.QsWindow.window ?? null
        readonly property real origine: Ancrage.origine(fenetreAncre)
        readonly property bool serre: !isNaN(origine)
        readonly property real ancreX: serre && overlay.ancre ? origine + overlay.ancre.mapToItem(null, 0, 0).x : 0
        readonly property real gaucheCadre: serre
            ? Ancrage.gaucheCadre(overlay.bulle, ancreX, overlay.ancre?.width ?? 0, overlay.point?.x ?? null,
                                  cadrePopup.implicitWidth, fenetreAncre.screen.width, overlay.margeEcran) - ancreX
            : 0
        anchor.rect.x: serre ? gaucheCadre - marge : (overlay.point?.x ?? 0) - marge
        anchor.rect.y: overlay.point ? overlay.point.y - marge : (overlay.ancre?.height ?? 1) + ecart - marge - 1
        anchor.rect.width: serre ? 1 : (overlay.point ? 1 : overlay.ancre?.width ?? 1) + 2 * marge
        anchor.rect.height: overlay.point ? 1 + 2 * marge : 1
        // Serré : la fenêtre part du bord gauche du rectangle vers la droite, sous lui (ancre) ou à partir du point
        // de clic, vers le bas ; seul le sens vertical s'ajuste (glissement sous une ancre, retournement puis
        // glissement à un point de clic). Sinon : contextuel sous l'ancre ou à partir du point de clic, vers le bas et
        // la droite ; infobulle centrée sous l'ancre ; sous une ancre, retournement horizontal et glissement.
        anchor.edges: serre || !overlay.bulle ? Edges.Left | (overlay.point ? Edges.Top : Edges.Bottom) : Edges.Bottom
        anchor.gravity: serre || !overlay.bulle ? Edges.Bottom | Edges.Right : Edges.Bottom
        anchor.adjustment: serre ? (surAncre ? PopupAdjustment.SlideY : PopupAdjustment.FlipY | PopupAdjustment.SlideY)
            : surAncre ? PopupAdjustment.FlipX | PopupAdjustment.Slide : PopupAdjustment.Flip | PopupAdjustment.Slide
        // La fenêtre dépasse le cadre de la marge de l'ombre de chaque côté ; seule la forme dessinée du cadre reçoit
        // les clics, et seulement tant que l'overlay est ouvert : la marge, et toute la fenêtre pendant la sortie, les
        // laissent passer à la fenêtre dessous.
        readonly property Item cadre: cadrePopup
        implicitWidth: cadrePopup.implicitWidth + 2 * cadrePopup.marge
        implicitHeight: cadrePopup.implicitHeight + 2 * cadrePopup.marge
        color: "transparent"
        visible: true
        mask: Region { item: overlay.ouvert ? cadrePopup.surface : null }

        // Mouvement (L2-58, D352) : la fenêtre garde sa taille (D132) et le cadre se déploie depuis son ancre, sans
        // jamais estomper son verre (D111). Il naît à hauteur nulle sur son départ (Forme.origine), le segment du bord haut
        // qui couvre l'ancre, rejoint sa forme pleine, et y retourne à la fermeture ; la fenêtre n'est détruite qu'une
        // fois le cadre replié, si bien que le fondu de fermeture de Hyprland, qui coupait le flou, ne porte plus que
        // sur une image vide. Trois ressorts (gauche, droite, hauteur) prennent la transition de la famille, reveal
        // pour l'infobulle et le menu ouvert au point de clic, overlay pour un contextuel sous une ancre (bible,
        // annexe E), et le même sens, in tant que l'overlay est ouvert, out pendant la sortie. En mouvement réduit
        // (D115), le cadre garde sa forme pleine et le ressort de fondu presence porte son opacité, verre compris. Une
        // sortie finit dans son mode : MouvementFige retient le réglage au moment de la fermeture, de sorte qu'un
        // changement de préférence pendant la sortie ne la fait pas sauter d'un mode à l'autre.
        MouvementFige { id: mode; actif: overlay.ouvert }
        readonly property real seuil: Theme.motion?.popover.rest_threshold_px ?? 0
        readonly property string transition: overlay.bulle || overlay.point ? "reveal" : "overlay"
        readonly property var depart: Forme.origine(overlay.bulle, serre, gaucheCadre, overlay.ancre?.width ?? 0,
                                                     overlay.point?.x ?? null, cadrePopup.implicitWidth)
        // Né : faux pendant la construction, pour que chaque ressort se pose d'abord sur le départ (l'ordre des
        // Component.onCompleted n'est pas garanti), puis vrai au tour suivant de la boucle, par la minuterie naissance.
        property bool ne: false
        readonly property bool plein: ne && (overlay.ouvert || mode.reduit)
        // Forme pleine : la taille implicite du cadre, celle que la fenêtre demande et qu'elle arrondit au pixel entier
        // (moins d'un demi-pixel d'écart) ; elle est connue dès la construction, avant toute réponse du compositeur.
        readonly property var visee: plein ? { gauche: 0, droite: cadrePopup.implicitWidth, hauteur: cadrePopup.implicitHeight }
                                           : { gauche: depart.gauche, droite: depart.droite, hauteur: 0 }
        readonly property string sens: overlay.ouvert ? "in" : "out"
        readonly property var forme: ({ gauche: gauche.value, droite: droite.value, hauteur: hauteur.value })
        // Fin de la sortie : cadre replié (ou effacé, en mouvement réduit) et au repos, ou fenêtre qui n'est plus
        // affichée (backingWindowVisible), parce que la fenêtre de son ancre s'est cachée : elle ne présenterait plus
        // d'image. Une ancre seulement cachée, elle, n'ôte pas la fenêtre surgissante, qui ne suit que la fenêtre de
        // son ancre : son cadre s'y replie comme à toute fermeture.
        readonly property bool fini: !overlay.ouvert && (!backingWindowVisible || (mode.reduit
            ? presence.value <= 0 && !presence.moving : hauteur.value <= seuil && !hauteur.moving))
        // La fenêtre n'est lâchée qu'après deux images échangées depuis la fin, pour que la dernière image présentée
        // soit vide : un échange en cours au moment de la fin porterait encore l'image d'avant, d'un cadre presque
        // replié, ombre comprise, que le fondu de fermeture de Hyprland montrerait. Chaque attente demande une image à
        // la fenêtre, qui n'en rendrait pas d'elle-même une fois immobile. Fenêtre qui n'est plus affichée, avant ou
        // pendant cette attente : elle ne présente plus rien, elle est lâchée aussitôt.
        property int imagesRestantes: 0
        onFiniChanged: {
            imagesRestantes = 0
            if (!fini) return
            if (!backingWindowVisible) return retirer()
            imagesRestantes = 2
            cadrePopup.Window.window?.update()
        }
        onBackingWindowVisibleChanged: if (fini && !backingWindowVisible) retirer()
        Connections {
            target: cadrePopup.Window.window
            function onFrameSwapped() {
                if (popup.imagesRestantes <= 0 || !popup.fini) return
                if (--popup.imagesRestantes === 0) popup.retirer()
                else cadrePopup.Window.window.update()
            }
        }

        // retirer — retire cette fenêtre de l'inscription de l'overlay, si elle y figure encore, ce qui lâche le chargeur.
        // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : overlay.vive.
        function retirer() {
            if (overlay.vive === popup) overlay.vive = null
        }

        // Naissance : la fenêtre se déclare vivante ; ses ressorts, posés sur le départ à hauteur et opacité nulles,
        // visent leur cible au tour suivant (en mouvement réduit, les ressorts de déplacement s'y posent aussitôt). Une
        // fenêtre achevée alors que l'overlay a déjà été refermé ne se déclare pas vivante : le chargeur, inactif, la
        // laisse tomber au tour suivant, au lieu d'une sortie dont la fin serait déjà acquise et ne serait jamais
        // signalée. Si l'overlay est rouvert entre-temps, ou plus tard pendant une sortie, la fenêtre se réinscrit.
        Component.onCompleted: {
            if (overlay.ouvert) overlay.vive = popup
            else Qt.callLater(overlay.lacher)
        }
        Connections {
            target: overlay
            function onOuvertChanged() { if (overlay.ouvert) overlay.vive = popup }
        }
        Timer { id: naissance; interval: 0; running: true; onTriggered: popup.ne = true }

        Ressort { id: gauche; transition: popup.transition; sens: popup.sens; seuil: popup.seuil; cible: popup.visee.gauche }
        Ressort { id: droite; transition: popup.transition; sens: popup.sens; seuil: popup.seuil; cible: popup.visee.droite }
        Ressort { id: hauteur; transition: popup.transition; sens: popup.sens; seuil: popup.seuil; cible: popup.visee.hauteur }
        Ressort { id: presence; transition: "reveal"; nature: "fondu"; cible: popup.ne && overlay.ouvert ? 1 : 0 }

        Cadre {
            id: cadrePopup
            anchors.fill: parent
            anchors.margins: marge
            contenu: overlay.contenu
            rayon: (overlay.bulle ? Theme.radius?.small : Theme.radius?.panel) ?? 0
            retrait: Theme.space?.scale[0] ?? 0
            forme: popup.forme
            seuil: popup.seuil
            opacity: mode.reduit ? presence.value : 1
            onEchap: overlay.ouvert = false
        }

        HoverHandler {
            parent: cadrePopup
            enabled: overlay.fermeAuDepart
            onHoveredChanged: overlay.survolCadre = hovered
        }
        HyprlandFocusGrab {
            windows: [popup, ...Array.from(overlay.associees)]
            active: overlay.ouvert && !overlay.bulle
            onCleared: overlay.ouvert = false
        }
    }
}
