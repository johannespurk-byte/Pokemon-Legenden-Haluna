// Pokemon Legenden Haluna: nuzlocke mode, switched on and off in the option menu.
//
//  - a Pokemon with 0 HP is lost: Pokemon Centers, the Poke Vial, the boxes and items do not bring it back
//  - only the first wild Pokemon of every area (map section) may be caught. Species the player already
//    has cannot be caught again and do not use up the area. Without a ball in the bag nothing is used up.
//    Shiny Pokemon and scripted battles (legendaries, quests) are always free.
//  - when the whole team is lost, the challenge is over: the mode switches itself off, the team is
//    healed and the game goes on normally
//  - battles in the Battle Tree are only for show: who faints there recovers
#include "global.h"
#include "battle.h"
#include "event_data.h"
#include "haluna_nuzlocke.h"
#include "item.h"
#include "overworld.h"
#include "pokedex.h"
#include "pokemon.h"
#include "constants/map_groups.h"
#include "constants/region_map_sections.h"

#define AREA_COUNT (MAPSEC_HALUNA_WAECHTERSCHREIN - MAPSEC_HALUNA_MUSCHELBUCHT + 1)
STATIC_ASSERT(AREA_COUNT <= 8 * sizeof(((struct SaveBlock2 *)0)->nuzlockeAreas), NuzlockeAreasFitTheSaveBlock);

static EWRAM_DATA u8 sCatchState = NUZLOCKE_CATCH_OK;
static EWRAM_DATA bool8 sJustEnded = FALSE;

bool32 HalunaNuzlocke_IsOn(void)
{
    return !TESTING && gSaveBlock2Ptr->nuzlocke == TRUE;
}

void HalunaNuzlocke_NewGame(void)   // the mode itself stays as it was chosen in the options
{
    memset(gSaveBlock2Ptr->nuzlockeAreas, 0, sizeof(gSaveBlock2Ptr->nuzlockeAreas));
    sCatchState = NUZLOCKE_CATCH_OK;
    sJustEnded = FALSE;
}

// an ordinary wild battle begins, the wild Pokemon is already there
void HalunaNuzlocke_StartWildBattle(void)
{
    struct Pokemon *mon = &gParties[B_TRAINER_OPPONENT_A][0];
    u32 area = gMapHeader.regionMapSectionId - MAPSEC_HALUNA_MUSCHELBUCHT;

    sCatchState = NUZLOCKE_CATCH_OK;
    if (!HalunaNuzlocke_IsOn() || area >= AREA_COUNT || IsMonShiny(mon))
        return;
    if (gSaveBlock2Ptr->nuzlockeAreas[area / 8] & (1 << (area % 8)))
        sCatchState = NUZLOCKE_CATCH_AREA_USED;
    else if (GetSetPokedexFlag(SpeciesToNationalPokedexNum(GetMonData(mon, MON_DATA_SPECIES)), FLAG_GET_CAUGHT))
        sCatchState = NUZLOCKE_CATCH_OWNED;
    else if (IsBagPocketNonEmpty(POCKET_POKE_BALLS))
        gSaveBlock2Ptr->nuzlockeAreas[area / 8] |= 1 << (area % 8);
}

void HalunaNuzlocke_EndWildBattle(void)
{
    sCatchState = NUZLOCKE_CATCH_OK;
}

enum NuzlockeCatch HalunaNuzlocke_GetCatchState(void)
{
    return sCatchState;
}

static bool32 HasFainted(struct Pokemon *mon)
{
    return GetMonData(mon, MON_DATA_SPECIES) != SPECIES_NONE
        && !GetMonData(mon, MON_DATA_IS_EGG)
        && GetMonData(mon, MON_DATA_HP) == 0;
}

static bool32 InBattleTreeRoom(void)
{
    return gSaveBlock1Ptr->location.mapGroup == MAP_GROUP(MAP_HALUNA_KAMPFBAUM_RAUM)
        && gSaveBlock1Ptr->location.mapNum == MAP_NUM(MAP_HALUNA_KAMPFBAUM_RAUM);
}

// The party slots that may not be healed, as bits. The Battle Tree heals the party at the reception:
// that is the list for its battles, so nobody is lost in there and nobody comes back either.
u32 HalunaNuzlocke_GetLostMons(void)
{
    u32 i, lost = 0, alive = 0;

    if (!HalunaNuzlocke_IsOn())
        return 0;
    if (InBattleTreeRoom())
        return VarGet(VAR_HALUNA_NUZLOCKE_LOST);
    for (i = 0; i < PARTY_SIZE; i++)
    {
        struct Pokemon *mon = &gParties[B_TRAINER_PLAYER][i];
        if (HasFainted(mon))
            lost |= 1 << i;
        else if (GetMonData(mon, MON_DATA_SPECIES) != SPECIES_NONE && !GetMonData(mon, MON_DATA_IS_EGG))
            alive++;
    }
    // a lost battle that goes on without a whiteout (the very first one against Jonah)
    if (alive == 0)
        lost = 0;
    VarSet(VAR_HALUNA_NUZLOCKE_LOST, lost);
    return lost;
}

// items do not work on a fainted Pokemon of the player
bool32 HalunaNuzlocke_IsLost(struct Pokemon *mon)
{
    return HalunaNuzlocke_IsOn()
        && mon >= &gParties[B_TRAINER_PLAYER][0] && mon < &gParties[B_TRAINER_PLAYER][PARTY_SIZE]
        && HasFainted(mon);
}

bool32 HalunaNuzlocke_IsBoxMonLost(struct BoxPokemon *boxMon)
{
    struct Pokemon mon;

    if (!HalunaNuzlocke_IsOn() || GetBoxMonData(boxMon, MON_DATA_HP_LOST) == 0)
        return FALSE;
    BoxMonToMon(boxMon, &mon);
    return HasFainted(&mon);
}

// called before the party is healed
void HalunaNuzlocke_OnWhiteOut(void)
{
    u32 i;

    sCatchState = NUZLOCKE_CATCH_OK;
    sJustEnded = FALSE;
    if (!HalunaNuzlocke_IsOn())
        return;
    for (i = 0; i < PARTY_SIZE; i++)   // the player may also have given up a battle
    {
        struct Pokemon *mon = &gParties[B_TRAINER_PLAYER][i];
        if (GetMonData(mon, MON_DATA_SPECIES) != SPECIES_NONE && !GetMonData(mon, MON_DATA_IS_EGG) && !HasFainted(mon))
            return;
    }
    gSaveBlock2Ptr->nuzlocke = FALSE;
    sJustEnded = TRUE;
}

bool32 HalunaNuzlocke_HasJustEnded(void)
{
    return sJustEnded;
}
