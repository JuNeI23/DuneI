import QtQuick
import QtQuick.Layouts
import QtQuick.Templates as T
import Quickshell.Bluetooth
import "../Theme"
import "../Composants"
import "bluetooth.js" as Bt

// PopoverBluetooth — popover du Bluetooth, ancré sous l'indicateur Bluetooth de la barre (L2-14).
// Rôle : copie adaptée du popover réseau (PopoverReseau, décision de Nicolas : pas de base commune, D107). Un Overlay
// contextuel dont le contenu est construit une fois pour toutes et que l'hôte des popovers montre ou cache (il n'est
// plus détruit à la fermeture ; D80 reste vrai pour un popover non hébergé), compact, carré, sur le verre de E3 (D103).
// Il porte de haut en bas : l'en-tête, dont la bascule à glyphe allume ou coupe la radio (accent plein allumée, neutre
// éteinte), avec « Bluetooth » et la ligne d'état (appareil connecté et sa batterie, « Aucun appareil connecté » ou
// « Désactivé ») ; « Mes appareils », les appareils appairés, connectés d'abord, une ligne chacun (icône du type,
// nom affiché sans préfixe « LE- », état) : un clic connecte ou déconnecte, le chevron déplie sous la ligne « Oublier
// cet appareil », un second clic replie ; « Appareils à proximité », petite étiquette au texte secondaire avec
// l'indicateur d'activité tant que la recherche tourne, le bouton de recherche sinon (la recherche ne part qu'à ce
// bouton, jamais à l'ouverture, et s'arrête d'elle-même après dureeRecherche, comme celle du Wi-Fi), puis les appareils
// voisins nommés : un clic lance l'appairage, que l'état poursuit (confiance, connexion) même popover fermé. Une ligne
// en cours montre « Appairage… », « Connexion… » ou « Déconnexion… » et l'indicateur d'activité ; « Connecté » ne vaut,
// pour un appareil audio, que si PipeWire a sa sortie (EtatBluetooth.pret) ; un échec remplace l'état par « Appairage
// impossible » ou « Connexion impossible », en couleur d'erreur, jusqu'au clic suivant. Les transitions sont celles du
// popover réseau : une ligne paraît ou se referme en hauteur et en fondu (reveal), glisse vers sa nouvelle place
// (reflow), et l'ordre est figé tant qu'une ligne est dépliée. Ainsi, un appareil qui vient d'être appairé quitte les
// voisins et entre dans « Mes appareils ». Radio coupée : listes absentes et recherche non demandée. Popover de la
// barre (D108) : en ouvrir un autre le ferme ; il se ferme 1,5 s après le départ de la souris, sauf tant que
// « Oublier » est déplié ou qu'une ligne est occupée (appairage, connexion), pour en montrer l'issue (retenu). Le
// survol de la zone des listes les fige toutes deux (survolListes, gel), sauf tant qu'une ligne est occupée : un
// appareil trouvé ou une connexion qui aboutit ne fait pas glisser une ligne sous le pointeur (comme la page Wi-Fi).
// La zone va du haut de « Mes appareils » au bas de « Appareils à proximité », en-tête intermédiaire compris (le
// passage d'une liste à l'autre ne dégèle rien), bouton de recherche excepté ; l'en-tête du popover et celui de « Mes
// appareils » restent hors de la zone. Pendant le gel, la ligne d'un appareil disparu (BlueZ retire ses appareils
// temporaires 30 s après une recherche) reste à sa place, inerte, avec l'instantané de son nom, de son icône, de son
// statut et de son indicateur d'activité ; elle se referme au dégel. Seules celles des appareils que Nicolas vient
// d'oublier, un ou plusieurs dans un même gel, se referment aussitôt. L'en-tête « Mes appareils » suit les lignes
// montrées de sa liste et paraît ou s'efface avec elles, l'espacement qu'il porte sous son titre compris. Pour l'hôte,
// le panneau offre fonduContenu et fonduDisque, deux fondus distincts (la bascule d'en-tête, posée sur un emplacement
// réservé hors de la colonne, ne suit que le second), et reinitialiser(), qui rend à la vue l'aspect d'un popover neuf
// sans couper un appairage ou une connexion en cours.
// Clavier (L2-32, bible, « Clavier ») : des arrêts de tabulation dans l'ordre de lecture et en boucle : la bascule
// d'en-tête, le groupe « Mes appareils », le bouton de nouvelle recherche (que Tab garde pendant la recherche, où
// Entrée est sans effet), le groupe « Appareils à proximité » (deux GroupeClavier, un arrêt chacun). Dans « Mes
// appareils », flèche droite entre dans le chevron d'une ligne (dnSecondaire), flèche gauche en revient ; Entrée sur le
// chevron déplie « Oublier cet appareil », qui devient un membre du groupe, sous sa ligne. Entrée et Espace font ce que
// fait le clic, et chaque liste défile pour garder la rangée du curseur à l'écran. Le curseur ne se montre que venu du
// clavier (visualFocus).
// Défilement (L2-33) : chaque liste porte un témoin de défilement à son bord droit, qui montre sa position quand elle
// dépasse sa hauteur ; il ne prend jamais le pointeur, et s'allume à chaque ouverture comme à chaque défilement.
// Entrées : ancre, l'indicateur de la barre ; ouvert, à affecter (voir Overlay) ; associees, voir Overlay ; etat, la
// source de l'état et des actions, EtatBluetooth par défaut (la coque d'essai y met un factice).
// Sorties : ferme(), voir Overlay ; panneau, le contenu construit (null tant qu'il ne l'est pas, ou une fois détruit),
// lu par les essais ; fonduContenu, fonduDisque, reinitialiser(), voir ci-dessus ; temoinMes et temoinProches, les
// BarreDefilement des deux listes, lus par les essais.
// Erreurs : un echec(adresse, message) de l'état s'affiche sur la ligne de l'appareil.
// Dépendances : Overlay (famille contextuel), BarreDefilement, Bascule, ZoneCurseur, GroupeClavier, Activite, Infobulle, Rangee, Icone,
// Texte, Ressort, Theme (density, space, icons, color, motion par Ressort), VueCurseur, EtatBluetooth, bluetooth.js
// (trierAppareils, iconeAppareil), Quickshell.Bluetooth (BluetoothDeviceState).
// Cotes : celles du popover réseau ; surface de 288 px, panneau de 280 px, contenu à space.scale[2] (12) du bord,
// rangées de density.controlHeight plus space.scale[0] (32 px) ; au plus quatre lignes visibles pour « Mes
// appareils », la suite défile ; « Appareils à proximité » a une hauteur fixe de cinq lignes (fiche 0.3).
// Mouvement réduit (Theme.mouvementReduit) : comme le popover réseau, le déplacement et le dépliage des lignes se
// posent aussitôt et seule leur opacité (nature « fondu ») s'anime, en fondu court.
Overlay {
    id: popover

    property var etat: EtatBluetooth
    // Écrit par le panneau seul, à sa construction et à sa destruction (null avant la première et après la seconde).
    property Item panneau: null

    famille: "contextuel"
    exclusif: true
    fermeAuDepart: true
    retenu: panneau !== null && (panneau.deplie !== "" || panneau.occupe)
    // La recherche ne part qu'à la demande, comme celle du Wi-Fi (recette de L2-32) : jamais à l'ouverture, mais au
    // bouton « Rechercher les appareils », popover ouvert et radio allumée ; elle s'arrête d'elle-même après
    // dureeRecherche, ou à la fermeture. Seul un popover qui l'a demandée la rend.
    property int dureeRecherche: 10000
    property bool voulue: false
    readonly property bool demande: ouvert && etat.allume && voulue
    onDemandeChanged: etat.recherche = demande
    // Le contenu hébergé survit aux fermetures : les témoins des listes s'allument à chaque ouverture si elles
    // dépassent. Un contenu construit à l'ouverture s'annonce de lui-même, quand ses listes se mettent à dépasser.
    onOuvertChanged: {
        if (!ouvert) voulue = false
        else if (panneau) { panneau.temoinMes.signaler(); panneau.temoinProches.signaler() }
    }
    Component.onDestruction: if (demande) etat.recherche = false
    // Le minuteur court tant que la recherche est demandée : une nouvelle demande le relance, la fermeture l'arrête.
    // Il est tenu par une propriété : la propriété par défaut d'Overlay est le contenu (un Component), pas une liste.
    property Timer finRecherche: Timer {
        interval: popover.dureeRecherche
        running: popover.demande
        onTriggered: popover.voulue = false
    }

    // BoutonIcone — bouton réduit à une icône, sans fond, comme les boutons d'outil de macOS (copie du popover réseau).
    // Rôle : icône au texte secondaire, au texte primaire survolée, en fondu au ressort des états ; le clic, Entrée et
    // Espace émettent clique(). Il est un arrêt de tabulation à lui seul tant que arret est vrai (focus du clavier
    // seulement, jamais au clic) ; sous le curseur du clavier, sa seule marque est l'icône à l'accent autonome (marque
    // P2 de l'Etat, sans plaque : pas de plaque autour d'un glyphe en popover). L'icône suit une seule cible, que
    // le ressort rejoint : l'accent sous le curseur, l'encre du survol ou l'encre neutre sinon.
    // Entrées : nom, l'icône ; arret, vrai par défaut : faux, le bouton n'est jamais atteint par Tab ni au clic, et
    // seul son voisin (dnSecondaire d'une rangée) lui donne le focus. Sorties : signal clique() ; sousCurseur, vrai
    // quand le bouton porte le curseur du clavier. Erreurs : aucune.
    // Dépendances : QtQuick.Templates (Button), Etat (sousCurseur, iconeCible : la couleur de la marque, source
    // unique), Icone, Theme (density, icons, color, ColorSpring).
    component BoutonIcone: T.Button {
        id: boutonIcone
        property string nom
        property bool arret: true
        signal clique()
        readonly property bool sousCurseur: etat.sousCurseur
        implicitWidth: Theme.density?.controlHeight ?? 0
        implicitHeight: implicitWidth
        focusPolicy: arret ? Qt.TabFocus : Qt.NoFocus
        hoverEnabled: true
        onClicked: clique()
        // Entrée active le bouton comme Espace, que le gabarit traite seul ; une touche tenue n'agit qu'une fois.
        Keys.onPressed: event => {
            if ((event.modifiers & ~Qt.KeypadModifier) !== Qt.NoModifier
                    || (event.key !== Qt.Key_Return && event.key !== Qt.Key_Enter)) return
            if (!event.isAutoRepeat) clique()
            event.accepted = true
        }

        Etat {
            id: etat
            controle: boutonIcone
            suitCurseur: true
            peintFond: false
            peintTexte: false
        }
        contentItem: Item {
            Icone {
                anchors.centerIn: parent
                nom: boutonIcone.nom
                taille: Theme.icons?.sizes.dense ?? 0
                couleur: encre.value
            }
        }
        ColorSpring {
            id: encre
            target: etat.sousCurseur ? etat.iconeCible
                : (boutonIcone.hovered ? Theme.color?.textPrimary : Theme.color?.textSecondary) ?? "transparent"
        }
    }

    // Liste — liste animée d'appareils, tenue par adresse (logique du popover réseau).
    // Rôle : fige l'ordre reçu (cles) et met ses lignes à jour : une adresse nouvelle entre en s'ouvrant (sauf au
    // premier tri), une adresse partie reste à son ancien rang le temps que sa ligne se referme, les autres glissent
    // de leur place relevée à la nouvelle. Gelée, elle ne change rien et reprend le tri au dégel.
    // Entrées : cles, adresses dans l'ordre voulu ; gel ; appaires, vrai pour « Mes appareils » (clic : connecter ou
    // déconnecter ; chevron et « Oublier »), faux pour les voisins (clic : appairer) ; panneau, le panneau du popover.
    // Sorties : ordre, adresses figées ; delegues, adresse → ligne ; garnie, vrai si au moins une ligne est montrée ;
    // implicitHeight, hauteur des lignes ouvertes.
    // Clavier (L2-32) : la liste est un GroupeClavier, un seul arrêt de tabulation ; ses membres sont les rangées des
    // lignes et celle d'« Oublier cet appareil » quand elle est dépliée, que les flèches parcourent dans l'ordre
    // visuel. Le défilement du Flickable qui la porte (flick) suit le curseur : voir montrer.
    // Erreurs : aucune. Dépendances : Ligne, ListModel, GroupeClavier, Ressort.
    component Liste: GroupeClavier {
        id: liste
        // Le Flickable qui porte la liste, que montrer fait défiler ; nul, rien ne défile.
        property Flickable flick: null
        property var cles: []
        property bool gel: false
        property bool appaires: false
        // Le panneau du popover : les composants internes ne voient pas les id du fichier.
        property Item panneau: null
        property var ordre: []
        // Ordre d'affichage : ordre, plus les lignes qui sortent, gardées à leur ancien rang le temps de se refermer.
        property var disposition: []
        // Faux pendant le premier tri, qui a lieu à la construction de la coque : les lignes déjà présentes paraissent
        // d'emblée, seules celles qui arrivent ensuite entrent.
        property bool trie: false
        property var delegues: ({})
        // Vrai si au moins une ligne est montrée, gel compris : l'en-tête « Mes appareils » la suit.
        readonly property bool garnie: Object.values(delegues).some(d => d.montre)
        // Adresse → ordonnée de la ligne sans glissement ; « » donne la hauteur de la liste (voir le popover réseau).
        readonly property var bases: {
            const b = {}
            let y = 0
            for (const cle of disposition) {
                b[cle] = y
                y += delegues[cle]?.height ?? 0
            }
            b[""] = y
            return b
        }

        implicitHeight: bases[""]
        onMembreCourantChanged: if (membreCourant) montrer(membreCourant)
        onClesChanged: trier()
        onGelChanged: if (!gel) trier()
        Component.onCompleted: trier()

        // releve — ordonnées affichées des lignes. Entrées : aucune. Sortie : tableau de [adresse, ordonnée].
        function releve(): var { return Object.entries(delegues).map(([cle, d]) => [cle, d.y]) }

        // trier — fige l'ordre et met le modèle à jour (voir le rôle de Liste). Entrée : avant, ordonnées relevées
        // avant le changement (releve() par défaut). Sortie : aucune. Erreurs : aucune ; gelée, rien ne change.
        // Dépendances : cles, modele, disposition, delegues (glisser).
        function trier(avant = releve()): void {
            if (gel) return
            ordre = cles.slice()
            const connus = Array.from({ length: modele.count }, (_, i) => modele.get(i).cle)
            const d = ordre.slice()
            for (const [i, cle] of disposition.entries())
                if (!ordre.includes(cle) && connus.includes(cle)) d.splice(Math.min(i, d.length), 0, cle)
            disposition = d
            for (const cle of ordre) if (!connus.includes(cle)) modele.append({ cle, entre: trie })
            trie = true
            for (const [cle, y] of avant) delegues[cle]?.glisser(y)
        }

        // retirer — ôte la ligne d'une adresse sortie du tri, une fois refermée ; une adresse revenue est gardée.
        // Entrée : cle. Sortie : aucune. Erreurs : aucune. Dépendances : modele, ordre, disposition.
        function retirer(cle: string): void {
            if (ordre.includes(cle)) return
            for (let i = modele.count - 1; i >= 0; i--) if (modele.get(i).cle === cle) modele.remove(i)
            disposition = disposition.filter(c => c !== cle)
        }

        // inscrire, desinscrire — tiennent la table delegues. Entrées : cle ; d, la ligne. Sortie : aucune.
        function inscrire(cle: string, d: Item): void { delegues = Object.assign({}, delegues, { [cle]: d }) }
        function desinscrire(cle: string, d: Item): void {
            if (delegues[cle] !== d) return
            const reste = Object.assign({}, delegues)
            delete reste[cle]
            delegues = reste
        }

        // montrer — fait défiler le Flickable de la liste, au ressort reflow, pour que la rangée du curseur du clavier
        // y soit entièrement visible ; le ressort part de la position courante, même en plein défilement.
        // Entrée : rangee, une rangée de la liste. Sortie : aucune. Erreurs : aucune ; sans Flickable ou avec une
        // rangée déjà visible, rien ne bouge. Dépendances : flick, defilement (Ressort).
        function montrer(rangee: Item): void {
            if (!flick) return
            const haut = rangee.mapToItem(liste, 0, 0).y
            const bas = haut + rangee.height
            const but = haut < flick.contentY ? haut
                : bas > flick.contentY + flick.height ? bas - flick.height : flick.contentY
            if (but === flick.contentY) return
            defilement.cible = flick.contentY
            defilement.poser()
            defilement.cible = but
        }
        // Le défilement mené par le ressort ne tient le Flickable que tant qu'il avance : le geste de l'utilisateur
        // reprend ensuite.
        Ressort { id: defilement; transition: "reflow" }
        Binding {
            target: liste.flick; property: "contentY"; value: defilement.value
            when: defilement.moving && liste.flick !== null; restoreMode: Binding.RestoreNone
        }

        ListModel { id: modele }
        Repeater {
            model: modele
            delegate: Ligne { conteneur: liste }
        }
    }

    // Ligne — une ligne d'appareil : rangée, état, chevron (appairés) et dépliage « Oublier cet appareil ».
    // Rôle : se pose à son ordonnée dans sa Liste, plus son décalage de glissement ; s'ouvre et se referme (reveal).
    // Pendant le gel, la ligne d'un appareil disparu reste montrée et inerte (voir montre).
    // Entrées : cle, l'adresse ; entre, vrai pour une ligne ajoutée après le premier tri ; conteneur, sa Liste.
    // Sorties : appareil, le BluetoothDevice (null s'il a disparu) ; montre ; vu, l'instantané affiché ; icone ;
    // statut, le texte d'état affiché ; rangee ; deplier(). Erreurs : aucune.
    // Dépendances : panneau (oubliees, deplie, erreurs, etat), Ressort, Rangee, BoutonIcone, Activite, Texte, Binding.
    component Ligne: Item {
        id: ligne
        required property string cle
        required property bool entre
        property Item conteneur
        readonly property Item panneau: conteneur.panneau
        readonly property int rang: conteneur.ordre.indexOf(cle)
        readonly property var appareil: panneau.appareil(cle)
        // Montrée à son rang tant que son appareil existe. Pendant le gel, la ligne d'un appareil disparu (BlueZ retire
        // ses appareils temporaires 30 s après une recherche) reste montrée, inerte, jusqu'au dégel : ses voisines ne
        // remontent pas sous le pointeur, où un clic viserait un autre appareil. Seules les lignes des appareils que
        // Nicolas vient d'oublier (panneau.oubliees) se referment aussitôt, suite de son propre geste.
        readonly property bool montre: rang >= 0 && (appareil !== null || conteneur.gel) && !panneau.oubliees[cle]
        readonly property bool ouverte: conteneur.appaires && panneau.deplie === cle
        readonly property string erreur: panneau.erreurs[cle] ?? ""
        readonly property bool enAppairage: !!panneau.etat.appairages?.[cle] || (appareil?.pairing ?? false)
        readonly property bool occupe: erreur === "" && (enAppairage
            || appareil?.state === BluetoothDeviceState.Connecting
            || appareil?.state === BluetoothDeviceState.Disconnecting)
        // Ce qu'affiche la ligne (nom, icône, statut, échec, indicateur d'activité), relevé tant que l'appareil existe
        // et gardé tel quel quand il disparaît (Binding sans restauration) : une ligne inerte ne change pas d'aspect,
        // et une ligne qui se referme garde son contenu. occupe, lui, reste vivant : il commande le gel et le clic.
        property var vu: ({ nom: "", icone: Bt.iconeAppareil(""), statut: "", erreur: false, occupe: false })
        readonly property string icone: vu.icone
        readonly property string statut: vu.statut
        readonly property real base: conteneur.bases[cle] ?? 0
        readonly property Item rangee: rangeeLigne
        readonly property alias depliage: depliage
        readonly property alias decalage: decalage
        readonly property alias apparition: apparition
        // Part de la hauteur que prend la ligne : elle suit le fondu, sauf en mouvement réduit, où la place se prend
        // d'un coup et ne se rend d'un coup qu'à la fin du fondu de sortie ; seule l'opacité s'anime.
        readonly property real place: apparition.place()
        property bool posee: !entre
        readonly property bool partie: rang < 0 && apparition.value === 0 && !apparition.moving

        width: conteneur.width
        height: (rangeeLigne.height + depliage.value) * place
        opacity: apparition.value
        visible: apparition.value > 0
        clip: true
        y: base + decalage.value
        Component.onCompleted: {
            conteneur.inscrire(cle, ligne)
            if (!posee) Qt.callLater(() => posee = true)
        }
        Component.onDestruction: conteneur.desinscrire(cle, ligne)
        // Une fonction propre à chaque appel : Qt.callLater fusionne les appels d'une même fonction, et plusieurs
        // lignes peuvent sortir ensemble.
        onPartieChanged: if (partie) Qt.callLater(() => conteneur.retirer(cle))
        // L'ordre des flèches suit la position des lignes, qui glissent et se déplient : GroupeClavier le relit à
        // chaque flèche (deplacer), jamais à chaque image, ce qui coûtait un parcours complet par ligne et par image.

        // glisser — fait partir la ligne de sa place d'avant un tri vers la nouvelle (ressort reflow),
        // sans effet tant que la ligne est cachée (popover fermé).
        // Entrée : avant, l'ordonnée affichée avant le tri. Sortie : aucune. Erreurs : aucune. Dépendances : decalage.
        function glisser(avant: real): void {
            const ecart = avant - base
            if (!visible || Math.abs(ecart) < 0.5) return
            decalage.cible = ecart
            decalage.poser()
            decalage.cible = 0
        }

        // deplier — déplie « Oublier cet appareil » sous la ligne, ou la replie. Une ligne inerte (appareil disparu)
        // ne se déplie pas, mais se replie encore : le gel que tient son dépliage peut ainsi cesser.
        // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : panneau.deplie, appareil.
        function deplier(): void { if (ouverte || appareil) panneau.deplie = ouverte ? "" : cle }

        Binding {
            target: ligne
            property: "vu"
            when: ligne.appareil !== null
            restoreMode: Binding.RestoreNone
            value: ({
                nom: Bt.nomAffiche(ligne.appareil?.name),
                icone: Bt.iconeAppareil(ligne.appareil?.icon ?? ""),
                erreur: ligne.erreur !== "",
                occupe: ligne.occupe,
                statut: ligne.erreur !== "" ? ligne.erreur
                    : ligne.enAppairage ? "Appairage…"
                    : ligne.appareil?.state === BluetoothDeviceState.Connecting ? "Connexion…"
                    : ligne.appareil?.state === BluetoothDeviceState.Disconnecting ? "Déconnexion…"
                    : ligne.panneau.etat.pret(ligne.appareil) ? "Connecté" : ""
            })
        }

        Ressort { id: decalage; transition: "reflow"; cible: 0 }
        Ressort { id: apparition; transition: "reveal"; nature: "fondu"; cible: ligne.posee && ligne.montre ? 1 : 0 }
        Ressort {
            id: depliage
            transition: "reveal"
            cible: ligne.ouverte ? oubli.implicitHeight : 0
        }

        // Le chevron est hors de la rangée, à sa droite : son clic ne déclenche pas celui de la ligne.
        Rangee {
            id: rangeeLigne
            index: 0
            width: parent.width - (chevron.visible ? chevron.width + (Theme.space?.scale[1] ?? 0) : 0)
            implicitHeight: panneau.hauteurLigne
            hoverEnabled: true
            // Le chevron est l'action secondaire de la rangée : flèche droite y entre, flèche gauche en revient
            // (L2-32).
            property Item dnSecondaire: chevron
            icone: ligne.icone
            text: ligne.vu.nom
            onActive: panneau.choisir(ligne)
            teinteSecondaire: (ligne.vu.erreur ? Theme.color?.error : Theme.color?.textSecondary) ?? "transparent"
            suffixe: Component {
                Row {
                    spacing: Theme.space?.scale[1] ?? 0
                    Texte {
                        anchors.verticalCenter: parent.verticalCenter
                        visible: ligne.statut !== ""
                        text: ligne.statut
                        echelon: 1
                        // Le statut garde l'encre secondaire de la rangée, sous la plaque neutre du curseur comme
                        // hors d'elle (marque P2, Rangee).
                        color: rangeeLigne.encreSecondaire
                    }
                    Activite { anchors.verticalCenter: parent.verticalCenter; visible: ligne.vu.occupe }
                }
            }
        }
        BoutonIcone {
            id: chevron
            visible: ligne.conteneur.appaires
            anchors.right: parent.right
            anchors.rightMargin: Theme.space?.scale[1] ?? 0
            y: (rangeeLigne.height - height) / 2
            objectName: "chevron"
            nom: "go-next"
            // Atteint par la flèche droite depuis sa rangée, jamais par Tab (dnSecondaire).
            arret: false
            rotation: ligne.ouverte ? 90 : 0
            onClique: ligne.deplier()
        }

        // Dépliage, découpé à la hauteur du ressort : l'action en texte seul.
        Item {
            y: rangeeLigne.height
            width: parent.width
            height: depliage.value
            clip: true
            Rangee {
                id: oubli
                index: 0
                visible: ligne.ouverte || depliage.value > 0
                width: parent.width
                implicitHeight: panneau.hauteurLigne
                hoverEnabled: true
                text: "Oublier cet appareil"
                onActive: panneau.oublier(ligne.appareil)
            }
        }
    }

    FocusScope {
        id: panneau

        // Arbitre du curseur du popover : une seule rangée ou un seul contrôle porte le curseur à la fois (L2-73).
        property VueCurseur dnVue: VueCurseur {}
        readonly property real marge: Theme.space?.scale[2] ?? 0
        readonly property real hauteurLigne: (Theme.density?.controlHeight ?? 0) + (Theme.space?.scale[0] ?? 0)
        readonly property var etat: popover.etat
        readonly property bool listeVisible: etat.disponible && etat.allume
        readonly property alias temoinMes: temoinMes
        readonly property alias temoinProches: temoinProches
        // Les deux listes, triées par bluetooth.js ; les lectures des propriétés des appareils relancent le tri.
        readonly property var tri: Bt.trierAppareils(Array.from(etat.appareils ?? []).filter(a => a).map(a => ({
            nom: a.name, adresse: a.address, appaire: a.paired, connecte: etat.pret(a) })))
        // Adresse de l'appareil dont « Oublier » est déplié, vide sinon.
        property string deplie: ""
        // Adresse → message d'échec, effacé au clic suivant sur la ligne et à l'oubli de l'appareil.
        property var erreurs: ({})
        // Adresses des appareils que Nicolas vient d'oublier (adresse → vrai), réaffectées à chaque ajout pour notifier
        // les lignes : chacune se referme aussitôt, même pendant le gel, et plusieurs oublis peuvent se suivre dans un
        // même gel. Vidées au dégel, pour qu'un appareil réappairé plus tard retrouve sa ligne.
        property var oubliees: ({})
        readonly property alias mes: listeMes
        readonly property alias proches: listeProches
        // Adresse → ligne, des deux listes ; « Mes appareils » l'emporte pendant le passage d'un appareil appairé.
        readonly property var delegues: Object.assign({}, listeProches.delegues, listeMes.delegues)
        readonly property real hauteurProches: flickProches.height
        // Vrai tant qu'une ligne est occupée (appairage, connexion, déconnexion) : le popover reste ouvert.
        readonly property bool occupe: Object.values(delegues).some(d => d.occupe)
        // Vrai tant que le pointeur est dans la zone de gel : de la liste « Mes appareils » à la liste « Appareils à
        // proximité » comprises, en-tête intermédiaire inclus, sauf sur le bouton de recherche (survolColonne, dont la
        // position est celle de la colonne ; flickMes est placé dans blocMes). Les listes se figent alors, sauf si une
        // ligne est occupée (gel).
        readonly property bool survolListes: survolColonne.hovered && !boutonRecherche.hovered
            && survolColonne.point.position.y >= blocMes.y + flickMes.y
            && survolColonne.point.position.y < flickProches.y + flickProches.height
        // Gel commun des deux listes : « Oublier » déplié, ou le pointeur dans la zone de gel sans ligne occupée.
        readonly property bool gel: deplie !== "" || (survolListes && !occupe)
        onGelChanged: if (!gel) oubliees = ({})

        // Fondus que l'hôte des popovers pose, de 0 à 1 : fonduContenu pour tout l'en-tête sauf la bascule et pour le
        // reste du contenu, fonduDisque pour la bascule seule. Sans hôte, ils restent à 1 : le panneau est tel quel.
        property real fonduContenu: 1
        property real fonduDisque: 1

        focus: true
        implicitWidth: 70 * (Theme.space?.scale[0] ?? 0)
        implicitHeight: colonne.implicitHeight + 2 * (Theme.space?.scale[1] ?? 0)
        Component.onCompleted: popover.panneau = panneau
        Component.onDestruction: if (popover.panneau === panneau) popover.panneau = null

        // reinitialiser — rend au contenu l'aspect d'un popover neuf : « Oublier » replié, échecs affichés effacés,
        // listes en haut. Un appairage ou une connexion en cours n'est jamais annulé : seule la vue revient à neuf, et
        // le popover reste retenu tant que la ligne est occupée.
        // Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : deplie, erreurs, flickMes, flickProches.
        function reinitialiser(): void {
            deplie = ""
            erreurs = ({})
            flickMes.contentY = 0
            flickProches.contentY = 0
        }

        // appareil — l'appareil d'une adresse, lu dans l'index de l'état. Entrée : cle. Sortie : le BluetoothDevice,
        // ou null. Erreurs : aucune. Dépendances : etat (parAdresse).
        function appareil(cle: string): var { return etat.parAdresse[cle] ?? null }

        // choisir — clic sur une ligne : efface son échec, puis connecte ou déconnecte un appareil appairé, appaire un
        // voisin. Entrée : ligne. Sortie : aucune. Erreurs : sans appareil (ligne inerte d'un appareil disparu), ou
        // ligne occupée (un second clic pendant un appairage ou une connexion), rien. Dépendances : etat, erreurs.
        function choisir(ligne): void {
            if (!ligne.appareil || ligne.occupe) return
            const reste = Object.assign({}, erreurs)
            delete reste[ligne.cle]
            erreurs = reste
            if (ligne.conteneur.appaires) etat.basculer(ligne.appareil)
            else etat.appairer(ligne.appareil)
        }

        // oublier — oublie l'appareil de la ligne dépliée, efface l'échec affiché de son adresse et replie ; sa ligne
        // se referme aussitôt, même pendant le gel (oubliees). Entrée : appareil. Sortie : aucune.
        // Erreurs : sans appareil, seul le repli a lieu. Dépendances : etat, erreurs, oubliees.
        function oublier(a): void {
            if (a) {
                oubliees = Object.assign({}, oubliees, { [a.address]: true })
                etat.oublier(a)
                const reste = Object.assign({}, erreurs)
                delete reste[a.address]
                erreurs = reste
            }
            deplie = ""
        }

        // relancer — lance la recherche des appareils voisins pour dureeRecherche ; une demande pendant qu'elle tourne
        // est ignorée. Entrées : aucune. Sortie : aucune. Dépendances : etat, popover.voulue (dont la bascule relance
        // aussi le minuteur de fin).
        function relancer(): void {
            if (etat.enRecherche) return
            popover.voulue = false
            popover.voulue = true
        }

        Connections {
            target: panneau.etat
            function onEchec(adresse, message) {
                panneau.erreurs = Object.assign({}, panneau.erreurs, { [adresse]: message })
            }
        }

        // La bascule de la radio, déclarée avant la colonne : elle garde sa place dans l'ordre de tabulation, la
        // première, et se pose par-dessus l'emplacement que l'en-tête lui réserve, au pixel près.
        // Contrôle isolé : sa zone reste neutre (marque faux), la bascule garde son propre survol (recette de L2-73).
        ZoneCurseur {
            marque: false
            z: 1
            x: colonne.x + entete.x + emplacement.x
            y: colonne.y + entete.y + emplacement.y
            opacity: panneau.fonduDisque
            Bascule {
                id: bascule
                objectName: "bascule"
                icone: panneau.etat.allume ? "bluetooth-active" : "bluetooth-disabled"
                fondu: true
                enabled: panneau.etat.disponible
                checked: panneau.etat.allume
                onToggled: { panneau.etat.allumer(checked); checked = Qt.binding(() => panneau.etat.allume) }
            }
        }

        ColumnLayout {
            id: colonne
            opacity: panneau.fonduContenu
            y: Theme.space?.scale[1] ?? 0
            width: panneau.width
            spacing: Theme.space?.scale[0] ?? 0
            // Le survol de toute la colonne ; survolListes en retient la zone de gel.
            HoverHandler { id: survolColonne }

            // En-tête : l'emplacement de la bascule de la radio, le titre et la ligne d'état.
            RowLayout {
                id: entete
                Layout.leftMargin: panneau.marge
                Layout.rightMargin: panneau.marge
                Layout.bottomMargin: Theme.space?.scale[0] ?? 0
                spacing: Theme.space?.scale[2] ?? 0

                // Emplacement réservé à la bascule, de sa taille : elle s'y pose sans faire partie de la colonne, pour
                // que le fondu du contenu ne l'atteigne pas (voir fonduContenu et fonduDisque).
                Item { id: emplacement; implicitWidth: bascule.implicitWidth; implicitHeight: bascule.implicitHeight }
                ColumnLayout {
                    Layout.fillWidth: true
                    spacing: 0
                    Texte {
                        Layout.fillWidth: true; text: "Bluetooth"; echelon: 2; moyen: true
                        color: Theme.color?.textEmphasis ?? "transparent"
                    }
                    Texte {
                        Layout.fillWidth: true; text: panneau.etat.resumeTexte; echelon: 1; elide: Text.ElideRight
                        color: Theme.color?.textSecondary ?? "transparent"
                    }
                }
            }

            // « Mes appareils » : son en-tête et sa liste, sans espacement entre eux. L'en-tête porte lui-même
            // l'espacement de la colonne sous son titre, si bien que cet espacement paraît et s'efface avec lui, sans
            // saut à la fin de son fondu.
            ColumnLayout {
                id: blocMes
                visible: panneau.listeVisible
                Layout.fillWidth: true
                spacing: 0

                // En-tête : il suit les lignes montrées de la liste (garnie), gel compris, et paraît ou s'efface avec
                // elles au ressort reveal, en hauteur et en fondu ; en mouvement réduit, seule l'opacité s'anime. Il se
                // pose d'emblée au premier tri, comme les lignes déjà présentes.
                Item {
                    visible: voileMes.value > 0
                    Layout.fillWidth: true
                    // Part de hauteur tenue par l'en-tête : en mouvement réduit, prise d'un coup et rendue d'un coup
                    // à la fin du fondu de sortie, comme la place des lignes.
                    readonly property real place: voileMes.place()
                    implicitHeight: (titreMes.implicitHeight + colonne.spacing) * place
                    opacity: voileMes.value
                    clip: voileMes.moving
                    Ressort { id: voileMes; transition: "reveal"; nature: "fondu"; cible: listeMes.garnie ? 1 : 0 }
                    Connections {
                        target: listeMes
                        function onTrieChanged() { voileMes.poser() }
                    }
                    Texte {
                        id: titreMes
                        x: panneau.marge
                        width: parent.width - panneau.marge
                        text: "Mes appareils"
                        echelon: 0
                        moyen: true
                        color: Theme.color?.textSecondary ?? "transparent"
                    }
                }
                Flickable {
                    id: flickMes
                    objectName: "listeMes"
                    Layout.fillWidth: true
                    Layout.preferredHeight: Math.min(contentHeight, 4 * panneau.hauteurLigne)
                    contentHeight: listeMes.implicitHeight
                    clip: true
                    boundsBehavior: Flickable.StopAtBounds
                    // Témoin de défilement, rattaché à la vue et non à son contenu : il reste au bord droit pendant
                    // que les lignes défilent.
                    BarreDefilement {
                        id: temoinMes
                        parent: flickMes
                        anchors { right: parent.right; top: parent.top; bottom: parent.bottom }
                        vue: flickMes
                    }
                    Liste {
                        id: listeMes
                        flick: flickMes
                        width: parent.width
                        appaires: true
                        panneau: panneau
                        cles: panneau.listeVisible ? panneau.tri.mes : []
                        gel: panneau.gel
                    }
                }
            }

            RowLayout {
                visible: panneau.listeVisible
                Layout.leftMargin: panneau.marge
                Layout.rightMargin: Theme.space?.scale[1] ?? 0
                Texte {
                    Layout.fillWidth: true; text: "Appareils à proximité"; echelon: 0; moyen: true
                    color: Theme.color?.textSecondary ?? "transparent"
                }
                // Recherche : l'indicateur d'activité tant qu'elle tourne, le bouton qui la relance sinon.
                Item {
                    id: recherche
                    objectName: "recherche"
                    implicitWidth: Theme.density?.controlHeight ?? 0
                    implicitHeight: implicitWidth
                    // Il reste en place sous l'indicateur d'activité, transparent : masqué, il perdrait le focus du
                    // clavier (L2-77). Pendant la recherche, Tab s'y arrête encore et une demande est ignorée
                    // (relancer) ; sans plaque au survol, comme « Actualiser » du réseau (D326, D335).
                    // Le bouton s'efface et reparaît par le ressort des fondus (reveal), sans saut.
                    Ressort {
                        id: voileRecherche; transition: "reveal"; nature: "fondu"
                        cible: panneau.etat.enRecherche ? 0 : 1
                    }
                    BoutonIcone {
                        id: boutonRecherche
                        objectName: "boutonRecherche"
                        anchors.fill: parent
                        opacity: voileRecherche.value
                        arret: true
                        nom: "view-refresh"
                        onClique: panneau.relancer()
                    }
                    // Les grains sont à l'accent atténué hors du curseur du clavier, à l'accent plein dessus : l'accent
                    // reste la marque du seul curseur. Le drapeau est posé sur un Item porteur, car l'indicateur ne
                    // lit que ses parents (Etats.herite) et le bouton ne doit pas en hériter.
                    Item {
                        anchors.fill: parent
                        readonly property bool dnInactive: !boutonRecherche.sousCurseur
                        Activite {
                            objectName: "activiteRecherche"; anchors.centerIn: parent
                            opacity: 1 - voileRecherche.value; visible: opacity > 0
                        }
                    }
                    Infobulle { cible: recherche; texte: "Rechercher les appareils" }
                }
            }
            // Hauteur fixe de cinq lignes : la fenêtre ne grandit pas par à-coups au fil de la recherche.
            Flickable {
                id: flickProches
                objectName: "listeProches"
                visible: panneau.listeVisible
                Layout.fillWidth: true
                Layout.preferredHeight: 5 * panneau.hauteurLigne
                contentHeight: listeProches.implicitHeight
                clip: true
                boundsBehavior: Flickable.StopAtBounds
                BarreDefilement {
                    id: temoinProches
                    parent: flickProches
                    anchors { right: parent.right; top: parent.top; bottom: parent.bottom }
                    vue: flickProches
                }
                Liste {
                    id: listeProches
                    flick: flickProches
                    width: parent.width
                    panneau: panneau
                    cles: panneau.listeVisible ? panneau.tri.proches : []
                    gel: panneau.gel
                }
            }
        }
    }
}
