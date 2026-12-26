#!/usr/bin/env python3
"""
Headless emulator test of the eight island trials (ritual sites and arenas).

Builds a temporary test ROM (new game starts in HalunaPalmenhain_Arena and
 the pilot gives a level 100 Mewtwo with Flash Cannon; tools/haluna_test/autotest_trial.c presses the buttons), restores the sources,
rebuilds the normal ROM and runs the test ROM in tools/mgba/mgba-rom-test. The pilot logs
every text box, battle and flag state.

Run from the repository root:  python3 tools/haluna_test/run_trial_test.py
                               python3 tools/haluna_test/run_trial_test.py --pilot start
("--pilot start" runs autotest_start.c on an unchanged new game: bed, wake-up scene, PC-BOX.)
("--pilot depths" dives, climbs waterfalls and flies with Rayquaza from the pad.)
("--pilot postgame" plays the post-game story, chapters 7-27: python3 tools/haluna_test/gen_postgame.py first.)
("--pilot shrine" calls and fights the four guardians of the Guardian Shrine.)
("--pilot zpower" uses Z-Move, island power and Mega in one battle, also in doubles.)
("--pilot zanim" uses all 35 Z-Moves and the island power once: names and animations.)
("--pilot sandbank" picks up an item from the water.)
("--pilot forgethm" replaces an HM move at a level up.)
("--pilot whistle" whistles for shy Pokemon in the tall grass.)
("--pilot battleevo" evolves Pokemon in the middle of trainer, wild and double battles.)
("--pilot evos" evolves the ten Pokemon of mons7.py and shows each one in a battle.)
("--pilot follower" calls the follower Pokemon into its ball and out again with L.)
("--pilot tree" plays the Battle Tree: guide, 21-win streak, a lost challenge, BP shop.)
("--pilot dexgoals" checks Professor Marino's catch goal rewards.)
("--pilot saves" checks the two save files: SAVE A, SAVE B, main menu, Hall of Fame.)
("--pilot lab" plays the starter scene: Jonah gets his starter from the professor and battles.)
("--pilot scene" checks the battle scenes with depth: camera, moves, party menu, catch, evolution, doubles.)
("--pilot owe" checks wild Pokemon forms and overworld notice cries on Route 1.)
("--pilot boxes" checks the HALUNA box: sorting an old save, full boxes, the PC screen.)
("--scaling" keeps the level scaling on in the trial test: totems and kings at their real levels.)
("--difficulty easy" / "hard" plays the trial test on that difficulty, best with --scaling.)
("--pilot nuzlocke" checks the nuzlocke rules: healing, items, boxes, catching, whiteout.)
("--pilot totem" fights all eight totems: helper, second phase, size and aura.)
("--pilot select" checks several items on SELECT: bag, field menu, full list.)
("--pilot balls" throws the four Haluna balls and checks the caught Pokemon are in them.)
("--pilot music" plays every piece of island_score.py; run that script first.)
"""
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PILOT_NAME = sys.argv[sys.argv.index("--pilot") + 1] if "--pilot" in sys.argv else "trial"
TEST_ROM = os.path.join(ROOT, "build", f"haluna_{PILOT_NAME}_test.gba")
TEST_ELF = os.path.join(ROOT, "build", f"haluna_{PILOT_NAME}_test.elf")
LOG = os.path.join(ROOT, "build", f"haluna_{PILOT_NAME}_test.log")
FILES = ["src/new_game.c", "src/main.c", "include/config/level_scaling.h"]
PILOT = "src/haluna_autotest.c"


def p(*a):
    return os.path.join(ROOT, *a)


def patch():
    if PILOT_NAME == "trial":
        patch_trial()
    if PILOT_NAME in ("trial", "battle", "boss", "gimmick", "zpower", "zanim", "battleevo", "forgethm", "postgame", "pgquick", "shrine") and "--scaling" not in sys.argv:
        no_level_scaling()
    if "--difficulty" in sys.argv:
        n = {"normal": 0, "easy": 1, "hard": 2}[sys.argv[sys.argv.index("--difficulty") + 1]]
        c = open(p("include/config/level_scaling.h")).read()
        i = c.rindex("#endif")
        open(p("include/config/level_scaling.h"), "w").write(c[:i] + f"#define HALUNA_TEST_DIFFICULTY {n}\n\n" + c[i:])
    s = open(p("src/main.c")).read()
    a = "    u16 keyInput = REG_KEYINPUT ^ KEYS_MASK;\n"
    assert a in s
    s = s.replace(a, a + "    keyInput = HalunaAutotest_Keys(keyInput);\n", 1)
    s = s.replace("static void ReadKeys(void);\n", "static void ReadKeys(void);\nu16 HalunaAutotest_Keys(u16 real);\n", 1)
    open(p("src/main.c"), "w").write(s)
    shutil.copy(p(f"tools/haluna_test/autotest_{PILOT_NAME}.c"), p(PILOT))


