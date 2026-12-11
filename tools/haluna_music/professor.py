#!/usr/bin/env python3
"""
Professor Marino's music for Pokemon Legenden Haluna: his welcome (below) and his
beach lab (mus_haluna_lab, further down).

  mus_haluna_professor  "Willkommen in Haluna" - 88 BPM, G major, 16 bars, loops.
  Plays while Professor Marino greets the player and the character is made
  (src/main_menu.c, new-game speech); it replaces Hoenn's MUS_ROUTE122 there.

Calm and warm: harp, soft strings and a light shaker, the theme on the flute,
the answer on the whistle. The game mixes only 5 samples at once (src/m4a.c),
so every part plays one note at a time.

Run from the repository root:  python3 tools/haluna_music/professor.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from compose import CONGA_HI, CONGA_LO, E, KICK, MIDI_DIR, TAMB, Song, chord_notes, n, parse, CHORDS  # noqa: E402

DRUMS_PROG, BASS, HARP, STRINGS, FLUTE, WHISTLE = 0, 33, 46, 48, 73, 78
BAR = 8 * E

PROG = "G Em C D G Em Am D C D Bm Em C D G G".split()
THEME = parse("""
    D5:3 B4:1 G4:2 B4:2 | E5:4 D5:2 B4:2 | C5:3 E5:1 G5:2 E5:2 | D5:6 r:2 |
    D5:3 B4:1 G4:2 D5:2 | G5:4 F#5:2 E5:2 | C5:2 E5:2 A5:2 G5:2 | F#5:6 r:2 |""")
ANSWER = parse("""
    E5:2 G5:2 C6:4 | B5:2 A5:2 F#5:4 | F#5:2 B5:2 D6:4 | B5:2 G5:2 E5:4 |
    E5:2 G5:2 C6:3 B5:1 | A5:2 F#5:2 D5:2 A5:2 | G5:8 | r:4 D5:4 |""")


def professor():
    s = Song(88)
    CH_FLUTE, CH_WHISTLE, CH_HARP, CH_STR, CH_BASS, CH_DR = 0, 1, 2, 3, 4, 9
    s.setup(CH_FLUTE, FLUTE, 96, 70)
    s.setup(CH_WHISTLE, WHISTLE, 80, 58)
    s.setup(CH_HARP, HARP, 82, 46)
    s.setup(CH_STR, STRINGS, 56, 82)
    s.setup(CH_BASS, BASS, 88, 64)
    s.setup(CH_DR, DRUMS_PROG, 66, 64)

    s.marker(0, "[")
    s.melody(CH_FLUTE, 0, THEME, 96)
    s.melody(CH_WHISTLE, 8 * BAR, ANSWER, 92)
    for i, ch in enumerate(PROG):
        t0 = i * BAR
        a, b, c = chord_notes(ch, 4)
        root = n(CHORDS[ch].split()[0] + "2")
        # harp: one rolling note per quarter, root - fifth - third up - fifth
        for q, v in enumerate((a - 12, c - 12, b, c - 12)):
            s.note(CH_HARP, t0 + q * 2 * E, v, 2 * E, 72 if q == 0 else 60)
        # strings: a single soft held note (the third) under the melody
        s.note(CH_STR, t0, b, BAR, 50)
        # bass: root on beat 1, fifth on beat 3
        s.note(CH_BASS, t0, root, 4 * E, 92)
        s.note(CH_BASS, t0 + 4 * E, root + 7, 4 * E, 80)
        # light percussion: shaker on the off-beats, soft congas on 2 and 4
        for k in range(8):
            t = t0 + k * E
            if k in (2, 6):
                s.note(CH_DR, t, CONGA_LO, E, 58)
            elif k == 7:
                s.note(CH_DR, t, CONGA_HI, E, 46)
            elif k % 2:
                s.note(CH_DR, t, TAMB, E, 34)
    s.marker(len(PROG) * BAR, "]")
    return s


