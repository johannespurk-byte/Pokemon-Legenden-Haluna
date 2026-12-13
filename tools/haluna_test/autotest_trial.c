// Pokemon Legenden Haluna - headless autopilot for the eight island trials.
// Only compiled into the test ROM made by tools/haluna_test/run_trial_test.py:
// ReadKeys() asks HalunaAutotest_Keys() which buttons to press. For every town the pilot visits the
// arena (king / queen too early), walks from the island through the entrance of the ritual site, does
// the trial there (captain, torch too early, trial trainers, torches, totem Pokemon), walks out again
// and beats the king / queen in the arena (seal). It logs every text box, battle and flag state via
// mGBA's debug log, takes screenshots and exits with swi 3 (code 1 if something is missing).
// The sites: tools/haluna_map/ritual_sites.py.
#include "global.h"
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
enum { KIND_FIXED, KIND_TRAINER, KIND_SIGN, KIND_WARP, KIND_WALK, KIND_SHOT };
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
    case 8: st = S(6, 8, KIND_SIGN, 0, "torch_too_early"); break;
    case 9: case 10: case 11:
        st = S(t->crew[i - 9].x, t->crew[i - 9].y, KIND_TRAINER, t->crew[i - 9].trainer, "trainer"); break;
    case 12: st = S(t->captain[0], t->captain[1], KIND_FIXED, 0, "captain_after_trainers"); break;
    case 13: st = S(6, 8, KIND_SIGN, 0, "torch_left"); break;
    case 14: st = S(14, 8, KIND_SIGN, 0, "torch_right"); break;
    case 15: st = S(0, 0, KIND_SHOT, 0, "totem"); break;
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

enum { MODE_BOOT, MODE_NEXT, MODE_WARP, MODE_WALK, MODE_SHOT, MODE_MOVE, MODE_FACE, MODE_SETTLE, MODE_DONE };
static EWRAM_DATA struct {
    u32 frame, modeFrames, quiet, battleFrames;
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
    case 14: Check(FlagGet(FLAG_TEMP_11) && FlagGet(FLAG_TEMP_12) && !FlagGet(FLAG_TEMP_13), "totem called"); break;
    case 16: Check(trial, "totem beaten"); break;
    case 18: Check(CurMap() == t->host && PX() == t->backX && PY() == t->backY, "back on the island"); break;
    case 21: Check(FlagGet(FLAG_BADGE01_GET + gHalunaAutotestTrial) && TFlag(t->king), "seal"); break;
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
        sT.mode = s->kind == KIND_WARP ? MODE_WARP : s->kind == KIND_SHOT ? MODE_SHOT
                : s->kind == KIND_WALK && s->x == 0 ? MODE_WALK : MODE_MOVE;
        return;
    }
}

static void Settle(u8 returnMode)
{
    sT.mode = MODE_SETTLE; sT.returnMode = returnMode; sT.quiet = 0; sT.modeFrames = 0;
    sT.sawBattle = FALSE; sT.battleFrames = 0;
}

u16 HalunaAutotest_Keys(u16 real)
{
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
