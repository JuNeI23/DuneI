//@ pragma IconTheme DuneI
//@ pragma Env QSG_DISTANCEFIELD_ANTIALIASING=gray
import QtQuick
import Quickshell
import Quickshell.Hyprland
import "Autorisation"
import "Barre"
import "Bluetooth"
import "Capture"
import "Vague"
import "Deconnexion"
import "Ecrans"
import "Emojis"
import "Fenetres"
import "Fond"
import "Galerie"
import "Lanceur"
import "Notifications"
import "Parametres"
import "Partage"
import "Pointeur"
import "Presquile"
import "PressePapiers"
import "Raccourcis"
import "Reseau"
import "Selecteur"
import "Verrou"
import "ZoneEtat"

// Coque de session de DuneI — racine chargée par « qs -c dunei » (unité dunei-coque.service).
// Rôle : pose sur chaque écran le fond d'écran, une barre système, la presqu'île et les calques de l'encart des
// pastilles de fenêtre (FenetresEcran, nourri du survol du fond par EtatFenetres, L2-42), dans le même Variants (le fond
// d'abord, pour qu'il soit le plus bas), et, une seule fois hors de Variants, la fenêtre Réseau et l'application
// Paramètres, construites seulement à leur demande, les notifications de connexion, le serveur de notifications
// (Centre), précédé de la mémoire de son attente (MemoireAttente), la fenêtre de sa pile, sur l'écran actif, le
// panneau des notifications (FenetrePanneau, ouvert par la cloche de chaque barre, à qui il est passé), l'ouvreuse
// de la galerie de fonds, celle du sélecteur d'émojis, l'annonceur de la jauge du son, celui de l'alerte et celui de la proposition de teinte, à
// qui chaque presqu'île s'inscrit à sa création et se retire à sa destruction (écran débranché). Chaque presqu'île
// réserve la hauteur du module de la galerie, mesurée par l'ouvreuse : sa surface ne change jamais de taille
// (recette de L2-60).
// Entrées : aucune ; l'écran de chaque barre vient de Quickshell.screens. Sortie : trois fenêtres de calque par
// écran ; la fenêtre de la pile de notifications (une seule, sur l'écran actif) et les cartes de chaque notification
// reçue ; l'application Paramètres quand elle est ouverte (IPC « parametres ouvrir <page> », icône des réglages de
// la barre ou « Réglages réseau… » du popover) ; la galerie dans la presqu'île de l'écran actif à la demande (IPC
// « galerie basculer », SUPER + W) ; le sélecteur d'émojis de même (IPC « emojis basculer », SUPER + F12, L2-72), qui
// copie l'émoji choisi par wl-copy ; la jauge du son à chaque annonce d'EtatAudio (Annonceur) ; l'alerte de batterie
// à chaque palier franchi d'EtatEnergie (AnnonceurAlerte), qui attend la fermeture de la galerie ou du sélecteur sur
// son écran ; la proposition de la teinte d'un fond nouveau tant que proposition.json l'annonce (AnnonceurTeinte,
// L2-26) ; le lanceur (IPC « lanceur basculer », SUPER + R), singleton du module Lanceur réveillé au démarrage ;
// le sélecteur de fenêtres (SUPER + Tab, raccourci global dunei:selecteur déclaré ici), singleton du module
// Selecteur réveillé de même ; le menu de déconnexion (IPC « deconnexion basculer », SUPER + Échap, logo de la
// barre), singleton du module Deconnexion réveillé de même ; le bloc du verrou (IPC « verrou », commandé par
// dunei-verrou), singleton du module Verrou réveillé de même, qui pose son bloc si la coque démarre pendant un verrou,
// et dont la chute ferme ici lanceur, sélecteur et menu de déconnexion (L2-22) ; l'aide-mémoire des raccourcis (IPC
// « raccourcis basculer », SUPER + /), singleton EtatRaccourcis du module Raccourcis réveillé de même, qui lit
// hyprctl dès le démarrage, et sa fenêtre (FenetreRaccourcis), au bord bas de l'écran actif (L2-28) ; l'historique
// du presse-papiers (IPC « pressepapiers », SUPER + SHIFT + V, L2-31) ; la capture d'écran (IPC « capture », appelée
// par dunei-capture sur Print et SHIFT + Print, L2-30), singleton EtatCapture du module Capture réveillé de même, et
// ses calques (FenetreCapture), un par écran, posés transparents et traversés par les clics hors d'une capture ; la
// localisation du pointeur (IPC « pointeur », appelée par Hyprland quand Ctrl gauche est tenu seul, L2-36), singleton
// EtatPointeur du module Pointeur réveillé de même, et ses calques (FenetrePointeur), un par écran, posés
// transparents et toujours traversés par les clics et les touches ; la transition jour/nuit en vague (IPC « vague »,
// appelée par le glyphe jour/nuit de la barre et le lanceur, L2-86), singleton EtatVague du module Vague, et ses
// calques (FenetreVague), un par écran, posés transparents et traversés par les clics hors d'une vague ; l'agencement des écrans (L2-102), singleton EtatEcrans du
// module Ecrans réveillé de même (IPC « ecrans »), et les numéros d'« Identifier » (FenetreIdentifier), un calque par
// écran, construits seulement le temps de leur affichage. Le
// raccourci global du sélecteur vit dans la coque de session et non dans le singleton : le protocole des raccourcis
// globaux de Hyprland refuse deux clients sur la même paire appid:nom, et une coque d'essai qui charge le singleton ferait tomber l'une des deux.
// Erreurs : tokens absents ou invalides → fond, barre et presqu'île transparents, erreur de Theme dans le journal de
// Quickshell.
// Dépendances : quickshell ≥ 0.3 (GlobalShortcut de Quickshell.Hyprland), modules Barre (Barre), Fond (Fond),
// Fenetres (EtatFenetres, FenetresEcran),
// Galerie (Ouvreuse), Emojis (OuvreuseEmojis), Lanceur (Lanceur), Capture (EtatCapture, FenetreCapture), Ecrans (EtatEcrans, FenetreIdentifier), Vague (EtatVague,
// FenetreVague), Pointeur (EtatPointeur,
// FenetrePointeur), PressePapiers (EtatPressePapiers,
// FenetrePressePapiers), Raccourcis (EtatRaccourcis, FenetreRaccourcis), Notifications (Centre,
// FenetreNotifications, FenetrePanneau, MemoireAttente), Parametres (FenetreParametres), Presquile (Presquile, Annonceur, AnnonceurAlerte,
// AnnonceurTeinte), Reseau (NotificationsReseau), Selecteur (Selecteur), Deconnexion (Deconnexion), Autorisation (Autorisation) et Verrou
// (Verrou). Le Centre possède
// org.freedesktop.Notifications : aucun autre démon (dunst) ne doit le tenir.
// Rendu du texte : la directive Env force l'anticrénelage en niveaux de gris, comme dans le banc du verre.
ShellRoot {
    Variants {
        model: Quickshell.screens

        delegate: Scope {
            id: ecran
            required property var modelData

            Fond {
                modelData: ecran.modelData
                onSurvol: (gx, gy) => EtatFenetres.survolFond(gx, gy)
                onQuitte: EtatFenetres.quitterFond()
            }
            FenetresEcran { modelData: ecran.modelData }
            Barre { modelData: ecran.modelData; panneau: panneauNotifications; sourceZone: EtatZone.elements }
            Presquile {
                id: presquile
                modelData: ecran.modelData
                reserve: ouvreuse.hauteurModule
                Component.onCompleted: {
                    ouvreuse.inscrire(presquile); selecteurEmojis.inscrire(presquile); annonceur.inscrire(presquile)
                    alerte.inscrire(presquile); teinte.inscrire(presquile)
                }
                Component.onDestruction: {
                    ouvreuse.retirer(presquile); selecteurEmojis.retirer(presquile); annonceur.retirer(presquile)
                    alerte.retirer(presquile); teinte.retirer(presquile)
                }
            }
        }
    }

    Ouvreuse { id: ouvreuse }
    OuvreuseEmojis { id: selecteurEmojis }
    Annonceur { id: annonceur }
    AnnonceurAlerte { id: alerte; galerie: ouvreuse.galerie; emojis: selecteurEmojis.module }
    AnnonceurTeinte { id: teinte }
    FenetreParametres {}
    // L'agent d'authentification s'enregistre ici, et seulement ici : les coques d'essai ne le font jamais (L2-24).
    // Les singletons Lanceur, Selecteur, Deconnexion, EtatRaccourcis, EtatPressePapiers, EtatCapture et EtatPointeur
    // ne naissent qu'au premier accès : ces références publient leurs IPC « lanceur », « selecteur », « deconnexion »,
    // « raccourcis », « pressepapiers », « capture » et « pointeur » dès le démarrage ; au rechargement, elles
    // referment aussi ce qui était ouvert. EtatPointeur n'a rien à refermer : sa seule lecture suffit à le réveiller.
    Component.onCompleted: {
        Lanceur.fermer(); Selecteur.annuler(); Deconnexion.annuler(); Autorisation.demarrer(); Verrou.demarrer()
        EtatRaccourcis.fermer(); EtatPressePapiers.fermer(); EtatCapture.annuler(); void EtatPointeur.salve
        // EtatFenetres écoute les événements de Hyprland dès le démarrage : il relit le mode flottant dont dépend le
        // glyphe de l'orange des fenêtres de la coque, avant tout survol d'une gouttière.
        void EtatFenetres.cible
        // EtatEcrans lit les écrans dès le démarrage : la recherche des Paramètres sait s'il y en a plusieurs avant que la
        // page Écran ne soit ouverte, et son IPC « ecrans » répond.
        void EtatEcrans.ecrans
        // Le canal musique d'un casque est suivi dès le démarrage, popover ouvert ou non (L3-05).
        void EtatBluetooth.disponible
        // EtatPartage ouvre ici, et seulement ici, la prise où le portail demande un partage d'écran (L3-02) ; il refuse
        // de lui-même au verrouillage.
        EtatPartage.prise = EtatPartage.priseSession
    }
    Connections {
        target: Verrou
        // onTombe — le bloc part : ce qui pourrait rester ouvert sous lui se ferme. Entrées : aucune. Sortie : aucune.
        // Erreurs : aucune. Dépendances : Lanceur.fermer, Selecteur.annuler, Deconnexion.annuler,
        // EtatRaccourcis.fermer, EtatPressePapiers.fermer, EtatCapture.annuler.
        function onTombe() {
            Lanceur.fermer(); Selecteur.annuler(); Deconnexion.annuler()
            EtatRaccourcis.fermer(); EtatPressePapiers.fermer(); EtatCapture.annuler()
        }
    }
    // SUPER + Tab : Hyprland appelle ce raccourci global à chaque Tab, sans lancer de processus.
    GlobalShortcut {
        appid: "dunei"
        name: "selecteur"
        description: "Sélecteur de fenêtres : ouvrir ou avancer d'un cran"
        // onPressed — chaque pression du raccourci ouvre le sélecteur ou avance la sélection d'un cran. Entrées :
        // aucune (le raccourci global dunei:selecteur, appelé par Hyprland). Sortie : aucune. Erreurs : aucune ;
        // moins de deux fenêtres, rien. Dépendances : Selecteur.avancer.
        onPressed: Selecteur.avancer(1)
    }
    NotificationsReseau {}
    // Avant le Centre : la mémoire de l'attente est rechargée avant que le serveur ne réémette ses notifications.
    MemoireAttente { attente: centre.attente }
    Centre { id: centre }
    FenetreNotifications { centre: centre }
    FenetrePanneau { id: panneauNotifications; centre: centre }
    FenetreRaccourcis {}
    FenetrePressePapiers {}
    FenetreCapture {}
    FenetreVague {}
    FenetrePointeur {}
    FenetreIdentifier {}
}
