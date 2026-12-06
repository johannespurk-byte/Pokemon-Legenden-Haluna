#ifndef GUARD_HALUNA_STARTERS_H
#define GUARD_HALUNA_STARTERS_H

// order of the regions in the lab's starter menu (VAR_HALUNA_STARTER_REGION)
enum HalunaStarterRegion
{
    HALUNA_STARTER_REGION_ALOLA,
    HALUNA_STARTER_REGION_KANTO,
    HALUNA_STARTER_REGION_JOHTO,
    HALUNA_STARTER_REGION_HOENN,
    HALUNA_STARTER_REGION_SINNOH,
    HALUNA_STARTER_REGION_UNOVA,
    HALUNA_STARTER_REGION_KALOS,
    HALUNA_STARTER_REGION_GALAR,
    HALUNA_STARTER_REGION_PALDEA,
    HALUNA_STARTER_REGION_PARTNER,
    HALUNA_STARTER_REGION_HALUNA,     // the region's own Pokémon
    HALUNA_STARTER_REGION_COUNT,
};

u16 HalunaStarters_GetSpecies(u32 region, u32 line, u32 stage);
void HalunaStarters_AdaptRivalParty(struct Pokemon *party);
void HalunaStarters_GetRivalSpecies(void);

#endif // GUARD_HALUNA_STARTERS_H
