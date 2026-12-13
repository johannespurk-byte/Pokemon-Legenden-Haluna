// Pokemon Legenden Haluna - headless autopilot for the eight island trials.
// Only compiled into the test ROM made by tools/haluna_test/run_trial_test.py:
// ReadKeys() asks HalunaAutotest_Keys() which buttons to press. For every town the pilot visits the
// arena (king / queen too early), walks from the island through the entrance of the ritual site, does
// the trial there (captain, torch too early, trial trainers, torches, totem Pokemon), walks out again
// and beats the king / queen in the arena (seal). It logs every text box, battle and flag state via
// mGBA's debug log, takes screenshots and exits with swi 3 (code 1 if something is missing).
// The sites: tools/haluna_map/ritual_sites.py.
#include "global.h"
#include "pokemon_storage_system.h"
#include "haluna_rites.h"
#include "haluna_arena_gifts.h"
#include "caps.h"
#include "config/level_scaling.h"
#include "item.h"
#include "main.h"
#include "battle.h"
#include "battle_main.h"
#include "battle_setup.h"
#include "fieldmap.h"
#include "event_data.h"
#include "event_object_movement.h"
#include "overworld.h"
#include "pokemon.h"
#include "script.h"
#include "string_util.h"
#include "script_pokemon_util.h"
#include "constants/moves.h"
#include "constants/species.h"
#include "constants/characters.h"
#include "gba/isagbprint.h"
#include "constants/flags.h"
#include "constants/map_groups.h"
#include "constants/opponents.h"
#include "constants/metatile_behaviors.h"
#include "field_screen_effect.h"
#include "field_player_avatar.h"
#include "../tools/haluna_test/screendump.h"

#define LOG(...) MgbaPrintf(MGBA_LOG_WARN, __VA_ARGS__)


#define AREA_W 21
#define AREA_H 27
enum { KIND_FIXED, KIND_TRAINER, KIND_SIGN, KIND_WARP, KIND_WALK, KIND_SHOT, KIND_RITE };
struct Step { s16 x, y; u8 kind; u16 arg; const char *tag; };   // arg: trainer, map or key
struct Trial
{
    u16 host, site, arena;
    s16 backX, backY;
    u16 key;                    // from the place of return into the site
    s8 captain[2];
    struct { s8 x, y; u16 trainer; } crew[3];
    u16 king;
};
static const struct Trial sTrials[] =
{
    {MAP_HALUNA_ROUTE_1, MAP_HALUNA_PALMENHAIN_RITUAL, MAP_HALUNA_PALMENHAIN_ARENA, 3, 22, DPAD_LEFT, {7, 20},
     {{13, 16, TRAINER_JOSH}, {6, 13, TRAINER_TOMMY}, {6, 10, TRAINER_MARC}}, TRAINER_ROXANNE_1},
    {MAP_HALUNA_ROUTE_3, MAP_HALUNA_ASCHENTAL_RITUAL, MAP_HALUNA_ASCHENTAL_ARENA, 14, 17, DPAD_DOWN, {7, 20},
     {{10, 15, TRAINER_TAKAO}, {4, 11, TRAINER_JOCELYN}, {16, 11, TRAINER_LAURA}}, TRAINER_BRAWLY_1},
    {MAP_HALUNA_GLUTKRATER, MAP_HALUNA_THERMALSTADT_RITUAL, MAP_HALUNA_THERMALSTADT_ARENA, 29, 17, DPAD_RIGHT, {7, 20},
     {{4, 15, TRAINER_COLE}, {16, 14, TRAINER_GERALD}, {5, 11, TRAINER_AXLE}}, TRAINER_FLANNERY_1},
    {MAP_HALUNA_FALLHOEHE, MAP_HALUNA_FALLHOEHE_RITUAL, MAP_HALUNA_FALLHOEHE_ARENA, 14, 23, DPAD_DOWN, {7, 21},
     {{6, 15, TRAINER_JARED}, {13, 14, TRAINER_FLINT}, {4, 8, TRAINER_ASHLEY}}, TRAINER_WINONA_1},
    {MAP_HALUNA_ROUTE_5, MAP_HALUNA_LIANENDORF_RITUAL, MAP_HALUNA_LIANENDORF_ARENA, 22, 27, DPAD_DOWN, {7, 20},
     {{4, 17, TRAINER_SHAWN}, {9, 13, TRAINER_VIVIAN}, {16, 12, TRAINER_BEN}}, TRAINER_WATTSON_1},
    {MAP_HALUNA_ROUTE_7, MAP_HALUNA_DUENENPOSTEN_RITUAL, MAP_HALUNA_DUENENPOSTEN_ARENA, 12, 34, DPAD_DOWN, {7, 21},
     {{13, 18, TRAINER_RANDALL}, {7, 14, TRAINER_MARY}, {10, 11, TRAINER_PARKER}}, TRAINER_NORMAN_1},
    {MAP_HALUNA_STERNHAFEN, MAP_HALUNA_STERNHAFEN_RITUAL, MAP_HALUNA_STERNHAFEN_ARENA, 2, 28, DPAD_LEFT, {7, 20},
     {{9, 17, TRAINER_PRESTON}, {11, 13, TRAINER_MAURA}, {9, 11, TRAINER_SAMANTHA}}, TRAINER_TATE_AND_LIZA_1},
    {MAP_HALUNA_MONDGROTTE, MAP_HALUNA_PERLENDORF_RITUAL, MAP_HALUNA_PERLENDORF_ARENA, 2, 12, DPAD_LEFT, {7, 21},
     {{15, 17, TRAINER_ANDREA}, {10, 14, TRAINER_CRISSY}, {4, 11, TRAINER_BRIANNA}}, TRAINER_JUAN_1},
};

