// Pokemon Legenden Haluna - headless autopilot for the catch goals (tools/haluna_dexgoals/dexgoals.py).
// Only compiled into the test ROM made by tools/haluna_test/run_trial_test.py --pilot dexgoals:
// the player has the starter; with 45 species caught the first three rewards arrive by parcel without
// talking to anyone, with 200 species the next six (up to the Master Ball), with 330 species the three
// charms (Catching, Oval, Exp.). Before and after that Professor Marino only names the goal.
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
#include "money.h"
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
#include "gba/isagbprint.h"
#include "../tools/haluna_test/screendump.h"

#define LOG(...) MgbaPrintf(MGBA_LOG_WARN, __VA_ARGS__)
struct Phase { u16 map; s8 x, y; u16 faceKey; const char *name; u16 caught; };
static const struct Phase sPhases[] = {
    {MAP_HALUNA_MUSCHELBUCHT_STRANDLABOR, 6, 5, DPAD_UP, "45 caught", 45},
    {MAP_HALUNA_MUSCHELBUCHT_STRANDLABOR, 6, 5, DPAD_UP, "200 caught", 200},
    {MAP_HALUNA_MUSCHELBUCHT, 12, 14, DPAD_UP, "330 caught", 330},
    {MAP_HALUNA_MUSCHELBUCHT_STRANDLABOR, 6, 5, DPAD_UP, "talk, all done", 330},
};

