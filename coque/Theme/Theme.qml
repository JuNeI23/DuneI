pragma Singleton
import QtQuick
import Quickshell
import Quickshell.Io

// Theme — source unique des valeurs de design de la coque.
// Rôle : lit coque-tokens.json et motion.json, produits par make tokens et make motion et déployés par
// deploy.py, ainsi que theme.json, le choix du thème écrit par dunei-theme ; les surveille sur disque et
// remplace d'un bloc l'objet exposé à chaque lecture valide : toutes les liaisons se réévaluent dans la même
// image. coque-tokens.json porte les thèmes composables (themes[famille][moment]) ; tokens est la vue du thème
// actif, un objet neuf à chaque lecture, fait des clés partagées du fichier et de la branche choisie, ce qui
// fait glisser les ColorSpring vers les nouvelles couleurs avec le ressort des états (D83 révisée, L2-26).
// Aucune valeur de design n'est écrite ici.
// Le texte posé directement sur le bureau (la barre) se règle d'après bureau.json, que deploy.py écrit et que
// dunei-fond réécrit (L2-27) : texteBureau est le texte clair ou foncé des jetons du bureau, selon la
// luminance relative du fond effectif comparée au seuil des jetons, ou selon le choix fait à la main (texte, D459).
// Entrées : DUNEI_TOKENS_DIR (dossier redirigé, pour la planche et les essais), sinon
//           $XDG_CONFIG_HOME/dunei, sinon $HOME/.config/dunei ; dans ce dossier, theme.json
//           {famille, moment}, facultatif, bureau.json {origine, fond, image, texte}, facultatif, et mouvement.json
//           {reduit}, facultatif, écrit par dunei-mouvement. applique.json, facultatif, écrit par le service de thème dans
//           DUNEI_ETAT_DIR, sinon $XDG_STATE_HOME/dunei, sinon $HOME/.local/state/dunei.
// Sorties : dir, dirEtat, reglage, nuancier et teinteExtraite (couleurs du fond d'écran), ready, famille, moment,
//           tokens et ses raccourcis par groupe (pastilles, knob, controls et glass compris), bureau (jetons du bureau), imageBureau (image du bureau, "" si absente), bureauLu (vrai dès la
//           première lecture de bureau.json, même absent ou invalide), fondPublie (fond publié par le calque du fond
//           d'écran, null par défaut, prioritaire sur celui du fichier),
//           texteBureau, texteBureauSurvol, density (confortable), motion, mouvementReduit (vrai si mouvement.json le demande),
//           stateColors(), hairline(), luminance(), police(), fichier().
// Erreurs : tokens ou mouvement absents ou illisibles → console.error, ready reste faux ; contenu invalide ou
//           incomplet → console.warn, valeurs précédentes gardées. theme.json absent → défaut des tokens, en
//           silence ; theme.json invalide ou thème inconnu → défaut des tokens et un seul console.warn ;
//           theme.json illisible (droits) → console.error et défaut des tokens. bureau.json absent, illisible ou
//           sans fond valide (#rrggbb) → fond des jetons du bureau (console.warn si invalide, silence si absent).
// Dépendances : Quickshell (env), Quickshell.Io (FileView, FileViewError).
Singleton {
    id: root

    readonly property string dir: Quickshell.env("DUNEI_TOKENS_DIR")
        || (Quickshell.env("XDG_CONFIG_HOME") || Quickshell.env("HOME") + "/.config") + "/dunei"
    // Dossier de l'état persistant, où le service de thème écrit applique.json.
    readonly property string dirEtat: Quickshell.env("DUNEI_ETAT_DIR")
        || (Quickshell.env("XDG_STATE_HOME") || Quickshell.env("HOME") + "/.local/state") + "/dunei"
    // Schéma de coque-tokens.json que cette coque sait lire ; un autre numéro est refusé (L2-26).
    readonly property int schema: 1
    property var tokens: null
    property var motion: null
    // Mouvement réduit, lu dans mouvement.json ({"reduit": bool}) : faux si le fichier est absent ou invalide.
    property bool mouvementReduit: false
    // Contenus bruts : brut, coque-tokens.json entier ; choix, theme.json validé ({famille, moment}) ou null
    // pour le défaut. Seul composer() les combine en tokens.
    property var brut: null
    property var choix: null
    // Thème inconnu déjà signalé, pour ne l'écrire qu'une fois au journal même si les tokens sont relus.
    property string signale: ""
    // famille et moment sont posés par composer() avant tokens : un consommateur de tokensChanged les lit à jour.
    property string _famille: ""
    property string _moment: ""
    readonly property string famille: _famille
    // Famille voulue : celle de theme.json, gardée même si le moment ne l'offre pas (thème retiré, D102), sinon celle du
    // défaut. famille est celle qui s'applique ; l'écart ne dure que le jour, et la nuit suivante la rend (L2-52).
    readonly property string familleVoulue: brut?.familles.includes(choix?.famille) ? choix.famille : brut?.defaut.famille ?? ""
    readonly property string moment: _moment
    // Couleurs du fond d'écran (L4-11) : reglage, les trois réglages en vigueur, lus dans theme.json et complétés par
    // leurs défauts ({teinte, intensite, gris}, gris null quand ils suivent l'accent) ; une valeur inconnue du fichier
    // vaut son défaut, comme une clé absente. nuancier, les couleurs des pastilles, rangées comme brut.teintes
    // ({accent: {moment: {intensité: […]}}, gris: […]}). teinteExtraite, la teinte de l'image du fond, ou null.
    readonly property var reglage: ({
        teinte: connue(choix?.teinte) ? choix.teinte : brut?.hue ?? 0,
        intensite: brut?.intensites?.includes(choix?.intensite) ? choix.intensite : "vive",
        gris: connue(choix?.gris) ? choix.gris : null
    })
    readonly property var nuancier: tokens?.nuancier
    // Brute, car applique.json peut être lu avant les jetons qui la valident.
    property var _extraite: null
    readonly property var teinteExtraite: connue(_extraite) ? _extraite : null
    // ready est posé par affectation, après celle des données, dans chaque onParsed : lié directement à tokens,
    // il pouvait changer pendant la notification de tokensChanged avant que les raccourcis ci-dessous ne soient
    // réévalués, et un consommateur réagissant à readyChanged lisait alors Theme.color indéfini.
    property bool _ready: false
    readonly property bool ready: _ready

    readonly property var color: tokens?.color
    readonly property var states: tokens?.states
    readonly property var focus: tokens?.focus
    readonly property var disabled: tokens?.disabled
    readonly property var elevation: tokens?.elevation
    readonly property var material: tokens?.material
    // Opacité du verre des fenêtres de coque, par niveau d'élévation (e2, e3), lue par Materiau.
    readonly property var glass: tokens?.glass
    readonly property var render: tokens?.render
    // Contrôles blancs du thème actif : contour (outline, couleur ou null), piste éteinte au rôle controlOff
    // (offTrack), ombre de la poignée et de l'onglet coché (shadow, couleur ou null ; shadowBlur, shadowOffsetY).
    readonly property var controls: tokens?.controls
    readonly property var space: tokens?.space
    readonly property var radius: tokens?.radius
    readonly property var window: tokens?.window
    readonly property var layout: tokens?.layout
    // Formes des fenêtres de réglages (D104) : hauteurs de lignes, médaillon, colonne du texte, plateau, onglets.
    readonly property var reglages: tokens?.reglages
    // Galerie de fonds d'écran (L2-60) : vignette, coupe, échelle, voile, délai de fermeture, pas du pavé, dossier.
    readonly property var galerie: tokens?.galerie
    // Sélecteur d'émojis (L2-72) : largeur, taille des émojis, pas de la bande, récents, agrandi, délai, tenue.
    readonly property var emojis: tokens?.emojis
    // Sélecteur de fenêtres (L2-17) : hauteur, largeurs minimale et maximale des vignettes, écart.
    readonly property var selecteur: tokens?.selecteur
    // Vignette de fenêtre (L2-74) : part d'échelle du survol, anneau du choix (épaisseur et écart).
    readonly property var vignette: tokens?.vignette
    // Menu de déconnexion (L2-23) : côté des vignettes, côté du glyphe, écart, agrandissement du bouton choisi,
    // opacité de la lettre d'un bouton gris (lettreGrisee).
    readonly property var deconnexion: tokens?.deconnexion
    // Verrouillage (L2-22) : horloge (taille, haut, hauteur de ligne horlogeLigne, interlettrage horlogeInterlettrage,
    // recul de l'apparition), date (taille, haut), pastille et nom, champ (largeur, hauteur, bas), en pixels logiques.
    readonly property var verrou: tokens?.verrou
    // Barre de défilement superposée (L2-33) : épaisseur de la pilule au repos (fine) et au survol (large), retrait
    // du bord et de la pilule dans sa piste, longueur minimale de la pilule, largeur de la zone de saisie, en px logiques.
    readonly property var defilement: tokens?.defilement
    // Localisation du pointeur (L2-36) : rayons de départ et de fin d'une onde, épaisseur de l'anneau, nombre d'ondes,
    // décalage entre deux départs (ms), opacité de départ, rayon de l'anneau unique du mouvement réduit, en px logiques.
    readonly property var pointeur: tokens?.pointeur
    // Plan des écrans (L2-102) : hauteur de la zone, part qu'y tient l'ensemble, échelle maximale, écart entre deux
    // vignettes, opacité d'un écran éteint, épaisseur de l'anneau du choix.
    readonly property var ecrans: tokens?.ecrans
    // Page Apparence (L2-52) : proportions de la vignette d'un thème et de sa fenêtre miniature, anneau, aperçu du fond.
    readonly property var apparence: tokens?.apparence
    // Agent d'authentification (L2-24) : mise en marche, cotes de l'île, poussée d'échec.
    readonly property var autorisation: tokens?.autorisation
    // Trousseau des secrets (L2-25) : mise en marche du pont des demandes de gnome-keyring.
    readonly property var trousseau: tokens?.trousseau
    // Pile de notifications (L2-19) : largeur, marge, écart, plafond, durée par défaut, icône, intérieur, lignes de corps.
    readonly property var notifications: tokens?.notifications
    // Avis des mises à jour prêtes (L2-38) : délai en jours avant l'avis ordinaire, motifs des paquets sensibles,
    // taille du terminal flottant en px logiques.
    readonly property var maj: tokens?.maj
    // Pastille de la cloche (L2-67) : hauteur, corps, intérieur, boule et positions sur le glyphe.
    readonly property var cloche: tokens?.cloche
    // Image d'une application tierce (L2-15) : ombre légère, sa couleur (noir à 45 %), son décalage et son flou.
    readonly property var tierce: tokens?.tierce
    // Panneau des notifications (L2-67) : largeur, hauteur minimale, lignes de corps, pas de la cascade.
    readonly property var panneau: tokens?.panneau
    // Voix des notifications (L2-68) : sons Arrivée et Urgence, salve et renouvellement en ms.
    readonly property var son: tokens?.son
    readonly property var breakpoints: tokens?.breakpoints
    readonly property var typo: tokens?.typo
    readonly property var icons: tokens?.icons
    readonly property var pastilles: tokens?.pastilles
    readonly property var knob: tokens?.knob
    // Jetons du bureau : fond par défaut, textes clair et foncé (repos, survol), seuil de luminance, logo.
    readonly property var bureau: tokens?.bureau
    // Fond du bureau lu dans bureau.json, ou null (absent, illisible ou invalide) : le fond effectif vaut alors
    // celui des jetons.
    property var fondFichier: null
    // Texte de la barre choisi à la main pour ce fond (« blanc » ou « noir »), lu dans bureau.json ; "" : automatique (D459).
    property string texteFichier: ""
    // Image du bureau lue dans bureau.json (chemin absolu), ou "" si la clé manque ou n'est pas une chaîne.
    property string imageBureau: ""
    // Taille de cette image en pixels, redressée, ou 0 × 0 si bureau.json ne la dit pas (écrit avant L2-52).
    property size tailleBureau: Qt.size(0, 0)
    // Vrai dès que bureau.json a été lu une première fois, valide ou non, présent ou non, et posé après fondFichier et
    // imageBureau : le calque distingue ainsi la valeur de départ d'imageBureau d'une demande de changement.
    property bool bureauLu: false
    // Fond effectif que le calque du fond d'écran publie (#rrggbb, moyenne de l'image affichée), ou null tant
    // qu'aucun calque ne publie : le fond du fichier puis celui des jetons s'appliquent alors.
    property var fondPublie: null
    // Choix du texte que le calque publie avec ce fond, pour que la barre ne change qu'à l'arrivée de l'image.
    property string textePublie: ""
    readonly property string texteImpose: fondPublie !== null ? textePublie : texteFichier
    readonly property color fondBureau: fondPublie ?? fondFichier ?? bureau?.fond ?? "transparent"
    // Vrai quand le texte posé sur le bureau est le foncé : choisi à la main, sinon parce que le fond est clair.
    readonly property bool bureauClair: texteImpose ? texteImpose === "noir" : luminance(fondBureau) >= (bureau?.seuil ?? 0)
    // Texte posé sur le bureau, au repos et au survol : clair sur un fond sombre, foncé sur un fond clair.
    readonly property color texteBureau: (bureauClair ? bureau?.texteFonce : bureau?.texteClair) ?? "transparent"
    // Texte opposé à texteBureau, pour des chiffres posés sur un aplat de la couleur du texte (pastille de la cloche).
    readonly property color texteBureauOppose: (bureauClair ? bureau?.texteClair : bureau?.texteFonce) ?? "transparent"
    readonly property color texteBureauSurvol: (bureauClair ? bureau?.texteFonceSurvol : bureau?.texteClairSurvol)
        ?? "transparent"
    // La préférence de densité viendra de L2-26 ; d'ici là, la densité confortable s'applique.
    readonly property var density: tokens?.density.comfortable

    // stateColors — couleurs de fond et de texte d'une combinaison d'états, toutes précalculées.
    // Entrées : role (surfaceWindow, surfacePanel, surfaceRaised, controlRaised), selection (none, active, inactive,
    //           activeMuted), interaction (rest, hover, pressed, disabled).
    // Sortie : objet {fill, text} de couleurs sRGB, ou undefined si la combinaison n'existe pas ou si les
    //          tokens ne sont pas encore chargés.
    // Erreurs : aucune. Dépendances : tokens.
    function stateColors(role, selection, interaction) {
        return tokens?.states[role]?.[selection]?.[interaction]
    }

    // police — police d'interface à un échelon de l'échelle typographique, celle de Texte, de Champ et de Compteur.
    // Entrées : echelon, indice dans typo.scale ; moyen, graisse weightMedium au lieu de weightRegular ;
    //           tabulaire, vrai pour demander les chiffres tabulaires (« tnum ») quand typo.tabularNumerals l'autorise.
    //           Les chiffres tabulaires se portent ici et non par « font.features » sur l'instance : affecter une
    //           sous-propriété de font supplante la liaison entière et la police de l'application s'applique.
    // Sortie : une valeur font ; avant le chargement des tokens, la famille et la taille de l'application, graisse
    //          normale.
    // Erreurs : aucune. Dépendances : typo.
    function police(echelon, moyen, tabulaire) {
        return Qt.font({ family: typo?.interface ?? Qt.application.font.family,
                         pixelSize: typo?.scale[echelon] ?? Qt.application.font.pixelSize,
                         weight: (moyen ? typo?.weightMedium : typo?.weightRegular) ?? Font.Normal,
                         features: tabulaire && typo?.tabularNumerals ? { "tnum": 1 } : ({}) })
    }

    // luminance — luminance relative WCAG d'une couleur.
    // Entrée : c, couleur dont les composantes .r .g .b sont des sRGB dans [0, 1].
    // Sortie : 0,2126 R + 0,7152 G + 0,0722 B sur les composantes linéarisées, dans [0, 1].
    // Erreurs : aucune. Dépendances : aucune.
    function luminance(c) {
        const l = v => v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4)
        return 0.2126 * l(c.r) + 0.7152 * l(c.g) + 0.0722 * l(c.b)
    }

    // hairline — épaisseur d'un liseré (arête, bordure d'un pixel) en pixels logiques Qt.
    // Rôle : simple conversion d'unité ; la règle vient de render.hairlinePhysical (tokens.toml,
    //        scaling.hairlines_in_physical_pixels) : vraie, le liseré occupe un pixel physique quelle que soit
    //        la mise à l'échelle de l'écran, sans flou.
    // Entrées : dpr, rapport pixels physiques / logiques de la fenêtre (QsWindow.devicePixelRatio).
    // Sortie : 1 / dpr si la règle s'applique, sinon 1 ; undefined avant le chargement des tokens.
    // Erreurs : aucune. Dépendances : tokens.render.
    function hairline(dpr) {
        return render ? (render.hairlinePhysical ? 1 / dpr : 1) : undefined
    }

    // fichier — URL d'un fichier déployé à côté des tokens, comme le shader compilé du matériau.
    // Rôle : désigne nom dans dir, le dossier de coque-tokens.json ; évite Qt.resolvedUrl, que les liens
    //        symboliques de la planche et des coques d'essai feraient résoudre ailleurs.
    // Entrées : nom, nom du fichier dans dir (par exemple « materiau.frag.qsb »).
    // Sortie : URL file:// du fichier ; son existence n'est pas vérifiée.
    // Erreurs : aucune ; un fichier absent se signale au chargement par son consommateur. Dépendances : dir.
    function fichier(nom) {
        return "file://" + dir + "/" + nom
    }

    // connue — dit si une valeur est une teinte des jetons. Entrée : t, de tout type. Sortie : booléen, faux sans jetons.
    // Erreurs : aucune. Dépendances : brut.
    function connue(t) { return brut?.teintes.includes(t) ?? false }

    // composer — construit la vue du thème actif et la publie d'un bloc.
    // Rôle : choisit la branche themes[famille][moment] désignée par choix, ou le défaut des tokens si choix est
    //        nul ou nomme une famille ou un moment que les tokens ne déclarent pas. Un couple connu mais retiré
    //        (absent de themes, D102) garde son moment et prend la première famille qui l'offre, comme
    //        dunei-theme. Remplace ensuite tokens par un objet neuf : les clés partagées du fichier, sans themes,
    //        et celles de la branche.
    // Entrées : aucune ; lit brut et choix. Sortie : aucune ; pose famille, moment puis tokens. Sans tokens
    //           lus, ne fait rien.
    // Erreurs : thème inconnu → console.warn « Theme : thème <f>/<m> inconnu ; défaut <f>/<m> appliqué » ; thème
    //           retiré → console.info « Theme : thème <f>/<m> retiré ; <f>/<m> appliqué » ; une seule fois par nom.
    // Dépendances : brut (defaut, familles, moments, themes), choix.
    function composer() {
        if (!brut) return
        const d = brut.defaut
        let f = choix?.famille ?? d.famille, m = choix?.moment ?? d.moment
        const repli = brut.moments.includes(m) ? brut.familles.find(x => brut.themes[x]?.[m]) : undefined
        if (brut.familles.includes(f) && brut.themes[f]?.[m]) signale = ""
        else {
            const retire = brut.familles.includes(f) && repli !== undefined
            const [rf, rm] = retire ? [repli, m] : [d.famille, d.moment]
            if (signale !== f + "/" + m) {
                if (retire) console.info("Theme : thème " + f + "/" + m + " retiré ; " + rf + "/" + rm + " appliqué")
                else console.warn("Theme : thème " + f + "/" + m + " inconnu ; défaut " + rf + "/" + rm + " appliqué")
            }
            signale = f + "/" + m
            f = rf
            m = rm
        }
        const vue = Object.assign({}, brut, brut.themes[f][m])
        delete vue.themes
        _famille = f
        _moment = m
        tokens = vue
    }

    // parse — analyse un fichier lu et vérifie son schéma et ses clés obligatoires.
    // Entrées : text contenu du fichier ; name nom du fichier, pour le journal ; keys clés de premier niveau
    //           exigées ; suite, ce qui s'applique à la place, pour le journal ; version numéro de schéma
    //           attendu dans _schema, ou null pour un fichier sans schéma.
    // Sortie : l'objet analysé, ou null s'il est illisible, d'un autre schéma ou incomplet.
    // Erreurs : console.warn « Theme : <fichier> ignoré, <raison> ; <suite> » (JSON illisible, schéma <n> au lieu
    //           de <version>, ou clés absentes).
    // Dépendances : aucune.
    function parse(text, name, keys, suite, version) {
        let data = null, reason = ""
        try { data = JSON.parse(text) } catch (e) { reason = "JSON illisible (" + e.message + ")" }
        const missing = data instanceof Object ? keys.filter(k => !(k in data)) : keys
        if (!reason && missing.length) reason = "clés absentes : " + missing.join(", ")
        if (!reason && version !== null && data._schema !== version)
            reason = "schéma " + data._schema + " au lieu de " + version
        if (!reason) return data
        console.warn("Theme : " + name + " ignoré, " + reason + " ; " + suite)
        return null
    }

    // Source — un fichier surveillé sur disque et relu à chaque changement, renommage compris.
    // Entrées : name nom du fichier dans dir ; keys clés exigées ; version schéma exigé dans _schema (null :
    // aucun) ; optional, vrai pour un fichier dont l'absence
    // est normale ; suite, ce qui s'applique quand le contenu est invalide, pour le journal.
    // Sortie : signal parsed(data) à chaque lecture valide ; signal rejected() à chaque lecture invalide, ou
    // impossible pour un fichier facultatif.
    // Erreurs : chargement impossible → console.error, sauf l'absence d'un fichier facultatif, silencieuse ;
    // contenu invalide → voir parse.
    // Dépendances : FileView, parse.
    component Source: FileView {
        id: source
        required property string name
        required property var keys
        property var version: null
        property bool optional: false
        property string suite: "valeurs précédentes gardées"
        signal parsed(var data)
        signal rejected()

        path: root.dir + "/" + name
        watchChanges: true
        printErrors: false
        onFileChanged: reload()
        onLoaded: {
            const data = root.parse(text(), name, keys, suite, version)
            data ? parsed(data) : rejected()
        }
        onLoadFailed: error => {
            if (optional) rejected()
            if (!optional || error !== FileViewError.FileNotFound)
                console.error("Theme : " + name
                    + (error === FileViewError.FileNotFound ? " introuvable" : " illisible") + " dans " + root.dir
                    + " (" + FileViewError.toString(error) + ")")
        }
    }

    Source {
        name: "coque-tokens.json"
        keys: ["_generated", "_schema", "defaut", "familles", "moments", "teintes", "themes"]
        version: root.schema
        onParsed: data => {
            root.brut = data
            root.composer()
            root._ready = root.motion !== null
            console.info("Theme : chargé, teinte " + data.hue + ", thème " + root.famille + "/" + root.moment)
        }
    }

    // Le choix du thème : absent, invalide ou supprimé, il vaut le défaut des tokens. Un choix déjà nul ne
    // recompose pas, pour qu'un theme.json absent au lancement ne publie pas un second objet de tokens.
    Source {
        name: "theme.json"
        keys: ["famille", "moment"]
        optional: true
        suite: "défaut des tokens appliqué"
        onParsed: data => {
            root.choix = data
            root.composer()
            if (root.brut) console.info("Theme : thème " + root.famille + "/" + root.moment + " appliqué")
        }
        onRejected: {
            if (root.choix === null) return
            root.choix = null
            root.composer()
        }
    }

    Source {
        name: "motion.json"
        keys: ["_generated", "transitions"]
        onParsed: data => {
            root.motion = data
            root._ready = root.tokens !== null
            console.info("Theme : mouvement chargé, version " + data.version)
        }
    }

    // La préférence de mouvement réduit, écrite par dunei-mouvement : absente, invalide ou supprimée, elle vaut faux.
    Source {
        name: "mouvement.json"
        keys: ["reduit"]
        optional: true
        suite: "mouvement normal appliqué"
        onParsed: data => root.mouvementReduit = data.reduit === true
        onRejected: root.mouvementReduit = false
    }

    // L'état du service de thème : absent, invalide ou antérieur à L4-11, il ne donne pas de teinte extraite.
    Source {
        name: "applique.json"
        path: root.dirEtat + "/" + name
        keys: ["fond"]
        optional: true
        suite: "teinte du fond d'écran inconnue"
        onParsed: data => root._extraite = data.extraite ?? null
        onRejected: root._extraite = null
    }

    // Le fond du bureau : absent, illisible ou sans fond #rrggbb, il vaut celui des jetons.
    Source {
        name: "bureau.json"
        keys: ["origine", "fond"]
        optional: true
        suite: "fond des jetons du bureau appliqué"
        onParsed: data => {
            const valide = typeof data.fond === "string" && /^#[0-9a-fA-F]{6}$/.test(data.fond)
            if (!valide) console.warn("Theme : bureau.json ignoré, fond invalide ; fond des jetons du bureau appliqué")
            root.fondFichier = valide ? data.fond : null
            root.texteFichier = ["blanc", "noir"].includes(data.texte) ? data.texte : ""
            root.imageBureau = typeof data.image === "string" ? data.image : ""
            root.tailleBureau = Qt.size(Number(data.taille?.[0]) || 0, Number(data.taille?.[1]) || 0)
            root.bureauLu = true
        }
        onRejected: {
            root.fondFichier = null
            root.texteFichier = ""
            root.imageBureau = ""
            root.tailleBureau = Qt.size(0, 0)
            root.bureauLu = true
        }
    }
}
