// Pokemon Legenden Haluna - headless autopilot for the nuzlocke mode (src/haluna_nuzlocke.c).
// Only compiled into the test ROM made by tools/haluna_test/run_trial_test.py --pilot nuzlocke.
#include "global.h"
#include "international_string_util.h"
#include "main.h"
#include "event_data.h"
#include "event_object_movement.h"
#include "fieldmap.h"
#include "overworld.h"
#include "pokemon.h"
#include "script.h"
#include "script_pokemon_util.h"
#include "field_screen_effect.h"
#include "item.h"
#include "constants/items.h"
#include "constants/vars.h"
#include "string_util.h"
#include "constants/characters.h"
#include "constants/flags.h"
#include "constants/map_groups.h"
#include "constants/species.h"
#include "constants/event_objects.h"
#include "gba/isagbprint.h"
#include "option_menu.h"
#include "text.h"
#include "field_player_avatar.h"
#include "haluna_pad.h"
#include "haluna_nuzlocke.h"
#include "battle.h"
#include "item_use.h"
#include "wild_encounter.h"
#include "pokedex.h"
#include "pokemon_storage_system.h"
#include "item_menu.h"
#include "haluna_quests.h"
#include "haluna_lang.h"
#include "strings.h"
#include "field_effect.h"
#include "constants/heal_locations.h"
#include "../tools/haluna_test/screendump.h"
#include "battle_setup.h"
#include "haluna_starters.h"
#include "constants/opponents.h"

#define LOG(...) MgbaPrintf(MGBA_LOG_WARN, __VA_ARGS__)

enum { MODE_BOOT, MODE_FIELD, MODE_BATTLE, MODE_WHITEOUT, MODE_AFTER };
static EWRAM_DATA struct {
    u32 frame, modeFrames, quiet, lastHash;
    u8 mode, opened, op, battle, errors;
    u32 lastCb;
    s16 x0;
} sT = {0};

static struct ObjectEvent *Player(void) { return &gObjectEvents[gPlayerAvatar.objectEventId]; }
static s16 PX(void) { return Player()->currentCoords.x - MAP_OFFSET; }
static s16 PY(void) { return Player()->currentCoords.y - MAP_OFFSET; }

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

static void LogText(void)
{
    char buf[200];
    u32 h = 5381, i;
    for (i = 0; i < 400 && gStringVar4[i] != EOS; i++)
        h = h * 33 + gStringVar4[i];
    if (h == sT.lastHash)
        return;
    sT.lastHash = h;
    Decode(gStringVar4, buf, sizeof(buf));
    if (buf[0])
        LOG("    text: \"%s\"", buf);
}

static void Exit(u32 code)
{
    register u32 r0 asm("r0") = code;
    asm volatile("swi 0x3" :: "r" (r0));
}

static bool32 InBattle(void) { return gMain.inBattle; }
static u32 Hp(u32 i) { return GetMonData(&gParties[B_TRAINER_PLAYER][i], MON_DATA_HP); }
static void SetHp(u32 i, u32 hp) { SetMonData(&gParties[B_TRAINER_PLAYER][i], MON_DATA_HP, &hp); }
static void Check(bool32 ok, const char *what)
{
    LOG("%s %s", ok ? "ok  " : "FAIL", what);
    if (!ok) sT.errors++;
}

