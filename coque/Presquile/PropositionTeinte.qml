import QtQuick
import "../Theme"
import "../Composants"

// PropositionTeinte — module « teinte » de la presqu'île : la proposition de la teinte d'un fond nouveau (L2-26).
// Rôle : forme arrêtée à la recette du 2026-11-30, qui remplace la variante B de la maquette : la proposition occupe
// seule la presqu'île, sans les points des bureaux. Depuis la marge : la pastille de l'accent proposé (Phosphor circle
// plein, sous le nom media-record, à icons.sizes.dense), à 6 px le libellé « Teinte du fond » en textSecondary, puis,
// à space.scale[3], deux boutons ronds séparés de l'écart des points de bureau : la coche (Phosphor check, sous le nom
// object-select) pour « Adopter », la croix (Phosphor x, sous le nom window-close) pour « Garder ». Chaque bouton est
// un point de bureau fermé agrandi (choix de JuneI) : un disque de presquile.bouton en textDisabled, qui passe à
// textTertiary au survol comme un point visé, portant son glyphe de presquile.glyphe en textPrimary. Toutes les
// couleurs suivent un ColorSpring : un survol, une nouvelle proposition ou une bascule de thème les fait glisser, sans
// saut. La hauteur est celle de la presqu'île, comme Volume et Alerte : la surface ne change jamais de taille (D132).
// Entrées : ecran, écran de la presqu'île (obligatoire, contrat de tout module de contenu, inutilisé ici) ; accent,
//           couleur de la pastille, l'accent proposé que le service écrit dans proposition.json (aucune couleur n'est
//           calculée ici), transparente par défaut.
// Sorties : signaux adopter() et garder(), émis par un clic sur la coche ou la croix ; implicitWidth, la marge, la
//           rangée et la marge ; implicitHeight, hauteur de la presqu'île ; pastille, libelle, boutonAdopter et
//           boutonGarder, lus par les essais.
// Erreurs : aucune ; avant le chargement des jetons, les cotes sont nulles et les couleurs transparentes ; un glyphe
//           absent du thème laisse son disque vide.
// Dépendances : Theme (tokens.presquile, space, icons, color, ColorSpring), Icone, Texte, Infobulle.
Item {
    id: proposition

    required property var ecran
    property color accent: "transparent"
    signal adopter()
    signal garder()

    readonly property var gabarit: Theme.tokens?.presquile
    readonly property real marge: gabarit?.marge ?? 0
    readonly property alias pastille: pastille
    readonly property alias libelle: libelle
    readonly property alias boutonAdopter: boutonAdopter
    readonly property alias boutonGarder: boutonGarder

    implicitWidth: 2 * marge + rangee.implicitWidth
    implicitHeight: gabarit?.hauteur ?? 0

    ColorSpring { id: teintePastille; target: proposition.accent }
    ColorSpring { id: encreLibelle; target: Theme.color?.textSecondary ?? "transparent" }

    // BoutonPoint — bouton rond de la proposition, un point de bureau fermé agrandi.
    // Rôle : disque de presquile.bouton, en textDisabled au repos et en textTertiary au survol, par un ColorSpring ;
    //        glyphe de presquile.glyphe en textPrimary, centré. Un clic émet clicked().
    //        La zone de clic prend toute la hauteur de la presqu'île, bord de l'écran compris, où le pointeur vient buter,
    //        et déborde du disque des deux côtés (recette de L4-11 : 16 px se manquaient).
    // Entrées : icone, nom du glyphe ; debordGauche et debordDroit, débord de la zone de clic, en pixels logiques ; Accessible.name, l'intitulé lu par l'infobulle.
    // Sorties : signal clicked() ; zone, la zone de clic, lue par les essais ; click(), le même effet par programme (essais) ; survole, vrai sous le pointeur.
    // Erreurs : aucune ; un glyphe absent laisse le disque vide.
    // Dépendances : Theme (tokens.presquile, color), ColorSpring, Icone.
    component BoutonPoint: Item {
        id: bouton
        property string icone
        property real debordGauche: 0
        property real debordDroit: 0
        readonly property alias zone: zone
        readonly property bool survole: zone.containsMouse
        signal clicked()
        function click() { clicked() }

        width: proposition.gabarit?.bouton ?? 0
        height: width

        ColorSpring {
            id: fondBouton
            target: (bouton.survole ? Theme.color?.textTertiary : Theme.color?.textDisabled) ?? "transparent"
        }
        ColorSpring { id: encreBouton; target: Theme.color?.textPrimary ?? "transparent" }

        Rectangle { anchors.fill: parent; radius: width / 2; color: fondBouton.value }
        Icone {
            anchors.centerIn: parent
            nom: bouton.icone
            taille: proposition.gabarit?.glyphe ?? 0
            couleur: encreBouton.value
        }
        MouseArea {
            id: zone
            anchors.fill: parent
            anchors.topMargin: -(proposition.implicitHeight - bouton.height) / 2
            anchors.bottomMargin: anchors.topMargin
            anchors.leftMargin: -bouton.debordGauche
            anchors.rightMargin: -bouton.debordDroit
            hoverEnabled: true
            onClicked: bouton.clicked()
        }
    }

    // La proposition, seule dans la presqu'île, depuis la marge.
    Row {
        id: rangee
        x: proposition.marge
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
            spacing: proposition.gabarit?.ecart ?? 0

            BoutonPoint {
                id: boutonAdopter
                anchors.verticalCenter: parent.verticalCenter
                icone: "object-select"
                debordGauche: (Theme.space?.scale[3] ?? 0) / 2
                debordDroit: parent.spacing / 2
                Accessible.name: "Adopter la teinte"
                onClicked: proposition.adopter()
            }
            BoutonPoint {
                id: boutonGarder
                anchors.verticalCenter: parent.verticalCenter
                icone: "window-close"
                debordGauche: parent.spacing / 2
                debordDroit: proposition.marge
                Accessible.name: "Garder la teinte actuelle"
                onClicked: proposition.garder()
            }
        }
    }

    Infobulle { cible: boutonAdopter; texte: boutonAdopter.Accessible.name }
    Infobulle { cible: boutonGarder; texte: boutonGarder.Accessible.name }
}
