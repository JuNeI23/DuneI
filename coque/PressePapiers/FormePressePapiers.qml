import QtQuick
import "../Theme"
import "../Presquile"

// FormePressePapiers — forme animée de l'historique du presse-papiers et son contenu (L2-31).
// Rôle : la partie de FenetrePressePapiers qui se charge sans fenêtre de calque. Elle remplit la surface, de taille
// constante, et y fait vivre une Encoche collée au bord gauche, centrée en hauteur (côté « gauche », verre
// glass.presquile), dont les évasements raccordent le corps au bord gauche, au-dessus et au-dessous de lui. La forme
// bouge, la surface ne bouge pas (D132, D134).
// Séquence, celle de FormeRaccourcis tournée vers le bord gauche, sur les ressorts et les seuils de la presqu'île
// (D124) : à l'ouverture (phase « forme »), le corps sort du bord gauche jusqu'à pressepapiers.largeur, à la hauteur
// du contenu ; quand il ne lui reste plus que la part presquile.entree de sa largeur à parcourir, le contenu paraît
// en fondu (phase « entree »), pourvu que la lecture déclenchée par l'ouverture soit finie (lu) : avant elle, le
// contenu n'est pas montré, ni ses anciennes entrées ni l'état vide. À la fermeture (phase « sortie »), le contenu
// s'efface ; dès que son opacité passe sous presquile.sortie, la forme rentre dans le bord. En mouvement réduit, la
// forme se pose d'un coup et seuls les fondus durent.
// Le contenu (ContenuPressePapiers) reste construit, fermé compris, à opacité nulle. Sa hauteur, réservée pour max
// rangées, ne dépend pas du nombre d'entrées : la forme ne change jamais de hauteur. Il est calé sur la droite du
// corps, découpé par lui pendant que la forme sort.
// La forme prend le focus à l'ouverture et transmet chaque touche par touche(cle).
// Entrées : entrees, max, curseur, ecrans, maintenant, lu (voir EtatPressePapiers) ; ouvert, l'état voulu.
// Sorties : phase (« repos », « forme », « entree » ou « sortie ») ; charge, vrai tant que la forme est sortie, même
// en partie ; masque, rectangle du corps dans la forme (nul hors charge), masque de saisie de la fenêtre ;
// largeurForme et hauteurForme, taille courante du corps ; opaciteContenu ; largeurSurface, largeur constante à donner
// à la surface (contenu et débord de l'ombre vers la droite) ; contenu, le ContenuPressePapiers, lu par les essais ;
// signaux touche(cle), survole(rang) et choisi(rang).
// Erreurs : aucune ; sans jetons chargés, la forme est de taille nulle.
// Dépendances : Encoche (côté gauche), ContenuPressePapiers, Ressort, Theme (tokens.pressepapiers, tokens.presquile).
Item {
    id: forme

    property var entrees: []
    property int max: 10
    property int curseur: -1
    property var ecrans: []
    property real maintenant: 0
    property bool ouvert: false
    property bool lu: true
    readonly property Item contenu: contenu

    readonly property real largeurContenu: Theme.tokens?.pressepapiers?.largeur ?? 0
    readonly property real largeurSurface: largeurContenu + encoche.marge
    // La forme reste sortie tant que la surface est ouverte, puis tant que son contenu n'est pas assez effacé.
    readonly property bool deployee: ouvert || opacite.value > (Theme.tokens?.presquile?.sortie ?? 0)
    // Le contenu paraît quand la largeur n'a plus que la part « entree » à parcourir.
    readonly property bool montre: ouvert && lu && largeurContenu > 0
        && (largeurContenu - largeur.value) / largeurContenu <= (Theme.tokens?.presquile?.entree ?? 0)
    readonly property bool charge: ouvert || largeur.value > 0 || largeur.moving
    readonly property string phase: ouvert ? (!montre ? "forme" : opacite.moving ? "entree" : "repos")
                                           : charge ? "sortie" : "repos"
    readonly property real largeurForme: largeur.value
    readonly property real hauteurForme: encoche.hauteur
    readonly property real opaciteContenu: opacite.value
    readonly property rect masque: charge ? Qt.rect(encoche.x + encoche.corps.x, encoche.y + encoche.corps.y,
                                                    encoche.corps.width, encoche.corps.height)
                                          : Qt.rect(0, 0, 0, 0)

    signal touche(int cle)
    signal survole(int rang)
    signal choisi(int rang)

    focus: true
    Keys.onPressed: e => { forme.touche(e.key); e.accepted = true }
    onOuvertChanged: if (ouvert) forceActiveFocus()

    Ressort { id: largeur; transition: "window"; cible: forme.deployee ? forme.largeurContenu : 0 }
    Ressort { id: opacite; transition: "reveal"; nature: "fondu"; cible: forme.montre ? 1 : 0 }

    Encoche {
        id: encoche
        cote: "gauche"
        y: (forme.height - height) / 2
        largeurCorps: Math.max(0, largeur.value)
        hauteur: contenu.implicitHeight
        visible: forme.charge
    }

    // Le contenu, à sa taille et calé sur la droite du corps, découpé au corps de la forme qui sort.
    Item {
        x: encoche.x + encoche.corps.x
        y: encoche.y + encoche.corps.y
        width: encoche.corps.width
        height: encoche.corps.height
        clip: true
        opacity: Math.max(0, Math.min(1, opacite.value))

        ContenuPressePapiers {
            id: contenu
            x: parent.width - width
            entrees: forme.entrees
            max: forme.max
            curseur: forme.curseur
            ecrans: forme.ecrans
            maintenant: forme.maintenant
            onSurvole: rang => forme.survole(rang)
            onChoisi: rang => forme.choisi(rang)
        }
    }
}
