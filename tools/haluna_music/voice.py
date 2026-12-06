#!/usr/bin/env python3
"""
Talk sounds ("Sprech-Toene") for Pokemon Legenden Haluna.

While a field message prints, src/haluna_voice.c plays a short blip every few letters.
This script makes everything the blips need, all original:

  sound/direct_sound_samples/haluna_voice_a.wav   bright, vowel-like blip (most voices)
  sound/direct_sound_samples/haluna_voice_b.wav   soft, round blip (old people)
  sound/voicegroups/haluna_voice.inc              voice 0 = a, voice 1 = b
  sound/songs/midi/se_haluna_voice_a/b.mid        one note each (C4); the game shifts the pitch

It also registers the samples, the voicegroup and the two songs (SE_HALUNA_VOICE_A/B,
music player SE1 (SE2 is the select beep of every A press)) if they are missing. Run from the repository root:
    python3 tools/haluna_music/voice.py
"""
import math
import os
import re
import struct
import sys
import wave

sys.path.insert(0, os.path.dirname(__file__))
from compose import MIDI_DIR, ROOT, Song  # noqa: E402

RATE = 13379
SAMPLES = {
    # name: (fundamental Hz, length s, partials [(harmonic, amplitude)], decay per second)
    "haluna_voice_a": (262.0, 0.120, [(1, 1.0), (2, 0.55), (3, 0.45), (4, 0.25), (5, 0.18)], 9.0),
    "haluna_voice_b": (262.0, 0.140, [(1, 1.0), (2, 0.30), (3, 0.08)], 7.0),
}
SONGS = [("se_haluna_voice_a", 0), ("se_haluna_voice_b", 1)]


def make_sample(name, f0, length, partials, decay):
    n = int(RATE * length)
    vals = []
    for i in range(n):
        t = i / RATE
        attack = min(1.0, t / 0.004)
        env = attack * math.exp(-decay * t)
        if i > n - 60:                       # fade the last samples so the end never clicks
            env *= (n - i) / 60
        vals.append(env * sum(a * math.sin(2 * math.pi * f0 * h * t) for h, a in partials))
    peak = max(abs(v) for v in vals)
    data = bytearray(max(0, min(255, int(128 + 124 * v / peak))) for v in vals)   # loud: it plays next to the music
    path = os.path.join(ROOT, "sound", "direct_sound_samples", name + ".wav")
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(1)
        w.setframerate(RATE)
        w.writeframes(bytes(data))
    print("voice:", os.path.relpath(path, ROOT))


def make_voicegroup():
    path = os.path.join(ROOT, "sound", "voicegroups", "haluna_voice.inc")
    with open(path, "w") as f:
        f.write("voice_group haluna_voice\n")
        for name in SAMPLES:
            f.write(f"\tvoice_directsound 60, 0, DirectSoundWaveData_{name}, 255, 0, 255, 235\n")
    print("voice:", os.path.relpath(path, ROOT))


def make_songs():
    for name, program in SONGS:
        s = Song(150)
        s.setup(0, program, 127)
        s.note(0, 0, 60, 12, 127)
        path = os.path.join(MIDI_DIR, name + ".mid")
        s.save(path)
        print("voice:", os.path.relpath(path, ROOT))


def add_once(path, needle, text, anchor=None):
    with open(path) as f:
        src = f.read()
    if needle in src:
        return
    if anchor is None:
        src = src.rstrip("\n") + "\n" + text
    else:
        end = src.index("\n", src.index(anchor)) + 1
        src = src[:end] + text + src[end:]
    with open(path, "w") as f:
        f.write(src)


