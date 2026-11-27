"""STARFALL - entites : vaisseau, ennemis, boss, tirs, bonus, particules."""

import math
import random

import pygame

from assets import BULLETS, POWERUPS, SPRITES, C
from settings import (
    PLAYER_BULLET_SPEED,
    PLAYER_FIRE_COOLDOWN,
    PLAYER_HITBOX,
    PLAYER_INVULN,
    PLAYER_RESPAWN_DELAY,
    PLAYER_SPEED,
    PLAYER_START_BOMBS,
    PLAYER_START_LIVES,
    PLAY_BOTTOM,
    PLAY_LEFT,
    PLAY_RIGHT,
    PLAY_TOP,
    VIRTUAL_H,
    VIRTUAL_W,
)


def _held(keys, *codes):
    """Teste si une des touches est enfoncee (compatible dict et get_pressed)."""
    for code in codes:
        try:
            if keys[code]:
                return True
        except (KeyError, IndexError):
            continue
    return False


# ---------------------------------------------------------------------------
# Particules
# ---------------------------------------------------------------------------

class Particle:
    __slots__ = ("x", "y", "vx", "vy", "life", "max_life", "color", "size",
                 "gravity", "drag")

    def __init__(self, x, y, vx, vy, life, color, size=2, gravity=0.0,
                 drag=1.4):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.life = life
        self.max_life = life
        self.color = color
        self.size = size
        self.gravity = gravity
        self.drag = drag

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy += self.gravity * dt
        damp = max(0.0, 1.0 - self.drag * dt)
        self.vx *= damp
        self.vy *= damp
        self.life -= dt

    def draw(self, surf, ox, oy):
        if self.life <= 0:
            return
        ratio = max(0.0, self.life / self.max_life)
        size = max(1, int(round(self.size * ratio)))
        color = C(self.color) if isinstance(self.color, str) else self.color
        x = int(self.x) + ox
        y = int(self.y) + oy
        surf.fill(color, (x - size // 2, y - size // 2, size, size))


# ---------------------------------------------------------------------------
# Tirs
# ---------------------------------------------------------------------------

class Bullet:
    def __init__(self, x, y, vx, vy, friendly, damage=1, sprite="player",
                 radius=3.0):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.friendly = friendly
        self.damage = damage
        self.sprite = sprite
        self.radius = radius
        self.alive = True

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        if (self.y < -12 or self.y > VIRTUAL_H + 12
                or self.x < -12 or self.x > VIRTUAL_W + 12):
            self.alive = False

    def draw(self, surf, ox, oy):
        image = BULLETS[self.sprite]
        surf.blit(
            image,
            (int(self.x) - image.get_width() // 2 + ox,
             int(self.y) - image.get_height() // 2 + oy),
        )


# ---------------------------------------------------------------------------
# Bonus
# ---------------------------------------------------------------------------

class PowerUp:
    def __init__(self, kind, x, y):
        self.kind = kind
        self.x = x
        self.y = y
        self.vy = 54.0
        self.phase = random.uniform(0.0, 6.28)
        self.time = 0.0
        self.alive = True
        self.radius = 7.0

    def update(self, dt, player=None):
        self.time += dt
        self.y += self.vy * dt
        self.x += math.sin(self.time * 3.2 + self.phase) * 14.0 * dt
        # leger aimant : un bonus proche est attire vers le vaisseau
        if player is not None and player.alive:
            dx = player.x - self.x
            dy = player.y - self.y
            distance = math.hypot(dx, dy)
            if 0.1 < distance < 58.0:
                self.x += dx / distance * 52.0 * dt
                self.y += dy / distance * 34.0 * dt
        if self.y > VIRTUAL_H + 14:
            self.alive = False

    def draw(self, surf, ox, oy):
        image = POWERUPS[self.kind]
        bob = int(math.sin(self.time * 5.0 + self.phase) * 1.5)
        surf.blit(
            image,
            (int(self.x) - image.get_width() // 2 + ox,
             int(self.y) - image.get_height() // 2 + bob + oy),
        )


# ---------------------------------------------------------------------------
# Vaisseau du joueur
# ---------------------------------------------------------------------------

class Player:
    def __init__(self):
        self.reset()

    def reset(self):
        self.x = VIRTUAL_W / 2.0
        self.y = PLAY_BOTTOM - 6
        self.lives = PLAYER_START_LIVES
        self.weapon = 1
        self.bombs = PLAYER_START_BOMBS
        self.fire_timer = 0.0
        self.invuln = PLAYER_INVULN
        self.shield = 0.0
        self.alive = True
        self.respawn_timer = 0.0
        self.trail_timer = 0.0
        self.thrust = 0.0

    # -- Mise a jour -----------------------------------------------------
    def update(self, dt, keys, world):
        self.invuln = max(0.0, self.invuln - dt)
        self.shield = max(0.0, self.shield - dt)
        self.fire_timer = max(0.0, self.fire_timer - dt)

        if not self.alive:
            self.respawn_timer -= dt
            if self.respawn_timer <= 0.0:
                self.respawn(world)
            return

        dx = (_held(keys, pygame.K_RIGHT, pygame.K_d)
              - _held(keys, pygame.K_LEFT, pygame.K_a, pygame.K_q))
        dy = (_held(keys, pygame.K_DOWN, pygame.K_s)
              - _held(keys, pygame.K_UP, pygame.K_w, pygame.K_z))
        if dx and dy:
            dx *= 0.7071
            dy *= 0.7071
        self.x += dx * PLAYER_SPEED * dt
        self.y += dy * PLAYER_SPEED * dt
        self.x = max(PLAY_LEFT, min(PLAY_RIGHT, self.x))
        self.y = max(PLAY_TOP, min(PLAY_BOTTOM, self.y))
        self.thrust = max(0.0, self.thrust - dt)

        if _held(keys, pygame.K_SPACE, pygame.K_LCTRL, pygame.K_RCTRL):
            if self.fire_timer <= 0.0:
                self.fire(world)

        # sillage du reacteur
        self.trail_timer -= dt
        if self.trail_timer <= 0.0 and self.alive:
            self.trail_timer = 0.035
            for _ in range(2):
                world.add_particle(Particle(
                    self.x + random.uniform(-2.5, 2.5),
                    self.y + 8,
                    random.uniform(-8, 8),
                    random.uniform(45, 95),
                    random.uniform(0.18, 0.35),
                    random.choice(("cyan", "blue_light", "orange")),
                    size=random.choice((1, 2)),
                ))

    # -- Tir -------------------------------------------------------------
    def fire(self, world):
        self.fire_timer = max(
            0.09, PLAYER_FIRE_COOLDOWN - (self.weapon - 1) * 0.018
        )
        y = self.y - 10
        speed = PLAYER_BULLET_SPEED
        shots = []
        if self.weapon <= 1:
            shots.append((0, 0))
        elif self.weapon == 2:
            shots.extend([(-4, 0), (4, 0)])
        else:
            shots.extend([(0, 0), (-5, -70), (5, 70)])
        for dx, vx in shots:
            world.add_bullet(Bullet(
                self.x + dx, y, vx, -speed, True,
                damage=1, sprite="player", radius=3.0,
            ))
        world.audio.play("shoot")

    # -- Degats ----------------------------------------------------------
    def hit(self, world):
        if not self.alive or self.invuln > 0.0:
            return False
        if self.shield > 0.0:
            self.shield = 0.0
            self.invuln = 1.0
            world.explode(self.x, self.y, "blue_light", 20, 110, 0.55, size=2)
            world.audio.play("hit")
            world.shake = max(world.shake, 4.0)
            return True

        self.lives -= 1
        self.weapon = max(1, self.weapon - 1)
        self.alive = False
        self.respawn_timer = PLAYER_RESPAWN_DELAY
        world.explode(self.x, self.y, "cyan", 26, 150, 0.8, size=3)
        world.explode(self.x, self.y, "white", 14, 90, 0.5, size=2)
        world.audio.play("player_hit")
        world.shake = 11.0
        world.flash = 0.35
        world.clear_enemy_bullets(radius=52.0)
        if self.lives <= 0:
            world.trigger_game_over()
        return True

    def respawn(self, world):
        self.alive = True
        self.x = VIRTUAL_W / 2.0
        self.y = PLAY_BOTTOM - 6
        self.invuln = PLAYER_INVULN
        self.fire_timer = 0.1
        if self.bombs < 1:
            self.bombs = 1
        world.clear_enemy_bullets(radius=70.0)

    def add_weapon(self, world):
        if self.weapon < 3:
            self.weapon += 1
            world.audio.play("power")
            world.set_banner("WEAPON UP", f"LEVEL {self.weapon}", 1.1)
        else:
            world.add_score(500)
            world.audio.play("pickup")
            world.set_banner("MAX POWER", "+500", 0.9)

    # -- Rendu -----------------------------------------------------------
    def draw(self, surf, ox, oy, time):
        if not self.alive:
            return
        if self.invuln > 0.0 and int(time * 16) % 2 == 0:
            return
        image = SPRITES["player"]
        cx = int(self.x) + ox
        cy = int(self.y) + oy

        # flamme du reacteur
        flame = 3 + int(2.5 * abs(math.sin(time * 27.0)))
        pygame.draw.polygon(surf, C("orange"), [
            (cx - 3, cy + 7), (cx + 3, cy + 7), (cx, cy + 8 + flame),
        ])
        pygame.draw.polygon(surf, C("yellow"), [
            (cx - 1, cy + 7), (cx + 1, cy + 7), (cx, cy + 6 + flame),
        ])

        surf.blit(image, (cx - image.get_width() // 2,
                          cy - image.get_height() // 2))

        if self.shield > 0.0:
            radius = 11 + int(math.sin(time * 9.0) * 1.5)
            pygame.draw.circle(surf, C("blue_light"), (cx, cy), radius, 1)
            pygame.draw.circle(surf, C("cyan"), (cx, cy), radius - 2, 1)


# ---------------------------------------------------------------------------
# Ennemis
# ---------------------------------------------------------------------------

ENEMY_DATA = {
    "drone":  {"hp": 1, "speed": 52.0,  "score": 100, "radius": 5.5, "drop": 0.18},
    "darter": {"hp": 1, "speed": 118.0, "score": 150, "radius": 5.0, "drop": 0.16},
    "gunner": {"hp": 3, "speed": 44.0,  "score": 240, "radius": 6.0, "drop": 0.35},
    "tank":   {"hp": 8, "speed": 24.0,  "score": 480, "radius": 8.5, "drop": 0.60},
}

ENEMY_COLORS = {
    "drone": "green",
    "darter": "orange",
    "gunner": "purple_light",
    "tank": "grey_light",
}

_HP_BONUS = {"drone": 4, "darter": 6, "gunner": 3, "tank": 2}


class Enemy:
    def __init__(self, kind, x, y, wave):
        data = ENEMY_DATA[kind]
        self.kind = kind
        self.x = float(x)
        self.y = float(y)
        self.base_x = float(x)
        self.sprite = kind
        self.radius = data["radius"]
        self.max_hp = data["hp"] + wave // _HP_BONUS[kind]
        self.hp = self.max_hp
        self.speed = data["speed"] * (1.0 + min(0.65, wave * 0.035))
        self.score = data["score"] + wave * 5
        self.drop_chance = data["drop"]
        self.alive = True
        self.time = random.uniform(0.0, 6.28)
        self.flash = 0.0
        self.target_y = random.uniform(64.0, 126.0)
        self.move_dir = 1.0 if x < VIRTUAL_W / 2 else -1.0
        self.shoot_timer = self.target_y * 0.0 + random.uniform(0.7, 1.4)
        self.wobble = random.uniform(1.6, 2.6)

    # -- Mise a jour -----------------------------------------------------
    def update(self, dt, world):
        if not self.alive:
            return
        self.time += dt
        self.flash = max(0.0, self.flash - dt)

        if self.kind == "drone":
            self.y += self.speed * dt
            self.x = self.base_x + math.sin(self.time * self.wobble) * 17.0
        elif self.kind == "darter":
            self.y += self.speed * dt
            self.x += self.move_dir * 62.0 * dt
            if self.x < 12:
                self.x = 12
                self.move_dir = 1.0
            elif self.x > VIRTUAL_W - 12:
                self.x = VIRTUAL_W - 12
                self.move_dir = -1.0
        elif self.kind == "gunner":
            if self.y < self.target_y:
                self.y += self.speed * dt
            else:
                self.x = self.base_x + math.sin(self.time * 1.5) * 26.0
                self.shoot_timer -= dt
                if self.shoot_timer <= 0.0:
                    self.shoot_timer = max(0.9, 1.9 - world.wave * 0.03)
                    self._shoot_aimed(world, 112.0)
        elif self.kind == "tank":
            if self.y < self.target_y * 0.85:
                self.y += self.speed * dt
            else:
                self.x += self.move_dir * 24.0 * dt
                if self.x < 24:
                    self.x = 24
                    self.move_dir = 1.0
                elif self.x > VIRTUAL_W - 24:
                    self.x = VIRTUAL_W - 24
                    self.move_dir = -1.0
                self.shoot_timer -= dt
                if self.shoot_timer <= 0.0:
                    self.shoot_timer = max(1.2, 2.6 - world.wave * 0.04)
                    for angle in (-0.32, 0.0, 0.32):
                        self._shoot_angle(world, math.pi / 2 + angle, 92.0)

        self.x = max(8.0, min(VIRTUAL_W - 8.0, self.x))
        if self.y > VIRTUAL_H + 20:
            self.alive = False

    def _shoot_aimed(self, world, speed):
        player = world.player
        if player.alive:
            dx = player.x - self.x
            dy = player.y - self.y
        else:
            dx, dy = 0.0, 1.0
        angle = math.atan2(dy, dx)
        self._shoot_angle(world, angle, speed)

    def _shoot_angle(self, world, angle, speed):
        vx = math.cos(angle) * speed
        vy = math.sin(angle) * speed
        world.add_bullet(Bullet(
            self.x, self.y + 5, vx, vy, False,
            damage=1, sprite="enemy", radius=3.0,
        ))
        world.audio.play("enemy_shoot")

    # -- Degats ----------------------------------------------------------
    def damage(self, amount, world):
        if not self.alive:
            return
        self.hp -= amount
        self.flash = 0.08
        if self.hp <= 0:
            self.die(world)
        else:
            world.explode(
                self.x, self.y, "white", 3, 45, 0.22, size=1,
            )

    def die(self, world):
        self.alive = False
        world.explode(
            self.x, self.y, ENEMY_COLORS[self.kind], 14, 120, 0.6, size=2,
        )
        world.explode(self.x, self.y, "yellow", 5, 70, 0.35, size=1)
        world.audio.play("explode")
        world.on_enemy_killed(self)

    # -- Rendu -----------------------------------------------------------
    def draw(self, surf, ox, oy):
        image = SPRITES[self.sprite]
        surf.blit(
            image,
            (int(self.x) - image.get_width() // 2 + ox,
             int(self.y) - image.get_height() // 2 + oy),
        )
        if self.hp < self.max_hp and self.max_hp > 2:
            ratio = max(0.0, self.hp / self.max_hp)
            width = image.get_width()
            pygame.draw.rect(
                surf, C("void"),
                (int(self.x) - width // 2 + ox, int(self.y) - 12 + oy, width, 3),
            )
            pygame.draw.rect(
                surf, C("red"),
                (int(self.x) - width // 2 + ox, int(self.y) - 11 + oy,
                 int(width * ratio), 1),
            )


# ---------------------------------------------------------------------------
# Boss
# ---------------------------------------------------------------------------

class Boss:
    """Croiseur de fin de vague : arrive, oscille, alterne trois attaques."""

    def __init__(self, level, wave):
        self.kind = "boss"
        self.sprite = "boss"
        self.level = level
        self.wave = wave
        self.x = VIRTUAL_W / 2.0
        self.y = -34.0
        self.target_y = 48.0
        self.max_hp = 80 + (level - 1) * 35
        self.hp = self.max_hp
        self.radius = 21.0
        self.score = 3000 + (level - 1) * 700
        self.alive = True
        self.time = 0.0
        self.state = "enter"
        self.attack_timer = 1.5
        self.attack_index = 0
        self.phase2 = False
        self.flash = 0.0
        self.charge = False
        self.drop_chance = 1.0

    def update(self, dt, world):
        if not self.alive:
            return
        self.time += dt
        self.flash = max(0.0, self.flash - dt)

        if self.state == "enter":
            self.y += 52.0 * dt
            if self.y >= self.target_y:
                self.y = self.target_y
                self.state = "fight"
                self.attack_timer = 1.4
            return

        self.x = VIRTUAL_W / 2.0 + math.sin(self.time * 0.65) * 72.0
        self.y = self.target_y + math.sin(self.time * 1.9) * 4.0
        self.attack_timer -= dt
        self.charge = self.attack_timer < 0.45

        if not self.phase2 and self.hp < self.max_hp * 0.5:
            self.phase2 = True
            world.set_banner("CORE CRITICAL", "IT IS ENRAGED", 1.4)
            world.audio.play("alarm")
            world.shake = max(world.shake, 7.0)
            world.explode(self.x, self.y, "red", 22, 130, 0.8, size=2)

        if self.attack_timer <= 0.0:
            self._attack(world)
            self.attack_timer = (1.45 if self.phase2 else 2.05)
            self.attack_index = (self.attack_index + 1) % 3

    def _attack(self, world):
        if self.attack_index == 0:
            # eventail descendant
            count = 13 if self.phase2 else 9
            spread = math.radians(72.0)
            for i in range(count):
                angle = math.pi / 2 - spread / 2 + spread * i / (count - 1)
                speed = 96.0 + (12.0 if self.phase2 else 0.0)
                world.add_bullet(Bullet(
                    self.x, self.y + 12,
                    math.cos(angle) * speed, math.sin(angle) * speed,
                    False, 1, "boss", 3.5,
                ))
            world.audio.play("enemy_shoot")
        elif self.attack_index == 1:
            # salve visee
            player = world.player
            if player.alive:
                base = math.atan2(player.y - self.y, player.x - self.x)
            else:
                base = math.pi / 2
            offsets = (-0.34, -0.17, 0.0, 0.17, 0.34) if self.phase2 \
                else (-0.2, 0.0, 0.2)
            for offset in offsets:
                angle = base + offset
                world.add_bullet(Bullet(
                    self.x, self.y + 10,
                    math.cos(angle) * 132.0, math.sin(angle) * 132.0,
                    False, 1, "boss", 3.5,
                ))
            world.audio.play("enemy_shoot")
        else:
            # canons lateraux : nappe croisee
            for side in (-1.0, 1.0):
                for i in range(3 if self.phase2 else 2):
                    vx = side * (58.0 + i * 26.0)
                    vy = 78.0 + i * 20.0
                    world.add_bullet(Bullet(
                        self.x + side * 17.0, self.y + 16.0,
                        vx, vy, False, 1, "boss", 3.5,
                    ))
            world.audio.play("enemy_shoot")

    def damage(self, amount, world):
        if not self.alive:
            return
        self.hp -= amount
        self.flash = 0.06
        if self.hp <= 0:
            self.die(world)
        else:
            world.explode(
                self.x + random.uniform(-12, 12),
                self.y + random.uniform(-8, 8),
                "red_light", 2, 40, 0.2, size=1,
            )

    def die(self, world):
        self.alive = False
        for _ in range(7):
            world.explode(
                self.x + random.uniform(-20, 20),
                self.y + random.uniform(-14, 14),
                random.choice(("red", "orange", "yellow", "white")),
                16, 160, 0.9, size=3,
            )
        world.audio.play("big_explode")
        world.shake = 15.0
        world.flash = 0.55
        world.on_enemy_killed(self)

    def draw(self, surf, ox, oy):
        cx = int(self.x) + ox
        cy = int(self.y) + oy
        if self.charge and int(self.time * 20) % 2 == 0:
            pygame.draw.circle(surf, C("red_dark"), (cx, cy), 24, 3)
            pygame.draw.circle(surf, C("red"), (cx, cy), 21, 1)
        image = SPRITES["boss"]
        surf.blit(image, (cx - image.get_width() // 2,
                          cy - image.get_height() // 2))
