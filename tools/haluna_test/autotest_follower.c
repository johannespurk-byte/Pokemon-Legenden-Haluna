// "follower" pilot: L calls the follower into its ball and out again (boot code from autotest_select.c).
// Pokemon Legenden Haluna - headless autopilot for several items on SELECT (src/haluna_select.c).
// Only compiled into the test ROM made by tools/haluna_test/run_trial_test.py --pilot select.
#include "global.h"
#include "international_string_util.h"
#include "main.h"
#include "event_data.h"
#include "event_object_movement.h"
#include "fieldmap.h"
#include "overworld.h"
#include "pokemon.h"
#include "script.h"
#include "script_pokemon_util.h"
#include "field_screen_effect.h"
#include "item.h"
#include "constants/items.h"
#include "constants/vars.h"
#include "string_util.h"
#include "constants/characters.h"
#include "constants/flags.h"
#include "constants/map_groups.h"
#include "constants/species.h"
#include "constants/event_objects.h"
#include "gba/isagbprint.h"
#include "option_menu.h"
#include "text.h"
#include "field_player_avatar.h"
#include "haluna_pad.h"
#include "haluna_select.h"
#include "item_menu.h"
#include "haluna_quests.h"
#include "haluna_lang.h"
#include "strings.h"
#include "field_effect.h"
#include "constants/heal_locations.h"
#include "../tools/haluna_test/screendump.h"
#include "battle_setup.h"
#include "haluna_starters.h"
#include "constants/opponents.h"

#include "wild_encounter_ow.h"
#include "constants/event_object_movement.h"
#define TEST_X 5
#define TEST_Y 4
#define LOG(...) MgbaPrintf(MGBA_LOG_WARN, __VA_ARGS__)

enum { MODE_BOOT, MODE_SCENE, MODE_MENU, MODE_DEXNAV, MODE_VIAL, MODE_TEMPO, MODE_LEAGUE, MODE_ITEM, MODE_PAD, MODE_DONE };
static EWRAM_DATA struct {
    u32 frame, modeFrames, quiet, lastHash;
    u8 mode, opened, op;
    u32 lastCb;
    s16 x0;
} sT = {0};

static struct ObjectEvent *Player(void) { return &gObjectEvents[gPlayerAvatar.objectEventId]; }
static s16 PX(void) { return Player()->currentCoords.x - MAP_OFFSET; }
static s16 PY(void) { return Player()->currentCoords.y - MAP_OFFSET; }

static void Decode(const u8 *s, char *out, u32 max)
{
    u32 n = 0;
    for (; *s != EOS && n + 1 < max; s++)
    {
        u8 c = *s;
        char o = '?';
        if (c == 0) o = ' ';
        else if (c >= 0xBB && c <= 0xD4) o = 'A' + (c - 0xBB);
        else if (c >= 0xD5 && c <= 0xEE) o = 'a' + (c - 0xD5);
        else if (c >= 0xA1 && c <= 0xAA) o = '0' + (c - 0xA1);
        else if (c == 0xAB) o = '!';
        else if (c == 0xAD) o = '.';
        else if (c == 0xB8) o = ',';
        else if (c == 0xFE || c == 0xFA || c == 0xFB) o = ' ';
        else if (c == 0xFC || c == 0xFD) { s++; continue; }
        out[n++] = o;
    }
    out[n] = 0;
}

static void LogText(void)
{
    char buf[200];
    u32 h = 5381, i;
    for (i = 0; i < 400 && gStringVar4[i] != EOS; i++)
        h = h * 33 + gStringVar4[i];
    if (h == sT.lastHash)
        return;
    sT.lastHash = h;
    Decode(gStringVar4, buf, sizeof(buf));
    if (buf[0])
        LOG("    text: \"%s\"", buf);
}

static void Exit(u32 code)
{
    register u32 r0 asm("r0") = code;
    asm volatile("swi 0x3" :: "r" (r0));
}

static void LogSlots(void)
{
    u16 *m = gSaveBlock1Ptr->moreRegisteredItems;
    LOG("slots: %d | %d %d %d %d %d %d %d", gSaveBlock1Ptr->registeredItem, m[0], m[1], m[2], m[3], m[4], m[5], m[6]);
}

static void Check(bool32 ok)
{
    if (!ok) { LOG("  ERROR"); sT.op++; }
}

// from how far a wild Pokemon that looks at the walking player notices them
static void Views(void)
{
    struct ObjectEvent wild = *Player();
    u32 d, far = 0;
    wild.graphicsId = OBJ_EVENT_GFX_SPECIES(PIKACHU);
    wild.movementType = MOVEMENT_TYPE_FLEE_PLAYER_OWE;
    wild.facingDirection = DIR_SOUTH;
    for (d = 1; d < 9; d++)
    {
        wild.currentCoords.y = Player()->currentCoords.y - d;
        if (CanAwareOWESeePlayer(&wild))
            far = d;
    }
    LOG("  a wild Pokemon sees the player from %d tiles", far);
    Check(far == (FlagGet(FLAG_HALUNA_FOLLOWER_IN_BALL) ? 2 : 4));
}

