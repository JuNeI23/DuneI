import QtQuick
import Quickshell.Hyprland
import Quickshell.Wayland
import "../Theme"

// Surface — la surface du verrou de session sur un écran (L2-22, voie B).
// Rôle : fenêtre que le compositeur confie au client verrouilleur, une par écran, créée par le WlSessionLock du
// contrôleur. Elle montre le même Contenu que le bloc, plein écran, à l'aplomb du bloc (même image du bureau, même
// taille décodée, cache partagé) : la première image de la surface est donc celle du bloc, sans trou. Le contenu
// (horloge, date, média, champ du mot de passe) y paraît selon Verrou.vu et y est animé selon Verrou.anime. Elle reçoit
// le clavier du verrou et le transmet à la saisie, partagée par les écrans ; une touche ou un mouvement du pointeur
// relance l'empreinte si elle s'est arrêtée.
// Entrées : aucune (le compositeur fixe la taille de la surface ; l'écran se lit par screen, posé par le verrou).
// Sorties : la surface du verrou. Erreurs : aucune ; avant les jetons, le fond est un aplat transparent.
// Dépendances : quickshell ≥ 0.3 (WlSessionLockSurface, Hyprland.monitorFor pour l'échelle, la même que celle du bloc), Verrou (vu, anime, saisie, empreinte, media), Contenu, Theme (couleur).
WlSessionLockSurface {
    id: surface

    color: Theme.color?.surfaceBase ?? "transparent"

    Item {
        id: clavier

        anchors.fill: parent
        focus: true

        // onActiveFocusChanged — reprend le clavier dès qu'il est perdu. Au passage en console, le clavier disparaît et Qt
        // retire le focus à la fenêtre ; au retour, le compositeur le rend à la même surface, mais Qt (6.12) la croit
        // déjà servie et ne le rend pas : les touches arrivent à une fenêtre sans élément actif, et le verrou reste
        // sourd (D419). La reprise attend le tour de boucle suivant : ici, Qt n'a pas fini de retirer le focus.
        // Entrées, sortie : aucune. Erreurs : aucune ; une surface sans clavier ne reçoit de toute façon aucune touche.
        // Dépendances : aucune.
        onActiveFocusChanged: if (!activeFocus) Qt.callLater(clavier.forceActiveFocus)

        // Keys.onPressed — transmet chaque touche à la saisie du verrou et relance une empreinte arrêtée (la reprise
        // après une veille passe par la première touche). Entrée : event (key, text). Sortie : aucune, l'événement est
        // accepté. Erreurs : aucune. Dépendances : Verrou.saisie, Verrou.empreinte.
        Keys.onPressed: event => {
            Verrou.empreinte.reprendre()
            Verrou.saisie.touche(event.key, event.text)
            event.accepted = true
        }

        // Un mouvement du pointeur relance aussi une empreinte arrêtée, sans prendre aucun clic.
        HoverHandler { onPointChanged: Verrou.empreinte.reprendre() }

        Contenu {
            anchors.fill: parent
            echelle: Hyprland.monitorFor(surface.screen)?.scale || surface.screen?.devicePixelRatio || 1
            vu: Verrou.vu
            entreeAnimee: Verrou.anime
            saisie: Verrou.saisie
            empreinte: Verrou.empreinte
            media: Verrou.media
        }
    }
}