enum { MODE_BOOT, MODE_SETUP, MODE_WARP, MODE_ARRIVE, MODE_FACE, MODE_RUN, MODE_DONE };
static EWRAM_DATA struct {
    u32 frame, modeFrames, quiet, battleFrames, lastTextHash, lastBattleHash;
    u16 lastStreak, dumped;
    u32 money;
    u8 mode, phase, opened, sawBattle, battles, problems, parcels;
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

static void LogVars(const char *tag)
{
    LOG("  [%s] rewards=%d caught=%d great=%d egg=%d ultra=%d coin=%d capsule=%d gold=%d caps=%d patch=%d master=%d", tag,
        VarGet(VAR_HALUNA_DEX_REWARDS), GetNationalPokedexCount(FLAG_GET_CAUGHT),
        CountTotalItemQuantityInBag(ITEM_GREAT_BALL), CountTotalItemQuantityInBag(ITEM_LUCKY_EGG),
        CountTotalItemQuantityInBag(ITEM_ULTRA_BALL), CountTotalItemQuantityInBag(ITEM_AMULET_COIN),
        CountTotalItemQuantityInBag(ITEM_ABILITY_CAPSULE), CountTotalItemQuantityInBag(ITEM_GOLD_BOTTLE_CAP),
        CountTotalItemQuantityInBag(ITEM_BOTTLE_CAP), CountTotalItemQuantityInBag(ITEM_ABILITY_PATCH),
        CountTotalItemQuantityInBag(ITEM_MASTER_BALL));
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

static const char *Tag(const char *suffix)
{
    static char tag[32];
    u32 n = 0;
    tag[n++] = 't';
    tag[n++] = '0' + sT.phase;
    tag[n++] = '_';
    while (*suffix && n < 31)
        tag[n++] = *suffix++;
    tag[n] = 0;
    return tag;
}

static const char *NumTag(const char *prefix, u32 num)
{
    static char tag[32];
    u32 n = 0;
    while (*prefix && n < 24)
        tag[n++] = *prefix++;
    tag[n++] = '0' + (num / 10) % 10;
    tag[n++] = '0' + num % 10;
    tag[n] = 0;
    return tag;
}

static void Exit(u32 code)
{
    register u32 r0 asm("r0") = code;
    asm volatile("swi 0x3" :: "r" (r0));
}

static void Setup(void)
{
    FlagSet(FLAG_SYS_POKEMON_GET);
    FlagSet(FLAG_SYS_POKEDEX_GET);
    FlagSet(FLAG_HALUNA_RECEIVED_STARTER);
    EnableNationalPokedex();
    ZeroPlayerPartyMons();
    ScriptGiveMon(SPECIES_MEWTWO, 50, ITEM_NONE);
    sT.money = GetMoney(&gSaveBlock1Ptr->money);
    LogVars("start");
}

static void Catch(u32 count)
{
    u32 n;
    for (n = 1; n <= count; n++)
    {
        GetSetPokedexFlag(n, FLAG_SET_SEEN);
        GetSetPokedexFlag(n, FLAG_SET_CAUGHT);
    }
}

static void Warp(void)
{
    const struct Phase *ph = &sPhases[sT.phase];
    LOG("PHASE %d %s: stand %d,%d", sT.phase, ph->name, ph->x, ph->y);
    Catch(sPhases[sT.phase].caught);
    HealPlayerParty();
    SetWarpDestination(ph->map >> 8, ph->map & 0xFF, WARP_ID_NONE, ph->x, ph->y);
    DoWarp();
    sT.mode = MODE_ARRIVE; sT.modeFrames = 0; sT.quiet = 0;
}

static void Check(void)
{
    static const u32 sMoney[] = {6000, 46000, 84000, 84000};
    LogVars(sPhases[sT.phase].name);
    Expect(GetMoney(&gSaveBlock1Ptr->money) - sT.money == sMoney[sT.phase], "money of the goals");
    switch (sT.phase)
    {
    case 0:
        Expect(VarGet(VAR_HALUNA_DEX_REWARDS) == 3, "three rewards for 45 species (goals 10, 25, 40)");
        Expect(CountTotalItemQuantityInBag(ITEM_GREAT_BALL) == 10 && CheckBagHasItem(ITEM_LUCKY_EGG, 1)
            && CountTotalItemQuantityInBag(ITEM_ULTRA_BALL) == 10, "10 Great Balls, Lucky Egg, 10 Ultra Balls");
        Expect(!CheckBagHasItem(ITEM_AMULET_COIN, 1), "no reward for the 60 goal yet");
        break;
    case 1:
        Expect(VarGet(VAR_HALUNA_DEX_REWARDS) == 9, "nine rewards with 200 species");
        Expect(CheckBagHasItem(ITEM_AMULET_COIN, 1) && CheckBagHasItem(ITEM_ABILITY_CAPSULE, 1)
            && CheckBagHasItem(ITEM_GOLD_BOTTLE_CAP, 1) && CountTotalItemQuantityInBag(ITEM_BOTTLE_CAP) == 3
            && CheckBagHasItem(ITEM_ABILITY_PATCH, 1), "Amulet Coin, Ability Capsule, Gold Bottle Cap, 3 Bottle Caps, Ability Patch");
        Expect(CountTotalItemQuantityInBag(ITEM_MASTER_BALL) == 1, "Master Ball for 200 species");
        Expect(!CheckBagHasItem(ITEM_CATCHING_CHARM, 1), "no reward for the 240 goal yet");
        break;
    case 2:
        Expect(VarGet(VAR_HALUNA_DEX_REWARDS) == 12, "all twelve rewards with 330 species");
        Expect(CheckBagHasItem(ITEM_CATCHING_CHARM, 1) && CheckBagHasItem(ITEM_OVAL_CHARM, 1)
            && CheckBagHasItem(ITEM_EXP_CHARM, 1), "Catching Charm, Oval Charm, Exp. Charm");
        Expect(CountTotalItemQuantityInBag(ITEM_MASTER_BALL) == 1, "still one Master Ball");
        Expect(sT.parcels == 3, "three parcels came by themselves");
        break;
    case 3:
        Expect(VarGet(VAR_HALUNA_DEX_REWARDS) == 12, "the professor gives nothing twice");
        break;
    }
}

static void Next(void)
{
    sT.phase++;
    sT.mode = sT.phase < ARRAY_COUNT(sPhases) ? MODE_WARP : MODE_DONE;
    sT.modeFrames = 0;
}

static void Run(void)
{
    sT.mode = MODE_RUN; sT.quiet = 0; sT.modeFrames = 0; sT.sawBattle = FALSE; sT.battles = 0; sT.dumped = 0;
    sT.lastStreak = 0xFFFF;
}

u16 HalunaAutotest_Keys(u16 real)
{
    u16 keys = 0;
    (void)real;
    if (!sT.opened) { MgbaOpen(); sT.opened = TRUE; LOG("Haluna catch goals autotest (German)"); }
    gSaveBlock2Ptr->optionsLanguage = 1;
    sT.frame++; sT.modeFrames++;
    if (sT.frame > 3000000) { LOG("TIMEOUT phase %d mode %d", sT.phase, sT.mode); LogVars("timeout"); Exit(1); }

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
        LOG("new game ready after %d frames", sT.frame);
        Setup();
        sT.phase = 0;
        sT.mode = MODE_WARP;
        break;

    case MODE_WARP:
        if (gMain.callback2 == CB2_Overworld && !Locked())
            Warp();
        break;

    case MODE_ARRIVE:
        if (gMain.callback2 == CB2_Overworld && Locked() && sT.modeFrames > 60 && sT.phase != 3 && ScriptContext_IsEnabled())
        {
            LOG("  the parcel comes by itself");
            sT.parcels++;
            Run();
            break;
        }
        if (gMain.callback2 != CB2_Overworld || Locked())
        {
            sT.quiet = 0;
            if (sT.modeFrames > 900)
            {
                LOG("  PROBLEM: field stays locked on arrival");
                sT.problems++;
                Next();
            }
            break;
        }
        if (++sT.quiet < 40)
            break;
        if (PX() != sPhases[sT.phase].x || PY() != sPhases[sT.phase].y)
        {
            LOG("  PROBLEM: player at %d,%d", PX(), PY());
            sT.problems++;
        }
        ScreenDump(Tag("arrive"));
        sT.mode = MODE_FACE; sT.modeFrames = 0;
        break;

    case MODE_FACE:
    {
        u16 key = sPhases[sT.phase].faceKey;
        if (Locked() || InBattle())
            Run();
        else if (Player()->facingDirection != DIR_NORTH)
            keys = (sT.modeFrames % 20 < 6) ? key : 0;
        else if (sT.modeFrames % 30 < 4)
            keys = A_BUTTON;
        if (sT.mode == MODE_FACE && sT.modeFrames > 300)
        {
            LOG("  PROBLEM: no reaction at %d,%d", PX(), PY());
            sT.problems++;
            Next();
        }
        break;
    }

    case MODE_RUN:
        if (InBattle())
        {
            if (!sT.sawBattle)
            {
                sT.sawBattle = TRUE; sT.battleFrames = 0; sT.battles++;
            }
            sT.battleFrames++;
            if (sT.battleFrames == 200)
            {
                struct Pokemon *opp = &gParties[B_TRAINER_OPPONENT_A][0];
                LOG("    BATTLE %d trainer=%d lead species=%d level=%d (player level %d)", sT.battles,
                    TRAINER_BATTLE_PARAM.opponentA, GetMonData(opp, MON_DATA_SPECIES), GetMonData(opp, MON_DATA_LEVEL),
                    GetMonData(&gPlayerParty[0], MON_DATA_LEVEL));
                if (sT.battles == 1 || sT.battles == 11 || sT.battles == 20 || sT.phase == 2)
                    ScreenDump(Tag(NumTag("battle", sT.battles)));
            }
            LogText();
            sT.quiet = 0;
            keys = (sT.modeFrames % 16 < 4) ? A_BUTTON : 0;
        }
        else if (Locked() || gMain.callback2 != CB2_Overworld)
        {
            sT.sawBattle = FALSE;
            LogText();
            if (gMain.callback2 == CB2_Overworld && sT.modeFrames > 60)
            {   // a few dumps per talk: the count, the rewards
                if (sT.dumped < 6 && sT.modeFrames % 120 == 0)
                {
                    ScreenDump(Tag(NumTag("text", sT.dumped)));
                    sT.dumped++;
                }
            }
            sT.quiet = 0;
            keys = (sT.modeFrames % 16 < 4) ? A_BUTTON : 0;
        }
        else if (++sT.quiet > 90)
        {
            ScreenDump(Tag("after"));
            Check();
            Next();
        }
        if (sT.mode == MODE_RUN && sT.modeFrames > 1500000)
        {
            LOG("  PROBLEM: run timeout");
            sT.problems++;
            Next();
        }
        break;

    case MODE_DONE:
        if (sT.modeFrames == 1)
        {
            LogVars("final");
            LOG("FINAL: %d problems", sT.problems);
        }
        if (sT.modeFrames > 60)
        {
            LOG("DONE");
            Exit(0);
        }
        break;
    }
    return keys;
}
