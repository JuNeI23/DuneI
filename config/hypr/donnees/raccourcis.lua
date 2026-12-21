-- Raccourcis et gestes de DuneI : des données seulement, contrôlées puis liées par modules/clavier.lua.
-- Grammaire (bible, ch. 7) : SUPER agit ou va ; SUPER + SHIFT emporte la fenêtre active ;
-- SUPER + CTRL redimensionne ; SUPER + ALT porte les actions rares ou système.
-- Une entrée : touches (syntaxe de hl.bind), action et ses paramètres, groupe, description, drapeaux
-- éventuels. Le groupe est obligatoire : une chaîne, ou false pour une touche matérielle que l'aide-mémoire
-- n'affiche pas ; modules/clavier.lua le préfixe à la description (« Groupe : description ») transmise à
-- Hyprland, d'où l'aide-mémoire (L2-28) lit les raccourcis en direct. Des entrées de même groupe et de même
-- description (les quatre directions, les bureaux) fusionnent en une seule ligne de l'aide-mémoire. La
-- description nomme l'action, non la touche. L'ordre de la table est
-- l'ordre des groupes affichés : Fenêtre, Déplacement, Bureaux, Applications, Capture, Session. Une entrée
-- « reserve » prend la touche pour un élément du backlog sans rien lier.
local M = { special = "accueil" }
M.touches = {}

