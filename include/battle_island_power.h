#ifndef GUARD_BATTLE_ISLAND_POWER_H
#define GUARD_BATTLE_ISLAND_POWER_H

// Pokemon Legenden Haluna: island power gauge (src/battle_island_power.c)
bool32 IslandPower_SideHasGauge(enum BattleSide side);
bool32 IslandPower_IsReady(enum BattlerId battler);
bool32 IslandPower_CanUse(enum BattlerId battler);
void IslandPower_OnDamage(enum BattlerId attacker, enum BattlerId target, u32 hpLost);
void IslandPower_CreateGauges(void);

#endif // GUARD_BATTLE_ISLAND_POWER_H