static void FieldChecks(void)
{
    u32 i;
    struct Pokemon mon;
    struct BoxPokemon *box;

    ScriptGiveMon(SPECIES_MEWTWO, 60, ITEM_NONE);
    ScriptGiveMon(SPECIES_PIKACHU, 30, ITEM_NONE);
    ScriptGiveMon(SPECIES_EEVEE, 30, ITEM_NONE);
    for (i = 0; i < 3; i++) SetHp(i, 1);
    SetHp(1, 0);
    gSaveBlock2Ptr->nuzlocke = FALSE;
    HealPlayerParty();
    Check(Hp(1) != 0, "off: the center revives");
    gSaveBlock2Ptr->nuzlocke = TRUE;
    SetHp(0, 1); SetHp(1, 0);
    HealPlayerParty();
    Check(Hp(0) > 1 && Hp(1) == 0 && Hp(2) > 1, "on: only the living are healed");
    Check(ExecuteTableBasedItemEffect(&gParties[B_TRAINER_PLAYER][1], ITEM_REVIVE, 1, 0) && Hp(1) == 0, "a revive does nothing");
    Check(ExecuteTableBasedItemEffect(&gParties[B_TRAINER_PLAYER][1], ITEM_RARE_CANDY, 1, 0) && Hp(1) == 0, "a rare candy does nothing");
    SetHp(0, 1);
    Check(!ExecuteTableBasedItemEffect(&gParties[B_TRAINER_PLAYER][0], ITEM_POTION, 0, 0) && Hp(0) > 1, "a potion still heals the living");
    // the fainted one and a hurt one go through a box
    box = GetBoxedMonPtr(3, 0);
    *box = gParties[B_TRAINER_PLAYER][1].box;
    SetHp(2, 1);
    *GetBoxedMonPtr(3, 1) = gParties[B_TRAINER_PLAYER][2].box;
    HealPlayerParty();
    BoxMonAtToMon(3, 0, &mon);
    Check(GetMonData(&mon, MON_DATA_HP) == 0, "lost in the box, too");
    BoxMonAtToMon(3, 1, &mon);
    Check(GetMonData(&mon, MON_DATA_HP) > 1, "a hurt one in the box is healed");
    // Battle Tree: the list of the reception counts
    gSaveBlock1Ptr->location.mapGroup = MAP_GROUP(MAP_HALUNA_KAMPFBAUM_RAUM);
    i = gSaveBlock1Ptr->location.mapNum;
    gSaveBlock1Ptr->location.mapNum = MAP_NUM(MAP_HALUNA_KAMPFBAUM_RAUM);
    SetHp(2, 0);
    HealPlayerParty();
    Check(Hp(1) == 0 && Hp(2) != 0, "Battle Tree: nobody is lost, nobody comes back");
    gSaveBlock1Ptr->location.mapNum = i;
    // a lost battle without whiteout
    for (i = 0; i < 3; i++) SetHp(i, 0);
    HealPlayerParty();
    Check(Hp(0) && Hp(1) && Hp(2), "all fainted without whiteout: healed");
}

static void StartWild(enum Species species, bool32 scripted)
{
    CreateWildMon(species, 5);
    if (scripted) BattleSetup_StartScriptedWildBattle(); else BattleSetup_StartWildBattle();
}

