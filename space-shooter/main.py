"""STARFALL - un shoot'em up 2D retro en pixel-art.

Lancement :  python main.py
Test auto :  python main.py --smoke   (rendu factice, aucune fenetre)

Commandes : fleches/WASD pour bouger, ESPACE pour tirer, X pour la bombe,
P/ECHAP pour mettre en pause, M pour couper le son, F1 pour le filtre CRT.
"""

import math
import os
import random
import sys

import pygame

from assets import (
    C,
    SPRITES,
    build_assets,
    draw_text,
    make_crt_overlay,
    text_width,
)
from audio import SAMPLE_RATE, Audio
from hud import draw_banner, draw_boss_bar, draw_hud
from save import load_highscore, save_highscore
from settings import (
    FPS,
    SCALE,
    TITLE,
    VIRTUAL_H,
    VIRTUAL_W,
)
from world import World


# ---------------------------------------------------------------------------
# Fond etoile
# ---------------------------------------------------------------------------

class Starfield:
    """Trois couches d'etoiles en parallaxe + une nebuleuse qui defile."""

    def __init__(self):
        self.rng = random.Random(2026)
        self.stars = []
        layers = (
            (14.0, "grey_dark", 1, 42),
            (38.0, "grey", 1, 26),
            (82.0, "white", 2, 14),
        )
        for speed, color, size, count in layers:
            for _ in range(count):
                self.stars.append([
                    self.rng.uniform(0.0, VIRTUAL_W),
                    self.rng.uniform(0.0, VIRTUAL_H),
                    speed * self.rng.uniform(0.8, 1.25),
                    color,
                    size,
                    self.rng.uniform(0.0, 6.28),
                ])
        self.nebula = self._make_nebula()

    def _make_nebula(self):
        surface = pygame.Surface((VIRTUAL_W, VIRTUAL_H), pygame.SRCALPHA)
        rng = random.Random(99)
        colors = ((80, 40, 140), (40, 70, 150), (120, 34, 110))
        for i in range(7):
            x = rng.uniform(0, VIRTUAL_W)
            y = rng.uniform(0, VIRTUAL_H)
            radius = rng.uniform(30, 85)
            color = colors[i % len(colors)]
            pygame.draw.circle(
                surface, (*color, 13), (int(x), int(y)), int(radius)
            )
        return surface

    def update(self, dt):
        for star in self.stars:
            star[1] += star[2] * dt
            if star[1] > VIRTUAL_H:
                star[1] -= VIRTUAL_H
                star[0] = self.rng.uniform(0.0, VIRTUAL_W)

    def draw(self, surf, time):
        surf.fill((5, 5, 12))
        offset = int((time * 5.0) % VIRTUAL_H)
        surf.blit(self.nebula, (0, offset - VIRTUAL_H))
        surf.blit(self.nebula, (0, offset))
        for x, y, _speed, color, size, phase in self.stars:
            if int(time * 3.0 + phase) % 7 == 0 and size == 1:
                continue
            surf.fill(C(color), (int(x), int(y), size, size))


# ---------------------------------------------------------------------------
# Jeu
# ---------------------------------------------------------------------------

