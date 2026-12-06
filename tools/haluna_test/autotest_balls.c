// Pokemon Legenden Haluna - headless autopilot for the Haluna balls.
// Only compiled into the test ROM made by tools/haluna_test/run_trial_test.py --pilot balls:
// throws Island, Surf, Lava and Tiki Ball (quick throw with R) at weak wild Pokemon and checks
// that every catch ends up in the right ball. Screen dumps show the thrown balls.
#include "global.h"
#include "main.h"
#include "battle.h"
#include "battle_gimmick.h"
#include "battle_setup.h"
#include "event_data.h"
#include "event_object_movement.h"
#include "overworld.h"
#include "pokemon.h"
#include "script.h"
#include "script_pokemon_util.h"
#include "sprite.h"
#include "constants/battle.h"
#include "constants/characters.h"
#include "constants/flags.h"
#include "constants/items.h"
#include "constants/map_groups.h"
#include "constants/moves.h"
#include "constants/species.h"
#include "gba/isagbprint.h"
#include "../tools/haluna_test/screendump.h"

#define LOG(...) MgbaPrintf(MGBA_LOG_WARN, __VA_ARGS__)


#include "item.h"
#include "constants/pokeball.h"

enum { MODE_BOOT, MODE_SCENE, MODE_SETUP, MODE_BATTLE, MODE_DONE };
static EWRAM_DATA struct {
    u32 frame, modeFrames, quiet, lastHash, firstThrow, lastCb;
    u8 mode, opened, ball, ok, dumps;
} sT = {0};

static const struct { u16 item, ball, species; const char *name; } sBalls[] = {
    {ITEM_ISLAND_BALL, BALL_ISLAND, SPECIES_KOKOLU,   "Island Ball"},
    {ITEM_SURF_BALL,   BALL_SURF,   SPECIES_MAGIKARP, "Surf Ball"},
    {ITEM_LAVA_BALL,   BALL_LAVA,   SPECIES_GEODUDE,  "Lava Ball"},
    {ITEM_TIKI_BALL,   BALL_TIKI,   SPECIES_GASTLY,   "Tiki Ball"},
};
static const char *const sDumpTags[4][3] = {
    {"island_0", "island_1", "island_2"}, {"surf_0", "surf_1", "surf_2"},
    {"lava_0", "lava_1", "lava_2"}, {"tiki_0", "tiki_1", "tiki_2"},
};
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

static void LogText(const u8 *src)
{
    char buf[200];
    u32 h = 5381, i;
    for (i = 0; i < 400 && src[i] != EOS; i++)
        h = h * 33 + src[i];
    if (h == sT.lastHash)
        return;
    sT.lastHash = h;
    Decode(src, buf, sizeof(buf));
    if (buf[0])
        LOG("    text: \"%s\"", buf);
}


static void Exit(u32 code)
{
    register u32 r0 asm("r0") = code;
    asm volatile("swi 0x3" :: "r" (r0));
}

static bool32 InBattle(void) { return gMain.callback2 == BattleMainCB2; }

u16 HalunaAutotest_Keys(u16 real)
{
    u16 keys = 0;
    (void)real;
    if (!sT.opened) { MgbaOpen(); sT.opened = TRUE; LOG("Haluna balls autotest"); }
    sT.frame++; sT.modeFrames++;
    if (sT.frame > 40000) { LOG("TIMEOUT mode=%d ball=%d", sT.mode, sT.ball); Exit(1); }

    switch (sT.mode)
    {
    case MODE_BOOT:
        if (gMain.callback2 == CB2_Overworld
         && gSaveBlock1Ptr->location.mapGroup == MAP_GROUP(MAP_HALUNA_MUSCHELBUCHT_SPIELERHAUS_2F)
         && gSaveBlock1Ptr->location.mapNum == MAP_NUM(MAP_HALUNA_MUSCHELBUCHT_SPIELERHAUS_2F))
        {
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
        if (ArePlayerFieldControlsLocked())
        {
            sT.quiet = 0;
            keys = (sT.modeFrames % 24 < 4) ? A_BUTTON : 0;
        }
        else if (++sT.quiet > 90)
        {
            ScriptGiveMon(SPECIES_PIKACHU, 30, ITEM_NONE);
            FlagSet(FLAG_SYS_POKEMON_GET);
            sT.mode = MODE_SETUP; sT.modeFrames = 0;
        }
        break;

    case MODE_SETUP:
    {
        struct Pokemon *wild = &gParties[B_TRAINER_OPPONENT_A][0];
        u16 hp = 1;
        u32 status = STATUS1_SLEEP_TURN(3);
        if (gMain.callback2 != CB2_Overworld || ArePlayerFieldControlsLocked() || sT.modeFrames < 60)
        {
            keys = (sT.modeFrames % 30 < 4) ? B_BUTTON : 0;
            break;
        }
        if (sT.ball > 0)
            RemoveBagItem(sBalls[sT.ball - 1].item, CountTotalItemQuantityInBag(sBalls[sT.ball - 1].item));
        AddBagItem(sBalls[sT.ball].item, 5);
        CreateScriptedWildMon(sBalls[sT.ball].species, 3, ITEM_NONE);
        SetMonData(wild, MON_DATA_HP, &hp);
        SetMonData(wild, MON_DATA_STATUS, &status);
        BattleSetup_StartScriptedWildBattle();
        LOG("battle %d: throw %s at species %d", sT.ball, sBalls[sT.ball].name, sBalls[sT.ball].species);
        sT.mode = MODE_BATTLE; sT.modeFrames = 0; sT.firstThrow = 0; sT.dumps = 0;
        break;
    }

    case MODE_BATTLE:
        if (!InBattle())
        {
            if (sT.modeFrames > 600)
            {
                u8 n = CalculatePlayerPartyCount();
                struct Pokemon *mon = &gPlayerParty[n - 1];
                u32 ball = GetMonData(mon, MON_DATA_POKEBALL), species = GetMonData(mon, MON_DATA_SPECIES);
                bool32 good = n == sT.ball + 2 && ball == sBalls[sT.ball].ball && species == sBalls[sT.ball].species;
                LOG("  after battle: party %d, last mon species %d in ball %d -> %s", n, species, ball, good ? "ok" : "FAIL");
                sT.ok += good;
                if (++sT.ball == ARRAY_COUNT(sBalls))
                {
                    LOG(sT.ok == ARRAY_COUNT(sBalls) ? "DONE" : "FAIL: not all balls caught");
                    Exit(sT.ok == ARRAY_COUNT(sBalls) ? 0 : 1);
                }
                sT.mode = MODE_SETUP; sT.modeFrames = 0;
            }
            else
                keys = (sT.modeFrames % 30 < 4) ? B_BUTTON : 0;
            break;
        }
        LogText(gDisplayedStringBattle);
        if (sT.firstThrow && sT.dumps < 3 && sT.modeFrames == sT.firstThrow + (u32[]){30, 75, 160}[sT.dumps])
            ScreenDump(sDumpTags[sT.ball][sT.dumps++]);
        if (sT.modeFrames > 500 && sT.modeFrames % 90 < 4)
        {
            keys = R_BUTTON;   // throw the last used ball from the action menu
            if (!sT.firstThrow && sT.modeFrames % 90 == 0)
                sT.firstThrow = sT.modeFrames + 3;
        }
        else if (sT.modeFrames % 90 == 45 || (sT.modeFrames < 500 && sT.modeFrames % 30 == 0))
            keys = B_BUTTON;
        break;
    }
    return keys;
}
