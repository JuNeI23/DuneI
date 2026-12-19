import QtQuick
import QtQuick.Layouts
import "../Theme"
import "../Composants"
import "../Parametres"
import "../Reseau"
import "../Ecrans"
import "../Ecrans/ecrans.js" as Ecrans

// ReglagesEcran — section des réglages d'un écran sur la page Écran (L2-102).
// Rôle : le titre de la section (nom de l'écran, ou « Affichage » s'il est seul) puis une carte de rangées : Allumé,
// seulement avec plusieurs écrans ; Résolution et Fréquence, en menus déroulants ; Échelle et Rotation, en contrôles
// segmentés. L'interrupteur est inactif, et dit pourquoi dans une infobulle, pour le dernier écran allumé et pour l'écran
// intégré capot fermé ; les quatre autres réglages le sont pour un écran éteint. La section n'applique rien : elle annonce
// le choix, et chaque relecture des écrans recale ses contrôles sur ce qui est vraiment appliqué (caler).
// Entrées : ecran, l'écran réglé (forme de ecrans.js), null sans écran ; plusieurs, vrai avec deux écrans ou plus ; dernier,
// vrai si c'est le seul écran allumé ; capotFerme.
// Sorties : signal regler(champ, valeur), aux formes d'EtatEcrans.regler ; titre ; reglable ; rangees, les rangées par
// ancre ; allume, rangeeAllume, bulle, resolution, frequence, echelle et rotation, lus par la page et les essais.
// Erreurs : aucune ; une échelle ou un mode hors des choix ne coche rien.
// Dépendances : ecrans.js (resolutions, frequences, echellesPermises, hertz, libelle), Groupe et
// Ligne (Reseau), TitreSection et Apparition (Parametres), Interrupteur, Deroulant, Onglets, Onglet, Infobulle, ZoneCurseur.
Column {
    id: section

    property var ecran: null
    property bool plusieurs: false
    property bool dernier: false
    property bool capotFerme: false
    signal regler(string champ, var valeur)

    readonly property string titre: plusieurs && ecran ? Ecrans.libelle(ecran, qsTr("Écran intégré")) : qsTr("Affichage")
    readonly property bool reglable: ecran?.allume ?? false
    readonly property var modes: ecran ? Ecrans.resolutions(ecran) : []
    readonly property var hertz: ecran ? Ecrans.frequences(ecran) : []
    readonly property var echelles: ecran ? Ecrans.echellesPermises(ecran.mode.l, ecran.mode.h) : []
    // Échelles dont les segments sont posés, jointes en texte.
    property string posees: ""
    readonly property var rangees: ({ resolution: rangeeResolution, frequence: rangeeFrequence, echelle: rangeeEchelle, rotation: rangeeRotation })
    readonly property alias allume: allume
    readonly property alias rangeeAllume: rangeeAllume
    readonly property alias bulle: bulle
    readonly property alias resolution: resolution
    readonly property alias frequence: frequence
    readonly property alias echelle: echelle
    readonly property alias rotation: rotation

    // Différé : les choix offerts, liés à l'écran, sont alors à jour.
    onEcranChanged: Qt.callLater(caler)
    Component.onCompleted: caler()

    // caler — pose chaque contrôle sur la valeur réelle de l'écran, même après un choix que Hyprland a refusé.
    // Entrées : aucune. Sortie : aucune. Erreurs : aucune ; sans écran, rien. Dépendances : ecran, modes, hertz, echelles.
    function caler() {
        if (!ecran) return
        allume.checked = ecran.allume
        resolution.currentIndex = modes.findIndex(m => m.l === ecran.mode.l && m.h === ecran.mode.h)
        frequence.currentIndex = hertz.indexOf(ecran.mode.f)
        garnir()
        cocher(echelle, echelles.indexOf(ecran.echelle))
        cocher(rotation, ecran.rotation)
    }

    // garnir — pose un segment par échelle permise, seulement quand elles changent : une relecture garde les segments, donc
    // leur focus et leurs fondus. Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : echelles, segment.
    // Choix : créés ici un à un, et non par un Repeater, qui pendant la construction asynchrone de la fenêtre Paramètres
    // les range en ordre inverse dans la barre, rang et affichage ne se répondant plus (relevé de l'essai, Qt 6.12.1).
    function garnir() {
        const textes = echelles.map(e => e * 100 + " %")
        if (textes.join() === posees) return
        posees = textes.join()
        while (echelle.count) echelle.removeItem(echelle.itemAt(0))
        textes.forEach(t => echelle.addItem(segment.createObject(echelle, { text: t })))
    }

    Component { id: segment; Onglet {} }

    // cocher — coche un segment. Entrées : barre, les Onglets ; rang, celui du segment, -1 pour aucun. Sortie : aucune.
    // Le segment est coché lui-même : la barre ne coche rien quand son rang ne change pas, alors que ses segments
    // viennent d'être remplacés. Erreurs : aucune. Dépendances : aucune.
    function cocher(barre, rang) {
        barre.setCurrentIndex(rang)
        for (let i = 0; i < barre.count; i++) barre.itemAt(i).checked = i === rang
    }

    // choisirMode — annonce un mode au format de Hyprland. Entrées : m, la résolution { l, h } ; f, la fréquence.
    // Sortie : signal regler. Erreurs : aucune. Dépendances : regler.
    function choisirMode(m, f) { regler("mode", m.l + "x" + m.h + "@" + f) }

    TitreSection { text: section.titre }
    Groupe {
        id: carte
        width: parent.width

        Apparition {
            id: rangeeAllume
            Layout.fillWidth: true
            montre: section.plusieurs

            Ligne {
                width: rangeeAllume.width
                filet: false
                libelle: qsTr("Allumé")
                ZoneCurseur {
                    id: zoneAllume
                    Interrupteur {
                        id: allume
                        enabled: bulle.texte === ""
                        onToggled: section.regler("allume", checked)
                    }
                }
            }
        }
        Ligne {
            id: rangeeResolution
            objectName: "resolution"
            filet: section.plusieurs
            libelle: qsTr("Résolution")
            Deroulant {
                id: resolution
                enabled: section.reglable
                model: section.modes.map((m, i) => i ? m.l + " × " + m.h : qsTr("%1 × %2 (native)").arg(m.l).arg(m.h))
                // La fréquence suit la résolution : la première que l'écran y offre.
                onActivated: i => {
                    const m = section.modes[i]
                    section.choisirMode(m, (section.ecran.modes.find(o => o.l === m.l && o.h === m.h) ?? section.ecran.mode).f)
                }
            }
        }
        Ligne {
            id: rangeeFrequence
            objectName: "frequence"
            libelle: qsTr("Fréquence")
            Deroulant {
                id: frequence
                enabled: section.reglable
                model: section.hertz.map(f => Ecrans.hertz(f) + " Hz")
                onActivated: i => section.choisirMode(section.ecran.mode, section.hertz[i])
            }
        }
        Ligne {
            id: rangeeEchelle
            objectName: "echelle"
            libelle: qsTr("Échelle")
            Onglets {
                id: echelle
                enabled: section.reglable
                onActivated: i => section.regler("echelle", section.echelles[i])
            }
        }
        Ligne {
            id: rangeeRotation
            objectName: "rotation"
            libelle: qsTr("Rotation")
            Onglets {
                id: rotation
                enabled: section.reglable
                onActivated: i => section.regler("rotation", i)
                Onglet { text: "0°" }
                Onglet { text: "90°" }
                Onglet { text: "180°" }
                Onglet { text: "270°" }
            }
        }
    }

    // L'infobulle vise la zone et non l'interrupteur : une cible désactivée n'est pas survolée.
    Infobulle {
        id: bulle
        cible: zoneAllume
        texte: section.capotFerme && section.ecran?.interne ? qsTr("Capot fermé")
            : section.dernier && section.reglable ? qsTr("Le dernier écran allumé ne peut pas être éteint") : ""
    }
}
