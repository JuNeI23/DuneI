-- GÉNÉRÉ depuis tokens.toml — NE PAS MODIFIER À LA MAIN
-- Usage : hl.config(require("generated.hyprland-tokens"))
-- thème : teinte 200.0°
return {
    general = {
        gaps_in     = 4,
        gaps_out    = 8,
        border_size = 0,
    },
    decoration = {
        rounding = 12,
        shadow = {
            enabled      = true,
            range        = 16,
            render_power = 2,
            offset       = { 0, 4 },
            color        = "rgba(0000005c)",
            color_inactive = "rgba(00000014)",
        },
        blur = {
            enabled           = true,
            size              = 8,
            passes            = 2,
            popups            = false,
            new_optimizations = true,
            ignore_opacity    = false,
        },
    },
    misc = {
        background_color = "rgba(020b0cff)",
    },
}
