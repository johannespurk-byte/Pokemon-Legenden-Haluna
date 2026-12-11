// Pokemon Legenden Haluna - headless autopilot for the island trial of Palmenhain.
// Only compiled into the test ROM made by tools/haluna_test/run_trial_test.py:
// ReadKeys() asks HalunaAutotest_Keys() which buttons to press. The pilot walks through the
// trial (captain, king too early, trial trainers, totem too early, king, totem, seal) and
// logs every text box, battle and flag state via mGBA's debug log, then exits with swi 3.
#include "global.h"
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

#define LOG(...) MgbaPrintf(MGBA_LOG_WARN, __VA_ARGS__)


// the arena (tools/haluna_ui/island_arenas.py): 13 x 20, currents in the middle, tiki torches
// (signs, read from below) at 1,3 and 11,3; the totem shows up once both burn
#define ARENA_W 13
#define ARENA_H 20
enum { KIND_FIXED, KIND_TRAINER, KIND_SIGN };
struct Step { s8 x, y; u8 kind; u16 trainer; const char *tag; };
static const struct Step sSteps[] = {
    {4, 18, KIND_FIXED, 0, "captain_start"},
    {6, 2, KIND_FIXED, 0, "king_too_early"},
    {2, 7, KIND_TRAINER, TRAINER_JOSH, "trainer_jannik"},
    {10, 10, KIND_TRAINER, TRAINER_TOMMY, "trainer_lotta"},
    {8, 11, KIND_TRAINER, TRAINER_MARC, "trainer_bernd"},
    {4, 18, KIND_FIXED, 0, "captain_after_trainers"},
    {1, 3, KIND_SIGN, 0, "torch_too_early"},
    {6, 2, KIND_FIXED, 0, "king_battle"},
    {4, 18, KIND_FIXED, 0, "captain_after_king"},
    {6, 4, KIND_FIXED, 0, "totem_before_torches"},
    {1, 3, KIND_SIGN, 0, "torch_left"},
    {11, 3, KIND_SIGN, 0, "torch_right"},
    {6, 4, KIND_FIXED, 0, "totem_battle"},
    {6, 2, KIND_FIXED, 0, "king_after_seal"},
    {4, 18, KIND_FIXED, 0, "captain_after_seal"},
};

enum { MODE_BOOT, MODE_NEXT, MODE_MOVE, MODE_FACE, MODE_SETTLE, MODE_DONE };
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

static void LogFlags(const char *tag)
{
    LOG("  [%s] trial=%d seal=%d gymflag=%d tm=%d | jannik=%d lotta=%d bernd=%d koralia=%d",
        tag, FlagGet(FLAG_HALUNA_TRIAL_1), FlagGet(FLAG_BADGE01_GET), FlagGet(FLAG_DEFEATED_RUSTBORO_GYM),
        FlagGet(FLAG_RECEIVED_TM_ROCK_TOMB), TFlag(TRAINER_JOSH), TFlag(TRAINER_TOMMY), TFlag(TRAINER_MARC),
        TFlag(TRAINER_ROXANNE_1));
    LOG("  [%s] z-ring=%d waterium=%d torches=%d/%d totem_hidden=%d", tag, CheckBagHasItem(ITEM_Z_POWER_RING, 1),
        CheckBagHasItem(ITEM_WATERIUM_Z, 1), FlagGet(FLAG_TEMP_11), FlagGet(FLAG_TEMP_12), FlagGet(FLAG_TEMP_13));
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
}

