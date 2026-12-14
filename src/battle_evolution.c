// Pokemon Legenden Haluna: Pokemon evolve in the middle of a battle, as soon as they have the level.
//
// Cmd_getexp calls BattleEvolution_Run after the level-ups of each party Pokemon. The normal evolution
// scene runs (B stops it, new moves can be learned), then the battle goes on with the evolved Pokemon.
// When no enemy is left, the evolution waits for the end of the battle, as it always did
// (TryEvolvePokemon in battle_main.c); that is also the place for everything that is not possible here.
#include "global.h"
#include "battle.h"
#include "battle_controllers.h"
#include "battle_evolution.h"
#include "battle_gfx_sfx_util.h"
#include "battle_gimmick.h"
#include "battle_util.h"
#include "battle_util2.h"
#include "evolution_scene.h"
#include "main.h"
#include "palette.h"
#include "pokemon.h"
#include "reshow_battle_screen.h"
#include "constants/battle.h"
#include "constants/moves.h"
#include "constants/rgb.h"
#include "constants/species.h"

enum { STATE_IDLE, STATE_FADE, STATE_SCENE, STATE_RETURN };

static EWRAM_DATA struct
{
    u8 state;
    u8 environment;
    u8 canStop;
    u16 species;
    u16 target;
    u8 communication[BATTLE_COMMUNICATION_ENTRIES_COUNT];
} sEvo = {0};

void BattleEvolution_Reset(void)
{
    sEvo.state = STATE_IDLE;
}

bool32 BattleEvolution_IsRunning(void)
{
    return sEvo.state != STATE_IDLE;
}

static bool32 PartyCanFight(struct Pokemon *party)
{
    for (u32 i = 0; i < PARTY_SIZE; i++)
        if (IsValidForBattle(&party[i]))
            return TRUE;
    return FALSE;
}

// FALSE after the last enemy (and after a catch, where the enemy did not faint)
static bool32 BattleGoesOn(void)
{
    if (gBattleOutcome != 0 || gBattleMons[gBattlerFainted].hp != 0)
        return FALSE;
    if (!PartyCanFight(gParties[B_TRAINER_PLAYER]))
        return FALSE;
    return PartyCanFight(gParties[B_TRAINER_OPPONENT_A])
        || ((gBattleTypeFlags & BATTLE_TYPE_TWO_OPPONENTS) && PartyCanFight(gParties[B_TRAINER_OPPONENT_B]));
}

static bool32 IsOnField(enum BattlerId battler, u32 partyId)
{
    return battler < gBattlersCount && BattlerIsPlayer(battler) && gBattlerPartyIndexes[battler] == partyId
        && !(gAbsentBattlerFlags & (1u << battler));
}

static bool32 CanEvolveNow(u32 partyId)
{
    struct Pokemon *mon = &gParties[B_TRAINER_PLAYER][partyId];

    if (!(gLeveledUpInBattle & (1u << partyId)) || TESTING)
        return FALSE;
    if (gBattleTypeFlags & (BATTLE_TYPE_LINK | BATTLE_TYPE_RECORDED_LINK | BATTLE_TYPE_FIRST_BATTLE | BATTLE_TYPE_SAFARI
                          | BATTLE_TYPE_FRONTIER | BATTLE_TYPE_EREADER_TRAINER | BATTLE_TYPE_CATCH_TUTORIAL))
        return FALSE;
    if (!BattleGoesOn() || GetMonData(mon, MON_DATA_HP) == 0)
        return FALSE;
    // another form for this battle: first it has to change back
    if (gBattleStruct->partyState[B_TRAINER_PLAYER][partyId].changedSpecies != SPECIES_NONE)
        return FALSE;
    for (enum BattlerId battler = 0; battler < gBattlersCount; battler++)
    {
        enum Gimmick gimmick;

        if (!IsOnField(battler, partyId))
            continue;
        gimmick = GetActiveGimmick(battler);
        if (gBattleMons[battler].volatiles.transformed || gBattleMons[battler].species != GetMonData(mon, MON_DATA_SPECIES)
         || (gimmick != GIMMICK_NONE && gimmick != GIMMICK_Z_MOVE))
            return FALSE;
    }
    return TRUE;
}