#define STEPS 24
// the plan of a trial, built for the current town (same arena and site layout everywhere)
static const struct Step *Plan(u32 i)
{
    static EWRAM_DATA struct Step st;
    extern u8 gHalunaAutotestTrial;
    const struct Trial *t = &sTrials[gHalunaAutotestTrial];
#define S(a, b, c, d, e) (struct Step){a, b, c, d, e}
    switch (i)
    {
    case 0: st = S(5, 18, KIND_WARP, t->arena, "to_arena_early"); break;
    case 1: st = S(4, 18, KIND_FIXED, 0, "guide_start"); break;
    case 2: st = S(6, 2, KIND_FIXED, 0, "king_too_early"); break;
    case 3: st = S(t->backX, t->backY, KIND_WARP, t->host, "to_island"); break;
    case 4: st = S(0, 0, KIND_SHOT, 0, "entrance"); break;
    case 5: st = S(0, 0, KIND_WALK, t->key, "walk_in"); break;
    case 6: st = S(0, 0, KIND_SHOT, 0, "site"); break;
    case 7: st = S(t->captain[0], t->captain[1], KIND_FIXED, 0, "captain_start"); break;
    case 8: st = S(14, 8, KIND_FIXED, 0, "torch_too_early"); break;
    case 9: case 10: case 11:
        st = S(t->crew[i - 9].x, t->crew[i - 9].y, KIND_TRAINER, t->crew[i - 9].trainer, "trainer"); break;
    case 12: st = S(t->captain[0], t->captain[1], KIND_FIXED, 0, "captain_after_trainers"); break;
    case 13: st = S(10, 4, KIND_SIGN, 0, "pole_rule"); break;
    case 14: st = S(0, 0, KIND_RITE, 0, "rite"); break;
    case 15:
        if (gHalunaAutotestTrial & 1)   // out and in again (as after a lost battle): the task stays done
            st = S(10, 24, KIND_WARP, t->site, "in_again");
        else
            st = S(0, 0, KIND_SHOT, 0, "totem");
        break;
    case 16: st = S(10, 6, KIND_FIXED, 0, "totem_battle"); break;
    case 17: st = S(t->captain[0], t->captain[1], KIND_FIXED, 0, "captain_after_totem"); break;
    case 18: st = S(10, 26, KIND_WALK, DPAD_DOWN, "walk_out"); break;
    case 19: st = S(5, 18, KIND_WARP, t->arena, "to_arena"); break;
    case 20: st = S(4, 18, KIND_FIXED, 0, "guide_trial_done"); break;
    case 21: st = S(6, 2, KIND_FIXED, 0, "king_battle"); break;
    case 22: st = S(6, 2, KIND_FIXED, 0, "king_after_seal"); break;
    case 23: st = S(4, 18, KIND_FIXED, 0, "guide_after_seal"); break;
    }
#undef S
    return &st;
}

EWRAM_DATA u8 gHalunaAutotestTrial = 0;
static EWRAM_DATA u32 sErrors = 0;

enum { MODE_BOOT, MODE_NEXT, MODE_WARP, MODE_WALK, MODE_SHOT, MODE_MOVE, MODE_FACE, MODE_SETTLE, MODE_DONE, MODE_RITE };
static EWRAM_DATA struct {
    u32 frame, modeFrames, quiet, battleFrames;
    u32 menuFrames;
    u8 mode, returnMode, step, opened, sawBattle, faceDir;
    u16 faceKey;
    s16 tx, ty, lastX, lastY;
    u32 lastTextHash, lastBattleHash, stuck, idle;
} sT = {0};

static bool32 InBattle(void) { return gMain.callback2 == BattleMainCB2; }
static bool32 Locked(void) { return ArePlayerFieldControlsLocked(); }
static struct ObjectEvent *Player(void) { return &gObjectEvents[gPlayerAvatar.objectEventId]; }
static s16 PX(void) { return Player()->currentCoords.x - MAP_OFFSET; }
static s16 PY(void) { return Player()->currentCoords.y - MAP_OFFSET; }
static bool32 TFlag(u16 id) { return FlagGet(TRAINER_FLAGS_START + id); }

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
        else if (c == 0xFC || c == 0xFD) { s++; continue; }   // control codes / placeholders
        else if (c == 0xF4) o = 'U';   // Ü
        else if (c == 0xF5 || c == 0xF6 || c == 0xF7) o = '~';   // ü ö ä etc. (approximate)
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

static u16 CurMap(void) { return (gSaveBlock1Ptr->location.mapGroup << 8) | gSaveBlock1Ptr->location.mapNum; }

static void LogFlags(const char *tag)
{
    const struct Trial *t = &sTrials[gHalunaAutotestTrial];
    LOG("  [%s] trial=%d seal=%d | crew=%d/%d/%d king=%d | torches=%d/%d totem_hidden=%d map=%d.%d", tag,
        FlagGet(FLAG_HALUNA_TRIAL_1 + gHalunaAutotestTrial), FlagGet(FLAG_BADGE01_GET + gHalunaAutotestTrial),
        TFlag(t->crew[0].trainer), TFlag(t->crew[1].trainer), TFlag(t->crew[2].trainer), TFlag(t->king),
        FlagGet(FLAG_TEMP_11), FlagGet(FLAG_TEMP_12), FlagGet(FLAG_TEMP_13), CurMap() >> 8, CurMap() & 0xFF);
}

static void Check(bool32 ok, const char *what)
{
    if (!ok)
    {
        LOG("FAIL town %d: %s", gHalunaAutotestTrial + 1, what);
        sErrors++;
    }
}

// what has to be true after a step
static void CheckStep(u32 step)
{
    const struct Trial *t = &sTrials[gHalunaAutotestTrial];
    bool32 trial = FlagGet(FLAG_HALUNA_TRIAL_1 + gHalunaAutotestTrial);
    switch (step)
    {
    case 2: Check(!TFlag(t->king) && !trial, "king waits"); break;
    case 5: Check(CurMap() == t->site && PX() == 10 && PY() == 24, "entered the site"); break;
    case 8:   // (a trainer may have seen the player on the way)
        Check(!FlagGet(FLAG_TEMP_11) || (TFlag(t->crew[0].trainer) && TFlag(t->crew[1].trainer) && TFlag(t->crew[2].trainer)),
              "torch stays cold");
        break;
    case 12: Check(TFlag(t->crew[0].trainer) && TFlag(t->crew[1].trainer) && TFlag(t->crew[2].trainer), "crew beaten"); break;
    case 14: Check(HalunaRite_IsSolved() && !FlagGet(FLAG_TEMP_13), "totem called"); break;
    case 15: Check(HalunaRite_IsSolved() && !FlagGet(FLAG_TEMP_13), "totem waits"); break;
    case 16: Check(trial, "totem beaten"); break;
    case 18: Check(CurMap() == t->host && PX() == t->backX && PY() == t->backY, "back on the island"); break;
    case 21: Check(FlagGet(FLAG_BADGE01_GET + gHalunaAutotestTrial) && TFlag(t->king), "seal"); break;
    case 22: Check(FlagGet(FLAG_HALUNA_ARENA_STONE_1 + gHalunaAutotestTrial) && FlagGet(FLAG_HALUNA_ARENA_EGG_1 + gHalunaAutotestTrial), "presents later"); break;
    }
}