def register():
    for name in SAMPLES:
        add_once(os.path.join(ROOT, "sound", "direct_sound_data.inc"), f"DirectSoundWaveData_{name}::",
                 f"\n\t.align 2\nDirectSoundWaveData_{name}::\n\t.incbin \"sound/direct_sound_samples/{name}.bin\"\n")
    add_once(os.path.join(ROOT, "sound", "voice_groups.inc"), "haluna_voice.inc",
             '.include "sound/voicegroups/haluna_voice.inc"\n', '.include "sound/voicegroups/haluna.inc"')
    header = os.path.join(ROOT, "include", "constants", "songs.h")
    for name, _ in SONGS:
        add_once(os.path.join(MIDI_DIR, "midi.cfg"), f"{name}.mid:",
                 f"{name + '.mid:':<31}-E -R50 -G_haluna_voice -V127 -P4\n")
        table = os.path.join(ROOT, "sound", "song_table.inc")
        with open(table) as f:
            t = f.read()
        if f"song {name}," not in t:
            last = t.rindex("\tsong ")
            end = t.index("\n", last) + 1
            with open(table, "w") as f:
                f.write(t[:end] + f"\tsong {name}, MUSIC_PLAYER_SE1, 1\n" + t[end:])
        with open(header) as f:
            h = f.read()
        const = name.upper()
        if f"#define {const} " not in h:
            ids = [int(x) for x in re.findall(r"#define \w+\s+(\d+)", h)]
            next_id = max(i for i in ids if i < 0x7FFF) + 1
            last = max(m.end() for m in re.finditer(r"#define MUS_HALUNA_\w+\s+\d+[^\n]*\n|#define SE_HALUNA_\w+\s+\d+[^\n]*\n", h))
            h = h[:last] + f"#define {const:<27} {next_id} // Pokemon Legenden Haluna talk sound (tools/haluna_music/voice.py)\n" + h[last:]
            with open(header, "w") as f:
                f.write(h)


# --- which object graphics speak with which voice (src/data/haluna_voice_gfx.h) ---
NONE_WORDS = {"DOLL", "CUSHION", "ITEM", "TREE", "ROCK", "BOULDER", "BOAT", "TRUCK", "CAR", "SUBMARINE", "BAG",
              "BOX", "STATUE", "SIGN", "TIPS", "CLIPBOARD", "METEORITE", "FOSSIL", "AMBER", "RUBY", "SAPPHIRE",
              "MAP", "POKEDEX", "BALL", "MON", "LIGHT", "SHADOW", "SEAGALLOP", "UNUSED", "STILL", "FRONT", "ASLEEP",
              "SIDE", "DEOXYS", "VIGOROTH", "LYING", "TIDAL", "ANNE"}   # whole name parts
POKEMON = set("""RAYQUAZA ZIGZAGOON_1 ZIGZAGOON_2 LATIAS LATIOS REGIROCK REGICE REGISTEEL SKITTY KECLEON PIKACHU
    AZUMARILL WINGULL AZURILL POOCHYENA KIRLIA DUSCLOPS SUDOWOODO MEW LUGIA HOOH SNORLAX SPEAROW CUBONE
    POLIWRATH CLEFAIRY PIDGEOT JIGGLYPUFF PIDGEY CHANSEY OMANYTE KANGASKHAN PIKACHU_FRLG PSYDUCK NIDORAN_F
    NIDORAN_M NIDORINO MEOWTH SEEL VOLTORB SLOWPOKE SLOWBRO MACHOP WIGGLYTUFF DODUO FEAROW MACHOKE LAPRAS
    ZAPDOS MOLTRES ARTICUNO MEWTWO ENTEI SUICUNE RAIKOU CELEBI KABUTO""".split())
KID = ("LITTLE_", "TWIN", "TUBER", "NINJA_BOY", "SCHOOL_KID", "GAMEBOY_KID", "GBA_KID", "BOY_1", "BOY_2", "BOY_3",
       "GIRL_1", "GIRL_2", "GIRL_3", "RICH_BOY", "YOUNGSTER", "BUG_CATCHER", "QUINTY_PLUMP")
OLD = ("OLD_", "GENTLEMAN", "BALDING_MAN", "MR_FUJI", "AGATHA", "PROF_OAK", "CELIO")
BIG = ("HIKER", "FAT_MAN", "BLACK_BELT", "SAILOR", "BIKER", "BRUNO", "BRAWLY", "DRAKE", "ARCHIE", "CAPTAIN",
       "WORKER_M", "POKEFAN_M", "COOK", "CHEF")
FEMALE = ("WOMAN", "GIRL", "LASS", "BEAUTY", "NURSE", "LEAF", "MOM", "PICNICKER", "HEX_MANIAC", "TEALA", "ANABEL",
          "GRETA", "LUCY", "ROXANNE", "FLANNERY", "WINONA", "LIZA", "PHOEBE", "GLACIA", "MISTY", "ERIKA", "SABRINA",
          "LORELEI", "DAISY", "CHANNELER", "CLERK", "MART_EMPLOYEE")


