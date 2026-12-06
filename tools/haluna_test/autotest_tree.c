// Pokemon Legenden Haluna - headless autopilot for the Battle Tree (Kampfbaum, tools/haluna_tree/tree.py).
// Only compiled into the test ROM made by tools/haluna_test/run_trial_test.py --pilot tree:
// after the new game the player becomes Champion with a level 70 Mewtwo (level scaling stays on), then
//   1. talks to the guide on the Summit League plateau (-> lobby),
//   2. starts a challenge and wins 21 battles in a row (silver Tree Master at 20), then quits,
//   3. starts again with a Mewtwo that only knows Splash and loses (no whiteout, streak reset),
//   4. buys a Rare Candy for 5 BP at the exchange counter,
//   5. reads the record board.
// Logs every text box and battle in German and takes screen dumps for render_dump.py.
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
#define WINS 21

struct Phase { u16 map; s8 x, y; u16 faceKey; const char *name; };
static const struct Phase sPhases[] = {
    {MAP_HALUNA_GIPFELLIGA, 25, 24, DPAD_UP, "guide"},
    {MAP_HALUNA_KAMPFBAUM, 6, 6, DPAD_UP, "streak"},
    {MAP_HALUNA_KAMPFBAUM, 6, 6, DPAD_UP, "lose"},
    {MAP_HALUNA_KAMPFBAUM, 10, 6, DPAD_UP, "shop"},
    {MAP_HALUNA_KAMPFBAUM, 14, 6, DPAD_UP, "record"},
};

