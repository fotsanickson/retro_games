"""Entites du jeu : heros, ennemis et objets ramassables."""

# Statistiques de base des ennemis.
ENEMY_TYPES = {
    "slime":    {"name": "SLIME",             "hp": 7,  "atk": 3,  "def": 0, "xp": 5,   "gold": 2},
    "bat":      {"name": "CHAUVE-SOURIS",     "hp": 6,  "atk": 4,  "def": 1, "xp": 7,   "gold": 3},
    "goblin":   {"name": "GOBELIN",           "hp": 11, "atk": 5,  "def": 1, "xp": 10,  "gold": 6},
    "skeleton": {"name": "SQUELETTE",         "hp": 15, "atk": 7,  "def": 2, "xp": 15,  "gold": 9},
    "golem":    {"name": "GOLEM",             "hp": 24, "atk": 9,  "def": 4, "xp": 24,  "gold": 15},
    "boss":     {"name": "SEIGNEUR DU DONJON", "hp": 70, "atk": 12, "def": 5, "xp": 100, "gold": 120},
}


class Enemy:
    def __init__(self, kind, x, y, floor):
        base = ENEMY_TYPES[kind]
        self.kind = kind
        self.name = base["name"]
        self.sprite = kind
        self.x = x
        self.y = y

        if kind == "boss":
            scale = 0  # le boss ne depend pas de l'etage
        else:
            scale = max(0, floor - 1)

        self.max_hp = base["hp"] + scale * 3
        self.hp = self.max_hp
        self.atk = base["atk"] + scale
        self.defense = base["def"] + scale // 2
        self.xp = base["xp"] + scale * 2
        self.gold = base["gold"] + scale * 2

    @property
    def alive(self):
        return self.hp > 0


class Player:
    def __init__(self):
        self.x = 0
        self.y = 0
        self.level = 1
        self.max_hp = 26
        self.hp = 26
        self.atk = 6
        self.defense = 2
        self.xp = 0
        self.gold = 0
        self.potions = 1
        self.kills = 0
        self.floor = 1

    @property
    def xp_needed(self):
        return 12 + (self.level - 1) * 10

    def gain_xp(self, amount):
        """Ajoute de l'XP et renvoie le nombre de niveaux gagnes."""
        self.xp += amount
        gained = 0
        while self.xp >= self.xp_needed:
            self.xp -= self.xp_needed
            self.level += 1
            gained += 1
            self.max_hp += 6
            self.hp = self.max_hp          # soin complet au passage de niveau
            self.atk += 1
            if self.level % 2 == 0:
                self.defense += 1
        return gained

    def heal(self, amount):
        before = self.hp
        self.hp = min(self.max_hp, self.hp + amount)
        return self.hp - before

    # -- Sauvegarde -----------------------------------------------------
    def to_dict(self):
        return {
            "level": self.level,
            "max_hp": self.max_hp,
            "hp": self.hp,
            "atk": self.atk,
            "def": self.defense,
            "xp": self.xp,
            "gold": self.gold,
            "potions": self.potions,
            "kills": self.kills,
            "floor": self.floor,
        }

    @classmethod
    def from_dict(cls, data):
        p = cls()
        for key in ("level", "max_hp", "hp", "atk", "xp", "gold", "potions", "kills", "floor"):
            if key in data:
                setattr(p, key, data[key])
        p.defense = data.get("def", p.defense)
        return p


class Item:
    def __init__(self, kind, x, y):
        self.kind = kind   # potion, gold, sword, shield
        self.x = x
        self.y = y
        self.sprite = kind
