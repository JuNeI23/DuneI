import QtQuick
import "../Theme"
import "../Presquile"

// FormeRaccourcis — forme animée de l'aide-mémoire des raccourcis et son contenu (L2-28).
// Rôle : la partie de FenetreRaccourcis qui se charge sans fenêtre de calque. Elle remplit la surface, de taille
// constante, et y fait vivre une Encoche collée au bord bas, centrée (côté « bas », verre glass.presquile), dont les
// évasements raccordent le corps au bord bas. La forme bouge, la surface ne bouge pas (D132, D134).
// Séquence, celle de FormePanneau transposée au bord bas, sur les ressorts et les seuils de la presqu'île (D124) : à
// l'ouverture (phase « forme »), le corps sort du bord bas jusqu'à la hauteur du contenu, à la largeur du contenu ;
// quand il ne lui reste plus que la part presquile.entree de sa hauteur à parcourir, le contenu paraît en fondu
// (phase « entree »). À la fermeture (phase « sortie »), le contenu s'efface ; dès que son opacité passe sous
// presquile.sortie, la forme rentre dans le bord. En mouvement réduit, la forme se pose d'un coup et seuls les
// fondus durent.
// Le contenu (ContenuRaccourcis) reste construit, fermé compris, à opacité nulle : sa taille donne celle de la
// surface avant toute ouverture. Il est calé sur le bas du corps, découpé par lui pendant que la forme monte.
// La forme prend le focus à l'ouverture ; Échap émet fermer().
// Entrées : groupes, sortie de grouper (EtatRaccourcis.groupes) ; ouvert, l'état voulu.
// Sorties : phase (« repos », « forme », « entree » ou « sortie ») ; charge, vrai tant que la forme est sortie, même
// en partie ; masque, rectangle du corps dans la forme (nul hors charge), masque de saisie de la fenêtre ;
// hauteurForme, hauteur courante du corps ; opaciteContenu ; hauteurSurface, hauteur constante à donner à la
// surface (contenu et débord de l'ombre vers le haut) ; signal fermer(), émis par Échap.
// Erreurs : aucune ; sans jetons chargés ni groupes, la forme est de taille nulle.
// Dépendances : Encoche (côté bas), ContenuRaccourcis, Ressort, Theme (tokens.presquile).
Item {
    id: forme

    property var groupes: []
    property bool ouvert: false

    readonly property real largeurContenu: contenu.implicitWidth
    readonly property real hauteurContenu: contenu.implicitHeight
    readonly property real hauteurSurface: hauteurContenu + encoche.marge
    // La forme reste sortie tant que l'aide-mémoire est ouvert, puis tant que son contenu n'est pas assez effacé.
    readonly property bool deployee: ouvert || opacite.value > (Theme.tokens?.presquile?.sortie ?? 0)
    // Le contenu paraît quand la hauteur n'a plus que la part « entree » à parcourir.
    readonly property bool montre: ouvert && hauteurContenu > 0
        && (hauteurContenu - hauteur.value) / hauteurContenu <= (Theme.tokens?.presquile?.entree ?? 0)
    readonly property bool charge: ouvert || hauteur.value > 0 || hauteur.moving
    readonly property string phase: ouvert ? (!montre ? "forme" : opacite.moving ? "entree" : "repos")
                                           : charge ? "sortie" : "repos"
    readonly property real hauteurForme: hauteur.value
    readonly property real opaciteContenu: opacite.value
    readonly property rect masque: charge ? Qt.rect(encoche.x + encoche.corps.x, encoche.y, encoche.corps.width,
                                                    encoche.corps.height)
                                          : Qt.rect(0, 0, 0, 0)

    signal fermer()

    focus: true
    Keys.onEscapePressed: forme.fermer()
    onOuvertChanged: if (ouvert) forceActiveFocus()

    Ressort { id: hauteur; transition: "window"; cible: forme.deployee ? forme.hauteurContenu : 0 }
    Ressort { id: opacite; transition: "reveal"; nature: "fondu"; cible: forme.montre ? 1 : 0 }

    Encoche {
        id: encoche
        cote: "bas"
        x: (forme.width - width) / 2
        y: forme.height - height
        largeurCorps: forme.largeurContenu
        hauteur: Math.max(0, hauteur.value)
        visible: forme.charge
    }

    // Le contenu, à sa taille et calé sur le bas du corps, découpé au corps de la forme qui monte.
    Item {
        x: encoche.x + encoche.corps.x
        y: encoche.y
        width: encoche.corps.width
        height: encoche.hauteur
        clip: true
        opacity: Math.max(0, Math.min(1, opacite.value))

        ContenuRaccourcis {
            id: contenu
            y: parent.height - height
            groupes: forme.groupes
        }
    }
}
