#!/usr/bin/env python3
"""Generates the game's sound effects as small WAV files.

    python3 Tools/audio/make_sounds.py

Writes Build A Bear/Resources/Sounds/sfx-<cue>.wav for every cue in SoundCue
(Services/SoundPlayer.swift). Everything is synthesized here from sine tones and noise,
so there is no third-party audio and nothing to license (docs/SPEC.md §4.8).
Only the Python standard library is used.
"""

import math
import os
import random
import struct
import wave

RATE = 44100
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "Build A Bear", "Resources", "Sounds")


def silence(seconds):
    return [0.0] * int(RATE * seconds)


def tone(freq_start, freq_end, seconds, volume=0.5, decay=6.0, harmonics=((1, 1.0),), vibrato=0.0):
    """A tone gliding from one pitch to another with an exponential fade.

    `harmonics` is a list of (multiple, level); `vibrato` wobbles the pitch (0-0.1).
    """
    count = int(RATE * seconds)
    out, phase = [], 0.0
    for i in range(count):
        t = i / count
        freq = freq_start + (freq_end - freq_start) * t
        freq *= 1 + vibrato * math.sin(2 * math.pi * 28 * i / RATE)
        phase += 2 * math.pi * freq / RATE
        sample = sum(level * math.sin(phase * multiple) for multiple, level in harmonics)
        out.append(volume * sample * math.exp(-decay * t))
    return fade(out)


def noise(seconds, volume=0.3, smooth=0.2, decay=0.0, rng=None):
    """Low-pass filtered noise; `smooth` nearer 0 is softer and more muffled."""
    rng = rng or random.Random(7)
    count = int(RATE * seconds)
    out, last = [], 0.0
    for i in range(count):
        last += smooth * (rng.uniform(-1, 1) - last)
        out.append(volume * last * math.exp(-decay * i / count))
    return fade(out)


def fade(samples, seconds=0.004):
    """Short fades at both ends so sounds never click."""
    edge = min(int(RATE * seconds), len(samples) // 2)
    for i in range(edge):
        gain = i / edge
        samples[i] *= gain
        samples[-1 - i] *= gain
    return samples


def mix(*layers):
    """Overlays (offset_seconds, samples) layers."""
    length = max(int(offset * RATE) + len(samples) for offset, samples in layers)
    out = [0.0] * length
    for offset, samples in layers:
        start = int(offset * RATE)
        for i, value in enumerate(samples):
            out[start + i] += value
    return out


def chain(*parts):
    out = []
    for part in parts:
        out += part
    return out


def normalize(samples, peak=0.8):
    loudest = max(abs(s) for s in samples) or 1.0
    return [s * peak / loudest for s in samples]


BELL = ((1, 1.0), (2, 0.35), (3, 0.12))
SOFT = ((1, 1.0), (2, 0.15))

# Note frequencies.
C5, D5, E5, G5, A5, C6, E6, G6, C7, E7 = 523.25, 587.33, 659.25, 783.99, 880.0, 1046.5, 1318.5, 1568.0, 2093.0, 2637.0


def make_all():
    sounds = {}

    # A soft wooden "tick" for buttons.
    sounds["tap"] = normalize(tone(820, 640, 0.07, decay=9, harmonics=SOFT), 0.45)

    # Putting something on: a happy two-note "bloop" going up.
    sounds["equip"] = normalize(mix((0, tone(E5, E5, 0.11, decay=5, harmonics=BELL)),
                                    (0.075, tone(A5, A5, 0.2, decay=6, harmonics=BELL))), 0.6)

    # Taking something off: a gentle slide down.
    sounds["unequip"] = normalize(tone(700, 420, 0.14, decay=5, harmonics=SOFT), 0.45)

    # Choosing a friend: a bubbly pop.
    sounds["pop"] = normalize(mix((0, tone(280, 980, 0.09, decay=4, harmonics=SOFT)),
                                  (0, noise(0.03, volume=0.2, smooth=0.6, decay=5))), 0.65)

    # The fluff pump: a soft, breathy whoosh that loops seamlessly.
    loop_seconds = 1.2
    loop_count, overlap = round(RATE * loop_seconds), round(RATE * 0.2)
    raw = noise(loop_seconds + 0.3, volume=1.0, smooth=0.06, rng=random.Random(11))
    whoosh = [s * (0.65 + 0.35 * math.sin(2 * math.pi * 5 * i / RATE)) for i, s in enumerate(raw)]
    body = whoosh[:loop_count]
    for i in range(overlap):                      # cross-fade the tail into the head
        gain = i / overlap
        body[i] = body[i] * gain + whoosh[loop_count + i] * (1 - gain)
    sounds["fluff"] = normalize(body, 0.35)

    # The wish charm: a rising twinkle.
    sounds["sparkle"] = normalize(mix(*[(0.07 * i, tone(f, f, 0.35, decay=6, harmonics=BELL))
                                        for i, f in enumerate((C6, E6, G6, C7, E7))]), 0.6)

    # Ta-da: three quick rising notes, then a bright chord.
    chord = mix(*[(0, tone(f, f, 0.9, volume=0.3, decay=3.2, harmonics=BELL)) for f in (C5, E5, G5, C6)])
    sounds["tada"] = normalize(mix((0, tone(G5 / 2, G5 / 2, 0.12, decay=4, harmonics=BELL)),
                                   (0.1, tone(C5, C5, 0.12, decay=4, harmonics=BELL)),
                                   (0.2, tone(E5, E5, 0.12, decay=4, harmonics=BELL)),
                                   (0.32, chord)), 0.7)

    # Tapping the friend: a toy squeak, two quick chirps.
    squeak = tone(950, 1500, 0.1, decay=2.5, harmonics=SOFT, vibrato=0.03)
    sounds["giggle"] = normalize(chain(squeak, silence(0.035), tone(1150, 1700, 0.11, decay=3, harmonics=SOFT, vibrato=0.03)), 0.5)

    # Camera: two soft clicks.
    click = noise(0.035, volume=0.6, smooth=0.5, decay=6, rng=random.Random(3))
    sounds["shutter"] = normalize(chain(click, silence(0.05), noise(0.05, volume=0.6, smooth=0.35, decay=5, rng=random.Random(5))), 0.5)

    return sounds


def write_wav(path, samples):
    with wave.open(path, "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(RATE)
        handle.writeframes(b"".join(struct.pack("<h", int(max(-1.0, min(1.0, s)) * 32767)) for s in samples))


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, samples in make_all().items():
        path = os.path.join(OUT, "sfx-%s.wav" % name)
        write_wav(path, samples)
        print("%-8s %.2f s  %5.1f KB" % (name, len(samples) / RATE, os.path.getsize(path) / 1024))


if __name__ == "__main__":
    main()
