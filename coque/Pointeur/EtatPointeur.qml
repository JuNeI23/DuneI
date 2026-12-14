pragma Singleton
import QtQuick
import Quickshell
import Quickshell.Io

// EtatPointeur — état unique de la localisation du pointeur de la coque (L2-36) : position, écran visé et IPC.
// Rôle : à l'appel « pointeur montrer », que Hyprland lance quand Ctrl gauche est tenu seul une demi-seconde, lit la
// position du pointeur par « hyprctl -j cursorpos » (coordonnées logiques globales), retient l'écran qui contient ce
// point et la position locale à cet écran, puis publie une salve : les calques du pointeur y font partir leurs ondes.
// Le code ne connaît aucun écran par son nom : l'écran est celui dont le rectangle logique contient le point.
// Entrées : IPC « pointeur » : montrer, eteindre (avant une capture de l'écran entier, D375), etat ; substitut,
//           réservé aux coques d'essai : {ecrans: {nom: {x, y, largeur, hauteur}}}, à la place de Quickshell.screens,
//           que la plateforme offscreen n'a pas.
// Sorties : ecran, nom de l'écran de la dernière salve (« » avant la première et après une extinction) ; px, py,
//           position du pointeur en coordonnées logiques locales à cet écran ; salve, compteur des positions retenues,
//           0 au départ.
// Erreurs : aucune levée ; un hyprctl en échec, une réponse illisible ou un point hors de tout écran ne publient
//           aucune salve et se journalisent par console.warn (« pointeur : … »).
// Dépendances : quickshell ≥ 0.3 (Singleton, Process, StdioCollector, IpcHandler, Quickshell.screens),
//           hyprctl (cursorpos).
Singleton {
    id: racine

    property var substitut: null
    property string ecran: ""
    property real px: 0
    property real py: 0
    property int salve: 0

    // ecrans — rectangles logiques des écrans, pris du substitut s'il est posé.
    // Entrées : aucune. Sortie : liste de {nom, x, y, largeur, hauteur}. Erreurs : aucune.
    // Dépendances : substitut, Quickshell.screens.
    function ecrans(): var {
        if (substitut) return Object.keys(substitut.ecrans).map(nom => Object.assign({ nom }, substitut.ecrans[nom]))
        return Array.from(Quickshell.screens).map(s => ({ nom: s.name, x: s.x, y: s.y, largeur: s.width, hauteur: s.height }))
    }

    // localiser — retient l'écran qui contient un point global et publie une salve. L'écran, puis la position locale,
    // sont posés avant le compteur, pour que les calques qui suivent la salve lisent déjà les nouvelles valeurs.
    // Entrées : gx, gy, coordonnées logiques globales. Sortie : aucune.
    // Erreurs : un point hors de tout écran ne publie rien et se journalise. Dépendances : ecrans.
    function localiser(gx: real, gy: real): void {
        const e = ecrans().find(e => e.x <= gx && gx < e.x + e.largeur && e.y <= gy && gy < e.y + e.hauteur)
        if (!e) return console.warn(`pointeur : le point (${gx}, ${gy}) n'est sur aucun écran`)
        ecran = e.nom
        px = gx - e.x
        py = gy - e.y
        salve++
    }

    Process {
        id: releve
        command: ["hyprctl", "-j", "cursorpos"]
        stdout: StdioCollector { id: sortie }

        // onExited — décode la position rendue par hyprctl et la confie à localiser.
        // Entrée : code, code de sortie de hyprctl. Sortie : aucune.
        // Erreurs : un code non nul ou une réponse sans x et y numériques se journalisent, sans salve.
        // Dépendances : sortie, racine.localiser.
        onExited: code => {
            let p = null
            try { p = JSON.parse(sortie.text) } catch (e) {}
            if (code !== 0 || !Number.isFinite(p?.x) || !Number.isFinite(p?.y))
                return console.warn(`pointeur : position illisible (code ${code}) : ${sortie.text.trim()}`)
            racine.localiser(p.x, p.y)
        }
    }

    IpcHandler {
        target: "pointeur"

        // montrer — appui long de Ctrl gauche : relève la position du pointeur ; un relevé déjà en cours est gardé.
        // Entrées : aucune. Sortie : aucune. Erreurs : voir releve.onExited. Dépendances : releve.
        function montrer(): void { releve.running = true }

        // eteindre — efface aussitôt les ondes en vol, sur tous les écrans : dunei-capture l'appelle avant de capturer
        // l'écran entier, pour qu'un halo parti d'un Ctrl tenu avant Print ne s'imprime pas dans l'image (D375).
        // Entrées : aucune. Sortie : aucune ; ecran devient « », et la forme de l'écran visé s'éteint (cible faux).
        // Erreurs : aucune. Dépendances : racine.ecran.
        function eteindre(): void { racine.ecran = "" }

        // etat — état publié, pour les essais. Entrées : aucune. Sortie : JSON {ecran, px, py, salve}.
        // Erreurs : aucune. Dépendances : racine.ecran, px, py, salve.
        function etat(): string {
            return JSON.stringify({ ecran: racine.ecran, px: racine.px, py: racine.py, salve: racine.salve })
        }
    }
}
