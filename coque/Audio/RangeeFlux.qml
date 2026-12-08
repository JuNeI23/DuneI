import QtQuick
import QtQuick.Effects
import Quickshell.Widgets
import "../Theme"
import "../Composants"
import "../Reseau"
import "audio.js" as Audio
import "../Barre/icones.js" as Icones

// RangeeFlux — rangée d'une application qui joue du son, dans la carte « Applications » de la page Son (L2-66).
// Rôle : une Ligne (Reseau) dont la tête est un médaillon à image, l'icône en couleur de l'application à la part
// reglages.medallionImage du médaillon, avec le reflet du relief « Doux » comme dans le lanceur ; le libellé est le nom
// de l'application, l'aide le titre du média, chacun sur une ligne, élidé à droite (Ligne, uneLigne), si bien qu'un
// chemin de fichier ou un long titre d'onglet ne change pas la hauteur de la rangée ; à droite, la JaugeVolume du flux,
// dans sa ZoneCurseur neutre (sans plaque, L2-97), et sa valeur à la largeur de « 100 % », en chiffres tabulaires,
// comme la rangée « Volume ». La jauge règle et coupe le nœud lui-même (noeud.audio), chaque geste précédé de la garde
// des gestes de l'état (poserGardeGeste) ; son icône suit les seuils de l'indicateur de la barre et passe à
// « audio-volume-muted » quand le flux est coupé. Coupé, le flux a son icône désaturée (MultiEffect) et estompée à
// son.appliCoupeeOpacite, et son titre au texte secondaire, en fondu au ressort des états. Volume et sourdine sont
// retenus tant que le nœud existe : une rangée inerte (flux parti sous le pointeur) garde ce qu'elle montrait, sa jauge
// désactivée, ce qui arrête un glisser en cours.
// Clavier : la jauge est membre du GroupeClavier de la carte (dnMembre) ; ↑ et ↓ changent de rangée, ← et → règlent,
// Entrée et Espace coupent ou rétablissent.
// Entrées : noeud, le PwNode du flux (null pour une ligne inerte ou partie) ; image, url de l'icône de l'application ;
// inerte, vrai pour la ligne d'un flux parti sous le pointeur ; etat, l'état des gestes (poserGardeGeste) ; bande, la
// position de la bande de niveau de la jauge, de 0 à 1, négative sans bande ; libelle et aide (Ligne).
// Sorties : volume, de 0 à 100, et coupee, retenus du nœud ; jauge, la JaugeVolume, lue par la page et les essais.
// Fonctions : regler, basculer.
// Erreurs : aucune ; sans nœud, les gestes ne font rien.
// Dépendances : Ligne (Reseau), Medaillon, ZoneCurseur, Texte (Composants), JaugeVolume, Ressort, Theme (reglages,
// space, color, son.appliCoupeeOpacite), Quickshell.Widgets (IconImage), QtQuick.Effects (MultiEffect), audio.js
// (pourcent), Barre/icones.js (iconeAudio).
Ligne {
    id: rangee

    property var noeud: null
    property url image
    property bool inerte: false
    property var etat: null
    property real bande: -1
    // Le volume et la sourdine suivent le nœud tant qu'il existe ; parti, la rangée garde ce qu'elle montrait. Ce sont
    // des liaisons ordinaires, lues dès la construction : la jauge naît sur le volume du flux, sans glisser depuis 0.
    readonly property int volume: noeud?.audio ? Audio.pourcent(noeud.audio.volume) : _volume
    readonly property bool coupee: noeud?.audio ? noeud.audio.muted : _coupee
    property int _volume: 0
    property bool _coupee: false
    readonly property alias jauge: jauge

    bordABord: true
    // Nom d'application et titre de média viennent des flux et peuvent être très longs : une ligne chacun, élidés.
    uneLigne: true
    couleurLibelle: (coupee ? Theme.color?.textSecondary : Theme.color?.textPrimary) ?? "transparent"
    onVolumeChanged: _volume = volume
    onCoupeeChanged: _coupee = coupee
    Component.onCompleted: {
        _volume = volume
        _coupee = coupee
    }

    // regler — règle le volume du flux, sans toucher sa sourdine. Entrée : pourcent, de 0 à 100. Sortie : aucune.
    // Erreurs : sans nœud, rien. Dépendances : etat (poserGardeGeste), noeud.audio.
    function regler(pourcent) {
        if (!noeud?.audio) return
        etat.poserGardeGeste()
        noeud.audio.volume = pourcent / 100
    }

    // basculer — coupe ou rétablit le flux. Entrées, sortie : aucune. Erreurs : sans nœud, rien.
    // Dépendances : etat (poserGardeGeste), noeud.audio.
    function basculer() {
        if (!noeud?.audio) return
        etat.poserGardeGeste()
        noeud.audio.muted = !noeud.audio.muted
    }

    // Tête : le médaillon neutre et l'icône de l'application, désaturée et estompée en fondu quand le flux est coupé.
    // Le médaillon est posé dans un emplacement de sa taille, que la mise en page de la rangée lit (taille implicite).
    tete: Component {
        Item {
            implicitWidth: Theme.reglages?.medallion ?? 0
            implicitHeight: implicitWidth
            Medaillon {
                id: medaillon
                indicateur: true
                refletRepos: true

                // Part du fondu vers l'état coupé, de 0 (en couleur) à 1 (désaturée et estompée).
                Ressort { id: estompe; transition: "state"; nature: "fondu"; cible: rangee.coupee ? 1 : 0 }
                IconImage {
                    objectName: "imageFlux"
                    anchors.centerIn: parent
                    z: 1
                    source: rangee.image
                    implicitSize: Math.round(medaillon.width * (Theme.reglages?.medallionImage ?? 0))
                    asynchronous: true
                    opacity: 1 - estompe.value * (1 - (Theme.son?.appliCoupeeOpacite ?? 1))
                    // L'effet n'est posé que pendant et après le fondu : une icône en couleur n'en porte aucun.
                    layer.enabled: estompe.value > 0
                    layer.effect: MultiEffect { saturation: -estompe.value }
                }
            }
        }
    }

    Row {
        spacing: Theme.space?.scale[2] ?? 0
        // Contrôle isolé, sans plaque : sa zone reste neutre (marque faux), et la jauge se marque
        // elle-même au focus du clavier ; une plaque débordait de la barre (recette de L2-97, comme
        // les popovers, D199).
        ZoneCurseur {
            marque: false
            anchors.verticalCenter: parent.verticalCenter
            JaugeVolume {
                id: jauge
                objectName: "jaugeFlux:" + rangee.libelle
                // Membre du GroupeClavier de la carte : le groupe en retire l'arrêt de tabulation.
                readonly property bool dnMembre: true
                enabled: !rangee.inerte
                volume: rangee.volume
                coupe: rangee.coupee
                niveau: rangee.bande
                icone: Icones.iconeAudio(true, coupe, Math.round(value))
                onRegle: pourcent => rangee.regler(pourcent)
                onIconeCliquee: rangee.basculer()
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
