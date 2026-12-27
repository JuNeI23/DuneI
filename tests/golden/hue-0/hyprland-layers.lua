-- GÉNÉRÉ depuis tokens.toml — NE PAS MODIFIER À LA MAIN
-- Usage : for _, r in ipairs(require("generated.hyprland-layers")) do hl.layer_rule(r) end
return {
    { name = "dunei-verre-dunei-barre", match = { namespace = "^dunei-barre$" }, blur = true, blur_popups = true, ignore_alpha = 0.58, xray = true },
    { name = "dunei-verre-dunei-attention", match = { namespace = "^dunei-attention$" }, blur = true, blur_popups = true, ignore_alpha = 0.58, xray = false, animation = "fade" },
    { name = "dunei-verre-dunei-presquile", match = { namespace = "^dunei-presquile$" }, blur = true, blur_popups = true, ignore_alpha = 0.58, xray = false },
    { name = "dunei-verre-dunei-popovers", match = { namespace = "^dunei-popovers$" }, blur = true, blur_popups = true, ignore_alpha = 0.58, xray = false },
    { name = "dunei-verre-dunei-notifications", match = { namespace = "^dunei-notifications$" }, blur = true, blur_popups = true, ignore_alpha = 0.58, xray = false },
    { name = "dunei-verre-dunei-panneau", match = { namespace = "^dunei-panneau$" }, blur = true, blur_popups = true, ignore_alpha = 0.58, xray = false },
    { name = "dunei-verre-dunei-attention-selecteur", match = { namespace = "^dunei-attention-selecteur$" }, blur = true, blur_popups = true, ignore_alpha = 0.58, xray = false, animation = "fade" },
    { name = "dunei-verre-dunei-attention-deconnexion", match = { namespace = "^dunei-attention-deconnexion$" }, blur = true, blur_popups = true, ignore_alpha = 0.58, xray = false, animation = "fade" },
    { name = "dunei-verre-dunei-attention-lanceur", match = { namespace = "^dunei-attention-lanceur$" }, blur = true, blur_popups = true, ignore_alpha = 0.58, xray = false, animation = "fade" },
    { name = "dunei-verre-dunei-attention-autorisation", match = { namespace = "^dunei-attention-autorisation$" }, blur = true, blur_popups = true, ignore_alpha = 0.58, xray = false, animation = "fade" },
    { name = "dunei-verre-dunei-verrou", match = { namespace = "^dunei-verrou$" }, blur = true, blur_popups = true, ignore_alpha = 0.58, xray = false },
    { name = "dunei-verre-dunei-raccourcis", match = { namespace = "^dunei-raccourcis$" }, blur = true, blur_popups = true, ignore_alpha = 0.58, xray = false },
    { name = "dunei-verre-dunei-presse-papiers", match = { namespace = "^dunei-presse-papiers$" }, blur = true, blur_popups = true, ignore_alpha = 0.58, xray = false },
    { name = "dunei-verre-dunei-encart", match = { namespace = "^dunei-encart$" }, blur = true, blur_popups = true, ignore_alpha = 0.58, xray = false },
    { name = "dunei-verre-dunei-attention-partage", match = { namespace = "^dunei-attention-partage$" }, blur = true, blur_popups = true, ignore_alpha = 0.3, xray = false, animation = "fade" },
    { name = "dunei-fond", match = { namespace = "^dunei-fond$" }, no_anim = true },
}