u16 HalunaAutotest_Keys(u16 real)
{
    static const struct { u16 species; u8 balls, scripted, state; const char *what; } sBattles[] = {
        {SPECIES_WINGULL, FALSE, FALSE, NUZLOCKE_CATCH_OK, "no balls: free, area not used up"},
        {SPECIES_PIKACHU, TRUE, FALSE, NUZLOCKE_CATCH_OWNED, "species already caught"},
        {SPECIES_WINGULL, TRUE, FALSE, NUZLOCKE_CATCH_OK, "first Pokemon of the area"},
        {SPECIES_PIKIPEK, TRUE, FALSE, NUZLOCKE_CATCH_AREA_USED, "second Pokemon of the area"},
        {SPECIES_PIKIPEK, TRUE, TRUE, NUZLOCKE_CATCH_OK, "scripted battle"},
    };
    u16 keys = 0;
    (void)real;
    if (!sT.opened) { MgbaOpen(); sT.opened = TRUE; LOG("Haluna nuzlocke autotest (German)"); }
    gSaveBlock2Ptr->optionsLanguage = 1;
    sT.frame++; sT.modeFrames++;
    if (sT.frame > 60000) { LOG("TIMEOUT mode=%d battle=%d", sT.mode, sT.battle); Exit(1); }

    switch (sT.mode)
    {
    case MODE_BOOT:
        if (gMain.callback2 == CB2_Overworld && !ArePlayerFieldControlsLocked())
        {
            if (++sT.quiet < 60) break;
            FieldChecks();
            GetSetPokedexFlag(SpeciesToNationalPokedexNum(SPECIES_PIKACHU), FLAG_SET_CAUGHT);
            sT.mode = MODE_FIELD; sT.modeFrames = 0;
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

    case MODE_FIELD:
        if (InBattle() || gMain.callback2 != CB2_Overworld || sT.modeFrames < 90) break;
        if (sT.battle == ARRAY_COUNT(sBattles))
        {
            for (u32 i = 0; i < 3; i++) SetHp(i, 0);
            SetMainCallback2(CB2_WhiteOut);
            gMain.state = 0;
            sT.mode = MODE_WHITEOUT; sT.modeFrames = 0;
            break;
        }
        if (sBattles[sT.battle].balls) AddBagItem(ITEM_POKE_BALL, 1); else RemoveBagItem(ITEM_POKE_BALL, 99);
        StartWild(sBattles[sT.battle].species, sBattles[sT.battle].scripted);
        sT.mode = MODE_BATTLE; sT.modeFrames = 0;
        break;

    case MODE_BATTLE:
        if (sT.modeFrames == 700)
        {
            u32 can = CanThrowBall();
            LOG("battle %d area=%d can throw=%d areas=%d/%d/%d/%d/%d", sT.battle, gMapHeader.regionMapSectionId, can, gSaveBlock2Ptr->nuzlockeAreas[0],
                gSaveBlock2Ptr->nuzlockeAreas[1], gSaveBlock2Ptr->nuzlockeAreas[2], gSaveBlock2Ptr->nuzlockeAreas[3], gSaveBlock2Ptr->nuzlockeAreas[4]);
            Check(InBattle() && can == (sBattles[sT.battle].state == NUZLOCKE_CATCH_OK), sBattles[sT.battle].what);
            if (!can)
            {
                CannotUseItemsInBattle(ITEM_POKE_BALL, &gParties[B_TRAINER_PLAYER][0]);
                LogText();
            }
        }
        if (sT.modeFrames == 4000) { ScreenDump("battle_stuck"); LOG("stuck: callback2=0x%08x outcome=%d", (u32)gMain.callback2, gBattleOutcome); }
        if (InBattle() && sT.modeFrames > 600 && gBattleMons[0].hp != 0)   // the test Pokemon has to win
        {
            gBattleMons[0].attack = gBattleMons[0].spAttack = gBattleMons[0].defense = gBattleMons[0].spDefense = 5000;
            gBattleMons[0].speed = 2000;
        }
        if (sT.modeFrames > 720 && InBattle())
            keys = (sT.modeFrames % 16 < 4) ? A_BUTTON : 0;
        if (sT.modeFrames > 720 && gMain.callback2 == CB2_Overworld)
        {
            if (sBattles[sT.battle].scripted) UnlockPlayerFieldControls();
            sT.battle++;
            sT.mode = MODE_FIELD; sT.modeFrames = 0;
        }
        break;

    case MODE_WHITEOUT:
        if (sT.modeFrames > 125) LogText();
        if (sT.modeFrames == 420) ScreenDump("nuzlocke_over");
        if (sT.modeFrames > 450) keys = (sT.modeFrames % 24 < 4) ? A_BUTTON : 0;
        if (sT.modeFrames == 1500)
        {
            Check(gSaveBlock2Ptr->nuzlocke == FALSE, "whiteout: the mode is off");
            Check(Hp(0) && Hp(1) && Hp(2), "whiteout: the team is healed");
            LOG("FINAL errors=%d", sT.errors);
            Exit(sT.errors != 0);
        }
        break;
    }
    return keys;
}
