#!/usr/bin/env python3
"""
Original intro and title music for Pokemon Legenden Haluna.

  mus_intro  "Morgen über Haluna"  - 96 BPM, 10 bars (= 1500 frames). The intro
                                     animation in src/haluna_intro.c follows these bars:
                                     0-1 night, 2-3 sunrise, 4-5 the four guardians,
                                     6-8 flight over the sea, 9 logo hit.
  mus_title  "Haluna"              - 104 BPM, 28 bars, the main theme of the region.

Both use the voicegroup sound/voicegroups/haluna.inc (GM program numbers).
Run from the repository root:  python3 tools/haluna_music/title_intro.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from compose import (CHORDS, CONGA_HI, CONGA_LO, CRASH, E, KICK, MIDI_DIR, SNARE, TAMB,  # noqa: E402
                     Song, chord_notes, n, parse)

CHORDS.update({"F#m": "F# A C#", "Em": "E G B", "C": "C E G"})

DRUMS_PROG, PIANO, XYLO, GUITAR, BASS, HARP, TIMP, STRINGS, CHOIR, HORN, FLUTE, WHISTLE = \
    0, 1, 13, 24, 33, 46, 47, 48, 52, 60, 73, 78
BAR = 8 * E


def root2(ch):
    return n(CHORDS[ch].split()[0] + "2")


def strum(s, ch_no, t0, chord, length=BAR, vel=70):
    """Island off-beat strums on the nylon guitar."""
    notes = chord_notes(chord, 4)
    for pos in range(0, length, E):
        if (pos // E) % 2 == 1:
            for v in notes:
                s.note(ch_no, t0 + pos, v, E, vel)


def island_bass(s, ch_no, t0, chord, length=BAR):
    r = root2(chord)
    if length == BAR:
        s.note(ch_no, t0, r, 3 * E, 110)
        s.note(ch_no, t0 + 3 * E, r + 7, E, 90)
        s.note(ch_no, t0 + 4 * E, r + 12, 2 * E, 96)
        s.note(ch_no, t0 + 6 * E, r + 7, 2 * E, 90)
    else:
        s.note(ch_no, t0, r, 3 * E, 110)
        s.note(ch_no, t0 + 3 * E, r + 7, E, 90)


def island_drums(s, ch_no, t0, vel=1.0):
    for b in range(8):
        t = t0 + b * E
        if b in (0, 4):
            s.note(ch_no, t, KICK, E, int(92 * vel))
        if b in (2, 6):
            s.note(ch_no, t, CONGA_LO, E, int(84 * vel))
        if b in (3, 5, 7):
            s.note(ch_no, t, CONGA_HI, E, int(70 * vel))
        s.note(ch_no, t, TAMB, E, int((42 if b % 2 else 58) * vel))


def harp_arp(s, ch_no, t0, chord, vel=74, octave=3):
    a, b, c = chord_notes(chord, octave)
    for i, v in enumerate([a, b + 0, c, a + 12, b + 12, c, a + 12, b]):
        s.note(ch_no, t0 + i * E, v, 2 * E, vel)


# --------------------------------------------------------------------------
# Intro - "Morgen über Haluna", 96 BPM, D major
# --------------------------------------------------------------------------
def intro():
    s = Song(96)
    CH_HARP, CH_CHOIR, CH_STR, CH_FLUTE, CH_HORN, CH_TIMP, CH_GTR, CH_BASS, CH_DR = 0, 1, 2, 3, 4, 5, 6, 7, 9
    s.setup(CH_HARP, HARP, 84, 44)
    s.setup(CH_CHOIR, CHOIR, 70, 64)
    s.setup(CH_STR, STRINGS, 72, 80)
    s.setup(CH_FLUTE, FLUTE, 100, 70)
    s.setup(CH_HORN, HORN, 86, 56)
    s.setup(CH_TIMP, TIMP, 96, 64)
    s.setup(CH_GTR, GUITAR, 76, 40)
    s.setup(CH_BASS, BASS, 100, 64)
    s.setup(CH_DR, DRUMS_PROG, 88, 64)

    # bars 0-1: night over the sea - choir and a soft harp
    for v in chord_notes("D", 4):
        s.note(CH_CHOIR, 0, v, 2 * BAR, 58)
    harp_arp(s, CH_HARP, 0, "D", 60)
    harp_arp(s, CH_HARP, BAR, "G", 66)
    for i in range(8):        # timpani roll swelling into the sunrise
        s.note(CH_TIMP, BAR + 4 * E + i * (E // 2), n("A2"), E // 2, 40 + i * 8)

    # bars 2-3: sunrise - strings and the first notes of the theme
    t = 2 * BAR
    for i, ch in enumerate(["Bm", "A"]):
        for v in chord_notes(ch, 4):
            s.note(CH_STR, t + i * BAR, v, BAR, 70)
        harp_arp(s, CH_HARP, t + i * BAR, ch, 70)
    s.melody(CH_FLUTE, t, parse("F#5:3 E5:1 D5:2 A4:2 | B4:3 C#5:1 E5:4 |"), 96)
    s.note(CH_DR, t, CRASH, 2 * E, 60)

    # bars 4-5: the four guardians - horn call over timpani
    t = 4 * BAR
    s.melody(CH_HORN, t, parse("D4:2 A4:2 D5:4 | C5:2 G4:2 E5:2 G5:2 |"), 104)
    for i, ch in enumerate(["D", "C"]):
        for v in chord_notes(ch, 4):
            s.note(CH_STR, t + i * BAR, v, BAR, 78)
            s.note(CH_CHOIR, t + i * BAR, v, BAR, 66)
        for q in range(4):
            s.note(CH_TIMP, t + i * BAR + q * 2 * E, root2(ch) + (12 if ch == "C" else 0), E, 100 if q == 0 else 72)
    s.note(CH_DR, t, CRASH, 2 * E, 74)

    # bars 6-8: flight over the sea - full island groove with the main theme
    t = 6 * BAR
    s.melody(CH_FLUTE, t, parse("F#5:3 E5:1 D5:2 A4:2 | B4:3 C#5:1 D5:2 F#5:2 | E5:2 F#5:2 G5:2 A5:2 |"), 108)
    for i, ch in enumerate(["D", "Bm", "A"]):
        tb = t + i * BAR
        strum(s, CH_GTR, tb, ch)
        island_bass(s, CH_BASS, tb, ch)
        for v in chord_notes(ch, 4):
            s.note(CH_STR, tb, v, BAR, 66)
        if i < 2:
            island_drums(s, CH_DR, tb)
    tb = 8 * BAR               # snare build-up into the logo
    for i in range(16):
        s.note(CH_DR, tb + i * (E // 2), SNARE, E // 2, 50 + i * 4)
    s.note(CH_DR, t, CRASH, 2 * E, 80)

    # bar 9: logo hit
    t = 9 * BAR
    s.note(CH_DR, t, CRASH, BAR, 110)
    s.note(CH_DR, t, KICK, E, 110)
    s.note(CH_TIMP, t, n("D2"), 2 * E, 120)
    s.note(CH_BASS, t, n("D2"), BAR, 112)
    s.note(CH_FLUTE, t, n("D6"), BAR - E, 104)
    s.note(CH_HORN, t, n("D4"), BAR - E, 110)
    s.note(CH_HORN, t, n("A4"), BAR - E, 100)
    for v in chord_notes("D", 4):
        s.note(CH_STR, t, v, BAR, 90)
        s.note(CH_CHOIR, t, v, BAR, 80)
    harp_arp(s, CH_HARP, t, "D", 84, 4)
    return s


# --------------------------------------------------------------------------
# Title - "Haluna", 104 BPM, D major
# --------------------------------------------------------------------------
def title():
    s = Song(104)
    CH_FLUTE, CH_WHISTLE, CH_XYLO, CH_GTR, CH_BASS, CH_STR, CH_HARP, CH_HORN, CH_DR = 0, 1, 2, 3, 4, 5, 6, 7, 9
    s.setup(CH_FLUTE, FLUTE, 104, 72)
    s.setup(CH_WHISTLE, WHISTLE, 84, 72)
    s.setup(CH_XYLO, XYLO, 80, 90)
    s.setup(CH_GTR, GUITAR, 78, 42)
    s.setup(CH_BASS, BASS, 100, 64)
    s.setup(CH_STR, STRINGS, 62, 84)
    s.setup(CH_HARP, HARP, 72, 40)
    s.setup(CH_HORN, HORN, 76, 56)
    s.setup(CH_DR, DRUMS_PROG, 84, 64)

    part_a = "D Bm G A D Bm G/A D".split()
    part_b = "G A F#m Bm G A Em A".split()
    mel_a = parse("""
        F#5:3 E5:1 D5:2 A4:2 | B4:3 C#5:1 D5:2 F#5:2 | G5:3 F#5:1 E5:2 D5:2 | E5:6 r:2 |
        F#5:3 E5:1 D5:2 A5:2 | B5:3 A5:1 F#5:2 D5:2 | E5:2 G5:2 F#5:2 E5:2 | D5:6 r:2 |""")
    mel_b = parse("""
        B5:4 A5:2 G5:2 | A5:4 E5:4 | F#5:3 G5:1 A5:2 C#6:2 | B5:6 r:2 |
        G5:2 A5:2 B5:2 D6:2 | C#6:4 A5:4 | B5:2 A5:2 G5:2 E5:2 | A5:4 C#5:2 E5:2 |""")
    xylo_a = parse("""
        r:4 A5:1 D6:1 F#6:2 | r:4 F#5:1 B5:1 D6:2 | r:4 G5:1 B5:1 D6:2 | r:4 A5:1 C#6:1 E6:2 |
        r:4 A5:1 D6:1 F#6:2 | r:4 F#5:1 B5:1 D6:2 | r:4 B5:2 C#6:2 | D6:2 A5:2 F#5:2 r:2 |""")

    def chord_bar(t0, ch, strings=False, drums=True):
        parts = ch.split("/")
        half = BAR // len(parts)
        for k, part in enumerate(parts):
            ts = t0 + k * half
            strum(s, CH_GTR, ts, part, half)
            island_bass(s, CH_BASS, ts, part, half)
            if strings:
                for v in chord_notes(part, 4):
                    s.note(CH_STR, ts, v, half, 62)
        if drums:
            island_drums(s, CH_DR, t0)

    # 2 bars intro: harp + guitar + congas
    for i, ch in enumerate(["D", "G/A"]):
        chord_bar(i * BAR, ch, drums=True)
        harp_arp(s, CH_HARP, i * BAR, ch.split("/")[0], 70)
    t = 2 * BAR
    # A: flute
    s.melody(CH_FLUTE, t, mel_a, 106)
    for i, ch in enumerate(part_a):
        chord_bar(t + i * BAR, ch)
    s.note(CH_DR, t, CRASH, 2 * E, 70)
    t += 8 * BAR
    # B: whistle and strings, horn underneath
    s.melody(CH_WHISTLE, t, mel_b, 100)
    s.melody(CH_HORN, t, parse("""
        D4:8 | C#4:8 | C#4:8 | D4:8 | B3:8 | C#4:8 | B3:8 | C#4:4 E4:4 |"""), 66)
    for i, ch in enumerate(part_b):
        chord_bar(t + i * BAR, ch, strings=True)
    s.note(CH_DR, t, CRASH, 2 * E, 70)
    t += 8 * BAR
    # A': flute with xylophone answers and strings
    s.melody(CH_FLUTE, t, mel_a, 108)
    s.melody(CH_XYLO, t, xylo_a, 84)
    for i, ch in enumerate(part_a):
        chord_bar(t + i * BAR, ch, strings=True)
    s.note(CH_DR, t, CRASH, 2 * E, 78)
    t += 8 * BAR
    # ending
    s.melody(CH_FLUTE, t, parse("E5:2 F#5:2 G5:2 A5:2 | D6:8 |"), 104)
    chord_bar(t, "G/A", strings=True)
    tb = t + BAR
    for v in chord_notes("D", 4):
        s.note(CH_STR, tb, v, BAR, 80)
    s.note(CH_BASS, tb, n("D2"), BAR, 110)
    s.note(CH_HORN, tb, n("A4"), BAR - E, 86)
    harp_arp(s, CH_HARP, tb, "D", 80, 4)
    s.note(CH_DR, tb, CRASH, BAR, 96)
    s.note(CH_DR, tb, KICK, E, 100)
    return s


if __name__ == "__main__":
    for name, build in (("mus_intro", intro), ("mus_title", title)):
        build().save(os.path.join(MIDI_DIR, name + ".mid"))
        print("wrote", name + ".mid")
