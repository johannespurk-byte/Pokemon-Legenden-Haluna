#!/usr/bin/env python3
"""
Original music for everything in Haluna that still played Pokemon Emerald / FireRed pieces:
caves, league, gyms, shops, field, trainer encounters, battles, victories, evolution, fanfares.

Each piece replaces the MIDI file of the original song (same song number), so every script and
every place in the code that plays it gets the new piece. The voice group is always _haluna.

    python3 tools/haluna_music/island_score.py          # writes the .mid files and midi.cfg
    python3 tools/haluna_music/island_score.py --check  # only checks harmony and lengths

Notation: a piece is written in scale degrees of its key. A bar is a list of steps of equal
length: 1-7 = degree, ' = octave up, "," = octave down, # / b = accidental, - = hold, . = rest.
Chords are degrees too ("5M" = major chord on 5, "4/5" = half a bar each).
Only 5 samples sound at once (src/m4a.c); the square and wave voices (80-89) do not count.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
from compose import (CLAP, CONGA_HI, CONGA_LO, CRASH, E, HAT, KICK, MIDI_DIR, NOTE, OPEN_HAT, ROOT,  # noqa: E402
                     SNARE, TAMB, Song)

GLOCK, XYLO, BELL, GUITAR, BASS = 9, 13, 14, 24, 33
PIZZ, HARP, TIMP, STRINGS, CHOIR, TRUMPET, TUBA, HORN = 45, 46, 47, 48, 52, 56, 58, 60
FLUTE, WHISTLE, SQ1, SQ2 = 73, 78, 80, 81

# where each instrument sounds good: lowest and highest MIDI note
RANGE = {GLOCK: (62, 103), XYLO: (58, 98), BELL: (55, 88), FLUTE: (60, 96), WHISTLE: (60, 96), HARP: (46, 91),
         TRUMPET: (55, 89), HORN: (46, 88), STRINGS: (50, 91), CHOIR: (52, 88), GUITAR: (45, 81), PIZZ: (45, 84),
         TUBA: (34, 64), SQ1: (48, 96), SQ2: (48, 96)}
DRUM = {"k": KICK, "s": SNARE, "h": HAT, "o": OPEN_HAT, "t": TAMB, "c": CONGA_LO, "C": CONGA_HI, "x": CRASH, "l": CLAP}
DRUM_VEL = {KICK: 92, SNARE: 80, HAT: 46, OPEN_HAT: 50, TAMB: 40, CONGA_LO: 62, CONGA_HI: 54, CRASH: 78, CLAP: 62}

SCALE = {"major": (0, 2, 4, 5, 7, 9, 11), "minor": (0, 2, 3, 5, 7, 8, 10)}

# Accompaniment. bass: R root, 5 fifth, O octave. comp: (instrument, octave, volume, velocity, pattern);
# a b c = chord tones, A B C = an octave up, X = whole chord. drums: one line per drum voice.
STYLE = {
    "island": dict(bass="R--5O-5-", comp=[(GUITAR, 4, 74, 66, ".X.X.X.X")], drums=["k...k...", "..c..Cc.", ".t.t.t.t"]),
    "calm": dict(bass="R---5---", comp=[(HARP, 4, 76, 62, "a-c-b-c-"), (STRINGS, 4, 50, 50, "b-------")],
                 drums=["..c...C.", ".t.t.t.t"]),
    "bounce": dict(bass="R.5.O.5.", comp=[(PIZZ, 4, 82, 66, ".b.c.b.A")], drums=["k...k...", "..l...l.", ".t.t.t.t"]),
    "cave": dict(bass="R-------", comp=[(HARP, 4, 70, 54, "a.c.A.c."), (CHOIR, 4, 44, 48, "b-------")], drums=["......C."]),
    "shrine": dict(bass="R-----5-", comp=[(HARP, 4, 62, 50, "a-b-c-b-")], drums=["c..c..C."]),
    "march": dict(bass="R.R5O.5.", comp=[(STRINGS, 4, 56, 58, "b---c---"), (SQ2, 4, 36, 60, ".a.a.a.a")],
                  drums=["k...k...", "..s...ss", "h.h.h.h."]),
    "latin": dict(bass="R--5--O-", comp=[(GUITAR, 4, 74, 66, "X..X..X.")], drums=["k..k..k.", "..c..Cc.", "t.t.t.t."]),
    "ride": dict(bass="RORORO5O", comp=[(GUITAR, 4, 72, 66, ".X.X.X.X"), (SQ2, 4, 34, 58, "aAcAaAcA")],
                 drums=["k...k...", "..s...s.", "hhhhhhhh"]),
    "wave3": dict(bass="R-----", comp=[(HARP, 4, 78, 62, "abcAcb")], drums=["..c.C.", "t.t.t."]),
    "deep3": dict(bass="R-----", comp=[(HARP, 4, 66, 52, "a.c.A."), (SQ2, 5, 24, 44, ".b.b.b")], drums=[]),
    "waltz": dict(bass="R-....", comp=[(PIZZ, 4, 84, 66, "..b.c."), (SQ2, 5, 30, 50, "..a.b.")], drums=["..t.t."]),
    "sneak": dict(bass="R...5...", comp=[(SQ2, 4, 34, 56, "..a...b.")], drums=["..C...c.", "h...h..."]),
    "chase": dict(bass="R.RO.R5.", comp=[(STRINGS, 4, 56, 60, "b---c---"), (SQ2, 4, 36, 60, "acacacac")],
                  drums=["k..k.k..", "..s...s.", "hhhhhhhh"]),
    "battle": dict(bass="RORORO5O", comp=[(STRINGS, 4, 60, 64, "b---c---"), (SQ2, 4, 38, 62, "aAcAbAcAaAcAbAcA")],
                   drums=["k.k.k.k.", "..s...s.", "h.hhh.hh"]),
    "boss": dict(bass="RR.RR.OR", comp=[(STRINGS, 4, 64, 66, "b-c-b-A-"), (SQ2, 4, 38, 62, "aAaAcAcAbAbAcAcA")],
                 drums=["k..kk..k", "..s...ss", "h.h.h.h."]),
    "party": dict(bass="R.5.O.5.", comp=[(GUITAR, 4, 74, 68, ".X.X.X.X"), (SQ2, 4, 34, 56, "a.c.A.c.")],
                  drums=["k...k...", "..s...s.", "tttttttt"]),
    "glow": dict(bass="R-------", comp=[(STRINGS, 4, 60, 58, "b-------"), (SQ2, 4, 32, 52, "acAcacAc")],
                 drums=["k...k...", "h.h.h.h."]),
    "fan": dict(bass="", comp=[(HORN, 4, 72, 84, "chord"), (GLOCK, 5, 46, 60, "a.c.A...")], drums=[]),
    "soft": dict(bass="", comp=[(HARP, 4, 84, 72, "a.b.c.A.")], drums=[]),
    "warm": dict(bass="", comp=[(GUITAR, 3, 62, 60, "chord")], drums=[]),
}

P = []


def piece(song, title, bpm, key, mode, style, prog, parts, beats=8, intro=None, loop=True, vol=84, max_frames=None):
    """parts: [(instrument, octave of degree 1, volume, harmony instrument or None, text), ...] one after the other."""
    P.append(dict(song=song, title=title, bpm=bpm, key=key, mode=mode, style=style, prog=prog.split(), parts=parts,
                  beats=beats, intro=intro, loop=loop, vol=vol, max_frames=max_frames))


# ---------------------------------------------------------------- places
piece("mus_poke_center", "Inselruhe", 104, "F", "major", "island", "1 3 4 5 1 6 2 5 4 5 3 6 2 5 1 1", [
    (XYLO, 4, 100, None, """5 - 3 5 1' - 7 6 | 5 - - 3 7 - 5 - | 4 - 6 - 1' 6 4 6 | 5 - - - 2 - 5 - |
        5 - 3 5 1' - 7 5 | 1' - 6 - 3 - 6 - | 2' - 1' 6 4 - 6 - | 7 - 6 7 5 - - . |"""),
    (FLUTE, 4, 92, GLOCK, """1' - 6 4 6 - 1' - | 2' - 7 5 7 - 2' - | 3' - 2' 7 5 - - 7 | 6 - 1' - 3' - 1' - |
        2' - 1' 6 4 - 6 - | 7 - 6 5 7 - 2' - | 1' - - 5 3 - 5 - | 1' - - - . . . . |""")])
