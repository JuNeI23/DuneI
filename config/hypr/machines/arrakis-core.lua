-- Matériel d'arrakis-core : portable à processeur AMD Mendocino (Radeon 610M), dalle de 15,6 pouces en 1920 × 1080,
-- environ 141 points par pouce.
-- Le seul fichier où le matériel de cette machine est nommé (écrans, disposition du clavier) ; chargé en
-- dernier par modules/machine.lua.

-- Écran interne, nommé par son port, qui ne change pas pour une dalle intégrée. Échelle validée à l'écran (D158).
hl.monitor({ output = "eDP-1", mode = "1920x1080@60", position = "0x0", scale = 1.25 })  -- surface logique de 1536 × 864
-- XWayland ne met pas les applications X11 à l'échelle (D161) : Steam reçoit l'échelle de l'écran par sa propre variable.
hl.env("STEAM_FORCE_DESKTOPUI_SCALING", "1.25")

-- Clavier interne en disposition française. Pas de touche Compose : AltGr y donne le troisième niveau (@, #, {, […),
-- et l'AZERTY porte déjà les accents (D160).
hl.config({ input = { kb_layout = "fr" } })

-- Écran externe fixe : à déclarer par sa description, relevée avec hyprctl monitors, jamais par son port.
-- hl.monitor({ output = "desc:<marque> <modèle>", mode = "preferred", position = "auto-right", scale = "auto" })

-- Aide-mémoire des raccourcis sur la touche qui porte « / » de l'AZERTY, Shift + « : » (D159, décision de Nicolas).
-- Hyprland 0.57 lit le symbole d'une touche sans ses modificateurs : Shift + « : » y donne colon, jamais slash,
-- si bien que SUPER + SHIFT + slash ne se déclencherait pas. La liaison vise donc la touche physique, code 60.
require("modules.clavier").remplacer("SUPER + slash", "SUPER + SHIFT + code:60")
