"""Constantes globales, dimensions et palette 16-bit du jeu."""

TITLE = "DONJON RETRO"

# --- Ecran virtuel (rendu pixel-art agrandi en nearest-neighbor) ---
VIRTUAL_W = 320
VIRTUAL_H = 240
SCALE = 3
FPS = 60

TILE = 16
MAP_W = 44
MAP_H = 32

# --- Decoupage de l'ecran ---
HUD_H = 16                     # barre du haut
LOG_H = 32                     # journal du bas
VIEW_W = VIRTUAL_W
VIEW_H = VIRTUAL_H - HUD_H - LOG_H   # 192 px = 12 tuiles

MAX_LOG_LINES = 3
MAX_LOG_LEN = 52

# --- Progression ---
START_FLOOR = 1
BOSS_FLOOR = 7

SAVE_FILE = "save.json"

# Palette "16-bit" : teintes de donjon crepusculaires + accents chauds.
PALETTE = {
    "void":        (10, 8, 18),
    "night":       (20, 16, 34),
    "shadow":      (32, 26, 52),
    "purple_dark": (52, 40, 76),
    "purple":      (84, 66, 120),
    "stone_dark":  (68, 60, 96),
    "stone":       (104, 96, 136),
    "stone_light": (148, 140, 176),
    "grey":        (176, 172, 192),
    "white":       (240, 236, 248),
    "skin":        (240, 192, 152),
    "skin_dark":   (196, 144, 112),
    "brown_dark":  (72, 48, 40),
    "brown":       (124, 84, 56),
    "brown_light": (176, 128, 84),
    "gold_dark":   (168, 112, 32),
    "gold":        (232, 184, 56),
    "yellow":      (248, 224, 104),
    "red_dark":    (120, 32, 52),
    "red":         (200, 56, 64),
    "red_light":   (240, 108, 96),
    "orange":      (232, 144, 48),
    "green_dark":  (32, 84, 60),
    "green":       (72, 156, 92),
    "green_light": (136, 212, 120),
    "teal":        (56, 148, 148),
    "cyan":        (112, 220, 216),
    "blue_dark":   (40, 56, 128),
    "blue":        (68, 108, 196),
    "blue_light":  (128, 176, 240),
    "pink":        (232, 136, 172),
}
