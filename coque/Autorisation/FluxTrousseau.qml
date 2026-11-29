import QtQuick
import "saisie.js" as Saisie

// FluxTrousseau — une demande de gnome-keyring, de même forme que l'AuthFlow de polkit employé par Autorisation (L2-25).
// Rôle : porte les textes d'une demande reçue du pont (recevoir), transmet la réponse ou l'annulation sur l'entrée du
// pont, et rend compte de l'issue par les signaux et propriétés d'AuthFlow. Pour un nouveau mot de passe (nouveau), la
// première saisie est gardée hors de toute propriété (saisie.js), le titre passe à « Confirmer » et la saisie se rouvre ; à la seconde,
// deux saisies égales partent au pont, deux saisies différentes donnent un échec et le retour au titre « Créer le
// trousseau », sans rien envoyer ; ses deux saisies portent le bouton « Créer ». Une confirmation (demande « confirm », « Store passwords unencrypted? » après une
// création) prend le titre « Confirmer », son message reçu et le bouton « Autoriser » du cadre, et se soumet sans
// texte ; une demande de mot de passe garde le titre choisi par le pont et le bouton « Ouvrir ». Le mot de passe ne
// fait que passer de submit à canal.write : il n'est ni journalisé, ni gardé dans une propriété lisible, ni rendu par
// l'IPC.
// Entrées : canal, le Process du pont (write) ; recevoir(m), un message « demande » du pont ; submit(texte),
//           cancelAuthenticationRequest(), suspendre() (Autorisation) ; redemander(m), poursuivre(m), reussir(),
//           abandonner(), appelées par AgentTrousseau.
// Sorties : genre (« trousseau »), demande (« password » ou « confirm »), titre, bouton, message, description,
//           avertissement, nouveau, repondu (une réponse est partie au pont), ecart (échec par deux saisies
//           différentes), actionId, supplementaryMessage, supplementaryIsError, isResponseRequired, isCompleted,
//           isSuccessful, isCancelled ; signaux authenticationFailed(), authenticationSucceeded().
// Erreurs : aucune ; une soumission hors saisie ou après la fin est ignorée. Dépendances : QtQuick, saisie.js (première saisie, une copie par flux), AgentTrousseau.
QtObject {
    id: flux

    readonly property string genre: "trousseau"
    property var canal: null
    property string demande: "password"
    property string titre: ""
    readonly property string bouton: demande === "confirm" ? "Autoriser" : nouveau ? "Créer" : "Ouvrir"
    property string message: ""
    property string description: ""
    property string avertissement: ""
    property bool nouveau: false
    property bool repondu: false
    // Vrai quand le dernier échec vient de deux saisies de création différentes, faux pour un mot de passe refusé.
    property bool ecart: false
    readonly property string actionId: ""
    readonly property string supplementaryMessage: ""
    readonly property bool supplementaryIsError: false
    property bool isResponseRequired: true
    property bool isCompleted: false
    property bool isSuccessful: false
    property bool isCancelled: false

    signal authenticationFailed()
    signal authenticationSucceeded()

    // recevoir — pose les textes d'une demande du pont. Entrée : m, {demande, titre, message, description,
    // avertissement, nouveau}. Sortie : les propriétés du même nom ; un nouveau mot de passe prend le message
    // « Mot de passe de session » (fiche), une confirmation le titre « Confirmer » ; une première saisie gardée est
    // oubliée. Erreurs : aucune ; un champ absent
    // donne une chaîne vide, ou faux. Dépendances : aucune.
    function recevoir(m) {
        demande = m.demande === "confirm" ? "confirm" : "password"
        nouveau = m.nouveau === true
        // gcr n'envoie pas de titre pour une confirmation : « Confirmer » le donne (arbitrage du contrôleur).
        titre = demande === "confirm" ? "Confirmer" : m.titre ?? ""
        message = nouveau ? "Mot de passe de session" : (m.message ?? "")
        description = m.description ?? ""
        avertissement = m.avertissement ?? ""
        ecart = false
        Saisie.oublier()
    }

    // envoyer — écrit une ligne JSON sur l'entrée du pont. Entrée : objet, le message. Sortie : aucune. Erreurs : aucune ;
    // sans canal, rien ne part. Dépendances : canal.write.
    function envoyer(objet) { canal?.write(JSON.stringify(objet) + "\n") }

    // submit — transmet la réponse saisie : confirmation pour une demande « confirm », mot de passe sinon, après une
    // seconde saisie égale pour un nouveau mot de passe. Entrée : texte, la saisie. Sortie : repondu, isResponseRequired,
    // titre ; texte oublié aussitôt envoyé ou gardé. Erreurs : deux saisies différentes : authenticationFailed() et
    // retour à la première ; hors saisie ou après la fin, rien. Dépendances : envoyer, saisie.js.
    function submit(texte) {
        if (!isResponseRequired || isCompleted) return
        isResponseRequired = false
        if (demande === "confirm") { envoyer({ confirme: true }); repondu = true; return }
        if (nouveau && !Saisie.gardee()) {
            Saisie.garder(texte)
            texte = ""
            titre = "Confirmer"
            isResponseRequired = true
            return
        }
        if (nouveau && !Saisie.egale(texte)) {
            Saisie.oublier()
            texte = ""
            titre = "Créer le trousseau"
            ecart = true
            authenticationFailed()
            isResponseRequired = true
            return
        }
        Saisie.oublier()
        envoyer({ reponse: texte })
        texte = ""
        repondu = true
    }

    // suspendre — la demande est écartée de l'îlot par une demande polkit, sans être annulée : une première saisie de
    // création gardée est oubliée et le titre revient à « Créer le trousseau », pour qu'aucun mot de passe ne reste en
    // mémoire pendant l'attente ; la demande du pont reste en suspens. Entrées : aucune. Sortie : titre ; première
    // saisie oubliée. Erreurs : aucune ; hors création, rien. Dépendances : saisie.js.
    function suspendre() {
        if (!nouveau || !Saisie.gardee()) return
        Saisie.oublier()
        titre = "Créer le trousseau"
    }

    // cancelAuthenticationRequest — refuse la demande : le pont répond « no » au client. Entrées : aucune. Sortie :
    // isCancelled, isCompleted ; première saisie oubliée. Erreurs : aucune ; une demande déjà close ne change pas.
    // Dépendances : envoyer.
    function cancelAuthenticationRequest() {
        if (isCompleted) return
        envoyer({ annule: true })
        abandonner()
    }

    // redemander — gnome-keyring redemande après un mot de passe refusé : échec, puis saisie rouverte avec les textes
    // reçus. Entrée : m, la nouvelle demande. Sortie : textes, repondu faux, isResponseRequired vrai ; signal
    // authenticationFailed(). Erreurs : aucune. Dépendances : recevoir.
    function redemander(m) {
        recevoir(m)
        repondu = false
        authenticationFailed()
        isResponseRequired = true
    }

    // poursuivre — la session passe à une autre étape après une réponse acceptée (confirm après password-new) : la
    // saisie se rouvre sur les textes reçus, sans échec. Entrée : m, la nouvelle demande. Sortie : textes, repondu faux,
    // isResponseRequired vrai. Erreurs : aucune. Dépendances : recevoir.
    function poursuivre(m) {
        recevoir(m)
        repondu = false
        isResponseRequired = true
    }

    // reussir — la session de demandes s'est fermée après une réponse : la demande est accordée. Entrées : aucune.
    // Sortie : isSuccessful, isCompleted ; signal authenticationSucceeded(). Erreurs : aucune. Dépendances : aucune.
    function reussir() {
        isResponseRequired = false
        isSuccessful = true
        isCompleted = true
        authenticationSucceeded()
    }

    // abandonner — la demande se clôt sans être accordée (annulation, fin sans réponse, pont mort). Entrées : aucune.
    // Sortie : isCancelled, isCompleted ; première saisie oubliée. Erreurs : aucune. Dépendances : saisie.js.
    function abandonner() {
        Saisie.oublier()
        isResponseRequired = false
        isCancelled = true
        isCompleted = true
    }
}
