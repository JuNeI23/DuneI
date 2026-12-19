-- Module d'agencement des écrans (L2-102) : lit le fichier d'état écrit par la page Écran des Paramètres et émet,
-- pour l'ensemble d'écrans branché, une règle hl.monitor par écran (mode, position, échelle, rotation, extinction).
-- Un ensemble absent du fichier garde les règles du dépôt (fichier machine, puis auto-right de modules/ecrans.lua).
-- Chargé après le fragment machine, dont il l'emporte (la dernière règle qui correspond vaut), et avant le couvercle,
-- qui l'emporte sur lui ; le couvercle l'appelle avant lui-même à chaque branchement (voir hyprland.lua).
-- La coque appelle aussi appliquer par « hyprctl eval » pour un réglage à chaud.
local couvercle = require("modules.couvercle")

local M = {
    -- Fichier d'état de la machine, hors du dépôt.
    fichier = (os.getenv("XDG_STATE_HOME") or ((os.getenv("HOME") or "") .. "/.local/state")) .. "/dunei/ecrans.lua",
    courante = nil,   -- Clé de l'ensemble évalué en dernier ; nil avant la première évaluation.
    emis = false,     -- Vrai dès qu'une règle de ce module ou de la coque a été émise depuis le dernier chargement.
    -- Attente, en ms, entre un écran ajouté ou retiré et l'évaluation : pendant monitor.removed, Hyprland liste encore
    -- l'écran débranché, et un écran éteint émet aussi monitor.removed en restant listé (relevés du banc, L2-102).
    DELAI = 50,
}

-- signaler : écrit un message dans le journal du système, Hyprland n'offrant pas de journal au Lua.
-- Entrée : texte (chaîne). Sortie : aucune. Erreurs : celles de hl.exec_cmd. Dépendances : hl.exec_cmd, logger.
function M.signaler(texte)
    hl.exec_cmd("logger -t dunei-agencement '" .. texte:gsub("'", "'\\''") .. "'")
end