piece("mus_poke_mart", "Marktstand", 118, "Bb", "major", "bounce", "1 6 2 5 1 6 2 5 4 5 3 6 2 5 1 1", [
    (XYLO, 4, 100, SQ1, """3 5 1' 5 3 - 1 - | 1' - 7 6 3 - - . | 4 6 2' 6 4 - 2 - | 5 - 6 7 2' - - . |
        3' - 2' 1' 5 - 3 - | 6 1' 3' 1' 6 - - . | 2' - 1' 6 4 - 6 - | 7 . 7 . 5 - - . |"""),
    (WHISTLE, 4, 88, None, """1' - 6 - 4 6 1' - | 2' - 7 - 5 7 2' - | 3' 2' 7 5 3 - 5 - | 6 - - 7 1' - - . |
        4 - 6 - 2' 1' 6 4 | 5 - 7 - 2' - 7 - | 1' 5 3 5 1' - 3' - | 1' - . . . . . . |""")])
piece("mus_littleroot", "Zuhause am Strand", 84, "F", "major", "calm", "1 6 4 5 1 6 2 5 4 5 3 6 2 5 1 1", [
    (FLUTE, 5, 92, None, """3 - 5 - 3 2 1 - | 6, - 1 - 3 - - - | 4 - 3 2 1 - 6, - | 7, - 2 - 5 - - - |
        3 - 5 - 6 5 3 - | 1 - 3 - 6 - - - | 6 - 5 4 2 - 4 - | 5 - - - - - . . |"""),
    (WHISTLE, 5, 80, None, """6 - - 5 4 - 1 - | 5 - - 4 2 - - - | 7 - 5 - 3 - 5 - | 6 - - - 3 - - - |
        4 - 6 - 5 4 2 - | 7, - 2 - 4 - 2 - | 1 - - - 3 - 5 - | 1 - - - - - . . |""")])
piece("mus_oldale", "Dampf und Quellen", 92, "G", "major", "latin", "1 4 1 5 6 3 4 5 4 4 1 6 2 5 1 1", [
    (WHISTLE, 4, 88, None, """5 - - 3 5 - 1' - | 6 - 4 - 1 - - - | 3 - - 5 1' - 5 - | 5 - - - 2 - - . |
        1' - - 7 6 - 3 - | 7 - 5 - 3 - - - | 4 - 6 - 1' - 6 - | 5 - - 4 2 - - . |"""),
    (HARP, 4, 100, None, """6 - 1' - 4' - - - | 4' - 1' - 6 - - - | 5 - 1' - 3' - 2' 1' | 1' - - - 6 - - - |
        2' - 1' 6 4 - 6 - | 7 - - 6 5 - 2 - | 3 - 5 - 1' - - - | 1' - - - . . . . |""")])
piece("mus_fallarbor", "Aschewind", 80, "A", "minor", "calm", "1 6 3 7 1 4 6 5M 6 7 1 1 4 7 1 5M", [
    (GUITAR, 4, 100, None, """1 - - 2 3 - 5 - | 6 - 5 - 3 - - - | 5 - - 3 7, - 3 - | 2 - - - 4 - - . |
        3 - 2 - 1 - 5 - | 6 - 4 - 1' - - - | 1' - 6 - 3 - 6 - | 5 - - - #7 - - . |"""),
    (WHISTLE, 4, 86, None, """6 - 1' - 3' - 1' - | 2' - - 7 4 - - - | 1' - 5 - 3 - 5 - | 1' - - - - - . . |
        4 - 6 - 1' - 6 - | 7 - 4 - 2 - 4 - | 3 - - 2 1 - 5 - | 5 - - 4 2 - #7 - |""")])
piece("mus_mt_chimney", "Glutkrater", 120, "E", "minor", "chase", "1 1 6 7 1 1 4 5M 6 7 3 6 4 4 5M 5M", [
    (HORN, 4, 96, None, """1 . 1 2 3 - 1 - | 5 - - 4 3 - 2 - | 3 . 3 4 6 - 3 - | 4 - - 3 2 - 7, - |
        1 . 1 2 3 - 5 - | 1' - - 7 5 - - - | 6 - 4 6 1' - 6 - | 5 - - 4 2 - - - |"""),
    (TRUMPET, 4, 88, SQ1, """1' - - 6 3 - 6 - | 2' - - 7 4 - 7 - | 3' - 2' - 7 - 5 - | 6 - - 1' 3' - - - |
        4' - 3' 1' 6 - 1' - | 6 - 4 - 1 - 4 - | 5 - - 2 5 - #7 - | 2' - - - #7 - 5 - |""")])
