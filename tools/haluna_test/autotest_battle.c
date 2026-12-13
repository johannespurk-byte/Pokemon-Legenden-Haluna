// Pokemon Legenden Haluna - headless autopilot for the Inselkraft-Leiste (island power gauge).
// Only compiled into the test ROM made by tools/haluna_test/run_trial_test.py --pilot battle:
// after the wake-up scene it starts a "totem" wild battle (so both sides have a gauge) of a
// Pikachu against a Blissey that only knows Splash, attacks until the player's gauge is full,
// then presses START in the move menu to unleash the island power and checks that the gauge is
// used up. Logs the gauges and battle texts and takes screen dumps for render_dump.py.
#include "global.h"
#include "main.h"
#include "battle.h"
#include "battle_gimmick.h"
#include "battle_util.h"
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

enum { MODE_BOOT, MODE_SCENE, MODE_SETUP, MODE_BATTLE, MODE_DONE };
static EWRAM_DATA struct {
    u32 frame, modeFrames, quiet, lastHash, nextDump;
    u8 mode, opened, shot, lastGauge[2], toggled, used, usedDumps;
    u32 lastCb, usedAt, idle, idleMoves;
    s16 lastY2; u32 lastCbOpp;
} sT = {0};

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

static void MakeTag(char *out, const char *prefix, u32 n)
{
    while (*prefix)
        *out++ = *prefix++;
    *out++ = '0' + (n / 10) % 10;
    *out++ = '0' + n % 10;
    *out = 0;
}

static void Exit(u32 code)
{
    register u32 r0 asm("r0") = code;
    asm volatile("swi 0x3" :: "r" (r0));
}

static bool32 InBattle(void) { return gMain.callback2 == BattleMainCB2; }

// the gimmick trigger button is shown (and not sliding out) only in the move menu
static bool32 InMoveMenu(void)
{
    u8 id = gBattleStruct->gimmick.triggerSpriteId;
    return id != 0xFF && IsGimmickTriggerSpriteActive() && !gSprites[id].data[1];
}

static void SetMoves(struct Pokemon *mon, u16 move1, u16 move2)
{
    u16 moves[MAX_MON_MOVES] = {move1, move2, MOVE_NONE, MOVE_NONE};
    u8 pp = 30;
    u32 i;
    for (i = 0; i < MAX_MON_MOVES; i++)
    {
        SetMonData(mon, MON_DATA_MOVE1 + i, &moves[i]);
        SetMonData(mon, MON_DATA_PP1 + i, &pp);
    }
}

// how often a Pokemon of the player obeys in 1000 tries (no seal yet, level cap 16)
static void CheckObedience(const char *what, u32 level, u32 metLevel, bool32 traded, bool32 always)
{
    struct BattlePokemon old = gBattleMons[0];
    enum BattlerId attacker = gBattlerAttacker;
    u32 i, n = 0;

    gBattlerAttacker = 0;
    gBattleMons[0].level = level;
    gBattleMons[0].metLevel = metLevel;
    if (traded)
        gBattleMons[0].otId ^= 0x1234;
    for (i = 0; i < 1000; i++)
        n += (GetAttackerObedienceForAction() == OBEYS);
    gBattleMons[0] = old;
    gBattlerAttacker = attacker;
    LOG("  obeys %d/1000: %s (Lv%d, met at Lv%d)", n, what, level, metLevel);
    if ((n == 1000) != always) { LOG("FAIL: obedience"); Exit(1); }
}

