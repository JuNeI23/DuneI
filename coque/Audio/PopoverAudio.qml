import QtQuick
import QtQuick.Layouts
import QtQuick.Templates as T
import "../Theme"
import "../Composants"
import "../Parametres"
import "audio.js" as Audio
import "../Barre/icones.js" as Icones

// PopoverAudio — popover du son, ancré sous l'indicateur audio de la barre (L2-12).
// Rôle : copie adaptée du popover Bluetooth (D107 : pas de base commune). Un Overlay contextuel dont le contenu est
// construit une fois pour toutes et que l'hôte des popovers montre ou cache, compact, carré, sur le verre de E3, sans
// contour ni bascule ronde dans l'en-tête (spec, décision 6). Il porte de haut en bas : « Son » et, en sous-titre, la
// sortie active et son volume (« Haut-parleurs · 50 % ») ou « Coupé » ; la jauge du volume ; la section « Sortie » et
// la liste des sorties ; la section « Micro », la jauge du niveau du micro et la liste des entrées ; puis, sous un
// filet,
// « Réglages du son… », qui ouvre Paramètres sur la page Son et ferme le popover (L2-66). Une jauge se règle au clic
// et
// au glisser, au centième, sans jamais toucher la sourdine ; un clic sur son icône coupe ou rétablit (seul moyen, avec
// F1, de rétablir le son : décision 4). Un clic sur une ligne en fait l'appareil par défaut. La ligne active n'a pas de
// coche : icône pleine à l'accent autonome, nom en gras au texte accentué ; les autres sont au texte secondaire, icône
// bold (décision 7). Coupé, le titre de section passe au rouge (« Sortie · son coupé », « Micro · coupé »), l'icône de
// la jauge et celle de l'appareil actif aussi, et le nom de ce dernier pâlit (décision 8). La largeur est fixe ; la
// hauteur suit les listes, qui gagnent ou perdent une ligne quand un appareil paraît ou disparaît. Popover de la barre
// (D108) : en ouvrir un autre le ferme ; il se ferme 1,5 s après le départ de la souris, sauf pendant le glisser d'une
// jauge (retenu). Pour l'hôte, le panneau offre fonduContenu, fonduDisque, disque (faux : aucune bascule ronde) et
// reinitialiser().
// Clavier (L2-32, bible, « Clavier ») : cinq arrêts de tabulation, dans l'ordre de lecture et en boucle : la jauge du
// volume, le groupe des sorties, la jauge du micro, le groupe des entrées (un GroupeClavier chacun, flèches haut et
// bas), puis le groupe des actions du pied (« Réglages du son… »). Sur une jauge,
// les flèches règlent le niveau au centième et Entrée ou Espace coupent ou rétablissent (l'icône n'a pas d'autre
// chemin au clavier) ; sur une rangée, Entrée et Espace font ce que fait le clic. Le curseur ne se montre que venu du
// clavier (visualFocus) ; les jauges, isolées sans plaque (recette de L2-73), n'en portent aucune.
// Entrées : ancre, l'indicateur de la barre ; ouvert, à affecter (voir Overlay) ; etat, la source de l'état et des
// actions, EtatAudio par défaut (la coque d'essai y met un factice).
// Sorties : ferme(), voir Overlay ; panneau, le contenu construit (null tant qu'il ne l'est pas, ou une fois détruit),
// lu par les essais ; fonduContenu, fonduDisque, disque, reinitialiser(), voir le panneau.
// Erreurs : aucune ; sans sortie ou sans entrée par défaut, le sous-titre est vide et aucune ligne n'est active. Un
// nœud qui ne peut devenir défaut (micro d'une prise sans fiche) garde sa ligne : la choisir ne change rien.
// Dépendances : QtQuick.Templates (Slider.SnapAlways), Overlay (famille contextuel), Jauge, ZoneCurseur, GroupeClavier,
// Rangee, Separateur, Texte, VueCurseur, Ressort, EtatParametres (ouvrir), Theme (density, space, color,
// material), EtatAudio, audio.js (libelle, iconeAppareil), Barre/icones.js (iconeAudio, iconeMicro).
// Cotes : celles du popover Bluetooth ; surface de 288 px, panneau de 70 * space.scale[0] (280), contenu à
// space.scale[2] (12) du bord, rangées de density.controlHeight plus space.scale[0] (32 px).
Overlay {
    id: popover

    property var etat: EtatAudio
    // Écrit par le panneau seul, à sa construction et à sa destruction (null avant la première et après la seconde).
    property Item panneau: null

    famille: "contextuel"
    exclusif: true
    fermeAuDepart: true
    retenu: panneau !== null && panneau.glisse

    // JaugeNiveau — jauge d'un niveau de 0 à 100, au pas du centième, dont la valeur suit le niveau par un ressort.
    // Rôle : un changement venu d'ailleurs (touche, application) fait glisser la partie remplie jusqu'au nouveau niveau
    // ;
    // pendant le glisser, le ressort ne s'applique pas et la poignée suit la souris.
    // Entrées : niveau, le niveau de l'état. Sorties : celles de Jauge (moved, iconeCliquee) ; poser(), qui pose la
    // valeur sur le niveau sans glissement. La jauge se pose dans une ZoneCurseur neutre (marque faux), qui la place
    // dans la colonne sans plaque du curseur (recette de L2-73). Erreurs : aucune. Dépendances : Jauge, Ressort.
    component JaugeNiveau: Jauge {
        id: jaugeNiveau
        property int niveau

        // poser — pose la valeur affichée sur sa cible, sans glissement. Entrées : aucune. Sortie : aucune.
        function poser(): void { suivi.poser() }

        from: 0
        to: 100
        stepSize: 1
        // La valeur reste entière au glisser comme au clic : le niveau se règle au centième.
        snapMode: T.Slider.SnapAlways
        // Tenue, la cible est la valeur de la poignée, posée à chaque mouvement : relâchée, le ressort repart d'elle.
        // Un pas au clavier, sans poignée tenue, ne pose rien : le ressort glisse vers le niveau que l'état renverra.
        Ressort { id: suivi; transition: "reflow"; cible: jaugeNiveau.pressed ? jaugeNiveau.value : jaugeNiveau.niveau }
        Binding on value { when: !jaugeNiveau.pressed; value: suivi.value; restoreMode: Binding.RestoreNone }
        onMoved: if (pressed) suivi.poser()
        // Entrée et Espace font ce que fait un clic sur l'icône (couper ou rétablir le son) : l'icône n'a pas d'autre
        // chemin au clavier ; une touche tenue (répétition automatique) n'agit qu'une fois. Les flèches règlent la valeur, au pas du centième, par le gabarit.
        Keys.onPressed: event => {
            const touche = event.key === Qt.Key_Return || event.key === Qt.Key_Enter || event.key === Qt.Key_Space
            if (!touche || (event.modifiers & ~Qt.KeypadModifier) !== Qt.NoModifier) return
            if (icone !== "" && iconeCliquable && !event.isAutoRepeat) iconeCliquee()
            event.accepted = true
        }
    }

    // Appareils — liste des appareils d'un sens, une rangée chacun, dans l'ordre de l'état.
    // Rôle : la ligne de l'appareil actif prend l'icône pleine, le gras et ses teintes (accent autonome et texte
    // accentué, ou erreur et texte tertiaire si coupe) ; les autres le texte secondaire. Un clic émet choisi(n).
    // Entrées : noeuds, les PwNode ; actif, le défaut courant ; entree, vrai pour les micros (icône) ; coupe, la
    // sourdine ; hauteurLigne. Sorties : signal choisi(n) ; implicitHeight, qui suit le nombre de lignes. Erreurs :
    // aucune.
    // Dépendances : Rangee, audio.js (libelle, iconeAppareil), Theme (color).
    component Appareils: GroupeClavier {
        id: appareils
        property var noeuds: []
        property var actif: null
        property bool entree: false
        property bool coupe: false
        property real hauteurLigne: 0
        signal choisi(var n)

        Layout.fillWidth: true
        Column {
            width: appareils.width
            Repeater {
                model: appareils.noeuds
                delegate: Rangee {
                    required property var modelData
                    readonly property bool estActif: modelData === appareils.actif
                    width: appareils.width
                    implicitHeight: appareils.hauteurLigne
                    hoverEnabled: true
                    icone: Audio.iconeAppareil(modelData, appareils.entree)
                    text: Audio.libelle(modelData)
                    pleine: estActif
                    gras: estActif
                    teinteIcone: (!estActif ? Theme.color?.textSecondary : appareils.coupe ? Theme.color?.error
                        : Theme.color?.accentStandalone) ?? "transparent"
                    teinteTexte: (!estActif ? Theme.color?.textSecondary : appareils.coupe ? Theme.color?.textTertiary
                        : Theme.color?.textEmphasis) ?? "transparent"
                    onActive: appareils.choisi(modelData)
                }
            }
        }
    }

    FocusScope {
        id: panneau

        // Arbitre du curseur du popover : une seule rangée ou un seul contrôle porte le curseur à la fois (L2-73).
        property VueCurseur dnVue: VueCurseur {}
        readonly property real marge: Theme.space?.scale[2] ?? 0
        readonly property real hauteurLigne: (Theme.density?.controlHeight ?? 0) + (Theme.space?.scale[0] ?? 0)
        readonly property var etat: popover.etat
        // Vrai tant qu'une jauge est tenue : le popover ne se ferme pas sous le glisser.
        readonly property bool glisse: jaugeSon.pressed || jaugeMicro.pressed

        // Fondus que l'hôte des popovers pose, de 0 à 1. Sans bascule dans l'en-tête, fonduContenu porte tout le
        // contenu et fonduDisque, gardé pour le contrat de l'hôte, n'a rien à fondre. Sans hôte, ils restent à 1.
        property real fonduContenu: 1
        property real fonduDisque: 1
        // Pas de bascule ronde : l'hôte ne retient pas le disque du popover précédent, que rien ici ne recouvrirait.
        readonly property bool disque: false

        focus: true
        implicitWidth: 70 * (Theme.space?.scale[0] ?? 0)
        implicitHeight: colonne.implicitHeight + 2 * (Theme.space?.scale[1] ?? 0)
        Component.onCompleted: popover.panneau = panneau
        Component.onDestruction: if (popover.panneau === panneau) popover.panneau = null

        // reinitialiser — rend au contenu l'aspect d'un popover neuf : les jauges posées sur leur niveau, sans
        // glissement
        // en cours. Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : jaugeSon, jaugeMicro.
        function reinitialiser(): void {
            jaugeSon.poser()
            jaugeMicro.poser()
        }

        ColumnLayout {
            id: colonne
            opacity: panneau.fonduContenu
            y: Theme.space?.scale[1] ?? 0
            width: panneau.width
            spacing: Theme.space?.scale[0] ?? 0

            // En-tête : le titre et la sortie active avec son volume, sans bascule (décision 6).
            ColumnLayout {
                Layout.leftMargin: panneau.marge
                Layout.rightMargin: panneau.marge
                Layout.bottomMargin: Theme.space?.scale[0] ?? 0
                spacing: 0
                Texte { objectName: "titre"; Layout.fillWidth: true; text: "Son"; echelon: 2; moyen: true; color: Theme.color?.textEmphasis ?? "transparent" }
                Texte {
                    objectName: "sousTitre"
                    Layout.fillWidth: true
                    text: panneau.etat.muet ? "Coupé"
                        : panneau.etat.sortie ? Audio.libelle(panneau.etat.sortie) + " · " + panneau.etat.volume + " %" : ""
                    echelon: 1
                    elide: Text.ElideRight
                    color: Theme.color?.textSecondary ?? "transparent"
                }
            }

            // Contrôle isolé : sa zone reste neutre (marque faux), la jauge garde son propre survol (recette de L2-73).
            ZoneCurseur {
                marque: false
                Layout.fillWidth: true
                Layout.leftMargin: Theme.space?.scale[2] ?? 0
                Layout.rightMargin: Theme.space?.scale[2] ?? 0
                JaugeNiveau {
                    id: jaugeSon
                    objectName: "jaugeSon"
                    niveau: panneau.etat.volume
                    coupe: panneau.etat.muet
                    icone: Icones.iconeAudio(true, panneau.etat.muet, panneau.etat.volume)
                    onMoved: panneau.etat.reglerVolume(value)
                    onIconeCliquee: panneau.etat.basculerSon()
                }
            }
            Texte {
                objectName: "sectionSortie"
                Layout.fillWidth: true
                Layout.leftMargin: panneau.marge
                Layout.topMargin: Theme.space?.scale[1] ?? 0
                text: panneau.etat.muet ? "Sortie · son coupé" : "Sortie"
                echelon: 0
                moyen: true
                color: (panneau.etat.muet ? Theme.color?.error : Theme.color?.textSecondary) ?? "transparent"
            }
            Appareils {
                objectName: "sorties"
                noeuds: panneau.etat.sorties
                actif: panneau.etat.sortie
                coupe: panneau.etat.muet
                hauteurLigne: panneau.hauteurLigne
                onChoisi: n => panneau.etat.choisirSortie(n)
            }

            Texte {
                objectName: "sectionMicro"
                Layout.fillWidth: true
                Layout.leftMargin: panneau.marge
                Layout.topMargin: Theme.space?.scale[1] ?? 0
                text: panneau.etat.micMuet ? "Micro · coupé" : "Micro"
                echelon: 0
                moyen: true
                color: (panneau.etat.micMuet ? Theme.color?.error : Theme.color?.textSecondary) ?? "transparent"
            }
            // Contrôle isolé : sa zone reste neutre (marque faux), la jauge garde son propre survol (recette de L2-73).
            ZoneCurseur {
                marque: false
                Layout.fillWidth: true
                Layout.leftMargin: Theme.space?.scale[2] ?? 0
                Layout.rightMargin: Theme.space?.scale[2] ?? 0
                JaugeNiveau {
                    id: jaugeMicro
                    objectName: "jaugeMicro"
                    niveau: panneau.etat.niveauMicro
                    coupe: panneau.etat.micMuet
                    icone: Icones.iconeMicro(panneau.etat.micMuet)
                    onMoved: panneau.etat.reglerMicro(value)
                    onIconeCliquee: panneau.etat.basculerMicro()
                }
            }
            Appareils {
                objectName: "entrees"
                noeuds: panneau.etat.entrees
                actif: panneau.etat.entree
                entree: true
                coupe: panneau.etat.micMuet
                hauteurLigne: panneau.hauteurLigne
                onChoisi: n => panneau.etat.choisirEntree(n)
            }

            // Pied : filet translucide en retrait (material.glassLine, D103), puis le lien en texte seul.
            Separateur {
                Layout.fillWidth: true
                Layout.leftMargin: panneau.marge
                Layout.rightMargin: panneau.marge
                Layout.topMargin: Theme.space?.scale[0] ?? 0
                Layout.bottomMargin: Theme.space?.scale[0] ?? 0
                color: Theme.material?.glassLine ?? "transparent"
            }
            // Les actions du pied forment un GroupeClavier, un arrêt de tabulation à elles seules. « Réglages du son… »
            // ouvre Paramètres sur la page Son puis ferme le popover, comme « Réglages réseau… » (L2-66).
            GroupeClavier {
                Layout.fillWidth: true
                implicitHeight: panneau.hauteurLigne
                Rangee {
                    objectName: "reglages"
                    index: 0
                    width: parent.width
                    implicitHeight: panneau.hauteurLigne
                    text: "Réglages du son…"
                    onActive: { EtatParametres.ouvrir("son", []); popover.ouvert = false }
                }
            }
        }
    }
}