-- ajouter : ajoute une entrée à la fin de la table.
-- Entrée : e — entrée de la table. Sortie : aucune. Erreurs : aucune. Dépendances : M.touches.
local function ajouter(e) M.touches[#M.touches + 1] = e end

-- Les quatre directions, par leur nom de touche Hyprland.
local DIRECTIONS = { "left", "right", "up", "down" }

-- fenetre : liaisons du groupe Fenêtre (action sur la fenêtre active).
-- Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : ajouter.
local function fenetre()
    local g = "Fenêtre"
    ajouter({ touches = "SUPER + C",       action = "fermer",   groupe = g, description = "Fermer" })
    ajouter({ touches = "SUPER + ALT + C", action = "tuer",     groupe = g, description = "Tuer l'application figée" })
    ajouter({ touches = "SUPER + M",       action = "agrandir", groupe = g, description = "Agrandir ou rendre à sa tuile" })
    ajouter({ touches = "SUPER + V",       action = "flottant", groupe = g, description = "Flottante ou tuilée" })
    ajouter({ touches = "SUPER + J",       action = "decoupe",  groupe = g, description = "Changer le sens de découpe" })
    ajouter({ touches = "SUPER + ALT + P", action = "epingler", groupe = g, description = "Épingler sur tous les bureaux" })
    -- Sélecteur de fenêtres de la coque (L2-17) : SUPER tenu, Tab avance, SHIFT + Tab recule (géré par la coque).
    ajouter({ touches = "SUPER + Tab", action = "global", raccourci = "dunei:selecteur", groupe = g,
              description = "Choisir une fenêtre" })
end

-- deplacement : liaisons du groupe Déplacement : focus, déplacement et redimensionnement dans les quatre
-- directions, puis les deux gestes de souris.
-- Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : ajouter, DIRECTIONS.
local function deplacement()
    local g = "Déplacement"
    for _, d in ipairs(DIRECTIONS) do
        ajouter({ touches = "SUPER + " .. d, action = "focus", direction = d, groupe = g, description = "Focus" })
        ajouter({ touches = "SUPER + SHIFT + " .. d, action = "deplacer", direction = d, groupe = g,
                  description = "Déplacer la fenêtre" })
        ajouter({ touches = "SUPER + CTRL + " .. d, action = "redimensionner", direction = d, groupe = g,
                  description = "Redimensionner" })
    end
    ajouter({ touches = "SUPER + mouse:272", action = "glisser", drapeaux = { mouse = true }, groupe = g,
              description = "Déplacer à la souris" })
    ajouter({ touches = "SUPER + mouse:273", action = "etirer", drapeaux = { mouse = true }, groupe = g,
              description = "Redimensionner à la souris" })
end

-- bureaux : liaisons du groupe Bureaux. Autant de bureaux que les jetons le déclarent
-- (generated/hyprland-binds.lua, au plus dix) ; la touche 0 mène au bureau 10. Envoyer ne suit pas la
-- fenêtre. Les touches sont désignées par leur code physique (code:10 pour la touche 1, code:19 pour la
-- touche 0) et non par leur symbole : en AZERTY, la rangée du haut produit « & é " … » sans Maj, et une
-- liaison sur « 1 » ne se déclencherait jamais (D159).
-- Entrées : aucune. Sortie : aucune. Erreurs : celle de require si le fragment généré manque.
-- Dépendances : ajouter, generated.hyprland-binds.
local function bureaux()
    local g = "Bureaux"
    for i = 1, require("generated.hyprland-binds").bureaux do
        ajouter({ touches = "SUPER + code:" .. (9 + i), action = "bureau", bureau = i, groupe = g,
                  description = "Aller au bureau" })
    end
    for i = 1, require("generated.hyprland-binds").bureaux do
        ajouter({ touches = "SUPER + SHIFT + code:" .. (9 + i), action = "envoyer", bureau = i, groupe = g,
                  description = "Envoyer, sans suivre" })
    end
    ajouter({ touches = "SUPER + mouse_down", action = "bureau", bureau = "e+1", groupe = g,
              description = "Bureau occupé voisin" })
    ajouter({ touches = "SUPER + mouse_up", action = "bureau", bureau = "e-1", groupe = g,
              description = "Bureau occupé voisin" })
    ajouter({ touches = "SUPER + S",         action = "special", groupe = g, description = "Afficher l'accueil" })
    ajouter({ touches = "SUPER + SHIFT + S", action = "ranger",  groupe = g, description = "Ranger dans l'accueil" })
end

-- applications : liaisons du groupe Applications, par rôle (donnees/roles.lua).
-- Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : ajouter.
local function applications()
    local g = "Applications"
    ajouter({ touches = "SUPER + Q", action = "role", role = "terminal",   groupe = g, description = "Terminal" })
    ajouter({ touches = "SUPER + E", action = "role", role = "fichiers",   groupe = g, description = "Fichiers" })
    ajouter({ touches = "SUPER + F", action = "role", role = "navigateur", groupe = g, description = "Navigateur" })
    ajouter({ touches = "SUPER + R", action = "role", role = "lanceur",    groupe = g, description = "Lanceur" })
    -- Coque : l'historique du presse-papiers (L2-31), par la cible IPC « pressepapiers ».
    ajouter({ touches = "SUPER + SHIFT + V", action = "commande", commande = "qs ipc -c dunei call pressepapiers basculer",
              groupe = g, description = "Presse-papiers" })
end

-- capture : liaisons du groupe Capture d'écran.
-- Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : ajouter.
local function capture()
    local g = "Capture"
    ajouter({ touches = "Print",         action = "role", role = "capture", variante = "zone",    groupe = g, description = "Zone" })
    ajouter({ touches = "SHIFT + Print", action = "role", role = "capture", variante = "fenetre", groupe = g, description = "Fenêtre" })
    ajouter({ touches = "CTRL + Print",  action = "role", role = "capture", variante = "ecran",   groupe = g, description = "Écran" })
end

-- session : liaisons du groupe Session, dont les cibles IPC de la coque « dunei ».
-- Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : ajouter.
local function session()
    local g = "Session"
    -- Verrouilleur provisoire (L1-09), remplacé à L2-22.
    ajouter({ touches = "SUPER + L", action = "commande", commande = "loginctl lock-session", groupe = g,
              description = "Verrouiller" })
    -- Coque : le menu de déconnexion (L2-23) ; SUPER + ALT + M reste l'issue de secours.
    ajouter({ touches = "SUPER + Escape", action = "commande", commande = "qs ipc -c dunei call deconnexion basculer",
              groupe = g, description = "Menu de déconnexion" })
    -- Coque : la galerie de fonds d'écran (L2-60).
    ajouter({ touches = "SUPER + W", action = "commande", commande = "qs ipc -c dunei call galerie basculer",
              groupe = g, description = "Fond d'écran" })
    -- Coque : le sélecteur d'émojis (L2-72) ; la touche étoile émet XF86Favorites sans Fn, F12 avec.
    ajouter({ touches = "SUPER + XF86Favorites", action = "commande", commande = "qs ipc -c dunei call emojis basculer",
              groupe = g, description = "Émojis" })
    ajouter({ touches = "SUPER + F12", action = "commande", commande = "qs ipc -c dunei call emojis basculer",
              groupe = g, description = "Émojis" })
    -- Coque : Paramètres, ouverts ou rejoints sur leur bureau (L2-32). Jamais Home seul : la touche dédiée reste libre.
    ajouter({ touches = "SUPER + Home", action = "commande", commande = "qs ipc -c dunei call parametres montrer",
              groupe = g, description = "Paramètres" })
    ajouter({ touches = "SUPER + ALT + R", action = "recharger", groupe = g, description = "Recharger la configuration" })
    ajouter({ touches = "SUPER + ALT + M", action = "commande", commande = "uwsm stop", groupe = g,
              description = "Quitter la session" })
    -- Coque : l'aide-mémoire des raccourcis (L2-28), par la cible IPC « raccourcis ».
    ajouter({ touches = "SUPER + slash", action = "commande", commande = "qs ipc -c dunei call raccourcis basculer",
              groupe = g, description = "Ces raccourcis" })
end

-- materiel : touches matérielles, actives écran verrouillé, hors aide-mémoire (groupe false) ; la diode du
-- micro suit la sourdine seule (L1-08, D38), et le bouton marche double appui met en veille (D106).
-- Entrées : aucune. Sortie : aucune. Erreurs : aucune. Dépendances : ajouter ; à l'appui, wpctl, dunei-volume,
-- brightnessctl, qs (IPC de la coque) et dunei-bouton-marche.
local function materiel()
    local v = { locked = true, repeating = true }
    ajouter({ touches = "XF86AudioMute", action = "commande", commande = "wpctl set-mute @DEFAULT_AUDIO_SINK@ toggle",
              drapeaux = { locked = true }, groupe = false, description = "Couper ou rétablir le son" })
    ajouter({ touches = "XF86AudioLowerVolume", action = "commande", commande = "dunei-volume bas",
              drapeaux = v, groupe = false, description = "Baisser le volume" })
    ajouter({ touches = "XF86AudioRaiseVolume", action = "commande", commande = "dunei-volume haut",
              drapeaux = v, groupe = false, description = "Monter le volume, jusqu'à 100 %" })
    ajouter({ touches = "XF86AudioMicMute", action = "commande", commande = "wpctl set-mute @DEFAULT_AUDIO_SOURCE@ toggle",
              drapeaux = { locked = true }, groupe = false, description = "Couper ou rétablir le micro" })
    ajouter({ touches = "XF86MonBrightnessDown", action = "commande", commande = "qs -c dunei ipc call luminosite baisser || brightnessctl -e2.2 -n2 set 5%-",
              drapeaux = v, groupe = false, description = "Baisser la luminosité" })
    ajouter({ touches = "XF86MonBrightnessUp", action = "commande", commande = "qs -c dunei ipc call luminosite monter || brightnessctl -e2.2 -n2 set 5%+",
              drapeaux = v, groupe = false, description = "Monter la luminosité" })
    ajouter({ touches = "XF86PowerOff", action = "commande",
              commande = '"${XDG_CONFIG_HOME:-$HOME/.config}/hypr/scripts/dunei-bouton-marche"',
              drapeaux = { locked = true }, groupe = false, description = "Mettre en veille par un double appui du bouton marche" })
end

fenetre()
deplacement()
bureaux()
applications()
capture()
session()
materiel()
-- Ctrl gauche tenu : la coque fait partir des ondes autour du pointeur. L'appui long part après input.repeat_delay
-- (entree.lua) ; non_consuming laisse passer Ctrl aux fenêtres et aux autres raccourcis (L2-36).
ajouter({ touches = "Control_L", action = "commande", commande = "qs ipc -c dunei call pointeur montrer",
          drapeaux = { long_press = true, non_consuming = true }, groupe = false,
          description = "Montrer le pointeur, Ctrl gauche tenu une demi-seconde" })

M.gestes = {
    { fingers = 3, direction = "horizontal", action = "workspace", description = "Changer de bureau" },
    { fingers = 3, direction = "down",       action = "special",   description = "Afficher ou masquer l'accueil" },
}

return M
