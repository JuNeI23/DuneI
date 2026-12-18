import QtQuick
import "Theme"
import "Composants"

// PageComposants — page « Composants » de la planche de contrôle : la bibliothèque du module Composants rendue
// dans ses états, pour la juger à l'écran (conception des composants, § 9).
// Rôle : pour chaque primitive et chaque contrôle, une grille d'exemplaires figés dans leurs états (repos, sous le
// curseur, pressé sous le curseur, désactivé et, pour un contrôle qui s'allume, allumé sur la plaque du curseur,
// croisés avec la sélection ou l'allumage quand le contrôle en a un) à côté d'un exemplaire vivant qu'on manipule ;
// deux panneaux identiques, dont l'un porte dnInactive, pour juger le modificateur inactive et l'accent muet ; deux
// boutons qui ouvrent un overlay de chaque famille. Les états figés ne passent par aucune valeur de design :
// Etat.forcer remplace l'interaction lue, la sélection s'écrit dans l'Etat de l'exemplaire, le curseur est pris dans
// l'arbitre propre de chaque case (VueCurseur, un seul porteur par case), la plaque neutre d'un contrôle isolé est
// une ZoneCurseur montrée sous le curseur, et désactivé est un vrai enabled faux. Aucun anneau de focus n'existe plus
// (L2-73) : le curseur, à la souris comme au clavier, est la plaque. Mise en page : la page prend la largeur qu'on lui
// donne et ses rangées passent à la ligne (Flow), si bien qu'elle tient sans défilement horizontal dans une fenêtre
// tuilée d'environ 750 pixels de large, et s'étale côte à côte dans une fenêtre plus large.
// Entrées : largeur, largeur offerte à la page en pixels logiques (la fenêtre moins ses marges) ; la page lit
// Theme, déjà prêt quand la planche la construit.
// Sorties : la page, une Surface surfaceWindow de la largeur offerte, haute de son contenu et de son retrait ;
// la fenêtre la fait défiler verticalement.
// Erreurs : aucune ; une icône absente du thème laisse sa place vide ; une largeur plus étroite que le plus
// large bloc (une grille d'états) laisse ce bloc déborder.
// Dépendances : Theme (space, radius, density, typo, color), module Composants (Surface, Texte, Icone, Bouton, Bascule,
// Case, Radio, Interrupteur, Onglet, Onglets, Curseur, Jauge, Champ, Pastilles, Compteur, Deroulant, Recherche, ChampSecret,
// Activite, Depliable, Infobulle, Liste, Rangee, Separateur, Progression, ZoneCurseur, VueCurseur, Etat, Overlay,
// BarreDefilement). Le menu
// du déroulant vivant ne s'ouvre, lui aussi, qu'à la main, comme l'infobulle, au survol. Les overlays ne s'ouvrent qu'à
// la demande de Nicolas, par leurs boutons : l'attention prend le clavier en exclusif.
Surface {
    id: page

    property real largeur
    // Largeur commune des listes de la page, multiple de l'échelle d'espacement.
    readonly property real largeurListe: 4 * Theme.space.scale[7]

    // La page est une fenêtre : son fond au rôle surfaceWindow est celui que les composants supposent à la
    // racine, alors que le fond de la planche est au niveau du bureau (e0), où le champ, enfoncé à ce même
    // niveau, ne se verrait pas.
    role: "surfaceWindow"
    radius: Theme.radius.window
    // Arbitre du curseur de la page : un seul porteur parmi les exemplaires vivants, comme dans une fenêtre réelle ;
    // chaque case figée d'une Grille a le sien.
    property VueCurseur dnVue: VueCurseur {}
    implicitWidth: largeur
    implicitHeight: colonne.implicitHeight + 2 * Theme.space.blockGap

    // Legende — texte secondaire en petite taille, pour les libellés de la page.
    // Entrées : text, et color pour remplacer la couleur secondaire. Sortie : texte. Erreurs : aucune.
    // Dépendances : Texte, Theme (color).
    component Legende: Texte {
        echelon: 1
        color: Theme.color.textSecondary
    }

    // Titre — titre d'une section de la page. Entrées : text. Sortie : texte. Erreurs : aucune.
    // Dépendances : Texte.
    component Titre: Texte {
        echelon: 4
        moyen: true
    }

    // VueDefilante — vue de démonstration de la barre de défilement (L2-33) : trente lignes dans un cadre plus court
    // qu'elles, et sa barre posée au bord droit du cadre, puis une légende.
    // Entrées : libelle, texte de la légende ; saisie et forcee, passés à la barre. Sortie : colonne du cadre et de sa
    // légende. Erreurs : aucune. Dépendances : Theme (space), Texte, Legende, BarreDefilement.
    component VueDefilante: Column {
        property alias libelle: legende.text
        property alias saisie: barreVue.saisie
        property alias forcee: barreVue.forcee

        spacing: Theme.space.scale[1]

        Item {
            width: 4 * Theme.space.scale[6]
            height: 3 * Theme.space.scale[6]
            clip: true

            Flickable {
                id: vueDemo
                anchors.fill: parent
                contentHeight: lignes.height

                Column {
                    id: lignes
                    Repeater {
                        model: 30
                        Texte { required property int index; text: "Ligne " + (index + 1) }
                    }
                }
            }

            BarreDefilement {
                id: barreVue
                vue: vueDemo
                anchors { right: parent.right; top: parent.top; bottom: parent.bottom }
            }
        }

        Legende { id: legende }
    }

    // Grille — section d'un contrôle : ses exemplaires figés dans chaque état, puis un exemplaire vivant.
    // Rôle : charge le modèle une fois par case, une ligne par état (une interaction, ou « plaque ») et une
    // colonne par variante (décoché, coché, sélection…), et fige chaque exemplaire par force(). Chaque case porte
    // son arbitre du curseur (VueCurseur) : l'état « sous le curseur » y donne le curseur à l'exemplaire, qui
    // montre alors la marque P2 (plaque neutre K2, icône à l'accent, L2-32) ; la ligne « plaque » enveloppe
    // l'exemplaire d'une ZoneCurseur sous le curseur, pour juger un contrôle allumé sur la plaque neutre, qui garde son
    // accent. Les états sont
    // en lignes pour que la grille reste étroite ; l'exemplaire vivant, précédé d'un filet vertical, passe sous
    // la grille quand la largeur manque. Ce composant en ligne ne lit rien hors de lui : il ne partage pas la
    // portée de la page ; sa largeur est celle de son parent.
    // Entrées : titre ; modele, composant du contrôle, porteur d'etat ; variantes, liste de {libelle,
    //           proprietes, selection}, où proprietes s'affecte à l'exemplaire et selection (« oui », ou « neutre »
    //           pour la sélection neutre d'une colonne de navigation) le sélectionne dans son Etat ; etats, clés
    //           d'interaction ("rest", "hover", "pressed", "disabled") et "plaque" ; l'exemplaire vivant, enfant
    //           déclaré.
    // Sortie : colonne titrée. Erreurs : aucune ; une clé de proprietes inconnue du contrôle lève une erreur
    //          au journal, si bien que les variantes ne nomment que des propriétés du contrôle.
    // Dépendances : Etat (forcer, selectionne, selectionNeutre), VueCurseur, ZoneCurseur, Separateur, Legende,
    //               Titre.
    component Grille: Column {
        id: grille

        property alias titre: entete.text
        property Component modele
        property var variantes: [{ libelle: "exemplaire" }]
        property var etats: ["rest", "hover", "pressed", "disabled"]
        default property alias vivant: zoneVivante.data
        readonly property var noms: ({ rest: "repos", hover: "sous le curseur", pressed: "pressé sous le curseur",
                                       disabled: "désactivé", plaque: "sur la plaque" })
        // Cases de la grille, ligne après ligne : l'en-tête des variantes, puis pour chaque état son libellé et
        // un exemplaire par variante. Aucun libellé n'est vide : Grid saute les éléments de taille nulle, ce
        // qui décalerait les cases suivantes.
        readonly property var cases: [{ texte: "état" }].concat(
            variantes.map(v => ({ texte: v.libelle })),
            ...etats.map(e => [{ texte: noms[e] ?? e }].concat(variantes.map(v => ({ variante: v, etat: e })))))

        // force — fige un exemplaire de la grille dans l'état de sa case, sans geste ni valeur de design.
        // Entrées : item, l'exemplaire chargé ; variante, {libelle, proprietes, selection} ; etat, "rest",
        //           "hover", "pressed" ou "disabled" ; vue, l'arbitre du curseur de la case ; porteur, l'élément qui
        //           prend le curseur, par défaut le contrôle observé par l'Etat de l'exemplaire.
        // Sortie : aucune ; l'exemplaire est modifié en place, ses liaisons d'état remplacées par des valeurs.
        // Un survol ou une pression se donnent toujours sous le curseur : l'exemplaire le prend dans la vue.
        // Erreurs : aucune hors celle d'une propriété inconnue (voir l'en-tête de Grille).
        // Dépendances : Etat (forcer, controle), VueCurseur (prendre).
        function force(item, variante, etat, vue, porteur) {
            for (const cle in variante.proprietes ?? {}) item[cle] = variante.proprietes[cle]
            if (variante.selection) {
                item.etat.selectionne = true
                item.etat.selectionNeutre = variante.selection === "neutre"
            }
            if (etat === "disabled") item.enabled = false
            else if (etat !== "rest") {
                item.etat.forcer = etat
                vue.prendre(porteur ?? item.etat.controle)
            }
        }

        width: parent ? parent.width : implicitWidth
        spacing: Theme.space.sectionGap

        Titre { id: entete }

        Flow {
            width: grille.width
            spacing: Theme.space.blockGap

            Grid {
                id: tableau
                columns: grille.variantes.length + 1
                columnSpacing: Theme.space.sectionGap
                rowSpacing: Theme.space.scale[1]
                verticalItemAlignment: Grid.AlignVCenter

                Repeater {
                    model: grille.cases

                    // Une case : son arbitre du curseur, puis l'exemplaire (enveloppé sur la ligne « plaque ») ou un libellé.
                    Loader {
                        id: cellule
                        required property var modelData
                        property VueCurseur dnVue: VueCurseur {}
                        sourceComponent: !modelData.variante ? etiquette
                            : modelData.etat === "plaque" ? enveloppe : grille.modele
                        onLoaded: {
                            if (!modelData.variante) item.text = modelData.texte
                            else if (modelData.etat === "plaque") {
                                item.etat.forcer = "hover"
                                grille.force(item.exemplaire, modelData.variante, "hover", dnVue, item)
                            } else grille.force(item, modelData.variante, modelData.etat, dnVue)
                        }
                    }
                }
            }

            // Passé à la ligne sous la grille (y non nul), l'exemplaire vivant n'a plus la grille à côté de lui :
            // son filet se borne alors à sa propre hauteur.
            Row {
                id: rangeeVivante
                spacing: Theme.space.blockGap

                Separateur {
                    vertical: true
                    height: rangeeVivante.y > 0 ? colonneVivante.height : Math.max(tableau.height, colonneVivante.height)
                }

                Column {
                    id: colonneVivante
                    spacing: Theme.space.scale[1]
                    Legende { text: "vivant" }

                    Column {
                        id: zoneVivante
                        spacing: Theme.space.scale[1]
                    }
                }
            }
        }

        Component { id: etiquette; Legende {} }

        // Enveloppe — ZoneCurseur sous le curseur autour d'un exemplaire du modèle, pour la ligne « plaque ».
        // Entrées : le modèle de la grille. Sortie : exemplaire, le contrôle chargé. Erreurs : aucune.
        // Dépendances : ZoneCurseur, grille (modele).
        Component {
            id: enveloppe
            ZoneCurseur {
                readonly property Item exemplaire: charge.item
                Loader { id: charge; sourceComponent: grille.modele }
            }
        }
    }

    // OngletEnBarre — barre Onglets de deux segments, dont le premier tient lieu d'exemplaire dans une Grille.
    // Rôle : un segment ne se juge que sur sa piste ; cette barre expose l'Etat de son premier segment, pour que
    // Grille.force agisse sur lui. currentIndex choisit le segment coché (le premier par défaut) ;
    // enabled faux désactive les deux.
    // Entrées : currentIndex, enabled et le reste de l'API d'Onglets. Sorties : etat, l'Etat du premier segment.
    // Erreurs : aucune. Dépendances : Onglets, Onglet.
    component OngletEnBarre: Onglets {
        readonly property alias etat: segment.etat

        Onglet { id: segment; text: "Onglet" }
        Onglet { text: "Autre" }
    }

    // CompteurEnGrille — Compteur de 0 à 10 dont le demi-bouton haut tient lieu d'exemplaire dans une Grille.
    // Rôle : les états d'un compteur se lisent sur son stepper ; ce porteur expose l'Etat du demi-bouton haut,
    // pour que Grille.force y fige le survol et la pression. enabled faux désactive tout le compteur.
    // Entrées : value, la valeur ; enabled. Sorties : etat, l'Etat du demi-bouton haut. Erreurs : aucune. Dépendances : Compteur.
    component CompteurEnGrille: Item {
        readonly property Etat etat: compteur.etatHaut
        property alias value: compteur.value

        implicitWidth: compteur.implicitWidth
        implicitHeight: compteur.implicitHeight

        Compteur { id: compteur; from: 0; to: 10 }
    }

    // PanneauEssai — panneau de contrôles courants, pour comparer deux panneaux identiques dont l'un porte
    // dnInactive : accents en activeMuted, contenu ni terni ni estompé. Ses
    // contrôles sont rangés sur quatre lignes courtes, pour que deux panneaux tiennent côte à côte dès que la
    // fenêtre s'élargit un peu.
    // Entrées : titre ; dnInactive, le modificateur, faux par défaut. Sortie : surface surfacePanel.
    // Erreurs : aucune. Dépendances : Surface, Case, Interrupteur, Curseur, Onglets, Onglet, Bouton, Bascule, Champ,
    // Pastilles, Compteur, Deroulant, Progression, Liste, Rangee, Texte.
    component PanneauEssai: Surface {
        id: panneau

        property string titre

        role: "surfacePanel"
        radius: Theme.radius.panel
        implicitWidth: contenuPanneau.implicitWidth + 2 * Theme.space.panelPadding
        implicitHeight: contenuPanneau.implicitHeight + 2 * Theme.space.panelPadding

        Column {
            id: contenuPanneau
            x: Theme.space.panelPadding
            y: Theme.space.panelPadding
            spacing: Theme.space.sectionGap

            Texte { text: panneau.titre; moyen: true }

            Row {
                spacing: Theme.space.sectionGap
                Case { text: "Case"; checked: true }
                Radio { text: "Radio"; checked: true }
                Interrupteur { text: "Interrupteur"; checked: true }
            }

            Row {
                spacing: Theme.space.sectionGap
                Curseur { value: 0.6 }
                Progression { anchors.verticalCenter: parent.verticalCenter; valeur: 0.6 }
            }

            Row {
                spacing: Theme.space.sectionGap
                Onglets {
                    Onglet { text: "Premier" }
                    Onglet { text: "Second" }
                }
                Bouton { text: "Bouton" }
                Bascule { icone: "network-wireless"; checked: true }
            }

            Champ { text: "Texte saisi" }

            Row {
                spacing: Theme.space.sectionGap
                Pastilles { anchors.verticalCenter: parent.verticalCenter }
                Compteur { from: 0; to: 10; value: 4 }
                Deroulant { model: ["Premier choix", "Second choix"] }
            }

            Liste {
                width: 3 * Theme.space.scale[7]
                height: count * Theme.density.rowHeight
                model: ["Première rangée", "Deuxième rangée", "Troisième rangée"]
                delegate: Rangee { required property string modelData; text: modelData }
            }
        }
    }

    Column {
        id: colonne
        x: Theme.space.blockGap
        y: Theme.space.blockGap
        width: page.width - 2 * Theme.space.blockGap
        spacing: Theme.space.blockGap

        // En-tête : les deux overlays.
        Column {
            width: colonne.width
            spacing: Theme.space.scale[1]

            Flow {
                width: colonne.width
                spacing: Theme.space.sectionGap

                Bouton {
                    text: "Ouvrir une attention"
                    onClicked: attention.ouvert = true
                }

                // Ouvert à la souris, le menu ne donne pas le curseur à sa rangée courante (voir menu).
                Bouton {
                    id: boutonMenu
                    text: "Ouvrir un menu"
                    onClicked: {
                        menu.alaSouris = !visualFocus
                        menu.ouvert = true
                    }
                }
            }

            Legende {
                width: colonne.width
                wrapMode: Text.WordWrap
                text: "Chaque grille fige un contrôle dans ses états ; à côté, un exemplaire vivant à manipuler."
            }
        }

        // Overlay d'attention : un champ et deux boutons, qui la ferment ; Échap et un clic sur le voile aussi.
        Overlay {
            id: attention
            famille: "attention"

            Column {
                spacing: Theme.space.sectionGap

                Texte { text: "Une attention"; moyen: true }
                Champ { focus: true; placeholderText: "Saisir un texte" }

                Row {
                    anchors.right: parent.right
                    spacing: Theme.space.scale[1]
                    Bouton { text: "Annuler"; onClicked: attention.ouvert = false }
                    Bouton { text: "Valider"; onClicked: attention.ouvert = false }
                }
            }
        }

        // Overlay contextuel : un menu de quatre rangées ancré sous son bouton, dont la sélection suit le pointeur
        // comme dans un menu de macOS, comme dans toute Liste. alaSouris retient que le menu a été ouvert à la
        // souris : la liste reçoit alors le focus sans donner le curseur à sa rangée courante, le temps que
        // Liste passe focusClavier à vrai à l'arrivée du focus et que la page le repasse à faux juste après.
        Overlay {
            id: menu

            property bool alaSouris: false

            famille: "contextuel"
            ancre: boutonMenu

            Liste {
                id: listeMenu
                focus: true
                implicitWidth: 3 * Theme.space.scale[7]
                implicitHeight: count * Theme.density.rowHeight
                model: [
                    { texte: "Ouvrir", icone: "document-open" },
                    { texte: "Renommer", icone: "document-edit" },
                    { texte: "Copier", icone: "edit-copy" },
                    { texte: "Supprimer", icone: "user-trash" }
                ]
                delegate: Rangee {
                    required property var modelData
                    text: modelData.texte
                    icone: modelData.icone
                    onActive: menu.ouvert = false
                }
                onActiveFocusChanged: if (activeFocus && menu.alaSouris) Qt.callLater(() => listeMenu.focusClavier = false)
            }
        }

        // Primitives : surfaces et cran des contrôles, texte, icônes, séparateur, progression.
        Column {
            width: colonne.width
            spacing: Theme.space.sectionGap

            Titre { text: "Primitives" }

            Flow {
                width: colonne.width
                spacing: Theme.space.blockGap

                Column {
                    spacing: Theme.space.scale[1]
                    Legende { text: "Surface et cran des contrôles" }

                    Row {
                        spacing: Theme.space.sectionGap

                        Repeater {
                            model: ["surfaceWindow", "surfacePanel", "surfaceRaised"]

                            Surface {
                                id: tuile
                                required property string modelData
                                role: modelData
                                radius: Theme.radius.panel
                                implicitWidth: contenuTuile.implicitWidth + 2 * Theme.space.panelPadding
                                implicitHeight: contenuTuile.implicitHeight + 2 * Theme.space.panelPadding

                                Column {
                                    id: contenuTuile
                                    x: Theme.space.panelPadding
                                    y: Theme.space.panelPadding
                                    spacing: Theme.space.scale[1]
                                    Texte { text: tuile.role + " (" + tuile.elevation + ")" }
                                    Bouton { id: boutonTuile; text: "Bouton" }
                                    Legende { text: "contrôle : " + boutonTuile.etat.role }
                                }
                            }
                        }
                    }
                }

                Column {
                    spacing: Theme.space.scale[1]
                    Legende { text: "Texte, régulier et moyen" }

                    Repeater {
                        model: Theme.typo.scale.length

                        Row {
                            required property int index
                            spacing: Theme.space.sectionGap
                            Texte { echelon: parent.index; text: "Échelon " + parent.index + ", " + Theme.typo.scale[parent.index] + " px" }
                            Texte { echelon: parent.index; moyen: true; text: "moyen" }
                        }
                    }
                }

                Column {
                    spacing: Theme.space.sectionGap

                    Column {
                        spacing: Theme.space.scale[1]
                        Legende { text: "Icônes (thème DuneI)" }

                        Row {
                            spacing: Theme.space.sectionGap

                            Repeater {
                                model: [
                                    { nom: "non-starred", pleine: false, libelle: "non-starred" },
                                    { nom: "starred", pleine: false, libelle: "starred" },
                                    { nom: "starred", pleine: true, libelle: "starred, pleine" },
                                    { nom: "object-select", pleine: false, libelle: "object-select" }
                                ]

                                Column {
                                    required property var modelData
                                    spacing: Theme.space.scale[0]
                                    Icone { nom: parent.modelData.nom; pleine: parent.modelData.pleine }
                                    Legende { text: parent.modelData.libelle }
                                }
                            }
                        }
                    }

                    Column {
                        spacing: Theme.space.scale[1]
                        Legende { text: "Séparateur, horizontal et vertical" }
                        Separateur { width: page.largeurListe }

                        Row {
                            spacing: Theme.space.sectionGap
                            Legende { text: "avant" }
                            Separateur { vertical: true; height: Theme.density.rowHeight }
                            Legende { text: "après" }
                        }
                    }

                    Column {
                        spacing: Theme.space.scale[1]
                        Legende { text: "Progression : 0, 35 % et 100 %" }

                        Repeater {
                            model: [0, 0.35, 1]
                            Progression { required property real modelData; valeur: modelData }
                        }
                    }
                }
            }
        }

        Grille {
            titre: "Bouton"
            variantes: [{ libelle: "texte" }, { libelle: "icône et texte", proprietes: { icone: "document-save" } },
                        { libelle: "plat", proprietes: { plat: true } },
                        { libelle: "danger", proprietes: { danger: true } },
                        { libelle: "plat danger", proprietes: { plat: true, danger: true } }]
            etats: ["rest", "hover", "pressed", "disabled", "plaque"]
            modele: Component { Bouton { text: "Valider" } }
            Bouton { text: "Valider"; icone: "document-save" }
        }

        Grille {
            titre: "Case"
            variantes: [{ libelle: "décochée" }, { libelle: "cochée", proprietes: { checked: true } }]
            etats: ["rest", "hover", "pressed", "disabled", "plaque"]
            modele: Component { Case { text: "Option" } }
            Case { text: "Option" }
        }

        // L'exemplaire vivant est un groupe de trois radios : partageant le même parent, ils sont exclusifs.
        Grille {
            titre: "Radio"
            variantes: [{ libelle: "décoché" }, { libelle: "coché", proprietes: { checked: true } }]
            etats: ["rest", "hover", "pressed", "disabled", "plaque"]
            modele: Component { Radio { text: "Option" } }
            Radio { text: "Premier"; checked: true }
            Radio { text: "Deuxième" }
            Radio { text: "Troisième" }
        }

        Grille {
            titre: "Interrupteur"
            variantes: [{ libelle: "éteint" }, { libelle: "allumé", proprietes: { checked: true } }]
            etats: ["rest", "hover", "pressed", "disabled", "plaque"]
            modele: Component { Interrupteur { text: "Option" } }
            Interrupteur { text: "Option" }
        }

        // Les onglets se jugent dans leur barre : chaque exemplaire est une barre de deux segments, dont le premier
        // porte l'état de la case (OngletEnBarre).
        Grille {
            titre: "Onglets"
            variantes: [
                { libelle: "non coché", proprietes: { currentIndex: 1 } },
                { libelle: "coché", selection: "oui" }
            ]
            modele: Component { OngletEnBarre {} }

            Onglets {
                Onglet { text: "Premier" }
                Onglet { text: "Second" }
                Onglet { text: "Troisième" }
            }
        }

        Grille {
            titre: "Curseur"
            variantes: [{ libelle: "valeur 0,5", proprietes: { value: 0.5 } }]
            etats: ["rest", "hover", "pressed", "disabled", "plaque"]
            modele: Component { Curseur {} }
            Curseur { value: 0.5 }
        }

        Grille {
            titre: "Jauge"
            variantes: [{ libelle: "valeur 0", proprietes: { value: 0, icone: "audio-volume-high" } },
                        { libelle: "valeur 0,5", proprietes: { value: 0.5, icone: "audio-volume-high" } }]
            etats: ["rest", "hover", "pressed", "disabled", "plaque"]
            modele: Component { Jauge {} }
            Jauge { value: 0.6; icone: "audio-volume-high" }
            Jauge { value: 0.3; icone: "display-brightness" }
        }

        Grille {
            titre: "Champ de saisie"
            variantes: [{ libelle: "vide" }, { libelle: "rempli", proprietes: { text: "Texte saisi" } }]
            // Le champ n'a ni anneau ni plaque : son curseur clignotant se juge sur le vivant.
            etats: ["rest", "hover", "disabled"]
            modele: Component { Champ { placeholderText: "Texte indicatif" } }
            Champ { placeholderText: "Texte indicatif" }
            Champ { text: "Texte saisi" }
        }

        // Les pastilles n'ont pas d'Etat : leurs états se figent par leurs propriétés (forcer, réservée à la planche,
        // inactif, reduireActif, orange), en une seule ligne : l'orange montre « détacher » pour une tuile et « tuiler »
        // pour une flottante (L2-42). Le vivant affiche le dernier signal émis.
        Grille {
            titre: "Pastilles de fenêtre"
            etats: ["rest"]
            variantes: [
                { libelle: "repos" },
                { libelle: "survol, tuile", proprietes: { forcer: "hover" } },
                { libelle: "survol, flottante", proprietes: { forcer: "hover", orange: "tuiler" } },
                { libelle: "pressé", proprietes: { forcer: "pressed" } },
                { libelle: "inactive", proprietes: { inactif: true } },
                { libelle: "orange désactivé", proprietes: { forcer: "hover", reduireActif: false } }
            ]
            modele: Component { Pastilles {} }

            Pastilles {
                onFermer: signalPastilles.text = "dernier signal : fermer"
                onReduire: signalPastilles.text = "dernier signal : bascule flottante"
                onAgrandir: signalPastilles.text = "dernier signal : agrandir"
            }
            Legende { id: signalPastilles; text: "dernier signal : aucun" }
        }

        // Le survol et la pression se figent sur le demi-bouton haut (CompteurEnGrille) ; à la borne haute, il est
        // désactivé.
        Grille {
            titre: "Compteur"
            variantes: [{ libelle: "valeur 5", proprietes: { value: 5 } },
                        { libelle: "borne haute", proprietes: { value: 10 } }]
            modele: Component { CompteurEnGrille {} }
            Compteur { from: 0; to: 10; value: 3 }
            Compteur { from: 0; to: 100; value: 42; editable: true }
        }

        // Le menu du déroulant vivant ne s'ouvre qu'à la main, comme les overlays de l'en-tête.
        Grille {
            titre: "Menu déroulant"
            variantes: [{ libelle: "valeur" }]
            modele: Component { Deroulant { model: ["Automatique", "Clair", "Sombre"] } }

            Deroulant {
                model: ["Automatique", "Clair", "Sombre"]
                onActivated: (index) => choixDeroulant.text = "activé : " + model[index]
            }
            Legende { id: choixDeroulant; text: "activé : aucun" }
        }

        Grille {
            titre: "Champ de recherche"
            variantes: [{ libelle: "vide" }, { libelle: "rempli", proprietes: { text: "Planche" } }]
            // Comme le champ : ni anneau ni plaque, le curseur clignotant se juge sur le vivant.
            etats: ["rest", "hover", "disabled"]
            modele: Component { Recherche {} }
            Recherche {}
        }

        Grille {
            titre: "Champ secret"
            variantes: [{ libelle: "vide" }, { libelle: "masqué", proprietes: { text: "Planche" } },
                        { libelle: "révélé", proprietes: { text: "Planche", revele: true } }]
            // Comme le champ : ni anneau ni plaque ; l'œil bascule la révélation sur le vivant.
            etats: ["rest", "hover", "disabled"]
            modele: Component { ChampSecret { placeholderText: "Mot de passe" } }
            ChampSecret { placeholderText: "Mot de passe" }
        }

        // L'indicateur n'a ni état ni focus : une seule ligne, arrêté au début de son cycle puis figé à mi-cycle
        // (phase 0,5). Au repos, la page ne doit rien coûter (D80) : le vivant, arrêté par défaut, se met en marche
        // par son interrupteur.
        Grille {
            titre: "Indicateur d'activité"
            etats: ["rest"]
            variantes: [{ libelle: "arrêté", proprietes: { running: false } },
                        { libelle: "mi-cycle", proprietes: { running: false, phase: 0.5 } }]
            modele: Component { Activite {} }

            Row {
                spacing: Theme.space.scale[2]
                Activite { running: marcheActivite.checked; anchors.verticalCenter: parent.verticalCenter }
                Interrupteur { id: marcheActivite; text: "En marche" }
            }
        }

        // L'état de l'en-tête se fige par son Etat (etat) ; sous le curseur, la plaque neutre K2 le marque.
        Grille {
            titre: "Section dépliable"
            variantes: [{ libelle: "repliée" }, { libelle: "dépliée", proprietes: { ouvert: true } }]
            modele: Component {
                Depliable {
                    text: "Options avancées"
                    Legende { text: "Contenu de la section" }
                }
            }

            Depliable {
                text: "Options avancées"
                Case { text: "Afficher les fichiers cachés" }
                Interrupteur { text: "Aperçus" }
            }
        }

        // La bascule à glyphe du Centre de contrôle : éteinte, allumée, et chaque état ; le vivant en aligne trois,
        // à libellé, comme une rangée du Centre de contrôle.
        Grille {
            titre: "Bascule à glyphe"
            variantes: [{ libelle: "éteinte" }, { libelle: "allumée", proprietes: { checked: true } }]
            etats: ["rest", "hover", "pressed", "disabled", "plaque"]
            modele: Component { Bascule { icone: "network-wireless" } }

            Row {
                spacing: Theme.space.sectionGap
                Bascule { icone: "network-wireless"; text: "Wi-Fi"; checked: true }
                Bascule { icone: "bluetooth-active"; text: "Bluetooth" }
                Bascule { icone: "night-light"; text: "Nuit" }
            }
        }

        // L'infobulle ne se fige pas : elle paraît après delays.tooltip de survol continu du bouton qui la porte,
        // et se ferme quand le pointeur part ou au clic. Elle ne s'ouvre qu'à la main de Nicolas.
        Column {
            width: colonne.width
            spacing: Theme.space.sectionGap

            Titre { text: "Infobulle" }

            Row {
                spacing: Theme.space.scale[2]

                Bouton {
                    id: boutonBulle
                    text: "Survolez-moi"
                    Infobulle { cible: boutonBulle; texte: "Une aide brève sur ce bouton" }
                }

                Legende {
                    anchors.verticalCenter: parent.verticalCenter
                    text: "la bulle paraît après un survol continu, et se ferme au départ du pointeur ou au clic"
                }
            }
        }

        Grille {
            titre: "Rangée et liste"
            variantes: [
                { libelle: "non sélectionnée" },
                { libelle: "sélectionnée", selection: "oui" },
                { libelle: "sélectionnée, navigation", selection: "neutre" }
            ]
            // Sélectionnée hors du curseur, la rangée est neutre (sélectionné inactif) ; sous le curseur, la marque P2
            // la porte : plaque neutre K2 et icône à l'accent autonome (L2-32).
            modele: Component { Rangee { index: 0; width: 5 * Theme.space.scale[5]; text: "Rangée"; icone: "folder" } }

            Liste {
                width: page.largeurListe
                height: count * Theme.density.rowHeight
                model: [
                    { texte: "Dossier personnel", icone: "user-home" },
                    { texte: "Documents", icone: "folder-documents" },
                    { texte: "Téléchargements", icone: "folder-download" },
                    { texte: "Musique", icone: "folder-music" },
                    { texte: "Images", icone: "folder-pictures" },
                    { texte: "Corbeille", icone: "user-trash" }
                ]
                delegate: Rangee {
                    required property var modelData
                    text: modelData.texte
                    icone: modelData.icone
                }
            }
        }

        // Barre de défilement superposée (L2-33) : une barre complète vivante, qui paraît au défilement et s'élargit
        // sous le pointeur ; la même figée comme visée, piste comprise ; un témoin vivant, qui ne prend pas le pointeur.
        Column {
            width: colonne.width
            spacing: Theme.space.sectionGap

            Titre { text: "Barre de défilement" }

            Flow {
                width: colonne.width
                spacing: Theme.space.blockGap
                VueDefilante { saisie: true; libelle: "complète, vivante" }
                VueDefilante { saisie: true; forcee: true; libelle: "complète, visée" }
                VueDefilante { libelle: "témoin, vivant" }
            }
        }

        // Modificateur inactive : deux panneaux identiques ; le second porte dnInactive, et ses accents (case
        // cochée, radio coché, interrupteur, curseur, onglet actif, rangée sélectionnée) passent en activeMuted. Ils se
        // tiennent côte à côte quand la largeur le permet, l'un sous l'autre sinon.
        Column {
            width: colonne.width
            spacing: Theme.space.sectionGap

            Titre { text: "Modificateur inactive" }

            Flow {
                width: colonne.width
                spacing: Theme.space.blockGap
                PanneauEssai { titre: "Panneau actif" }
                PanneauEssai { titre: "Panneau sous dnInactive"; dnInactive: true }
            }
        }
    }
}
