import QtQuick
import QtQuick.Templates as T
import "../Theme"

// Jauge — curseur sans disque de la coque, sur le modèle du Centre de contrôle de macOS.
// Rôle : habille le gabarit sans style T.Slider (conception, § 7.1 et 7.10), qui fournit le glissement, le clic sur la
// barre et les flèches du clavier. C'est un composant distinct du Curseur, et non un de ses modes : la barre remplace
// la piste et la poignée, et les deux fichiers restent simples. La barre est une pilule au fond enfoncé
// (elevation.field.fill), comme le champ, la nuit ; le jour (controls.offTrack), elle prend la piste éteinte
// translucide color.controlOff, qui se lit sur une carte blanche comme sur le verre, et fonce au survol et à la
// pression au pas de la piste d'un interrupteur éteint (états controlOff de la sélection none), en fondu, si bien que
// toute la jauge réagit sous le pointeur (L2-97). La partie remplie part de
// son bord gauche et ne descend jamais sous un disque : sa largeur minimale est la hauteur de la barre, si bien qu'à la
// valeur 0 elle montre encore un disque, où se pose l'icône. La partie remplie prend l'accent du thème : son Etat, au
// rôle controlRaised, est toujours sélectionné, si bien qu'il donne l'accent, ou l'accent sans chroma sous le
// modificateur inactive (§ 7.5), à l'interaction de la jauge (survol, pression, et désactivé, qui la ternit), par les
// ressorts de couleur de l'Etat. L'icône facultative, centrée dans le disque minimal, prend le texte de ce même Etat, le
// sur-accent : elle se lit sur l'accent comme la coche d'une case. Le focus clavier n'a pas d'anneau (L2-73), la
// rangée qui porte la jauge le montre ; un clic ne vole pas le focus d'un champ (focusPolicy Qt.TabFocus, § 7.3). Sous
// la plaque neutre du curseur d'une rangée (marque P2, L2-32), la jauge garde ses couleurs, accent ou coupure :
// l'inversion de L2-73 (D198) est retirée.
// Quand la jauge pilote une sourdine, l'icône est cliquable : un clic sur le carré de la hauteur de la barre, à
// gauche, émet iconeCliquee sans toucher à value, et la jauge peut être coupée : son remplissage prend alors
// text-disabled et son icône error, en fondu (ColorSpring).
// Entrées : value, from, to, stepSize et le reste de l'API de T.Slider ; stepSize vaut par défaut un dixième de
// l'étendue, pas des flèches (T.Slider avancerait sinon de 0,1 en valeur absolue, quelle que soit l'étendue) ;
// icone, nom freedesktop de l'icône, vide par défaut (aucune icône, donc aucune zone cliquable) ; iconeCliquable,
// vrai par défaut : faux, l'icône n'est qu'un symbole et sa zone ne prend aucun clic, qui revient à T.Slider (jauge
// sans sourdine, comme la luminosité de la page Écran, D144) ; coupe, faux par défaut, l'état coupé ;
// niveau, réel de 0 à 1 que la page Son écrit à chaque image, négatif par défaut (aucune bande, jauge inchangée) : la
// bande de niveau vivant, dans la partie remplie, sous l'icône, du bord gauche à remplie.width × niveau borné à [0, 1],
// en material.highlight sous l'opacité son.niveauOpacite ; masquée quand la jauge est coupée ou à la valeur nulle (rien
// ne sort), sans animation de largeur (la dynamique du niveau est celle de sa source).
// marquePropre, vrai par défaut : la jauge marque elle-même le curseur du clavier (sa partie remplie passe à l'accent
// pressé) ; faux, quand une ZoneCurseur qui marque l'enveloppe (sa plaque K2 est alors la seule marque, L2-32), la
// jauge reste hors de l'arbitre de la vue et garde ses couleurs.
// Signal : iconeCliquee(), émis par un clic sur l'icône cliquable.
// L'orientation verticale n'est pas habillée.
// Sorties : etat, l'Etat de la jauge (rôle, interaction, sélection, couleurs de la partie remplie et de l'icône) ;
// down, copie de pressed, que lit Etats.interaction (T.Slider n'a pas de down) ; barre, remplie, bande et symbole,
// la barre, sa partie remplie, la bande de niveau et l'icône, lus par les essais ; zoneIcone, la zone cliquable de
// l'icône ; fondBarre, fondRemplie et fondIcone, les ressorts de couleur de la barre, de la partie remplie et de
// l'icône.
// Erreurs : aucune ; avant le chargement des tokens, les cotes sont nulles et les couleurs transparentes ; un nom
// d'icône introuvable ne peint rien.
// Dépendances : QtQuick.Templates, Theme (density, elevation, controls, color, material, son, ColorSpring), Etat,
// Icone.
// Cotes : largeur implicite density.sliderWidth, hauteur implicite density.controlHeight, comme le curseur,
// pour s'aligner sur une rangée de contrôles ; barre de density.sliderBar de haut ; icône de density.sliderBarIcon ;
// rayons en demi-hauteur.
T.Slider {
    id: jauge

    property string icone
    property bool iconeCliquable: true
    property bool coupe: false
    property real niveau: -1
    property bool marquePropre: true
    signal iconeCliquee()
    readonly property alias etat: etat
    readonly property bool down: pressed
    readonly property alias barre: barre
    readonly property alias remplie: remplie
    readonly property alias fondBarre: fondBarre
    readonly property alias bande: bande
    readonly property alias symbole: symbole
    readonly property alias zoneIcone: zoneIcone
    readonly property alias fondRemplie: fondRemplie
    readonly property alias fondIcone: fondIcone

    focusPolicy: Qt.TabFocus
    stepSize: (to - from) / 10
    implicitWidth: Theme.density?.sliderWidth ?? 0
    implicitHeight: Theme.density?.controlHeight ?? 0

    Etat {
        id: etat
        controle: jauge
        role: "controlRaised"
        selectionne: true
    }

    // Marque du curseur du clavier (L2-32, recette) : sans plaque, la partie remplie passe à l'accent pressé de son Etat
    // tant que la jauge porte le curseur de sa vue par le focus du clavier (visualFocus, jamais le survol), comme le
    // glyphe des notifications sous le pointeur ; l'icône garde le sur-accent. Coupée, la jauge ne change pas.
    Etat {
        id: curseur
        controle: jauge
        suitCurseur: jauge.marquePropre
        peintFond: false
        peintTexte: false
    }
    readonly property bool marquee: curseur.sousCurseur && jauge.visualFocus

    // Couleurs de la partie remplie et de l'icône : celles que vise l'Etat (l'accent pressé sous le curseur du
    // clavier), ou, coupée, text-disabled et error. Une seule cible par ressort, jamais un autre ressort : la partie
    // remplie vise etat.fondCible, et non etat.fond, qui l'aurait retardée de quelques centaines de millisecondes
    // (L2-97).
    ColorSpring {
        id: fondRemplie
        target: jauge.coupe ? Theme.color?.textDisabled ?? "transparent"
            : jauge.marquee ? Theme.stateColors(etat.role, etat.selection, "pressed")?.fill ?? "transparent"
            : etat.fondCible
    }

    // Couleur de la barre : le jour, la piste éteinte à l'interaction de la jauge ; la nuit, le fond du creux, fixe.
    ColorSpring {
        id: fondBarre
        target: (Theme.controls?.offTrack ? Theme.stateColors("controlOff", "none", etat.interaction)?.fill
            : Theme.elevation?.field?.fill) ?? "transparent"
    }

    ColorSpring {
        id: fondIcone
        target: jauge.coupe ? Theme.color?.error ?? "transparent" : etat.texteCible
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
        color: fondBarre.value

        // La partie remplie, du disque minimal (valeur 0) à toute la barre (valeur 1).
        Rectangle {
            id: remplie
            width: barre.height + jauge.visualPosition * (barre.width - barre.height)
            height: barre.height
            radius: height / 2
            color: fondRemplie.value

            // Bande de niveau vivant, du bord gauche de la partie remplie, qu'elle ne dépasse jamais ; sous l'icône.
            // À la valeur nulle, la partie remplie n'est que le disque de l'icône et rien ne sort (la crête d'un puits
            // est prise avant son volume) : la bande se cache.
            Rectangle {
                id: bande
                width: remplie.width * Math.min(1, Math.max(0, jauge.niveau))
                height: remplie.height
                radius: height / 2
                visible: jauge.niveau > 0 && !jauge.coupe && jauge.position > 0
                color: Theme.material?.highlight ?? "transparent"
                opacity: Theme.son?.niveauOpacite ?? 0
            }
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
