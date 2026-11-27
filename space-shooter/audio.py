"""STARFALL - audio chiptune genere en code.

Les effets et la musique sont synthetises en 16 bits mono, puis joues via
pygame.mixer. Aucun fichier son n'est necessaire. Si aucune carte son n'est
disponible, le jeu continue silencieusement.
"""

import array
import math
import random

import pygame

SAMPLE_RATE = 22050
MUSIC_VOLUME = 0.30


# ---------------------------------------------------------------------------
# Synthese bas niveau
# ---------------------------------------------------------------------------

def _tone(start_freq, end_freq, duration, volume=0.4, kind="square",
          duty=0.5, decay=1.6):
    """Genere une note avec glissando de frequence et enveloppe decroissante."""
    count = max(1, int(SAMPLE_RATE * duration))
    samples = [0.0] * count
    phase = 0.0
    for i in range(count):
        t = i / count
        freq = start_freq + (end_freq - start_freq) * t
        phase += freq / SAMPLE_RATE
        p = phase % 1.0
        if kind == "square":
            raw = 1.0 if p < duty else -1.0
        elif kind == "triangle":
            raw = 4.0 * abs(p - 0.5) - 1.0
        elif kind == "saw":
            raw = 2.0 * p - 1.0
        else:
            raw = math.sin(p * math.tau)
        samples[i] = raw * volume * (1.0 - t) ** decay
    return samples


def _noise(duration, volume=0.5, decay=2.2, rumble=0.0):
    """Bruit blanc filtre + grondement optionnel (explosions)."""
    count = max(1, int(SAMPLE_RATE * duration))
    rng = random.Random(7331)
    samples = [0.0] * count
    low = 0.0
    for i in range(count):
        t = i / count
        white = rng.uniform(-1.0, 1.0)
        low += (white - low) * 0.22
        value = white * 0.65 + low * 0.9
        if rumble:
            value += math.sin(t * duration * 90.0 * math.tau) * rumble
        samples[i] = value * volume * (1.0 - t) ** decay
    return samples


def _mix(*tracks):
    """Superpose plusieurs pistes de longueurs differentes."""
    length = max(len(track) for track in tracks)
    out = [0.0] * length
    for track in tracks:
        for i, value in enumerate(track):
            out[i] += value
    return out


def _join(*tracks):
    """Met bout a bout plusieurs pistes."""
    out = []
    for track in tracks:
        out.extend(track)
    return out


def _to_sound(samples):
    """Convertit des flottants [-1, 1] au format reel du mixer (mono/stereo)."""
    channels = 1
    info = pygame.mixer.get_init()
    if info:
        channels = max(1, info[2])
    payload = array.array("h")
    append = payload.append
    for sample in samples:
        value = int(max(-1.0, min(1.0, sample)) * 30000)
        for _ in range(channels):
            append(value)
    return pygame.mixer.Sound(buffer=payload.tobytes())


def _add_into(buffer, start, track):
    """Additionne une piste dans un buffer a la position donnee."""
    end = min(len(buffer), start + len(track))
    for i in range(start, end):
        buffer[i] += track[i - start]


# ---------------------------------------------------------------------------
# Musique : boucle de 4 mesures a 140 BPM (la mineur)
# ---------------------------------------------------------------------------

def _build_music():
    bpm = 140
    step = 60.0 / bpm / 4.0          # duree d'un seizieme
    bars = 4
    steps = bars * 16
    total = int(steps * step * SAMPLE_RATE)
    buffer = [0.0] * total

    roots = [110.0, 87.31, 130.81, 98.0]          # A2 F2 C3 G2
    chords = [
        [220.0, 261.63, 329.63, 440.0],
        [174.61, 220.0, 261.63, 349.23],
        [261.63, 329.63, 392.0, 523.25],
        [196.0, 246.94, 293.66, 392.0],
    ]

    for bar in range(bars):
        root = roots[bar]
        for s in range(16):
            index = bar * 16 + s
            start = int(index * step * SAMPLE_RATE)
            # basse : une note tenue tous les deux seiziemes
            if s % 2 == 0:
                _add_into(
                    buffer, start,
                    _tone(root, root, step * 1.8, 0.11, "square", 0.5, 0.7),
                )
            # arpege : motif montant
            note = chords[bar][(s * 3) % 4]
            _add_into(
                buffer, start,
                _tone(note, note, step * 0.85, 0.045, "triangle", 0.5, 1.4),
            )
            # charley sur les temps faibles
            if s % 4 == 2:
                _add_into(
                    buffer, start,
                    _noise(0.035, 0.035, 3.0),
                )
    return buffer


