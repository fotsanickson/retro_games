"""STARFALL - assets generes en code : police pixel, vaisseaux, tirs, bonus.

Aucune image externe : tout est dessine avec les primitives de pygame.
Les sprites sont pre-calcules une fois au demarrage dans les dictionnaires
SPRITES / BULLETS / POWERUPS / ICONS.
"""

import pygame

from settings import PALETTE, VIRTUAL_H, VIRTUAL_W


def C(name):
    """Raccourci vers une couleur de la palette."""
    return PALETTE[name]


# ---------------------------------------------------------------------------
# Police pixel 5x7 (majuscules automatiques)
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
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "@": (".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."),
}

_ACCENTS = {
    "É": "E", "È": "E", "Ê": "E", "Ë": "E", "À": "A", "Â": "A",
    "Ç": "C", "Ù": "U", "Û": "U", "Î": "I", "Ï": "I", "Ô": "O",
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
                for gx, cell in enumerate(row):
                    if cell == "#":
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

    if len(_TEXT_CACHE) > 800:
        _TEXT_CACHE.clear()
    _TEXT_CACHE[key] = result
    return result


def text_width(text, scale=1):
    """Largeur en pixels d'un texte rendu avec la police pixel."""
    return max(1, len(str(text)) * 6 * scale - scale)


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

def _sprite(w, h):
    return pygame.Surface((w, h), pygame.SRCALPHA)


def with_outline(surf, color=None):
    """Ajoute un liseré sombre 1 px autour d'un sprite."""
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
# Vaisseaux
# ---------------------------------------------------------------------------

def _make_player():
    s = _sprite(13, 13)
    # ailes
    pygame.draw.polygon(s, C("blue_dark"), [(0, 7), (4, 5), (4, 11), (1, 12)])
    pygame.draw.polygon(s, C("blue_dark"), [(12, 7), (8, 5), (8, 11), (11, 12)])
    pygame.draw.polygon(s, C("blue"), [(1, 8), (4, 6), (4, 10), (2, 11)])
    pygame.draw.polygon(s, C("blue"), [(11, 8), (8, 6), (8, 10), (10, 11)])
    # fuselage
    pygame.draw.polygon(s, C("blue"), [(6, 0), (9, 4), (9, 10), (6, 8), (3, 10), (3, 4)])
    pygame.draw.polygon(s, C("blue_light"), [(6, 1), (8, 4), (8, 7), (6, 6), (4, 7), (4, 4)])
    # cockpit
    s.fill(C("cyan"), (5, 3, 3, 3))
    s.fill(C("white"), (6, 3, 1, 2))
    # reacteurs
    s.fill(C("grey_dark"), (3, 9, 2, 2))
    s.fill(C("grey_dark"), (8, 9, 2, 2))
    s.fill(C("gold"), (4, 10, 1, 1))
    s.fill(C("gold"), (8, 10, 1, 1))
    return with_outline(s)


def _make_drone():
    s = _sprite(12, 12)
    # ailerons
    pygame.draw.polygon(s, C("green_dark"), [(1, 4), (0, 0), (4, 3)])
    pygame.draw.polygon(s, C("green_dark"), [(10, 4), (11, 0), (7, 3)])
    # corps
    pygame.draw.ellipse(s, C("green_dark"), (1, 3, 10, 8))
    pygame.draw.ellipse(s, C("green"), (1, 2, 10, 7))
    pygame.draw.ellipse(s, C("green_light"), (3, 3, 4, 2))
    # oeil
    s.fill(C("red_dark"), (4, 6, 4, 3))
    s.fill(C("red"), (5, 6, 2, 2))
    s.set_at((6, 7), C("yellow"))
    # pattes
    s.fill(C("green_dark"), (3, 10, 2, 1))
    s.fill(C("green_dark"), (7, 10, 2, 1))
    return with_outline(s)


def _make_darter():
    s = _sprite(11, 13)
    # ailes en fleche vers le bas
    pygame.draw.polygon(s, C("orange"), [(1, 1), (5, 3), (5, 9), (0, 7)])
    pygame.draw.polygon(s, C("orange"), [(9, 1), (5, 3), (5, 9), (10, 7)])
    pygame.draw.polygon(s, C("gold"), [(3, 1), (7, 1), (5, 11)])
    pygame.draw.polygon(s, C("yellow"), [(4, 2), (6, 2), (5, 7)])
    s.fill(C("red_dark"), (4, 4, 3, 2))
    s.set_at((5, 4), C("white"))
    # reacteur
    s.fill(C("red"), (4, 10, 3, 2))
    return with_outline(s)


def _make_gunner():
    s = _sprite(14, 14)
    # canons
    s.fill(C("grey_dark"), (2, 9, 3, 5))
    s.fill(C("grey_dark"), (9, 9, 3, 5))
    s.fill(C("red"), (3, 12, 1, 2))
    s.fill(C("red"), (10, 12, 1, 2))
    # coque
    pygame.draw.polygon(s, C("purple_dark"), [(1, 3), (13, 3), (11, 11), (3, 11)])
    pygame.draw.polygon(s, C("purple"), [(2, 4), (12, 4), (10, 9), (4, 9)])
    pygame.draw.polygon(s, C("purple_light"), [(4, 4), (10, 4), (9, 6), (5, 6)])
    # oeil
    s.fill(C("magenta"), (4, 6, 6, 3))
    s.fill(C("pink"), (6, 7, 2, 1))
    return with_outline(s)


def _make_tank():
    s = _sprite(19, 16)
    # blindage
    pygame.draw.polygon(s, C("grey_dark"), [(1, 4), (18, 4), (16, 14), (3, 14)])
    pygame.draw.rect(s, C("grey"), (3, 3, 13, 10))
    pygame.draw.rect(s, C("grey_light"), (4, 3, 11, 2))
    pygame.draw.rect(s, C("grey_dark"), (5, 7, 9, 4))
    # coeur
    s.fill(C("red_dark"), (7, 7, 5, 5))
    s.fill(C("red"), (8, 8, 3, 3))
    s.set_at((9, 8), C("yellow"))
    # canons lateraux
    s.fill(C("grey_dark"), (0, 7, 3, 4))
    s.fill(C("grey_dark"), (16, 7, 3, 4))
    s.fill(C("red"), (0, 10, 2, 1))
    s.fill(C("red"), (17, 10, 2, 1))
    # chenilles
    s.fill(C("indigo"), (3, 13, 13, 2))
    for x in range(4, 15, 3):
        s.set_at((x, 14), C("grey"))
    return with_outline(s)


def _make_boss():
    s = _sprite(46, 36)
    # ailes laterales
    pygame.draw.polygon(
        s, C("purple_dark"), [(0, 12), (8, 5), (16, 7), (16, 20), (7, 22), (2, 18)]
    )
    pygame.draw.polygon(
        s, C("purple_dark"), [(45, 12), (37, 5), (29, 7), (29, 20), (38, 22), (43, 18)]
    )
    pygame.draw.polygon(s, C("purple"), [(3, 12), (9, 8), (14, 9), (13, 17), (6, 18)])
    pygame.draw.polygon(s, C("purple"), [(42, 12), (36, 8), (31, 9), (32, 17), (39, 18)])
    # canons
    s.fill(C("grey_dark"), (5, 20, 7, 10))
    s.fill(C("grey_dark"), (34, 20, 7, 10))
    s.fill(C("red_dark"), (6, 28, 5, 2))
    s.fill(C("red_dark"), (35, 28, 5, 2))
    # corps
    pygame.draw.polygon(
        s, C("purple_dark"),
        [(14, 2), (31, 2), (40, 11), (37, 27), (23, 34), (8, 27), (5, 11)],
    )
    pygame.draw.polygon(
        s, C("purple"),
        [(15, 5), (30, 5), (36, 12), (33, 25), (23, 30), (12, 25), (9, 12)],
    )
    pygame.draw.polygon(
        s, C("purple_light"),
        [(16, 7), (23, 5), (23, 22), (14, 20), (12, 12)],
    )
    # yeux
    s.fill(C("red_dark"), (10, 13, 7, 5))
    s.fill(C("red_dark"), (29, 13, 7, 5))
    s.fill(C("red"), (11, 14, 5, 3))
    s.fill(C("red"), (30, 14, 5, 3))
    s.fill(C("red_light"), (12, 14, 2, 1))
    s.fill(C("red_light"), (31, 14, 2, 1))
    # coeur
    pygame.draw.circle(s, C("magenta"), (23, 21), 7)
    pygame.draw.circle(s, C("pink"), (23, 21), 5)
    pygame.draw.circle(s, C("white"), (23, 21), 2)
    # mandibules
    pygame.draw.polygon(s, C("grey_dark"), [(14, 28), (19, 26), (20, 30), (16, 32)])
    pygame.draw.polygon(s, C("grey_dark"), [(31, 28), (26, 26), (25, 30), (29, 32)])
    return with_outline(s)


# ---------------------------------------------------------------------------
# Tirs
# ---------------------------------------------------------------------------

def _make_player_bullet():
    s = _sprite(3, 9)
    s.fill(C("cyan"), (0, 0, 3, 9))
    s.fill(C("white"), (1, 0, 1, 6))
    s.fill(C("cyan_light"), (0, 1, 3, 2))
    return s


def _make_enemy_bullet():
    s = _sprite(5, 5)
    pygame.draw.circle(s, C("magenta"), (2, 2), 2)
    s.set_at((2, 2), C("white"))
    s.set_at((2, 1), C("pink"))
    return s


def _make_boss_bullet():
    s = _sprite(7, 7)
    pygame.draw.circle(s, C("red_dark"), (3, 3), 3)
    pygame.draw.circle(s, C("red"), (3, 3), 2)
    s.set_at((3, 3), C("yellow"))
    s.set_at((3, 2), C("red_light"))
    return s


# ---------------------------------------------------------------------------
# Bonus
# ---------------------------------------------------------------------------

def _make_powerup(color_name, letter):
    col = C(color_name)
    dark = C("deep")
    s = _sprite(11, 11)
    pygame.draw.rect(s, dark, (0, 0, 11, 11), border_radius=2)
    pygame.draw.rect(s, col, (0, 0, 11, 11), 2, border_radius=2)
    pygame.draw.rect(s, col, (2, 2, 7, 7), 1, border_radius=1)
    draw_text(s, letter, 5, 2, "white", align="center")
    return s


def _make_life_icon():
    s = _sprite(8, 8)
    s.fill(C("pink"), (1, 1, 2, 2))
    s.fill(C("pink"), (5, 1, 2, 2))
    s.fill(C("pink"), (1, 2, 6, 3))
    s.fill(C("pink"), (2, 5, 4, 1))
    s.fill(C("pink"), (3, 6, 2, 1))
    s.set_at((2, 2), C("white"))
    return s


def _make_bomb_icon():
    s = _sprite(8, 8)
    pygame.draw.circle(s, C("grey_dark"), (4, 5), 3)
    pygame.draw.circle(s, C("orange"), (4, 5), 2)
    s.set_at((3, 4), C("yellow"))
    s.fill(C("grey_light"), (5, 1, 1, 2))
    s.set_at((6, 1), C("yellow"))
    return s


def _make_ship_icon():
    s = _sprite(8, 8)
    pygame.draw.polygon(s, C("blue"), [(4, 0), (7, 6), (4, 4), (1, 6)])
    s.set_at((4, 2), C("cyan"))
    return s


# ---------------------------------------------------------------------------
# Surcouche CRT (scanlines + vignette)
# ---------------------------------------------------------------------------

def make_crt_overlay():
    """Genere une surcouche scanlines/vignette pour l'effet ecran cathodique."""
    overlay = pygame.Surface((VIRTUAL_W, VIRTUAL_H), pygame.SRCALPHA)
    for y in range(0, VIRTUAL_H, 2):
        pygame.draw.line(overlay, (0, 0, 0, 34), (0, y), (VIRTUAL_W, y))
    # vignette : anneaux sombres de plus en plus opaques vers les bords
    for i in range(9):
        alpha = 6 + i * 2
        pygame.draw.rect(
            overlay, (0, 0, 0, alpha),
            (i, i, VIRTUAL_W - i * 2, VIRTUAL_H - i * 2), 1,
        )
    return overlay


# ---------------------------------------------------------------------------
# Bibliotheque d'assets
# ---------------------------------------------------------------------------

SPRITES = {}
BULLETS = {}
POWERUPS = {}
ICONS = {}


def build_assets():
    """Construit (une seule fois) tous les sprites du jeu."""
    if SPRITES:
        return
    SPRITES["player"] = _make_player()
    SPRITES["drone"] = _make_drone()
    SPRITES["darter"] = _make_darter()
    SPRITES["gunner"] = _make_gunner()
    SPRITES["tank"] = _make_tank()
    SPRITES["boss"] = _make_boss()

    BULLETS["player"] = _make_player_bullet()
    BULLETS["enemy"] = _make_enemy_bullet()
    BULLETS["boss"] = _make_boss_bullet()

    POWERUPS["weapon"] = _make_powerup("cyan", "W")
    POWERUPS["shield"] = _make_powerup("blue_light", "S")
    POWERUPS["bomb"] = _make_powerup("orange", "B")
    POWERUPS["life"] = _make_powerup("pink", "L")

    ICONS["ship"] = _make_ship_icon()
    ICONS["bomb"] = _make_bomb_icon()
    ICONS["life"] = _make_life_icon()