static void LogText(void)
{
    char buf[200];
    const u8 *src = InBattle() ? gDisplayedStringBattle : gStringVar4;
    u32 h = Hash(src);
    if (InBattle() ? h == sT.lastBattleHash : h == sT.lastTextHash)
        return;
    if (InBattle()) sT.lastBattleHash = h; else sT.lastTextHash = h;
    Decode(src, buf, sizeof(buf));
    if (buf[0])
        LOG("    %s \"%s\"", InBattle() ? "battle:" : "text:", buf);
}

static void LogBattle(void)
{
    u32 i, n = 0;
    for (i = 0; i < PARTY_SIZE; i++)
        if (GetMonData(&gParties[B_TRAINER_OPPONENT_A][i], MON_DATA_SPECIES) != SPECIES_NONE)
            n++;
    if (gBattleTypeFlags & BATTLE_TYPE_TRAINER)
        LOG("    BATTLE trainer=%d enemy party=%d", TRAINER_BATTLE_PARAM.opponentA, n);
    else
        LOG("    BATTLE wild species=%d level=%d", GetMonData(&gParties[B_TRAINER_OPPONENT_A][0], MON_DATA_SPECIES),
            GetMonData(&gParties[B_TRAINER_OPPONENT_A][0], MON_DATA_LEVEL));
    {   // boss data: item and moves of the first enemy
        struct Pokemon *foe = &gParties[B_TRAINER_OPPONENT_A][0];
        u32 n = 0;
        while (n < PARTY_SIZE && GetMonData(&foe[n], MON_DATA_SPECIES)) n++;
        LOG("    ENEMY count=%d level=%d item=%d moves=%d/%d/%d/%d hp=%d", n, GetMonData(foe, MON_DATA_LEVEL), GetMonData(foe, MON_DATA_HELD_ITEM),
            GetMonData(foe, MON_DATA_MOVE1), GetMonData(foe, MON_DATA_MOVE2), GetMonData(foe, MON_DATA_MOVE3), GetMonData(foe, MON_DATA_MOVE4),
            GetMonData(foe, MON_DATA_MAX_HP));
        LOG("    ENEMY difficulty=%d iv=%d potions=%d aura=%d/%d/%d/%d/%d ai=%x", gSaveBlock2Ptr->optionsDifficulty, GetMonData(foe, MON_DATA_ATK_IV),
            gBattleHistory->itemsNo, gBattleMons[1].statStages[STAT_ATK] - 6, gBattleMons[1].statStages[STAT_DEF] - 6,
            gBattleMons[1].statStages[STAT_SPEED] - 6, gBattleMons[1].statStages[STAT_SPATK] - 6, gBattleMons[1].statStages[STAT_SPDEF] - 6,
            (u32)gAiThinkingStruct->aiFlags[1]);
    }
}

static bool32 Passable(s16 x, s16 y)
{
    u32 i;
    if (x < 0 || y < 0 || x >= gMapHeader.mapLayout->width || y >= gMapHeader.mapLayout->height
     || MapGridGetCollisionAt(x + MAP_OFFSET, y + MAP_OFFSET)
     || MapGridGetElevationAt(x + MAP_OFFSET, y + MAP_OFFSET) == 1)   // water
        return FALSE;
    if (y == gMapHeader.mapLayout->height - 1 || y >= AREA_H - 1)
        return FALSE;   // door warps of the arena, the way out of the ritual site
    for (i = 0; i < OBJECT_EVENTS_COUNT; i++)
    {
        struct ObjectEvent *o = &gObjectEvents[i];
        if (o->active && !o->isPlayer && !o->invisible && o != GetFollowerObject()
         && o->currentCoords.x - MAP_OFFSET == x && o->currentCoords.y - MAP_OFFSET == y)
            return FALSE;
    }
    return TRUE;
}

static const s8 sDX[4] = {0, 0, -1, 1}, sDY[4] = {-1, 1, 0, 0};
static const u16 sDKey[4] = {DPAD_UP, DPAD_DOWN, DPAD_LEFT, DPAD_RIGHT};
static const u8 sDDir[4] = {DIR_NORTH, DIR_SOUTH, DIR_WEST, DIR_EAST};

static u32 Beh(s16 x, s16 y) { return MapGridGetMetatileBehaviorAt(x + MAP_OFFSET, y + MAP_OFFSET); }

// direction index (0 up, 1 down, 2 left, 3 right) a tile pushes to, or -1
static s32 PushDir(u32 b)
{
    switch (b)
    {
    case MB_WALK_NORTH: case MB_SLIDE_NORTH: return 0;
    case MB_WALK_SOUTH: case MB_SLIDE_SOUTH: return 1;
    case MB_WALK_WEST: case MB_SLIDE_WEST: return 2;
    case MB_WALK_EAST: case MB_SLIDE_EAST: return 3;
    }
    return -1;
}

static s32 SpinDir(u32 b)
{
    switch (b)
    {
    case MB_SPIN_UP: return 0;
    case MB_SPIN_DOWN: return 1;
    case MB_SPIN_LEFT: return 2;
    case MB_SPIN_RIGHT: return 3;
    }
    return -1;
}

static s32 JumpDir(u32 b)
{
    switch (b)
    {
    case MB_JUMP_NORTH: return 0;
    case MB_JUMP_SOUTH: return 1;
    case MB_JUMP_WEST: return 2;
    case MB_JUMP_EAST: return 3;
    }
    return -1;
}

// the engine's forced movement (src/field_player_avatar.c) from tile x,y entered in direction d
static void Slide(s16 *px, s16 *py, s32 d)
{
    s16 x = *px, y = *py;
    s32 spin = -1, n;
    for (n = 0; n < 80; n++)
    {
        u32 b = Beh(x, y);
        s32 nd;
        if (b == MB_STOP_SPINNING)
            break;
        if (SpinDir(b) >= 0)
            spin = SpinDir(b);
        if (spin >= 0) nd = spin;
        else if (PushDir(b) >= 0) nd = PushDir(b);
        else if (b == MB_ICE) nd = d;
        else break;
        if (spin < 0 && JumpDir(Beh(x + sDX[nd], y + sDY[nd])) == nd
         && Passable(x + 2 * sDX[nd], y + 2 * sDY[nd]))
        {
            x += 2 * sDX[nd]; y += 2 * sDY[nd]; d = nd;
            continue;
        }
        if (!Passable(x + sDX[nd], y + sDY[nd]))
            break;
        x += sDX[nd]; y += sDY[nd]; d = nd;
    }
    *px = x; *py = y;
}