# ---------------------------------------------------------------------------
# Gestionnaire audio
# ---------------------------------------------------------------------------

class Audio:
    def __init__(self, enabled=True):
        self.enabled = False
        self.muted = False
        self.sounds = {}
        self.base_volumes = {}
        self.music = None
        if not enabled:
            return
        try:
            if pygame.mixer.get_init() is None:
                pygame.mixer.init(SAMPLE_RATE, -16, 1, 512)
            self._build()
            self.enabled = True
        except (pygame.error, OSError, ValueError):
            self.enabled = False

    def _register(self, name, samples, volume):
        sound = _to_sound(samples)
        sound.set_volume(volume)
        self.sounds[name] = sound
        self.base_volumes[name] = volume

    def _build(self):
        self._register(
            "shoot",
            _tone(820, 540, 0.07, 0.22, "square", 0.25, 2.2), 0.45,
        )
        self._register(
            "enemy_shoot",
            _tone(320, 220, 0.09, 0.2, "saw", 0.5, 2.0), 0.32,
        )
        self._register(
            "hit",
            _mix(_noise(0.05, 0.3, 3.0), _tone(900, 600, 0.04, 0.1)),
            0.35,
        )
        self._register(
            "explode",
            _mix(
                _noise(0.34, 0.55, 2.0, 0.35),
                _tone(150, 40, 0.3, 0.22, "square", 0.5, 1.4),
            ),
            0.55,
        )
        self._register(
            "big_explode",
            _mix(
                _noise(0.8, 0.65, 1.7, 0.5),
                _tone(110, 26, 0.7, 0.28, "saw", 0.5, 1.2),
            ),
            0.7,
        )
        self._register(
            "pickup",
            _join(
                _tone(680, 680, 0.05, 0.2, "square", 0.5, 0.8),
                _tone(1020, 1020, 0.09, 0.2, "square", 0.5, 1.2),
            ),
            0.45,
        )
        self._register(
            "power",
            _join(
                _tone(520, 520, 0.05, 0.2, "square"),
                _tone(660, 660, 0.05, 0.2, "square"),
                _tone(880, 880, 0.1, 0.2, "square"),
            ),
            0.5,
        )
        self._register(
            "bomb",
            _mix(
                _tone(300, 38, 0.6, 0.3, "saw", 0.5, 1.1),
                _noise(0.6, 0.4, 1.4, 0.3),
            ),
            0.6,
        )
        self._register(
            "player_hit",
            _mix(_noise(0.4, 0.45, 1.8, 0.5), _tone(260, 60, 0.35, 0.22, "saw")),
            0.6,
        )
        self._register(
            "alarm",
            _join(
                _tone(440, 440, 0.14, 0.2, "square", 0.5, 0.4),
                _tone(330, 330, 0.14, 0.2, "square", 0.5, 0.4),
                _tone(440, 440, 0.14, 0.2, "square", 0.5, 0.4),
                _tone(330, 330, 0.14, 0.2, "square", 0.5, 0.4),
            ),
            0.45,
        )
        self._register(
            "wave",
            _join(
                _tone(523, 523, 0.07, 0.17),
                _tone(659, 659, 0.07, 0.17),
                _tone(784, 784, 0.12, 0.17),
            ),
            0.4,
        )
        self._register(
            "gameover",
            _join(
                _tone(440, 440, 0.16, 0.22, "square", 0.5, 0.5),
                _tone(349, 349, 0.16, 0.22, "square", 0.5, 0.5),
                _tone(294, 294, 0.16, 0.22, "square", 0.5, 0.5),
                _tone(220, 220, 0.4, 0.22, "square", 0.5, 0.8),
            ),
            0.5,
        )
        self.music = _to_sound(_build_music())
        self.music.set_volume(MUSIC_VOLUME)
        self.music.play(loops=-1)

    # -- API -------------------------------------------------------------
    def play(self, name):
        if not self.enabled or self.muted:
            return
        sound = self.sounds.get(name)
        if sound is not None:
            sound.play()

    def toggle_mute(self):
        self.muted = not self.muted
        if not self.enabled:
            return
        for name, sound in self.sounds.items():
            sound.set_volume(0.0 if self.muted else self.base_volumes[name])
        if self.music is not None:
            self.music.set_volume(0.0 if self.muted else MUSIC_VOLUME)

    def stop(self):
        if not self.enabled:
            return
        try:
            pygame.mixer.stop()
        except pygame.error:
            pass
