#ifndef GUARD_HALUNA_PAD_H
#define GUARD_HALUNA_PAD_H

#include "constants/field_move.h"
#include "constants/haluna_pad.h"

extern u16 gHalunaRideSpecies;   // ride Pokemon of the running field move (for HALUNA_RIDE_SLOT)
extern bool8 gHalunaPadFly;      // the fly map was opened from the ISLAND PAD

bool32 HalunaRide_IsUnlocked(u32 ride);
bool32 HalunaRide_CanUseFieldMove(enum FieldMove fieldMove);   // also sets gHalunaRideSpecies
u8 HalunaRide_LoadSurfPalette(void);
u8 HalunaRide_LoadFlyPalette(void);
void HalunaRide_Register(void);                                 // special, VAR_0x8004 = HALUNA_RIDE_*
void HalunaRide_SyncRayquaza(void);                            // special: Rayquaza caught -> ride
void CB2_OpenIslandPad(void);
const u8 *HalunaPad_FindTooWideText(void);
void Task_OpenIslandPadFromField(u8 taskId);
void Task_OpenIslandPadQuests(u8 taskId);       // "Quest log" in the SELECT menu
void HalunaPad_OpenFieldMenu(u8 taskId);        // SELECT with the pad registered
void HalunaPad_ReturnToFieldFromFly(void);

#define HALUNA_PAD_FLY_FIELD 2                  // gHalunaPadFly: fly map opened from the SELECT menu

#endif // GUARD_HALUNA_PAD_H
