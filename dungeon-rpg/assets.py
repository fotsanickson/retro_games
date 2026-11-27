"""Generation des assets : police pixel, tuiles et sprites dessines en code.

Aucune image externe n'est necessaire : tout est produit avec les primitives
de pygame, puis agrandi x3 a l'affichage pour un rendu pixel-art net.
"""

import math
import random

import pygame

from settings import PALETTE, TILE


def C(name):
    """Raccourci vers une couleur de la palette."""
    return PALETTE[name]


# ---------------------------------------------------------------------------
# Police pixel 5x7
# ---------------------------------------------------------------------------

_FONT = {
    " ": ("     ", "     ", "     ", "     ", "     ", "     ", "     "),
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#...#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", "..##.", "..##.", ".##.."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", "..##.", "..##.", ".##.."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", ".#.##", "#..##"),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "<": ("...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."),
    ">": (".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "*": (".....", "#.#.#", ".###.", "#####", ".###.", "#.#.#", "....."),
    "_": (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    "|": ("..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "#": (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
}

_ACCENTS = {
    "É": "E", "È": "E", "Ê": "E", "Ë": "E", "À": "A", "Â": "A",
    "Ç": "C", "Ù": "U", "Û": "U", "Î": "I", "Ï": "I", "Ô": "O",
    "Œ": "O", "œ": "O",
}

_TEXT_CACHE = {}


def _text_surface(text, color, scale, shadow):
    key = (text, color, scale, shadow)
    cached = _TEXT_CACHE.get(key)
    if cached is not None:
        return cached

    text = text.upper()
    w = max(1, len(text) * 6 * scale - scale)
    h = 7 * scale
    layer = pygame.Surface((w, h), pygame.SRCALPHA)

    col = PALETTE.get(color, color) if isinstance(color, str) else color
    cx = 0
    for ch in text:
        rows = _FONT.get(ch) or _FONT.get(_ACCENTS.get(ch, ch))
        if rows:
            for gy, row in enumerate(rows):
                for gx, c in enumerate(row):
                    if c == "#":
                        layer.fill(col, (cx + gx * scale, gy * scale, scale, scale))
        cx += 6 * scale

    if shadow:
        s_col = PALETTE.get(shadow, shadow) if isinstance(shadow, str) else shadow
        out = pygame.Surface((w + scale, h + scale), pygame.SRCALPHA)
        mask = pygame.mask.from_surface(layer)
        sil = mask.to_surface(setcolor=s_col, unsetcolor=(0, 0, 0, 0))
        out.blit(sil, (scale, scale))
        out.blit(layer, (0, 0))
        result = out
    else:
        result = layer

    if len(_TEXT_CACHE) > 600:
        _TEXT_CACHE.clear()
    _TEXT_CACHE[key] = result
    return result


def draw_text(surf, text, x, y, color, scale=1, shadow=None, align="left"):
    """Dessine du texte avec la police pixel (majuscules automatiques)."""
    if not text:
        return
    s = _text_surface(str(text), color, scale, shadow)
    if align == "center":
        x -= s.get_width() // 2
    elif align == "right":
        x -= s.get_width()
    surf.blit(s, (int(x), int(y)))


# ---------------------------------------------------------------------------
# Outils de dessin
# ---------------------------------------------------------------------------

def _sprite(w=TILE, h=TILE):
    return pygame.Surface((w, h), pygame.SRCALPHA)


def with_outline(surf, color=None):
    """Ajoute un liseré sombre 1 px autour d'un sprite (rendu 18x18)."""
    if color is None:
        color = C("void")
    w, h = surf.get_size()
    out = pygame.Surface((w + 2, h + 2), pygame.SRCALPHA)
    mask = pygame.mask.from_surface(surf)
    sil = mask.to_surface(setcolor=color, unsetcolor=(0, 0, 0, 0))
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if dx or dy:
                out.blit(sil, (dx + 1, dy + 1))
    out.blit(surf, (1, 1))
    return out


# ---------------------------------------------------------------------------
# Tuiles
# ---------------------------------------------------------------------------

def _make_floor(seed):
    r = random.Random(seed * 977 + 13)
    s = _sprite()
    base = (80, 70, 106) if seed % 2 == 0 else (72, 62, 96)
    s.fill(base)
    for _ in range(5):
        x, y = r.randint(1, 14), r.randint(1, 14)
        s.set_at((x, y), (98, 86, 126))
    for _ in range(2):
        x, y = r.randint(1, 13), r.randint(1, 13)
        s.fill((96, 84, 122), (x, y, 2, 1))
    # dalle : liseré clair en haut/gauche, ombre en bas/droite
    pygame.draw.line(s, (58, 48, 82), (0, 15), (15, 15))
    pygame.draw.line(s, (58, 48, 82), (15, 0), (15, 15))
    pygame.draw.line(s, (106, 94, 134), (0, 0), (15, 0))
    pygame.draw.line(s, (106, 94, 134), (0, 0), (0, 15))
    return s


def _make_wall(variant):
    s = _sprite()
    s.fill((46, 39, 66))
    mortar = (28, 24, 40)
    for y in (0, 8):
        s.fill(mortar, (0, y, 16, 2))
    if variant == 0:
        s.fill(mortar, (4, 0, 2, 8))
        s.fill(mortar, (11, 8, 2, 8))
    else:
        s.fill(mortar, (11, 0, 2, 8))
        s.fill(mortar, (5, 8, 2, 8))
    # lumieres / ombres des briques
    s.fill((62, 54, 86), (0, 2, 4, 1))
    s.fill((62, 54, 86), (6, 2, 5, 1))
    s.fill((62, 54, 86), (0, 10, 5, 1))
    s.fill((62, 54, 86), (11, 10, 5, 1))
    s.fill((36, 31, 52), (0, 6, 4, 1))
    s.fill((36, 31, 52), (6, 6, 5, 1))
    s.fill((36, 31, 52), (0, 14, 5, 1))
    s.fill((36, 31, 52), (11, 14, 5, 1))
    return s


def _make_torch():
    s = _sprite()
    glow = pygame.Surface((16, 16), pygame.SRCALPHA)
    pygame.draw.circle(glow, (232, 144, 48, 45), (8, 5), 7)
    s.blit(glow, (0, 0))
    s.fill((92, 64, 44), (7, 6, 2, 6))
    s.fill((140, 96, 60), (6, 10, 4, 2))
    pygame.draw.circle(s, (232, 144, 48), (8, 4), 3)
    pygame.draw.circle(s, (248, 224, 104), (8, 4), 2)
    s.set_at((8, 3), (255, 255, 220))
    return s


def _make_stairs():
    s = _make_floor(0)
    s.fill((18, 14, 28), (2, 3, 12, 12))
    steps = (
        ((3, 5, 10, 2), (122, 112, 150)),
        ((4, 7, 8, 2), (104, 94, 132)),
        ((5, 9, 6, 2), (86, 78, 112)),
        ((6, 11, 4, 2), (68, 60, 90)),
    )
    for (x, y, w, h), col in steps:
        s.fill(col, (x, y, w, h))
        s.fill((160, 150, 186), (x, y, w, 1))
    s.fill((18, 14, 28), (2, 3, 12, 1))
    return s


# ---------------------------------------------------------------------------
# Personnages
# ---------------------------------------------------------------------------

def _make_hero():
    s = _sprite()
    # cape
    pygame.draw.polygon(s, C("red_dark"), [(5, 8), (10, 8), (12, 14), (3, 14)])
    # jambes et bottes
    s.fill(C("brown_dark"), (5, 12, 2, 3))
    s.fill(C("brown_dark"), (9, 12, 2, 3))
    s.fill(C("brown"), (4, 14, 3, 2))
    s.fill(C("brown"), (9, 14, 3, 2))
    # torse
    s.fill(C("blue"), (4, 7, 8, 6))
    s.fill(C("blue_dark"), (4, 11, 8, 2))
    s.fill(C("gold_dark"), (4, 10, 8, 1))
    # epaules
    s.fill(C("stone_light"), (3, 7, 2, 3))
    s.fill(C("stone_light"), (11, 7, 2, 3))
    # tete
    s.fill(C("skin"), (5, 2, 6, 5))
    s.fill(C("skin_dark"), (5, 6, 6, 1))
    # casque
    s.fill(C("stone_light"), (4, 0, 8, 3))
    s.fill(C("stone"), (4, 2, 8, 1))
    s.fill(C("red"), (7, 0, 2, 1))
    # yeux
    s.set_at((6, 5), C("void"))
    s.set_at((9, 5), C("void"))
    # epee
    s.fill(C("grey"), (13, 2, 2, 9))
    s.fill(C("white"), (13, 2, 1, 8))
    pygame.draw.polygon(s, C("grey"), [(13, 1), (14, 1), (15, 2), (13, 3)])
    s.fill(C("gold"), (11, 10, 5, 2))
    s.fill(C("brown"), (13, 12, 2, 3))
    return with_outline(s)


def _make_slime():
    s = _sprite()
    pygame.draw.ellipse(s, C("green_dark"), (1, 7, 14, 8))
    pygame.draw.ellipse(s, C("green"), (1, 6, 14, 7))
    pygame.draw.ellipse(s, C("green_light"), (3, 7, 5, 3))
    s.fill(C("void"), (5, 9, 2, 3))
    s.fill(C("void"), (9, 9, 2, 3))
    s.fill(C("white"), (5, 9, 1, 1))
    s.fill(C("white"), (9, 9, 1, 1))
    s.fill(C("green_dark"), (7, 13, 2, 1))
    return with_outline(s)


def _make_bat():
    s = _sprite()
    pygame.draw.polygon(s, C("purple_dark"), [(6, 6), (0, 3), (1, 9), (5, 8)])
    pygame.draw.polygon(s, C("purple_dark"), [(9, 6), (15, 3), (14, 9), (10, 8)])
    pygame.draw.polygon(s, C("purple"), [(5, 5), (5, 1), (7, 4)])
    pygame.draw.polygon(s, C("purple"), [(10, 5), (10, 1), (8, 4)])
    pygame.draw.ellipse(s, C("purple"), (5, 4, 6, 8))
    s.fill(C("yellow"), (6, 7, 1, 2))
    s.fill(C("yellow"), (9, 7, 1, 2))
    s.fill(C("white"), (7, 10, 1, 1))
    s.fill(C("white"), (8, 10, 1, 1))
    return with_outline(s)


def _make_goblin():
    s = _sprite()
    pygame.draw.polygon(s, C("green"), [(4, 4), (0, 2), (3, 6)])
    pygame.draw.polygon(s, C("green"), [(11, 4), (15, 2), (12, 6)])
    s.fill(C("green"), (4, 3, 8, 6))
    s.fill(C("green_dark"), (4, 8, 8, 1))
    s.fill(C("yellow"), (5, 5, 2, 2))
    s.fill(C("yellow"), (9, 5, 2, 2))
    s.set_at((6, 6), C("red_dark"))
    s.set_at((10, 6), C("red_dark"))
    s.fill(C("green_dark"), (6, 8, 4, 1))
    s.set_at((7, 8), C("white"))
    s.set_at((8, 8), C("white"))
    s.fill(C("brown"), (4, 9, 8, 4))
    s.fill(C("brown_dark"), (4, 12, 8, 2))
    s.fill(C("green"), (2, 9, 2, 4))
    s.fill(C("green"), (12, 9, 2, 4))
    s.fill(C("brown_light"), (13, 5, 2, 6))
    s.fill(C("brown"), (12, 4, 4, 2))
    s.fill(C("brown_dark"), (5, 14, 2, 2))
    s.fill(C("brown_dark"), (9, 14, 2, 2))
    return with_outline(s)


def _make_skeleton():
    s = _sprite()
    s.fill(C("white"), (4, 1, 8, 7))
    s.fill(C("grey"), (4, 7, 8, 1))
    s.fill(C("void"), (5, 3, 2, 2))
    s.fill(C("void"), (9, 3, 2, 2))
    s.fill(C("void"), (7, 5, 2, 1))
    for tx in (5, 7, 9):
        s.fill(C("void"), (tx, 7, 1, 1))
    s.fill(C("grey"), (7, 8, 2, 5))
    for y in (9, 10, 11):
        s.fill(C("white"), (5, y, 6, 1))
    s.fill(C("white"), (2, 8, 3, 2))
    s.fill(C("white"), (11, 8, 3, 2))
    s.fill(C("white"), (5, 13, 2, 3))
    s.fill(C("white"), (9, 13, 2, 3))
    s.fill(C("grey"), (13, 3, 2, 8))
    s.fill(C("brown"), (12, 11, 4, 2))
    s.fill(C("brown"), (13, 13, 2, 1))
    return with_outline(s)


def _make_golem():
    s = _sprite()
    s.fill(C("stone"), (3, 3, 10, 9))
    s.fill(C("stone_dark"), (3, 2, 10, 2))
    s.fill(C("stone_light"), (3, 3, 10, 1))
    pygame.draw.line(s, C("stone_dark"), (6, 5), (6, 8))
    pygame.draw.line(s, C("stone_dark"), (10, 4), (10, 7))
    s.fill(C("cyan"), (5, 5, 2, 2))
    s.fill(C("cyan"), (9, 5, 2, 2))
    s.fill(C("stone_dark"), (6, 9, 4, 1))
    s.fill(C("stone_dark"), (1, 6, 2, 6))
    s.fill(C("stone_dark"), (13, 6, 2, 6))
    s.fill(C("stone_dark"), (4, 12, 3, 4))
    s.fill(C("stone_dark"), (9, 12, 3, 4))
    return with_outline(s)


def _make_boss():
    s = _sprite()
    # ailes
    pygame.draw.polygon(s, C("red_dark"), [(5, 5), (0, 1), (0, 9), (4, 9)])
    pygame.draw.polygon(s, C("red_dark"), [(10, 5), (15, 1), (15, 9), (11, 9)])
    # cornes
    pygame.draw.polygon(s, C("grey"), [(4, 3), (2, 0), (6, 2)])
    pygame.draw.polygon(s, C("grey"), [(11, 3), (13, 0), (9, 2)])
    # tete
    s.fill(C("red"), (4, 2, 8, 7))
    s.fill(C("red_dark"), (4, 2, 8, 1))
    s.fill(C("yellow"), (5, 4, 2, 2))
    s.fill(C("yellow"), (9, 4, 2, 2))
    s.set_at((6, 5), C("void"))
    s.set_at((10, 5), C("void"))
    s.fill(C("void"), (5, 7, 6, 2))
    s.set_at((6, 7), C("white"))
    s.set_at((9, 7), C("white"))
    # corps
    s.fill(C("red"), (4, 9, 8, 5))
    s.fill(C("red_dark"), (4, 12, 8, 2))
    s.fill(C("gold"), (4, 9, 8, 1))
    s.fill(C("red_dark"), (4, 14, 3, 2))
    s.fill(C("red_dark"), (9, 14, 3, 2))
    return with_outline(s)


# ---------------------------------------------------------------------------
# Objets
# ---------------------------------------------------------------------------

def _make_potion():
    s = _sprite()
    s.fill(C("brown"), (6, 1, 4, 3))
    s.fill(C("brown_dark"), (6, 3, 4, 1))
    s.fill(C("blue_light"), (5, 4, 6, 9))
    s.fill(C("red"), (6, 7, 4, 5))
    s.fill(C("white"), (6, 8, 1, 2))
    s.fill(C("blue_light"), (5, 4, 6, 1))
    return with_outline(s)


def _make_gold():
    s = _sprite()
    pygame.draw.circle(s, C("gold_dark"), (8, 9), 6)
    pygame.draw.circle(s, C("gold"), (8, 8), 6)
    pygame.draw.circle(s, C("yellow"), (8, 8), 4)
    pygame.draw.circle(s, C("gold_dark"), (8, 8), 2)
    s.set_at((5, 5), C("white"))
    return with_outline(s)


def _make_sword_item():
    s = _sprite()
    pygame.draw.polygon(s, C("grey"), [(11, 1), (14, 1), (5, 11), (4, 10), (10, 2)])
    pygame.draw.polygon(s, C("white"), [(12, 1), (14, 1), (5, 10), (4, 10)])
    s.fill(C("gold"), (3, 10, 7, 2))
    s.fill(C("brown"), (2, 12, 4, 2))
    return with_outline(s)


def _make_shield():
    s = _sprite()
    pygame.draw.polygon(s, C("blue_dark"), [(2, 3), (13, 3), (13, 9), (8, 13), (2, 9)])
    pygame.draw.polygon(s, C("blue"), [(4, 4), (11, 4), (11, 9), (8, 12), (4, 9)])
    s.fill(C("gold"), (7, 4, 2, 7))
    s.fill(C("gold"), (4, 6, 8, 1))
    return with_outline(s)


# ---------------------------------------------------------------------------
# Petites icones pour le HUD (8x8)
# ---------------------------------------------------------------------------

def _make_heart_icon():
    s = _sprite(8, 8)
    s.fill(C("red"), (1, 1, 2, 2))
    s.fill(C("red"), (5, 1, 2, 2))
    s.fill(C("red"), (1, 2, 6, 3))
    s.fill(C("red"), (2, 5, 4, 1))
    s.fill(C("red"), (3, 6, 2, 1))
    s.set_at((2, 1), C("red_light"))
    return s


def _make_coin_icon():
    s = _sprite(8, 8)
    pygame.draw.circle(s, C("gold_dark"), (4, 4), 4)
    pygame.draw.circle(s, C("gold"), (4, 4), 3)
    s.set_at((2, 2), C("yellow"))
    return s


def _make_potion_icon():
    s = _sprite(8, 8)
    s.fill(C("brown"), (3, 0, 2, 2))
    s.fill(C("blue_light"), (2, 2, 4, 6))
    s.fill(C("red"), (3, 4, 2, 3))
    s.set_at((3, 3), C("white"))
    return s


# ---------------------------------------------------------------------------
# Construction de la bibliotheque d'assets
# ---------------------------------------------------------------------------

SPRITES = {}
ICONS = {}
TILES = {}


def build_assets():
    """Construit (une seule fois) tous les sprites du jeu."""
    if SPRITES:
        return
    SPRITES["hero"] = _make_hero()
    SPRITES["slime"] = _make_slime()
    SPRITES["bat"] = _make_bat()
    SPRITES["goblin"] = _make_goblin()
    SPRITES["skeleton"] = _make_skeleton()
    SPRITES["golem"] = _make_golem()
    SPRITES["boss"] = _make_boss()
    SPRITES["potion"] = _make_potion()
    SPRITES["gold"] = _make_gold()
    SPRITES["sword"] = _make_sword_item()
    SPRITES["shield"] = _make_shield()

    ICONS["heart"] = _make_heart_icon()
    ICONS["coin"] = _make_coin_icon()
    ICONS["potion"] = _make_potion_icon()

    TILES["floor"] = [_make_floor(i) for i in range(3)]
    TILES["wall"] = [_make_wall(i) for i in range(2)]
    TILES["stairs"] = _make_stairs()
    TILES["torch"] = _make_torch()
