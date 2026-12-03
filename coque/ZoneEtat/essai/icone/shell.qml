import QtQuick
import Quickshell
import Quickshell.Io
import "Theme"
import "ZoneEtat"

// Coque d'essai de l'icône tierce, sans aucune fenêtre.
// Rôle : pose une IconeTierce sur le premier élément SNI du bus privé et expose par IPC (cible « icone ») ce que
// tests/test_zone_etat.py lit : opacité, source de l'image, colorisation, ouverture, boule d'attention, taille. Un
// clic et la molette ne se simulent pas sans fenêtre : l'essai appelle les signaux de l'icône (clicked, secondaire)
// et sa fonction defiler, que les gestes réels déclenchent eux aussi.
// Entrées : DBUS_SESSION_BUS_ADDRESS, posée par le test ; commandes IPC etat, cliquer, defiler, ouvrir.
// Sorties : « icone : prêt » au démarrage ; etat rend un JSON, les autres commandes ne rendent rien.
// Erreurs : sans élément sur le bus, etat rend « {} ». Dépendances : quickshell ≥ 0.3, IconeTierce et EtatZone par
// le lien ZoneEtat, Theme par son lien (Quickshell ne suit pas les imports hors du dossier de la coque).
ShellRoot {
    Component.onCompleted: console.log("icone : prêt")

    IconeTierce {
        id: icone
        item: EtatZone.elements[0] ?? null
    }

    IpcHandler {
        target: "icone"

        // etat — décrit l'icône tierce. Entrées : aucune. Sortie : JSON {present, opacite, cible, source, icone,
        // colorisation, ouvert, presence, descente, largeur, hauteur, boule: {opacite, effective, largeur, x, y, couleur,
        // encre}} ; « {} » sans élément. Erreurs : aucune. Dépendances : icone, Theme.
        function etat(): string {
            if (!icone.item) return "{}"
            const b = icone.pastille.boule
            return JSON.stringify({present: true, opacite: icone.opacite.value, cible: icone.opacite.cible,
                source: String(icone.image.source), icone: icone.item.icon,
                colorisation: icone.ombre.colorization, ouvert: icone.ouvert, presence: icone.presence,
                descente: icone.contentItem.mapToItem(icone, 0, 0).y, largeur: icone.cadre.width,
                hauteur: icone.cadre.height,
                boule: {opacite: b.opacity, effective: b.opacity * icone.cadre.opacity * icone.contentItem.opacity, largeur: b.width, x: b.x, y: b.y, couleur: String(b.color),
                        encre: String(Theme.texteBureau)}})
        }

        // cliquer — clic gauche (« gauche ») ou droit (« droit ») sur l'icône, par ses signaux.
        // Entrée : bouton. Sortie : aucune. Erreurs : aucune. Dépendances : icone (clicked, secondaire).
        function cliquer(bouton: string): void { bouton === "droit" ? icone.secondaire() : icone.clicked() }

        // defiler — un cran de molette. Entrée : angle, l'angleDelta.y d'un cran (120 vers le haut). Sortie :
        // aucune. Erreurs : aucune. Dépendances : icone (defiler).
        function defiler(angle: int): void { icone.defiler(angle) }

        // ouvrir — ouvre ou ferme le menu, comme le ferait son popover. Entrée : valeur. Sortie : aucune.
        // Erreurs : aucune. Dépendances : icone.
        function ouvrir(valeur: bool): void { icone.ouvert = valeur }
    }
}
