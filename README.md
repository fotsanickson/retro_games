# Retro Games

Two self-contained retro 2D games written in Python with
[pygame-ce](https://pyga.me/). All sprites, fonts, sound effects and music are
generated in code: there are no external asset files.

## STARFALL — endless arcade space shooter

A vertical shoot'em up with parallax starfields, four enemy types, power-ups,
chain scoring and a boss every five waves. English UI, chiptune audio.

- Run (Windows): double-click `space-shooter/run.bat`
- Or: `cd space-shooter` then `.venv\Scripts\python.exe main.py`
- Controls: arrows/WASD move, Space fire, X bomb, P/Esc pause, M mute, F1 CRT
- Details: [space-shooter/README.md](space-shooter/README.md)

## DONJON RETRO — turn-based dungeon RPG

A French-language roguelike dungeon crawl: procedural floors, turn-based
combat, equipment, potions, XP levels, a save system and a final boss on
floor 7. 320x240 pixel art in a 16-bit palette.

- Install once: `python -m pip install -r dungeon-rpg/requirements.txt`
- Run: `cd dungeon-rpg` then `python main.py`
- Controls: arrows/WASD/ZQSD move, Enter interact/descend, I inventory,
  Esc back to title
- Combat: left/right to choose an action, Enter to confirm

## Requirements

- Python 3.10+
- `pygame-ce` 2.5.8+ (also works where classic `pygame` is installed)

Each game runs independently from its own folder and stores its save data
next to its source files.
