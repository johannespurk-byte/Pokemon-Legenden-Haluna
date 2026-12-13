// Pokemon Legenden Haluna - headless check of the sign of Team Ebbe (tools/haluna_ui/ebbe_sign.py).
// Only compiled into the test ROM made by tools/haluna_test/run_trial_test.py --pilot ebbe.
// Visits the banner of every camp and reads it, then beats the squad leader at the reef: pictures of
// the battle transition, and the banner has to be gone with the crew.
#include "global.h"
#include "main.h"
#include "battle.h"
#include "event_data.h"
#include "event_object_movement.h"
#include "field_player_avatar.h"
#include "field_screen_effect.h"
#include "overworld.h"
#include "pokemon.h"
#include "script.h"
#include "script_pokemon_util.h"
#include "constants/event_objects.h"
#include "constants/flags.h"
#include "constants/map_groups.h"
#include "constants/moves.h"
#include "constants/species.h"
#include "constants/vars.h"
#include "../tools/haluna_test/screendump.h"

#define LOG(...) MgbaPrintf(MGBA_LOG_WARN, __VA_ARGS__)
enum { BOOT, HOME, GO, CAMP, LEADER, FIGHT, AFTER };
static EWRAM_DATA struct { u32 frame, t, quiet, camp, shots, problems; u8 mode, opened, fought; } sT = {0};

// standing below the banner; the reef comes last
static const struct { const char *tag; u16 map; s8 x, y; } sCamps[] =
{
    {"crater", MAP_HALUNA_GLUTKRATER, 14, 18},
    {"ruins", MAP_HALUNA_DSCHUNGELRUINEN, 11, 5},
    {"cave", MAP_HALUNA_SALZHOEHLE, 27, 4},
    {"chamber", MAP_HALUNA_SALZHOEHLE_KRISTALLKAMMER, 9, 16},
    {"reef", MAP_HALUNA_KORALLENRIFF, 19, 15},
};

static void Exit(u32 code)
{
    register u32 r0 asm("r0") = code;
    asm volatile("swi 0x3" :: "r" (r0));
}

static void Dump(const char *prefix, u32 n)
{
    char tag[16];
    u32 i = 0;
    while (*prefix)
        tag[i++] = *prefix++;
    tag[i++] = '0' + n / 10 % 10;
    tag[i++] = '0' + n % 10;
    tag[i] = 0;
    ScreenDump(tag);
}

static u32 Banners(void)
{
    u32 i, n = 0;
    for (i = 0; i < OBJECT_EVENTS_COUNT; i++)
        if (gObjectEvents[i].active && gObjectEvents[i].graphicsId == OBJ_EVENT_GFX_HALUNA_EBBE_FLAG)
            n++;
    return n;
}

