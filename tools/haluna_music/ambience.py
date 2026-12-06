#!/usr/bin/env python3
"""
Ambient sounds ("Umgebungsgeraeusche") for Pokemon Legenden Haluna, all original.

Every few seconds src/haluna_ambience.c plays a quiet sound that fits the place:

  waves    sea routes, beaches and harbor towns   (soft surf swell)
  wind     desert, sky path, summit               (gusts)
  birds    forests and palm groves                (two or three chirps)
  bubbles  volcano                                (lava pops and a low rumble)
  drips    caves and ruins                        (water drops with an echo)

This script makes the samples (sound/direct_sound_samples/haluna_amb_*.wav), the voicegroup
sound/voicegroups/haluna_ambience.inc, one song per sound (SE_HALUNA_AMB_*, music player SE3)
and the map table src/data/haluna_ambience_maps.h, and registers what is missing.
Run from the repository root:
    python3 tools/haluna_music/ambience.py
"""
import math
import os
import random
import sys
import wave

sys.path.insert(0, os.path.dirname(__file__))
from compose import MIDI_DIR, ROOT, Song  # noqa: E402
from voice import add_once  # noqa: E402
import re  # noqa: E402

RATE = 13379
SOUNDS = ["waves", "wind", "birds", "bubbles", "drips"]

# which outdoor maps sound like what (indoor maps stay quiet)
MAP_SOUNDS = {
    "waves": ["Route1", "Route2", "Route4", "Route6", "Route8", "Route9", "Route10", "Route11", "Route12",
              "Muschelbucht", "Glasstrand", "Korallenriff", "Sternenatoll", "Perlendorf", "Sternhafen",
              "Thermalstadt", "Sturmfels"],
    "wind": ["Route7", "Duenenposten", "Himmelspfad", "Gipfelliga"],
    "birds": ["Route5", "Palmenhain", "Lianendorf", "Fallhoehe", "Urzeitwald", "Bluetenhain"],
    "bubbles": ["Route3", "Aschental", "Glutkrater"],
    "drips": ["Salzhoehle", "Salzhoehle_Kristallkammer", "Mondgrotte", "Dschungelruinen", "Waechterschrein"],
}


def lowpass(vals, a):
    out, y = [], 0.0
    for v in vals:
        y += a * (v - y)
        out.append(y)
    return out


def noise(n, rng):
    return [rng.uniform(-1, 1) for _ in range(n)]


def make_waves(rng):
    n = int(RATE * 3.2)
    raw = lowpass(lowpass(noise(n, rng), 0.18), 0.35)
    out = []
    for i, v in enumerate(raw):
        t = i / RATE
        env = min(1.0, t / 1.1) ** 2 * math.exp(-max(0.0, t - 1.1) * 1.4)   # swell, then wash out
        out.append(v * env)
    return out


def make_wind(rng):
    n = int(RATE * 3.0)
    raw = noise(n, rng)
    out, y1, y2 = [], 0.0, 0.0
    for i, v in enumerate(raw):
        t = i / RATE
        a = 0.05 + 0.04 * math.sin(2 * math.pi * 0.7 * t)     # the gust moves its pitch
        y1 += a * (v - y1)
        y2 += a * (y1 - y2)
        env = math.sin(math.pi * t / 3.0) ** 1.5 * (0.75 + 0.25 * math.sin(2 * math.pi * 1.3 * t))
        out.append((y1 - y2) * env)
    return out


def make_birds(rng):
    n = int(RATE * 1.3)
    out = [0.0] * n
    start = 0.05
    for _ in range(rng.choice([2, 3])):
        f0 = rng.uniform(2600, 3400)
        length = rng.uniform(0.07, 0.11)
        for k in range(int(length * RATE)):
            t = k / RATE
            f = f0 + 1800 * t / length * (1 if rng.random() < 0.5 else 0.6)
            env = math.sin(math.pi * t / length)
            i = int(start * RATE) + k
            if i < n:
                out[i] += env * math.sin(2 * math.pi * f * t + 3 * math.sin(2 * math.pi * 40 * t))
        start += length + rng.uniform(0.08, 0.2)
    return out


def make_bubbles(rng):
    n = int(RATE * 1.6)
    out = [0.6 * v * math.sin(math.pi * i / n) for i, v in enumerate(lowpass(noise(n, rng), 0.03))]
    t0 = 0.1
    while t0 < 1.4:
        f0 = rng.uniform(110, 200)
        length = rng.uniform(0.05, 0.09)
        for k in range(int(length * RATE)):
            t = k / RATE
            f = f0 * (1 + 2.5 * t / length)
            i = int(t0 * RATE) + k
            if i < n:
                out[i] += math.exp(-t * 30) * math.sin(2 * math.pi * f * t)
        t0 += rng.uniform(0.15, 0.35)
    return out


