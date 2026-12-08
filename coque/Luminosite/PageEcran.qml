import QtQuick
import QtQuick.Layouts
import "../Theme"
import "../Composants"
import "../Parametres"
import "../Reseau"

// PageEcran — page Écran de l'application Paramètres (L2-29).
// Rôle : de haut en bas, la carte d'en-tête (EnTetePage : vignette, « Écran », phrase d'état « Écran intégré », ou
// « Aucun écran réglable » sur une machine sans rétroéclairage), puis la carte « Luminosité », une rangée qui porte la
// Jauge de la luminosité perçue (0 à 100 %, au pas de 1, icône non cliquable : la luminosité n'a pas de sourdine, D144)
// et sa valeur, puis la carte « Clavier », la rangée « Rétroéclairage » et son contrôle segmenté (Onglets), un Onglet
// par état proposé par EtatLuminosite.etatsClavier. Chaque carte, avec son titre, est portée par une Apparition : elle
// est cachée sans le périphérique qu'elle règle, sans erreur, et paraît ou disparaît au ressort quand il est repéré
// ou retiré (L2-88). La jauge règle l'écran par EtatLuminosite.regler, sans annonce dans la presqu'île ; un onglet
// coché, à la souris comme aux flèches, écrit le niveau par EtatLuminosite.reglerClavier.
// La jauge suit la luminosité perçue animée (percu) du service, donc glisse avec l'écran quand une touche change la
// luminosité, page ouverte ; dès que l'utilisateur la tient (appui, ou pas au clavier), elle garde sa propre valeur
// jusqu'à ce que l'écran l'ait rejointe, si bien que le fondu du service, en retard sur le doigt, ne la tire jamais en
// arrière. Le niveau du clavier n'étant relu qu'au repérage, la page relance le repérage à sa construction : elle
// montre l'état présent, même changé par le micrologiciel (touche Fn) depuis le démarrage de la coque.
// Contrat de page (voir ConteneurPage) : conteneur, atteindre, implicitHeight.
// Entrées : conteneur, le ConteneurPage, posé par lui.
// Sorties : phrase, l'état de l'écran ; tenue, vrai tant que la jauge garde la valeur de l'utilisateur ; enTete, jauge,
// onglets, carteLuminosite, carteClavier, apparitionLuminosite et apparitionClavier, lus par les essais. Fonctions : atteindre, libelle, deplacer, relacher.
// Erreurs : aucune ; sans écran ni clavier réglables, les cartes sont masquées et rien n'est écrit.
// Dépendances : EnTetePage, TitreSection, Apparition, Registre (Parametres) ; Groupe, Ligne (Reseau) ; Jauge, Onglets, Onglet,
// ZoneCurseur, Texte (Composants) ; Theme ; EtatLuminosite.
Item {
    id: page

    property var conteneur: null
    readonly property var inscription: Registre.page("ecran")
    readonly property string phrase: EtatLuminosite.present ? qsTr("Écran intégré") : qsTr("Aucun écran réglable")
    // Vrai de la prise en main de la jauge jusqu'à ce que, relâchée, l'écran ait rejoint la valeur choisie.
    property bool tenue: false
    readonly property bool rejoint: Math.abs(EtatLuminosite.percu - EtatLuminosite.cible) < 0.5
    readonly property alias enTete: enTete
    readonly property alias jauge: jauge
    readonly property alias zoneJauge: zoneJauge
    readonly property alias onglets: onglets
    readonly property alias carteLuminosite: carteLuminosite
    readonly property alias carteClavier: carteClavier
    readonly property alias apparitionLuminosite: apparitionLuminosite
    readonly property alias apparitionClavier: apparitionClavier

    implicitHeight: colonne.implicitHeight
    Component.onCompleted: EtatLuminosite.reperer()
    onRejointChanged: relacher()

    // atteindre — conduit à un réglage de la page. Entrée : chemin, ancre au format de recherche.js (la page, puis
    // « luminosite » ou « clavier »). Sortie : aucune. Erreurs : aucune ; une ancre inconnue montre l'en-tête.
    // Dépendances : conteneur (montrer).
    function atteindre(chemin) {
        conteneur.montrer({luminosite: carteLuminosite, clavier: carteClavier}[chemin[1]] ?? enTete)
    }

    // libelle — nom d'un état du rétroéclairage du clavier. Entrées : rang, sa place dans les états ; nombre, le nombre
    // d'états. Sortie : « Éteint » pour le premier ; « Allumé » pour le second de deux ; « Bas » et « Haut » pour trois ;
    // « Niveau <rang> » au-delà. Erreurs : aucune. Dépendances : aucune.
    function libelle(rang, nombre) {
        if (rang === 0) return qsTr("Éteint")
        if (nombre === 2) return qsTr("Allumé")
        return nombre === 3 ? [qsTr("Bas"), qsTr("Haut")][rang - 1] : qsTr("Niveau %1").arg(rang)
    }

    // deplacer — un pas de la jauge, au doigt ou au clavier : la jauge garde sa valeur et l'écran la rejoint.
    // Entrée : v, la luminosité perçue choisie. Sortie : aucune. Erreurs : aucune. Dépendances : EtatLuminosite.regler.
    function deplacer(v) {
        tenue = true
        EtatLuminosite.regler(v)
    }

    // relacher — rend la jauge au service une fois la jauge lâchée et l'écran arrivé. Entrées, sortie, erreurs : aucune.
    // Dépendances : jauge (pressed), rejoint.
    function relacher() { if (!jauge.pressed && rejoint) tenue = false }

    Column {
        id: colonne
        width: parent.width

        EnTetePage {
            id: enTete
            objectName: "enTete"
            width: parent.width
            glyphe: page.inscription?.glyphe ?? ""
            teinte: page.inscription?.teinte ?? 0
            titre: page.inscription?.libelle ?? ""
            etat: page.phrase
        }

        Apparition {
            id: apparitionLuminosite
            width: parent.width
            montre: EtatLuminosite.present

            TitreSection { text: qsTr("Luminosité") }
            Groupe {
                id: carteLuminosite
                objectName: "luminosite"
                width: parent.width

                Ligne {
                    width: carteLuminosite.width
                    filet: false
                    libelle: qsTr("Luminosité")
                    Row {
                        spacing: Theme.space?.scale[2] ?? 0
                        // Contrôle isolé, sans plaque : sa zone reste neutre (marque faux), et la jauge se marque
                        // elle-même au focus du clavier ; une plaque débordait de la barre (recette de L2-97, comme
                        // les popovers, D199).
                        ZoneCurseur {
                            id: zoneJauge
                            marque: false
                            anchors.verticalCenter: parent.verticalCenter
                            Jauge {
                                id: jauge
                                objectName: "jaugeLuminosite"
                                from: 0; to: 100; stepSize: 1
                                icone: "display-brightness-high"
                                iconeCliquable: false
                                onMoved: page.deplacer(value)
                                onPressedChanged: page.relacher()
                                Binding on value {
                                    when: !page.tenue
                                    value: EtatLuminosite.percu
                                    restoreMode: Binding.RestoreNone
                                }
                            }
                        }
                        // Largeur de « 100 % » : la jauge ne bouge pas quand la valeur change de nombre de chiffres.
                        Texte {
                            id: valeur
                            anchors.verticalCenter: parent.verticalCenter
                            width: largeur.width
                            horizontalAlignment: Text.AlignRight
                            tabulaire: true
                            color: Theme.color?.textSecondary ?? "transparent"
                            text: Math.round(jauge.value) + " %"
                            TextMetrics { id: largeur; font: valeur.font; text: "100 %" }
                        }
                    }
                }
            }
        }

        Apparition {
            id: apparitionClavier
            width: parent.width
            montre: EtatLuminosite.clavierPresent

            TitreSection { text: qsTr("Clavier") }
            Groupe {
                id: carteClavier
                objectName: "clavier"
                width: parent.width

                Ligne {
                    width: carteClavier.width
                    filet: false
                    libelle: qsTr("Rétroéclairage")
                    // Pendant la construction, la barre coche d'elle-même son premier segment : ce n'est pas un choix et
                    // il ne doit rien écrire ; « arme » ne passe à vrai qu'une fois les segments posés.
                    Onglets {
                        id: onglets
                        property bool arme: false
                        Component.onCompleted: Qt.callLater(() => arme = true)
                        Binding on currentIndex {
                            value: EtatLuminosite.etatsClavier.indexOf(EtatLuminosite.clavier)
                            restoreMode: Binding.RestoreNone
                        }
                        onCurrentIndexChanged: {
                            const niveau = EtatLuminosite.etatsClavier[currentIndex]
                            if (arme && niveau !== undefined && niveau !== EtatLuminosite.clavier)
                                EtatLuminosite.reglerClavier(niveau)
                        }
                        Repeater {
                            model: EtatLuminosite.etatsClavier
                            delegate: Onglet {
                                required property int index
                                text: page.libelle(index, EtatLuminosite.etatsClavier.length)
                            }
                        }
                    }
                }
            }
        }
    }
}