// where pressing direction d from the idle spot x,y ends; FALSE if the player does not move
static bool32 Press(s16 x, s16 y, s32 d, s16 *ox, s16 *oy)
{
    s16 tx = x + sDX[d], ty = y + sDY[d];
    if (JumpDir(Beh(tx, ty)) == d)
    {
        tx += sDX[d]; ty += sDY[d];
        if (!Passable(tx, ty))
            return FALSE;
    }
    else if (!Passable(tx, ty))
        return FALSE;
    Slide(&tx, &ty, d);
    *ox = tx; *oy = ty;
    return tx != x || ty != y;
}

// BFS over idle spots to one next to (tx, ty) (only the one below it for signs);
// returns the key of the first press, 0 if none
static u16 NextKey(s16 tx, s16 ty, bool32 below)
{
    static EWRAM_DATA u8 prevDir[AREA_H][AREA_W];
    static EWRAM_DATA u8 prevX[AREA_H][AREA_W], prevY[AREA_H][AREA_W];
    static EWRAM_DATA u8 queue[AREA_W * AREA_H][2];
    u32 head = 0, tail = 0, i;
    s16 sx = PX(), sy = PY();
    if (sx < 0 || sy < 0 || sx >= AREA_W || sy >= AREA_H)
        return 0;
    memset(prevDir, 0xFF, sizeof(prevDir));
    prevDir[sy][sx] = 4;
    queue[tail][0] = sx; queue[tail][1] = sy; tail++;
    while (head < tail)
    {
        s16 x = queue[head][0], y = queue[head][1];
        head++;
        for (i = 0; i < 4; i++)
        {
            if (below && i != 0)
                continue;   // stand below, face up
            if (x + sDX[i] == tx && y + sDY[i] == ty)
            {
                while (prevDir[y][x] != 4)
                {
                    s16 px = prevX[y][x], py = prevY[y][x];
                    if (px == sx && py == sy)
                        return sDKey[prevDir[y][x]];
                    x = px; y = py;
                }
                return 0;   // already there: MODE_MOVE turns to face it
            }
        }
        for (i = 0; i < 4; i++)
        {
            s16 nx, ny;
            if (Press(x, y, i, &nx, &ny) && prevDir[ny][nx] == 0xFF)
            {
                prevDir[ny][nx] = i; prevX[ny][nx] = x; prevY[ny][nx] = y;
                queue[tail][0] = nx; queue[tail][1] = ny; tail++;
            }
        }
    }
    return 0;
}

static void Exit(u32 code)
{
    register u32 r0 asm("r0") = code;
    asm volatile("swi 0x3" :: "r" (r0));
}

static void Settle(u8 returnMode);

// The king's or queen's presents: Mega Stone and egg. The egg is made to hatch within one cycle.
static void CheckGifts(void)
{
    u32 i, eggs = 0, stone = FlagGet(FLAG_HALUNA_ARENA_STONE_1 + gHalunaAutotestTrial);
    for (i = 0; i < PARTY_SIZE; i++)
    {
        struct Pokemon *mon = &gParties[B_TRAINER_PLAYER][i];
        u32 one = 0, species = GetMonData(mon, MON_DATA_SPECIES);
        if (species == SPECIES_NONE || !GetMonData(mon, MON_DATA_IS_EGG)) continue;
        eggs++;
        LOG("  egg %S species=%d cycles=%d", GetSpeciesName(species), species, GetMonData(mon, MON_DATA_FRIENDSHIP));
        SetMonData(mon, MON_DATA_FRIENDSHIP, &one);
        gSaveBlock1Ptr->daycare.stepCounter = 122;   // hatches on the way back to the arena entrance
    }
    for (i = 0; i < IN_BOX_COUNT * TOTAL_BOXES_COUNT; i++)
        if (GetBoxMonDataAt(i / IN_BOX_COUNT, i % IN_BOX_COUNT, MON_DATA_IS_EGG)) { eggs += 10; LOG("  egg in box %d", i / IN_BOX_COUNT + 1); }
    LOG("  gifts: stone %d egg %d, found %d", stone, FlagGet(FLAG_HALUNA_ARENA_EGG_1 + gHalunaAutotestTrial), eggs);
    Check(stone && FlagGet(FLAG_HALUNA_ARENA_EGG_1 + gHalunaAutotestTrial), "presents");
    Check(gHalunaAutotestTrial < 4 ? eggs == 1 : gHalunaAutotestTrial == 4 ? eggs == 10 : eggs == 11, "egg");
    if (gHalunaAutotestTrial == 0)   // what 2000 eggs would hold
    {
        static EWRAM_DATA u8 hit[NUM_SPECIES / 8 + 1] = {0};
        u32 kinds = 0, paradox = 0, bad = 0;
        for (i = 0; i < 2000; i++)
        {
            u32 sp = HalunaArenaGift_EggSpecies();
            const struct SpeciesInfo *info = &gSpeciesInfo[sp];
            paradox += info->isParadox;
            if (!(info->isParadox || info->isSubLegendary || info->isRestrictedLegendary || info->isMythical) || info->baseHP == 0) { bad++; LOG("  odd species %d", sp); }
            if (!(hit[sp / 8] & (1 << sp % 8))) { hit[sp / 8] |= 1 << sp % 8; kinds++; }
        }
        LOG("  2000 eggs: %d kinds, %d Paradox, %d odd", kinds, paradox, bad);
        Check(kinds >= 100 && paradox > 900 && paradox < 1150 && bad == 0, "egg mix");
    }
    if (gHalunaAutotestTrial == 7)   // as if the seal was won before there were presents: they come when talking again
    {
        FlagClear(FLAG_HALUNA_ARENA_STONE_8);
        FlagClear(FLAG_HALUNA_ARENA_EGG_8);
    }
}

