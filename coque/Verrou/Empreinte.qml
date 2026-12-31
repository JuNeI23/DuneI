import QtQuick
import Quickshell.Services.Pam
import "../Theme"
import "verrou.js" as Logique

// Empreinte — la vérification par le doigt de l'écran verrouillé, en parallèle du mot de passe (L2-37, approche A).
// Rôle : tient un PamContext sur une pile qui ne contient que l'empreinte (dunei-empreinte : faillock preauth puis
// pam_fprintd, max-tries=1, sans limite de temps). Il tourne tant que actif est vrai et s'abandonne (abort) dès
// qu'il devient
// faux. Chaque issue passe par Logique.suiteEmpreinte : un doigt reconnu émet reconnu() ; un doigt refusé émet refuse()
// puis relance après le délai de relance ; un compte bloqué relance après le délai de blocage, sans signal ; une erreur
// (lecteur réclamé, absent, aucun doigt enregistré) relance après le délai de relance, et trois erreurs dont chacune
// suit la précédente de moins de 2 s arrêtent les relances, jusqu'à reprendre() ou jusqu'au verrou suivant. Aucun
// message de PAM n'est lu ni comparé : ils sont traduits, seuls les PamResult décident. Une question de la pile (aucune
// n'est prévue) reste sans réponse.
// Entrées : actif (la vérification doit tourner : verrou tenu, contenu montré, déverrouillage non commencé) ; pile et
// dossierPile (la pile PAM et son dossier, remplacés par les essais) ; relance et blocage (délais en ms, les jetons par
// défaut) ; reprendre() ; renouveler().
// Sorties : signaux reconnu() (le verrou peut se lever) et refuse() (un doigt a été lu et refusé).
// Erreurs : start() faux (pile illisible) compte comme une erreur ; error() de PamContext est suivi d'un
// completed(PamResult.Error), seul traité, pour qu'une même erreur ne compte pas deux fois.
// Dépendances : quickshell ≥ 0.3 (Quickshell.Services.Pam), Theme.motion.delays (empreinteRelance, empreinteBlocage),
// verrou.js (suiteEmpreinte).
Item {
    id: empreinte

    property bool actif: false
    property string pile: "dunei-empreinte"
    property string dossierPile: "/etc/pam.d"
    property int relance: Theme.motion?.delays.empreinteRelance ?? 1000
    property int blocage: Theme.motion?.delays.empreinteBlocage ?? 60000

    // Instants des erreurs récentes, rendus par suiteEmpreinte et réinjectés à chaque issue ; vrai après un arrêt.
    property var erreurs: []
    property bool arrete: false

    signal reconnu()
    signal refuse()

    // lancer — ouvre une vérification si elle doit tourner et qu'aucune ne court.
    // Entrées, sortie : aucune. Erreurs : start() faux est traité comme une erreur de PAM.
    // Dépendances : actif, pam, suivre.
    function lancer() {
        if (!actif || pam.active) return
        if (!pam.start()) suivre("erreur")
    }

    // suivre — applique la décision de suiteEmpreinte à une issue : signal, relance différée ou arrêt.
    // Entrée : resultat, « succes », « refus », « bloque » ou « erreur ». Sortie : erreurs, arrete ; reconnu() ou
    // refuse() ; la minuterie de relance armée au délai décidé (le délai de relance, y compris pour un refus, hors du
    // gestionnaire de PamContext). Erreurs : aucune. Dépendances : verrou.js (suiteEmpreinte), relance, blocage, suite.
    function suivre(resultat) {
        const s = Logique.suiteEmpreinte(resultat, erreurs, Date.now(), relance, blocage)
        erreurs = s.erreurs
        arrete = s.action === "arret"
        if (s.action === "reconnu") { reconnu(); return }
        if (s.action === "refuse") refuse()
        if (arrete) return
        suite.interval = s.delai
        suite.restart()
    }

    // reprendre — relance une empreinte arrêtée après des erreurs en chaîne (lecteur resté réclamé) ; appelé à chaque
    // touche et à chaque mouvement du pointeur sur le verrou. Entrées, sortie : aucune. Erreurs : sans effet si
    // l'empreinte n'est pas arrêtée ou ne doit pas tourner. Dépendances : arrete, actif, lancer.
    function reprendre() {
        if (!arrete || !actif) return
        arrete = false
        lancer()
    }

    // renouveler — abandonne la vérification en cours et en ouvre une neuve aussitôt. Au réveil, fprintd vient d'être
    // arrêté (D411) : pam_fprintd met jusqu'à une seconde à le constater, puis la relance en attend une autre (D460).
    // Entrées, sortie : aucune. Erreurs : sans effet si l'empreinte ne doit pas tourner.
    // Dépendances : actif, suite, pam, lancer.
    function renouveler() {
        if (!actif) return
        suite.stop()
        if (pam.active) pam.abort()
        arrete = false
        erreurs = []
        lancer()
    }

    // onActifChanged — actif (nouveau verrou) : l'arrêt et la chaîne d'erreurs du verrou précédent sont levés, et la
    // vérification démarre ; inactif : la relance prévue est annulée et la vérification en cours abandonnée, le
    // lecteur étant rendu. Relevé au banc : abort() est synchrone et n'émet ni completed ni error.
    // Entrées, sortie : aucune. Erreurs : aucune. Dépendances : lancer, suite, pam.
    onActifChanged: {
        if (actif) { arrete = false; erreurs = []; lancer(); return }
        suite.stop()
        if (pam.active) pam.abort()
    }

    PamContext {
        id: pam
        configDirectory: empreinte.dossierPile
        config: empreinte.pile

        // onCompleted — traduit le PamResult en issue de suiteEmpreinte : Success, MaxTries (doigt refusé), Failed
        // (compte bloqué par faillock, aucun doigt lu), toute autre valeur étant une erreur. Entrée : result.
        onCompleted: result => empreinte.suivre(result === PamResult.Success ? "succes"
                                                : result === PamResult.MaxTries ? "refus"
                                                : result === PamResult.Failed ? "bloque" : "erreur")
    }

    Timer { id: suite; onTriggered: empreinte.lancer() }
}
