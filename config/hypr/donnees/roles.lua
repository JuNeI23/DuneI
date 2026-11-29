-- Rôles applicatifs : le logiciel qui tient chaque rôle. Une touche lance un rôle, jamais un logiciel :
-- changer de terminal, c'est changer une ligne ici. Tous les choix sont provisoires ; les applications
-- se choisissent au lot 3. modules/clavier.lua préfixe chaque commande par « uwsm app -- ». Un rôle à
-- plusieurs variantes est une table ; l'entrée du raccourci nomme sa variante.
local dossier_captures = "~/Documents/Images/Captures"

return {
    terminal   = "kitty -1",  -- instance unique : chaque fenêtre s'ouvre dans le même processus (L1-18)
    fichiers   = "dolphin",
    navigateur = "firefox",
    lanceur    = "qs ipc -c dunei call lanceur basculer",  -- lanceur DuneI de la coque (L2-16)
    capture    = {                    -- remplacé par la capture DuneI (L2-30)
        zone    = "hyprshot -m region -o " .. dossier_captures,
        fenetre = "hyprshot -m window -o " .. dossier_captures,
        ecran   = "hyprshot -m output -m active -o " .. dossier_captures,
    },
}