def make_drips(rng):
    n = int(RATE * 1.4)
    out = [0.0] * n
    for delay, gain in ((0.0, 1.0), (0.23, 0.35), (0.46, 0.12)):   # the drop and its echo
        f0 = 1250
        for k in range(int(0.12 * RATE)):
            t = k / RATE
            f = f0 * (1 + 0.6 * min(1.0, t / 0.02))
            i = int((0.05 + delay) * RATE) + k
            if i < n:
                out[i] += gain * math.exp(-t * 38) * math.sin(2 * math.pi * f * t)
    return out


def save(name, vals):
    n = len(vals)
    for i in range(min(80, n)):          # no clicks at the ends
        vals[i] *= i / 80
        vals[n - 1 - i] *= i / 80
    peak = max(abs(v) for v in vals) or 1.0
    data = bytearray(max(0, min(255, int(128 + 118 * v / peak))) for v in vals)
    path = os.path.join(ROOT, "sound", "direct_sound_samples", f"haluna_amb_{name}.wav")
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(1)
        w.setframerate(RATE)
        w.writeframes(bytes(data))
    print("ambience:", os.path.relpath(path, ROOT))


def make_voicegroup():
    path = os.path.join(ROOT, "sound", "voicegroups", "haluna_ambience.inc")
    with open(path, "w") as f:
        f.write("voice_group haluna_ambience\n")
        for name in SOUNDS:
            f.write(f"\tvoice_directsound 60, 0, DirectSoundWaveData_haluna_amb_{name}, 255, 0, 255, 200\n")
    print("ambience:", os.path.relpath(path, ROOT))


def make_songs():
    for program, name in enumerate(SOUNDS):
        s = Song(150)
        s.setup(0, program, 127)
        s.note(0, 0, 60, 24 * 8, 127)   # long enough for the whole sample
        path = os.path.join(MIDI_DIR, f"se_haluna_amb_{name}.mid")
        s.save(path)


def register():
    header = os.path.join(ROOT, "include", "constants", "songs.h")
    add_once(os.path.join(ROOT, "sound", "voice_groups.inc"), "haluna_ambience.inc",
             '.include "sound/voicegroups/haluna_ambience.inc"\n', '.include "sound/voicegroups/haluna_voice.inc"')
    for name in SOUNDS:
        add_once(os.path.join(ROOT, "sound", "direct_sound_data.inc"), f"DirectSoundWaveData_haluna_amb_{name}::",
                 f"\n\t.align 2\nDirectSoundWaveData_haluna_amb_{name}::\n"
                 f"\t.incbin \"sound/direct_sound_samples/haluna_amb_{name}.bin\"\n")
        song = f"se_haluna_amb_{name}"
        add_once(os.path.join(MIDI_DIR, "midi.cfg"), f"{song}.mid:",
                 f"{song + '.mid:':<31}-E -R50 -G_haluna_ambience -V100 -P5\n")
        table = os.path.join(ROOT, "sound", "song_table.inc")
        t = open(table).read()
        if f"song {song}," not in t:
            last = t.rindex("\tsong ")
            end = t.index("\n", last) + 1
            open(table, "w").write(t[:end] + f"\tsong {song}, MUSIC_PLAYER_SE3, 1\n" + t[end:])
        h = open(header).read()
        const = song.upper()
        if f"#define {const} " not in h:
            ids = [int(x) for x in re.findall(r"#define \w+\s+(\d+)", h)]
            next_id = max(i for i in ids if i < 0x7FFF) + 1
            last = max(m.end() for m in re.finditer(r"#define SE_HALUNA_\w+\s+\d+[^\n]*\n", h))
            h = h[:last] + f"#define {const:<27} {next_id} // Pokemon Legenden Haluna ambient sound (tools/haluna_music/ambience.py)\n" + h[last:]
            open(header, "w").write(h)


def make_map_table():
    lines = ["// Generated by tools/haluna_music/ambience.py - do not edit.",
             "// The ambient sound of each outdoor Haluna map (others stay quiet).",
             "static const struct HalunaAmbienceMap sHalunaAmbienceMaps[] = {"]
    for name, maps in MAP_SOUNDS.items():
        for m in maps:
            const = "MAP_HALUNA_" + re.sub(r"(?<=[a-z])(?=[A-Z0-9])", "_", m).upper()
            lines.append(f"    {{{const}, SE_HALUNA_AMB_{name.upper()}}},")
    lines.append("};")
    path = os.path.join(ROOT, "src", "data", "haluna_ambience_maps.h")
    open(path, "w").write("\n".join(lines) + "\n")
    print("ambience:", os.path.relpath(path, ROOT))


if __name__ == "__main__":
    rng = random.Random(7)
    makers = {"waves": make_waves, "wind": make_wind, "birds": make_birds, "bubbles": make_bubbles, "drips": make_drips}
    for name in SOUNDS:
        save(name, makers[name](rng))
    make_voicegroup()
    make_songs()
    register()
    make_map_table()
