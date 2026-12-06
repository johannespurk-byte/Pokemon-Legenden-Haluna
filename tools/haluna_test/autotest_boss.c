// Pokemon Legenden Haluna - headless autopilot for the battle features (src/haluna_battle.c).
// Only compiled into the test ROM made by tools/haluna_test/run_trial_test.py --pilot boss:
//  1. a wild battle in the Mondgrotte must start with Psychic Terrain
//  2. a battle against island queen Koralia with only her last Pokemon left: it is put to half HP,
//     at the end of the turn she steps in (boss moment) and its stats must rise.
// Logs the battle texts and AI flags and takes screen dumps for render_dump.py.
#include "global.h"
#include "main.h"
#include "battle.h"
#include "battle_gimmick.h"
#include "battle_setup.h"
#include "event_data.h"
#include "event_object_movement.h"
#include "overworld.h"
#include "field_screen_effect.h"
#include "pokemon.h"
#include "script.h"
#include "script_pokemon_util.h"
#include "sprite.h"
#include "constants/battle.h"
#include "constants/characters.h"
#include "constants/flags.h"
#include "constants/trainers.h"
#include "constants/opponents.h"
#include "data.h"
#include "haluna_battle.h"
#include "battle_ai_main.h"
#include "constants/items.h"
#include "constants/map_groups.h"
#include "constants/moves.h"
#include "constants/species.h"
#include "gba/isagbprint.h"
#include "../tools/haluna_test/screendump.h"

#define LOG(...) MgbaPrintf(MGBA_LOG_WARN, __VA_ARGS__)

enum { MODE_BOOT, MODE_SCENE, MODE_WARP, MODE_WILD, MODE_BOSS_SETUP, MODE_BOSS, MODE_DONE };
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

static void Exit(u32 code)
{
    register u32 r0 asm("r0") = code;
    asm volatile("swi 0x3" :: "r" (r0));
}

static bool32 InBattle(void) { return gMain.callback2 == BattleMainCB2; }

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

