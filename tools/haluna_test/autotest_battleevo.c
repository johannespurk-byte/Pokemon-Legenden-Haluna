// Pokemon Legenden Haluna - headless autopilot: evolution in the middle of a battle (src/battle_evolution.c).
// Only compiled into the test ROM made by tools/haluna_test/run_trial_test.py --pilot battleevo.
// Each Pokemon is one point of experience short of the level it evolves at. The foes have 1 HP.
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
#include "constants/global.h"

enum { MODE_BOOT, MODE_SCENE, MODE_SETUP, MODE_BATTLE };
enum { TRAINER, WILD, WILD_DOUBLE };
static EWRAM_DATA struct {
    u32 frame, modeFrames, quiet, lastHash, lastCb;
    u16 species, dumpAt;
    u8 mode, opened, round, fails, started, changes, hpStage, env, scenes;
} sT = {0};

static const struct Round { const char *name; u8 kind; bool8 holdB; u16 lead; u8 level; u16 item; u16 end, bench; u8 changes; } sRounds[] =
{
    {"trainer: lead and bench evolve during the battle", TRAINER, FALSE, SPECIES_BULBASAUR, 15, ITEM_NONE, SPECIES_IVYSAUR, SPECIES_BUTTERFREE, 1},
    {"trainer: B stops it", TRAINER, TRUE, SPECIES_BULBASAUR, 15, ITEM_NONE, SPECIES_BULBASAUR, SPECIES_METAPOD, 0},
    {"trainer: Everstone", TRAINER, FALSE, SPECIES_BULBASAUR, 15, ITEM_EVERSTONE, SPECIES_BULBASAUR, SPECIES_BUTTERFREE, 0},
    {"one wild Pokemon: after the battle", WILD, FALSE, SPECIES_BULBASAUR, 15, ITEM_NONE, SPECIES_IVYSAUR, SPECIES_BUTTERFREE, 0},
    {"two wild Pokemon: after the first one", WILD_DOUBLE, FALSE, SPECIES_BULBASAUR, 15, ITEM_NONE, SPECIES_IVYSAUR, SPECIES_BUTTERFREE, 1},
    {"trainer: a transformed Pokemon waits", TRAINER, FALSE, SPECIES_CHARMANDER, 15, ITEM_CHOICE_BAND, SPECIES_CHARMELEON, SPECIES_BUTTERFREE, 0},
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
        LOG("    %d: \"%s\"", sT.modeFrames, buf);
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

static void CheckField(enum BattlerId b)
{
    struct Pokemon *mon = GetBattlerMon(b);
    u8 name[POKEMON_NAME_BUFFER_SIZE];
    u32 i;
    GetMonData(mon, MON_DATA_NICKNAME, name);
    LOG("  battler %d is species %d level %d now, HP %d/%d, attack %d", b, gBattleMons[b].species, gBattleMons[b].level, gBattleMons[b].hp, gBattleMons[b].maxHP, gBattleMons[b].attack);
    Expect(gBattleMons[b].species == GetMonData(mon, MON_DATA_SPECIES), "species");
    Expect(gBattleMons[b].maxHP == GetMonData(mon, MON_DATA_MAX_HP) && gBattleMons[b].hp == GetMonData(mon, MON_DATA_HP)
        && gBattleMons[b].attack == GetMonData(mon, MON_DATA_ATK) && gBattleMons[b].speed == GetMonData(mon, MON_DATA_SPEED), "stats");
    Expect(gBattleMons[b].ability == GetMonAbility(mon), "ability");
    Expect(gBattleMons[b].types[0] == GetSpeciesType(gBattleMons[b].species, 0) && gBattleMons[b].types[1] == GetSpeciesType(gBattleMons[b].species, 1), "types");
    Expect(StringCompare(name, gBattleMons[b].nickname) == 0, "name");
    for (i = 0; i < MAX_MON_MOVES; i++)
        if (gBattleMons[b].moves[i] != GetMonData(mon, MON_DATA_MOVE1 + i)) Expect(FALSE, "moves");
    Expect(gBattleEnvironment == sT.env, "the battle background is the same");
}

u16 HalunaAutotest_Keys(u16 real)
{
    u16 keys = 0;
    (void)real;
    if (!sT.opened) { MgbaOpen(); sT.opened = TRUE; LOG("Haluna evolution in battle autotest (German)"); }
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
            const struct Round *o = &sRounds[sT.round - 1];
            LOG("  after the battle: lead %d (%d), bench %d (%d), changes on the field %d (%d)", GetMonData(&party[0], MON_DATA_SPECIES), o->end,
                GetMonData(&party[1], MON_DATA_SPECIES), o->bench, sT.changes, o->changes);
            Expect(GetMonData(&party[0], MON_DATA_SPECIES) == o->end && GetMonData(&party[1], MON_DATA_SPECIES) == o->bench, "party after the battle");
            Expect(sT.changes == o->changes, "changes on the field");
            Expect(GetMonData(&party[0], MON_DATA_HELD_ITEM) == o->item, "held item");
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
        ScriptGiveMon(SPECIES_METAPOD, 9, ITEM_NONE);
        SetMoves(&party[0], MOVE_TACKLE, MOVE_GROWL);
        SetMoves(&party[1], MOVE_TACKLE, MOVE_HARDEN);
        {
            u16 m[] = {MOVE_STRING_SHOT, MOVE_GROWL};
            SetMonData(&party[1], MON_DATA_MOVE3, &m[0]);
            SetMonData(&party[1], MON_DATA_MOVE4, &m[1]);
        }
        Short(&party[0]);
        Short(&party[1]);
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
            else if (sT.started && sT.modeFrames % 400 == 0 && sT.scenes < 6) { char t[] = "scene_a"; t[6] += sT.scenes++; ScreenDump(Tag(t)); }
            break;
        }
        if (gBattleMons[1].maxHP == 0 || gBattleMons[0].maxHP == 0)
            break;
        LogText(gDisplayedStringBattle);
        if (!sT.started) { sT.started = TRUE; sT.env = gBattleEnvironment; }
        if (sT.round == 5 && sT.modeFrames > 300) gBattleMons[0].volatiles.transformed = TRUE;
        for (i = 1; i < gBattlersCount; i += 2)
        {   // easy foes that do nothing and give little experience
            u16 k;
            for (k = 0; k < MAX_MON_MOVES; k++) gBattleMons[i].moves[k] = MOVE_SPLASH;
            gBattleMons[i].types[0] = gBattleMons[i].types[1] = TYPE_NORMAL;
            gBattleMons[i].level = 12; gBattleMons[i].ability = ABILITY_NONE; gBattleMons[i].item = ITEM_NONE;
            if (gBattleMons[i].hp > 1) gBattleMons[i].hp = 1;
        }
        for (i = 0; i < gBattlersCount; i += 2) gBattleMons[i].statStages[STAT_ACC] = 12;
        if (gMain.callback2 == BattleMainCB2 && !gPaletteFade.active && sT.species != gBattleMons[0].species)
        {
            if (sT.species != 0)
            {
                sT.changes++;
                CheckField(0);
                if (gBattlersCount > 2) CheckField(2);
                sT.dumpAt = 40;
            }
            sT.species = gBattleMons[0].species;
        }
        if (sT.dumpAt && --sT.dumpAt == 0) ScreenDump(Tag("field"));
        if (sT.changes && sT.hpStage < 3 && sT.modeFrames % 480 == 20)
        {   // the menu after the evolution, with the next foe
            char t[] = "menu_a";
            t[5] += sT.hpStage++;
            ScreenDump(Tag(t));
        }
        break;
    }
    }
    return keys;
}
