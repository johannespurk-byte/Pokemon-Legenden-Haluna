// Pokemon Legenden Haluna - headless autopilot for the opening, the title screen and the
// professor's welcome speech. Takes screen dumps (tools/haluna_test/screendump.h) that
// tools/haluna_test/render_dump.py turns into PNGs.
// Only compiled into the test ROM made by tools/haluna_test/run_trial_test.py --pilot opening.
#include "global.h"
#include "main.h"
#include "haluna_intro.h"
#include "title_screen.h"
#include "../tools/haluna_test/screendump.h"

#define LOG(...) MgbaPrintf(MGBA_LOG_WARN, __VA_ARGS__)

// frames after the opening started (one bar = 100 frames)
static const u16 sOpeningShots[] = {60, 160, 330, 470, 560, 720, 812, 862, 1012, 1020, 1320, 1412, 1560, 1700, 1860};

static EWRAM_DATA struct {
    u32 frame, phaseFrame;
    u8 phase, opened, shot;
    u32 lastCb;
} sT = {0};

static void MakeTag(char *out, const char *prefix, u32 n)
{
    while (*prefix)
        *out++ = *prefix++;
    *out++ = '0' + (n / 10) % 10;
    *out++ = '0' + n % 10;
    *out = 0;
}

static void Exit(u32 code)
{
    register u32 r0 asm("r0") = code;
    asm volatile("swi 0x3" :: "r" (r0));
}

u16 HalunaAutotest_Keys(u16 real)
{
    u16 keys = 0;
    char tag[24];
    (void)real;
    if (!sT.opened) { MgbaOpen(); sT.opened = TRUE; LOG("Haluna opening autotest"); }
    sT.frame++; sT.phaseFrame++;
    if (sT.frame > 20000) { LOG("TIMEOUT phase %d", sT.phase); Exit(1); }
    if ((u32)gMain.callback2 != sT.lastCb)
    {
        sT.lastCb = (u32)gMain.callback2;
        LOG("frame %d: callback2 -> 0x%08x", sT.frame, sT.lastCb);
    }

    switch (sT.phase)
    {
    case 0:   // wait for the opening
        if (gMain.callback2 == CB2_HalunaOpening)
        {
            sT.phase = 1; sT.phaseFrame = 0; sT.shot = 0;
        }
        break;
    case 1:   // opening, no buttons
        if (sT.shot < ARRAY_COUNT(sOpeningShots) && sT.phaseFrame == sOpeningShots[sT.shot])
        {
            MakeTag(tag, "opening_", sT.shot);
            ScreenDump(tag);
            sT.shot++;
        }
        if (gMain.callback2 != CB2_HalunaOpening && sT.phaseFrame > 10)
        {
            LOG("opening over after %d frames", sT.phaseFrame);
            sT.phase = 2; sT.phaseFrame = 0;
        }
        break;
    case 2:   // title screen
        if (sT.phaseFrame == 200)
            ScreenDump("title");
        if (sT.phaseFrame >= 240 && sT.phaseFrame < 244)
            keys = START_BUTTON;
        if (sT.phaseFrame > 300)
        {
            sT.phase = 3; sT.phaseFrame = 0; sT.shot = 0;
        }
        break;
    case 3:   // main menu -> new game -> professor's speech
        if (sT.phaseFrame % 40 < 4)
            keys = A_BUTTON;
        if (sT.phaseFrame % 120 == 100)
        {
            MakeTag(tag, "speech_", sT.shot++);
            ScreenDump(tag);
        }
        if (sT.shot >= 12)
        {
            LOG("DONE");
            Exit(0);
        }
        break;
    }
    return keys;
}