piece("mus_ever_grande", "Gipfelliga", 108, "D", "major", "march", "1 5 6 4 1 5 4 5 6 3 4 1 4 5 1 5", [
    (HORN, 4, 98, None, """1 - - 5 1' - - 7 | 2' - - 7 5 - - - | 1' - - 3' 6 - 7 1' | 6 - - 5 4 - - - |
        3 - - 5 1' - 3' - | 2' - - 1' 7 - 5 - | 6 - 1' - 4' - 3' - | 2' - - - - - . . |"""),
    (TRUMPET, 4, 88, SQ1, """3' - - 1' 6 - 1' - | 7 - - 5 3 - 5 - | 4 - 6 - 1' - 6 - | 5 - - 3 1' - - - |
        4' - 3' - 1' - 6 - | 2' - 1' - 7 - 2' - | 1' - - - 5 - 3 - | 2 - 5 - 7 - - . |""")])
piece("mus_victory_road", "Halle der Besten", 96, "B", "minor", "march", "1 6 4 5M 1 3 6 7 6 7 1 1 4 6 5M 5M", [
    (CHOIR, 4, 92, None, """5 - - 3 1 - 3 - | 6 - - 5 3 - 1 - | 4 - - 6 1' - 6 - | 5 - - - 2 - - . |
        5 - - 1' 3' - 1' - | 3' - - 7 5 - - - | 1' - 6 - 3 - 6 - | 7 - - - 4 - - . |"""),
    (HORN, 4, 98, SQ1, """3' - - 1' 6 - - - | 2' - - 7 4 - - - | 5 - 1' - 3' - 2' 1' | 5 - - - - - . . |
        6 - - 4 1' - - - | 3' - - 1' 6 - - - | 2' - - - #7 - - - | 5 - - - - - . . |""")])
piece("mus_gym", "Arenarhythmus", 126, "A", "major", "march", "1 1 4 5 6 4 2 5 4 5 3 6 2 4 5 5", [
    (TRUMPET, 4, 90, None, """1 . 1 1 3 - 5 - | 1' - 7 5 3 - - . | 4 . 4 6 1' - 6 - | 7 - 6 7 2' - - - |
        1' . 1' 7 6 - 3 - | 4 - 6 - 1' - 6 4 | 2 - 4 6 2' - 1' - | 7 - - 6 5 - - . |"""),
    (XYLO, 4, 100, SQ1, """6 - 1' - 4' - 3' 1' | 2' - 7 - 5 - 7 2' | 3' - 2' 7 5 - 7 - | 1' - - 7 6 - - - |
        4 - 6 2' 6 - 4 - | 1' - 6 4 6 - 1' - | 2' - - 1' 7 - 6 - | 7 - 2' - 5 - - . |""")])
piece("mus_b_tower", "Der Kampfbaum", 132, "G", "major", "party", "1 4 1 5 6 4 2 5 4 5 3 6 4 5 1 1", [
    (XYLO, 4, 100, None, """1' . 5 . 3 5 1' - | 6 . 4 . 1' - 6 - | 5 . 3 5 1' - 3' - | 2' - 7 - 5 - - . |
        3' . 1' . 6 1' 3' - | 4' - 3' 1' 6 - - . | 2' . 1' . 6 - 4 - | 5 6 7 1' 2' - - . |"""),
    (TRUMPET, 4, 84, SQ1, """4' - - 3' 1' - 6 - | 2' - - 1' 7 - 5 - | 3' - - 2' 7 - 5 - | 1' - 7 - 6 - - - |
        6 1' 4' 1' 6 - 1' - | 7 2' 4' 2' 7 - 2' - | 3' - 1' - 5 - 1' - | 1' - - - . . . . |""")])
piece("mus_cave_of_origin", "Salzkristall", 76, "D", "minor", "cave", "1 1 6 6 4 4 5M 5M 1 3 6 7 4 1 5M 1", [
    (GLOCK, 5, 80, None, """1 - 5 - 3' - 2' - | 1' - - - 5 - - - | 6 - 3 - 1' - - - | 3' - - - - - . . |
        4 - 6 - 1' - 6 - | 4' - - - 1' - - - | 2' - - - #7 - - - | 5 - - - - - . . |"""),
    (BELL, 4, 92, None, """5' - 3' - 1' - - - | 3' - 7 - 5 - - - | 1' - 3' - 6 - - - | 2' - - - 4 - - - |
        6 - 1' - 4' - - - | 3' - 1' - 5 - - - | 2' - 5 - #7 - - - | 1' - - - - - . . |""")])
piece("mus_rg_sevii_cave", "Mondgrotte", 88, "A", "minor", "cave", "1 4M 1 4M 6 7 1 1 3 4M 6 7 6 5M 1 1", [
    (FLUTE, 4, 86, None, """5 - 1' - 2' - 3' - | 1' - - #6 4 - - - | 5 - 3 - 5 - 1' - | #6 - - - - - . . |
        3' - - 1' 6 - - - | 2' - - 7 4 - - - | 1' - 5 - 3 - - - | 1' - - - - - . . |"""),
    (GLOCK, 5, 80, None, """5 - 7 - 3' - - - | 4' - 1' - #6 - - - | 3' - - 1' 6 - 1' - | 2' - - - 7 - - - |
        1' - 6 - 3 - 6 - | 5 - #7 - 2' - - - | 1' - - - 5 - 3 - | 1 - - - - - . . |""")])
piece("mus_sealed_chamber", "Der Waechterschrein", 68, "C", "minor", "shrine", "1 1 4 1 6 6 5M 5M 1 4 6 3 4 1 5M 1", [
    (CHOIR, 4, 92, None, """5 - - - 3 - - - | 1 - - - - - - - | 4 - - - 6 - - - | 5 - - - - - - - |
        6 - - - 1' - - - | 3' - - - - - - - | 2' - - - #7 - - - | 5 - - - - - . . |"""),
    (FLUTE, 4, 86, None, """1' - 5 - 3 - - 5 | 6 - - 4 1' - - - | 3' - - 1' 6 - - - | 7 - 5 - 3 - - - |
        4 - 6 - 1' - - 2' | 3' - 1' - 5 - - - | 2' - - - #7 - - - | 1' - - - - - . . |""")])

# ---------------------------------------------------------------- field
piece("mus_surf", "Wellenreiter", 138, "A", "major", "wave3", "1 3 4 1 2 5 3 6 4 5 1 6 2 5 1 1", [
    (FLUTE, 4, 92, None, """5 - 3 - 5 - | 7 - - 7 5 - | 6 - 1' - 6 - | 5 - - - - . |
        4 - 6 - 2' - | 2' - 1' - 7 - | 7 - - 5 3 - | 6 - - - - . |"""),
    (STRINGS, 4, 84, SQ1, """1' - 4' - 3' 1' | 2' - - 7 5 - | 3' - 1' - 5 - | 1' - - 7 6 - |
        6 - 4 - 2' - | 7 - 5 - 2' - | 1' - - - - - | 1' - - - . . |""")], beats=6)
