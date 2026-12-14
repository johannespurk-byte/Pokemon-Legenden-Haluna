// Pokemon Legenden Haluna - headless autopilot: picking up an item on a sandbank of one tile while surfing
// (HalunaKorallenriff 21,17). Only compiled into the test ROM made by run_trial_test.py --pilot sandbank.
#include "global.h"
#include "main.h"
#include "battle.h"
#include "battle_main.h"
#include "battle_setup.h"
#include "field_screen_effect.h"
#include "string_util.h"
#include "event_data.h"
#include "event_object_movement.h"
#include "field_player_avatar.h"
#include "fieldmap.h"
#include "item.h"
#include "overworld.h"
#include "pokemon.h"
#include "pokedex.h"
#include "script.h"
#include "script_pokemon_util.h"
#include "constants/battle.h"
#include "constants/characters.h"
#include "constants/flags.h"
#include "constants/items.h"
#include "constants/map_groups.h"
#include "constants/moves.h"
#include "constants/opponents.h"
#include "constants/species.h"
#include "constants/vars.h"
#include "constants/event_objects.h"
#include "wild_encounter.h"
#include "wild_encounter_ow.h"
#include "haluna_ambience.h"
#include "gba/isagbprint.h"
#include "../tools/haluna_test/screendump.h"

#define LOG(...) MgbaPrintf(MGBA_LOG_WARN, __VA_ARGS__)

enum { MODE_BOOT, MODE_SETUP, MODE_PICK };
static EWRAM_DATA struct {
    u32 frame, modeFrames, quiet, lastTextHash, lastBattleHash;
    u8 mode, opened, problems;
} sT = {0};

static bool32 InBattle(void) { return gMain.callback2 == BattleMainCB2; }
static bool32 Locked(void) { return ArePlayerFieldControlsLocked(); }
static struct ObjectEvent *Player(void) { return &gObjectEvents[gPlayerAvatar.objectEventId]; }
static s16 PX(void) { return Player()->currentCoords.x - MAP_OFFSET; }
static s16 PY(void) { return Player()->currentCoords.y - MAP_OFFSET; }
static bool32 OnMap(u16 map) { return gSaveBlock1Ptr->location.mapGroup == (map >> 8) && gSaveBlock1Ptr->location.mapNum == (map & 0xFF); }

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
        else if (c == 0xAC) o = '?';
        else if (c == 0xAD) o = '.';
        else if (c == 0xAE) o = '-';
        else if (c == 0xB8) o = ',';
        else if (c == 0xFE || c == 0xFA || c == 0xFB) o = ' ';
        else if (c == 0xFC || c == 0xFD) { s++; continue; }
        out[n++] = o;
    }
    out[n] = 0;
}

static u32 Hash(const u8 *s)
{
    u32 h = 5381;
    for (u32 i = 0; i < 400 && s[i] != EOS; i++)
        h = h * 33 + s[i];
    return h;
}

static void LogText(void)
{
    char buf[220];
    const u8 *src = InBattle() ? gDisplayedStringBattle : gStringVar4;
    u32 h = Hash(src);
    if (InBattle() ? h == sT.lastBattleHash : h == sT.lastTextHash)
        return;
    if (InBattle()) sT.lastBattleHash = h; else sT.lastTextHash = h;
    Decode(src, buf, sizeof(buf));
    if (buf[0])
        LOG("    %s \"%s\"", InBattle() ? "battle:" : "text:", buf);
}

static void Expect(bool32 ok, const char *what)
{
    if (ok)
        LOG("  OK: %s", what);
    else
    {
        LOG("  PROBLEM: %s", what);
        sT.problems++;
    }
}

static void Exit(u32 code)
{
    register u32 r0 asm("r0") = code;
    asm volatile("swi 0x3" :: "r" (r0));
}


static struct ObjectEvent *Item(void)
{
    u32 i;
    for (i = 0; i < OBJECT_EVENTS_COUNT; i++)
        if (gObjectEvents[i].active && gObjectEvents[i].graphicsId == OBJ_EVENT_GFX_HALUNA_ITEM
         && gObjectEvents[i].currentCoords.x == 21 + MAP_OFFSET && gObjectEvents[i].currentCoords.y == 17 + MAP_OFFSET)
            return &gObjectEvents[i];
    return NULL;
}

u16 HalunaAutotest_Keys(u16 real)
{
    u16 keys = 0;
    (void)real;
    if (!sT.opened) { MgbaOpen(); sT.opened = TRUE; LOG("Haluna sandbank autotest (German)"); }
    gSaveBlock2Ptr->optionsLanguage = 1;
    sT.frame++; sT.modeFrames++;
    if (sT.frame > 60000) { LOG("TIMEOUT mode %d", sT.mode); Exit(1); }
    switch (sT.mode)
    {
    case MODE_BOOT:
        if (gMain.callback2 == CB2_Overworld && !Locked())
        {
            if (++sT.quiet > 90) { sT.mode = MODE_SETUP; sT.modeFrames = 0; }
            break;
        }
        sT.quiet = 0;
        if (sT.frame < 900)
            keys = (sT.frame % 20 < 4) ? START_BUTTON : 0;
        else if (sT.frame % 240 >= 120 && sT.frame % 240 < 124)
            keys = START_BUTTON;
        else
            keys = (sT.frame % 20 < 4) ? A_BUTTON : 0;
        break;

    case MODE_SETUP:
        FlagSet(FLAG_SYS_POKEMON_GET);
        VarSet(VAR_HALUNA_STORY, 2);
        ZeroPlayerPartyMons();
        ScriptGiveMon(SPECIES_MEWTWO, 60, ITEM_NONE);
        SetWarpDestination(MAP_GROUP(MAP_HALUNA_KORALLENRIFF), MAP_NUM(MAP_HALUNA_KORALLENRIFF), WARP_ID_NONE, 22, 17);
        DoWarp();
        sT.mode = MODE_PICK; sT.modeFrames = 0;
        break;
    case MODE_PICK:
        LogText();
        if (sT.modeFrames == 300)
        {
            LOG("  at %d,%d surfing %d item %d", PX(), PY(), TestPlayerAvatarFlags(PLAYER_AVATAR_FLAG_SURFING) != 0, Item() != NULL);
            Expect(TestPlayerAvatarFlags(PLAYER_AVATAR_FLAG_SURFING) && Item() != NULL, "surfing next to the sandbank");
            ScreenDump("a_before");
        }
        if (sT.modeFrames > 310 && sT.modeFrames < 330) keys = DPAD_LEFT;
        if (sT.modeFrames > 360 && sT.modeFrames < 365) keys = A_BUTTON;
        if (sT.modeFrames == 480) ScreenDump("b_found");
        if (sT.modeFrames > 600 && sT.modeFrames % 40 < 4 && Locked()) keys = A_BUTTON;
        if (sT.modeFrames == 1100)
        {
            ScreenDump("c_after");
            Expect(Item() == NULL && !Locked(), "the item is picked up");
            Expect(TestPlayerAvatarFlags(PLAYER_AVATAR_FLAG_SURFING) && PX() == 22 && PY() == 17, "still surfing");
        }
        if (sT.modeFrames > 1100 && sT.modeFrames < 1140) keys = DPAD_LEFT;
        if (sT.modeFrames == 1250)
        {
            LOG("  now at %d,%d surfing %d", PX(), PY(), TestPlayerAvatarFlags(PLAYER_AVATAR_FLAG_SURFING) != 0);
            LOG("%s: %d problems", sT.problems ? "FAIL" : "DONE", sT.problems);
            Exit(sT.problems != 0);
        }
        break;
    }
    return keys;
}