// the Pokemon on the field becomes what it is in the party now; changes of its stats stay
static void UpdateBattler(enum BattlerId battler, struct Pokemon *mon)
{
    struct BattlePokemon *battleMon = &gBattleMons[battler];
    u32 i, choiced = MOVE_NONE;

    if (GetMonData(mon, MON_DATA_SPECIES) != sEvo.species)
    {
        battleMon->species = GetMonData(mon, MON_DATA_SPECIES);
        CopyMonAbilityAndTypesToBattleMon(battler, mon);
        if (battleMon->volatiles.overwrittenAbility)
            battleMon->ability = battleMon->volatiles.overwrittenAbility;
        battleMon->abilityNum = GetMonData(mon, MON_DATA_ABILITY_NUM);
        GetMonData(mon, MON_DATA_NICKNAME, battleMon->nickname);
        CopyMonLevelAndBaseStatsToBattleMon(battler, mon, TRUE);
        if (battleMon->volatiles.powerTrick)
        {
            u16 temp;
            SWAP(battleMon->attack, battleMon->defense, temp);
        }
    }
    for (i = 0; i < MAX_MON_MOVES; i++)
    {
        if (MOVE_IS_PERMANENT(battler, i))
        {
            battleMon->moves[i] = GetMonData(mon, MON_DATA_MOVE1 + i);
            battleMon->pp[i] = GetMonData(mon, MON_DATA_PP1 + i);
        }
        if (battleMon->moves[i] == gBattleStruct->choicedMove[battler])
            choiced = battleMon->moves[i];
    }
    battleMon->ppBonuses = GetMonData(mon, MON_DATA_PP_BONUSES);
    gBattleStruct->choicedMove[battler] = choiced;   // a forgotten move does not lock any more
}

// TRUE as long as the evolution runs; then call it again in the next frame
bool32 BattleEvolution_Run(u32 partyId)
{
    struct Pokemon *mon = &gParties[B_TRAINER_PLAYER][partyId];
    bool32 canStop = TRUE;
    enum Item item;

    switch (sEvo.state)
    {
    case STATE_IDLE:
        if (gBattleControllerExecFlags != 0 || !CanEvolveNow(partyId))
            return FALSE;
        sEvo.target = GetEvolutionTargetSpecies(mon, EVO_MODE_BATTLE_ONLY, gLeveledUpInBattle, NULL, &canStop, CHECK_EVO);
        if (sEvo.target == SPECIES_NONE)
            return FALSE;
        gLeveledUpInBattle &= ~(1u << partyId);   // stopped with B: asks again after the next level-up only
        sEvo.species = GetMonData(mon, MON_DATA_SPECIES);
        sEvo.canStop = canStop;
        BeginNormalPaletteFade(PALETTES_ALL, 0, 0, 16, RGB_BLACK);
        sEvo.state = STATE_FADE;
        return TRUE;
    case STATE_FADE:
        if (gPaletteFade.active)
            return TRUE;
        item = GetMonData(mon, MON_DATA_HELD_ITEM);
        GetEvolutionTargetSpecies(mon, EVO_MODE_BATTLE_ONLY, gLeveledUpInBattle, NULL, &canStop, DO_EVO);
        if (item != GetMonData(mon, MON_DATA_HELD_ITEM))
        {   // the evolution used up the held item: it must not come back after the battle
            gBattleStruct->itemLost[B_TRAINER_PLAYER][partyId].originalItem = ITEM_NONE;
            for (enum BattlerId battler = 0; battler < gBattlersCount; battler++)
                if (IsOnField(battler, partyId))
                    gBattleMons[battler].item = GetMonData(mon, MON_DATA_HELD_ITEM);
        }
        // the scene uses these two itself
        sEvo.environment = gBattleEnvironment;
        memcpy(sEvo.communication, gBattleCommunication, sizeof(sEvo.communication));
        CloseMainBattleScreen();
        FreeMonSpritesGfx();   // the scene has its own and frees them at the end
        gCB2_AfterEvolution = ReshowBattleScreenAfterMenu;
        EvolutionScene(mon, sEvo.target, sEvo.canStop, partyId);
        sEvo.state = STATE_SCENE;
        return TRUE;
    case STATE_SCENE:   // BattleMainCB2 does not run during the scene, so it is over now
        sEvo.state = STATE_RETURN;
        return TRUE;
    case STATE_RETURN:
        if (gPaletteFade.active || gMain.callback2 != BattleMainCB2)
            return TRUE;
        memcpy(gBattleCommunication, sEvo.communication, sizeof(sEvo.communication));
        for (enum BattlerId battler = 0; battler < gBattlersCount; battler++)
            if (IsOnField(battler, partyId))
                UpdateBattler(battler, mon);
        sEvo.state = STATE_IDLE;
        return FALSE;
    }
    return FALSE;
}

// called by the evolution scene before the battle screen comes back
void BattleEvolution_RestoreScreen(void)
{
    gBattleEnvironment = sEvo.environment;
    AllocateMonSpritesGfx();
}
