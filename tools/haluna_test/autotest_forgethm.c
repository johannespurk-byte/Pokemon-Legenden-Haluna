// Pokemon Legenden Haluna - headless autopilot: HM moves can be forgotten (P_CAN_FORGET_HIDDEN_MOVE): a Pokemon with four HM moves levels up.
// Only compiled into the test ROM made by tools/haluna_test/run_trial_test.py --pilot forgethm.
#include "global.h"
#include "main.h"
#include "battle.h"
#include "battle_gimmick.h"
#include "battle_z_move.h"
#include "battle_controllers.h"
#include "move.h"
#include "battle_setup.h"
#include "battle_terastal.h"
#include "item.h"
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

#include "field_screen_effect.h"
#include "string_util.h"
#include "palette.h"
#include "data.h"
#include "constants/opponents.h"
#include "constants/abilities.h"
#include "option_menu.h"
#include "party_menu.h"
#include "constants/global.h"

enum { MODE_BOOT, MODE_SCENE, MODE_SETUP, MODE_BATTLE };
enum { TRAINER, WILD, WILD_DOUBLE };
static EWRAM_DATA struct {
    u32 frame, modeFrames, quiet, lastHash, lastCb;
    u16 species, dumpAt;
    u8 mode, opened, round, fails, started, changes, hpStage, env, scenes;
} sT = {0};

static const struct Round { const char *name; u8 kind; bool8 holdB; u16 lead; u8 level; u16 item; } sRounds[] =
{
    {"four HM moves, level up to 15", WILD, FALSE, SPECIES_BULBASAUR, 14, ITEM_NONE},
};
static const u16 sHMs[MAX_MON_MOVES] = {MOVE_SURF, MOVE_CUT, MOVE_STRENGTH, MOVE_FLY};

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
        LOG("    %d: \"%s\"", sT.modeFrames, buf);
}

static void Exit(u32 code)
{
    register u32 r0 asm("r0") = code;
    asm volatile("swi 0x3" :: "r" (r0));
}

static bool32 InBattle(void) { return gMain.callback2 == BattleMainCB2; }

static void Expect(bool32 ok, const char *what)
{
    if (ok) { LOG("  OK: %s", what); return; }
    LOG("  PROBLEM: %s", what);
    sT.fails++;
}

static const char *Tag(const char *prefix)
{
    static char tag[24];
    u32 n = 0;
    while (*prefix && n < 18) tag[n++] = *prefix++;
    tag[n++] = '_'; tag[n++] = '0' + sT.round; tag[n] = 0;
    return tag;
}

static void Short(struct Pokemon *mon)   // one point before the next level
{
    u32 exp = gExperienceTables[gSpeciesInfo[GetMonData(mon, MON_DATA_SPECIES)].growthRate][GetMonData(mon, MON_DATA_LEVEL) + 1] - 1;
    SetMonData(mon, MON_DATA_EXP, &exp);
}