static bool32 Passable(s16 x, s16 y)
{
    u32 i;
    if (x < 0 || y < 0 || x >= ARENA_W || y >= ARENA_H || MapGridGetCollisionAt(x + MAP_OFFSET, y + MAP_OFFSET))
        return FALSE;
    if (y == ARENA_H - 1 && (x == 6 || x == 7))
        return FALSE;   // door warps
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
    static EWRAM_DATA u8 prevDir[ARENA_H][ARENA_W];
    static EWRAM_DATA u8 prevX[ARENA_H][ARENA_W], prevY[ARENA_H][ARENA_W];
    static EWRAM_DATA u8 queue[ARENA_W * ARENA_H][2];
    u32 head = 0, tail = 0, i;
    s16 sx = PX(), sy = PY();
    if (sx < 0 || sy < 0 || sx >= ARENA_W || sy >= ARENA_H)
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

static void StartStep(void)
{
    const struct Step *s;
    if (gSaveBlock1Ptr->location.mapGroup != MAP_GROUP(MAP_HALUNA_PALMENHAIN_ARENA)
     || gSaveBlock1Ptr->location.mapNum != MAP_NUM(MAP_HALUNA_PALMENHAIN_ARENA))
    {
        LOG("ABORT: left the arena (map %d.%d) - whiteout?", gSaveBlock1Ptr->location.mapGroup,
            gSaveBlock1Ptr->location.mapNum);
        LogFlags("abort");
        sT.mode = MODE_DONE;
        return;
    }
    HealPlayerParty();
    while (sT.step < ARRAY_COUNT(sSteps))
    {
        s = &sSteps[sT.step];
        if (s->kind == KIND_TRAINER && TFlag(s->trainer))
        {
            LOG("STEP %d %s: already beaten", sT.step, s->tag);
            sT.step++;
            continue;
        }
        sT.tx = s->x; sT.ty = s->y;
        LOG("STEP %d %s -> object at %d,%d (player %d,%d)", sT.step, s->tag, sT.tx, sT.ty, PX(), PY());
        sT.mode = MODE_MOVE; sT.modeFrames = 0; sT.stuck = 0; sT.idle = 0; sT.lastX = -1;
        return;
    }
    LOG("FINAL");
    LogFlags("final");
    sT.mode = MODE_DONE;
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
    if (sT.frame > 300000) { LOG("TIMEOUT"); LogFlags("timeout"); Exit(1); }

    switch (sT.mode)
    {
    case MODE_BOOT:
        if (gMain.callback2 == CB2_Overworld
         && gSaveBlock1Ptr->location.mapGroup == MAP_GROUP(MAP_HALUNA_PALMENHAIN_ARENA)
         && gSaveBlock1Ptr->location.mapNum == MAP_NUM(MAP_HALUNA_PALMENHAIN_ARENA))
        {
            if (!Locked() && ++sT.quiet > 60)
            {
                struct Pokemon *mon = &gParties[B_TRAINER_PLAYER][0];
                u32 i;
                u16 move = MOVE_PSYSTRIKE;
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
            if (sSteps[sT.step].kind == KIND_SIGN && i != 0)
                continue;
            if (PX() + sDX[i] == sT.tx && PY() + sDY[i] == sT.ty)
            {
                sT.faceKey = sDKey[i]; sT.faceDir = sDDir[i]; sT.mode = MODE_FACE; sT.modeFrames = 0;
                break;
            }
        }
        if (sT.mode == MODE_FACE)
            break;
        sT.stuck++;
        keys = NextKey(sT.tx, sT.ty, sSteps[sT.step].kind == KIND_SIGN);
        sT.idle = 0;
        if (keys == 0 || sT.stuck > 400)
        {
            LOG("  no way to %d,%d from %d,%d", sT.tx, sT.ty, PX(), PY());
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
            LogFlags(sSteps[sT.step].tag);
            if (sT.returnMode == MODE_MOVE)
            {
                sT.mode = MODE_MOVE;
                if (sSteps[sT.step].kind == KIND_TRAINER) StartStep();   // the trainer may have moved
            }
            else
            {
                sT.step++;
                StartStep();
            }
        }
        if (sT.modeFrames > 40000) { LOG("  settle timeout"); sT.step++; StartStep(); }
        break;

    case MODE_DONE:
        if (sT.modeFrames > 60)
            Exit(0);
        break;
    }
    return keys;
}
