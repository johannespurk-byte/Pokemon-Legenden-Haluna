// Pokemon Legenden Haluna - headless autopilot for the two save files (SAVE A / SAVE B).
// Only compiled into the test ROM made by tools/haluna_test/run_trial_test.py --pilot saves.
// ANNA saves to A, BEN starts a new game and gets the free file B, the menu opens the file saved
// last and switches with left/right, overwriting the other file asks first (default: no), each
// file has its own Hall of Fame, a file from before the change keeps its Hall of Fame.
// Every "restart" runs the real boot code (save blocks are loaded from flash again).
#include "global.h"
#include "main.h"
#include "event_data.h"
#include "hall_of_fame.h"
#include "haluna_intro.h"
#include "intro.h"
#include "main_menu.h"
#include "malloc.h"
#include "new_game.h"
#include "overworld.h"
#include "save.h"
#include "script.h"
#include "start_menu.h"
#include "string_util.h"
#include "task.h"
#include "window.h"
#include "gba/flash_internal.h"
#include "constants/species.h"
#include "../tools/haluna_test/screendump.h"

#define LOG(...) MgbaPrintf(MGBA_LOG_WARN, __VA_ARGS__)

static const u8 sAnna[] = _("ANNA");
static const u8 sBen[] = _("BEN");

static EWRAM_DATA struct {
    u32 frame, t;     // all frames, frames in this step
    u32 idle;
    u32 problems;
    u8 opened, step, booted;
} sT = {0};

static void Exit(u32 code)
{
    register u32 r0 asm("r0") = code;
    asm volatile("swi 0x3" :: "r" (r0));
}

static void Expect(bool32 ok, const char *what)
{
    LOG("  %s: %s", ok ? "OK" : "PROBLEM", what);
    if (!ok)
        sT.problems++;
}

static void Next(void)
{
    sT.step++; sT.t = 0; sT.idle = 0; sT.booted = FALSE;
    LOG("STEP %d (frame %d)", sT.step, sT.frame);
}

// boot code, without opening and title; TRUE once the main menu waits for buttons
static bool32 Restart(void)
{
    if (sT.t == 1)
        SetMainCallback2(CB2_InitCopyrightScreenAfterBootup);
    if (!sT.booted && sT.t > 5 && gMain.callback2 == CB2_HalunaOpening)
    {
        InitHeap(gHeap, HEAP_SIZE);
        SetMainCallback2(CB2_InitMainMenu);
        sT.booted = TRUE;
        sT.t = 1000;
    }
    return sT.booted && sT.t == 1120;
}

static void StartNewGame(const u8 *name)
{
    FreeAllWindowBuffers();
    ResetTasks();
    StringCopy(gSaveBlock2Ptr->playerName, name);
    gSaveBlock2Ptr->optionsLanguage = 1;
    SetMainCallback2(CB2_NewGame);
}

static bool32 InField(void)
{
    if (gMain.callback2 == CB2_Overworld && !ArePlayerFieldControlsLocked())
        sT.idle++;
    else
        sT.idle = 0;
    return sT.idle > 90;
}

static bool32 IsName(const u8 *name)
{
    return StringCompare(gSaveBlock2Ptr->playerName, name) == 0;
}

static u16 Press(u32 at, u16 key)
{
    return sT.t >= at && sT.t < at + 4 ? key : 0;
}

// start menu -> SAVE (third from the bottom) -> yes -> "which file?"
static u16 OpenSaveDialog(void)
{
    u16 keys = Press(10, START_BUTTON) | Press(130, A_BUTTON);
    if (sT.step == 2)   // later the cursor is still on SAVE (the restart here does not clear the RAM)
        keys |= Press(60, DPAD_UP) | Press(80, DPAD_UP) | Press(100, DPAD_UP);
    return keys | Press(260, A_BUTTON);
}

static void HallOfFame(u32 species)
{
    gHoFSaveBuffer = AllocZeroed(SECTOR_SIZE * NUM_HOF_SECTORS);
    gHoFSaveBuffer->mon[0].species = species;
    gHoFSaveBuffer->mon[0].tid = GetTrainerId(gSaveBlock2Ptr->playerTrainerId);
    TrySavingData(SAVE_HALL_OF_FAME);
    TRY_FREE_AND_SET_NULL(gHoFSaveBuffer);
}

