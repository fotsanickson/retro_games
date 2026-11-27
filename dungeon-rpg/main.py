"""DONJON RETRO - un RPG de donjon au tour par tour en pixel-art.

Lancement :  python main.py
"""

import math
import os
import random
import sys

import pygame

from assets import ICONS, SPRITES, TILES, build_assets, draw_text
from combat import attack_damage, potion_power
from dungeon import FLOOR, STAIRS, WALL, Dungeon
from entities import Enemy, Item, Player
from save import delete_save, has_save, load_game, save_game
from settings import (
    BOSS_FLOOR,
    FPS,
    HUD_H,
    LOG_H,
    MAX_LOG_LEN,
    MAX_LOG_LINES,
    SAVE_FILE,
    SCALE,
    TILE,
    VIEW_H,
    VIEW_W,
    VIRTUAL_H,
    VIRTUAL_W,
    PALETTE,
)

SAVE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), SAVE_FILE)

COMBAT_OPTIONS = ("ATTAQUER", "POTION", "ATTENDRE", "FUIR")

MOVE_KEYS = {
    pygame.K_LEFT: (-1, 0), pygame.K_a: (-1, 0), pygame.K_q: (-1, 0),
    pygame.K_RIGHT: (1, 0), pygame.K_d: (1, 0),
    pygame.K_UP: (0, -1), pygame.K_w: (0, -1), pygame.K_z: (0, -1),
    pygame.K_DOWN: (0, 1), pygame.K_s: (0, 1),
}


def clamp(value, low, high):
    return max(low, min(high, value))


class Fade:
    """Fondu au noir qui execute une action une fois l'ecran noir."""

    def __init__(self, callback):
        self.callback = callback
        self.phase = "out"
        self.alpha = 0.0

    def update(self, dt):
        if self.phase == "out":
            self.alpha += dt * 5.0
            if self.alpha >= 1.0:
                self.alpha = 1.0
                self.phase = "in"
                if self.callback is not None:
                    callback, self.callback = self.callback, None
                    callback()
        else:
            self.alpha -= dt * 4.0
            if self.alpha <= 0.0:
                self.alpha = 0.0
                return True
        return False


