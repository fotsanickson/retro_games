"""STARFALL - simulation du monde : entites, collisions, score et effets."""

import math
import random

from entities import Bullet, Particle, Player, PowerUp
from settings import (
    MAX_PARTICLES,
    PLAYER_HITBOX,
    PLAYER_MAX_BOMBS,
)
from waves import WaveDirector

_POWERUP_COLORS = {
    "weapon": "cyan",
    "shield": "blue_light",
    "bomb": "orange",
    "life": "pink",
}


class World:
    """Une partie complete : vaisseau, ennemis, tirs et directeur de vagues."""

    def __init__(self, audio, highscore=0):
        self.audio = audio
        self.highscore = highscore
        self.player = Player()
        self.director = WaveDirector(self)
        self.reset()

    def reset(self):
        self.player.reset()
        self.enemies = []
        self.bullets = []
        self.powerups = []
        self.particles = []
        self.boss = None
        self.director = WaveDirector(self)
        self.director.start()

        self.score = 0
        self.kills = 0
        self.wave = 1
        self.time = 0.0
        self.shake = 0.0
        self.flash = 0.0
        self.combo = 0
        self.combo_timer = 0.0
        self.banner_title = ""
        self.banner_sub = ""
        self.banner_timer = 0.0
        self.over = False
        self.over_timer = 0.0

    # ------------------------------------------------------------------
    # Boucle
    # ------------------------------------------------------------------
    def update(self, dt, keys):
        self.time += dt
        self.shake = max(0.0, self.shake - 30.0 * dt)
        self.flash = max(0.0, self.flash - 2.6 * dt)
        if self.banner_timer > 0.0:
            self.banner_timer -= dt
        if self.combo_timer > 0.0:
            self.combo_timer -= dt
            if self.combo_timer <= 0.0:
                self.combo = 0

        if self.over:
            self.over_timer -= dt
            self._update_particles(dt)
            return

        self.player.update(dt, keys, self)
        self.director.update(dt)
        self.wave = max(1, self.director.wave)

        for enemy in self.enemies:
            if enemy.alive:
                enemy.update(dt, self)
        for bullet in self.bullets:
            if bullet.alive:
                bullet.update(dt)
        for powerup in self.powerups:
            if powerup.alive:
                powerup.update(dt, self.player)

        self._update_particles(dt)
        self._collisions()
        self._cleanup()

    def _update_particles(self, dt):
        for particle in self.particles:
            particle.update(dt)
        if len(self.particles) > MAX_PARTICLES:
            del self.particles[:len(self.particles) - MAX_PARTICLES]

    def _cleanup(self):
        self.enemies = [e for e in self.enemies if e.alive]
        self.bullets = [b for b in self.bullets if b.alive]
        self.powerups = [p for p in self.powerups if p.alive]
        self.particles = [p for p in self.particles if p.life > 0.0]

    # ------------------------------------------------------------------
    # Collisions
    # ------------------------------------------------------------------
    def _collisions(self):
        player = self.player

        for bullet in self.bullets:
            if not bullet.alive:
                continue
            if bullet.friendly:
                for enemy in self.enemies:
                    if not enemy.alive:
                        continue
                    radius = bullet.radius + enemy.radius
                    dx = bullet.x - enemy.x
                    dy = bullet.y - enemy.y
                    if dx * dx + dy * dy <= radius * radius:
                        bullet.alive = False
                        enemy.damage(bullet.damage, self)
                        break
            elif player.alive and player.invuln <= 0.0:
                radius = bullet.radius + PLAYER_HITBOX
                dx = bullet.x - player.x
                dy = bullet.y - player.y
                if dx * dx + dy * dy <= radius * radius:
                    bullet.alive = False
                    player.hit(self)
                    if self.over:
                        return

        if not player.alive:
            return

        for powerup in self.powerups:
            if not powerup.alive:
                continue
            if (abs(powerup.x - player.x) <= 9.0
                    and abs(powerup.y - player.y) <= 10.0):
                powerup.alive = False
                self._apply_powerup(powerup.kind)

        if player.invuln > 0.0:
            return
        for enemy in self.enemies:
            if not enemy.alive:
                continue
            radius = enemy.radius + 4.5
            dx = enemy.x - player.x
            dy = enemy.y - player.y
            if dx * dx + dy * dy <= radius * radius:
                if enemy.kind != "boss":
                    enemy.damage(9999, self)
                player.hit(self)
                break

    # ------------------------------------------------------------------
    # Score, bonus et effets
    # ------------------------------------------------------------------
    def add_score(self, amount):
        self.score += int(amount)

    def add_bullet(self, bullet):
        if len(self.bullets) < 700:
            self.bullets.append(bullet)

    def add_particle(self, particle):
        if len(self.particles) < MAX_PARTICLES:
            self.particles.append(particle)

    def explode(self, x, y, color, count, speed, life, size=2):
        for _ in range(count):
            angle = random.uniform(0.0, math.tau)
            velocity = speed * random.uniform(0.25, 1.0)
            self.add_particle(Particle(
                x, y,
                math.cos(angle) * velocity,
                math.sin(angle) * velocity,
                life * random.uniform(0.45, 1.0),
                color,
                size=size,
                drag=1.6,
            ))

    def spawn_powerup(self, kind, x, y):
        self.powerups.append(PowerUp(kind, x, y))

    def on_enemy_killed(self, enemy):
        self.kills += 1
        self.combo += 1
        self.combo_timer = 2.5
        multiplier = 1 + min(4, self.combo // 5)
        self.add_score(enemy.score * multiplier)

        if enemy.kind == "boss":
            self.spawn_powerup("weapon", enemy.x - 18.0, enemy.y)
            self.spawn_powerup("bomb", enemy.x + 18.0, enemy.y)
            self.combo = 0
            return

        if random.random() < enemy.drop_chance:
            kind = self._roll_powerup(enemy.kind)
            self.spawn_powerup(kind, enemy.x, enemy.y)

    def _roll_powerup(self, enemy_kind):
        weights = (5, 2, 2, 2 if enemy_kind == "tank" else 1)
        return random.choices(
            ["weapon", "bomb", "shield", "life"], weights=weights, k=1
        )[0]

    def _apply_powerup(self, kind):
        player = self.player
        self.add_score(100)
        if kind == "weapon":
            player.add_weapon(self)
        elif kind == "shield":
            player.shield = 10.0
            self.audio.play("power")
            self.set_banner("SHIELD", "10 SEC", 1.1)
        elif kind == "bomb":
            player.bombs = min(PLAYER_MAX_BOMBS, player.bombs + 1)
            self.audio.play("pickup")
            self.set_banner("BOMB", f"X{player.bombs}", 1.0)
        elif kind == "life":
            player.lives += 1
            self.audio.play("power")
            self.set_banner("EXTRA LIFE", "", 1.2)

    def bomb(self):
        player = self.player
        if self.over or not player.alive or player.bombs <= 0:
            return False
        player.bombs -= 1
        self.audio.play("bomb")
        self.flash = 0.45
        self.shake = 10.0
        for _ in range(36):
            angle = random.uniform(0.0, math.tau)
            velocity = random.uniform(110.0, 235.0)
            self.add_particle(Particle(
                player.x, player.y,
                math.cos(angle) * velocity,
                math.sin(angle) * velocity,
                0.55,
                random.choice(("cyan", "white", "blue_light")),
                size=2,
                drag=2.2,
            ))
        self.bullets = [b for b in self.bullets if b.friendly]
        for enemy in list(self.enemies):
            if enemy.alive:
                enemy.damage(14 if enemy.kind == "boss" else 8, self)
        return True

    def clear_enemy_bullets(self, radius=999.0):
        player = self.player
        self.bullets = [
            b for b in self.bullets
            if b.friendly or ((b.x - player.x) ** 2
                              + (b.y - player.y) ** 2) > radius * radius
        ]

    def trigger_game_over(self):
        if self.over:
            return
        self.over = True
        self.over_timer = 1.5
        self.audio.play("gameover")
        self.shake = 8.0

    def set_banner(self, title, subtitle="", duration=1.4):
        self.banner_title = title
        self.banner_sub = subtitle
        self.banner_timer = max(0.2, duration)

    # ------------------------------------------------------------------
    # Rendu
    # ------------------------------------------------------------------
    def draw(self, surf):
        ox = oy = 0
        if self.shake > 0.2:
            ox = int(random.uniform(-self.shake, self.shake) * 0.6)
            oy = int(random.uniform(-self.shake, self.shake) * 0.45)

        for particle in self.particles:
            particle.draw(surf, ox, oy)

        for powerup in self.powerups:
            if powerup.alive:
                powerup.draw(surf, ox, oy)

        for enemy in sorted(self.enemies, key=lambda e: -e.radius):
            if enemy.alive:
                enemy.draw(surf, ox, oy)

        for bullet in self.bullets:
            if bullet.alive:
                bullet.draw(surf, ox, oy)

        self.player.draw(surf, ox, oy, self.time)