# --------------------------------------------------------------------------
# mus_haluna_lab  "Strandlabor" - 112 BPM, C major, 16 bars, loops.
# Professor Marino's beach lab in Muschelbucht (replaces MUS_BIRCH_LAB):
# curious and bouncy, staccato xylophone, then the flute; pizzicato and a
# light island beat underneath. One note per part again (5 samples at once).
# --------------------------------------------------------------------------
GLOCK, XYLO, PIZZ = 9, 13, 45

LAB_PROG = "C Am F G C Am Dm G F G Em Am F G C C".split()
LAB_A = parse("""
    E5:1 G5:1 C6:2 G5:1 E5:1 C5:2 | A4:1 C5:1 E5:2 A5:2 G5:2 | F5:1 A5:1 C6:2 A5:1 F5:1 C5:2 | D5:2 G5:2 B5:2 D6:2 |
    E6:1 D6:1 C6:2 G5:2 E5:2 | A5:1 G5:1 E5:2 C5:2 E5:2 | D5:1 F5:1 A5:2 F5:1 D5:1 A4:2 | B4:2 D5:2 G5:4 |""")
LAB_B = parse("""
    A5:4 C6:4 | B5:4 G5:4 | G5:4 B5:2 E5:2 | E5:2 A5:2 C6:4 |
    A5:4 F5:4 | G5:2 B5:2 D6:4 | C6:4 G5:2 E5:2 | C5:4 r:4 |""")


def lab():
    s = Song(112)
    CH_XYLO, CH_FLUTE, CH_PIZZ, CH_BASS, CH_GLOCK, CH_DR = 0, 1, 2, 3, 4, 9
    s.setup(CH_XYLO, XYLO, 100, 72)
    s.setup(CH_FLUTE, FLUTE, 92, 64)
    s.setup(CH_PIZZ, PIZZ, 80, 44)
    s.setup(CH_BASS, BASS, 92, 64)
    s.setup(CH_GLOCK, GLOCK, 60, 90)
    s.setup(CH_DR, DRUMS_PROG, 70, 64)

    s.marker(0, "[")
    # staccato xylophone: every note a little shorter than written
    t = 0
    for bar in LAB_A:
        for name, ln in bar:
            if name != "r":
                s.note(CH_XYLO, t, n(name), max(E // 2, ln * E - E // 2), 100)
            t += ln * E
    s.melody(CH_FLUTE, 8 * BAR, LAB_B, 94)
    for i, ch in enumerate(LAB_PROG):
        t0 = i * BAR
        a, b, c = chord_notes(ch, 4)
        root = n(CHORDS[ch].split()[0] + "2")
        # walking bass in quarters: root, fifth, octave, fifth
        for q, v in enumerate((root, root + 7, root + 12, root + 7)):
            s.note(CH_BASS, t0 + q * 2 * E, v, 2 * E - 2, 96 if q == 0 else 80)
        # pizzicato chord tones on the off-beats
        for k, v in zip((1, 3, 5, 7), (b, c, b, a + 12)):
            s.note(CH_PIZZ, t0 + k * E, v, E, 66)
        # a glockenspiel sparkle every second bar of the flute part
        if i >= 8 and i % 2 == 1:
            s.note(CH_GLOCK, t0 + 6 * E, c + 24, 2 * E, 58)
        # light beat: kick on 1 and 3, shaker off-beats, conga answer
        for k in range(8):
            tk = t0 + k * E
            if k in (0, 4):
                s.note(CH_DR, tk, KICK, E, 70)
            elif k == 7:
                s.note(CH_DR, tk, CONGA_HI, E, 52)
            elif k % 2:
                s.note(CH_DR, tk, TAMB, E, 36)
    s.marker(len(LAB_PROG) * BAR, "]")
    return s


if __name__ == "__main__":
    # The songs are registered in midi.cfg, song_table.inc and songs.h (MUS_HALUNA_PROFESSOR 621,
    # MUS_HALUNA_LAB 622); this script only rewrites the .mid files.
    for name, build in (("mus_haluna_professor", professor), ("mus_haluna_lab", lab)):
        build().save(os.path.join(MIDI_DIR, name + ".mid"))
        print("wrote", name + ".mid")