piece("mus_cycling", "Rueckenwind", 152, "C", "major", "ride", "1 5 6 4 1 5 4 5 4 1 4 5 6 4 5 1", [
    (TRUMPET, 4, 84, None, """1' . 1' 7 1' - 5 - | 2' . 2' 1' 7 - 5 - | 1' . 1' 2' 3' - 1' - | 1' - 6 - 4 - - . |
        5 . 5 6 5 - 3 - | 5 . 5 7 2' - - . | 4' - 3' - 1' - 6 - | 7 - 1' - 2' - - . |"""),
    (FLUTE, 4, 96, SQ1, """4' - - 3' 1' - 4' - | 3' - - 1' 5 - - - | 6 - 1' - 6 - 4 - | 5 - 7 - 2' - - - |
        3' - 1' - 6 - 1' - | 4' - 1' - 6 - 1' - | 2' 1' 7 - 5 - 7 - | 1' - - - . . . . |""")])
piece("mus_underwater", "Unter dem Riff", 80, "Eb", "major", "deep3", "1 6 4 4 2 3 4 5 6 3 4 1 2 4 1 1", [
    (CHOIR, 4, 86, None, """3 - - - 5 - | 1' - - - - - | 6 - - - 4 - | 1' - - - - - |
        2' - - - 6 - | 7 - - - 5 - | 1' - - - 6 - | 7 - - - - - |"""),
    (WHISTLE, 4, 78, None, """3' - - - 1' - | 7 - - - 5 - | 6 - - - 4 - | 5 - - - - - |
        4 - - - 6 - | 1' - - - 6 - | 5 - - - - - | 3 - - - . . |""")], beats=6)

# ---------------------------------------------------------------- trainer encounters
piece("mus_encounter_male", "He, du da!", 140, "G", "major", "bounce", "1 1 4 5 1 6 4 5", [
    (XYLO, 4, 100, SQ1, """5 . 5 6 5 3 1 - | 3 . 5 . 1' - - . | 6 . 6 1' 6 4 1 - | 2 . 5 . 7 - - . |
        1' . 1' 7 5 3 5 - | 6 . 3 . 1' - - . | 4' . 3' 1' 6 - 4 - | 5 . 7 . 2' - 5 - |""")])
piece("mus_encounter_female", "Blumenkranz", 120, "D", "major", "latin", "1 6 2 5 1 6 4 5", [
    (FLUTE, 4, 96, None, """3 - 5 . 1' 7 5 . | 6 - 3 . 6 5 3 . | 4 - 6 . 2' 1' 6 . | 7 - 5 . 2 - - . |
        3' - 1' . 5 - 1' . | 6 - 1' . 3' - - . | 4' 3' 1' 6 4 - 6 . | 5 6 7 2' 5 - - . |""")])
piece("mus_encounter_girl", "Huepfspiel", 136, "F", "major", "bounce", "1 4 1 5 6 4 2 5", [
    (GLOCK, 5, 84, None, """1' 5 3 5 1' . 1' . | 6 4 1 4 6 . 6 . | 5 3 1 3 5 . 1' . | 7 5 2 5 7 . 5 . |
        3' 1' 6 1' 3' . 1' . | 4' 1' 6 1' 4' . 1' . | 2' 6 4 6 2' . 6 . | 7 . 2' . 5 - - . |""")])
piece("mus_encounter_cool", "Ass am Strand", 138, "E", "minor", "chase", "1 7 6 7 1 3 4 5M", [
    (TRUMPET, 4, 88, None, """1 . 1 3 4 . 5 - | 7 . 4 . 2 - 4 - | 3 . 3 6 1' - 6 - | 7 - 6 4 2 - - . |
        5 . 5 7 1' . 3' - | 3' - 7 - 5 - - . | 4' 3' 1' 6 4 - 6 - | 5 . 5 . #7 - - . |""")])
piece("mus_encounter_intense", "Heisser Sand", 160, "C", "minor", "chase", "1 1 6 5M 1 1 4 5M", [
    (TRUMPET, 4, 88, SQ1, """1' . 5 . 3 . 5 1' | 3' - 2' 1' 5 - - . | 6 . 3 . 1 . 3 6 | 5 - #7 - 2' - - . |
        1' 5 1' 3' 2' 1' 7 5 | 3 5 1' 5 3' - - . | 4' - 3' 1' 6 - 1' - | 2' . #7 . 5 - - . |""")])
piece("mus_encounter_hiker", "Schwere Stiefel", 104, "Bb", "major", "bounce", "1 5 1 5 4 1 5 1", [
    (HORN, 3, 104, None, """1 - 3 . 5 - 3 . | 2 - 5 . 7 - 5 . | 3 - 5 . 1' - 5 . | 5 4 2 . 5 - - . |
        6 - 4 . 1' - 6 . | 5 - 3 . 1 - 3 . | 2 . 4 . 5 . 7 . | 1' . 5 . 1 - - . |""")])
piece("mus_encounter_suspicious", "Seltsame Blicke", 100, "B", "minor", "sneak", "1 1 4 1 6 4 5M 5M", [
    (PIZZ, 4, 104, None, """1 . 3 . 5 . 3 . | 1 . #7, . 1 - - . | 4 . 6 . 1' . 6 . | 5 . 3 . 1 - - . |
        3 . 6 . 1' . 6 . | 4 . 1 . 6 - - . | 5 . 2 . #7, . 2 . | 5 - - - . . . . |""")])
piece("mus_encounter_swimmer", "Ab ins Wasser", 128, "C", "major", "latin", "1 4 5 1 6 4 5 5", [
    (WHISTLE, 4, 92, None, """5 - - 1' - - 3' - | 1' - - 6 - - 4 - | 5 - - 7 - - 2' - | 1' - - 5 - - 3 - |
        6 - - 1' - - 3' - | 4' - - 1' - - 6 - | 2' - - 7 - - 5 - | 7 - 2' - 5 - - . |""")], vol=64)
piece("mus_encounter_aqua", "Die Ebbe kommt", 126, "D", "minor", "sneak", "1 1 7 1 6 4 5M 5M", [
    (TUBA, 3, 110, SQ1, """1 - . 1 3 - 1 . | 5 - 4 3 1 - - . | 2 - . 2 4 - 7, . | 3 - 2 - 1 - - . |
        6 - . 6 1' - 6 . | 4 - 6 - 1' - - . | 2' - 1' - #7 - 5 - | 2 - 5 - #7 - - . |""")])
