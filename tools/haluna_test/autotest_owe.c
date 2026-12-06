// Pokemon Legenden Haluna - headless autopilot for the wild Pokemon in the overworld.
// Only compiled into the test ROM made by tools/haluna_test/run_trial_test.py --pilot owe:
// wild Pokemon with several looks get a random form (Flabebe colors, Minior, Shellos, ...),
// and on Route 1 wild Pokemon spawn, notice the player and call out (gHalunaNoticeCries);
// the surf ambience plays there (gHalunaAmbiencePlayed).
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
enum { MODE_BOOT, MODE_SETUP, MODE_WALK, MODE_DONE };
static EWRAM_DATA struct {
    u32 frame, modeFrames, quiet, lastTextHash, lastBattleHash;
    u16 seen[16];
    u8 mode, opened, problems, battles, sawBattle, nSeen, dumps;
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

static u32 CountForms(u16 species, const u16 *forms, u32 nForms)
{
    u32 i, j, seen = 0, n = 0;
    for (i = 0; i < 60; i++)
    {
        u16 got;
        CreateWildMon(species, 20);
        got = GetMonData(&gParties[B_TRAINER_OPPONENT_A][0], MON_DATA_SPECIES);
        for (j = 0; j < nForms; j++)
            if (forms[j] == got && !(seen & (1u << j))) { seen |= 1u << j; n++; }
    }
    return n;
}

static void FormTest(void)
{
    static const u16 flabebe[] = {SPECIES_FLABEBE_RED, SPECIES_FLABEBE_YELLOW, SPECIES_FLABEBE_ORANGE, SPECIES_FLABEBE_BLUE, SPECIES_FLABEBE_WHITE};
    static const u16 minior[] = {SPECIES_MINIOR_METEOR_RED, SPECIES_MINIOR_METEOR_ORANGE, SPECIES_MINIOR_METEOR_YELLOW, SPECIES_MINIOR_METEOR_GREEN,
                                 SPECIES_MINIOR_METEOR_BLUE, SPECIES_MINIOR_METEOR_INDIGO, SPECIES_MINIOR_METEOR_VIOLET};
    static const u16 shellos[] = {SPECIES_SHELLOS_WEST, SPECIES_SHELLOS_EAST};
    static const u16 squawk[] = {SPECIES_SQUAWKABILLY_GREEN, SPECIES_SQUAWKABILLY_BLUE, SPECIES_SQUAWKABILLY_YELLOW, SPECIES_SQUAWKABILLY_WHITE};
    static const u16 tatsu[] = {SPECIES_TATSUGIRI_CURLY, SPECIES_TATSUGIRI_DROOPY, SPECIES_TATSUGIRI_STRETCHY};
    static const u16 indeedee[] = {SPECIES_INDEEDEE_M, SPECIES_INDEEDEE_F};
    u32 n;
    n = CountForms(SPECIES_FLABEBE, flabebe, 5);       LOG("  Flabebe forms %d/5", n);      Expect(n == 5, "Flabebe in all five flower colors");
    n = CountForms(SPECIES_MINIOR, minior, 7);         LOG("  Minior forms %d/7", n);       Expect(n == 7, "Minior in all seven colors");
    n = CountForms(SPECIES_SHELLOS, shellos, 2);       LOG("  Shellos forms %d/2", n);      Expect(n == 2, "Shellos West and East");
    n = CountForms(SPECIES_SQUAWKABILLY, squawk, 4);   LOG("  Squawkabilly forms %d/4", n); Expect(n == 4, "Squawkabilly in all four plumages");
    n = CountForms(SPECIES_TATSUGIRI, tatsu, 3);       LOG("  Tatsugiri forms %d/3", n);    Expect(n == 3, "Tatsugiri in all three forms");
    n = CountForms(SPECIES_INDEEDEE, indeedee, 2);     LOG("  Indeedee forms %d/2", n);     Expect(n == 2, "Indeedee male and female");
    ZeroEnemyPartyMons();
}

static void LogOWEs(void)
{
    u32 i, j;
    for (i = 0; i < OBJECT_EVENTS_COUNT; i++)
    {
        struct ObjectEvent *o = &gObjectEvents[i];
        if (!o->active || !IsOverworldWildEncounter(o, OWE_ANY))
            continue;
        u16 sp = (o->graphicsId & ~OBJ_EVENT_MON) & 0x0FFF;
        for (j = 0; j < sT.nSeen && sT.seen[j] != sp; j++)
            ;
        if (j == sT.nSeen && sT.nSeen < ARRAY_COUNT(sT.seen))
        {
            sT.seen[sT.nSeen++] = sp;
            LOG("    wild Pokemon on the map: species %d gfx 0x%04x at %d,%d", sp, o->graphicsId, o->currentCoords.x - MAP_OFFSET, o->currentCoords.y - MAP_OFFSET);
        }
    }
}

u16 HalunaAutotest_Keys(u16 real)
{
    u16 keys = 0;
    (void)real;
    if (!sT.opened) { MgbaOpen(); sT.opened = TRUE; LOG("Haluna overworld wild Pokemon autotest"); }
    gSaveBlock2Ptr->optionsLanguage = 1;
    sT.frame++; sT.modeFrames++;
    if (sT.frame > 400000) { LOG("TIMEOUT mode %d", sT.mode); Exit(1); }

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
        FlagSet(FLAG_SYS_POKEMON_GET);
        FlagSet(FLAG_HALUNA_RECEIVED_STARTER);
        VarSet(VAR_HALUNA_STORY, 2);
        ZeroPlayerPartyMons();
        ScriptGiveMon(SPECIES_MEWTWO, 60, ITEM_NONE);
        gSaveBlock2Ptr->optionsBattleStyle = OPTIONS_BATTLE_STYLE_SET;
        FormTest();
        LOG("PHASE walk on Route 1");
        SetWarpDestination(MAP_GROUP(MAP_HALUNA_ROUTE_1), MAP_NUM(MAP_HALUNA_ROUTE_1), WARP_ID_NONE, 14, 20);
        DoWarp();
        sT.mode = MODE_WALK; sT.modeFrames = 0;
        break;

    case MODE_WALK:
        if (InBattle())
        {
            if (!sT.sawBattle) { sT.sawBattle = TRUE; sT.battles++; LOG("    battle %d with species %d", sT.battles, GetMonData(&gParties[B_TRAINER_OPPONENT_A][0], MON_DATA_SPECIES)); }
            keys = (sT.modeFrames % 16 < 4) ? A_BUTTON : 0;
            break;
        }
        sT.sawBattle = FALSE;
        if (gMain.callback2 != CB2_Overworld)
            break;
        if (Locked())
        {
            keys = (sT.modeFrames % 16 < 4) ? A_BUTTON : 0;
            break;
        }
        if (sT.modeFrames < 200)
            break;
        LogOWEs();
        if (sT.modeFrames % 700 == 0 && sT.dumps < 8)
        {
            char tag[6] = {'w', 'a', 'l', 'k', '0', 0};
            tag[4] = '0' + sT.dumps++;
            ScreenDump(tag);
            LOG("    frame %d: notice cries %d, at %d,%d", sT.modeFrames, gHalunaNoticeCries, PX(), PY());
        }
        if (sT.modeFrames % 700 == 350 && (PX() < 10 || PX() > 18 || PY() < 16 || PY() > 24))
        {   // drifted out of the grass: back to the start
            SetWarpDestination(MAP_GROUP(MAP_HALUNA_ROUTE_1), MAP_NUM(MAP_HALUNA_ROUTE_1), WARP_ID_NONE, 14, 20);
            DoWarp();
            break;
        }
        // walk towards the nearest wild Pokemon so it sees the player; stroll when none is there
        {
            s32 best = 1000, dx = 0, dy = 0;
            u32 i;
            for (i = 0; i < OBJECT_EVENTS_COUNT; i++)
            {
                struct ObjectEvent *o = &gObjectEvents[i];
                if (!o->active || !IsOverworldWildEncounter(o, OWE_ANY))
                    continue;
                s32 ox = o->currentCoords.x - MAP_OFFSET - PX(), oy = o->currentCoords.y - MAP_OFFSET - PY();
                if (abs(ox) + abs(oy) < best) { best = abs(ox) + abs(oy); dx = ox; dy = oy; }
            }
            if (best < 1000 && (sT.modeFrames / 200) % 3 != 2)   // a third of the time: stroll, not stuck at a tree
            {
                if (abs(dx) > abs(dy)) keys = dx > 0 ? DPAD_RIGHT : DPAD_LEFT;
                else keys = dy > 0 ? DPAD_DOWN : DPAD_UP;
            }
            else switch ((sT.modeFrames / 48) % 4)
            {
            case 0: keys = DPAD_UP; break;
            case 1: keys = DPAD_LEFT; break;
            case 2: keys = DPAD_DOWN; break;
            default: keys = DPAD_RIGHT; break;
            }
        }
        if (sT.modeFrames > 6000 && (gHalunaNoticeCries > 0 || sT.modeFrames > 20000))
        {
            LOG("  notice cries %d, wild species seen %d, battles %d", gHalunaNoticeCries, sT.nSeen, sT.battles);
            Expect(sT.nSeen > 0, "wild Pokemon spawn on Route 1");
            Expect(gHalunaNoticeCries > 0, "a wild Pokemon that notices the player calls out");
            LOG("  ambient sounds played on Route 1: %d", gHalunaAmbiencePlayed);
            Expect(gHalunaAmbiencePlayed > 0, "the surf sounds on Route 1");
            sT.mode = MODE_DONE; sT.modeFrames = 0;
        }
        break;

    case MODE_DONE:
        if (sT.modeFrames == 1)
            LOG("FINAL: %d problems", sT.problems);
        if (sT.modeFrames > 60)
        {
            LOG("DONE");
            Exit(0);
        }
        break;
    }
    return keys;
}
