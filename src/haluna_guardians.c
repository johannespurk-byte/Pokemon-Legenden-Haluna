// Pokemon Legenden Haluna - the call stones of the island guardians.
// A guardian (Tikivolt, Traumoai, Urwaleon and Atollora in the Guardian Shrine, Gezeitora, Selenara, Solkoa) only shows itself
// when a party Pokemon of its type answers the call at its stone (tools/haluna_map/build_maps.py,
// tools/haluna_story/story.py).
#include "global.h"
#include "event_data.h"
#include "pokemon.h"

// VAR_0x8004 = TYPE_*; TRUE if a party Pokemon (no egg) has that type
u16 HalunaParty_HasType(void)
{
    u32 i;
    for (i = 0; i < PARTY_SIZE; i++)
    {
        struct Pokemon *mon = &gParties[B_TRAINER_PLAYER][i];
        u16 species = GetMonData(mon, MON_DATA_SPECIES);
        if (species == SPECIES_NONE || GetMonData(mon, MON_DATA_IS_EGG))
            continue;
        if (gSpeciesInfo[species].types[0] == gSpecialVar_0x8004 || gSpeciesInfo[species].types[1] == gSpecialVar_0x8004)
            return TRUE;
    }
    return FALSE;
}