u16 HalunaAutotest_Keys(u16 real)
{
    u16 keys = 0;
    (void)real;
    if (!sT.opened) { MgbaOpen(); sT.opened = TRUE; LOG("Haluna battle features autotest (German)"); }
    gSaveBlock2Ptr->optionsLanguage = 1;
    sT.frame++; sT.modeFrames++;
    if (sT.frame > 40000) { LOG("TIMEOUT mode=%d", sT.mode); Exit(1); }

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
            struct Pokemon *mon = &gParties[B_TRAINER_PLAYER][0];
            ScriptGiveMon(SPECIES_PIKACHU, 30, ITEM_NONE);
            SetMoves(mon, MOVE_THUNDERBOLT, MOVE_NONE);
            FlagSet(FLAG_SYS_POKEMON_GET);
            FlagSet(FLAG_BADGE01_GET); FlagSet(FLAG_BADGE02_GET); FlagSet(FLAG_BADGE03_GET);
            LOG("badges %d, AI flags for Koralia: 0x%08x%08x", HalunaBattle_CountBadges(),
                (u32)(HalunaBattle_AdjustTrainerAiFlags(GetTrainerAIFlagsFromId(TRAINER_ROXANNE_1)) >> 32),
                (u32)HalunaBattle_AdjustTrainerAiFlags(GetTrainerAIFlagsFromId(TRAINER_ROXANNE_1)));
            SetWarpDestination(MAP_GROUP(MAP_HALUNA_MONDGROTTE), MAP_NUM(MAP_HALUNA_MONDGROTTE), WARP_ID_NONE, -1, -1);
            DoWarp();
            sT.mode = MODE_WARP; sT.modeFrames = 0;
        }
        break;

    case MODE_WARP:
        if (sT.modeFrames == 300)
        {
            LOG("map %d.%d, starting wild battle", gSaveBlock1Ptr->location.mapGroup, gSaveBlock1Ptr->location.mapNum);
            CreateScriptedWildMon(SPECIES_BLISSEY, 5, ITEM_NONE);
            SetMoves(&gParties[B_TRAINER_OPPONENT_A][0], MOVE_SPLASH, MOVE_NONE);
            BattleSetup_StartScriptedWildBattle();
            sT.mode = MODE_WILD; sT.modeFrames = 0;
        }
        break;

    case MODE_WILD:
        if (InBattle())
        {
            LogText(gDisplayedStringBattle);
            if (sT.modeFrames == 520) { LOG("terrain %d (psychic %d)", gFieldTimers.terrain, B_TERRAIN_PSYCHIC); ScreenDump("wild_terrain"); }
            if (sT.usedAt == 0)
            {
                char buf[8];
                Decode(gDisplayedStringBattle, buf, sizeof(buf));
                if (buf[0] == 'W' && buf[1] == 'a' && buf[2] == 's')   // "Was soll ... tun?"
                    sT.usedAt = sT.modeFrames;
                else
                    keys = (sT.modeFrames > 600 && sT.modeFrames % 30 < 4) ? A_BUTTON : 0;
            }
            else
            {
                u32 t = sT.modeFrames - sT.usedAt;
                if (t >= 20 && t < 24) keys = A_BUTTON;          // open the move menu
                else if (t >= 70 && t < 74) keys = L_BUTTON;     // move description (German)
                else if (t == 130) ScreenDump("move_info");
                else if (t >= 150 && t < 154) keys = L_BUTTON;
                else if (t > 200) keys = (sT.modeFrames % 30 < 4) ? A_BUTTON : 0;   // Thunderbolt
            }
        }
        else if (sT.modeFrames > 1000 && gMain.callback2 == CB2_Overworld && !ArePlayerFieldControlsLocked())
        {   // the boss battle indoors, where no wild Pokemon walk into the player while it waits
            SetWarpDestination(MAP_GROUP(MAP_HALUNA_MUSCHELBUCHT_STRANDLABOR), MAP_NUM(MAP_HALUNA_MUSCHELBUCHT_STRANDLABOR), WARP_ID_NONE, -1, -1);
            DoWarp();
            sT.mode = MODE_BOSS_SETUP; sT.modeFrames = 0;
        }
        break;

    case MODE_BOSS_SETUP:
        if (sT.modeFrames < 200 || gMain.callback2 != CB2_Overworld
         || gSaveBlock1Ptr->location.mapNum != MAP_NUM(MAP_HALUNA_MUSCHELBUCHT_STRANDLABOR)
         || gSaveBlock1Ptr->location.mapGroup != MAP_GROUP(MAP_HALUNA_MUSCHELBUCHT_STRANDLABOR))
            break;
        {
            SetMoves(&gParties[B_TRAINER_PLAYER][0], MOVE_SPLASH, MOVE_NONE);
            gBattleTypeFlags = BATTLE_TYPE_TRAINER;
            TRAINER_BATTLE_PARAM.opponentA = TRAINER_ROXANNE_1;
            TRAINER_BATTLE_PARAM.opponentB = 0xFFFF;
            CreateNPCTrainerPartyFromTrainer(gParties[B_TRAINER_OPPONENT_A], GetTrainerStructFromId(TRAINER_ROXANNE_1));
            gBattleEnvironment = BattleSetup_GetEnvironmentId();
            CalculateEnemyPartyCount();
            gDisplayedStringBattle[0] = EOS;
            BattleSetup_StartTrainerBattle_Debug();
            sT.mode = MODE_BOSS; sT.modeFrames = 0; sT.shot = 0;
        }
        break;

    case MODE_BOSS:
        if (!InBattle())
            break;
        LogText(gDisplayedStringBattle);
        if (sT.shot == 0)
        {
            char buf[16];
            Decode(gDisplayedStringBattle, buf, sizeof(buf));
            if (!(gBattleTypeFlags & BATTLE_TYPE_TRAINER) || gBattleMons[1].maxHP == 0
             || !(buf[0] == 'W' && buf[1] == 'a' && buf[2] == 's'))   // wait for "Was soll ... tun?"
            {
                keys = (sT.modeFrames % 30 < 4) ? A_BUTTON : 0;
                break;
            }
            {
                u32 i, alive = 0;
                u16 zero = 0;
                for (i = 0; i < PARTY_SIZE; i++)   // the battle rebuilt her party: knock out everyone but the active one
                {
                    if (i != gBattlerPartyIndexes[1])
                        SetMonData(&gParties[B_TRAINER_OPPONENT_A][i], MON_DATA_HP, &zero);
                    if (GetMonData(&gParties[B_TRAINER_OPPONENT_A][i], MON_DATA_HP) != 0)
                        alive++;
                }
                LOG("boss: opponent mons alive %d, trainer %d", alive, TRAINER_BATTLE_PARAM.opponentA);
            }
            gBattleMons[1].hp = gBattleMons[1].maxHP * 45 / 100;
            LOG("boss: HP set to %d/%d, stages atk %d spatk %d speed %d", gBattleMons[1].hp, gBattleMons[1].maxHP,
                gBattleMons[1].statStages[STAT_ATK], gBattleMons[1].statStages[STAT_SPATK], gBattleMons[1].statStages[STAT_SPEED]);
            sT.shot = 1; sT.quiet = sT.modeFrames;
        }
        if (sT.shot >= 1 && sT.shot < 12 && sT.modeFrames > sT.quiet + 200 && sT.modeFrames % 60 == 0)
        {
            static const char *const tags[] = {"", "boss_01", "boss_02", "boss_03", "boss_04", "boss_05", "boss_06",
                                               "boss_07", "boss_08", "boss_09", "boss_10", "boss_11"};
            ScreenDump(tags[sT.shot]);
            sT.shot++;
        }
        if (sT.shot >= 12)
        {
            bool32 ok = gBattleMons[1].statStages[STAT_ATK] > DEFAULT_STAT_STAGE;
            LOG("boss: stages atk %d spatk %d speed %d", gBattleMons[1].statStages[STAT_ATK],
                gBattleMons[1].statStages[STAT_SPATK], gBattleMons[1].statStages[STAT_SPEED]);
            LOG(ok ? "DONE" : "FAIL: no boss moment");
            Exit(ok ? 0 : 1);
        }
        if (sT.shot >= 1)
            keys = (sT.modeFrames % 90 < 4) ? A_BUTTON : 0;   // Splash (slowly, so the dumps catch the boss moment)
        break;
    }
    return keys;
}