piece("mus_encounter_rich", "Feine Gesellschaft", 132, "Eb", "major", "waltz", "1 5 5 1 4 1 5 1", [
    (FLUTE, 5, 92, None, """5 - 3 - 1 - | 2 - - 4 7, - | 4 - 2 - 7, - | 1 - - 3 5 - |
        6 - 4 - 1' - | 5 - 3 - 1 - | 2 - 4 - 7, - | 1 - - - . . |""")], beats=6)
piece("mus_encounter_elite_four", "Vor den Besten", 112, "C", "minor", "march", "1 6 4 5M 1 3 6 5M", [
    (CHOIR, 4, 96, None, """1 - - - 5 - 3 - | 6 - - 5 3 - - - | 4 - - 6 1' - - - | 5 - - - #7 - - . |
        1' - - 7 5 - 3 - | 7 - - 5 3 - - - | 6 - - 1' 3' - - - | 2' - - - #7 - - . |""")])

# ---------------------------------------------------------------- battles
RUN = ("1 5M", "1 1 3 3 5 5 1' 1' 3' 3' 2' 2' 1' 1' 7 7 | 5 . 5 . #7 . #7 . 2' - - - - - . .")
HIT = ("6 5M", "6 . . 6 1' . 3' - | 2' . . #7 5 - - - ")
CALL = ("1 5", "1' . 5 . 3' . 1' . | 2' . 2' . 5 - - .")
piece("mus_vs_trainer", "Inselduell", 164, "D", "minor", "battle", "1 1 6 7 1 1 4 5M 3 7 6 4 6 7 5M 5M", [
    (TRUMPET, 4, 92, None, """1' - 5 1' 3' - 2' 1' | 5 - - 4 3 - 5 - | 6 - 3 6 1' - 3' - | 2' - 1' 7 4 - - - |
        1' - 5 1' 3' - 4' 3' | 5' - - 3' 1' - - - | 4' - 3' 1' 6 - 1' - | 2' - #7 - 5 - - . |"""),
    (HORN, 4, 100, SQ1, """3' - - 2' 7 - 5 - | 4' - - 2' 7 - - - | 3' - - 1' 6 - 3' - | 4' - 3' - 1' - 6 - |
        6 1' 3' 1' 6 - 3' - | 4' - 2' - 7 - 2' - | 5' - - 4' 2' - #7 - | 5 - #7 - 2' - - - |""")], intro=RUN, vol=88)
piece("mus_vs_gym_leader", "Arenaleiter von Haluna", 172, "E", "minor", "battle", "1 6 7 1 1 6 4 5M 6 7 1 3 4 6 5M 5M", [
    (TRUMPET, 4, 94, SQ1, """5' - - 3' 1' - 3' - | 6 1' 3' 1' 6 - - - | 7 2' 4' 2' 7 - 2' - | 3' - 2' - 1' - - - |
        5' - - 3' 1' - 5' - | 6' - 5' 3' 1' - 3' - | 4' - 1' - 6 - 4' - | 5' - - 4' 2' - #7 - |"""),
    (STRINGS, 4, 92, SQ1, """3' - - - 1' - 6 - | 4' - - - 2' - 7 - | 5' - 4' 3' 1' - 5 - | 7 - 3' - 5' - - - |
        6' - 4' - 1' - 4' - | 6' - 3' - 1' - 3' - | 5' - - - 2' - - - | #7 - 2' - 5' - - - |""")], intro=HIT, vol=88)
piece("mus_vs_rival", "Jonah gibt Gas", 156, "G", "major", "ride", "1 5 6 4 1 5 4 5 6 3 4 1 4 5 6 5", [
    (TRUMPET, 4, 90, None, """1' - 5 - 3' - 2' 1' | 2' - - 7 5 - - - | 3' - 1' - 6 - 1' 3' | 4' - 3' 1' 6 - - . |
        5' - 3' - 1' - 3' 5' | 5' - 4' 2' 7 - - - | 6 - 1' 4' 3' - 1' - | 2' - - 7 2' - - . |"""),
    (FLUTE, 4, 100, SQ1, """3' - - 1' 6 - 3' - | 3' - - 7 5 - - - | 4' - - 3' 1' - 6 - | 1' - 5 - 3' - - - |
        4' 3' 1' 6 4' - 1' - | 5' 4' 2' 7 5' - 2' - | 6' - 3' - 1' - 3' - | 2' - - - 7 - 5 - |""")], intro=CALL, vol=88)
piece("mus_vs_elite_four", "Die vier vom Gipfel", 176, "F", "minor", "boss", "1 1 6 4 1 3 6 5M 4 7 3 6 4 1 5M 5M", [
    (TRUMPET, 4, 92, None, """1' 5 1' 3' 5' - 3' - | 5' 3' 2' - 1' - - - | 3' 1' 6 1' 6' - 3' - | 4' - 1' - 6 - - - |
        5' 3' 1' 3' 5' - 1' - | 7 - 3' - 5' - 2' - | 1' - 3' - 6' - 5' 3' | 2' - - - #7 - 5 - |"""),
    (CHOIR, 4, 98, SQ1, """4' - - 1' 6 - 4' - | 2' - - 7 4 - 2' - | 5' - - 2' 7 - 5' - | 3' - - 1' 6 - 3' - |
        6' - 4' - 1' - 4' - | 5' - 3' - 1' - 3' - | 5' - 2' - #7 - 2' - | 5' - - - - - - . |""")], intro=HIT, vol=88)
piece("mus_vs_champion", "Champion der Inseln", 180, "C", "minor", "boss", "1 6 3 7 1 6 4 5M 6 7 3 1 4 6 5M 5M", [
    (TRUMPET, 4, 94, SQ1, """5 - 1' - 3' - - 2' | 1' - - 6 3 - 6 - | 7 - 3' - 5' - - 3' | 4' - - 2' 7 - - - |
        5' - 3' - 1' - - 3' | 6' - - 5' 3' - 1' - | 4' - 1' - 6 - 4' - | 5' - 4' 2' #7 - - - |"""),
    (HORN, 4, 104, SQ1, """3' - - - 6 - 1' 3' | 4' - - - 2' - 7 - | 3' - - 5' 3' - 7 - | 5' - - 3' 1' - - - |
        6 1' 4' 1' 6 - 4' - | 6 1' 3' 1' 6 - 3' - | 5' - - - 4' - 2' - | #7 - 2' - 5' - - - |""")], intro=RUN, vol=90)
