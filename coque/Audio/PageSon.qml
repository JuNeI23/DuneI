import QtQuick
import QtQuick.Layouts
import Quickshell
import Quickshell.Services.Pipewire
import "../Theme"
import "../Composants"
import "../Parametres"
import "../Reseau"
import "audio.js" as Audio
import "../Barre/icones.js" as Icones

// PageSon — page Son de l'application Paramètres (L2-66, fiche du 7 décembre 2026).
// Rôle : de haut en bas, la carte d'en-tête (EnTetePage, sans contrôle : vignette, « Son », phrase d'état « <sortie> ·
// NN % », « Son coupé » en sourdine ou « Aucune sortie », en fondu croisé) ; la section « Sortie » ; la section
// « Micro » ; la section « Applications ».
// Sortie et Micro (SectionAppareils) : le titre de section, qui devient « Sortie · son coupé » ou « Micro · coupé » en
// color.error, en fondu, quand le défaut est coupé ; une carte qui porte la rangée « Volume », sans médaillon, avec
// la JaugeVolume du défaut dans sa ZoneCurseur et sa valeur à la largeur de « 100 % » (icône aux seuils de la barre,
// cliquable : elle coupe ou rétablit), puis un filet parti du bord du texte et une rangée par appareil (Appareils) :
// médaillon indicateur au glyphe d'audio.js, nom de l'appareil, sa nature en aide. L'appareil en service garde le fond
// neutre de son médaillon et prend le glyphe plein à l'accent autonome, et son titre la graisse moyenne au texte
// accentué, en fondu ; un clic, Entrée ou Espace en fait le défaut. Chaque section est portée par une Apparition :
// sans appareil, elle disparaît au ressort.
// Applications : une rangée (RangeeFlux) par flux de lecture d'EtatFlux, la liste vivante instanciée par la page,
// dans l'ordre d'arrivée, retenu tant que le pointeur survole la carte (EtatFlux.fige) ; une rangée qui paraît ou
// part le fait en hauteur et en fondu au ressort reveal (Pli) : une rangée présente à l'ouverture (« initiale ») paraît
// sans animation, une rangée partie se replie puis est ôtée du modèle (EtatFlux.retirer). Un flux parti sous le
// pointeur garde sa rangée, inerte et inchangée, jusqu'au départ du pointeur (D351). La carte ne replie que deux flux
// ou plus (audio.js, fluxCaches) : jusqu'à reglages.networksShown flux plus un (six, bible, « Liste longue »), elle
// les montre tous ; à partir de sept, elle en montre cinq et se termine par « Afficher les N autres… » (N vaut au
// moins 2), qui déplie le reste sur place puis devient « Réduire la liste », comme la page Wi-Fi. Sans flux, la carte
// porte « Aucune application ne joue de son. », au texte secondaire, qui cède la place à la première rangée en fondu.
// Niveau : chaque jauge dessine dans sa partie remplie la bande du niveau de ce qu'elle règle (Jauge.niveau), tiré
// d'une écoute (Niveau) sur la sortie par défaut, l'entrée par défaut et chaque flux montré. Une écoute n'existe que
// tant que la page est montrée (visible, dans une fenêtre visible : fermer Paramètres, changer de page ou ouvrir une
// sous-page l'arrête), que ecoute est vrai et que sa jauge n'est pas coupée ; un micro Bluetooth n'est jamais écouté
// (Niveau) et sa jauge n'a pas de bande. La fonction bande est le seul endroit où la mesure devient la bande.
// Gestes : chaque geste de la page (volume, sourdine, choix d'un appareil, volume et sourdine d'un flux) pose d'abord
// la garde des gestes de l'état (poserGardeGeste), pour que la presqu'île ne l'annonce pas ; les touches de volume
// du clavier, elles, annoncent toujours.
// Clavier (bible, « Clavier ») : dans l'ordre de lecture, la jauge de la sortie, le groupe des sorties, la jauge du
// micro, le groupe des entrées (un GroupeClavier chacun : ↑ et ↓, Entrée choisit), puis le groupe des applications,
// un GroupeClavier de jauges (↑ et ↓ changent de rangée, ← et → règlent au centième, Entrée et Espace coupent), dont
// « Afficher les N autres… » est le dernier membre. Une jauge règle aux flèches ← et →, et Entrée ou Espace la coupent.
// Contrat de page (voir ConteneurPage) : conteneur, atteindre, implicitHeight.
// Entrées : conteneur, le ConteneurPage, posé par lui ; etat, la source de l'état et des actions de l'audio, EtatAudio
// par défaut (la coque d'essai y met un factice) ; noeudsFlux, les nœuds passés à EtatFlux, ceux de Pipewire.nodes par
// défaut ; lierFlux, vrai par défaut : faux, les flux ne sont pas liés (nœuds factices) ; ecoute, vrai par défaut :
// faux, aucune écoute de niveau n'est ouverte (banc d'essai).
// Sorties : montre, vrai tant que la page est à l'écran ; phrase, l'état de la sortie ; tous, vrai quand les flux
// au-delà de la limite sont dépliés ; restantes, les clés des lignes de flux non parties, dans l'ordre ; autres, le
// nombre de flux cachés derrière « Afficher… » ; enTete, carteSortie, carteMicro, carteApplications, sectionSortie,
// sectionMicro, jaugeSortie, jaugeMicro, niveauSortie, niveauMicro, flux (le Repeater des rangées), plus, vide et
// etatFlux, lus par les essais. Fonctions : atteindre, bande, geste.
// Erreurs : aucune ; sans sortie, l'en-tête dit « Aucune sortie » et la section Sortie est cachée.
// Dépendances : EnTetePage, TitreSection, Apparition, Registre (Parametres) ; Groupe, Ligne (Reseau) ; GroupeClavier,
// Separateur, ZoneCurseur, Icone, Texte (Composants) ; Ressort, ColorSpring, Theme (reglages, space, color, icons,
// motion.popover) ; EtatAudio, EtatFlux, Niveau, JaugeVolume, RangeeFlux (Audio) ; Quickshell (ScriptModel),
// Quickshell.Services.Pipewire (Pipewire) ; audio.js (libelle, iconeAppareil, natureAppareil, fluxCaches) ;
// Barre/icones.js (iconeAudio, iconeMicro).
Item {
    id: page

    property var conteneur: null
    property var etat: EtatAudio
    property var noeudsFlux: Array.from(Pipewire.nodes.values ?? [])
    property bool lierFlux: true
    property bool ecoute: true
    property bool tous: false
    // Nom de la dernière sortie connue : pendant une bascule, la sortie par défaut est nulle un instant, et la phrase
    // garde ce nom au lieu de clignoter.
    property string nomSortie: ""
    // Tour de relecture des lignes de flux, avancé à chaque changement sur place ou déplacement d'une ligne.
    property int _tour: 0
    readonly property var inscription: Registre.page("son")
    readonly property bool montre: visible && (Window.window?.visible ?? false)
    readonly property bool ecoutes: montre && ecoute
    readonly property int limite: Theme.reglages?.networksShown ?? 0
    readonly property var restantes: {
        _tour
        const m = etatFlux.modele, cles = []
        for (let i = 0; i < m.count; i++) if (!m.get(i).part) cles.push(m.get(i).cle)
        return cles
    }
    readonly property int autres: Audio.fluxCaches(restantes.length, limite)
    readonly property string phrase: !etat.presente ? qsTr("Aucune sortie") : etat.muet ? qsTr("Son coupé")
        : qsTr("%1 · %2 %").arg(nomSortie).arg(etat.volume)
    readonly property alias enTete: enTete
    readonly property alias sectionSortie: sectionSortie
    readonly property alias sectionMicro: sectionMicro
    readonly property alias carteSortie: sectionSortie.carte
    readonly property alias carteMicro: sectionMicro.carte
    readonly property alias carteApplications: carteApplications
    readonly property alias jaugeSortie: sectionSortie.jauge
    readonly property alias jaugeMicro: sectionMicro.jauge
    readonly property alias niveauSortie: niveauSortie
    readonly property alias niveauMicro: niveauMicro
    readonly property alias flux: flux
    readonly property alias plus: plus
    readonly property alias vide: vide
    readonly property alias etatFlux: etatFlux

    implicitHeight: colonne.implicitHeight
    onAutresChanged: if (autres === 0) tous = false
    // Les rangées de fin sont posées sur leur état une fois la liste des flux lue à l'ouverture : une page ouverte sur
    // des flux qui jouent déjà ne montre pas la rangée vide s'effacer.
    Component.onCompleted: Qt.callLater(() => { vide.poser(); plus.poser() })

    Binding on nomSortie {
        when: !!page.etat.sortie
        value: page.etat.sortie ? Audio.libelle(page.etat.sortie) : ""
        restoreMode: Binding.RestoreNone
    }

    // atteindre — conduit à un réglage de la page. Entrée : chemin, ancre au format de recherche.js (la page, puis
    // « volume », « sortie », « micro » ou « applications »). Sortie : aucune. Erreurs : aucune ; une ancre inconnue
    // montre l'en-tête. Dépendances : conteneur (montrer).
    function atteindre(chemin) {
        conteneur.montrer({volume: sectionSortie.ligneVolume, sortie: carteSortie, micro: carteMicro,
                           applications: carteApplications}[chemin[1]] ?? enTete)
    }

    // bande — position de la bande de niveau d'une jauge, tirée de l'écoute de ce qu'elle règle : la valeur de
    // l'écoute quand elle est ouverte, -1 (aucune bande) sinon (écoutes éteintes, page cachée, jauge coupée, micro
    // Bluetooth). C'est le seul endroit où la mesure devient la bande, le même pour les appareils et pour les flux : la
    // fiche (« Le niveau dans la jauge », Source) demande de vérifier sur le matériel si la crête d'un flux tient déjà
    // compte de son volume, et ce calcul se corrige ici selon cette épreuve.
    // Entrée : n, un Niveau. Sortie : réel de 0 à 1, ou -1. Erreurs : aucune. Dépendances : Niveau (ecoute, valeur).
    function bande(n) { return n.ecoute ? n.valeur : -1 }

    // geste — joue un geste de l'utilisateur sur un défaut : la garde des gestes de l'état d'abord, pour que la
    // presqu'île ne l'annonce pas (fiche, « Annonces de la presqu'île »), puis l'action. Entrée : action, fonction sans
    // argument. Sortie : aucune. Erreurs : aucune. Dépendances : etat (poserGardeGeste).
    function geste(action) {
        etat.poserGardeGeste()
        action()
    }

    // Pli — bloc de la carte Applications qui paraît et part en hauteur et en fondu au ressort reveal (bible, « Liste
    // longue »). La hauteur implicite, que lit la colonne de la carte, est animée ; le contenu est calé en bas, si bien
    // qu'au repli il remonte sous la rangée précédente et que son filet, en haut, part le premier ; un seuil de repos
    // en pixels coupe la traîne du ressort, pour un repli d'un seul geste (L2-68). Caché et replié, le bloc sort de la
    // mise en page.
    // Entrées : montre ; naissante, vrai pour un bloc construit replié qui se déplie aussitôt (une application qui
    // arrive) ; le contenu, déclaré comme enfant, à la largeur du bloc.
    // Sorties : signal replie(), émis quand le bloc caché a fini de se replier et de s'effacer ; poser(), qui pose le
    // bloc sur son état sans animation. Erreurs : aucune. Dépendances : Ressort, Theme (motion.popover).
    component Pli: Item {
        id: pli

        property bool montre: false
        property bool naissante: false
        default property alias contenu: interieur.data
        readonly property bool ferme: !montre && hauteur.value <= 0 && fondu.value <= 0
        signal replie()

        // poser — pose le bloc sur son état, sans animation. Entrées, sortie, erreurs : aucune. Dépendances : Ressort.
        function poser() {
            hauteur.poser()
            fondu.poser()
        }

        Layout.fillWidth: true
        implicitHeight: Math.max(0, hauteur.value) * interieur.implicitHeight
        opacity: fondu.value
        visible: implicitHeight > 0 || opacity > 0
        clip: hauteur.moving
        onFermeChanged: if (ferme) replie()

        Column { id: interieur; width: pli.width; anchors.bottom: parent.bottom }
        Ressort {
            id: hauteur
            transition: "reveal"
            cible: pli.montre ? 1 : 0
            seuil: (Theme.motion?.popover.rest_threshold_px ?? 0) / Math.max(1, interieur.implicitHeight)
            Component.onCompleted: if (pli.naissante) reprendre(0, 0)
        }
        Ressort {
            id: fondu
            transition: "reveal"
            nature: "fondu"
            cible: pli.montre ? 1 : 0
            Component.onCompleted: if (pli.naissante) reprendre(0, 0)
        }
    }

    // Appareils — les appareils d'un sens, une rangée cliquable chacun, dans l'ordre de l'état ; un GroupeClavier, donc
    // un seul arrêt de tabulation. Le modèle est un ScriptModel : un appareil qui paraît ou part ajoute ou ôte sa seule
    // rangée, les autres restent construites.
    // Entrées : noeuds, les PwNode ; actif, le défaut courant ; entree, vrai pour les micros.
    // Sortie : signal choisi(n).
    // Erreurs : aucune. Dépendances : GroupeClavier, Ligne, ScriptModel, audio.js (libelle, iconeAppareil,
    // natureAppareil), Theme (color).
    component Appareils: GroupeClavier {
        id: appareils

        property var noeuds: []
        property var actif: null
        property bool entree: false
        signal choisi(var n)

        Layout.fillWidth: true
        implicitHeight: colonneAppareils.implicitHeight

        ColumnLayout {
            id: colonneAppareils
            width: appareils.width
            spacing: 0
            Repeater {
                model: ScriptModel { values: appareils.noeuds }
                delegate: Ligne {
                    required property var modelData
                    required property int index
                    readonly property bool enService: modelData === appareils.actif
                    objectName: "appareil"
                    filet: index > 0
                    icone: Audio.iconeAppareil(modelData, appareils.entree)
                    iconeActive: enService
                    libelle: Audio.libelle(modelData)
                    aide: Audio.natureAppareil(modelData, appareils.entree)
                    moyen: enService
                    couleurLibelle: (enService ? Theme.color?.textEmphasis : Theme.color?.textPrimary) ?? "transparent"
                    cliquable: true
                    bordABord: true
                    onClique: appareils.choisi(modelData)
                }
            }
        }
    }

    // SectionAppareils — section « Sortie » ou « Micro » : son titre, rouge et suffixé quand le défaut est coupé, puis
    // sa carte, la rangée « Volume » et les appareils. Elle disparaît au ressort sans appareil (Apparition).
    // Entrées : titre, titreCoupe, les deux titres ; coupe, la sourdine du défaut ; volume, de 0 à 100 ; noeuds, actif
    // et entree, voir Appareils ; bande, la position de la bande de la jauge ; nomJauge, l'objectName de la jauge.
    // Sorties : signaux regle(pourcent), basculer() et choisi(n) ; jauge, carte, ligneVolume.
    // Erreurs : aucune. Dépendances : Apparition, TitreSection, Groupe, Ligne, ZoneCurseur, JaugeVolume, Separateur,
    // Texte, ColorSpring, Appareils, Barre/icones.js (iconeAudio, iconeMicro).
    component SectionAppareils: Apparition {
        id: section

        property string titre
        property string titreCoupe
        property bool coupe: false
        property int volume: 0
        property var noeuds: []
        property var actif: null
        property bool entree: false
        property real bande: -1
        property string nomJauge
        readonly property alias jauge: jauge
        readonly property alias carte: carte
        readonly property alias ligneVolume: ligneVolume
        signal regle(int pourcent)
        signal basculer()
        signal choisi(var n)

        montre: noeuds.length > 0

        TitreSection {
            objectName: "titre"
            text: section.coupe ? section.titreCoupe : section.titre
            color: teinteTitre.value
            ColorSpring {
                id: teinteTitre
                target: (section.coupe ? Theme.color?.error : Theme.color?.accentStandalone) ?? "transparent"
            }
        }
        Groupe {
            id: carte
            width: section.width
            // Sans garde : les rangées des appareils touchent les bords de la carte, que leur plaque couvre en entier.
            garde: 0

            Ligne {
                id: ligneVolume
                filet: false
                libelle: qsTr("Volume")
                Row {
                    spacing: Theme.space?.scale[2] ?? 0
                    // Contrôle isolé : sa zone porte la plaque du curseur, au survol comme au focus clavier (L2-73).
                    ZoneCurseur {
                        anchors.verticalCenter: parent.verticalCenter
                        JaugeVolume {
                            id: jauge
                            objectName: section.nomJauge
                            volume: section.volume
                            coupe: section.coupe
                            niveau: section.bande
                            icone: section.entree ? Icones.iconeMicro(coupe)
                                : Icones.iconeAudio(true, coupe, Math.round(value))
                            onRegle: pourcent => section.regle(pourcent)
                            onIconeCliquee: section.basculer()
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
            // Filet sous la rangée « Volume », qui n'a pas de médaillon : il part du bord du texte (bible, « Rangées de
            // liste ») ; ceux des appareils partent de la colonne du texte.
            Separateur {
                Layout.fillWidth: true
                retraitGauche: Theme.space?.scale[2] ?? 0
                retraitDroit: Theme.space?.scale[3] ?? 0
            }
            Appareils {
                objectName: section.entree ? "entrees" : "sorties"
                noeuds: section.noeuds
                actif: section.actif
                entree: section.entree
                onChoisi: n => section.choisi(n)
            }
        }
    }

    // Écoutes des défauts : page montrée, écoutes permises, défaut audible (une jauge coupée n'a pas de bande).
    Niveau { id: niveauSortie; noeud: page.etat.sortie; actif: page.ecoutes && !page.etat.muet }
    Niveau { id: niveauMicro; noeud: page.etat.entree; actif: page.ecoutes && !page.etat.micMuet }

    // Liste vivante des flux de lecture, figée tant que le pointeur survole la carte des applications.
    EtatFlux {
        id: etatFlux
        noeuds: page.noeudsFlux
        lier: page.lierFlux
        fige: survolApplis.hovered
    }
    Connections {
        target: etatFlux.modele
        function onDataChanged() { page._tour++ }
        function onRowsMoved() { page._tour++ }
    }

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

        SectionAppareils {
            id: sectionSortie
            width: parent.width
            titre: qsTr("Sortie")
            titreCoupe: qsTr("Sortie · son coupé")
            nomJauge: "jaugeSortie"
            coupe: page.etat.muet
            volume: page.etat.volume
            noeuds: page.etat.sorties
            actif: page.etat.sortie
            bande: page.bande(niveauSortie)
            onRegle: pourcent => page.geste(() => page.etat.reglerVolume(pourcent))
            onBasculer: page.geste(() => page.etat.basculerSon())
            onChoisi: n => page.geste(() => page.etat.choisirSortie(n))
        }

        SectionAppareils {
            id: sectionMicro
            width: parent.width
            titre: qsTr("Micro")
            titreCoupe: qsTr("Micro · coupé")
            nomJauge: "jaugeMicro"
            entree: true
            coupe: page.etat.micMuet
            volume: page.etat.niveauMicro
            noeuds: page.etat.entrees
            actif: page.etat.entree
            bande: page.bande(niveauMicro)
            onRegle: pourcent => page.geste(() => page.etat.reglerMicro(pourcent))
            onBasculer: page.geste(() => page.etat.basculerMicro())
            onChoisi: n => page.geste(() => page.etat.choisirEntree(n))
        }

        TitreSection { objectName: "titre"; text: qsTr("Applications") }
        Groupe {
            id: carteApplications
            objectName: "applications"
            width: parent.width
            // Sans garde : les rangées touchent les bords de la carte, que leur plaque du curseur couvre en entier.
            garde: 0

            // Survol de la carte : il fige l'ordre des rangées et garde en place, inerte, celle d'un flux parti.
            HoverHandler { id: survolApplis }

            // Les jauges des flux et « Afficher… » forment un GroupeClavier : un seul arrêt de tabulation (L2-32).
            GroupeClavier {
                id: groupeApplications
                objectName: "groupeApplications"
                Layout.fillWidth: true
                implicitHeight: colonneApplications.implicitHeight

                ColumnLayout {
                    id: colonneApplications
                    width: groupeApplications.width
                    spacing: 0

                    Repeater {
                        id: flux
                        model: etatFlux.modele
                        delegate: Pli {
                            id: pli
                            required property int index
                            required property string cle
                            required property bool inerte
                            required property bool part
                            required property string nom
                            required property string aide
                            required property url image
                            required property bool initiale
                            readonly property var noeud: etatFlux.noeud(cle)
                            // Rang parmi les lignes non parties : il décide si la rangée tient sous la limite.
                            readonly property int rang: page.restantes.indexOf(cle)
                            readonly property alias rangee: rangee
                            readonly property alias niveau: niveau

                            naissante: !initiale
                            montre: rang >= 0 && (page.tous || page.autres === 0 || rang < page.limite)
                            // Repliée, la ligne d'un flux parti quitte le modèle, au tour suivant de la boucle.
                            onReplie: if (part) {
                                const c = cle
                                Qt.callLater(() => etatFlux.retirer(c))
                            }

                            // Écoute du flux : page montrée, écoutes permises, rangée montrée et vivante, flux audible.
                            Niveau {
                                id: niveau
                                visible: false
                                noeud: pli.noeud
                                actif: page.ecoutes && pli.montre && !pli.inerte && !rangee.coupee
                            }
                            RangeeFlux {
                                id: rangee
                                width: pli.width
                                filet: pli.index > 0
                                noeud: pli.noeud
                                libelle: pli.nom
                                aide: pli.aide
                                image: pli.image
                                inerte: pli.inerte
                                etat: page.etat
                                bande: page.bande(niveau)
                            }
                        }
                    }

                    Pli {
                        id: plus
                        montre: page.autres > 0
                        Ligne {
                            id: lignePlus
                            objectName: "plus"
                            width: plus.width
                            tete: Component { Item { implicitWidth: Theme.reglages?.medallion ?? 0 } }
                            libelle: page.tous ? qsTr("Réduire la liste")
                                : qsTr("Afficher les %1 autres…").arg(page.autres)
                            couleurLibelle: Theme.color?.textSecondary ?? "transparent"
                            cliquable: true
                            bordABord: true
                            onClique: page.tous = !page.tous
                            Icone {
                                nom: "go-next"
                                rotation: pivot.value
                                taille: Theme.icons?.sizes.dense ?? 0
                                couleur: lignePlus.encreTertiaire
                                Ressort { id: pivot; transition: "reveal"; cible: page.tous ? 90 : 0 }
                            }
                        }
                    }
                }
            }

            Pli {
                id: vide
                montre: page.restantes.length === 0
                Ligne {
                    id: ligneVide
                    objectName: "vide"
                    width: vide.width
                    filet: false
                    libelle: qsTr("Aucune application ne joue de son.")
                    couleurLibelle: Theme.color?.textSecondary ?? "transparent"
                }
            }
        }
    }
}
