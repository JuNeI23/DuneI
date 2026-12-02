import QtQuick
import Quickshell
import Quickshell.Hyprland
import "../Composants"
import "../Theme"
import "../Audio"
import "../Luminosite"

// Annonceur — contrôleur unique de la jauge du son (L2-12) et de la luminosité (L2-29) dans la presqu'île.
// Rôle : à chaque annonce d'EtatAudio ou d'EtatLuminosite (signal annoncer de chacun), la retient dans derniere, que
// lit le module Volume, puis demande le module Volume, en priorité 2, à la presqu'île de l'écran actif et relance le
// délai de retour (Theme.motion.delays.dismiss, 1,5 s) ; à son terme, libère la demande :
// la presqu'île rend le module suivant de son arbitre, par ordre de priorité : la galerie (4) si elle est ouverte,
// l'alerte d'énergie (3) si elle est affichée, la proposition de teinte (1) si elle attend, sinon les bureaux. Le
// volume (2) passe sous la galerie et l'alerte, au-dessus de la proposition, qui persiste (L2-26). Une rafale
// d'annonces ne monte le module qu'une fois : une demande renouvelée est sans effet dans l'arbitre, et le module lit
// lui-même la dernière annonce. La référence à EtatLuminosite crée ce singleton en production, et avec lui sa cible IPC
// « luminosite » : elle ne doit pas devenir conditionnelle. Rien ne s'ouvre si l'écran actif montre un vrai plein
// écran (la presqu'île, sur la couche Top, y est cachée). Si l'écran actif change pendant l'affichage, la demande en
// cours reste posée sur l'ancienne presqu'île et se libère à la fin du délai de 1,5 s ; l'annonce suivante vise la
// nouvelle. Une presqu'île retirée (écran débranché) est oubliée.
// Entrées : les presqu'îles, inscrites par inscrire() et retirées par retirer() ; chacune porte modelData (son écran),
//           demander() et liberer() ; ecranActif et pleinEcran, lus comme dans l'Ouvreuse (Galerie/Ouvreuse.qml) ;
//           etat et lumiere, les sources des annonces, EtatAudio et EtatLuminosite par défaut ; volume, le composant
//           du module. Les essais remplacent ecranActif, pleinEcran, etat, lumiere et volume.
// Sorties : cible, la presqu'île qui porte la jauge (null sinon) ; derniere, la dernière annonce reçue, audio ou
//           luminosité (null avant la première) ; rebondie, la dernière annonce dont la jauge a rebondi ; demandes
//           « volume » et leur libération.
// Erreurs : aucune ; sans presqu'île sur l'écran actif, ou en plein écran, une annonce ne montre rien.
// Dépendances : quickshell ≥ 0.3 (Hyprland), Theme (motion.delays.dismiss), EtatAudio, EtatLuminosite, PleinEcran,
//               Volume.
Scope {
    id: annonceur

    property var presquiles: []
    property var cible: null
    // Écran actif et plein écran : mêmes liaisons, et mêmes raisons, que dans l'Ouvreuse.
    property var ecranActif: Quickshell.screens.find(s => s.name === Hyprland.focusedMonitor?.name) ?? null
    property bool pleinEcran: PleinEcran.sur(Hyprland.focusedMonitor?.name ?? "")
    property var etat: EtatAudio
    property var lumiere: EtatLuminosite
    property var derniere: null
    // Dernière annonce dont la jauge a rebondi : un module remonté ne rejoue pas son rebond.
    property var rebondie: null
    property Component volume: Component {
        Volume {
            annonce: annonceur.derniere
            annonceRebondie: annonceur.rebondie
            onRebondi: a => annonceur.rebondie = a
        }
    }

    // inscrire — fait connaître une presqu'île à l'annonceur. Entrée : p, la presqu'île. Sortie : aucune.
    // Erreurs : aucune ; une presqu'île déjà inscrite ne l'est pas deux fois. Dépendances : presquiles.
    function inscrire(p) { if (!presquiles.includes(p)) presquiles = [...presquiles, p] }

    // retirer — oublie une presqu'île détruite, sans toucher à son arbitre qui disparaît avec elle. Entrée : p.
    // Sortie : aucune. Erreurs : aucune. Dépendances : presquiles, delai.
    function retirer(p) {
        presquiles = presquiles.filter(q => q !== p)
        if (p === cible) { cible = null; delai.stop() }
    }

    // montrer — demande la jauge à la presqu'île de l'écran actif et relance le délai de retour.
    // Entrées : aucune (lit ecranActif, pleinEcran, presquiles). Sortie : aucune.
    // Erreurs : sans effet en plein écran ou sans presqu'île sur l'écran actif. Dépendances : volume, delai.
    function montrer() {
        const p = presquiles.find(q => q.modelData === ecranActif)
        if (pleinEcran || !p) return
        if (cible && cible !== p) cible.liberer("volume")
        cible = p
        p.demander("volume", volume, 2)
        delai.restart()
    }

    // Délai de retour : relancé à chaque annonce, il libère la jauge après la dernière.
    Timer {
        id: delai
        interval: Theme.motion?.delays?.dismiss ?? 0
        onTriggered: { annonceur.cible?.liberer("volume"); annonceur.cible = null }
    }

    // Une liaison par source : chacune retient son annonce puis monte la jauge.
    Connections {
        target: annonceur.etat
        function onAnnoncer(annonce) { annonceur.derniere = annonce; annonceur.montrer() }
    }
    Connections {
        target: annonceur.lumiere
        function onAnnoncer(annonce) { annonceur.derniere = annonce; annonceur.montrer() }
    }
}
