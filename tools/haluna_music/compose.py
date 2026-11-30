#!/usr/bin/env python3
"""
Original music for the Haluna-Archipel (Pokemon Legenden ALOLA).

Three pieces are written here note by note and saved as MIDI files that the
build turns into GBA music with mid2agb:

  mus_haluna_town     "Muschelbucht"   - relaxed island village (xylophone, nylon guitar, flute)
  mus_haluna_route    "Inselpfade"     - bright travelling theme (flute, strings, guitar)
  mus_haluna_vs_wild  "Wilde Begegnung" - fast wild battle theme (square leads, strings, brass)

The script also registers the songs (midi.cfg, song_table.inc, songs.h) if they
are missing. Run from the repository root:  python3 tools/haluna_music/compose.py
"""
import os
import re
import struct

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MIDI_DIR = os.path.join(ROOT, "sound", "songs", "midi")
TPQ = 24            # ticks per quarter note
E = TPQ // 2        # one eighth note

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6,
        "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}

KICK, SNARE, CLAP, HAT, OPEN_HAT, TAMB, CRASH, CONGA_HI, CONGA_LO = 36, 38, 39, 42, 46, 54, 57, 62, 64


def n(name):
    """'A5' -> MIDI note number (C4 = 60)."""
    m = re.fullmatch(r"([A-G][#b]?)(-?\d)", name)
    return NOTE[m.group(1)] + (int(m.group(2)) + 1) * 12


CHORDS = {   # root, third, fifth (pitch classes)
    "C": "C E G", "Dm": "D F A", "Em": "E G B", "F": "F A C", "G": "G B D", "Am": "A C E",
    "Bb": "Bb D F", "Gm": "G Bb D", "D": "D F# A", "A": "A C# E", "Bm": "B D F#", "E": "E G# B",
}


def chord_notes(ch, octave):
    names = CHORDS[ch].split()
    out, last = [], -1
    for nm in names:
        v = n(f"{nm}{octave}")
        while v <= last:
            v += 12
        out.append(v)
        last = v
    return out


class Song:
    def __init__(self, tempo):
        self.events = []      # (tick, order, bytes)
        self.tempo = tempo

    def ev(self, tick, data, order=1):
        self.events.append((tick, order, bytes(data)))

    def setup(self, ch, program, volume, pan=64):
        self.ev(0, [0xC0 | ch, program], 0)
        self.ev(0, [0xB0 | ch, 7, volume], 0)
        self.ev(0, [0xB0 | ch, 10, pan], 0)

    def note(self, ch, tick, pitch, length, vel=100):
        self.ev(tick, [0x90 | ch, pitch, vel], 2)
        self.ev(tick + max(1, length - 1), [0x80 | ch, pitch, 0], 0)

    def melody(self, ch, start, bars, vel=100):
        """bars: list of bars, each a list of (note or 'r', length in eighths)."""
        t = start
        for bar in bars:
            for name, ln in bar:
                if name != "r":
                    self.note(ch, t, n(name), ln * E, vel)
                t += ln * E
        return t

    def marker(self, tick, text):
        self.ev(tick, [0xFF, 0x06, len(text)] + list(text.encode()), 0)

    def save(self, path):
        evs = sorted(self.events, key=lambda e: (e[0], e[1]))
        out = bytearray()
        mpq = 60000000 // self.tempo
        out += b"\x00\xFF\x51\x03" + mpq.to_bytes(3, "big")
        last = 0
        for tick, _, data in evs:
            out += vlq(tick - last) + data
            last = tick
        out += b"\x00\xFF\x2F\x00"
        with open(path, "wb") as f:
            f.write(b"MThd" + struct.pack(">IHHH", 6, 0, 1, TPQ))
            f.write(b"MTrk" + struct.pack(">I", len(out)) + out)


def vlq(v):
    b = [v & 0x7F]
    v >>= 7
    while v:
        b.append((v & 0x7F) | 0x80)
        v >>= 7
    return bytes(reversed(b))


def parse(text):
    """'A5:2 C6:2 r:1 | ...' -> list of bars."""
    bars = []
    for bar in text.split("|"):
        items = []
        for tok in bar.split():
            name, ln = tok.split(":")
            items.append((name, int(ln)))
        if items:
            assert sum(l for _, l in items) == 8, (bar, sum(l for _, l in items))
            bars.append(items)
    return bars


