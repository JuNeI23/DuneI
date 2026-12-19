import QtQuick
import QtQuick.Templates as T
import "../Theme"

// Onglets — barre d'onglets de la coque, en contrôle segmenté à la manière de macOS.
// Rôle : habille le gabarit sans style T.TabBar, qui ne fournit aucun élément de contenu (conception, § 7.1 et 7.10).
// La barre est une piste au fond enfoncé, elevation.field.fill comme le champ la nuit, et le jour (controls.offTrack)
// la piste éteinte translucide color.controlOff (L2-97), au rayon radius.control et haute d'un
// contrôle (density.controlHeight), si bien qu'elle s'aligne sur un bouton voisin. Ses Onglet en sont les
// segments, côte à côte et de largeurs égales, celle du plus large ; ils se tiennent en retrait sur les quatre
// côtés de density.segmentInset (2 px aux deux densités), et le segment coché est un rectangle arrondi au rayon
// radius.control moins ce retrait, concentrique à la piste (règle d'imbrication, § 7.10). L'accent est sur
// le segment sous le curseur, jamais sur la piste (Onglet, § 7.5, L2-73). La barre est l'unique arrêt de tabulation
// (Onglet) ; elle n'a pas d'anneau de focus : au clavier, le curseur se pose sur le segment coché.
// Quand le thème traite les contrôles blancs (controls.offTrack, au jour), la piste prend le remplissage translucide
// color.controlOff (L2-97), sur lequel le segment coché, blanc, cerné et ombré, se détache (Onglet).
// Entrées : les Onglet déclarés comme enfants, ou poser(textes) quand ils dépendent de données ; cocher(rang) ; currentIndex et le reste de l'API de T.TabBar.
// Sorties : currentIndex, l'onglet coché ; signal activated(index), émis quand l'utilisateur choisit un segment, au clic
// ou aux flèches, jamais quand le code change currentIndex, comme Deroulant.activated ; retrait, retrait des segments dans la piste ; largeurSegment,
// largeur commune des segments.
// Erreurs : aucune ; avant le chargement des tokens, les cotes sont nulles et la piste transparente.
// Dépendances : QtQuick.Templates (TabBar, qui donne à chaque segment la largeur de la rangée partagée en parts
// égales et la hauteur contentHeight), Theme (density, elevation, radius, controls, color.controlOff), Onglet comme
// enfants.
T.TabBar {
    id: barre

    signal activated(int index)

    readonly property real retrait: Theme.density?.segmentInset ?? 0
    readonly property real largeurSegment: Math.max(0, ...Array.from(contentChildren, o => o.implicitWidth))

    // Textes des segments posés par poser, et la fabrique de ceux-ci.
    property string _poses: ""
    readonly property Component _segment: Component { Onglet {} }

    // poser — pose un segment par texte, seulement quand les textes changent : une relecture garde les segments, donc
    // leur focus et leurs fondus. Entrée : textes, liste de chaînes. Sortie : aucune. Erreurs : aucune.
    // Dépendances : _segment, addItem et removeItem de T.TabBar.
    // Choix : créés ici un à un, et jamais par un Repeater, qui pendant la construction asynchrone de la fenêtre
    // Paramètres les range en ordre inverse dans la barre, rang et affichage ne se répondant plus (Qt 6.12.1, L2-102).
    function poser(textes: var): void {
        const cle = JSON.stringify(textes)
        if (cle === _poses) return
        _poses = cle
        while (count) removeItem(itemAt(0))
        textes.forEach(t => addItem(_segment.createObject(barre, { text: t })))
    }

    // cocher — coche un segment sans émettre activated. Entrée : rang, celui du segment, -1 pour aucun. Sortie : aucune.
    // Le segment est coché lui-même : la barre ne coche rien quand son rang ne change pas, alors que ses segments
    // viennent d'être remplacés. Erreurs : aucune. Dépendances : aucune.
    function cocher(rang: int): void {
        setCurrentIndex(rang)
        for (let i = 0; i < count; i++) itemAt(i).checked = i === rang
    }

    padding: retrait
    contentWidth: count * largeurSegment + Math.max(0, count - 1) * spacing
    contentHeight: (Theme.density?.controlHeight ?? 0) - 2 * retrait
    implicitWidth: contentWidth + leftPadding + rightPadding
    implicitHeight: contentHeight + topPadding + bottomPadding

    background: Rectangle {
        radius: Theme.radius?.control ?? 0
        color: (Theme.controls?.offTrack ? Theme.color?.controlOff : Theme.elevation?.field?.fill) ?? "transparent"
    }

    contentItem: Row {
        spacing: barre.spacing

        Repeater {
            model: barre.contentModel
        }
    }
}
