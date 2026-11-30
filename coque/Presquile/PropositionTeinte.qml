import QtQuick
import "../Theme"
import "../Composants"

// PropositionTeinte — module « teinte » de la presqu'île : la proposition de la teinte d'un fond nouveau (L2-26).
// Rôle : forme validée sur la maquette proposition-teinte, variante B : les bureaux restent lisibles à gauche (le module
// Bureaux lui-même, avec ses points, sa pilule, ses clics et sa molette), et la proposition se pose à leur droite, à
// space.scale[3] de la pilule : la pastille de l'accent proposé (Phosphor circle plein, sous le nom media-record, à
// icons.sizes.dense), à 6 px le libellé « Teinte du fond » en textSecondary, puis, à space.scale[3], deux bascules à
// glyphe sans texte, rondes, séparées de space.scale[2] : la coche (Phosphor check, sous le nom object-select) pour
// « Adopter », la croix (Phosphor x, sous le nom window-close) pour « Garder » (choix de Nicolas, à la place des actions
// en texte de la maquette). Les bascules ne sont pas cochables : elles gardent les états et les ressorts de leur Etat
// (survol, pression), sans accent ni plaque. Leur disque, de density.switchHeight, et leur glyphe, de icons.sizes.dense,
// tiennent dans la hauteur de la presqu'île. La pastille et le libellé suivent leur couleur par un ColorSpring : une
// nouvelle proposition ou une bascule de thème les fait glisser, sans saut. La hauteur est celle de la presqu'île, comme
// Volume et Alerte : la surface ne change jamais de taille (D132).
// Entrées : ecran, écran de la presqu'île (obligatoire, contrat de tout module de contenu, passé aux bureaux) ; accent,
//           couleur de la pastille, l'accent proposé que le service écrit dans proposition.json (aucune couleur n'est
//           calculée ici), transparente par défaut.
// Sorties : signaux adopter() et garder(), émis par un clic sur la coche ou la croix ; implicitWidth, les bureaux sans
//           leur marge droite, l'écart, la rangée de la proposition et la marge ; implicitHeight, hauteur de la
//           presqu'île ; bureaux, pastille, libelle, boutonAdopter et boutonGarder, lus par les essais.
// Erreurs : aucune ; avant le chargement des jetons, les cotes sont nulles et les couleurs transparentes ; un glyphe
//           absent du thème laisse son disque vide.
// Dépendances : Theme (tokens.presquile, space, density, icons, color, ColorSpring), Bureaux, Bascule, Icone, Texte,
//               Infobulle.
Item {
    id: proposition

    required property var ecran
    property color accent: "transparent"
    signal adopter()
    signal garder()

    readonly property var gabarit: Theme.tokens?.presquile
    readonly property real marge: gabarit?.marge ?? 0
    readonly property alias bureaux: bureaux
    readonly property alias pastille: pastille
    readonly property alias libelle: libelle
    readonly property alias boutonAdopter: boutonAdopter
    readonly property alias boutonGarder: boutonGarder

    implicitWidth: rangee.x + rangee.implicitWidth + marge
    implicitHeight: gabarit?.hauteur ?? 0

    ColorSpring { id: teintePastille; target: proposition.accent }
    ColorSpring { id: encreLibelle; target: Theme.color?.textSecondary ?? "transparent" }

    Bureaux { id: bureaux; ecran: proposition.ecran; width: implicitWidth; height: proposition.height }

    // La proposition, après les points : la marge droite des bureaux cède la place à l'écart de la maquette.
    Row {
        id: rangee
        x: bureaux.implicitWidth - proposition.marge + (Theme.space?.scale[3] ?? 0)
        anchors.verticalCenter: parent.verticalCenter
        spacing: Theme.space?.scale[3] ?? 0

        Row {
            anchors.verticalCenter: parent.verticalCenter
            spacing: 6

            Icone {
                id: pastille
                anchors.verticalCenter: parent.verticalCenter
                nom: "media-record"
                pleine: true
                taille: Theme.icons?.sizes?.dense ?? 0
                couleur: teintePastille.value
            }
            Texte {
                id: libelle
                anchors.verticalCenter: parent.verticalCenter
                text: "Teinte du fond"
                color: encreLibelle.value
            }
        }

        Row {
            anchors.verticalCenter: parent.verticalCenter
            spacing: Theme.space?.scale[2] ?? 0

            Bascule {
                id: boutonAdopter
                anchors.verticalCenter: parent.verticalCenter
                checkable: false
                cote: Theme.density?.switchHeight ?? 0
                tailleGlyphe: Theme.icons?.sizes?.dense ?? 0
                icone: "object-select"
                Accessible.name: "Adopter la teinte"
                onClicked: proposition.adopter()
            }
            Bascule {
                id: boutonGarder
                anchors.verticalCenter: parent.verticalCenter
                checkable: false
                cote: Theme.density?.switchHeight ?? 0
                tailleGlyphe: Theme.icons?.sizes?.dense ?? 0
                icone: "window-close"
                Accessible.name: "Garder la teinte actuelle"
                onClicked: proposition.garder()
            }
        }
    }

    Infobulle { cible: boutonAdopter; texte: boutonAdopter.Accessible.name }
    Infobulle { cible: boutonGarder; texte: boutonGarder.Accessible.name }
}
