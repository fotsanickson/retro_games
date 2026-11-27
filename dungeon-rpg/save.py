"""Sauvegarde / chargement de la partie (JSON)."""

import json
import os

from settings import SAVE_FILE


def save_game(data, path=SAVE_FILE):
    """Ecrit la sauvegarde de facon atomique."""
    tmp = path + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as handle:
            json.dump(data, handle, ensure_ascii=False, indent=2)
        os.replace(tmp, path)
        return True
    except OSError:
        return False


def load_game(path=SAVE_FILE):
    try:
        with open(path, "r", encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, ValueError):
        return None


def has_save(path=SAVE_FILE):
    return os.path.exists(path)


def delete_save(path=SAVE_FILE):
    try:
        os.remove(path)
    except OSError:
        pass
