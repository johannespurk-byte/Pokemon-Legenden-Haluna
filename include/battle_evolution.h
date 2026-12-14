#ifndef GUARD_BATTLE_EVOLUTION_H
#define GUARD_BATTLE_EVOLUTION_H

void BattleEvolution_Reset(void);
bool32 BattleEvolution_Run(u32 partyId);
bool32 BattleEvolution_IsRunning(void);
void BattleEvolution_RestoreScreen(void);

#endif // GUARD_BATTLE_EVOLUTION_H
