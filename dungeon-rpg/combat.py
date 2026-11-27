"""Regles de combat au tour par tour."""

import random


def attack_damage(attack, defense):
    """Degats d'une attaque : attaque - defense, avec une petite variance."""
    base = attack - defense
    roll = random.randint(-1, 2)
    return max(1, base + roll)


def potion_power(level):
    """Soin rendu par une potion."""
    return 12 + level * 2
