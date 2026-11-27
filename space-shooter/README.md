# STARFALL

A retro 2D space shooter for the desktop, written in Python with pygame.
Everything you see and hear is generated in code: pixel-art sprites, the
5x7 font, chiptune sound effects and the looping soundtrack. No external
asset files, no network access.

## Quick start

Double-click **`run.bat`** (Windows), or:

```bat
cd space-shooter
.venv\Scripts\python.exe main.py
```

If the virtual environment is missing:

```bat
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe main.py
```

Requires Python 3.10+ and `pygame-ce` (a maintained drop-in fork of pygame).

## Controls

| Key | Action |
| --- | --- |
| Arrows / WASD | Move |
| Space | Fire |
| X | Smart bomb (clears bullets, damages everything) |
| P / Esc | Pause |
| M | Mute / unmute |
| F1 | Toggle CRT scanline filter |
| Enter | Menus / back |
| R | Retry (game over) |
| Q | Quit to title (while paused) |

## How it plays

- Endless waves: clear a formation, the next wave arrives faster and heavier.
- Every **5th wave** is a **Dreadnought boss** with three attack patterns,
  a telegraphed charge and an enraged second phase below 50% HP.
- Four enemy types: weaving Drones, diving Darters, aimed-shot Gunners and
  armored Tanks.
- Kills drop **W** (weapon level 1-3), **S** (shield), **B** (bomb) and
  **L** (extra life). Chain fast kills for a score multiplier up to x5.
- Three lives, tiny hitbox, brief invulnerability after respawn. Your weapon
  drops one level when you die.
- The best score and wave are saved to `highscore.json`.

## Project layout

```
space-shooter/
  main.py       game loop, menus, starfield, CRT filter, smoke test
  settings.py   resolution, palette, tuning constants
  assets.py     procedural sprites and pixel font
  audio.py      chiptune synthesis (square/noise/triangle) and music loop
  entities.py   player, enemies, boss, bullets, power-ups, particles
  waves.py      wave director, formations, boss scheduling
  world.py      simulation, collisions, scoring, effects
  hud.py        score, lives, weapon pips, boss bar, banners
  save.py       atomic JSON high-score storage
  run.bat       Windows launcher (creates the venv on first run)
```

## Automated check

```bat
.venv\Scripts\python.exe main.py --smoke
```

Runs 1100+ headless frames with a dummy video/audio driver, exercises waves,
the boss fight, bombs, player death and every screen, then prints a summary.
This is a crash test, not a gameplay test.

## Notes

- The window is resizable; the 320x240 image is scaled to fit with the 4:3
  aspect ratio preserved and black bars if needed.
- If no audio device is available, the game starts silently instead of
  failing.
- Rendering runs at 60 FPS on the CPU; no GPU features are required.