def voice_of(name):
    parts = set(name.split("_"))
    if name in POKEMON or parts & NONE_WORDS:
        return "HALUNA_VOICE_NONE"
    if parts & {"MAY", "GREEN", "LEAF"}:      # player-style sprites, used for the rival too
        return "HALUNA_VOICE_FEMALE"
    if parts & {"BRENDAN", "RED"}:
        return "HALUNA_VOICE_MALE"
    if any(w in name for w in KID):
        return "HALUNA_VOICE_KID"
    if any(w in name for w in OLD):
        return "HALUNA_VOICE_OLD"
    if any(w in name for w in BIG):
        return "HALUNA_VOICE_BIG"
    if any(w in name for w in FEMALE) or re.search(r"_F(_|$)", name):
        return "HALUNA_VOICE_FEMALE"
    return "HALUNA_VOICE_MALE"


def make_gfx_table():
    src = open(os.path.join(ROOT, "include", "constants", "event_objects.h")).read()
    body = src[src.index("enum\n{"):src.index("NUM_OBJ_EVENT_GFX,")]
    names = re.findall(r"^\s*OBJ_EVENT_GFX_(\w+),", body, re.M)
    lines = ["// Generated by tools/haluna_music/voice.py - do not edit.",
             "// Talk sound voice per object graphics (unlisted = HALUNA_VOICE_MALE).",
             "static const u8 sHalunaVoiceByGfx[NUM_OBJ_EVENT_GFX] = {"]
    for name in names:
        v = voice_of(name)
        if v != "HALUNA_VOICE_MALE":
            lines.append(f"    [OBJ_EVENT_GFX_{name}] = {v},")
    lines.append("};")
    lines += make_speaker_table()
    path = os.path.join(ROOT, "src", "data", "haluna_voice_gfx.h")
    with open(path, "w") as f:
        f.write("\n".join(lines) + "\n")
    print("voice:", os.path.relpath(path, ROOT))


# --- named speakers: a page that starts with "NAME: " speaks with that person's voice ---
# (cutscenes: the talked-to person is often someone else, e.g. Jonah talking in the professor's script)
SPEAKER_VOICES = {   # people that are no trainer, or whose trainer gender is not enough
    "JONAH": "HALUNA_VOICE_KID", "GRAYWHALE": "HALUNA_VOICE_BIG", "GRAUWAL": "HALUNA_VOICE_BIG",
    "ROTOM": "HALUNA_VOICE_NEUTRAL", "EBB GRUNT": "HALUNA_VOICE_MALE", "EBBE-RÜPEL": "HALUNA_VOICE_MALE",
    "MARINO": "HALUNA_VOICE_MALE", "BRACK": "HALUNA_VOICE_BIG", "ROCCO": "HALUNA_VOICE_BIG",
}
SPEAKER_RE = re.compile(r'(?:^\s*\.string "|^|\\p)([A-ZÄÖÜ][A-ZÄÖÜ0-9 .é-]{1,18}): ', re.M)


def trainer_genders():
    genders = {}
    src = open(os.path.join(ROOT, "src", "data", "trainers.party"), encoding="utf-8").read()
    for name, gender in re.findall(r"^Name: (.+)\n(?:.+\n)*?Gender: (\w+)", src, re.M):
        genders.setdefault(name.strip().upper(), gender)
    return genders


def make_speaker_table():
    names = set()
    files = []
    for d, pre, suf in (("data/maps", "Haluna", "scripts.inc"),):
        for m in sorted(os.listdir(os.path.join(ROOT, d))):
            if m.startswith(pre):
                files.append(os.path.join(ROOT, d, m, suf))
    for d, pre, suf in (("data/scripts", "haluna", ".inc"), ("tools/haluna_lang/de", "", ".txt")):
        for f in sorted(os.listdir(os.path.join(ROOT, d))):
            if f.startswith(pre) and f.endswith(suf):
                files.append(os.path.join(ROOT, d, f))
    for path in files:
        if os.path.exists(path):
            names.update(SPEAKER_RE.findall(open(path, encoding="utf-8").read()))
    genders = trainer_genders()
    lines = ["", "// Speakers named at the start of a page (\"JONAH: ...\"), English and German.",
             "static const struct HalunaSpeaker sHalunaSpeakers[] = {"]
    for name in sorted(names):
        voice = SPEAKER_VOICES.get(name)
        if voice is None:
            g = genders.get(name)
            if g is None:
                continue   # not a person we know: keep the talked-to person's voice
            voice = "HALUNA_VOICE_FEMALE" if g == "Female" else "HALUNA_VOICE_MALE"
        lines.append(f'    {{COMPOUND_STRING("{name}"), {voice}}},')
    lines.append("};")
    return lines


if __name__ == "__main__":
    for name, args in SAMPLES.items():
        make_sample(name, *args)
    make_voicegroup()
    make_songs()
    register()
    make_gfx_table()
