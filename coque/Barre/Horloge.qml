import QtQuick
import Quickshell

// Horloge — date et heure de la barre, au format « lun. 26 oct. 09:41 ».
// Rôle : affiche l'heure à la minute, en français, relue chaque seconde : le minuteur de SystemClock ne compte pas la
// veille, et à la minute il laissait jusqu'à une minute l'heure d'avant (D412). Le texte ne change qu'à la minute ; ElementBarre porte les chiffres tabulaires.
// Entrées : aucune. Sorties : texte. Erreurs : aucune.
// Dépendances : ElementBarre, Quickshell (SystemClock).
ElementBarre {
    SystemClock {
        id: clock
        precision: SystemClock.Seconds
    }

    texte: Qt.locale("fr_FR").toString(clock.date, "ddd d MMM HH:mm")
}