def patch_trial():
    s = open(p("src/new_game.c")).read()
    a = ("SetWarpDestination(MAP_GROUP(MAP_HALUNA_MUSCHELBUCHT_SPIELERHAUS_2F), "
         "MAP_NUM(MAP_HALUNA_MUSCHELBUCHT_SPIELERHAUS_2F), WARP_ID_NONE, 1, 4);")
    assert a in s, "new game warp not found"
    s = s.replace(a, "SetWarpDestination(MAP_GROUP(MAP_HALUNA_PALMENHAIN_ARENA), "
                     "MAP_NUM(MAP_HALUNA_PALMENHAIN_ARENA), WARP_ID_NONE, 5, 18);")
    open(p("src/new_game.c"), "w").write(s)


def no_level_scaling():
    # without level scaling the level 100 test Mewtwo meets the trial at its real levels
    s = open(p("include/config/level_scaling.h")).read()
    a = "#define B_LEVEL_SCALING_ENABLED         (!TESTING)"
    assert a in s
    open(p("include/config/level_scaling.h"), "w").write(s.replace(a, "#define B_LEVEL_SCALING_ENABLED         FALSE"))


def make():
    r = subprocess.run(["make", f"-j{os.cpu_count()}"], cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        print(r.stdout[-3000:], r.stderr[-3000:])
        raise SystemExit("build failed")


def main():
    backup = {f: open(p(f)).read() for f in FILES}
    try:
        patch()
        make()
        shutil.copy(p("pokeemerald.gba"), TEST_ROM)
        shutil.copy(p("pokeemerald.elf"), TEST_ELF)
    finally:
        for f, t in backup.items():
            open(p(f), "w").write(t)
        for f in (PILOT, "build/emerald/src/haluna_autotest.o", "build/emerald/src/haluna_autotest.d"):
            if os.path.exists(p(f)):
                os.remove(p(f))
    make()   # back to the normal ROM
    print("test ROM built, running headless …")
    return run_only()


def run_only():
    # streamed, so a hanging run can be watched with tail -f. A crashed ROM spams
    # "Illegal opcode" forever: stop it then, and never let the log grow past 300 MB.
    crashed = False
    with open(LOG, "w", buffering=1) as f:
        # stdbuf: line-buffered, so a hang shows its real last lines (the emulator buffers its stdout)
        proc = subprocess.Popen(["timeout", "1500", "stdbuf", "-oL", p("tools/mgba/mgba-rom-test"), "-l79", "-Rr0", TEST_ROM],
                                cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                errors="replace")
        size = illegal = 0
        for line in proc.stdout:
            f.write(line)
            size += len(line)
            if "Illegal opcode" in line or "Jumped to invalid address" in line:
                illegal += 1
            if illegal > 50 or size > 300_000_000:
                crashed = illegal > 50
                f.write("RUNNER: stopped - " + ("ROM CRASHED (illegal opcodes)" if crashed else "log too big") + "\n")
                proc.kill()
                break
        proc.wait()
    r = subprocess.CompletedProcess(proc.args, 99 if crashed else proc.returncode)
    out = open(LOG, errors="replace").read()
    syms = {}
    if os.path.exists(TEST_ELF):   # name the logged callback addresses
        nm = subprocess.run(["arm-none-eabi-nm", TEST_ELF], capture_output=True, text=True).stdout
        for l in nm.splitlines():
            a, _, name = l.partition(" ")
            syms[int(a, 16) | 1] = name.split(" ")[-1]
            syms[int(a, 16)] = name.split(" ")[-1]
    out = re.sub(r"0x(0[0-9a-f]{7})", lambda m: syms.get(int(m.group(1), 16), m.group(0)), out)
    lines = [l for l in out.splitlines() if ("GBA Debug" in l and "DUMP" not in l) or "[WARN]" in l
             or "STEP" in l or "RUNNER" in l]
    print("\n".join(lines) if lines else out[-4000:])
    print("exit code", r.returncode, "- full log:", LOG)
    return r.returncode


if __name__ == "__main__":
    sys.exit(run_only() if "--run-only" in sys.argv else main())
