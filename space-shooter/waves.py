"""STARFALL - directeur de vagues : formations, rythme et boss.

Le directeur est une petite machine a etats : idle -> spawning -> fighting
-> cleared -> (vague suivante), avec un interlude boss toutes les 5 vagues.
"""

import random

from entities import Boss, Enemy
from settings import BOSS_EVERY, VIRTUAL_W


class WaveDirector:
    def __init__(self, world):
        self.world = world
        self.rng = random.Random()
        self.wave = 0
        self.state = "idle"
        self.timer = 1.3
        self.plan = []          # (temps, kind, x, y) trie par temps
        self.plan_time = 0.0
        self.boss = None
        self.boss_level = 0

    # ------------------------------------------------------------------
    # Etats
    # ------------------------------------------------------------------
    def start(self):
        self.wave = 0
        self.state = "idle"
        self.timer = 1.3
        self.plan = []
        self.plan_time = 0.0
        self.boss = None

    def update(self, dt):
        world = self.world

        if self.state == "idle":
            self.timer -= dt
            if self.timer <= 0.0:
                self.next_wave()

        elif self.state == "spawning":
            self.plan_time += dt
            while self.plan and self.plan[0][0] <= self.plan_time:
                _t, kind, x, y = self.plan.pop(0)
                world.enemies.append(Enemy(kind, x, y, self.wave))
            if not self.plan:
                self.state = "fighting"

        elif self.state == "fighting":
            if not world.enemies:
                self.state = "cleared"
                self.timer = 1.6
                bonus = 50 * self.wave
                world.add_score(bonus)
                world.set_banner("WAVE CLEAR", f"+{bonus}", 1.2)
                world.audio.play("wave")

        elif self.state == "cleared":
            self.timer -= dt
            if self.timer <= 0.0:
                self.next_wave()

        elif self.state == "boss_warning":
            self.timer -= dt
            if self.timer <= 0.0:
                self.boss_level = max(1, self.wave // BOSS_EVERY)
                self.boss = Boss(self.boss_level, self.wave)
                world.enemies.append(self.boss)
                world.boss = self.boss
                self.state = "boss"

        elif self.state == "boss":
            if self.boss is not None and not self.boss.alive:
                self.state = "boss_cleared"
                self.timer = 2.4
                bonus = 1000 + self.boss_level * 500
                world.add_score(bonus)
                world.set_banner("SECTOR CLEARED", f"+{bonus}", 2.0)
                world.boss = None

        elif self.state == "boss_cleared":
            self.timer -= dt
            if self.timer <= 0.0:
                self.next_wave()

    def next_wave(self):
        self.wave += 1
        self.start_wave(self.wave)

    def start_wave(self, number):
        """Demarre une vague precise (utilise aussi par le mode --smoke)."""
        self.wave = number
        self.plan = []
        self.plan_time = 0.0
        self.boss = None
        if number % BOSS_EVERY == 0:
            self.state = "boss_warning"
            self.timer = 2.1
            self.world.set_banner("WARNING", "BOSS INCOMING", 2.1)
            self.world.audio.play("alarm")
        else:
            self.build_plan(number)
            self.state = "spawning"
            self.world.set_banner(f"WAVE {number}", "", 1.4)

    # ------------------------------------------------------------------
    # Composition des vagues
    # ------------------------------------------------------------------
    def _pick_kind(self, wave):
        weights = {
            "drone": max(1, 7 - wave // 2),
            "darter": 3,
            "gunner": 2 if wave >= 2 else 0,
            "tank": 1 if wave >= 4 else 0,
        }
        kinds = list(weights)
        values = [weights[kind] for kind in kinds]
        return self.rng.choices(kinds, weights=values, k=1)[0]

    def build_plan(self, wave):
        plan = []
        bursts = min(5, 1 + (wave + 1) // 2)
        start = 0.0
        for _ in range(bursts):
            size = self.rng.randint(3, 5)
            if wave >= 4:
                size += 1
            pattern = self.rng.choice(("line", "vee", "sides", "stagger"))
            base = self.rng.uniform(55.0, VIRTUAL_W - 55.0)
            for i in range(size):
                if pattern == "line":
                    x = 34 + i * (VIRTUAL_W - 68) / max(1, size - 1)
                elif pattern == "vee":
                    x = VIRTUAL_W / 2 + (i - (size - 1) / 2) * 33
                elif pattern == "sides":
                    x = 38 if i % 2 == 0 else VIRTUAL_W - 38
                    x += self.rng.uniform(-8, 8)
                else:
                    x = base + self.rng.uniform(-46, 46)
                x = max(22.0, min(VIRTUAL_W - 22.0, x))
                kind = self._pick_kind(wave)
                delay = start + i * 0.17
                plan.append(
                    (delay, kind, x, -12.0 - self.rng.uniform(0.0, 10.0))
                )
            start += 1.15 + self.rng.uniform(0.0, 0.35)

        plan.sort(key=lambda item: item[0])
        # les premiers ennemis arrivent tout de suite, sans temps mort
        shift = plan[0][0] if plan else 0.0
        self.plan = [
            (t - shift, kind, x, y) for t, kind, x, y in plan
        ]
        self.plan_time = 0.0
