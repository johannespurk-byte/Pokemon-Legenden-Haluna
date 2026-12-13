#ifndef GUARD_HALUNA_TOTEM_H
#define GUARD_HALUNA_TOTEM_H

void HalunaSetUpTotem(void);
bool32 HalunaTotem_IsTrial(void);
void HalunaTotem_ResetAura(void);
void HalunaTotem_StartBattle(void);
const u8 *HalunaTotem_EndTurn(void);
void HalunaTotem_BuildOamBuffer(void);

#endif // GUARD_HALUNA_TOTEM_H