piece("mus_vs_aqua_magma", "Kampf gegen die Ebbe", 150, "A", "minor", "boss", "1 1 4 4 1 1 6 5M 4 1 7 1 6 4 5M 5M", [
    (HORN, 4, 102, None, """1 . 1 3 4 3 1 . | 5 - - 3 1 - - - | 4 . 4 6 1' 6 4 . | 1' - - 6 4 - - - |
        1' . 1' 7 5 3 5 . | 3' - - 1' 5 - - - | 6 - 1' - 3' - 1' - | 2' - - #7 5 - - - |"""),
    (TRUMPET, 4, 90, SQ1, """6 - - 4 1' - 6 - | 5 - - 3 1' - - - | 7 - - 4 2' - 7 - | 3' - 2' - 1' - - - |
        3' - 1' - 6 - 3' - | 4' - 1' - 6 - 1' - | 2' - - - #7 - 2' - | 5 - - - #7 - - - |""")], intro=HIT, vol=88)
piece("mus_vs_aqua_magma_leader", "Sturmflut", 160, "F#", "minor", "boss", "1 1 6 5M 1 4 6 5M 4 4 1 1 6 7 5M 5M", [
    (TRUMPET, 4, 92, SQ1, """5' - 4' 3' 1' - - - | 5 - 1' - 3' - - 2' | 3' - 1' - 6 - - 1' | 2' - #7 - 5 - - - |
        5' - 4' 3' 1' - 5 - | 6 - 1' - 4' - - 3' | 6' - 5' 3' 1' - - - | 5' - 2' - #7 - - - |"""),
    (CHOIR, 4, 100, None, """4' - - - 1' - - - | 6 - 1' - 4' - 1' - | 5' - - - 3' - - - | 1' - - - 5 - - - |
        3' 1' 6 1' 3' - 6 - | 4' 2' 7 2' 4' - 7 - | 5' - - 4' 2' - - - | #7 - - - 2' - - - |""")], intro=RUN, vol=88)
piece("mus_vs_frontier_brain", "Die Baumherrin", 168, "G", "minor", "battle", "1 7 6 7 1 7 4 5M 3 7 6 3 4 1 5M 5M", [
    (XYLO, 4, 106, SQ1, """1' . 3' . 5' - 3' 1' | 4' - - 2' 7 - - - | 3' . 1' . 6 - 1' 3' | 2' - 4' - 7 - - - |
        5' . 3' . 1' - 3' 5' | 4' - 2' - 4' - 5' 4' | 6' - 4' 1' 4' - - - | 5' - - - #7 - 2' - |"""),
    (TRUMPET, 4, 92, None, """5' - - 3' 7 - - - | 4' - - 2' 7 - - - | 6' - - 3' 1' - - - | 5' - 3' - 7 - 3' - |
        4' - 1' - 6 - 1' - | 3' - 1' - 5 - 1' - | 2' - 5' - 2' - #7 - | 5 - - - - - . . |""")], intro=HIT, vol=88)

# ---------------------------------------------------------------- victories, evolution
piece("mus_victory_wild", "Gut gemacht", 138, "F", "major", "party", "1 4 5 1 1 4 5 1", [
    (TRUMPET, 4, 88, None, """3' - 1' 5 3 - 5 - | 6 - 1' - 4' - - . | 2' - 7 5 7 - 2' - | 3' - 2' - 1' - - . |
        5 - 1' 3' 5' - 3' - | 4' - 1' - 6 - - . | 5 7 2' 4' 2' - 7 - | 1' - - - . . . . |""")],
      intro=("1", "5 5 5 1' - - 3' -"))
piece("mus_victory_trainer", "Sieg am Strand", 144, "G", "major", "party", "1 6 4 5 1 6 2 5", [
    (TRUMPET, 4, 88, SQ1, """1' - 3' - 2' 1' 5 - | 6 - 1' - 3' - - . | 4' - 3' 1' 6 - 1' - | 2' - - 7 5 - - . |
        5' - 3' - 1' - 3' - | 1' - 6 - 3' - - . | 2' 1' 6 4 6 - 2' - | 7 - 2' - 5 - - . |""")],
      intro=("1", "5 . 5 1' . 1' 3' -"))
piece("mus_victory_gym_leader", "Ein neuer Orden", 152, "C", "major", "party", "4 5 3 6 4 5 1 1", [
    (TRUMPET, 4, 90, SQ1, """4' - 3' 1' 6 - - - | 2' - 1' 7 5 - - - | 3' - 5' - 3' - 7 - | 1' - - 3' 1' - - - |
        6 - 1' - 4' - 6' - | 5' - 4' 2' 7 - 2' - | 3' - 5' - 3' - 1' - | 1' - - - . . . . |""")],
      intro=("1 5", "1' . 1' . 1' 3' 5' - | 4' . 4' . 2' - - ."))
piece("mus_victory_aqua_magma", "Die Ebbe zieht ab", 126, "D", "major", "party", "6 4 1 5 6 4 5 1", [
    (HORN, 4, 100, SQ1, """3' - - 1' 6 - - - | 4' - - 1' 6 - - - | 5' - - 3' 1' - - - | 2' - - 7 5 - - - |
        6 1' 3' - 1' - 6 - | 6 1' 4' - 1' - 6 - | 7 2' 5' - 4' - 2' - | 1' - - - . . . . |""")],
      intro=("1", "1 . 3 . 5 1' - -"))
piece("mus_victory_league", "Champion!", 132, "D", "major", "march", "1 5 6 3 4 1 2 5 1 5 6 3 4 5 1 1", [
    (HORN, 4, 100, None, """3' - - 2' 1' - 5 - | 2' - - 1' 7 - 5 - | 1' - - 7 6 - 3 - | 7 - - - 5 - - - |
        6 - 1' - 4' - 3' 1' | 3' - - 1' 5 - - - | 4' - 2' - 6 - 2' - | 2' - - - 7 - - - |"""),
    (TRUMPET, 4, 92, SQ1, """5' - - 3' 1' - 3' - | 5' - - 2' 7 - 2' - | 3' - - 1' 6 - 1' - | 7 - 3' - 5' - - - |
        6' - 4' - 1' - 4' - | 5' - 2' - 7 - 2' - | 1' - - - 3' - 5' - | 1' - - - . . . . |""")],
      intro=("1 5", "5 - 5 5 1' - - - | 2' - 2' 2' 5' - - -"), vol=88)
piece("mus_caught", "Neuer Freund", 120, "F", "major", "island", "1 4 2 5 1 4 5 1", [
    (XYLO, 4, 102, SQ1, """1' - 3' 1' 5 - - . | 1' - 4' 1' 6 - - . | 2' - 4' 2' 6 - - . | 7 - 2' - 5 - - . |
        1' 3' 5' - 3' - 1' - | 6 1' 4' - 1' - 6 - | 7 2' 5' - 4' 2' 7 - | 1' - - - . . . . |""")])
piece("mus_evolution_intro", "Es beginnt", 120, "C", "major", "soft", "1", [
    (GLOCK, 5, 92, None, """1 3 5 1' 3' - - . |""")], loop=False)