u16 HalunaAutotest_Keys(u16 real)
{
    u16 keys = 0;
    (void)real;
    if (!sT.opened) { MgbaOpen(); sT.opened = TRUE; LOG("Haluna forget HM moves autotest (German)"); }
    gSaveBlock2Ptr->optionsLanguage = 1;
    sT.frame++; sT.modeFrames++;
    if (sT.frame > 300000) { LOG("TIMEOUT mode=%d round=%d", sT.mode, sT.round); ScreenDump("timeout"); Exit(1); }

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
        const struct Round *r = &sRounds[sT.round];
        struct Pokemon *party = gParties[B_TRAINER_PLAYER];
        if (gMain.callback2 != CB2_Overworld || ArePlayerFieldControlsLocked())
        {
            sT.quiet = 0;
            keys = (sT.modeFrames % 24 < 4) ? B_BUTTON : 0;
            break;
        }
        if (++sT.quiet < 60)
            break;
        if (sT.round > 0)
        {
            u32 k;
            for (k = 0; k < MAX_MON_MOVES; k++)
                LOG("  move %d: %d (was %d)", k, GetMonData(&party[0], MON_DATA_MOVE1 + k), sHMs[k]);
            Expect(GetMonData(&party[0], MON_DATA_LEVEL) == 15, "level 15");
            Expect(!MonKnowsMove(&party[0], MOVE_SURF), "Surf is forgotten");
            Expect(GetMonData(&party[0], MON_DATA_MOVE2) == MOVE_CUT && GetMonData(&party[0], MON_DATA_MOVE4) == MOVE_FLY, "the others stay");
        }
        if (sT.round == ARRAY_COUNT(sRounds))
        {
            LOG("%s: %d problems", sT.fails ? "FAIL" : "DONE", sT.fails);
            Exit(sT.fails != 0);
        }
        {
            u32 f;
            for (f = FLAG_BADGE01_GET; f <= FLAG_BADGE08_GET; f++) FlagSet(f);
        }
        FlagSet(FLAG_HALUNA_EXP_SHARE);
        FlagSet(FLAG_SYS_POKEMON_GET);
        VarSet(VAR_HALUNA_DEX_REWARDS, 12);
        gSaveBlock2Ptr->optionsBattleStyle = OPTIONS_BATTLE_STYLE_SET;
        ZeroPlayerPartyMons();
        ScriptGiveMon(r->lead, r->level, r->item);
        {
            u32 k;
            for (k = 0; k < MAX_MON_MOVES; k++) SetMonData(&party[0], MON_DATA_MOVE1 + k, &sHMs[k]);
        }
        Short(&party[0]);
        LOG("== round %d: %s", sT.round, r->name);
        if (r->kind == TRAINER)
        {
            TRAINER_BATTLE_PARAM.opponentA = TRAINER_RACHEL;
            TRAINER_BATTLE_PARAM.opponentB = 0xFFFF;
            gBattleTypeFlags = BATTLE_TYPE_TRAINER;
            gBattleEnvironment = BattleSetup_GetEnvironmentId();
            gIsDebugBattle = FALSE;
            CreateNPCTrainerPartyFromTrainer(gParties[B_TRAINER_OPPONENT_A], GetTrainerStructFromId(TRAINER_RACHEL));
            CalculateEnemyPartyCount();
            BattleSetup_StartTrainerBattle_Debug();
        }
        else if (r->kind == WILD)
        {
            CreateScriptedWildMon(SPECIES_WOOPER, 12, ITEM_NONE);
            BattleSetup_StartScriptedWildBattle();
        }
        else
        {
            CreateScriptedDoubleWildMon(SPECIES_WOOPER, 12, ITEM_NONE, SPECIES_WOOPER, 12, ITEM_NONE);
            BattleSetup_StartScriptedDoubleWildBattle();
        }
        sT.mode = MODE_BATTLE; sT.modeFrames = 0; sT.started = FALSE; sT.changes = 0; sT.species = 0; sT.dumpAt = 0; sT.hpStage = 0; sT.scenes = 0;
        break;
    }

    case MODE_BATTLE:
    {
        const struct Round *r = &sRounds[sT.round];
        u32 i;
        if ((u32)gMain.callback2 != sT.lastCb)
        {
            sT.lastCb = (u32)gMain.callback2;
            LOG("  callback 0x%08x", sT.lastCb);
        }
        if (sT.started && gMain.callback2 == CB2_Overworld)
        {
            sT.mode = MODE_SETUP; sT.modeFrames = 0; sT.quiet = 0; sT.round++;
            break;
        }
        if (sT.modeFrames > 60000) { LOG("TIMEOUT in battle"); ScreenDump("stuck"); Exit(1); }
        keys = (sT.modeFrames % 24 < 4) ? A_BUTTON : 0;
        if (!InBattle())
        {
            if (sT.started && r->holdB) keys = (sT.modeFrames % 60 < 50) ? B_BUTTON : 0;
            else if (sT.started && sT.modeFrames % 60 == 0 && sT.scenes < 6) { char t[] = "scene_a"; t[6] += sT.scenes++; ScreenDump(Tag(t)); }
            break;
        }
        if (gBattleMons[1].maxHP == 0 || gBattleMons[0].maxHP == 0)
            break;
        LogText(gDisplayedStringBattle);
        if (!sT.started) { sT.started = TRUE; sT.env = gBattleEnvironment; }
        for (i = 1; i < gBattlersCount; i += 2)
        {   // easy foes that do nothing and give little experience
            u16 k;
            for (k = 0; k < MAX_MON_MOVES; k++) gBattleMons[i].moves[k] = MOVE_SPLASH;
            gBattleMons[i].types[0] = gBattleMons[i].types[1] = TYPE_NORMAL;
            gBattleMons[i].level = 12; gBattleMons[i].ability = ABILITY_NONE; gBattleMons[i].item = ITEM_NONE;
            if (gBattleMons[i].hp > 1) gBattleMons[i].hp = 1;
        }
        for (i = 0; i < gBattlersCount; i += 2) gBattleMons[i].statStages[STAT_ACC] = 12;
        break;
    }
    }
    return keys;
}