static void StartStep(void)
{
    const struct Step *s;
#ifdef HALUNA_TEST_DIFFICULTY   // --difficulty easy / hard
    gSaveBlock2Ptr->optionsDifficulty = HALUNA_TEST_DIFFICULTY;
#endif
#if B_LEVEL_SCALING_ENABLED   // --scaling: the test Pokemon is at the level cap, as a player would be
    {
        struct Pokemon *mon = &gParties[B_TRAINER_PLAYER][0];
        u32 level = GetCurrentLevelCap();
        u32 exp = gExperienceTables[gSpeciesInfo[GetMonData(mon, MON_DATA_SPECIES)].growthRate][level];
        SetMonData(mon, MON_DATA_EXP, &exp);
        CalculateMonStats(mon);
        LOG("    player level=%d cap=%d", GetMonData(mon, MON_DATA_LEVEL), level);
    }
#endif
    if (sT.step == 0 || sT.step >= STEPS)
    {
        u32 i, trial = gHalunaAutotestTrial + (sT.step >= STEPS);   // the one that starts now
        for (i = 1; i < PARTY_SIZE; i++)
        {
            // trials 1, 3, 5, 7 with two Pokemon: the totem calls its helper; the others with one: it stays
            // alone; trial 5 with a full team: the egg goes into a box
            if (trial == 4 || (i == 1 && !(trial & 1)))
                gParties[B_TRAINER_PLAYER][i] = gParties[B_TRAINER_PLAYER][0];
            else
                ZeroMonData(&gParties[B_TRAINER_PLAYER][i]);
        }
    }
    if (sT.step == 22) CheckGifts();
    CalculatePlayerPartyCount();
    HealPlayerParty();
    while (TRUE)
    {
        if (sT.step >= STEPS)
        {
            sT.step = 0;
            if (++gHalunaAutotestTrial >= ARRAY_COUNT(sTrials))
            {
                gHalunaAutotestTrial = 0;
                LOG("FINAL errors=%d", sErrors);
                sT.mode = MODE_DONE; sT.modeFrames = 0;
                return;
            }
        }
        s = Plan(sT.step);
        sT.modeFrames = 0; sT.stuck = 0; sT.idle = 0; sT.lastX = -1;
        if (s->kind == KIND_TRAINER && TFlag(s->arg))
        {
            LOG("STEP %d.%d %s: already beaten", gHalunaAutotestTrial + 1, sT.step, s->tag);
            sT.step++;
            continue;
        }
        sT.tx = s->x; sT.ty = s->y;
        LOG("STEP %d.%d %s -> %d,%d (player %d,%d)", gHalunaAutotestTrial + 1, sT.step, s->tag, sT.tx, sT.ty, PX(), PY());
        sT.mode = s->kind == KIND_WARP ? MODE_WARP : s->kind == KIND_RITE ? MODE_RITE : s->kind == KIND_SHOT ? MODE_SHOT
                : s->kind == KIND_WALK && s->x == 0 ? MODE_WALK : MODE_MOVE;
        return;
    }
}

static void Settle(u8 returnMode)
{
    sT.mode = MODE_SETTLE; sT.returnMode = returnMode; sT.quiet = 0; sT.modeFrames = 0;
    sT.sawBattle = FALSE; sT.battleFrames = 0;
}

// ------------------------------------------------------------------ the tasks of the sites
// Solves every task like a player (walks, touches, pushes); makes one mistake first where that is possible.
static const struct { s8 x, y, dir; } sPushes[] = {
    {12,10,1},{12,11,1},{12,12,2},{11,12,1},{11,13,1},{12,13,1},{11,14,1},{12,14,1},{4,15,3},{5,15,3},{6,15,0},{12,15,1},{11,15,2},
    {12,16,1},{12,17,2},{11,17,1},{11,18,2},{10,18,2}};
static EWRAM_DATA struct { u16 goal, acts; u8 push, mistake, shots, wait, path[25], pathLen, known[8]; } sR = {0};

static struct ObjectEvent *At(s16 x, s16 y)
{
    u32 i;
    for (i = 0; i < OBJECT_EVENTS_COUNT; i++)
        if (gObjectEvents[i].active && &gObjectEvents[i] != Player() && &gObjectEvents[i] != GetFollowerObject()
         && gObjectEvents[i].currentCoords.x - MAP_OFFSET == x && gObjectEvents[i].currentCoords.y - MAP_OFFSET == y)
            return &gObjectEvents[i];
    return NULL;
}

static bool32 StarAt(s32 x, s32 y)
{
    const struct HalunaRite *r = HalunaRite_Get();
    if (r->kind != RITE_STARS || HalunaRite_IsSolved()) return FALSE;
    x -= r->spots[0].x; y -= r->spots[0].y;
    return x >= 0 && x < 5 && y >= 0 && y < 5 && (HalunaRite_StarPattern() & (1u << (y * 5 + x)));
}

// first step of the shortest way to (x, y), or next to one of its sides; 0xFF there, 0xFE no way
static u32 Way(s16 x, s16 y, bool32 beside, bool32 noStars)
{
    static EWRAM_DATA u8 from[64 * 64]; static EWRAM_DATA u16 queue[64 * 64];
    u32 head = 0, tail = 0, i, w = gMapHeader.mapLayout->width;
    s16 px = PX(), py = PY();
    memset(from, 0xFF, sizeof(from));
    from[py * w + px] = 4; queue[tail++] = py * w + px;
    while (head < tail)
    {
        u32 c = queue[head++]; s16 cx = c % w, cy = c / w;
        bool32 there = (cx == x && cy == y && !beside);
        for (i = 0; i < 4 && beside; i++)
            there |= (cx + sDX[i] == x && cy + sDY[i] == y);
        if (there)
        {
            if (from[c] == 4) return 0xFF;
            while (TRUE)
            {
                u32 d = from[c], p = c - sDX[d] - sDY[d] * (s32)w;
                if (from[p] == 4) return d;
                c = p;
            }
        }
        for (i = 0; i < 4; i++)
        {
            s16 nx = cx + sDX[i], ny = cy + sDY[i];
            if (!Passable(nx, ny) || from[ny * w + nx] != 0xFF) continue;
            if (noStars && StarAt(nx, ny) && !(nx == x && ny == y)) continue;
            from[ny * w + nx] = i; queue[tail++] = ny * w + nx;
        }
    }
    return 0xFE;
}

static u32 BitsOf(u32 v) { u32 n = 0; while (v) { n += v & 1; v >>= 1; } return n; }

static bool32 WindSearch(u32 mask, u32 gust, u32 depth, u8 *first)
{
    u32 i;
    if (mask == 0x3F) return TRUE;
    if (depth == 0) return FALSE;
    for (i = 0; i < 6; i++)
    {
        s32 o; u32 m; u8 dummy;
        if (mask & (1u << i)) continue;
        o = HalunaRite_Downwind(i, gust); m = mask | (1u << i);
        if (o >= 0) m &= ~(1u << o);
        if (WindSearch(m, (gust + 1) & 3, depth - 1, &dummy)) { *first = i; return TRUE; }
    }
    return FALSE;
}

