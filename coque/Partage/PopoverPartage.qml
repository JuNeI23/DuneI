import QtQuick
import QtQuick.Layouts
import "../Theme"
import "../Composants"

// PopoverPartage — popover des partages d'écran en cours, ancré sous leur témoin dans la barre (L3-02).
// Rôle : même motif que le popover de l'énergie, compact, carré, sur le verre, sans contour. Une ligne par partage : le
// glyphe du témoin, « Partage en cours », ce qui est partagé, puis « Arrêter » en texte. Popover ouvert, une ligne arrive
// et part en fondu, sa hauteur avec elle, et ses voisines glissent. Le dernier partage terminé ferme le popover, qui
// garde ses lignes pendant son fondu ; elles sont refaites sans mouvement tant qu'il est fermé. Popover de la barre
// (D108) : en ouvrir un autre le ferme ; il se ferme 1,5 s après le départ de la souris.
// Entrées : ancre, l'indicateur de la barre ; ouvert, à affecter (voir Overlay) ; etat, la source des partages
// (partages, arreter), EtatPartage par défaut.
// Sorties : ferme(), voir Overlay ; panneau, le contenu construit (null sans lui), avec lignes (le Repeater), lu par les
// essais ; fonduContenu, fonduDisque, disque, reinitialiser(), le contrat de l'hôte des popovers.
// Erreurs : aucune. Dépendances : Overlay (famille contextuel), Bouton, Icone, Texte, VueCurseur, Ressort, Theme (space,
// icons, color), EtatPartage.
// Cotes : panneau de 70 * space.scale[0] (280) ; glyphe et texte à space.scale[2] (12) du bord et l'un de l'autre.
Overlay {
    id: popover

    property var etat: EtatPartage
    // Écrit par le panneau seul, à sa construction et à sa destruction.
    property Item panneau: null

    famille: "contextuel"
    exclusif: true
    fermeAuDepart: true

    // Ligne — un partage. Entrées : cle, l'identifiant du nœud ; libelle ; entre, vrai pour une arrivée animée ; partant,
    // vrai une fois le partage terminé. Sorties : titre, bouton ; retrait du modèle, la ligne repliée. Erreurs : aucune.
    // Dépendances : popover.etat, modele (par panneau.retirer), Ressort, Icone, Texte, Bouton.
    component Ligne: Item {
        id: ligne
        required property int cle
        required property string libelle
        required property bool entre
        required property bool partant
        property Item panneau
        property bool posee: !entre
        readonly property string titre: titre.text
        readonly property alias bouton: bouton
        readonly property bool partie: partant && apparition.value <= 0 && !apparition.moving

        width: panneau.width
        height: bloc.implicitHeight * Math.max(0, apparition.place())
        opacity: Math.max(0, Math.min(1, apparition.value))
        clip: true
        Component.onCompleted: if (!posee) Qt.callLater(() => posee = true)
        // Une fonction propre à chaque appel : Qt.callLater fusionne les appels d'une même fonction.
        onPartieChanged: if (partie) Qt.callLater(() => panneau.retirer(cle))

        Ressort { id: apparition; transition: "state"; nature: "fondu"; cible: ligne.posee && !ligne.partant ? 1 : 0 }

        ColumnLayout {
            id: bloc
            width: parent.width
            spacing: Theme.space?.scale[0] ?? 0

            RowLayout {
                Layout.topMargin: Theme.space?.scale[0] ?? 0
                Layout.leftMargin: Theme.space?.scale[2] ?? 0
                Layout.rightMargin: Theme.space?.scale[2] ?? 0
                spacing: Theme.space?.scale[2] ?? 0
                Icone {
                    nom: "screen-shared"
                    taille: Theme.icons?.sizes.default ?? 0
                    couleur: Theme.color?.textPrimary ?? "transparent"
                }
                ColumnLayout {
                    spacing: 0
                    Texte {
                        id: titre
                        Layout.fillWidth: true
                        text: "Partage en cours"
                        moyen: true
                        color: Theme.color?.textEmphasis ?? "transparent"
                    }
                    Texte {
                        Layout.fillWidth: true
                        text: ligne.libelle
                        textFormat: Text.PlainText
                        echelon: 1
                        elide: Text.ElideRight
                        color: Theme.color?.textSecondary ?? "transparent"
                    }
                }
            }
            // Le retrait du bouton aligne son texte sur le glyphe.
            Bouton {
                id: bouton
                plat: true
                enabled: !ligne.partant
                text: "Arrêter"
                onClicked: popover.etat.arreter(ligne.cle)
            }
        }
    }

    FocusScope {
        id: panneau

        property VueCurseur dnVue: VueCurseur {}
        // Fondus que l'hôte des popovers pose, de 0 à 1 ; pas de bascule ronde, donc rien pour fonduDisque.
        property real fonduContenu: 1
        property real fonduDisque: 1
        readonly property bool disque: false
        readonly property alias lignes: lignes

        focus: true
        implicitWidth: 70 * (Theme.space?.scale[0] ?? 0)
        implicitHeight: colonne.height + 2 * (Theme.space?.scale[1] ?? 0)
        // Au tour de boucle suivant, hors de l'incubation asynchrone de l'hôte, où les délégués se rangent à l'envers.
        Component.onCompleted: { popover.panneau = panneau; Qt.callLater(synchroniser) }
        Component.onDestruction: if (popover.panneau === panneau) popover.panneau = null

        // reinitialiser — rend au contenu l'aspect d'un popover neuf : rien n'est retenu. Entrées, sortie : aucune.
        function reinitialiser(): void {}

        // synchroniser — accorde les lignes aux partages : sans partage, ferme le popover et garde les lignes pour son
        // fondu ; fermé, les refait d'un coup ; ouvert, marque les parties et ajoute les nouvelles, animées. Une ligne qui
        // se replie ne compte plus : un nouveau partage peut reprendre son identifiant.
        // Entrées, sortie : aucune. Erreurs : aucune. Dépendances : popover (etat, ouvert), modele.
        function synchroniser(): void {
            const partages = popover.etat.partages
            if (!partages.length) { popover.ouvert = false; return }
            if (!popover.ouvert) modele.clear()
            const vus = new Set()
            for (let i = 0; i < modele.count; i++) {
                const l = modele.get(i)
                if (l.partant) continue
                if (partages.some(p => p.id === l.cle)) vus.add(l.cle)
                else modele.setProperty(i, "partant", true)
            }
            for (const p of partages)
                if (!vus.has(p.id)) modele.append({ cle: p.id, libelle: p.libelle, entre: popover.ouvert, partant: false })
        }

        // retirer — ôte du modèle une ligne repliée. Entrée : cle. Sortie : aucune. Erreurs : aucune ; absente, rien.
        // Dépendances : modele.
        function retirer(cle: int): void {
            for (let i = modele.count - 1; i >= 0; i--)
                if (modele.get(i).partant && modele.get(i).cle === cle) modele.remove(i)
        }

        Connections {
            target: popover.etat
            // onPartagesChanged — accorde les lignes. Entrées, sortie : aucune. Dépendances : synchroniser.
            function onPartagesChanged() { panneau.synchroniser() }
        }

        ListModel { id: modele }

        Column {
            id: colonne
            opacity: panneau.fonduContenu
            y: Theme.space?.scale[1] ?? 0
            width: panneau.width
            Repeater { id: lignes; model: modele; delegate: Ligne { panneau: colonne.parent } }
        }
    }
}