class Game:
    def __init__(self, enable_audio=True):
        if enable_audio:
            pygame.mixer.pre_init(SAMPLE_RATE, -16, 1, 512)
        pygame.init()
        pygame.display.set_caption(f"{TITLE} - 2D RETRO SHOOTER")
        self.window = pygame.display.set_mode(
            (VIRTUAL_W * SCALE, VIRTUAL_H * SCALE), pygame.RESIZABLE
        )
        self.surface = pygame.Surface((VIRTUAL_W, VIRTUAL_H)).convert()
        self.clock = pygame.time.Clock()

        build_assets()
        self.crt = make_crt_overlay()
        self.show_crt = True
        self.stars = Starfield()
        self.audio = Audio(enabled=enable_audio)

        data = load_highscore()
        self.highscore = data["score"]
        self.best_wave = data["wave"]

        self.state = "title"
        self.world = None
        self.menu = (
            ("START GAME", "start"),
            ("CONTROLS", "controls"),
            ("QUIT", "quit"),
        )
        self.menu_index = 0
        self.new_record = False
        self.time = 0.0
        self.running = True

    # ------------------------------------------------------------------
    # Boucle principale
    # ------------------------------------------------------------------
    def run(self):
        while self.running:
            dt = min(self.clock.tick(FPS) / 1000.0, 0.05)
            for event in pygame.event.get():
                self.handle_event(event)
            self.update(dt)
            self.draw()
            self.present()
        self._record_score()
        pygame.quit()

    def present(self):
        """Affiche la surface virtuelle en conservant le ratio 4:3."""
        win_w, win_h = self.window.get_size()
        scale = min(win_w / VIRTUAL_W, win_h / VIRTUAL_H)
        size = (max(1, int(VIRTUAL_W * scale)),
                max(1, int(VIRTUAL_H * scale)))
        self.window.fill((0, 0, 0))
        scaled = pygame.transform.scale(self.surface, size)
        self.window.blit(
            scaled, ((win_w - size[0]) // 2, (win_h - size[1]) // 2)
        )
        pygame.display.flip()

    # ------------------------------------------------------------------
    # Entrees
    # ------------------------------------------------------------------
    def handle_event(self, event):
        if event.type == pygame.QUIT:
            self.running = False
            return
        if event.type != pygame.KEYDOWN:
            return

        if event.key == pygame.K_F1:
            self.show_crt = not self.show_crt
            return
        if event.key == pygame.K_m:
            self.audio.toggle_mute()
            return
        self._state_key(event.key)

    def _state_key(self, key):
        if self.state == "title":
            if key in (pygame.K_UP, pygame.K_w, pygame.K_z):
                self.menu_index = (self.menu_index - 1) % len(self.menu)
            elif key in (pygame.K_DOWN, pygame.K_s):
                self.menu_index = (self.menu_index + 1) % len(self.menu)
            elif key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER):
                self._activate_menu()
            elif key == pygame.K_ESCAPE:
                self.running = False

        elif self.state == "controls":
            if key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE,
                       pygame.K_KP_ENTER):
                self.state = "title"

        elif self.state == "play":
            if key in (pygame.K_ESCAPE, pygame.K_p):
                self.state = "paused"
            elif key == pygame.K_x:
                self.world.bomb()

        elif self.state == "paused":
            if key in (pygame.K_ESCAPE, pygame.K_p, pygame.K_RETURN,
                       pygame.K_SPACE, pygame.K_KP_ENTER):
                self.state = "play"
            elif key == pygame.K_q:
                self.return_to_title()

        elif self.state == "gameover":
            if key == pygame.K_r:
                self.start_game()
            elif key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE,
                         pygame.K_KP_ENTER):
                self.return_to_title()

    def _activate_menu(self):
        action = self.menu[self.menu_index][1]
        if action == "start":
            self.start_game()
        elif action == "controls":
            self.state = "controls"
        elif action == "quit":
            self.running = False

    def start_game(self):
        self.world = World(self.audio, self.highscore)
        self.state = "play"
        self.new_record = False

    def return_to_title(self):
        self._record_score()
        self.world = None
        self.state = "title"
        self.menu_index = 0

    # ------------------------------------------------------------------
    # Mise a jour
    # ------------------------------------------------------------------
    def update(self, dt):
        self.time += dt
        self.stars.update(dt)
        if self.state == "play" and self.world is not None:
            keys = pygame.key.get_pressed()
            self.world.update(dt, keys)
            if self.world.over and self.world.over_timer <= 0.0:
                self._finish_game()

    def _record_score(self):
        """Enregistre le record si la partie en cours le depasse."""
        if self.world is None:
            return False
        score = self.world.score
        if score > self.highscore:
            self.highscore = score
            self.best_wave = self.world.wave
            save_highscore(score, self.world.wave, self.world.kills)
            return True
        return False

    def _finish_game(self):
        self.state = "gameover"
        self.new_record = self._record_score()

    # ------------------------------------------------------------------
    # Rendu
    # ------------------------------------------------------------------
    def draw(self):
        surf = self.surface
        if self.state == "title":
            self.stars.draw(surf, self.time)
            self._draw_title()
        elif self.state == "controls":
            self.stars.draw(surf, self.time)
            self._draw_controls()
        else:
            self.stars.draw(surf, self.time)
            if self.world is not None:
                self.world.draw(surf)
                draw_hud(
                    surf, self.world,
                    max(self.highscore, self.world.score),
                )
                draw_boss_bar(surf, self.world)
                draw_banner(surf, self.world)
                if self.world.flash > 0.0:
                    alpha = int(165 * min(1.0, self.world.flash))
                    flash = pygame.Surface((VIRTUAL_W, VIRTUAL_H))
                    flash.fill((255, 255, 255))
                    flash.set_alpha(alpha)
                    surf.blit(flash, (0, 0))
            if self.state == "paused":
                self._draw_pause()
            elif self.state == "gameover":
                self._draw_gameover()

        if self.show_crt:
            surf.blit(self.crt, (0, 0))

    # -- Titre ----------------------------------------------------------
    def _draw_title(self):
        surf = self.surface
        draw_text(surf, "STAR", 68, 28, "yellow", scale=4, shadow="red_dark")
        draw_text(surf, "FALL", 160, 28, "cyan", scale=4, shadow="blue_dark")
        pygame.draw.line(surf, (96, 232, 232), (68, 61), (252, 61))
        pygame.draw.line(surf, (32, 56, 128), (68, 62), (252, 62))
        draw_text(
            surf, "ENDLESS ARCADE SHOOTER", VIRTUAL_W // 2, 68,
            "grey_light", align="center",
        )

        ship = SPRITES["player"]
        sx = VIRTUAL_W // 2 - ship.get_width() // 2
        sy = 90 + int(math.sin(self.time * 2.0) * 2)
        flame = 3 + int(2.5 * abs(math.sin(self.time * 24.0)))
        cx = VIRTUAL_W // 2
        pygame.draw.polygon(
            surf, (240, 140, 48),
            [(cx - 3, sy + 14), (cx + 3, sy + 14), (cx, sy + 15 + flame)],
        )
        pygame.draw.polygon(
            surf, (252, 232, 120),
            [(cx - 1, sy + 14), (cx + 1, sy + 14), (cx, sy + 13 + flame)],
        )
        surf.blit(ship, (sx, sy))

        for i, (label, _action) in enumerate(self.menu):
            y = 126 + i * 18
            width = text_width(label) + 20
            box = pygame.Rect(VIRTUAL_W // 2 - width // 2, y - 4, width, 14)
            if i == self.menu_index:
                pygame.draw.rect(surf, (26, 24, 58), box)
                pygame.draw.rect(surf, (96, 232, 232), box, 1)
                draw_text(
                    surf, label, VIRTUAL_W // 2, y, "yellow", align="center"
                )
            else:
                draw_text(
                    surf, label, VIRTUAL_W // 2, y, "grey_light", align="center"
                )

        draw_text(
            surf, f"BEST {self.highscore:06d}   WAVE {self.best_wave}",
            VIRTUAL_W // 2, 182, "gold", align="center", shadow="void",
        )
        draw_text(
            surf, "ARROWS MOVE   SPACE FIRE   X BOMB",
            VIRTUAL_W // 2, 202, "grey", align="center",
        )
        draw_text(
            surf, "P PAUSE   M MUTE   F1 CRT",
            VIRTUAL_W // 2, 216, "grey_dark", align="center",
        )

    # -- Controles ------------------------------------------------------
    def _draw_controls(self):
        surf = self.surface
        veil = pygame.Surface((VIRTUAL_W, VIRTUAL_H), pygame.SRCALPHA)
        veil.fill((5, 5, 12, 190))
        surf.blit(veil, (0, 0))
        box = pygame.Rect(24, 32, 272, 176)
        pygame.draw.rect(surf, (14, 14, 36), box)
        pygame.draw.rect(surf, (96, 232, 232), box, 2)
        draw_text(
            surf, "CONTROLS", VIRTUAL_W // 2, 44,
            "cyan", scale=2, align="center", shadow="void",
        )
        lines = (
            ("ARROWS / WASD", "MOVE"),
            ("SPACE", "FIRE"),
            ("X", "SMART BOMB"),
            ("P / ESC", "PAUSE"),
            ("M", "MUTE"),
            ("F1", "CRT FILTER"),
        )
        for i, (keys, action) in enumerate(lines):
            y = 76 + i * 16
            draw_text(surf, keys, 44, y, "yellow")
            draw_text(surf, action, 276, y, "grey_light", align="right")
        draw_text(
            surf, "ENTER  BACK", VIRTUAL_W // 2, 190,
            "white", align="center",
        )

    # -- Pause ----------------------------------------------------------
    def _draw_pause(self):
        surf = self.surface
        veil = pygame.Surface((VIRTUAL_W, VIRTUAL_H), pygame.SRCALPHA)
        veil.fill((5, 5, 12, 165))
        surf.blit(veil, (0, 0))
        draw_text(
            surf, "PAUSED", VIRTUAL_W // 2, 82,
            "cyan", scale=3, align="center", shadow="void",
        )
        draw_text(
            surf, "P / ESC   RESUME", VIRTUAL_W // 2, 130,
            "white", align="center",
        )
        draw_text(
            surf, "Q   QUIT TO TITLE", VIRTUAL_W // 2, 148,
            "grey_light", align="center",
        )

    # -- Game over ------------------------------------------------------
    def _draw_gameover(self):
        surf = self.surface
        world = self.world
        veil = pygame.Surface((VIRTUAL_W, VIRTUAL_H), pygame.SRCALPHA)
        veil.fill((5, 5, 12, 205))
        surf.blit(veil, (0, 0))
        draw_text(
            surf, "GAME OVER", VIRTUAL_W // 2, 48,
            "red", scale=3, align="center", shadow="void",
        )
        draw_text(
            surf, f"SCORE   {world.score:06d}", VIRTUAL_W // 2, 100,
            "white", align="center",
        )
        draw_text(
            surf, f"WAVE {world.wave}     KILLS {world.kills}",
            VIRTUAL_W // 2, 116, "grey_light", align="center",
        )
        if self.new_record:
            if int(self.time * 4) % 2 == 0:
                draw_text(
                    surf, "NEW HIGH SCORE!", VIRTUAL_W // 2, 142,
                    "gold", align="center", shadow="void",
                )
        else:
            draw_text(
                surf, f"BEST {self.highscore:06d}  WAVE {self.best_wave}",
                VIRTUAL_W // 2, 142, "gold", align="center",
            )
        if int(self.time * 2) % 2 == 0:
            draw_text(
                surf, "ENTER  TITLE        R  RETRY",
                VIRTUAL_W // 2, 186, "cyan", align="center",
            )


# ---------------------------------------------------------------------------
# Mode de verification automatique (headless)
# ---------------------------------------------------------------------------

def run_smoke():
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

    game = Game(enable_audio=False)
    game.start_game()
    frames = 0

    for frame in range(900):
        keys = {pygame.K_SPACE: True}
        if (frame // 45) % 2 == 0:
            keys[pygame.K_RIGHT] = True
        else:
            keys[pygame.K_LEFT] = True
        game.world.update(1.0 / 60.0, keys)
        game.draw()
        frames += 1
        if frame == 200:
            game.world.director.plan.clear()
            game.world.director.start_wave(5)
        elif frame == 260:
            game.world.bomb()

    boss = game.world.boss
    boss_killed = False
    if boss is not None and boss.alive:
        boss.damage(9999, game.world)
        boss_killed = True
        for _ in range(120):
            game.world.update(1.0 / 60.0, {})
            game.draw()
            frames += 1

    # etat "game over" : dessine sans ecrire de sauvegarde
    game.highscore = 10 ** 9
    player = game.world.player
    player.lives = 1
    player.alive = True
    player.invuln = 0.0
    player.hit(game.world)
    for _ in range(120):
        game.world.update(1.0 / 60.0, {})
        game.draw()
        frames += 1
    game.state = "gameover"
    game.draw()
    game.state = "paused"
    game.draw()

    assert "player" in SPRITES and "boss" in SPRITES
    print(
        "SMOKE OK"
        f" | frames={frames}"
        f" | score={game.world.score}"
        f" | kills={game.world.kills}"
        f" | wave={game.world.wave}"
        f" | boss_killed={boss_killed}"
        f" | particles={len(game.world.particles)}"
    )
    pygame.quit()


def main():
    if "--smoke" in sys.argv:
        run_smoke()
        return
    Game().run()


if __name__ == "__main__":
    main()