u16 HalunaAutotest_Keys(u16 real)
{
    u16 keys = 0;
    char tag[24];
    (void)real;
    if (!sT.opened) { MgbaOpen(); sT.opened = TRUE; LOG("Haluna island power autotest (German)"); }
    gSaveBlock2Ptr->optionsLanguage = 1;   // this pilot battles in German (the trial pilot in English)
    sT.frame++; sT.modeFrames++;
    if (sT.frame > 40000) { LOG("TIMEOUT mode=%d", sT.mode); Exit(1); }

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

    case MODE_SCENE:   // wake-up scene
        if (ArePlayerFieldControlsLocked())
        {
            sT.quiet = 0;
            keys = (sT.modeFrames % 24 < 4) ? A_BUTTON : 0;
        }
        else if (++sT.quiet > 90)
        {
            sT.mode = MODE_SETUP; sT.modeFrames = 0;
        }
        break;

    case MODE_SETUP:
    {
        struct Pokemon *mon = &gParties[B_TRAINER_PLAYER][0];
        ScriptGiveMon(SPECIES_PIKACHU, 30, ITEM_NONE);
        SetMoves(mon, MOVE_TACKLE, MOVE_THUNDER_SHOCK);
        FlagSet(FLAG_SYS_POKEMON_GET);
        FlagSet(FLAG_HALUNA_TOTEM_BATTLE);   // totem battle: the opponent gets a gauge too
        CreateScriptedWildMon(SPECIES_BLISSEY, 50, ITEM_NONE);
        SetMoves(&gParties[B_TRAINER_OPPONENT_A][0], MOVE_SPLASH, MOVE_NONE);
        BattleSetup_StartScriptedWildBattle();
        LOG("battle: Pikachu Lv30 (Tackle) vs. Blissey Lv50 (Splash), totem flag set");
        sT.mode = MODE_BATTLE; sT.modeFrames = 0; sT.nextDump = 0;
        break;
    }

    case MODE_BATTLE:
    {
        u8 g0, g1;
        if (!InBattle())
        {
            if (sT.modeFrames > 600)
            {
                LOG("battle over (used=%d)", sT.used);
                LOG(sT.used ? "DONE" : "FAIL: island power never used");
                Exit(sT.used ? 0 : 1);
            }
            break;
        }
        LogText(gDisplayedStringBattle);
        if (gBattleMons[1].hp == 0)
        {
            keys = (sT.modeFrames % 30 < 4) ? A_BUTTON : 0;
            break;   // battle is ending, gBattleStruct goes away
        }
        g0 = gBattleStruct->halunaIslandGauge[B_SIDE_PLAYER];
        g1 = gBattleStruct->halunaIslandGauge[B_SIDE_OPPONENT];
        if (g0 != sT.lastGauge[0] || g1 != sT.lastGauge[1])
        {
            LOG("  gauge player %d  opponent %d  (Blissey HP %d/%d)", g0, g1,
                gBattleMons[1].hp, gBattleMons[1].maxHP);
            sT.lastGauge[0] = g0; sT.lastGauge[1] = g1;
        }
        if (sT.nextDump == 0 && sT.modeFrames > 700)
        {
            ScreenDump("battle_start");
            sT.nextDump = 1;
            CheckObedience("own", 14, 11, FALSE, TRUE);
            CheckObedience("own", 60, 52, FALSE, TRUE);
            CheckObedience("traded, up to the cap", 16, 5, TRUE, TRUE);
            CheckObedience("traded, over the cap", 30, 5, TRUE, FALSE);
        }
        if (sT.nextDump == 1 && sT.idle < 320)   // idle: nothing pressed, the opponent should move
        {
            struct Sprite *opp = &gSprites[gBattlerSpriteIds[1]];
            sT.idle++;
            if (opp->y2 != sT.lastY2 || (u32)opp->callback != sT.lastCbOpp)
            {
                sT.idleMoves++;
                sT.lastY2 = opp->y2; sT.lastCbOpp = (u32)opp->callback;
            }
            if (sT.idle % 40 == 0)
                LOG("  idle %d: opponent y2 %d x2 %d anim %d callback 0x%08x", sT.idle, opp->y2, opp->x2, opp->animNum, (u32)opp->callback);
            if (sT.idle >= 100 && sT.idle < 260 && sT.idle % 8 == 0)   // frames for an animated preview
            {
                static const char *const tags[] = {"idle_00", "idle_01", "idle_02", "idle_03", "idle_04",
                    "idle_05", "idle_06", "idle_07", "idle_08", "idle_09", "idle_10", "idle_11", "idle_12",
                    "idle_13", "idle_14", "idle_15", "idle_16", "idle_17", "idle_18", "idle_19"};
                ScreenDump(tags[(sT.idle - 100) / 8]);
            }
            if (sT.idle == 319) LOG("  idle: opponent sprite changed %d times in 320 frames", sT.idleMoves);
            break;
        }
        if (!sT.used && gBattleMons[1].hp != 0 && HasTrainerUsedGimmick(0, GIMMICK_ISLAND))
        {
            sT.used = TRUE; sT.usedAt = sT.modeFrames;
            LOG("  island power used at frame %d", sT.modeFrames);
        }

        if (InMoveMenu() && !sT.used && gBattleStruct->gimmick.usableGimmick[0] == GIMMICK_ISLAND)
        {
            // gauge full: the trigger is shown - toggle it with START, then attack
            if (!gBattleStruct->gimmick.playerSelect)
            {
                if (!sT.toggled)
                {
                    LOG("  move menu with island power trigger (gauge %d)", g0);
                    sT.toggled = TRUE; sT.quiet = sT.modeFrames;
                }
                if (sT.modeFrames - sT.quiet == 30)
                    ScreenDump("ready_menu");
                if (sT.modeFrames - sT.quiet >= 40)
                    keys = (sT.modeFrames % 30 < 4) ? START_BUTTON : 0;
            }
            else
            {
                static u8 shown;
                if (!shown) { shown = TRUE; sT.quiet = sT.modeFrames; }
                if (sT.modeFrames - sT.quiet == 30) { LOG("  toggled, move menu shows the island move"); ScreenDump("toggled_menu"); }
                if (sT.modeFrames - sT.quiet >= 40)
                    keys = (sT.modeFrames % 30 < 4) ? A_BUTTON : 0;
            }
            break;
        }
        if (sT.used && sT.usedDumps < 3 && sT.modeFrames == sT.usedAt + 60 + sT.usedDumps * 140)
        {
            MakeTag(tag, "used_", sT.usedDumps++);
            ScreenDump(tag);
        }
        if (sT.used && sT.modeFrames > sT.usedAt + 1400)
        {
            LOG("DONE (gauge player %d, used)", g0);
            Exit(0);
        }
        if (!sT.used && g0 >= 50 && sT.shot == 0 && sT.modeFrames % 30 == 15)
        {
            ScreenDump("half_gauge");
            sT.shot = 1;
        }
        keys = (sT.modeFrames % 30 < 4) ? A_BUTTON : 0;
        break;
    }
    }
    return keys;
}
