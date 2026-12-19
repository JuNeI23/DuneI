import QtQuick
import QtQuick.Layouts
import "../Theme"
import "../Composants"
import "../Parametres"
import "../Reseau"
import "../Ecrans"
import "../Ecrans/ecrans.js" as Ecrans

// PageEcran — page Écran de l'application Paramètres (L2-29).
// Rôle : de haut en bas, la carte d'en-tête (EnTetePage : vignette, « Écran », phrase d'état : le nom et le mode du seul
// écran allumé, ou le nombre d'écrans allumés et leurs noms), puis l'agencement des écrans (L2-102) : avec deux écrans ou
// plus, la carte « Disposition », son plan (PlanEcrans) où on les fait glisser et le bouton « Identifier » ; puis les
// réglages de l'écran choisi sur le plan (ReglagesEcran). Tout passe par EtatEcrans ; un réglage en essai ouvre, sur la
// fenêtre entière, le dialogue « Garder ce réglage ? » et son anneau de 15 s : Garder ou Entrée confirme, Rétablir, Échap
// ou l'absence de réponse ramène l'ancien réglage. Vient ensuite la carte « Luminosité », une rangée qui porte la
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
// Sorties : phrase, l'état des écrans ; ecran, l'écran choisi ; disposition, plan, boutonIdentifier, reglages, dialogue et
// anneau, lus par les essais ; tenue, vrai tant que la jauge garde la valeur de l'utilisateur ; enTete, jauge,
// onglets, carteLuminosite, carteClavier, apparitionLuminosite et apparitionClavier, lus par les essais. Fonctions : atteindre, nom, libelle, deplacer, relacher.
// Erreurs : aucune ; sans écran ni clavier réglables, les cartes sont masquées et rien n'est écrit.
// Dépendances : EtatEcrans, PlanEcrans, AnneauDecompte, ecrans.js (Ecrans) ; ReglagesEcran ; EnTetePage, TitreSection, Apparition, Registre (Parametres) ; Groupe, Ligne (Reseau) ; Jauge, Onglets, Onglet,
// ZoneCurseur, Bouton, DialogueModal, Texte (Composants) ; Theme ; EtatLuminosite.
Item {
    id: page

    property var conteneur: null
    readonly property var inscription: Registre.page("ecran")
    readonly property var allumes: EtatEcrans.ecrans.filter(e => e.allume)
    readonly property bool plusieurs: EtatEcrans.ecrans.length >= 2
    readonly property string phrase: allumes.length > 1
        ? qsTr("%1 écrans · %2").arg(allumes.length).arg(allumes.map(nom).join(qsTr(" et ")))
        : allumes.map(e => nom(e) + " · " + e.mode.l + " × " + e.mode.h).join("")
    // Sortie choisie sur le plan ; sans choix, ou l'écran choisi débranché, le premier écran allumé.
    property string choisi: ""
    readonly property var ecran: EtatEcrans.ecrans.find(e => e.nom === choisi) ?? allumes[0] ?? null
    // Vrai de la prise en main de la jauge jusqu'à ce que, relâchée, l'écran ait rejoint la valeur choisie.
    property bool tenue: false
    readonly property bool rejoint: Math.abs(EtatLuminosite.percu - EtatLuminosite.cible) < 0.5
    readonly property alias enTete: enTete
    readonly property alias disposition: disposition
    readonly property alias plan: plan
    readonly property alias boutonIdentifier: boutonIdentifier
    readonly property alias reglages: reglages
    readonly property alias dialogue: dialogue
    readonly property alias anneau: anneau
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
    // « disposition », « identifier », « resolution », « frequence », « echelle », « rotation », « luminosite » ou
    // « clavier »). Sortie : aucune. Erreurs : aucune ; une ancre inconnue montre l'en-tête.
    // Dépendances : conteneur (montrer), reglages (rangees).
    function atteindre(chemin) {
        conteneur.montrer(Object.assign({ disposition: carteDisposition, identifier: boutonIdentifier,
            luminosite: carteLuminosite, clavier: carteClavier }, reglages.rangees)[chemin[1]] ?? enTete)
    }

    // nom — nom montré d'un écran. Entrée : e, l'écran. Sortie : « Écran intégré », son modèle ou sa sortie.
    // Erreurs : aucune. Dépendances : Ecrans.libelle.
    function nom(e) { return Ecrans.libelle(e, qsTr("Écran intégré")) }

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
            id: disposition
            width: parent.width
            montre: page.plusieurs

            TitreSection { text: qsTr("Disposition") }
            Groupe {
                id: carteDisposition
                objectName: "disposition"
                width: parent.width

                PlanEcrans {
                    id: plan
                    Layout.fillWidth: true
                    Layout.leftMargin: Theme.space?.scale[0] ?? 0
                    Layout.rightMargin: Theme.space?.scale[0] ?? 0
                    ecrans: EtatEcrans.ecrans
                    capotFerme: EtatEcrans.capotFerme
                    choisi: page.ecran?.nom ?? ""
                    onChoisir: nom => page.choisi = nom
                    onDeposer: (nom, x, y) => EtatEcrans.deplacer(nom, x, y)
                }
                RowLayout {
                    Layout.fillWidth: true
                    Layout.margins: Theme.space?.scale[1] ?? 0
                    Layout.leftMargin: Theme.space?.scale[2] ?? 0
                    Layout.rightMargin: Theme.space?.scale[2] ?? 0
                    spacing: Theme.space?.scale[2] ?? 0

                    Texte {
                        Layout.fillWidth: true
                        text: qsTr("Faites glisser les écrans pour qu'ils correspondent à votre bureau.")
                        echelon: 1
                        wrapMode: Text.Wrap
                        color: Theme.color?.textSecondary ?? "transparent"
                    }
                    Bouton {
                        id: boutonIdentifier
                        objectName: "identifier"
                        text: qsTr("Identifier")
                        onClicked: EtatEcrans.identifier()
                    }
                }
            }
        }

        ReglagesEcran {
            id: reglages
            width: parent.width
            visible: page.ecran !== null
            ecran: page.ecran
            plusieurs: page.plusieurs
            dernier: page.allumes.length === 1
            capotFerme: EtatEcrans.capotFerme
            onRegler: (champ, valeur) => EtatEcrans.regler(page.ecran.nom, champ, valeur)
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

    // Il se pose de lui-même sur la racine de la fenêtre : son voile couvre aussi la barre latérale.
    DialogueModal {
        id: dialogue
        ouvert: EtatEcrans.essai
        titre: qsTr("Garder ce réglage ?")
        texte: qsTr("%1. L'ancien réglage revient dans %2 s.").arg(EtatEcrans.resume).arg(EtatEcrans.restant)
        libelleNeutre: qsTr("Rétablir")
        libellePrincipal: qsTr("Garder")
        onNeutre: EtatEcrans.retablir()
        onPrincipal: EtatEcrans.garder()

        AnneauDecompte { id: anneau; actif: EtatEcrans.essai; duree: EtatEcrans.duree; restant: EtatEcrans.restant }
    }
}
