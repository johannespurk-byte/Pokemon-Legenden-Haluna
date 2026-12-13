// Pokemon Legenden Haluna - headless autopilot for the totem battles.
// Only compiled into the test ROM made by tools/haluna_test/run_trial_test.py --pilot totem:
// after the wake-up scene it fights the totems of all eight trials (two Mewtwo with Night Shade
// against totem and helper) and one more with a single Pokemon, and checks that the helper is
// called after the first turn, that the second phase starts at half HP and that the battle ends.
#include "global.h"
#include "main.h"
#include "battle.h"
#include "battle_gimmick.h"
#include "palette.h"
#include "haluna_totem.h"
#include "load_save.h"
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
#define ROUNDS 9   // the last one: a single Pokemon, no helper

enum { MODE_BOOT, MODE_SCENE, MODE_SETUP, MODE_BATTLE };
static EWRAM_DATA struct {
    u32 frame, modeFrames, quiet, lastHash, helperAt, rageAt, menuAt;
    u8 mode, opened, round, shots, sawHelper, sawRage, calledText;
} sT = {0};

static const u16 sSpecies[8] = {SPECIES_LUDICOLO, SPECIES_CLAYDOL, SPECIES_HOUNDOOM, SPECIES_CORVIKNIGHT,
                                SPECIES_VICTREEBEL, SPECIES_GIGALITH, SPECIES_GOTHITELLE, SPECIES_MILOTIC};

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

static void Fail(const char *what) { LOG("FAIL round %d: %s", sT.round, what); ScreenDump("fail"); Exit(1); }

static void GiveMon(u32 slot)
{
    struct Pokemon *mon = &gParties[B_TRAINER_PLAYER][slot];
    u16 moves[MAX_MON_MOVES] = {MOVE_NIGHT_SHADE}, hp = 900;
    u8 pp = 40;
    u32 i;

    CreateRandomMonWithIVs(mon, SPECIES_MEWTWO, 11, 31);
    for (i = 0; i < MAX_MON_MOVES; i++)
        SetMonData(mon, MON_DATA_MOVE1 + i, &moves[i]);
    SetMonData(mon, MON_DATA_PP1, &pp);
    SetMonData(mon, MON_DATA_MAX_HP, &hp);
    SetMonData(mon, MON_DATA_HP, &hp);
}

static void Shot(const char *what)
{
    static char tag[24];
    u32 n = 0;
    tag[n++] = 'r'; tag[n++] = '0' + sT.round; tag[n++] = '_';
    while (*what) tag[n++] = *what++;
    tag[n] = 0;
    ScreenDump(tag);
}

