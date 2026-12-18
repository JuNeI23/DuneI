-- Module du couvercle : couvercle fermé et autre écran actif, l'écran interne est désactivé ; il revient
-- sinon. La veille reste à logind (HandleLidSwitch, HandleLidSwitchDocked) : ce module ne gère que
-- l'affichage (L1-09). Il est chargé après le fragment machine, qui peut désigner l'écran interne.
local M = {
    interne = nil,     -- Nom de l'écran interne ; nil : repéré par son connecteur (MOTIFS).
    desactive = nil,   -- Nom de l'écran interne désactivé par ce module ; nil s'il est actif.
    etat = "busctl get-property org.freedesktop.login1 /org/freedesktop/login1 org.freedesktop.login1.Manager LidClosed",
}
local MOTIFS = { "^eDP", "^LVDS", "^DSI" }   -- Connecteurs des dalles intégrées, la règle de logind.

-- est_interne : dit si un écran est l'écran interne.
-- Entrée : nom (chaîne), nom de l'écran selon Hyprland. Sortie : booléen.
-- Erreurs : aucune. Dépendances : M.interne, MOTIFS.
function M.est_interne(nom)
    if M.interne then return nom == M.interne end
    for _, motif in ipairs(MOTIFS) do
        if nom:match(motif) then return true end
    end
    return false
end

-- ferme : lit l'état du couvercle auprès de logind.
-- Entrée : aucune. Sortie : vrai si le couvercle est fermé ; faux s'il est ouvert, absent ou illisible.
-- Erreurs : aucune. Dépendances : io.popen, la commande M.etat (busctl).
function M.ferme()
    local p = io.popen(M.etat .. " 2>/dev/null")
    if not p then return false end
    local r = p:read("a")
    p:close()
    return r:match("^b true") ~= nil
end

-- evaluer : applique l'état voulu de l'écran interne.
-- Entrée : ferme (booléen, facultatif), état donné par le commutateur ; lu auprès de logind s'il manque.
-- Sortie : aucune. Erreurs : celles de hl.monitor, hl.dispatch et hl.exec_cmd.
-- Dépendances : hl.get_monitors, hl.monitor, hl.dispatch, hl.dsp.focus, hl.exec_cmd, est_interne, ferme.
-- À la désactivation, le premier autre écran reprend le bureau que montrait l'écran interne (L2-101) : Hyprland
-- y range ses bureaux, mais derrière celui qu'il affiche déjà. La réactivation passe par un rechargement : le
-- fragment machine réapplique sa règle (mode, échelle).
function M.evaluer(ferme)
    if ferme == nil then ferme = M.ferme() end
    local interne, bureau, autre = nil, nil, nil
    for _, m in ipairs(hl.get_monitors()) do
        if M.est_interne(m.name) then
            interne, bureau = m.name, m.active_workspace and m.active_workspace.id
        else
            autre = autre or m.name
        end
    end
    if ferme and autre then
        if interne then
            hl.monitor({ output = interne, disabled = true })
            M.desactive = interne
            if bureau then
                hl.dispatch(hl.dsp.focus({ monitor = autre }))
                hl.dispatch(hl.dsp.focus({ workspace = bureau, on_current_monitor = true }))
            end
        end
    elseif M.desactive then
        M.desactive = nil
        hl.exec_cmd("hyprctl reload")
    end
end

-- apply : lie le commutateur du couvercle, suit les écrans ajoutés et retirés, puis évalue une fois.
-- Entrée : avant (fonction, facultative), appelée à chaque écran ajouté ou retiré avant l'évaluation du couvercle,
-- avec nil puis le nom de l'écran retiré (nil pour un ajout) : pendant monitor.removed, Hyprland liste encore l'écran
-- qui part. Le moteur d'agencement (L2-102) y réévalue l'ensemble, sans dépendre de l'ordre des écouteurs.
-- Sortie : aucune. Erreurs : celles de hl.bind et hl.on.
-- Dépendances : API hl de Hyprland 0.56, evaluer.
-- Un rechargement réapplique la règle machine et rallume l'écran interne : d'où la remise à zéro.
function M.apply(avant)
    M.desactive = nil
    -- Universelles : le couvercle agit aussi pendant le verrou initial (L1-10).
    hl.bind("switch:on:Lid Switch", function() M.evaluer(true) end,
            { locked = true, submap_universal = true, description = "Couvercle fermé : écran interne désactivé si un autre écran est actif" })
    hl.bind("switch:off:Lid Switch", function() M.evaluer(false) end,
            { locked = true, submap_universal = true, description = "Couvercle ouvert : écran interne rétabli" })
    local suivre = function(retire)
        if avant then avant(nil, retire) end
        M.evaluer()
    end
    hl.on("monitor.added", function() suivre(nil) end)
    hl.on("monitor.removed", function(m) suivre(m and m.name) end)
    M.evaluer()
end

return M