# --------------------------------------------------------------------------
# 1) Muschelbucht - island village, 100 BPM, F major
# --------------------------------------------------------------------------
def town():
    s = Song(100)
    XYLO, GUITAR, BASS, FLUTE, DRUMS = 0, 1, 2, 3, 9
    s.setup(XYLO, 13, 100, 70)
    s.setup(GUITAR, 24, 80, 50)
    s.setup(BASS, 35, 100, 64)
    s.setup(FLUTE, 73, 76, 80)
    s.setup(DRUMS, 0, 84, 64)
    prog = "F Dm Bb C F Am Bb/C F Bb C Am Dm Gm C F F".split()
    mel = parse("""
        A5:2 C6:2 A5:1 G5:1 F5:2 | D5:2 F5:2 A5:3 r:1 | Bb5:2 A5:1 G5:1 F5:2 D5:2 | E5:2 G5:2 C6:4 |
        A5:2 C6:2 D6:1 C6:1 A5:2 | C6:2 A5:2 E5:4 | D5:2 F5:2 E5:2 G5:2 | F5:6 r:2 |
        D6:2 C6:1 Bb5:1 A5:2 F5:2 | G5:2 A5:1 Bb5:1 C6:4 | E6:2 D6:1 C6:1 A5:2 E5:2 | F5:2 A5:2 D6:4 |
        Bb5:2 A5:1 G5:1 D5:2 G5:2 | E5:2 G5:2 Bb5:2 C6:2 | A5:3 G5:1 F5:2 C5:2 | F5:4 r:4 |""")
    flute = parse("""
        r:8 | r:8 | r:8 | r:8 | r:8 | r:8 | r:8 | r:8 |
        F5:4 D5:4 | E5:4 G5:4 | C6:4 A5:4 | A5:8 | D5:4 Bb4:4 | C5:4 E5:4 | F5:4 A5:4 | C6:8 |""")
    s.marker(0, "[")
    s.melody(XYLO, 0, mel, 104)
    s.melody(FLUTE, 0, flute, 80)
    bar = 8 * E
    for i, ch in enumerate(prog):
        t0 = i * bar
        parts = ch.split("/")
        for k, part in enumerate(parts):
            half = bar // len(parts)
            ts = t0 + k * half
            notes = chord_notes(part, 4)
            root = n(CHORDS[part].split()[0] + "2")
            fifth = root + 7
            # ukulele-style off-beat strums
            for pos in range(0, half, E):
                if (pos // E) % 2 == 1:
                    for v in notes:
                        s.note(GUITAR, ts + pos, v, E, 70)
            # bass: root, fifth, root
            if len(parts) == 1:
                s.note(BASS, ts, root, 3 * E, 110)
                s.note(BASS, ts + 3 * E, fifth, E, 90)
                s.note(BASS, ts + 4 * E, root + 12, 2 * E, 95)
                s.note(BASS, ts + 6 * E, fifth, 2 * E, 90)
            else:
                s.note(BASS, ts, root, 3 * E, 110)
                s.note(BASS, ts + 3 * E, fifth, E, 90)
        # light island percussion
        for b in range(8):
            t = t0 + b * E
            if b in (0, 4):
                s.note(DRUMS, t, KICK, E, 96)
            if b in (2, 6):
                s.note(DRUMS, t, CONGA_LO, E, 80)
            if b in (3, 7):
                s.note(DRUMS, t, CONGA_HI, E, 70)
            s.note(DRUMS, t, TAMB, E, 44 if b % 2 else 60)
    s.marker(len(prog) * bar, "]")
    return s


# --------------------------------------------------------------------------
# 2) Inselpfade - route theme, 132 BPM, D major
# --------------------------------------------------------------------------
def route():
    s = Song(132)
    FLUTE, STRINGS, GUITAR, BASS, HORN, DRUMS = 0, 1, 2, 3, 4, 9
    s.setup(FLUTE, 73, 100, 72)
    s.setup(STRINGS, 48, 62, 56)
    s.setup(GUITAR, 24, 76, 40)
    s.setup(BASS, 35, 100, 64)
    s.setup(HORN, 60, 70, 90)
    s.setup(DRUMS, 0, 90, 64)
    prog = "D A Bm G D A G A Bm G D A Bm G Em A".split()
    mel = parse("""
        F#5:2 A5:2 D6:3 C#6:1 | B5:2 A5:2 E5:4 | F#5:2 B5:2 D6:2 C#6:1 B5:1 | A5:2 G5:2 D5:4 |
        F#5:2 A5:2 D6:2 E6:2 | F#6:2 E6:1 D6:1 C#6:4 | B5:2 D6:2 G5:2 B5:2 | A5:6 r:2 |
        D6:2 C#6:1 B5:1 F#5:4 | G5:2 B5:2 D6:4 | A5:2 F#5:1 A5:1 D6:2 F#6:2 | E6:4 C#6:4 |
        B5:2 D6:2 F#6:3 E6:1 | D6:2 B5:2 G5:4 | E5:2 G5:2 B5:2 D6:2 | C#6:2 E6:2 A6:4 |""")
    horn = parse("""
        r:8 | r:8 | r:8 | r:8 | r:8 | r:8 | r:8 | r:8 |
        F#4:8 | D4:8 | A4:8 | C#5:8 | D5:8 | B4:8 | G4:8 | A4:8 |""")
    s.marker(0, "[")
    s.melody(FLUTE, 0, mel, 108)
    s.melody(HORN, 0, horn, 78)
    bar = 8 * E
    for i, ch in enumerate(prog):
        t0 = i * bar
        notes = chord_notes(ch, 4)
        for v in notes:
            s.note(STRINGS, t0, v, bar, 64)
        arp = [notes[0], notes[1], notes[2], notes[1] + 0, notes[0] + 12, notes[2], notes[1], notes[2]]
        for b, v in enumerate(arp):
            s.note(GUITAR, t0 + b * E, v, E, 68)
        root = n(CHORDS[ch].split()[0] + "2")
        for b in range(8):
            s.note(BASS, t0 + b * E, root + (12 if b in (3, 7) else 0) + (7 if b == 6 else 0), E, 100 if b % 2 == 0 else 84)
        for b in range(8):
            t = t0 + b * E
            if b in (0, 4):
                s.note(DRUMS, t, KICK, E, 100)
            if b in (2, 6):
                s.note(DRUMS, t, SNARE, E, 84)
            s.note(DRUMS, t, HAT, E, 52 if b % 2 else 66)
        if i in (0, 8):
            s.note(DRUMS, t0, CRASH, 2 * E, 80)
    s.marker(len(prog) * bar, "]")
    return s


# --------------------------------------------------------------------------
# 3) Wilde Begegnung - wild battle, 168 BPM, A minor
# --------------------------------------------------------------------------
def vs_wild():
    s = Song(168)
    LEAD, HARM, BASS, STRINGS, BRASS, TIMP, DRUMS = 0, 1, 2, 3, 4, 5, 9
    s.setup(LEAD, 80, 92, 64)
    s.setup(HARM, 81, 70, 64)
    s.setup(BASS, 33, 110, 64)
    s.setup(STRINGS, 48, 64, 50)
    s.setup(BRASS, 56, 78, 78)
    s.setup(TIMP, 47, 90, 64)
    s.setup(DRUMS, 0, 96, 64)
    bar = 8 * E
    # intro: two bars of rising brass stabs over a timpani roll
    intro = parse("E5:1 r:1 E5:1 r:1 F5:1 r:1 F5:1 F#5:1 | G5:1 r:1 G#5:1 r:1 A5:4 |")
    s.melody(BRASS, 0, intro, 110)
    for b in range(16):
        s.note(TIMP, b * E, n("A2") if b < 12 else n("E2"), E, 70 + b * 3)
    s.note(DRUMS, 2 * bar - 2 * E, SNARE, E, 100)
    s.note(DRUMS, 2 * bar - E, SNARE, E, 110)
    start = 2 * bar
    s.marker(start, "[")
    prog = "Am Am F G Am Am F E Dm Dm Am Am F G E E".split()
    mel = parse("""
        A5:1 C6:1 E6:1 A6:1 G6:1 E6:1 C6:1 E6:1 | A5:2 A5:1 B5:1 C6:2 E6:2 | F6:2 E6:1 D6:1 C6:2 A5:2 | B5:2 D6:2 G6:4 |
        A6:1 G6:1 E6:1 C6:1 D6:1 E6:1 C6:1 A5:1 | E6:4 A5:4 | F5:1 A5:1 C6:1 F6:1 E6:2 C6:2 | B5:2 G#5:2 E5:2 G#5:2 |
        D6:2 F6:2 A6:2 F6:2 | E6:1 F6:1 E6:1 D6:1 A5:4 | C6:2 E6:2 A6:2 G6:1 E6:1 | A6:6 r:2 |
        A6:2 G6:1 F6:1 E6:2 C6:2 | D6:2 E6:1 F6:1 G6:4 | G#6:2 F6:1 E6:1 D6:2 B5:2 | E6:4 G#5:2 B5:2 |""")
    s.melody(LEAD, start, mel, 112)
    for i, ch in enumerate(prog):
        t0 = start + i * bar
        notes = chord_notes(ch, 4)
        for v in notes:
            s.note(STRINGS, t0, v, bar, 70)
        for q in range(4):
            s.note(HARM, t0 + q * 2 * E, notes[1], 2 * E, 64)
        root = n(CHORDS[ch].split()[0] + "2")
        for b in range(8):
            s.note(BASS, t0 + b * E, root + (12 if b % 2 else 0), E, 112 if b % 2 == 0 else 92)
        if i % 4 == 3:
            s.note(BRASS, t0 + 4 * E, notes[0] + 12, 2 * E, 96)
            s.note(BRASS, t0 + 6 * E, notes[2] + 12, 2 * E, 100)
        for b in range(8):
            t = t0 + b * E
            if b % 2 == 0:
                s.note(DRUMS, t, KICK, E, 104)
            if b in (2, 6):
                s.note(DRUMS, t, SNARE, E, 96)
            s.note(DRUMS, t, HAT, E, 60)
        if i % 8 == 0:
            s.note(DRUMS, t0, CRASH, 2 * E, 90)
    s.marker(start + len(prog) * bar, "]")
    return s


SONGS = [
    # file name, builder, voicegroup, volume
    ("mus_haluna_town", town, "_dewford", 80),
    ("mus_haluna_route", route, "_dewford", 84),
    ("mus_haluna_vs_wild", vs_wild, "_vs_wild", 86),
]


def register():
    cfg = os.path.join(MIDI_DIR, "midi.cfg")
    table = os.path.join(ROOT, "sound", "song_table.inc")
    header = os.path.join(ROOT, "include", "constants", "songs.h")
    with open(cfg) as f:
        cfg_text = f.read()
    with open(table) as f:
        table_text = f.read()
    with open(header) as f:
        header_text = f.read()
    ids = [int(x) for x in re.findall(r"#define \w+\s+(\d+)", header_text)]
    next_id = max(i for i in ids if i < 0x7FFF) + 1
    for name, _, group, vol in SONGS:
        if f"{name}.mid:" not in cfg_text:
            cfg_text = cfg_text.rstrip("\n") + f"\n{name + '.mid:':<31}-E -R50 -G{group} -V{vol:03d}\n"
        if f"song {name}," not in table_text:
            anchor = "\tsong ph_nurse_solo, MUSIC_PLAYER_SE2, 2\n"
            assert anchor in table_text
            last = table_text.rindex("\tsong ")
            line_end = table_text.index("\n", last) + 1
            table_text = table_text[:line_end] + f"\tsong {name}, MUSIC_PLAYER_BGM, 0\n" + table_text[line_end:]
        const = name.upper()
        if f"#define {const} " not in header_text:
            anchor = "#define PH_NURSE_SOLO"
            line_end = header_text.index("\n", header_text.index(anchor)) + 1
            header_text = (header_text[:line_end]
                           + f"#define {const:<27} {next_id} // Pokemon Legenden ALOLA (tools/haluna_music)\n"
                           + header_text[line_end:])
            next_id += 1
    with open(cfg, "w") as f:
        f.write(cfg_text)
    with open(table, "w") as f:
        f.write(table_text)
    with open(header, "w") as f:
        f.write(header_text)


if __name__ == "__main__":
    for name, build, _, _ in SONGS:
        build().save(os.path.join(MIDI_DIR, name + ".mid"))
        print("wrote", name + ".mid")
    register()