piece("mus_evolution", "Verwandlung", 132, "C", "major", "glow", "1 2M 1 2M 6 4 5 5", [
    (GLOCK, 4, 88, None, """1' 5 3 5 1' 5 3' 5 | 2' 6 #4 6 2' 6 #4' 6 | 3' 1' 5 1' 3' 1' 5' 1' | 2' 6 #4 6 2' 6 #4' 6 |
        3' 1' 6 1' 3' 1' 6' 1' | 4' 1' 6 1' 4' 1' 6' 1' | 5' 2' 7 2' 5' 2' 7 2' | 7 2' 5 7 2' 5' 4' 2' |""")])

# ---------------------------------------------------------------- fanfares (max_frames: sFanfares in src/sound.c)
piece("mus_evolved", "Herzlichen Glueckwunsch", 146, "C", "major", "fan", "1 1", [
    (TRUMPET, 4, 100, SQ1, "5 . 5 1' . 1' 3' . | 5' - - - - - . . |")], loop=False, vol=90, max_frames=220)
piece("mus_level_up", "Level geschafft", 200, "G", "major", "fan", "1", [
    (TRUMPET, 4, 100, SQ1, "3 5 1' 5 3' - - - |")], loop=False, vol=90, max_frames=80)
# Found and received things: low plucked harp over a guitar chord, nothing above Bb4 (466 Hz), no square waves.
piece("mus_obtain_item", "Fund am Strand", 150, "F", "major", "warm", "1", [
    (HARP, 3, 100, None, "1 5 1' 3' - - - . |")], loop=False, vol=112, max_frames=110)
piece("mus_obtain_tmhm", "Neue Technik", 150, "D", "major", "warm", "1", [
    (HARP, 3, 100, None, "1 3 5 6 1' - - . |")], loop=False, vol=112, max_frames=110)
piece("mus_heal", "Wieder munter", 190, "F", "major", "soft", "1 1", [
    (GLOCK, 5, 96, None, "1 - 5 - 3 - 1' - | 5' - - - - - . . |")], loop=False, vol=90, max_frames=160)
piece("mus_obtain_badge", "Inselorden", 133, "Bb", "major", "fan", "1 4/5 1", [
    (TRUMPET, 4, 104, SQ1, "5 . 5 5 1' - 3' - | 4' - 3' 1' 2' - - - | 3' 1' 3' 5' - - - - |")],
      loop=False, vol=90, max_frames=340)
piece("mus_move_deleted", "Vergessen", 166, "C", "major", "soft", "1 5", [
    (XYLO, 4, 104, None, "5 . 3 . 1' . 3 . | 2 - 7 - 5 - - . |")], loop=False, vol=90, max_frames=180)
piece("mus_obtain_berry", "Frisch gepflueckt", 160, "G", "major", "warm", "1", [
    (HARP, 3, 100, None, "3 5 1' - - - . . |")], loop=False, vol=112, max_frames=100)
piece("mus_rg_obtain_key_item", "Besonderer Fund", 170, "Bb", "major", "warm", "1/4 1", [
    (HARP, 3, 100, None, "5, 1 3 . 4 6 1' . | 5 - - - - . . . |")], loop=False, vol=112, max_frames=170)
piece("mus_too_bad", "Schade", 186, "A", "minor", "soft", "1 1", [
    (HORN, 4, 104, None, "5 - 4 - 3 - 2 - | 1 - - - - - . . |")], loop=False, vol=90, max_frames=160)
piece("mus_obtain_b_points", "Baumpunkte", 142, "C", "major", "fan", "1 4 5/1", [
    (TRUMPET, 4, 100, SQ1, "1' 3' 5' . 3' . 1' . | 4' . 1' . 6 1' 4' . | 5' . 4' 2' 1' - - - |")],
      loop=False, vol=90, max_frames=313)
piece("mus_obtain_symbol", "Zeichen des Baums", 140, "Eb", "major", "fan", "1 5 1", [
    (TRUMPET, 4, 104, SQ1, "5 - 5 1' - - 3' - | 2' - 2' 2' 4' - - - | 3' - 5' - - - - - |")],
      loop=False, vol=90, max_frames=318)


# ================================================================ builder
def degree(p, tok, octave):
    """Scale degree -> MIDI note."""
    m = re.fullmatch(r"([#b]?)([1-7])('*)(,*)", tok)
    assert m, (p["song"], tok)
    v = NOTE[p["key"]] + (octave + 1) * 12 + SCALE[p["mode"]][int(m.group(2)) - 1]
    return v + {"#": 1, "b": -1, "": 0}[m.group(1)] + 12 * (len(m.group(3)) - len(m.group(4)))


def chord(p, name):
    """'5M' -> pitch classes (root, third, fifth)."""
    d = int(name[0]) - 1
    s = SCALE[p["mode"]]
    r, t, f = (NOTE[p["key"]] + s[(d + k) % 7] for k in (0, 2, 4))
    if name[1:] == "M":
        t, f = r + 4, r + 7
    return r % 12, t % 12, f % 12


def stacked(pcs, octave):
    out, low = [], (octave + 1) * 12
    for pc in pcs:
        v = low + (pc - low) % 12
        out.append(v)
        low = v + 1
    return out


def fit(v, inst):
    lo, hi = RANGE[inst]
    while v < lo:
        v += 12
    while v > hi:
        v -= 12
    return v


def bars(text):
    return [b.split() for b in text.split("|") if b.strip()]


def steps(tokens):
    """[position, token, length] of every note, without rests and holds."""
    out = []
    for i, tok in enumerate(tokens):
        if tok == "-":
            if out and out[-1][0] + out[-1][2] == i:
                out[-1][2] += 1
        elif tok != ".":
            out.append([i, tok, 1])
    return out


