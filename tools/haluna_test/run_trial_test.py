#!/usr/bin/env python3
"""
Headless emulator test of the Palmenhain island trial.

Builds a temporary test ROM (new game starts in HalunaPalmenhain_Arena and
 the pilot gives a level 100 Mewtwo with Psystrike; tools/haluna_test/autotest_trial.c presses the buttons), restores the sources,
rebuilds the normal ROM and runs the test ROM in tools/mgba/mgba-rom-test. The pilot logs
every text box, battle and flag state.

Run from the repository root:  python3 tools/haluna_test/run_trial_test.py
"""
import os
import shutil
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
TEST_ROM = os.path.join(ROOT, "build", "haluna_trial_test.gba")
LOG = os.path.join(ROOT, "build", "haluna_trial_test.log")
FILES = ["src/new_game.c", "src/main.c", "include/config/level_scaling.h"]
PILOT = "src/haluna_autotest.c"


def p(*a):
    return os.path.join(ROOT, *a)


def patch():
    s = open(p("src/new_game.c")).read()
    a = ("SetWarpDestination(MAP_GROUP(MAP_HALUNA_MUSCHELBUCHT_SPIELERHAUS_2F), "
         "MAP_NUM(MAP_HALUNA_MUSCHELBUCHT_SPIELERHAUS_2F), WARP_ID_NONE, 4, 2);")
    assert a in s, "new game warp not found"
    s = s.replace(a, "SetWarpDestination(MAP_GROUP(MAP_HALUNA_PALMENHAIN_ARENA), "
                     "MAP_NUM(MAP_HALUNA_PALMENHAIN_ARENA), WARP_ID_NONE, 5, 18);")
    open(p("src/new_game.c"), "w").write(s)
    s = open(p("src/main.c")).read()
    a = "    u16 keyInput = REG_KEYINPUT ^ KEYS_MASK;\n"
    assert a in s
    s = s.replace(a, a + "    keyInput = HalunaAutotest_Keys(keyInput);\n", 1)
    s = s.replace("static void ReadKeys(void);\n", "static void ReadKeys(void);\nu16 HalunaAutotest_Keys(u16 real);\n", 1)
    open(p("src/main.c"), "w").write(s)
    # without level scaling the level 100 test Mewtwo meets the trial at its real levels
    s = open(p("include/config/level_scaling.h")).read()
    a = "#define B_LEVEL_SCALING_ENABLED         (!TESTING)"
    assert a in s
    open(p("include/config/level_scaling.h"), "w").write(s.replace(a, "#define B_LEVEL_SCALING_ENABLED         FALSE"))
    shutil.copy(p("tools/haluna_test/autotest_trial.c"), p(PILOT))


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
    with open(LOG, "w") as f:   # streamed, so a hanging run can be watched with tail -f
        r = subprocess.run(["timeout", "600", p("tools/mgba/mgba-rom-test"), "-l15", "-Rr0", TEST_ROM],
                           cwd=ROOT, stdout=f, stderr=subprocess.STDOUT, text=True)
    out = open(LOG).read()
    lines = [l for l in out.splitlines() if "GBA Debug" in l or "[WARN]" in l or "STEP" in l]
    print("\n".join(lines) if lines else out[-4000:])
    print("exit code", r.returncode, "- full log:", LOG)
    return r.returncode


if __name__ == "__main__":
    sys.exit(run_only() if "--run-only" in sys.argv else main())
