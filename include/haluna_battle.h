#ifndef GUARD_HALUNA_BATTLE_H
#define GUARD_HALUNA_BATTLE_H

// Pokemon Legenden Haluna - battle features (src/haluna_battle.c)
u32 HalunaBattle_CountBadges(void);
u64 HalunaBattle_AdjustTrainerAiFlags(u64 flags);
void HalunaBattle_InitField(void);
u32 HalunaBattle_GetOverworldWeather(void);
bool32 HalunaBattle_IsTropicalShower(void);
const u8 *const *HalunaBattle_GetBossSlides(u32 trainerId);
bool32 HalunaBattle_TryBossSurge(u32 battler);

#endif // GUARD_HALUNA_BATTLE_H
