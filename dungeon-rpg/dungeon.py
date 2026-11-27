"""Generation procedurale du donjon : salles, couloirs, ennemis et objets."""

import random
from collections import deque

from settings import MAP_H, MAP_W

WALL, FLOOR, STAIRS = 0, 1, 2


class Room:
    def __init__(self, x, y, w, h):
        self.x = x
        self.y = y
        self.w = w
        self.h = h

    @property
    def center(self):
        return (self.x + self.w // 2, self.y + self.h // 2)

    def intersects(self, other, margin=1):
        return (
            self.x - margin < other.x + other.w
            and self.x + self.w + margin > other.x
            and self.y - margin < other.y + other.h
            and self.y + self.h + margin > other.y
        )


# Composition des vagues d'ennemis selon l'etage.
_ENEMY_POOLS = {
    1: ["slime", "slime", "bat"],
    2: ["slime", "bat", "bat"],
    3: ["slime", "bat", "goblin", "goblin"],
    4: ["bat", "goblin", "goblin", "skeleton"],
    5: ["goblin", "skeleton", "skeleton", "golem"],
    6: ["skeleton", "golem", "golem", "golem"],
    7: ["goblin", "skeleton", "golem"],
}


class Dungeon:
    def __init__(self, floor, seed):
        self.floor = floor
        self.seed = seed
        self.rng = random.Random(seed)
        self.w = MAP_W
        self.h = MAP_H
        self.tiles = [[WALL] * self.w for _ in range(self.h)]
        self.rooms = []
        self.enemy_spawns = []   # (kind, x, y)
        self.item_spawns = []    # (kind, x, y)
        self.player_start = (1, 1)
        self.stairs = None       # (x, y) ou None a l'etage du boss
        self.boss_pos = None
        self._generate()

    # ------------------------------------------------------------------
    # Generation
    # ------------------------------------------------------------------
    def _generate(self):
        self._dig_rooms()
        if len(self.rooms) < 2:
            # Secours improbable : on force deux salles.
            self._carve_room(Room(2, 2, 6, 5))
            self._carve_room(Room(12, 10, 6, 5))
            self.rooms = [Room(2, 2, 6, 5), Room(12, 10, 6, 5)]

        start_room = self.rooms[0]
        self.player_start = start_room.center

        # La salle la plus eloignee accueille l'escalier (ou le boss).
        distances = self._distances(*self.player_start)
        farthest = max(
            self.rooms[1:] or self.rooms,
            key=lambda r: distances.get(r.center, 0),
        )
        if self.floor < 7:
            self.stairs = farthest.center
            self.tiles[self.stairs[1]][self.stairs[0]] = STAIRS
        else:
            self.boss_pos = farthest.center

        self._spawn_enemies()
        self._spawn_items()

    def _dig_rooms(self):
        target = self.rng.randint(6, 8)
        attempts = 0
        while len(self.rooms) < target and attempts < 400:
            attempts += 1
            w = self.rng.randint(5, 9)
            h = self.rng.randint(4, 7)
            x = self.rng.randint(1, self.w - w - 2)
            y = self.rng.randint(1, self.h - h - 2)
            room = Room(x, y, w, h)
            if any(room.intersects(r, 1) for r in self.rooms):
                continue
            if self.rooms:
                px, py = self.rooms[-1].center
                self._carve_corridor(px, py, room.center[0], room.center[1])
            self._carve_room(room)
            self.rooms.append(room)

    def _carve_room(self, room):
        for y in range(room.y, room.y + room.h):
            for x in range(room.x, room.x + room.w):
                if 0 <= x < self.w and 0 <= y < self.h:
                    self.tiles[y][x] = FLOOR

    def _carve_corridor(self, x1, y1, x2, y2):
        if self.rng.random() < 0.5:
            self._h_tunnel(x1, x2, y1)
            self._v_tunnel(y1, y2, x2)
        else:
            self._v_tunnel(y1, y2, x1)
            self._h_tunnel(x1, x2, y2)

    def _h_tunnel(self, x1, x2, y):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            if 0 <= x < self.w and 0 <= y < self.h:
                self.tiles[y][x] = FLOOR

    def _v_tunnel(self, y1, y2, x):
        for y in range(min(y1, y2), max(y1, y2) + 1):
            if 0 <= y < self.h and 0 <= x < self.w:
                self.tiles[y][x] = FLOOR

    # ------------------------------------------------------------------
    # Occupation
    # ------------------------------------------------------------------
    def _distances(self, sx, sy):
        dist = {(sx, sy): 0}
        queue = deque([(sx, sy)])
        while queue:
            x, y = queue.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if not self.is_walkable(nx, ny) or (nx, ny) in dist:
                    continue
                dist[(nx, ny)] = dist[(x, y)] + 1
                queue.append((nx, ny))
        return dist

    def _free_tiles(self, room, reserved):
        tiles = []
        for y in range(room.y, room.y + room.h):
            for x in range(room.x, room.x + room.w):
                if (
                    0 <= x < self.w
                    and 0 <= y < self.h
                    and self.tiles[y][x] == FLOOR
                    and (x, y) not in reserved
                ):
                    tiles.append((x, y))
        return tiles

    def _spawn_enemies(self):
        floor = self.floor
        pool = _ENEMY_POOLS.get(min(floor, 7), _ENEMY_POOLS[7])
        reserved = {self.player_start}
        if self.stairs:
            reserved.add(self.stairs)
        if self.boss_pos:
            reserved.add(self.boss_pos)
            self.enemy_spawns.append(("boss", self.boss_pos[0], self.boss_pos[1]))

        rooms = self.rooms[1:] if len(self.rooms) > 1 else self.rooms
        for room in rooms:
            count = 1
            if floor >= 3 and self.rng.random() < 0.55:
                count += 1
            if floor >= 5 and self.rng.random() < 0.45:
                count += 1
            free = self._free_tiles(room, reserved)
            if not free:
                continue
            self.rng.shuffle(free)
            for pos in free[:count]:
                kind = self.rng.choice(pool)
                self.enemy_spawns.append((kind, pos[0], pos[1]))
                reserved.add(pos)

    def _spawn_items(self):
        reserved = {self.player_start}
        if self.stairs:
            reserved.add(self.stairs)
        if self.boss_pos:
            reserved.add(self.boss_pos)
        for _e in self.enemy_spawns:
            reserved.add((_e[1], _e[2]))

        rooms = self.rooms[1:] if len(self.rooms) > 1 else self.rooms
        count = 3 + self.floor // 2
        for _ in range(count):
            room = self.rng.choice(rooms)
            free = self._free_tiles(room, reserved)
            if not free:
                continue
            x, y = self.rng.choice(free)
            kind = "potion" if self.rng.random() < 0.6 else "gold"
            self.item_spawns.append((kind, x, y))
            reserved.add((x, y))

        # Equipement garanti a certains etages.
        equipment = {2: "sword", 3: "shield", 4: "sword", 5: "shield", 6: "sword"}
        if self.floor in equipment and rooms:
            room = self.rng.choice(rooms)
            free = self._free_tiles(room, reserved)
            if free:
                x, y = self.rng.choice(free)
                self.item_spawns.append((equipment[self.floor], x, y))
                reserved.add((x, y))

    # ------------------------------------------------------------------
    def is_walkable(self, x, y):
        return 0 <= x < self.w and 0 <= y < self.h and self.tiles[y][x] != WALL

    @property
    def room_count(self):
        return len(self.rooms)