static u32 LoadHallOfFame(void)
{
    u32 species = SPECIES_NONE;
    gHoFSaveBuffer = AllocZeroed(SECTOR_SIZE * NUM_HOF_SECTORS);
    if (LoadGameSave(SAVE_HALL_OF_FAME) == SAVE_STATUS_OK)
        species = gHoFSaveBuffer->mon[0].species;
    TRY_FREE_AND_SET_NULL(gHoFSaveBuffer);
    return species;
}

u16 HalunaAutotest_Keys(u16 real)
{
    u16 keys = 0;
    (void)real;
    if (!sT.opened)
    {
        MgbaOpen(); sT.opened = TRUE; LOG("Haluna save file autotest");
    }
    sT.frame++; sT.t++;
    if (sT.t > 9000)
    {
        LOG("TIMEOUT step %d callback2 0x%08x", sT.step, (u32)gMain.callback2);
        ScreenDump("timeout");
        Exit(1);
    }

    switch (sT.step)
    {
    case 0:   // first boot, both files empty
        if (Restart())
        {
            Expect(gSaveFileSlot == 0 && SaveFile_GetStatus(0) == SAVE_STATUS_EMPTY && SaveFile_GetStatus(1) == SAVE_STATUS_EMPTY, "both files empty, A shown");
            Next();
        }
        break;
    case 1:   // ANNA, new game, saved to A
        if (sT.t == 1)
            StartNewGame(sAnna);
        if (sT.t > 60 && !InField() && sT.t % 30 < 4)
            keys = A_BUTTON;
        if (InField())
            Next();
        break;
    case 2:
        keys = OpenSaveDialog() | Press(420, A_BUTTON);
        if (sT.t == 380)
            ScreenDump("save_which_file");
        if (sT.t > 900 && InField())
        {
            Expect(SaveFile_GetStatus(0) == SAVE_STATUS_OK && SaveFile_GetStatus(1) == SAVE_STATUS_EMPTY, "ANNA saved to A, B still empty");
            Next();
        }
        break;
    case 3:   // restart: A, switch to the empty B
        if (Restart())
        {
            Expect(gSaveFileSlot == 0 && IsName(sAnna), "menu opens with A (ANNA)");
            ScreenDump("menu_a");
        }
        if (sT.booted)
            keys = Press(1130, DPAD_RIGHT);
        if (sT.t == 1250)
        {
            Expect(gSaveFileSlot == 1 && gSaveFileStatus == SAVE_STATUS_EMPTY && !IsName(sAnna), "right: the empty file B");
            Expect(gSaveBlock2Ptr->optionsLanguage == 1, "the empty file keeps the menu language");
            ScreenDump("menu_b_empty");
        }
        keys |= Press(1260, DPAD_LEFT);
        if (sT.t == 1380)
        {
            Expect(gSaveFileSlot == 0 && IsName(sAnna), "left: back to A (ANNA)");
            Next();
        }
        break;
    case 4:   // BEN, new game while A is shown: the dialog suggests the free file
        if (sT.t == 1)
            StartNewGame(sBen);
        if (sT.t > 60 && !InField() && sT.t % 30 < 4)
            keys = A_BUTTON;
        if (InField())
            Next();
        break;
    case 5:
        keys = OpenSaveDialog() | Press(420, A_BUTTON);
        if (sT.t == 380)
            ScreenDump("save_new_game");
        if (sT.t > 900 && InField())
        {
            Expect(gSaveFileSlot == 1 && SaveFile_GetStatus(0) == SAVE_STATUS_OK && SaveFile_GetStatus(1) == SAVE_STATUS_OK, "BEN saved to the free file B, A untouched");
            HallOfFame(SPECIES_PIKACHU);
            Expect(LoadHallOfFame() == SPECIES_PIKACHU, "Hall of Fame of B");
            Next();
        }
        break;
    case 6:   // restart: B was saved last; switch to A and continue
        if (Restart())
        {
            Expect(gSaveFileSlot == 1 && IsName(sBen), "menu opens with the file saved last: B (BEN)");
            ScreenDump("menu_b");
        }
        if (sT.booted)
            keys = Press(1130, DPAD_LEFT);
        if (sT.t == 1250)
        {
            Expect(gSaveFileSlot == 0 && IsName(sAnna), "switched to A (ANNA)");
        }
        // switch back and forth, the menu must not run out of memory
        if (sT.t >= 1260 && sT.t < 1260 + 40 * 100)
        {
            if ((sT.t - 1260) % 100 < 4)
                keys = DPAD_RIGHT;
        }
        if (sT.t == 1260 + 40 * 100 + 20)
        {
            Expect(gSaveFileSlot == 0 && IsName(sAnna), "still A (ANNA) after switching 40 times");
            ScreenDump("menu_a_again");
        }
        keys |= Press(1260 + 40 * 100 + 30, A_BUTTON);
        if (sT.t > 1260 + 40 * 100 + 100 && InField())
        {
            Expect(IsName(sAnna), "continued the game of ANNA");
            Expect(LoadHallOfFame() == SPECIES_NONE, "A does not show the Hall of Fame of B");
            Next();
        }
        break;
    case 7:   // ANNA tries to save to B: asked first, "no" is the default
        keys = OpenSaveDialog() | Press(400, DPAD_DOWN) | Press(420, A_BUTTON) | Press(700, A_BUTTON);
        if (sT.t == 660)
            ScreenDump("save_overwrite");
        if (sT.t > 760 && sT.t % 40 < 4 && ArePlayerFieldControlsLocked())
            keys = B_BUTTON;
        if (sT.t > 1000 && InField())
        {
            Expect(gSaveFileSlot == 0, "cancelled: the game still belongs to A");
            Next();
        }
        break;
    case 8:   // ANNA saves to her own file A (asks "already a saved file", default yes)
        keys = OpenSaveDialog() | Press(420, A_BUTTON) | Press(700, A_BUTTON);
        if (sT.t > 1200 && InField())
        {
            HallOfFame(SPECIES_EEVEE);
            Expect(gSaveFileSlot == 0 && LoadHallOfFame() == SPECIES_EEVEE, "ANNA saved to A, own Hall of Fame");
            Next();
        }
        break;
    case 9:   // restart: A again; BEN unchanged in B
        if (Restart())
            Expect(gSaveFileSlot == 0 && IsName(sAnna), "menu opens with the file saved last: A (ANNA)");
        if (sT.booted)
            keys = Press(1130, DPAD_RIGHT);
        if (sT.t == 1250)
        {
            Expect(gSaveFileSlot == 1 && IsName(sBen), "B is still the game of BEN");
            Expect(LoadHallOfFame() == SPECIES_PIKACHU, "with his own Hall of Fame");
        }
        keys |= Press(1260, DPAD_RIGHT);
        if (sT.t == 1380)
            keys |= A_BUTTON;
        if (sT.t > 1380 && sT.t < 1384)
            keys |= A_BUTTON;
        if (sT.t > 1500 && InField())
            Next();
        break;
    case 10:  // ANNA overwrites B on purpose: the Hall of Fame moves along
        keys = OpenSaveDialog() | Press(400, DPAD_DOWN) | Press(420, A_BUTTON) | Press(680, DPAD_UP) | Press(700, A_BUTTON);
        if (sT.t > 1200 && InField())
        {
            Expect(gSaveFileSlot == 1 && LoadHallOfFame() == SPECIES_EEVEE, "ANNA copied to B with her Hall of Fame");
            // like a save from before the change: the only Hall of Fame is in the first sector
            EraseFlashSector(SECTOR_ID_HOF_2);
            Expect(LoadHallOfFame() == SPECIES_EEVEE, "old save in B finds the old Hall of Fame");
            Next();
        }
        break;
    case 11:
        if (Restart())
        {
            Expect(gSaveFileSlot == 1 && IsName(sAnna), "menu opens with B (ANNA)");
            EraseFlashSector(SECTOR_ID_SAVEBLOCK2 + NUM_SECTORS_PER_SLOT + 3);   // damage B
            Next();
        }
        break;
    case 12:
        if (Restart())
        {
            Expect(gSaveFileSlot == 0 && IsName(sAnna) && SaveFile_GetStatus(1) == SAVE_STATUS_CORRUPT, "B damaged: the menu opens the good file A");
            LOG("problems: %d", sT.problems);
            LOG("DONE");
            Exit(sT.problems ? 1 : 0);
        }
        break;
    }
    return keys;
}
