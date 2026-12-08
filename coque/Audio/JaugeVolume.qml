import QtQuick
import QtQuick.Templates as T
import "../Theme"
import "../Composants"

// JaugeVolume — jauge d'un volume de la page Son des Paramètres (L2-66), de 0 à 100 %, au centième.
// Rôle : une Jauge dont la valeur suit le volume de l'état (sortie, micro ou flux d'une application) par le ressort
// « reflow » : un changement venu d'ailleurs (touche, application) la fait glisser jusqu'au nouveau volume. Dès que
// l'utilisateur la tient (appui, ou pas au clavier), elle garde sa propre valeur jusqu'à ce que, relâchée, l'état l'ait
// rejointe : PipeWire, qui renvoie le volume en retard, ne la tire jamais en arrière (motif « tenue » de la page
// Écran). Entrée et Espace font ce que fait un clic sur l'icône (couper ou rétablir), seul chemin de l'icône au
// clavier ; une touche tenue (répétition automatique) n'agit qu'une fois ; les flèches règlent au centième, par le
// gabarit. La jauge marque elle-même le curseur du clavier (marquePropre de Jauge) : la ZoneCurseur qui la porte
// reste neutre, sans plaque autour de la barre (recette de L2-97).
// Entrées : volume, le volume de l'état, de 0 à 100 ; celles de Jauge (icone, coupe, niveau, enabled…).
// Sorties : signal regle(pourcent), émis à chaque pas de l'utilisateur, au doigt comme au clavier, avec la valeur
// entière ; iconeCliquee (Jauge), au clic sur l'icône, à Entrée et à Espace ; tenue, vrai tant que la jauge garde la
// valeur de l'utilisateur ; relacher().
// Erreurs : aucune ; un état qui ne rejoint jamais la valeur choisie laisse la jauge tenue, sur cette valeur.
// Dépendances : Jauge, Ressort, Theme (transition reflow), QtQuick.Templates (Slider.SnapAlways).
Jauge {
    id: jauge

    property int volume: 0
    property bool tenue: false
    signal regle(int pourcent)

    from: 0
    to: 100
    stepSize: 1
    snapMode: T.Slider.SnapAlways

    // relacher — rend la jauge à l'état une fois lâchée et rejointe par lui. Entrées, sortie, erreurs : aucune.
    // Dépendances : pressed, value, volume.
    function relacher() { if (!pressed && Math.round(value) === volume) tenue = false }

    // Tenue, la cible est la valeur de la jauge, posée à chaque pas : rendue à l'état, le ressort repart d'elle sans
    // saut. Libre, la valeur suit le ressort, qui glisse vers le volume de l'état.
    Ressort { id: suivi; transition: "reflow"; cible: jauge.tenue ? jauge.value : jauge.volume }
    Binding on value { when: !jauge.tenue; value: suivi.value; restoreMode: Binding.RestoreNone }

    onMoved: {
        tenue = true
        suivi.poser()
        regle(Math.round(value))
    }
    onPressedChanged: relacher()
    onVolumeChanged: relacher()

    Keys.onPressed: event => {
        const touche = event.key === Qt.Key_Return || event.key === Qt.Key_Enter || event.key === Qt.Key_Space
        if (!touche || (event.modifiers & ~Qt.KeypadModifier) !== Qt.NoModifier) return
        if (icone !== "" && iconeCliquable && !event.isAutoRepeat) iconeCliquee()
        event.accepted = true
    }
}