def build(p):
    s = Song(p["bpm"])
    bar = p["beats"] * E
    st = STYLE[p["style"]]
    channels = {}
    warn = []

    def channel(tag, inst, volume, pan=64):
        if (tag, inst) not in channels:
            ch = [c for c in range(16) if c != 9][len(channels)]
            channels[(tag, inst)] = ch
            s.setup(ch, inst, volume, pan)
        return channels[(tag, inst)]

    def chord_at(prog, i, frac):
        halves = prog[i].split("/")
        return chord(p, halves[min(len(halves) - 1, int(frac * len(halves)))])

    def melody(t0, prog, part):
        inst, octave, volume, harm, text = part
        ch = channel("lead", inst, volume, 70)
        bb = bars(text)
        for i, tokens in enumerate(bb):
            step = bar // len(tokens)
            assert step * len(tokens) == bar, (p["song"], tokens)
            for pos, tok, ln in steps(tokens):
                v = degree(p, tok, octave)
                pcs = chord_at(prog, i, pos / len(tokens))
                # a long or accented note has to belong to the chord
                seventh = prog[i][0] == "5" and tok[0] == "4"   # 4 over the chord on 5 is fine
                if v % 12 not in pcs and not seventh and (ln * step >= 3 * E or (pos == 0 and ln * step > E)):
                    warn.append(f"bar {i + 1}: {tok} is not in chord {prog[i]}")
                lo, hi = RANGE[inst]
                if not lo <= v <= hi:
                    warn.append(f"bar {i + 1}: {tok} = {v} outside {lo}-{hi}")
                accent = 104 if pos == 0 else 98 if pos * 2 == len(tokens) else 92
                # staccato for single steps, full length otherwise
                length = ln * step if ln > 1 else max(step * 3 // 4, 3)
                s.note(ch, t0 + i * bar + pos * step, v, length, accent)
                if harm:   # second voice: the next chord tone at least a third below
                    h = next(x for x in range(v - 3, v - 16, -1) if x % 12 in pcs)
                    s.note(channel("harm", harm, 50, 54), t0 + i * bar + pos * step, fit(h, harm), length, 78)
        return len(bb)

    def comp(t0, i, prog, last):
        for part, (inst, octave, volume, vel, pat) in enumerate(st["comp"]):
            ch = channel(f"comp{part}", inst, volume, (44, 86, 54)[part])
            names = prog[i].split("/")
            for half, name in enumerate(names):
                a, b, c = stacked(chord(p, name), octave)
                tones = {"a": [a], "b": [b], "c": [c], "A": [a + 12], "B": [b + 12], "C": [c + 12], "X": [a, b, c]}
                start, length = t0 + half * bar // len(names), bar // len(names)
                if pat == "chord":   # fanfares: one held chord (two notes, the lead has the third)
                    for v in (a, c):
                        s.note(ch, start, fit(v, inst), length * 3 // 4 if last else length, vel)
                    continue
                step = bar // len(pat)
                for pos, tok, ln in steps(list(pat)):
                    if pos * step >= length:
                        break
                    for v in tones[tok]:
                        s.note(ch, start + pos * step, fit(v, inst), min(ln * step, length - pos * step), vel)
        if st["bass"]:
            r, _, f = chord(p, prog[i].split("/")[0])
            root = 28 + (r - 28) % 12
            fifth = root + (f - r) % 12
            ch = channel("bass", BASS, 96)
            step = bar // len(st["bass"])
            for pos, tok, ln in steps(list(st["bass"])):
                v = {"R": root, "5": fifth, "O": root + 12}[tok]
                s.note(ch, t0 + pos * step, v, ln * step if ln > 1 else step - 1, 100 if pos == 0 else 86)

    def drums(t0, i, fill, crash):
        if not st["drums"]:
            return
        if "drums" not in channels:
            channels["drums"] = 9
            s.setup(9, 0, 84)
        loud = p["style"] in ("battle", "boss", "chase", "ride", "march", "party")
        for line in st["drums"]:
            step = bar // len(line)
            for pos, c in enumerate(line):
                if c == "." or (fill and pos * 2 >= len(line)):
                    continue
                key = DRUM[c]
                s.note(9, t0 + pos * step, key, step, DRUM_VEL[key] if pos % 2 == 0 else DRUM_VEL[key] * 3 // 4)
        if fill:   # last half bar of every eight
            hits = ([(0, SNARE), (2, SNARE), (3, SNARE), (4, KICK), (6, SNARE), (7, SNARE)] if loud
                    else [(0, CONGA_HI), (2, CONGA_HI), (4, CONGA_LO), (6, CONGA_LO)])
            for k, key in hits:
                s.note(9, t0 + bar // 2 + k * (bar // 16), key, E // 2, 62 + 4 * k)
        if crash and loud:
            s.note(9, t0, CRASH, 2 * E, 72)

    start = 0
    if p["intro"]:
        prog = p["intro"][0].split()
        first = p["parts"][0]
        count = melody(0, prog, (first[0], first[1], first[2], SQ1, p["intro"][1]))
        assert count == len(prog), p["song"]
        timp = channel("timp", TIMP, 92)
        for i in range(count):
            r = chord(p, prog[i])[0]
            for k in range(8):
                s.note(timp, start + k * bar // 8, 36 + (r - 36) % 12, bar // 8, 62 + 5 * k)
            start += bar
    if p["loop"]:
        s.marker(start, "[")
    i = 0
    for part in p["parts"]:
        i += melody(start + i * bar, p["prog"][i:], part)
    assert i == len(p["prog"]), (p["song"], i, len(p["prog"]))
    for k in range(i):
        comp(start + k * bar, k, p["prog"], k == i - 1)
        drums(start + k * bar, k, k % 8 == 7, k % 8 == 0)
    end = start + i * bar
    if p["loop"]:
        s.marker(end, "]")
    assert len(channels) <= 10, (p["song"], len(channels))   # tracks of the BGM player
    frames = round(end / 24 * 60 / p["bpm"] * 59.73)
    if p["max_frames"] and frames > p["max_frames"]:
        warn.append(f"{frames} frames, the game waits only {p['max_frames']}")
    return s, warn, frames


def main():
    check = "--check" in sys.argv
    cfg_path = os.path.join(MIDI_DIR, "midi.cfg")
    with open(cfg_path) as f:
        cfg = f.read()
    total = 0
    checks = []   # for tools/haluna_test/autotest_music.c
    for p in P:
        s, warn, frames = build(p)
        total += len(warn)
        print(f"{p['song']:<28} {p['title']:<26} {frames / 59.73:5.1f} s {len(p['prog']):3} bars")
        for w in warn:
            print("    !!", w)
        checks.append(f"    {{ {p['song'].upper()}, {frames}, {'TRUE' if p['loop'] else 'FALSE'} }},\n")
        if check:
            continue
        s.save(os.path.join(MIDI_DIR, p["song"] + ".mid"))
        prio = " -P5" if p["max_frames"] else " -P1" if p["song"].startswith("mus_vs_") else ""
        line = f"{p['song'] + '.mid:':<31}-E -R50 -G_haluna -V{p['vol']:03d}{prio}"
        cfg, count = re.subn(rf"(?m)^{p['song']}\.mid:.*$", line, cfg)
        assert count == 1, p["song"]
    if not check:
        with open(cfg_path, "w") as f:
            f.write(cfg)
        os.makedirs(os.path.join(ROOT, "build"), exist_ok=True)
        with open(os.path.join(ROOT, "build", "music_check.h"), "w") as f:
            f.write("".join(checks))
    print(len(P), "pieces,", total, "warnings")
    return total


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
