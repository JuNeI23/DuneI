import QtQuick
import QtQuick.Templates as T
import "../Theme"

// Jauge — curseur sans disque de la coque, sur le modèle du Centre de contrôle de macOS.
// Rôle : habille le gabarit sans style T.Slider (conception, § 7.1 et 7.10), qui fournit le glissement, le clic sur la
// barre et les flèches du clavier. C'est un composant distinct du Curseur, et non un de ses modes : la barre remplace
// la piste et la poignée, et les deux fichiers restent simples. La barre est une pilule au fond enfoncé
// (elevation.field.fill), comme le champ ; la partie remplie part de son bord gauche et ne descend jamais sous un
// disque : sa largeur minimale est la hauteur de la barre, si bien qu'à la valeur 0 elle montre encore un disque, où se
// pose l'icône. La partie remplie prend l'accent du thème : son Etat, au rôle controlRaised, est toujours sélectionné,
// si bien qu'il donne l'accent, ou l'accent sans chroma sous le modificateur inactive (§ 7.5), à l'interaction de la
// jauge (survol, pression, et désactivé, qui la ternit), par les ressorts de couleur de l'Etat. L'icône facultative,
// centrée dans le disque minimal, prend le texte de ce même Etat, le sur-accent : elle se lit sur l'accent comme la
// coche d'une case. Le focus clavier n'a pas d'anneau (L2-73), la rangée qui porte la jauge le montre ; un clic ne
// vole pas le focus d'un champ (focusPolicy Qt.TabFocus, § 7.3). Sur la plaque d'accent du curseur
// (Etat.inverseSurPlaque), elle s'inverse : partie remplie au sur-accent, icône à l'accent (L2-73) ; coupée sur la
// plaque, jamais d'erreur rouge ni de gris sur l'orange : la partie remplie s'évide (elle garde le sur-accent mais
// son opacité rejoint 0 au ressort des états, en fondu ; aucune couleur n'est dérivée), la barre enfoncée paraît, et
// l'icône, posée sur cette barre, prend le texte secondaire.
// Quand la jauge pilote une sourdine, l'icône est cliquable : un clic sur le carré de la hauteur de la barre, à
// gauche, émet iconeCliquee sans toucher à value, et la jauge peut être coupée : son remplissage prend alors
// text-disabled et son icône error, en fondu (ColorSpring).
// Entrées : value, from, to, stepSize et le reste de l'API de T.Slider ; stepSize vaut par défaut un dixième de
// l'étendue, pas des flèches (T.Slider avancerait sinon de 0,1 en valeur absolue, quelle que soit l'étendue) ;
// icone, nom freedesktop de l'icône, vide par défaut (aucune icône, donc aucune zone cliquable) ; iconeCliquable,
// vrai par défaut : faux, l'icône n'est qu'un symbole et sa zone ne prend aucun clic, qui revient à T.Slider (jauge
// sans sourdine, comme la luminosité de la page Écran, D144) ; coupe, faux par défaut, l'état coupé.
// Signal : iconeCliquee(), émis par un clic sur l'icône cliquable.
// L'orientation verticale n'est pas habillée.
// Sorties : etat, l'Etat de la jauge (rôle, interaction, sélection, couleurs de la partie remplie et de l'icône) ;
// down, copie de pressed, que lit Etats.interaction (T.Slider n'a pas de down) ; barre, remplie et symbole, la
// barre, sa partie remplie et l'icône, lus par les essais ; zoneIcone, la zone cliquable de
// l'icône ; fondRemplie et fondIcone, les ressorts de couleur de la partie remplie et de l'icône ; evidement, le
// ressort d'opacité de la partie remplie (0 coupée sur la plaque, 1 sinon).
// Erreurs : aucune ; avant le chargement des tokens, les cotes sont nulles et les couleurs transparentes ; un nom
// d'icône introuvable ne peint rien.
// Dépendances : QtQuick.Templates, Theme (density, elevation, color, ColorSpring, Ressort), Etat, Icone.
// Cotes : largeur implicite density.sliderWidth, hauteur implicite density.controlHeight, comme le curseur,
// pour s'aligner sur une rangée de contrôles ; barre de density.sliderBar de haut ; icône de density.sliderBarIcon ;
// rayons en demi-hauteur.
T.Slider {
    id: jauge

    property string icone
    property bool iconeCliquable: true
    property bool coupe: false
    signal iconeCliquee()
    readonly property alias etat: etat
    readonly property bool down: pressed
    readonly property alias barre: barre
    readonly property alias remplie: remplie
    readonly property alias symbole: symbole
    readonly property alias zoneIcone: zoneIcone
    readonly property alias fondRemplie: fondRemplie
    readonly property alias fondIcone: fondIcone
    readonly property alias evidement: evidement

    focusPolicy: Qt.TabFocus
    stepSize: (to - from) / 10
    implicitWidth: Theme.density?.sliderWidth ?? 0
    implicitHeight: Theme.density?.controlHeight ?? 0

    Etat {
        id: etat
        controle: jauge
        role: "controlRaised"
        selectionne: true
        inverseSurPlaque: true
    }

    // Couleurs de la partie remplie et de l'icône : celles de l'Etat, ou, coupée, text-disabled et error.
    ColorSpring {
        id: fondRemplie
        target: !jauge.coupe ? etat.fond
            : (etat.surPlaque ? Theme.color?.onAccent : Theme.color?.textDisabled) ?? "transparent"
    }

    // Opacité de la partie remplie : coupée sur la plaque, elle s'évide en fondu ; partout ailleurs, elle est pleine.
    Ressort { id: evidement; transition: "state"; nature: "fondu"; cible: jauge.coupe && etat.surPlaque ? 0 : 1 }

    ColorSpring {
        id: fondIcone
        target: !jauge.coupe ? etat.texteCible
            : (etat.surPlaque ? Theme.color?.textSecondary : Theme.color?.error) ?? "transparent"
    }

    // Zone cliquable de l'icône, au-dessus du gabarit : elle prend le clic avant T.Slider, qui garde tout le reste.
    MouseArea {
        id: zoneIcone
        x: barre.x
        y: barre.y
        width: barre.height
        height: barre.height
        enabled: jauge.icone !== "" && jauge.iconeCliquable
        onClicked: jauge.iconeCliquee()
    }

    background: Rectangle {
        id: barre
        x: jauge.leftPadding
        y: jauge.topPadding + (jauge.availableHeight - height) / 2
        width: jauge.availableWidth
        height: Theme.density?.sliderBar ?? 0
        radius: height / 2
        color: Theme.elevation?.field?.fill ?? "transparent"

        // La partie remplie, du disque minimal (valeur 0) à toute la barre (valeur 1).
        Rectangle {
            id: remplie
            width: barre.height + jauge.visualPosition * (barre.width - barre.height)
            height: barre.height
            radius: height / 2
            color: fondRemplie.value
            opacity: evidement.value
        }

        Icone {
            id: symbole
            x: (barre.height - width) / 2
            anchors.verticalCenter: parent.verticalCenter
            visible: jauge.icone !== ""
            nom: jauge.icone
            taille: Theme.density?.sliderBarIcon ?? 0
            couleur: fondIcone.value
        }
    }
}
