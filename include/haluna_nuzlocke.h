#ifndef GUARD_HALUNA_NUZLOCKE_H
#define GUARD_HALUNA_NUZLOCKE_H

// Pokemon Legenden Haluna - nuzlocke mode (src/haluna_nuzlocke.c)
enum NuzlockeCatch
{
    NUZLOCKE_CATCH_OK,
    NUZLOCKE_CATCH_AREA_USED,
    NUZLOCKE_CATCH_OWNED,
};

bool32 HalunaNuzlocke_IsOn(void);
void HalunaNuzlocke_NewGame(void);
void HalunaNuzlocke_StartWildBattle(void);
void HalunaNuzlocke_EndWildBattle(void);
enum NuzlockeCatch HalunaNuzlocke_GetCatchState(void);
u32 HalunaNuzlocke_GetLostMons(void);
bool32 HalunaNuzlocke_IsLost(struct Pokemon *mon);
bool32 HalunaNuzlocke_IsBoxMonLost(struct BoxPokemon *boxMon);
void HalunaNuzlocke_OnWhiteOut(void);
bool32 HalunaNuzlocke_HasJustEnded(void);

#endif // GUARD_HALUNA_NUZLOCKE_H
