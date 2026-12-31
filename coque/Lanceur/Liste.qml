import QtQuick
import Quickshell.Widgets
import "../Theme"
import "../Applications"
import "../Composants" as C
import "../Composants/etats.js" as Etats
import "lanceur.js" as Logique

// Liste — colonne des résultats de la scission (L2-16, maquette v3).
// Rôle : une seule liste classée, sans sections, de lignes de cotes.ligne (44) : l'icône (en couleur pour une
// application, une fenêtre ou une action ; symbolique pour une commande ou le calcul), le titre, dont les lettres
// trouvées prennent color.accentStandalone hors de la plaque (soulignées sur elle), et le type en gris à droite. Une
// fenêtre rangée sous son application est en retrait, à plus petite icône. Le calcul se lit « expression = valeur ».
// Marque P2 du curseur (L2-32) : la ligne retenue (sel.rang) peint sa propre plaque neutre K2,
// Theme.stateColors(rôle, "inactive", "hover"), en fondu sur place comme dans les popovers, sans plaque qui glisse
// (D461) ; elle reste visible (la vue défile au besoin). Un mouvement réel du pointeur retient la ligne survolée ; le
// libellé prend la couleur de texte de cet état, jamais le sur-accent, et seule l'icône symbolique de la ligne prend
// color.accentStandalone : jamais d'aplat d'accent. Les lignes entrent en cascade à chaque nouvelle liste ; un clic
// choisit la ligne et l'exécute. Quand le curseur du clavier est dans l'aperçu (actif faux), la plaque passe au fond
// neutre du survol (états surfaceRaised, sans sélection, survol), qui dit seulement quelle ligne est prévisualisée, et
// la touche d'accent s'éteint, au ressort des états ; elle revient quand le curseur revient dans la liste. Un témoin de
// défilement (L2-33) montre la position de la vue au bord droit quand les résultats dépassent : il s'allume au premier
// dépassement et à chaque défilement, et ne prend jamais le pointeur ; le lanceur s'ouvre toujours sur une saisie vide,
// si bien que ce premier dépassement tient lieu d'annonce à l'ouverture.
// Entrées : resultats (Lanceur.resultats) ; rang, la ligne retenue (Lanceur.sel.rang) ; saisie (Lanceur.saisie).
// Sorties : temoin, le BarreDefilement de la liste ; le pointeur appelle Lanceur.choisir. Erreurs : aucune ; une
// liste vide ne montre rien.
// Dépendances : Lanceur (cotes, icone, choisir, sel), lanceur.js (surligner, expressionLisible), etats.js (herite),
// Lanceur (viser), C.BarreDefilement, Cascade, C.Icone, C.Texte, ColorSpring, Quickshell.Widgets (IconImage), Theme
// (space, typo, color, radius, icons, stateColors).
// Cotes : retrait des lignes space.scale[2] (12), fenêtre rangée à space.scale[5] (32, maquette 28) ; icône de
// icons.sizes.comfortable (24, maquette 26), de icons.sizes.default (20) en retrait ; titre à l'échelon 2 (13) en
// graisse moyenne ; type à l'échelon 1 (12) ; plaque aux coins radius.panel (10).
ListView {
    id: liste

    property var resultats: Lanceur.resultats
    property int rang: Lanceur.sel.rang
    property string saisie: Lanceur.saisie
    // Vrai tant que le curseur du clavier est dans la liste (la plaque porte alors la marque K2 et l'icône l'accent).
    property bool actif: Lanceur.sel.zone === "liste"
    readonly property real ligne: Lanceur.cotes.ligne
    // k2 — couple {fill, text} de la marque du curseur, la plaque neutre du rôle hérité (surfaceWindow par défaut).
    readonly property var k2: Theme.stateColors(Etats.herite(liste, "dnRole", "surfaceWindow"), "inactive", "hover")
    readonly property alias temoin: temoin

    // Modèle entier : les lignes suivent le contenu sans être recréées ; elles rejouent leur entrée en cascade à
    // chaque frappe (comme la maquette), pas quand une fenêtre change de titre ou que le calcul répond.
    model: resultats.length
    signal rejouer()
    onSaisieChanged: rejouer()
    clip: true
    boundsBehavior: Flickable.StopAtBounds
    currentIndex: rang
    highlightFollowsCurrentItem: false
    // onRangChanged — garde la ligne retenue visible, sauf si le pointeur vient de la retenir : elle est déjà sous lui,
    // et ramener une ligne coupée par le bord ferait défiler la vue sous la souris. Entrées : aucune. Sortie : aucune.
    // Erreurs : aucune. Dépendances : positionViewAtIndex, auPointeur.
    onRangChanged: if (!auPointeur) positionViewAtIndex(rang, ListView.Contain)

    // Dernière position du pointeur dans la scène, null avant le premier événement ; vrai pendant un choix au pointeur.
    property var dernier: null
    property bool auPointeur: false

    // pointeur — retient la ligne survolée si le pointeur a réellement bougé : des lignes qui changent ou défilent sous
    // un pointeur immobile ne volent pas la sélection au clavier. Le premier événement ne fait que situer le pointeur.
    // Entrées : p, position dans la scène ; index, rang de la ligne. Sortie : aucune. Erreurs : aucune.
    // Dépendances : Lanceur.viser, dernier.
    function pointeur(p, index) {
        const bouge = dernier !== null && (dernier.x !== p.x || dernier.y !== p.y)
        dernier = Qt.point(p.x, p.y)
        if (!bouge) return
        auPointeur = true
        Lanceur.viser(index)
        auPointeur = false
    }
    // onCountChanged — garde visible la ligne retenue, que la sélection suivie déplace sans touche : son rang change
    // avant le nombre de lignes, dont le changement remet ensuite la vue en haut. Entrées : aucune. Sortie : aucune.
    // Erreurs : aucune. Dépendances : positionViewAtIndex.
    onCountChanged: positionViewAtIndex(rang, ListView.Contain)

    // Témoin de défilement : rattaché à la vue elle-même et non à son contenu, il reste au bord droit pendant que les
    // lignes défilent. La pilule se place par contentY − originY, ce qui reste exact quand l'origine de la ListView
    // n'est pas nulle.
    C.BarreDefilement {
        id: temoin
        parent: liste
        anchors { right: parent.right; top: parent.top; bottom: parent.bottom }
        vue: liste
    }

    // reperes — géométrie de la plaque et de la ligne retenue dans un repère commun, pour les essais.
    // Entrée : repere, Item où mapper. Sortie : {rang, plaque, ligne, hauteur, haut, bas, pleine, neutre, sousCurseur,
    // texteNeutre, toucheAccent} : plaque et ligne, ordonnées des bords hauts (ligne vaut null si la ligne n'est pas
    // construite) ; hauteur, celle de la plaque peinte ; marquees, les rangs des lignes marquées ; haut et bas, les
    // bords de la zone visible de la liste ; pleine, vrai si la teinte visée de la plaque est color.accent ; neutre,
    // vrai si elle est la plaque K2 ; sousCurseur, vrai si la ligne retenue porte le curseur ; texteNeutre, vrai si le
    // libellé de la ligne retenue vise le texte de K2 ; toucheAccent, vrai si son icône vise color.accentStandalone
    // (null si la ligne n'est pas construite).
    // Erreurs : aucune.
    // Dépendances : itemAtIndex, mapToItem, Qt.colorEqual.
    function reperes(repere) {
        const l = itemAtIndex(rang), p = l?.pastille, teinte = l?.fond.target ?? "transparent"
        return { rang, plaque: p ? p.mapToItem(repere, 0, 0).y : null, hauteur: p?.height ?? 0,
                 ligne: l ? l.mapToItem(repere, 0, 0).y : null, marquees: marquees(),
                 haut: mapToItem(repere, 0, 0).y, bas: mapToItem(repere, 0, height).y,
                 pleine: Qt.colorEqual(teinte, Theme.color?.accent ?? "transparent"),
                 neutre: Qt.colorEqual(teinte, k2?.fill ?? "transparent"),
                 sousCurseur: l ? l.sousCurseur : null,
                 texteNeutre: l ? Qt.colorEqual(l.encre.target, k2?.text ?? "transparent") : null,
                 toucheAccent: l ? Qt.colorEqual(l.touche.target, Theme.color?.accentStandalone ?? "transparent")
                     : null }
    }

    // marquees — rangs des lignes construites dont la plaque est montrée. Entrées : aucune. Sortie :
    // tableau de rangs. Erreurs : aucune. Dépendances : itemAtIndex.
    function marquees() {
        return Array.from({ length: count }, (_, i) => i).filter(i => itemAtIndex(i)?.marque.cible > 0)
    }

    // texteMarque — titre en texte riche, lettres trouvées teintées (hors plaque) ou soulignées (sur la plaque).
    // Entrées : titre ; choisie, vrai sous la plaque. Sortie : chaîne StyledText, le texte échappé. Erreurs : aucune.
    // Dépendances : Logique.surligner, Theme.color.accentStandalone.
    function texteMarque(titre, choisie) {
        const echappe = s => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
        const accent = String(Theme.color?.accentStandalone ?? "")
        return Logique.surligner(titre, saisie).map(s => !s.trouve ? echappe(s.texte)
            : choisie ? "<u>" + echappe(s.texte) + "</u>"
            : "<font color=\"" + accent + "\">" + echappe(s.texte) + "</font>").join("")
    }

    // Ligne — un résultat de la liste.
    delegate: Item {
        id: l
        required property int index
        readonly property var modelData: liste.resultats[index] ?? ({})
        readonly property bool choisie: index === liste.rang
        // Marque du curseur : ligne retenue, curseur dans la liste.
        readonly property bool sousCurseur: choisie && liste.actif
        readonly property alias encre: encre
        readonly property alias fond: fond
        readonly property alias marque: marque
        readonly property alias pastille: pastille
        readonly property alias touche: touche
        readonly property bool symbolique: modelData.genre === "commande" || modelData.genre === "calcul"
        readonly property real retraitIcone: (modelData.retrait ? Theme.space?.scale[5] : Theme.space?.scale[2]) ?? 0

        width: liste.width
        height: liste.ligne

        // Plaque de la ligne, sous son contenu et hors de sa cascade : elle ne clignote pas à chaque frappe. Elle garde
        // sa couleur et paraît ou s'efface par sa seule opacité.
        Rectangle {
            id: pastille
            anchors.fill: parent
            radius: Theme.radius?.panel ?? 0
            color: fond.value
            opacity: marque.value
        }
        Ressort { id: marque; transition: "state"; nature: "fondu"; cible: l.choisie ? 1 : 0 }
        ColorSpring {
            id: fond
            target: (liste.actif ? liste.k2?.fill : Theme.stateColors("surfaceRaised", "none", "hover")?.fill)
                ?? "transparent"
        }

        Cascade { id: entree; rang: l.index }
        Connections { target: liste; function onRejouer() { entree.rejouer() } }
        ColorSpring { id: encre; target: (l.sousCurseur ? liste.k2?.text : Theme.color?.textPrimary) ?? "transparent" }
        // Touche d'accent : l'icône symbolique de la seule ligne sous le curseur, le texte normal ailleurs.
        ColorSpring {
            id: touche
            target: (l.sousCurseur ? Theme.color?.accentStandalone : Theme.color?.textPrimary) ?? "transparent"
        }
        ColorSpring { id: gris; target: Theme.color?.textTertiary ?? "transparent" }

        // Contenu de la ligne, qui rejoue son entrée en cascade.
        Item {
            anchors.fill: parent
            opacity: entree.value
            transform: Translate { y: (1 - entree.value) * (Theme.space?.scale[1] ?? 0) }

            IconImage {
                id: image
                x: l.retraitIcone
                anchors.verticalCenter: parent.verticalCenter
                visible: !l.symbolique
                source: visible ? Applications.icone(l.modelData.icone) : ""
                implicitSize: (l.modelData.retrait ? Theme.icons?.sizes.default : Theme.icons?.sizes.comfortable) ?? 0
                asynchronous: true
            }
            C.Icone {
                x: l.retraitIcone
                anchors.verticalCenter: parent.verticalCenter
                visible: l.symbolique
                nom: !l.symbolique ? "" : l.modelData.genre === "calcul" ? "edit-copy" : l.modelData.icone
                taille: Theme.icons?.sizes.default ?? 0
                couleur: touche.value
            }
            C.Texte {
                anchors.left: parent.left
                anchors.leftMargin: l.retraitIcone + image.implicitSize + (Theme.space?.scale[2] ?? 0)
                anchors.right: type.left
                anchors.rightMargin: Theme.space?.scale[2] ?? 0
                anchors.verticalCenter: parent.verticalCenter
                elide: Text.ElideRight
                textFormat: l.modelData.genre === "calcul" ? Text.PlainText : Text.StyledText
                text: l.modelData.genre === "calcul" ? Logique.expressionLisible(liste.saisie) + " = " + l.modelData.titre
                    : liste.texteMarque(l.modelData.titre, l.sousCurseur)
                moyen: true
                color: encre.value
            }
            C.Texte {
                id: type
                anchors.right: parent.right
                anchors.rightMargin: Theme.space?.scale[2] ?? 0
                anchors.verticalCenter: parent.verticalCenter
                text: l.modelData.type
                textFormat: Text.PlainText
                // Un nom de dossier peut être long : il cède la place au nom du fichier.
                width: Math.min(implicitWidth, l.width * 0.35)
                elide: Text.ElideRight
                echelon: 1
                color: gris.value
            }
        }

        HoverHandler {
            cursorShape: Qt.PointingHandCursor
            onPointChanged: if (hovered) liste.pointeur(point.scenePosition, l.index)
        }
        TapHandler { onTapped: Lanceur.choisir("liste", l.index) }
    }
}
