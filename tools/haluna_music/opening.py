#!/usr/bin/env python3
"""
Opening song for Pokemon Legenden Haluna.

  mus_haluna_opening  "Inselfeuer" - 144 BPM, 20 bars. One bar = 4 beats = 100 frames, so the
                       opening in src/haluna_opening.c can follow the bars exactly:
       0-1  intro (text "Auf den Inseln von Haluna ...")
       2-3  the player            4-5  the partner Pokemon
       6-7  rival Jonah           8-9  the eight island kings and queens
     10-11  the totem Pokemon   12-13  Team Ebbe
     14-15  the Gipfelliga      16-17  the four guardians
        18  build-up               19  logo hit

Uses the voicegroup sound/voicegroups/haluna.inc.
Run from the repository root:  python3 tools/haluna_music/opening.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import compose  # noqa: E402
from compose import CHORDS, CRASH, E, HAT, KICK, MIDI_DIR, OPEN_HAT, SNARE, Song, chord_notes, n, parse  # noqa: E402

CHORDS.update({"C#m": "C# E G#", "B": "B D# F#", "F#m": "F# A C#", "Bsus": "B E F#"})

DRUMS_PROG, XYLO, GUITAR, BASS, HARP, TIMP, STRINGS, CHOIR, HORN, FLUTE, LEAD = \
    0, 13, 24, 33, 46, 47, 48, 52, 60, 73, 80
BAR = 8 * E


def root(ch, octave=2):
    return n(CHORDS[ch].split()[0] + str(octave))


def rock_drums(s, ch, t0, heavy=False):
    for b in range(8):
        t = t0 + b * E
        if b in (0, 3, 4) or (heavy and b == 7):
            s.note(ch, t, KICK, E, 104)
        if b in (2, 6):
            s.note(ch, t, SNARE, E, 98)
        s.note(ch, t, OPEN_HAT if b == 7 else HAT, E, 64 if b % 2 else 78)


def drive_bass(s, ch, t0, chord):
    r = root(chord)
    for b in range(8):
        s.note(ch, t0 + b * E, r + (12 if b in (3, 7) else 0), E, 108 if b % 2 == 0 else 90)


def pad(s, ch, t0, chord, vel=70, octave=4, length=BAR):
    for v in chord_notes(chord, octave):
        s.note(ch, t0, v, length, vel)


def stabs(s, ch, t0, chord, vel=78):
    """Guitar off-beat stabs."""
    for b in (1, 3, 5, 6):
        for v in chord_notes(chord, 4):
            s.note(ch, t0 + b * E, v, E, vel)


def opening():
    s = Song(144)
    CH_LEAD, CH_FLUTE, CH_HORN, CH_STR, CH_CHOIR, CH_GTR, CH_BASS, CH_TIMP, CH_XYLO, CH_DR = 0, 1, 2, 3, 4, 5, 6, 7, 8, 9
    s.setup(CH_LEAD, LEAD, 70, 58)
    s.setup(CH_FLUTE, FLUTE, 100, 70)
    s.setup(CH_HORN, HORN, 92, 52)
    s.setup(CH_STR, STRINGS, 74, 80)
    s.setup(CH_CHOIR, CHOIR, 72, 64)
    s.setup(CH_GTR, GUITAR, 74, 44)
    s.setup(CH_BASS, BASS, 104, 64)
    s.setup(CH_TIMP, TIMP, 100, 64)
    s.setup(CH_XYLO, XYLO, 78, 90)
    s.setup(CH_DR, DRUMS_PROG, 92, 64)

    # bars 0-1: swell - choir, rising strings and a timpani roll
    pad(s, CH_CHOIR, 0, "A", 56, 4, 2 * BAR)
    s.melody(CH_STR, 0, parse("E4:2 A4:2 C#5:2 E5:2 | F#5:2 G#5:2 A5:2 B5:2 |"), 72)
    for i in range(16):
        s.note(CH_TIMP, BAR + i * (E // 2), n("B2"), E // 2, 40 + i * 5)
    s.note(CH_DR, 2 * BAR - E, SNARE, E, 110)

    theme_a = parse("B4:2 E5:2 F#5:1 G#5:3 | G#5:2 F#5:2 E5:2 C#5:2 | A5:3 G#5:1 F#5:2 E5:2 | F#5:6 r:2 |")
    theme_b = parse("B4:2 E5:2 F#5:1 G#5:3 | B5:2 A5:2 G#5:2 E5:2 | C#6:2 B5:2 A5:2 F#5:2 | G#5:2 F#5:2 D#5:2 B4:2 |")

    def groove(t0, chords, heavy=False, guitar=True, strings=True):
        for i, ch in enumerate(chords):
            tb = t0 + i * BAR
            rock_drums(s, CH_DR, tb, heavy)
            drive_bass(s, CH_BASS, tb, ch)
            if guitar:
                stabs(s, CH_GTR, tb, ch)
            if strings:
                pad(s, CH_STR, tb, ch, 62)

    # bars 2-5: the player and the partner - main theme
    t = 2 * BAR
    s.note(CH_DR, t, CRASH, 2 * E, 100)
    groove(t, ["E", "C#m", "A", "B"])
    s.melody(CH_LEAD, t, theme_a, 96)
    s.melody(CH_FLUTE, t, theme_a, 88)
    s.melody(CH_XYLO, 4 * BAR, parse("E6:1 B5:1 G#5:1 E5:1 r:4 | D#6:1 B5:1 F#5:1 D#5:1 r:4 |"), 80)

    # bars 6-9: rival, then the kings - variation and a horn call
    t = 6 * BAR
    s.note(CH_DR, t, CRASH, 2 * E, 96)
    groove(t, ["E", "C#m", "A", "B"])
    s.melody(CH_LEAD, t, theme_b, 96)
    s.melody(CH_FLUTE, t, theme_b, 86)
    s.melody(CH_HORN, 8 * BAR, parse("A3:2 C#4:2 E4:4 | B3:2 D#4:2 F#4:4 |"), 104)

    # bars 10-11: the totem Pokemon - darker, choir and timpani
    t = 10 * BAR
    s.note(CH_DR, t, CRASH, 2 * E, 90)
    for i, ch in enumerate(["C#m", "A"]):
        tb = t + i * BAR
        pad(s, CH_CHOIR, tb, ch, 74)
        drive_bass(s, CH_BASS, tb, ch)
        for q in range(4):
            s.note(CH_TIMP, tb + q * 2 * E, root(ch) + 12, E, 110 if q == 0 else 80)
            s.note(CH_DR, tb + q * 2 * E, KICK, E, 100)
    s.melody(CH_LEAD, t, parse("G#5:4 E5:4 | A5:6 r:2 |"), 92)

    # bars 12-13: Team Ebbe - minor riff with heavy drums
    t = 12 * BAR
    s.note(CH_DR, t, CRASH, 2 * E, 100)
    groove(t, ["C#m", "B"], heavy=True, strings=False)
    s.melody(CH_HORN, t, parse("C#4:3 C#4:1 E4:2 G#4:2 | F#4:3 D#4:1 B3:4 |"), 110)
    s.melody(CH_LEAD, t, parse("C#5:1 r:1 C#5:1 E5:1 r:1 G#5:1 F#5:1 E5:1 | D#5:1 r:1 D#5:1 F#5:1 r:1 B5:3 |"), 80)

    # bars 14-15: the Gipfelliga - fast run of the theme
    t = 14 * BAR
    s.note(CH_DR, t, CRASH, 2 * E, 100)
    groove(t, ["A", "B"])
    s.melody(CH_LEAD, t, parse("C#6:2 B5:2 A5:2 E5:2 | F#5:2 G#5:2 A5:2 B5:2 |"), 98)
    s.melody(CH_FLUTE, t, parse("C#6:2 B5:2 A5:2 E5:2 | F#5:2 G#5:2 A5:2 B5:2 |"), 88)

    # bars 16-17: the four guardians - big choir and horns
    t = 16 * BAR
    s.note(CH_DR, t, CRASH, 4 * E, 110)
    for i, ch in enumerate(["A", "B"]):
        tb = t + i * BAR
        pad(s, CH_CHOIR, tb, ch, 84)
        pad(s, CH_STR, tb, ch, 76, 5)
        drive_bass(s, CH_BASS, tb, ch)
        rock_drums(s, CH_DR, tb)
        for q in range(4):
            s.note(CH_TIMP, tb + q * 2 * E, root(ch) + 12, E, 112 if q == 0 else 78)
    s.melody(CH_HORN, t, parse("E4:8 | F#4:8 |"), 112)
    s.melody(CH_LEAD, t, parse("E5:2 G#5:2 B5:4 | D#6:2 C#6:2 B5:4 |"), 96)

    # bar 18: build-up - snare roll and rising strings
    t = 18 * BAR
    pad(s, CH_STR, t, "Bsus", 80)
    pad(s, CH_CHOIR, t, "B", 80)
    for i in range(16):
        s.note(CH_DR, t + i * (E // 2), SNARE, E // 2, 56 + i * 4)
    s.note(CH_BASS, t, root("B"), BAR, 110)
    s.melody(CH_LEAD, t, parse("B4:1 C#5:1 D#5:1 E5:1 F#5:1 G#5:1 A5:1 B5:1 |"), 96)

    # bar 19: logo hit
    t = 19 * BAR
    s.note(CH_DR, t, CRASH, BAR, 120)
    s.note(CH_DR, t, KICK, E, 120)
    s.note(CH_TIMP, t, n("E2"), 2 * E, 124)
    s.note(CH_BASS, t, n("E2"), BAR, 116)
    s.note(CH_LEAD, t, n("E6"), BAR - E, 100)
    s.note(CH_FLUTE, t, n("B5"), BAR - E, 96)
    s.note(CH_HORN, t, n("E4"), BAR - E, 112)
    s.note(CH_HORN, t, n("B4"), BAR - E, 104)
    pad(s, CH_STR, t, "E", 92)
    pad(s, CH_CHOIR, t, "E", 86)
    return s


if __name__ == "__main__":
    opening().save(os.path.join(MIDI_DIR, "mus_haluna_opening.mid"))
    print("wrote mus_haluna_opening.mid")
    compose.SONGS = [("mus_haluna_opening", opening, "_haluna", 92)]
    compose.register()