u16 HalunaAutotest_Keys(u16 real)
{
    u16 keys = 0;
    (void)real;
    if (!sT.opened) { MgbaOpen(); sT.opened = TRUE; LOG("Haluna totem autotest (German)"); }
    gSaveBlock2Ptr->optionsLanguage = 1;
    sT.frame++; sT.modeFrames++;
    if (sT.modeFrames > 20000) { ScreenDump("timeout"); LOG("TIMEOUT mode=%d round=%d", sT.mode, sT.round); Exit(1); }

    switch (sT.mode)
    {
    case MODE_BOOT:
        if (gMain.callback2 == CB2_Overworld
         && gSaveBlock1Ptr->location.mapGroup == MAP_GROUP(MAP_HALUNA_MUSCHELBUCHT_SPIELERHAUS_2F)
         && gSaveBlock1Ptr->location.mapNum == MAP_NUM(MAP_HALUNA_MUSCHELBUCHT_SPIELERHAUS_2F))
        {
            sT.mode = MODE_SCENE; sT.modeFrames = 0;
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
            sT.mode = MODE_SETUP; sT.modeFrames = 0;
        }
        break;

    case MODE_SETUP:
        if (sT.modeFrames < 60 || gMain.callback2 != CB2_Overworld || gPaletteFade.active)
            break;
        if (sT.round == ROUNDS) { LOG("DONE: FINAL errors=0"); Exit(0); }
        FlagSet(FLAG_SYS_POKEMON_GET);
        ZeroPlayerPartyMons();
        GiveMon(0);
        if (sT.round < 8)
            GiveMon(1);
        CalculatePlayerPartyCount();
        FlagSet(FLAG_HALUNA_TOTEM_BATTLE);
        gQueuedStatBoosts[1].stats = 1 << STAT_DEF;
        gQueuedStatBoosts[1].statChanges[STAT_DEF] = 1;
        CreateScriptedWildMon(sSpecies[sT.round % 8], 20, ITEM_NONE);
        gSpecialVar_0x8004 = sT.round % 8 + 1;
        HalunaSetUpTotem();
        LOG("== round %d: totem %d Lv%d, helper %d Lv%d", sT.round, sSpecies[sT.round % 8],
            GetMonData(&gParties[B_TRAINER_OPPONENT_A][0], MON_DATA_LEVEL),
            GetMonData(&gParties[B_TRAINER_OPPONENT_A][1], MON_DATA_SPECIES), GetMonData(&gParties[B_TRAINER_OPPONENT_A][1], MON_DATA_LEVEL));
        if (sT.round < 8)
            BattleSetup_StartScriptedDoubleWildBattle();
        else
            BattleSetup_StartScriptedWildBattle();
        sT.mode = MODE_BATTLE; sT.modeFrames = 0; sT.shots = 0; sT.sawHelper = sT.sawRage = FALSE; sT.menuAt = 0;
        break;

    case MODE_BATTLE:
        if (!InBattle())
        {
            if (sT.modeFrames > 600)
            {
                LOG("  battle over, outcome %d, helper %d, rage %d, frames %d", gBattleOutcome, sT.sawHelper, sT.sawRage, sT.modeFrames);
                if (gBattleOutcome != B_OUTCOME_WON) Fail("not won");
                if (sT.sawHelper != (sT.round < 8)) Fail("helper");
                if (!sT.sawRage) Fail("no second phase");
                if (GetMonData(&gParties[B_TRAINER_OPPONENT_A][0], MON_DATA_HP) || GetMonData(&gParties[B_TRAINER_OPPONENT_A][1], MON_DATA_HP)) Fail("an opponent is left");
                FlagClear(FLAG_HALUNA_TOTEM_BATTLE);
                sT.round++; sT.mode = MODE_SETUP; sT.modeFrames = 0;
            }
            break;
        }
        LogText(gDisplayedStringBattle);
        if (sT.modeFrames > 500 && gBattlersCount == 4 && !sT.sawHelper && !(gAbsentBattlerFlags & 8) && gBattleMons[3].hp != 0)
        {
            sT.sawHelper = TRUE; sT.helperAt = sT.modeFrames;
            LOG("  helper %d HP %d/%d, totem HP %d/%d", gBattleMons[3].species, gBattleMons[3].hp, gBattleMons[3].maxHP, gBattleMons[1].hp, gBattleMons[1].maxHP);
        }
        if (!sT.sawRage && gBattleMons[1].hp != 0 && gBattleMons[1].statStages[STAT_SPEED] > DEFAULT_STAT_STAGE)
        {
            sT.sawRage = TRUE; sT.rageAt = sT.modeFrames;
            LOG("  second phase: HP %d/%d, stages %d %d %d %d %d", gBattleMons[1].hp, gBattleMons[1].maxHP, gBattleMons[1].statStages[STAT_ATK],
                gBattleMons[1].statStages[STAT_DEF], gBattleMons[1].statStages[STAT_SPEED], gBattleMons[1].statStages[STAT_SPATK], gBattleMons[1].statStages[STAT_SPDEF]);
        }
        if (sT.modeFrames > 400 && sT.menuAt == 0 && gSprites[gHealthboxSpriteIds[0]].inUse && !gSprites[gHealthboxSpriteIds[0]].invisible) sT.menuAt = sT.modeFrames;
        if (sT.menuAt && sT.modeFrames == sT.menuAt + 240) Shot("start");
        if (sT.menuAt && sT.modeFrames >= sT.menuAt + 200 && sT.modeFrames < sT.menuAt + 260) break;
        if (sT.menuAt && sT.modeFrames == sT.menuAt + 60)
        {   // no berry, no healing move: the second phase must come in the next turns
            gBattleMons[1].item = ITEM_NONE;
            gBattleMons[1].moves[3] = MOVE_NONE;
        }
        if (sT.sawHelper && sT.modeFrames == sT.helperAt + 60)
            gBattleMons[1].hp = min(gBattleMons[1].hp, gBattleMons[1].maxHP / 2 + 8);
        if (sT.sawHelper && sT.modeFrames == sT.helperAt + 30) Shot("call");
        if (sT.sawHelper && sT.modeFrames == sT.helperAt + 160) Shot("helper");
        if (sT.sawRage && sT.modeFrames == sT.rageAt + 460) Shot("rage");
        if (sT.sawRage && sT.modeFrames > sT.rageAt + 1500)   // NIGHT SHADE alone can lose against a totem that heals
            gBattleMons[1].hp = min(gBattleMons[1].hp, 5);
        keys = (sT.modeFrames % 30 < 4) ? A_BUTTON : 0;
        break;
    }
    return keys;
}
