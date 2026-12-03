pragma Singleton
import QtQuick
import Quickshell
import Quickshell.Io
import "luminosite.js" as Luminosite
import "../Theme"
import "../Parametres"

// EtatLuminosite — source unique de la luminosité de l'écran et du rétroéclairage du clavier pour toute la coque (L2-29).
// Rôle : repère au démarrage le premier périphérique de classe backlight et le premier rétroéclairage de clavier
// (*::kbd_backlight), relit la valeur matérielle avant chaque appui (un changement extérieur, par dunei-attenuer, est
// adopté sans annonce), avance la cible d'un pas de 5 points perçus (10 sur une touche tenue), la fait glisser par un ressort nommé et envoie
// chaque valeur intermédiaire à logind, une écriture à la fois, la dernière valeur demandée l'emportant.
// Entrées : racineEcran, racineLeds, dossiers des classes du noyau (surchargés par la coque d'essai) ; ecrivain,
//          préfixe de la commande d'écriture, auquel s'ajoutent la classe, le nom du périphérique et la valeur.
// Sorties : present, vrai si un écran réglable est repéré ; percu, luminosité perçue animée (0 à 100) ; cible, cran
//          visé (entier) ; clavierPresent, clavier, niveau brut du clavier, etatsClavier, niveaux proposés ;
//          annonceCourante et signal annoncer(annonce), objet { genre: "luminosite", appareil, texte, coupe, butee } ;
//          monter(), baisser(), regler(p), reglerClavier(niveau) ; IPC « luminosite » (monter, baisser, niveau).
// Erreurs : aucune ; sans périphérique, les fonctions sont sans effet. Un échec d'écriture (écrivain introuvable,
//          « luminosite : écriture impossible », ou refus, « luminosite : écriture refusée, code <n> : <erreur> »)
//          s'écrit une fois par série d'échecs au journal de Quickshell et n'empêche pas l'écriture suivante.
// Dépendances : EtatParametres (declarer), quickshell ≥ 0.3 (Quickshell.Io : Process, StdioCollector, FileView, IpcHandler), luminosite.js,
//              Theme (Ressort, mouvement réduit), sh, busctl et logind (méthode Session.SetBrightness).
Singleton {
    id: etat

    property string racineEcran: "/sys/class/backlight"
    property string racineLeds: "/sys/class/leds"
    property list<string> ecrivain: ["busctl", "call", "org.freedesktop.login1", "/org/freedesktop/login1/session/auto",
                                     "org.freedesktop.login1.Session", "SetBrightness", "ssu"]

    // Valeur brute minimale qui laisse l'écran lisible : la luminosité ne descend jamais dessous (fiche, « -n2 »).
    readonly property int plancher: 2
    property string ecran: ""
    property int maxEcran: 0
    readonly property bool present: ecran !== "" && maxEcran > plancher
    readonly property real percu: ressort.value
    property int cible: 0
    property string nomClavier: ""
    property int maxClavier: 0
    readonly property bool clavierPresent: nomClavier !== "" && maxClavier > 0
    property int clavier: 0
    readonly property var etatsClavier: Luminosite.etatsClavier(maxClavier)
    property var annonceCourante: null
    signal annoncer(var annonce)

    // Point de départ du prochain pas : la cible après un réglage de la coque, la valeur relue exacte (hors grille)
    // après un changement extérieur.
    property real _depart: 0
    // Dernière valeur brute de l'écran demandée à l'écrivain, ou relue : sert à écarter les doublons d'une image à
    // l'autre et à reconnaître un changement extérieur.
    property int _demande: -1
    // Écritures en attente par classe ("backlight", "leds") : [nom, valeur], la dernière demandée remplaçant la
    // précédente.
    property var _attente: ({})
    // Vrai pendant qu'une valeur relue est posée sur le ressort, pour qu'elle ne soit pas réécrite.
    property bool _silence: false
    // Vrai depuis un échec d'écriture jusqu'à la prochaine réussite : une série d'échecs ne s'écrit qu'une fois au
    // journal, au lieu d'une ligne par image du fondu.
    property bool _enEchec: false
    // Instant du dernier appui, en millisecondes : des appuis rapprochés trahissent une touche tenue.
    property real _dernierAppui: 0

    // Le repérage attend la fin du code en cours : la coque d'essai surcharge les racines juste après la création.
    // Le matériel repéré est déclaré aux Paramètres, dont la recherche ne propose la luminosité et le rétroéclairage
    // du clavier que sur une machine qui les a (L2-88).
    Component.onCompleted: { declarer(); Qt.callLater(reperer) }
    onPresentChanged: declarer()
    onClavierPresentChanged: declarer()
    onRacineEcranChanged: Qt.callLater(reperer)
    onRacineLedsChanged: Qt.callLater(reperer)

    // Chaque image du fondu envoie sa valeur brute, sauf doublon ou valeur relue.
    onPercuChanged: {
        if (_silence || !present) return
        const brut = Luminosite.versBrut(percu, maxEcran, plancher)
        if (brut === _demande) return
        _demande = brut
        ecrire("backlight", ecran, brut)
    }

    // declarer — déclare aux Paramètres les conditions « ecran » et « clavier », vraies quand le périphérique est
    // repéré. Entrées, sortie, erreurs : aucune. Dépendances : EtatParametres.declarer, present, clavierPresent.
    function declarer() {
        EtatParametres.declarer("ecran", present)
        EtatParametres.declarer("clavier", clavierPresent)
    }

    // reperer — lance le repérage des périphériques. Entrées : aucune. Sortie : aucune ; voir adopter.
    // Erreurs : aucune (des racines absentes donnent des périphériques absents). Dépendances : reperage.
    function reperer() { reperage.running = false; reperage.running = true }

    // adopter — retient les périphériques repérés et lit leurs valeurs. Pendant un fondu ou une écriture (ressort en
    // mouvement, écrivain actif, valeur en attente), les fichiers portent encore une valeur en chemin : les niveaux
    // courants sont gardés, pour que l'ouverture de la page Écran ne coupe pas un fondu.
    // Entrée : texte, sortie du repérage, lignes « ecran <nom> » et « clavier <nom> ». Sortie : aucune ; journal
    // « luminosite : repéré ». Erreurs : aucune. Dépendances : lireEntier, poserLu, fichiers, ressort, ecriture.
    function adopter(texte) {
        const nom = genre => (texte.match(new RegExp("^" + genre + " (.+)$", "m")) ?? [])[1] ?? ""
        const libre = !ecriture.running && !_attente.backlight && !_attente.leds
        ecran = nom("ecran")
        nomClavier = nom("clavier")
        maxEcran = ecran ? lireEntier(fichierMaxEcran) : 0
        maxClavier = nomClavier ? lireEntier(fichierMaxClavier) : 0
        if (clavierPresent && libre) clavier = lireEntier(fichierClavier)
        if (present && libre && !ressort.moving) poserLu(lireEntier(fichierEcran))
        console.log("luminosite : repéré, écran « " + ecran + " », clavier « " + nomClavier + " »")
    }

    // lireEntier — relit un fichier du noyau et rend sa valeur entière.
    // Entrée : fichier, un FileView à lecture bloquante. Sortie : l'entier lu, 0 si le fichier manque ou est illisible.
    // Erreurs : aucune. Dépendances : aucune.
    function lireEntier(fichier) { fichier.reload(); return parseInt(fichier.text()) || 0 }

    // poserLu — adopte une valeur brute relue : le ressort s'y pose sans fondu, sans écriture ni annonce.
    // Entrée : brut, valeur brute de l'écran. Sortie : aucune. Erreurs : aucune. Dépendances : luminosite.js, ressort.
    function poserLu(brut) {
        _depart = Luminosite.versPercu(brut, maxEcran, plancher)
        _demande = brut
        cible = Math.round(_depart)
        _silence = true
        ressort.cible = _depart
        ressort.poser()
        _silence = false
    }

    // relire — relit l'écran avant un appui et adopte un changement extérieur. Un changement n'est reconnu qu'au repos
    // de l'écrivain : pendant une écriture, le fichier peut encore porter la valeur précédente.
    // Entrées : aucune. Sortie : le point de départ du prochain pas. Erreurs : aucune. Dépendances : lireEntier, poserLu.
    function relire() {
        const brut = lireEntier(fichierEcran)
        if (!ecriture.running && !_attente.backlight && brut !== _demande) poserLu(brut)
        return _depart
    }

    // definirCible — fixe une nouvelle cible ; le ressort y glisse depuis sa position et sa vitesse courantes, ou s'y
    // pose sous mouvement réduit. Entrée : p, cran entier de 0 à 100. Sortie : aucune. Erreurs : aucune.
    // Dépendances : ressort.
    function definirCible(p) {
        cible = p
        _depart = p
        ressort.cible = p
        ressort.reprendre(ressort.value, ressort.vitesse())
    }

    // pas — avance d'un cran dans un sens et l'annonce, butée comprise ; le cran double quand la touche est tenue.
    // Entrée : sens, +1 ou -1. Sortie : aucune. Erreurs : aucune ; sans écran réglable, ni écriture ni annonce.
    // Dépendances : relire, luminosite.js, emettre.
    function pas(sens) {
        if (!present) return
        const maintenant = Date.now()
        const taille = Luminosite.taillePas(maintenant - _dernierAppui)
        _dernierAppui = maintenant
        const suivant = Luminosite.pasSuivant(relire(), sens, taille)
        if (!suivant.butee) definirCible(suivant.p)
        emettre(suivant.butee)
    }

    // monter, baisser — un cran de 5 points perçus vers le haut ou vers le bas. Entrées : aucune. Sortie : aucune.
    // Erreurs : aucune. Dépendances : pas.
    function monter() { pas(1) }
    function baisser() { pas(-1) }

    // regler — fixe la luminosité perçue, sans annonce (jauge de la page Écran). Entrée : p, réel ramené à un entier
    // de [0, 100]. Sortie : aucune. Erreurs : aucune ; sans écran réglable, sans effet. Dépendances : relire, definirCible.
    function regler(p) {
        if (!present) return
        relire()
        definirCible(Math.round(Math.min(100, Math.max(0, p))))
    }

    // reglerClavier — fixe le niveau brut du rétroéclairage du clavier, sans fondu. Entrée : niveau, entier ramené à
    // [0, maxClavier]. Sortie : aucune. Erreurs : aucune ; sans clavier rétroéclairé, sans effet. Dépendances : ecrire.
    function reglerClavier(niveau) {
        if (!clavierPresent) return
        clavier = Math.min(maxClavier, Math.max(0, niveau))
        ecrire("leds", nomClavier, clavier)
    }

    // emettre — construit l'annonce, la retient dans annonceCourante et l'émet. Entrée : butee, « haut », « bas » ou
    // « ». Sortie : aucune ; signal annoncer. Erreurs : aucune. Dépendances : aucune.
    function emettre(butee) {
        annonceCourante = { genre: "luminosite", appareil: "", texte: "", coupe: false, butee: butee }
        annoncer(annonceCourante)
    }

    // ecrire — demande une écriture ; elle part aussitôt si l'écrivain est libre, sinon à sa sortie, et remplace toute
    // valeur en attente de la même classe. Entrées : classe, « backlight » ou « leds » ; nom, le périphérique ;
    // valeur, brute. Sortie : aucune. Erreurs : aucune. Dépendances : envoyer.
    function ecrire(classe, nom, valeur) {
        _attente[classe] = [nom, valeur]
        if (!ecriture.running) envoyer()
    }

    // envoyer — lance la prochaine écriture en attente, l'écran d'abord. Entrées : aucune. Sortie : aucune.
    // Erreurs : voir l'écrivain (ecriture). Dépendances : ecriture, ecrivain.
    function envoyer() {
        const classe = ["backlight", "leds"].find(c => _attente[c])
        if (!classe || ecriture.running) return
        const [nom, valeur] = _attente[classe]
        delete _attente[classe]
        ecriture.command = ecrivain.concat([classe, nom, String(valeur)])
        ecriture.sorti = false
        ecriture.running = true
    }

    // signalerEchec — écrit un échec d'écriture au journal, une seule fois par série d'échecs.
    // Entrée : message, le texte de l'avertissement. Sortie : aucune. Erreurs : aucune. Dépendances : _enEchec.
    function signalerEchec(message) {
        if (!_enEchec) console.warn(message)
        _enEchec = true
    }

    // Fondu de la luminosité perçue : ressort décéléré, sans dépassement, posé d'un coup sous mouvement réduit.
    Ressort {
        id: ressort
        transition: "reflow"
        nature: "deplacement"
    }

    // Écrivain unique : à sa sortie, la valeur en attente part (après la fin du gestionnaire en cours). Un code non nul
    // s'écrit au journal avec la sortie d'erreur de l'écrivain ; un écrivain qui ne démarre pas (introuvable : Quickshell
    // émet alors running faux sans exited, de façon synchrone ou non) aussi. La file continue dans les deux cas.
    Process {
        id: ecriture
        // Vrai une fois exited reçu : un processus qui s'arrête sans l'avoir émis n'a jamais démarré.
        property bool sorti: true
        onRunningChanged: if (!running) {
            if (!sorti) etat.signalerEchec("luminosite : écriture impossible, écrivain « " + command[0] + " » introuvable")
            sorti = true
            Qt.callLater(etat.envoyer)
        }
        onExited: code => {
            sorti = true
            if (code === 0) etat._enEchec = false
            else etat.signalerEchec("luminosite : écriture refusée, code " + code + " : " + erreurs.text.trim())
        }
        stderr: StdioCollector { id: erreurs }
    }

    // Repérage : premier dossier de la classe backlight, premier rétroéclairage de clavier, par leur max_brightness.
    Process {
        id: reperage
        command: ["sh", "-c", 'for d in "$1"/*/; do [ -r "$d/max_brightness" ] && { echo "ecran $(basename "$d")"; break; }; done; '
                  + 'for d in "$2"/*::kbd_backlight/; do [ -r "$d/max_brightness" ] && { echo "clavier $(basename "$d")"; break; }; done; true',
                  "sh", etat.racineEcran, etat.racineLeds]
        stdout: StdioCollector { onStreamFinished: etat.adopter(text) }
    }

    // Fichiers du noyau, lus d'un bloc à la demande (reload puis text) : sysfs ne signale pas ses changements.
    FileView { id: fichierEcran; path: etat.ecran ? etat.racineEcran + "/" + etat.ecran + "/brightness" : ""; blockAllReads: true; printErrors: false }
    FileView { id: fichierMaxEcran; path: etat.ecran ? etat.racineEcran + "/" + etat.ecran + "/max_brightness" : ""; blockAllReads: true; printErrors: false }
    FileView { id: fichierClavier; path: etat.nomClavier ? etat.racineLeds + "/" + etat.nomClavier + "/brightness" : ""; blockAllReads: true; printErrors: false }
    FileView { id: fichierMaxClavier; path: etat.nomClavier ? etat.racineLeds + "/" + etat.nomClavier + "/max_brightness" : ""; blockAllReads: true; printErrors: false }

    IpcHandler {
        target: "luminosite"

        // monter, baisser — voir les fonctions du singleton. Entrées : aucune. Sortie : aucune. Erreurs : aucune.
        // Dépendances : etat.
        function monter(): void { etat.monter() }
        function baisser(): void { etat.baisser() }

        // niveau — lecture du cran visé. Entrées : aucune. Sortie : le pourcentage perçu entier, en texte.
        // Erreurs : aucune. Dépendances : etat.cible.
        function niveau(): string { return String(etat.cible) }
    }
}
