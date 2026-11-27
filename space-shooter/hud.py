"""STARFALL - affichage du HUD : score, vies, arme, boss et bandeaux."""

import pygame

from assets import ICONS, C, draw_text
from settings import VIRTUAL_H, VIRTUAL_W

_BARS = {}


def _dark_bar(width, height, alpha):
    key = (width, height, alpha)
    surface = _BARS.get(key)
    if surface is None:
        surface = pygame.Surface((width, height), pygame.SRCALPHA)
        surface.fill((5, 5, 12, alpha))
        _BARS[key] = surface
    return surface


def draw_hud(surf, world, highscore):
    """Bandeau de score en haut et compteurs discrets en bas."""
    surf.blit(_dark_bar(VIRTUAL_W, 12, 150), (0, 0))

    draw_text(surf, f"SCORE {world.score:06d}", 5, 3, "white", shadow="void")
    if world.combo >= 5:
        multiplier = 1 + min(4, world.combo // 5)
        draw_text(surf, f"X{multiplier}", 78, 3, "gold", shadow="void")

    draw_text(
        surf, f"WAVE {world.wave}", VIRTUAL_W // 2, 3,
        "grey_light", align="center", shadow="void",
    )

    draw_text(
        surf, f"HI {highscore:06d}", VIRTUAL_W - 5, 3,
        "grey_light", align="right", shadow="void",
    )

    # bas de l'ecran : vies, bombes, niveau d'arme
    surf.blit(_dark_bar(VIRTUAL_W, 11, 120), (0, VIRTUAL_H - 11))
    x = 4
    for _ in range(min(5, world.player.lives)):
        surf.blit(ICONS["ship"], (x, VIRTUAL_H - 10))
        x += 9
    if world.player.lives > 5:
        draw_text(surf, f"+{world.player.lives - 5}", x, VIRTUAL_H - 9, "white")
        x += 12

    x += 4
    for _ in range(min(3, world.player.bombs)):
        surf.blit(ICONS["bomb"], (x, VIRTUAL_H - 10))
        x += 9

    draw_text(
        surf, "WPN", VIRTUAL_W - 30, VIRTUAL_H - 9,
        "grey", align="right",
    )
    px = VIRTUAL_W - 24
    for i in range(3):
        color = C("cyan") if i < world.player.weapon else C("grey_dark")
        pygame.draw.rect(surf, color, (px + i * 6, VIRTUAL_H - 8, 4, 5))


def draw_boss_bar(surf, world):
    boss = world.boss
    if boss is None or not boss.alive:
        return
    width = 168
    x = (VIRTUAL_W - width) // 2
    draw_text(
        surf, "DREADNOUGHT", VIRTUAL_W // 2, 15,
        "red_light", align="center", shadow="void",
    )
    y = 24
    pygame.draw.rect(surf, (5, 5, 12), (x - 1, y - 1, width + 2, 6))
    ratio = max(0.0, boss.hp / boss.max_hp)
    pygame.draw.rect(surf, C("red_dark"), (x, y, width, 4))
    if ratio > 0:
        pygame.draw.rect(
            surf, C("red"), (x, y, max(1, int(width * ratio)), 4)
        )
        pygame.draw.rect(
            surf, C("red_light"), (x, y, max(1, int(width * ratio)), 1)
        )


def draw_banner(surf, world):
    if world.banner_timer <= 0.0 or not world.banner_title:
        return
    if world.banner_timer < 0.3 and int(world.time * 22) % 2 == 0:
        return
    title = world.banner_title.upper()
    color = "red_light" if ("WARNING" in title or "CRITICAL" in title) \
        else "yellow"
    draw_text(
        surf, title, VIRTUAL_W // 2, 96,
        color, scale=2, shadow="void", align="center",
    )
    if world.banner_sub:
        draw_text(
            surf, world.banner_sub, VIRTUAL_W // 2, 116,
            "white", shadow="void", align="center",
        )