static bool32 StarPath(u32 pattern, u32 done, s32 c, u32 n)
{
    s32 i;
    sR.path[n] = c; done |= 1u << c;
    if (done == pattern) { sR.pathLen = n + 1; return TRUE; }
    for (i = 0; i < 4; i++)
    {
        s32 x = c % 5 + sDX[i], y = c / 5 + sDY[i];
        if (x < 0 || x > 4 || y < 0 || y > 4 || !(pattern & (1u << (y * 5 + x))) || (done & (1u << (y * 5 + x)))) continue;
        if (StarPath(pattern, done, y * 5 + x, n + 1)) return TRUE;
    }
    return FALSE;
}

// which torch, flower or pearl next; TRUE in *spot if it is not a torch
static u32 NextTouch(const struct HalunaRite *r, bool32 *spot)
{
    u32 mask = VarGet(VAR_TEMP_3), i, k;
    u8 first = 0;
    *spot = FALSE;
    switch (r->kind)
    {
    case RITE_ORDER:
        if (!sR.mistake && BitsOf(mask) == 2) { sR.mistake = TRUE; return 0; }
        return r->order[VarGet(VAR_TEMP_5)];
    case RITE_TIMER:
        for (i = 0; i < r->torchCount; i++)
            if (!(mask & (1u << r->order[i]))) return r->order[i];
        break;
    case RITE_RING:
        for (k = 1; k < 32; k++)
        {
            u32 m = mask;
            for (i = 0; i < 5; i++)
                if (k & (1u << i)) m ^= (1u << i) | (1u << ((i + 1) % 5)) | (1u << ((i + 4) % 5));
            if (m == 31)
                for (i = 0; i < 5; i++) if (k & (1u << i)) return i;
        }
        break;
    case RITE_WIND:
        for (k = 1; k < 9; k++)
            if (WindSearch(mask, VarGet(VAR_TEMP_5), k, &first)) return first;
        break;
    case RITE_SCENT:
        *spot = TRUE;
        if (!sR.mistake || (sR.acts < 11 && sR.acts > 0)) { sR.mistake = TRUE; return (HalunaRite_NectarFlower() + 1 + sR.acts) % 15 == HalunaRite_NectarFlower() ? 15 : (HalunaRite_NectarFlower() + 1 + sR.acts) % 15; }
        return HalunaRite_NectarFlower();
    case RITE_PAIRS:
        *spot = TRUE;
        k = VarGet(VAR_TEMP_5);
        for (i = 0; i < 8; i++)
        {
            if ((mask & (1u << i)) || i + 1 == k) continue;
            if (k == 0) return i;
            if (sR.mistake < 8) { sR.mistake++; if (HalunaRite_PearlSpecies(i) != HalunaRite_PearlSpecies(k - 1)) return i; continue; }
            if (HalunaRite_PearlSpecies(i) == HalunaRite_PearlSpecies(k - 1)) return i;
        }
        break;
    }
    return 0;
}

static void RiteShot(const char *what)
{
    char tag[24] = "t0_rite_0";
    tag[1] = '1' + gHalunaAutotestTrial; tag[8] = '0' + sR.shots++;
    ScreenDump(tag);
    LOG("    shot %s = %s", tag, what);
}

static u16 RiteKeys(void)
{
    const struct HalunaRite *r = HalunaRite_Get();
    u32 d, i; s16 tx, ty; bool32 spot;

    if (sT.modeFrames == 1) { memset(&sR, 0, sizeof(sR)); LOG("  rite kind %d", r->kind); }
    if (InBattle() || Locked() || gMain.callback2 != CB2_Overworld)
    {
        LogText();
        sR.wait = 0;
        if (sT.modeFrames % 64 == 0 && sR.shots < 3 && r->kind == RITE_PAIRS) RiteShot("text");
        return (sT.modeFrames % 16 < 4) ? B_BUTTON : 0;
    }
    if (gPlayerAvatar.tileTransitionState != T_NOT_MOVING || gPlayerAvatar.preventStep) { sR.wait = 0; return 0; }
    if (PX() != sT.lastX || PY() != sT.lastY) { sT.lastX = PX(); sT.lastY = PY(); sR.wait = 0; }   // the step counts a moment later
    if (++sR.wait < 8) return 0;
    if (HalunaRite_IsSolved())
    {
        if (++sR.goal > 60) { RiteShot("solved"); LOG("  rite solved, %d actions, %d frames", sR.acts, sT.modeFrames); Settle(MODE_NEXT); }
        return 0;
    }
    if (sT.modeFrames > 60000) { Check(FALSE, "rite timeout"); Settle(MODE_NEXT); return 0; }

    if (r->kind == RITE_BOULDERS)
    {
        s8 bx = sPushes[sR.push].x, by = sPushes[sR.push].y; u32 dir = sPushes[sR.push].dir;
        if (sR.push == 10 && sR.shots == 0) RiteShot("boulders");
        if (sR.push == 10 && !sR.mistake)      // start again once, as at the totem pole
        {
            void HalunaRite_Reset(void);
            sR.mistake = TRUE; sR.push = 0; HalunaRite_Reset(); LOG("    boulders back: %d", At(12, 13) && At(12, 10) && At(4, 15));
            Check(At(12, 13) && At(12, 10) && At(4, 15), "boulder reset");
            return 0;
        }
        if (!At(bx, by) && At(bx + sDX[dir], by + sDY[dir])) { sR.push++; sR.acts++; return 0; }
        d = Way(bx - sDX[dir], by - sDY[dir], FALSE, FALSE);
        if (d == 0xFE) { LOG("  push %d: no way", sR.push); Check(FALSE, "boulder"); Settle(MODE_NEXT); return 0; }
        return sDKey[d == 0xFF ? dir : d];
    }
    if (r->kind == RITE_STARS)
    {
        u32 pattern = HalunaRite_StarPattern(), stars = HalunaRite_Stars();
        s32 cx = PX() - r->spots[0].x, cy = PY() - r->spots[0].y;
        if (sR.push)                                                   // cross the field, then look again
        {
            d = Way(10, sR.push, FALSE, FALSE);
            if (d < 4) return sDKey[d];
            sR.push = 0;
        }
        if (stars == 0 || !StarAt(PX(), PY()))
        {
            u32 best = 0xFE;
            for (i = 0; i < 25; i++)
                if ((pattern & (1u << i)) && StarPath(pattern, 0, i, 0)
                 && (best = Way(r->spots[0].x + i % 5, r->spots[0].y + i / 5, FALSE, TRUE)) < 4) break;
            if (best < 4) return sDKey[best];
            if (++sR.known[0] > 20) { Check(FALSE, "stars"); Settle(MODE_NEXT); return 0; }
            sR.push = cy < 2 ? 18 : 10;
            return 0;
        }
        for (i = 0; i < sR.pathLen; i++)
            if (sR.path[i] == cy * 5 + cx) break;
        if (i + 1 >= sR.pathLen || BitsOf(stars) != i + 1) { sR.push = cy < 2 ? 18 : 10; return 0; }
        if (sR.shots == VarGet(VAR_TEMP_5) && i == sR.pathLen / 2) RiteShot("stars");
        if (!sR.mistake && i == 3) { sR.mistake = TRUE; d = sR.path[i - 1]; }
        else d = sR.path[i + 1];
        sR.acts++;
        for (i = 0; i < 4; i++)
            if (cx + sDX[i] == d % 5 && cy + sDY[i] == d / 5) return sDKey[i];
        return 0;
    }
    if (r->kind == RITE_TIMER && !sR.mistake && sR.acts != 0 && VarGet(VAR_TEMP_3) == 0 && sR.goal == 0 && sR.known[0])
    {
        sR.mistake = TRUE; LOG("    the ash was faster");
    }
    if (r->kind == RITE_TIMER && !sR.mistake && VarGet(VAR_TEMP_3) != 0)   // be too slow once
    {
        sR.known[0] = TRUE; sR.goal = 0;
        return Passable(PX() - 1, PY()) ? DPAD_LEFT : DPAD_RIGHT;
    }
    if (sR.goal == 0)
    {
        if (sR.acts == 2 && sR.shots == 0) RiteShot("state");
        i = NextTouch(r, &spot);
        sR.goal = 1 + i + (spot ? 100 : 0);
        LOG("    touch %s %d (mask %x, count %d)", spot ? "spot" : "torch", i, VarGet(VAR_TEMP_3), VarGet(VAR_TEMP_6));
    }
    i = sR.goal - 1;
    tx = i >= 100 ? r->spots[i - 100].x : r->torches[i].x;
    ty = i >= 100 ? r->spots[i - 100].y : r->torches[i].y;
    d = Way(tx, ty, TRUE, FALSE);
    if (r->kind != RITE_SCENT)      // the upper half may be nearer
    {
        for (i = 0; i < 4; i++)
            if (PX() + sDX[i] == tx && PY() + sDY[i] == ty - 1) { d = 0xFF; ty--; break; }
    }
    if (d == 0xFE) { LOG("  no way to %d,%d", tx, ty); Check(FALSE, "rite way"); Settle(MODE_NEXT); return 0; }
    if (d < 4) return sDKey[d];
    for (i = 0; i < 4; i++)
        if (PX() + sDX[i] == tx && PY() + sDY[i] == ty) break;
    if (Player()->facingDirection != sDDir[i])
        return r->kind == RITE_SCENT ? ((sT.modeFrames % 16 < 2) ? sDKey[i] : 0) : sDKey[i];
    sR.goal = 0; sR.acts++; sR.wait = 0;
    return A_BUTTON;
}