class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("DONJON RETRO")
        self.window = pygame.display.set_mode((VIRTUAL_W * SCALE, VIRTUAL_H * SCALE))
        self.surface = pygame.Surface((VIRTUAL_W, VIRTUAL_H))
        build_assets()

        self.clock = pygame.time.Clock()
        self.running = True
        self.time = 0.0
        self.transition = None

        # Etat de la partie (initialise a vide pour dessiner le titre).
        self.state = "title"
        self.player = Player()
        self.floor = 1
        self.floor_seed = 1
        self.dungeon = None
        self.map_surface = None
        self.enemies = []
        self.items = []
        self.messages = []
        self.target = None
        self.combat_index = 0
        self.last_pos = None
        self.cam_x = 0
        self.cam_y = 0

        self.title_index = 0
        self.stars = [
            (random.randrange(VIRTUAL_W), random.randrange(0, 130), random.random() * 6.283)
            for _ in range(55)
        ]

    # ------------------------------------------------------------------
    # Boucle principale
    # ------------------------------------------------------------------
    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            for event in pygame.event.get():
                self.handle_event(event)
            self.update(min(dt, 0.05))
            self.draw()
            pygame.transform.scale(self.surface, self.window.get_size(), self.window)
            pygame.display.flip()
        pygame.quit()
        sys.exit(0)

    def update(self, dt):
        self.time += dt
        if self.transition is not None:
            if self.transition.update(dt):
                self.transition = None

    def start_transition(self, callback):
        if self.transition is None:
            self.transition = Fade(callback)

    # ------------------------------------------------------------------
    # Entrees
    # ------------------------------------------------------------------
    def handle_event(self, event):
        if event.type == pygame.QUIT:
            self.running = False
            return
        if event.type != pygame.KEYDOWN:
            return
        if self.transition is not None:
            return
        self.on_key(event.key)

    def on_key(self, key):
        if self.state == "title":
            if key in (pygame.K_UP, pygame.K_w, pygame.K_z):
                self._move_title(-1)
            elif key in (pygame.K_DOWN, pygame.K_s):
                self._move_title(1)
            elif key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER):
                self._activate_title()
            elif key == pygame.K_ESCAPE:
                self.running = False

        elif self.state == "play":
            if key in MOVE_KEYS:
                dx, dy = MOVE_KEYS[key]
                self.try_move(dx, dy)
            elif key == pygame.K_i:
                self.state = "inventory"
            elif key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER):
                self.try_descend()
            elif key == pygame.K_ESCAPE:
                self.return_to_title()

        elif self.state == "combat":
            if key in (pygame.K_LEFT, pygame.K_a, pygame.K_q):
                self.combat_index = (self.combat_index - 1) % len(COMBAT_OPTIONS)
            elif key in (pygame.K_RIGHT, pygame.K_d):
                self.combat_index = (self.combat_index + 1) % len(COMBAT_OPTIONS)
            elif key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER):
                self.combat_action(self.combat_index)
            elif key == pygame.K_ESCAPE:
                self.close_combat()

        elif self.state == "inventory":
            if key in (pygame.K_i, pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_SPACE):
                self.state = "play"

        elif self.state in ("gameover", "victory"):
            if key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER):
                self.return_to_title()
            elif key == pygame.K_ESCAPE:
                self.running = False

    # ------------------------------------------------------------------
    # Menu titre
    # ------------------------------------------------------------------
    def _title_entries(self):
        return [
            ("NOUVELLE PARTIE", "new", True),
            ("CONTINUER", "continue", has_save(SAVE_PATH)),
            ("QUITTER", "quit", True),
        ]

    def _move_title(self, delta):
        entries = self._title_entries()
        index = self.title_index
        for _ in range(len(entries)):
            index = (index + delta) % len(entries)
            if entries[index][2]:
                self.title_index = index
                return

    def _activate_title(self):
        entries = self._title_entries()
        self.title_index = clamp(self.title_index, 0, len(entries) - 1)
        _label, action, enabled = entries[self.title_index]
        if not enabled:
            return
        if action == "new":
            self.new_game()
        elif action == "continue":
            self.continue_game()
        elif action == "quit":
            self.running = False

    def new_game(self):
        def go():
            self.player = Player()
            self.load_floor(1, random.randrange(1 << 30))
        self.start_transition(go)

    def continue_game(self):
        data = load_game(SAVE_PATH)
        if not data:
            return

        def go():
            self.player = Player.from_dict(data.get("player", {}))
            self.load_floor(int(data.get("floor", 1)), int(data.get("seed", 1)))
        self.start_transition(go)

    def return_to_title(self):
        def go():
            self.state = "title"
            self.title_index = 0
        self.start_transition(go)

    # ------------------------------------------------------------------
    # Etages
    # ------------------------------------------------------------------
    def load_floor(self, floor, seed):
        self.floor = floor
        self.floor_seed = seed
        self.dungeon = Dungeon(floor, seed)
        self.enemies = [
            Enemy(kind, x, y, floor) for kind, x, y in self.dungeon.enemy_spawns
        ]
        self.items = [Item(kind, x, y) for kind, x, y in self.dungeon.item_spawns]
        self.player.x, self.player.y = self.dungeon.player_start
        self.player.floor = floor
        self.last_pos = (self.player.x, self.player.y)
        self.build_map_surface()
        self.messages = []
        self.target = None
        self.combat_index = 0
        self.state = "play"
        if floor >= BOSS_FLOOR:
            self.add_msg("ETAGE 7 : LE SEIGNEUR DU DONJON T'ATTEND.")
        else:
            self.add_msg(f"ETAGE {floor} - TROUVE L'ESCALIER.")
        self.save_checkpoint()

    def build_map_surface(self):
        dungeon = self.dungeon
        surf = pygame.Surface((dungeon.w * TILE, dungeon.h * TILE))
        for y in range(dungeon.h):
            for x in range(dungeon.w):
                tile = dungeon.tiles[y][x]
                if tile == STAIRS:
                    image = TILES["stairs"]
                elif tile == WALL:
                    image = TILES["wall"][(x * 7 + y * 13) % 2]
                else:
                    image = TILES["floor"][(x * 5 + y * 11) % 3]
                surf.blit(image, (x * TILE, y * TILE))
        # torches murales au-dessus des zones praticables
        for y in range(dungeon.h - 1):
            for x in range(dungeon.w):
                if dungeon.tiles[y][x] != WALL or dungeon.tiles[y + 1][x] == WALL:
                    continue
                if (x * 13 + y * 7) % 11 == 0:
                    surf.blit(TILES["torch"], (x * TILE, y * TILE))
        self.map_surface = surf

    def save_checkpoint(self):
        save_game(
            {
                "floor": self.floor,
                "seed": self.floor_seed,
                "player": self.player.to_dict(),
            },
            SAVE_PATH,
        )

    def try_descend(self):
        stairs = self.dungeon.stairs
        if stairs and (self.player.x, self.player.y) == stairs:
            floor = self.floor + 1

            def go():
                self.load_floor(floor, random.randrange(1 << 30))
            self.start_transition(go)

    # ------------------------------------------------------------------
    # Journal
    # ------------------------------------------------------------------
    def add_msg(self, text):
        text = text[:MAX_LOG_LEN]
        self.messages.append(text)
        if len(self.messages) > MAX_LOG_LINES:
            del self.messages[0]

    # ------------------------------------------------------------------
    # Exploration
    # ------------------------------------------------------------------
    def enemy_at(self, x, y):
        for enemy in self.enemies:
            if enemy.x == x and enemy.y == y and enemy.hp > 0:
                return enemy
        return None

    def try_move(self, dx, dy):
        nx, ny = self.player.x + dx, self.player.y + dy
        if not self.dungeon.is_walkable(nx, ny):
            return
        enemy = self.enemy_at(nx, ny)
        if enemy:
            self.open_combat(enemy)
            return
        self.last_pos = (self.player.x, self.player.y)
        self.player.x, self.player.y = nx, ny
        self.pickup_at(nx, ny)
        if self.dungeon.stairs == (nx, ny):
            self.add_msg("ESCALIER VERS LE BAS : APPUIE SUR ENTREE.")
        self.enemies_turn()

    def pickup_at(self, x, y):
        for item in list(self.items):
            if item.x == x and item.y == y:
                self.items.remove(item)
                self.apply_item(item)

    def apply_item(self, item):
        player = self.player
        if item.kind == "potion":
            player.potions = min(9, player.potions + 1)
            self.add_msg("TU RAMASSES UNE POTION.")
        elif item.kind == "gold":
            amount = random.randint(4, 8) + self.floor * 2
            player.gold += amount
            self.add_msg(f"TU TROUVES {amount} PIECES D'OR.")
        elif item.kind == "sword":
            player.atk += 1
            self.add_msg("EPEE TROUVEE ! ATTAQUE +1.")
        elif item.kind == "shield":
            player.defense += 1
            self.add_msg("BOUCLIER TROUVE ! DEFENSE +1.")

    # ------------------------------------------------------------------
    # Combat
    # ------------------------------------------------------------------
    def open_combat(self, enemy):
        self.target = enemy
        self.combat_index = 0
        self.state = "combat"
        self.add_msg(f"{enemy.name} TE BARRE LA ROUTE !")

    def close_combat(self):
        self.target = None
        if self.state == "combat":
            self.state = "play"

    def combat_action(self, index):
        if self.target is None:
            self.close_combat()
            return
        option = COMBAT_OPTIONS[index]
        target = self.target
        player = self.player

        if option == "POTION":
            if player.potions <= 0:
                self.add_msg("AUCUNE POTION EN RESERVE !")
                return
            player.potions -= 1
            healed = player.heal(potion_power(player.level))
            self.add_msg(f"POTION ! +{healed} PV.")
            self.close_combat()
            self.enemies_turn()
            return

        if option == "ATTAQUER":
            damage = attack_damage(player.atk, target.defense)
            target.hp -= damage
            self.add_msg(f"TU FRAPPES {target.name} : {damage} DEGATS.")
            if target.hp <= 0:
                self.kill_enemy(target)
                if self.state == "victory":
                    return
            self.close_combat()
            self.enemies_turn()
            return

        if option == "ATTENDRE":
            self.add_msg("TU REPRENDS TON SOUFFLE.")
            self.close_combat()
            self.enemies_turn()
            return

        if option == "FUIR":
            if self.flee():
                self.add_msg("TU RECULES D'UN PAS.")
            else:
                self.add_msg("IMPOSSIBLE DE FUIR !")
            self.close_combat()
            self.enemies_turn()

    def flee(self):
        if not self.last_pos:
            return False
        x, y = self.last_pos
        if (x, y) == (self.player.x, self.player.y):
            return False
        if not self.dungeon.is_walkable(x, y) or self.enemy_at(x, y):
            return False
        self.player.x, self.player.y = x, y
        return True

    def kill_enemy(self, enemy):
        if enemy in self.enemies:
            self.enemies.remove(enemy)
        player = self.player
        player.kills += 1
        player.gold += enemy.gold
        levels = player.gain_xp(enemy.xp)
        self.add_msg(f"{enemy.name} VAINCU ! +{enemy.xp} XP +{enemy.gold} OR")
        if levels:
            self.add_msg(f"NIVEAU {player.level} ! PV AU MAXIMUM.")
        if enemy.kind == "boss":
            self.state = "victory"
            delete_save(SAVE_PATH)
            self.start_transition(lambda: None)

    def enemies_turn(self):
        for enemy in list(self.enemies):
            if self.state != "play":
                return
            if enemy.hp <= 0:
                continue
            dx = self.player.x - enemy.x
            dy = self.player.y - enemy.y
            if abs(dx) + abs(dy) == 1:
                damage = attack_damage(enemy.atk, self.player.defense)
                self.player.hp -= damage
                self.add_msg(f"{enemy.name} T'INFLIGE {damage} DEGATS.")
                if self.player.hp <= 0:
                    self.player_died()
                    return
            elif max(abs(dx), abs(dy)) <= 7:
                self.enemy_step(enemy, dx, dy)

    def enemy_step(self, enemy, dx, dy):
        sx = (dx > 0) - (dx < 0)
        sy = (dy > 0) - (dy < 0)
        order = (
            [(sx, 0), (0, sy)] if abs(dx) >= abs(dy) else [(0, sy), (sx, 0)]
        )
        for ox, oy in order:
            if ox == 0 and oy == 0:
                continue
            nx, ny = enemy.x + ox, enemy.y + oy
            if not self.dungeon.is_walkable(nx, ny):
                continue
            if (nx, ny) == (self.player.x, self.player.y):
                continue
            if self.enemy_at(nx, ny):
                continue
            enemy.x, enemy.y = nx, ny
            return

    def player_died(self):
        self.player.hp = 0
        self.state = "gameover"
        self.add_msg("TU T'ECROULES DANS LES TENEBRES...")
        delete_save(SAVE_PATH)

    # ------------------------------------------------------------------
    # Rendu
    # ------------------------------------------------------------------
    def camera(self):
        dungeon = self.dungeon
        max_x = max(0, dungeon.w * TILE - VIEW_W)
        max_y = max(0, dungeon.h * TILE - VIEW_H)
        cx = self.player.x * TILE + TILE // 2 - VIEW_W // 2
        cy = self.player.y * TILE + TILE // 2 - VIEW_H // 2
        return clamp(cx, 0, max_x), clamp(cy, 0, max_y)

    def draw(self):
        if self.state == "title":
            self.draw_title()
        else:
            if self.dungeon is not None:
                self.draw_world()
                self.draw_hud()
                self.draw_log()
            if self.state == "combat":
                self.draw_combat_panel()
            elif self.state == "inventory":
                self.draw_inventory()
            elif self.state == "gameover":
                self.draw_end_panel(
                    "GAME OVER",
                    "red_light",
                    [
                        f"ETAGE ATTEINT : {self.floor}",
                        f"NIVEAU {self.player.level}",
                        f"ENNEMIS VAINCUS : {self.player.kills}",
                    ],
                    "ESPACE POUR REVENIR AU TITRE",
                )
            elif self.state == "victory":
                self.draw_end_panel(
                    "VICTOIRE !",
                    "gold",
                    [
                        "LE SEIGNEUR DU DONJON EST TOMBE.",
                        f"NIVEAU FINAL {self.player.level}",
                        f"OR AMASSE : {self.player.gold}",
                    ],
                    "ESPACE POUR REVENIR AU TITRE",
                )

        if self.transition is not None:
            alpha = int(255 * clamp(self.transition.alpha, 0.0, 1.0))
            if alpha > 0:
                veil = pygame.Surface((VIRTUAL_W, VIRTUAL_H))
                veil.fill((0, 0, 0))
                veil.set_alpha(alpha)
                self.surface.blit(veil, (0, 0))

    def draw_world(self):
        cam_x, cam_y = self.camera()
        self.cam_x, self.cam_y = cam_x, cam_y
        surf = self.surface
        surf.fill(PALETTE["void"])
        surf.blit(
            self.map_surface,
            (0, HUD_H),
            pygame.Rect(cam_x, cam_y, VIEW_W, VIEW_H),
        )

        surf.set_clip(pygame.Rect(0, HUD_H, VIEW_W, VIEW_H))

        for item in self.items:
            sx = item.x * TILE - cam_x
            sy = item.y * TILE - cam_y + HUD_H
            if -20 < sx < VIEW_W + 20 and HUD_H - 20 < sy < HUD_H + VIEW_H + 20:
                bob = -1 if math.sin(self.time * 3 + item.x * 0.9) > 0.4 else 0
                surf.blit(SPRITES[item.sprite], (sx - 1, sy - 1 + bob))

        for enemy in sorted(self.enemies, key=lambda e: (e.y, e.x)):
            if enemy.hp <= 0:
                continue
            sx = enemy.x * TILE - cam_x
            sy = enemy.y * TILE - cam_y + HUD_H
            if -20 < sx < VIEW_W + 20 and HUD_H - 20 < sy < HUD_H + VIEW_H + 20:
                surf.blit(SPRITES[enemy.sprite], (sx - 1, sy - 1))
                if enemy.hp < enemy.max_hp:
                    ratio = max(0.0, enemy.hp / enemy.max_hp)
                    pygame.draw.rect(surf, PALETTE["void"], (sx + 1, sy - 3, 14, 4))
                    pygame.draw.rect(
                        surf, PALETTE["red"], (sx + 2, sy - 2, int(12 * ratio), 2)
                    )

        px = self.player.x * TILE - cam_x
        py = self.player.y * TILE - cam_y + HUD_H
        surf.blit(SPRITES["hero"], (px - 1, py - 1))

        if self.target is not None:
            tx = self.target.x * TILE - cam_x
            ty = self.target.y * TILE - cam_y + HUD_H
            pygame.draw.rect(
                surf, PALETTE["yellow"], (tx, ty, TILE, TILE), 1
            )

        if self.dungeon.stairs == (self.player.x, self.player.y):
            draw_text(
                surf, "ENTREE", px + TILE // 2, py - 10,
                "yellow", align="center", shadow="void",
            )

        surf.set_clip(None)

    def draw_hud(self):
        surf = self.surface
        player = self.player
        pygame.draw.rect(surf, PALETTE["night"], (0, 0, VIRTUAL_W, HUD_H))
        pygame.draw.line(
            surf, PALETTE["gold_dark"], (0, HUD_H - 1), (VIRTUAL_W, HUD_H - 1)
        )

        # Barre de vie
        x, y, w, h = 4, 4, 48, 8
        pygame.draw.rect(surf, PALETTE["shadow"], (x - 1, y - 1, w + 2, h + 2))
        pygame.draw.rect(surf, PALETTE["red_dark"], (x, y, w, h))
        ratio = max(0.0, player.hp / player.max_hp)
        if ratio > 0:
            pygame.draw.rect(surf, PALETTE["red"], (x, y, max(1, int(w * ratio)), h))
            pygame.draw.rect(surf, PALETTE["red_light"], (x, y, max(1, int(w * ratio)), 2))
        draw_text(surf, f"{player.hp}/{player.max_hp}", 56, 5, "white")

        draw_text(surf, f"NIV {player.level}", 96, 5, "yellow")
        draw_text(surf, f"ET {self.floor}", 138, 5, "stone_light")

        surf.blit(ICONS["coin"], (186, 4))
        draw_text(surf, str(player.gold), 196, 5, "gold")
        surf.blit(ICONS["potion"], (240, 4))
        draw_text(surf, str(player.potions), 250, 5, "white")

    def draw_log(self):
        surf = self.surface
        top = VIRTUAL_H - LOG_H
        pygame.draw.rect(surf, PALETTE["night"], (0, top, VIRTUAL_W, LOG_H))
        pygame.draw.line(surf, PALETTE["gold_dark"], (0, top), (VIRTUAL_W, top))
        messages = self.messages[-MAX_LOG_LINES:]
        for i, message in enumerate(messages):
            if i == len(messages) - 1:
                color = "yellow"
            elif i == len(messages) - 2:
                color = "stone_light"
            else:
                color = "stone"
            draw_text(surf, message, 6, top + 4 + i * 9, color)

    def draw_combat_panel(self):
        surf = self.surface
        top = 164
        pygame.draw.rect(surf, PALETTE["night"], (0, top, VIRTUAL_W, VIRTUAL_H - top))
        pygame.draw.line(surf, PALETTE["gold_dark"], (0, top), (VIRTUAL_W, top))
        pygame.draw.rect(
            surf, PALETTE["gold_dark"], (0, top, VIRTUAL_W, VIRTUAL_H - top), 1
        )
        enemy = self.target
        if enemy is None:
            return

        draw_text(surf, enemy.name, 8, top + 5, "red_light")
        hp_text = f"{max(0, enemy.hp)}/{enemy.max_hp}"
        draw_text(surf, hp_text, 8 + len(enemy.name) * 6 + 8, top + 5, "white")
        ratio = max(0.0, enemy.hp / enemy.max_hp)
        pygame.draw.rect(surf, PALETTE["shadow"], (8, top + 16, 142, 5))
        pygame.draw.rect(surf, PALETTE["red"], (9, top + 17, int(140 * ratio), 3))

        if self.messages:
            draw_text(surf, self.messages[-1], 8, top + 26, "stone_light")

        for i, option in enumerate(COMBAT_OPTIONS):
            cx = 4 + 39 + i * 78
            width = len(option) * 6
            if i == self.combat_index:
                box = pygame.Rect(cx - 38, top + 42, 76, 15)
                pygame.draw.rect(surf, PALETTE["red_dark"], box)
                pygame.draw.rect(surf, PALETTE["gold"], box, 1)
                color = "yellow"
            else:
                color = "stone_light"
            draw_text(surf, option, cx, top + 46, color, align="center")

        draw_text(
            surf, "FLECHES + ENTREE", VIRTUAL_W // 2, top + 63,
            "stone", align="center",
        )
        portrait = pygame.transform.scale(SPRITES[enemy.sprite], (36, 36))
        surf.blit(portrait, (277, 166))
        pygame.draw.rect(
            surf, PALETTE["purple_dark"], (276, 165, 38, 38), 1
        )

    def draw_inventory(self):
        surf = self.surface
        veil = pygame.Surface((VIRTUAL_W, VIRTUAL_H), pygame.SRCALPHA)
        veil.fill((8, 6, 14, 190))
        surf.blit(veil, (0, 0))

        box = pygame.Rect(30, 30, 260, 180)
        pygame.draw.rect(surf, PALETTE["night"], box)
        pygame.draw.rect(surf, PALETTE["gold_dark"], box, 2)
        draw_text(surf, "INVENTAIRE", 160, 40, "gold", scale=2, align="center")
        pygame.draw.line(surf, PALETTE["stone_dark"], (44, 60), (276, 60))

        player = self.player
        lines = [
            f"NIVEAU {player.level}      XP {player.xp}/{player.xp_needed}",
            f"PV {player.hp}/{player.max_hp}",
            f"ATTAQUE {player.atk}     DEFENSE {player.defense}",
            f"OR {player.gold}          POTIONS {player.potions}",
            f"ENNEMIS VAINCUS {player.kills}",
            f"ETAGE {self.floor} / {BOSS_FLOOR}",
        ]
        for i, line in enumerate(lines):
            draw_text(surf, line, 48, 74 + i * 15, "stone_light")
        draw_text(surf, "I OU ESC POUR FERMER", 160, 190, "stone", align="center")

    def draw_end_panel(self, title, color, lines, hint):
        surf = self.surface
        veil = pygame.Surface((VIRTUAL_W, VIRTUAL_H), pygame.SRCALPHA)
        veil.fill((8, 6, 14, 205))
        surf.blit(veil, (0, 0))
        draw_text(surf, title, 160, 62, color, scale=4, shadow="void", align="center")
        for i, line in enumerate(lines):
            draw_text(surf, line, 160, 120 + i * 14, "stone_light", align="center")
        if int(self.time * 2) % 2 == 0:
            draw_text(surf, hint, 160, 210, "yellow", align="center")

    def draw_title(self):
        surf = self.surface
        surf.fill(PALETTE["night"])

        for sx, sy, phase in self.stars:
            glow = math.sin(self.time * 2.2 + phase)
            color = "white" if glow > 0.55 else ("stone" if glow > -0.2 else "shadow")
            surf.fill(PALETTE[color], (sx, sy, 1, 1))

        # Salle du donjon en bas de l'ecran
        for i, x in enumerate(range(0, VIRTUAL_W, TILE)):
            surf.blit(TILES["wall"][i % 2], (x, 208))
            surf.blit(TILES["wall"][(i + 1) % 2], (x, 224))
        surf.fill(PALETTE["shadow"], (0, 206, VIRTUAL_W, 2))

        self.draw_brazier(40, 222)
        self.draw_brazier(280, 222)

        draw_text(surf, "DONJON", 160, 28, "gold", scale=4, shadow="red_dark", align="center")
        draw_text(surf, "RETRO", 160, 66, "yellow", scale=4, shadow="red_dark", align="center")
        draw_text(surf, "UN RPG AU TOUR PAR TOUR", 160, 102, "stone_light", align="center")

        entries = self._title_entries()
        self.title_index = clamp(self.title_index, 0, len(entries) - 1)
        for i, (label, _action, enabled) in enumerate(entries):
            y = 130 + i * 19
            if not enabled:
                color = "stone_dark"
            elif i == self.title_index:
                width = len(label) * 6
                box = pygame.Rect(160 - width // 2 - 10, y - 4, width + 20, 15)
                pygame.draw.rect(surf, PALETTE["red_dark"], box)
                pygame.draw.rect(surf, PALETTE["gold"], box, 1)
                color = "yellow"
            else:
                color = "stone_light"
            draw_text(surf, label, 160, y, color, align="center")

        draw_text(
            surf, "FLECHES + ENTREE", 160, 214, "stone_light",
            align="center", shadow="void",
        )

    def draw_brazier(self, x, y):
        surf = self.surface
        pygame.draw.rect(surf, PALETTE["stone_dark"], (x - 2, y - 8, 5, 8))
        pygame.draw.rect(surf, PALETTE["stone"], (x - 5, y - 11, 11, 3))
        pygame.draw.rect(surf, PALETTE["stone_light"], (x - 5, y - 11, 11, 1))
        height = 8 + int(2 * math.sin(self.time * 11 + x))
        pygame.draw.rect(
            surf, PALETTE["orange"], (x - 3, y - 11 - height, 7, height)
        )
        pygame.draw.rect(
            surf, PALETTE["yellow"], (x - 2, y - 10 - height, 5, height - 1)
        )
        pygame.draw.rect(
            surf, PALETTE["white"],
            (x - 1, y - 8 - height, 2, max(0, height - 5)),
        )


def main():
    Game().run()


if __name__ == "__main__":
    main()