u16 HalunaAutotest_Keys(u16 real)
{
    u16 keys = 0;
    u32 i;
    bool32 field = gMain.callback2 == CB2_Overworld && !ArePlayerFieldControlsLocked();
    (void)real;
    if (!sT.opened) { MgbaOpen(); sT.opened = TRUE; }
    gSaveBlock2Ptr->optionsLanguage = 1;
    sT.frame++; sT.t++;
    if (sT.frame > 90000) { LOG("TIMEOUT mode=%d camp=%d", sT.mode, sT.camp); Exit(1); }
    switch (sT.mode)
    {
    case BOOT:
        if (gMain.callback2 == CB2_Overworld
         && gSaveBlock1Ptr->location.mapGroup == MAP_GROUP(MAP_HALUNA_MUSCHELBUCHT_SPIELERHAUS_2F)
         && gSaveBlock1Ptr->location.mapNum == MAP_NUM(MAP_HALUNA_MUSCHELBUCHT_SPIELERHAUS_2F))
        {
            sT.mode = HOME; sT.t = 0;
            break;
        }
        if (sT.frame < 900)
            keys = (sT.frame % 20 < 4) ? START_BUTTON : 0;
        else if (sT.frame % 240 >= 120 && sT.frame % 240 < 124)
            keys = START_BUTTON;
        else
            keys = (sT.frame % 20 < 4) ? A_BUTTON : 0;
        break;
    case HOME:
        if (ArePlayerFieldControlsLocked())
        {
            sT.quiet = 0;
            keys = (sT.t % 24 < 4) ? A_BUTTON : 0;
        }
        else if (++sT.quiet > 90)
        {
            struct Pokemon *mon = &gParties[B_TRAINER_PLAYER][0];
            u16 move = MOVE_PSYCHIC;
            u8 pp = 60;
            ScriptGiveMon(SPECIES_MEWTWO, 100, ITEM_NONE);
            for (i = 0; i < MAX_MON_MOVES; i++)
            {
                SetMonData(mon, MON_DATA_MOVE1 + i, &move);
                SetMonData(mon, MON_DATA_PP1 + i, &pp);
            }
            FlagSet(FLAG_SYS_POKEMON_GET);
            sT.mode = GO; sT.t = 0;
        }
        break;
    case GO:
        VarSet(VAR_REPEL_STEP_COUNT, 250);
        SetWarpDestination(sCamps[sT.camp].map >> 8, sCamps[sT.camp].map & 0xFF, WARP_ID_NONE, sCamps[sT.camp].x, sCamps[sT.camp].y);
        DoWarp();
        ResetInitialPlayerAvatarState();
        sT.mode = CAMP; sT.t = 0;
        break;
    case CAMP:
        if (sT.t < 200) break;
        VarSet(VAR_REPEL_STEP_COUNT, 250);   // no wild Pokemon walking into the test
        if (sT.t == 200)
        {
            LOG("%s: %d banners, map %d.%d, frame %d", sCamps[sT.camp].tag, Banners(), gSaveBlock1Ptr->location.mapGroup, gSaveBlock1Ptr->location.mapNum, sT.frame);
            if (Banners() == 0) { LOG("PROBLEM no banner"); sT.problems++; }
        }
        if (sT.t < 206) keys = DPAD_UP;
        if (sT.t == 240) Dump(sCamps[sT.camp].tag, 0);
        if (sT.t == 250) keys = A_BUTTON;
        if (sT.t == 400)
        {
            Dump(sCamps[sT.camp].tag, 1);
            if (!ArePlayerFieldControlsLocked()) { LOG("PROBLEM banner does not answer"); sT.problems++; }
        }
        if (sT.t > 420 && sT.t < 560) keys = (sT.t % 30 < 4) ? B_BUTTON : 0;
        if (sT.t > 700 && sT.t < 1500 && sT.t % 200 == 0)
        {
            LOG("still busy: callback2 %x, locked %d", (u32)gMain.callback2, ArePlayerFieldControlsLocked());
            Dump("busy", sT.t / 200);
        }
        if (sT.t >= 600 && field)
        {
            sT.t = 0;
            if (++sT.camp < ARRAY_COUNT(sCamps)) sT.mode = GO;
            else sT.mode = LEADER;
        }
        break;
    case LEADER:   // one step to the right, then talk until the battle starts
        if (sT.t < 30)
            keys = DPAD_RIGHT;
        else if (gMain.callback2 == CB2_Overworld)
            keys = (sT.t % 30 < 4) ? A_BUTTON : 0;
        else
        {
            sT.mode = FIGHT; sT.t = 0;
        }
        break;
    case FIGHT:
        if (gMain.callback2 != BattleMainCB2 && !sT.fought)   // the transition
        {
            if (sT.t % 16 == 0 && sT.shots < 16) Dump("t", sT.shots++);
            break;
        }
        if (gMain.callback2 == BattleMainCB2)
        {
            if (!sT.fought) { sT.fought = TRUE; sT.t = 0; }
            if (sT.t == 120) Dump("trainer", 0);
            if (gBattleMons[1].hp > 1) gBattleMons[1].hp = 1;
        }
        keys = (sT.t % 20 < 4) ? A_BUTTON : 0;
        if (gMain.callback2 == CB2_Overworld) { sT.mode = AFTER; sT.t = 0; }
        break;
    case AFTER:
        keys = (sT.t % 30 < 4) ? A_BUTTON : 0;
        if (sT.t > 300 && FlagGet(FLAG_HALUNA_REEF_CLEARED) && field)
        {
            Dump("gone", 0);
            LOG("reef after the battle: %d banners", Banners());
            if (Banners()) { LOG("PROBLEM banner still there"); sT.problems++; }
            LOG("DONE: %d problems", sT.problems);
            Exit(sT.problems);
        }
        break;
    }
    return keys;
}
