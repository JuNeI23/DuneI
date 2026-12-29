pragma Singleton
import QtQuick
import Quickshell

// Registre — liste déclarative des pages de l'application Paramètres.
// Rôle : seule source de la barre latérale, du conteneur de page et de la recherche. Ajouter une page revient à
// ajouter ici une entrée et à écrire son fichier ; la coquille ne change pas.
// Entrées : pages, remplaçable par une coque d'essai, qui éprouve ainsi la coquille sur des pages factices sans lire
// le réseau de la machine.
// Sorties : pages, liste ordonnée de { id, identifiant de la page ; groupe, titre du groupe de la barre latérale ;
// libelle, nom montré ; glyphe, nom freedesktop de l'icône ; teinte, indice dans Theme.color.categorical ;
// composant, URL du fichier de la page (contrat : voir ConteneurPage) ; index, ses réglages recherchables, au format
// de recherche.js : { page, chemin: [string], libelle, motsCles: [string], exige: string } } ; index, l'union des
// index de toutes les pages. Fonction : page.
// Erreurs : aucune.
// Dépendances : Quickshell (Singleton) ; les fichiers de page nommés par composant.
// Ordre (D328) : le groupe « Système » (Notifications, Son, Écran, Apparence) vient avant « Réseau » (Wi-Fi, Filaire, VPN), pour
// que la page la plus lourde à construire, Wi-Fi, ne soit pas celle qui ouvre l'application.
// Pages du réseau : PageWifi, PageFilaire et PageVpn du module Reseau, nommées par leur URL (aucun import : le
// registre ne charge rien). L'index de la page Wi-Fi déclare l'interrupteur, le réseau joint et ses tuiles (proposés
// seulement quand un réseau est joint : exige « joint »), les réseaux enregistrés et le réseau masqué ; celui de la
// page Filaire, la carte « Ethernet » et les profils ; celui de la page VPN, ses connexions. Chaque page suit ces
// ancres dans sa fonction atteindre. Page Notifications (L2-67) : PageNotifications du module Notifications, groupe
// « Système » ; son index déclare « ne pas déranger » et les applications retirées. Page Écran (L2-29) : PageEcran du
// module Luminosite, groupe « Système », teinte 4, la seule qu'aucune autre page ne porte ; son index déclare la
// luminosité et le rétroéclairage du clavier, proposés seulement quand le matériel est repéré (exige « ecran » et
// « clavier », L2-88), précédés des réglages des écrans (L2-102), la disposition et Identifier seulement avec plusieurs
// écrans (exige « ecrans-plusieurs », déclarée par EtatEcrans). Page Son (L2-66) : PageSon du module Audio, groupe « Système », entre Notifications et Écran,
// teinte 5, la sixième de la palette catégorielle ; son index déclare le volume et la sortie audio (proposés seulement
// quand une sortie existe : exige « sortie », le volume menant dans la section Sortie, qui disparaît sans elle), le
// micro (seulement quand une entrée existe : exige « micro » ; les deux conditions sont déclarées par EtatAudio) et
// les applications (« mixeur »). Page Apparence (L2-52) : PageApparence du module Apparence, groupe « Système », après
// Écran, teinte 6, la septième, voisine de celle d'Écran (les pages d'un groupe ont des teintes voisines) ; son index
// déclare le thème, la nuit thématisée, le fond d'écran et le mouvement réduit. Les conditions sont déclarées par les services, voir EtatParametres.declarer.
Singleton {
    property var pages: [
        { id: "notifications", groupe: "Système", libelle: "Notifications", glyphe: "preferences-system-notifications", teinte: 0,
          composant: Qt.resolvedUrl("../Notifications/PageNotifications.qml"), index: [
            { page: "notifications", chemin: ["notifications", "ne-pas-deranger"], libelle: "Ne pas déranger", motsCles: ["silence", "cartes", "retenir"], exige: "" },
            { page: "notifications", chemin: ["notifications", "son"], libelle: "Son", motsCles: ["volume", "sonnerie", "volume des notifications"], exige: "" },
            { page: "notifications", chemin: ["notifications", "retirees"], libelle: "Applications retirées", motsCles: ["ne plus garder", "remettre", "exclure"], exige: "" }
          ] },
        { id: "son", groupe: "Système", libelle: "Son", glyphe: "audio-volume-high", teinte: 5,
          composant: Qt.resolvedUrl("../Audio/PageSon.qml"), index: [
            { page: "son", chemin: ["son", "volume"], libelle: "Volume", motsCles: ["son", "haut-parleurs", "sourdine", "couper le son"], exige: "sortie" },
            { page: "son", chemin: ["son", "sortie"], libelle: "Sortie audio", motsCles: ["haut-parleurs", "casque", "sortie", "appareil"], exige: "sortie" },
            { page: "son", chemin: ["son", "micro"], libelle: "Micro", motsCles: ["entrée", "microphone", "volume du micro", "casque"], exige: "micro" },
            { page: "son", chemin: ["son", "applications"], libelle: "Applications", motsCles: ["mixeur", "volume par application", "flux"], exige: "" }
          ] },
        { id: "ecran", groupe: "Système", libelle: "Écran", glyphe: "video-display", teinte: 4,
          composant: Qt.resolvedUrl("../Luminosite/PageEcran.qml"), index: [
            { page: "ecran", chemin: ["ecran", "disposition"], libelle: "Disposition", motsCles: ["agencement", "position des écrans", "moniteurs", "deuxième écran"], exige: "ecrans-plusieurs" },
            { page: "ecran", chemin: ["ecran", "identifier"], libelle: "Identifier", motsCles: ["numéro des écrans", "moniteurs"], exige: "ecrans-plusieurs" },
            { page: "ecran", chemin: ["ecran", "resolution"], libelle: "Résolution", motsCles: ["définition", "pixels", "taille de l'écran"], exige: "" },
            { page: "ecran", chemin: ["ecran", "frequence"], libelle: "Fréquence", motsCles: ["rafraîchissement", "hertz", "Hz"], exige: "" },
            { page: "ecran", chemin: ["ecran", "echelle"], libelle: "Échelle", motsCles: ["zoom", "taille de l'affichage", "agrandir"], exige: "" },
            { page: "ecran", chemin: ["ecran", "rotation"], libelle: "Rotation", motsCles: ["orientation", "portrait", "paysage", "tourner"], exige: "" },
            { page: "ecran", chemin: ["ecran", "luminosite"], libelle: "Luminosité", motsCles: ["écran", "clarté", "rétroéclairage de l'écran"], exige: "ecran" },
            { page: "ecran", chemin: ["ecran", "clavier"], libelle: "Rétroéclairage du clavier", motsCles: ["touches", "éclairage"], exige: "clavier" }
          ] },
        { id: "apparence", groupe: "Système", libelle: "Apparence", glyphe: "preferences-desktop-theme", teinte: 6,
          composant: Qt.resolvedUrl("../Apparence/PageApparence.qml"), index: [
            { page: "apparence", chemin: ["apparence", "theme"], libelle: "Thème", motsCles: ["jour", "nuit", "clair", "sombre", "mode sombre", "couleurs"], exige: "" },
            { page: "apparence", chemin: ["apparence", "nuit"], libelle: "Nuit thématisée", motsCles: ["famille", "dominante", "teinte du fond"], exige: "" },
            { page: "apparence", chemin: ["apparence", "fond"], libelle: "Fond d'écran", motsCles: ["image", "papier peint", "galerie", "bureau"], exige: "" },
            { page: "apparence", chemin: ["apparence", "accent"], libelle: "Accent", motsCles: ["couleur", "teinte", "pastilles", "nuancier"], exige: "" },
            { page: "apparence", chemin: ["apparence", "intensite"], libelle: "Intensité", motsCles: ["saturation", "sourde", "douce", "vive", "couleur"], exige: "" },
            { page: "apparence", chemin: ["apparence", "gris"], libelle: "Gris de la nuit", motsCles: ["neutres", "teinte des gris", "nuit thématisée", "couleur"], exige: "" },
            { page: "apparence", chemin: ["apparence", "barre"], libelle: "Texte de la barre", motsCles: ["blanc", "noir", "clair", "sombre", "lisible", "barre"], exige: "" },
            { page: "apparence", chemin: ["apparence", "mouvement"], libelle: "Réduire les animations", motsCles: ["mouvement réduit", "transitions", "accessibilité"], exige: "" }
          ] },
        { id: "wifi", groupe: "Réseau", libelle: "Wi-Fi", glyphe: "network-wireless-signal-excellent", teinte: 3,
          composant: Qt.resolvedUrl("../Reseau/PageWifi.qml"), index: [
            { page: "wifi", chemin: ["wifi", "radio"], libelle: "Wi-Fi", motsCles: ["sans fil", "activer", "désactiver", "radio"], exige: "" },
            { page: "wifi", chemin: ["wifi", "joint"], libelle: "Réseau joint", motsCles: ["connecté", "déconnecter", "oublier", "mot de passe", "débit"], exige: "joint" },
            { page: "wifi", chemin: ["wifi", "joint", "ip"], libelle: "Adresse IP", motsCles: ["IPv4", "réseau local"], exige: "joint" },
            { page: "wifi", chemin: ["wifi", "joint", "routeur"], libelle: "Routeur", motsCles: ["passerelle", "box"], exige: "joint" },
            { page: "wifi", chemin: ["wifi", "joint", "depuis"], libelle: "Connecté depuis", motsCles: ["durée"], exige: "joint" },
            { page: "wifi", chemin: ["wifi", "enregistres"], libelle: "Réseaux enregistrés", motsCles: ["profils", "connus"], exige: "" },
            { page: "wifi", chemin: ["wifi", "masque"], libelle: "Réseau masqué", motsCles: ["caché", "SSID"], exige: "" }
          ] },
        { id: "filaire", groupe: "Réseau", libelle: "Filaire", glyphe: "network-wired", teinte: 2,
          composant: Qt.resolvedUrl("../Reseau/PageFilaire.qml"), index: [
            { page: "filaire", chemin: ["filaire", "ethernet"], libelle: "Ethernet", motsCles: ["câble", "adresse matérielle", "MAC", "débit"], exige: "" },
            { page: "filaire", chemin: ["filaire", "profils"], libelle: "Profils filaires", motsCles: ["enregistrés", "connexion automatique", "priorité"], exige: "" }
          ] },
        { id: "vpn", groupe: "Réseau", libelle: "VPN", glyphe: "network-vpn", teinte: 1,
          composant: Qt.resolvedUrl("../Reseau/PageVpn.qml"), index: [
            { page: "vpn", chemin: ["vpn", "connexions"], libelle: "Connexions VPN", motsCles: ["tunnel", "WireGuard", "OpenVPN"], exige: "" }
          ] }
    ]
    readonly property var index: [].concat(...pages.map(p => p.index))

    // page — entrée du registre d'un identifiant. Entrée : id, identifiant de page. Sortie : l'entrée, ou undefined
    // si aucune page ne porte cet identifiant. Erreurs : aucune. Dépendances : pages.
    function page(id) { return pages.find(p => p.id === id) }
}