-- moniteurs : écrans branchés, désactivés compris (un écran interne éteint par le couvercle reste dans l'ensemble).
-- Entrée : aucune. Sortie : liste de { nom, description, cle } ; cle vaut la description, le nom sans description, ou
-- « <description> (<nom>) » quand deux écrans partagent une description, comme dans coque/Ecrans/ecrans.js.
-- Erreurs : aucune. Dépendances : hl.get_monitors.
function M.moniteurs()
    local liste, compte = {}, {}
    for _, m in ipairs(hl.get_monitors({ all = true })) do
        local d = m.description or ""
        liste[#liste + 1] = { nom = m.name, description = d }
        if d ~= "" then compte[d] = (compte[d] or 0) + 1 end
    end
    for _, m in ipairs(liste) do
        m.cle = m.description == "" and m.nom or (compte[m.description] > 1 and m.description .. " (" .. m.nom .. ")")
            or m.description
    end
    return liste
end

-- cle : clé d'un ensemble dans le fichier d'état. Entrée : moniteurs (liste de M.moniteurs). Sortie : les clés
-- triées, jointes par « | ». Erreurs : aucune. Dépendances : aucune.
function M.cle(moniteurs)
    local cles = {}
    for _, m in ipairs(moniteurs) do cles[#cles + 1] = m.cle end
    table.sort(cles)
    return table.concat(cles, "|")
end

-- lire : lit le fichier d'état comme une donnée, dans un environnement vide où aucune fonction n'est appelable.
-- Entrée : aucune. Sortie : la table { version = 1, ensembles }, ou nil si le fichier est absent (en silence),
-- illisible ou d'une autre version (signalé au journal). Erreurs : aucune. Dépendances : loadfile, signaler.
function M.lire()
    local f = io.open(M.fichier, "r")
    if not f then return nil end
    f:close()
    local morceau = loadfile(M.fichier, "t", {})
    local ok, t = false, nil
    if morceau then ok, t = pcall(morceau) end
    if ok and type(t) == "table" and t.version == 1 and type(t.ensembles) == "table" then return t end
    M.signaler("fichier d'état illisible ou de version inconnue, ignoré : " .. M.fichier)
    return nil
end

-- regle : table passée à hl.monitor pour un écran.
-- Entrées : selecteur (« desc:<description> » ou nom de sortie) ; r, son entrée { mode, x, y, echelle, rotation,
-- allume }. Sortie : table de règle. Erreurs : aucune. Dépendances : aucune.
function M.regle(selecteur, r)
    if not r.allume then return { output = selecteur, disabled = true } end
    return { output = selecteur, mode = r.mode, position = r.x .. "x" .. r.y, scale = r.echelle, transform = r.rotation }
end

-- valide : dit si une entrée du fichier d'état a tous ses champs, du bon type. Entrée : r, une valeur quelconque.
-- Sortie : booléen. Erreurs : aucune. Dépendances : aucune.
function M.valide(r)
    if type(r) ~= "table" or type(r.allume) ~= "boolean" then return false end
    if not r.allume then return true end
    for _, champ in ipairs({ "x", "y", "echelle", "rotation" }) do
        if type(r[champ]) ~= "number" then return false end
    end
    return type(r.mode) == "string"
end

-- selecteur : sélecteur Hyprland d'un écran : sa description, que l'écran garde d'une prise à l'autre, ou son nom de
-- sortie quand la description manque, est celle d'un jumeau ou commence celle d'un autre écran branché (Hyprland compare
-- « desc: » par préfixe). Entrées : m, l'écran ; moniteurs (liste de M.moniteurs). Sortie : chaîne. Erreurs : aucune.
-- Dépendances : aucune.
function M.selecteur(m, moniteurs)
    if m.cle ~= m.description then return m.nom end
    for _, o in ipairs(moniteurs) do
        if o ~= m and o.description:sub(1, #m.description) == m.description then return m.nom end
    end
    return "desc:" .. m.description
end

-- appliquer : émet les règles d'un agencement pour les écrans branchés qu'il nomme.
-- Entrées : agencement, table { [cle] = entrée } ; ferme (booléen, facultatif), état du couvercle, lu s'il manque.
-- Sortie : aucune ; M.emis passe à vrai si une règle part. Rien n'est émis si l'agencement éteindrait tous les
-- écrans branchés, ni si une entrée est malformée. Capot fermé, l'écran interne n'a pas de règle : celle du couvercle vaut.
-- Erreurs : celles de hl.monitor. Dépendances : moniteurs, valide, selecteur, regle, couvercle.ferme,
-- couvercle.est_interne, signaler.
function M.appliquer(agencement, ferme)
    if ferme == nil then ferme = couvercle.ferme() end
    local moniteurs, cibles, allumes = M.moniteurs(), {}, 0
    for _, m in ipairs(moniteurs) do
        local r = agencement[m.cle]
        if r ~= nil and not M.valide(r) then
            M.signaler("agencement ignoré, entrée malformée pour " .. m.cle)
            return
        end
        if ferme and #moniteurs > 1 and couvercle.est_interne(m.nom) then
            r = nil   -- Éteint par le couvercle, qui l'emporte : ni règle ni compte.
        elseif not r or r.allume then
            allumes = allumes + 1   -- Un écran sans entrée garde la règle du dépôt, donc reste allumé.
        end
        if r then cibles[#cibles + 1] = { m = m, r = r } end
    end
    if allumes == 0 then
        M.signaler("agencement refusé : il éteindrait tous les écrans")
        return
    end
    for _, c in ipairs(cibles) do
        hl.monitor(M.regle(M.selecteur(c.m, moniteurs), c.r))
        M.emis = true
    end
end

-- evaluer : applique l'agencement de l'ensemble branché quand l'ensemble a changé.
-- Entrée : ferme (booléen, facultatif), état du couvercle. Sortie : aucune. Même ensemble : rien. Ensemble changé
-- après des règles émises : « hyprctl reload », qui repart des règles du dépôt et rappelle apply. Sinon : l'entrée du
-- fichier, s'il y en a une. Erreurs : celles de appliquer et hl.exec_cmd. Dépendances : moniteurs, cle, lire,
-- appliquer.
function M.evaluer(ferme)
    local cle = M.cle(M.moniteurs())
    if cle == M.courante then return end
    if M.courante ~= nil and M.emis then
        hl.exec_cmd("hyprctl reload")
        return
    end
    M.courante = cle
    local f = M.lire()
    local agencement = f and f.ensembles[cle]
    if type(agencement) == "table" then M.appliquer(agencement, ferme) end
end

-- differer : programme une évaluation dans M.DELAI ms, une fois la liste des écrans de Hyprland à jour. Le couvercle
-- l'appelle à chaque écran ajouté ou retiré. Entrée : aucune. Sortie : aucune. Erreurs : celles de hl.timer.
-- Dépendances : hl.timer, evaluer.
function M.differer()
    hl.timer(function() M.evaluer() end, { timeout = M.DELAI, type = "oneshot" })
end

-- apply : remet l'état du module à zéro et évalue une fois. Le module ne s'abonne à rien : le couvercle appelle
-- differer avant lui-même à chaque écran ajouté ou retiré. Entrée : aucune. Sortie : aucune.
-- Erreurs : celles de evaluer. Dépendances : evaluer.
function M.apply()
    M.courante, M.emis = nil, false
    M.evaluer()
end

return M
