"""STARFALL - sauvegarde du meilleur score (JSON, ecriture atomique)."""

import json
import os

from settings import HIGHSCORE_FILE

DEFAULT_SCORE = {"score": 0, "wave": 1, "kills": 0}

SAVE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), HIGHSCORE_FILE)


def load_highscore(path=SAVE_PATH):
    """Charge le record ; renvoie des valeurs par defaut si absent/corrompu."""
    try:
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
        if not isinstance(data, dict):
            return dict(DEFAULT_SCORE)
        return {
            "score": int(data.get("score", 0)),
            "wave": int(data.get("wave", 1)),
            "kills": int(data.get("kills", 0)),
        }
    except (OSError, ValueError, TypeError):
        return dict(DEFAULT_SCORE)


def save_highscore(score, wave, kills, path=SAVE_PATH):
    """Ecrit le record de facon atomique."""
    data = {"score": int(score), "wave": int(wave), "kills": int(kills)}
    tmp = path + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as handle:
            json.dump(data, handle, ensure_ascii=False, indent=2)
        os.replace(tmp, path)
        return True
    except OSError:
        return False
