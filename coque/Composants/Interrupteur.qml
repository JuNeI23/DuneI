import QtQuick
import QtQuick.Templates as T
import Quickshell
import "../Theme"
import "etats.js" as Etats

// Interrupteur — interrupteur de la coque : une piste en pilule et son bouton, suivis d'un libellé facultatif.
// Rôle : habille le gabarit sans style T.Switch (conception, § 7.1), à la forme de macOS (§ 7.10). La piste prend le
// fond de son Etat : coché, l'accent (l'accent sans chroma sous le modificateur inactive, § 7.5) ; décoché, le fond du
// cran au-dessus du conteneur. Le bouton est rond et clair dans les deux états : il prend le rôle color.knob du thème
// actif, et knob.disabled, précalculé par l'émetteur, quand l'interrupteur est désactivé ; aucune opacité n'est
// posée ici. La position du bouton est l'indice non coloré : l'état ne se lit jamais par la couleur seule
// (bible, annexe E). Elle rejoint visualPosition, qui accompagne aussi le glissement, par le ressort state (Ressort) :
// le bouton glisse d'un bout à l'autre au lieu de sauter, pendant que la couleur de la piste fond par l'Etat, sur le
// même ressort (Recette 1 de L2-65, D157) ; le mouvement réduit le pose d'un coup. Le focus clavier n'a pas
// d'anneau (L2-73), la rangée qui porte l'interrupteur le montre par sa plaque ; un clic ne vole pas le focus d'un
// champ (focusPolicy Qt.TabFocus, § 7.3). Sous la plaque neutre du curseur d'une rangée (marque P2, L2-32), allumé,
// il garde sa piste à l'accent : l'inversion de L2-73 (D198) est retirée. Le libellé suit le texte non sélectionné
// de l'état en fondu (Etat.peintLibelle).
// Entrées : text, checked et le reste de l'API de T.Switch.
// Sorties : etat, l'Etat de l'interrupteur (rôle, interaction, sélection, couleurs).
// Erreurs : aucune ; avant le chargement des tokens, les cotes sont nulles et les couleurs transparentes.
// Quand le thème traite les contrôles blancs (au jour), la piste prend le rôle controlOff, remplissage translucide
// sur lequel le bouton blanc se détache éteint (controls.offTrack, L2-97), et le bouton est cerné du contour
// controls.outline.
// Dépendances : QtQuick.Templates, Quickshell (QsWindow : rapport de pixels, pour le filet), Theme (density, space,
// color.knob, knob.disabled, controls, hairline, ColorSpring), etats.js (cran, herite), Etat, Texte, Ressort (module
// Theme).
// Cotes : piste de density.switchWidth sur density.switchHeight, bouton de density.switchThumb, centré dans
// la hauteur de la piste, donc à (switchHeight - switchThumb) / 2 de son bord (2 px) ; rayons en
// demi-hauteur ; écart entre la piste et le libellé space.scale[1] (8).
T.Switch {
    id: interrupteur

    readonly property alias etat: etat

    focusPolicy: Qt.TabFocus
    implicitWidth: implicitContentWidth + leftPadding + rightPadding
    implicitHeight: Math.max(Theme.density?.controlHeight ?? 0, implicitIndicatorHeight + topPadding + bottomPadding)
    spacing: Theme.space?.scale[1] ?? 0

    Etat {
        id: etat
        controle: interrupteur
        selectionne: interrupteur.checked
        peintLibelle: true
        role: Theme.controls?.offTrack ? "controlOff" : Etats.cran(Etats.herite(interrupteur, "dnRole", "surfaceWindow"))
    }

    // Couleur du bouton : celle du thème, knob, ou knob.disabled désactivé, en fondu.
    ColorSpring {
        id: teinteBouton
        target: (etat.interaction === "disabled" ? Theme.knob?.disabled : Theme.color?.knob) ?? "transparent"
    }

    // Position affichée du bouton, de 0 à 1, qui rejoint visualPosition par le ressort state.
    Ressort { id: glisse; transition: "state"; cible: interrupteur.visualPosition }

    indicator: Rectangle {
        id: piste
        x: interrupteur.leftPadding
        y: interrupteur.topPadding + (interrupteur.availableHeight - height) / 2
        implicitWidth: Theme.density?.switchWidth ?? 0
        implicitHeight: Theme.density?.switchHeight ?? 0
        radius: height / 2
        color: etat.fond

        // Le bouton, premier enfant de la piste (la coque d'essai le lit ainsi), avec la même marge en tête,
        // en pied et aux deux bouts de sa course.
        Rectangle {
            readonly property real marge: (piste.height - height) / 2
            x: marge + glisse.value * (piste.width - width - 2 * marge)
            y: marge
            width: Theme.density?.switchThumb ?? 0
            height: width
            radius: height / 2
            color: teinteBouton.value
            border.width: Theme.controls?.outline ? Theme.hairline(QsWindow.window?.devicePixelRatio ?? 1) ?? 0 : 0
            border.color: Theme.controls?.outline ?? "transparent"
        }
    }

    // Le libellé se tient sur le conteneur, hors de la piste : il prend le texte non sélectionné du même état.
    contentItem: Texte {
        leftPadding: interrupteur.indicator.width + (interrupteur.text ? interrupteur.spacing : 0)
        text: interrupteur.text
        color: etat.libelle
        verticalAlignment: Text.AlignVCenter
    }
}