u16 HalunaAutotest_Keys(u16 real)
{
    u16 keys = 0;
    (void)real;
    if (!sT.opened) { MgbaOpen(); sT.opened = TRUE; LOG("Haluna follower autotest (German)"); }
    gSaveBlock2Ptr->optionsLanguage = 1;   // this pilot plays in German (the other pilots in English)
    sT.frame++; sT.modeFrames++;
    if (sT.frame > 60000) { LOG("TIMEOUT mode=%d", sT.mode); Exit(1); }

    if ((u32)gMain.callback2 != sT.lastCb)
    {
        sT.lastCb = (u32)gMain.callback2;
        if (sT.mode != MODE_BOOT)
            LOG("  callback2 -> 0x%08x", sT.lastCb);
    }

    switch (sT.mode)
    {
    case MODE_BOOT:
        if (gMain.callback2 == CB2_Overworld
         && gSaveBlock1Ptr->location.mapGroup == MAP_GROUP(MAP_HALUNA_MUSCHELBUCHT_SPIELERHAUS_2F)
         && gSaveBlock1Ptr->location.mapNum == MAP_NUM(MAP_HALUNA_MUSCHELBUCHT_SPIELERHAUS_2F))
        {
            LOG("new game: bedroom at %d,%d facing %d after %d frames, woke_up=%d", PX(), PY(),
                Player()->facingDirection, sT.frame, FlagGet(FLAG_HALUNA_WOKE_UP));
            sT.mode = MODE_SCENE; sT.modeFrames = 0; sT.quiet = 0;
            break;
        }
        if (sT.frame < 900)
            keys = (sT.frame % 20 < 4) ? START_BUTTON : 0;
        else if (sT.frame % 240 >= 120 && sT.frame % 240 < 124)
            keys = START_BUTTON;
        else
            keys = (sT.frame % 20 < 4) ? A_BUTTON : 0;
        break;

    case MODE_SCENE:
        if (sT.modeFrames == 30) ScreenDump("bedroom_start");
        if (ArePlayerFieldControlsLocked())
        {
            LogText();
            sT.quiet = 0;
            keys = (sT.modeFrames % 24 < 4) ? A_BUTTON : 0;
        }
        else if (++sT.quiet > 90)
        {
            LOG("scene over: player at %d,%d facing %d, woke_up=%d", PX(), PY(), Player()->facingDirection,
                FlagGet(FLAG_HALUNA_WOKE_UP));
            ScreenDump("bedroom_after");
            ScriptGiveMon(SPECIES_PIKACHU, 5, ITEM_NONE);
            FlagSet(FLAG_SYS_POKEMON_GET);
            sT.mode = MODE_MENU; sT.modeFrames = 0; sT.op = 0;
        }
        break;

    case MODE_MENU:
    {
        u32 f = sT.modeFrames;
        struct ObjectEvent *fo = GetFollowerObject();
        if (f == 1)
        {
            AddBagItem(ITEM_ISLAND_PAD, 1);
            SetWarpDestination(MAP_GROUP(MAP_HALUNA_ROUTE_1), MAP_NUM(MAP_HALUNA_ROUTE_1), WARP_ID_NONE, TEST_X, TEST_Y);
            DoWarp();
        }
        VarSet(VAR_REPEL_STEP_COUNT, 200);   // no wild battle in between
        // walk up and down in short steps
        #define WALK(a, n) if (f >= (a) && f < (a) + (n)) keys = (((f - (a)) / 34) & 1) ? DPAD_LEFT : DPAD_RIGHT;
        #define REPORT(what) LOG("%s: in ball %d, follower %s, player %d,%d follower %d,%d, locked %d", what, FlagGet(FLAG_HALUNA_FOLLOWER_IN_BALL), \
            fo == NULL ? "none" : fo->invisible ? "hidden" : "visible", PX(), PY(), fo ? fo->currentCoords.x - MAP_OFFSET : -1, fo ? fo->currentCoords.y - MAP_OFFSET : -1, ArePlayerFieldControlsLocked())
        WALK(300, 136)
        if (f == 500) { REPORT("1 out"); Views(); ScreenDump("out"); }
        if (f == 520) { LOG("hint flag %d (1)", FlagGet(FLAG_HALUNA_FOLLOWER_HINT)); }
        if (f >= 800 && f < 803) keys = L_BUTTON;
        if (f == 812) ScreenDump("recall");
        if (f == 900) { REPORT("2 recalled"); Views(); ScreenDump("in_ball"); Check(FlagGet(FLAG_HALUNA_FOLLOWER_IN_BALL) && fo && fo->invisible); }
        WALK(920, 136)
        if (f == 1120) { REPORT("3 walked without"); ScreenDump("walked"); Check(fo && fo->invisible); }
        if (f == 1130) { SetWarpDestination(MAP_GROUP(MAP_HALUNA_ROUTE_1), MAP_NUM(MAP_HALUNA_ROUTE_1), WARP_ID_NONE, TEST_X, TEST_Y); DoWarp(); }
        WALK(1400, 136)
        if (f == 1600) { REPORT("4 after a warp"); Check(fo && fo->invisible); }
        // in the middle of a step
        if (f >= 1610 && f < 1700) keys = DPAD_RIGHT;
        if (f >= 1620 && f < 1623) keys |= L_BUTTON;
        if (f == 1630) ScreenDump("release");
        WALK(1720, 136)
        if (f == 1900) { REPORT("5 out again"); ScreenDump("out_again"); Check(!FlagGet(FLAG_HALUNA_FOLLOWER_IN_BALL) && fo && !fo->invisible); }
        if (f > 1910) { sT.mode = MODE_DONE; sT.modeFrames = 0; }
        break;
    }

    case MODE_DONE:
        LOG("DONE: player at %d,%d, %d errors", PX(), PY(), sT.op);
        Exit(sT.op != 0);
        break;
    }
    return keys;
}
