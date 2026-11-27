"""STARFALL - constantes globales : dimensions, palette neon et reglages.

Le jeu est rendu dans une surface virtuelle de 320x240, puis agrandie en
nearest-neighbor x3 pour obtenir un look pixel-art net.
"""

TITLE = "STARFALL"

# --- Ecran ---------------------------------------------------------------
VIRTUAL_W = 320
VIRTUAL_H = 240
SCALE = 3
FPS = 60

# --- Zones de jeu --------------------------------------------------------
HUD_H = 14                     # bandeau de score en haut
PLAY_TOP = 24                  # limite haute du vaisseau
PLAY_BOTTOM = VIRTUAL_H - 14   # limite basse (au-dessus des icones)
PLAY_LEFT = 8
PLAY_RIGHT = VIRTUAL_W - 8

# --- Vaisseau joueur -----------------------------------------------------
PLAYER_SPEED = 170.0           # pixels / seconde
PLAYER_FIRE_COOLDOWN = 0.145   # secondes entre deux tirs
PLAYER_BULLET_SPEED = 350.0
PLAYER_START_LIVES = 3
PLAYER_START_BOMBS = 1
PLAYER_MAX_BOMBS = 3
PLAYER_INVULN = 1.8            # clignotement apres une touche
PLAYER_HITBOX = 3.0            # rayon de collision (minuscule = arcade)
PLAYER_RESPAWN_DELAY = 1.1

# --- Directeur de vagues -------------------------------------------------
BOSS_EVERY = 5
WAVE_BANNER_TIME = 1.5
WAVE_GAP = 1.6

# --- Divers --------------------------------------------------------------
HIGHSCORE_FILE = "highscore.json"
MAX_PARTICLES = 420

# Palette "neon 16-bit" : fond spatial bleu nuit + accents cyber.
PALETTE = {
    "void":        (5, 5, 12),
    "deep":        (8, 8, 22),
    "night":       (14, 14, 36),
    "indigo":      (26, 24, 58),
    "purple_dark": (48, 34, 82),
    "purple":      (88, 62, 140),
    "purple_light": (140, 108, 200),
    "magenta":     (224, 72, 168),
    "pink":        (244, 140, 196),
    "red_dark":    (120, 28, 54),
    "red":         (220, 56, 72),
    "red_light":   (255, 116, 112),
    "orange":      (240, 140, 48),
    "gold":        (232, 184, 56),
    "yellow":      (252, 232, 120),
    "green_dark":  (24, 92, 68),
    "green":       (64, 190, 118),
    "green_light": (140, 240, 160),
    "teal":        (48, 176, 176),
    "cyan":        (96, 232, 232),
    "cyan_light":  (188, 252, 252),
    "blue_dark":   (32, 56, 128),
    "blue":        (68, 116, 212),
    "blue_light":  (124, 176, 248),
    "grey_dark":   (58, 62, 84),
    "grey":        (104, 110, 136),
    "grey_light":  (164, 172, 196),
    "white":       (244, 246, 255),
    "skin":        (240, 196, 152),
    "brown":       (124, 84, 56),
}
