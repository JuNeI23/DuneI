-- GÉNÉRÉ depuis tokens.toml — NE PAS MODIFIER À LA MAIN
-- Usage : for _, r in ipairs(require("generated.hyprland-rules")) do hl.window_rule(r) end
return {
    { name = "fenetre-maj-taille", match = { class = "^dunei-maj$" }, size = { 860, 540 } },
    { name = "fenetre-fichiers-taille", match = { class = "^xdg-desktop-portal-gtk$" }, max_size = { "monitor_w*0.6", "monitor_h*0.6" } },
    { name = "plein-ecran-nu", match = { fullscreen_state_internal = 2 }, no_shadow = true, rounding = 0 },
}