static void LogHatched(void)
{
    static EWRAM_DATA u8 seen[NUM_SPECIES / 8 + 1] = {0};
    u32 i;
    for (i = 1; i < PARTY_SIZE; i++)
    {
        struct Pokemon *mon = &gParties[B_TRAINER_PLAYER][i];
        u32 species = GetMonData(mon, MON_DATA_SPECIES);
        if (species == SPECIES_NONE || species == SPECIES_MEWTWO || GetMonData(mon, MON_DATA_IS_EGG) || (seen[species / 8] & (1 << species % 8))) continue;
        seen[species / 8] |= 1 << species % 8;
        LOG("  HATCHED species=%d level=%d hp=%d moves=%d/%d/%d/%d", species, GetMonData(mon, MON_DATA_LEVEL), GetMonData(mon, MON_DATA_MAX_HP),
            GetMonData(mon, MON_DATA_MOVE1), GetMonData(mon, MON_DATA_MOVE2), GetMonData(mon, MON_DATA_MOVE3), GetMonData(mon, MON_DATA_MOVE4));
    }
}

u16 HalunaAutotest_Keys(u16 real)
{
    // the one attack of the test Pokemon must not run out of PP in a long battle
    if (gMain.inBattle && gBattleMons[0].species != SPECIES_NONE && gBattleMons[0].pp[0] < 5)
        gBattleMons[0].pp[0] = 5;

    u16 keys = 0;
    (void)real;
    if (!sT.opened) { MgbaOpen(); sT.opened = TRUE; LOG("Haluna trial autotest"); }
    sT.frame++; sT.modeFrames++;
    if (sT.frame > 1500000) { LOG("TIMEOUT"); LogFlags("timeout"); Exit(1); }

#if B_LEVEL_SCALING_ENABLED   // ... but strong enough to win alone, only the levels are checked
    if (InBattle() && gBattleMons[0].hp != 0)
    {
        gBattleMons[0].spAttack = gBattleMons[0].defense = gBattleMons[0].spDefense = 5000;
        gBattleMons[0].speed = 2000;
    }
#endif

    if (sT.mode != MODE_BOOT && sT.frame % 16 == 0) LogHatched();
    switch (sT.mode)
    {
    case MODE_BOOT:
        if (gMain.callback2 == CB2_Overworld && CurMap() == MAP_HALUNA_PALMENHAIN_ARENA)
        {
            if (!Locked() && ++sT.quiet > 60)
            {
                struct Pokemon *mon = &gParties[B_TRAINER_PLAYER][0];
                u32 i;
                u16 move = MOVE_FLASH_CANNON;   // no type is immune to it
                u8 pp = 10;
                if (GetMonData(mon, MON_DATA_SPECIES) != SPECIES_MEWTWO)
                    ScriptGiveMon(SPECIES_MEWTWO, 100, ITEM_NONE);
                {
                    u8 met = 5;   // B_OBEDIENCE_MECHANICS uses the met level: stay obedient without seals
                    SetMonData(mon, MON_DATA_MET_LEVEL, &met);
                }
                for (i = 0; i < MAX_MON_MOVES; i++)
                {
                    SetMonData(mon, MON_DATA_MOVE1 + i, &move);
                    SetMonData(mon, MON_DATA_PP1 + i, &pp);
                }
                LOG("player mon species=%d level=%d moves=%d/%d/%d/%d", GetMonData(mon, MON_DATA_SPECIES),
                    GetMonData(mon, MON_DATA_LEVEL), GetMonData(mon, MON_DATA_MOVE1), GetMonData(mon, MON_DATA_MOVE2),
                    GetMonData(mon, MON_DATA_MOVE3), GetMonData(mon, MON_DATA_MOVE4));
                LOG("in arena at %d,%d after %d frames", PX(), PY(), sT.frame);
                LogFlags("start");
                sT.step = 0;
                StartStep();
            }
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

    case MODE_WARP:
        if (sT.modeFrames == 1)
        {
            const struct Step *s = Plan(sT.step);
            SetWarpDestination(s->arg >> 8, s->arg & 0xFF, WARP_ID_NONE, s->x, s->y);
            DoWarp();
            ResetInitialPlayerAvatarState();
        }
        else if (sT.modeFrames > 30)
            Settle(MODE_NEXT);
        break;

    case MODE_RITE:
        keys = RiteKeys();
        break;

    case MODE_WALK:
        if (Locked() || gMain.callback2 != CB2_Overworld)
            Settle(MODE_NEXT);
        else if (sT.modeFrames > 600)
        {
            Check(FALSE, "no trigger");
            Settle(MODE_NEXT);
        }
        else
            keys = Plan(sT.step)->arg;
        break;

    case MODE_SHOT:
        if (sT.modeFrames == 150)   // the sign with the map's name is gone by then
        {
            char tag[24];
            const char *name = Plan(sT.step)->tag;
            u32 n = 0;
            tag[n++] = 't'; tag[n++] = '1' + gHalunaAutotestTrial; tag[n++] = '_';
            while (*name && n < sizeof(tag) - 1)
                tag[n++] = *name++;
            tag[n] = 0;
            ScreenDump(tag);
            Settle(MODE_NEXT);
        }
        break;

    case MODE_MOVE:
    {
        u32 i;
        if (InBattle() || Locked())
        {
            LOG("  interrupted at %d,%d", PX(), PY());
            Settle(MODE_MOVE);
            break;
        }
        if (PX() != sT.lastX || PY() != sT.lastY || gPlayerAvatar.tileTransitionState != T_NOT_MOVING)
        {
            sT.lastX = PX(); sT.lastY = PY(); sT.idle = 0;
            break;   // still walking / sliding: decide once the player stands
        }
        if (++sT.idle < 6)
            break;
        for (i = 0; i < 4; i++)
        {
            if (Plan(sT.step)->kind == KIND_SIGN && i != 0)
                continue;
            if (PX() + sDX[i] == sT.tx && PY() + sDY[i] == sT.ty)
            {
                sT.faceKey = sDKey[i]; sT.faceDir = sDDir[i]; sT.mode = MODE_FACE; sT.modeFrames = 0;
                break;
            }
        }
        if (sT.mode == MODE_FACE)
        {
            if (Plan(sT.step)->kind == KIND_WALK) { sT.mode = MODE_WALK; sT.modeFrames = 0; }
            break;
        }
        sT.stuck++;
        keys = NextKey(sT.tx, sT.ty, Plan(sT.step)->kind == KIND_SIGN);
        sT.idle = 0;
        if (keys == 0 || sT.stuck > 400)
        {
            LOG("  no way to %d,%d from %d,%d", sT.tx, sT.ty, PX(), PY());
            Check(FALSE, "no way");
            sT.step++; StartStep();
            keys = 0;
        }
        break;
    }

    case MODE_FACE:
        // turn, wait until the avatar is idle, then press A until a script locks the field
        if (Locked() || InBattle())
            Settle(MODE_NEXT);
        else if (Player()->facingDirection != sT.faceDir)
            keys = (sT.modeFrames % 20 < 6) ? sT.faceKey : 0;
        else if (sT.modeFrames % 30 < 4)
            keys = A_BUTTON;
        if (sT.modeFrames > 240)
        {
            LOG("  no reaction from %d,%d (player %d,%d facing %d)", sT.tx, sT.ty, PX(), PY(), Player()->facingDirection);
            Settle(MODE_NEXT);
        }
        break;

    case MODE_SETTLE:
        if (InBattle())
        {
            if (!sT.sawBattle) { sT.sawBattle = TRUE; sT.battleFrames = 0; }
            sT.battleFrames++;
            sT.menuFrames = 0;
            if (sT.battleFrames == 200)
                LogBattle();
            if (!(gBattleTypeFlags & BATTLE_TYPE_TRAINER) && (sT.battleFrames == 700 || sT.battleFrames == 1200))
                LOG("    enemy stat stages atk=%d def=%d spe=%d spa=%d spd=%d (6 = neutral)",
                    gBattleMons[1].statStages[STAT_ATK], gBattleMons[1].statStages[STAT_DEF],
                    gBattleMons[1].statStages[STAT_SPEED], gBattleMons[1].statStages[STAT_SPATK],
                    gBattleMons[1].statStages[STAT_SPDEF]);
            LogText();
            sT.quiet = 0;
            keys = (sT.modeFrames % 16 < 4) ? A_BUTTON : 0;
        }
        else if (Locked() || gMain.callback2 != CB2_Overworld)
        {
            LogText();
            sT.quiet = 0;
            if (gMain.inBattle && ++sT.menuFrames > 600)   // the lead fainted: B does not leave the menu, send out the next
                keys = (sT.menuFrames % 64 < 4) ? DPAD_DOWN : (sT.menuFrames % 64 % 24 < 20) ? 0 : A_BUTTON;
            else
                keys = (sT.modeFrames % 16 < 4) ? B_BUTTON : 0;
        }
        else if (++sT.quiet > 45)
        {
            LogFlags(Plan(sT.step)->tag);
            if (sT.returnMode == MODE_MOVE)
            {
                sT.mode = MODE_MOVE;
                if (Plan(sT.step)->kind == KIND_TRAINER) StartStep();   // the trainer may have moved
            }
            else if (Plan(sT.step)->kind == KIND_WALK && sT.sawBattle && ++sT.stuck < 5
                  && CurMap() == (Plan(sT.step)->x == 0 ? sTrials[gHalunaAutotestTrial].host : sTrials[gHalunaAutotestTrial].site))
            {
                sT.mode = MODE_WALK; sT.modeFrames = 0;   // a trainer of the island came first
            }
            else
            {
                CheckStep(sT.step);
                sT.step++;
                StartStep();
            }
        }
        if (sT.modeFrames > 40000) { Check(FALSE, "settle timeout"); sT.step++; StartStep(); }
        break;

    case MODE_DONE:
        if (sT.modeFrames > 60)
            Exit(sErrors ? 1 : 0);
        break;
    }
    return keys;
}