enum { MODE_BOOT, MODE_SETUP, MODE_WARP, MODE_ARRIVE, MODE_FACE, MODE_RUN, MODE_DONE };
static EWRAM_DATA struct {
    u32 frame, modeFrames, quiet, battleFrames, lastTextHash, lastBattleHash;
    u16 lastStreak, dumped;
    u8 mode, phase, opened, sawBattle, battles, problems, sawSilver;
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
    LOG("  [%s] map %d.%d streak=%d best=%d bp=%d candy=%d nowhiteout=%d hp=%d/%d", tag,
        gSaveBlock1Ptr->location.mapGroup, gSaveBlock1Ptr->location.mapNum, VarGet(VAR_HALUNA_TREE_STREAK),
        VarGet(VAR_HALUNA_TREE_BEST), VarGet(VAR_HALUNA_TREE_BP), CountTotalItemQuantityInBag(ITEM_RARE_CANDY),
        FlagGet(FLAG_HALUNA_TREE_CHALLENGE), GetMonData(&gPlayerParty[0], MON_DATA_HP),
        GetMonData(&gPlayerParty[0], MON_DATA_MAX_HP));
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

static void SetMoves(u16 move)
{
    u32 i, m;
    u8 pp = 40;
    for (m = 0; m < CalculatePlayerPartyCount(); m++)
    {
        for (i = 0; i < MAX_MON_MOVES; i++)
        {
            SetMonData(&gPlayerParty[m], MON_DATA_MOVE1 + i, &move);
            SetMonData(&gPlayerParty[m], MON_DATA_PP1 + i, &pp);
        }
    }
}

static void Setup(void)
{
    u32 i;
    u8 met = 5;
    FlagSet(FLAG_SYS_POKEMON_GET);
    FlagSet(FLAG_IS_CHAMPION);
    gSaveBlock2Ptr->optionsBattleStyle = OPTIONS_BATTLE_STYLE_SET;   // no "switch Pokemon?" after each knockout
    FlagSet(FLAG_VISITED_HALUNA_GIPFELLIGA);
    ZeroPlayerPartyMons();
    // three Mewtwo: an opponent's Destiny Bond or Perish Song may take one down
    for (i = 0; i < 3; i++)
    {
        ScriptGiveMon(SPECIES_MEWTWO, 70, ITEM_NONE);
        SetMonData(&gPlayerParty[i], MON_DATA_MET_LEVEL, &met);   // stays obedient
    }
    SetMoves(MOVE_THOUSAND_ARROWS);                                 // hits every type, also flying ones
    HealPlayerParty();
    LogVars("start");
}

static void Warp(void)
{
    const struct Phase *ph = &sPhases[sT.phase];
    LOG("PHASE %d %s: stand %d,%d", sT.phase, ph->name, ph->x, ph->y);
    if (sT.phase == 2)
        SetMoves(MOVE_SPLASH);   // this challenge must be lost
    HealPlayerParty();
    SetWarpDestination(ph->map >> 8, ph->map & 0xFF, WARP_ID_NONE, ph->x, ph->y);
    DoWarp();
    sT.mode = MODE_ARRIVE; sT.modeFrames = 0; sT.quiet = 0;
}

static void Check(void)
{
    LogVars(sPhases[sT.phase].name);
    switch (sT.phase)
    {
    case 0:
        Expect(OnMap(MAP_HALUNA_KAMPFBAUM), "the guide brought the player into the Battle Tree lobby");
        break;
    case 1:
        Expect(OnMap(MAP_HALUNA_KAMPFBAUM), "back in the lobby after quitting");
        Expect(VarGet(VAR_HALUNA_TREE_BEST) == WINS, "best streak is 21");
        Expect(VarGet(VAR_HALUNA_TREE_STREAK) == 0, "streak reset after quitting");
        Expect(VarGet(VAR_HALUNA_TREE_BP) == 10 + 22 + 10, "42 BP (10 x 1, 11 x 2, silver bonus 10)");
        Expect(sT.sawSilver, "Tree Master Liana (silver) was battle 20");
        Expect(sT.battles == WINS, "21 battles fought");
        break;
    case 2:
        Expect(OnMap(MAP_HALUNA_KAMPFBAUM), "lost without whiteout, back in the lobby");
        Expect(VarGet(VAR_HALUNA_TREE_BEST) == WINS, "best streak still 21");
        Expect(VarGet(VAR_HALUNA_TREE_STREAK) == 0, "streak reset after the loss");
        Expect(VarGet(VAR_HALUNA_TREE_BP) == 42, "no BP for a loss");
        Expect(!FlagGet(FLAG_HALUNA_TREE_CHALLENGE), "no-whiteout flag cleared");
        Expect(GetMonData(&gPlayerParty[0], MON_DATA_HP) == GetMonData(&gPlayerParty[0], MON_DATA_MAX_HP)
            && GetMonData(&gPlayerParty[2], MON_DATA_HP) == GetMonData(&gPlayerParty[2], MON_DATA_MAX_HP), "team healed");
        SetMoves(MOVE_THOUSAND_ARROWS);
        break;
    case 3:
        Expect(CountTotalItemQuantityInBag(ITEM_RARE_CANDY) == 1, "bought one Rare Candy");
        Expect(VarGet(VAR_HALUNA_TREE_BP) == 37, "paid 5 BP");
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

static void KeepBattleShort(void)
{
    u32 b;
    if (sT.phase == 2)
    {   // only the first Mewtwo may fight (no "choose the next Pokemon" menu); the tree heals them all afterwards
        u16 zero = 0;
        SetMonData(&gPlayerParty[1], MON_DATA_HP, &zero);
        SetMonData(&gPlayerParty[2], MON_DATA_HP, &zero);
    }
    for (b = 0; b < gBattlersCount; b++)
    {
        if (GetBattlerSide(b) == B_SIDE_PLAYER)
        {
            if (sT.phase == 2)
            {
                if (gBattleMons[b].hp > 1)
                    gBattleMons[b].hp = 1;
            }
            else
            {
                gBattleMons[b].hp = gBattleMons[b].maxHP;
                gBattleMons[b].pp[0] = 10;
            }
        }
        else if (sT.phase != 2 && gBattleMons[b].hp > 1)
            gBattleMons[b].hp = 1;
    }
}

// which button answers: A everywhere, except NO to "keep on battling?" after 21 wins
// and B to leave the shop once the candy is bought
static u16 AnswerKey(void)
{
    if (sT.phase == 1 && VarGet(VAR_HALUNA_TREE_STREAK) >= WINS)
        return B_BUTTON;
    if (sT.phase == 3 && CountTotalItemQuantityInBag(ITEM_RARE_CANDY) >= 1)
        return B_BUTTON;
    return A_BUTTON;
}

u16 HalunaAutotest_Keys(u16 real)
{
    u16 keys = 0;
    (void)real;
    if (!sT.opened) { MgbaOpen(); sT.opened = TRUE; LOG("Haluna Battle Tree autotest (German)"); }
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
            KeepBattleShort();
            if (sT.battleFrames == 200)
            {
                struct Pokemon *opp = &gParties[B_TRAINER_OPPONENT_A][0];
                LOG("    BATTLE %d trainer=%d lead species=%d level=%d (player level %d)", sT.battles,
                    TRAINER_BATTLE_PARAM.opponentA, GetMonData(opp, MON_DATA_SPECIES), GetMonData(opp, MON_DATA_LEVEL),
                    GetMonData(&gPlayerParty[0], MON_DATA_LEVEL));
                if (TRAINER_BATTLE_PARAM.opponentA == TRAINER_AURON && sT.battles == 20)
                    sT.sawSilver = TRUE;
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
            {   // one dump per text situation: first text, each new opponent, the shop menu
                u16 streak = VarGet(VAR_HALUNA_TREE_STREAK);
                if (sT.dumped == 0 || (sT.phase == 1 && streak != sT.lastStreak && (streak == 0 || streak == 19))
                    || (sT.phase == 3 && sT.dumped == 1 && sT.modeFrames > 400))
                {
                    if (sT.modeFrames % 50 == 0)
                    {
                        ScreenDump(Tag(NumTag("text", sT.dumped)));
                        sT.dumped++;
                        sT.lastStreak = streak;
                    }
                }
            }
            sT.quiet = 0;
            keys = (sT.modeFrames % 16 < 4) ? AnswerKey() : 0;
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
